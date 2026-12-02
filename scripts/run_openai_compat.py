#!/usr/bin/env python3
"""Run the benchmark against ANY OpenAI-compatible endpoint — a RunPod / Nosana vLLM pod,
a local `vllm serve`, llama.cpp server, LM Studio or Ollama (/v1). Stdlib only.

  # e.g. on a RunPod GPU pod:  vllm serve Qwen/Qwen2.5-7B-Instruct --max-model-len 32768
  python scripts/run_openai_compat.py --base-url http://<pod-host>:8000/v1 \
      --model Qwen/Qwen2.5-7B-Instruct --context-tokens 16000 --concurrency 8
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lcbench.data import load_jsonl, pad_context, validate  # noqa: E402
from lcbench.metrics import evaluate, format_table  # noqa: E402
from lcbench.prompts import build_messages, parse_verdict  # noqa: E402


def chat(base_url: str, model: str, messages: list[dict], api_key: str, timeout: int) -> str:
    body = json.dumps({"model": model, "messages": messages, "temperature": 0, "max_tokens": 256}).encode()
    req = urllib.request.Request(base_url.rstrip("/") + "/chat/completions", data=body,
                                 headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.load(resp)["choices"][0]["message"]["content"]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--data", default=str(Path(__file__).resolve().parents[1] / "data" / "sample_bilingual_bench.jsonl"))
    ap.add_argument("--context-tokens", type=int, default=0)
    ap.add_argument("--concurrency", type=int, default=4)
    ap.add_argument("--timeout", type=int, default=600)
    ap.add_argument("--out-dir", default="results")
    args = ap.parse_args()
    api_key = os.environ.get("OPENAI_API_KEY", "EMPTY")

    rows = load_jsonl(args.data)
    if validate(rows):
        print("dataset invalid", file=sys.stderr)
        return 2

    def work(row):
        t0 = time.perf_counter()
        raw = chat(args.base_url, args.model, build_messages(row, pad_context(row, args.context_tokens)), api_key, args.timeout)
        return {"id": row["id"], **parse_verdict(raw), "raw": raw, "latency_s": round(time.perf_counter() - t0, 3)}

    with ThreadPoolExecutor(args.concurrency) as pool:
        preds = {p["id"]: p for p in pool.map(work, rows)}
    report = evaluate(rows, preds)
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    stem = f"{args.model.replace('/', '__')}__ctx{args.context_tokens}"
    with open(out / f"{stem}.preds.jsonl", "w", encoding="utf-8") as fh:
        for p in preds.values():
            fh.write(json.dumps(p, ensure_ascii=False) + "\n")
    (out / f"{stem}.report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(format_table(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
