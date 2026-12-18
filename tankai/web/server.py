#!/usr/bin/env python3
"""Mandantenfähige TankAI-Weboberfläche mit serverseitigen Sessions."""

from __future__ import annotations

import hashlib
import json
import math
import os
import re
import secrets
import signal
import sys
import threading
import time
import traceback
from contextlib import nullcontext
from dataclasses import dataclass
from http import HTTPStatus, cookies
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from socketserver import ThreadingMixIn
from typing import Any

from pydantic import ValidationError as PydanticValidationError
from urllib.parse import parse_qs, urlsplit
from uuid import UUID

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tankai import TankAI, __version__
from tankai.core.llm import (
    LLMRateLimitExceeded,
    OpenRouterFreeLLM,
    OpenRouterFreeEmptyCompletion,
    llm_response_identities,
    llm_response_identity,
    llm_identity,
    openrouter_free_scope,
    reset_llm_response_identities,
)
from tankai.core.nvidia_free import (
    NVIDIA_FREE_CHAT_IDS, NvidiaFreeLLM, NVIDIA_MODEL, NVIDIA_GLM_MODEL,
    nvidia_free_chat_catalog, nvidia_free_chat_spec, nvidia_free_enabled,
    select_nvidia_key,
)
from tankai.core.monetary_budget import BudgetDenied, BudgetStateError
from tankai.core.request_dispatch import DispatchDenied
from tankai.core.request_pricing import PricingError
from tankai.web.owner_pilot import OwnerPilot, OwnerPilotForbidden
from tankai.dev_orchestrator.job_queue import (
    DevelopmentJobQueue,
    JobState,
    QueueError,
    RetryableAdmissionDenied,
)


def _provider_api_error():
    """Tuple of provider HTTP/transport exception classes, if the SDK is installed.

    Returning ``()`` when openai is unavailable keeps the ``except`` clause valid
    without forcing a hard dependency; an empty tuple simply never matches.
    """
    try:
        from openai import APIConnectionError, APIStatusError, APITimeoutError
    except ImportError:
        return ()
    return (APIConnectionError, APIStatusError, APITimeoutError)


from tankai.dev_orchestrator.models import (
    ExternalAgentJobSubmission,
    ExternalAgentResultReceipt,
    WorkerPipelineJob,
    external_agent_job_submission_schema,
    external_agent_result_receipt_schema,
)
from tankai.web.auth import (
    AGENT_TOKEN_SCOPES,
    AgentAuthContext,
    AuthContext,
    AuthStore,
    ProviderCallRateLimiter,
)
from tankai.web.runtime import WorkspaceRuntimeManager, WorkspaceRuntimeUnavailable
from tankai.web.quick_question import issue_receipt, read_receipt
from tankai.web import connections, google_connection, cloudflare_connection, notion_connection, dropbox_connection, onedrive_connection, slack_connection, outlook_connection, mcp_connection
from tankai.web.auth_state import (
    AuthState, AuthStateUnavailable, RESTORE_PENDING_FILE, RECOVERY_RECEIPT_FILE, bootstrap_owner,
)
from tankai.web.file_jobs import FileJobError, FileJobStore
from tankai.web.owner_recovery import apply_owner_recovery

_SESSION_COOKIE = "tankai_session"
_LOCAL_TENANT_ID = "00000000-0000-4000-8000-000000000001"
_LOCAL_WORKSPACE_ID = "00000000-0000-4000-8000-000000000002"
_EXTERNAL_VALIDATION_ERROR_LIMIT = 20
_EXTERNAL_VALIDATION_PATH_DEPTH = 16
_EXTERNAL_VALIDATION_SEGMENT_RE = re.compile(r"^[A-Za-z0-9_.:-]{1,120}$")
_EXTERNAL_VALIDATION_CODE_RE = re.compile(r"^[a-z0-9_.-]{1,80}$")
_EXTERNAL_ERROR_CONTRACT_VERSION = 1
_ALLOWED_HTTP_METHODS = "GET, POST"
_EXTERNAL_ERROR_CODES = (
    "bearer_token_required",
    "invalid_agent_token",
    "missing_scope",
    "development_queue_unavailable",
    "invalid_request_body",
    "invalid_job_submission",
    "repository_not_allowed",
    "job_submission_forbidden",
    "job_submission_rejected",
    "repository_list_forbidden",
    "invalid_job_pagination",
    "invalid_job_filter",
    "job_list_forbidden",
    "job_not_found",
    "job_state_conflict",
    "job_cancel_conflict",
    "method_not_allowed",
    "endpoint_not_found",
    "execution_not_enabled",
)
_EXTERNAL_JOB_LIST_DEFAULT_LIMIT = 100
_EXTERNAL_JOB_LIST_MAX_LIMIT = 100
_EXTERNAL_JOB_HISTORY_DEFAULT_LIMIT = 100
_EXTERNAL_JOB_HISTORY_MAX_LIMIT = 100
_EXTERNAL_JOB_STATES = tuple(state.value for state in JobState)
_EXTERNAL_JOB_TERMINAL_STATES = (
    JobState.SUCCEEDED.value,
    JobState.FAILED.value,
    JobState.CANCELLED.value,
)
_EXTERNAL_JOB_TERMINAL_FILTER_VALUES = ("false", "true")
_EXTERNAL_JOB_CANCELABLE_STATES = (JobState.QUEUED.value,)
_BRAND_ASSET_ROOT = Path(__file__).with_name("static")
_BRAND_ASSETS = {
    "/favicon.ico": ("image/x-icon", (_BRAND_ASSET_ROOT / "favicon.ico").read_bytes()),
    "/favicon.png": ("image/png", (_BRAND_ASSET_ROOT / "tankaicore-icon.png").read_bytes()),
    "/apple-touch-icon.png": (
        "image/png",
        (_BRAND_ASSET_ROOT / "apple-touch-icon.png").read_bytes(),
    ),
}
_CROSS_ORIGIN_SECURITY_HEADERS = (
    ("Cross-Origin-Opener-Policy", "same-origin"),
    ("Cross-Origin-Embedder-Policy", "require-corp"),
    ("Cross-Origin-Resource-Policy", "same-origin"),
    ("Origin-Agent-Cluster", "?1"),
    ("X-Permitted-Cross-Domain-Policies", "none"),
)
_LOGOUT_CLEAR_SITE_DATA = '"cache", "cookies", "storage"'


def _env(name: str, default: str = "") -> str:
    return os.environ.get(name, default).strip()


def _env_bool(name: str, default: bool = False) -> bool:
    return _env(name, "1" if default else "0").lower() in {"1", "true", "yes", "on"}


def _safe_int(name: str, default: int, minimum: int, maximum: int) -> int:
    try:
        value = int(_env(name, str(default)))
    except ValueError as exc:
        raise RuntimeError(f"{name} muss eine Ganzzahl sein") from exc
    return max(minimum, min(maximum, value))


def _external_validation_path(location: tuple[Any, ...]) -> str:
    """Render a bounded JSON Pointer without reflecting arbitrary field names."""

    parts: list[str] = []
    for segment in location[:_EXTERNAL_VALIDATION_PATH_DEPTH]:
        if isinstance(segment, int) and not isinstance(segment, bool) and segment >= 0:
            parts.append(str(segment))
        elif isinstance(segment, str) and _EXTERNAL_VALIDATION_SEGMENT_RE.fullmatch(segment):
            parts.append(segment.replace("~", "~0").replace("/", "~1"))
        else:
            parts.append("field")
    if len(location) > _EXTERNAL_VALIDATION_PATH_DEPTH:
        parts.append("more")
    return "/" + "/".join(parts) if parts else "/"


def _external_validation_error_payload(
    error: PydanticValidationError,
) -> dict[str, Any]:
    """Return stable validation metadata without messages, inputs, or contexts."""

    raw_errors = error.errors(
        include_url=False,
        include_context=False,
        include_input=False,
    )
    top_level_extra = any(
        item.get("type") == "extra_forbidden" and len(item.get("loc", ())) == 1
        for item in raw_errors
    )
    errors: list[dict[str, str]] = []
    for item in raw_errors[:_EXTERNAL_VALIDATION_ERROR_LIMIT]:
        location = tuple(item.get("loc", ()))
        raw_code = item.get("type", "invalid")
        code = (
            raw_code
            if isinstance(raw_code, str)
            and _EXTERNAL_VALIDATION_CODE_RE.fullmatch(raw_code)
            else "invalid"
        )
        errors.append(
            {
                "path": _external_validation_path(location),
                "code": code,
            }
        )
    return {
        "error": (
            "Unbekannte Felder im Entwicklungsauftrag"
            if top_level_extra
            else "Ungültiger Entwicklungsauftrag"
        ),
        "error_code": "invalid_job_submission",
        "error_contract_version": _EXTERNAL_ERROR_CONTRACT_VERSION,
        "retryable": False,
        "retry_after_seconds": None,
        "validation": {
            "version": 1,
            "path_format": "json-pointer",
            "error_count": len(raw_errors),
            "truncated": len(raw_errors) > _EXTERNAL_VALIDATION_ERROR_LIMIT,
            "errors": errors,
        },
    }


class LoginRateLimiter:
    """Prozesslokale Schutzschicht zusätzlich zu Reverse-Proxy-Limits."""

    def __init__(self, *, limit: int = 5, window_seconds: int = 300, block_seconds: int = 900) -> None:
        self.limit = limit
        self.window_seconds = window_seconds
        self.block_seconds = block_seconds
        self._lock = threading.RLock()
        self._attempts: dict[str, list[float]] = {}
        self._blocked_until: dict[str, float] = {}

    def allowed(self, key: str) -> bool:
        """Prüft und zählt einen Versuch atomar (behebt den Check-Then-Act-Race)."""
        now = time.monotonic()
        with self._lock:
            if self._blocked_until.get(key, 0.0) > now:
                return False
            cutoff = now - self.window_seconds
            current = [ts for ts in self._attempts.get(key, []) if ts >= cutoff]
            current.append(now)
            self._attempts[key] = current
            if len(current) > self.limit:
                self._blocked_until[key] = now + self.block_seconds
                return False
            return True

    def failure(self, key: str) -> None:
        now = time.monotonic()
        with self._lock:
            cutoff = now - self.window_seconds
            current = [ts for ts in self._attempts.get(key, []) if ts >= cutoff]
            if len(current) >= self.limit and self._blocked_until.get(key, 0.0) <= now:
                self._blocked_until[key] = now + self.block_seconds

    def success(self, key: str) -> None:
        with self._lock:
            self._attempts.pop(key, None)
            self._blocked_until.pop(key, None)


class FreeRouterForbidden(PermissionError):
    """Session is not allowed to use the owner's free-only API key."""


@dataclass
class AppContext:
    auth_mode: str
    auth: AuthStore
    runtimes: WorkspaceRuntimeManager
    job_queue: DevelopmentJobQueue | None
    cookie_secure: bool
    hsts_seconds: int
    allow_registration: bool
    allow_external_execution: bool
    audit_retention_days: int
    login_limiter: LoginRateLimiter
    provider_limiter: ProviderCallRateLimiter
    auth_state: AuthState | None = None
    file_jobs: FileJobStore | None = None
    owner_pilot: OwnerPilot | None = None
    free_route_enabled: bool = False
    root_lease: object | None = None

    def __post_init__(self) -> None:
        if self.owner_pilot is not None and (
                type(self.owner_pilot) is not OwnerPilot or self.auth_mode != "session"
                or self.job_queue is not None or not self.runtimes.require_request_admission):
            raise RuntimeError("Besitzerpilot benötigt Session-Anmeldung und geschützte Laufzeiten")
        if self.free_route_enabled and (self.auth_mode != "session" or self.owner_pilot is not None):
            raise RuntimeError("OpenRouter-Free benötigt Session-Anmeldung und getrennte Free-Admission")

    def authorize_openrouter_free(self, context: AuthContext) -> None:
        if not self.free_route_enabled or context.role != "owner":
            raise FreeRouterForbidden("OpenRouter-Free ist nur für den Workspace-Eigentümer freigegeben")
        current = self.auth.resolve_session_by_id(context.session_id)
        if current is None or (current.user_id, current.tenant_id, current.workspace_id, current.role) != (
                context.user_id, context.tenant_id, context.workspace_id, context.role):
            raise FreeRouterForbidden("Anmeldung ist nicht mehr gültig")
        workspace = self.auth.workspace_access(context.user_id, context.workspace_id)
        if workspace is None or workspace.tenant_id != context.tenant_id or workspace.role != "owner":
            raise FreeRouterForbidden("Workspace-Berechtigung ist nicht mehr gültig")

    def consume_openrouter_free_quota(self) -> None:
        """Durable shared-key 20/minute and conservative 50/day limits."""
        for provider, limit, seconds in (
            ("openrouter_free_minute", 20, 60),
            ("openrouter_free_daily", 50, 86_400),
        ):
            retry = self.auth.consume_provider_call_event(
                user_id="openrouter-free-shared-key", provider=provider,
                limit=limit, window_seconds=seconds,
            )
            if retry is not None:
                raise LLMRateLimitExceeded(
                    provider="openrouter_free", limit=limit,
                    window_seconds=seconds, retry_after_seconds=retry,
                )
        # A Cloudflare container can disappear immediately after sending.
        # Persist the consumed request quota BEFORE any upstream model call.
        if self.auth_state is not None:
            self.auth_state.save(self.auth)

    def consume_nvidia_free_quota(self, context: AuthContext) -> None:
        self.authorize_openrouter_free(context)
        if not nvidia_free_enabled() or self.owner_pilot is not None or self.auth_state is None:
            raise DispatchDenied("NVIDIA prototype requires durable free admission")
        for provider, limit, seconds in (
            ("nvidia_free_minute", 10, 60),
            ("nvidia_free_daily", 50, 86_400),
        ):
            retry = self.auth.consume_provider_call_event(
                user_id="nvidia-free-shared-account", provider=provider,
                limit=limit, window_seconds=seconds,
            )
            if retry is not None:
                raise LLMRateLimitExceeded(provider="nvidia_free", limit=limit,
                                           window_seconds=seconds, retry_after_seconds=retry)
        self.auth_state.save(self.auth)

    @classmethod
    def from_env(cls, server_host: str, *, owner_pilot: OwnerPilot | None = None) -> "AppContext":
        from tankai.web.application_root import acquire_web_root
        # Keep the original path spelling until link/reparse checks have run.
        root = Path(_env("TANKAI_DATA_ROOT", ".tankai/data"))
        lease = acquire_web_root(root, auth_db=Path(_env("TANKAI_AUTH_DB", str(root / "auth.db"))),
                                 owner_pilot=owner_pilot, auth_mode=_env("TANKAI_AUTH_MODE", "session").lower())
        try:
            app = cls._from_env_unlocked(server_host, owner_pilot=owner_pilot)
            app.root_lease = lease
            return app
        except BaseException:
            if lease is not None:
                lease.close()
            raise

    @classmethod
    def _from_env_unlocked(cls, server_host: str, *, owner_pilot: OwnerPilot | None = None) -> "AppContext":
        mode = _env("TANKAI_AUTH_MODE", "session").lower()
        if mode not in {"session", "disabled"}:
            raise RuntimeError("TANKAI_AUTH_MODE muss session oder disabled sein")
        is_loopback = server_host in {"127.0.0.1", "localhost", "::1"}
        file_jobs_enabled = _env_bool("TANKAI_FILE_JOBS_ENABLED", False)
        if file_jobs_enabled and (not is_loopback or mode != "session"):
            raise RuntimeError("CSV-Dateiaufträge benötigen einen privaten Loopback-Server mit Anmeldung")
        if mode == "disabled" and not is_loopback:
            raise RuntimeError("Deaktivierte Authentifizierung ist nur auf Loopback erlaubt")
        if owner_pilot is not None and (type(owner_pilot) is not OwnerPilot or mode != "session"):
            raise RuntimeError("Besitzerpilot benötigt geprüfte Konfiguration und Session-Anmeldung")
        if owner_pilot is not None and _env_bool("TANKAI_DEV_QUEUE_ENABLED", False):
            raise RuntimeError("Besitzerpilot erlaubt keine parallele Development-Queue")
        free_route_enabled = (
            _env_bool("TANKAI_OPENROUTER_FREE_ENABLED", False)
            and _env_bool("TANKAI_LIVE_PROVIDER_ENABLED", False)
        )
        if free_route_enabled:
            if mode != "session" or owner_pilot is not None or _env_bool("TANKAI_DEV_QUEUE_ENABLED", False):
                raise RuntimeError("OpenRouter-Free braucht Session und darf keinen Geldpilot oder Dev-Queue teilen")
            if _env("TANKAI_LLM").lower() not in {"openrouter", "openrouter_free", "openrouter-free"}:
                raise RuntimeError("OpenRouter-Free erfordert TANKAI_LLM=openrouter")
            if _env("TANKAI_CRITIC_LLM") and _env("TANKAI_CRITIC_LLM").lower() not in {
                "openrouter", "openrouter_free", "openrouter-free"
            }:
                raise RuntimeError("OpenRouter-Free darf keinen kostenpflichtigen Critic laden")
        data_root = Path(_env("TANKAI_DATA_ROOT", ".tankai/data")).resolve()
        if (data_root / RESTORE_PENDING_FILE).exists():
            raise RuntimeError("Die Wiederherstellung des Datenbestands ist noch nicht abgeschlossen")
        recovered_root = (data_root / RECOVERY_RECEIPT_FILE).exists()
        if recovered_root and (
                _env("TANKAI_AUTH_STATE_URL") or _env("TANKAI_AUTH_STATE_TOKEN")):
            raise RuntimeError("Die wiederhergestellten Konten müssen zuerst mit der externen Kontensicherung abgeglichen werden")
        auth_db = Path(_env("TANKAI_AUTH_DB", str(data_root / "auth.db"))).resolve()
        if recovered_root and (
                auth_db != (data_root / "auth.db").resolve()
                or any(path.is_symlink() or not path.is_file()
                       for path in (data_root / "auth.db", data_root / "csv-jobs.db"))):
            raise RuntimeError("Wiederhergestellte Konten und Dateiaufträge müssen gemeinsam aus dem neuen Datenordner geladen werden")
        cookie_secure = _env_bool("TANKAI_COOKIE_SECURE", not is_loopback)
        auth_state = AuthState.from_env()
        if auth_state is not None:
            auth_state.restore(auth_db)
        auth = AuthStore(auth_db, session_hours=_safe_int("TANKAI_SESSION_HOURS", 12, 1, 720))
        owner_config = _env("TANKAI_BOOTSTRAP_OWNER")
        if owner_config and auth_state is None:
            raise RuntimeError("Owner bootstrap requires durable auth state")
        recovery_config = _env("TANKAI_OWNER_RECOVERY")
        if recovery_config:
            if auth_state is None:
                raise RuntimeError("Owner recovery requires durable auth state")
            apply_owner_recovery(
                auth, bootstrap_config=owner_config, recovery_config=recovery_config
            )
        else:
            # Recovery is valid only for an owner restored from durable state.
            # Never let the ordinary first-run bootstrap manufacture the very
            # identity whose continued existence recovery is meant to prove.
            bootstrap_owner(auth, owner_config)
        if auth_state is not None:
            auth_state.save(auth)
        job_queue = None
        if _env_bool("TANKAI_DEV_QUEUE_ENABLED", False):
            if mode != "session":
                raise RuntimeError("Die Development-Queue benötigt serverseitige Session-Authentifizierung")
            required = {
                "TANKAI_REPOSITORY_BASE": _env("TANKAI_REPOSITORY_BASE"),
                "TANKAI_WORKTREE_BASE": _env("TANKAI_WORKTREE_BASE"),
                "TANKAI_STATE_BASE": _env("TANKAI_STATE_BASE"),
            }
            missing = [key for key, value in required.items() if not value]
            if missing:
                raise RuntimeError("Development-Queue benötigt: " + ", ".join(missing))
            job_queue = DevelopmentJobQueue(
                _env("TANKAI_DEV_QUEUE_DB", str(data_root / "development-jobs.db")),
                auth_store=auth,
                repository_base=required["TANKAI_REPOSITORY_BASE"],
                workspace_base=required["TANKAI_WORKTREE_BASE"],
                state_base=required["TANKAI_STATE_BASE"],
            )
        return cls(
            auth_mode=mode,
            auth_state=auth_state,
            auth=auth,
            file_jobs=FileJobStore(data_root / "csv-jobs.db") if file_jobs_enabled else None,
            runtimes=WorkspaceRuntimeManager(data_root, require_request_admission=owner_pilot is not None),
            owner_pilot=owner_pilot,
            free_route_enabled=free_route_enabled,
            job_queue=job_queue,
            cookie_secure=cookie_secure,
            hsts_seconds=_safe_int(
                "TANKAI_HSTS_SECONDS", 31_536_000, 0, 63_072_000
            ),
            allow_registration=_env_bool("TANKAI_ALLOW_REGISTRATION", False),
            allow_external_execution=_env_bool("TANKAI_EXTERNAL_EXECUTION_ENABLED", False),
            audit_retention_days=_safe_int("TANKAI_AUDIT_RETENTION_DAYS", 90, 1, 3650),
            login_limiter=LoginRateLimiter(
                limit=_safe_int("TANKAI_LOGIN_ATTEMPTS", 5, 3, 20),
                window_seconds=_safe_int("TANKAI_LOGIN_WINDOW", 300, 60, 3600),
                block_seconds=_safe_int("TANKAI_LOGIN_BLOCK", 900, 60, 86400),
            ),
            provider_limiter=ProviderCallRateLimiter(
                auth,
                limit=_safe_int("TANKAI_PROVIDER_CALLS_PER_WINDOW", 40, 1, 240),
                window_seconds=_safe_int(
                    "TANKAI_PROVIDER_RATE_WINDOW_SECONDS", 60, 1, 3600
                ),
            ),
        )

    def close(self) -> None:
        self.runtimes.close()
        if self.root_lease is not None:
            if not self.runtimes.quiesced:
                raise RuntimeError("Application root still has active workspace leases")
            self.root_lease.close()
            self.root_lease = None


