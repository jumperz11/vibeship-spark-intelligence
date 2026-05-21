from argparse import Namespace

import pytest

import spark.cli as spark_cli


def _args(phase):
    return Namespace(set_phase=phase, project=None)


def test_project_phase_rejects_invalid_phase_without_writing(monkeypatch, capsys):
    profile = {"phase": "discovery", "phase_history": []}
    calls = {"load_profile": 0, "ensure_questions": 0}

    def _load_profile(_project=None):
        calls["load_profile"] += 1
        return profile

    monkeypatch.setattr(spark_cli, "load_profile", _load_profile)
    monkeypatch.setattr(spark_cli, "ensure_questions", lambda _profile: calls.__setitem__("ensure_questions", 1))

    with pytest.raises(SystemExit) as exc:
        spark_cli.cmd_project_phase(_args("invalid"))

    assert exc.value.code == 1
    assert "Invalid phase" in capsys.readouterr().out
    assert profile == {"phase": "discovery", "phase_history": []}
    assert calls == {"load_profile": 0, "ensure_questions": 0}


def test_project_phase_accepts_valid_phase(monkeypatch, capsys):
    profile = {"phase": "discovery", "phase_history": []}
    calls = {"ensure_questions": 0}

    monkeypatch.setattr(spark_cli, "load_profile", lambda _project=None: profile)
    monkeypatch.setattr(spark_cli, "ensure_questions", lambda _profile: calls.__setitem__("ensure_questions", 1))

    spark_cli.cmd_project_phase(_args("prototype"))

    assert "Phase set: prototype" in capsys.readouterr().out
    assert profile["phase"] == "prototype"
    assert profile["phase_history"][0]["text"] == "phase -> prototype"
    assert calls == {"ensure_questions": 1}


def test_project_phase_normalizes_valid_phase(monkeypatch, capsys):
    profile = {"phase": "discovery", "phase_history": []}

    monkeypatch.setattr(spark_cli, "load_profile", lambda _project=None: profile)
    monkeypatch.setattr(spark_cli, "ensure_questions", lambda _profile: 0)

    spark_cli.cmd_project_phase(_args(" Launch "))

    assert "Phase set: launch" in capsys.readouterr().out
    assert profile["phase"] == "launch"
