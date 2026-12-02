"""Serverless GPU runner for the long-context narrative continuity benchmark on Modal.

Why this needs GPUs
-------------------
Continuity checking is a *long-prefill* workload: every verdict re-reads tens of
thousands of tokens of earlier chapters (we sweep 8k -> 32k -> 128k context) and
emits only ~100 tokens. Prefill on 7B–70B open-weight models is compute-bound, so
batched vLLM inference on L4 / A100 / H100 is the only practical way to score a
full benchmark sweep (models x context lengths x languages) in minutes instead of
days on CPU.

Usage
-----
  pip install modal && modal setup
  # default: Qwen2.5-7B-Instruct on one L4, original (short) contexts
  modal run modal_app.py
  # long-context sweep on an A100-80GB
  LCBENCH_GPU=A100-80GB modal run modal_app.py --model Qwen/Qwen2.5-14B-Instruct \
      --context-tokens 32000 --max-model-len 40960
  # results land in ./results/<model>__ctx<N>.{preds.jsonl,report.json}
"""

import json
import os
import time
from pathlib import Path

import modal

GPU = os.environ.get("LCBENCH_GPU", "L4")          # L4 | A10G | A100-40GB | A100-80GB | H100
GPU_COUNT = int(os.environ.get("LCBENCH_GPU_COUNT", "1"))
MINUTES = 60

image = (
    modal.Image.debian_slim(python_version="3.12")
    .pip_install("vllm>=0.8.5", "huggingface_hub[hf_transfer]>=0.30")
    .env({"HF_HUB_ENABLE_HF_TRANSFER": "1", "VLLM_USE_V1": "1"})
    .add_local_python_source("lcbench")
)

hf_cache = modal.Volume.from_name("lcbench-hf-cache", create_if_missing=True)
app = modal.App("silica-longcontext-bench", image=image)


@app.cls(
    gpu=f"{GPU}:{GPU_COUNT}" if GPU_COUNT > 1 else GPU,
    volumes={"/root/.cache/huggingface": hf_cache},
    timeout=60 * MINUTES,
    scaledown_window=5 * MINUTES,
)
class ContinuityJudge:
    model_id: str = modal.parameter(default="Qwen/Qwen2.5-7B-Instruct")
    max_model_len: int = modal.parameter(default=16384)

    @modal.enter()
    def load(self):
        from vllm import LLM, SamplingParams

        self.llm = LLM(
            model=self.model_id,
            max_model_len=self.max_model_len,
            tensor_parallel_size=GPU_COUNT,
            gpu_memory_utilization=0.92,
            enable_prefix_caching=True,   # chapters are shared by pos/neg pairs -> big prefill savings
        )
        self.params = SamplingParams(temperature=0.0, max_tokens=256)

    @modal.method()
    def judge(self, batch: list[dict]) -> list[dict]:
        """batch: [{"id", "messages"}] -> [{"id", "raw", "latency_s"}]"""
        t0 = time.perf_counter()
        outputs = self.llm.chat([b["messages"] for b in batch], self.params, use_tqdm=False)
        dt = time.perf_counter() - t0
        return [
            {"id": b["id"], "raw": o.outputs[0].text, "prompt_tokens": len(o.prompt_token_ids),
             "batch_latency_s": round(dt, 3)}
            for b, o in zip(batch, outputs)
        ]


@app.local_entrypoint()
def main(
    model: str = "Qwen/Qwen2.5-7B-Instruct",
    data: str = "data/sample_bilingual_bench.jsonl",
    context_tokens: int = 0,
    max_model_len: int = 16384,
    batch_size: int = 16,
    out_dir: str = "results",
):
    from lcbench.data import load_jsonl, pad_context, validate
    from lcbench.metrics import evaluate, format_table
    from lcbench.prompts import build_messages, parse_verdict

    rows = load_jsonl(data)
    problems = validate(rows)
    if problems:
        raise SystemExit("dataset invalid:\n" + "\n".join(problems))

    jobs = [{"id": r["id"], "messages": build_messages(r, pad_context(r, context_tokens))} for r in rows]
    batches = [jobs[i : i + batch_size] for i in range(0, len(jobs), batch_size)]
    print(f"{len(rows)} samples, {len(batches)} batches, model={model}, gpu={GPU}x{GPU_COUNT}, ctx~{context_tokens or 'native'}")

    judge = ContinuityJudge(model_id=model, max_model_len=max_model_len)
    t0 = time.perf_counter()
    results = [item for chunk in judge.judge.map(batches) for item in chunk]
    wall = time.perf_counter() - t0

    preds = {}
    for res in results:
        verdict = parse_verdict(res["raw"])
        preds[res["id"]] = {"id": res["id"], **verdict, "raw": res["raw"], "prompt_tokens": res["prompt_tokens"]}

    report = evaluate(rows, preds)
    total_prompt = sum(p["prompt_tokens"] for p in preds.values())
    report["run"] = {"model": model, "gpu": GPU, "gpu_count": GPU_COUNT, "context_tokens": context_tokens,
                     "wall_clock_s": round(wall, 2), "total_prompt_tokens": total_prompt,
                     "prefill_tokens_per_s": round(total_prompt / wall, 1) if wall else None,
                     "parse_failures": sum(not p["parse_ok"] for p in preds.values())}

    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    stem = f"{model.replace('/', '__')}__ctx{context_tokens}"
    with open(out / f"{stem}.preds.jsonl", "w", encoding="utf-8") as fh:
        for p in preds.values():
            fh.write(json.dumps(p, ensure_ascii=False) + "\n")
    (out / f"{stem}.report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(format_table(report))
    print(json.dumps(report["run"], indent=2))
