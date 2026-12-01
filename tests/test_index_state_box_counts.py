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


def test_archived_companion_closed_boxes_reunited_and_deduplicated(tmp_path):
    """Slimmed active handoffs reunite `[x]` boxes from archived/*/<name> and <stem>-history*.md."""
    for sub in ("active", "blocked", "completed", "archived", "archived/2026-11-pre-reset"):
        (tmp_path / sub).mkdir(parents=True, exist_ok=True)
    act = tmp_path / "active" / "rocm.md"
    act.write_text("# ROCm\n\n## Tasks\n- [ ] **R-4** open\n- [x] **R-3** recent done\n")
    (tmp_path / "archived" / "2026-11-pre-reset" / "rocm.md").write_text(
        "# ROCm\n\n## Old\n- [x] **R-1** old 1\n- [x] **R-2** old 2\n- [x] **R-3** recent done\n"
    )
    (tmp_path / "archived" / "rocm-history-2026-11-20.md").write_text(
        "# ROCm History\n\n- [x] **R-0** oldest\n- [x] **R-1** old 1\n- [x] **P-0** [roll-up] ignored\n"
    )
    comps = s.companion_history_files("rocm.md", tmp_path)
    assert len(comps) == 2
    arch_c = s.count_archived_closed(act, comps)
    assert arch_c == 3  # R-0, R-1, R-2 (R-3 and duplicate R-1 excluded; roll-up skipped)


def test_collect_inflow_stats_splits_open_queue_origins(tmp_path):
    """Open boxes citing intake-NNNN (on first line or continuation) split from follow-up boxes."""
    (tmp_path / "handoffs" / "active").mkdir(parents=True)
    h = tmp_path / "handoffs" / "active" / "spec.md"
    h.write_text(
        "# Spec\n\n## Queue\n"
        "- [ ] **S-1** Port SpecZip codec\n"
        "      · refs: intake-3178, intake-3171\n"
        "- [ ] **S-2** Follow-up ABBA smoke on MI210\n"
        "- [ ] **S-3** Inline intake-3204 reference\n"
        "- [x] **S-0** Already closed (intake-2900)\n"
    )
    stats = s.collect_inflow_stats(tmp_path, {"spec.md": h})
    assert stats["spec.md"]["open_intake_backed"] == 2
    assert stats["spec.md"]["open_followup_backed"] == 1
