from types import SimpleNamespace

import pytest

import spark.cli as cli


def _args(**overrides):
    values = {
        "max_iterations": 100,
        "timeout": 300.0,
        "drain": True,
        "query": None,
        "memory_limit": 60,
        "pattern_limit": 200,
        "interval": 0.0,
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def test_process_drain_zero_max_iterations_is_noop(monkeypatch, capsys):
    calls = []

    def _run_bridge_cycle(**_kwargs):
        calls.append("cycle")
        return {"pattern_processed": 1, "errors": []}

    monkeypatch.setattr(cli, "run_bridge_cycle", _run_bridge_cycle)
    monkeypatch.setattr(cli, "write_bridge_heartbeat", lambda _stats: calls.append("heartbeat"))
    monkeypatch.setattr(cli, "get_pattern_backlog", lambda: 1)

    cli.cmd_process(_args(max_iterations=0))

    assert calls == []
    assert "bridge_worker cycles: 0, patterns processed: 0" in capsys.readouterr().out


def test_process_rejects_negative_max_iterations(monkeypatch, capsys):
    monkeypatch.setattr(cli, "run_bridge_cycle", lambda **_kwargs: pytest.fail("should not run cycle"))

    with pytest.raises(SystemExit) as exc:
        cli.cmd_process(_args(max_iterations=-1))

    assert exc.value.code == 1
    assert "Max iterations must be zero or greater" in capsys.readouterr().out


def test_process_positive_max_iterations_still_runs(monkeypatch, capsys):
    calls = []

    def _run_bridge_cycle(**_kwargs):
        calls.append("cycle")
        return {"pattern_processed": 2, "errors": []}

    monkeypatch.setattr(cli, "run_bridge_cycle", _run_bridge_cycle)
    monkeypatch.setattr(cli, "write_bridge_heartbeat", lambda _stats: calls.append("heartbeat"))
    monkeypatch.setattr(cli, "get_pattern_backlog", lambda: 0)

    cli.cmd_process(_args(max_iterations=1))

    assert calls == ["cycle", "heartbeat"]
    assert "bridge_worker cycles: 1, patterns processed: 2" in capsys.readouterr().out
