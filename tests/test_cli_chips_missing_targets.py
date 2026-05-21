from argparse import Namespace
from types import SimpleNamespace

import pytest

import spark.cli as spark_cli
from lib import chips


def _args(action, chip_id="missing", **overrides):
    values = {
        "action": action,
        "chip_id": chip_id,
        "path": None,
        "limit": 10,
        "test_text": None,
        "phase": None,
    }
    values.update(overrides)
    return Namespace(**values)


class _Registry:
    def get_installed(self):
        return []

    def get_active_chips(self):
        return []

    def install(self, _path):
        return None

    def uninstall(self, _chip_id):
        return False

    def activate(self, _chip_id):
        return False

    def deactivate(self, _chip_id):
        return False

    def get_chip(self, _chip_id):
        return None

    def get_stats(self):
        return {"total_installed": 0, "total_active": 0}

    def get_active_questions(self, phase=None):
        return []


class _Runtime:
    def get_insights(self, chip_id, limit=10):
        return []

    def process_event_for_chips(self, event, chips):
        return []


@pytest.fixture
def chip_services(monkeypatch):
    registry = _Registry()
    runtime = _Runtime()
    monkeypatch.setattr(chips, "get_registry", lambda: registry)
    monkeypatch.setattr(chips, "get_runtime", lambda: runtime)
    return registry, runtime


@pytest.mark.parametrize("action", ["uninstall", "activate", "deactivate", "status", "insights", "test", "questions"])
def test_chips_missing_target_exits_nonzero(chip_services, action, capsys):
    with pytest.raises(SystemExit) as exc:
        spark_cli.cmd_chips(_args(action))

    assert exc.value.code == 1
    assert "Chip not found: missing" in capsys.readouterr().out


@pytest.mark.parametrize(
    ("action", "message"),
    [
        ("uninstall", "Specify chip ID to uninstall"),
        ("activate", "Specify chip ID to activate"),
        ("deactivate", "Specify chip ID to deactivate"),
        ("insights", "Specify chip ID to view insights"),
        ("test", "Specify chip ID to test"),
    ],
)
def test_chips_missing_required_target_exits_nonzero(chip_services, action, message, capsys):
    with pytest.raises(SystemExit) as exc:
        spark_cli.cmd_chips(_args(action, chip_id=None))

    assert exc.value.code == 1
    assert message in capsys.readouterr().out


def test_chips_install_missing_file_exits_nonzero(chip_services, tmp_path, capsys):
    missing = tmp_path / "missing.yaml"

    with pytest.raises(SystemExit) as exc:
        spark_cli.cmd_chips(_args("install", path=str(missing)))

    assert exc.value.code == 1
    assert "File not found" in capsys.readouterr().out


def test_chips_insights_for_existing_chip_still_succeeds(monkeypatch, capsys):
    chip = SimpleNamespace(id="demo", version="1.0", name="Demo", questions=[])

    class Registry(_Registry):
        def get_chip(self, chip_id):
            return chip if chip_id == "demo" else None

    monkeypatch.setattr(chips, "get_registry", lambda: Registry())
    monkeypatch.setattr(chips, "get_runtime", lambda: _Runtime())

    spark_cli.cmd_chips(_args("insights", chip_id="demo"))

    assert "No insights for chip: demo" in capsys.readouterr().out
