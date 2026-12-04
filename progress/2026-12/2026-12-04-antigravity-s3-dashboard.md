# 2026-12-04 — S3 Handoffs Dashboard Audit, Churn Funnel & Live Freshness Wrap-Up

## Landed on `origin/main`
- **`f1e5ddda5`** — `dashboard(handoffs): add Churn Funnel, reconcile canonical counts & enforce live git-aware freshness` (14 files, 321/321 tests PASS: 248 dashboard/timeline/index/JS-parse + 67 `test_hub_view_refresh.sh` + 6 `test_rowflow_publish_view_refresh.py`, D9-clean).
  - **Churn Funnel (Topology & Inflow Radar):** Added 3rd top-row emerald beacon (`✅ Churn Funnel`) next to Research Intake & Task Follow-Up with upward-flowing dashed outflow curves, arrowheads, spotlight & breakdown inspector (`ticked`, `completed_archive`, `removed_declined`, `transferred_folded`), retired-handoff churn tracking, and window-accurate per-card drill-down (`48h` vs `7d`).
  - **Canonical Open-Box Unity:** Eliminated `+135/+148` timeline stock drift (re-anchored `open_stock` to live `HEAD` with diagnostic `replay_drift`), aligned `handoff_parser.py` continuation `· roll-up:`/`· frozen` scanning with `index_state.py`/`box_index.py` (Board = Graph = Timeline = `685` actionable; full `715` raw reconciliation), and fixed 1-to-1 consuming task matching + `-M` archive/move tracking in `collect_inflow_stats()`.
  - **Live Freshness & Trust:** Added `last_regen_sha` missed-HEAD detection, `--force` / `HUB_VIEW_FORCE_REGEN=1`, tighter defaults (`REGEN_MAX_AGE_S=300`, `GATE_QUIET_S=45`, `HUB_VIEW_REFRESH_INTERVAL_S=110`), git-`HEAD` `commits_behind_handoffs` grading + `?bust=1` in `server.py`, `↻ Refresh` header button + per-source freshness strip + visible fetch errors + `45s` polling in `handoffs.html`, live-HEAD point in State-over-time `series`, `"dep-gated"` disambiguation, and `blocked_reason` / active-prefix fix (`harness-program` restored to Active).
- **`46cb94488`** — `scripts(dashboard): touch fresh .box-index.json after tracked revert (when not deferred)` — fixed post-revert `.box-index.json` mtime self-staleness; verified all 4 live `:8100` sources (`board`, `graph`, `timeline`, `box_index`) `fresh` at `0` commits behind `HEAD`.

## Operational Notes
- Wrap-up scripts can pass `--force` (or `HUB_VIEW_FORCE_REGEN=1`) to `refresh_hub_view.sh` for immediate post-wrap-up regeneration.
- `/api/pipeline` (`compute-flags`) remains honestly flagged `stale` (~4.6d) in its own freshness chip until its upstream exporter resumes.
