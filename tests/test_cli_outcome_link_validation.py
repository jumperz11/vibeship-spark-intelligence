from argparse import Namespace
import json

import pytest

import spark.cli as spark_cli
from lib import outcome_log


def _args(outcome_id="out-1", confidence=1.0):
    return Namespace(
        outcome_id=outcome_id,
        insight_key="insight:key",
        chip_id=None,
        confidence=confidence,
        notes=None,
    )


@pytest.fixture
def outcome_files(tmp_path, monkeypatch):
    outcomes_file = tmp_path / "outcomes.jsonl"
    links_file = tmp_path / "outcome_links.jsonl"
    monkeypatch.setattr(outcome_log, "OUTCOMES_FILE", outcomes_file)
    monkeypatch.setattr(outcome_log, "OUTCOME_LINKS_FILE", links_file)
    return outcomes_file, links_file


def test_outcome_link_rejects_missing_outcome_without_writing(outcome_files, capsys):
    _outcomes_file, links_file = outcome_files

    with pytest.raises(SystemExit) as exc:
        spark_cli.cmd_outcome_link(_args(outcome_id="missing"))

    assert exc.value.code == 1
    assert "Outcome not found" in capsys.readouterr().out
    assert not links_file.exists()


def test_outcome_link_rejects_invalid_confidence_without_writing(outcome_files, capsys):
    _outcomes_file, links_file = outcome_files

    with pytest.raises(SystemExit) as exc:
        spark_cli.cmd_outcome_link(_args(confidence=2.0))

    assert exc.value.code == 1
    assert "confidence must be between 0 and 1" in capsys.readouterr().out
    assert not links_file.exists()


def test_outcome_link_accepts_existing_outcome(outcome_files, capsys):
    outcomes_file, links_file = outcome_files
    outcomes_file.write_text(
        json.dumps({"outcome_id": "out-1", "polarity": "neutral", "created_at": 1.0}) + "\n",
        encoding="utf-8",
    )

    spark_cli.cmd_outcome_link(_args(confidence=0.5))

    output = capsys.readouterr().out
    assert "Link created" in output
    rows = [json.loads(line) for line in links_file.read_text(encoding="utf-8").splitlines()]
    assert len(rows) == 1
    assert rows[0]["outcome_id"] == "out-1"
    assert rows[0]["insight_key"] == "insight:key"
    assert rows[0]["confidence"] == 0.5


def test_outcome_link_preserves_zero_confidence(outcome_files):
    outcomes_file, links_file = outcome_files
    outcomes_file.write_text(
        json.dumps({"outcome_id": "out-1", "polarity": "neutral", "created_at": 1.0}) + "\n",
        encoding="utf-8",
    )

    spark_cli.cmd_outcome_link(_args(confidence=0.0))

    rows = [json.loads(line) for line in links_file.read_text(encoding="utf-8").splitlines()]
    assert rows[0]["confidence"] == 0.0
