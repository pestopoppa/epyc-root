# 2026-12-02 — Session S1 (`antigravity-gpu-bw`) Progress Shard

**Scope:** Pure-GPU MI210 (`gfx90a`, 64 GiB HBM2e, Node 0 `0-15` live GPU / `16-23` builds) kernel bandwidth & fusion campaign atop `C27-r6` Wave 9b (`339922d77`, store `/mnt/raid0/llm/kernels/builds/gpu-20261201-339922d77-c27r6`, bare 0-env defaults ON, 0 spills). Models: `Qwen3.8-27B-Q8_0` (+ `DFlash2-Q8_0`), `Qwen3.6-35B-A3B-MTP-Q8_0` (`D=3, p_min=0.00`), `Inkling-2-Mini-GSQ-RCO-IQ3_S-hip100` (+ `dspark D=8`).
**Worktree:** `/mnt/raid0/llm/worktrees-cow/worktrees/c27r6-s1-gpu-bw-20261201` (`experimental/c27r6-s1-gpu-bw-20261201`).

---

## Checkpoint #11 — Wave 20 (`159cd237e`): GDN Sublayer Default-ON + 4-Op Shared-Expert Tail Fusion (2026-12-02)

### Summary
- **Wave 20A (`ggml/src/ggml-cuda/gdn-sublayer.cu`):** Flipped `GGML_HIP_GDN_SUBLAYER` default ON on HIP (`s == nullptr || atoi(s) != 0`; dynamic env read preserved for parity tests).
- **Wave 20B (`ggml/src/ggml-cuda/ggml-cuda.cu`):** Added 4-op shared-expert tail fusion `k_shexp_gate_mul_add_f32` (`V=18, S=28, occ=8, 0 spills, 0 scratch, 16 B LDS`, `GGML_HIP_SHEXP_GATE_FUSE=1`, default ON on HIP) fusing `MUL_MAT(w_shexp[E,1], x[E,T]) -> SIGMOID -> MUL(shexp_out) -> ADD(moe_out)` into 1 launch (`-120` launches/token on `35B-A3B`), with `add_alloc_dep` + `ggml_cuda_check_fusion_memory_ranges` safety checks.
- **Profiler (`prof_w20_35b_tg`):** `35B-A3B tg16` kernel launches/token dropped **`1,251 -> 854` (`-31.7%`)** and total GPU time dropped **`159.36 -> 132.68 ms` (`-16.74%`)**. Next #1 non-GEMM hotspot exposed: `k_get_rows_float<float, float>` at `6.36 ms` (`4.79%`, `60` calls/tok = `62.8 MiB` copied/tok on `35B-A3B`; `96` calls/tok = `149.6 MiB`/tok on `27B`) -> filed as Wave 21 box `S1-GDN-READ-GETROWS-ELIDE`.

### Gates & Verification (All PASS)
- **HIP Resource Audit (`check_hip_kernel_resources.py`):** PASS (`6,834` matched, `61` new, **`0` violations, `0` new spills/scratch**).
- **Linkage & CPU Tests:** `verify_ggml_linkage.sh` PASS; CPU unit tests `157/157`, `60/60`, `2051/2051` PASS.
- **ROCm0 `test-backend-ops` (9/9 suites PASS):** `MUL_MAT q8_0` (`513/513`), `f32` (`218/218`), `f16` (`270/270`), `bf16` (`165/165`), `MUL_MAT_ID` (`854/854`), `TOP_K` (`472/472`), `SET_ROWS` (`159/159`), `GATED_DELTA_NET` (`329/329`), `FLASH_ATTN_EXT q8_0` PASS.

### Cumulative Bare 0-Env MI210 ABBA (`159cd237e` vs `339922d77` C27-r6 Baseline)
Receipt: `epyc-inference-research` `840726c88` (`data/c26-campaign-20261130/S1-WAVE20-GPU-BW-ABBA-MI210.json`, patch `S1-WAVE20-159cd237e.patch`).

