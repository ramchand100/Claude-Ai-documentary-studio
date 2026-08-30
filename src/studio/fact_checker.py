"""Module 5: Fact Checker.

Extracts every factual claim from a finished script, verifies each one
against the research dossier's findings, marks confidence levels, and
flags weak claims, unsupported assumptions, and anything that needs a
human to manually review before the script airs.
"""

from __future__ import annotations

from studio.base import BaseModule
from studio.models import ExtractedClaim, FactCheckReport, ResearchDossier, Script

_ROLE = "fact_checker/role.md"


class FactChecker(BaseModule):
    def extract_claims(self, script: Script) -> list[ExtractedClaim]:
        system = self.system_prompt(_ROLE)
        user = self.prompts.render("fact_checker/extract_claims.md", script_text=script.full_text)
        raw_claims = self.llm.complete_json(system=system, user=user)
        if not isinstance(raw_claims, list):
            raise ValueError(f"Expected a JSON array of claims, got: {type(raw_claims)}")
        return [
            ExtractedClaim(
                text=c["text"],
                section_ref=c.get("section_ref", ""),
                claim_type=c.get("claim_type", "fact"),
            )
            for c in raw_claims
        ]

    def verify_claims(self, claims: list[ExtractedClaim], dossier: ResearchDossier) -> list[ExtractedClaim]:
        if not claims:
            return []
        claims_json = [{"text": c.text, "section_ref": c.section_ref, "claim_type": c.claim_type} for c in claims]
        findings_json = [
            {
                "statement": f.statement,
                "confidence": f.confidence,
                "source_ids": f.source_ids,
                "is_contested": f.is_contested,
            }
            for f in dossier.findings
        ]

        system = self.system_prompt(_ROLE)
        user = self.prompts.render(
            "fact_checker/verify_claims.md",
            claims_json=claims_json,
            findings_json=findings_json,
        )
        results = self.llm.complete_json(system=system, user=user)
        if not isinstance(results, list):
            raise ValueError(f"Expected a JSON array of verifications, got: {type(results)}")

        for claim, result in zip(claims, results):
            claim.confidence = result.get("confidence", "unverified")
            claim.flags = result.get("flags", [])
            claim.notes = result.get("notes", "")
            idx = result.get("matched_finding_index", -1)
            if isinstance(idx, int) and 0 <= idx < len(dossier.findings):
                claim.supporting_source_ids = dossier.findings[idx].source_ids
        return claims

    def fact_check(self, script: Script, dossier: ResearchDossier) -> FactCheckReport:
        claims = self.extract_claims(script)
        claims = self.verify_claims(claims, dossier)
        return FactCheckReport(script_id=script.id, claims=claims)
