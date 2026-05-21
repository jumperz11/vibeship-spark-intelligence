import os
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def run_spark(args, *, home: Path, cwd: Path):
    env = os.environ.copy()
    env["HOME"] = str(home)
    env["PYTHONPATH"] = str(ROOT)
    return subprocess.run(
        [sys.executable, "-m", "spark.cli", *args],
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
        timeout=20,
    )


def test_project_status_does_not_write_first_run_context(tmp_path):
    home = tmp_path / "home"
    project = tmp_path / "project"
    home.mkdir()
    project.mkdir()
    (project / "pyproject.toml").write_text("[project]\nname = 'demo'\n", encoding="utf-8")

    result = run_spark(["project", "status"], home=home, cwd=project)

    assert result.returncode == 0
    assert "[SPARK] Project:" in result.stdout
    assert not (home / ".spark" / "project_context.json").exists()
    assert not (home / ".spark" / "projects").exists()


def test_project_questions_does_not_persist_generated_questions(tmp_path):
    home = tmp_path / "home"
    project = tmp_path / "project"
    home.mkdir()
    project.mkdir()
    (project / "package.json").write_text('{"dependencies":{"react":"latest"}}\n', encoding="utf-8")

    result = run_spark(["project", "questions"], home=home, cwd=project)

    assert result.returncode == 0
    assert "[SPARK] Suggested questions:" in result.stdout
    assert not (home / ".spark" / "project_context.json").exists()
    assert not (home / ".spark" / "projects").exists()
