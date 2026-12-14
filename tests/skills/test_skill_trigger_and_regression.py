"""Tests for scripts/eval skill-trigger scorer and failure-trace promotion."""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "eval"))
import promote_failure_trace as pft
import skill_trigger_eval as ste

CSV = ROOT / "data" / "eval" / "skill_trigger_research_intake.csv"


def _tu(name, inp):
    return json.dumps({"type": "assistant", "message": {"content": [
        {"type": "text", "text": "x"}, {"type": "tool_use", "id": "t", "name": name, "input": inp}]}})


def test_parse_skill_and_read_fallback():
    assert ste.invoked_skills([_tu("Skill", {"skill": "research-intake"})]) == {"research-intake"}
    assert ste.invoked_skills([_tu("Read", {"file_path": "/a/.claude/skills/kb-search/SKILL.md"})]) == {"kb-search"}
    assert ste.invoked_skills([_tu("Read", {"file_path": "/a/b.py"}), "garbage", "{}"]) == set()


def test_csv_schema_and_balance():
    rows = ste.load_cases(CSV)
    assert len(rows) >= 16
    for c in ste.CATEGORIES:
        assert sum(r["category"] == c for r in rows) >= 4
    assert all(r["should_trigger"] == (r["category"] != "negative") for r in rows)
    assert len({r["id"] for r in rows}) == len(rows)


def test_score_math():
    cases = [
        {"id": "a", "skill": "s", "category": "explicit", "should_trigger": True},
        {"id": "b", "skill": "s", "category": "explicit", "should_trigger": True},
        {"id": "c", "skill": "s", "category": "negative", "should_trigger": False},
        {"id": "d", "skill": "s", "category": "negative", "should_trigger": False},
        {"id": "e", "skill": "s", "category": "negative", "should_trigger": False},
    ]
    r = ste.score(cases, {"a": {"s"}, "b": set(), "c": {"s"}, "d": set()})
    o = r["overall"]
    assert (o["tp"], o["fn"], o["fp"], o["tn"]) == (1, 1, 1, 1)
    assert o["precision"] == 0.5 and o["recall"] == 0.5 and o["fp_rate"] == 0.5 and o["fn_rate"] == 0.5
    assert r["missing_traces"] == ["e"]
    assert r["by_category"]["implicit"]["precision"] is None


def test_cli_end_to_end(tmp_path, capsys):
    rows = ste.load_cases(CSV)
    for r in rows:
        (tmp_path / f"{r['id']}.jsonl").write_text(
            _tu("Skill", {"skill": "research-intake"}) + "\n" if r["should_trigger"] else _tu("Bash", {}) + "\n")
    assert ste.main(["--cases", str(CSV), "--traces", str(tmp_path)]) == 0
    o = json.loads(capsys.readouterr().out)["overall"]
    assert o["fp"] == 0 and o["fn"] == 0 and o["precision"] == 1.0 and o["recall"] == 1.0


def test_promotion_deterministic_idempotent(tmp_path):
    a = tmp_path / "a.jsonl"
    a.write_text(_tu("Bash", {"command": "ls", "a": 1}) + "\n\n")
    b = tmp_path / "b.jsonl"  # same content, different key order/whitespace
    b.write_text(json.dumps(json.loads(_tu("Bash", {"command": "ls", "a": 1})), indent=0) .replace("\n", " ") + "\n")
    assert pft.trace_sha(a.read_text()) == pft.trace_sha(b.read_text())
    out = tmp_path / "reg.csv"
    argv = [str(a), str(b), "--out", str(out), "--skill", "research-intake", "--expected", "trigger"]
    assert pft.main(argv) == 0
    first = out.read_text()
    assert pft.main(argv) == 0
    assert out.read_text() == first
    got = list(csv.DictReader(out.open()))
    assert len(got) == 1 and got[0]["observed"] == "none" and got[0]["expected"] == "trigger"
    assert list(got[0]) == pft.COLUMNS


KO_CSV = ROOT / "data" / "eval" / "skill_trigger_kernel_optimize.csv"


def test_kernel_optimize_csv_schema_and_balance():
    with KO_CSV.open(newline="") as f:
        assert next(csv.reader(f)) == ste.COLUMNS
    rows = ste.load_cases(KO_CSV)
    assert len(rows) == 18
    assert {r["skill"] for r in rows} == {"kernel-optimize"}
    for c in ste.CATEGORIES:
        assert sum(r["category"] == c for r in rows) >= 4
    assert all(r["should_trigger"] == (r["category"] != "negative") for r in rows)
    assert len({r["id"] for r in rows}) == len(rows)


def _write_traces(d, rows, skip=(), bad=()):
    for r in rows:
        if r["id"] in skip:
            continue
        body = _tu("Skill", {"skill": "kernel-optimize"}) if r["should_trigger"] else _tu("Bash", {})
        if r["id"] in bad:
            body += "\n{not json"
        (d / f"{r['id']}.jsonl").write_text(body + "\n")


def test_strict_traces_pass_and_default_lenient(tmp_path, capsys):
    rows = ste.load_cases(KO_CSV)
    _write_traces(tmp_path, rows, skip={"e1"})
    argv = ["--cases", str(KO_CSV), "--traces", str(tmp_path)]
    assert ste.main(argv) == 0
    assert json.loads(capsys.readouterr().out)["missing_count"] == 1
    (tmp_path / "e1.jsonl").write_text(_tu("Skill", {"skill": "kernel-optimize"}) + "\n")
    assert ste.main([*argv, "--strict-traces"]) == 0


def test_strict_traces_fails_closed(tmp_path, capsys):
    rows = ste.load_cases(KO_CSV)
    _write_traces(tmp_path, rows, skip={"e1", "n1"}, bad={"i2"})
    assert ste.main(["--cases", str(KO_CSV), "--traces", str(tmp_path), "--strict-traces"]) == 2
    cap = capsys.readouterr()
    res = json.loads(cap.out)
    assert res["missing_traces"] == ["e1", "n1"] and res["missing_count"] == 2
    assert res["malformed_traces"] == ["i2"] and res["malformed_count"] == 1
    assert "missing=2 malformed=1" in cap.err
