from __future__ import annotations

from types import SimpleNamespace

import spark.cli as cli


class _FakeAhaTracker:
    def get_recent_surprises(self, limit: int = 10):
        return [
            {
                "id": "s1",
                "timestamp": 1.0,
                "surprise_type": "unexpected_success",
                "predicted_outcome": "fail",
                "actual_outcome": "pass",
                "confidence_gap": 0.8,
                "context": {"tool": "smoke"},
                "lesson_extracted": "check row shape",
                "importance": 0.9,
            }
        ][:limit]


def test_surprises_formats_persisted_dict_rows(monkeypatch, capsys):
    monkeypatch.setattr(cli, "get_aha_tracker", lambda: _FakeAhaTracker())
    args = SimpleNamespace(insights=False, surface=False, limit=1)

    cli.cmd_surprises(args)

    out = capsys.readouterr().out
    assert "Expected: fail" in out
    assert "Got: pass" in out
    assert "Lesson: check row shape" in out
