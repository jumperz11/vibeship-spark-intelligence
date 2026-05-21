from __future__ import annotations

import pytest

from lib import context_sync


def test_sync_context_rejects_negative_limit_before_writes(monkeypatch, tmp_path):
    writes = []

    def _record_write(*_args, **_kwargs):
        writes.append("write")
        return True

    monkeypatch.setattr(context_sync, "write_openclaw", _record_write)
    monkeypatch.setattr(context_sync, "write_exports", _record_write)

    with pytest.raises(ValueError, match="limit must be zero or greater"):
        context_sync.sync_context(project_dir=tmp_path, limit=-1)

    assert writes == []


def test_sync_context_allows_zero_limit(monkeypatch, tmp_path):
    monkeypatch.setattr(context_sync, "_load_chip_highlights", lambda: [])
    monkeypatch.setattr(context_sync, "_load_mind_highlights", lambda *_args, **_kwargs: [])
    monkeypatch.setattr(
        context_sync,
        "_load_sync_adapter_policy",
        lambda: {"enabled": [], "disabled": list(context_sync.ALL_SYNC_ADAPTERS), "mode": "none"},
    )

    stats = context_sync.sync_context(project_dir=tmp_path, limit=0)

    assert stats.selected == 0
    assert stats.targets["openclaw"] == "disabled"
    assert stats.targets["exports"] == "disabled"
