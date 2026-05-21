#!/usr/bin/env python3
"""Regression tests for voice growth display limits."""

import json
from types import SimpleNamespace

import pytest

from lib import spark_voice
from spark import cli


def _seed_voice(monkeypatch, tmp_path):
    spark_dir = tmp_path / ".spark"
    voice_file = spark_dir / "voice.json"
    spark_dir.mkdir(parents=True)
    voice_file.write_text(
        json.dumps(
            {
                "opinions": {},
                "growth_moments": [
                    {
                        "before": "guess",
                        "after": "measure",
                        "trigger": "first",
                        "impact": "better evidence",
                        "timestamp": "2026-05-21T19:00:00",
                    },
                    {
                        "before": "skip tests",
                        "after": "run tests",
                        "trigger": "second",
                        "impact": "safer patches",
                        "timestamp": "2026-05-21T19:01:00",
                    },
                ],
                "self_assessments": [],
                "born_at": "2026-05-21T19:00:00",
                "interactions": 0,
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(spark_voice, "SPARK_DIR", spark_dir)
    monkeypatch.setattr(spark_voice, "VOICE_FILE", voice_file)
    monkeypatch.setattr(spark_voice, "_voice", None)


def _voice_args(limit):
    return SimpleNamespace(
        introduce=False,
        opinions=False,
        strong=False,
        growth=True,
        limit=limit,
    )


def test_voice_growth_limit_zero_displays_no_rows(monkeypatch, tmp_path, capsys):
    _seed_voice(monkeypatch, tmp_path)

    cli.cmd_voice(_voice_args(0))

    out = capsys.readouterr().out
    assert "Growth Moments (0)" in out
    assert "Before:" not in out
    assert "skip tests" not in out


def test_voice_growth_negative_limit_exits_cleanly(monkeypatch, tmp_path):
    _seed_voice(monkeypatch, tmp_path)

    with pytest.raises(SystemExit) as exc:
        cli.cmd_voice(_voice_args(-1))

    assert "voice growth limit must be >= 0" in str(exc.value)


def test_spark_voice_recent_growth_respects_zero(monkeypatch, tmp_path):
    _seed_voice(monkeypatch, tmp_path)
    voice = spark_voice.get_spark_voice()

    assert voice.get_recent_growth(0) == []
    assert [m.before for m in voice.get_recent_growth(1)] == ["skip tests"]
