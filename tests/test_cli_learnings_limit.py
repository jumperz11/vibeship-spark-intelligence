from types import SimpleNamespace

import pytest

from lib.cognitive_learner import CognitiveCategory, CognitiveLearner
from spark import cli


@pytest.fixture
def learner_home(monkeypatch, tmp_path):
    from lib import cognitive_learner as cl

    monkeypatch.setattr(CognitiveLearner, "INSIGHTS_FILE", tmp_path / "cognitive_insights.json")
    monkeypatch.setattr(CognitiveLearner, "LOCK_FILE", tmp_path / ".cognitive.lock")
    cl._cognitive_learner = None
    yield tmp_path
    cl._cognitive_learner = None


def _seed_insight():
    learner = cli.get_cognitive_learner()
    learner.add_insight(
        category=CognitiveCategory.COMMUNICATION,
        insight="User likes direct summaries",
        context="test",
        confidence=0.7,
    )


def test_learnings_rejects_negative_limit(learner_home, capsys):
    with pytest.raises(SystemExit) as excinfo:
        cli.cmd_learnings(SimpleNamespace(limit=-1))

    assert excinfo.value.code == 1
    assert "Learnings limit must be zero or greater" in capsys.readouterr().out


def test_learnings_zero_limit_shows_no_insights(learner_home, capsys):
    _seed_insight()

    cli.cmd_learnings(SimpleNamespace(limit=0))

    out = capsys.readouterr().out
    assert "showing 0 of 1" in out
    assert "User likes direct summaries" not in out


def test_learnings_positive_limit_still_shows_insights(learner_home, capsys):
    _seed_insight()

    cli.cmd_learnings(SimpleNamespace(limit=1))

    out = capsys.readouterr().out
    assert "showing 1 of 1" in out
    assert "User likes direct summaries" in out
