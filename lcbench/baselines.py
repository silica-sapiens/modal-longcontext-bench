"""Reference baselines that need no model — used for CI and as floor scores."""
from __future__ import annotations

import random


def always_negative(rows):
    return {r["id"]: {"has_contradiction": False, "evidence_span": ""} for r in rows}


def always_positive(rows):
    return {r["id"]: {"has_contradiction": True, "evidence_span": r["context_chapters"][0][:60]} for r in rows}


def random_guess(rows, seed: int = 13):
    rng = random.Random(seed)
    return {r["id"]: {"has_contradiction": rng.random() < 0.5, "evidence_span": ""} for r in rows}


def oracle(rows):
    """Upper bound / self-test: returns gold labels and gold evidence."""
    return {r["id"]: {"has_contradiction": r["has_contradiction"], "evidence_span": r["evidence_span"]} for r in rows}


BASELINES = {"always_negative": always_negative, "always_positive": always_positive,
             "random": random_guess, "oracle": oracle}
