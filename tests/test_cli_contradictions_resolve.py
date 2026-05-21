from argparse import Namespace

import pytest

import spark.cli as spark_cli
from lib import contradiction_detector


def _args(index=0):
    return Namespace(
        unresolved=False,
        resolve=index,
        resolution_type="update",
        resolution="resolved",
        limit=10,
    )


class _Detector:
    def __init__(self, result):
        self.result = result
        self.calls = []

    def resolve(self, idx, res_type, res):
        self.calls.append((idx, res_type, res))
        return self.result


def test_contradictions_resolve_missing_index_exits_nonzero(monkeypatch, capsys):
    detector = _Detector(False)
    monkeypatch.setattr(contradiction_detector, "get_contradiction_detector", lambda: detector)

    with pytest.raises(SystemExit) as exc:
        spark_cli.cmd_contradictions(_args(index=0))

    assert exc.value.code == 1
    assert detector.calls == [(0, "update", "resolved")]
    assert "Contradiction not found for index: 0" in capsys.readouterr().out


def test_contradictions_resolve_existing_index_still_succeeds(monkeypatch, capsys):
    detector = _Detector(True)
    monkeypatch.setattr(contradiction_detector, "get_contradiction_detector", lambda: detector)

    spark_cli.cmd_contradictions(_args(index=2))

    assert detector.calls == [(2, "update", "resolved")]
    assert "Contradiction 2 resolved as: update" in capsys.readouterr().out
