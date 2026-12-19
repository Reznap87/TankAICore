"""Opt-in NVIDIA hosted prototype endpoint. No automatic key rotation."""
from __future__ import annotations

import os
from typing import Callable

from .llm import OpenAILLM, _openai_text, _record_response_model
from .request_dispatch import DispatchDenied
from .response_limits import bounded_text, bounded_transport

NVIDIA_URL = "https://integrate.api.nvidia.com/v1"
NVIDIA_MODEL = "openai/gpt-oss-20b"
NVIDIA_GLM_MODEL = "z-ai/glm-5.3-flash"
NVIDIA_MODELS = frozenset({NVIDIA_MODEL, NVIDIA_GLM_MODEL})

# Free text/chat models published on the NVIDIA NIM preview page (28 models,
# of which these accept chat input). ids: provider value sent by the client;
# model: model id accepted by the API; max_tokens: per-model ceiling;
# label: human readable name; modalities: what the client may send.
# Specialised preview services (deciders, NER, pose, audio, tabular, guard)
# are intentionally not chat models and stay out of the selector.
NVIDIA_FREE_CHAT_CATALOG: dict[str, tuple[str, int, str, str]] = {
    "nvidia_free": (NVIDIA_MODEL, 512, "GPT-OSS-20B", "text"),
    "nvidia_glm": (NVIDIA_GLM_MODEL, 1024, "GLM 5.3 Flash", "text"),
    "inkling-2-mini": ("thinkingmachines/inkling-2-mini", 512, "Inkling 2 Mini", "text+image"),
    "inkling-2-small": ("thinkingmachines/inkling-2-small", 512, "Inkling 2 Small", "text+image"),
    "kimi-k3.1-pro": ("moonshotai/kimi-k3_1-pro", 512, "Kimi K3.1 Pro", "text"),
    "nemotron-3.5-bolt-e4b": ("nvidia/nemotron-3.5-bolt-e4b", 512, "Nemotron 3.5 Bolt E4B", "text"),
    "minimax-m3.1-flash": ("minimaxai/minimax-m3.1-flash", 512, "MiniMax-M3.1 Flash", "text+image"),
    "nemotron-3.5-super-vl-120b-a12b": ("nvidia/nemotron-3.5-super-vl-120b-a12b", 1024, "Nemotron 3.5 Super VL", "text+image"),
    "step-5-preview": ("stepfun-ai/step-5-preview", 1024, "Step 5 Preview", "text+image"),
    "glm-5-3-flash": ("z-ai/glm-5-3-flash", 1024, "GLM 5.3 Flash (Z.ai)", "text"),
    "nemotron-3.5-lightning-30b-a3b": ("nvidia/nemotron-3.5-lightning-30b-a3b", 512, "Nemotron 3.5 Lightning", "text"),
    "laguna-xs-2.1": ("poolside/laguna-xs-2.1", 512, "Laguna XS 2.1", "text"),
    "nemotron-3-ultra-550b-a55b": ("nvidia/nemotron-3-ultra-550b-a55b", 1024, "Nemotron 3 Ultra", "text"),
    "nemotron-3-nano-omni-30b-a3b-reasoning": ("nvidia/nemotron-3-nano-omni-30b-a3b-reasoning", 1024, "Nemotron 3 Nano Omni", "text+image"),
}
NVIDIA_FREE_CHAT_IDS = frozenset(NVIDIA_FREE_CHAT_CATALOG)
NVIDIA_MODELS = frozenset(entry[0] for entry in NVIDIA_FREE_CHAT_CATALOG.values())


def nvidia_free_chat_spec(provider_id: str) -> tuple[str, int] | None:
    """Return (model, max_tokens) for a free NVIDIA chat provider id."""
    if not isinstance(provider_id, str):
        return None
    entry = NVIDIA_FREE_CHAT_CATALOG.get(provider_id)
    if entry is not None:
        return entry[0], entry[1]
    return None


def nvidia_free_chat_modalities(provider_id: str) -> str | None:
    """Return the input modalities of a catalog entry, or None."""
    entry = NVIDIA_FREE_CHAT_CATALOG.get(provider_id) if isinstance(provider_id, str) else None
    return entry[3] if entry is not None else None


def nvidia_free_chat_catalog() -> list[dict]:
    """Bounded, public-safe catalog for the provider selector."""
    return [
        {"id": provider_id, "model": entry[0], "max_tokens": entry[1],
         "label": entry[2], "modalities": entry[3]}
        for provider_id, entry in NVIDIA_FREE_CHAT_CATALOG.items()
    ]


def nvidia_free_enabled() -> bool:
    return os.environ.get("TANKAI_NVIDIA_FREE_ENABLED", "").strip() == "1"


def select_nvidia_key() -> str:
    if not nvidia_free_enabled():
        raise DispatchDenied("NVIDIA prototype is disabled")
    slot = os.environ.get("TANKAI_NVIDIA_KEY_SLOT", "a").strip()
    if slot not in tuple("abcdefgh"):
        raise DispatchDenied("Invalid NVIDIA key slot")
    key = os.environ.get("NVIDIA_API_KEY" + slot, "").strip()
    if not key:
        raise DispatchDenied("NVIDIA prototype key is missing")
    return key


class NvidiaFreeLLM(OpenAILLM):
    """Only allowlisted, documented NVIDIA prototype models; explicit admission per call."""
    provider_name = "nvidia_free"
    requires_request_admission = True

    def __init__(
            self,
            *,
            admit: Callable[[], None],
            model: str = NVIDIA_MODEL,
            max_tokens: int | None = None,
        ) -> None:
            if type(model) is not str or model not in NVIDIA_MODELS:
                raise DispatchDenied("NVIDIA model not allowlisted")
            if not callable(admit):
                raise DispatchDenied("NVIDIA requires server admission")
            self._admit = admit
            self._max_tokens_override = max_tokens if max_tokens is not None else (
                1024 if model == NVIDIA_GLM_MODEL else 512)
            super().__init__(model=model, api_key=select_nvidia_key(),
                             base_url=NVIDIA_URL, max_tokens=self._max_tokens_override,
                             timeout_seconds=30.0, max_retries=0)

    def complete(self, prompt: str, *, system: str = "", **kwargs) -> str:
        if kwargs or not nvidia_free_enabled() or self.model not in NVIDIA_MODELS:
            raise DispatchDenied("Invalid NVIDIA prototype request")
        from openai import DefaultHttpxClient
        import httpx2
        self.observed_model = ""
        messages = ([{"role": "system", "content": system}] if system else [])
        messages.append({"role": "user", "content": prompt})
        wire = bounded_transport(httpx2.HTTPTransport(retries=0, trust_env=False))
        with DefaultHttpxClient(transport=wire, follow_redirects=False, trust_env=False) as transport:
            client = self.client.with_options(max_retries=0, timeout=30.0, http_client=transport)
            if getattr(client, "_client", None) is not transport or client.max_retries != 0:
                raise DispatchDenied("NVIDIA transport is not bounded")
            self._admit()
            response = client.chat.completions.create(
                            model=self.model, messages=messages, temperature=0.2,
                            max_tokens=self.max_tokens
                        )
        if getattr(response, "model", None) != self.model:
            raise DispatchDenied("NVIDIA did not confirm the requested model")
        _record_response_model(self, response)
        return bounded_text(_openai_text(response))
