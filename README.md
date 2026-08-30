# Pakistani Documentary AI Studio

An AI documentary **production system** — not a script generator — for a
YouTube channel that explains complex economy, business, and policy
topics in simple language for ordinary Pakistanis (students, shopkeepers,
office workers, small business owners, housewives, drivers, farmers).

It researches topics, generates and scores ideas, chooses a documentary
structure suited to the specific story, writes the script, fact-checks
every claim, plans visuals, designs thumbnails/titles, produces the full
SEO/publishing package, and maintains a reusable knowledge base — as nine
independent, replaceable modules. See `docs/ARCHITECTURE.md` and
`docs/MODULES.md` for the full design.

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then fill in ANTHROPIC_API_KEY
```

## Usage

Generate and score documentary ideas:

```bash
export ANTHROPIC_API_KEY=...
python -m studio.cli ideas --seed "circular debt" --count 8
```

Run the full production pipeline for one topic (research -> structure ->
script -> fact-check -> visuals -> thumbnails -> SEO):

```bash
python -m studio.cli produce "Why does Pakistan import sugar every year?"
```

Each run writes a complete JSON production artifact to
`data/productions/<script-id>.json` containing every module's output.

## Programmatic use

```python
from studio.llm import AnthropicLLMClient
from studio.knowledge_base import KnowledgeBase
from studio.pipeline import DocumentaryStudio

studio = DocumentaryStudio(llm=AnthropicLLMClient(), kb=KnowledgeBase())
result = studio.produce("SBP's interest rate policy explained")
studio.save(result)
```

Every module (`IdeaEngine`, `ResearchEngine`, `StructureEngine`,
`ScriptWriter`, `FactChecker`, `VisualPlanner`, `ThumbnailEngine`,
`SEOEngine`, `KnowledgeBase`) can also be used standalone — see
`docs/MODULES.md`.

## Configuration

Nothing about tone, scoring, or quality rules is hardcoded in Python:

- `config/settings.yaml` — model settings, audience/language rules, trusted
  source types
- `config/scoring_weights.yaml` — idea-scoring dimension weights and
  evergreen/trending/recommended thresholds
- `config/quality_rules.yaml` — the writing and pre-publish consistency
  checklists

Prompt text lives entirely under `prompts/` as editable `.md` templates —
changing what the studio says never requires a code change.

## Tests

```bash
pip install -r requirements.txt
pytest
```

The test suite runs fully offline against `tests/fakes.FakeLLMClient` — no
API key or network access is required to validate parsing, scoring math,
and the pipeline wiring.

## Project layout

```
config/            YAML configuration (see above)
prompts/            Per-module prompt templates + shared studio identity
src/studio/         The nine modules + core infrastructure (config, llm, models)
data/                Runtime output: ideas.json, knowledge_base/, productions/
tests/               Offline test suite (FakeLLMClient, no network)
docs/                Architecture and per-module documentation
```
