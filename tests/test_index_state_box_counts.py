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
    assert node["inflow"]["churn_breakdown_7d"] == dict.fromkeys(s._CHURN_KINDS, 0)
    assert node["inflow"]["recent_churns"] == []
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


def _history_repo(tmp_path):
    import os
    import subprocess
    from datetime import datetime, timedelta, timezone

    now = datetime.now(timezone.utc)

    def git(*args, age=0):
        stamp = (now - timedelta(hours=age)).isoformat()
        env = dict(os.environ, GIT_AUTHOR_NAME="test", GIT_AUTHOR_EMAIL="test@example.com",
                   GIT_COMMITTER_NAME="test", GIT_COMMITTER_EMAIL="test@example.com",
                   GIT_AUTHOR_DATE=stamp, GIT_COMMITTER_DATE=stamp)
        return subprocess.check_output(["git", "-C", str(tmp_path), *args], env=env, text=True)

    def commit(age=0, subject="update tasks"):
        git("add", "handoffs")
        git("commit", "-qm", subject, age=age)

    git("init", "-q", "-b", "main")
    for state in ("active", "blocked", "completed", "archived"):
        (tmp_path / "handoffs" / state).mkdir(parents=True)
    return git, commit


def test_inflow_consumes_edits_once_and_classifies_exits(tmp_path):
    _, commit = _history_repo(tmp_path)
    source = tmp_path / "handoffs/active/source.md"
    dest = tmp_path / "handoffs/blocked/dest.md"
    source.write_text(
        "# Source\n- [ ] **S-1** old title\n- [ ] **S-2** old completion title\n"
        "- [ ] **S-3** reject this\n- [ ] **S-4** remove this\n- [ ] **S-5** move this\n"
        "- [ ] **D-1** same identity\n- [ ] **D-1** same identity\n")
    dest.write_text("# Destination\n")
    commit(age=240)
    source.write_text(
        "# Source\n- [ ] **S-1** completely reworded title\n"
        "- [x] **S-2** entirely rewritten completion ✅\n"
        "- [x] **S-3** superseded, won't-fix\n"
        "- [ ] **D-1** same identity\n- [x] **D-1** same identity\n")
    dest.write_text("# Destination\n- [ ] **S-5** transferred with a new title\n")
    commit(age=1)
    stats = s.collect_inflow_stats(tmp_path, {"source.md": source, "dest.md": dest})
    rec = stats["source.md"]
    assert rec["followup_7d"] == rec["intake_7d"] == 0
    assert stats["dest.md"]["followup_7d"] == 0
    for window in ("7d", "48h"):
        assert rec[f"closed_{window}"] == 2
        assert rec[f"churn_{window}"] == 5
        assert rec[f"churn_breakdown_{window}"] == {
            "ticked": 2, "completed_archive": 0,
            "removed_declined": 2, "transferred_folded": 1}
    transfer = next(c for c in rec["recent_churns"] if c["kind"] == "transferred_folded")
    assert transfer["dest"] == "handoffs/blocked/dest.md"
    assert transfer["window_48h"] and transfer["sha"] and transfer["date"]


