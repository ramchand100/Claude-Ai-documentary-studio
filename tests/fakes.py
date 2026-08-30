"""Test double for `studio.llm.LLMClient`. No network, no anthropic
package required — every module test runs against this."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any


@dataclass
class Call:
    system: str
    user: str


@dataclass
class FakeLLMClient:
    """Returns canned responses from `json_responses` / `text_responses`
    in order, one per call. Records every call for assertions."""

    json_responses: list[Any] = field(default_factory=list)
    text_responses: list[str] = field(default_factory=list)
    calls: list[Call] = field(default_factory=list)

    def complete(self, *, system: str, user: str, temperature: float | None = None, max_tokens: int | None = None) -> str:
        self.calls.append(Call(system=system, user=user))
        if self.text_responses:
            return self.text_responses.pop(0)
        return json.dumps(self.json_responses.pop(0))

    def complete_json(self, *, system: str, user: str, temperature: float | None = None, max_tokens: int | None = None) -> Any:
        self.calls.append(Call(system=system, user=user))
        return self.json_responses.pop(0)
