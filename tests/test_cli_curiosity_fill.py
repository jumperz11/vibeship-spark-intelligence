from argparse import Namespace

import pytest

import spark.cli as spark_cli
from lib import curiosity_engine


def _args(gap_id="gap-1", answer="hello", not_valuable=False):
    return Namespace(
        questions=False,
        fill=gap_id,
        answer=answer,
        not_valuable=not_valuable,
        limit=10,
    )


class _Engine:
    def __init__(self, result):
        self.result = result
        self.calls = []

    def fill_gap(self, gap_id, answer, valuable):
        self.calls.append((gap_id, answer, valuable))
        return self.result


def test_curiosity_fill_missing_gap_exits_nonzero(monkeypatch, capsys):
    engine = _Engine(False)
    monkeypatch.setattr(curiosity_engine, "get_curiosity_engine", lambda: engine)

    with pytest.raises(SystemExit) as exc:
        spark_cli.cmd_curiosity(_args(gap_id="missing"))

    assert exc.value.code == 1
    assert engine.calls == [("missing", "hello", True)]
    assert "Gap not found for id: missing" in capsys.readouterr().out


def test_curiosity_fill_existing_gap_still_succeeds(monkeypatch, capsys):
    engine = _Engine(True)
    monkeypatch.setattr(curiosity_engine, "get_curiosity_engine", lambda: engine)

    spark_cli.cmd_curiosity(_args(not_valuable=True))

    assert engine.calls == [("gap-1", "hello", False)]
    assert "Gap gap-1 filled. Valuable: False" in capsys.readouterr().out
