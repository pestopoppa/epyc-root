
### Final Pre-v14 Cutover Finish — Batches A, B, and C (`2026-12-25 22:00–22:10 UTC`)
- **Batch A (`epyc-orchestrator@e197336b4`, 44/44 PASS, 0 ruff):** Wired final 2 approved `v14@3be46ad2a` default-OFF cutover levers in `scripts/server/v14_cutover_flags.py`: `--prefill-budget-target-ms 150` (`KVU-16g`, `EIR@3dbeac926`) on `:8070`/`:8083`/`:8074`, `LLAMA_SNAPSLOT_CKPT=1` (`KPF-64`, `EIR@7dbd3a3c5`) on non-DFlash2 `:8074`/`:8102`, and `LLAMA_DFLASH_NP4_NMAX` explicitly held OFF in `OPT_IN_HELD_OFF_ENVS`.
- **Batch B (`epyc-root` Pkgs 1.6, 2.2, 3-Docs, 4 + 30d `v14.1` Addendum):**
  - Created `docs/runbooks/v14-promotion-cutover-checklist.md` (5-port `v14@3be46ad2a` cutover packet + 9 Round-1 operator tasks + rollback + guardrails) and updated `handoffs/active/CURRENT-CAMPAIGN.md` (`v13.1` LIVE/FROZEN, `v14` staged).
  - Updated `docs/runbooks/user-facing-harness-mvp-sprint-plan.md` to `v1.3` (`nemotron_3_5_q8:1120` default, Sprint 1 SHAs), refreshed `web-model-cards-post-v14-sprint-prep.md`, and marked `2026-12-08-filesystem-agent-gpu2-rocm63-handoff.md` RESOLVED via `EIR@651d3eb9d`.
  - Refreshed `handoffs/active/*.md`: recorded `:8083` winner (`EIR@7f1aba0ca`), scrubbed stale `Q38FN`/`DS41-1017`, closed `[x] SEC-EXEC-POST-e1` & `[x] UFH14-B1h`, rewrote retired SHAs (`1ccb0593c`->`92a10d34a`, `da78ca01d`->`8451aa979`), annotated `LOOP-41` branch exclusions, folded `COLAB-CATALYZED-FT-4B-PILOT-1`, and filed 22 open `V141-*` follow-up boxes.
- **Batch C (`ANTI-MISSED-FOLD-GATE-1`):**
  - C.1 (`epyc-orchestrator@e3a7571e2`, `check_runtime_wiring.py` 4/4 PASS in 3.26s, 13/13 PASS, 0 ruff): added `scripts/ci/check_runtime_wiring.py`, `orchestration/offline_only_modules.yaml`, `scripts/server/stack_drift_check.py`, and `tests/unit/test_anti_missed_fold_guards.py`.
  - C.2 (`epyc-root`, 10/10 new tests PASS, `--check` & `--strict-go-fold` exit 0): added `GO`-Fold Guard (`--strict-go-fold`, `--check-staged`, `--go-fold-since`) to `scripts/handoffs/index_state.py` + `tests/test_index_state_go_fold_guard.py`.

- **`[x] TD-1d.2b` CLOSED (`epyc-orchestrator@efcfda499`, `2/2` PASS, `0` ruff, `check_runtime_wiring.py` 4/4 PASS):** Reconciled `heavy_model` lock documentation in `src/typed_decisions/native.py` & `src/runtime/inference_lock.py` with `e194e9f8d` shared GPU lock + `EIR@981fd8b8f` (`3.84x` fan-out), added `tests/unit/test_td1d2b_gpu_shared_lock.py`.
