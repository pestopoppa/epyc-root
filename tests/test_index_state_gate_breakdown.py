"""Radar honesty: per-node open-box gate buckets, effective_readiness, and cross-handoff `box_gate` edges."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "handoffs"))
import index_state as I


def _rec(**kw):
    return {"id": None, "state": "open", "gate": [], "gate_open": False, "class": "non-inference", **kw}


def _nodes(*ids):
    return [{"id": i, "handoff": f"{i}.md", "open": 1} for i in ids]


class BoxGateEdges(unittest.TestCase):
    def test_open_box_gate_across_handoffs_draws_dependent_to_blocker(self):
        records = {("A.md", 1): _rec(gate=["B-BOX"], gate_open=True), ("B.md", 1): _rec(id="B-BOX")}
        self.assertEqual(I.box_gate_edges(_nodes("A", "B"), records, []),
                         [{"from": "A", "to": "B", "kind": "box_gate"}])

    def test_existing_dep_edge_resolved_gate_and_self_gate_add_nothing(self):
        records = {("A.md", 1): _rec(gate=["B-BOX"], gate_open=True), ("B.md", 1): _rec(id="B-BOX")}
        dep = [{"from": "A", "to": "B", "kind": "dep"}]
        self.assertEqual(I.box_gate_edges(_nodes("A", "B"), records, dep), [])
        resolved = {("A.md", 1): _rec(gate=["B-BOX"]), ("B.md", 1): _rec(id="B-BOX")}
        self.assertEqual(I.box_gate_edges(_nodes("A", "B"), resolved, []), [])
        own = {("A.md", 1): _rec(gate=["A-BOX"], gate_open=True), ("A.md", 2): _rec(id="A-BOX")}
        self.assertEqual(I.box_gate_edges(_nodes("A"), own, []), [])

    def test_a_ref_edge_does_not_suppress_the_gate_edge_and_row_refs_count(self):
        records = {("A.md", 1): _rec(gate=["B"], gate_open=True)}
        ref = [{"from": "A", "to": "B", "kind": "ref"}]
        self.assertEqual(len(I.box_gate_edges(_nodes("A", "B"), records, ref)), 1)


class Buckets(unittest.TestCase):
    def test_priority_order(self):
        cases = [
            ("write the parser", {}, None, "actionable"),
            ("[inference] run it", {"class": "inference"}, None, "inference_gated"),
            ("needs the MI210 for this", {}, None, "inference_gated"),
            ("24h soak of the daemon", {}, None, "inference_gated"),
            ("run the fit on Colab", {"class": "inference"}, None, "operator_gated"),
            ("awaiting operator sign-off", {}, None, "operator_gated"),
            ("anything", {}, "operator", "operator_gated"),
            ("[inference] Colab run", {"gate_open": True}, None, "dep_blocked"),
            ("anything", {"holds": ["H1"]}, None, "dep_blocked"),
            ("[parked] later", {}, None, "dep_blocked"),
            ("tune the blocked GEMM kernel", {}, None, "actionable"),
        ]
        for text, rec, refused, want in cases:
            with self.subTest(text=text, rec=rec):
                self.assertEqual(I.gate_bucket(text, _rec(**rec), refused), want)

    def test_effective_readiness(self):
        def er(a, i, o, d, **kw):
            node = {"open": a + i + o + d, "gate_breakdown": dict(zip(I.GATE_BUCKETS, (a, i, o, d))), **kw}
            return I.effective_readiness(node)
        self.assertEqual(er(1, 5, 5, 5), "actionable")
        self.assertEqual(er(0, 1, 5, 5), "inference_only")
        self.assertEqual(er(0, 0, 1, 5), "operator_gated")
        self.assertEqual(er(0, 0, 0, 5), "blocked")
        self.assertEqual(er(3, 0, 0, 0, blocked_by=["X"]), "blocked")
        self.assertEqual(er(0, 0, 0, 0), "clear")


class Precision(unittest.TestCase):
    def check(self, want, *texts):
        for text in texts:
            with self.subTest(text=text):
                self.assertEqual(I.gate_bucket(text, _rec()), want)

    def test_built_or_inference_class_boxes_are_inference_gated(self):
        self.check("inference_gated",
                   "- [ ] score it\n  · class: inference",
                   "- [ ] [non-inference] x\n  BUILD DONE, box stays OPEN (live 5-episode slice pending)",
                   "- [ ] x\n  Checkpoint #49 partial — box stays [ ] OPEN pending live :8074 inference run")

    def test_operator_and_dependency_waits(self):
        self.check("operator_gated", "- [ ] x\n  needs the operator\n  decision", "- [ ] run the ratify script")
        self.check("dep_blocked", "- [ ] x\n  stays `[ ]` OPEN pending `EV-11a`", "- [ ] x; soak-window not elapsed")

    def test_unbuilt_non_inference_work_stays_actionable(self):
        self.check("actionable", "- [ ] [non-inference] add the flag for the live stack. Blocker: none",
                   "- [ ] zero-inference screen of wall-hr logs", "- [ ] port merged upstream PR #32366",
                   "- [ ] x\n  Checkpoint #1 partial — box stays `[ ]` OPEN until merged; `epyc-inference-research` abc")

    def test_explicit_gates_beat_the_non_inference_label(self):
        self.check("dep_blocked",
                   "- [ ] **EXL3-4** Build the gfx90a MFMA path after EXL3-3 correctness. · class: non-inference",
                   "- [ ] **TOC-CMP-10** substrate replacement - gated on delegation-positive re-test")
        self.check("inference_gated",
                   "- [ ] **KVU-5** [non-inference] preemption\n  2026-12-07 (PARTIAL — primitives landed; stays `[ ]`\n"
                   "  pending live runtime wiring)",
                   "- [ ] build the gfx90a MFMA harness · class: non-inference")
        self.check("operator_gated",
                   "- [ ] **HSF-2** [non-inference] Add `--metrics` to argv in the next stack-change package.")

    def test_unbuilt_bench_runner_check_stays_actionable(self):
        self.check("actionable",
                   "- [ ] **KVU-16h-runner** [non-inference] bench runners give `n_max: 0` arms their own server\n"
                   "  launch, with a check that refuses it. Parent stays open: remaining cross-runner inventory.",
                   "- [ ] [non-inference] code-only build of the profile store client")

    def test_operator_waits_from_freshness_audit(self):
        self.check("operator_gated",
                   "- [ ] **LOOP-93** Re-enable the workflow (operator click)",
                   "- [ ] **WEB-2** configure GitHub Pages and connect the GoDaddy domain",
                   "- [ ] **D-RI-CONTAIN-T3** needs a host-side delegation (operator/host change)",
                   "- [ ] **LOOP-7** get owner confirmations",
                   "- [ ] **GRANT-UNFILED-SUCCESSORS** need owner successors and need cancel confirmation")

    def test_live_waits_from_freshness_audit(self):
        self.check("inference_gated",
                   "- [ ] **D-f1** Verify the lease under the live 6-worker API once the API is back up",
                   "- [ ] **UTM-V6** Run a complete memory evaluation matrix with repeated end-to-end seeds",
                   "- [ ] **UTM-V7** Checklist filed; deterministic checks and unit tests; store_not_found "
                   "once a profile store exists",
                   "- [ ] **LOOP-52** Done when queue_status.py shows at least 2 runnable READY rows")

    def test_notes_after_a_blank_line_are_read_and_the_next_box_is_not(self):
        lines = ["- [ ] a", "", "  · class: inference", "- [ ] b ratify script"]
        self.assertEqual(I.box_text(lines, 0), "- [ ] a\n  · class: inference")

    def test_breakdown_sums_to_open(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "A.md"
            path.write_text("- [ ] a\n\n  · class: inference\n- [ ] b\n", encoding="utf-8")
            node = {"id": "A", "handoff": "A.md", "open": 2}
            I.derive_gate_breakdown([node], {"handoffs": {}}, {}, {"A.md": path})
        self.assertEqual(node["gate_breakdown"], dict(zip(I.GATE_BUCKETS, (1, 1, 0, 0))))
        self.assertEqual(sum(node["gate_breakdown"].values()), node["open"])


class LiveTree(unittest.TestCase):
    def test_buckets_sum_to_open_on_every_node(self):
        graph = json.loads(json.dumps(I.build_graph(I.collect())))
        self.assertTrue(graph["nodes"])
        for n in graph["nodes"]:
            with self.subTest(node=n["id"]):
                self.assertEqual(sum(n["gate_breakdown"].values()), n["open"])
                self.assertEqual(n["actionable_open"], n["gate_breakdown"]["actionable"])
                self.assertIn(n["effective_readiness"], graph["effective_readiness_values"])


if __name__ == "__main__":
    unittest.main()
