from types import SimpleNamespace

import pytest

from spark import cli


@pytest.fixture
def malformed_runtime_config(monkeypatch, tmp_path):
    monkeypatch.setattr("pathlib.Path.home", lambda: tmp_path)
    runtime = tmp_path / ".spark" / "tuneables.json"
    runtime.parent.mkdir()
    runtime.write_text("{bad json", encoding="utf-8")
    return runtime


def test_config_show_reports_invalid_runtime_json(malformed_runtime_config, capsys):
    args = SimpleNamespace(config_cmd="show", json=False)

    with pytest.raises(SystemExit) as excinfo:
        cli.cmd_config(args)

    assert excinfo.value.code == 1
    out = capsys.readouterr().out
    assert "Invalid JSON in config file" in out
    assert "Expecting property name enclosed in double quotes" in out


def test_config_set_does_not_overwrite_malformed_runtime_json(malformed_runtime_config):
    args = SimpleNamespace(config_cmd="set", key="advisor.max_items", value="5")

    with pytest.raises(SystemExit) as excinfo:
        cli.cmd_config(args)

    assert excinfo.value.code == 1
    assert malformed_runtime_config.read_text(encoding="utf-8") == "{bad json"
