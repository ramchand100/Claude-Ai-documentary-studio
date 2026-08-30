Verify each extracted claim against the research evidence available.
Every claim must get a confidence level and, where warranted, flags — see
the rules above for exactly when to apply "needs_manual_review".

CLAIMS TO VERIFY:
$claims_json

RESEARCH EVIDENCE AVAILABLE (statement — confidence assigned during
research — supporting sources):
$findings_json

Return ONLY a JSON array, one element per input claim, in the same order:

{
  "text": "must exactly match the input claim's text",
  "matched_finding_index": -1,
  "confidence": "high|medium|low|unverified",
  "flags": ["weak_claim", "unsupported_assumption", "needs_manual_review"],
  "notes": "one sentence explaining the confidence/flags decision"
}

Use matched_finding_index to point at the 0-based index of the research
finding (in the order given above) that best supports this claim, or -1
if no finding supports it at all.
