from types import SimpleNamespace

import pytest

import spark.cli as cli


def _args(**overrides):
    values = {
        "category": "wisdom",
        "insight": "Ship focused patches with direct verification",
        "context": None,
        "reliability": 0.7,
        "sync": False,
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def test_learn_rejects_unknown_category_with_failure(monkeypatch, capsys):
    monkeypatch.setattr(
        cli,
        "get_cognitive_learner",
        lambda: pytest.fail("invalid category should not initialize learner"),
    )

    with pytest.raises(SystemExit) as exc:
        cli.cmd_learn(_args(category="not-a-category"))

    assert exc.value.code == 1
    out = capsys.readouterr().out
    assert "Unknown category: not-a-category" in out
    assert "Valid:" in out


def test_learn_rejects_reliability_outside_range_before_write(monkeypatch, capsys):
    monkeypatch.setattr(
        cli,
        "get_cognitive_learner",
        lambda: pytest.fail("invalid reliability should not initialize learner"),
    )

    with pytest.raises(SystemExit) as exc:
        cli.cmd_learn(_args(reliability=1.2))

    assert exc.value.code == 1
    out = capsys.readouterr().out
    assert "Invalid reliability: 1.2" in out
    assert "between 0 and 1" in out


def test_learn_rejects_empty_insight_before_write(monkeypatch, capsys):
    monkeypatch.setattr(
        cli,
        "get_cognitive_learner",
        lambda: pytest.fail("empty insight should not initialize learner"),
    )

    with pytest.raises(SystemExit) as exc:
        cli.cmd_learn(_args(insight="   "))

    assert exc.value.code == 1
    assert "Insight text cannot be empty." in capsys.readouterr().out


def test_learn_handles_filtered_insight_without_traceback(monkeypatch, capsys):
    class FakeLearner:
        def add_insight(self, **kwargs):
            return None

    monkeypatch.setattr(cli, "get_cognitive_learner", lambda: FakeLearner())

    with pytest.raises(SystemExit) as exc:
        cli.cmd_learn(_args())

    assert exc.value.code == 1
    assert "filtered" in capsys.readouterr().out


def test_learn_stores_valid_input(monkeypatch, capsys):
    calls = []

    class FakeLearner:
        def add_insight(self, **kwargs):
            calls.append(kwargs)
            return SimpleNamespace(insight=kwargs["insight"], reliability=kwargs["confidence"])

    monkeypatch.setattr(cli, "get_cognitive_learner", lambda: FakeLearner())

    cli.cmd_learn(_args(reliability=0.9, context="manual test"))

    assert calls
    assert calls[0]["confidence"] == 0.9
    assert calls[0]["context"] == "manual test"
    assert "Reliability: 90%" in capsys.readouterr().out
