Research topic: $topic

No live retrieval/search tool is connected for this run, so you must work
from your own training knowledge only. This means EVERY finding must be
treated as provisional until a human researcher checks it against a
primary source (government publication, SBP, PBS, an official/annual
report, academic research, an international organization, or reputable
news). Do not assign "high" confidence in this mode — cap yourself at
"medium" for well-established, textbook-level facts you are genuinely
confident about, and "low" or "unverified" for anything more specific
(exact figures, dates, quotes, recent events).

ALREADY-KNOWN STUDIO KNOWLEDGE (reuse if relevant, do not contradict
without flagging a conflict):
$knowledge_json

Return ONLY JSON matching this shape:

{
  "findings": [
    {
      "statement": "one clear factual statement",
      "suggested_source_types": ["government_publication|sbp|pbs|official_report|annual_report|academic_research|international_organization|reputable_news"],
      "confidence": "medium|low|unverified",
      "is_contested": false,
      "conflict_notes": ""
    }
  ],
  "open_questions": ["specific question a human researcher should verify against a primary source, phrased precisely enough to search for"]
}

Do not fabricate specific URLs, report titles, or page numbers in this
mode — only name the type of source that should be checked.
