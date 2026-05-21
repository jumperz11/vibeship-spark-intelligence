import os
import subprocess
import sys
from pathlib import Path


def test_advisory_setup_does_not_write_defaults_without_tty(tmp_path):
    home = tmp_path / "home"
    home.mkdir()
    env = os.environ.copy()
    env["HOME"] = str(home)
    env["PYTHONPATH"] = str(Path(__file__).resolve().parents[1])

    result = subprocess.run(
        [sys.executable, "-m", "spark.cli", "advisory"],
        cwd=Path(__file__).resolve().parents[1],
        env=env,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=20,
    )

    assert result.returncode == 0
    assert "No changes made" in result.stdout
    assert not (home / ".spark" / "tuneables.json").exists()
    assert not (home / ".spark" / "advice_packets" / "index.json").exists()
