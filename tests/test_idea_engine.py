from studio.idea_engine import IdeaEngine, IdeaStore
from studio.llm import PromptLibrary

from .fakes import FakeLLMClient


def _engine(tmp_path, responses):
    llm = FakeLLMClient(json_responses=responses)
    store = IdeaStore(path=tmp_path / "ideas.json")
    return IdeaEngine(llm, PromptLibrary(), kb=None, store=store), llm


def test_generate_ideas_scores_and_persists(tmp_path):
    raw_ideas = [
        {
            "title": "Why does sugar disappear every Ramzan?",
            "summary": "Explains recurring sugar shortages.",
            "category": "agriculture",
            "angle": "supply chain hoarding",
            "dimension_scores": {
                "public_interest": 9,
                "evergreen_value": 8,
                "educational_value": 8,
                "search_demand": 9,
                "story_potential": 7,
                "visual_potential": 6,
                "research_difficulty": 4,
                "novelty": 6,
            },
            "score_rationale": "Recurring, high-interest topic.",
            "suggested_series": "Supply Chain Mysteries",
        }
    ]
    engine, llm = _engine(tmp_path, [raw_ideas])
    ideas = engine.generate_ideas(seed_topic="sugar", count=1)

    assert len(ideas) == 1
    idea = ideas[0]
    assert idea.title == raw_ideas[0]["title"]
    assert idea.is_evergreen is True   # evergreen_value 8 >= 7 threshold
    assert idea.is_trending is True    # search_demand 9 >= 7 threshold
    assert 0 < idea.score.total <= 100

    # Persisted to the store.
    stored = engine.store.all()
    assert len(stored) == 1
    assert stored[0].title == idea.title

    # System/user prompt was actually rendered with real templates.
    assert "Idea Engine" in llm.calls[0].system
    assert "sugar" in llm.calls[0].user


def test_score_idea_is_pure_and_deterministic(tmp_path):
    engine, _ = _engine(tmp_path, [])
    from studio.models import Idea, IdeaScore

    idea = Idea(title="t", summary="s", score=IdeaScore(
        public_interest=10, evergreen_value=0, educational_value=0, search_demand=0,
        story_potential=0, visual_potential=0, research_difficulty=0, novelty=0,
    ))
    scored_once = engine.score_idea(idea).score.total
    scored_twice = engine.score_idea(idea).score.total
    assert scored_once == scored_twice


def test_recommended_filters_by_threshold(tmp_path):
    engine, _ = _engine(tmp_path, [])
    from studio.models import Idea, IdeaScore

    high = engine.score_idea(Idea(title="high", summary="", score=IdeaScore(
        public_interest=10, evergreen_value=10, educational_value=10, search_demand=10,
        story_potential=10, visual_potential=10, research_difficulty=0, novelty=10,
    )))
    low = engine.score_idea(Idea(title="low", summary="", score=IdeaScore()))

    recommended = engine.recommended([high, low])
    assert recommended == [high]
