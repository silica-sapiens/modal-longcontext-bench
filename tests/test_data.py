from pathlib import Path

from lcbench.data import approx_tokens, load_jsonl, pad_context, validate

DATA = Path(__file__).resolve().parents[1] / "data" / "sample_bilingual_bench.jsonl"


def test_bundled_dataset_is_valid():
    rows = load_jsonl(DATA)
    assert len(rows) >= 40
    assert validate(rows) == []


def test_dataset_is_balanced_and_bilingual():
    rows = load_jsonl(DATA)
    langs = {r["language"] for r in rows}
    assert langs == {"en", "zh"}
    pos = sum(r["has_contradiction"] for r in rows)
    assert pos == len(rows) - pos


def test_every_pair_shares_context():
    rows = load_jsonl(DATA)
    by_pair = {}
    for r in rows:
        by_pair.setdefault(r["pair_id"], []).append(r)
    for pair, members in by_pair.items():
        assert len(members) == 2, pair
        assert members[0]["context_chapters"] == members[1]["context_chapters"]
        assert {m["has_contradiction"] for m in members} == {True, False}


def test_validate_catches_bad_evidence():
    rows = load_jsonl(DATA)
    bad = dict(next(r for r in rows if r["has_contradiction"]))
    bad["evidence_span"] = "this quote does not exist anywhere"
    assert any("verbatim" in p for p in validate([bad]))


def test_pad_context_reaches_target_and_preserves_original():
    row = load_jsonl(DATA)[0]
    padded = pad_context(row, 8000)
    assert padded[: len(row["context_chapters"])] == row["context_chapters"]
    assert sum(approx_tokens(c) for c in padded) >= 8000
    assert pad_context(row, 0) == row["context_chapters"]


def test_pad_context_is_deterministic():
    row = load_jsonl(DATA)[-1]
    assert pad_context(row, 4000, seed=1) == pad_context(row, 4000, seed=1)
