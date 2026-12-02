#!/usr/bin/env python3
"""Offline evaluator for the long-context narrative continuity benchmark.

Examples
--------
  # score a predictions file produced by modal_app.py / scripts/run_openai_compat.py
  python evaluator.py --pred results/qwen2.5-7b.preds.jsonl

  # score a built-in reference baseline (no model, no GPU)
  python evaluator.py --baseline random

Predictions are JSONL rows: {"id": ..., "has_contradiction": bool, "evidence_span": str}
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from lcbench.baselines import BASELINES
from lcbench.data import load_jsonl, validate
from lcbench.metrics import evaluate, format_table

DEFAULT_DATA = Path(__file__).parent / "data" / "sample_bilingual_bench.jsonl"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", default=str(DEFAULT_DATA), help="gold JSONL (default: bundled sample set)")
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--pred", help="predictions JSONL")
    src.add_argument("--baseline", choices=sorted(BASELINES), help="score a reference baseline")
    src.add_argument("--validate-only", action="store_true", help="only check the dataset schema")
    ap.add_argument("--json", action="store_true", help="print the full report as JSON")
    ap.add_argument("--out", help="also write the JSON report here")
    args = ap.parse_args(argv)

    gold = load_jsonl(args.data)
    problems = validate(gold)
    if problems:
        print("Dataset schema problems:\n  " + "\n  ".join(problems), file=sys.stderr)
        return 2
    if args.validate_only:
        print(f"OK: {len(gold)} samples, schema valid")
        return 0

    if args.baseline:
        preds = BASELINES[args.baseline](gold)
        label = f"baseline:{args.baseline}"
    else:
        preds = {row["id"]: row for row in load_jsonl(args.pred)}
        label = args.pred

    report = evaluate(gold, preds)
    report["source"] = label
    if args.out:
        Path(args.out).write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(f"# {label}  ({len(gold)} samples, {report['missing_predictions']} missing predictions)\n")
        print(format_table(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
