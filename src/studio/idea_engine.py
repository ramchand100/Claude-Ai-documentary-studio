"""Module 1: Idea Engine.

Generates documentary ideas, categorizes and scores them, detects
evergreen/trending opportunities, recommends series groupings, and
persists everything to an idea database.

Scoring is split deliberately: the LLM judges each dimension (0-10, it has
the judgment for "is this a good story"), and this module computes the
weighted total from `config/scoring_weights.yaml` in plain code. That way
re-weighting priorities (e.g. valuing evergreen content more) never
requires re-prompting or touching this file.
"""

from __future__ import annotations

import json
import threading
from pathlib import Path

from studio import config
from studio.base import BaseModule
from studio.models import Idea, IdeaScore

_ROLE = "idea_engine/role.md"


class IdeaStore:
    """Flat JSON-backed idea database (`data/ideas.json`)."""

    def __init__(self, path: Path | None = None) -> None:
        self.path = path or (config.REPO_ROOT / "data" / "ideas.json")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()

    def _load(self) -> dict[str, dict]:
        if not self.path.exists():
            return {}
        with self.path.open("r", encoding="utf-8") as fh:
            return json.load(fh)

    def _save(self, data: dict[str, dict]) -> None:
        with self.path.open("w", encoding="utf-8") as fh:
            json.dump(data, fh, ensure_ascii=False, indent=2, sort_keys=True)

    def save(self, idea: Idea) -> Idea:
        with self._lock:
            data = self._load()
            data[idea.id] = idea.to_dict()
            self._save(data)
        return idea

    def save_many(self, ideas: list[Idea]) -> list[Idea]:
        with self._lock:
            data = self._load()
            for idea in ideas:
                data[idea.id] = idea.to_dict()
            self._save(data)
        return ideas

    def all(self) -> list[Idea]:
        return [Idea.from_dict(v) for v in self._load().values()]

    def get(self, idea_id: str) -> Idea | None:
        raw = self._load().get(idea_id)
        return Idea.from_dict(raw) if raw else None


class IdeaEngine(BaseModule):
    def __init__(self, *args, store: IdeaStore | None = None, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.store = store or IdeaStore()

    # -- generation -----------------------------------------------------

    def generate_ideas(self, seed_topic: str = "", count: int = 8) -> list[Idea]:
        existing = self.store.all()
        existing_titles = "\n".join(f"- {i.title}" for i in existing) or "(none yet)"

        system = self.system_prompt(_ROLE)
        user = self.prompts.render(
            "idea_engine/generate_ideas.md",
            count=str(count),
            seed_topic=seed_topic or "(none — propose broadly within the channel's scope)",
            existing_titles=existing_titles,
        )
        raw_ideas = self.llm.complete_json(system=system, user=user)
        if not isinstance(raw_ideas, list):
            raise ValueError(f"Expected a JSON array of ideas, got: {type(raw_ideas)}")

        ideas = [self._build_idea(raw) for raw in raw_ideas]
        self.store.save_many(ideas)
        return ideas

    def _build_idea(self, raw: dict) -> Idea:
        dims = raw.get("dimension_scores", {})
        score = IdeaScore(
            public_interest=float(dims.get("public_interest", 0)),
            evergreen_value=float(dims.get("evergreen_value", 0)),
            educational_value=float(dims.get("educational_value", 0)),
            search_demand=float(dims.get("search_demand", 0)),
            story_potential=float(dims.get("story_potential", 0)),
            visual_potential=float(dims.get("visual_potential", 0)),
            research_difficulty=float(dims.get("research_difficulty", 0)),
            novelty=float(dims.get("novelty", 0)),
            rationale=raw.get("score_rationale", ""),
        )
        idea = Idea(
            title=raw["title"],
            summary=raw.get("summary", ""),
            category=raw.get("category", "other"),
            angle=raw.get("angle", ""),
            score=score,
            suggested_series=raw.get("suggested_series") or None,
        )
        return self.score_idea(idea)

    # -- scoring (pure, no LLM) -------------------------------------------

    def score_idea(self, idea: Idea) -> Idea:
        weights = config.scoring_weights()
        dim_weights: dict[str, float] = weights["dimensions"]
        s = idea.score

        raw_total = sum(getattr(s, dim) * weight for dim, weight in dim_weights.items())
        max_possible = sum(10 * abs(weight) for weight in dim_weights.values())
        s.total = round(max(0.0, raw_total) / max_possible * 100, 1) if max_possible else 0.0

        idea.is_evergreen = s.evergreen_value >= weights.get("evergreen_min_score", 7)
        idea.is_trending = s.search_demand >= weights.get("trending_min_score", 7)
        return idea

    def recommended(self, ideas: list[Idea] | None = None) -> list[Idea]:
        weights = config.scoring_weights()
        threshold = weights.get("recommended_threshold", 70)
        pool = ideas if ideas is not None else self.store.all()
        return sorted(
            (i for i in pool if i.score.total >= threshold),
            key=lambda i: i.score.total,
            reverse=True,
        )

    # -- series recommendation -----------------------------------------

    def recommend_series(self, ideas: list[Idea] | None = None) -> list[dict]:
        pool = ideas if ideas is not None else self.store.all()
        if not pool:
            return []
        ideas_json = [
            {
                "title": i.title,
                "category": i.category,
                "summary": i.summary,
                "total_score": i.score.total,
            }
            for i in pool
        ]
        system = self.system_prompt(_ROLE)
        user = self.prompts.render("idea_engine/recommend_series.md", ideas_json=ideas_json)
        result = self.llm.complete_json(system=system, user=user)
        return result if isinstance(result, list) else []
