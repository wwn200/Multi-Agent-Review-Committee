import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
import yaml


class LLMClient:
    """Provider-selecting LLM client with a common text-generation interface."""

    PROVIDER_ALIASES = {
        "openai": "openai",
        "anthropic": "anthropic",
        "gemini": "gemini",
        "google": "gemini",
        "deepseek": "deepseek",
        "qwen": "qwen",
        "qianwen": "qwen",
        "dashscope": "qwen",
    }
    API_KEY_ENV_VARS = {
        "openai": ("OPENAI_API_KEY",),
        "anthropic": ("ANTHROPIC_API_KEY",),
        "gemini": ("GEMINI_API_KEY", "GOOGLE_API_KEY"),
        "deepseek": ("DEEPSEEK_API_KEY",),
        "qwen": ("DASHSCOPE_API_KEY", "QWEN_API_KEY", "QIANWEN_API_KEY"),
    }
    OPENAI_COMPATIBLE_BASE_URLS = {
        "deepseek": "https://api.deepseek.com",
        "qwen": "https://dashscope-intl.aliyuncs.com/compatible-mode/v1",
    }

    def __init__(self, settings_path: str | Path | None = None) -> None:
        load_dotenv()

        if settings_path is None:
            project_root = Path(__file__).resolve().parents[2]
            settings_path = project_root / "config" / "setting.yaml"

        with Path(settings_path).open("r", encoding="utf-8") as file:
            settings = yaml.safe_load(file)

        llm_settings = settings.get("llm") if isinstance(settings, dict) else None
        if not isinstance(llm_settings, dict):
            raise ValueError("LLM settings must define an 'llm' mapping.")

        provider = llm_settings.get("provider")
        if not isinstance(provider, str) or not provider.strip():
            raise ValueError("LLM settings must define a non-empty provider.")
        provider = provider.strip().lower()
        if provider not in self.PROVIDER_ALIASES:
            supported = ", ".join(sorted(self.PROVIDER_ALIASES))
            raise ValueError(
                f"Unsupported LLM provider '{provider}'. Supported providers: "
                f"{supported}."
            )
        self.provider = self.PROVIDER_ALIASES[provider]

        model = llm_settings.get("default_model")
        if not isinstance(model, str) or not model.strip():
            raise ValueError("LLM settings must define a non-empty default_model.")
        self.model = model.strip()

        key_names = self.API_KEY_ENV_VARS[self.provider]
        api_key = None
        for name in key_names:
            api_key = os.getenv(name)
            if api_key:
                break
        if not api_key:
            expected = " or ".join(key_names)
            raise ValueError(
                f"API key is not set. Add {expected} to your .env file."
            )

        if self.provider in {"openai", "deepseek", "qwen"}:
            try:
                from openai import OpenAI
            except ImportError as exc:
                raise RuntimeError(
                    "The Openai provider requires the 'openai' package."
                ) from exc
            client_options: dict[str, Any] = {"api_key": api_key}
            if self.provider in self.OPENAI_COMPATIBLE_BASE_URLS:
                client_options["base_url"] = self.OPENAI_COMPATIBLE_BASE_URLS[
                    self.provider
                ]
            self.client = OpenAI(**client_options)
        elif self.provider == "anthropic":
            try:
                from anthropic import Anthropic
            except ImportError as exc:
                raise RuntimeError(
                    "The Anthropic provider requires the 'anthropic' package."
                ) from exc
            self.client = Anthropic(api_key=api_key)
        else:
            try:
                from google import genai
                from google.genai import types
            except ImportError as exc:
                raise RuntimeError(
                    "The Gemini provider requires the 'google-genai' package."
                ) from exc
            self.client = genai.Client(api_key=api_key)
            self._gemini_types = types

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
    ) -> str:
        """Generate a text response from the configured provider."""
        if self.provider == "openai":
            response = self.client.responses.create(
                model=self.model,
                instructions=system_prompt,
                input=user_prompt,
            )
            return response.output_text

        if self.provider in {"deepseek", "qwen"}:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            )
            content = response.choices[0].message.content
            if not isinstance(content, str):
                raise RuntimeError(
                    f"{self.provider} returned no text content."
                )
            return content

        if self.provider == "anthropic":
            response = self.client.messages.create(
                model=self.model,
                max_tokens=4096,
                system=system_prompt,
                messages=[{"role": "user", "content": user_prompt}],
            )
            return "".join(
                block.text
                for block in response.content
                if getattr(block, "type", None) == "text"
            )

        response = self.client.models.generate_content(
            model=self.model,
            contents=user_prompt,
            config=self._gemini_types.GenerateContentConfig(
                system_instruction=system_prompt,
            ),
        )
        if not isinstance(response.text, str):
            raise RuntimeError("Gemini returned no text content.")
        return response.text
