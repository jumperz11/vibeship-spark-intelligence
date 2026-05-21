import json

from lib.cognitive_learner import CognitiveCategory, CognitiveInsight, CognitiveLearner


def test_prune_stale_removes_deleted_insight_from_disk(tmp_path, monkeypatch):
    insights_file = tmp_path / "cognitive_insights.json"
    lock_file = tmp_path / ".cognitive.lock"
    seed = {
        "wisdom:stale_low_reliability": CognitiveInsight(
            category=CognitiveCategory.WISDOM,
            insight="Always validate stale rollout assumptions",
            evidence=["old low-confidence evidence"],
            confidence=0.1,
            context="old low-confidence context",
            created_at="2026-01-01T00:00:00",
        ).to_dict(),
        "wisdom:fresh_enough": CognitiveInsight(
            category=CognitiveCategory.WISDOM,
            insight="Keep proven rollback notes close",
            evidence=["strong evidence"],
            confidence=0.9,
            context="strong context",
            created_at="2026-01-01T00:00:00",
        ).to_dict(),
    }
    insights_file.write_text(json.dumps(seed), encoding="utf-8")
    monkeypatch.setattr(CognitiveLearner, "INSIGHTS_FILE", insights_file)
    monkeypatch.setattr(CognitiveLearner, "LOCK_FILE", lock_file)

    learner = CognitiveLearner()

    pruned = learner.prune_stale(max_age_days=0, min_effective=0.2)

    assert pruned == 1
    on_disk = json.loads(insights_file.read_text(encoding="utf-8"))
    assert "wisdom:stale_low_reliability" not in on_disk
    assert "wisdom:fresh_enough" in on_disk
    assert "wisdom:stale_low_reliability" not in learner.insights
