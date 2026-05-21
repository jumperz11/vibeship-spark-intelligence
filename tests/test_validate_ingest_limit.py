import json
from types import SimpleNamespace

import pytest

from lib import ingest_validation
from spark import cli


def test_scan_queue_events_rejects_negative_limit(monkeypatch, tmp_path):
    events_file = tmp_path / "events.jsonl"
    events_file.write_text("{bad json\n", encoding="utf-8")
    monkeypatch.setattr(ingest_validation, "EVENTS_FILE", events_file)

    with pytest.raises(ValueError, match="limit must be zero or greater"):
        ingest_validation.scan_queue_events(limit=-1)


def test_validate_ingest_rejects_negative_limit_before_write(monkeypatch, capsys):
    called = {"scan": False, "write": False}

    def _scan_queue_events(**_kwargs):
        called["scan"] = True
        return {"processed": 0, "valid": 0, "invalid": 0, "reasons": {}}

    def _write_ingest_report(_stats):
        called["write"] = True

    monkeypatch.setattr(cli, "scan_queue_events", _scan_queue_events)
    monkeypatch.setattr(cli, "write_ingest_report", _write_ingest_report)

    with pytest.raises(SystemExit) as exc:
        cli.cmd_validate_ingest(SimpleNamespace(limit=-1, no_write=False))

    assert exc.value.code == 1
    assert called == {"scan": False, "write": False}
    assert "Ingest validation limit must be zero or greater" in capsys.readouterr().out


def test_validate_ingest_accepts_zero_limit(monkeypatch, tmp_path, capsys):
    events_file = tmp_path / "events.jsonl"
    events_file.write_text("{bad json\n", encoding="utf-8")
    report_file = tmp_path / "report.json"
    monkeypatch.setattr(ingest_validation, "EVENTS_FILE", events_file)
    monkeypatch.setattr(cli, "scan_queue_events", ingest_validation.scan_queue_events)

    def _write_ingest_report(stats):
        report_file.write_text(json.dumps(stats), encoding="utf-8")

    monkeypatch.setattr(cli, "write_ingest_report", _write_ingest_report)

    cli.cmd_validate_ingest(SimpleNamespace(limit=0, no_write=False))

    out = capsys.readouterr().out
    assert "Processed: 0" in out
    assert json.loads(report_file.read_text(encoding="utf-8"))["window"] == 0
