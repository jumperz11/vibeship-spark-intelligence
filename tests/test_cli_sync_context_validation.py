from types import SimpleNamespace

import pytest

import spark.cli as cli


def _args(**overrides):
    values = {
        "project": None,
        "min_reliability": 0.7,
        "min_validations": 3,
        "limit": 12,
        "no_promoted": False,
        "diagnose": False,
    }
    values.update(overrides)
    return SimpleNamespace(**values)


class _Stats:
    selected = 1
    promoted_selected = 0
    targets = {"exports": "written"}


def test_sync_context_rejects_negative_min_reliability(monkeypatch, capsys):
    monkeypatch.setattr(cli, "sync_context", lambda **_kwargs: pytest.fail("should not write context"))

    with pytest.raises(SystemExit) as exc:
        cli.cmd_sync_context(_args(min_reliability=-0.1))

    assert exc.value.code == 1
    assert "Min reliability must be between 0 and 1" in capsys.readouterr().out


def test_sync_context_rejects_reliability_above_one(monkeypatch, capsys):
    monkeypatch.setattr(cli, "sync_context", lambda **_kwargs: pytest.fail("should not write context"))

    with pytest.raises(SystemExit) as exc:
        cli.cmd_sync_context(_args(min_reliability=1.1))

    assert exc.value.code == 1
    assert "Min reliability must be between 0 and 1" in capsys.readouterr().out


def test_sync_context_rejects_negative_min_validations(monkeypatch, capsys):
    monkeypatch.setattr(cli, "sync_context", lambda **_kwargs: pytest.fail("should not write context"))

    with pytest.raises(SystemExit) as exc:
        cli.cmd_sync_context(_args(min_validations=-1))

    assert exc.value.code == 1
    assert "Min validations must be zero or greater" in capsys.readouterr().out


def test_sync_context_accepts_valid_boundary_values(monkeypatch, capsys):
    calls = []

    def _sync_context(**kwargs):
        calls.append(kwargs)
        return _Stats()

    monkeypatch.setattr(cli, "sync_context", _sync_context)

    cli.cmd_sync_context(_args(min_reliability=0.0, min_validations=0))

    assert calls[0]["min_reliability"] == 0.0
    assert calls[0]["min_validations"] == 0
    assert '"selected": 1' in capsys.readouterr().out
