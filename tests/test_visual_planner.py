from studio.llm import PromptLibrary
from studio.models import Script, ScriptSection
from studio.visual_planner import VisualPlanner

from .fakes import FakeLLMClient


def test_plan_visuals_parses_sections():
    llm = FakeLLMClient(json_responses=[{
        "sections": [
            {
                "section_name": "HOOK",
                "visuals": [{"visual_type": "archive_footage", "description": "1998 sugar mill footage", "visual_metaphor": ""}],
                "camera_movements": ["slow push in"],
                "transition_in": "",
            },
            {
                "section_name": "The Setup",
                "visuals": [{"visual_type": "graph", "description": "sugar price line chart 2015-2024", "visual_metaphor": "a rollercoaster"}],
                "camera_movements": [],
                "transition_in": "hard cut from archive footage to chart",
            },
            {"section_name": "ENDING", "visuals": [], "camera_movements": [], "transition_in": ""},
        ],
    }])
    planner = VisualPlanner(llm, PromptLibrary(), kb=None)
    script = Script(
        topic="t", title="Title", hook="Hook line.",
        sections=[ScriptSection(section_name="The Setup", narration="...")],
        ending="Ending line.",
    )

    plan = planner.plan_visuals(script)

    assert plan.script_id == script.id
    assert len(plan.sections) == 3
    assert plan.sections[1].visuals[0].visual_metaphor == "a rollercoaster"
