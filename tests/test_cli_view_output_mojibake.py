import os
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MOJIBAKE_MARKERS = ("ðŸ", "âœ", "Ã¢", "â†", "âš", "â”")


def run_spark(args, tmp_path):
    home = tmp_path / "-".join(args).replace("--", "")
    home.mkdir()
    env = os.environ.copy()
    env["HOME"] = str(home)
    env["PYTHONPATH"] = str(ROOT)
    return subprocess.run(
        [sys.executable, "-m", "spark.cli", *args],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        timeout=20,
    )


def assert_no_mojibake(text: str) -> None:
    for marker in MOJIBAKE_MARKERS:
        assert marker not in text


def test_readonly_view_commands_do_not_emit_mojibake(tmp_path):
    commands = [
        ["events"],
        ["learnings"],
        ["surprises"],
        ["surprises", "--insights"],
        ["voice"],
        ["voice", "--opinions"],
        ["voice", "--growth"],
        ["timeline"],
        ["bridge", "--status"],
    ]

    for args in commands:
        result = run_spark(args, tmp_path)
        assert result.returncode == 0, result.stderr
        assert_no_mojibake(result.stdout)
