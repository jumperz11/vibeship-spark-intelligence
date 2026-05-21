from argparse import Namespace

import pytest

import spark.cli as spark_cli
from lib import hypothesis_tracker


def _args(outcome, correct=True):
    return Namespace(
        testable=False,
        pending=False,
        outcome=outcome,
        correct=correct,
        notes=None,
        limit=10,
    )


class _Tracker:
    def __init__(self, result):
        self.result = result
        self.calls = []

    def record_outcome(self, h_id, idx, correct, notes):
        self.calls.append((h_id, idx, correct, notes))
        return self.result


def test_hypotheses_outcome_rejects_missing_prediction(monkeypatch, capsys):
    tracker = _Tracker(False)
    monkeypatch.setattr(hypothesis_tracker, "get_hypothesis_tracker", lambda: tracker)

    with pytest.raises(SystemExit) as exc:
        spark_cli.cmd_hypotheses(_args("missing:0"))

    assert exc.value.code == 1
    assert tracker.calls == [("missing", 0, True, "")]
    assert "Hypothesis prediction not found: missing:0" in capsys.readouterr().out


def test_hypotheses_outcome_rejects_bad_format(monkeypatch, capsys):
    tracker = _Tracker(True)
    monkeypatch.setattr(hypothesis_tracker, "get_hypothesis_tracker", lambda: tracker)

    with pytest.raises(SystemExit) as exc:
        spark_cli.cmd_hypotheses(_args("missing"))

    assert exc.value.code == 1
    assert tracker.calls == []
    assert "Invalid format" in capsys.readouterr().out


def test_hypotheses_outcome_rejects_non_integer_index(monkeypatch, capsys):
    tracker = _Tracker(True)
    monkeypatch.setattr(hypothesis_tracker, "get_hypothesis_tracker", lambda: tracker)

    with pytest.raises(SystemExit) as exc:
        spark_cli.cmd_hypotheses(_args("missing:notint"))

    assert exc.value.code == 1
    assert tracker.calls == []
    assert "Invalid prediction index" in capsys.readouterr().out


def test_hypotheses_outcome_success(monkeypatch, capsys):
    tracker = _Tracker(True)
    monkeypatch.setattr(hypothesis_tracker, "get_hypothesis_tracker", lambda: tracker)

    spark_cli.cmd_hypotheses(_args("hyp-1:2", correct=False))

    assert tracker.calls == [("hyp-1", 2, False, "")]
    assert "Outcome recorded: incorrect" in capsys.readouterr().out
