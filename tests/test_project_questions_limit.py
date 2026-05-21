#!/usr/bin/env python3
"""Regression tests for project question display limits."""

import pytest

from lib import project_profile
from spark import cli


def _profile():
    return {
        "project_key": "limit-proj",
        "domain": "general",
        "phase": "discovery",
        "questions": [],
        "answers": [],
        "goals": [],
        "done": "",
        "milestones": [],
        "references": [],
        "transfers": [],
    }


def _isolate_project_store(monkeypatch, tmp_path):
    monkeypatch.setattr(project_profile, "PROJECT_DIR", tmp_path / ".spark" / "projects")
    monkeypatch.setattr(project_profile, "_get_chip_questions", lambda phase=None: [])


def test_project_questions_limit_zero_prints_no_questions(monkeypatch, tmp_path, capsys):
    _isolate_project_store(monkeypatch, tmp_path)

    cli._print_project_questions(_profile(), 0)

    out = capsys.readouterr().out
    assert "[SPARK] No unanswered questions." in out
    assert "Suggested questions" not in out
    assert "What is the project goal" not in out


def test_project_questions_negative_limit_exits_cleanly(monkeypatch, tmp_path):
    _isolate_project_store(monkeypatch, tmp_path)

    with pytest.raises(SystemExit) as exc:
        cli._print_project_questions(_profile(), -1)

    assert "project question limit must be >= 0" in str(exc.value)


def test_get_suggested_questions_respects_zero(monkeypatch, tmp_path):
    _isolate_project_store(monkeypatch, tmp_path)

    assert project_profile.get_suggested_questions(_profile(), limit=0) == []
    assert len(project_profile.get_suggested_questions(_profile(), limit=2)) == 2
