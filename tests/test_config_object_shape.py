import json
from types import SimpleNamespace

import pytest

from lib import config_authority
from spark import cli


def test_config_authority_ignores_non_object_runtime_tuneables(tmp_path):
    baseline = tmp_path / "baseline.json"
    runtime = tmp_path / "runtime.json"
    baseline.write_text(json.dumps({"queue": {"batch_size": 17}}), encoding="utf-8")
    runtime.write_text("[]", encoding="utf-8")

    resolved = config_authority.resolve_section(
        "queue",
        baseline_path=baseline,
        runtime_path=runtime,
        include_schema_defaults=False,
    )

    assert resolved.data == {"batch_size": 17}
    assert resolved.sources == {"batch_size": "baseline"}


@pytest.mark.parametrize("payload", ["[]", "42", '"advisor"', "true"])
def test_config_show_rejects_non_object_runtime_tuneables(monkeypatch, tmp_path, payload, capsys):
    monkeypatch.setattr("pathlib.Path.home", lambda: tmp_path)
    runtime = tmp_path / ".spark" / "tuneables.json"
    runtime.parent.mkdir()
    runtime.write_text(payload, encoding="utf-8")
    args = SimpleNamespace(config_cmd="show", json=False)

    with pytest.raises(SystemExit) as excinfo:
        cli.cmd_config(args)

    assert excinfo.value.code == 1
    assert "Config file must contain a JSON object" in capsys.readouterr().out
