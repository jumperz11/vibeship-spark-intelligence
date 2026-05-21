from types import SimpleNamespace

import pytest

import spark.cli as cli
from lib.memory_banks import sync_insights_to_banks


def _args(**overrides):
    values = {
        "min_reliability": 0.7,
        "categories": None,
        "dry_run": False,
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def test_sync_banks_rejects_min_reliability_below_range():
    with pytest.raises(ValueError, match="between 0 and 1"):
        sync_insights_to_banks(min_reliability=-0.1, dry_run=True)


def test_sync_banks_rejects_min_reliability_above_range():
    with pytest.raises(ValueError, match="between 0 and 1"):
        sync_insights_to_banks(min_reliability=1.1, dry_run=True)


def test_sync_banks_rejects_unknown_categories():
    with pytest.raises(ValueError, match="unknown categories: nope"):
        sync_insights_to_banks(categories=["wisdom", "nope"], dry_run=True)


def test_sync_banks_cli_reports_validation_errors(monkeypatch, capsys):
    def fail_validation(**kwargs):
        raise ValueError("min_reliability must be between 0 and 1")

    monkeypatch.setattr(cli, "sync_insights_to_banks", fail_validation)

    with pytest.raises(SystemExit) as exc:
        cli.cmd_sync_banks(_args(min_reliability=-1))

    assert exc.value.code == 1
    assert "Sync banks failed: min_reliability must be between 0 and 1" in capsys.readouterr().out
