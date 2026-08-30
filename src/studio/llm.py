"""LLM access layer.

Every module talks to the model only through the `LLMClient` protocol
defined here, never through the Anthropic SDK directly. That is what makes
each module replaceable/testable in isolation: swap `AnthropicLLMClient`
for any other implementation (a different provider, a recorded fixture, a
human-in-the-loop stub) without touching module code.

Prompts are never inlined in Python. `PromptLibrary` loads the `.md`
templates under `prompts/` and does `$variable` substitution
(`string.Template`), so prompt engineering can be iterated on without a
code change or redeploy.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from string import Template
from typing import Any, Protocol

from studio import config
from studio.util import extract_json


class LLMClient(Protocol):
    """Minimal interface every LLM backend must satisfy."""

    def complete(
        self,
        *,
        system: str,
        user: str,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> str:
        ...

    def complete_json(
        self,
        *,
        system: str,
        user: str,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> Any:
        ...


@dataclass
class AnthropicLLMClient:
    """Default production backend, calling the Anthropic Messages API."""

    model: str | None = None
    research_model: str | None = None
    api_key: str | None = None
    _client: Any = None

    def __post_init__(self) -> None:
        settings = config.settings()["llm"]
        self.model = self.model or settings["model"]
        self.research_model = self.research_model or settings.get("research_model", self.model)

    def _get_client(self) -> Any:
        if self._client is None:
            try:
                import anthropic
            except ImportError as exc:  # pragma: no cover
                raise RuntimeError(
                    "The 'anthropic' package is required to use AnthropicLLMClient. "
                    "Install it with `pip install -r requirements.txt`, or inject a "
                    "different LLMClient implementation."
                ) from exc
            self._client = anthropic.Anthropic(api_key=self.api_key)
        return self._client

    def complete(
        self,
        *,
        system: str,
        user: str,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> str:
        settings = config.settings()["llm"]
        client = self._get_client()
        response = client.messages.create(
            model=self.model,
            max_tokens=max_tokens or settings["max_tokens"],
            temperature=temperature if temperature is not None else settings["temperature"],
            system=system,
            messages=[{"role": "user", "content": user}],
        )
        return "".join(block.text for block in response.content if block.type == "text")

    def complete_json(
        self,
        *,
        system: str,
        user: str,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> Any:
        settings = config.settings()["llm"]
        json_system = (
            system
            + "\n\nRespond with ONLY valid JSON. No prose before or after. "
            "No markdown code fences."
        )
        raw = self.complete(
            system=json_system,
            user=user,
            temperature=temperature if temperature is not None else settings.get("json_temperature", 0.2),
            max_tokens=max_tokens,
        )
        return extract_json(raw)


class PromptLibrary:
    """Loads and renders the `.md` prompt templates under `prompts/`."""

    def __init__(self, base_dir: Any = None) -> None:
        self.base_dir = base_dir or config.prompts_dir()

    def render(self, relative_path: str, **variables: Any) -> str:
        path = self.base_dir / relative_path
        if not path.exists():
            raise FileNotFoundError(f"Prompt template not found: {path}")
        template_text = path.read_text(encoding="utf-8")
        rendered = Template(template_text).safe_substitute(**self._stringify(variables))
        return rendered

    @staticmethod
    def _stringify(variables: dict[str, Any]) -> dict[str, str]:
        out: dict[str, str] = {}
        for key, value in variables.items():
            if isinstance(value, str):
                out[key] = value
            elif value is None:
                out[key] = ""
            elif isinstance(value, (dict, list)):
                out[key] = json.dumps(value, ensure_ascii=False, indent=2)
            else:
                out[key] = str(value)
        return out
