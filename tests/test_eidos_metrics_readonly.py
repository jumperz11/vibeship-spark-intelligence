import os
import subprocess
import sys
from pathlib import Path

from lib.eidos.metrics import MetricsCalculator
from lib.eidos.store import EidosStore


def test_metrics_missing_store_returns_zero_report_without_creating_db(tmp_path):
    db_path = tmp_path / "missing" / "eidos.db"

    metrics = MetricsCalculator(str(db_path)).all_metrics()

    assert metrics["north_star"]["compounding_rate_pct"] == 0.0
    assert metrics["north_star"]["status"] == "below_target"
    assert metrics["effectiveness"]["with_memory"]["episodes"] == 0
    assert metrics["effectiveness"]["without_memory"]["episodes"] == 0
    assert metrics["loop_suppression"]["avg_retries"] == 0.0
    assert metrics["weekly"]["episodes"] == 0
    assert not db_path.exists()


def test_metrics_existing_store_still_reports_zero_state(tmp_path):
    db_path = tmp_path / "eidos.db"
    EidosStore(str(db_path))

    metrics = MetricsCalculator(str(db_path)).all_metrics()

    assert metrics["compounding"]["total_episodes"] == 0
    assert metrics["reuse"]["total_steps"] == 0
    assert metrics["weekly"]["new_heuristics"] == 0


def test_eidos_metrics_command_does_not_create_default_store(tmp_path):
    repo_root = Path(__file__).resolve().parents[1]
    home = tmp_path / "home"
    home.mkdir()
    env = os.environ.copy()
    env["HOME"] = str(home)
    env["PYTHONPATH"] = str(repo_root)

    result = subprocess.run(
        [sys.executable, "-m", "spark.cli", "eidos", "--metrics"],
        cwd=repo_root,
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )

    assert result.returncode == 0, result.stderr
    assert "COMPOUNDING RATE: 0.0%" in result.stdout
    assert "This Week:" in result.stdout
    assert not (home / ".spark" / "eidos.db").exists()
