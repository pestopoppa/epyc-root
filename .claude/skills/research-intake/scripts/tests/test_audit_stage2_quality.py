"""stage2-quality/v1 mechanical acceptance fixtures (audit_4 fixture table, synthetic tmp_path runs)."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

SCRIPTS = Path(__file__).resolve().parents[1]
REPO = SCRIPTS.parents[3]
SPEC = importlib.util.spec_from_file_location("audit_stage2_quality", SCRIPTS / "audit_stage2_quality.py")
audit = importlib.util.module_from_spec(SPEC)
sys.modules.setdefault("audit_stage2_quality", audit)
SPEC.loader.exec_module(audit)

WORKER = "w1"


def sha(data: bytes | str) -> str:
    return hashlib.sha256(data.encode() if isinstance(data, str) else data).hexdigest()


def prose(tag: str, n: int) -> str:
    return "\n\n".join(
        f"The reviewer traced mechanism {tag}-{i} through section {i} of the source and compared its stated "
        f"effect against the current decode path, recording which assumption carries the result and which "
        f"measurement would falsify it for component {tag}{i} on both target devices." for i in range(n))


def source_text(tag: str, n: int = 40, extra: str = "") -> str:
    body = "\n".join(f"Section {i}. The {tag} method reorders cache block {i} and reports the effect of the "
                     f"reordering on decode quality for block group {i}." for i in range(n))
    return body + ("\n" + extra if extra else "")


class Run:
    def __init__(self, root: Path, worker: str = WORKER):
        self.root, self.worker = root, worker
        for d in ("meta", "text", "raw", "stage2", "receipts"):
            (root / d).mkdir(parents=True, exist_ok=True)
        self.manifest: list[dict] = []
        self.entries: list[dict] = []
        self.sections: dict[str, str] = {}
        self.output_extra: dict = {}
        self.dispatch = {"worker_id": worker, "attempt_id": "a1", "provider": "codex",
                         "requested_model": "gpt-6.1-sol", "requested_effort": "high", "max_turns": 70,
                         "argv": ["codex", "exec"], "cores": "28-31", "started_at": "2026-12-18T00:00:00Z",
                         "exit_code": 0, "finished_at": "2026-12-18T01:00:00Z", "stop_reason": "completed",
                         "resolved_model": "gpt-6.1-sol", "resolved_effort": "high"}
        self.write_inventory()

    def write_inventory(self):
        (self.root / "stack_capabilities.yaml").write_text(yaml.safe_dump({
            "schema_version": 1, "checked_at": "2026-12-18T00:00:00Z",
            "consumer_revisions": {"epyc_root": "abc1234", "epyc_orchestrator": "def5678"},
            "capabilities": [
                {"id": "text-serving", "modality": "text", "state": "supported", "consumer": "orchestrator",
                 "repo": "epyc_orchestrator", "path": "src/api/routes/chat.py", "symbol_or_config": "chat",
                 "source_sha256": "0" * 64, "evidence_path": None, "limits": [], "holds": [], "keywords": ["chat"]},
                {"id": "whisper-stt", "modality": "speech", "state": "supported", "consumer": "voice-turn",
                 "repo": "epyc_orchestrator", "path": "src/api/routes/voice.py", "symbol_or_config": "transcribe",
                 "source_sha256": "1" * 64, "evidence_path": None, "limits": [], "holds": [],
                 "keywords": ["whisper", "stt", "speech"]},
                {"id": "vision-chat", "modality": "vision", "state": "experimental", "consumer": "chat_vision",
                 "repo": "epyc_orchestrator", "path": "src/api/routes/vision.py", "symbol_or_config": "vision",
                 "source_sha256": "2" * 64, "evidence_path": None, "limits": [], "holds": [], "keywords": ["vision"]},
            ]}))

    def add(self, eid: str, *, category: str = "paper", content_bytes: int = 50_000, T: int = 0, F: int = 0,
            claims: int = 4, paras: int = 8, read_all: bool = True, text: str | None = None, meta: dict | None = None,
            entry: dict | None = None, manifest: dict | None = None, section: str | None = None):
        raw = f"<html><body>{eid} raw source</body></html>".encode()
        (self.root / "raw" / f"{eid}.html").write_bytes(raw)
        txt = text if text is not None else source_text(eid)
        (self.root / "text" / f"{eid}.txt").write_text(txt, encoding="utf-8")
        ident = audit.current_parser_identity() or ("vidya/html-sidecar/v1", "9" * 64)
        m = {"schema_version": 1, "entry_id": eid, "source_kind": "html", "source_category": category,
             "media_type": "text/html", "raw_sha256": sha(raw), "raw_bytes": len(raw), "content_bytes": content_bytes,
             "extracted_text_bytes": len(txt.encode()), "effective_url": f"https://example.org/{eid}",
             "source_url": f"https://example.org/{eid}", "arxiv_base": None, "arxiv_version": None,
             "version_resolution": "not_applicable", "parser_id": ident[0], "parser_sha256": ident[1],
             "parse_complete": True, "page_count": None,
             "article": {"title": eid, "authors": ["A. Author"], "license_signals": []},
             "raw_table_count": T, "data_table_count": T, "result_figure_count": F,
             "is_abstract_or_error_wrapper": False, "wrapper_reason": None, "links": [], "tables": [],
             "figures": [], "headings": [], "equations": []}
        m.update(meta or {})
        (self.root / "meta" / f"{eid}.json").write_text(json.dumps(m), encoding="utf-8")
        me = {"id": eid, "worker": self.worker, "source_type": category, "url": f"https://example.org/{eid}",
              "raw_path": f"raw/{eid}.html", "assigned_depth": "FULL"}
        me.update(manifest or {})
        self.manifest.append(me)
        if entry is not False:
            e = {"id": eid, "title": eid, "authors": ["A. Author"], "source_type": category,
                 "key_claims": [f"Claim {i}: the {eid} method reorders cache block {i} to cut misses." for i in range(claims)],
                 "read_depth": "FULL", "verification": "stage1-unverified", "relevance": "medium",
                 "verdict": "worth_investigating", "notes": "Read every section from the retained text.",
                 "claim_anchors": []}
            e.update(entry or {})
            self.entries.append(e)
        self.sections[eid] = section if section is not None else f"<!-- ENTRY: {eid} -->\n## {eid}\n\n" + prose(eid, paras)
        if read_all:
            audit.read_sources_batch(self.root / "text" / f"{eid}.txt", self.root / "receipts" / f"{self.worker}_reads.json",
                                     worker_id=self.worker, entry_id=eid, chunk_chars=2000, all_chunks=True)
        return self

    def seal(self, *, digests: bool = True):
        (self.root / "manifest.json").write_text(json.dumps(self.manifest, indent=1), encoding="utf-8")
        out = {"dive": self.worker, "entries": self.entries, "actionable_ledger": [], "reencounter_notes": [],
               "expansion_decisions": []}
        out.update(self.output_extra)
        (self.root / "stage2" / f"{self.worker}.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
        (self.root / "stage2" / f"{self.worker}.md").write_text("# Report\n\n" + "\n\n".join(self.sections.values()),
                                                                encoding="utf-8")
        d = dict(self.dispatch)
        if digests:
            d["output_json_sha256"] = sha((self.root / "stage2" / f"{self.worker}.json").read_bytes())
            d["output_md_sha256"] = sha((self.root / "stage2" / f"{self.worker}.md").read_bytes())
        (self.root / "receipts" / f"{self.worker}_dispatch.json").write_text(json.dumps(d), encoding="utf-8")
        return self

    def audit(self, **kw) -> dict:
        return audit.run_audit(self.root, **kw)

    def waiver_for(self, finding: dict, reason: str, *, evidence_file: str, expected: str) -> dict:
        p = self.root / evidence_file
        meta = self.root / "meta" / f"{finding['entry_id']}.json"
        src = json.loads(meta.read_text())["raw_sha256"] if meta.exists() else "a" * 64
        return {"issue_id": finding["issue_id"], "rule_id": finding["rule_id"], "entry_id": finding["entry_id"],
                "source_sha256": src, "scope": "exact deficit only", "reason_code": reason,
                "evidence": [{"path": evidence_file, "sha256": sha(p.read_bytes()), "locator": "L1", "expected": expected}],
                "excluded_claim_indices": [], "resolution_predicate": "evidence file contains expected text",
                "recheck_condition": "source digest or evidence digest changes"}


def rules(report: dict, *, unwaived: bool = True) -> set[str]:
    return {f["rule_id"] for f in report["findings"] if f["severity"] != "INFO" and not (unwaived and f["waived"])}


@pytest.fixture
def run(tmp_path):
    return Run(tmp_path / "run")


def test_clean_run_passes(run):
    rep = run.add("intake-1").seal().audit()
    assert rep["exit_code"] == 0, rep["findings"]
    assert rep["status"] == "PASS" and rep["policy_version"] == "stage2-quality/v1"


# Row 1: extractor identity unchanged by sidecar addition.
def test_extractor_identity_unchanged():
    rc = subprocess.run(["git", "-C", str(REPO), "diff", "--quiet", "HEAD", "--", "scripts/vidya/machine_anchor.py"],
                        check=False).returncode
    assert rc == 0, "machine_anchor.py extractor surface must not change"
    sys.path.insert(0, str(REPO / "scripts" / "vidya"))
    import machine_anchor
    html = b"<html><body><h1>T</h1><p>" + b"alpha beta gamma " * 60 + b"</p></body></html>"
    before = (machine_anchor.EXTRACTOR_ID, machine_anchor._extract_text(html, "text/html"))
    audit._load_html_sidecar()
    assert (machine_anchor.EXTRACTOR_ID, machine_anchor._extract_text(html, "text/html")) == before


# Row 2: links deep in the document are extracted with context (no 30% truncation).
def test_deep_links_extracted_without_truncation():
    mod = audit._load_html_sidecar()
    if mod is None:
        pytest.skip("html_sidecar.py (sibling lane) not present")
    filler = "<p>" + "context words for the paper body. " * 400 + "</p>"
    html = (f"<html><body>{filler}{filler}<p>Our code: <a href='https://github.com/own/gvr'>here</a></p>"
            f"{filler}<p><a href='https://github.com/own/tabletune'>TableTune</a></p>{filler}{filler}{filler}"
            f"<p><a href='https://github.com/own/uma'>repo</a></p>{filler}</body></html>").encode()
    meta = mod.extract_html_sidecar(html, "https://example.org/paper", entry_id="x")
    urls = " ".join(str(lk.get("url")) + str(lk.get("href")) for lk in meta["links"])
    for name in ("gvr", "tabletune", "uma"):
        assert f"github.com/own/{name}" in urls
    assert all(lk.get("context") for lk in meta["links"] if "github.com/own" in str(lk.get("url")))


# Row 3: baseline / org links are not own code; unknown links force resolution.
def test_relationship_resolution(run):
    links = [{"href": "https://github.com/base/rkv", "url": "https://github.com/base/rkv", "normalized_id": "github:base/rkv",
              "relationship": "baseline", "context": "R-KV baseline"},
             {"href": "https://github.com/magnitude", "url": "https://github.com/magnitude",
              "normalized_id": "github_org:magnitude", "relationship": "organization", "context": "JSON-LD org"}]
    run.add("intake-1", meta={"links": links}, entry={"notes": "No own code is released in this snapshot."}).seal()
    assert run.audit()["exit_code"] == 0
    links.append({"href": "https://github.com/x/needle", "url": "https://github.com/x/needle",
                  "normalized_id": "github:x/needle", "relationship": "unknown", "context": "benchmark"})
    (run.root / "meta" / "intake-1.json").write_text(json.dumps({**json.loads((run.root / "meta" / "intake-1.json").read_text()),
                                                                  "links": links}))
    rep = run.audit()
    assert rep["exit_code"] == 1 and {"NEG_ARTIFACT_CONTRADICTION", "EXPANSION_UNRESOLVED"} <= rules(rep)


# Row 4: depth floors.
@pytest.mark.parametrize("B,T,cmin", [(1_700_000, 35, 16), (1_900_000, 35, 16), (598_000, 14, 10), (941_000, 15, 10)])
def test_depth_floor_failures(run, B, T, cmin):
    b = audit.depth_budget({"content_bytes": B, "data_table_count": T, "result_figure_count": 0}, category="paper")
    assert b["claims_min"] == cmin
    if B == 1_900_000:
        assert (b["bytes_min"], b["words_min"]) == (5100, 765)
    rep = run.add("intake-1", content_bytes=B, T=T, claims=2,
                  entry={"claim_anchors": [{"claim_index": 0, "locator": "Abstract", "quote": "q"}]}).seal().audit()
    assert rep["exit_code"] == 1 and "DEPTH_CLAIMS_BELOW_MIN" in rules(rep)


def test_tier_cutoffs_and_repo_budgets():
    assert [audit.size_tier(x) for x in (100_000, 100_001, 500_001, 1_000_001)] == [0, 1, 2, 3]
    small = audit.depth_budget({"content_bytes": 20_000}, category="repo")
    big = audit.depth_budget({"content_bytes": 100_001}, category="repo")
    assert (small["claims_min"], small["bytes_min"], small["words_min"]) == (2, 800, 120)
    assert (big["claims_min"], big["bytes_min"], big["words_min"]) == (5, 1800, 270)
    assert audit.depth_budget({}, category="paper", light=True)["bytes_min"] == 300


# Row 5: overfull batch + summed report floor.
def test_overfull_batch_and_summed_prose(run):
    man = [{"id": f"p{i}", "worker": WORKER, "source_type": "paper"} for i in range(4)]
    man += [{"id": f"r{i}", "worker": WORKER, "source_type": "paper", "assigned_depth": "LIGHT", "reread_required": True}
            for i in range(3)]
    ff = audit.check_worker_contract(run.dispatch, man, phase="pre")
    assert {"BATCH_OVERFULL_PAPERS", "BATCH_OVERFULL_UNITS"} <= {f.rule_id for f in ff}
    budgets = [audit.depth_budget({"content_bytes": 300_000, "data_table_count": 5}, category="paper")] * 7
    eighteen = "\n".join(f"Line {i} summary of a source." for i in range(18))
    assert [f.rule_id for f in audit.check_worker_report_totals(WORKER, eighteen, budgets)] == ["REPORT_TOTAL_BELOW_SUM"]


# Row 6: false FULL.
@pytest.mark.parametrize("kind", ["skipped", "wrapper", "unread"])
def test_false_full(run, kind):
    kw = {}
    if kind == "skipped":
        kw["entry"] = {"notes": "HIGGS: did not read Section 5 and the results tables are unchecked."}
    elif kind == "wrapper":
        kw["meta"] = {"is_abstract_or_error_wrapper": True, "wrapper_reason": "arxiv_abstract"}
    else:
        kw["read_all"] = False
    rep = run.add("intake-1", **kw).seal().audit()
    want = {"skipped": "FALSE_FULL_SKIPPED", "wrapper": "FALSE_FULL_WRAPPER", "unread": "FALSE_FULL_UNREAD"}[kind]
    assert rep["exit_code"] == 1 and want in rules(rep)


def test_read_sources_batch_coverage(tmp_path):
    src = tmp_path / "s.txt"
    src.write_text("x" * 50_000)
    rc = tmp_path / "r.json"
    first = audit.read_sources_batch(src, rc, worker_id="w", entry_id="e", chunk_chars=99_999)
    assert len(first) == 1 and first[0]["end_char"] == 24_000
    cov, ff = audit.receipt_coverage(audit._strict_json(rc), "e", src)
    assert 0.47 < cov < 0.49 and not ff
    audit.read_sources_batch(src, rc, worker_id="w", entry_id="e", start_char=24_000, all_chunks=True)
    cov, ff = audit.receipt_coverage(audit._strict_json(rc), "e", src)
    assert cov == 1.0 and not ff
    data = audit._strict_json(rc)
    data["chunks"][0]["chunk_sha256"] = "0" * 64
    cov, ff = audit.receipt_coverage(data, "e", src)
    assert cov < 1.0 and [f.rule_id for f in ff] == ["READ_RECEIPT_FORGED"]
    src.write_text("y" * 50_000)
    cov, ff = audit.receipt_coverage(audit._strict_json(rc), "e", src)
    assert cov == 0.0 and {f.rule_id for f in ff} == {"READ_RECEIPT_STALE"}


# Row 7: negative-claim contradictions.
def test_negative_contradictions(run):
    own = [{"href": "https://github.com/own/repo", "url": "https://github.com/own/repo", "normalized_id": "github:own/repo",
            "relationship": "own", "context": "Code is available"}]
    run.add("intake-1", meta={"links": own}, entry={"notes": "There is no code release for this paper.",
                                                    "verdict": "not_applicable", "relevance": "low"})
    run.add("intake-2", text=source_text("intake-2", extra="Decode latency drops to 12.5 ms per token."),
            entry={"notes": "The paper reports no latency measurements.", "relevance": "low", "verdict": "not_applicable"})
    run.add("intake-3", category="repo", content_bytes=5000,
            meta={"article": {"title": "r", "authors": [], "license_signals": [
                {"channel": "license_file", "text": "MIT License", "url": "https://github.com/x/y/LICENSE"}]}},
            entry={"notes": "The repository ships with no license.", "relevance": "low", "verdict": "not_applicable"})
    run.dispatch["assigned_ids"] = None
    rep = run.seal().audit()
    got = {(f["rule_id"], f["entry_id"]) for f in rep["findings"] if not f["waived"]}
    assert {("NEG_ARTIFACT_CONTRADICTION", "intake-1"), ("NEG_METRIC_CONTRADICTION", "intake-2"),
            ("NEG_LICENSE_CONTRADICTION", "intake-3")} <= got
    assert rep["exit_code"] == 1


def test_license_unresolved_and_paper_scope_allowed(run):
    sig = [{"channel": "arxiv", "text": "CC BY 4.0", "url": ""}]
    run.add("intake-1", meta={"article": {"title": "t", "authors": ["A. Author"], "license_signals": sig}},
            entry={"notes": "The license is unresolved because the file could not be fetched. "
                            "There is no code license; CC BY covers the paper only."}).seal()
    assert "NEG_LICENSE_CONTRADICTION" not in rules(run.audit())


# Row 8: G4-hours vs A100 count -> scope_mismatch waiver -> exit 0.
def test_g4_hours_scope_mismatch_waiver(run):
    run.add("intake-1", text=source_text("intake-1", extra="Training used 8 A100 GPUs."),
            entry={"notes": "The paper gives no G4-hours estimate."}).seal()
    rep = run.audit()
    warn = [f for f in rep["findings"] if f["rule_id"] == "NEG_METRIC_CONTRADICTION"]
    assert rep["exit_code"] == 1 and len(warn) == 1 and warn[0]["severity"] == "WARN"
    (run.root / "evidence.txt").write_text("Training used 8 A100 GPUs. Device count only; no hour figure.\n")
    run.root.joinpath("waivers.json").write_text(json.dumps([run.waiver_for(
        warn[0], "scope_mismatch", evidence_file="evidence.txt", expected="Device count only")]))
    rep = run.audit()
    assert rep["exit_code"] == 0 and rep["status"] == "WARN_WITH_WAIVER"


# Row 9: capability contradiction.
def test_capability_contradiction(run):
    rep = run.add("intake-1", entry={"notes": "The stack has no speech or vision workloads to benefit."}).seal().audit()
    assert rep["exit_code"] == 1 and "NEG_CAPABILITY_CONTRADICTION" in rules(rep)


# Row 10: forbidden sole decline reasons / unsupported noise claims.
def test_build_cost_and_noise(run):
    run.add("intake-1", entry={"relevance": "high", "verdict": "not_applicable", "decline_reasons": ["cuda_only"],
                               "mechanism_outcomes": [{"mechanism": "fused topk", "outcome": "decline",
                                                       "target_consumer": "llama.cpp", "evidence": "CUDA kernel",
                                                       "reason_codes": ["cuda_only", "fp4_only"]}]})
    run.add("intake-2", entry={"notes": "The gain is below noise on our stack.", "relevance": "low"})
    rep = run.seal().audit()
    assert rep["exit_code"] == 1 and {"BUILD_COST_NOT_CONSTRAINT", "UNSUPPORTED_NOISE_CLAIM"} <= rules(rep)
    lone = audit.check_disposition_coverage({"id": "x", "relevance": "medium", "verdict": "not_applicable",
                                             "notes": "Declined: CUDA-only."}, "")
    assert {f.rule_id for f in lone} == {"DISPOSITION_COVERAGE_MISSING", "BUILD_COST_NOT_CONSTRAINT"}


# Row 11: Watch Your Norms covered mapping.
def test_covered_mapping_passes(run):
    rep = run.add("intake-1", entry={
        "relevance": "medium", "verdict": "not_applicable", "mechanism_outcomes": [
            {"mechanism": "norm-ratio monitor", "outcome": "covered", "target_consumer": "P1 norm monitor",
             "evidence": {"symbol": "norm_watch.check", "revision": "abc1234", "path": "src/norm_watch.py"}},
            {"mechanism": "full retraining recipe", "outcome": "decline", "target_consumer": "training lane",
             "evidence": "explicit narrow scope", "reason_codes": ["concrete_technical_nontransfer"]}]}).seal().audit()
    assert rep["exit_code"] == 0, rep["findings"]


# Row 12: unseen eligible own repo below the wave cap.
def _own_link(name="own/repo"):
    return [{"href": f"https://github.com/{name}", "url": f"https://github.com/{name}",
             "normalized_id": f"github:{name}", "relationship": "own", "context": "Our code"}]


@pytest.mark.parametrize("wave", [1, 2, 3])
def test_expansion_unresolved_below_cap(run, wave):
    run.add("intake-1", meta={"links": _own_link()})
    run.root.joinpath("session.json").write_text(json.dumps({"stage2b_max_waves": 4, "current_wave": wave}))
    rep = run.seal().audit()
    assert rep["exit_code"] == 1 and "EXPANSION_UNRESOLVED" in rules(rep)
    run.output_extra = {"expansion_decisions": [{"candidate": "https://github.com/own/repo", "from_entry": "intake-1",
                                                 "discovered_wave": wave, "relationship": "own", "decision": "expand",
                                                 "target_wave": wave + 1}]}
    assert run.seal().audit()["exit_code"] == 0
    run.output_extra["expansion_decisions"][0].update(decision="skip", skip_reason="wave_cap_reached",
                                                      predicate="p", expected="e", recheck_condition="r",
                                                      evidence_locator="session.json")
    assert "EXPANSION_SKIP_INVALID" in rules(run.seal().audit())


# Row 13: wave-4 residual -> WARN_WITH_WAIVER; no phantom wave 5.
def test_wave_cap_warn_with_waiver(run):
    run.add("intake-1", meta={"links": _own_link()})
    run.root.joinpath("session.json").write_text(json.dumps({"stage2b_max_waves": 4, "current_wave": 4}))
    row = {"candidate": "https://github.com/own/repo", "from_entry": "intake-1", "discovered_wave": 4,
           "relationship": "own", "decision": "skip", "skip_reason": "wave_cap_reached",
           "predicate": "session.current_wave", "expected": "4", "recheck_condition": "operator raises cap",
           "evidence_locator": "session.json:current_wave"}
    run.output_extra = {"expansion_decisions": [row]}
    rep = run.seal().audit()
    cap = [f for f in rep["findings"] if f["rule_id"] == "EXPANSION_WAVE_CAP"]
    assert rep["exit_code"] == 1 and cap and cap[0]["severity"] == "WARN"
    run.root.joinpath("waivers.json").write_text(json.dumps([run.waiver_for(
        cap[0], "wave_cap_reached", evidence_file="session.json", expected='"current_wave": 4')]))
    rep = run.audit()
    assert rep["exit_code"] == 0 and rep["status"] == "WARN_WITH_WAIVER"
    run.output_extra = {"expansion_decisions": [{**row, "decision": "expand", "target_wave": 5}]}
    assert "EXPANSION_DECISION_INVALID" in rules(run.seal().audit())


# Row 14: tier/effort/batch rejected before launch (CLI exit 1).
@pytest.mark.parametrize("model,effort,papers", [("sonnet", "medium", 1), ("gpt-6.1-terra", "high", 1),
                                                 ("haiku", "high", 1), ("gpt-6.1-sol", "low", 1),
                                                 ("opus", "medium", 3), ("gpt-6.1-sol", "high", 4)])
def test_prelaunch_rejections(tmp_path, model, effort, papers):
    man = [{"id": f"p{i}", "worker": WORKER, "source_type": "paper"} for i in range(papers)]
    (tmp_path / "m.json").write_text(json.dumps(man))
    (tmp_path / "d.json").write_text(json.dumps({"worker_id": WORKER, "provider": "codex", "requested_model": model,
                                                 "requested_effort": effort, "max_turns": 70}))
    assert audit.main(["--check-dispatch", str(tmp_path / "d.json"), "--manifest", str(tmp_path / "m.json")]) == 1


def test_prelaunch_accepts_and_normalizes(tmp_path):
    man = [{"id": "p0", "worker": WORKER, "source_type": "paper"}]
    for model, effort, turns, ok in (("claude-opus-5-5", "high", 70, True), ("opus", "high", 28, False),
                                     ("gpt-6.1-sol", "medium", None, True)):
        rec = {"worker_id": WORKER, "provider": "claude" if "opus" in model else "codex", "requested_model": model,
               "requested_effort": effort, "max_turns": turns}
        assert (not audit.check_worker_contract(rec, man, phase="pre")) is ok
    assert audit.normalize_model("claude-opus-5-5") == "opus"


# Row 15: worker execution failures -> exit 3 (and the launcher cannot mask them).
@pytest.mark.parametrize("patch", [{"exit_code": 1}, {"stop_reason": "max_turns"}, {"resolved_model": ""},
                                   {"exit_code": None}])
def test_worker_execution_failure_exit3(run, patch):
    run.add("intake-1")
    run.dispatch.update(patch)
    assert run.seal().audit()["exit_code"] == 3


def test_launcher_propagates_worker_failure(run, tmp_path):
    run.add("intake-1").seal()
    bindir = tmp_path / "bin"
    bindir.mkdir()
    (bindir / "codex").write_text("#!/usr/bin/env bash\necho partial output\nexit 7\n")
    (bindir / "codex").chmod(0o755)
    brief = tmp_path / "brief.txt"
    brief.write_text("do the dive")
    env = {**os.environ, "PATH": f"{bindir}:{os.environ['PATH']}", "STAGE2_PYTHON": sys.executable}
    r = subprocess.run(["bash", str(SCRIPTS / "run_stage2_template.sh"), "--provider", "codex", "--worker", WORKER,
                        "--model", "gpt-6.1-sol", "--effort", "high", "--cores", "28-31", "--brief", str(brief),
                        "--run-dir", str(run.root)], env=env, capture_output=True, text=True, check=False)
    assert r.returncode == 3, r.stdout + r.stderr
    assert "DONE w1 rc=7" in r.stdout
    rec = json.loads((run.root / "receipts" / f"{WORKER}_dispatch.json").read_text())
    assert rec["exit_code"] == 7 and rec["stop_reason"] == "error"
    r = subprocess.run(["bash", str(SCRIPTS / "run_stage2_template.sh"), "--provider", "codex", "--worker", WORKER,
                        "--model", "sonnet", "--effort", "low", "--cores", "28-31", "--brief", str(brief),
                        "--run-dir", str(run.root)], env=env, capture_output=True, text=True, check=False)
    assert r.returncode == 1 and "DONE" not in r.stdout


def test_launcher_syntax():
    path = SCRIPTS / "run_stage2_template.sh"
    assert os.access(path, os.X_OK)
    assert subprocess.run(["bash", "-n", str(path)], check=False).returncode == 0


def test_launcher_ignores_echoed_max_turns_on_clean_exit(run, tmp_path):
    run.add("intake-1").seal()
    bindir = tmp_path / "bin"
    bindir.mkdir()
    (bindir / "codex").write_text(
        "#!/usr/bin/env bash\n"
        "echo 'model: gpt-6.1-sol'\n"
        "echo 'reasoning effort: high'\n"
        "echo 'if res.get(\"subtype\") == \"error_max_turns\":'\n"
        "exit 0\n"
    )
    (bindir / "codex").chmod(0o755)
    brief = tmp_path / "brief.txt"
    brief.write_text("do the dive")
    env = {**os.environ, "PATH": f"{bindir}:{os.environ['PATH']}", "STAGE2_PYTHON": sys.executable}
    subprocess.run(
        ["bash", str(SCRIPTS / "run_stage2_template.sh"), "--provider", "codex", "--worker", WORKER,
         "--model", "gpt-6.1-sol", "--effort", "high", "--cores", "28-31", "--brief", str(brief),
         "--run-dir", str(run.root)],
        env=env, capture_output=True, text=True, check=False,
    )
    rec = json.loads((run.root / "receipts" / f"{WORKER}_dispatch.json").read_text())
    assert rec["exit_code"] == 0 and rec["stop_reason"] == "completed"


# Row 16: input failures -> exit 2.
@pytest.mark.parametrize("breakage", ["missing_json", "corrupt_json", "hash_mismatch", "unknown_tables",
                                      "missing_inventory", "missing_sidecar"])
def test_input_failures_exit2(run, breakage):
    run.add("intake-1", T=3).seal()
    if breakage == "missing_json":
        (run.root / "stage2" / f"{WORKER}.json").unlink()
    elif breakage == "corrupt_json":
        (run.root / "stage2" / f"{WORKER}.json").write_text("{not json")
    elif breakage == "hash_mismatch":
        (run.root / "raw" / "intake-1.html").write_bytes(b"tampered")
    elif breakage == "unknown_tables":
        p = run.root / "meta" / "intake-1.json"
        p.write_text(json.dumps({**json.loads(p.read_text()), "data_table_count": None}))
    elif breakage == "missing_inventory":
        (run.root / "stack_capabilities.yaml").unlink()
        rep = run.audit(inventory_path=run.root / "nope.yaml")
        assert rep["exit_code"] == 2
        return
    else:
        (run.root / "meta" / "intake-1.json").unlink()
    assert run.audit()["exit_code"] == 2


# Row 17: re-encounter freshness.
def _prior(tmp_path, anchors=2, raw=150_000, url="https://arxiv.org/abs/2608.17981v1"):
    p = tmp_path / "prior.yaml"
    p.write_text(yaml.safe_dump({"entries": [{"id": "intake-1260", "url": url, "read_depth": "PARTIAL",
                                              "claim_anchors": [{"quote": f"q{i}", "source_artifact": {
                                                  "byte_length": raw, "raw_sha256": "c" * 64,
                                                  "effective_url": url}} for i in range(anchors)]}]}))
    return p


@pytest.mark.parametrize("anchors,raw", [(9, 50_000), (2, 150_000)])
def test_mandatory_reread_marked_not_reread(run, tmp_path, anchors, raw):
    run.add("intake-1")
    run.add("intake-1260", entry=False, manifest={"assigned_depth": "LIGHT", "reencounter": True,
                                                  "url": "https://arxiv.org/abs/2608.17981v3"},
            meta={"arxiv_base": "2608.17981", "arxiv_version": 3 if anchors == 9 else 1,
                  "version_resolution": "resolved"},
            section="<!-- ENTRY: intake-1260 -->\n" + prose("re", 3), read_all=False)
    run.output_extra = {"reencounter_notes": [{"id": "intake-1260", "note": "Not re-read from the paper text; "
                                                                           "already integrated."}]}
    rep = run.seal().audit(prior_index_path=_prior(tmp_path, anchors, raw))
    assert rep["exit_code"] == 1 and "REREAD_MANDATORY_SKIPPED" in rules(rep)


def test_unresolved_arxiv_version_exit2(run):
    rep = run.add("intake-1", meta={"arxiv_base": "2612.21644", "version_resolution": "unresolved"}).seal().audit()
    assert rep["exit_code"] == 2 and "VERSION_UNRESOLVED" in rules(rep)


# Row 18: unanchorable but fully delivered PDF -> truthful FULL, no promotion.
def test_unanchored_pdf_full_read_without_promotion(run):
    run.add("intake-1", meta={"source_kind": "pdf", "media_type": "application/pdf"},
            manifest={"anchored": False}, entry={"verification": "stage1-unverified", "claim_anchors": []}).seal()
    assert run.audit()["exit_code"] == 0
    run.entries[0]["verification"] = "dive-verified"
    rep = run.seal().audit()
    assert rep["exit_code"] == 1 and "UNVERIFIED_PROMOTION" in rules(rep)


# Row 19: post-green tampering invalidates the receipt; require_stage2_quality reruns from inputs.
@pytest.mark.parametrize("tamper", ["output", "manifest", "waiver"])
def test_receipt_tampering_invalidates(run, tamper):
    run.add("intake-1").seal()
    rep = audit.require_stage2_quality(run.root)
    qr = run.root / "quality-report.json"
    bound = sha(qr.read_bytes())
    assert rep["exit_code"] == 0 and not audit.verify_quality_receipt(qr, bound)
    if tamper == "output":
        p = run.root / "stage2" / f"{WORKER}.json"
        p.write_text(p.read_text().replace("Claim 0", "Claim zero"))
        code = 3
    elif tamper == "manifest":
        run.manifest[0]["raw_sha256"] = "f" * 64
        (run.root / "manifest.json").write_text(json.dumps(run.manifest))
        code = 2
    else:
        (run.root / "waivers.json").write_text(json.dumps([{"issue_id": "bogus"}]))
        code = 1
    assert audit.verify_quality_receipt(qr, bound)
    with pytest.raises(audit.Stage2QualityError) as exc:
        audit.require_stage2_quality(run.root)
    assert exc.value.exit_code == code


def test_exit_precedence_and_hard_fail_unwaivable(run):
    run.add("intake-1", entry={"notes": "We did not read the appendix."})
    run.dispatch["exit_code"] = 2
    run.seal()
    assert run.audit()["exit_code"] == 3  # 3 beats 1
    (run.root / "meta" / "intake-1.json").write_text("{")
    assert run.audit()["exit_code"] == 2  # 2 beats 3 and 1
    run.dispatch["exit_code"] = 0
    run.add("intake-1", entry=False, read_all=False)
    run.entries[0]["notes"] = "We did not read the appendix."
    run.seal()
    rep = run.audit()
    ff = [f for f in rep["findings"] if f["rule_id"] == "FALSE_FULL_SKIPPED"][0]
    (run.root / "ev.txt").write_text("appendix is boilerplate\n")
    run.root.joinpath("waivers.json").write_text(json.dumps([run.waiver_for(
        ff, "scope_mismatch", evidence_file="ev.txt", expected="appendix")]))
    rep = run.audit()
    assert rep["exit_code"] == 1 and "WAIVER_UNWAIVABLE" in rules(rep) and "FALSE_FULL_SKIPPED" in rules(rep)
    assert "FALSE_FULL_SKIPPED" in audit.HARD_FAIL_RULES and not hasattr(audit, "IGNORE_QUALITY")


def test_authors_placeholder_and_table_reviews(run):
    tables = [{"id": "T1", "index": 1, "caption": "Results", "has_numeric_metrics": True, "units_seen": ["%"]}]
    rep = run.add("intake-1", T=1, meta={"tables": tables}, entry={"authors": ["Unknown"]}).seal().audit()
    assert {"AUTHORS_PLACEHOLDER", "TABLE_REVIEW_MISSING"} <= rules(rep)
    run.entries[0].update(authors=["A. Author"], table_reviews=[{"table_id": "T1", "conclusion": "supports claim 0",
                                                                 "changes_verdict": False, "linked_claims": [0]}])
    assert run.seal().audit()["exit_code"] == 0


def test_prose_stats_strip_quotes_code_tables_and_repeats():
    para = "This is a real reviewer sentence about the cache mechanism and its measured effect on decode."
    noisy = (f"{para}\n\n{para}\n\n> quoted source text that should not count at all here\n\n```\ncode block\n```\n\n"
             "| a | b |\n|---|---|\n| 1 | 2 |\n\n**Verdict:** TBD\n\n{\"k\": 1}")
    assert audit.prose_stats(noisy) == audit.prose_stats(para)


# validate_intake.py --stage2-run hook.
def test_validate_intake_stage2_run(run):
    run.add("intake-1").seal()
    cmd = [sys.executable, str(SCRIPTS / "validate_intake.py"), "--stage2-run", str(run.root)]
    ok = subprocess.run(cmd, capture_output=True, text=True, check=False)
    assert ok.returncode == 0, ok.stdout + ok.stderr
    run.entries[0]["notes"] = "Only read the abstract."
    run.seal()
    bad = subprocess.run(cmd, capture_output=True, text=True, check=False)
    assert bad.returncode == 1 and "FALSE_FULL_SKIPPED" in bad.stdout


def test_validate_intake_session_binding(run):
    spec = importlib.util.spec_from_file_location("validate_intake", SCRIPTS / "validate_intake.py")
    vi = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(vi)
    assert vi._stage2_quality_errors(session={"stage": 3}) == []  # legacy sessions untouched
    run.add("intake-1").seal()
    audit.require_stage2_quality(run.root)
    qr = run.root / "quality-report.json"
    session = {"stage2_run_dir": str(run.root), "stage2_quality_sha256": sha(qr.read_bytes())}
    assert vi._stage2_quality_errors(session=session) == []
    assert vi._stage2_quality_errors(session={**session, "stage2_quality_sha256": "0" * 64})
    shutil.copy(qr, run.root / "backup.json")
    p = run.root / "stage2" / f"{WORKER}.md"
    p.write_text(p.read_text() + "\n\nA late edit after the green receipt.\n")
    assert vi._stage2_quality_errors(session=session)


# v1.1: archived inventory snapshot decouples the receipt from the live stack_capabilities.yaml.
@pytest.mark.parametrize("tamper", [None, "snapshot", "manifest", "output_md"])
def test_receipt_inventory_snapshot(run, tamper):
    run.add("intake-1").seal()
    audit.require_stage2_quality(run.root)
    qr, snap = run.root / "quality-report.json", run.root / audit.INVENTORY_SNAPSHOT_NAME
    rep = json.loads(qr.read_text())
    assert snap.read_bytes() == (run.root / "stack_capabilities.yaml").read_bytes()
    assert rep["inputs"]["inventory_snapshot"] == audit.INVENTORY_SNAPSHOT_NAME
    assert rep["inputs"]["inventory_sha256"] == rep["input_digests"]["inventory"] == sha(snap.read_bytes())
    bound = sha(qr.read_bytes())
    live = run.root / "stack_capabilities.yaml"
    live.write_text(live.read_text().replace("experimental", "supported") + "# live edit\n")
    if tamper is None:
        assert audit.verify_quality_receipt(qr, bound) == []
        return
    if tamper == "snapshot":
        snap.write_text(snap.read_text() + "# tampered\n")
    elif tamper == "manifest":
        run.manifest[0]["raw_sha256"] = "f" * 64
        (run.root / "manifest.json").write_text(json.dumps(run.manifest))
    else:
        p = run.root / "stage2" / f"{WORKER}.md"
        p.write_text(p.read_text() + "\n\nA late edit.\n")
    errs = audit.verify_quality_receipt(qr, bound)
    assert errs
    if tamper == "snapshot":
        assert "stage2 quality inventory snapshot tampered" in errs


def test_legacy_receipt_without_snapshot_uses_recorded_inventory(run):
    run.add("intake-1").seal()
    rep = audit.run_audit(run.root)
    qr = run.root / "quality-report.json"
    audit._write_report(rep, qr)
    assert "inventory_snapshot" not in rep["inputs"]
    assert audit.verify_quality_receipt(qr, sha(qr.read_bytes())) == []
    live = run.root / "stack_capabilities.yaml"
    live.write_text(live.read_text() + "# drift\n")
    assert audit.verify_quality_receipt(qr, sha(qr.read_bytes()))  # legacy stays bound to live bytes


def _cap_inventory(tmp_path, *, mode=None):
    src = tmp_path / "repo" / "src" / "chat.py"
    src.parent.mkdir(parents=True)
    src.write_text("def chat_handler():\n    return 1\n")
    cap = {"id": "text-serving", "modality": "text", "state": "supported", "repo": "fake",
           "path": "src/chat.py", "symbol_or_config": "chat_handler", "source_sha256": sha(src.read_bytes())}
    if mode:
        cap["check_mode"] = mode
    return src, cap


@pytest.mark.parametrize("mode,strict,edit,expect", [
    ("symbol", False, "append", set()),
    (None, False, "append", set()),
    ("symbol", False, "drop_symbol", {"CAPABILITY_SYMBOL_MISSING"}),
    ("symbol", True, "append", {"CAPABILITY_HASH_DRIFT"}),
    ("hash", False, "append", {"CAPABILITY_HASH_DRIFT"}),
])
def test_capability_symbol_vs_hash_mode(run, tmp_path, mode, strict, edit, expect):
    src, cap = _cap_inventory(tmp_path, mode=mode)
    inv = yaml.safe_load((run.root / "stack_capabilities.yaml").read_text())
    inv["capabilities"] = [cap]
    (run.root / "stack_capabilities.yaml").write_text(yaml.safe_dump(inv))
    run.add("intake-1").seal()
    if edit == "append":
        src.write_text(src.read_text() + "# refactor\n")
    else:
        src.write_text("def renamed():\n    return 1\n")
    _, ff = audit.load_and_verify_inputs(run.root, verify_capability_hashes=True,
                                         strict_capability_hashes=strict, repo_roots={"fake": tmp_path / "repo"})
    got = {f.rule_id for f in ff if f.rule_id.startswith("CAPABILITY_")}
    assert got == expect
    assert all(f.exit_class == 2 for f in ff if f.rule_id in expect)


# run_sc76_audit.py: claim-grouped sharding and strict merge exit codes.
SC76 = SCRIPTS / "run_sc76_audit.py"


def _sc76(*argv):
    return subprocess.run([sys.executable, str(SC76), *map(str, argv)], capture_output=True, text=True, check=False)


def _sc76_rows():
    rows = []
    for e in range(4):
        for c in range(3):
            for q in range(3):  # sibling quotes of one claim arrive as separate rows
                rows.append({"entry": f"intake-{e}", "claim_index": c, "claim": f"claim {e}.{c}",
                             "quotes": [f"quote {e}.{c}.{q}"]})
    return rows


def test_sc76_prepare_keeps_sibling_quotes_in_one_shard(tmp_path):
    inp = tmp_path / "in.json"
    inp.write_text(json.dumps(_sc76_rows()))
    out = tmp_path / "sc76"
    r = _sc76("--input", inp, "--out-dir", out, "--shards", 3, "--prepare-only")
    assert r.returncode == 0, r.stderr
    owner: dict = {}
    for i in range(3):
        for g in json.loads((out / f"shard_{i}.json").read_text()):
            k = (g["entry"], g["claim_index"])
            assert k not in owner
            owner[k] = i
            assert len(g["quotes"]) == 3
    assert len(owner) == 12 and (out / "prompt.txt").is_file() and (out / "manifest_groups.json").is_file()
    assert not (out / "shard_3.json").exists()


@pytest.mark.parametrize("case,code", [("ok", 0), ("not_entailed", 1), ("missing", 1), ("duplicate", 1),
                                       ("bad_verdict", 1), ("malformed", 2)])
def test_sc76_merge_exit_codes(tmp_path, case, code):
    inp = tmp_path / "in.json"
    inp.write_text(json.dumps(_sc76_rows()))
    out = tmp_path / "sc76"
    assert _sc76("--input", inp, "--out-dir", out, "--shards", 3, "--prepare-only").returncode == 0
    for i in range(3):
        res = [{"entry": g["entry"], "claim_index": g["claim_index"], "verdict": "entailed", "reason": "r"}
               for g in json.loads((out / f"shard_{i}.json").read_text())]
        if i == 0 and case == "not_entailed":
            res[0]["verdict"] = "not_entailed"
        if i == 0 and case == "missing":
            res.pop()
        if i == 0 and case == "duplicate":
            res.append(dict(res[0]))
        if i == 0 and case == "bad_verdict":
            res[0]["verdict"] = "yes"
        (out / f"result_{i}.json").write_text("{not json" if (i == 1 and case == "malformed") else json.dumps(res))
    r = _sc76("--out-dir", out, "--merge-only")
    assert r.returncode == code, r.stdout + r.stderr
    if code != 2:
        s = json.loads((out / "sc76_audit_summary.json").read_text())
        assert s["total"] == 12 and s["grouped_by"] == ["entry", "claim_index"]
        assert (s["counts"]["not_entailed"] == 1) == (case == "not_entailed")


def test_sc76_malformed_input_exit2(tmp_path):
    bad = tmp_path / "in.json"
    bad.write_text("[{\"entry\": \"x\", \"claim_index\": \"one\", \"claim\": \"c\", \"quotes\": [\"q\"]}]")
    assert _sc76("--input", bad, "--out-dir", tmp_path / "o", "--prepare-only").returncode == 2
    bad.write_text("not json")
    assert _sc76("--input", bad, "--out-dir", tmp_path / "o", "--prepare-only").returncode == 2
    assert _sc76("--out-dir", tmp_path / "o").returncode == 2  # no input source
    assert _sc76("--input", tmp_path / "missing.json", "--out-dir", tmp_path / "o").returncode == 2


def test_sc76_ids_range():
    sc = importlib.util.spec_from_file_location("run_sc76_audit", SC76)
    mod = importlib.util.module_from_spec(sc)
    sc.loader.exec_module(mod)
    assert mod.parse_ids("intake-4279..intake-4281,intake-9") == ["intake-4279", "intake-4280", "intake-4281", "intake-9"]


def test_validate_intake_sc76_session_hook(tmp_path):
    spec = importlib.util.spec_from_file_location("validate_intake", SCRIPTS / "validate_intake.py")
    vi = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(vi)
    assert vi._sc76_audit_errors({"stage": 3}) == []  # legacy sessions untouched
    summ = {"schema_version": 1, "grouped_by": ["entry", "claim_index"], "total": 3,
            "counts": {"entailed": 2, "partial_ok": 1, "not_entailed": 0}, "missing_keys": [],
            "results": [{}, {}, {}]}
    p = tmp_path / "sc76_audit_summary.json"

    def bind(s):
        p.write_text(json.dumps(s))
        return {"sc76_audit_summary": str(p), "sc76_audit_sha256": sha(p.read_bytes())}

    assert vi._sc76_audit_errors(bind(summ)) == []
    rel_session = {"sc76_audit_summary": p.name, "sc76_audit_sha256": sha(p.read_bytes())}
    assert vi._sc76_audit_errors(rel_session, tmp_path / "session.json") == []
    assert vi._sc76_audit_errors({**bind(summ), "sc76_audit_sha256": "0" * 64})
    assert vi._sc76_audit_errors(bind({**summ, "counts": {"entailed": 2, "partial_ok": 0, "not_entailed": 1}}))
    assert vi._sc76_audit_errors(bind({**summ, "grouped_by": ["entry"]}))
    assert vi._sc76_audit_errors(bind({**summ, "missing_keys": [["a", 1]]}))
