from types import SimpleNamespace

import pytest

from spark import cli


def _args(**overrides):
    data = {
        "drain": True,
        "interval": 1.0,
        "timeout": 300.0,
        "max_iterations": 100,
        "pattern_limit": 200,
        "memory_limit": 60,
        "query": None,
    }
    data.update(overrides)
    return SimpleNamespace(**data)


def _patch_worker(monkeypatch):
    calls = {"cycles": 0, "heartbeats": 0}

    def _run_bridge_cycle(**_kwargs):
        calls["cycles"] += 1
        return {"pattern_processed": 0}

    def _write_bridge_heartbeat(_stats):
        calls["heartbeats"] += 1
        return True

    monkeypatch.setattr(cli, "run_bridge_cycle", _run_bridge_cycle)
    monkeypatch.setattr(cli, "write_bridge_heartbeat", _write_bridge_heartbeat)
    monkeypatch.setattr(cli, "get_pattern_backlog", lambda: 0)
    return calls


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("timeout", -1, "Timeout must be zero or greater"),
        ("interval", -1, "Interval must be zero or greater"),
        ("memory_limit", -1, "Memory limit must be zero or greater"),
        ("pattern_limit", -1, "Pattern limit must be zero or greater"),
    ],
)
def test_process_rejects_negative_runtime_bounds(monkeypatch, capsys, field, value, message):
    calls = _patch_worker(monkeypatch)

    with pytest.raises(SystemExit) as exc:
        cli.cmd_process(_args(**{field: value}))

    assert exc.value.code == 1
    assert calls == {"cycles": 0, "heartbeats": 0}
    assert message in capsys.readouterr().out


def test_process_drain_zero_timeout_does_not_run_cycle(monkeypatch, capsys):
    calls = _patch_worker(monkeypatch)

    cli.cmd_process(_args(drain=True, timeout=0))

    assert calls == {"cycles": 0, "heartbeats": 0}
    assert "bridge_worker cycles: 0, patterns processed: 0" in capsys.readouterr().out


def test_process_non_drain_zero_timeout_still_runs_one_cycle(monkeypatch, capsys):
    calls = _patch_worker(monkeypatch)

    cli.cmd_process(_args(drain=False, timeout=0))

    assert calls == {"cycles": 1, "heartbeats": 1}
    assert "bridge_worker cycles: 1, patterns processed: 0" in capsys.readouterr().out
