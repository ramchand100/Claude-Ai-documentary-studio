"""Module 4: Script Writer.

Turns a research dossier + chosen structure into narration. Also runs the
pre-publish consistency check (`config/quality_rules.yaml:
consistency_checklist`) that every script must pass before it is marked
complete: strong hook, logical flow, no unexplained jargon, every major
claim backed by evidence, balanced perspective, simple language, smooth
transitions, strong ending, visual/thumbnail opportunities identified.
"""

from __future__ import annotations

from studio import config
from studio.base import BaseModule
from studio.models import ResearchDossier, Script, ScriptSection, StructureRecommendation

_ROLE = "script_writer/role.md"


class ScriptWriter(BaseModule):
    def write_script(
        self,
        topic: str,
        dossier: ResearchDossier,
        structure: StructureRecommendation,
    ) -> Script:
        sections_outline = "\n".join(
            f"- {s.name}: {s.purpose} (answers: {', '.join(s.key_questions) or 'n/a'})"
            for s in structure.sections
        ) or "(no sections provided)"
        findings_summary = "\n".join(
            f"- {f.statement} ({f.confidence}{', CONTESTED: ' + f.conflict_notes if f.is_contested else ''})"
            for f in dossier.findings
        ) or "(no findings — write cautiously and avoid specific claims)"

        knowledge_json: list[dict] = []
        if self.kb is not None:
            knowledge_json = [
                {"name": k.name, "content": k.content} for k in self.kb.search(topic)
            ]

        system = self.system_prompt(_ROLE)
        user = self.prompts.render(
            "script_writer/write_script.md",
            topic=topic,
            structure_type=structure.structure_type,
            structure_rationale=structure.rationale,
            sections_outline=sections_outline,
            findings_summary=findings_summary,
            knowledge_json=knowledge_json,
        )
        result = self.llm.complete_json(system=system, user=user)

        sections = [
            ScriptSection(
                section_name=s["section_name"],
                narration=s["narration"],
                key_points=s.get("key_points", []),
                emotional_beat=s.get("emotional_beat", ""),
                estimated_seconds=int(s.get("estimated_seconds", 0)),
            )
            for s in result.get("sections", [])
        ]
        return Script(
            topic=topic,
            title=result["title"],
            hook=result["hook"],
            sections=sections,
            ending=result.get("ending", ""),
            structure_type=structure.structure_type,
        )

    def consistency_check(self, script: Script) -> dict:
        checklist = config.quality_rules()["consistency_checklist"]
        system = self.system_prompt(_ROLE)
        user = self.prompts.render(
            "script_writer/consistency_check.md",
            script_text=script.full_text,
            checklist_json=checklist,
        )
        return self.llm.complete_json(system=system, user=user)
