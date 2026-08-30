"""Data models shared by every module.

Plain `dataclasses` on purpose: no external validation dependency is
required to read this file or to run the test suite offline. Every model
has `to_dict`/`from_dict` (via `util.dataclass_to_dict/from_dict`) so it
can be persisted as JSON in the Knowledge Base or written to disk as a
production artifact.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from studio.util import dataclass_from_dict, dataclass_to_dict, new_id, utc_now_iso


class StrEnum(str, Enum):
    def __str__(self) -> str:  # pragma: no cover - cosmetic
        return self.value


# ---------------------------------------------------------------------------
# Module 1: Idea Engine
# ---------------------------------------------------------------------------


class IdeaCategory(StrEnum):
    ECONOMY = "economy"
    BUSINESS = "business"
    GOVERNMENT_POLICY = "government_policy"
    INFRASTRUCTURE = "infrastructure"
    BANKING = "banking"
    EXPORTS = "exports"
    IMPORTS = "imports"
    AGRICULTURE = "agriculture"
    ENERGY = "energy"
    TECHNOLOGY = "technology"
    HEALTHCARE = "healthcare"
    TAXATION = "taxation"
    HOUSING = "housing"
    TRANSPORTATION = "transportation"
    SUPPLY_CHAINS = "supply_chains"
    PAKISTANI_COMPANIES = "pakistani_companies"
    INTERNATIONAL_EVENTS = "international_events"
    BUSINESS_HISTORY = "business_history"
    ECONOMIC_HISTORY = "economic_history"
    CASE_STUDY = "case_study"
    OTHER = "other"


@dataclass
class IdeaScore:
    public_interest: float = 0.0
    evergreen_value: float = 0.0
    educational_value: float = 0.0
    search_demand: float = 0.0
    story_potential: float = 0.0
    visual_potential: float = 0.0
    research_difficulty: float = 0.0
    novelty: float = 0.0
    total: float = 0.0
    rationale: str = ""


@dataclass
class Idea:
    title: str
    summary: str
    category: str = IdeaCategory.OTHER.value
    angle: str = ""
    score: IdeaScore = field(default_factory=IdeaScore)
    is_evergreen: bool = False
    is_trending: bool = False
    suggested_series: str | None = None
    related_ideas: list[str] = field(default_factory=list)
    status: str = "proposed"  # proposed | approved | in_production | published | rejected
    id: str = field(default_factory=lambda: new_id("idea"))
    created_at: str = field(default_factory=utc_now_iso)

    def to_dict(self) -> dict[str, Any]:
        d = dataclass_to_dict(self)
        return d

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Idea":
        data = dict(data)
        if isinstance(data.get("score"), dict):
            data["score"] = dataclass_from_dict(IdeaScore, data["score"])
        return dataclass_from_dict(cls, data)


# ---------------------------------------------------------------------------
# Module 2: Research Engine
# ---------------------------------------------------------------------------


class SourceType(StrEnum):
    GOVERNMENT_PUBLICATION = "government_publication"
    SBP = "sbp"
    PBS = "pbs"
    OFFICIAL_REPORT = "official_report"
    ANNUAL_REPORT = "annual_report"
    ACADEMIC_RESEARCH = "academic_research"
    INTERNATIONAL_ORGANIZATION = "international_organization"
    REPUTABLE_NEWS = "reputable_news"
    OTHER = "other"


@dataclass
class Source:
    title: str
    publisher: str
    source_type: str = SourceType.OTHER.value
    url: str = ""
    published_date: str = ""
    reliability_tier: str = "medium"  # high | medium | low
    id: str = field(default_factory=lambda: new_id("src"))
    retrieved_at: str = field(default_factory=utc_now_iso)


@dataclass
class ResearchFinding:
    statement: str
    source_ids: list[str] = field(default_factory=list)
    confidence: str = "medium"  # high | medium | low | unverified
    is_contested: bool = False
    conflict_notes: str = ""
    id: str = field(default_factory=lambda: new_id("finding"))


@dataclass
class ResearchDossier:
    topic: str
    findings: list[ResearchFinding] = field(default_factory=list)
    sources: list[Source] = field(default_factory=list)
    open_questions: list[str] = field(default_factory=list)
    knowledge_reused: list[str] = field(default_factory=list)  # KB entry ids reused
    id: str = field(default_factory=lambda: new_id("dossier"))
    created_at: str = field(default_factory=utc_now_iso)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "topic": self.topic,
            "findings": [dataclass_to_dict(f) for f in self.findings],
            "sources": [dataclass_to_dict(s) for s in self.sources],
            "open_questions": self.open_questions,
            "knowledge_reused": self.knowledge_reused,
            "created_at": self.created_at,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ResearchDossier":
        return cls(
            topic=data["topic"],
            findings=[dataclass_from_dict(ResearchFinding, f) for f in data.get("findings", [])],
            sources=[dataclass_from_dict(Source, s) for s in data.get("sources", [])],
            open_questions=data.get("open_questions", []),
            knowledge_reused=data.get("knowledge_reused", []),
            id=data.get("id", new_id("dossier")),
            created_at=data.get("created_at", utc_now_iso()),
        )


# ---------------------------------------------------------------------------
# Module 3: Structure Engine
# ---------------------------------------------------------------------------


class StructureType(StrEnum):
    COMPANY_STORY = "company_story"
    ECONOMIC_EXPLANATION = "economic_explanation"
    POLICY_ANALYSIS = "policy_analysis"
    HISTORICAL_DOCUMENTARY = "historical_documentary"
    TIMELINE_DOCUMENTARY = "timeline_documentary"
    INDUSTRY_DEEP_DIVE = "industry_deep_dive"
    BUSINESS_CASE_STUDY = "business_case_study"
    CURRENT_EVENT = "current_event"
    COMPARATIVE_DOCUMENTARY = "comparative_documentary"
    INVESTIGATIVE_DOCUMENTARY = "investigative_documentary"
    HYBRID = "hybrid"


@dataclass
class StructureSection:
    name: str
    purpose: str
    key_questions: list[str] = field(default_factory=list)
    notes: str = ""


@dataclass
class StructureRecommendation:
    structure_type: str
    rationale: str
    sections: list[StructureSection] = field(default_factory=list)
    hybrid_components: list[str] = field(default_factory=list)
    id: str = field(default_factory=lambda: new_id("structure"))

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "structure_type": self.structure_type,
            "rationale": self.rationale,
            "sections": [dataclass_to_dict(s) for s in self.sections],
            "hybrid_components": self.hybrid_components,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "StructureRecommendation":
        return cls(
            structure_type=data["structure_type"],
            rationale=data["rationale"],
            sections=[dataclass_from_dict(StructureSection, s) for s in data.get("sections", [])],
            hybrid_components=data.get("hybrid_components", []),
            id=data.get("id", new_id("structure")),
        )


# ---------------------------------------------------------------------------
# Module 4: Script Writer
# ---------------------------------------------------------------------------


@dataclass
class ScriptSection:
    section_name: str
    narration: str
    key_points: list[str] = field(default_factory=list)
    emotional_beat: str = ""
    estimated_seconds: int = 0


@dataclass
class Script:
    topic: str
    title: str
    hook: str
    sections: list[ScriptSection] = field(default_factory=list)
    ending: str = ""
    structure_type: str = StructureType.HYBRID.value
    id: str = field(default_factory=lambda: new_id("script"))
    created_at: str = field(default_factory=utc_now_iso)

    @property
    def full_text(self) -> str:
        parts = [self.hook.strip()]
        for section in self.sections:
            parts.append(f"\n## {section.section_name}\n{section.narration.strip()}")
        parts.append(f"\n## Ending\n{self.ending.strip()}")
        return "\n".join(p for p in parts if p.strip())

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "topic": self.topic,
            "title": self.title,
            "hook": self.hook,
            "sections": [dataclass_to_dict(s) for s in self.sections],
            "ending": self.ending,
            "structure_type": self.structure_type,
            "created_at": self.created_at,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Script":
        return cls(
            topic=data["topic"],
            title=data["title"],
            hook=data["hook"],
            sections=[dataclass_from_dict(ScriptSection, s) for s in data.get("sections", [])],
            ending=data.get("ending", ""),
            structure_type=data.get("structure_type", StructureType.HYBRID.value),
            id=data.get("id", new_id("script")),
            created_at=data.get("created_at", utc_now_iso()),
        )


# ---------------------------------------------------------------------------
# Module 5: Fact Checker
# ---------------------------------------------------------------------------


@dataclass
class ExtractedClaim:
    text: str
    section_ref: str = ""
    claim_type: str = "fact"  # fact | interpretation | statistic
    confidence: str = "unverified"  # high | medium | low | unverified
    supporting_source_ids: list[str] = field(default_factory=list)
    flags: list[str] = field(default_factory=list)  # weak_claim, unsupported_assumption, needs_manual_review
    notes: str = ""
    id: str = field(default_factory=lambda: new_id("claim"))


@dataclass
class FactCheckReport:
    script_id: str
    claims: list[ExtractedClaim] = field(default_factory=list)
    id: str = field(default_factory=lambda: new_id("factcheck"))
    created_at: str = field(default_factory=utc_now_iso)

    @property
    def flagged_claims(self) -> list[ExtractedClaim]:
        return [c for c in self.claims if c.flags]

    @property
    def overall_confidence(self) -> str:
        if not self.claims:
            return "unverified"
        order = {"unverified": 0, "low": 1, "medium": 2, "high": 3}
        worst = min(self.claims, key=lambda c: order.get(c.confidence, 0))
        return worst.confidence

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "script_id": self.script_id,
            "claims": [dataclass_to_dict(c) for c in self.claims],
            "created_at": self.created_at,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "FactCheckReport":
        return cls(
            script_id=data["script_id"],
            claims=[dataclass_from_dict(ExtractedClaim, c) for c in data.get("claims", [])],
            id=data.get("id", new_id("factcheck")),
            created_at=data.get("created_at", utc_now_iso()),
        )


# ---------------------------------------------------------------------------
# Module 6: Visual Planner
# ---------------------------------------------------------------------------


@dataclass
class VisualSuggestion:
    visual_type: str  # map | graph | motion_graphic | archive_footage | animation | b_roll | screen_recording | document | newspaper_headline
    description: str
    visual_metaphor: str = ""


@dataclass
class VisualPlanSection:
    section_name: str
    visuals: list[VisualSuggestion] = field(default_factory=list)
    camera_movements: list[str] = field(default_factory=list)
    transition_in: str = ""


@dataclass
class VisualPlan:
    script_id: str
    sections: list[VisualPlanSection] = field(default_factory=list)
    id: str = field(default_factory=lambda: new_id("visualplan"))

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "script_id": self.script_id,
            "sections": [
                {
                    "section_name": s.section_name,
                    "visuals": [dataclass_to_dict(v) for v in s.visuals],
                    "camera_movements": s.camera_movements,
                    "transition_in": s.transition_in,
                }
                for s in self.sections
            ],
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "VisualPlan":
        sections = []
        for s in data.get("sections", []):
            sections.append(
                VisualPlanSection(
                    section_name=s["section_name"],
                    visuals=[dataclass_from_dict(VisualSuggestion, v) for v in s.get("visuals", [])],
                    camera_movements=s.get("camera_movements", []),
                    transition_in=s.get("transition_in", ""),
                )
            )
        return cls(script_id=data["script_id"], sections=sections, id=data.get("id", new_id("visualplan")))


# ---------------------------------------------------------------------------
# Module 7: Thumbnail Engine
# ---------------------------------------------------------------------------


@dataclass
class ThumbnailConcept:
    description: str
    visual_hierarchy: str
    emotion: str
    curiosity_trigger: str


@dataclass
class TitleIdea:
    text: str
    ctr_reasoning: str = ""


@dataclass
class ThumbnailPackage:
    script_id: str
    concepts: list[ThumbnailConcept] = field(default_factory=list)
    titles: list[TitleIdea] = field(default_factory=list)
    recommended_title: str = ""
    recommended_concept_index: int = 0
    id: str = field(default_factory=lambda: new_id("thumb"))

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "script_id": self.script_id,
            "concepts": [dataclass_to_dict(c) for c in self.concepts],
            "titles": [dataclass_to_dict(t) for t in self.titles],
            "recommended_title": self.recommended_title,
            "recommended_concept_index": self.recommended_concept_index,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ThumbnailPackage":
        return cls(
            script_id=data["script_id"],
            concepts=[dataclass_from_dict(ThumbnailConcept, c) for c in data.get("concepts", [])],
            titles=[dataclass_from_dict(TitleIdea, t) for t in data.get("titles", [])],
            recommended_title=data.get("recommended_title", ""),
            recommended_concept_index=data.get("recommended_concept_index", 0),
            id=data.get("id", new_id("thumb")),
        )


# ---------------------------------------------------------------------------
# Module 8: SEO Engine
# ---------------------------------------------------------------------------


@dataclass
class Chapter:
    timestamp: str
    title: str


@dataclass
class SEOPackage:
    script_id: str
    description: str = ""
    keywords: list[str] = field(default_factory=list)
    chapters: list[Chapter] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)
    pinned_comment: str = ""
    community_post: str = ""
    shorts_ideas: list[str] = field(default_factory=list)
    instagram_carousel_ideas: list[str] = field(default_factory=list)
    linkedin_summary: str = ""
    newsletter_summary: str = ""
    id: str = field(default_factory=lambda: new_id("seo"))

    def to_dict(self) -> dict[str, Any]:
        d = dataclass_to_dict(self)
        return d

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "SEOPackage":
        data = dict(data)
        if "chapters" in data:
            data["chapters"] = [dataclass_from_dict(Chapter, c) for c in data["chapters"]]
        return dataclass_from_dict(cls, data)


# ---------------------------------------------------------------------------
# Module 9: Knowledge Base
# ---------------------------------------------------------------------------


class KnowledgeType(StrEnum):
    COMPANY = "company"
    POLICY = "policy"
    ECONOMIC_CONCEPT = "economic_concept"
    HISTORICAL_TIMELINE = "historical_timeline"
    INDUSTRY = "industry"
    STATISTIC = "statistic"
    PERSON = "person"
    EXPLANATION = "explanation"
    ANALOGY = "analogy"
    SOURCE = "source"


@dataclass
class KnowledgeEntry:
    knowledge_type: str
    name: str
    content: str
    tags: list[str] = field(default_factory=list)
    source_ids: list[str] = field(default_factory=list)
    related_entry_ids: list[str] = field(default_factory=list)
    verified: bool = False
    id: str = field(default_factory=lambda: new_id("kb"))
    created_at: str = field(default_factory=utc_now_iso)
    updated_at: str = field(default_factory=utc_now_iso)

    def to_dict(self) -> dict[str, Any]:
        return dataclass_to_dict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "KnowledgeEntry":
        return dataclass_from_dict(cls, data)
