# Modules

Each module below: what it does, its public API, and how to replace or
extend it.

## 1. Idea Engine (`studio/idea_engine.py`)

Generates, categorizes, and scores documentary ideas; detects evergreen
and trending opportunities; recommends series groupings; persists an idea
database (`data/ideas.json` via `IdeaStore`).

Scoring is split on purpose: the LLM judges each of 8 dimensions
(`public_interest`, `evergreen_value`, `educational_value`,
`search_demand`, `story_potential`, `visual_potential`,
`research_difficulty`, `novelty`) 0-10; `IdeaEngine.score_idea` then
computes the weighted total in plain code from
`config/scoring_weights.yaml`. Re-weighting priorities never needs a
re-prompt.

```python
engine = IdeaEngine(llm, PromptLibrary(), kb)
ideas = engine.generate_ideas(seed_topic="circular debt", count=8)
top = engine.recommended(ideas)          # >= recommended_threshold
series = engine.recommend_series(ideas)  # LLM clusters into series
```

**Extend:** add a new scoring dimension by adding it to `IdeaScore`,
`config/scoring_weights.yaml`, and the JSON shape in
`prompts/idea_engine/generate_ideas.md`.

## 2. Research Engine (`studio/research_engine.py`)

Collects and synthesizes findings for a topic, prioritizing government
publications, SBP, PBS, official/annual reports, academic research,
international organizations, and multiple reputable news sources. Every
finding carries a confidence level and its supporting source(s);
disagreement between sources is flagged (`is_contested` +
`conflict_notes`) rather than silently resolved.

Retrieval is pluggable via the `SearchProvider` protocol
(`search(query) -> list[dict]`). With no provider configured, the module
runs in an explicit "knowledge synthesis" mode: it uses the LLM's own
knowledge but caps confidence at "medium" and appends an open question
that everything needs manual verification — it never invents a citation.

```python
class MySearchProvider:
    def search(self, query: str) -> list[dict]:
        ...  # call a real API, vector index, etc.

engine = ResearchEngine(llm, PromptLibrary(), kb, search_provider=MySearchProvider())
dossier = engine.research_topic("SBP policy rate")
engine.unresolved_conflicts(dossier)   # findings needing a human decision
engine.single_source_claims(dossier)   # findings that should get a 2nd source
```

**Extend:** implement `SearchProvider` against SBP/PBS data portals, a
news API, or a vector index over scraped reports — nothing else changes.

## 3. Structure Engine (`studio/structure_engine.py`)

Never forces a topic into one template. Given a topic and its research
dossier, it analyzes what kind of story this is and picks (or builds a
hybrid of) one of ten archetypes — `company_story`,
`economic_explanation`, `policy_analysis`, `historical_documentary`,
`timeline_documentary`, `industry_deep_dive`, `business_case_study`,
`current_event`, `comparative_documentary`, `investigative_documentary` —
always with an explicit rationale for why that structure fits *this*
topic, before any section is generated.

```python
structure = StructureEngine(llm, PromptLibrary(), kb).select_structure(topic, dossier)
print(structure.structure_type, structure.rationale)
for section in structure.sections:
    print(section.name, section.purpose, section.key_questions)
```

**Extend:** add a new archetype name to `prompts/structure_engine/role.md`
and the JSON enum in `select_structure.md` — no code change needed since
`structure_type` is stored as a free string.

## 4. Script Writer (`studio/script_writer.py`)

Writes the narration (hook, per-section narration, ending) in
conversational Pakistani Urdu mixed naturally with simple English,
following the chosen structure and hedging anything the research marked
low-confidence or contested. Also runs `consistency_check(script)`, which
sends the finished script back to the LLM against
`config/quality_rules.yaml:consistency_checklist` (strong hook, logical
flow, no unexplained jargon, every major claim has evidence, balanced
perspective, simple language, smooth transitions, strong ending, visual
opportunities identified, thumbnail opportunities identified) and returns
a pass/fail + notes per item plus an overall verdict.

```python
writer = ScriptWriter(llm, PromptLibrary(), kb)
script = writer.write_script(topic, dossier, structure)
report = writer.consistency_check(script)
assert report["overall_ready"]
```

## 5. Fact Checker (`studio/fact_checker.py`)

Extracts every factual claim from a finished script
(`extract_claims`), then verifies each one against the research
dossier's findings (`verify_claims`), assigning a confidence level and
flags (`weak_claim`, `unsupported_assumption`, `needs_manual_review`).
`fact_check(script, dossier)` runs both steps and returns a
`FactCheckReport` with `.flagged_claims` and `.overall_confidence`
(the weakest confidence among all claims) as convenience properties.

```python
report = FactChecker(llm, PromptLibrary(), kb).fact_check(script, dossier)
for claim in report.flagged_claims:
    print(claim.text, claim.flags, claim.notes)
```

## 6. Visual Planner (`studio/visual_planner.py`)

For every section (including the hook and ending), generates concrete
visual suggestions (map / graph / motion_graphic / archive_footage /
animation / b_roll / screen_recording / document / newspaper_headline),
camera movement suggestions, a transition-in idea, and — for abstract
concepts — a visual metaphor grounded in everyday Pakistani imagery.

```python
plan = VisualPlanner(llm, PromptLibrary(), kb).plan_visuals(script)
```

## 7. Thumbnail Engine (`studio/thumbnail_engine.py`)

Generates multiple thumbnail concepts (visual hierarchy, emotion,
curiosity trigger) and multiple genuinely different title options (each
with CTR reasoning), plus a recommended title/concept pairing — always
honest to what the documentary actually shows.

```python
pkg = ThumbnailEngine(llm, PromptLibrary(), kb).generate(script)
```

## 8. SEO Engine (`studio/seo_engine.py`)

Produces the full publishing package: description, keywords, chapters
(computed from each section's `estimated_seconds`), tags, pinned comment,
community post, Shorts ideas, Instagram carousel ideas, LinkedIn summary,
newsletter summary — each rewritten for its platform, not copy-pasted.

```python
seo = SEOEngine(llm, PromptLibrary(), kb).generate(script)
```

## 9. Knowledge Base (`studio/knowledge_base.py`)

Persistent, reusable production memory: companies, policies, economic
concepts, historical timelines, industries, statistics, people,
recurring explanations, analogies, and sources — one JSON file per
`KnowledgeType` under `data/knowledge_base/`.

```python
kb = KnowledgeBase()
kb.search("circular debt")                 # keyword search, optional tag filter
kb.find_by_name("Engro", "company")
entry, reused = kb.get_or_create(
    "analogy", "Interest rate as rent",
    content_factory=lambda: llm.complete(...),  # only called on a cache miss
)
```

Every other module accepts an optional `kb: KnowledgeBase` and checks it
before asking the LLM to regenerate something already verified —
`ResearchEngine` and `ScriptWriter` do this today via `kb.search(topic)`.

**Extend:** the store is intentionally a plain JSON-per-type format for
inspectability; swap `_load_type`/`_save_type` for a real database if the
knowledge base outgrows flat files — no caller-facing API change needed.
