"""Shared base for every LLM-driven module.

Every module composes its system prompt from the shared studio identity
(`prompts/_shared/studio_identity.md`) plus its own role description, so
tone/audience/quality rules stay consistent everywhere without being
copy-pasted into each module's prompt files.
"""

from __future__ import annotations

from studio.knowledge_base import KnowledgeBase
from studio.llm import LLMClient, PromptLibrary


class BaseModule:
    def __init__(
        self,
        llm: LLMClient,
        prompts: PromptLibrary | None = None,
        kb: KnowledgeBase | None = None,
    ) -> None:
        self.llm = llm
        self.prompts = prompts or PromptLibrary()
        self.kb = kb

    def system_prompt(self, role_template: str, **variables: str) -> str:
        identity = self.prompts.render("_shared/studio_identity.md")
        role = self.prompts.render(role_template, **variables)
        return f"{identity}\n\n---\n\n{role}"
