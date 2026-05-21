import json
from types import SimpleNamespace

import pytest

from spark import cli


def _args(**overrides):
    values = {
        "service": "sparkd",
        "tail": 50,
        "follow": False,
        "since": None,
        "json": True,
    }
    values.update(overrides)
    return SimpleNamespace(**values)


@pytest.fixture
def log_dir(monkeypatch, tmp_path):
    logs = tmp_path / "logs"
    logs.mkdir()
    (logs / "sparkd.log").write_text("one\ntwo\nthree\n", encoding="utf-8")
    monkeypatch.setenv("SPARK_LOG_DIR", str(logs))
    return logs


def test_logs_rejects_negative_tail(log_dir, capsys):
    with pytest.raises(SystemExit) as excinfo:
        cli.cmd_logs(_args(tail=-1))

    assert excinfo.value.code == 1
    out = json.loads(capsys.readouterr().out)
    assert out == {"ok": False, "error": "tail must be zero or greater"}


def test_logs_tail_zero_returns_zero_lines(log_dir, capsys):
    cli.cmd_logs(_args(tail=0))

    out = json.loads(capsys.readouterr().out)
    assert out["ok"] is True
    assert out["logs"] == [{"service": "sparkd", "lines": [], "count": 0}]


def test_logs_positive_tail_still_limits_lines(log_dir, capsys):
    cli.cmd_logs(_args(tail=2))

    out = json.loads(capsys.readouterr().out)
    assert out["logs"][0]["lines"] == ["two", "three"]
    assert out["logs"][0]["count"] == 2
