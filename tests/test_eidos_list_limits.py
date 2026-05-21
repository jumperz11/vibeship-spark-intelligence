from __future__ import annotations

import pytest

from lib.eidos.models import Budget, Distillation, DistillationType, Episode, Phase, Outcome, Step
from lib.eidos.store import EidosStore


def test_eidos_store_list_limits_respect_zero_and_reject_negative(tmp_path):
    store = EidosStore(str(tmp_path / "eidos.db"))
    episode = Episode(
        episode_id="e1",
        goal="seed episode",
        success_criteria="done",
        budget=Budget(),
        phase=Phase.EXPLORE,
        outcome=Outcome.SUCCESS,
        start_ts=1.0,
    )
    store.save_episode(episode)
    store.save_step(
        Step(
            step_id="s1",
            episode_id="e1",
            intent="inspect",
            decision="read file",
        )
    )
    store.save_distillation(
        Distillation(
            distillation_id="d1",
            type=DistillationType.HEURISTIC,
            statement="When testing list bounds, seed one distillation",
            confidence=0.9,
        )
    )

    assert store.get_recent_episodes(limit=0) == []
    assert store.get_recent_steps(limit=0) == []
    assert store.get_high_confidence_distillations(limit=0) == []
    assert store.get_distillations_by_type(DistillationType.HEURISTIC, limit=0) == []
    assert len(store.get_recent_episodes(limit=1)) == 1
    assert len(store.get_recent_steps(limit=1)) == 1
    assert len(store.get_high_confidence_distillations(limit=1)) == 1

    with pytest.raises(ValueError, match="limit must be zero or greater"):
        store.get_recent_episodes(limit=-1)
    with pytest.raises(ValueError, match="limit must be zero or greater"):
        store.get_recent_steps(limit=-1)
    with pytest.raises(ValueError, match="limit must be zero or greater"):
        store.get_high_confidence_distillations(limit=-1)
    with pytest.raises(ValueError, match="limit must be zero or greater"):
        store.get_distillations_by_type(DistillationType.HEURISTIC, limit=-1)
