import os
import subprocess
import sys
from pathlib import Path


def _run_eidos(repo_root: Path, home: Path, *args: str):
    env = os.environ.copy()
    env["HOME"] = str(home)
    env["PYTHONPATH"] = str(repo_root)
    return subprocess.run(
        [sys.executable, "-m", "spark.cli", "eidos", *args],
        cwd=repo_root,
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )


def test_eidos_list_views_do_not_create_store(tmp_path):
    repo_root = Path(__file__).resolve().parents[1]

    cases = [
        (("--episodes",), "Recent Episodes (0)"),
        (("--distillations",), "Distillations (0)"),
        (("--distillations", "--type", "heuristic"), "Distillations (0)"),
        (("--policies",), "Policies (0)"),
        (("--steps",), "Steps (0)"),
        (("--episode", "missing-episode"), "Steps (0)"),
    ]

    for index, (args, expected) in enumerate(cases):
        home = tmp_path / f"home-{index}"
        home.mkdir()

        result = _run_eidos(repo_root, home, *args)

        assert result.returncode == 0, result.stderr
        assert expected in result.stdout
        assert not (home / ".spark" / "eidos.db").exists()