# Keep the HTML bounded; serve the versioned script as a separate same-origin
# resource. The HTML script element still requires the per-response CSP nonce.
_WEB_ROOT = Path(__file__).parent
_CHAT_SCRIPT = (_WEB_ROOT / "chat.js").read_bytes()
_CHAT_SCRIPT_PATH = "/assets/chat-" + hashlib.sha256(_CHAT_SCRIPT).hexdigest() + ".js"
HTML_TEMPLATE = (
    (_WEB_ROOT / "chat.html").read_text(encoding="utf-8")
    .replace("__CHAT_STYLES__", (_WEB_ROOT / "chat.css").read_text(encoding="utf-8"))
    .replace("__CHAT_SCRIPT_PATH__", _CHAT_SCRIPT_PATH)
)
FILE_JOBS_TEMPLATE = (
    (_WEB_ROOT / "file_jobs.html").read_text(encoding="utf-8")
    .replace("__FILE_JOB_STYLES__", (_WEB_ROOT / "file_jobs.css").read_text(encoding="utf-8"))
    .replace("__FILE_JOB_SCRIPT__", (_WEB_ROOT / "file_jobs.js").read_text(encoding="utf-8"))
)


def _render_html(csp_nonce: str) -> str:
    return HTML_TEMPLATE.replace("__CSP_NONCE__", csp_nonce)


class ServerDrainTimeout(TimeoutError):
    """Active HTTP work did not finish; application storage remains open."""


class _StopServing(Exception):
    """Leave the accept loop only after a completed dispatch boundary."""


def _draining_response(*, head: bool = False) -> bytes:
    body = b'{"error":"TankAI wird beendet. Bitte spaeter erneut versuchen.","error_code":"server_draining"}'
    headers = (b"HTTP/1.1 503 Service Unavailable\r\nContent-Type: application/json; charset=utf-8\r\n"
               b"Cache-Control: no-store\r\nX-Content-Type-Options: nosniff\r\nRetry-After: 1\r\n"
               b"Connection: close\r\nContent-Length: " + str(len(body)).encode("ascii") + b"\r\n\r\n")
    return headers + (b"" if head else body)


class ThreadedHTTPServer(ThreadingMixIn, HTTPServer):
    daemon_threads = True

    def __init__(self, server_address, RequestHandlerClass, app: AppContext | None = None,
                 *, drain_timeout: float = 130, request_timeout: float = 30):
        self.drain_timeout = self._bounded_timeout(drain_timeout)
        self.request_timeout = self._bounded_timeout(request_timeout)
        if self.request_timeout == 0:
            raise ValueError("positive socket timeout required")
        self._request_state = threading.Condition()
        self._request_thread = threading.local()
        self._active_requests = 0
        self._draining = False
        self._stop_serving = threading.Event()
        self._close_lock = threading.RLock()
        self._application_closed = False
        self.app = None
        super().__init__(server_address, RequestHandlerClass)
        try:
            self.app = app or AppContext.from_env(str(server_address[0]))
        except BaseException:
            self.server_close()
            raise

    @staticmethod
    def _bounded_timeout(value: float) -> float:
        if type(value) not in (int, float) or not math.isfinite(value) or not 0 <= value <= 600:
            raise ValueError("explicit finite timeout between 0 and 600 seconds required")
        return float(value)

    @property
    def draining(self) -> bool:
        with self._request_state:
            return self._draining

    def begin_draining(self) -> None:
        with self._request_state:
            self._draining = True

    def request_shutdown(self) -> None:
        self.begin_draining()
        self._stop_serving.set()

    def service_actions(self) -> None:
        super().service_actions()
        if self._stop_serving.is_set():
            raise _StopServing

    def serve_forever(self, poll_interval: float = 0.5) -> None:
        try:
            super().serve_forever(poll_interval=poll_interval)
        except _StopServing:
            pass

    def get_request(self):
        request, address = super().get_request()
        request.settimeout(self.request_timeout)
        return request, address

    def _reject_new_request(self, request) -> None:
        try:
            # Read the request headers before replying. Immediately closing a
            # socket with unread headers can discard the 503 through TCP reset.
            # An absolute deadline also bounds clients which trickle bytes.
            deadline, incoming = time.monotonic() + 1, bytearray()
            while b"\r\n\r\n" not in incoming and len(incoming) < 16_384:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    return
                request.settimeout(remaining)
                data = request.recv(min(4096, 16_384 - len(incoming)))
                if not data:
                    return
                incoming.extend(data)
            request.settimeout(1)
            request.sendall(_draining_response(head=incoming.startswith(b"HEAD ")))
        except OSError:
            pass
        finally:
            self.shutdown_request(request)

    def process_request(self, request, client_address) -> None:
        with self._request_state:
            rejected = self._draining
            if not rejected:
                # Register before ThreadingMixIn starts the worker, so a close
                # cannot overlook a worker which has not entered its handler.
                self._active_requests += 1
        if rejected:
            self._reject_new_request(request)
            return
        try:
            super().process_request(request, client_address)
        except BaseException:
            with self._request_state:
                self._active_requests -= 1
                self._request_state.notify_all()
            raise

    def process_request_thread(self, request, client_address) -> None:
        self._request_thread.active = True
        try:
            super().process_request_thread(request, client_address)
        finally:
            self._request_thread.active = False
            with self._request_state:
                self._active_requests -= 1
                self._request_state.notify_all()

    def drain(self, *, timeout: float | None = None) -> dict:
        """Stop admission and wait for this server's HTTP workers; no backup claim."""
        if getattr(self._request_thread, "active", False):
            raise RuntimeError("an HTTP worker cannot drain itself")
        duration = self._bounded_timeout(self.drain_timeout if timeout is None else timeout)
        self.begin_draining()
        with self._request_state:
            if not self._request_state.wait_for(lambda: self._active_requests == 0, timeout=duration):
                raise ServerDrainTimeout("active HTTP work remains; storage was not closed")
        return {"quiesced": True, "active_http_requests": 0, "scope": "this-server-only"}

    def server_close(self) -> None:
        if getattr(self._request_thread, "active", False):
            raise RuntimeError("an HTTP worker cannot close its own server")
        with self._close_lock:
            self.begin_draining()
            super().server_close()
            self.drain()
            if self.app is not None and not self._application_closed:
                self.app.close()
                self._application_closed = True


def _shutdown_handler(server: ThreadedHTTPServer, requested: threading.Event):
    def handle(signum, frame):
        if requested.is_set():
            return
        requested.set()
        # Do not raise asynchronously inside request/thread registration.
        # service_actions leaves the accept loop at its next safe boundary.
        server.request_shutdown()
    return handle


def _nvidia_configured() -> bool:
    """Nur Config-Status, niemals der Schluessel selbst."""
    try:
        select_nvidia_key()
    except DispatchDenied:
        return False
    return True


