from argparse import Namespace

import pytest

import spark.cli as spark_cli


def _args(question_id="eng_arch", text="hello"):
    return Namespace(id=question_id, text=text, project=None)


def test_project_answer_rejects_unknown_question_id(monkeypatch, capsys):
    profile = {
        "questions": [
            {"id": "eng_arch", "category": "decision", "question": "What architecture decision matters most?"}
        ],
        "answers": [],
    }
    calls = {"record": 0, "memory": 0}

    monkeypatch.setattr(spark_cli, "load_profile", lambda _project=None: profile)
    monkeypatch.setattr(spark_cli, "ensure_questions", lambda _profile: 0)
    monkeypatch.setattr(spark_cli, "get_suggested_questions", lambda _profile, limit=1000: profile["questions"])
    monkeypatch.setattr(spark_cli, "record_answer", lambda *_args, **_kwargs: calls.__setitem__("record", 1))
    monkeypatch.setattr(spark_cli, "store_memory", lambda *_args, **_kwargs: calls.__setitem__("memory", 1))

    with pytest.raises(SystemExit) as exc:
        spark_cli.cmd_project_answer(_args(question_id="missing"))

    assert exc.value.code == 1
    assert "Project question not found for id: missing" in capsys.readouterr().out
    assert calls == {"record": 0, "memory": 0}
    assert profile["answers"] == []


def test_project_answer_accepts_known_question_id(monkeypatch, capsys):
    profile = {
        "questions": [
            {"id": "eng_arch", "category": "decision", "question": "What architecture decision matters most?"}
        ],
        "answers": [],
    }
    stored = []

    def _record_answer(profile, question_id, answer):
        entry = {"question_id": question_id, "answer": answer, "category": "decision"}
        profile["answers"].append(entry)
        return entry

    monkeypatch.setattr(spark_cli, "load_profile", lambda _project=None: profile)
    monkeypatch.setattr(spark_cli, "ensure_questions", lambda _profile: 0)
    monkeypatch.setattr(spark_cli, "get_suggested_questions", lambda _profile, limit=1000: profile["questions"])
    monkeypatch.setattr(spark_cli, "record_answer", _record_answer)
    monkeypatch.setattr(spark_cli, "store_memory", lambda note, category: stored.append((note, category)))

    spark_cli.cmd_project_answer(_args())

    assert "Answer recorded" in capsys.readouterr().out
    assert profile["answers"] == [{"question_id": "eng_arch", "answer": "hello", "category": "decision"}]
    assert stored == [("What architecture decision matters most? Answer: hello", "project_answer:decision")]


def test_project_answer_accepts_suggested_question_id(monkeypatch, capsys):
    profile = {"questions": [], "answers": []}
    suggested = [{"id": "proj_goal", "category": "goal", "question": "What is the primary goal?"}]

    def _record_answer(profile, question_id, answer):
        entry = {"question_id": question_id, "answer": answer, "category": "goal"}
        profile["answers"].append(entry)
        return entry

    monkeypatch.setattr(spark_cli, "load_profile", lambda _project=None: profile)
    monkeypatch.setattr(spark_cli, "ensure_questions", lambda _profile: 0)
    monkeypatch.setattr(spark_cli, "get_suggested_questions", lambda _profile, limit=1000: suggested)
    monkeypatch.setattr(spark_cli, "record_answer", _record_answer)
    monkeypatch.setattr(spark_cli, "store_memory", lambda *_args, **_kwargs: None)

    spark_cli.cmd_project_answer(_args(question_id="proj_goal"))

    assert "Answer recorded" in capsys.readouterr().out
    assert profile["answers"] == [{"question_id": "proj_goal", "answer": "hello", "category": "goal"}]
