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


def test_auto_link_limit_zero_processes_nothing(monkeypatch):
    monkeypatch.setattr(
        outcome_log,
        "get_unlinked_outcomes",
        lambda limit=50: pytest.fail("limit 0 should not read or link outcomes"),
    )

    assert outcome_log.auto_link_outcomes(limit=0) == {
        "processed": 0,
        "linked": 0,
        "skipped": 0,
        "matches": [],
    }


def test_auto_link_rejects_negative_limit_before_linking(monkeypatch):
    monkeypatch.setattr(
        outcome_log,
        "get_unlinked_outcomes",
        lambda limit=50: pytest.fail("negative limit should fail before reading outcomes"),
    )

    with pytest.raises(ValueError, match="zero or greater"):
        outcome_log.auto_link_outcomes(limit=-1)


def test_auto_link_cli_reports_limit_validation_errors(monkeypatch, capsys):
    def fail_validation(**kwargs):
        raise ValueError("limit must be zero or greater")

    monkeypatch.setattr(cli, "auto_link_outcomes", fail_validation)

    with pytest.raises(SystemExit) as exc:
        cli.cmd_auto_link(_args(limit=-1))

    assert exc.value.code == 1
    assert "Auto-link failed: limit must be zero or greater" in capsys.readouterr().out


def test_auto_link_cli_preserves_explicit_zero_limit(monkeypatch, capsys):
    calls = []

    def fake_auto_link(**kwargs):
        calls.append(kwargs)
        return {"processed": 0, "linked": 0, "skipped": 0, "matches": []}

    monkeypatch.setattr(cli, "auto_link_outcomes", fake_auto_link)

    cli.cmd_auto_link(_args(limit=0))

    assert calls[0]["limit"] == 0
    assert "Processed: 0" in capsys.readouterr().out
