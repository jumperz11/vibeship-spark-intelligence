from __future__ import annotations

import json

from lib import clawdbot_memory_setup as memory_setup


def test_get_current_memory_search_returns_empty_when_config_missing(monkeypatch, tmp_path):
    config_path = tmp_path / ".clawdbot" / "clawdbot.json"
    monkeypatch.setattr(memory_setup, "CONFIG_PATH", config_path)

    assert memory_setup.get_current_memory_search() == {}


def test_apply_memory_mode_creates_missing_config_parent(monkeypatch, tmp_path):
    config_path = tmp_path / ".clawdbot" / "clawdbot.json"
    monkeypatch.setattr(memory_setup, "CONFIG_PATH", config_path)
    monkeypatch.setattr(memory_setup, "CLAWDBOT_BIN", tmp_path / "missing-clawdbot")

    applied = memory_setup.apply_memory_mode("off", restart=False)

    assert applied == {"enabled": False, "provider": "none"}
    saved = json.loads(config_path.read_text(encoding="utf-8"))
    assert saved["agents"]["defaults"]["memorySearch"] == applied
