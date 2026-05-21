from types import SimpleNamespace

import pytest

import spark.cli as cli
from lib import validation_loop


def _args(**overrides):
    values = {"limit": 100}
    values.update(overrides)
    return SimpleNamespace(**values)


def test_outcome_validation_limit_zero_processes_nothing(monkeypatch):
    monkeypatch.setattr(
        validation_loop,
        "get_cognitive_learner",
        lambda: pytest.fail("limit 0 should not initialize learner state"),
    )

    assert validation_loop.process_outcome_validation(limit=0) == {
        "processed": 0,
        "validated": 0,
        "contradicted": 0,
        "surprises": 0,
    }


def test_outcome_validation_rejects_negative_limit(monkeypatch):
    monkeypatch.setattr(
        validation_loop,
        "get_cognitive_learner",
        lambda: pytest.fail("negative limit should fail before initializing learner state"),
    )

    with pytest.raises(ValueError, match="zero or greater"):
        validation_loop.process_outcome_validation(limit=-1)


def test_outcome_validate_cli_preserves_explicit_zero_limit(monkeypatch, capsys):
    calls = []

    def fake_process(*, limit):
        calls.append(limit)
        return {"processed": 0, "validated": 0, "contradicted": 0, "surprises": 0}

    monkeypatch.setattr(cli, "process_outcome_validation", fake_process)

    cli.cmd_outcome_validate(_args(limit=0))

    assert calls == [0]
    assert "Processed: 0" in capsys.readouterr().out


def test_outcome_validate_cli_reports_negative_limit(monkeypatch, capsys):
    def fail_validation(*, limit):
        raise ValueError("limit must be zero or greater")

    monkeypatch.setattr(cli, "process_outcome_validation", fail_validation)

    with pytest.raises(SystemExit) as exc:
        cli.cmd_outcome_validate(_args(limit=-1))

    assert exc.value.code == 1
    assert "Outcome validation failed: limit must be zero or greater" in capsys.readouterr().out
