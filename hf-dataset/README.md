---
license: apache-2.0
language:
- en
- zh
pretty_name: Bilingual Long-Form Narrative Continuity Benchmark v0
size_categories:
- n<1K
task_categories:
- text-classification
- question-answering
task_ids:
- fact-checking
tags:
- long-context
- fiction
- narrative
- continuity
- consistency
- contradiction-detection
- benchmark
- bilingual
- chinese
configs:
- config_name: default
  data_files:
  - split: test
    path: data/test.parquet
dataset_info:
  features:
  - name: id
    dtype: string
  - name: pair_id
    dtype: string
  - name: language
    dtype: string
  - name: category
    dtype: string
  - name: context_chapters
    sequence: string
  - name: target_passage
    dtype: string
  - name: has_contradiction
    dtype: bool
  - name: contradiction_type
    dtype: string
  - name: evidence_span
    dtype: string
  - name: explanation
    dtype: string
  splits:
  - name: test
    num_examples: 48
---

# Bilingual Long-Form Narrative Continuity Benchmark (`longform-continuity-bench-v0`)

**Can a model read the earlier chapters of a novel and catch the one passage that breaks the story?**

`longform-continuity-bench-v0` is a hand-written, 100 % original **English / 简体中文** benchmark for *narrative
continuity checking*: given earlier chapters of a story and a new passage, decide whether the passage contradicts
established facts, and **quote the evidence**. It is the seed set of the open evaluation suite maintained by
[Silica Sapiens LLC](https://silicasapiens.dev) and ships with a serverless-GPU harness that stretches every sample to
8k / 32k / 128k-token contexts:
[`silica-sapiens/modal-longcontext-bench`](https://github.com/silica-sapiens/modal-longcontext-bench).

| | |
|---|---|
| Samples | 48 (test split) |
| Languages | English 24 · Chinese 24 |
| Labels | 24 contradictions · 24 consistent controls (perfectly balanced) |
| Design | 24 minimal pairs — each positive and negative share *identical* context chapters and differ only in the target passage |
| Categories | 11 (see below) |
| License | Apache-2.0 |

## Task definition

**Input:** `context_chapters` (ordered list of earlier chapters) + `target_passage` (a later passage).
**Output:** `has_contradiction` (bool) and, if true, an `evidence_span` quoted verbatim from the context.

A contradiction is a genuine, *unexplained* conflict with an established fact. Flashbacks, dreams, stylistic variation
and paraphrase are not contradictions. Because positives and negatives are minimal pairs, a model cannot score well by
reacting to surface cues — it has to track the fact.

## Categories

| category | what changes | EN | ZH |
|---|---|---:|---:|
| `character_attribute` | physical traits (eye colour, scar side) | 2 | 2 |
| `character_status` | a dead character reappears alive | 2 | 2 |
| `timeline` | elapsed years, ages, weekdays, seasons | 4 | 4 |
| `world_rule` | violating the story's magic / cultivation system | 2 | 2 |
| `setting` | geography and location of places | 2 | 2 |
| `relationship` | siblings, twins, family ties | 2 | 2 |
| `object_continuity` | destroyed / lost objects reappear intact | 2 | 2 |
| `ability` | skills the character established not to have | 2 | 2 |
| `naming` | ships, inns renamed without an in-story event | 2 | 2 |
| `voice_drift` | a character's dialogue register changes | 2 | 2 |
| `pov_drift` | first-person narration jumps to omniscient third person | 2 | 2 |

## Data fields

| field | type | description |
|---|---|---|
| `id` | string | e.g. `zh-004-pos` |
| `pair_id` | string | shared by the positive/negative members of a minimal pair |
| `language` | string | `en` or `zh` |
| `category` | string | one of the 11 categories above |
| `context_chapters` | list[string] | earlier chapters, each `"<chapter title>\n<body>"` |
| `target_passage` | string | the passage to check |
| `has_contradiction` | bool | gold label |
| `contradiction_type` | string | fine-grained label (e.g. `elapsed_time_conflict`, `修炼体系违例`); `none` for negatives |
| `evidence_span` | string | verbatim substring of `context_chapters` that the target contradicts; empty for negatives |
| `explanation` | string | human-written rationale |

### Example

```json
{
  "id": "zh-003-pos",
  "language": "zh",
  "category": "world_rule",
  "context_chapters": ["第二章 门规\n青岚宗门规第一条：弟子未至筑基，不得御剑。……", "第四章 外门\n……"],
  "target_passage": "第五章 后山\n炼气二层的许小满祭出飞剑，轻轻一跃便御剑而起……",
  "has_contradiction": true,
  "contradiction_type": "修炼体系违例",
  "evidence_span": "弟子未至筑基，不得御剑。炼气期灵力不足以撑起飞剑",
  "explanation": "世界观规定炼气期无法御剑，目标段落中炼气二层的许小满毫无代价地御剑飞行，且未给出任何特殊解释。"
}
```

## Usage

```python
from datasets import load_dataset

ds = load_dataset("silica-sapiens/longform-continuity-bench-v0", split="test")
print(ds)
zh = ds.filter(lambda x: x["language"] == "zh")
print(zh[0]["target_passage"], zh[0]["has_contradiction"])
```

Raw JSONL is also provided at `data/test.jsonl`.

### Long-context evaluation

The native contexts are short on purpose: they are *seeds*. The companion harness inserts deterministic, entity-free
"interlude" chapters between the evidence and the target to sweep context length without changing the label:

```bash
git clone https://github.com/silica-sapiens/modal-longcontext-bench && cd modal-longcontext-bench
pytest -q && python evaluator.py --baseline random          # CPU sanity check
LCBENCH_GPU=A100-80GB modal run modal_app.py --context-tokens 32000 --max-model-len 40960
```

## Metrics

Precision / recall / F1 on `has_contradiction`, false-alarm rate on consistent controls, and **citation accuracy** — the
share of true positives whose quoted evidence matches the gold span (char-bigram Dice ≥ 0.5, CJK-safe). Reference
floors: always-negative F1 = 0.00; always-positive F1 = 0.67 with a 100 % false-alarm rate; random F1 ≈ 0.55.

## Data provenance

Every story, character, place and event was written from scratch for this benchmark. No copyrighted fiction, scraped
web novels, user manuscripts or private data are included, and no model outputs were used as gold labels. Each
`evidence_span` is machine-checked to be a verbatim substring of its context.

## Limitations

- v0 is a small, high-precision seed set (48 samples) — use it for diagnostics and smoke tests, not for fine-grained
  ranking of close models.
- Native contexts are short; long-context difficulty comes from the padding protocol in the companion harness.
- Single-hop contradictions only; multi-hop (3+ chapter) contradictions are planned for v1.

## Citation

```bibtex
@misc{silicasapiens2026continuity,
  title  = {longform-continuity-bench-v0: A Bilingual Benchmark for Long-Form Narrative Continuity},
  author = {{Silica Sapiens LLC}},
  year   = {2026},
  url    = {https://huggingface.co/datasets/silica-sapiens/longform-continuity-bench-v0}
}
```

## License

Apache-2.0 © 2026 Silica Sapiens LLC.
