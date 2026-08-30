from studio.fact_checker import FactChecker
from studio.llm import PromptLibrary
from studio.models import ResearchDossier, ResearchFinding, Script

from .fakes import FakeLLMClient


def test_fact_check_extracts_and_verifies_claims():
    llm = FakeLLMClient(json_responses=[
        [  # extract_claims response
            {"text": "Pakistan imports 60% of its edible oil.", "section_ref": "The Setup", "claim_type": "statistic"},
        ],
        [  # verify_claims response
            {"text": "Pakistan imports 60% of its edible oil.", "matched_finding_index": 0, "confidence": "medium", "flags": ["needs_manual_review"], "notes": "Matches finding but figure should be re-checked."},
        ],
    ])
    checker = FactChecker(llm, PromptLibrary(), kb=None)
    script = Script(topic="Edible oil", title="t", hook="h", ending="e")
    dossier = ResearchDossier(topic="Edible oil", findings=[ResearchFinding(statement="Pakistan is a major edible oil importer", confidence="medium", source_ids=["src_1"])])

    report = checker.fact_check(script, dossier)

    assert len(report.claims) == 1
    claim = report.claims[0]
    assert claim.confidence == "medium"
    assert "needs_manual_review" in claim.flags
    assert claim.supporting_source_ids == ["src_1"]
    assert report.flagged_claims == [claim]
    assert report.overall_confidence == "medium"


def test_fact_check_with_no_claims_returns_empty_report():
    llm = FakeLLMClient(json_responses=[[]])
    checker = FactChecker(llm, PromptLibrary(), kb=None)
    script = Script(topic="t", title="t", hook="h", ending="e")
    dossier = ResearchDossier(topic="t")

    report = checker.fact_check(script, dossier)
    assert report.claims == []
    assert report.overall_confidence == "unverified"
