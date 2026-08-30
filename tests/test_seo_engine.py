from studio.llm import PromptLibrary
from studio.models import Script, ScriptSection
from studio.seo_engine import SEOEngine

from .fakes import FakeLLMClient


def test_generate_builds_seo_package():
    llm = FakeLLMClient(json_responses=[{
        "description": "Har saal Ramzan se pehle chini gayab kyun ho jati hai?",
        "keywords": ["chini shortage pakistan", "sugar price pakistan"],
        "chapters": [{"timestamp": "00:00", "title": "Intro"}, {"timestamp": "00:40", "title": "The Setup"}],
        "tags": ["sugar", "pakistan economy"],
        "pinned_comment": "Aapke shehar mein chini ka rate kya hai?",
        "community_post": "Naya documentary aa raha hai...",
        "shorts_ideas": ["The 30-second version of the hoarding scheme"],
        "instagram_carousel_ideas": ["5 slides on where sugar actually goes"],
        "linkedin_summary": "A look at supply chain dynamics in Pakistan's sugar sector.",
        "newsletter_summary": "This week: why sugar disappears every Ramzan.",
    }])
    engine = SEOEngine(llm, PromptLibrary(), kb=None)
    script = Script(
        topic="t", title="Chini Kahan Gayi?", hook="Hook.",
        sections=[ScriptSection(section_name="The Setup", narration="...", estimated_seconds=40)],
        ending="End.",
    )

    seo = engine.generate(script)

    assert seo.script_id == script.id
    assert len(seo.chapters) == 2
    assert seo.chapters[1].title == "The Setup"
    assert "chini shortage pakistan" in seo.keywords
