Research topic: $topic

You have been given the following retrieved evidence snippets to work
from (each already has a real title/publisher/url — do not alter them).
Base your findings ONLY on this evidence plus well-established general
knowledge; do not invent facts beyond it.

EVIDENCE:
$evidence_json

ALREADY-KNOWN STUDIO KNOWLEDGE (reuse if relevant, do not contradict
without flagging a conflict):
$knowledge_json

Return ONLY JSON matching this shape:

{
  "findings": [
    {
      "statement": "one clear factual statement",
      "source_titles": ["exact title of a source from EVIDENCE that supports this"],
      "confidence": "high|medium|low|unverified",
      "is_contested": false,
      "conflict_notes": ""
    }
  ],
  "sources_used": [
    {
      "title": "must exactly match a title from EVIDENCE",
      "publisher": "...",
      "source_type": "government_publication|sbp|pbs|official_report|annual_report|academic_research|international_organization|reputable_news|other",
      "url": "...",
      "published_date": "YYYY-MM-DD or empty string",
      "reliability_tier": "high|medium|low"
    }
  ],
  "open_questions": ["unresolved question a human researcher should chase down"]
}
