# 2026-12-23 — S0 Strategic progress

## Wave CY (2026-12-23T07:02Z)

- **Wave CY-1** (epyc-orchestrator@60a96a4d0; 119/119 pytest PASS; ruff 0): T4-v1.2 hardening.
  - Release manifest SHA-256/byte verification in `scripts/autopilot/t4_eval.py`.
  - Prefer `/mnt/raid0/llm/views/epyc-inference-research-main` oracle root (prevents 100% `scoring_failed`); `ORCHESTRATOR_T4_RESEARCH_ROOT` setdefault in `start_authority_daemon.py`.
  - Unconditional dev-only Tier-4 split clamping in `autopilot.py` (`_maybe_force_higher_tier_probe`, `_run_loop_inner`, dynamic `HIGHER_TIER_PROBE_TIERS` planner pressure).
  - `EXPECTED_N[4]=179` in `collect_multitier_incumbent_baseline.py`.
  - Dynamic T4 baseline discovery and labels in `src/api/routes/dashboard_autopilot.py`.
  - 11 new unit tests in `tests/unit/test_wave_cy1_t4_v12_hardening.py`.
- **Wave CY-2** (epyc-root@de8c951a9; 4/4 pytest PASS; `node --check` clean; LIVE on :8100): `dashboard/static/autopilot.html`.
  - Dynamic `t4Label(b)`.
  - `FETCH_MS` 4000 -> 10000.
  - Loaded Pareto/HV plots preserved on transient poll errors.
