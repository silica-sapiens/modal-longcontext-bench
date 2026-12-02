"""Dataset loading, schema validation and long-context padding."""
from __future__ import annotations

import json
import random
from pathlib import Path
from typing import Iterable

REQUIRED_FIELDS = {
    "id": str,
    "language": str,
    "category": str,
    "context_chapters": list,
    "target_passage": str,
    "has_contradiction": bool,
    "contradiction_type": str,
    "evidence_span": str,
    "explanation": str,
}
LANGUAGES = {"en", "zh"}


def load_jsonl(path: str | Path) -> list[dict]:
    rows = []
    with open(path, encoding="utf-8") as fh:
        for line_no, line in enumerate(fh, 1):
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as exc:  # pragma: no cover - message path
                raise ValueError(f"{path}:{line_no}: invalid JSON ({exc})") from exc
    return rows


def write_jsonl(rows: Iterable[dict], path: str | Path) -> None:
    with open(path, "w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")


def validate(rows: list[dict]) -> list[str]:
    """Return a list of human-readable schema problems (empty list == valid)."""
    problems, seen = [], set()
    for row in rows:
        rid = row.get("id", "<missing id>")
        for field, typ in REQUIRED_FIELDS.items():
            if field not in row:
                problems.append(f"{rid}: missing field '{field}'")
            elif not isinstance(row[field], typ):
                problems.append(f"{rid}: field '{field}' should be {typ.__name__}")
        if rid in seen:
            problems.append(f"{rid}: duplicate id")
        seen.add(rid)
        if row.get("language") not in LANGUAGES:
            problems.append(f"{rid}: unknown language {row.get('language')!r}")
        if row.get("has_contradiction") is True:
            span = row.get("evidence_span", "")
            if not span or not any(span in ch for ch in row.get("context_chapters", [])):
                problems.append(f"{rid}: evidence_span must be a verbatim quote from context_chapters")
        elif row.get("has_contradiction") is False and row.get("contradiction_type") != "none":
            problems.append(f"{rid}: negative samples must use contradiction_type='none'")
    return problems


# --- long-context padding -------------------------------------------------
# Neutral, entity-free filler. It never mentions named characters, places or
# objects, so it cannot create or resolve a contradiction; it only stretches
# the distance between the evidence and the target passage.
_FILLER = {
    "en": [
        "The weeks passed without incident.",
        "Rain came and went over the rooftops.",
        "Market days were loud and ordinary.",
        "Letters arrived late, as they always did.",
        "Somewhere a dog barked at nothing in particular.",
        "The evenings grew a little shorter, then a little longer again.",
        "Nothing that happened that month would matter much later.",
        "Lamps were lit at dusk and put out before dawn.",
    ],
    "zh": [
        "日子一天天平静地过去。",
        "雨落了又停，屋檐下的水滴声断断续续。",
        "集市照旧热闹，吆喝声此起彼伏。",
        "远处偶尔传来几声犬吠。",
        "天色暗了，家家户户点起灯火。",
        "这段时日里发生的事，后来都没什么人记得。",
        "风从巷口吹过，卷起几片落叶。",
        "晨钟暮鼓，一切如常。",
    ],
}


def approx_tokens(text: str) -> int:
    """Cheap, tokenizer-free estimate: ~4 chars/token for Latin, ~1.5 chars/token for CJK."""
    cjk = sum(1 for ch in text if "\u4e00" <= ch <= "\u9fff")
    other = len(text) - cjk
    return int(cjk / 1.5 + other / 4) + 1


def pad_context(sample: dict, target_tokens: int, seed: int = 0) -> list[str]:
    """Insert neutral interlude chapters *between* the evidence chapters and the
    target passage until the context reaches ~target_tokens.

    target_tokens <= 0 returns the original chapters unchanged.
    """
    chapters = list(sample["context_chapters"])
    if target_tokens <= 0:
        return chapters
    lang = sample.get("language", "en")
    rng = random.Random(f"{sample['id']}:{seed}")
    filler = _FILLER.get(lang, _FILLER["en"])
    current = sum(approx_tokens(c) for c in chapters)
    interludes, n = [], 1
    while current < target_tokens:
        para = (" " if lang == "en" else "").join(rng.choice(filler) for _ in range(40))
        title = f"Interlude {n}" if lang == "en" else f"间章 {n}"
        block = f"{title}\n{para}"
        interludes.append(block)
        current += approx_tokens(block)
        n += 1
    return chapters + interludes
