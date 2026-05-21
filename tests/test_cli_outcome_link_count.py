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
        "auto_link": False,
        "link_window_mins": 30.0,
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def test_outcome_rejects_negative_link_count_before_recording(monkeypatch, capsys):
    monkeypatch.setattr(
        cli,
        "append_outcome",
        lambda row: pytest.fail("invalid link count should fail before recording outcome"),
    )

    with pytest.raises(SystemExit) as exc:
        cli.cmd_outcome(_args(link_count=-1))

    assert exc.value.code == 1
    assert "Link count must be zero or greater" in capsys.readouterr().out


def test_outcome_zero_link_count_still_records_without_links(monkeypatch):
    rows = []

    monkeypatch.setattr(cli, "append_outcome", lambda row: rows.append(dict(row)) or 1)

    cli.cmd_outcome(_args(link_count=0))

    assert rows
    assert "linked_insights" not in rows[0]
    assert "linked_texts" not in rows[0]


def test_outcome_positive_link_count_still_reads_recent_exposures(monkeypatch):
    rows = []

    monkeypatch.setattr(cli, "append_outcome", lambda row: rows.append(dict(row)) or 1)
    monkeypatch.setattr(
        cli,
        "read_recent_exposures",
        lambda limit: [
            {
                "insight_key": "wisdom:rollback",
                "text": "Keep rollback evidence attached",
                "session_id": None,
            }
        ],
    )

    cli.cmd_outcome(_args(link_count=1))

    assert rows[0]["linked_insights"] == ["wisdom:rollback"]
    assert rows[0]["linked_texts"] == ["Keep rollback evidence attached"]
