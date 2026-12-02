"""Build longform-continuity-bench-v0 (JSONL + Parquet) from hand-written scenarios."""
import json, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from scenarios import EN, ZH

def build():
    rows = []
    for lang, scenarios in (("en", EN), ("zh", ZH)):
        for i, s in enumerate(scenarios, 1):
            pair = f"{lang}-{i:03d}"
            base = dict(language=lang, category=s["category"], context_chapters=list(s["chapters"]))
            rows.append(dict(id=f"{pair}-pos", pair_id=pair, **base,
                             target_passage=s["contradiction"], has_contradiction=True,
                             contradiction_type=s["ctype"], evidence_span=s["evidence"],
                             explanation=s["explanation"]))
            rows.append(dict(id=f"{pair}-neg", pair_id=pair, **base,
                             target_passage=s["consistent"], has_contradiction=False,
                             contradiction_type="none", evidence_span="",
                             explanation=("目标段落与前文设定一致，无矛盾。" if lang == "zh"
                                          else "The target passage is consistent with the established context.")))
    # sanity: evidence must be verbatim in context
    for r in rows:
        if r["has_contradiction"]:
            assert any(r["evidence_span"] in c for c in r["context_chapters"]), r["id"]
    return rows

if __name__ == "__main__":
    out = pathlib.Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    rows = build()
    with open(out / "test.jsonl", "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    try:
        import pyarrow as pa, pyarrow.parquet as pq
        pq.write_table(pa.Table.from_pylist(rows), out / "test.parquet")
    except ImportError:
        print("pyarrow missing; parquet skipped")
    print(len(rows), "rows ->", out)
