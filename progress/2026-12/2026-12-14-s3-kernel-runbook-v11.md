# 2026-12-14 — Kernel Performance Runbook v1.1 (Waves 1–3) Wrap-Up

- **Wave 1 — `epyc-root` (this tree, uncommitted at time of writing):**
  - Runbook v1.1 (`docs/guides/kernel-performance-runbook.md`), skill (`.claude/skills/kernel-optimize/SKILL.md`, `skill-card.md`), gates YAML (`runbook_gates.yaml`).
  - Trigger eval: 18-case `data/eval/skill_trigger_kernel_optimize.csv`; `scripts/eval/skill_trigger_eval.py --strict-traces` is fail-closed.
  - `tests/skills/test_skill_trigger_and_regression.py`: `8/8` pytest PASS.
- **Wave 2 — `epyc-inference-research` `origin/main` `ccc60c5ba` (`110 passed, 1 skipped`, `ruff` clean):**
  - Hardened Stage 3 CLIs: `check-capabilities`, fail-closed `attest-fold`.
  - HBM thermal limits: `<= 72 C` ok, `>= 90 C` void.
  - Fallback kernel detector, graph-reuse collapse gate, critical-path multi-device reconciliation, MI210 compute/GEMV ceilings.
  - `--whole-tree --baseline-json` sprawl linter; calibration baseline `data/kernel-runbook-calibration-20261206/v13p1_env_baseline.json`.
- **Wave 3 — `llama.cpp-experimental` local branch `experimental/s4a-v13p1-lever-registry-20261214` `f5fc9294f` off `production-consolidated-v13.1@b50185a54`:**
  - 32-lever registry, canonical matcher forward-port, 9-file v13.1 host dispatch wiring.
- **Verified static gates (zero GPU / zero CPU load):**
  - CTest `2/2` PASS.
  - `hipcc` G2: `57` kernels, `0` spills, `0` scratch, `0` dynamic stack.
  - AKX `check_moat_wave64`: `delta=+0`.
  - `check-capabilities`: `READY`.
  - `lint_lever_sprawl --whole-tree` and `--diff`: exit `0`.
- **Honest caveats:**
  - Wave 3 has no live GPU/CPU `GGML_LEVER_OVERRIDE` smoke on `f5fc9294f` yet; the static gates above are the only evidence.
  - `G8` is witness-only on `ggml_cuda_mul_mat`; it does not gate `mul_mat_id` EXL3.
  - `C5_FA_QUANT_TILED` witness fires once at init; `C5_QSA_ELIDE_ASYM` fires before the rest of the elision chain.
  - Frozen production stores remain untouched.
- **Next:** live smoke of `f5fc9294f` under `GGML_LEVER_OVERRIDE` (operator-scheduled GPU/CPU window), then Stage 5 Iteration 1.

### E23 Wave 8 (`1573–1576`, Wave K `9aefb9e8`) Complete + Wave 9 (`1577–1586`, Wave L `5e326019`) Live (17:02 UTC)
- **Trials 1573–1576 (`epyc-inference-research@b50e5bf48`):**
  - T1573 (`numeric_trial memrl_retrieval.semantic_k=15`): `q=1.531, rel=0.98, 74.8 t/s, 417.87 qph, 1,560 tok/solved, dm_cov=95.3%` (ties all-time `dm_cov` record).
  - T1574 (`numeric_trial review_plane`): `q=1.531, rel=0.98, 62.9 t/s, 365.94 qph, 1,612 tok/solved, dm_cov=93.8%`.
  - T1575 (`deep_eval tier=2`, 500-Q): `q=1.436, rel=0.978, 77.7 t/s, 2,009 tok/solved, dm_cov=90.9%`.
  - T1576 (`numeric_trial memrl_retrieval.semantic_k=15`): `q=1.562, rel=0.96, 74.1 t/s, 413.96 qph, 1,893 tok/solved, dm_cov=89.2%`.
  - `proposer_genwise_eval` (Gen 9, `ref=1.500`): `mean=1.5148 (+0.0148)`, `regressed=false`, `consecutive_regressions=0`, `stop_triggered=false`.
- **Episodic store & `benchmark-venn` (`v13.1-graded`):**
  - Idempotent `seed-graded (1516–1576)`: `4,669` graded rows (`+892`, `99.28%` resolved), `1,380` unique bimodal pairs (`+89` new; `578` q>=0.7, `754` q<=0.3); store `68,841` rows, `desync=0`, `5/5 semantic PASS (mean=1.0000 median=1.0000)`; checkpoint `20261214_170204` (`production_best`).
  - Deduped `benchmark-venn`: `grouped_cv_ece=0.0435 < 0.05`, `ece_upper_bound=0.0744` (`0.0762 -> 0.0744`), `awr_vs_knn=+0.4717` (`+47.2 pp` above KNN), `auroc=0.7350`, `n_items=795` (`raw_rows=1,853`, `dedup_rows=1,380`), `gate_pass=false`.
- **Wave 9 launch:** Views + RT synced to Wave L (`5e326019`), `:8000` reloaded (`pid=4168807`), Wave 9 (`1577–1586`, `--max-trials 10`) running (`pid=4169489`). Flagged Wave M candidate to S0 (do not trip provider circuit breaker on deterministic action guard rejections).

### E23 Wave 9 (`1577–1583`, Wave L `5e326019`) Complete + Pre-Wave-10 Hold for `:8074` 1214 Swap (22:22 UTC)
- **Trials 1577–1583 (`epyc-inference-research@9c9a98ced`):**
  - 7 trials executed (`1577–1583`): peak T1579 (`q=1.592, rel=0.98, 71.4 t/s, 406.94 qph, 1,619 tok/solved, dm_cov=93.8%`), T1577–1578 `q=1.500, dm_cov=93.8%`; T1581–1583 3 consecutive regressions triggered clean rollback to `20261214_170204` (`paused=True`).
  - `proposer_genwise_eval` (Gen 10, `fp:caeec6f3`, `ref=1.500`): `mean=1.4606 (-0.0394, within_noise_of_reference=true, regressed=false, consecutive_regressions=0, stop_triggered=false)`.
- **Synced to `3bf22008` (Wave M `a7e8d0df` + Wave N `f56c6d3c` anti-memorization + Phase 1 local SkillBank):**
  - Views + RT synced to `3bf22008`; `:8000` reloaded (`pid=427296`) with Wave N anti-memorization active.
  - Episodic store `68,847` rows, `desync=0`, `5/5 semantic PASS (mean=1.0000 median=1.0000)`; no T1/T2/T3-overlapping seeding applied.
  - Bounded 180s local-only SkillBank pilot distill (`:8070`, isolated `/mnt/raid0/llm/tmp/skillbank_harvest/pilot_db`) hit 180s cap (`exit 124`) and was skipped cleanly per directive.
- **HOLD STATUS:** AutoPilot cleanly stopped & held before Wave 10 (`trial_counter=1584`, `paused=True`) awaiting S0 `:8074 architect_general` swap from `DeepSeek-V4.1-Flash-1017` to `DeepSeek-V4.1-Flash-1214` (AD-MXFP4 + Uncensored LoRA).