| Model | Workload | Baseline `339922d77` | Wave 20 `159cd237e` | Delta | Notes / Parity / VRAM |
|---|---|---:|---:|---:|---|
| `35B-A3B-Q8_0` | bench `tg64` | `95.29 t/s` | **`135.76 t/s`** (`B1 136.10 / B2 135.42`) | **`+42.47%`** | `0` env vars |
| `35B-A3B-Q8_0` | bench `pp16` | `465.11 t/s` | **`622.06 t/s`** (`B2 633.89`) | **`+33.74%`** | `pp32 +6.60%` (`527.55`), `pp512 +0.51%` (`2559.34`) |
| `35B-A3B-MTP` | served `np=1` | `115.37 t/s` | **`140.14 t/s`** (`B2 144.70`) | **`+21.48%`** | `38.7 GiB` live `rocm-smi` |
| `35B-A3B-MTP` | served `np=4` sum | `270.63 t/s` | **`346.50 t/s`** (`B2 360.61 sum / 241.81 agg`) | **`+28.00%`** | `39.5 GiB` live `rocm-smi` |
| `27B-Q8_0` | bench `tg64` | `30.66 t/s` | **`35.95 t/s`** (`B1 35.93 / B2 35.98`) | **`+17.25%`** | `pp8 +13.48%` (`225.91`), `pp16 +11.22%` (`422.02`), `pp32 +59.19%` (`582.30`) |
| `27B-Q8_0` | served pure `np=1` | `30.70 t/s` | **`36.18 t/s`** | **`+17.83%`** | 100% bit-exact `0x320548ad7ae4`, `29.6 GiB` |
| `27B+DF2` | served `np=1` | `77.35 t/s` | **`80.85 t/s`** (`B1 82.08`) | **`+4.52%`** | 100% bit-exact `0x320548ad7ae4`, `acc=0.3436`, `35.0 GiB` |
| `27B+DF2` | served `np=4` sum | `138.29 t/s` | **`192.53 t/s`** (`B1 200.42 sum / 129.16 agg`) | **`+39.27%`** | `+34.11%` agg, `39.0 GiB` |
| `Ink2-IQ3_S` | bench `tg64` | `67.48 t/s` | **`74.87 t/s`** (`B2 75.15`) | **`+10.94%`** | `pp16 +16.50%` (`303.42`), `pp32 +15.89%` (`383.59`), `pp512 +0.03%` (`1178.28`) |
| `Ink2+dspark` | served `np=1` sum | `86.69 t/s` | **`92.46 t/s`** (`B2 92.26 / 77.02 agg`) | **`+6.65%`** | 100% bit-exact `0x05107cd26dba`, `acc=0.3895`, `22.2 GiB` |
| `Ink2+dspark` | served `np=4` sum | `104.39 t/s` | **`109.82 t/s`** | **`+5.20%`** | `22.7 GiB` |

### Waves 10–20 Cumulative Track Summary
- **Waves 10–17 (`9886b15be`):** `MMID-Q8-PAIR` + `HW16`, `MMID-COMPACT-PAIRS-V2` + `QK256-64R` + `IQ2_XXS` decode-once, `Q8-MF6-DIRECT-M1-NOSK` + `R8` + `KSPLIT<2>` + `GLU-M1/M16/M32`, `fattn-vec` inline `-INF` mask skip (`-38%`), 1-barrier `MMVF` + `mul_mat_vec_f_cdna_m16`, coherent 1-wave `q8sk` det-ticket epilogue.
- **Wave 18 (`97873eae1`, EIR `c2be70141`, Root `afaf41e79`):** `q8mf6_mul_mat_det_r64_m32` (`U_r64 >= 6*ncu`), `k_set_rows_quant_q8_0_w32` (`-29.3%` `set_rows` on `Ink2`), `mul_mat_vec_q_lowquant_wpr_moe_qk256_r8` (`IQ1_S`/`IQ2_S`), single-pass register-resident `k_ink2_mix_e2304_1pass` (`-25.1%` `k_ink2_mix`).
- **Wave 19 (`a8ca0cc48`, EIR `32b271be2`, Root `853b5c7a6`):** `topk_moe_wave64<128/256>` (`-12.6%` `topk_moe`), 1-wave64 zero-LDS `mul_mat_vec_f_cdna_m1` (`-19.2%` `mul_mat_vec_f`), `512 KiB` pinned `GGML_HIP_STAGED_H2D=1` + single-sync `FLAG_INPUT` copy + O(1) `GGML_HIP_GRAPH_FAST_REUSE=1` (inter-token host gaps `-68.6%` `Ink2` / `-71.8%` `35B-A3B`).
- **Wave 20 (`159cd237e`, EIR `840726c88`):** `GGML_HIP_GDN_SUBLAYER=1` default ON + 4-op `k_shexp_gate_mul_add_f32` (`GGML_HIP_SHEXP_GATE_FUSE=1`), cutting `35B-A3B` launches/tok `-31.7%` and GPU time `-16.74%`.

### Deferred Operator-Only Wrap-Up Steps
- Step 3 index pruning / archiving and Step 5 wiki compilation sweep are operator-only per `wrap-up.md` and intentionally deferred (run `index_state.py --check` read-only only).

---

## Checkpoint #12 — Wave 21 (`dad79160d`) & `C27-r7-GPU` Champion Candidate Advancement (2026-12-02)

