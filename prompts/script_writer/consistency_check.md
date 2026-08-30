Review the following finished script against the checklist below. Be
strict and specific — do not rubber-stamp.

SCRIPT:
$script_text

CHECKLIST:
$checklist_json

Return ONLY JSON matching this shape:

{
  "results": [
    {
      "item": "must exactly match one checklist item",
      "passes": true,
      "notes": "one sentence: why it passes, or exactly what fails and where"
    }
  ],
  "overall_ready": false,
  "overall_notes": "one or two sentences summarizing what, if anything, must be fixed before this script is production-ready"
}
