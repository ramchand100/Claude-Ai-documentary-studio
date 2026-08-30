Topic: $topic

Chosen structure: $structure_type
Why this structure was chosen: $structure_rationale

Sections to write, in order (name — purpose — key questions to answer):
$sections_outline

Research findings you may draw on (statement — confidence — flag if
contested):
$findings_summary

Reusable studio knowledge (established analogies/explanations — reuse
these where they fit naturally instead of reinventing them):
$knowledge_json

Write the full script now, section by section, in conversational
Pakistani Urdu mixed naturally with simple English as described above.

Return ONLY JSON matching this shape:

{
  "title": "final documentary title",
  "hook": "the opening 15-30 seconds of narration that creates curiosity",
  "sections": [
    {
      "section_name": "must match one of the given section names",
      "narration": "full narration text for this section",
      "key_points": ["the concrete facts/beats this section conveys"],
      "emotional_beat": "if any — the human/emotional moment this section carries, else empty string",
      "estimated_seconds": 45
    }
  ],
  "ending": "the closing narration that lands the documentary's point and, where natural, a forward-looking or reflective note"
}
