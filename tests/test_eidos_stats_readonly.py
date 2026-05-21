import os
import subprocess
import sys
from pathlib import Path

import lib.eidos.store as eidos_store
from lib.eidos.store import EidosStore, get_stats_readonly


def test_get_stats_readonly_missing_default_does_not_create_store(monkeypatch, tmp_path):
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setattr(eidos_store.Path, "home", lambda: home)

    stats = get_stats_readonly()

    assert stats["episodes"] == 0
    assert stats["steps"] == 0
    assert stats["distillations"] == 0
    assert stats["policies"] == 0
    assert stats["db_path"] == str(home / ".spark" / "eidos.db")
    assert not (home / ".spark").exists()


def test_get_stats_readonly_reads_existing_store(tmp_path):
    db_path = tmp_path / "eidos.db"
    EidosStore(str(db_path))

    stats = get_stats_readonly(str(db_path))

    assert stats["episodes"] == 0
    assert stats["steps"] == 0
    assert stats["distillations"] == 0
    assert stats["policies"] == 0
    assert stats["db_path"] == str(db_path)


def test_eidos_stats_command_does_not_create_default_store(tmp_path):
    repo_root = Path(__file__).resolve().parents[1]
    home = tmp_path / "home"
    home.mkdir()
    env = os.environ.copy()
    env["HOME"] = str(home)
    env["PYTHONPATH"] = str(repo_root)

    result = subprocess.run(
        [sys.executable, "-m", "spark.cli", "eidos", "--stats"],
        cwd=repo_root,
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )

    assert result.returncode == 0, result.stderr
    assert "Episodes: 0" in result.stdout
    assert str(home / ".spark" / "eidos.db") in result.stdout
    assert not (home / ".spark" / "eidos.db").exists()
