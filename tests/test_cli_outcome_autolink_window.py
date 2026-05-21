from types import SimpleNamespace

import pytest

import spark.cli as cli


def _args(**overrides):
    values = {
        "pending": False,
        "limit": 5,
        "result": "success",
        "text": "Deploy succeeded after a separate check",
        "tool": None,
        "time": None,
        "session_id": None,
        "link_key": None,
        "link_count": 0,
        "link_latest": False,
        "auto_link": True,
        "link_window_mins": 30.0,
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def test_outcome_autolink_zero_window_records_without_links(monkeypatch):
    rows = []

    monkeypatch.setattr(cli, "append_outcome", lambda row: rows.append(dict(row)) or 1)
    monkeypatch.setattr(
        cli,
        "read_exposures_within",
        lambda **kwargs: pytest.fail("zero window should not read exposure history"),
    )
    monkeypatch.setattr(
        cli,
        "read_last_exposure",
        lambda: pytest.fail("zero window should not fall back to last exposure"),
    )
    monkeypatch.setattr(cli, "infer_latest_session_id", lambda: None)

    cli.cmd_outcome(_args(link_window_mins=0))

    assert rows
    assert "linked_insights" not in rows[0]
    assert "linked_texts" not in rows[0]


def test_outcome_autolink_negative_window_fails_before_recording(monkeypatch, capsys):
    monkeypatch.setattr(
        cli,
        "append_outcome",
        lambda row: pytest.fail("invalid window should fail before recording outcome"),
    )

    with pytest.raises(SystemExit) as exc:
        cli.cmd_outcome(_args(link_window_mins=-1))

    assert exc.value.code == 1
    assert "Auto-link window must be zero or greater" in capsys.readouterr().out


def test_outcome_autolink_positive_window_still_links(monkeypatch):
    rows = []

    monkeypatch.setattr(cli, "append_outcome", lambda row: rows.append(dict(row)) or 1)
    monkeypatch.setattr(
        cli,
        "read_exposures_within",
        lambda **kwargs: [
            {
                "insight_key": "wisdom:rollback",
                "text": "Keep rollback evidence attached",
                "session_id": None,
            }
        ],
    )
    monkeypatch.setattr(cli, "read_last_exposure", lambda: None)
    monkeypatch.setattr(cli, "infer_latest_session_id", lambda: None)

    cli.cmd_outcome(_args(link_window_mins=1))

    assert rows[0]["linked_insights"] == ["wisdom:rollback"]
    assert rows[0]["linked_texts"] == ["Keep rollback evidence attached"]
