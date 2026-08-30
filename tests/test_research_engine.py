from studio.knowledge_base import KnowledgeBase
from studio.llm import PromptLibrary
from studio.research_engine import ResearchEngine

from .fakes import FakeLLMClient


def test_research_without_evidence_caps_confidence_and_flags_manual_review(tmp_path):
    llm = FakeLLMClient(json_responses=[{
        "findings": [
            {"statement": "Pakistan imports most of its palm oil.", "confidence": "medium", "is_contested": False, "conflict_notes": ""},
        ],
        "open_questions": ["Confirm palm oil import share with PBS trade data."],
    }])
    kb = KnowledgeBase(storage_dir=tmp_path)
    engine = ResearchEngine(llm, PromptLibrary(), kb, search_provider=None)

    dossier = engine.research_topic("Pakistan cooking oil imports")

    assert dossier.findings[0].confidence == "medium"
    assert dossier.sources == []
    assert any("manual verification" in q for q in dossier.open_questions)


def test_research_with_evidence_links_sources_and_flags_conflicts(tmp_path):
    class FakeSearch:
        def search(self, query):
            return [{"title": "SBP Annual Report", "publisher": "SBP", "url": "https://sbp.org.pk", "snippet": "...", "published_date": "2023-06-01", "source_type": "sbp"}]

    llm = FakeLLMClient(json_responses=[{
        "findings": [
            {"statement": "Policy rate was raised to 22%.", "source_titles": ["SBP Annual Report"], "confidence": "high", "is_contested": True, "conflict_notes": "News sources cite 21.5%."},
        ],
        "sources_used": [
            {"title": "SBP Annual Report", "publisher": "SBP", "source_type": "sbp", "url": "https://sbp.org.pk", "published_date": "2023-06-01", "reliability_tier": "high"},
        ],
        "open_questions": [],
    }])
    kb = KnowledgeBase(storage_dir=tmp_path)
    engine = ResearchEngine(llm, PromptLibrary(), kb, search_provider=FakeSearch())

    dossier = engine.research_topic("SBP policy rate")

    assert len(dossier.sources) == 1
    assert dossier.findings[0].source_ids == [dossier.sources[0].id]
    assert engine.unresolved_conflicts(dossier) == [dossier.findings[0]]
    assert engine.single_source_claims(dossier) == [dossier.findings[0]]
