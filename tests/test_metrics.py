from pathlib import Path

import pytest

from lcbench.baselines import BASELINES
from lcbench.data import load_jsonl
from lcbench.metrics import evaluate, span_similarity

DATA = Path(__file__).resolve().parents[1] / "data" / "sample_bilingual_bench.jsonl"


@pytest.fixture(scope="module")
def rows():
    return load_jsonl(DATA)


def test_oracle_is_perfect(rows):
    m = evaluate(rows, BASELINES["oracle"](rows))["overall"]
    assert m["f1"] == m["accuracy"] == m["citation_accuracy"] == 1.0
    assert m["false_alarm_rate"] == 0.0


def test_always_negative_scores_zero_f1(rows):
    m = evaluate(rows, BASELINES["always_negative"](rows))["overall"]
    assert m["f1"] == 0.0 and m["accuracy"] == pytest.approx(0.5)


def test_always_positive_has_full_recall_and_full_false_alarms(rows):
    m = evaluate(rows, BASELINES["always_positive"](rows))["overall"]
    assert m["recall"] == 1.0 and m["false_alarm_rate"] == 1.0
    assert m["precision"] == pytest.approx(0.5)


def test_missing_predictions_are_counted(rows):
    report = evaluate(rows, {})
    assert report["missing_predictions"] == len(rows)


def test_breakdowns_cover_all_slices(rows):
    report = evaluate(rows, BASELINES["oracle"](rows))
    assert set(report["by_language"]) == {"en", "zh"}
    assert sum(m["n"] for m in report["by_category"].values()) == len(rows)


@pytest.mark.parametrize("pred,gold,ok", [
    ("Jonah had never learned to swim", "Jonah had never learned to swim", True),
    ("he had never learned to swim.", "Jonah had never learned to swim", True),
    ("沈清禾左眉上有一道旧疤", "沈清禾左眉上有一道寸许长的旧疤", True),
    ("the weather was nice", "Jonah had never learned to swim", False),
    ("", "anything", False),
])
def test_span_similarity(pred, gold, ok):
    assert (span_similarity(pred, gold) >= 0.5) is ok


def test_wrong_citation_lowers_citation_accuracy(rows):
    preds = BASELINES["oracle"](rows)
    for p in preds.values():
        if p["has_contradiction"]:
            p["evidence_span"] = "unrelated text"
    m = evaluate(rows, preds)["overall"]
    assert m["f1"] == 1.0 and m["citation_accuracy"] == 0.0
