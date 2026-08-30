from studio.knowledge_base import KnowledgeBase
from studio.models import KnowledgeEntry


def test_add_get_update_delete(tmp_path):
    kb = KnowledgeBase(storage_dir=tmp_path)
    entry = KnowledgeEntry(knowledge_type="company", name="Engro", content="Fertilizer and food conglomerate.")
    kb.add(entry)

    fetched = kb.get(entry.id, "company")
    assert fetched is not None
    assert fetched.name == "Engro"

    fetched.content = "Updated content."
    kb.update(fetched)
    assert kb.get(entry.id, "company").content == "Updated content."

    assert kb.delete(entry.id, "company") is True
    assert kb.get(entry.id, "company") is None


def test_search_matches_name_content_and_tags(tmp_path):
    kb = KnowledgeBase(storage_dir=tmp_path)
    kb.add(KnowledgeEntry(knowledge_type="economic_concept", name="Circular Debt", content="Unpaid energy sector bills.", tags=["energy", "sbp"]))
    kb.add(KnowledgeEntry(knowledge_type="economic_concept", name="Inflation", content="Rising prices over time.", tags=["prices"]))

    results = kb.search("energy")
    assert len(results) == 1
    assert results[0].name == "Circular Debt"

    results = kb.search("", tags=["prices"])
    assert len(results) == 1
    assert results[0].name == "Inflation"


def test_get_or_create_reuses_verified_entry(tmp_path):
    kb = KnowledgeBase(storage_dir=tmp_path)
    entry = KnowledgeEntry(knowledge_type="analogy", name="Interest rate as rent", content="...", verified=True)
    kb.add(entry)

    calls = []

    def factory():
        calls.append(1)
        return "should not be called"

    result, reused = kb.get_or_create("analogy", "Interest rate as rent", factory)
    assert reused is True
    assert result.id == entry.id
    assert calls == []


def test_get_or_create_generates_when_unverified_or_missing(tmp_path):
    kb = KnowledgeBase(storage_dir=tmp_path)

    result, reused = kb.get_or_create("analogy", "New Analogy", lambda: "freshly generated content")
    assert reused is False
    assert result.content == "freshly generated content"
    assert kb.get(result.id, "analogy") is not None
