"""Prompt construction and robust parsing of model verdicts."""
from __future__ import annotations

import json
import re

SYSTEM_PROMPT = (
    "You are a meticulous continuity editor for long-form fiction. "
    "You compare a NEW PASSAGE against EARLIER CHAPTERS of the same book and decide whether the "
    "new passage contradicts established facts: character attributes or status, relationships, "
    "timeline, setting, world rules, objects, abilities, names, character voice or narrative point of view. "
    "Stylistic variation is fine; only flag genuine, unexplained contradictions. "
    "Reply with ONE JSON object and nothing else: "
    '{"has_contradiction": true|false, "contradiction_type": "<short label or none>", '
    '"evidence_span": "<verbatim quote from EARLIER CHAPTERS, or empty>", "reason": "<one sentence>"}'
)


def build_messages(sample: dict, chapters: list[str] | None = None) -> list[dict]:
    chapters = chapters if chapters is not None else sample["context_chapters"]
    context = "\n\n".join(chapters)
    lang_hint = "The book is written in Chinese; quote evidence in Chinese." if sample.get("language") == "zh" else ""
    user = (
        f"EARLIER CHAPTERS:\n<<<\n{context}\n>>>\n\n"
        f"NEW PASSAGE:\n<<<\n{sample['target_passage']}\n>>>\n\n"
        f"{lang_hint}\nDoes the NEW PASSAGE contradict the EARLIER CHAPTERS? Answer in JSON only."
    ).strip()
    return [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": user}]


_JSON_OBJ = re.compile(r"\{.*\}", re.DOTALL)
_TRUE_WORDS = re.compile(r"\b(true|yes)\b|有矛盾|存在矛盾", re.IGNORECASE)


def parse_verdict(text: str) -> dict:
    """Parse a model reply into a normalized verdict. Never raises."""
    verdict = {"has_contradiction": False, "contradiction_type": "none", "evidence_span": "", "parse_ok": False}
    if not text:
        return verdict
    # strip <think>...</think> blocks emitted by reasoning models
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL)
    match = _JSON_OBJ.search(text)
    if match:
        candidate = match.group(0)
        for attempt in (candidate, candidate[: candidate.rfind("}") + 1]):
            try:
                obj = json.loads(attempt)
            except json.JSONDecodeError:
                continue
            if isinstance(obj, dict):
                hc = obj.get("has_contradiction")
                if isinstance(hc, str):
                    hc = hc.strip().lower() in {"true", "yes", "1"}
                verdict.update(
                    has_contradiction=bool(hc),
                    contradiction_type=str(obj.get("contradiction_type") or "none"),
                    evidence_span=str(obj.get("evidence_span") or ""),
                    parse_ok=True,
                )
                return verdict
    verdict["has_contradiction"] = bool(_TRUE_WORDS.search(text))
    return verdict
