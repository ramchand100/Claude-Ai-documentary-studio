from studio.models import Idea, IdeaScore, ResearchDossier, ResearchFinding, Script, ScriptSection, Source


def test_idea_round_trip():
    idea = Idea(title="Why sugar prices spike", summary="...", score=IdeaScore(public_interest=8))
    data = idea.to_dict()
    restored = Idea.from_dict(data)
    assert restored.title == idea.title
    assert restored.score.public_interest == 8
    assert restored.id == idea.id


def test_research_dossier_round_trip():
    src = Source(title="Annual Report 2023", publisher="SBP")
    finding = ResearchFinding(statement="Inflation rose", source_ids=[src.id], confidence="high")
    dossier = ResearchDossier(topic="Inflation", findings=[finding], sources=[src])
    restored = ResearchDossier.from_dict(dossier.to_dict())
    assert restored.topic == "Inflation"
    assert restored.findings[0].statement == "Inflation rose"
    assert restored.sources[0].publisher == "SBP"


def test_script_full_text_includes_all_sections():
    script = Script(
        topic="t",
        title="Title",
        hook="Hook line.",
        sections=[ScriptSection(section_name="Setup", narration="Setup narration.")],
        ending="Ending line.",
    )
    text = script.full_text
    assert "Hook line." in text
    assert "Setup narration." in text
    assert "Ending line." in text
    assert "## Setup" in text
