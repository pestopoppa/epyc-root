
### Experimental CPU v12 Candidate Champion Milestone — SUPER-211 (`c98e85e00`) Gate 100% PASS (2026-12-04)
- **Worktree / Branch:** `/mnt/raid0/llm/llama-worktrees/cpu-v12-wave13-super-20261204` (`experimental/cpu-v12-wave13-super-20261204`), `HEAD=c98e85e00` (**298 commits** ahead of immutable `production-consolidated-v11` / `32a68f07a`).
- **Stacked (+22 cross-family audited-CLEAN patches onto Super-189 `99b5b9b82`):** `OPT-276..OPT-306` covering KV bitmap slot allocation, fused logit softcap, fast sampling, SIMD unary/binary/quant kernels, and server/graph hot paths.
- **Verification Gate (all 24 new flags ON):**
  - `test-kv-find-slot-bitmap`: **PASS** (2,970,848 differential comparisons, 0 mismatches).
  - `test-logit-softcap-fuse`: **PASS** (896 cases, 448 fused witnesses).
  - `test-sampling`: **PASS**.
  - `test-backend-ops -b CPU`: **2,882/2,882 PASS** (0 failures).
- **Next:** Stacking +19 additional cross-family audited-CLEAN patches (`OPT-287, 302, 303, 307, 309..313, 315, 316, 318..325`) -> **SUPER-230** (`build-w13-exp`), plus live 48T 5-model + DS41F spec-verify & parity gates PID-chained on Nodes 2+3 (`48-95`, ports `18487-18493`). Production kernel `/mnt/raid0/llm/kernels/production/cpu` remains untouched.

### Live 48T Benchmark Chain #9 Complete — OPT-15 (DS41F) & OPT-16 (Qwen3.8-27B) Ablation (2026-12-04)
- **Receipt:** `epyc-inference-research` `ab7791a32` (`data/ds41-verify-20261204/opt15_opt16_48t_chain9_receipt.json`), Nodes 2+3 (`48-95`, `--interleave=2,3`, `-t 48 -fa 1 -r 2`).
- **DS41F (`opt15_ds41f`):**
  - `arm0_off` (`GGML_IQK=1 GGML_IQK_MXFP4=1 GGML_IQK_MXFP4_PRIV_QUANT=1`): `pp512 = 199.85 tok/s`, `pp2048 = 167.73 tok/s`, **`tg128 = 13.78 tok/s`** (+17.6% vs stock `11.72 tok/s` baseline!).
  - `arm1_engram_fwht` (`+ GGML_CPU_ENGRAM_AVX512=1 GGML_CPU_FWHT_AVX512=1`): `pp512 = 200.50` (+0.32%), `pp2048 = 163.62` (-2.45%), `tg128 = 12.92` (-6.27%). **Empirical guard:** keep Engram/FWHT AVX-512 flags OFF in default DS41F profile.
- **Qwen3.8-27B-Q8_0 (`opt16_qwen38`):**
  - `arm0_off` (`GGML_CPU_GDN_CONV_L2_FUSE=1`): `pp4 = 15.73`, `pp512 = 123.61`, `pp2048 = 125.93`, `tg64 = 4.10 tok/s`.
  - `arm1_gdn_t4` (`+ GGML_CPU_GDN_CONV_T4=1`): `pp512 = 127.39` (**+3.06%**), `tg64 = 4.11` (+0.41%), `pp2048 = 125.05` (-0.70%), `pp4 = 15.54` (-1.25%).

### Experimental CPU v12 Candidate Champion Milestone — SUPER-230 (`83ca1bf72`) Gate 100% PASS (2026-12-04)
- **Worktree / Branch:** `/mnt/raid0/llm/llama-worktrees/cpu-v12-wave13-super-20261204` (`experimental/cpu-v12-wave13-super-20261204`), `HEAD=83ca1bf72` (**320 commits** ahead of immutable `production-consolidated-v11` / `32a68f07a`).
- **Stacked (+19 cross-family audited-CLEAN patches / 22 commits onto Super-211 `c98e85e00`):** `OPT-287`, `OPT-302`, `OPT-303`, `OPT-307`, `OPT-309..313`, `OPT-315`, `OPT-316`, `OPT-318..325` (multi-token direct host KV pos-gather, fast ngram-cache/indexed ngram-simple, non-IQK FA opt, server SSE/SIMD control-scan, schema ASCII & SET_ROWS F16 direct, mtmd FFT/mel/Pillow resize, Jinja zero-copy, TRI runs & NVFP4 SIMD, paired-R4 ZMM for Q2_K/Q3_K/IQ4_K/IQ5_K/IQ4_KS/IQ2_K/IQ3_K/IQ1_M/Q4_0_R8/Q5_0_R4/KT, CPU backend sched fast, incremental PEG parser, AVX-512 IQ4 index search).
- **Verification Gate (`build-w13-exp`, all 23 new flags ON):**
  - `test-backend-ops -b CPU -o SET_ROWS,TRI,MUL_MAT,MUL_MAT_ID`: **3,044/3,044 PASS** (0 failures).
  - `test-jinja`: **320/320 PASS**; `test-chat-peg-parser`: **32/32 PASS**; `test-json-schema-to-grammar`: **PASS**; `test-ngram-simple-index`: **PASS**.
