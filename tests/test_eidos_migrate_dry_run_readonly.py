import os
import subprocess
import sys
from pathlib import Path


def test_eidos_migrate_dry_run_does_not_create_default_store(tmp_path):
    repo_root = Path(__file__).resolve().parents[1]
    home = tmp_path / "home"
    home.mkdir()
    env = os.environ.copy()
    env["HOME"] = str(home)
    env["PYTHONPATH"] = str(repo_root)

    result = subprocess.run(
        [sys.executable, "-m", "spark.cli", "eidos", "--migrate", "--dry-run"],
        cwd=repo_root,
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )

    assert result.returncode == 0, result.stderr
    assert "[DRY RUN] No changes will be made." in result.stdout
    assert "Insights migrated: 0" in result.stdout
    assert "Policies created:  0" in result.stdout
    assert not (home / ".spark" / "eidos.db").exists()


def test_eidos_migrate_apply_still_creates_default_store(tmp_path):
    repo_root = Path(__file__).resolve().parents[1]
    home = tmp_path / "home"
    home.mkdir()
    env = os.environ.copy()
    env["HOME"] = str(home)
    env["PYTHONPATH"] = str(repo_root)

    result = subprocess.run(
        [sys.executable, "-m", "spark.cli", "eidos", "--migrate"],
        cwd=repo_root,
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )

    assert result.returncode == 0, result.stderr
    assert "Insights migrated: 0" in result.stdout
    assert (home / ".spark" / "eidos.db").exists()