def test_retired_handoffs_contribute_to_graph_churn(tmp_path, monkeypatch):
    git, commit = _history_repo(tmp_path)
    a = tmp_path / "handoffs/active/inf48.md"
    b = tmp_path / "handoffs/blocked/inf49.md"
    a.write_text("# INF-48\n- [ ] **A-1** unfinished\n- [ ] **A-2** still open\n")
    b.write_text("# INF-49\n- [ ] **B-1** pending\n")
    commit(age=240)
    git("mv", "handoffs/active/inf48.md", "handoffs/completed/inf48.md")
    commit(age=72)
    (tmp_path / "handoffs/archived/nested").mkdir()
    git("mv", "handoffs/blocked/inf49.md", "handoffs/archived/nested/inf49.md")
    commit(age=1)
    stats = s.collect_inflow_stats(tmp_path, {})
    retired = [r for r in stats.values() if "retired" in r]
    assert len(retired) == 2
    monkeypatch.setattr(s, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(s, "ACTIVE", tmp_path / "handoffs/active")
    monkeypatch.setattr(s, "BLOCKED", tmp_path / "handoffs/blocked")
    monkeypatch.setattr(s, "DOMAIN_INDICES", [])
    graph = s.build_graph(s.collect())
    assert graph["head_sha"] == git("rev-parse", "HEAD").strip()
    summary = graph["inflow_summary"]
    assert summary["closed_7d"] == summary["churn_7d"] == 3
    assert summary["closed_48h"] == summary["churn_48h"] == 1
    assert summary["churn_breakdown_7d"] == {
        "ticked": 0, "completed_archive": 3, "removed_declined": 0, "transferred_folded": 0}
    assert {r["id"] for r in summary["retired_churn_7d"]} == {"INF-48", "INF-49"}
    assert summary["retired_churn_48h"][0]["dest_state"] == "archived"
    assert summary["retired_churn_48h"][0]["exits"] == 1
    assert summary["intake_7d"] == summary["followup_7d"] == 0


def test_recent_inflows_deduplicate_and_have_window_metadata(tmp_path):
    _, commit = _history_repo(tmp_path)
    path = tmp_path / "handoffs/active/a.md"
    path.write_text("# A\n")
    commit(age=240)
    path.write_text("# A\n- [ ] **A-1** from intake-1234\n- [ ] **A-2** followup\n")
    commit(age=72)
    path.write_text("# A\n")
    commit(age=60)
    path.write_text("# A\n- [ ] **A-1** refile intake-1234\n- [ ] **A-2** retry\n")
    commit(age=1)
    rec = s.collect_inflow_stats(tmp_path, {"a.md": path})["a.md"]
    assert rec["intake_7d"] == rec["followup_7d"] == 2
    assert rec["intake_48h"] == rec["followup_48h"] == 1
    for field in ("recent_intakes", "recent_followups"):
        assert len(rec[field]) == 1
        assert rec[field][0]["window_48h"] is True
        assert "T" in rec[field][0]["ts"]


def test_folded_retirement_is_transfer_not_completion(tmp_path):
    _, commit = _history_repo(tmp_path)
    source = tmp_path / "handoffs/active/source.md"
    target = tmp_path / "handoffs/active/target.md"
    source.write_text("# INF-50\n- [ ] **S-1** old task\n")
    target.write_text("# Target\n")
    commit(age=240)
    source.unlink()
    target.write_text("# Target\n- [ ] **S-1** reworded task\n")
    commit(age=1, subject="Fold source into target")
    stats = s.collect_inflow_stats(tmp_path, {"target.md": target})
    retired = next(r for r in stats.values() if "retired" in r)
    assert retired["churn_breakdown_7d"]["transferred_folded"] == 1
    assert retired["closed_7d"] == 0
    assert stats["target.md"]["followup_7d"] == 0
    assert retired["recent_churns"][0]["dest"] == "handoffs/active/target.md"


def test_text_identity_normalizes_whitespace_without_prefix_collisions(tmp_path):
    _, commit = _history_repo(tmp_path)
    path = tmp_path / "handoffs/active/a.md"
    prefix = "A long task description " * 6
    path.write_text(f"# A\n- [ ] {prefix}alpha\n- [ ] finish this task\n")
    commit(age=240)
    path.write_text(f"# A\n- [ ] {' '.join(prefix.split())}   alpha\n"
                    f"- [ ] {prefix}beta\n- [x] finish this task ✅ done\n")
    commit(age=1)
    rec = s.collect_inflow_stats(tmp_path, {"a.md": path})["a.md"]
    assert rec["followup_7d"] == 1
    assert rec["closed_7d"] == rec["churn_7d"] == 1
    assert rec["churn_breakdown_7d"]["ticked"] == 1
