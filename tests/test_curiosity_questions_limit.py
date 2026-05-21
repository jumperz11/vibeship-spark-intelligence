#!/usr/bin/env python3
"""Regression tests for curiosity question display limits."""

from types import SimpleNamespace

import pytest

from lib import curiosity_engine
from lib.curiosity_engine import CuriosityEngine, GapType, KnowledgeGap
from spark import cli


def _seed_engine(monkeypatch, tmp_path):
    gaps_file = tmp_path / ".spark" / "knowledge_gaps.json"
    monkeypatch.setattr(CuriosityEngine, "GAPS_FILE", gaps_file)
    engine = CuriosityEngine()
    engine.gaps = {
        "why": KnowledgeGap(
            gap_type=GapType.WHY,
            topic="tests",
            question="Why did the tests fail?",
            source_insight="tests failed",
            priority=0.9,
        ),
        "how": KnowledgeGap(
            gap_type=GapType.HOW,
            topic="deploy",
            question="How should deploy recover?",
            source_insight="deploy failed",
            priority=0.8,
        ),
    }
    monkeypatch.setattr(curiosity_engine, "_engine", engine)
    return engine


def _args(limit):
    return SimpleNamespace(
        questions=True,
        limit=limit,
        fill=None,
        answer=None,
        not_valuable=False,
    )


def test_curiosity_questions_limit_zero_displays_no_rows(monkeypatch, tmp_path, capsys):
    _seed_engine(monkeypatch, tmp_path)

    cli.cmd_curiosity(_args(0))

    out = capsys.readouterr().out
    assert "Open Questions (0)" in out
    assert "Why did the tests fail?" not in out
    assert "How should deploy recover?" not in out


def test_curiosity_questions_negative_limit_exits_cleanly(monkeypatch, tmp_path):
    _seed_engine(monkeypatch, tmp_path)

    with pytest.raises(SystemExit) as exc:
        cli.cmd_curiosity(_args(-1))

    assert "curiosity question limit must be >= 0" in str(exc.value)


def test_curiosity_engine_open_questions_respects_zero(monkeypatch, tmp_path):
    engine = _seed_engine(monkeypatch, tmp_path)

    assert engine.get_open_questions(0) == []
    assert [gap.topic for gap in engine.get_open_questions(1)] == ["tests"]
