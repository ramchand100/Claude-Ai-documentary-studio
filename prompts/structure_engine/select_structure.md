Topic: $topic

Research findings available (statement — confidence):
$findings_summary

Open research questions still unresolved:
$open_questions

Analyze what kind of story this is, then choose the single best-fit
structure archetype, or design a hybrid if the story genuinely needs one.
Break it into an ordered list of sections that will carry the documentary
from hook to ending.

Return ONLY JSON matching this shape:

{
  "structure_type": "one of: company_story, economic_explanation, policy_analysis, historical_documentary, timeline_documentary, industry_deep_dive, business_case_study, current_event, comparative_documentary, investigative_documentary, hybrid",
  "rationale": "why this structure (or hybrid) is the best fit for THIS topic specifically, referencing what makes this story distinctive",
  "hybrid_components": ["list the archetypes combined, only if structure_type is hybrid, else empty array"],
  "sections": [
    {
      "name": "short section label, e.g. 'The Setup', 'The Turning Point'",
      "purpose": "what this section accomplishes in the story and why it comes at this point",
      "key_questions": ["which of Why/How/Who benefits/Who loses/What happens next/Why should viewers care this section answers, if any"],
      "notes": "any research gap or sourcing caution the scriptwriter should know about this section"
    }
  ]
}
