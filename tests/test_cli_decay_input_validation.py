from types import SimpleNamespace

import pytest

from spark import cli


def _args(**overrides):
    data = {
        "apply": True,
        "max_age_days": 180.0,
        "min_effective": 0.2,
        "limit": 20,
    }
    data.update(overrides)
    return SimpleNamespace(**data)


def test_decay_rejects_negative_max_age_before_loading_learner(monkeypatch, capsys):
    called = False

    def _get_cognitive_learner():
        nonlocal called
        called = True

    monkeypatch.setattr(cli, "get_cognitive_learner", _get_cognitive_learner)

    with pytest.raises(SystemExit) as exc:
        cli.cmd_decay(_args(max_age_days=-1))

    assert exc.value.code == 1
    assert not called
    assert "Max age days must be zero or greater" in capsys.readouterr().out


@pytest.mark.parametrize("value", [-0.01, 1.01])
def test_decay_rejects_min_effective_outside_range(monkeypatch, capsys, value):
    called = False

    def _get_cognitive_learner():
        nonlocal called
        called = True

    monkeypatch.setattr(cli, "get_cognitive_learner", _get_cognitive_learner)

    with pytest.raises(SystemExit) as exc:
        cli.cmd_decay(_args(min_effective=value))

    assert exc.value.code == 1
    assert not called
    assert "Min effective reliability must be between 0 and 1" in capsys.readouterr().out


def test_decay_rejects_negative_limit_before_loading_learner(monkeypatch, capsys):
    called = False

    def _get_cognitive_learner():
        nonlocal called
        called = True

    monkeypatch.setattr(cli, "get_cognitive_learner", _get_cognitive_learner)

    with pytest.raises(SystemExit) as exc:
        cli.cmd_decay(_args(apply=False, limit=-1))

    assert exc.value.code == 1
    assert not called
    assert "Decay limit must be zero or greater" in capsys.readouterr().out


def test_decay_apply_accepts_boundary_values(monkeypatch, capsys):
    seen = {}

    class _Learner:
        def prune_stale(self, **kwargs):
            seen.update(kwargs)
            return 0

    monkeypatch.setattr(cli, "get_cognitive_learner", lambda: _Learner())

    cli.cmd_decay(_args(apply=True, max_age_days=0, min_effective=0.0, limit=0))

    assert seen == {"max_age_days": 0.0, "min_effective": 0.0}
    assert "Pruned 0 stale insights" in capsys.readouterr().out


def test_decay_dry_run_preserves_zero_limit(monkeypatch, capsys):
    seen = {}

    class _Learner:
        def get_prune_candidates(self, **kwargs):
            seen.update(kwargs)
            return []

    monkeypatch.setattr(cli, "get_cognitive_learner", lambda: _Learner())

    cli.cmd_decay(_args(apply=False, max_age_days=0, min_effective=1.0, limit=0))

    assert seen == {"max_age_days": 0.0, "min_effective": 1.0, "limit": 0}
    assert "showing up to 0" in capsys.readouterr().out
