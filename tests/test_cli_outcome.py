from __future__ import annotations

from types import SimpleNamespace

import spark.cli as spark_cli


def _args(**kwargs):
    defaults = {
        "pending": False,
        "limit": 5,
        "result": None,
        "text": None,
        "tool": None,
        "time": None,
        "session_id": None,
        "link_key": None,
        "link_count": 0,
        "link_latest": False,
        "auto_link": False,
        "link_window_mins": 30,
    }
    defaults.update(kwargs)
    return SimpleNamespace(**defaults)


def test_cmd_outcome_does_not_record_unknown_when_stdin_closes(monkeypatch, capsys):
    appended = []

    monkeypatch.setattr("builtins.input", lambda _prompt: (_ for _ in ()).throw(EOFError))
    monkeypatch.setattr(spark_cli, "append_outcome", lambda row: appended.append(row))

    spark_cli.cmd_outcome(_args())

    out = capsys.readouterr().out

    assert appended == []
    assert "Outcome not recorded" in out
    assert "--result yes|no|partial" in out


def test_cmd_outcome_records_explicit_result(monkeypatch, capsys):
    appended = []

    monkeypatch.setattr(spark_cli, "append_outcome", lambda row: appended.append(row))

    spark_cli.cmd_outcome(_args(result="yes", text="worked", tool="pytest", time=123.0))

    out = capsys.readouterr().out

    assert len(appended) == 1
    assert appended[0]["result"] == "yes"
    assert appended[0]["polarity"] == "pos"
    assert appended[0]["text"] == "worked"
    assert appended[0]["tool"] == "pytest"
    assert "Outcome recorded: yes" in out
