import pytest

from tankai.core.nvidia_free import (
    NVIDIA_MODEL, NVIDIA_FREE_CHAT_CATALOG, NVIDIA_FREE_CHAT_IDS,
    NVIDIA_GLM_MODEL, NVIDIA_MODELS, nvidia_free_chat_catalog, nvidia_free_chat_spec,
    select_nvidia_key, nvidia_free_enabled,
)
from tankai.core.request_dispatch import DispatchDenied


def test_disabled_by_default(monkeypatch):
    monkeypatch.delenv("TANKAI_NVIDIA_FREE_ENABLED", raising=False)
    monkeypatch.setenv("NVIDIA_API_KEYa", "dummy")
    assert not nvidia_free_enabled()
    with pytest.raises(DispatchDenied):
        select_nvidia_key()


@pytest.mark.parametrize("slot", list("abcdefgh"))
def test_existing_slots(monkeypatch, slot):
    monkeypatch.setenv("TANKAI_NVIDIA_FREE_ENABLED", "1")
    monkeypatch.setenv("TANKAI_NVIDIA_KEY_SLOT", slot)
    monkeypatch.setenv("NVIDIA_API_KEY" + slot, "dummy")
    assert select_nvidia_key() == "dummy"


def test_no_key_rotation(monkeypatch):
    monkeypatch.setenv("TANKAI_NVIDIA_FREE_ENABLED", "1")
    monkeypatch.setenv("TANKAI_NVIDIA_KEY_SLOT", "a")
    monkeypatch.delenv("NVIDIA_API_KEYa", raising=False)
    monkeypatch.setenv("NVIDIA_API_KEYb", "dummy")
    with pytest.raises(DispatchDenied):
        select_nvidia_key()


def test_invalid_slot(monkeypatch):
    monkeypatch.setenv("TANKAI_NVIDIA_FREE_ENABLED", "1")
    monkeypatch.setenv("TANKAI_NVIDIA_KEY_SLOT", "other")
    with pytest.raises(DispatchDenied):
        select_nvidia_key()


@pytest.fixture
def fake_nvidia(monkeypatch):
    import sys
    from types import SimpleNamespace
    from tankai.core.nvidia_free import NVIDIA_MODEL, NVIDIA_URL

    events = []
    state = SimpleNamespace(model=NVIDIA_MODEL, events=events)

    class Transport:
        def __init__(self, **kwargs):
            assert kwargs["follow_redirects"] is False
            assert kwargs["trust_env"] is False

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

    class Client:
        def __init__(self, **kwargs):
            self._client = kwargs.get("http_client")
            self.max_retries = kwargs.get("max_retries", 0)
            self.base_url = NVIDIA_URL
            self.chat = SimpleNamespace(completions=SimpleNamespace(create=self.create))

        def with_options(self, **kwargs):
            return Client(**kwargs)

        def create(self, **kwargs):
            events.append(("request", kwargs))
            return SimpleNamespace(model=state.model, choices=[SimpleNamespace(
                message=SimpleNamespace(content="synthetic response"))])

    def factory(**kwargs):
        assert kwargs["base_url"] == NVIDIA_URL
        assert kwargs["api_key"] == "synthetic-key"
        assert kwargs["max_retries"] == 0
        return Client(**kwargs)

    monkeypatch.setitem(sys.modules, "openai", SimpleNamespace(
        OpenAI=factory, DefaultHttpxClient=Transport))
    monkeypatch.setenv("TANKAI_NVIDIA_FREE_ENABLED", "1")
    monkeypatch.setenv("TANKAI_NVIDIA_KEY_SLOT", "a")
    monkeypatch.setenv("NVIDIA_API_KEYa", "synthetic-key")
    return state


def test_adapter_requires_admission_before_network(fake_nvidia):
    from tankai.core.nvidia_free import NvidiaFreeLLM

    def deny():
        raise DispatchDenied("synthetic denial")

    adapter = NvidiaFreeLLM(admit=deny)
    with pytest.raises(DispatchDenied):
        adapter.complete("synthetic prompt")
    assert fake_nvidia.events == []


def test_adapter_bounds_request_and_confirms_identity(fake_nvidia):
    from tankai.core.nvidia_free import NvidiaFreeLLM, NVIDIA_MODEL
    from tankai.core.llm import llm_response_identity

    adapter = NvidiaFreeLLM(admit=lambda: fake_nvidia.events.append(("admit", None)))
    assert adapter.complete("synthetic prompt") == "synthetic response"
    assert [e[0] for e in fake_nvidia.events] == ["admit", "request"]
    request = fake_nvidia.events[1][1]
    assert request["model"] == NVIDIA_MODEL
    assert request["max_tokens"] == 512
    assert llm_response_identity(adapter).startswith("nvidia_free:" + NVIDIA_MODEL + ":")
    with pytest.raises(DispatchDenied):
        adapter.complete("synthetic prompt", max_tokens=999)
    assert len(fake_nvidia.events) == 2


