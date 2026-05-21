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


@pytest.mark.parametrize("since", ["nope", "-1h", "10x", "1 h"])
def test_logs_rejects_invalid_since_filter(log_dir, since, capsys):
    with pytest.raises(SystemExit) as excinfo:
        cli.cmd_logs(_args(since=since))

    assert excinfo.value.code == 1
    out = json.loads(capsys.readouterr().out)
    assert out == {
        "ok": False,
        "error": "since must use a relative time like 30m, 1h, or 2d",
    }


def test_logs_valid_since_filter_still_reads_logs(log_dir, capsys):
    cli.cmd_logs(_args(since="1h"))

    out = json.loads(capsys.readouterr().out)
    assert out["ok"] is True
    assert out["logs"][0]["lines"] == ["one", "two", "three"]
    assert out["logs"][0]["count"] == 3