### Summary
- **Wave 21A (`S1-GDN-READ-GETROWS-ELIDE` CLOSED `[x]` — `gdn-sublayer-plan.h`, `gdn-sublayer.cu`, `ggml-cuda.cu`, `tests/test-gdn-sublayer-plan.cpp`):** Elided single-consumer read-side `GET_ROWS` recurrent conv & SSM state copies directly inside `gdn_sublayer_cuda` for `B == 1` (`GGML_HIP_GDN_ELIDE_GETROWS=1`, default ON) using uniform SGPR row loads (`0` extra VGPRs, `0` spills) with graceful `GET_ROWS`-only rollback if any intervening node writes into the state cache (`+4` unit tests in `test-gdn-sublayer-plan`). `rocprofv3` confirmed `k_get_rows_float` on `35B tg16` dropped **`-98.7%` (`6.36 → 0.08 ms`, `1,037 → 17` calls = `-60` calls/tok; `794.8` total calls/tok vs `1,251` in Wave 19)**.
- **Wave 21B (AITER Audit Rank 1 — `ggml-cuda.cu` `ggml_cuda_install_gemm_down_override`):** Swept MI210 rocBLAS Tensile solutions across all S1 `pp512`/`pp2048` shapes (`1.04×–3.89×` op speedups, `rel_l2 <= 1.0e-6` verified across all 13 `27B`/`35B` shapes; dropped 3 noisy `Ink2` overrides after live A/B showed `-1.2%` on `Ink2 pp512`).
- **Wave 21C (`topk-moe-asm-gfx90a.cu`, REVERTED):** Live `rocprofv3` proved AITER `topksoftmax_4x256x8` (`5.00 ms`) beats `topk_moe_wave64<256,false>` (`9.14 ms`) by `4.14 ms` on `35B tg16`, so Wave 21C was reverted immediately (lifting `35B tg64` from `140.5 → 144.31 t/s`).
- **Permanent Champion Candidate Store Staged:** `/mnt/raid0/llm/kernels/builds/gpu-20261202-dad79160d-c27r7/` (`llama_version 10888`, `55/55` `SHA256SUMS` `5d6a9ec1...`, `$ORIGIN:/opt/rocm/lib` RUNPATH normalized, `verify_ggml_linkage.sh` PASS, `resources.json` `6,834` matched + `61` new `0` violations/`0` spills, `C27-r7-gpu.serving-config.json` written, `kernel-champion-and-promotion.md` updated; frozen `v10` untouched).

### Cumulative Bare 0-Env MI210 ABBA (`C27-r7-GPU` `dad79160d` vs `C27-r6` `339922d77`)
Receipt: `epyc-inference-research` `fb7f861ea` (`S1-WAVE21-GPU-BW-ABBA-MI210.json`, `S1-WAVE21-dad79160d.patch`, `C27-R7-GPU-CHAMPION-BUILD-MANIFEST.json`).

| Model | Workload | `C27-r6` `339922d77` | **`C27-r7-GPU` `dad79160d`** | Delta | Parity / VRAM |
|---|---|---:|---:|---:|---|
| `35B-A3B` | bench `tg64` | `96.47 t/s` | **`144.31 t/s`** (`144.44 / 144.19`) | **`+49.60%`** | bare 0-env |
| `35B-A3B` | bench `pp16` / `pp512` | `465.44 / 2485.05` | **`653.24 / 2629.41 t/s`** | **`+40.35% / +5.81%`** | `pp32 515.92 (-0.09%)` |
| `35B-A3B-MTP` | served `np=1` / `np=4` sum | `123.52 / 275.82` | **`148.09 (B1 153.39) / 335.38 (B1 342.22)`** | **`+19.89% / +21.59%`** | `38.7 / 39.5 GiB` |
| `27B-Q8_0` | bench `pp512` / `pp2048` | `983.02 / 1300.96` | **`1246.42 / 1535.49 t/s`** | **`+26.80% / +18.03%`** | `pp32 586.66 (+58.86%)` |
| `27B-Q8_0` | served pure `np=1` | `31.32 t/s` | **`36.96 t/s`** (`B1 37.03`) | **`+18.01%`** | bit-exact `0x320548ad7ae4`, `29.6 GiB` |
| `27B+DF2` | served `np=1` / `np=4` sum | `77.17 / 140.56` | **`82.60 (B2 84.24) / 193.14 (B2 200.17)`** | **`+7.04% / +37.41%`** | bit-exact `0x320548ad7ae4`, `35.0 / 39.0 GiB` |
| `Ink2-IQ3_S` | bench `tg64` / `pp512` | `68.14 / 1173.45` | **`76.52 / 1196.04 t/s`** | **`+12.30% / +1.92%`** | `pp16 +15.52%`, `pp32 +16.01%` |
| `Ink2+dspark` | served `np=1` / `np=4` sum | `89.62 / 98.91` | **`92.26 / 108.99 (B2 113.79)`** | **`+2.95% / +10.19%`** | `np=1` bit-exact `0x05107cd26dba`, `22.2 / 22.7 GiB` |