def test_adapter_rejects_unconfirmed_model(fake_nvidia):
    from tankai.core.nvidia_free import NvidiaFreeLLM
    from tankai.core.llm import llm_response_identity

    fake_nvidia.model = "unknown/model"
    adapter = NvidiaFreeLLM(admit=lambda: None)
    with pytest.raises(DispatchDenied):
        adapter.complete("synthetic prompt")
    assert llm_response_identity(adapter) is None


def test_glm_uses_same_key_and_bounded_model(fake_nvidia):
    from tankai.core.nvidia_free import NvidiaFreeLLM, NVIDIA_GLM_MODEL
    from tankai.core.llm import llm_response_identity
    fake_nvidia.model = NVIDIA_GLM_MODEL
    adapter = NvidiaFreeLLM(model=NVIDIA_GLM_MODEL, admit=lambda: None)
    assert adapter.complete("synthetic prompt") == "synthetic response"
    request = fake_nvidia.events[0][1]
    assert request["model"] == NVIDIA_GLM_MODEL
    assert request["max_tokens"] == 1024
    assert "extra_body" not in request
    assert llm_response_identity(adapter).startswith("nvidia_free:" + NVIDIA_GLM_MODEL + ":")


@pytest.mark.parametrize("model", ["paid/model", "", None, []])
def test_unlisted_model_rejected(fake_nvidia, model):
    from tankai.core.nvidia_free import NvidiaFreeLLM
    with pytest.raises(DispatchDenied):
        NvidiaFreeLLM(model=model, admit=lambda: None)
    assert fake_nvidia.events == []


def test_provider_api_error_classifier_is_fail_safe_without_openai():
    """The classifier must never raise at import time when openai is missing;
    an empty tuple simply matches nothing and keeps the chat handler valid."""
    from tankai.web.server import _provider_api_error

    classes = _provider_api_error()
    assert isinstance(classes, tuple)
    for exc in (ValueError("x"), RuntimeError("x")):
        assert not isinstance(exc, classes)


def test_provider_api_error_classifier_matches_openai_transport_errors():
    """Provider HTTP/transport failures are classified so the chat handler can
    return a clear 502 instead of falling into the generic 500 path."""
    pytest.importorskip("openai")
    pytest.importorskip("httpx")
    import httpx
    from openai import APIConnectionError, APIStatusError, APITimeoutError
    from tankai.web.server import _provider_api_error

    classes = _provider_api_error()
    assert classes, "openai transport error classes must be available"

    request = httpx.Request("POST", "https://integrate.api.nvidia.com/v1/chat/completions")
    status = APIStatusError("bad request", response=httpx.Response(401, request=request), body=None)
    conn = APIConnectionError(request=request)
    timeout = APITimeoutError(request=request)
    for exc in (status, conn, timeout):
        assert isinstance(exc, classes), f"{type(exc).__name__} must be classified"

    # Non-provider errors must NOT be swallowed by this classifier.
    assert not isinstance(ValueError("x"), classes)


def test_catalog_covers_free_chat_models():
    assert len(NVIDIA_FREE_CHAT_CATALOG) >= 10
    for provider_id, entry in NVIDIA_FREE_CHAT_CATALOG.items():
        assert type(provider_id) is str and provider_id
        model, max_tokens, label, modalities = entry
        assert model in NVIDIA_MODELS
        assert max_tokens in (512, 1024)
        assert label and model != ""
        assert modalities in ("text", "text+image")
    assert {"nvidia_free", "nvidia_glm"} <= set(NVIDIA_FREE_CHAT_CATALOG)
    assert "inkling-2-small" in NVIDIA_FREE_CHAT_CATALOG
    assert sum(1 for e in NVIDIA_FREE_CHAT_CATALOG.values() if e[3] == "text+image") >= 4
    assert NVIDIA_FREE_CHAT_IDS == set(NVIDIA_FREE_CHAT_CATALOG)


def test_spec_and_catalog_agree():
    assert nvidia_free_chat_spec("nvidia_free") == (NVIDIA_MODEL, 512)
    assert nvidia_free_chat_spec("nvidia_glm") == (NVIDIA_GLM_MODEL, 1024)
    public = {item["id"]: item for item in nvidia_free_chat_catalog()}
    assert set(public) == set(NVIDIA_FREE_CHAT_CATALOG)
    for provider_id, (model, max_tokens, _label, modalities) in NVIDIA_FREE_CHAT_CATALOG.items():
        assert nvidia_free_chat_spec(provider_id) == (model, max_tokens)
        assert public[provider_id]["model"] == model
        assert public[provider_id]["max_tokens"] == max_tokens
        assert public[provider_id]["modalities"] == modalities
    assert nvidia_free_chat_spec("not-a-model") is None
    assert nvidia_free_chat_spec(None) is None
    assert nvidia_free_chat_spec(7) is None
