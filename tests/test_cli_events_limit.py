from types import SimpleNamespace

import pytest

from lib.queue import EventType, SparkEvent
from spark import cli


def _event(text: str) -> SparkEvent:
    return SparkEvent(
        event_type=EventType.USER_PROMPT,
        session_id="s1",
        timestamp=1.0,
        data={"payload": {"role": "user", "text": text}},
    )


def test_events_rejects_negative_limit(capsys):
    with pytest.raises(SystemExit) as excinfo:
        cli.cmd_events(SimpleNamespace(limit=-1))

    assert excinfo.value.code == 1
    assert "Events limit must be zero or greater" in capsys.readouterr().out


def test_events_zero_limit_reads_no_events(monkeypatch, capsys):
    def fail_read(_limit):
        raise AssertionError("read_recent_events should not be called for limit 0")

    monkeypatch.setattr(cli, "read_recent_events", fail_read)
    monkeypatch.setattr(cli, "count_events", lambda: 2)

    cli.cmd_events(SimpleNamespace(limit=0))

    out = capsys.readouterr().out
    assert "showing 0 of 2" in out
    assert "[user_prompt]" not in out


def test_events_positive_limit_still_reads_events(monkeypatch, capsys):
    monkeypatch.setattr(cli, "read_recent_events", lambda limit: [_event("hello")])
    monkeypatch.setattr(cli, "count_events", lambda: 1)

    cli.cmd_events(SimpleNamespace(limit=1))

    out = capsys.readouterr().out
    assert "showing 1 of 1" in out
    assert "[user_prompt]" in out
