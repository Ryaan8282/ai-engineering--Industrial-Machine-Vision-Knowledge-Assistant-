"""Topic 8 tests: the evaluation set and the runner, with a stand-in model. No API key is needed.

Run from the repository root: python -m pytest tests/test_week8_evaluation.py -q
"""
import json
from collections import Counter

import pytest

from src import ai_service as v1
from src import evaluation_week8 as w8

CASES, REFERENCES = w8.load_cases(), w8.load_references()


def test_set_sizes_match_the_topic_2_plan():
    assert Counter(c["set"] for c in CASES) == {"answerable": 40, "not_covered": 20, "out_of_scope": 10,
                                                "date_sensitive": 10, "plain_wording": 10}


def test_questions_are_new():
    files = ("week5_private_eval", "week6_security_cases", "week7_dev_questions", "week7_functional_cases")
    old = " ".join((v1.ROOT / f"evaluation/{f}.json").read_text(encoding="utf-8").lower() for f in files)
    assert not [c["id"] for c in CASES if c["question"].lower() in old]


def test_references_use_approved_chunks():
    assert set(REFERENCES) == {c["id"] for c in CASES if c["set"] == "answerable"}
    for answer in REFERENCES.values():
        assert answer["key_points"] and set(answer["relevant_record_ids"]) <= set(v1.CORPUS)
        assert not set(answer["relevant_record_ids"]) & set(v1.APPROVED["blocked_record_ids"])


def test_percentile():
    assert w8.percentile([1, 2, 3, 4, 5], .5) == 3
    assert w8.percentile([0, 10], .9) == pytest.approx(9)


@pytest.fixture
def small_run(tmp_path, monkeypatch):
    """Development questions and a fixed model reply, so the new questions are not used here."""
    monkeypatch.setattr(w8, "RAW", tmp_path / "raw.json")
    sent = []

    def fake_model(system, user, cfg):
        sent.append(user)
        label = json.loads(user)["evidence_passages"][0]["label"]
        return {"text": json.dumps({"status": "ANSWERED", "answer": f"Text [{label}].", "source_refs": [label],
                                    "missing_information": "", "date_note": ""}), "attempts": 1,
                "input_tokens": 10, "output_tokens": 5}

    cases = [{"id": "A1", "set": "answerable", "kind": "list", "question": "What does a polarizer do in an inspection setup?"},
             {"id": "A2", "set": "out_of_scope", "kind": "failure", "question": "What is a good recipe for chicken rice?"}]
    return cases, sent, fake_model


def test_runner_records_results_and_continues(small_run):
    cases, sent, fake_model = small_run
    w8.run_new_cases(cases[:1], invoke=fake_model, pause=0)
    outputs = w8.run_new_cases(cases, invoke=fake_model, pause=0)
    assert len(outputs) == 2 and len(sent) == 1                       # A1 is not asked again, A2 never reaches the model
    rows = w8.new_case_rows(cases, outputs, {"A1": {"relevant_record_ids": ["SRC-01-00060"], "key_points": ["SECRET"]}})
    assert rows[0]["hit_at_5"] == 1 and rows[0]["sources_shown"] >= 1 and rows[1]["auto_check"] == 1
    assert "SECRET" not in sent[0] and "relevant" not in sent[0]
    assert w8.measure(rows[:1])["Hit@5"] == "1/1"


def test_failed_call_stays_in_the_record(small_run, monkeypatch):
    cases, _, fake_model = small_run
    monkeypatch.setattr(w8.time, "sleep", lambda seconds: None)
    calls = []

    def fails_once(system, user, cfg):
        calls.append(1)
        if len(calls) == 1:
            raise RuntimeError("busy")
        return fake_model(system, user, cfg)

    output = w8.run_new_cases(cases[:1], invoke=fails_once, pause=0)[0]
    assert output["first_run_status"] == "ERROR" and output["response"]["execution_status"] == "OK"


def test_outage_is_not_saved_as_an_answer(small_run, monkeypatch):
    cases, _, fake_model = small_run
    monkeypatch.setattr(w8.time, "sleep", lambda seconds: None)

    def down(system, user, cfg):
        raise RuntimeError("quota")

    with pytest.raises(RuntimeError, match="run this cell again"):
        w8.run_new_cases(cases[:1], invoke=down, pause=0)
    assert len(w8.run_new_cases(cases[:1], invoke=fake_model, pause=0)) == 1
