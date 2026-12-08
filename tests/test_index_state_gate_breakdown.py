"""Radar honesty: per-node open-box gate buckets, effective_readiness, and cross-handoff `box_gate` edges."""
import json
import sys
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
