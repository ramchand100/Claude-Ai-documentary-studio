"""Module 6: Visual Planner.

For every narration section, generates suggested visuals (maps, graphs,
motion graphics, archive footage, animations, b-roll, screen recordings,
documents, newspaper headlines), camera movement suggestions, transition
ideas, and visual metaphors for abstract concepts.
"""

from __future__ import annotations

from studio.base import BaseModule
from studio.models import Script, VisualPlan, VisualPlanSection, VisualSuggestion

_ROLE = "visual_planner/role.md"


class VisualPlanner(BaseModule):
    def plan_visuals(self, script: Script) -> VisualPlan:
        sections_json = [
            {"section_name": "HOOK", "narration": script.hook},
            *[
                {"section_name": s.section_name, "narration": s.narration, "key_points": s.key_points}
                for s in script.sections
            ],
            {"section_name": "ENDING", "narration": script.ending},
        ]

        system = self.system_prompt(_ROLE)
        user = self.prompts.render("visual_planner/plan_visuals.md", sections_json=sections_json)
        result = self.llm.complete_json(system=system, user=user)

        sections = []
        for s in result.get("sections", []):
            visuals = [
                VisualSuggestion(
                    visual_type=v["visual_type"],
                    description=v["description"],
                    visual_metaphor=v.get("visual_metaphor", ""),
                )
                for v in s.get("visuals", [])
            ]
            sections.append(
                VisualPlanSection(
                    section_name=s["section_name"],
                    visuals=visuals,
                    camera_movements=s.get("camera_movements", []),
                    transition_in=s.get("transition_in", ""),
                )
            )
        return VisualPlan(script_id=script.id, sections=sections)
