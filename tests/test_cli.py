import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(*args):
    return subprocess.run([sys.executable, "evaluator.py", *args], cwd=ROOT, capture_output=True, text=True)


def test_validate_only():
    r = run("--validate-only")
    assert r.returncode == 0 and "schema valid" in r.stdout


def test_baseline_json_report():
    r = run("--baseline", "oracle", "--json")
    assert r.returncode == 0
    assert json.loads(r.stdout)["overall"]["f1"] == 1.0


def test_predictions_file_roundtrip(tmp_path):
    rows = [json.loads(l) for l in (ROOT / "data" / "sample_bilingual_bench.jsonl").read_text(encoding="utf-8").splitlines()]
    pred = tmp_path / "p.jsonl"
    pred.write_text("\n".join(json.dumps({"id": r["id"], "has_contradiction": r["has_contradiction"],
                                          "evidence_span": r["evidence_span"]}, ensure_ascii=False) for r in rows), encoding="utf-8")
    r = run("--pred", str(pred))
    assert r.returncode == 0 and "overall" in r.stdout


def test_modal_app_is_syntactically_valid():
    compile((ROOT / "modal_app.py").read_text(encoding="utf-8"), "modal_app.py", "exec")


def test_modal_app_definition_imports_when_modal_installed():
    import importlib
    import pytest
    modal = pytest.importorskip("modal")
    mod = importlib.import_module("modal_app")
    assert mod.app.name == "silica-longcontext-bench"
    assert hasattr(mod, "ContinuityJudge")
