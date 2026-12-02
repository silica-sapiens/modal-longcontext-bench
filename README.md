<div align="center">

# modal-longcontext-bench

**Serverless-GPU benchmark harness for long-context narrative continuity.**
Can an open-weight model read 100k tokens of a novel and catch the one sentence that breaks it?

[![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
![Python](https://img.shields.io/badge/python-3.9%2B-3776AB.svg)
![Tests](https://img.shields.io/badge/tests-pytest%20passing-2ea44f.svg)
![GPU](https://img.shields.io/badge/GPU-Modal%20%7C%20RunPod%20%7C%20vLLM-7c3aed.svg)
![Languages](https://img.shields.io/badge/data-EN%20%2B%20%E4%B8%AD%E6%96%87-orange.svg)

[Website](https://silicasapiens.dev) · [Continuity Kit](https://github.com/silica-sapiens/silica-continuity-kit) · [Dataset card](hf-dataset/README.md) · [🤗 Hugging Face](https://huggingface.co/datasets/silica-sapiens/longform-continuity-bench-v0) · Maintained by **Silica Sapiens LLC**

</div>

---

## Why this exists

Long-form fiction is the hardest everyday long-context workload: a 300k-word web novel is ~400k tokens, and a single
contradiction — a dead mentor opening the gate, a scar that switches eyebrows, a ship that changes its name — is a
needle that is **semantically** (not lexically) hidden. Closed frontier APIs handle this today; authors who want to keep
unpublished manuscripts private need **open-weight models** that can do it locally.

`modal-longcontext-bench` measures exactly that, and is built to run the expensive part — long prefill over tens of
thousands of tokens per verdict — on **serverless GPUs**.

| | |
|---|---|
| **Task** | Given earlier chapters + a new passage → *does the passage contradict established facts?* + *quote the evidence* |
| **Data** | Hand-written, 100% original bilingual (English / 简体中文) contradiction pairs across 11 categories |
| **Context sweep** | Native → 8k → 32k → 128k tokens via deterministic, entity-free padding between evidence and target |
| **Engines** | Modal + vLLM (L4 / A100 / H100), any OpenAI-compatible server (RunPod, Nosana, `vllm serve`, Ollama) |
| **Metrics** | Precision / Recall / F1, contradiction-detection rate, false-alarm rate, **citation accuracy** |

## Architecture

```mermaid
flowchart LR
    A[data/*.jsonl<br/>bilingual contradiction pairs] --> B[lcbench.data<br/>validate + long-context padding<br/>native → 128k tokens]
    B --> C[lcbench.prompts<br/>continuity-editor prompt]
    C --> D{Inference backend}
    D -->|modal run modal_app.py| E[Modal serverless GPU<br/>vLLM · L4 / A100 / H100<br/>prefix caching · batched chat]
    D -->|scripts/run_openai_compat.py| F[RunPod / Nosana / local<br/>OpenAI-compatible vLLM]
    E --> G[lcbench.prompts.parse_verdict<br/>robust JSON extraction]
    F --> G
    G --> H[evaluator.py · lcbench.metrics<br/>P/R/F1 · false alarms · citation accuracy<br/>per-language · per-category]
    H --> I[results/*.report.json<br/>leaderboard]
```

### Why GPUs (and why serverless)

Each verdict is **prefill-heavy and decode-light**: the model re-reads the whole manuscript window and writes ~100 tokens.
A full sweep is `models × context lengths × languages × samples` — e.g. 6 open models × 4 context lengths × 48 samples
at native, 8k, 32k and 128k tokens is **~5 × 10⁷ prefill tokens per release**. That is minutes on a batch of A100s with vLLM prefix
caching (positive/negative pairs share their chapters), and days on CPU. The workload is bursty — a sweep per model
release — so scale-to-zero serverless GPUs (Modal) or on-demand pods (RunPod) fit far better than a reserved cluster.

| Context tokens | Typical GPU | Models |
|---:|---|---|
| native (≤ 1k) | L4 24 GB | 7–8B instruct |
| 8k – 32k | L4 / A10G | 7–14B instruct |
| 32k – 128k | A100-80GB / H100 | 14–32B long-context, 70B with tensor parallel |

## Quickstart (no GPU needed)

```bash
git clone https://github.com/silica-sapiens/modal-longcontext-bench && cd modal-longcontext-bench
pip install pytest
pytest -q                                   # full test suite, CPU only
python evaluator.py --validate-only         # schema check of the bundled dataset
python evaluator.py --baseline random       # floor score, per-language & per-category table
```

## Run on Modal (serverless GPU)

```bash
pip install modal && modal setup

# Qwen2.5-7B-Instruct on one L4, native contexts
modal run modal_app.py

# 32k-token long-context sweep on an A100-80GB
LCBENCH_GPU=A100-80GB modal run modal_app.py \
    --model Qwen/Qwen2.5-14B-Instruct --context-tokens 32000 --max-model-len 40960

# 70B across 4×H100 with tensor parallelism
LCBENCH_GPU=H100 LCBENCH_GPU_COUNT=4 modal run modal_app.py \
    --model meta-llama/Llama-3.3-70B-Instruct --context-tokens 64000 --max-model-len 72000
```

Weights are cached in the `lcbench-hf-cache` Modal Volume, so cold starts after the first run only pay model load time.
Outputs: `results/<model>__ctx<N>.preds.jsonl` and `results/<model>__ctx<N>.report.json` (metrics + wall-clock,
prompt tokens and prefill throughput).

## Run on RunPod / any OpenAI-compatible endpoint

```bash
# on the GPU pod
vllm serve Qwen/Qwen2.5-7B-Instruct --max-model-len 32768
# from anywhere
python scripts/run_openai_compat.py --base-url http://<pod-host>:8000/v1 \
    --model Qwen/Qwen2.5-7B-Instruct --context-tokens 16000 --concurrency 8
```

## Data format

`data/sample_bilingual_bench.jsonl` — one JSON object per line:

| field | type | description |
|---|---|---|
| `id` | str | `en-003-pos` |
| `pair_id` | str | positive/negative samples share a pair and identical context |
| `language` | str | `en` or `zh` |
| `category` | str | `character_attribute`, `character_status`, `timeline`, `world_rule`, `setting`, `relationship`, `object_continuity`, `ability`, `naming`, `voice_drift`, `pov_drift` |
| `context_chapters` | list[str] | earlier chapters (title + body) |
| `target_passage` | str | the new passage to check |
| `has_contradiction` | bool | gold label |
| `contradiction_type` | str | fine-grained label, `none` for negatives |
| `evidence_span` | str | verbatim quote from `context_chapters` that the target contradicts |
| `explanation` | str | human-written rationale |

Predictions files need only `id`, `has_contradiction` and (optionally) `evidence_span`.

## Metrics

| metric | definition |
|---|---|
| `precision` / `recall` / `f1` | on the binary *has_contradiction* decision |
| `contradiction_detection_rate` | recall on positive samples |
| `false_alarm_rate` | FP / (FP + TN) — how often a consistent passage is wrongly flagged (the metric authors hate most) |
| `citation_accuracy` | among true positives, share whose quoted evidence matches the gold span (char-bigram Dice ≥ 0.5, CJK-safe) |

Every metric is also reported per language and per category. Reference floors on the bundled set
(`python evaluator.py --baseline <name>`): `always_negative` F1 = 0.00, `always_positive` F1 = 0.67 with 100 % false alarms,
`random` F1 ≈ 0.55.

## Repository layout

```
modal_app.py               Modal app: vLLM on L4/A100/H100, batched + prefix-cached, writes preds & report
evaluator.py               offline scorer / baseline runner (stdlib only)
scripts/run_openai_compat.py  RunPod / Nosana / local OpenAI-compatible runner (stdlib only)
lcbench/data.py            loading, schema validation, deterministic long-context padding
lcbench/prompts.py         prompt template + robust verdict parser
lcbench/metrics.py         P/R/F1, false alarms, citation accuracy, breakdowns
lcbench/baselines.py       always-neg / always-pos / random / oracle
data/                      bilingual benchmark (JSONL)
tests/                     pytest suite (CPU only)
```

## Roadmap

- [x] v0: 48 bilingual pairs, 11 categories, Modal + OpenAI-compatible runners, citation-aware metrics
- [ ] v1: 500+ pairs, multi-hop contradictions spanning 3+ chapters, 128k native-length manuscripts
- [ ] Public leaderboard of open-weight models across context lengths
- [ ] Voice-fidelity track (character dialogue style drift) with embedding-based scoring

## Related

- [silica-continuity-kit](https://github.com/silica-sapiens/silica-continuity-kit) — the local-first checker this benchmark evaluates models for
- [nosana-ollama-worker](https://github.com/silica-sapiens/nosana-ollama-worker) — decentralized GPU inference worker + latency benchmark

## Data provenance & license

All stories, characters and places in the dataset are original and written for this benchmark; no copyrighted text,
user manuscripts or private data are included. Code and data © 2026 Silica Sapiens LLC, released under the
[Apache License 2.0](LICENSE).
