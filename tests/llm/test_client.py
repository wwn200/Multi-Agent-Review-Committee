import sys
import types
from types import SimpleNamespace

import pytest
import yaml

import src.llm.client as llm_client_module
from src.llm.client import LLMClient


def _write_settings(tmp_path, provider, model="test-model"):
    settings_path = tmp_path / "setting.yaml"
    settings_path.write_text(
        yaml.safe_dump({"llm": {"provider": provider, "default_model": model}}),
        encoding="utf-8",
    )
    return settings_path


@pytest.mark.api
def test_llm_generate():
    llm = LLMClient()

    response = llm.generate(
        system_prompt="You are a helpful assistant.",
        user_prompt="Say something you want (around 100 words)."
    )

    assert response is not None
    assert isinstance(response, str)
    assert len(response) > 0


@pytest.mark.parametrize(
    ("provider", "key_name", "base_url"),
    [
        ("deepseek", "DEEPSEEK_API_KEY", "https://api.deepseek.com"),
        (
            "qianwen",
            "DASHSCOPE_API_KEY",
            "https://dashscope-intl.aliyuncs.com/compatible-mode/v1",
        ),
    ],
)
def test_openai_compatible_providers_use_configured_model_and_env_key(
    tmp_path,
    monkeypatch,
    provider,
    key_name,
    base_url,
):
    settings_path = _write_settings(tmp_path, provider)
    monkeypatch.setattr(llm_client_module, "load_dotenv", lambda: None)
    monkeypatch.setenv(key_name, "test-api-key")
    calls = {}

    def create_completion(**kwargs):
        calls["completion"] = kwargs
        return SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content="answer"))]
        )

    def create_client(**kwargs):
        calls["client"] = kwargs
        return SimpleNamespace(
            chat=SimpleNamespace(
                completions=SimpleNamespace(create=create_completion),
            ),
        )

    monkeypatch.setattr(llm_client_module, "OpenAI", create_client)
    llm = LLMClient(settings_path=settings_path)

    assert llm.generate("system", "user") == "answer"
    assert calls["client"] == {"api_key": "test-api-key", "base_url": base_url}
    assert calls["completion"]["model"] == "test-model"
    assert calls["completion"]["messages"] == [
        {"role": "system", "content": "system"},
        {"role": "user", "content": "user"},
    ]


def test_anthropic_provider_uses_native_messages_api(tmp_path, monkeypatch):
    settings_path = _write_settings(tmp_path, "anthropic")
    monkeypatch.setattr(llm_client_module, "load_dotenv", lambda: None)
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-api-key")
    calls = {}

    def create_message(**kwargs):
        calls.update(kwargs)
        return SimpleNamespace(
            content=[SimpleNamespace(type="text", text="answer")],
        )

    anthropic_module = types.ModuleType("anthropic")
    anthropic_module.Anthropic = lambda **kwargs: SimpleNamespace(
        messages=SimpleNamespace(create=create_message),
    )
    monkeypatch.setitem(sys.modules, "anthropic", anthropic_module)

    llm = LLMClient(settings_path=settings_path)

    assert llm.generate("system", "user") == "answer"
    assert calls["model"] == "test-model"
    assert calls["system"] == "system"
    assert calls["messages"] == [{"role": "user", "content": "user"}]


def test_gemini_provider_uses_native_generate_content_api(tmp_path, monkeypatch):
    settings_path = _write_settings(tmp_path, "gemini")
    monkeypatch.setattr(llm_client_module, "load_dotenv", lambda: None)
    monkeypatch.setenv("GEMINI_API_KEY", "test-api-key")
    calls = {}

    def generate_content(**kwargs):
        calls.update(kwargs)
        return SimpleNamespace(text="answer")

    google_module = types.ModuleType("google")
    google_module.__path__ = []
    genai_module = types.ModuleType("google.genai")
    genai_module.Client = lambda **kwargs: SimpleNamespace(
        models=SimpleNamespace(generate_content=generate_content),
    )
    genai_types = types.ModuleType("google.genai.types")
    genai_types.GenerateContentConfig = lambda **kwargs: kwargs
    genai_module.types = genai_types
    google_module.genai = genai_module
    monkeypatch.setitem(sys.modules, "google", google_module)
    monkeypatch.setitem(sys.modules, "google.genai", genai_module)
    monkeypatch.setitem(sys.modules, "google.genai.types", genai_types)

    llm = LLMClient(settings_path=settings_path)

    assert llm.generate("system", "user") == "answer"
    assert calls["model"] == "test-model"
    assert calls["contents"] == "user"
    assert calls["config"] == {"system_instruction": "system"}


def test_openai_provider_keeps_responses_api(tmp_path, monkeypatch):
    settings_path = _write_settings(tmp_path, "openai")
    monkeypatch.setattr(llm_client_module, "load_dotenv", lambda: None)
    monkeypatch.setenv("OPENAI_API_KEY", "test-api-key")
    calls = {}

    def create_response(**kwargs):
        calls.update(kwargs)
        return SimpleNamespace(output_text="answer")

    monkeypatch.setattr(
        llm_client_module,
        "OpenAI",
        lambda **kwargs: SimpleNamespace(
            responses=SimpleNamespace(create=create_response),
        ),
    )
    llm = LLMClient(settings_path=settings_path)

    assert llm.generate("system", "user") == "answer"
    assert calls == {
        "model": "test-model",
        "instructions": "system",
        "input": "user",
    }


def test_unknown_provider_fails_with_supported_provider_list(tmp_path, monkeypatch):
    settings_path = _write_settings(tmp_path, "unknown")
    monkeypatch.setattr(llm_client_module, "load_dotenv", lambda: None)

    with pytest.raises(ValueError, match="Unsupported LLM provider"):
        LLMClient(settings_path=settings_path)
