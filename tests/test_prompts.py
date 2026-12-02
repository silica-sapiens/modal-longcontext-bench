from lcbench.prompts import SYSTEM_PROMPT, build_messages, parse_verdict

SAMPLE = {"id": "x", "language": "zh", "context_chapters": ["第一章\n甲。", "第二章\n乙。"], "target_passage": "第三章\n丙。"}


def test_build_messages_structure():
    msgs = build_messages(SAMPLE)
    assert msgs[0] == {"role": "system", "content": SYSTEM_PROMPT}
    assert "第一章" in msgs[1]["content"] and "第三章" in msgs[1]["content"]
    assert "Chinese" in msgs[1]["content"]


def test_parse_clean_json():
    v = parse_verdict('{"has_contradiction": true, "contradiction_type": "timeline", "evidence_span": "abc"}')
    assert v == {"has_contradiction": True, "contradiction_type": "timeline", "evidence_span": "abc", "parse_ok": True}


def test_parse_json_wrapped_in_prose_and_think():
    raw = '<think>let me check {not json}</think>Sure! ```json\n{"has_contradiction": "false", "evidence_span": null}\n```'
    v = parse_verdict(raw)
    assert v["parse_ok"] and v["has_contradiction"] is False and v["evidence_span"] == ""


def test_parse_fallback_on_free_text():
    assert parse_verdict("Yes, there is a contradiction.")["has_contradiction"] is True
    assert parse_verdict("目标段落存在矛盾")["has_contradiction"] is True
    assert parse_verdict("No issues found.")["has_contradiction"] is False
    assert parse_verdict("")["parse_ok"] is False
