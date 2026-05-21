import os
import subprocess
import sys
from pathlib import Path

import lib.eidos.migration as migration
from lib.eidos.migration import validate_migration
from lib.eidos.store import EidosStore


def test_validate_migration_missing_store_does_not_create_db(monkeypatch, tmp_path):
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setattr(migration.Path, "home", lambda: home)

    result = validate_migration()

    assert result == {
        "eidos_tables_exist": False,
        "distillations_count": 0,
        "policies_count": 0,
        "episodes_count": 0,
        "steps_count": 0,
        "backup_exists": False,
        "patterns_archived": False,
        "valid": False,
    }
    assert not (home / ".spark" / "eidos.db").exists()


def test_validate_migration_reads_existing_store_without_writes(monkeypatch, tmp_path):
    home = tmp_path / "home"
    db_path = home / ".spark" / "eidos.db"
    db_path.parent.mkdir(parents=True)
    EidosStore(str(db_path))
    before = db_path.stat().st_mtime_ns
    monkeypatch.setattr(migration.Path, "home", lambda: home)

    result = validate_migration()

    assert result["eidos_tables_exist"] is True
    assert result["distillations_count"] == 0
    assert result["policies_count"] == 0
    assert result["episodes_count"] == 0
    assert result["steps_count"] == 0
    assert db_path.stat().st_mtime_ns == before


def test_validate_migration_command_does_not_create_store(tmp_path):
    repo_root = Path(__file__).resolve().parents[1]
    home = tmp_path / "home"
    home.mkdir()
    env = os.environ.copy()
    env["HOME"] = str(home)
    env["PYTHONPATH"] = str(repo_root)

    result = subprocess.run(
        [sys.executable, "-m", "spark.cli", "eidos", "--validate-migration"],
        cwd=repo_root,
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )

    assert result.returncode == 0, result.stderr
    assert "Tables exist: False" in result.stdout
    assert "Migration valid: False" in result.stdout
    assert not (home / ".spark" / "eidos.db").exists()
