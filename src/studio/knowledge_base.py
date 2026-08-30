"""Module 9: Knowledge Base.

Reusable production memory: companies, policies, economic concepts,
historical timelines, industries, statistics, people, recurring
explanations, analogies, and sources. Every other module should check here
before asking the LLM to regenerate something the studio already knows and
has verified.

Storage is intentionally simple: one JSON file per `KnowledgeType` under
`data/knowledge_base/`, keyed by entry id. No database dependency is
needed for a studio of this size, and the format is trivial to inspect,
diff, or migrate later.
"""

from __future__ import annotations

import json
import threading
from pathlib import Path

from studio import config
from studio.models import KnowledgeEntry, KnowledgeType
from studio.util import utc_now_iso


class KnowledgeBase:
    def __init__(self, storage_dir: Path | None = None) -> None:
        self.storage_dir = storage_dir or config.knowledge_base_dir()
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()

    # -- storage plumbing ---------------------------------------------------

    def _file_for(self, knowledge_type: str) -> Path:
        return self.storage_dir / f"{knowledge_type}.json"

    def _load_type(self, knowledge_type: str) -> dict[str, dict]:
        path = self._file_for(knowledge_type)
        if not path.exists():
            return {}
        with path.open("r", encoding="utf-8") as fh:
            return json.load(fh)

    def _save_type(self, knowledge_type: str, entries: dict[str, dict]) -> None:
        path = self._file_for(knowledge_type)
        with path.open("w", encoding="utf-8") as fh:
            json.dump(entries, fh, ensure_ascii=False, indent=2, sort_keys=True)

    # -- CRUD -----------------------------------------------------------------

    def add(self, entry: KnowledgeEntry) -> KnowledgeEntry:
        with self._lock:
            entries = self._load_type(entry.knowledge_type)
            entries[entry.id] = entry.to_dict()
            self._save_type(entry.knowledge_type, entries)
        return entry

    def get(self, entry_id: str, knowledge_type: str) -> KnowledgeEntry | None:
        entries = self._load_type(knowledge_type)
        raw = entries.get(entry_id)
        return KnowledgeEntry.from_dict(raw) if raw else None

    def update(self, entry: KnowledgeEntry) -> KnowledgeEntry:
        entry.updated_at = utc_now_iso()
        with self._lock:
            entries = self._load_type(entry.knowledge_type)
            entries[entry.id] = entry.to_dict()
            self._save_type(entry.knowledge_type, entries)
        return entry

    def delete(self, entry_id: str, knowledge_type: str) -> bool:
        with self._lock:
            entries = self._load_type(knowledge_type)
            if entry_id not in entries:
                return False
            del entries[entry_id]
            self._save_type(knowledge_type, entries)
        return True

    # -- query ------------------------------------------------------------

    def list_by_type(self, knowledge_type: str) -> list[KnowledgeEntry]:
        entries = self._load_type(knowledge_type)
        return [KnowledgeEntry.from_dict(v) for v in entries.values()]

    def all(self) -> list[KnowledgeEntry]:
        results: list[KnowledgeEntry] = []
        for kt in KnowledgeType:
            results.extend(self.list_by_type(kt.value))
        return results

    def find_by_name(self, name: str, knowledge_type: str) -> KnowledgeEntry | None:
        needle = name.strip().lower()
        for entry in self.list_by_type(knowledge_type):
            if entry.name.strip().lower() == needle:
                return entry
        return None

    def search(
        self,
        query: str,
        knowledge_type: str | None = None,
        tags: list[str] | None = None,
    ) -> list[KnowledgeEntry]:
        """Keyword search over name/content/tags. No embeddings dependency
        is required for a studio-sized knowledge base; swap in a vector
        index later without changing callers if it ever needs one."""
        pool = self.list_by_type(knowledge_type) if knowledge_type else self.all()
        needle = query.strip().lower()
        wanted_tags = {t.lower() for t in (tags or [])}

        def matches(entry: KnowledgeEntry) -> bool:
            haystack = f"{entry.name} {entry.content} {' '.join(entry.tags)}".lower()
            text_ok = needle in haystack if needle else True
            tags_ok = wanted_tags.issubset({t.lower() for t in entry.tags}) if wanted_tags else True
            return text_ok and tags_ok

        return [e for e in pool if matches(e)]

    # -- reuse-first helper --------------------------------------------------

    def get_or_create(
        self,
        knowledge_type: str,
        name: str,
        content_factory,
        tags: list[str] | None = None,
        source_ids: list[str] | None = None,
    ) -> tuple[KnowledgeEntry, bool]:
        """Look up a verified entry by name first; only call
        `content_factory()` (typically an LLM call) when nothing reusable
        exists. Returns (entry, was_reused)."""
        existing = self.find_by_name(name, knowledge_type)
        if existing is not None and existing.verified:
            return existing, True

        content = content_factory()
        entry = KnowledgeEntry(
            knowledge_type=knowledge_type,
            name=name,
            content=content,
            tags=tags or [],
            source_ids=source_ids or [],
        )
        return self.add(entry), False
