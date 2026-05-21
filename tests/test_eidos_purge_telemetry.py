from __future__ import annotations

import sqlite3

from lib.eidos import store as eidos_store
from lib.eidos.models import Distillation, DistillationType
from lib.eidos.store import EidosStore


def test_eidos_purge_dry_run_does_not_create_missing_default_store(tmp_path, monkeypatch):
    home = tmp_path / "home"
    home.mkdir()
    db_path = home / ".spark" / "eidos.db"
    monkeypatch.setattr(eidos_store.Path, "home", lambda: home)
    monkeypatch.setattr(eidos_store, "_store", None)

    stats = eidos_store.purge_telemetry_distillations(dry_run=True)

    assert stats == {"scanned": 0, "removed": 0, "preview": [], "dry_run": True}
    assert not db_path.exists()


def test_eidos_purge_dry_run_scans_existing_store_without_deleting(tmp_path, monkeypatch):
    db_path = tmp_path / "eidos.db"
    store = EidosStore(str(db_path))
    telemetry = Distillation(
        distillation_id="telemetry",
        type=DistillationType.HEURISTIC,
        statement="Sequence status -> health worked well over 3 uses",
    )
    keep = Distillation(
        distillation_id="keep",
        type=DistillationType.HEURISTIC,
        statement="When tests are brittle, isolate filesystem state before asserting behavior.",
    )
    store.save_distillation(telemetry)
    store.save_distillation(keep)
    monkeypatch.setattr(eidos_store, "_store", store)

    stats = eidos_store.purge_telemetry_distillations(dry_run=True)

    assert stats["scanned"] == 2
    assert stats["removed"] == 1
    assert stats["preview"] == ["Sequence status -> health worked well over 3 uses"]
    with sqlite3.connect(db_path) as conn:
        count = conn.execute("SELECT COUNT(*) FROM distillations").fetchone()[0]
    assert count == 2
