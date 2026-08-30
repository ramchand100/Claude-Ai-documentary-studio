Generate $count original documentary ideas for the channel.

Seed direction (may be a broad topic, a narrow question, or empty for
"surprise me within the channel's scope"): $seed_topic

Avoid duplicating or lightly rephrasing any of these already-proposed
ideas:
$existing_titles

Return ONLY a JSON array. Each element:

{
  "title": "punchy, curiosity-driving working title",
  "summary": "2-4 sentence plain-language summary of what the documentary covers and why it matters to an ordinary Pakistani viewer",
  "category": "one of the categories listed above",
  "angle": "the specific, non-generic angle this documentary takes",
  "dimension_scores": {
    "public_interest": 0-10,
    "evergreen_value": 0-10,
    "educational_value": 0-10,
    "search_demand": 0-10,
    "story_potential": 0-10,
    "visual_potential": 0-10,
    "research_difficulty": 0-10,
    "novelty": 0-10
  },
  "score_rationale": "one or two sentences justifying the scores",
  "suggested_series": "name of a documentary series this could belong to, or null if standalone"
}
