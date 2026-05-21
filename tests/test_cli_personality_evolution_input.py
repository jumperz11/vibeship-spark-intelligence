from types import SimpleNamespace

import pytest

from spark import cli


class _DummyEvolver:
    def __init__(self):
        self.called = False

    def ingest_signals(self, signals, *, persist=True):
        self.called = True
        return {"applied": True, "signals": signals, "persist": persist}


def _args(**overrides):
    data = {
        "evolution_cmd": "apply",
        "state_path": None,
        "signals": None,
        "signals_file": None,
        "yes": False,
    }
    data.update(overrides)
    return SimpleNamespace(**data)


def _patch_evolver(monkeypatch):
    evolver = _DummyEvolver()
    monkeypatch.setattr(cli, "load_personality_evolver", lambda state_path=None: evolver)
    return evolver


def test_personality_evolution_apply_rejects_invalid_json(monkeypatch, capsys):
    evolver = _patch_evolver(monkeypatch)

    with pytest.raises(SystemExit) as exc:
        cli.cmd_personality_evolution(_args(signals="{bad json"))

    assert exc.value.code == 1
    assert not evolver.called
    assert "Signals payload must be valid JSON" in capsys.readouterr().out


def test_personality_evolution_apply_rejects_non_object_json(monkeypatch, capsys):
    evolver = _patch_evolver(monkeypatch)

    with pytest.raises(SystemExit) as exc:
        cli.cmd_personality_evolution(_args(signals="[1]"))

    assert exc.value.code == 1
    assert not evolver.called
    assert "Signals payload must be a JSON object" in capsys.readouterr().out


def test_personality_evolution_apply_rejects_missing_signals_file(monkeypatch, tmp_path, capsys):
    evolver = _patch_evolver(monkeypatch)

    with pytest.raises(SystemExit) as exc:
        cli.cmd_personality_evolution(_args(signals_file=str(tmp_path / "missing.json")))

    assert exc.value.code == 1
    assert not evolver.called
    assert "Signals file not found" in capsys.readouterr().out


def test_personality_evolution_apply_rejects_invalid_file_json(monkeypatch, tmp_path, capsys):
    evolver = _patch_evolver(monkeypatch)
    path = tmp_path / "signals.json"
    path.write_text("{bad json", encoding="utf-8")

    with pytest.raises(SystemExit) as exc:
        cli.cmd_personality_evolution(_args(signals_file=str(path)))

    assert exc.value.code == 1
    assert not evolver.called
    assert "Signals payload must be valid JSON" in capsys.readouterr().out


def test_personality_evolution_apply_accepts_object_json(monkeypatch, capsys):
    evolver = _patch_evolver(monkeypatch)

    cli.cmd_personality_evolution(_args(signals='{"user_guided": true}'))

    assert evolver.called
    assert '"applied": true' in capsys.readouterr().out
