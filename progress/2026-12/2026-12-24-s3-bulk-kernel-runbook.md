# 2026-12-24 — Bulk Kernel Optimization Runbook (Waves 1–2) Wrap-Up

- **Wave 1 — `epyc-root` (this tree, uncommitted at time of writing):**
  - New `docs/guides/bulk-kernel-optimization-runbook.md` (Bulk-First front-end).
  - `docs/guides/kernel-performance-runbook.md` v1.2.
  - `.claude/skills/kernel-optimize/{SKILL.md, skill-card.md}`; `runbook_gates.yaml` schema 1.2.
  - `handoffs/active/autokernel-akx-program.md`: non-invasive Bulk-First front-end note only. `op-ak-hold` and frozen production stores untouched.
- **Wave 2 — `epyc-inference-research` `origin/main` `8a6645d54` (LIVE):**
  - `bulk_planner.py`: `BPS` scoring; Hard Rung Preemption `B0 -> B4`; 4-check Macro-to-Micro Exit Gate; `M5` 8-drop family / 2 h / 20-candidate circuit breaker; `A/B/C/D` disjoint lane partitioning.
  - `bulk_wave_driver.py`: 4-stage Wave-33 batched-stack orchestrator. Chains offline gates, batched `GGML_LEVER_OVERRIDE`/`GGML_LEVER_WITNESS` KLD screen, compound ABBA + `ddmin` / `LOO`, and self-hashed receipts.
  - `tests/test_runbook_bulk_planner_and_driver.py`: `69` new tests; `179 passed, 1 skipped`; `ruff` clean.
- **Empirical Pareto basis (ledger-derived):**
  - Moves `>= +10%` account for `94.6%` of cumulative log-gain across `176` numeric KEEPs.
  - Marginal moves `< +3%` account for `2.0%` of gain and `99.3%` of numeric DROPs (`889/895`).
  - Caveats preserved: numeric-coverage limits and the Dec 4 outlier.
- **Honest caveats:**
  - Verification is zero-GPU / offline only.
  - The live Stage 5 unattended run under Bulk-First v1.2 awaits the next incoming model.
  - Frozen production stores remain untouched.
- **Same-day consolidation (2026-12-24):** the standalone Bulk-First runbook was folded into the single canonical `docs/guides/kernel-performance-runbook.md` v1.2 (Regime A = §3) and removed; skill files, `runbook_gates.yaml` and the AKX Dec 24 note now point there.
