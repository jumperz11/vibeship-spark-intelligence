import json
from types import SimpleNamespace

import pytest

from spark import cli


@pytest.fixture
def isolated_home(monkeypatch, tmp_path):
    monkeypatch.setattr("pathlib.Path.home", lambda: tmp_path)
    return tmp_path


@pytest.mark.parametrize(
    "key",
    [
        "",
        ".",
        ".advisor",
        "advisor.",
        "advisor..max_items",
        " advisor.max_items",
        "advisor.max_items ",
    ],
)
def test_config_set_rejects_malformed_dot_paths(isolated_home, key, capsys):
    args = SimpleNamespace(config_cmd="set", key=key, value="5")

    with pytest.raises(SystemExit) as excinfo:
        cli.cmd_config(args)

    assert excinfo.value.code == 1
    assert "non-empty dot path without blank segments" in capsys.readouterr().out
    assert not (isolated_home / ".spark" / "tuneables.json").exists()


@pytest.mark.parametrize("command", ["get", "unset"])
def test_config_read_commands_reject_malformed_dot_paths(isolated_home, command, capsys):
    args = SimpleNamespace(config_cmd=command, key="advisor..max_items")

    with pytest.raises(SystemExit) as excinfo:
        cli.cmd_config(args)

    assert excinfo.value.code == 1
    assert "non-empty dot path without blank segments" in capsys.readouterr().out


def test_config_set_accepts_valid_dot_path(isolated_home):
    args = SimpleNamespace(config_cmd="set", key="advisor.max_items", value="5")

    cli.cmd_config(args)

    runtime = isolated_home / ".spark" / "tuneables.json"
    assert json.loads(runtime.read_text(encoding="utf-8")) == {
        "advisor": {"max_items": 5}
    }
