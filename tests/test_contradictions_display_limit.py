#!/usr/bin/env python3
"""Regression tests for contradictions display limits."""

from types import SimpleNamespace

import pytest

from lib import contradiction_detector
from lib.contradiction_detector import (
    Contradiction,
    ContradictionDetector,
    ContradictionType,
)
from spark import cli


def _seed_detector(monkeypatch, tmp_path):
    contradictions_file = tmp_path / ".spark" / "contradictions.json"
    monkeypatch.setattr(ContradictionDetector, "CONTRADICTIONS_FILE", contradictions_file)
    detector = ContradictionDetector()
    detector.contradictions = [
        Contradiction(
            existing_key="a",
            existing_text="Always run broad tests",
            new_text="Never run broad tests",
            similarity=0.9,
            contradiction_type=ContradictionType.DIRECT,
            confidence=0.95,
        ),
        Contradiction(
            existing_key="b",
            existing_text="Prefer small patches",
            new_text="Avoid small patches",
            similarity=0.8,
            contradiction_type=ContradictionType.DIRECT,
            confidence=0.85,
        ),
    ]
    monkeypatch.setattr(contradiction_detector, "_detector", detector)


def _args(limit):
    return SimpleNamespace(
        unresolved=True,
        resolve=None,
        resolution_type=None,
        resolution=None,
        limit=limit,
    )


def test_contradictions_unresolved_limit_zero_displays_no_rows(monkeypatch, tmp_path, capsys):
    _seed_detector(monkeypatch, tmp_path)

    cli.cmd_contradictions(_args(0))

    out = capsys.readouterr().out
    assert "Unresolved Contradictions (0)" in out
    assert "Always run broad tests" not in out
    assert "Prefer small patches" not in out


def test_contradictions_unresolved_negative_limit_exits_cleanly(monkeypatch, tmp_path):
    _seed_detector(monkeypatch, tmp_path)

    with pytest.raises(SystemExit) as exc:
        cli.cmd_contradictions(_args(-1))

    assert "contradiction limit must be >= 0" in str(exc.value)


def test_contradictions_unresolved_positive_limit_bounds_header(monkeypatch, tmp_path, capsys):
    _seed_detector(monkeypatch, tmp_path)

    cli.cmd_contradictions(_args(1))

    out = capsys.readouterr().out
    assert "Unresolved Contradictions (1)" in out
    assert "Always run broad tests" in out
    assert "Prefer small patches" not in out
