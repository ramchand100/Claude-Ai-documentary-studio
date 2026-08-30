"""Command-line entry point.

    python -m studio.cli ideas --seed "circular debt" --count 8
    python -m studio.cli produce "Why does Pakistan import sugar?"

Requires ANTHROPIC_API_KEY in the environment (see .env.example) unless
you inject a different LLMClient programmatically.
"""

from __future__ import annotations

import argparse
import sys

from studio.idea_engine import IdeaEngine
from studio.knowledge_base import KnowledgeBase
from studio.llm import AnthropicLLMClient, PromptLibrary
from studio.pipeline import DocumentaryStudio


def _build_studio() -> DocumentaryStudio:
    llm = AnthropicLLMClient()
    return DocumentaryStudio(llm=llm, kb=KnowledgeBase())


def cmd_ideas(args: argparse.Namespace) -> None:
    llm = AnthropicLLMClient()
    engine = IdeaEngine(llm, PromptLibrary(), KnowledgeBase())
    ideas = engine.generate_ideas(seed_topic=args.seed or "", count=args.count)
    for idea in sorted(ideas, key=lambda i: i.score.total, reverse=True):
        flags = []
        if idea.is_evergreen:
            flags.append("evergreen")
        if idea.is_trending:
            flags.append("trending")
        flag_str = f" [{', '.join(flags)}]" if flags else ""
        print(f"{idea.score.total:5.1f}  {idea.title}{flag_str}")
        print(f"       ({idea.category}) {idea.summary}")
    print(f"\nSaved {len(ideas)} ideas to data/ideas.json")


def cmd_produce(args: argparse.Namespace) -> None:
    studio = _build_studio()
    result = studio.produce(args.topic)
    path = studio.save(result)

    print(f"Structure: {result.structure.structure_type}")
    print(f"Rationale: {result.structure.rationale}\n")
    print(f"Title: {result.script.title}")
    print(f"Hook: {result.script.hook}\n")
    print(f"Fact check: {len(result.fact_check.flagged_claims)} of "
          f"{len(result.fact_check.claims)} claims flagged for review "
          f"(overall confidence: {result.fact_check.overall_confidence})")
    print(f"Consistency check ready: {result.consistency.get('overall_ready')}")
    print(f"\nFull production artifact saved to: {path}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="studio", description="Pakistani Documentary AI Studio")
    subparsers = parser.add_subparsers(dest="command", required=True)

    ideas_parser = subparsers.add_parser("ideas", help="Generate and score documentary ideas")
    ideas_parser.add_argument("--seed", default="", help="Optional seed topic/direction")
    ideas_parser.add_argument("--count", type=int, default=8)
    ideas_parser.set_defaults(func=cmd_ideas)

    produce_parser = subparsers.add_parser("produce", help="Run the full pipeline for one topic")
    produce_parser.add_argument("topic", help="The documentary topic")
    produce_parser.set_defaults(func=cmd_produce)

    args = parser.parse_args(argv)
    args.func(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
