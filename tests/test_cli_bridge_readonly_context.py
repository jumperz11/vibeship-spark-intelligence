import os
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_bridge_context_preview_does_not_write_project_state(tmp_path):
    home = tmp_path / "home"
    project = tmp_path / "project"
    home.mkdir()
    project.mkdir()
    (project / "pyproject.toml").write_text("[project]\nname = 'demo'\n", encoding="utf-8")

    env = os.environ.copy()
    env["HOME"] = str(home)
    env["PYTHONPATH"] = str(ROOT)

    result = subprocess.run(
        [sys.executable, "-m", "spark.cli", "bridge"],
        cwd=project,
        env=env,
        capture_output=True,
        text=True,
        timeout=20,
    )

    assert result.returncode == 0
    assert "SPARK ACTIVE CONTEXT" in result.stdout
    assert "Project Questions" in result.stdout
    assert not (home / ".spark" / "project_context.json").exists()
    assert not (home / ".spark" / "projects").exists()
