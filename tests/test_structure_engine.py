from studio.llm import PromptLibrary
from studio.models import ResearchDossier, ResearchFinding
from studio.structure_engine import StructureEngine

from .fakes import FakeLLMClient


def test_select_structure_parses_sections_and_rationale():
    llm = FakeLLMClient(json_responses=[{
        "structure_type": "policy_analysis",
        "rationale": "This is a policy with clear winners and losers, so policy_analysis fits best.",
        "hybrid_components": [],
        "sections": [
            {"name": "The Policy", "purpose": "Explain what changed.", "key_questions": ["What?", "Why?"], "notes": ""},
            {"name": "Winners and Losers", "purpose": "Show impact.", "key_questions": ["Who benefits?", "Who loses?"], "notes": ""},
        ],
    }])
    engine = StructureEngine(llm, PromptLibrary(), kb=None)
    dossier = ResearchDossier(topic="Fuel subsidy", findings=[ResearchFinding(statement="Subsidy costs Rs 200bn/year", confidence="medium")])

    structure = engine.select_structure("Fuel subsidy", dossier)

    assert structure.structure_type == "policy_analysis"
    assert len(structure.sections) == 2
    assert structure.sections[1].name == "Winners and Losers"
    assert "Who benefits?" in structure.sections[1].key_questions
