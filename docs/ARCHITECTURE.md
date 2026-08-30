# Architecture

## Design goals

1. **Modular, not monolithic.** Each of the nine modules is a separate,
   independently testable class with a narrow responsibility. None of
   them import each other's internals — they compose through plain
   Python data models (`studio/models.py`).
2. **Replaceable.** Every module is constructed with an injected
   `LLMClient` and (optionally) a `KnowledgeBase`. Swapping the model
   provider, adding a real web-search backend, or rewriting one module's
   internals never requires touching the others.
3. **Configuration, not code.** Scoring weights, source-trust priorities,
   language rules, and the pre-publish quality checklist all live in
   `config/*.yaml`. Prompt text lives in `prompts/**/*.md`. Neither
   requires a Python change to tune.
4. **Honest about uncertainty.** The system is built to say "I don't
   know" / "needs manual review" rather than fabricate. This shows up
   concretely: the Research Engine's no-search-provider mode caps
   confidence at "medium", the Fact Checker flags anything below "high"
   confidence for manual review, and low/unverified findings get hedged
   language in the script rather than stated as fact.

## Data flow

```
                    ┌─────────────────┐
                    │   Idea Engine    │  (independent — feeds the topic pipeline)
                    └────────┬─────────┘
                             │ topic
                             ▼
                    ┌─────────────────┐      ┌──────────────────┐
                    │ Research Engine  │◄────►│  Knowledge Base   │
                    └────────┬─────────┘      └──────────────────┘
                             │ ResearchDossier         ▲
                             ▼                         │ reused/added by every module
                    ┌─────────────────┐                │
                    │ Structure Engine │────────────────┘
                    └────────┬─────────┘
                             │ StructureRecommendation
                             ▼
                    ┌─────────────────┐
                    │  Script Writer   │──── consistency_check() ─── pass/fail + notes
                    └────────┬─────────┘
                             │ Script
              ┌──────────────┼───────────────┬─────────────────┐
              ▼              ▼               ▼                 ▼
      ┌──────────────┐┌──────────────┐┌──────────────┐  (all four run off
      │ Fact Checker ││Visual Planner││  Thumbnail    │   the finished Script,
      │              ││              ││   Engine      │   independently of
      └──────────────┘└──────────────┘└──────────────┘   each other)
                                              │
                                       ┌──────────────┐
                                       │  SEO Engine   │
                                       └──────────────┘
```

`studio/pipeline.py:DocumentaryStudio` is the only place that wires all
nine modules together (`DocumentaryStudio.produce(topic)`); nothing else
in the codebase depends on that wiring, so the orchestration itself can
change (parallelize the four post-script modules, add a human-approval
gate between stages, etc.) without touching module code.

## Core infrastructure (`src/studio/`)

- **`config.py`** — loads `config/*.yaml`, cached. Single source of truth
  every module reads from.
- **`llm.py`** — `LLMClient` protocol (`complete`, `complete_json`) plus
  `AnthropicLLMClient`, the default backend. `PromptLibrary` loads and
  `$variable`-substitutes the `.md` templates under `prompts/`.
- **`base.py`** — `BaseModule`: composes a module's system prompt from
  `prompts/_shared/studio_identity.md` (audience, tone, quality rules —
  shared by every module) plus that module's own role prompt.
- **`models.py`** — plain dataclasses for every entity the studio
  produces (`Idea`, `ResearchDossier`, `StructureRecommendation`,
  `Script`, `FactCheckReport`, `VisualPlan`, `ThumbnailPackage`,
  `SEOPackage`, `KnowledgeEntry`). No external validation dependency;
  `to_dict`/`from_dict` make everything JSON-persistable.
- **`util.py`** — `extract_json` (robust JSON extraction from LLM
  output, handling markdown fences and prose wrapping), id/timestamp
  helpers.
- **`knowledge_base.py`** — Module 9, described in `MODULES.md`.

## Why dataclasses instead of pydantic

The studio's data models are simple, flat, and only need `to_dict` /
`from_dict` for JSON persistence — not runtime validation against
untrusted input. Plain `dataclasses` keep the dependency footprint (and
the offline test suite) to `PyYAML` + `anthropic` only. If validation
against arbitrary/untrusted JSON becomes necessary later, swap `models.py`
for pydantic models — every module already treats `from_dict`/field
access as the only contract, so the change is localized.

## Testing strategy

Every module takes its `LLMClient` as a constructor argument. Tests use
`tests/fakes.FakeLLMClient`, a queue of canned `complete_json` responses,
so the entire pipeline — including prompt template rendering — is
exercised with zero network calls and no API key. This also means the
*parsing* logic (the part most likely to break when a prompt or model
output shape changes) has real regression coverage independent of LLM
output quality, which cannot be unit-tested.