- **Worktree Isolation:** Because live 48T Chains #15+ are now executing from `build-w13-exp/bin/`, `cpu-v12-wave13-super-20261204` is frozen while running; upcoming **SUPER-240+** (`OPT-317`, `OPT-326`, `OPT-328`, `OPT-330..348` once cross-family audited) will stack in a fresh CoW worktree off `83ca1bf72`. Production kernel `/mnt/raid0/llm/kernels/production/cpu` remains untouched.

## 2026-12-04 S2 — P2 + P5 closure & active handoff update

- [x] P2 DS41-VERIFY-1-CENSUS-ORACLE-1 (epyc-inference-research@10ea5a4c3): 12/12 pytest + ruff; 40 learned MoE / 0 hash layers; C(d) fit max |resid| 0.62%; NO-GO on >5% trained-predictor gate (+2.17% @ alpha=0.75, <=4.10% all alpha). Caveats: spec_accepted=255 routing-only; configured DDR5 inputs.
- [x] P5 DS41-VERIFY-4-COST-CONTROLLER-SPEC-1 (epyc-inference-research@4fdfc976d): 22/22 pytest + ruff; 0 extra syncs, 26-565 us overhead; NO_GO (-2.3% to -13.4% vs static SpecFit).
- Open progress logged: DS41-CONF.1 (d=1 512r AUC 0.8788; n_max=4 queued), DS41-CED.1 (spike bee9ade4a; checkpoint run OOM 137), DS41-W8b (8a1ebf912; RSS 2.00x->1.00x; live VmHWM A/B queued), CH-19 (2cf4169d9; offline gate PASS; A3B live screen queued).
- P6 CPU-only DS41-VERIFY-0-LIVE-COST-CALIB-1 fixed sweep (`epyc-inference-research@5fcc53d9b`, 12 arms x 10 reps): box stays `[ ]`; all DSpark arms futile, verdict INCONCLUSIVE_CV_GATE (d32k d1/d2 contention); S1 MI210 hybrid arm pending.
- CH-19 [x] closure, DECLINE_KEEP_DEFAULT_OFF (`epyc-inference-research@0e550a852`): live 48T A3B tg128 -3.08%, pp512 -0.88%; lever stays default-OFF.
- DS41-CONF.1 [x] closed 2026-12-04 S2: `opens_cost_aware_truncation` (main delta=+0.3176, holdout delta=+0.2961; both clear +0.05; `epyc-inference-research@2c200a1e3` `data/ds41-verify-20261204/ds41_conf1_multipos_report.json`). [belief: cc]
- C-L3-Q38FN Step 2 live 48T (2026-12-04, `epyc-inference-research@d7651c0f0`): `GGML_CPU_Q2_0_AVX512=1` GSQ-IQ3_XXS `pp512 149.83 (+18.9%) / tg128 20.26 (+6.82%)` vs UD-IQ4_XS `145.96 / 20.07`; box stays `[ ]` pending Step 3 NEW-13 quality gate. [belief: cc]
- DS41-KV.1 [x] CLOSED 2026-12-04 S2 (KEEP q8_0 KV; NVFP4 arm STOPPED): offline NMSE audit + live 48T 8K/32K PPL (q8_0 +0.049%/+0.23% vs f16) + ABBA speed d=32768 pp512 3.05x at half KV bytes; handoff deepseek-v41-flash-evaluation.md updated. [belief: cc]
- DS41-C123.1 live 48T DS41F `q8_0` KV 5-pair ABBA (2026-12-04 S2, box stays `[ ]`): `d=32768` median `+0.77%` (`12.412` vs `12.276 t/s`), `d=65536` median `+0.02%` (`12.578` vs `12.481 t/s`) — within noise; MXFP4 MoE streaming dominates (~90%) at 48T (`epyc-inference-research@f65519e10` `ds41_c123_1_live_48t_receipt.json`). [belief: cc]
- 2026-12-04 S2 DS41-W8b live 48T `--no-mmap` VmHWM A/B: DECLINE in-place repack for v12 (inplace=1 saves only 2.051 GiB of 469.412 GiB max_rss; wall +85%; `-mmp 1 GGML_IQK_MXFP4=1` remains the real solution; box stays [ ]). [belief: cc]
- DS41-B3.1 [x] CLOSED 2026-12-04 S2: exact +1 at dot==+0.0 gate (test-dsv41-engram-gate 640/640 PASS; live 48T T1 smoke KL=0.00000, same_top_p=100%; `cpu-v12-handoff-ds41-b31-w27-20261204@7350938e4`). [belief: cc]
