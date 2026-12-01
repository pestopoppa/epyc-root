"""Graph `open` must equal the file's unticked task boxes, guarded checklists included."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "handoffs"))
import index_state as s

RTG18 = """# Audit
## Update Checklist For Any Model-Stack Change
> **THESE BOXES ARE UNCHECKED BY DESIGN — DO NOT DISPATCH OR FLIP THEM.**
> This is a **reusable per-change runbook**, not a task list. Every `- [ ]` below is a step.

- [ ] Identify the change
- [ ] Update inputs:
  - nested detail
- [ ] Compile priors.
- [x] done step
"""

def test_guarded_boxes_count_as_open(tmp_path):
    p = tmp_path / "h.md"
    p.write_text(RTG18)
    b = s.scan_handoff(p)
    unticked = b["open"] + b["guarded"] + b["blocked"]
    assert unticked == 3 and b["closed"] == 1

def test_node_open_includes_guarded(tmp_path):
    """RTG-18 regression through build_graph itself (the old test only did arithmetic on a literal)."""
    p = tmp_path / "h.md"
    p.write_text(RTG18)
    st = s.scan_handoff(p)
    st.update(last_advanced="2026-11-10", state="active")
    row = {"id": "RTG-18", "index": "routing-and-orchestration-index.md", "track": "t", "handoff": "h.md",
           "next_action": "n", "deps": "", "deps_raw": ""}
    g = s.build_graph({"rows": {"RTG-18": row}, "handoffs": {"h.md": st}})
    node = next(n for n in g["nodes"] if n["id"] == "RTG-18")
    assert node["open"] == 3, node            # every unticked box, guarded included
    assert node["dispatchable"] == st["open"]
    assert node["dispatchable"] == 0 and node["guarded"] == 3  # the exact RTG-18 shape: open must not read 0


def test_unified_tick_counts_closed_and_frozen_bucket(tmp_path):
    """Unified tick suffix is a closed box; a frozen box is its own bucket (handoff standard Stage B)."""
    p = tmp_path / "h.md"
    p.write_text("# H\n\n- [x] **A-1** measure ✅ 2026-11-19 [belief: clm_u1] KEEP +3.1% decode\n- [ ] **A-2** next thing to do\n"
                 "- [ ] **A-3** later thing\n      · ❄ frozen until: OP-1\n"
                 "- [ ] **A-4** parent\n      · roll-up: children carry the work\n")
    b = s.scan_handoff(p)
    assert b["closed"] == 1 and b.get("frozen") == 1 and b["open"] + b["blocked"] + b["guarded"] == 1
    assert s.prune_signal(p, dict(b, open=0, blocked=0, guarded=0))["blocker"] == "frozen-tasks"


def test_rtg18_twelve_guarded_boxes_and_folded_track_open_counts(tmp_path):
    """Exact RTG-18 12-box guarded checklist + folded track-gated handoff must never report open=0."""
    steps = "\n".join(f"- [ ] Step {i}: execute checklist action" for i in range(1, 13))
    doc = (
        "# Model Stack Audit\n\n"
        "## Track: stack-change-checklist\n"
        "<!-- gate: none -->\n\n"
        "### Update Checklist For Any Model-Stack Change\n"
        "> **THESE BOXES ARE UNCHECKED BY DESIGN — DO NOT DISPATCH OR FLIP THEM.**\n"
        "> This is a **reusable per-change runbook**, not a task list. Every `- [ ]` below is a step.\n\n"
        f"{steps}\n"
        "  - nested detail line\n"
        "- [x] Initial baseline compiled\n"
    )
    p = tmp_path / "rtg18.md"
    p.write_text(doc)
    st = s.scan_handoff(p)
    st.update(last_advanced="2026-11-02", state="active")
    assert st["guarded"] == 12 and st["open"] == 0 and st["closed"] == 1
    row = {
        "id": "RTG-18",
        "index": "routing-and-optimization-index.md",
        "track": "stack-change-checklist",
        "handoff": "rtg18.md",
        "next_action": "n",
        "deps": [],
        "deps_raw": "",
    }
    g = s.build_graph({"rows": {"RTG-18": row}, "handoffs": {"rtg18.md": st}})
    node = next(n for n in g["nodes"] if n["id"] == "RTG-18")
    assert node["open"] == 12
    assert node["guarded"] == 12
    assert node["dispatchable"] == 0
    assert node["closed"] == 1
    assert node["tracks"][0]["name"] == "stack-change-checklist"
    assert node["tracks"][0]["open"] == 12
    assert node["tracks"][0]["dispatchable"] == 0
