import json
import os
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def run_capture(args, home: Path):
    env = os.environ.copy()
    env["HOME"] = str(home)
    env["PYTHONPATH"] = str(ROOT)
    return subprocess.run(
        [sys.executable, "-m", "spark.cli", "capture", *args],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        timeout=20,
    )


def write_pending(home: Path, suggestion_id: str = "sug-1") -> Path:
    pending = home / ".spark" / "pending_memory.json"
    pending.parent.mkdir(parents=True)
    pending.write_text(
        json.dumps(
            {
                "items": [
                    {
                        "suggestion_id": suggestion_id,
                        "status": "pending",
                        "text": "Remember this: keep tests focused.",
                        "category": "meta_learning",
                        "score": 0.91,
                        "created_at": 1,
                    }
                ]
            }
        ),
        encoding="utf-8",
    )
    return pending


def test_capture_list_prints_pending_suggestions(tmp_path):
    home = tmp_path / "home"
    home.mkdir()
    write_pending(home)

    result = run_capture(["--list"], home)

    assert result.returncode == 0
    assert "Pending suggestions: 1" in result.stdout
    assert "sug-1" in result.stdout


def test_capture_reject_marks_pending_suggestion_rejected(tmp_path):
    home = tmp_path / "home"
    home.mkdir()
    pending = write_pending(home)

    result = run_capture(["--reject", "sug-1"], home)

    assert result.returncode == 0
    assert "[OK] Rejected" in result.stdout
    data = json.loads(pending.read_text(encoding="utf-8"))
    assert data["items"][0]["status"] == "rejected"


def test_capture_reject_missing_exits_nonzero(tmp_path):
    home = tmp_path / "home"
    home.mkdir()

    result = run_capture(["--reject", "missing"], home)

    assert result.returncode == 1
    assert "[MISS] Not found / not pending" in result.stdout
