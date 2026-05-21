from types import SimpleNamespace

import pytest

import spark.cli as cli
from lib import outcome_log


def _args(**overrides):
    values = {
        "min_similarity": 0.25,
        "limit": 50,
        "dry_run": False,
        "preview": False,
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def test_auto_link_rejects_negative_similarity_before_linking(monkeypatch):
    monkeypatch.setattr(
        outcome_log,
        "get_unlinked_outcomes",
        lambda limit=50: pytest.fail("invalid threshold should fail before reading outcomes"),
    )

    with pytest.raises(ValueError, match="between 0 and 1"):
        outcome_log.auto_link_outcomes(min_similarity=-0.1)


def test_auto_link_rejects_similarity_above_one_before_linking(monkeypatch):
    monkeypatch.setattr(
        outcome_log,
        "get_unlinked_outcomes",
        lambda limit=50: pytest.fail("invalid threshold should fail before reading outcomes"),
    )

    with pytest.raises(ValueError, match="between 0 and 1"):
        outcome_log.auto_link_outcomes(min_similarity=1.1)


def test_auto_link_cli_reports_validation_errors(monkeypatch, capsys):
    def fail_validation(**kwargs):
        raise ValueError("min_similarity must be between 0 and 1")

    monkeypatch.setattr(cli, "auto_link_outcomes", fail_validation)

    with pytest.raises(SystemExit) as exc:
        cli.cmd_auto_link(_args(min_similarity=-1))

    assert exc.value.code == 1
    assert "Auto-link failed: min_similarity must be between 0 and 1" in capsys.readouterr().out


def test_auto_link_accepts_valid_boundary_similarity(monkeypatch):
    calls = []

    monkeypatch.setattr(outcome_log, "get_unlinked_outcomes", lambda limit=50: [])
    monkeypatch.setattr(
        outcome_log,
        "get_cognitive_learner",
        lambda: pytest.fail("no outcomes means learner is not needed"),
        raising=False,
    )

    result = outcome_log.auto_link_outcomes(min_similarity=0.0, dry_run=True)
    calls.append(result)
    result = outcome_log.auto_link_outcomes(min_similarity=1.0, dry_run=True)
    calls.append(result)

    assert calls == [
        {"processed": 0, "linked": 0, "skipped": 0, "matches": []},
        {"processed": 0, "linked": 0, "skipped": 0, "matches": []},
    ]
