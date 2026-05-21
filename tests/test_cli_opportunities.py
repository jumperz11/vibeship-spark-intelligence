from __future__ import annotations

from types import SimpleNamespace

import lib.opportunity_inbox as opportunity_inbox
import spark.cli as spark_cli


def test_cmd_opportunities_defaults_to_list_without_subcommand(monkeypatch, capsys):
    calls = {}

    def _fake_load_self_opportunities(**kwargs):
        calls.update(kwargs)
        return [
            {
                "opportunity_id": "opp-default-list",
                "scope_type": "project",
                "scope_id": "spark",
                "category": "verification_gap",
                "priority": "high",
                "source": "test",
                "question": "What proof validates this change?",
            }
        ]

    monkeypatch.setattr(
        opportunity_inbox,
        "load_self_opportunities",
        _fake_load_self_opportunities,
    )
    monkeypatch.setattr(opportunity_inbox, "decisions_by_opportunity_id", lambda: {})

    spark_cli.cmd_opportunities(SimpleNamespace(opps_cmd=None))

    out = capsys.readouterr().out

    assert calls == {
        "limit": 20,
        "scope_type": None,
        "scope_id": None,
        "project_id": None,
        "operation": None,
        "since_hours": None,
    }
    assert "[SPARK] Opportunities (showing 1)" in out
    assert "default-list" in out
