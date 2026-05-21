import os
import subprocess
import sys
from pathlib import Path

import lib.eidos.evidence_store as evidence_store
from lib.eidos.evidence_store import EvidenceStore, get_evidence_stats_readonly


def test_evidence_stats_missing_store_does_not_create_db(monkeypatch, tmp_path):
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setattr(evidence_store.Path, "home", lambda: home)

    stats = get_evidence_stats_readonly()

    assert stats == {
        "total_items": 0,
        "total_bytes": 0,
        "by_type": {},
        "expiring_in_24h": 0,
        "permanent": 0,
        "db_path": str(home / ".spark" / "evidence.db"),
    }
    assert not (home / ".spark" / "evidence.db").exists()


def test_evidence_stats_existing_store_still_reads_counts(tmp_path):
    db_path = tmp_path / "evidence.db"
    EvidenceStore(str(db_path))

    stats = get_evidence_stats_readonly(str(db_path))

    assert stats["total_items"] == 0
    assert stats["total_bytes"] == 0
    assert stats["by_type"] == {}
    assert stats["db_path"] == str(db_path)


def test_eidos_evidence_command_does_not_create_default_stores(tmp_path):
    repo_root = Path(__file__).resolve().parents[1]
    home = tmp_path / "home"
    home.mkdir()
    env = os.environ.copy()
    env["HOME"] = str(home)
    env["PYTHONPATH"] = str(repo_root)

    result = subprocess.run(
        [sys.executable, "-m", "spark.cli", "eidos", "--evidence"],
        cwd=repo_root,
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )

    assert result.returncode == 0, result.stderr
    assert "Total Items: 0" in result.stdout
    assert "Permanent: 0" in result.stdout
    assert not (home / ".spark" / "evidence.db").exists()
    assert not (home / ".spark" / "eidos.db").exists()
