from studio.llm import PromptLibrary
from studio.models import ResearchDossier, StructureRecommendation, StructureSection
from studio.script_writer import ScriptWriter

from .fakes import FakeLLMClient


def test_write_script_builds_sections():
    llm = FakeLLMClient(json_responses=[{
        "title": "Chini Kahan Gayi?",
        "hook": "Har saal Ramzan se pehle chini gayab ho jati hai...",
        "sections": [
            {"section_name": "The Setup", "narration": "Yeh kahani hai...", "key_points": ["shortage happens yearly"], "emotional_beat": "", "estimated_seconds": 40},
        ],
        "ending": "Ab aap jaante hain asal wajah.",
    }])
    writer = ScriptWriter(llm, PromptLibrary(), kb=None)
    structure = StructureRecommendation(
        structure_type="investigative_documentary",
        rationale="There's a hidden pattern worth investigating.",
        sections=[StructureSection(name="The Setup", purpose="Introduce the mystery", key_questions=["Why?"])],
    )
    dossier = ResearchDossier(topic="Sugar shortage")

    script = writer.write_script("Sugar shortage", dossier, structure)

    assert script.title == "Chini Kahan Gayi?"
    assert script.structure_type == "investigative_documentary"
    assert script.sections[0].section_name == "The Setup"
    assert script.sections[0].estimated_seconds == 40


def test_consistency_check_returns_llm_result():
    llm = FakeLLMClient(json_responses=[{
        "results": [{"item": "strong_opening_hook", "passes": True, "notes": "Hook creates curiosity."}],
        "overall_ready": True,
        "overall_notes": "Ready to publish.",
    }])
    writer = ScriptWriter(llm, PromptLibrary(), kb=None)
    from studio.models import Script

    script = Script(topic="t", title="Title", hook="Hook", ending="Ending")
    result = writer.consistency_check(script)

    assert result["overall_ready"] is True
    assert result["results"][0]["item"] == "strong_opening_hook"
