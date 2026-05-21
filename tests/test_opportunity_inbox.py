from __future__ import annotations

import json

import pytest

from lib import opportunity_inbox


def test_load_self_opportunities_respects_zero_and_rejects_negative(monkeypatch, tmp_path):
    path = tmp_path / "self_opportunities.jsonl"
    monkeypatch.setattr(opportunity_inbox, "SELF_FILE", path)
    path.write_text(
        "\n".join(
            [
                json.dumps({"opportunity_id": "opp1", "ts": 1, "question": "one"}),
                json.dumps({"opportunity_id": "opp2", "ts": 2, "question": "two"}),
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    assert opportunity_inbox.load_self_opportunities(limit=0) == []
    assert [row["opportunity_id"] for row in opportunity_inbox.load_self_opportunities(limit=1)] == ["opp2"]
    with pytest.raises(ValueError, match="limit must be zero or greater"):
        opportunity_inbox.load_self_opportunities(limit=-1)
