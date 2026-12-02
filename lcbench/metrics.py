"""Scoring: detection P/R/F1, contradiction detection rate, false-alarm rate, citation accuracy."""
from __future__ import annotations

import re
from collections import defaultdict

CITATION_THRESHOLD = 0.5


def _norm(text: str) -> str:
    return re.sub(r"[\s\W_]+", "", text.lower())


def _bigrams(text: str) -> list[str]:
    return [text[i : i + 2] for i in range(len(text) - 1)] or ([text] if text else [])


def span_similarity(pred: str, gold: str) -> float:
    """Language-agnostic char-bigram Dice similarity (works for CJK and Latin).
    Containment either way scores 1.0."""
    p, g = _norm(pred), _norm(gold)
    if not p or not g:
        return 0.0
    if p in g or g in p:
        # reward containment only if the predicted quote is not trivially short
        return 1.0 if min(len(p), len(g)) >= max(4, 0.3 * len(g)) else 0.5
    pb, gb = _bigrams(p), _bigrams(g)
    gcount = defaultdict(int)
    for b in gb:
        gcount[b] += 1
    overlap = 0
    for b in pb:
        if gcount[b] > 0:
            overlap += 1
            gcount[b] -= 1
    return 2 * overlap / (len(pb) + len(gb))


def _safe_div(a: float, b: float) -> float:
    return a / b if b else 0.0


def _score(pairs: list[tuple[dict, dict]]) -> dict:
    tp = fp = fn = tn = cited = 0
    for gold, pred in pairs:
        g, p = bool(gold["has_contradiction"]), bool(pred.get("has_contradiction", False))
        if g and p:
            tp += 1
            if span_similarity(pred.get("evidence_span", ""), gold["evidence_span"]) >= CITATION_THRESHOLD:
                cited += 1
        elif p and not g:
            fp += 1
        elif g and not p:
            fn += 1
        else:
            tn += 1
    precision, recall = _safe_div(tp, tp + fp), _safe_div(tp, tp + fn)
    return {
        "n": len(pairs),
        "accuracy": _safe_div(tp + tn, len(pairs)),
        "precision": precision,
        "recall": recall,
        "f1": _safe_div(2 * precision * recall, precision + recall),
        "contradiction_detection_rate": recall,
        "false_alarm_rate": _safe_div(fp, fp + tn),
        "citation_accuracy": _safe_div(cited, tp),
        "tp": tp, "fp": fp, "fn": fn, "tn": tn,
    }


def evaluate(gold_rows: list[dict], predictions: dict[str, dict]) -> dict:
    """gold_rows: dataset rows; predictions: id -> verdict dict. Missing predictions count as 'no contradiction'."""
    pairs = [(g, predictions.get(g["id"], {})) for g in gold_rows]
    report = {"overall": _score(pairs), "by_language": {}, "by_category": {},
              "missing_predictions": sum(1 for g in gold_rows if g["id"] not in predictions)}
    for key, bucket in (("language", "by_language"), ("category", "by_category")):
        groups = defaultdict(list)
        for g, p in pairs:
            groups[g[key]].append((g, p))
        report[bucket] = {k: _score(v) for k, v in sorted(groups.items())}
    return report


def format_table(report: dict) -> str:
    cols = ["n", "accuracy", "precision", "recall", "f1", "false_alarm_rate", "citation_accuracy"]
    head = f"{'slice':<24}" + "".join(f"{c[:12]:>13}" for c in cols)
    lines = [head, "-" * len(head)]

    def row(name, m):
        cells = "".join(f"{m[c]:>13}" if c == "n" else f"{m[c]:>13.3f}" for c in cols)
        lines.append(f"{name:<24}{cells}")

    row("overall", report["overall"])
    for k, m in report["by_language"].items():
        row(f"lang:{k}", m)
    for k, m in report["by_category"].items():
        row(f"cat:{k}", m)
    return "\n".join(lines)
