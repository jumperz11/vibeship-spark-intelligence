from types import SimpleNamespace

import spark.cli as spark_cli


MOJIBAKE_MARKERS = ("ðŸ", "âœ", "Ã¢")


def _assert_no_mojibake(text: str) -> None:
    for marker in MOJIBAKE_MARKERS:
        assert marker not in text


def test_cmd_health_uses_ascii_status_markers(monkeypatch, capsys, tmp_path):
    monkeypatch.setattr(
        spark_cli,
        "get_cognitive_learner",
        lambda: SimpleNamespace(),
    )
    monkeypatch.setattr(
        spark_cli,
        "get_mind_bridge",
        lambda: SimpleNamespace(_check_mind_health=lambda: True),
    )
    monkeypatch.setattr(
        spark_cli,
        "get_queue_stats",
        lambda: {"event_count": 3},
    )
    monkeypatch.setattr(spark_cli, "bridge_heartbeat_age_s", lambda: 4)
    monkeypatch.setattr(
        spark_cli,
        "get_markdown_writer",
        lambda: SimpleNamespace(learnings_dir=tmp_path),
    )

    spark_cli.cmd_health(SimpleNamespace())

    out = capsys.readouterr().out
    _assert_no_mojibake(out)
    assert "[OK] Cognitive Learner: OK" in out
    assert "[OK] bridge_worker: heartbeat 4s ago" in out


def test_cmd_status_uses_ascii_section_markers(monkeypatch, capsys, tmp_path):
    monkeypatch.setattr(
        spark_cli,
        "get_spark_voice",
        lambda: SimpleNamespace(
            get_status_voice=lambda: "Just getting started.",
            get_stats=lambda: {
                "age_days": 0,
                "interactions": 0,
                "opinions_formed": 0,
                "growth_moments": 0,
                "strong_opinions": 0,
            },
        ),
    )
    monkeypatch.setattr(
        spark_cli,
        "get_cognitive_learner",
        lambda: SimpleNamespace(
            get_stats=lambda: {
                "total_insights": 1,
                "avg_reliability": 1.0,
                "promoted_count": 0,
                "by_category": {"context": 1},
            }
        ),
    )
    monkeypatch.setattr(
        spark_cli,
        "get_mind_bridge",
        lambda: SimpleNamespace(
            get_stats=lambda: {
                "mind_available": True,
                "synced_count": 2,
                "offline_queue_size": 0,
                "last_sync": None,
            }
        ),
    )
    monkeypatch.setattr(
        spark_cli,
        "get_queue_stats",
        lambda: {"event_count": 0, "size_mb": 0, "needs_rotation": False},
    )
    monkeypatch.setattr(spark_cli, "get_pattern_backlog", lambda: 0)
    monkeypatch.setattr(spark_cli, "get_validation_backlog", lambda: 0)
    monkeypatch.setattr(
        spark_cli,
        "scan_queue_events",
        lambda limit=200: {"processed": 0, "invalid": 0, "valid": 0},
    )
    monkeypatch.setattr(
        spark_cli,
        "load_profile",
        lambda path: {"domain": "general", "phase": "discovery", "done": None},
    )
    monkeypatch.setattr(spark_cli, "completion_score", lambda profile: {"score": 2})
    monkeypatch.setattr(spark_cli, "bridge_heartbeat_age_s", lambda: None)
    monkeypatch.setattr(spark_cli, "get_validation_state", lambda: {})
    monkeypatch.setattr(spark_cli, "get_prediction_state", lambda: {})
    monkeypatch.setattr(
        spark_cli,
        "get_markdown_writer",
        lambda: SimpleNamespace(
            get_stats=lambda: {
                "learnings_dir": str(tmp_path),
                "learnings_count": 0,
                "errors_count": 0,
            }
        ),
    )
    monkeypatch.setattr(
        spark_cli,
        "get_promoter",
        lambda: SimpleNamespace(
            get_promotion_status=lambda: {
                "ready_for_promotion": 0,
                "promoted_count": 0,
                "by_target": {},
            }
        ),
    )
    monkeypatch.setattr(
        spark_cli,
        "get_aha_tracker",
        lambda: SimpleNamespace(
            get_stats=lambda: {
                "total_captured": 0,
                "unexpected_successes": 0,
                "unexpected_failures": 0,
                "lessons_extracted": 0,
                "pending_surface": 0,
            }
        ),
    )

    spark_cli.cmd_status(SimpleNamespace())

    out = capsys.readouterr().out
    _assert_no_mojibake(out)
    assert "[INFO] Cognitive Insights" in out
    assert "Mind Available: [OK] Yes" in out
    assert "[INFO] Workers" in out
