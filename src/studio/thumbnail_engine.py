"""Module 7: Thumbnail Engine.

Generates thumbnail concepts (visual hierarchy, emotion, curiosity
trigger), title ideas with CTR reasoning, and a recommended
title/thumbnail pairing.
"""

from __future__ import annotations

from studio.base import BaseModule
from studio.models import Script, ThumbnailConcept, ThumbnailPackage, TitleIdea

_ROLE = "thumbnail_engine/role.md"


class ThumbnailEngine(BaseModule):
    def generate(self, script: Script) -> ThumbnailPackage:
        summary = " ".join(s.narration for s in script.sections[:1]) or script.hook

        system = self.system_prompt(_ROLE)
        user = self.prompts.render(
            "thumbnail_engine/generate_thumbnails.md",
            title=script.title,
            hook=script.hook,
            summary=summary,
        )
        result = self.llm.complete_json(system=system, user=user)

        concepts = [
            ThumbnailConcept(
                description=c["description"],
                visual_hierarchy=c.get("visual_hierarchy", ""),
                emotion=c.get("emotion", ""),
                curiosity_trigger=c.get("curiosity_trigger", ""),
            )
            for c in result.get("concepts", [])
        ]
        titles = [TitleIdea(text=t["text"], ctr_reasoning=t.get("ctr_reasoning", "")) for t in result.get("titles", [])]

        return ThumbnailPackage(
            script_id=script.id,
            concepts=concepts,
            titles=titles,
            recommended_title=result.get("recommended_title", script.title),
            recommended_concept_index=int(result.get("recommended_concept_index", 0)),
        )
