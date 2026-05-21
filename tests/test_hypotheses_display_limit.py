#!/usr/bin/env python3
"""Regression tests for hypotheses display limits."""

from types import SimpleNamespace

import pytest

from lib import hypothesis_tracker
from lib.hypothesis_tracker import Hypothesis, HypothesisState, HypothesisTracker, Prediction
from spark import cli


def _seed_tracker(monkeypatch, tmp_path):
    hypotheses_file = tmp_path / ".spark" / "hypotheses.json"
    monkeypatch.setattr(HypothesisTracker, "HYPOTHESES_FILE", hypotheses_file)
    tracker = HypothesisTracker()
    first = Hypothesis(
        statement="Fast tests catch regressions",
        evidence=["ci found bug"],
        counter_evidence=[],
        predictions=[Prediction("next change fails fast", "ci")],
        state=HypothesisState.HYPOTHESIS,
        confidence=0.9,
        domain="ci",
    )
    second = Hypothesis(
        statement="Small patches review better",
        evidence=["reviewer liked narrow diff"],
        counter_evidence=[],
        predictions=[Prediction("next review is quick", "review")],
        state=HypothesisState.TESTING,
        confidence=0.8,
        domain="review",
    )
    tracker.hypotheses = {
        first.hypothesis_id: first,
        second.hypothesis_id: second,
    }
    monkeypatch.setattr(hypothesis_tracker, "_tracker", tracker)
    return tracker


def _args(**kwargs):
    defaults = {
        "testable": False,
        "pending": False,
        "outcome": None,
        "correct": False,
        "notes": "",
        "limit": 10,
    }
    defaults.update(kwargs)
    return SimpleNamespace(**defaults)


def test_hypotheses_testable_limit_zero_displays_no_rows(monkeypatch, tmp_path, capsys):
    _seed_tracker(monkeypatch, tmp_path)

    cli.cmd_hypotheses(_args(testable=True, limit=0))

    out = capsys.readouterr().out
    assert "Testable Hypotheses (0)" in out
    assert "Fast tests catch regressions" not in out


def test_hypotheses_pending_limit_zero_displays_no_rows(monkeypatch, tmp_path, capsys):
    _seed_tracker(monkeypatch, tmp_path)

    cli.cmd_hypotheses(_args(pending=True, limit=0))

    out = capsys.readouterr().out
    assert "Pending Predictions (0)" in out
    assert "next change fails fast" not in out


def test_hypotheses_negative_limits_exit_cleanly(monkeypatch, tmp_path):
    _seed_tracker(monkeypatch, tmp_path)

    with pytest.raises(SystemExit) as testable_exc:
        cli.cmd_hypotheses(_args(testable=True, limit=-1))
    with pytest.raises(SystemExit) as pending_exc:
        cli.cmd_hypotheses(_args(pending=True, limit=-1))

    assert "hypothesis limit must be >= 0" in str(testable_exc.value)
    assert "hypothesis limit must be >= 0" in str(pending_exc.value)


def test_hypothesis_tracker_testable_respects_zero(monkeypatch, tmp_path):
    tracker = _seed_tracker(monkeypatch, tmp_path)

    assert tracker.get_testable_hypotheses(0) == []
    assert [h.statement for h in tracker.get_testable_hypotheses(1)] == [
        "Fast tests catch regressions"
    ]
