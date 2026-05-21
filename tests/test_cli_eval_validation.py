from types import SimpleNamespace

import pytest

from spark import cli


def _args(days=7.0, sim=0.72):
    return SimpleNamespace(days=days, sim=sim)


def test_eval_rejects_negative_days(monkeypatch, capsys):
    called = False

    def _evaluate_predictions(**_kwargs):
        nonlocal called
        called = True

    monkeypatch.setattr(cli, "evaluate_predictions", _evaluate_predictions)

    with pytest.raises(SystemExit) as exc:
        cli.cmd_eval(_args(days=-1, sim=0.72))

    assert exc.value.code == 1
    assert not called
    assert "days must be zero or greater" in capsys.readouterr().out


def test_eval_rejects_similarity_below_range(monkeypatch, capsys):
    called = False

    def _evaluate_predictions(**_kwargs):
        nonlocal called
        called = True

    monkeypatch.setattr(cli, "evaluate_predictions", _evaluate_predictions)

    with pytest.raises(SystemExit) as exc:
        cli.cmd_eval(_args(days=7, sim=-0.01))

    assert exc.value.code == 1
    assert not called
    assert "Similarity threshold must be between 0 and 1" in capsys.readouterr().out


def test_eval_rejects_similarity_above_range(monkeypatch, capsys):
    called = False

    def _evaluate_predictions(**_kwargs):
        nonlocal called
        called = True

    monkeypatch.setattr(cli, "evaluate_predictions", _evaluate_predictions)

    with pytest.raises(SystemExit) as exc:
        cli.cmd_eval(_args(days=7, sim=1.01))

    assert exc.value.code == 1
    assert not called
    assert "Similarity threshold must be between 0 and 1" in capsys.readouterr().out


def test_eval_accepts_boundary_values(monkeypatch, capsys):
    seen = {}

    def _evaluate_predictions(**kwargs):
        seen.update(kwargs)
        return {
            "predictions": 1,
            "outcomes": 1,
            "matched": 0,
            "validated": 0,
            "contradicted": 0,
            "precision": 0.0,
            "outcome_coverage": 0.0,
        }

    monkeypatch.setattr(cli, "evaluate_predictions", _evaluate_predictions)

    cli.cmd_eval(_args(days=0, sim=0.0))

    assert seen == {"max_age_s": 0.0, "sim_threshold": 0.0}
    assert "Evaluation" in capsys.readouterr().out
