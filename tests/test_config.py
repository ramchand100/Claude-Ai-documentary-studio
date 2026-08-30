from studio import config


def test_settings_has_llm_block():
    s = config.settings()
    assert "model" in s["llm"]
    assert s["audience"]["assumed_knowledge"] == "none"


def test_scoring_weights_dimensions_match_idea_score_fields():
    from studio.models import IdeaScore

    weights = config.scoring_weights()["dimensions"]
    score_fields = {f for f in IdeaScore.__dataclass_fields__ if f not in {"total", "rationale"}}
    assert set(weights.keys()) == score_fields


def test_quality_rules_checklist_nonempty():
    rules = config.quality_rules()
    assert len(rules["consistency_checklist"]) > 0
    assert "strong_opening_hook" in rules["consistency_checklist"]
