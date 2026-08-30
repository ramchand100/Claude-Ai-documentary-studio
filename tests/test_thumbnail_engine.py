from studio.llm import PromptLibrary
from studio.models import Script
from studio.thumbnail_engine import ThumbnailEngine

from .fakes import FakeLLMClient


def test_generate_parses_concepts_and_titles():
    llm = FakeLLMClient(json_responses=[{
        "concepts": [
            {"description": "A sack of sugar with a question mark", "visual_hierarchy": "sack first, then face", "emotion": "curiosity", "curiosity_trigger": "open loop"},
        ],
        "titles": [
            {"text": "Chini Kahan Gayi?", "ctr_reasoning": "Direct, relatable question."},
            {"text": "Pakistan's Sugar Mystery", "ctr_reasoning": "Mystery framing."},
        ],
        "recommended_title": "Chini Kahan Gayi?",
        "recommended_concept_index": 0,
    }])
    engine = ThumbnailEngine(llm, PromptLibrary(), kb=None)
    script = Script(topic="t", title="Working Title", hook="Hook.", ending="End.")

    pkg = engine.generate(script)

    assert pkg.script_id == script.id
    assert pkg.recommended_title == "Chini Kahan Gayi?"
    assert len(pkg.titles) == 2
    assert pkg.concepts[0].emotion == "curiosity"
