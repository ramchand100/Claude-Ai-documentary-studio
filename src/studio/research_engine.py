"""Module 2: Research Engine.

Collects information for a topic, prioritizing trusted source types
(government publications, SBP, PBS, official/annual reports, academic
research, international organizations, multiple reputable news sources),
attaches a citation to every claim, and flags disagreement between
sources.

This module never calls the internet itself. Retrieval is injected via
the `SearchProvider` protocol, keeping the module swappable: plug in a
real search/API backend (SBP data portal, a news API, a vector index over
scraped reports, ...) without changing anything else in the pipeline. With
no provider configured it falls back to an explicit "knowledge synthesis"
mode that caps confidence and is honest about needing human verification
rather than fabricating citations.
"""

from __future__ import annotations

from typing import Protocol

from studio.base import BaseModule
from studio.models import ResearchDossier, ResearchFinding, Source

_ROLE = "research_engine/role.md"


class SearchProvider(Protocol):
    """Anything that can turn a query into candidate evidence snippets."""

    def search(self, query: str) -> list[dict]:
        """Return a list of {title, publisher, url, snippet, published_date,
        source_type}. Implementations decide how (API, scraper, index)."""
        ...


class ResearchEngine(BaseModule):
    def __init__(self, *args, search_provider: SearchProvider | None = None, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.search_provider = search_provider

    def research_topic(self, topic: str) -> ResearchDossier:
        reused_knowledge = []
        if self.kb is not None:
            reused_knowledge = self.kb.search(topic)

        knowledge_json = [{"name": k.name, "content": k.content, "type": k.knowledge_type} for k in reused_knowledge]

        if self.search_provider is not None:
            dossier = self._research_with_evidence(topic, knowledge_json)
        else:
            dossier = self._research_without_evidence(topic, knowledge_json)

        dossier.knowledge_reused = [k.id for k in reused_knowledge]
        return dossier

    def _research_with_evidence(self, topic: str, knowledge_json: list[dict]) -> ResearchDossier:
        evidence = self.search_provider.search(topic)  # type: ignore[union-attr]
        system = self.system_prompt(_ROLE)
        user = self.prompts.render(
            "research_engine/research_with_evidence.md",
            topic=topic,
            evidence_json=evidence,
            knowledge_json=knowledge_json,
        )
        result = self.llm.complete_json(system=system, user=user)

        sources_by_title: dict[str, Source] = {}
        for raw_src in result.get("sources_used", []):
            src = Source(
                title=raw_src["title"],
                publisher=raw_src.get("publisher", ""),
                source_type=raw_src.get("source_type", "other"),
                url=raw_src.get("url", ""),
                published_date=raw_src.get("published_date", ""),
                reliability_tier=raw_src.get("reliability_tier", "medium"),
            )
            sources_by_title[src.title] = src

        findings = []
        for raw_finding in result.get("findings", []):
            source_ids = [
                sources_by_title[t].id for t in raw_finding.get("source_titles", []) if t in sources_by_title
            ]
            findings.append(
                ResearchFinding(
                    statement=raw_finding["statement"],
                    source_ids=source_ids,
                    confidence=raw_finding.get("confidence", "low"),
                    is_contested=raw_finding.get("is_contested", False),
                    conflict_notes=raw_finding.get("conflict_notes", ""),
                )
            )

        return ResearchDossier(
            topic=topic,
            findings=findings,
            sources=list(sources_by_title.values()),
            open_questions=result.get("open_questions", []),
        )

    def _research_without_evidence(self, topic: str, knowledge_json: list[dict]) -> ResearchDossier:
        system = self.system_prompt(_ROLE)
        user = self.prompts.render(
            "research_engine/research_without_evidence.md",
            topic=topic,
            knowledge_json=knowledge_json,
        )
        result = self.llm.complete_json(system=system, user=user)

        findings = []
        for raw_finding in result.get("findings", []):
            findings.append(
                ResearchFinding(
                    statement=raw_finding["statement"],
                    source_ids=[],
                    confidence=raw_finding.get("confidence", "unverified"),
                    is_contested=raw_finding.get("is_contested", False),
                    conflict_notes=raw_finding.get("conflict_notes", ""),
                )
            )

        open_questions = list(result.get("open_questions", []))
        open_questions.append(
            "No search provider was connected for this run — every finding above "
            "needs manual verification against a primary source before publication."
        )
        return ResearchDossier(topic=topic, findings=findings, sources=[], open_questions=open_questions)

    # -- utilities --------------------------------------------------------

    @staticmethod
    def unresolved_conflicts(dossier: ResearchDossier) -> list[ResearchFinding]:
        return [f for f in dossier.findings if f.is_contested]

    @staticmethod
    def single_source_claims(dossier: ResearchDossier) -> list[ResearchFinding]:
        """Findings backed by exactly one source — flagged per the 'never
        rely on one source' rule so a human can decide whether to chase a
        second source before the claim goes in a script."""
        return [f for f in dossier.findings if len(f.source_ids) == 1]
