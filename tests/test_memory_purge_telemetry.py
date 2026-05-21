from __future__ import annotations

import json
import sqlite3

from lib import memory_store


def test_purge_telemetry_dry_run_does_not_create_missing_store(tmp_path, monkeypatch):
    db_path = tmp_path / "memory_store.sqlite"
    monkeypatch.setattr(memory_store, "DB_PATH", db_path)

    stats = memory_store.purge_telemetry_memories(dry_run=True)

    assert stats == {"removed": 0, "preview": [], "dry_run": True}
    assert not db_path.exists()


def test_purge_telemetry_dry_run_reads_existing_store_without_deleting(tmp_path, monkeypatch):
    db_path = tmp_path / "memory_store.sqlite"
    monkeypatch.setattr(memory_store, "DB_PATH", db_path)
    monkeypatch.setattr(memory_store, "_FTS_AVAILABLE", None)
    monkeypatch.setattr(memory_store, "_embed_texts", lambda _texts: None)

    memory_store.upsert_entry(
        memory_id="keep",
        content="Use pytest fixtures for CLI tests.",
        scope="global",
        project_key=None,
        category="context",
        created_at=1.0,
        source="test",
        meta={},
    )
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """
            INSERT INTO memories(memory_id, content, scope, project_key, category, created_at, source, meta)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                "telemetry",
                "Sequence 'status -> health' worked well",
                "global",
                None,
                "context",
                2.0,
                "test",
                json.dumps({}),
            ),
        )
        conn.commit()

    before_size = db_path.stat().st_size
    stats = memory_store.purge_telemetry_memories(dry_run=True)
    after_size = db_path.stat().st_size

    assert stats["removed"] == 1
    assert stats["dry_run"] is True
    assert stats["preview"] == ["Sequence 'status -> health' worked well"]
    assert after_size == before_size
    with sqlite3.connect(db_path) as conn:
        count = conn.execute("SELECT COUNT(*) FROM memories").fetchone()[0]
    assert count == 2
