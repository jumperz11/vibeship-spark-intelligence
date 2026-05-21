import os
import sqlite3
import subprocess
import sys
import time
from pathlib import Path

import lib.eidos.validation as validation
from lib.eidos.validation import (
    DeferredValidationTracker,
    get_deferred_overdue_readonly,
    get_deferred_stats_readonly,
)


def test_deferred_stats_missing_store_does_not_create_db(monkeypatch, tmp_path):
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setattr(validation.Path, "home", lambda: home)

    stats = get_deferred_stats_readonly()
    overdue = get_deferred_overdue_readonly()

    assert stats == {
        "total": 0,
        "resolved": 0,
        "pending": 0,
        "overdue": 0,
        "by_reason": {},
    }
    assert overdue == []
    assert not (home / ".spark" / "eidos.db").exists()


def test_deferred_stats_existing_store_still_reads_counts(tmp_path):
    db_path = tmp_path / "eidos.db"
    DeferredValidationTracker(str(db_path))
    before = db_path.stat().st_mtime_ns

    stats = get_deferred_stats_readonly(str(db_path))

    assert stats["total"] == 0
    assert stats["resolved"] == 0
    assert stats["pending"] == 0
    assert stats["overdue"] == 0
    assert db_path.stat().st_mtime_ns == before


def test_deferred_overdue_readonly_reads_existing_rows(tmp_path):
    db_path = tmp_path / "eidos.db"
    DeferredValidationTracker(str(db_path))
    old = time.time() - 100
    with sqlite3.connect(str(db_path)) as conn:
        conn.execute(
            """
            INSERT INTO deferred_validations
            (step_id, reason, deferred_at, max_wait_seconds)
            VALUES (?, ?, ?, ?)
            """,
            ("step-1", "needs_data", old, 1),
        )
        conn.commit()

    overdue = get_deferred_overdue_readonly(str(db_path))

    assert len(overdue) == 1
    assert overdue[0].step_id == "step-1"
    assert overdue[0].reason == "needs_data"


def test_eidos_deferred_command_does_not_create_default_store(tmp_path):
    repo_root = Path(__file__).resolve().parents[1]
    home = tmp_path / "home"
    home.mkdir()
    env = os.environ.copy()
    env["HOME"] = str(home)
    env["PYTHONPATH"] = str(repo_root)

    result = subprocess.run(
        [sys.executable, "-m", "spark.cli", "eidos", "--deferred"],
        cwd=repo_root,
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )

    assert result.returncode == 0, result.stderr
    assert "Total: 0" in result.stdout
    assert "Overdue: 0" in result.stdout
    assert not (home / ".spark" / "eidos.db").exists()
