from studio.knowledge_base import KnowledgeBase
from studio.llm import PromptLibrary
from studio.pipeline import DocumentaryStudio

from .fakes import FakeLLMClient


def test_full_pipeline_produces_all_artifacts(tmp_path):
    responses = [
        # research_topic (no search provider -> research_without_evidence)
        {
            "findings": [{"statement": "Pakistan imports most of its edible oil.", "confidence": "medium", "is_contested": False, "conflict_notes": ""}],
            "open_questions": ["Confirm with PBS trade data."],
        },
        # structure_engine.select_structure
        {
            "structure_type": "economic_explanation",
            "rationale": "This is fundamentally about a supply chain mechanism.",
            "hybrid_components": [],
            "sections": [{"name": "The Setup", "purpose": "Explain the import dependency.", "key_questions": ["Why?"], "notes": ""}],
        },
        # script_writer.write_script
        {
            "title": "Cooking Oil Kahan Se Aata Hai?",
            "hook": "Har ghar mein cooking oil hota hai, lekin kya aap jaante hain yeh kahan se aata hai?",
            "sections": [{"section_name": "The Setup", "narration": "Pakistan apna zyada tar cooking oil bahar se mangwata hai.", "key_points": ["import dependency"], "emotional_beat": "", "estimated_seconds": 40}],
            "ending": "Ab aap samajh gaye honge.",
        },
        # script_writer.consistency_check
        {
            "results": [{"item": "strong_opening_hook", "passes": True, "notes": "Good hook."}],
            "overall_ready": True,
            "overall_notes": "Ready.",
        },
        # fact_checker.extract_claims
        [{"text": "Pakistan imports most of its edible oil.", "section_ref": "The Setup", "claim_type": "statistic"}],
        # fact_checker.verify_claims
        [{"text": "Pakistan imports most of its edible oil.", "matched_finding_index": 0, "confidence": "medium", "flags": ["needs_manual_review"], "notes": "Should be double-checked."}],
        # visual_planner.plan_visuals
        {
            "sections": [
                {"section_name": "HOOK", "visuals": [], "camera_movements": [], "transition_in": ""},
                {"section_name": "The Setup", "visuals": [{"visual_type": "graph", "description": "import volume chart", "visual_metaphor": ""}], "camera_movements": [], "transition_in": ""},
                {"section_name": "ENDING", "visuals": [], "camera_movements": [], "transition_in": ""},
            ]
        },
        # thumbnail_engine.generate
        {
            "concepts": [{"description": "oil bottle with a question mark", "visual_hierarchy": "bottle first", "emotion": "curiosity", "curiosity_trigger": "open loop"}],
            "titles": [{"text": "Cooking Oil Kahan Se Aata Hai?", "ctr_reasoning": "Direct question."}],
            "recommended_title": "Cooking Oil Kahan Se Aata Hai?",
            "recommended_concept_index": 0,
        },
        # seo_engine.generate
        {
            "description": "A look at Pakistan's cooking oil supply chain.",
            "keywords": ["pakistan cooking oil imports"],
            "chapters": [{"timestamp": "00:00", "title": "The Setup"}],
            "tags": ["cooking oil"],
            "pinned_comment": "What's the oil price in your city?",
            "community_post": "New documentary dropping soon.",
            "shorts_ideas": ["30-second import stat"],
            "instagram_carousel_ideas": ["5 facts about cooking oil imports"],
            "linkedin_summary": "Supply chain dynamics of Pakistan's edible oil sector.",
            "newsletter_summary": "This week: where your cooking oil actually comes from.",
        },
    ]

    llm = FakeLLMClient(json_responses=responses)
    kb = KnowledgeBase(storage_dir=tmp_path / "kb")
    studio = DocumentaryStudio(llm=llm, kb=kb, prompts=PromptLibrary())

    result = studio.produce("Pakistan cooking oil imports")

    assert result.structure.structure_type == "economic_explanation"
    assert result.script.title == "Cooking Oil Kahan Se Aata Hai?"
    assert result.consistency["overall_ready"] is True
    assert len(result.fact_check.claims) == 1
    assert result.fact_check.flagged_claims[0].flags == ["needs_manual_review"]
    assert len(result.visual_plan.sections) == 3
    assert result.thumbnails.recommended_title == "Cooking Oil Kahan Se Aata Hai?"
    assert "pakistan cooking oil imports" in result.seo.keywords

    saved_path = studio.save(result, out_dir=tmp_path / "productions")
    assert saved_path.exists()
    assert saved_path.read_text(encoding="utf-8")
