from __future__ import annotations

from types import SimpleNamespace

import pytest

import spark.cli as spark_cli


def test_project_status_rejects_missing_explicit_project_path(monkeypatch, tmp_path, capsys):
    missing = tmp_path / "missing-project"
    called = {"load_profile": False}

    def _fail_load_profile(_project_dir=None):
        called["load_profile"] = True
        raise AssertionError("load_profile should not run for missing explicit paths")

    monkeypatch.setattr(spark_cli, "load_profile", _fail_load_profile)

    with pytest.raises(SystemExit) as exc:
        spark_cli.cmd_project_status(SimpleNamespace(project=str(missing)))

    out = capsys.readouterr().out

    assert exc.value.code == 1
    assert called["load_profile"] is False
    assert "Project path not found" in out
    assert str(missing) in out


def test_project_status_accepts_existing_explicit_project_path(monkeypatch, tmp_path, capsys):
    project_dir = tmp_path / "project"
    project_dir.mkdir()

    monkeypatch.setattr(
        spark_cli,
        "load_profile",
        lambda project: {
            "project_key": project.name,
            "domain": "engineering",
            "phase": "discovery",
            "questions": [],
        },
    )

    spark_cli.cmd_project_status(SimpleNamespace(project=str(project_dir)))

    out = capsys.readouterr().out

    assert "[SPARK] Project: project" in out
    assert "Domain: engineering" in out
