Documentary title (working): $title
Hook: $hook
One-paragraph summary: $summary

Generate thumbnail concepts and title options for this documentary.

Return ONLY JSON matching this shape:

{
  "concepts": [
    {
      "description": "what the thumbnail image actually shows, concretely enough for a designer to build it",
      "visual_hierarchy": "what's seen first/second/third and why",
      "emotion": "the primary emotion the thumbnail conveys",
      "curiosity_trigger": "the specific mechanism that makes someone stop scrolling"
    }
  ],
  "titles": [
    {"text": "title option", "ctr_reasoning": "why this earns a click, honestly"}
  ],
  "recommended_title": "must exactly match one of the titles above",
  "recommended_concept_index": 0
}

Generate at least 3 concepts and at least 5 title options, each taking a
genuinely different angle on the same true story.
