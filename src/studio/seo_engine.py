"""Module 8: SEO Engine.

Generates the full publishing package for a finished script: description,
keywords, chapters, tags, pinned comment, community post, shorts ideas,
Instagram carousel ideas, LinkedIn summary, newsletter summary.
"""

from __future__ import annotations

from studio.base import BaseModule
from studio.models import Chapter, Script, SEOPackage

_ROLE = "seo_engine/role.md"


class SEOEngine(BaseModule):
    def generate(self, script: Script) -> SEOPackage:
        durations = [s.estimated_seconds for s in script.sections]

        system = self.system_prompt(_ROLE)
        user = self.prompts.render(
            "seo_engine/generate_seo.md",
            title=script.title,
            script_text=script.full_text,
            section_durations=durations,
        )
        result = self.llm.complete_json(system=system, user=user)

        chapters = [Chapter(timestamp=c["timestamp"], title=c["title"]) for c in result.get("chapters", [])]

        return SEOPackage(
            script_id=script.id,
            description=result.get("description", ""),
            keywords=result.get("keywords", []),
            chapters=chapters,
            tags=result.get("tags", []),
            pinned_comment=result.get("pinned_comment", ""),
            community_post=result.get("community_post", ""),
            shorts_ideas=result.get("shorts_ideas", []),
            instagram_carousel_ideas=result.get("instagram_carousel_ideas", []),
            linkedin_summary=result.get("linkedin_summary", ""),
            newsletter_summary=result.get("newsletter_summary", ""),
        )
