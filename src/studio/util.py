"""Small shared helpers used across every module.

Kept deliberately tiny: id generation, timestamps, and pulling a JSON
object/array out of an LLM response even when the model wraps it in prose
or a markdown code fence.
"""

from __future__ import annotations

import json
import re
import uuid
from dataclasses import asdict, fields, is_dataclass
from datetime import datetime, timezone
from typing import Any, TypeVar

T = TypeVar("T")

_JSON_FENCE_RE = re.compile(r"```(?:json)?\s*(.*?)\s*```", re.DOTALL)


def new_id(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:12]}"


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def extract_json(text: str) -> Any:
    """Best-effort extraction of a JSON value from raw LLM output.

    Tries, in order: the whole string, the contents of a ```json fence,
    then the widest {...} or [...] span in the text. Raises ValueError if
    nothing parses.
    """
    text = text.strip()
    candidates: list[str] = [text]

    fence_match = _JSON_FENCE_RE.search(text)
    if fence_match:
        candidates.append(fence_match.group(1).strip())

    first_obj, last_obj = text.find("{"), text.rfind("}")
    if first_obj != -1 and last_obj != -1 and last_obj > first_obj:
        candidates.append(text[first_obj : last_obj + 1])

    first_arr, last_arr = text.find("["), text.rfind("]")
    if first_arr != -1 and last_arr != -1 and last_arr > first_arr:
        candidates.append(text[first_arr : last_arr + 1])

    for candidate in candidates:
        try:
            return json.loads(candidate)
        except (json.JSONDecodeError, ValueError):
            continue

    raise ValueError(f"Could not extract JSON from LLM response: {text[:200]!r}...")


def dataclass_to_dict(obj: Any) -> dict[str, Any]:
    if not is_dataclass(obj):
        raise TypeError(f"{obj!r} is not a dataclass instance")
    return asdict(obj)


def dataclass_from_dict(cls: type[T], data: dict[str, Any]) -> T:
    """Build a dataclass from a dict, ignoring unknown keys and filling
    missing keys with the field's default (if any)."""
    known = {f.name for f in fields(cls)}  # type: ignore[arg-type]
    filtered = {k: v for k, v in data.items() if k in known}
    return cls(**filtered)  # type: ignore[call-arg]
