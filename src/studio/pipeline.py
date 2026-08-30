"""Pipeline orchestrator.

Wires the nine modules into an end-to-end production run for a topic:
research -> structure -> script -> consistency check -> fact check ->
visual plan -> thumbnails -> SEO. Idea generation is a separate entry
point since it runs independently of any single topic's production.

Each module is constructed here and nowhere else needs to know how they
are wired together — replacing one module (e.g. swapping in a real
`SearchProvider`, or a different `LLMClient`) only touches this file.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from studio import config
from studio.fact_checker import FactChecker
from studio.idea_engine import IdeaEngine
from studio.knowledge_base import KnowledgeBase
from studio.llm import LLMClient, PromptLibrary
from studio.models import (
    FactCheckReport,
    ResearchDossier,
    Script,
    SEOPackage,
    StructureRecommendation,
    ThumbnailPackage,
    VisualPlan,
)
from studio.research_engine import ResearchEngine, SearchProvider
from studio.script_writer import ScriptWriter
from studio.seo_engine import SEOEngine
from studio.structure_engine import StructureEngine
from studio.thumbnail_engine import ThumbnailEngine
from studio.visual_planner import VisualPlanner


@dataclass
class ProductionResult:
    topic: str
    dossier: ResearchDossier
    structure: StructureRecommendation
    script: Script
    consistency: dict
    fact_check: FactCheckReport
    visual_plan: VisualPlan
    thumbnails: ThumbnailPackage
    seo: SEOPackage

    def to_dict(self) -> dict:
        return {
            "topic": self.topic,
            "dossier": self.dossier.to_dict(),
            "structure": self.structure.to_dict(),
            "script": self.script.to_dict(),
            "consistency": self.consistency,
            "fact_check": self.fact_check.to_dict(),
            "visual_plan": self.visual_plan.to_dict(),
            "thumbnails": self.thumbnails.to_dict(),
            "seo": self.seo.to_dict(),
        }


class DocumentaryStudio:
    """Top-level facade over every module. This is the intended entry
    point for both the CLI and any future UI/API layer."""

    def __init__(
        self,
        llm: LLMClient,
        kb: KnowledgeBase | None = None,
        search_provider: SearchProvider | None = None,
        prompts: PromptLibrary | None = None,
    ) -> None:
        self.kb = kb or KnowledgeBase()
        prompts = prompts or PromptLibrary()

        self.idea_engine = IdeaEngine(llm, prompts, self.kb)
        self.research_engine = ResearchEngine(llm, prompts, self.kb, search_provider=search_provider)
        self.structure_engine = StructureEngine(llm, prompts, self.kb)
        self.script_writer = ScriptWriter(llm, prompts, self.kb)
        self.fact_checker = FactChecker(llm, prompts, self.kb)
        self.visual_planner = VisualPlanner(llm, prompts, self.kb)
        self.thumbnail_engine = ThumbnailEngine(llm, prompts, self.kb)
        self.seo_engine = SEOEngine(llm, prompts, self.kb)

    def produce(self, topic: str) -> ProductionResult:
        dossier = self.research_engine.research_topic(topic)
        structure = self.structure_engine.select_structure(topic, dossier)
        script = self.script_writer.write_script(topic, dossier, structure)
        consistency = self.script_writer.consistency_check(script)
        fact_check = self.fact_checker.fact_check(script, dossier)
        visual_plan = self.visual_planner.plan_visuals(script)
        thumbnails = self.thumbnail_engine.generate(script)
        seo = self.seo_engine.generate(script)

        return ProductionResult(
            topic=topic,
            dossier=dossier,
            structure=structure,
            script=script,
            consistency=consistency,
            fact_check=fact_check,
            visual_plan=visual_plan,
            thumbnails=thumbnails,
            seo=seo,
        )

    @staticmethod
    def save(result: ProductionResult, out_dir: Path | None = None) -> Path:
        out_dir = out_dir or (config.REPO_ROOT / "data" / "productions")
        out_dir.mkdir(parents=True, exist_ok=True)
        path = out_dir / f"{result.script.id}.json"
        with path.open("w", encoding="utf-8") as fh:
            json.dump(result.to_dict(), fh, ensure_ascii=False, indent=2)
        return path