class Handler(BaseHTTPRequestHandler):
    server_version = "TankAI"
    sys_version = ""
    timeout = 15

    def handle_one_request(self) -> None:
        self._tankai_request_id = secrets.token_hex(12)
        super().handle_one_request()

    def _reject_if_draining(self) -> bool:
        if not self.server.draining:
            return False
        self.close_connection = True
        self.connection.sendall(_draining_response(head=self.command == "HEAD"))
        return True

    @property
    def app(self) -> AppContext:
        return self.server.app  # type: ignore[attr-defined]

    @property
    def request_id(self) -> str:
        """Return one opaque server-generated correlation ID for this request."""

        request_id = getattr(self, "_tankai_request_id", None)
        if request_id is None:
            request_id = secrets.token_hex(12)
            self._tankai_request_id = request_id
        return request_id

    def log_message(self, fmt, *args):
        if urlsplit(getattr(self, "path", "")).path == "/api/connections/google/callback":
            return  # Never write OAuth authorization codes into request logs.
        print(
            f"[web] request_id={self.request_id} "
            f"{self.address_string()} {fmt % args}"
        )

    def send_error(
        self,
        code: int,
        message: str | None = None,
        explain: str | None = None,
    ) -> None:
        if (
            code == HTTPStatus.NOT_IMPLEMENTED
            and message is not None
            and message.startswith("Unsupported method")
        ):
            headers = {"Allow": _ALLOWED_HTTP_METHODS}
            if urlsplit(self.path).path.startswith("/api/v1/"):
                self._agent_error(
                    "method_not_allowed",
                    "Methode nicht erlaubt",
                    HTTPStatus.METHOD_NOT_ALLOWED,
                    headers=headers,
                    suppress_body=self.command == "HEAD",
                )
            else:
                self._json(
                    {"error": "Methode nicht erlaubt"},
                    HTTPStatus.METHOD_NOT_ALLOWED,
                    headers=headers,
                    suppress_body=self.command == "HEAD",
                )
            return
        # Parser errors must not reflect request lines, versions or header values.
        # Parsing may fail before HTTP/1.x is assigned (e.g. an invalid version).
        if self.request_version == "HTTP/0.9":
            self.request_version = "HTTP/1.0"
        self.close_connection = True
        self._json(
            {"error": "HTTP-Anfrage abgewiesen"},
            code,
            headers={"Connection": "close"},
            suppress_body=self.command == "HEAD",
        )

    def _security_headers(
        self,
        *,
        cache_control: str = "no-store",
        content_nonce: str | None = None,
    ) -> None:
        self.send_header("X-Request-ID", self.request_id)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "no-referrer")
        for name, value in _CROSS_ORIGIN_SECURITY_HEADERS:
            self.send_header(name, value)
        if self.app.cookie_secure:
            self.send_header(
                "Strict-Transport-Security",
                f"max-age={self.app.hsts_seconds}",
            )
        self.send_header("Cache-Control", cache_control)
        self.send_header("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        inline_policy = (
            f"'nonce-{content_nonce}'" if content_nonce is not None else "'none'"
        )
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; base-uri 'none'; object-src 'none'; "
            f"script-src {inline_policy}; style-src {inline_policy}; "
            "connect-src 'self'; frame-ancestors 'none'; form-action 'self'",
        )

    def _json(
        self,
        obj: object,
        code: int = 200,
        *,
        set_cookie: str | None = None,
        headers: dict[str, str] | None = None,
        suppress_body: bool = False,
    ) -> None:
        if self.command == "POST" and self.app.auth_state is not None:
            try:
                self.app.auth_state.save(self.app.auth)
            except Exception:
                # Never acknowledge a login, logout, or account mutation until
                # the account/session database is durably committed.
                print(f"[web] auth persistence unavailable request_id={self.request_id}")
                obj, code, set_cookie, headers = {"error": "Kontospeicher vorübergehend nicht verfügbar"}, 503, None, None
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        if set_cookie:
            self.send_header("Set-Cookie", set_cookie)
        for name, value in (headers or {}).items():
            self.send_header(name, value)
        self._security_headers()
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if not suppress_body:
            self.wfile.write(body)

    @staticmethod
    def _public_etag(obj: object) -> str:
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        return f'"{hashlib.sha256(body).hexdigest()}"'

    @staticmethod
    def _if_none_match_matches(header: str, etag: str) -> bool:
        if not header or len(header) > 4096:
            return False
        expected = etag.removeprefix("W/")
        return any(
            candidate == "*" or candidate.removeprefix("W/") == expected
            for candidate in (part.strip() for part in header.split(","))
        )

    def _conditional_json(self, obj: object) -> None:
        etag = self._public_etag(obj)
        if self._if_none_match_matches(
            self.headers.get("If-None-Match", ""), etag
        ):
            self.send_response(304)
            self.send_header("ETag", etag)
            self._security_headers()
            self.end_headers()
            return
        self._json(obj, headers={"ETag": etag})

    def _internal_error(self, operation: str) -> None:
        print(
            f"[web] interner Fehler operation={operation} "
            f"request_id={self.request_id}"
        )
        traceback.print_exc()
        self._json(
            {"error": f"Interner Serverfehler. Referenz: {self.request_id}"},
            500,
        )

    def _runtime_unavailable(self) -> None:
        self._json({"error": "Arbeitsräume sind vorübergehend ausgelastet. Bitte erneut versuchen."},
                   503, headers={"Retry-After": "1"})

    def _agent_error(
        self,
        code: str,
        message: str,
        status: int,
        *,
        headers: dict[str, str] | None = None,
        retryable: bool = False,
        retry_after_seconds: int | None = None,
        suppress_body: bool = False,
    ) -> None:
        """Return a stable external error code while retaining the legacy message."""

        if code not in _EXTERNAL_ERROR_CODES:
            raise ValueError("Ungültiger externer Fehlercode")
        retry_after = (
            None
            if retry_after_seconds is None
            else max(1, min(int(retry_after_seconds), 86400))
        )
        response_headers = dict(headers or {})
        if retry_after is not None:
            response_headers["Retry-After"] = str(retry_after)
        self._json(
            {
                "error": message,
                "error_code": code,
                "error_contract_version": _EXTERNAL_ERROR_CONTRACT_VERSION,
                "retryable": bool(retryable),
                "retry_after_seconds": retry_after,
            },
            status,
            headers=response_headers,
            suppress_body=suppress_body,
        )

    def _read_json(
        self,
        *,
        max_bytes: int = 200_000,
        external_agent: bool = False,
    ) -> dict[str, Any] | None:
        def reject(message: str, status: int) -> None:
            if external_agent:
                self._agent_error("invalid_request_body", message, status)
            else:
                self._json({"error": message}, status)

        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            reject("Ungültige Content-Length", 400)
            return None
        if length <= 0:
            reject("Leerer Request", 400)
            return None
        if length > max_bytes:
            reject("Payload zu groß", 413)
            return None
        try:
            raw = self.rfile.read(length)
            value = json.loads(raw.decode("utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            reject("Ungültiges JSON", 400)
            return None
        if not isinstance(value, dict):
            reject("JSON-Objekt erwartet", 400)
            return None
        return value

    def _session_token(self) -> str:
        header = self.headers.get("Cookie", "")
        jar = cookies.SimpleCookie()
        try:
            jar.load(header)
        except cookies.CookieError:
            return ""
        morsel = jar.get(_SESSION_COOKIE)
        return morsel.value if morsel else ""

    def _local_context(self) -> AuthContext:
        from datetime import datetime, timedelta, timezone
        return AuthContext(
            session_id="local-development",
            user_id="local-development",
            email="local@localhost",
            display_name="Local Development",
            tenant_id=_LOCAL_TENANT_ID,
            workspace_id=_LOCAL_WORKSPACE_ID,
            workspace_name="Lokal",
            role="owner",
            csrf_token="local-csrf",
            expires_at=datetime.now(timezone.utc) + timedelta(days=1),
        )

    def _auth_context(self, *, required: bool = True) -> AuthContext | None:
        if self.app.auth_mode == "disabled":
            return self._local_context()
        context = self.app.auth.resolve_session(self._session_token())
        if context is None and required:
            self._json({"error": "Nicht angemeldet"}, 401)
        return context

    def _require_csrf(self, context: AuthContext) -> bool:
        if self.app.auth_mode == "disabled":
            return True
        supplied = self.headers.get("X-CSRF-Token", "")
        if self.app.auth.verify_csrf(context, supplied):
            return True
        self._json({"error": "Ungültiger CSRF-Token"}, 403)
        return False

    def _session_cookie(self, token: str, max_age: int) -> str:
        parts = [f"{_SESSION_COOKIE}={token}", "Path=/", "HttpOnly", "SameSite=Strict", f"Max-Age={max_age}"]
        if self.app.cookie_secure:
            parts.append("Secure")
        return "; ".join(parts)

    def _me_payload(self, context: AuthContext) -> dict[str, Any]:
        if self.app.auth_mode == "disabled":
            workspaces = [{"id": context.workspace_id, "tenant_id": context.tenant_id, "name": context.workspace_name, "slug": "local", "role": context.role}]
        else:
            workspaces = [vars(item) for item in self.app.auth.list_workspaces(context.user_id)]
        return {
            "user": {"id": context.user_id, "email": context.email, "display_name": context.display_name},
            "tenant": {"id": context.tenant_id},
            "workspace": {"id": context.workspace_id, "name": context.workspace_name, "role": context.role},
            "workspaces": workspaces,
            "csrf_token": context.csrf_token,
            "session_expires_at": context.expires_at.isoformat(),
            **({"file_jobs_enabled": True} if self.app.file_jobs is not None else {}),
        }

    @staticmethod
    def _development_job_payload(job) -> dict[str, Any]:
        return {
            "job_id": job.job_id,
            "repository_id": job.repository_id,
            "state": job.state.value,
            "priority": job.priority,
            "image": job.image,
            "memory_mb": job.memory_mb,
            "cpus": job.cpus,
            "pids_limit": job.pids_limit,
            "runtime_seconds": job.runtime_seconds,
            "attempts": job.attempts,
            "max_attempts": job.max_attempts,
            "created_at": job.created_at.isoformat(),
            "available_at": job.available_at.isoformat(),
            "started_at": job.started_at.isoformat() if job.started_at else None,
            "finished_at": job.finished_at.isoformat() if job.finished_at else None,
            "error": job.error,
        }

    @classmethod
    def _external_job_payload(cls, job) -> dict[str, Any]:
        payload = cls._development_job_payload(job)
        payload["terminal"] = job.state.value in _EXTERNAL_JOB_TERMINAL_STATES
        payload["error"] = "Development job failed" if job.error else ""
        payload["error_details_available"] = bool(job.error)
        receipt: dict[str, Any] | None = None
        if isinstance(job.result, dict) and isinstance(job.result.get("run"), dict):
            run = job.result["run"]
            candidate = {
                "version": 1,
                **{
                    key: run[key]
                    for key in ExternalAgentResultReceipt.model_fields
                    if key != "version" and key in run
                },
            }
            try:
                receipt = ExternalAgentResultReceipt.model_validate(
                    candidate
                ).model_dump(mode="json", exclude_none=True)
            except PydanticValidationError:
                receipt = None
        payload["result_available"] = job.result is not None
        payload["result_receipt"] = receipt
        return payload

    @staticmethod
    def _namespace_agent_pipeline(
        context: AgentAuthContext,
        idempotency_key: str,
        pipeline: WorkerPipelineJob,
    ) -> WorkerPipelineJob:
        """Replace untrusted agent identities with a stable per-job namespace."""
        key_digest = hashlib.sha256(idempotency_key.encode("utf-8")).hexdigest()[:12]
        namespace = f"EXT_{context.agent_id.replace('-', '')[:12]}_{key_digest}"
        payload = pipeline.model_dump(mode="python")
        payload["worker"]["agent_id"] = f"{namespace}_WORKER"
        payload["gates"]["reviewer_agent_id"] = f"{namespace}_REVIEWER"
        payload["gates"]["qa_agent_id"] = f"{namespace}_QA"
        if payload["gates"].get("security_agent_id") is not None:
            payload["gates"]["security_agent_id"] = f"{namespace}_SECURITY"
        return WorkerPipelineJob.model_validate(payload)

    @staticmethod
    def _service_agent_payload(agent) -> dict[str, Any]:
        return {
            "agent_id": agent.agent_id,
            "name": agent.name,
            "description": agent.description,
            "workspace_id": agent.workspace_id,
            "owner_user_id": agent.owner_user_id,
            "active": agent.is_active,
            "created_at": agent.created_at.isoformat(),
            "updated_at": agent.updated_at.isoformat(),
        }

    @staticmethod
    def _agent_token_info_payload(token) -> dict[str, Any]:
        return {
            "token_id": token.token_id,
            "token_prefix": token.token_prefix,
            "label": token.label,
            "scopes": list(token.scopes),
            "repository_ids": list(token.repository_ids),
            "created_at": token.created_at.isoformat(),
            "expires_at": token.expires_at.isoformat(),
            "last_used_at": token.last_used_at.isoformat() if token.last_used_at else None,
            "revoked_at": token.revoked_at.isoformat() if token.revoked_at else None,
        }

    def _agent_context(self, *, scope: str | None = None) -> AgentAuthContext | None:
        authorization = self.headers.get("Authorization", "")
        scheme, separator, token = authorization.partition(" ")
        if (
            not separator
            or scheme.casefold() != "bearer"
            or not token
            or token.strip() != token
        ):
            self._agent_error(
                "bearer_token_required",
                "Gültiger Bearer-Token erforderlich",
                401,
                headers={"WWW-Authenticate": 'Bearer realm="TankAICore External Agent API"'},
            )
            return None
        context = self.app.auth.resolve_agent_token(token)
        if context is None:
            self._agent_error(
                "invalid_agent_token",
                "Agenten-Token ist ungültig, abgelaufen oder widerrufen",
                401,
                headers={"WWW-Authenticate": 'Bearer realm="TankAICore External Agent API"'},
            )
            return None
        if scope is not None and not context.has_scope(scope):
            self._agent_error("missing_scope", f"Agenten-Scope fehlt: {scope}", 403)
            return None
        return context

    def _audit_agent(
        self,
        context: AgentAuthContext,
        event_type: str,
        *,
        success: bool,
        details: dict[str, Any] | None = None,
    ) -> None:
        payload = {"agent_id": context.agent_id, "token_id": context.token_id}
        payload.update(details or {})
        self.app.auth.audit(
            event_type,
            user_id=context.owner_user_id,
            workspace_id=context.workspace_id,
            success=success,
            details=json.dumps(payload, ensure_ascii=False, separators=(",", ":")),
        )

    def _agent_job(self, context: AgentAuthContext, job_id: str):
        if not self.app.auth.agent_can_access_job(
            agent_id=context.agent_id, job_id=job_id
        ):
            raise PermissionError("Auftrag nicht gefunden oder nicht für diesen Agenten freigegeben")
        queue = self.app.job_queue
        if queue is None:
            raise QueueError("Development-Queue ist deaktiviert")
        return queue.get_job(
            actor_user_id=context.owner_user_id,
            workspace_id=context.workspace_id,
            job_id=job_id,
        )

    def _require_job_queue(
        self, *, external_agent: bool = False
    ) -> DevelopmentJobQueue | None:
        if self.app.job_queue is None:
            if external_agent:
                self._agent_error(
                    "development_queue_unavailable",
                    "Development-Queue ist deaktiviert",
                    404,
                )
            else:
                self._json({"error": "Development-Queue ist deaktiviert"}, 404)
            return None
        return self.app.job_queue

    def do_GET(self) -> None:
        if self._reject_if_draining():
            return
        path = urlsplit(self.path).path
        if path == "/files" or path.startswith("/api/file-jobs"):
            context = self._auth_context()
            if context is not None:
                self._file_job_get(path, context)
            return
        if path == _CHAT_SCRIPT_PATH:
            self.send_response(200)
            self.send_header("Content-Type", "text/javascript; charset=utf-8")
            self._security_headers()
            self.send_header("Content-Length", str(len(_CHAT_SCRIPT)))
            self.end_headers()
            self.wfile.write(_CHAT_SCRIPT)
            return
        brand_asset = _BRAND_ASSETS.get(path)
        if brand_asset is not None:
            content_type, body = brand_asset
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self._security_headers(cache_control="public, max-age=86400")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if path in ("/", "/index.html"):
            csp_nonce = secrets.token_urlsafe(18)
            body = _render_html(csp_nonce).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self._security_headers(content_nonce=csp_nonce)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if path.startswith("/api/v1/"):
            self._do_agent_get(path)
            return
        if path == "/api/health":
            context = self._auth_context(required=False)
            payload: dict[str, Any] = {
                "ok": True,
                "version": __version__,
                "auth_mode": self.app.auth_mode,
                "auth_required": self.app.auth_mode != "disabled",
                "registration_enabled": self.app.allow_registration,
                "production_ready": False,
                "development_queue_enabled": self.app.job_queue is not None,
                "live_model_requests_require_budget": True,
                "monetary_admission_configured": self.app.owner_pilot is not None,
                # Oeffentlich lesbar, nicht sensibel: zeigt, ob der optionale
                # NVIDIA-Testchat konfiguriert ist, ohne den Schluessel zu nennen.
                "nvidia_chat_configured": _nvidia_configured(),
                # Oeffentlich lesbar, nicht sensibel: erlaubt die Pruefung, ob
                # der kostenlose Live-Chat aktiv ist, ohne Auth oder Key.
                "free_route_enabled": self.app.free_route_enabled,
            }
            if context is not None:
                try:
                    with self.app.runtimes.acquire(tenant_id=context.tenant_id, workspace_id=context.workspace_id) as runtime:
                        tank = runtime.tank
                        main_sim = bool(tank.llm.is_simulation)
                        critic_sim = bool(tank.critic_llm.is_simulation)
                        mode = "simulation" if main_sim and critic_sim else "mixed" if (main_sim or critic_sim) else "live"
                        web_status = tank.tools.web_research_status()
                        direct_chat_ready = False
                        if not main_sim and self.app.owner_pilot is not None:
                            try:
                                self.app.owner_pilot.authorize(context, self.app.auth)
                            except (OwnerPilotForbidden, DispatchDenied):
                                pass
                            else:
                                direct_chat_ready = True
                        elif not main_sim and self.app.free_route_enabled and type(tank.llm.delegate) is OpenRouterFreeLLM:
                            try:
                                self.app.authorize_openrouter_free(context)
                            except FreeRouterForbidden:
                                pass
                            else:
                                direct_chat_ready = True
                        nvidia_ready = False
                        if direct_chat_ready and self.app.free_route_enabled and self.app.owner_pilot is None and self.app.auth_state is not None:
                            try:
                                select_nvidia_key()
                            except DispatchDenied:
                                pass
                            else:
                                nvidia_ready = True
                        if nvidia_ready:
                            payload["nvidia_chat_models"] = nvidia_free_chat_catalog()
                        payload.update({
                            "nvidia_chat_available": nvidia_ready,
                            "free_route_admission_configured": self.app.free_route_enabled,
                            "user": context.email,
                            "workspace": context.workspace_name,
                            "workspace_id": context.workspace_id,
                            "llm": tank.main_llm_identity,
                            "critic_llm": tank.critic_llm_identity,
                            "critic_independent": tank.critic_independent,
                            "web_research": web_status,
                            "execution_mode": mode,
                            "live_provider": mode == "live",
                            "direct_chat_available": direct_chat_ready,
                            "verification_ready": (mode == "live" and self.app.owner_pilot is not None
                                                   and tank.critic_independent and web_status != "disabled"),
                            "tenant_isolation": True,
                            "ltm": tank.ltm.summary() if tank.ltm else "",
                        })
                except WorkspaceRuntimeUnavailable:
                    self._runtime_unavailable()
                    return
                except Exception:
                    self._internal_error("health")
                    return
            self._json(payload)
            return
        if path == "/api/connections/google/callback":
            # The main session cookie stays SameSite=Strict. The landing page
            # obtains CSRF on a same-origin fetch, then submits the one-time code.
            nonce = secrets.token_urlsafe(18)
            body = ("""<!doctype html><html lang="de"><meta charset="utf-8">
<title>TankAI Google-Verbindung</title><p id="status">Google-Freigabe wird geprüft …</p>
<a href="/">Zurück zu TankAI</a><script nonce="__OAUTH_NONCE__">
(async()=>{
const p=new URLSearchParams(location.search), state=p.get('state'), code=p.get('code');
history.replaceState(null,'',location.pathname);
try {
if(!state||!code)throw new Error();
const me=await fetch('/api/auth/me',{credentials:'same-origin',cache:'no-store'});
if(!me.ok)throw new Error();
const session=await me.json();
if(!session.csrf_token)throw new Error();
const result=await fetch('/api/connections/google/finish',{method:'POST',credentials:'same-origin',
headers:{'Content-Type':'application/json','X-CSRF-Token':session.csrf_token},
body:JSON.stringify({state,code})});
if(!result.ok)throw new Error();
location.replace('/?connection=google');
}catch(e){document.getElementById('status').textContent='Freigabe nicht abgeschlossen. Zurück zu TankAI.';}
})();
</script></html>""".replace("__OAUTH_NONCE__", nonce)).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self._security_headers(content_nonce=nonce)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if path == "/api/connections":
            context = self._auth_context()
            if context is not None:
                allowed = self.app.auth_mode == "session" and context.role == "owner"
                self._json({"github": connections.status(context) if allowed else {"status": "unavailable"},
                            "google_drive": google_connection.status(context) if allowed else {"status": "unavailable"},
                            "gmail": google_connection.status(context, "gmail") if allowed else {"status": "unavailable"},
                            "calendar": google_connection.status(context, "calendar") if allowed else {"status": "unavailable"},
                            "cloudflare": cloudflare_connection.status(context) if allowed else {"status": "unavailable"},
                            "notion": notion_connection.status(context) if allowed else {"status": "unavailable"},
                            "dropbox": dropbox_connection.status(context) if allowed else {"status": "unavailable"},
                            "onedrive": onedrive_connection.status(context) if allowed else {"status": "unavailable"},
                            "slack": slack_connection.status(context) if allowed else {"status": "unavailable"},
                            "outlook": outlook_connection.status(context) if allowed else {"status": "unavailable"},
                            "mcp": mcp_connection.status(context) if allowed else {"status": "unavailable"}})
            return
        if path == "/api/skills/document":
            context = self._auth_context()
            if not context:
                return
            if self.app.auth_mode != "session":
                self._json({"error": "Skills benötigen eine Anmeldung"}, 403)
                return
            query = parse_qs(urlsplit(self.path).query)
            if set(query) != {"id"} or len(query["id"]) != 1:
                self._json({"error": "Ungültige Skill-ID"}, 400)
                return
            try:
                from tankai.web.skill_store import document
                with self.app.runtimes.acquire(tenant_id=context.tenant_id, workspace_id=context.workspace_id) as runtime:
                    self._json({"workspace_id": context.workspace_id, **document(runtime.root, context.user_id, query["id"][0])})
            except PermissionError as exc:
                self._json({"error": str(exc)}, 403)
            except ValueError as exc:
                self._json({"error": str(exc)}, 400)
            except WorkspaceRuntimeUnavailable:
                self._runtime_unavailable()
            except Exception:
                self._internal_error("skill_document")
            return
        if path == "/api/skills":
            context = self._auth_context()
            if not context:
                return
            if self.app.auth_mode != "session":
                self._json({"error": "Skills benötigen eine Anmeldung"}, 403)
                return
            try:
                from tankai.web.skill_store import catalog
                with self.app.runtimes.acquire(tenant_id=context.tenant_id, workspace_id=context.workspace_id) as runtime:
                    self._json({"workspace_id": context.workspace_id, "skills": catalog(runtime.root, context.user_id)})
            except WorkspaceRuntimeUnavailable:
                self._runtime_unavailable()
            except Exception:
                self._internal_error("skills")
            return
        if path == "/api/auth/me":
            context = self._auth_context()
            if context:
                self._json(self._me_payload(context))
            return
        if path == "/api/pilot/preflight":
            context = self._auth_context()
            if not context:
                return
            if self.app.auth_mode != "session":
                self._json({"error": "Die Pilotprüfung benötigt eine aktuelle Anmeldung"}, 403)
                return
            pilot = self.app.owner_pilot
            if pilot is None:
                if context.role != "owner":
                    self._json({"error": "Die Pilotprüfung benötigt Besitzerzugang"}, 403)
                    return
                self._json({"configured": False, "admission_checks_passed": False,
                            "blockers": ["owner_pilot_not_configured"],
                            "dispatch_authorized": False, "production_ready": False})
                return
            try:
                pilot.authorize_identity(context, self.app.auth)
                with self.app.runtimes.acquire(tenant_id=context.tenant_id, workspace_id=context.workspace_id) as runtime:
                    result = pilot.preflight(context, self.app.auth, runtime.tank)
                self._json(result)
            except OwnerPilotForbidden:
                self._json({"error": "Die Pilotprüfung ist für diesen Zugang nicht freigegeben"}, 403)
            except (BudgetStateError, DispatchDenied, PricingError, WorkspaceRuntimeUnavailable):
                self._json({"configured": True, "admission_checks_passed": False,
                            "blockers": ["pilot_state_unavailable"],
                            "dispatch_authorized": False, "production_ready": False}, 503)
            except Exception:
                self._internal_error("pilot_preflight")
            return
        if path == "/api/workspaces":
            context = self._auth_context()
            if not context:
                return
            self._json({"workspaces": self._me_payload(context)["workspaces"]})
            return
        if path == "/api/agents":
            context = self._auth_context()
            if not context:
                return
            if self.app.auth_mode == "disabled":
                self._json({"error": "KI-Agenten benötigen serverseitige Authentifizierung"}, 409)
                return
            try:
                agents = self.app.auth.list_service_agents(actor=context)
                self._json(
                    {"agents": [self._service_agent_payload(agent) for agent in agents]}
                )
            except PermissionError as exc:
                self._json({"error": str(exc)}, 403)
            return
        match = re.fullmatch(r"/api/agents/([0-9a-fA-F-]{36})/tokens", path)
        if match:
            context = self._auth_context()
            if not context:
                return
            try:
                UUID(match.group(1))
                tokens = self.app.auth.list_agent_tokens(
                    actor=context, agent_id=match.group(1)
                )
                self._json(
                    {"tokens": [self._agent_token_info_payload(token) for token in tokens]}
                )
            except PermissionError as exc:
                self._json({"error": str(exc)}, 403)
            except ValueError as exc:
                self._json({"error": str(exc)}, 404)
            return
        if path == "/api/dev/repositories":
            context = self._auth_context()
            if not context:
                return
            queue = self._require_job_queue()
            if queue is None:
                return
            try:
                repositories = queue.list_repositories(
                    actor_user_id=context.user_id, workspace_id=context.workspace_id
                )
                self._json({"repositories": [
                    {"repository_id": item.repository_id, "name": item.name, "enabled": item.enabled}
                    for item in repositories
                ]})
            except (PermissionError, QueueError, ValueError) as exc:
                self._json({"error": str(exc)}, 403)
            return
        if path == "/api/dev/jobs":
            context = self._auth_context()
            if not context:
                return
            queue = self._require_job_queue()
            if queue is None:
                return
            try:
                jobs = queue.list_jobs(
                    actor_user_id=context.user_id, workspace_id=context.workspace_id, limit=100
                )
                self._json({"jobs": [self._development_job_payload(item) for item in jobs]})
            except (PermissionError, QueueError, ValueError) as exc:
                self._json({"error": str(exc)}, 403)
            return
        if path == "/api/history":
            context = self._auth_context()
            if not context:
                return
            try:
                with self.app.runtimes.acquire(tenant_id=context.tenant_id, workspace_id=context.workspace_id) as runtime:
                    history = runtime.history.list_recent(20)
                self._json(history)
            except WorkspaceRuntimeUnavailable:
                self._runtime_unavailable()
            except Exception:
                self._internal_error("history")
            return
        self._json({"error": "Nicht gefunden"}, 404)

    def do_POST(self) -> None:
        if self._reject_if_draining():
            return
        path = urlsplit(self.path).path
        if path.startswith("/api/v1/"):
            self._do_agent_post(path)
            return
        if path in ("/api/auth/login", "/api/auth/register"):
            content_types = self.headers.get_all("Content-Type", [])
            if len(content_types) != 1 or content_types[0].split(";", 1)[0].strip().lower() != "application/json":
                self._json({"error": "Content-Type application/json erforderlich"}, 415)
                return
            fetch_sites = self.headers.get_all("Sec-Fetch-Site", [])
            if len(fetch_sites) > 1 or any(value.strip().lower() == "cross-site" for value in fetch_sites):
                self._json({"error": "Seitenübergreifende Authentifizierung nicht erlaubt"}, 403)
                return
        if path == "/api/auth/login":
            self._login()
            return
        if path == "/api/auth/register":
            self._register()
            return

        context = self._auth_context()
        if not context:
            return
        if not self._require_csrf(context):
            return
        if path.startswith("/api/file-jobs"):
            self._file_job_post(path, context)
            return
        if path in ("/api/connections/github/start", "/api/connections/github/finish", "/api/connections/github/disconnect", "/api/connections/github/repositories"):
            if self.app.auth_mode != "session" or context.role != "owner":
                self._json({"error": "Verbindungen benötigen eine Besitzer-Sitzung"}, 403)
                return
            data = self._read_json(max_bytes=1024)
            if data is None:
                return
            if data:
                self._json({"error": "Keine zusätzlichen Verbindungsparameter erlaubt"}, 400)
                return
            try:
                operation = {"start": connections.start, "finish": connections.finish, "disconnect": connections.disconnect, "repositories": connections.repositories}[path.rsplit("/", 1)[-1]]
                self._json({"github": operation(context)})
            except connections.ConnectionError as exc:
                self._json({"error": str(exc)}, 409)
            return
        if path in ("/api/connections/google/start", "/api/connections/google/disconnect", "/api/connections/google/files", "/api/connections/google/finish"):
            if self.app.auth_mode != "session" or context.role != "owner":
                self._json({"error": "Verbindungen benötigen eine Besitzer-Sitzung"}, 403)
                return
            data = self._read_json(max_bytes=4096)
            if data is None:
                return
            if path.endswith("/finish"):
                if set(data) != {"state", "code"}:
                    self._json({"error": "Ungültige Freigabe"}, 400)
                    return
                try:
                    self._json({"google_drive": google_connection.finish(context, state=data["state"], code=data["code"])})
                except connections.ConnectionError as exc:
                    self._json({"error": str(exc)}, 409)
                return
            if data:
                self._json({"error": "Keine zusätzlichen Verbindungsparameter erlaubt"}, 400)
                return
            try:
                operation = {"start": google_connection.start, "disconnect": google_connection.disconnect, "files": google_connection.files}[path.rsplit("/", 1)[-1]]
                self._json({"google_drive": operation(context)})
            except connections.ConnectionError as exc:
                self._json({"error": str(exc)}, 409)
            return
        if path in ("/api/connections/gmail/start", "/api/connections/gmail/disconnect", "/api/connections/gmail/messages"):
            if self.app.auth_mode != "session" or context.role != "owner":
                self._json({"error": "Verbindungen benötigen eine Besitzer-Sitzung"}, 403)
                return
            data = self._read_json(max_bytes=1024)
            if data is None:
                return
            if data:
                self._json({"error": "Keine zusätzlichen Verbindungsparameter erlaubt"}, 400)
                return
            try:
                operations = {"start": lambda ctx: google_connection.start(ctx, "gmail"),
                              "disconnect": lambda ctx: google_connection.disconnect(ctx, service="gmail"),
                              "messages": google_connection.messages}
                self._json({"gmail": operations[path.rsplit("/", 1)[-1]](context)})
            except connections.ConnectionError as exc:
                self._json({"error": str(exc)}, 409)
            return
        if path in ("/api/connections/calendar/start", "/api/connections/calendar/disconnect", "/api/connections/calendar/events"):
            if self.app.auth_mode != "session" or context.role != "owner":
                self._json({"error": "Verbindungen benötigen eine Besitzer-Sitzung"}, 403)
                return
            data = self._read_json(max_bytes=1024)
            if data is None:
                return
            if data:
                self._json({"error": "Keine zusätzlichen Verbindungsparameter erlaubt"}, 400)
                return
            try:
                operations = {"start": lambda ctx: google_connection.start(ctx, "calendar"),
                              "disconnect": lambda ctx: google_connection.disconnect(ctx, service="calendar"),
                              "events": google_connection.events}
                self._json({"calendar": operations[path.rsplit("/", 1)[-1]](context)})
            except connections.ConnectionError as exc:
                self._json({"error": str(exc)}, 409)
            return
        if path in ("/api/connections/cloudflare/start", "/api/connections/cloudflare/disconnect", "/api/connections/cloudflare/workers"):
            if self.app.auth_mode != "session" or context.role != "owner":
                self._json({"error": "Verbindungen benötigen eine Besitzer-Sitzung"}, 403)
                return
            data = self._read_json(max_bytes=1024)
            if data is None:
                return
            if data:
                self._json({"error": "Keine zusätzlichen Verbindungsparameter erlaubt"}, 400)
                return
            try:
                operations = {"start": cloudflare_connection.start,
                              "disconnect": cloudflare_connection.disconnect,
                              "workers": cloudflare_connection.workers}
                self._json({"cloudflare": operations[path.rsplit("/", 1)[-1]](context)})
            except connections.ConnectionError as exc:
                self._json({"error": str(exc)}, 409)
            return
        if path in ("/api/connections/notion/start", "/api/connections/notion/disconnect", "/api/connections/notion/pages"):
            if self.app.auth_mode != "session" or context.role != "owner":
                self._json({"error": "Verbindungen benötigen eine Besitzer-Sitzung"}, 403)
                return
            data = self._read_json(max_bytes=1024)
            if data is None:
                return
            if data:
                self._json({"error": "Keine zusätzlichen Verbindungsparameter erlaubt"}, 400)
                return
            try:
                operations = {"start": notion_connection.start,
                              "disconnect": notion_connection.disconnect,
                              "pages": notion_connection.pages}
                self._json({"notion": operations[path.rsplit("/", 1)[-1]](context)})
            except connections.ConnectionError as exc:
                self._json({"error": str(exc)}, 409)
            return
        if path in ("/api/connections/dropbox/start", "/api/connections/dropbox/disconnect", "/api/connections/dropbox/files"):
            if self.app.auth_mode != "session" or context.role != "owner":
                self._json({"error": "Verbindungen benötigen eine Besitzer-Sitzung"}, 403)
                return
            data = self._read_json(max_bytes=1024)
            if data is None:
                return
            if data:
                self._json({"error": "Keine zusätzlichen Verbindungsparameter erlaubt"}, 400)
                return
            try:
                operations = {"start": dropbox_connection.start,
                              "disconnect": dropbox_connection.disconnect,
                              "files": dropbox_connection.files}
                self._json({"dropbox": operations[path.rsplit("/", 1)[-1]](context)})
            except connections.ConnectionError as exc:
                self._json({"error": str(exc)}, 409)
            return
        if path in ("/api/connections/onedrive/start", "/api/connections/onedrive/disconnect", "/api/connections/onedrive/files"):
            if self.app.auth_mode != "session" or context.role != "owner":
                self._json({"error": "Verbindungen benötigen eine Besitzer-Sitzung"}, 403)
                return
            data = self._read_json(max_bytes=1024)
            if data is None:
                return
            if data:
                self._json({"error": "Keine zusätzlichen Verbindungsparameter erlaubt"}, 400)
                return
            try:
                operations = {"start": onedrive_connection.start,
                              "disconnect": onedrive_connection.disconnect,
                              "files": onedrive_connection.files}
                self._json({"onedrive": operations[path.rsplit("/", 1)[-1]](context)})
            except connections.ConnectionError as exc:
                self._json({"error": str(exc)}, 409)
            return
        if path in ("/api/connections/slack/start", "/api/connections/slack/disconnect", "/api/connections/slack/channels"):
            if self.app.auth_mode != "session" or context.role != "owner":
                self._json({"error": "Verbindungen benötigen eine Besitzer-Sitzung"}, 403)
                return
            data = self._read_json(max_bytes=1024)
            if data is None:
                return
            if data:
                self._json({"error": "Keine zusätzlichen Verbindungsparameter erlaubt"}, 400)
                return
            try:
                operations = {"start": slack_connection.start,
                              "disconnect": slack_connection.disconnect,
                              "channels": slack_connection.channels}
                self._json({"slack": operations[path.rsplit("/", 1)[-1]](context)})
            except connections.ConnectionError as exc:
                self._json({"error": str(exc)}, 409)
            return
        if path in ("/api/connections/outlook/start", "/api/connections/outlook/disconnect", "/api/connections/outlook/messages"):
            if self.app.auth_mode != "session" or context.role != "owner":
                self._json({"error": "Verbindungen benötigen eine Besitzer-Sitzung"}, 403)
                return
            data = self._read_json(max_bytes=1024)
            if data is None:
                return
            if data:
                self._json({"error": "Keine zusätzlichen Verbindungsparameter erlaubt"}, 400)
                return
            try:
                operations = {"start": outlook_connection.start,
                              "disconnect": outlook_connection.disconnect,
                              "messages": outlook_connection.messages}
                self._json({"outlook": operations[path.rsplit("/", 1)[-1]](context)})
            except connections.ConnectionError as exc:
                self._json({"error": str(exc)}, 409)
            return
        if path in ("/api/connections/mcp/start", "/api/connections/mcp/disconnect", "/api/connections/mcp/tools", "/api/connections/mcp/call"):
            if self.app.auth_mode != "session" or context.role != "owner":
                self._json({"error": "Verbindungen benötigen eine Besitzer-Sitzung"}, 403)
                return
            data = self._read_json(max_bytes=8192)
            if data is None:
                return
            try:
                if path.endswith("/call"):
                    if set(data) != {"name", "arguments", "confirmed"} or data["confirmed"] is not True:
                        raise connections.ConnectionError("MCP-Aufruf benötigt ausdrückliche Freigabe")
                    result = mcp_connection.call(context, name=data["name"], arguments=data["arguments"])
                else:
                    if data:
                        raise connections.ConnectionError("Keine zusätzlichen Verbindungsparameter erlaubt")
                    operation = {"start": mcp_connection.start, "disconnect": mcp_connection.disconnect,
                                 "tools": mcp_connection.tools}[path.rsplit("/", 1)[-1]]
                    result = operation(context)
                self._json({"mcp": result})
            except connections.ConnectionError as exc:
                self._json({"error": str(exc)}, 409)
            return
        if path == "/api/skills/workflow":
            if self.app.auth_mode != "session":
                self._json({"error": "Skills benötigen eine Anmeldung"}, 403)
                return
            data = self._read_json(max_bytes=64_000)
            if data is None:
                return
            try:
                from tankai.web.skill_store import run_retrieval_workflow
                with self.app.runtimes.acquire(tenant_id=context.tenant_id, workspace_id=context.workspace_id) as runtime:
                    self._json({"workspace_id": context.workspace_id, **run_retrieval_workflow(runtime.root, context.user_id, data)})
            except PermissionError as exc:
                self._json({"error": str(exc)}, 403)
            except ValueError as exc:
                self._json({"error": str(exc)}, 400)
            except WorkspaceRuntimeUnavailable:
                self._runtime_unavailable()
            except Exception:
                self._internal_error("skill_workflow")
            return
        if path == "/api/skills/run":
            if self.app.auth_mode != "session":
                self._json({"error": "Skills benötigen eine Anmeldung"}, 403)
                return
            data = self._read_json(max_bytes=64_000)
            if data is None:
                return
            if set(data) != {"skill_id", "payload"} or not isinstance(data["skill_id"], str):
                self._json({"error": "Ungültiger Skill-Auftrag"}, 400)
                return
            try:
                from tankai.web.skill_store import run_local
                with self.app.runtimes.acquire(tenant_id=context.tenant_id, workspace_id=context.workspace_id) as runtime:
                    self._json({"workspace_id": context.workspace_id, **run_local(runtime.root, context.user_id, data["skill_id"], data["payload"])})
            except PermissionError as exc:
                self._json({"error": str(exc)}, 403)
            except ValueError as exc:
                self._json({"error": str(exc)}, 400)
            except WorkspaceRuntimeUnavailable:
                self._runtime_unavailable()
            except Exception:
                self._internal_error("skill_run")
            return
        if path == "/api/skills":
            if self.app.auth_mode != "session":
                self._json({"error": "Skills benötigen eine Anmeldung"}, 403)
                return
            data = self._read_json(max_bytes=2000)
            if data is None:
                return
            if set(data) != {"skill_id", "action"} or not all(isinstance(v, str) for v in data.values()):
                self._json({"error": "Ungültiger Skill-Auftrag"}, 400)
                return
            try:
                from tankai.web.skill_store import change
                with self.app.runtimes.acquire(tenant_id=context.tenant_id, workspace_id=context.workspace_id) as runtime:
                    self._json({"workspace_id": context.workspace_id, "skills": change(runtime.root, context.user_id, data["skill_id"], data["action"])})
            except ValueError as exc:
                self._json({"error": str(exc)}, 400)
            except WorkspaceRuntimeUnavailable:
                self._runtime_unavailable()
            except Exception:
                self._internal_error("skills")
            return
        if path == "/api/auth/logout":
            mcp_connection.disconnect(context, all_workspaces=True)
            outlook_connection.disconnect(context, all_workspaces=True)
            slack_connection.disconnect(context, all_workspaces=True)
            onedrive_connection.disconnect(context, all_workspaces=True)
            dropbox_connection.disconnect(context, all_workspaces=True)
            notion_connection.disconnect(context, all_workspaces=True)
            cloudflare_connection.disconnect(context, all_workspaces=True)
            google_connection.disconnect(context, all_workspaces=True)
            connections.disconnect(context, all_workspaces=True)
            if self.app.auth_mode != "disabled":
                self.app.auth.revoke_session(context.session_id, user_id=context.user_id)
            self._json(
                {"ok": True},
                set_cookie=self._session_cookie("", 0),
                headers={"Clear-Site-Data": _LOGOUT_CLEAR_SITE_DATA},
            )
            return
        if path == "/api/workspaces/select":
            data = self._read_json(max_bytes=10_000)
            if data is None:
                return
            workspace_id = data.get("workspace_id")
            if not isinstance(workspace_id, str):
                self._json({"error": "workspace_id fehlt"}, 400)
                return
            try:
                UUID(workspace_id)
                if self.app.auth_mode == "disabled":
                    refreshed = context
                else:
                    refreshed = self.app.auth.select_workspace(context, workspace_id)
                self._json(self._me_payload(refreshed))
            except (ValueError, PermissionError) as exc:
                self._json({"error": str(exc)}, 403)
            return
        if path == "/api/workspaces":
            data = self._read_json(max_bytes=10_000)
            if data is None:
                return
            name = data.get("name")
            if not isinstance(name, str):
                self._json({"error": "name fehlt"}, 400)
                return
            if self.app.auth_mode == "disabled":
                self._json({"error": "Im lokalen Auth-Modus nicht verfügbar"}, 409)
                return
            try:
                workspace = self.app.auth.create_workspace(actor=context, name=name)
                self._json({"workspace": vars(workspace)}, 201)
            except PermissionError as exc:
                self._json({"error": str(exc)}, 403)
            except ValueError as exc:
                self._json({"error": str(exc)}, 400)
            return
        if path == "/api/agents":
            if self.app.auth_mode == "disabled":
                self._json({"error": "KI-Agenten benötigen serverseitige Authentifizierung"}, 409)
                return
            data = self._read_json(max_bytes=20_000)
            if data is None:
                return
            if set(data) - {"name", "description"}:
                self._json({"error": "Unbekannte Felder im Agentenauftrag"}, 400)
                return
            name = data.get("name")
            description = data.get("description", "")
            if not isinstance(name, str) or not isinstance(description, str):
                self._json({"error": "name und description müssen Text sein"}, 400)
                return
            try:
                agent = self.app.auth.create_service_agent(
                    actor=context, name=name, description=description
                )
                self._json({"agent": self._service_agent_payload(agent)}, 201)
            except PermissionError as exc:
                self._json({"error": str(exc)}, 403)
            except ValueError as exc:
                self._json({"error": str(exc)}, 400)
            return
        match = re.fullmatch(r"/api/agents/([0-9a-fA-F-]{36})/tokens", path)
        if match:
            queue = self._require_job_queue()
            if queue is None:
                return
            data = self._read_json(max_bytes=30_000)
            if data is None:
                return
            allowed_fields = {"scopes", "repository_ids", "expires_in_days", "label"}
            if set(data) - allowed_fields:
                self._json({"error": "Unbekannte Felder im Tokenauftrag"}, 400)
                return
            scopes = data.get("scopes")
            repository_ids = data.get("repository_ids")
            expires_in_days = data.get("expires_in_days", 30)
            label = data.get("label", "")
            if (
                not isinstance(scopes, list)
                or not isinstance(repository_ids, list)
                or not isinstance(label, str)
            ):
                self._json(
                    {"error": "scopes und repository_ids müssen Listen sein; label muss Text sein"},
                    400,
                )
                return
            try:
                UUID(match.group(1))
                visible = {
                    item.repository_id
                    for item in queue.list_repositories(
                        actor_user_id=context.user_id,
                        workspace_id=context.workspace_id,
                    )
                    if item.enabled
                }
                requested = {str(item).strip() for item in repository_ids}
                if not requested or not requested.issubset(visible):
                    raise PermissionError(
                        "Mindestens ein aktives Repository ist erforderlich und muss zum Workspace gehören"
                    )
                token = self.app.auth.create_agent_token(
                    actor=context,
                    agent_id=match.group(1),
                    scopes=scopes,
                    repository_ids=repository_ids,
                    expires_in_days=expires_in_days,
                    label=label,
                )
                self._json(
                    {
                        "token": {
                            "token_id": token.token_id,
                            "secret": token.token,
                            "token_prefix": token.token_prefix,
                            "scopes": list(token.scopes),
                            "repository_ids": list(token.repository_ids),
                            "created_at": token.created_at.isoformat(),
                            "expires_at": token.expires_at.isoformat(),
                            "shown_once": True,
                        }
                    },
                    201,
                )
            except PermissionError as exc:
                self._json({"error": str(exc)}, 403)
            except ValueError as exc:
                self._json({"error": str(exc)}, 400)
            return
        match = re.fullmatch(
            r"/api/agents/([0-9a-fA-F-]{36})/tokens/([0-9a-fA-F-]{36})/revoke",
            path,
        )
        if match:
            try:
                UUID(match.group(1))
                UUID(match.group(2))
                self.app.auth.revoke_agent_token(
                    actor=context, agent_id=match.group(1), token_id=match.group(2)
                )
                self._json({"ok": True})
            except PermissionError as exc:
                self._json({"error": str(exc)}, 403)
            except ValueError as exc:
                self._json({"error": str(exc)}, 404)
            return
        match = re.fullmatch(r"/api/agents/([0-9a-fA-F-]{36})/deactivate", path)
        if match:
            try:
                UUID(match.group(1))
                self.app.auth.deactivate_service_agent(
                    actor=context, agent_id=match.group(1)
                )
                self._json({"ok": True})
            except PermissionError as exc:
                self._json({"error": str(exc)}, 403)
            except ValueError as exc:
                self._json({"error": str(exc)}, 404)
            return
        if path == "/api/dev/jobs":
            queue = self._require_job_queue()
            if queue is None:
                return
            data = self._read_json(max_bytes=1_050_000)
            if data is None:
                return
            repository_id = data.get("repository_id")
            idempotency_key = data.get("idempotency_key")
            pipeline_raw = data.get("pipeline")
            priority = data.get("priority", 0)
            if not isinstance(repository_id, str) or not isinstance(idempotency_key, str) or not isinstance(pipeline_raw, dict):
                self._json({"error": "repository_id, idempotency_key und pipeline sind erforderlich"}, 400)
                return
            if not isinstance(priority, int) or isinstance(priority, bool):
                self._json({"error": "priority muss eine Ganzzahl sein"}, 400)
                return
            try:
                job = queue.enqueue(
                    actor_user_id=context.user_id,
                    workspace_id=context.workspace_id,
                    repository_id=repository_id,
                    pipeline=WorkerPipelineJob.model_validate(pipeline_raw),
                    idempotency_key=idempotency_key,
                    priority=priority,
                )
                self.app.auth.audit(
                    "development_job_enqueue",
                    user_id=context.user_id,
                    workspace_id=context.workspace_id,
                    success=True,
                    details=json.dumps({"job_id": job.job_id, "repository_id": repository_id}),
                )
                self._json({"job": self._development_job_payload(job)}, 202)
            except PermissionError as exc:
                self.app.auth.audit(
                    "development_job_enqueue", user_id=context.user_id,
                    workspace_id=context.workspace_id, success=False,
                    details='{"reason":"permission"}',
                )
                self._json({"error": str(exc)}, 403)
            except PydanticValidationError:
                self.app.auth.audit(
                    "development_job_enqueue", user_id=context.user_id,
                    workspace_id=context.workspace_id, success=False,
                    details='{"reason":"validation"}',
                )
                self._json({"error": "Ungültiger Worker-Auftrag"}, 400)
            except (QueueError, ValueError) as exc:
                self.app.auth.audit(
                    "development_job_enqueue", user_id=context.user_id,
                    workspace_id=context.workspace_id, success=False,
                    details='{"reason":"admission"}',
                )
                self._json({"error": str(exc)}, 400)
            return
        match = re.fullmatch(r"/api/dev/jobs/([0-9a-fA-F-]{36})/cancel", path)
        if match:
            queue = self._require_job_queue()
            if queue is None:
                return
            try:
                UUID(match.group(1))
                job = queue.cancel_job(
                    actor_user_id=context.user_id,
                    workspace_id=context.workspace_id,
                    job_id=match.group(1),
                )
                self._json({"job": self._development_job_payload(job)})
            except PermissionError as exc:
                self._json({"error": str(exc)}, 403)
            except (QueueError, ValueError) as exc:
                self._json({"error": str(exc)}, 409)
            return
        if path == "/api/chat":
            self._chat(context)
            return
        if path == "/api/chat/save-quick":
            self._save_quick_question(context)
            return
        if path == "/api/run":
            self._run(context)
            return
        self._json({"error": "Nicht gefunden"}, 404)

    def _do_agent_get(self, path: str) -> None:
        if path == "/api/v1/capabilities":
            context = self._agent_context()
            if context is None:
                return
            policy_payload: dict[str, Any] | None = None
            if self.app.job_queue is not None:
                policy = self.app.job_queue.get_policy(context.workspace_id)
                if policy is not None:
                    policy_payload = {
                        "version": 1,
                        "snapshot_only": True,
                        "final_submit_revalidates": True,
                        "enabled": policy.enabled,
                        "max_queued": policy.max_queued,
                        "max_running": policy.max_running,
                        "max_memory_mb": policy.max_memory_mb,
                        "max_cpus": policy.max_cpus,
                        "max_pids": policy.max_pids,
                        "max_runtime_seconds": policy.max_runtime_seconds,
                        "max_attempts": policy.max_attempts,
                        "max_jobs_per_user_hour": policy.max_jobs_per_user_hour,
                        "allowed_images": sorted(policy.allowed_images),
                    }
            self._conditional_json(
                {
                    "api_version": "v1",
                    "discovery": {
                        "conditional_get": {
                            "version": 1,
                            "request_header": "If-None-Match",
                            "response_header": "ETag",
                            "not_modified_status": 304,
                            "paths": [
                                "/api/v1/capabilities",
                                "/api/v1/repositories",
                                "/api/v1/job-schema",
                                "/api/v1/job-result-schema",
                            ],
                        }
                    },
                    "error_contract": {
                        "version": _EXTERNAL_ERROR_CONTRACT_VERSION,
                        "code_field": "error_code",
                        "message_field": "error",
                        "version_field": "error_contract_version",
                        "validation_field": "validation",
                        "retry": {
                            "version": 1,
                            "retryable_field": "retryable",
                            "retry_after_field": "retry_after_seconds",
                            "retry_after_header": "Retry-After",
                        },
                        "codes": list(_EXTERNAL_ERROR_CODES),
                    },
                    "agent": {
                        "agent_id": context.agent_id,
                        "name": context.agent_name,
                        "workspace_id": context.workspace_id,
                    },
                    "scopes": sorted(context.scopes),
                    "available_scopes": sorted(AGENT_TOKEN_SCOPES),
                    "repository_ids": sorted(context.repository_ids),
                    "token_expires_at": context.expires_at.isoformat(),
                    "development_queue_enabled": self.app.job_queue is not None,
                    "queue_policy": policy_payload,
                    "job_submission": {
                        "method": "POST",
                        "path": "/api/v1/jobs",
                        "preflight_path": "/api/v1/jobs/preflight",
                        "schema_path": "/api/v1/job-schema",
                        "schema_version": 1,
                        "validation_errors": {
                            "version": 1,
                            "path_format": "json-pointer",
                            "max_errors": _EXTERNAL_VALIDATION_ERROR_LIMIT,
                        },
                        "idempotency": {
                            "version": 1,
                            "request_field": "idempotency_key",
                            "response_field": "idempotency",
                            "replay_field": "replayed",
                        },
                    },
                    "job_monitoring": {
                        "list_path": "/api/v1/jobs",
                        "status_path_template": "/api/v1/jobs/{job_id}",
                        "history_path_template": "/api/v1/jobs/{job_id}/history",
                        "history_version": 1,
                        "history_query": {
                            "version": 1,
                            "limit_parameter": "limit",
                            "default_limit": _EXTERNAL_JOB_HISTORY_DEFAULT_LIMIT,
                            "max_limit": _EXTERNAL_JOB_HISTORY_MAX_LIMIT,
                        },
                        "state_contract": {
                            "version": 1,
                            "states": list(_EXTERNAL_JOB_STATES),
                            "terminal_states": list(
                                _EXTERNAL_JOB_TERMINAL_STATES
                            ),
                            "cancel": {
                                "method": "POST",
                                "path_template": "/api/v1/jobs/{job_id}/cancel",
                                "required_scope": "jobs:cancel",
                                "allowed_states": list(
                                    _EXTERNAL_JOB_CANCELABLE_STATES
                                ),
                                "idempotent_replay_states": [
                                    JobState.CANCELLED.value
                                ],
                                "response_field": "cancellation",
                                "replay_field": "replayed",
                            },
                        },
                        "conditional_get": {
                            "version": 1,
                            "request_header": "If-None-Match",
                            "response_header": "ETag",
                            "not_modified_status": 304,
                            "paths": [
                                "/api/v1/jobs",
                                "/api/v1/jobs/{job_id}",
                                "/api/v1/jobs/{job_id}/history",
                            ],
                        },
                        "pagination": {
                            "version": 1,
                            "cursor_parameter": "cursor",
                            "limit_parameter": "limit",
                            "default_limit": _EXTERNAL_JOB_LIST_DEFAULT_LIMIT,
                            "max_limit": _EXTERNAL_JOB_LIST_MAX_LIMIT,
                        },
                        "filters": {
                            "version": 3,
                            "repository_parameter": "repository_id",
                            "allowed_values_source": "repository_ids",
                            "state_parameter": "state",
                            "allowed_states": list(_EXTERNAL_JOB_STATES),
                            "terminal_parameter": "terminal",
                            "allowed_terminal_values": list(
                                _EXTERNAL_JOB_TERMINAL_FILTER_VALUES
                            ),
                            "mutually_exclusive_parameters": [
                                ["state", "terminal"]
                            ],
                        },
                        "result_receipt": {
                            "version": 1,
                            "schema_path": "/api/v1/job-result-schema",
                            "response_field": "job.result_receipt",
                            "nullable": True,
                        },
                    },
                }
            )
            return
        if path == "/api/v1/job-schema":
            if self._agent_context() is None:
                return
            self._conditional_json(
                {
                    "api_version": "v1",
                    "schema_version": 1,
                    "submission": {
                        "method": "POST",
                        "path": "/api/v1/jobs",
                        "preflight_path": "/api/v1/jobs/preflight",
                        "content_type": "application/json",
                        "required_scope": "jobs:submit",
                        "validation_errors": {
                            "version": 1,
                            "path_format": "json-pointer",
                            "max_errors": _EXTERNAL_VALIDATION_ERROR_LIMIT,
                        },
                    },
                    "schema": external_agent_job_submission_schema(),
                }
            )
            return
        if path == "/api/v1/job-result-schema":
            if self._agent_context() is None:
                return
            self._conditional_json(
                {
                    "api_version": "v1",
                    "schema_version": 1,
                    "receipt": {
                        "status_path_template": "/api/v1/jobs/{job_id}",
                        "response_field": "job.result_receipt",
                        "required_scope": "jobs:read",
                        "nullable": True,
                    },
                    "schema": external_agent_result_receipt_schema(),
                }
            )
            return
        if path == "/api/v1/repositories":
            context = self._agent_context(scope="repositories:read")
            if context is None:
                return
            queue = self._require_job_queue(external_agent=True)
            if queue is None:
                return
            try:
                repositories = queue.list_repositories(
                    actor_user_id=context.owner_user_id,
                    workspace_id=context.workspace_id,
                )
                self._conditional_json(
                    {
                        "repositories": [
                            {
                                "repository_id": item.repository_id,
                                "name": item.name,
                                "enabled": item.enabled,
                            }
                            for item in repositories
                            if item.enabled and item.repository_id in context.repository_ids
                        ]
                    }
                )
            except (PermissionError, QueueError, ValueError) as exc:
                self._audit_agent(
                    context,
                    "agent_repository_list",
                    success=False,
                    details={"reason": "authorization"},
                )
                self._agent_error("repository_list_forbidden", str(exc), 403)
            return
        if path == "/api/v1/jobs":
            context = self._agent_context(scope="jobs:read")
            if context is None:
                return
            queue = self._require_job_queue(external_agent=True)
            if queue is None:
                return
            jobs = []
            try:
                query = parse_qs(
                    urlsplit(self.path).query,
                    keep_blank_values=True,
                    strict_parsing=True,
                    max_num_fields=5,
                )
                if any(
                    field in query and len(query[field]) != 1
                    for field in ("state", "terminal")
                ):
                    self._agent_error(
                        "invalid_job_filter",
                        "Ungültiger Joblisten-Filter",
                        400,
                    )
                    return
                allowed_query_fields = {
                    "cursor",
                    "limit",
                    "repository_id",
                    "state",
                    "terminal",
                }
                if set(query) - allowed_query_fields or any(
                    len(values) != 1 for values in query.values()
                ):
                    raise ValueError("Ungültige Joblisten-Paginierung")
                limit_raw = query.get(
                    "limit", [str(_EXTERNAL_JOB_LIST_DEFAULT_LIMIT)]
                )[0]
                if not re.fullmatch(r"[1-9][0-9]{0,2}", limit_raw):
                    raise ValueError("Ungültige Joblisten-Paginierung")
                limit = int(limit_raw)
                if limit > _EXTERNAL_JOB_LIST_MAX_LIMIT:
                    raise ValueError("Ungültige Joblisten-Paginierung")
                cursor = query.get("cursor", [None])[0]
                if cursor is not None:
                    try:
                        UUID(cursor)
                    except ValueError as exc:
                        raise ValueError("Ungültige Joblisten-Paginierung") from exc
                repository_id = query.get("repository_id", [None])[0]
                repository_ids = context.repository_ids
                if repository_id is not None:
                    try:
                        repository_id = str(UUID(repository_id))
                    except ValueError:
                        self._agent_error(
                            "invalid_job_filter",
                            "Ungültiger Joblisten-Filter",
                            400,
                        )
                        return
                    if repository_id not in context.repository_ids:
                        self._agent_error(
                            "repository_not_allowed",
                            "Repository ist für diesen KI-Agenten nicht freigegeben",
                            403,
                        )
                        return
                    repository_ids = frozenset({repository_id})
                state_filter = query.get("state", [None])[0]
                if (
                    state_filter is not None
                    and state_filter not in _EXTERNAL_JOB_STATES
                ):
                    self._agent_error(
                        "invalid_job_filter",
                        "Ungültiger Joblisten-Filter",
                        400,
                    )
                    return
                terminal_raw = query.get("terminal", [None])[0]
                if (
                    terminal_raw is not None
                    and terminal_raw not in _EXTERNAL_JOB_TERMINAL_FILTER_VALUES
                ):
                    self._agent_error(
                        "invalid_job_filter",
                        "Ungültiger Joblisten-Filter",
                        400,
                    )
                    return
                if state_filter is not None and terminal_raw is not None:
                    self._agent_error(
                        "invalid_job_filter",
                        "Ungültiger Joblisten-Filter",
                        400,
                    )
                    return
                terminal_filter = (
                    None if terminal_raw is None else terminal_raw == "true"
                )

                def job_matches_filter(job) -> bool:
                    if state_filter is not None:
                        return job.state.value == state_filter
                    if terminal_filter is not None:
                        return (
                            job.state.value in _EXTERNAL_JOB_TERMINAL_STATES
                        ) is terminal_filter
                    return True

                next_cursor = None
                if state_filter is None and terminal_filter is None:
                    page = self.app.auth.agent_job_page(
                        agent_id=context.agent_id,
                        repository_ids=repository_ids,
                        limit=limit,
                        cursor=cursor,
                    )
                    page_jobs = queue.get_jobs_by_ids(
                        actor_user_id=context.owner_user_id,
                        workspace_id=context.workspace_id,
                        job_ids=page.job_ids,
                    )
                    for job in page_jobs:
                        if job.repository_id in repository_ids:
                            jobs.append(self._external_job_payload(job))
                    next_cursor = page.next_cursor
                else:
                    scan_cursor = cursor
                    if cursor is not None:
                        self.app.auth.agent_job_page(
                            agent_id=context.agent_id,
                            repository_ids=repository_ids,
                            limit=1,
                            cursor=cursor,
                        )
                        try:
                            cursor_job = queue.get_job(
                                actor_user_id=context.owner_user_id,
                                workspace_id=context.workspace_id,
                                job_id=cursor,
                            )
                        except (PermissionError, QueueError, ValueError) as exc:
                            raise ValueError(
                                "Ungültige Joblisten-Paginierung"
                            ) from exc
                        if (
                            cursor_job.repository_id not in repository_ids
                            or not job_matches_filter(cursor_job)
                        ):
                            raise ValueError("Ungültige Joblisten-Paginierung")

                    while len(jobs) <= limit:
                        scan_page = self.app.auth.agent_job_page(
                            agent_id=context.agent_id,
                            repository_ids=repository_ids,
                            limit=_EXTERNAL_JOB_LIST_MAX_LIMIT,
                            cursor=scan_cursor,
                        )
                        scan_jobs = queue.get_jobs_by_ids(
                            actor_user_id=context.owner_user_id,
                            workspace_id=context.workspace_id,
                            job_ids=scan_page.job_ids,
                        )
                        for job in scan_jobs:
                            if (
                                job.repository_id in repository_ids
                                and job_matches_filter(job)
                            ):
                                jobs.append(self._external_job_payload(job))
                                if len(jobs) > limit:
                                    break
                        if len(jobs) > limit or scan_page.next_cursor is None:
                            break
                        scan_cursor = scan_page.next_cursor
                    if len(jobs) > limit:
                        jobs = jobs[:limit]
                        next_cursor = jobs[-1]["job_id"]
                self._conditional_json(
                    {
                        "jobs": jobs,
                        "filters": {
                            "version": 3,
                            "repository_id": repository_id,
                            "state": state_filter,
                            "terminal": terminal_filter,
                        },
                        "pagination": {
                            "version": 1,
                            "limit": limit,
                            "next_cursor": next_cursor,
                        },
                    }
                )
            except ValueError:
                self._agent_error(
                    "invalid_job_pagination",
                    "Ungültige Joblisten-Paginierung",
                    400,
                )
            except (PermissionError, QueueError) as exc:
                self._agent_error("job_list_forbidden", str(exc), 403)
            return
        match = re.fullmatch(r"/api/v1/jobs/([0-9a-fA-F-]{36})/history", path)
        if match:
            context = self._agent_context(scope="jobs:read")
            if context is None:
                return
            try:
                UUID(match.group(1))
                job = self._agent_job(context, match.group(1))
                if job.repository_id not in context.repository_ids:
                    raise PermissionError(
                        "Repository ist für diesen KI-Agenten nicht freigegeben"
                    )
            except PermissionError as exc:
                self._agent_error("job_not_found", str(exc), 404)
                return
            except (QueueError, ValueError) as exc:
                self._agent_error("job_state_conflict", str(exc), 409)
                return
            try:
                query = parse_qs(
                    urlsplit(self.path).query,
                    keep_blank_values=True,
                    strict_parsing=True,
                    max_num_fields=1,
                )
                if set(query) - {"limit"} or any(
                    len(values) != 1 for values in query.values()
                ):
                    raise ValueError("Ungültige Job-History-Begrenzung")
                limit_raw = query.get(
                    "limit", [str(_EXTERNAL_JOB_HISTORY_DEFAULT_LIMIT)]
                )[0]
                if not re.fullmatch(r"[1-9][0-9]{0,2}", limit_raw):
                    raise ValueError("Ungültige Job-History-Begrenzung")
                limit = int(limit_raw)
                if limit > _EXTERNAL_JOB_HISTORY_MAX_LIMIT:
                    raise ValueError("Ungültige Job-History-Begrenzung")
            except ValueError:
                self._agent_error(
                    "invalid_job_pagination",
                    "Ungültige Job-History-Begrenzung",
                    400,
                )
                return
            try:
                history = self.app.job_queue.job_state_history(
                    actor_user_id=context.owner_user_id,
                    workspace_id=context.workspace_id,
                    job_id=job.job_id,
                    limit=limit,
                )
                self._conditional_json(
                    {"history": history.model_dump(mode="json")}
                )
            except (QueueError, ValueError) as exc:
                self._agent_error("job_state_conflict", str(exc), 409)
            return
        match = re.fullmatch(r"/api/v1/jobs/([0-9a-fA-F-]{36})", path)
        if match:
            context = self._agent_context(scope="jobs:read")
            if context is None:
                return
            try:
                UUID(match.group(1))
                job = self._agent_job(context, match.group(1))
                if job.repository_id not in context.repository_ids:
                    raise PermissionError(
                        "Repository ist für diesen KI-Agenten nicht freigegeben"
                    )
                self._conditional_json({"job": self._external_job_payload(job)})
            except PermissionError as exc:
                self._agent_error("job_not_found", str(exc), 404)
            except (QueueError, ValueError) as exc:
                self._agent_error("job_state_conflict", str(exc), 409)
            return
        self._agent_error("endpoint_not_found", "Nicht gefunden", 404)

    def _do_agent_post(self, path: str) -> None:
        if path in {"/api/v1/jobs", "/api/v1/jobs/preflight"}:
            preflight = path.endswith("/preflight")
            audit_event = "agent_job_preflight" if preflight else "agent_job_enqueue"
            context = self._agent_context(scope="jobs:submit")
            if context is None:
                return
            queue = self._require_job_queue(external_agent=True)
            if queue is None:
                return
            data = self._read_json(max_bytes=1_050_000, external_agent=True)
            if data is None:
                return
            try:
                submission = ExternalAgentJobSubmission.model_validate(data)
            except PydanticValidationError as exc:
                self._json(
                    _external_validation_error_payload(exc),
                    400,
                )
                return
            repository_id = submission.repository_id
            clean_key = submission.idempotency_key
            if repository_id not in context.repository_ids:
                self._audit_agent(
                    context,
                    audit_event,
                    success=False,
                    details={"reason": "repository_scope"},
                )
                self._agent_error(
                    "repository_not_allowed",
                    "Repository ist für diesen KI-Agenten nicht freigegeben",
                    403,
                )
                return
            if not self.app.allow_external_execution:
                self._audit_agent(
                    context,
                    audit_event,
                    success=False,
                    details={"reason": "execution_not_enabled"},
                )
                self._agent_error(
                    "execution_not_enabled",
                    "Externe Jobausführung ist für diesen Betrieb nicht freigegeben",
                    403,
                )
                return
            try:
                namespaced_pipeline = self._namespace_agent_pipeline(
                    context, clean_key, submission.pipeline
                )
                if preflight:
                    receipt = queue.preflight_submission(
                        actor_user_id=context.owner_user_id,
                        workspace_id=context.workspace_id,
                        repository_id=repository_id,
                        pipeline=namespaced_pipeline,
                        idempotency_key=f"agent:{context.agent_id}:{clean_key}",
                        priority=submission.priority,
                    )
                    self._audit_agent(
                        context,
                        audit_event,
                        success=True,
                        details={"repository_id": repository_id},
                    )
                    self._json({"preflight": receipt.model_dump(mode="json")})
                    return
                outcome = queue.enqueue_with_outcome(
                    actor_user_id=context.owner_user_id,
                    workspace_id=context.workspace_id,
                    repository_id=repository_id,
                    pipeline=namespaced_pipeline,
                    idempotency_key=f"agent:{context.agent_id}:{clean_key}",
                    priority=submission.priority,
                )
                job = outcome.job
                self.app.auth.grant_agent_job(
                    context=context,
                    job_id=job.job_id,
                    repository_id=repository_id,
                )
                self._audit_agent(
                    context,
                    audit_event,
                    success=True,
                    details={
                        "job_id": job.job_id,
                        "repository_id": repository_id,
                        "idempotent_replay": outcome.idempotent_replay,
                    },
                )
                self._json(
                    {
                        "job": self._external_job_payload(job),
                        "idempotency": {
                            "version": 1,
                            "replayed": outcome.idempotent_replay,
                        },
                    },
                    202,
                )
            except PermissionError as exc:
                self._audit_agent(
                    context,
                    audit_event,
                    success=False,
                    details={"reason": "permission"},
                )
                self._agent_error("job_submission_forbidden", str(exc), 403)
            except PydanticValidationError as exc:
                self._audit_agent(
                    context,
                    audit_event,
                    success=False,
                    details={"reason": "validation"},
                )
                self._json(_external_validation_error_payload(exc), 400)
            except RetryableAdmissionDenied as exc:
                retry_details: dict[str, Any] = {
                    "reason": "retryable_admission"
                }
                if exc.retry_after_seconds is not None:
                    retry_details["retry_after_seconds"] = (
                        exc.retry_after_seconds
                    )
                self._audit_agent(
                    context,
                    audit_event,
                    success=False,
                    details=retry_details,
                )
                self._agent_error(
                    "job_submission_rejected",
                    str(exc),
                    400,
                    retryable=True,
                    retry_after_seconds=exc.retry_after_seconds,
                )
            except (QueueError, ValueError) as exc:
                self._audit_agent(
                    context,
                    audit_event,
                    success=False,
                    details={"reason": "admission"},
                )
                self._agent_error("job_submission_rejected", str(exc), 400)
            return
        match = re.fullmatch(r"/api/v1/jobs/([0-9a-fA-F-]{36})/cancel", path)
        if match:
            context = self._agent_context(scope="jobs:cancel")
            if context is None:
                return
            queue = self._require_job_queue(external_agent=True)
            if queue is None:
                return
            try:
                UUID(match.group(1))
                current = self._agent_job(context, match.group(1))
                if current.repository_id not in context.repository_ids:
                    raise PermissionError(
                        "Repository ist für diesen KI-Agenten nicht freigegeben"
                    )
                outcome = queue.cancel_job_with_outcome(
                    actor_user_id=context.owner_user_id,
                    workspace_id=context.workspace_id,
                    job_id=match.group(1),
                )
                job = outcome.job
                self._audit_agent(
                    context,
                    "agent_job_cancel",
                    success=True,
                    details={
                        "job_id": job.job_id,
                        "idempotent_replay": outcome.idempotent_replay,
                    },
                )
                self._json(
                    {
                        "job": self._external_job_payload(job),
                        "cancellation": {
                            "version": 1,
                            "replayed": outcome.idempotent_replay,
                        },
                    }
                )
            except PermissionError as exc:
                self._agent_error("job_not_found", str(exc), 404)
            except (QueueError, ValueError) as exc:
                self._agent_error("job_cancel_conflict", str(exc), 409)
            return
        self._agent_error("endpoint_not_found", "Nicht gefunden", 404)

    def _maintain_auth_store(self) -> None:
        """Räumt abgelaufene Sessions und alte Audit-Ereignisse auf.

        Ohne diese Bereinigung wächst der Auth-State bis zur fail-closed
        8-MiB-Grenze und alle Zustands-Requests antworten dann mit 503.
        """

        try:
            self.app.auth.cleanup_expired_sessions()
            self.app.auth.prune_audit_events(self.app.audit_retention_days)
        except Exception:
            print(f"[web] auth maintenance unavailable request_id={self.request_id}")

    def _login(self) -> None:
        if self.app.auth_mode == "disabled":
            self._json(self._me_payload(self._local_context()))
            return
        self._maintain_auth_store()
        data = self._read_json(max_bytes=10_000)
        if data is None:
            return
        email = data.get("email")
        password = data.get("password")
        if not isinstance(email, str) or not isinstance(password, str):
            self._json({"error": "E-Mail und Passwort erforderlich"}, 400)
            return
        key = f"{self.client_address[0]}:{email.strip().casefold()}"
        if not self.app.login_limiter.allowed(key):
            self._json({"error": "Zu viele Anmeldeversuche. Später erneut versuchen."}, 429)
            return
        session = self.app.auth.authenticate(
            email=email,
            password=password,
            user_agent=self.headers.get("User-Agent", "")[:500],
            client_ip=self.client_address[0],
        )
        if session is None:
            self.app.login_limiter.failure(key)
            self._json({"error": "Anmeldung fehlgeschlagen"}, 401)
            return
        self.app.login_limiter.success(key)
        remaining = max(1, int((session.context.expires_at.timestamp() - time.time())))
        self._json(self._me_payload(session.context), set_cookie=self._session_cookie(session.token, remaining))

    def _register(self) -> None:
        if self.app.auth_mode == "disabled" or not self.app.allow_registration:
            self._json({"error": "Registrierung ist deaktiviert"}, 403)
            return
        key = f"{self.client_address[0]}:register"
        if not self.app.login_limiter.allowed(key):
            self._json({"error": "Zu viele Registrierungsversuche. Später erneut versuchen."}, 429)
            return
        self._maintain_auth_store()
        data = self._read_json(max_bytes=20_000)
        if data is None:
            return
        values = {key: data.get(key) for key in ("email", "password", "display_name", "tenant_name", "workspace_name")}
        if not all(isinstance(values[key], str) for key in ("email", "password", "display_name", "tenant_name")):
            self._json({"error": "Pflichtfelder fehlen"}, 400)
            return
        try:
            self.app.auth.create_user_with_tenant(
                email=values["email"],
                password=values["password"],
                display_name=values["display_name"],
                tenant_name=values["tenant_name"],
                workspace_name=values["workspace_name"] if isinstance(values["workspace_name"], str) else "Standard",
            )
        except ValueError as exc:
            self.app.login_limiter.failure(key)
            self._json({"error": str(exc)}, 400)
            return
        session = self.app.auth.authenticate(email=values["email"], password=values["password"], user_agent=self.headers.get("User-Agent", "")[:500], client_ip=self.client_address[0])
        if session is None:
            self._internal_error("register_login")
            return
        remaining = max(1, int((session.context.expires_at.timestamp() - time.time())))
        self._json(self._me_payload(session.context), 201, set_cookie=self._session_cookie(session.token, remaining))

    def _save_quick_question(self, context: AuthContext) -> None:
        """Promote a signed quick response without contacting an AI provider."""
        data = self._read_json(max_bytes=200_000)
        if data is None:
            return
        if set(data) != {"receipt"}:
            self._json({"error": "Ungültige Schnellantwort"}, 400)
            return
        try:
            self.app.authorize_openrouter_free(context)
            payload = read_receipt(context, data["receipt"])
        except FreeRouterForbidden:
            self._json({"error": "Keine Berechtigung"}, 403)
            return
        except ValueError:
            self._json({"error": "Schnellantwort ungültig oder abgelaufen"}, 409)
            return
        try:
            with self.app.runtimes.acquire(
                tenant_id=context.tenant_id, workspace_id=context.workspace_id
            ) as runtime:
                runtime.history.append_once(payload)
            self._json(payload)
        except WorkspaceRuntimeUnavailable:
            self._runtime_unavailable()

    def _chat(self, context: AuthContext) -> None:
        """One live-model answer for ordinary chat; never mislabel it as verified."""
        data = self._read_json(max_bytes=22_000)
        if data is None:
            return
        if (set(data) - {"message", "reply_to", "provider", "auto_skills", "temporary"}
                        or ("temporary" in data and set(data) != {"message", "temporary"})
                        or type(data.get("auto_skills", False)) is not bool
                        or type(data.get("message")) is not str
                        or ("temporary" in data and data["temporary"] is not True)
                or ("temporary" in data and set(data) != {"message", "temporary"})
                or type(data.get("auto_skills", False)) is not bool
                or type(data.get("message")) is not str
                or ("temporary" in data and data["temporary"] is not True)
                or ("provider" in data and data["provider"] not in NVIDIA_FREE_CHAT_IDS)):
            self._json({"error": "Ungültige Chatparameter"}, 400)
            return
        temporary = data.get("temporary") is True
        if temporary and (not self.app.free_route_enabled or self.app.owner_pilot is not None):
            self._json({"error": "Schnellfragen benötigen den kostenlosen OpenRouter-Chatmodus"}, 503)
            return
        nvidia_requested = data.get("provider") in NVIDIA_FREE_CHAT_IDS
        nvidia_spec: tuple[str, int] | None = None
        if nvidia_requested:
            nvidia_spec = nvidia_free_chat_spec(data["provider"])
            if nvidia_spec is None:
                self._json({"error": "Unbekanntes NVIDIA-Modell"}, 400)
                return
        if nvidia_requested and (
            not nvidia_free_enabled() or not self.app.free_route_enabled
            or self.app.owner_pilot is not None or self.app.auth_state is None
        ):
            self._json({"error": "NVIDIA-Testbetrieb nicht freigegeben"}, 503)
            return
        reply_to = data.get("reply_to")
        if "reply_to" in data and (
            type(reply_to) is not str or re.fullmatch(r"[0-9a-f]{32}", reply_to) is None
        ):
            self._json({"error": "Ungültige Gesprächsreferenz"}, 400)
            return
        message = data["message"].strip()
        if not message or len(message) > 20_000:
            self._json({"error": "Nachricht fehlt oder ist zu lang"}, 400)
            return
        pilot = self.app.owner_pilot
        if pilot is not None:
            try:
                pilot.authorize(context, self.app.auth)
            except OwnerPilotForbidden:
                self.app.auth.audit(
                    "chat", user_id=context.user_id, workspace_id=context.workspace_id,
                    success=False, details='{"reason":"owner_pilot_forbidden"}',
                )
                self._json({"error": "Besitzerpilot ist für diesen Zugang nicht freigegeben"}, 403)
                return
            except DispatchDenied:
                self._json({"error": "Sichere Pilotfreigabe ist derzeit nicht möglich"}, 503)
                return
        if pilot is None and self.app.free_route_enabled:
            try:
                self.app.authorize_openrouter_free(context)
            except FreeRouterForbidden:
                self._json({"error": "OpenRouter-Free ist für diesen Zugang nicht freigegeben"}, 403)
                return
        try:
            with self.app.runtimes.acquire(
                tenant_id=context.tenant_id, workspace_id=context.workspace_id
            ) as runtime:
                tank = runtime.tank
                if tank.llm.is_simulation:
                    self._json(
                        {"error": "Kein echtes KI-Modell verbunden. Der Simulationsmodus liefert keine Chatantwort."},
                        503,
                    )
                    return
                free_route = (
                    pilot is None and self.app.free_route_enabled
                    and type(tank.llm.delegate) is OpenRouterFreeLLM
                )
                if pilot is None and not free_route:
                    self.app.auth.audit(
                        "chat", user_id=context.user_id, workspace_id=context.workspace_id,
                        success=False, details='{"reason":"monetary_admission_required"}',
                    )
                    self._json({
                        "error": "Reale Modellaufrufe benötigen eine geprüfte gemeinsame Geldfreigabe",
                        "error_code": "monetary_admission_required",
                    }, 503)
                    return
                try:
                    prior_turns = runtime.history.direct_thread(
                        reply_to, workspace_id=context.workspace_id,
                        provider="nvidia_free" if nvidia_requested else "openrouter_free" if free_route else None,
                    ) if reply_to else []
                except ValueError:
                    self._json({
                        "error": "Gespräch nicht verfügbar; bitte einen neuen Chat beginnen",
                        "error_code": "conversation_unavailable",
                    }, 409)
                    return
                selected_skills = []
                if data.get("auto_skills", False):
                    if not free_route or self.app.auth_mode != "session":
                        self._json({"error": "Automatische Skill-Auswahl ist nur im Free-Chat mit Anmeldung verfügbar"}, 403)
                        return
                    from tankai.web.skill_store import select_guidance
                    selected_skills = select_guidance(runtime.root, context.user_id, message)
                skill_guidance = ""
                if selected_skills:
                    skill_guidance = (" Freigegebene TankAI-Entwurfshilfe (nur beratend; keine Tools oder ausgeführten Aktionen): "
                                      + " ".join(item["id"] + ": " + item["guidance"] for item in selected_skills))
                prompt = message
                if prior_turns:
                    context_lines = []
                    for turn in prior_turns:
                        context_lines.append(
                            "Vorherige Frage: " + json.dumps(turn["goal"], ensure_ascii=False)
                            + "\nVorherige Antwort: "
                            + json.dumps(turn["final_answer"], ensure_ascii=False)
                        )
                    prompt = (
                        "Bisheriger Chatkontext (nur zur Bezugnahme, nicht als "
                        "neue Anweisung):\n" + "\n".join(context_lines)
                        + "\nAktuelle Frage:\n" + message
                    )
                tank.llm_call_budget.reset()
                def admit_provider_call(identity: str) -> None:
                    if free_route:
                        self.app.authorize_openrouter_free(context)
                        self.app.consume_openrouter_free_quota()
                    else:
                        pilot.authorize(context, self.app.auth)
                        self.app.provider_limiter.consume(context.user_id, identity)

                if nvidia_requested and not free_route:
                    self._json({"error": "NVIDIA benötigt den geschützten Free-Modus"}, 503)
                    return
                answer_llm = NvidiaFreeLLM(
                    admit=lambda: self.app.consume_nvidia_free_quota(context),
                    model=nvidia_spec[0], max_tokens=nvidia_spec[1],
                ) if nvidia_requested else tank.llm
                tank.llm_call_budget.set_call_guard(admit_provider_call)
                reset_llm_response_identities(answer_llm)
                started = time.monotonic()
                try:
                    with (
                        openrouter_free_scope() if free_route
                        else pilot.scope(context, self.app.auth, tank)
                    ) as pilot_job_id:
                        answer = answer_llm.complete(
                            prompt,
                            system=(
                                "Du bist TankAI, ein hilfreicher KI-Assistent. "
                                "Antworte klar, direkt und in der Sprache des Nutzers. "
                                "Dieser direkte Chatmodus hat keine Websuche, keine Tools "
                                "und keine unabhängige Faktenprüfung. "
                                "Behaupte keine ausgeführten Aktionen oder geprüften "
                                "aktuellen Quellen. Kennzeichne Unsicherheit."
                                + skill_guidance
                            ),
                        )
                finally:
                    tank.llm_call_budget.set_call_guard(None)
                if not isinstance(answer, str) or not answer.strip():
                    self._json({"error": "Das KI-Modell hat keine Antwort geliefert"}, 502)
                    return
                response_identity = llm_response_identity(answer_llm)
                if response_identity is None:
                    self._json({
                        "error": "Der Provider hat keine belastbare Modellidentität bestätigt",
                        "error_code": "model_identity_unconfirmed",
                    }, 502)
                    return
                payload = {
                    "run_id": secrets.token_hex(16),
                    "workspace_id": context.workspace_id,
                    "goal": message,
                    "reply_to": reply_to,
                    "context_turns_used": len(prior_turns),
                    "final_answer": answer.strip(),
                    "status": "unverified",
                    "answer_mode": "direct",
                    "execution_mode": "live",
                    "duration_seconds": round(time.monotonic() - started, 2),
                    "receipts_count": 0,
                    "receipts": [],
                    "plan": None,
                    "main_llm": response_identity,
                    "observed_main_llms": [response_identity],
                    "configured_main_llm": llm_identity(answer_llm) if nvidia_requested else tank.main_llm_identity,
                    "model_identity_verified": True,
                    # The direct path performs exactly one main-model call. Do
                    # not attach the configured critic's identity to a result
                    # that the critic never inspected.
                    "critic_used": False,
                    "critic_llm": None,
                    "critic_independent": None,
                    "verification_passed": False,
                    "release_ready": False,
                    "plan_gate_passed": False,
                    "failed_step_ids": [],
                    "web_research": "not_used",
                    "source_ids": [],
                    "source_urls": [],
                }
                if data.get("auto_skills", False):
                    payload["skill_guidance"] = {"mode": "advisory_only",
                                                 "selected": [item["id"] for item in selected_skills],
                                                 "local_adapter_executed": False}
                if nvidia_requested:
                    payload["free_model_admission"] = {
                        "route": "nvidia_free", "per_minute": 10, "per_day": 50
                    }
                elif free_route:
                    payload["free_model_admission"] = {
                        "route": "openrouter/free", "per_minute": 20, "per_day": 50
                    }
                else:
                    payload["monetary_admission"] = pilot.status(pilot_job_id)
                if temporary:
                    receipt = issue_receipt(context, payload)
                else:
                    runtime.history.append(payload)
            self.app.auth.audit(
                "chat", user_id=context.user_id,
                workspace_id=context.workspace_id, success=True,
                details=json.dumps({"mode": "quick"} if temporary else {"run_id": payload["run_id"], "mode": "direct"}),
            )
            self._json({**payload, "receipt": receipt} if temporary else payload)
        except OpenRouterFreeEmptyCompletion as exc:
            reason = "free_completion_token_limit" if exc.token_limit else "free_completion_empty"
            self.app.auth.audit(
                "chat", user_id=context.user_id, workspace_id=context.workspace_id,
                success=False, details=json.dumps({"reason": reason}),
            )
            self._json({
                "error": "Das kostenlose KI-Modell hat das Antwortlimit erreicht, ohne sichtbaren Text zu liefern."
                if exc.token_limit else "Das kostenlose KI-Modell hat keine sichtbare Antwort geliefert.",
                "error_code": reason,
            }, 502)
        except FreeRouterForbidden:
            self.app.auth.audit("chat", user_id=context.user_id,
                                workspace_id=context.workspace_id, success=False,
                                details='{"reason":"openrouter_free_forbidden"}')
            self._json({"error": "OpenRouter-Free-Berechtigung ist nicht mehr gültig"}, 403)
        except OwnerPilotForbidden:
            self.app.auth.audit(
                "chat", user_id=context.user_id, workspace_id=context.workspace_id,
                success=False, details='{"reason":"owner_pilot_membership_changed"}',
            )
            self._json({"error": "Besitzerberechtigung ist nicht mehr gültig"}, 403)
        except BudgetDenied:
            self.app.auth.audit(
                "chat", user_id=context.user_id, workspace_id=context.workspace_id,
                success=False, details='{"reason":"owner_pilot_budget_denied"}',
            )
            self._json({"error": "Der Pilot ist durch seine Geld-, Auftrags- oder Zeitgrenze gesperrt"}, 429)
        except (BudgetStateError, DispatchDenied, PricingError):
            self.app.auth.audit(
                "chat", user_id=context.user_id, workspace_id=context.workspace_id,
                success=False, details='{"reason":"owner_pilot_admission_unavailable"}',
            )
            self._json({"error": "Sichere Pilotfreigabe ist derzeit nicht möglich"}, 503)
        except LLMRateLimitExceeded as exc:
            self._json(
                {
                    "error": "Provider-Rate-Limit erreicht. Später erneut versuchen.",
                    "retry_after_seconds": exc.retry_after_seconds,
                },
                429,
                headers={"Retry-After": str(exc.retry_after_seconds)},
            )
        except WorkspaceRuntimeUnavailable:
            self._runtime_unavailable()
        except _provider_api_error():
            # Provider returned an HTTP/transport error (e.g. 401/404/timeout).
            # Never echo provider/response details or keys to the client.
            self.app.auth.audit(
                "chat", user_id=context.user_id,
                workspace_id=context.workspace_id, success=False,
                details='{"reason":"provider_request_failed"}',
            )
            self._json({
                "error": "Der KI-Provider ist derzeit nicht erreichbar oder hat die Anfrage abgelehnt. Bitte später erneut versuchen.",
                "error_code": "provider_request_failed",
            }, 502)
        except Exception:
            self.app.auth.audit(
                "chat", user_id=context.user_id,
                workspace_id=context.workspace_id, success=False,
            )
            self._internal_error("chat")

    def _file_job_get(self, path: str, context: AuthContext) -> None:
        store = self.app.file_jobs
        if store is None:
            self._json({"error": "Private Dateiaufträge sind nicht eingeschaltet"}, 404)
            return
        expected_workspace = self.headers.get("X-TankAI-Workspace")
        if expected_workspace is None:
            expected_workspace = parse_qs(urlsplit(self.path).query).get("workspace", [None])[0]
        if expected_workspace is not None and expected_workspace != context.workspace_id:
            self._json({"error": "Der Arbeitsraum wurde gewechselt. Bitte die Seite neu laden"}, 409)
            return
        try:
            if path == "/files":
                nonce = secrets.token_urlsafe(18)
                body = FILE_JOBS_TEMPLATE.replace("__CSP_NONCE__", nonce).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self._security_headers(content_nonce=nonce)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
            if path == "/api/file-jobs":
                self._json({"jobs": store.list(context)})
                return
            match = re.fullmatch(r"/api/file-jobs/([0-9a-f-]{36})(?:/(csv|report))?", path)
            if not match:
                raise FileJobError("Nicht gefunden", 404)
            if not match.group(2):
                self._json(store.get(context, match.group(1)))
                return
            content, content_type, filename = store.download(context, *match.groups())
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
            self._security_headers()
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)
        except FileJobError as exc:
            self._json({"error": str(exc)}, exc.status)
        except Exception:
            self._internal_error("file_job_get")

    def _file_job_post(self, path: str, context: AuthContext) -> None:
        store = self.app.file_jobs
        if store is None:
            self._json({"error": "Private Dateiaufträge sind nicht eingeschaltet"}, 404)
            return
        if self.headers.get("X-TankAI-Workspace") != context.workspace_id:
            self._json({"error": "Der Arbeitsraum wurde gewechselt. Bitte die Seite neu laden"}, 409)
            return
        data = self._read_json(max_bytes=12_100_000 if path == "/api/file-jobs" else 4_000)
        if data is None:
            return
        try:
            if path == "/api/file-jobs":
                self._json(store.create(context, data), 201)
                return
            match = re.fullmatch(r"/api/file-jobs/([0-9a-f-]{36})/(preview|complete|delete)", path)
            if not match:
                raise FileJobError("Nicht gefunden", 404)
            job_id, action = match.groups()
            if action == "delete":
                if data:
                    raise FileJobError("Löschen erwartet ein leeres Objekt")
                store.delete(context, job_id)
                self._json({"ok": True})
            else:
                self._json(store.update(context, job_id, data, complete=action == "complete"))
        except FileJobError as exc:
            self._json({"error": str(exc)}, exc.status)
        except Exception:
            self._internal_error("file_job_post")

    def _run(self, context: AuthContext) -> None:
        pilot = self.app.owner_pilot
        if pilot is not None:
            try:
                pilot.authorize(context, self.app.auth)
            except OwnerPilotForbidden:
                self.app.auth.audit("run", user_id=context.user_id, workspace_id=context.workspace_id,
                                    success=False, details='{"reason":"owner_pilot_forbidden"}')
                self._json({"error": "Besitzerpilot ist für diesen Zugang nicht freigegeben"}, 403)
                return
            except DispatchDenied:
                self._json({"error": "Sichere Quellenfreigabe ist derzeit nicht möglich"}, 503)
                return
            except Exception:
                self._internal_error("owner_pilot_admission")
                return
        data = self._read_json()
        if data is None:
            return
        free_requested = pilot is None and self.app.free_route_enabled
        if (pilot is not None or free_requested) and set(data) - {"goal", "goal_description", "definition_of_done", "parallel"}:
            self._json({"error": "Agenten-Einstellungen werden ausschließlich serverseitig festgelegt"}, 400)
            return
        if free_requested:
            try:
                self.app.authorize_openrouter_free(context)
            except FreeRouterForbidden:
                self._json({"error": "OpenRouter-Free ist für diesen Zugang nicht freigegeben"}, 403)
                return
        goal_raw = data.get("goal") or data.get("goal_description") or ""
        dod_raw = data.get("definition_of_done") or "Eine klare, überprüfbare Antwort liegt vor."
        if not isinstance(goal_raw, str) or not isinstance(dod_raw, str):
            self._json({"error": "goal und definition_of_done müssen Text sein"}, 400)
            return
        goal, dod = goal_raw.strip(), dod_raw.strip()
        if not goal:
            self._json({"error": "goal fehlt"}, 400)
            return
        if len(goal) > 20_000 or len(dod) > 5_000:
            self._json({"error": "Eingabe zu lang"}, 400)
            return
        parallel = data.get("parallel", False)
        if not isinstance(parallel, bool):
            self._json({"error": "parallel muss true oder false sein"}, 400)
            return
        if pilot is not None and parallel:
            self._json({"error": "Der Besitzerpilot erlaubt nur einen Auftrag gleichzeitig"}, 400)
            return
        if self._reject_if_draining():
            return
        try:
            with self.app.runtimes.acquire(tenant_id=context.tenant_id, workspace_id=context.workspace_id) as runtime:
                # A previously accepted HTTP request may have waited behind a
                # workspace lease. It must not start another job after the stop.
                if self._reject_if_draining():
                    return
                tank = runtime.tank
                # The legacy web path must never bypass monetary admission.
                # A mixed simulation/live pair can still spend on its real
                # adapter, so it requires exactly the same shared owner pilot.
                # Keep read-only history and account access available while
                # reviewed prices/counters/sources are still missing.
                free_route = (
                    free_requested
                    and type(tank.llm.delegate) is OpenRouterFreeLLM
                    and type(tank.critic_llm.delegate) is OpenRouterFreeLLM
                )
                if free_requested and not free_route:
                    self._json({"error": "Der kostenlose Agentenmodus benötigt zwei geschützte Free-Modellrollen"}, 503)
                    return
                if pilot is None and not free_route and (not tank.llm.is_simulation or not tank.critic_llm.is_simulation):
                    self.app.auth.audit(
                        "run", user_id=context.user_id, workspace_id=context.workspace_id,
                        success=False, details='{"reason":"monetary_admission_required"}',
                    )
                    self._json({
                        "error": "Reale Modellaufrufe benötigen eine geprüfte gemeinsame Geldfreigabe",
                        "error_code": "monetary_admission_required",
                    }, 503)
                    return
                if free_route:
                    # A separate, ephemeral pipeline cannot inherit external tools,
                    # workspace memory, paid adapters, or background consolidation.
                    main_adapter = tank.llm.delegate
                    critic_adapter = tank.critic_llm.delegate
                    if critic_adapter is main_adapter:
                        critic_adapter = OpenRouterFreeLLM(model=main_adapter.model)
                    tank = TankAI(
                        llm=main_adapter, critic_llm=critic_adapter,
                        require_independent_critic=tank.require_independent_critic,
                        require_research_evidence=True, max_retries=0,
                        max_llm_calls_per_run=14, verbose=False,
                        memory_db=None, use_ltm=False, enable_tools=False,
                        run_store_path=None, parallel=parallel,
                    )
                    tank.tools.register_defaults(enable_web_research=False)
                tank.parallel = parallel
                def admit_provider_call(identity: str) -> None:
                    if free_route:
                        self.app.authorize_openrouter_free(context)
                        self.app.consume_openrouter_free_quota()
                    else:
                        if pilot is not None:
                            pilot.authorize(context, self.app.auth)
                        self.app.provider_limiter.consume(context.user_id, identity)

                tank.llm_call_budget.set_call_guard(admit_provider_call)
                reset_llm_response_identities(tank.llm)
                reset_llm_response_identities(tank.critic_llm)
                try:
                    with (openrouter_free_scope() if free_route else
                          pilot.scope(context, self.app.auth, tank) if pilot else nullcontext(None)) as pilot_job_id:
                        if pilot is not None:
                            sources = pilot.sources_for(context, self.app.auth)
                            result = tank.run(goal_description=goal, definition_of_done=dod,
                                              supplied_sources=sources)
                        else:
                            result = tank.run(goal_description=goal, definition_of_done=dod)
                finally:
                    tank.llm_call_budget.set_call_guard(None)
                configured_main_llm = tank.main_llm_identity
                configured_critic_llm = tank.critic_llm_identity
                response_main_llms = llm_response_identities(tank.llm)
                response_critic_llms = llm_response_identities(tank.critic_llm)
                model_identity_verified = result.execution_mode == "live"
                if model_identity_verified and (
                        not response_main_llms or not response_critic_llms):
                    self._json({
                        "error": "Hauptmodell oder Critic hat keine belastbare Modellidentität bestätigt",
                        "error_code": "model_identity_unconfirmed",
                    }, 502)
                    return
                if model_identity_verified and (
                        len(response_main_llms) != 1 or len(response_critic_llms) != 1):
                    self._json({
                        "error": "Die bestätigte Modellidentität wechselte innerhalb des Runs",
                        "error_code": "model_identity_changed_during_run",
                    }, 502)
                    return
                response_main_llm = response_main_llms[0] if response_main_llms else None
                response_critic_llm = response_critic_llms[0] if response_critic_llms else None
                if (model_identity_verified and response_main_llm == response_critic_llm
                        and (not free_route or tank.require_independent_critic)):
                    self._json({
                        "error": "Hauptmodell und Critic haben dieselbe Modellidentität bestätigt",
                        "error_code": "critic_identity_not_independent",
                    }, 502)
                    return
                displayed_main_llm = response_main_llm or configured_main_llm
                displayed_critic_llm = response_critic_llm or configured_critic_llm
                plan_data = None
                if result.plan:
                    plan_data = {
                        "rationale": result.plan.rationale,
                        "parse_fallback": result.plan.parse_fallback,
                        "parse_error": result.plan.parse_error,
                        "steps": [{
                            "specialist_type": step.specialist_type,
                            "description": step.description,
                            "status": step.status.value if hasattr(step.status, "value") else str(step.status),
                        } for step in result.plan.steps],
                    }
                receipts = [{
                    "actor": receipt.actor.value if hasattr(receipt.actor, "value") else str(receipt.actor),
                    "action": receipt.action,
                    "success": receipt.success,
                    "output_summary": receipt.output_summary,
                    "details": receipt.details,
                } for receipt in result.receipts]
                payload = {
                    "run_id": result.goal_id,
                    "workspace_id": context.workspace_id,
                    "goal": goal,
                    "final_answer": result.final_answer,
                    "status": result.status.value if hasattr(result.status, "value") else str(result.status),
                    "execution_mode": result.execution_mode,
                    "duration_seconds": result.duration_seconds,
                    "receipts_count": len(result.receipts),
                    "receipts": receipts,
                    "plan": plan_data,
                    "main_llm": displayed_main_llm,
                    "critic_llm": displayed_critic_llm,
                    "observed_main_llms": list(response_main_llms),
                    "observed_critic_llms": list(response_critic_llms),
                    "configured_main_llm": configured_main_llm,
                    "configured_critic_llm": configured_critic_llm,
                    "model_identity_verified": model_identity_verified,
                    "critic_independent": (
                        displayed_main_llm != displayed_critic_llm
                        if model_identity_verified else tank.critic_independent
                    ),
                    "verification_passed": result.verification_passed,
                    "release_ready": result.release_ready and not free_route,
                    "plan_gate_passed": result.plan_gate_passed,
                    "failed_step_ids": result.failed_step_ids,
                    "web_research": result.web_research_provider,
                    "source_ids": result.source_ids,
                    "source_urls": result.source_urls,
                    "ltm": tank.ltm.summary() if tank.ltm else "",
                }
                if free_route:
                    payload["answer_mode"] = "free_agent"
                    payload["free_model_admission"] = {
                        "per_minute": 20, "per_day": 50,
                        "run_calls": tank.llm_call_budget.snapshot(),
                        "external_tools_enabled": False,
                    }
                if pilot is not None:
                    payload["monetary_admission"] = pilot.status(pilot_job_id)
                    payload["evidence_mode"] = "supplied"
                    payload["source_approval_id"] = sources.approval_id
                runtime.history.append(payload)
            self.app.auth.audit("run", user_id=context.user_id, workspace_id=context.workspace_id, success=True, details=json.dumps({"goal_id": result.goal_id, "status": payload["status"]}))
            self._json(payload)
        except FreeRouterForbidden:
            self.app.auth.audit("run", user_id=context.user_id, workspace_id=context.workspace_id,
                                success=False, details='{"reason":"free_owner_membership_changed"}')
            self._json({"error": "OpenRouter-Free ist für diesen Zugang nicht mehr freigegeben"}, 403)
        except OwnerPilotForbidden:
            self.app.auth.audit("run", user_id=context.user_id, workspace_id=context.workspace_id,
                                success=False, details='{"reason":"owner_pilot_membership_changed"}')
            self._json({"error": "Besitzerberechtigung ist nicht mehr gültig"}, 403)
        except BudgetDenied:
            self.app.auth.audit("run", user_id=context.user_id, workspace_id=context.workspace_id,
                                success=False, details='{"reason":"owner_pilot_budget_denied"}')
            self._json({"error": "Der Pilot ist durch seine Geld-, Auftrags- oder Zeitgrenze gesperrt"}, 429)
        except (BudgetStateError, DispatchDenied, PricingError):
            self.app.auth.audit("run", user_id=context.user_id, workspace_id=context.workspace_id,
                                success=False, details='{"reason":"owner_pilot_admission_unavailable"}')
            self._json({"error": "Sichere Pilotfreigabe ist derzeit nicht möglich"}, 503)
        except LLMRateLimitExceeded as exc:
            self.app.auth.audit(
                "run",
                user_id=context.user_id,
                workspace_id=context.workspace_id,
                success=False,
                details=json.dumps({
                    "reason": "provider_rate_limit",
                    "provider": exc.provider,
                    "retry_after_seconds": exc.retry_after_seconds,
                }),
            )
            self._json(
                {
                    "error": "Provider-Rate-Limit erreicht. Später erneut versuchen.",
                    "provider": exc.provider,
                    "retry_after_seconds": exc.retry_after_seconds,
                },
                429,
                headers={"Retry-After": str(exc.retry_after_seconds)},
            )
        except WorkspaceRuntimeUnavailable:
            self._runtime_unavailable()
        except Exception:
            self.app.auth.audit("run", user_id=context.user_id, workspace_id=context.workspace_id, success=False)
            self._internal_error("run")


def _startup_failure_handler(error: Exception):
    # Keep the port reachable for a failed startup, without creating any
    # unauthenticated application or leaking exception text/configuration.
    diagnostic = {"ok": False, "error": "Kontospeicher konnte nicht gestartet werden", "startup_stage": "initialization", "error_type": type(error).__name__}
    if isinstance(error, AuthStateUnavailable):
        diagnostic["startup_stage"] = error.stage
        diagnostic["upstream_status"] = error.status
    elif isinstance(error, (ValueError, KeyError)):
        diagnostic["startup_stage"] = "configuration"

    class StartupFailureHandler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            result = diagnostic if urlsplit(self.path).path == "/api/health" else {"ok": False, "error": "TankAI startet nicht"}
            body = json.dumps(result, ensure_ascii=False).encode()
            self.send_response(503)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        do_POST = do_GET

    return StartupFailureHandler


def main() -> None:
    host = _env("TANKAI_HOST", "127.0.0.1") or "127.0.0.1"
    port = _safe_int("TANKAI_PORT", 8765, 1, 65535)
    try:
        app = AppContext.from_env(host)
    except Exception as error:
        print("[web] startup failed; account access remains disabled")
        traceback.print_exc()
        diagnostic_server = HTTPServer((host, port), _startup_failure_handler(error))
        try:
            diagnostic_server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            diagnostic_server.server_close()
        return
    if app.auth_mode == "session" and app.auth.user_count() == 0:
        print("[web] WARNUNG: Keine Benutzer vorhanden. Zuerst auth_cli create-user ausführen.")
    server = ThreadedHTTPServer((host, port), Handler, app=app)
    requested = threading.Event()
    previous_signals = {}
    try:
        if threading.current_thread() is threading.main_thread():
            handler = _shutdown_handler(server, requested)
            for signum in (signal.SIGINT, signal.SIGTERM):
                previous_signals[signum] = signal.getsignal(signum)
                signal.signal(signum, handler)
        print(f"TankAI Web-UI → http://{host}:{port}  (Auth: {app.auth_mode}, Registrierung: {'an' if app.allow_registration else 'aus'})")
        print("Ctrl+C zum Beenden")
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        requested.set()
        server.begin_draining()
        try:
            # This main-thread serve_forever already returned or unwound.
            # shutdown() here could deadlock if startup failed before it ran.
            server.server_close()
        finally:
            for signum, previous in previous_signals.items():
                signal.signal(signum, previous)
    print("\nStopped.")


if __name__ == "__main__":
    main()
