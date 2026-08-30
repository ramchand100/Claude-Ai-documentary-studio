"""Configuration loading.

All tunable behavior (scoring weights, source priorities, language rules,
quality checklists) lives in YAML under `config/`, not in code. This module
is the single place that reads those files, so every module shares one
consistent view of configuration.
"""

from __future__ import annotations

import functools
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
CONFIG_DIR = REPO_ROOT / "config"


def _load_yaml(name: str) -> dict[str, Any]:
    path = CONFIG_DIR / name
    if not path.exists():
        raise FileNotFoundError(f"Missing config file: {path}")
    with path.open("r", encoding="utf-8") as fh:
        return yaml.safe_load(fh) or {}


@functools.lru_cache(maxsize=None)
def settings() -> dict[str, Any]:
    return _load_yaml("settings.yaml")


@functools.lru_cache(maxsize=None)
def scoring_weights() -> dict[str, Any]:
    return _load_yaml("scoring_weights.yaml")


@functools.lru_cache(maxsize=None)
def quality_rules() -> dict[str, Any]:
    return _load_yaml("quality_rules.yaml")


def prompts_dir() -> Path:
    rel = settings().get("paths", {}).get("prompts_dir", "prompts")
    return REPO_ROOT / rel


def knowledge_base_dir() -> Path:
    rel = settings()["knowledge_base"]["storage_dir"]
    path = REPO_ROOT / rel
    path.mkdir(parents=True, exist_ok=True)
    return path


def clear_cache() -> None:
    """Used by tests that swap config files at runtime."""
    settings.cache_clear()
    scoring_weights.cache_clear()
    quality_rules.cache_clear()
