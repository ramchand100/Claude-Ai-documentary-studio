"""Module 3: Structure Engine.

Deliberately does NOT use one fixed documentary template. It analyzes the
topic and its research, determines what kind of story it is, and chooses
or generates the structure that best serves that story — including
hybrids. It always explains WHY the chosen structure is the best fit
before any section is generated.
"""

from __future__ import annotations

from studio.base import BaseModule
from studio.models import ResearchDossier, StructureRecommendation, StructureSection

_ROLE = "structure_engine/role.md"


class StructureEngine(BaseModule):
    def select_structure(self, topic: str, dossier: ResearchDossier) -> StructureRecommendation:
        findings_summary = "\n".join(f"- {f.statement} ({f.confidence})" for f in dossier.findings) or "(none yet)"
        open_questions = "\n".join(f"- {q}" for q in dossier.open_questions) or "(none)"

        system = self.system_prompt(_ROLE)
        user = self.prompts.render(
            "structure_engine/select_structure.md",
            topic=topic,
            findings_summary=findings_summary,
            open_questions=open_questions,
        )
        result = self.llm.complete_json(system=system, user=user)

        sections = [
            StructureSection(
                name=s["name"],
                purpose=s.get("purpose", ""),
                key_questions=s.get("key_questions", []),
                notes=s.get("notes", ""),
            )
            for s in result.get("sections", [])
        ]
        return StructureRecommendation(
            structure_type=result["structure_type"],
            rationale=result["rationale"],
            sections=sections,
            hybrid_components=result.get("hybrid_components", []),
        )
