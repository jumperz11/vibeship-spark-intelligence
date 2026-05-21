import os
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def run_opportunities(args, home: Path):
    env = os.environ.copy()
    env["HOME"] = str(home)
    env["PYTHONPATH"] = str(ROOT)
    return subprocess.run(
        [sys.executable, "-m", "spark.cli", "opportunities", *args],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        timeout=20,
    )


def test_opportunities_accept_missing_exits_nonzero(tmp_path):
    home = tmp_path / "home"
    home.mkdir()

    result = run_opportunities(["accept", "missing"], home)

    assert result.returncode == 1
    assert "Opportunity not found" in result.stdout


def test_opportunities_dismiss_missing_exits_nonzero(tmp_path):
    home = tmp_path / "home"
    home.mkdir()

    result = run_opportunities(["dismiss", "missing"], home)

    assert result.returncode == 1
    assert "Opportunity not found" in result.stdout


def test_opportunities_default_list_still_succeeds(tmp_path):
    home = tmp_path / "home"
    home.mkdir()

    result = run_opportunities(["list"], home)

    assert result.returncode == 0
    assert "[SPARK] Opportunities" in result.stdout
