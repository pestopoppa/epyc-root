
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
