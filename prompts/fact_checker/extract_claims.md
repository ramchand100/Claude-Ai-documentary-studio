Extract every factual claim from this script, section by section. Do not
extract stylistic or transitional lines that assert nothing checkable.

SCRIPT:
$script_text

Return ONLY a JSON array. Each element:

{
  "text": "the claim, quoted or closely paraphrased from the script",
  "section_ref": "the section name it appears in",
  "claim_type": "fact|interpretation|statistic"
}
