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

---

## Checkpoint #13 — Wave 22 (`d3c836d57`) & Automatic `C27-r8-GPU` Champion Candidate Advancement (2026-12-02)

### Summary
- **Wave 22A (`mmq-q8-mf.cu`, `ggml-cuda.cu` — `I8PC` Direct-M1 + Fused GLU + Auto Wide `I8PC_F16_DIRECT`):**
  - Added 5 zero-spill `q8pc` kernels (`q8pc_direct_m1_nosk` `34 VGPR / 8 w/s`, `q8pc_direct_m1_nosk_r8` `45 VGPR / 8 w/s`, `q8pc_direct_m1_glu` `43 VGPR / 8 w/s`, `q8pc_mul_mat_det_glu` `118 VGPR / 4 w/s`, `q8pc_mul_mat_det_glu_m32` `122 VGPR / 3 w/s`), widened `I8PC_F16_DIRECT` to `n >= 129` and auto-enabled it whenever `GGML_HIP_I8PC=1` is set (keeping `q8pc_shape_ok` strictly scoped to `K in {5120, 6144, 17408}` after `35B` smoke proved `q8m1_gemv` beats `I8PC` on `35B` skinny shapes).
  - **Multi-batch KLD vs `27b_i8pc_base_c16.logits`:** `ub=512` `Mean PPL 7.4581 vs 7.4645` (`-0.086%`), `Same top p 99.51%`, `EAR full vocab 99.54%`; `ub=16` `EAR 99.11%` (beats `I8PC=0` `ub=16` `98.73%`); `ub=1` (`M=1` direct kernels) **`Same top p 100.00%`, `Median KLD 0.000103`, `EAR 99.33%`** (beats `I8PC=0` `ub=1` `99.04%`).
- **Wave 22B-1 (`argmax.cu`):** Multi-WG vectorized `float4` 2-stage `argmax_f32` (`argmax_f32_stage1` `20 VGPR / 8 w/s` + `argmax_f32_stage2` `11 VGPR / 8 w/s`, exact lowest-index tie-breaking via `ctx.pool()`). `rocprofv3` confirmed `248,320`-vocab `M=1` argmax dropped **`101.9 → 12.8 us` (`7.93×` faster, `-89.1 us/tok`)**.
- **Wave 22B-2 (`ggml-cuda.cu`):** 512-thread preloaded 7-op `k_shexp_gate_add_rms_norm_mul_f32` (`30 VGPR, 32 B LDS, 8 w/s, 0 spills`, `GGML_HIP_SHEXP_NORM_FUSE=1` default ON) fusing `MUL_MAT(w_shexp) → SIGMOID → MUL(shexp_out) → ADD(moe_out) → ADD(residual) → RMS_NORM → MUL(norm_w)` with 2 outputs (`dst_res`, `dst_norm`). `rocprofv3` confirmed `680/680` hits (`-40` launches/tok on `35B-A3B`, `6.35 → 3.93 ms`).
- **Wave 22C (`q8m1-gemv-plan.h`, `mmq-q8-m1.cu`):** Added `YT=1` specialization (`q8m1_gemv<1, true>` `61 VGPR / 8 w/s`, `q8m1_gemv<1, false>` `42 VGPR / 8 w/s`) for `has_gate && N <= 1024` and `!has_gate && N <= 512` (doubling WGs on `35B` `shexp gate+up` & `attn_k/v` from `64 → 128` for full 104-CU saturation; `shexp gate+up` dropped `8.99 → 7.28 us`).
- **Permanent Champion Candidate Store Staged:** `/mnt/raid0/llm/kernels/builds/gpu-20261202-d3c836d57-c27r8/` (`llama_version 10889`, `60/60` `SHA256SUMS` `d30ab527...`, `$ORIGIN:/opt/rocm/lib` RUNPATH normalized in 60 ELFs, `verify_ggml_linkage.sh` 4/4 PASS, `resources.json` `c8a2ae76c671f2f4` `6,895` matched + `21` new `0` violations/`0` spills, `10/10` ROCm0 TBO PASS, `4/4` CPU unit suites PASS, [`C27-r8-gpu.serving-config.json`](../../docs/reference/kernel-manifests/serving-configs/C27-r8-gpu.serving-config.json) written).

### MI210 ABBA (`C27-r8-GPU` `d3c836d57` vs `C27-r7-GPU` `dad79160d` + `27B` `GGML_HIP_I8PC=1`)
Receipt: `epyc-inference-research` `3a318799b` (`S1-WAVE22-GPU-BW-ABBA-MI210.json`, `S1-WAVE22-d3c836d57.patch`, `C27-R8-GPU-CHAMPION-BUILD-MANIFEST.json`).

| Model | Workload | Baseline | **`C27-r8-GPU` `d3c836d57`** | Delta | Parity / VRAM |
|---|---|---:|---:|---:|---|
| `35B-A3B` | bench `tg64` (ABBA / warm r5) | `142.34 t/s` | **`144.45 t/s` (warm r5 `148.26`)** | **`+1.48%` (`+53.7%` vs `C27-r6`)** | `pp16 +2.53%` (`631.13`), `pp512 +0.83%` (`2634.14`) |
| `35B-A3B-MTP` | served `np=1` (0-env) | `134.31 t/s` | **`144.35 t/s`** (`B2 145.39`) | **`+7.48%`** | `38.7 GiB` (`np=4` `319.58` / `251.10` agg) |
| `27B-Q8_0` | bench `tg64` (0-env) | `36.70 t/s` | **`37.34 t/s`** | **`+1.72%`** | `pp512 +0.18%` (`1247.27`) |
| `27B-Q8_0` | served pure `np=1` (0-env) | `37.12 t/s` | **`37.56 t/s`** | **`+1.19%`** | `0x79071c6cba73` (matches DF2!), `29.6 GiB` |
| `27B+DF2` (`n=7`) | served `np=1` / `np=4` (0-env) | `84.88 / 180.00` | **`85.72 / 183.09` (`144.76` agg)** | **`+0.98% / +1.72% (+2.85% agg)`** | 100% bit-exact `0x79071c6cba73`, `35.0 / 39.0 GiB` |
| **`27B-Q8_0` (`I8PC=1`)** | **served pure `np=1`** | `37.41 t/s` (`I8PC=0`) | **`40.62 t/s`** (**`B1 40.88`**) | **`+8.57%` (`+29.7%` vs `C27-r6`)** | deterministic `0xb742fbaea4e9`, `EAR 99.54%`, `29.8 GiB` |
| **`27B+DF2` (`I8PC=1`)** | **served `np=1` (`n=7`)** | `84.59 t/s` (`I8PC=0`) | **`87.67 t/s`** (**`B2 88.73`**) | **`+3.63%`** | deterministic `0xb742fbaea4e9`, `acc 0.3448`, `35.1 GiB` |
| `Ink2+dspark` | served `np=1` (0-env) | `74.50 t/s` | `73.97 t/s` | `-0.71%` | 100% bit-exact `0x8a231c1a11bd`, `22.2 GiB` |

### Next Target (Wave 23)
1. **`Ink2` Wave 9 Blueprint (`INK2-CPY-GETROWS-WAVE9-BLUEPRINT.json`):** Extend `try_match_rel_bias_fa_mask` to the chunked `SET_ROWS` loop (`inkling2.cpp:453-479`) + vectorized `k_ink2_rel_bias_fa_mask_v2` (`-32.15%` 32K GPU time, `0` spills, `8 w/s`).
2. **`35B-A3B` 24-Op MoE-Reduce + Shexp + Residual + RMSNorm Mega-Fusion:** Reorder `ffn_shexp` before `build_moe_ffn` in `qwen35moe.cpp` (1-line exact reorder) and fold `moe_weighted_reduction` directly into 512T `k_shexp_gate_add_rms_norm_mul_f32` (`-40` more launches/tok, `-180 us/tok`, pushing `35B tg64` past `150+ t/s`!).
3. **`27B I8PC` `q8pc_mul_mat_m32_det_r64`:** 64-row paired `M=17..32` I8PC kernel so `27B+DF2 np=4` (`M=32`) matches `np=1`'s `+4–8%` I8PC win!

---

## Checkpoint #14 — Wave 23 (`273ee24c3`) & Automatic `C27-r9-GPU` Champion Candidate Advancement (2026-12-02)

### Summary
- **Wave 23A (`qwen35moe.cpp`, `ggml-cuda.cu` — 23-Op MoE-Reduce + Shared-Expert + Residual + RMSNorm Mega-Fusion):**
  - Reordered `ffn_shexp` (`build_ffn`) before `moe_out` (`build_moe_ffn`) in `qwen35moe.cpp` (both main decoder & MTP; exact mathematical equivalence) with `ggml_build_forward_expand(gf, ffn_shexp)`, placing `moe_weighted_reduction` (`16` nodes) strictly contiguous before the 7-op `shared_gate → sigmoid → mul → add → residual → rms_norm → mul` tail.
  - Added 512-thread preloaded `k_moe_red_shexp_add_rms_norm_mul_f32` (`30 VGPR, 32 B LDS, 8 w/s, 0 spills`, `GGML_HIP_MOE_SHEXP_NORM_FUSE=1` default ON) that reduces all 8 L2-resident experts in registers overlapped with `dot(w_shexp, x)` before the first barrier. `rocprofv3` confirmed `680/680` hits (`moe_weighted_reduction_f32_vec4` dropped `680 → 0`, `-2.34 ms` saved, `-40` launches/tok on `35B-A3B`).
- **Wave 23B (`mmq-q8-mf.cu` — `q8pc_mul_mat_det_r64_m32`):**
  - Added 64-row paired `M=17..32` deterministic Stream-K I8PC kernel (`140 VGPR, 19,968 B LDS, 3 w/s, 0 spills`). Verified `27B I8PC=1 ub=32` KLD (`Same top p 98.922%`, `Median KLD 0.000191`, `EAR full vocab 99.152%`, `Pinsker pass`), lifting `27B+DF2 np=4 I8PC=1` to **`180.51 t/s`** (`+1.25%` vs `I8PC=0`, deterministic).
- **Wave 23C (`mmq-q8-m1.cu`, `mmq-q8-m1.cuh`, `ggml-cuda.cu`, `qwen35moe.cpp`, `qwen35.cpp` — `q8m1_gemv_pair`):**
  - Added twin small-N (`N <= 512`) natural-Q8_0 `M=1` GEMV fusion (`q8m1_gemv_pair<AUX>`, `grid.y = 2`, `42 VGPR, 8,064 B LDS, 8 w/s, 0 spills`, `GGML_HIP_Q8_M1_PAIR=1` default ON) with contiguous `ggml_build_forward_expand` on `ssm_beta+ssm_alpha` (`35B` & `27B`) and `Kcur+Vcur` (`35B`). `rocprofv3` confirmed `680/680` hits (`q8m1_gemv<1,false>` `1,360 → 0`, `-3.66 ms` saved, `-40` launches/tok on `35B-A3B` and `-48` launches/tok on `27B`; also cleared the last `1/48` C7R GDN fallback on `27B`). `35B tg16` is now down to **`645` kernel launches/tok** (`-48.4%` vs Wave 19's `1,251`!).
- **Permanent Champion Candidate Store Staged:** `/mnt/raid0/llm/kernels/builds/gpu-20261202-273ee24c3-c27r9/` (`llama_version 10890`, `63/63` `SHA256SUMS` `ff9f5d61...`, `$ORIGIN:/opt/rocm/lib` RUNPATH normalized in 63 ELFs, `verify_ggml_linkage.sh` 4/4 PASS, `resources.json` `f55ae88299d25aeb` `6,916` matched + `5` new `0` violations/`0` spills, `10/10` ROCm0 TBO PASS, `4/4` CPU suites PASS, [`C27-r9-gpu.serving-config.json`](../../docs/reference/kernel-manifests/serving-configs/C27-r9-gpu.serving-config.json) written).

### MI210 ABBA (`C27-r9-GPU` `273ee24c3` vs `C27-r8-GPU` `d3c836d57` + `27B` `GGML_HIP_I8PC=1`)
Receipt: `epyc-inference-research` `5d6544b77` (`S1-WAVE23-GPU-BW-ABBA-MI210.json`, `S1-WAVE23-273ee24c3.patch`, `C27-R9-GPU-CHAMPION-BUILD-MANIFEST.json`).

| Model | Workload | `C27-r8-GPU` `d3c836d57` | **`C27-r9-GPU` `273ee24c3`** | Delta | Parity / VRAM |
|---|---|---:|---:|---:|---|
| `35B-A3B` | bench `tg64` (ABBA / r5) | `147.83 t/s` | **`154.25 t/s` (r5 `154.78`)** | **`+4.34%` (`+59.9%` vs `C27-r6`)** | `pp16 +2.64%` (`631.18`), `pp512 +0.28%` (`2638.07`) |
| `35B-A3B-MTP` | served `np=1` (0-env) | `145.76 t/s` | **`148.12 t/s`** (`B2 150.07`) | **`+1.62%`** | 100% bit-exact `0xd330eaa7d413`, `38.7 GiB` |
| `35B-A3B-MTP` | served `np=4` (0-env) | `341.44 sum / 264.88 agg` | **`340.31 sum / 270.00 agg`** | **`+1.93%` agg** | `B2 345.68 sum`, `39.5 GiB` |
| `27B-Q8_0` | bench `tg64` (0-env) | `37.19 t/s` | **`38.08 t/s`** | **`+2.39%` (`+24.2%` vs `C27-r6`)** | bare 0-env |
| `27B-Q8_0` | served pure `np=1` (0-env) | `37.72 t/s` | **`38.05 t/s`** (`B1 38.32`) | **`+0.89%`** | 100% bit-exact `0x79071c6cba73`, `29.6 GiB` |
| `27B+DF2` (`n=7`) | served `np=1` / `np=4` (0-env) | `85.86 / 173.34` | **`85.80 / 175.68`** | `-0.08% / +1.34%` | 100% bit-exact `0x79071c6cba73`, `35.0 / 39.0 GiB` |
| **`27B-Q8_0` (`I8PC=1`)** | **served pure `np=1`** | `38.22 t/s` (`I8PC=0`) | **`41.27 t/s`** (**`B2 41.45`**) | **`+7.95%` (`+31.8%` vs `C27-r6`)** | deterministic, `EAR 99.54%`, `29.8 GiB` |
| **`27B+DF2` (`I8PC=1`)** | **served `np=1` / `np=4` (`n=7`)** | `84.67 / 178.28` (`I8PC=0`) | **`87.23 / 180.51`** | **`+3.02% / +1.25%`** | deterministic (`r64_m32`), `35.1 / 39.2 GiB` |
| `Ink2+dspark` | served `np=1` / `np=4` (0-env) | `74.94 / 113.49` | **`76.53 / 117.70` (`93.82` agg)** | **`+2.12% / +3.71% (+4.82% agg)`** | `np=1` bit-exact `0x8a231c1a11bd`, `22.2 / 22.7 GiB` |

---

## Checkpoint #15 — Wave 24 (`932491382`) & Automatic `C27-r10-GPU` Champion Candidate Advancement (2026-12-02)

### Summary
- **Wave 24A (`argmax.cu`, `norm.cu` — Non-Div-4 Multi-WG Argmax + Unrolled `ncols=5120` Residual-Norm):**
  - Relaxed `argmax.cu` multi-WG `float4` guard to `((ne00 & 3) == 0 || nrows == 1)`, cutting `Ink2` `M=1` `argmax` **`44.05 → 13.76 us` (`3.20×` faster, bit-exact)**.
  - Added compile-time unrolled 5-register `ak_add_rms_norm_mul_f32_5120` (`21 VGPR, 0 LDS, 8 w/s, 0 spills`), eliminating global `sum[col]` re-reads and cutting `27B` norm **`6.95 → 4.53 us` (`15.01 → 9.78 ms`, `-5.23 ms` on `27B tg16`, 100% bit-exact)**.
- **Wave 24B (`set-rows.cu`, `unary.cu`, `llama-graph.cpp`, `ggml-cuda.cu` — Full-Attention `FWHT+SET_ROWS(64)` & `CONT+SIGMOID+MUL`):**
  - Reordered `v_cur` immediately before `cpy_v` in `llama-graph.cpp` (`build_attn` & `build_attn_kv_store`, mathematically exact) and added wave64 `k_fwht_set_rows_q8_0<64>` (`21 VGPR, 0 LDS, 8 w/s, 0 spills`, `GGML_HIP_FWHT_SET_ROWS_FUSE=1` gated to `hadamard_n == 64 && T <= 32` after `rocprofv3` + toggle ABBA proved `N=64` runs `4.79 us` vs `9.16 us` unfused `1.91×` while `N=256` was `9.72 us`).
  - Added `k_sigmoid_mul_strided_3d_vec4_f32` (`22 VGPR, 0 LDS, 8 w/s, 0 spills`, `GGML_HIP_GATE_SIGMOID_FUSE=1` default ON), eliminating **100% of `cpy_scalar`** on `35B` (`170 → 0`) and `27B` (`272 → 0`).
- **Wave 24C (`mmvq.cu`, `inkling2-fuse.cu`, `norm.cu`, `unary.cu` — Capture-Scoped `q8_1` Producer Cache for `Ink2`):**
  - Exposed `ggml_cuda_mmvq_q8_1_graph_cache_alloc` (`GGML_HIP_Q8_1_PRODUCER_FUSE=1` default ON, HIP graph capture only) and fused direct `q8_1` emission into `k_ink2_situ_q8_1` (`12 VGPR / 8 w/s`), `k_ink2_rms_norm_3x_e2304_q8_1` (`19 VGPR / 8 w/s`, 576T `float4` + 3-DPP), `k_ink2_mix_e2304_1pass` (`52 VGPR / 8 w/s`), `k_rms_norm_mul_e2304_q8_1` (`19 VGPR / 8 w/s`), and `k_unary_mul_q8_1_f32<sigmoid>` (`16 VGPR / 8 w/s`).
  - `rocprofv3` confirmed `Ink2` `quantize_q8_1*` calls plummeted **`4,180 → 676` (`-3,504` launches, `18.82 → 3.01 ms`, total `Ink2 tg16` GPU time `213.98 → 198.96 ms`, `+7.55%`)** while KLD vs unfused `INK2_FUSE=0` ground truth (`PPL 6.9580`) **improved** over `C27-r9-GPU` (`Mean PPL 7.0621 → 6.9966`, `Mean KLD 0.002377 → 0.002243`, `Max KLD 0.1680 → 0.0909` `-46%`, `Median Δp = 0.000%`).
- **Permanent Champion Candidate Store Staged:** `/mnt/raid0/llm/kernels/builds/gpu-20261202-932491382-c27r10/` (`llama_version 10891`, `70/70` `SHA256SUMS` `fdc19019...`, `$ORIGIN:/opt/rocm/lib` RUNPATH normalized in 70 ELFs, `verify_ggml_linkage.sh` 4/4 PASS, `resources.json` `94d6a831e237c94c` `6,921` matched + `16` new `0` violations/`0` spills/all `8 w/s`, `11/11` ROCm0 TBO PASS, `4/4` CPU suites PASS, [`C27-r10-gpu.serving-config.json`](../../docs/reference/kernel-manifests/serving-configs/C27-r10-gpu.serving-config.json) written).

### MI210 ABBA (`C27-r10-GPU` `932491382` vs `C27-r9-GPU` `273ee24c3`)
Receipt: `epyc-inference-research` `73d09a5a2` (`S1-WAVE24-GPU-BW-ABBA-MI210.json`, `S1-WAVE24-932491382.patch`, `C27-R10-GPU-CHAMPION-BUILD-MANIFEST.json`).

| Model | Workload | `C27-r9-GPU` `273ee24c3` | **`C27-r10-GPU` `932491382`** | Delta | Parity / VRAM |
|---|---|---:|---:|---:|---|
| `27B-Q8_0` | bench `tg64` (0-env) | `37.85 t/s` | **`38.45 t/s`** | **`+1.57%`** | `pp16 +0.90%`, `pp512 +0.65%` |
| `27B-Q8_0` | served pure `np=1` (0-env) | `37.88 t/s` | **`38.65 t/s`** | **`+2.03%`** | 100% bit-exact `0x79071c6cba73`, `29.6 GiB` |
| `27B+DF2` (`n=7`) | served `np=1` (0-env) | `85.09 t/s` | **`90.08 t/s`** (`B1 91.17`) | **`+5.86%`** (`+5.53%` agg) | 100% bit-exact `0x79071c6cba73`, `35.0 GiB` |
| `27B+DF2` (`n=7`) | served `np=4` (0-env) | `178.09 / 136.49` | **`186.54 / 146.14`** | **`+4.74% sum / +7.07% agg`** | 100% bit-exact `0x79071c6cba73`, `39.0 GiB` |
| **`27B-Q8_0` (`I8PC=1`)** | **served pure `np=1`** | `41.47 t/s` | **`41.84 t/s`** (**`B2 42.09`**) | **`+0.87%` (`+33.6%` vs `C27-r6`)** | deterministic, `29.8 GiB` |
| **`27B+DF2` (`I8PC=1`)** | **served `np=1` / `np=4`** | `89.14 / 175.78` | **`91.52 / 186.30` (`147.65` agg)** | **`+2.66% / +5.98% (+11.08% agg)`** | deterministic, `35.1 / 39.2 GiB` |
| `35B-A3B` | bench `tg64` / `pp512` (0-env) | `152.30 / 2669.41` | **`152.95 / 2676.26`** | **`+0.43% / +0.26%`** | `pp16 +0.57%` (`609.08`) |
| `35B-A3B-MTP` | served `np=1` / `np=4` (0-env) | `149.00 / 331.52` | **`149.90 / 335.56` (`266.16` agg)** | **`+0.61% / +1.22% (+0.81% agg)`** | `np=1` bit-exact `0xd330eaa7d413`, `38.7 / 39.5 GiB` |
| `Ink2-IQ3_S` | bench `tg64` / `pp16` (0-env) | `75.06 / 272.97` | **`77.60 / 292.29`** | **`+3.38% / +7.08%`** | `KLD 0.002243` (better than `C27-r9` `0.002377`) |
| `Ink2+dspark` | served `np=1` / `np=4` (0-env) | `76.45 / 91.24 agg` | **`95.47 / 93.96 agg`** | **`+24.87% / +2.98% agg`** | `22.2 / 22.7 GiB` |


## Wave 25 -> `C27-r11-GPU` Champion Candidate Advancement (`cf181197d`, `llama_version 10892`)

- **Permanent GPU Store:** `/mnt/raid0/llm/kernels/builds/gpu-20261202-cf181197d-c27r11/` (`269/269` `SHA256SUMS` `d77aae48...`, `264` ELFs `$ORIGIN:/opt/rocm/lib`, `verify_ggml_linkage.sh` 4/4 PASS, `resources.json` `f938d046...`, `6,937` matched + `8` new, `0` violations / `0` spills / all `8` w/s, `12/12` ROCm0 TBO PASS incl. `ROPE 428/428`, `4/4` CPU suites PASS, `rocm-smi` `mclk=1600 MHz / sclk=1700 MHz / 300 W`; frozen `v10` untouched).
- **Serving Config & Receipts (`epyc-inference-research` `19bab3b5b`):** `docs/reference/kernel-manifests/serving-configs/C27-r11-gpu.serving-config.json`, `repos/epyc-inference-research/data/c26-campaign-20261130/{C27-R11-GPU-CHAMPION-BUILD-MANIFEST.json,S1-WAVE25-GPU-BW-ABBA-MI210.json,S1-WAVE25-cf181197d.patch}`.
- **Four zero-spill bit-exact Wave 25 wins:**
  1. **25A (`mmvf.cu`, `inkling2.cpp`, `ggml-cuda.cu`):** Flat-grid zero-waste `mul_mat_vec_f_cdna_m1_pair<T>` (`GGML_HIP_MMVF_M1_PAIR=1`, `grid(n0+n1, 1, 1)`, distinct `src1` + `inkling2.cpp` `M=1` `r+sinks` adjacency -> `952/952` BF16 pairs on `Ink2`, `-3.85 ms` / `-952` launches).
  2. **25B (`topk-moe.cu`):** `topk_moe_wave64` `ds_swizzle(16,8,4)` + early-clobber DPP `(2,1)` argmax (`Ink2` `11.47 -> 10.64 us`, bit-exact).
  3. **25C (`rope.cu`, `ggml-cuda.cu`):** 1-wave64 zero-LDS `k_rms_norm_mul_rope_multi_256<64|128|256>` with exact 4-quadrant RMS sum + `ggml_cuda_check_fusion_memory_ranges` (`GGML_HIP_NORM_ROPE_FUSE=1`, `1.75x` faster, `-340`/`-544` launches on `35B`/`27B`, 100% bit-exact `0xd330eaa7d413` & `0x79071c6cba73`).
  4. **25D (`fattn-gqa-verify.cu`, `ggml-cuda.cu`):** Fused `gv_merge_fwht64_kernel` & `gv7_merge_fwht64_kernel` (`GGML_HIP_GV_FWHT64_FUSE=1`, `1.92x` faster, `-170`/`-272` launches, bit-exact).

| Model | Workload | `C27-r10-GPU` `932491382` | **`C27-r11-GPU` `cf181197d`** | Delta | Parity / VRAM |
|---|---|---:|---:|---:|---|
| `35B-A3B` | bench `tg64` / `pp16` / `pp512` (0-env) | `150.50 / 626.13 / 2667.44` | **`155.55 / 635.39 / 2678.04`** | **`+3.36% / +1.48% / +0.40%`** | `0` spills |
| `35B-A3B-MTP` | served `np=1` / `np=4` (0-env) | `149.47 / 342.35 (267.64 agg)` | **`151.56 / 343.26 (270.20 agg)`** | **`+1.40% / +0.27% (+0.96% agg)`** | `np=1` 100% bit-exact `0xd330eaa7d413`, `38.7 / 39.5 GiB` |
| `27B-Q8_0` | bench `tg64` / `pp32` / `pp512` (0-env) | `38.50 / 568.67 / 1243.31` | **`38.92 / 581.31 / 1263.56`** | **`+1.12% / +2.22% / +1.63%`** | `0` spills |
| `27B-Q8_0` | served pure `np=1` (0-env) | `38.38 t/s` | **`38.97 t/s`** | **`+1.52%`** (`+24.4%` vs `C27-r6`) | 100% bit-exact `0x79071c6cba73`, `29.6 GiB` |
| `27B+DF2` (`n=7`) | served `np=1` / `np=4` (0-env) | `89.88 / 170.02 (136.85 agg)` | **`90.11 / 179.88 (146.14 agg)`** | **`+0.26% / +5.80% (+6.79% agg)`** | `np=1` bit-exact `0x79071c6cba73`, `35.0 / 39.0 GiB` |
| `27B` (`I8PC=1`) | served pure `np=1` / `DF2 np=1` | `40.28 / 89.59` | **`40.80 (B2 41.82) / 90.74 (B2 92.43)`** | **`+1.29% / +1.28% (+2.17% agg)`** | bit-exact vs r10 I8PC, `29.8 / 35.1 GiB` |
| `Ink2-IQ3_S` | bench `tg64` / `pp16` (0-env) | `77.62 / 294.04` | **`79.42 / 295.00`** | **`+2.31% / +0.33%`** | flat-grid 952/952 BF16 pairs |
| `Ink2+dspark` | served `np=1` / `np=4` (0-env) | `97.41 / 115.41 (86.60 agg)` | **`96.80 (B2 97.82) / 135.06 (96.37 agg)`** | **`-0.63% / +17.03% (+11.28% agg)`** | `np=1` 100% bit-exact `0x4f7707f996c1`, `22.2 / 22.7 GiB` |


## Wave 26A -> `C27-r12-GPU` Champion Candidate Advancement (`9025436f2`, `llama_version 10893`) + Negative Closures

- **Permanent GPU Store:** `/mnt/raid0/llm/kernels/builds/gpu-20261202-9025436f2-c27r12/` (`273/273` `SHA256SUMS` `ae89a1b4...`, `$ORIGIN:/opt/rocm/lib` RUNPATH normalized, `verify_ggml_linkage.sh` 4/4 PASS, `resources.json` `1c7bcb81...`, `6,941` matched + `19` new / `4` removed, `0` violations / `0` spills / all `8` w/s, `12/12` ROCm0 TBO `5,535/5,535` PASS, `5/5` CPU ctests PASS, `rocm-smi` `mclk=1600 MHz / sclk=1700 MHz / 300 W`; frozen `v10` untouched).
- **Serving Config & Receipts (`epyc-inference-research` `d345bbc82`):** `docs/reference/kernel-manifests/serving-configs/C27-r12-gpu.serving-config.json`, `repos/epyc-inference-research/data/c26-campaign-20261130/{C27-R12-GPU-CHAMPION-BUILD-MANIFEST.json,S1-WAVE26A-GPU-BW-ABBA-MI210.json,S1-WAVE26-9025436f2.patch,MMVQ-GCN-NWARPS-NONQ8-1-MI210.json,DF2-HIPGRAPH-VERIFY-1-PROBE-MI210.json}`.
- **Wave 26A (`q8_m1_preq` Producer-Fused L2-Hot Pre-Quantized 1-Wave64 Zero-LDS Q8_0 MoE & MF6 GEMV):**
  - Persistent `128 KiB` `{aq, ad}` cache (`common.cuh`, `ggml-cuda.cu`, `mmq-q8-m1.cuh`) with overlap invalidation and `I8PC=1 K=5120` claim guard.
  - Producer-fused `{aq, ad}` emission in `ak_add_rms_norm_mul_f32<1024>` (`22 VGPR`), `ak_add_rms_norm_mul_f32_5120` (`22 VGPR`), and `k_moe_red_shexp_add_rms_norm_mul_f32` (`32 VGPR`).
  - Zero-LDS 1-wave64 MoE consumers (`q8_moe_m1_w64_preq<1,true>/<2,false>/hw16`, cache-hit-only `allow_launch=false`; `35B` MoE gate+up `19.79 -> 16.93 us` `-14.5%`, `1,053 GB/s`) and MF6 consumers (`q8mf6_direct_m1_nosk_preq/r8/ksplit<2>/glu`, standalone quant gated to `>=24 MiB` weights; `58.47 -> 51.66 us` `-11.6%`, `lm_head 1,384 GB/s`).
  - `rocprofv3` hardware kernel total: `35B-A3B -3.78 ms (+3.30%)`, `27B -7.16 ms (+1.37%)`.
- **Same-Cycle Negative Closures / Reverts:**
  - **`MMVQ-GCN-NWARPS-NONQ8-1` CLOSED `[x]` (`STOP-ON-FUTILITY`):** 3-round ABBA showed `nwarps=4` regressed `-6.07%..-26.27%` vs `nwarps=2` on 6/7 ops and lost `-7.65%..-37.07%` vs default zero-barrier `WPR` on 7/7 ops; `WPR c_nwarps=4` on `Ink2 tg64` gave `+0.38%` (below `+1.5%` & `>2x` spread gate). `mmvq.cu` reverted cleanly.
  - **Wave 26B (`DF2-HIPGRAPH-VERIFY-1` Multi-Bucket HIP Graph Pool REVERTED; box stays open):** `rocprofv3` probe confirmed host idle gap `>= 3%` (`27b_df2_np1 8.70% / 4.14% steady`, `ink2_dspark_np1 12.74% / 6.46% steady`), but pure `GGML_HIP_GRAPH_BUCKET_POOL` (`POOL_MAX>=2`) caused `Ink2` `ctx_tgt` parity drift (`0x4f7707f996c1 -> 0x6611fe7aa40a`, `-8.87%`) and regressed `35b_mtp_np4` (`-1.27%`) / `27b_df2_np4` (`-2.47%`). Cleanly reverted.

| Model | Workload | `C27-r11-GPU` `cf181197d` | **`C27-r12-GPU` `9025436f2`** | Delta | Parity / VRAM |
|---|---|---:|---:|---:|---|
| `35B-A3B` | bench `tg128` / `pp16` (0-env) | `154.57 / 641.40` | **`157.06 / 644.15`** | **`+1.60% / +0.43%`** | `pp512 2682.82 (-0.15%)` |
| `35B-A3B-MTP` | served `np=1` / `np=4` (0-env) | `150.81 / 340.05` | **`151.64 (pk 155.20) / 341.88 (pk 346.54)`** | **`+0.56% / +0.54%`** | `np=1` bit-exact `0xd330eaa7d413`, `38.7 / 39.5 GiB` |
| `27B-Q8_0` | bench `tg128` / `pp32` / `pp512` (0-env) | `37.70 / 571.78 / 1260.08` | **`38.95 / 571.47 / 1259.13`** | **`+3.30% / -0.05% / -0.08%`** | `0` spills |
| `27B-Q8_0` | served pure `np=1` / `I8PC=1` / `DF2 np=1` | `39.01 / 42.19 / 89.79` | **`38.63 / 42.04 / 89.56`** | `-0.97% / -0.36% / -0.26%` | 100% bit-exact (`0x79071c6cba73` / `0x423d3039898f`), `29.6 / 29.8 / 35.0 GiB` |
| `Ink2-IQ3_S` | bench `tg64` / `pp16` (0-env) | `78.94 / 295.82` | **`81.28 / 295.76`** | **`+2.96% / -0.02%`** | `0` spills |
| `Ink2+dspark` | served `np=1` (0-env) | `96.53 t/s` | **`96.82 t/s` (`pk 97.69`)** | **`+0.31%`** | 100% bit-exact `0x4f7707f996c1`, `22.2 GiB` |


## Wave 27 -> `C27-r13-GPU` Champion Candidate Advancement (`a3d86069c`, `llama_version 10894`)

- **Permanent GPU Store:** `/mnt/raid0/llm/kernels/builds/gpu-20261202-a3d86069c-c27r13/` (`276/276` `SHA256SUMS` `d6f2c31f905faa448c92b2d3de69b968a019e8aaa536cdc1548d27d40d380e60`, `270` ELFs normalized to `$ORIGIN:/opt/rocm/lib`, `verify_ggml_linkage.sh` 4/4 PASS, `verify_llama_cpp.sh` PASS frozen `v10` untouched, `resources.json` `654979933cfbc87c` `REGRESSION GATE [PASS]`: `6,960` matched, `3` new `gv7_rows*` kernels, `0` removed, `0` violations, `1` improvement `gv7_mt_kernel<3>` `VSp 6->0`, ALL `10` `gv7_*` kernels `0` spills / `0` scratch; `ROCm0 test-backend-ops -b ROCm0 -o FLASH_ATTN_EXT` `3,446/3,446 PASS` incl. `kv=131072`, `tail=1000`, `ROWS_INPLACE`, `FWHT64`; `5/5` targeted CPU ctests PASS; `16c` WikiText-2 PPL `7.465 +/- 0.29446` vs `7.465 +/- 0.29446` `0.0000` exact match; `rocm-smi` `mclk=1600 MHz`, `sclk=1700 MHz`, `socclk=1090 MHz`, `power_cap=300 W`, thermal-gated `HBM <= 56 C`).
- **Serving Config & EIR Receipts (`epyc-inference-research` `e95d772ed`):** `docs/reference/kernel-manifests/serving-configs/C27-r13-gpu.serving-config.json`, `repos/epyc-inference-research/data/c26-campaign-20261130/{C27-R13-GPU-CHAMPION-BUILD-MANIFEST.json,S1-WAVE27-GPU-BW-ABBA-MI210.json,S1-WAVE27-a3d86069c.patch}`.
- **Wave 27 Changes (`ggml/src/ggml-cuda/fattn-gqa-verify.cu`):**
  1. **P1:** Coalesced 4-lane V-share (`5` VMEM loads `-58%`, `1.00x` L1 fetch) + branchless DPP/alignbyte word-streamed unpack (`-29` VGPRs).
  2. **P2/P3:** Unconditional clamped K/V software pipeline eliminating `vmcnt(0)` stalls + hoisted V prefetch + `NT=3` alpha-rescale guard (`if (__any(am != 1.0f))`) + `0` spills on `gv7_mt_kernel<3>` (`6->0`).
  3. **P3b:** 4-wave `float4` split-parallel unrolled `gv7_merge_kernel` & `gv7_merge_fwht64_kernel` (`-39%..-48%` merge latency, `0` spills, `8 w/s`).
  4. **P4:** `KPF-41 ROWS_INPLACE` support in RF7 (`gv7_rows_kernel` `Occ=3`, `gv7_rows_mt_kernel<2/3>` `Occ=1`, `0` spills, `GGML_HIP_VATTN_RF7_ROWS=1` default ON — closes the `fattn-gqa-verify.cu:1825 RF7 kv_rows` guard from `FA-MMA-DEQ-D512-1`).
- **Short-Context Parity:** `27b_pure_np1` (`0x79071c6cba73` exact), `27b_df2_np1` (`0x79071c6cba73` exact), `ink2_dspark_np1` (`0x4f7707f996c1` exact), `35b_mtp_np1` (`151.07 t/s` `+1.13%`, 1-ULP split-parallel merge order).

| Suite / Model | Workload | `C27-r12-GPU` `9025436f2` | **`C27-r13-GPU` `a3d86069c`** | Delta | Notes / GB/s / VRAM |
|---|---|---:|---:|---:|---|
| Op `bench_fa128k` | `27B_d32k_nq1` | `86.7 us` (`822.9` wall GB/s) | **`85.8 us`** (`830.8` wall / `986.0` GPU GB/s) | **`+0.96%`** | `7/7` shapes winning |
| Op `bench_fa128k` | `27B_d64k_nq1` | `147.2 us` (`969.0` wall GB/s) | **`142.2 us`** (`1003.1` wall / `1119.0` GPU GB/s) | **`+3.52%`** | — |
| Op `bench_fa128k` | `27B_d128k_nq1` | `259.4 us` (`1099.7` wall GB/s) | **`251.8 us`** (`1132.8` wall / `1201.2` GPU GB/s) | **`+3.01%`** | **`73.3%` HBM2e** |
| Op `bench_fa128k` | **`27B_d128k_nq8`** | `452.9 us` wall / `439.2 us` GPU (`649.5` GPU GB/s) | **`346.4 us` wall / `326.2 us` GPU (`874.3` GPU GB/s)** | **`+30.76%` wall / `+34.63%` GPU** | `823.5` wall GB/s |
| Op `bench_fa128k` | `35B_d64k_nq1` | `93.9 us` (`759.2` wall GB/s) | **`88.5 us`** (`805.7` wall / `951.8` GPU GB/s) | **`+6.13%`** | — |
| Op `bench_fa128k` | `35B_d128k_nq1` | `150.7 us` (`946.6` wall GB/s) | **`147.3 us`** (`967.9` wall / `1090.2` GPU GB/s) | **`+2.24%`** | — |
| Op `bench_fa128k` | **`35B_d128k_nq4`** | `180.9 us` (`788.0` wall GB/s) | **`167.6 us`** (`851.0` wall / `911.7` GPU GB/s) | **`+7.98%`** | — |
| `27B+DF2` | served `np=1 @ 35k` | `67.04 t/s` (`4.34` agg) | **`80.09 t/s`** (`4.86` agg) | **`+19.47%` decode / `+11.85%` wall agg** | `det=True`, `37.1 GiB` |
| `27B+DF2` | served `np=4 @ 5k` (`ROWS_INPLACE` `RF7_ROWS=0` vs `=1`) | `98.15 t/s` | **`103.94 t/s`** | **`+5.90%` sum / `+0.75%` agg** | controlled `RF7_ROWS`, `40.9 GiB` |
| `35B+MTP` | served `np=4 @ 7k` (`ROWS_INPLACE`) | `28.90 t/s` agg | **`34.66 t/s` agg** | **`+19.91%` wall agg** | `39.8 GiB` |
| `35B-A3B` | bench `tg32 @ d131072` | `116.22 t/s` | **`125.06 t/s`** | **`+7.60%`** | thermal-gated `HBM <= 56 C` |
| `27B-Q8_0` | bench `pp8 @ d131072` / `tg32 @ d65536` | `157.76 / 32.43` | **`159.75 / 32.83`** | **`+1.26% / +1.23%`** | thermal-gated `HBM <= 56 C` |


## Wave 28A (`C27-r14-GPU`, `FA-MMA-DEQ-D512-1` CLOSED `[x]`) + Wave 28B (`INK2-NVFP4-PI-DSPARK-EVAL-1` MI210 Arm)

- **Wave 28A -> `C27-r14-GPU` Champion Candidate (`bcf9c7783` / `llama_version 10895`, EIR `2dbf271bc`):**
  - **Permanent GPU Store:** `/mnt/raid0/llm/kernels/builds/gpu-20261202-bcf9c7783-c27r14/` (`279/279` `SHA256SUMS` `2323372ee9de15be357587e0b534d284337546712b89de83d0ce176628f54c32`, `$ORIGIN:/opt/rocm/lib` RUNPATH, `verify_ggml_linkage.sh` 4/4 PASS, `verify_llama_cpp.sh` PASS frozen `v10` untouched, `resources.json` `9904488fa34d90d9` `6,963/6,963` matched + `270` new, `0` violations, `0 B` static LDS / `<= 52.7 KiB <= 54 KiB` dynamic LDS).
  - **Serving Config & EIR Receipts:** `docs/reference/kernel-manifests/serving-configs/C27-r14-gpu.serving-config.json`, `repos/epyc-inference-research/data/c26-campaign-20261130/{C27-R14-GPU-CHAMPION-BUILD-MANIFEST.json,FA-MMA-DEQ-D512-1-MI210.json,S1-WAVE28A-bcf9c7783.patch}`.
  - **`FA-MMA-DEQ-D512-1` CLOSED `[x]` (`GGML_HIP_FA_MMA_Q=1` default ON):** Zero-extra-LDS (`+0 B`) CDNA2 wave64 DPP register-to-LDS dequantized MFMA FlashAttention (`flash_attn_ext_mma_q`) for `D=128/256/512/576` (`Q8_0/Q8_0`, `Q4_0/Q4_0`, asymmetric `F16K/Q8_0V`, and `D=576/512 F16/F16` MLA) eliminating `need_f16_K/V` scratch allocations (`-98.5%..-99.9%`).
  - **Verification & KLD:** TBO full `FLASH_ATTN_EXT 3,446/3,446 PASS` + `F16K/Q8_0V 4/4 PASS` + `hsk=512,hsv=512 17/17 PASS` + `hsk=576,hsv=512 49/49 PASS`; `16c` WikiText-2 KLD (`27B q8_0 KV`) `Same top p: 100.000 ± 0.000%`, `Mean Δp: -0.000%`, `RMS Δp: 0.001%`, `EAR: 99.998750%` (Pinsker pass, `KLD << 0.00001 << 0.0005`).
  - **Op & Real-Model ABBA:** `D512_q8_nq1` `265.1->217.5 us (1.22×)` (`32.03->0.03 MiB -99.9%`), `D512_q8_nq16` `416.9->416.6 us (1.00×)` (`32.50->0.50 MiB -98.5%`), `D512_q4_nq16` `449.6->420.4 us (1.07×)`, `D512_f16q8_nq16` UNLOCKED (`402.2 us, 0.50 MiB`), `D576_q8_nq1` `524.0->234.6 us (2.23×)`, `D576_q8_nq16` `3743.9->810.0 us (4.62×)`, `D576_q4_nq16` `3761.2->835.2 us (4.50×)`, `D576_f16_nq16` `3733.6->715.4 us (5.22×)`, `D256_q8_nq64` `1709.2->1555.5 us (1.10×)`, `D128/D256_f16q8` UNLOCKED (`797.9 / 811.5 us`); `27B pp512 @ d8192 +1.80%` (`1139.38->1159.91 t/s`), served `27B+DF2 np=4 sum +4.30%` (`173.10->180.54 t/s`) / `agg +1.64%` (`126.69->128.76 t/s`).
- **Wave 28B (`INK2-NVFP4-PI-DSPARK-EVAL-1` MI210 GPU Arm — `INK2-NVFP4-MI210-C27R13.json`, `C27-r13-GPU` `a3d86069c`, EIR `2dbf271bc`):**
  - `Inkling-2-Mini-NVFP4` (`16.42 GiB / 17.63 GB`): `16c` WikiText-2 PPL `8.7457 ± 0.34483` vs `IQ3_S-hip100` `9.0087 ± 0.35293` (`-0.263` better).
  - 48-looped-layer VRAM verified: `23.76 GiB` (`-c 32k` plain), `27.79 GiB` (`+ dspark_n3`), `28.32 GiB` (`np=4`), `42.01 GiB <= 64 GiB` all-HBM (`-c 131072 q8_0 KV + dspark_n8`, `46.33 t/s` sum).
  - Throughput: `d0 pp512 1106.34 / tg64 68.67 t/s` (`d8192 pp512 823.45 / tg64 52.92`), served `-c 32k np=1` `plain 70.04` / `dspark_n3 73.90 t/s` (`alpha=0.3881 > IQ3_S 0.3429`) / `dspark_n8 58.98` (`np=4 88.24` sum / `68.87` agg).
  - `rocprofv3` hotspot identified: `23.5%` (`57.34 ms`: `35.33 ms` + `22.01 ms`) in generic multi-barrier `mul_mat_vec_q<GGML_TYPE_NVFP4>` because `NVFP4` is not yet in `WPR`/`mmid-compact` -> Wave 29A target.


## Wave 29A (`C27-r15-GPU`, `INK2-NVFP4-CDNA2-WPR-1` + `k_ink2_ctrl_apply_batched` Bugfix) + Wave 29B (`INK2-INLINE-BIAS-COMPACT-1` CLOSED `[x]`)

- **Permanent GPU Store (`C27-r15-GPU`, `a8ae93177` / `llama_version 10896`, EIR `5602bcf5b`):** `/mnt/raid0/llm/kernels/builds/gpu-20261202-a8ae93177-c27r15/` (`296/296` `SHA256SUMS` `14109d4a36484274cd9b1639b634eacf14fa4300fd58588b23e66e1c6620b816`, `276` ELFs `$ORIGIN:/opt/rocm/lib`, `4/4` `verify_ggml_linkage.sh` PASS, `verify_llama_cpp.sh` PASS, frozen `v10` untouched; `resources.json` `6f22a2e1d6d031cb18f4f83854dbac46f913db692c0419045dfe51e3871503fd` `7,233/7,233` matched + `12` new `NVFP4` WPR kernels, `0` removed, `0` violations, `0` spills).
- **Serving Config & EIR Receipts:** `docs/reference/kernel-manifests/serving-configs/C27-r15-gpu.serving-config.json`, `repos/epyc-inference-research/data/c26-campaign-20261130/{C27-R15-GPU-CHAMPION-BUILD-MANIFEST.json,INK2-NVFP4-CDNA2-WPR-1-MI210.json,INK2-INLINE-BIAS-COMPACT-1-MI210.json,S1-WAVE29-a8ae93177.patch}`.
- **Wave 29A (`INK2-NVFP4-CDNA2-WPR-1` + `INK2-CTRL-APPLY-BATCHED-REDUCE-FIX`):**
  - Landed `GGML_HIP_NVFP4_WPR=1` default ON (`12` new CDNA2 `0`-spill kernels: packed-tail `M=1`/`M=2..8` WPR + `G=4` expert-grouped compact WPR with fused per-expert `x_scale`). Gates: `ROCm0 TBO MUL_MAT_ID 854/854 PASS` (`73` NVFP4) + `MUL_MAT 1,699/1,699 PASS` (`76` NVFP4), `8/8` CPU unit tests PASS, `16c` KLD `Mean -0.000000` / `Same top p 100.000%` (`EAR 99.998617%`, Pinsker pass).
  - Caught & fixed pre-existing `C27-r5` bug in `k_ink2_ctrl_apply_batched` (`warp_reduce_sum<WAVE, true>` -> `<WAVE, false>`), restoring `31/32` looped controller outputs for `T>1`: `Ink2-NVFP4` `16c` PPL (`-c 512`) dropped `8.7457 -> 8.1490` (`-0.5967`) and `Ink2-IQ3_S` dropped `8.9937 -> 8.3952` (`-0.5985`, `50.6×` KLD reduction `0.079596 -> 0.001572`).
  - Paired MI210 `Ink2-NVFP4` ABBA (`WPR=1` vs `WPR=0`): `bench pp16 +45.05%` (`229.88->333.43`), `tg64 d0 +9.37%` (`71.95->78.69`), `tg64 d8k +7.59%` (`54.93->59.10`); served `plain np=1 +6.07%` (`70.97`), `plain np=4 +12.79% agg / +15.25% sum` (`113.00 / 161.93`), **`plain np=16 +17.79% agg / +35.96% sum` (`160.13 / 268.81 t/s`)**, `dspark_n3 np=1 +13.54%` (`74.53`, post-ctrl-fix `75.45 agg / 91.73 decode`), `dspark_n8 np=1 +15.76%` (`57.52`, post-ctrl-fix **`68.38 agg / 77.77 decode`, `+37.6%` over `WPR=0`**), `dspark_n8 np=4 +33.42% agg / +53.32% sum` (`79.01 / 118.90`, post-ctrl-fix `79.26 agg / 116.61 sum`).
- **Wave 29B (`INK2-INLINE-BIAS-COMPACT-1` CLOSED `[x]`):**
  - Chunked `SET_ROWS` rel-bias fusion (`GGML_CUDA_INK2_FUSE=1` V1): **`+27.9%` on `32K pp8`** (`100.10 -> 128.05 t/s`, **`-22.2%` verify latency**, exceeding `>= 10%` gate) and **`+75.8%` on `32K tg16`** (`32.05 -> 56.36 t/s`); `REL_BIAS_V2=1` regressed (`128.05 -> 98.99 t/s`) and stays default OFF; direct FA-inlining closed **stop-on-futility** (`k_ink2_rel_bias_fa_mask` is only `2.15%` of 32K GPU time per `INK2-32K-BASELINE-PROFILE-C27R5.json`).
  - `16c` WikiText-2 KLD gate (`<= 0.0005` PASS): isolated `REL_BIAS` `Mean KLD = -0.000000`, `Same top p = 100.000%`, `EAR 99.9986%`; isolated `MMID_COMPACT_FUSE` `Mean KLD = -0.000000`, `Same top p = 100.000%`.
  - Paired MI210 `r(n)` (`n=1..32`): `Ink2 IQ3_S` `pp32 +7.06%` (`357.33 -> 382.55 t/s`, `r(32) 5.351 -> 5.190`), `35B-A3B Q8_0` `r(4) 1.500 -> 1.421`, `r(16) 2.637 -> 2.505`. Zen 5 E22 `#35g` quants already PASS (`WAVE5`/`WAVE6`).


## Wave 30A (`C27-r16-GPU`, `SHORTROW-HIP-WAVE64-1` CLOSED `[x]`)

- **Permanent GPU Store (`C27-r16-GPU`, `a85d71b87` / `llama_version 10897`, EIR `af3cd68b7`):** `/mnt/raid0/llm/kernels/builds/gpu-20261202-a85d71b87-c27r16/` (`299/299` `SHA256SUMS` `a31d39cd4981c92b156a9f41b9105d3a402d1a81649a6389f129e58374292b5c`, `279` ELFs `$ORIGIN:/opt/rocm/lib` RUNPATH, `4/4` `verify_ggml_linkage.sh` PASS, `verify_llama_cpp.sh` PASS, frozen `v10` untouched; `resources.json` `8ff6a78288aa6d99b5546bb07e54c37c265f6da7fb4a43c967148c39d5464225` `7,245/7,245` matched + `3` new `0`-spill `8/8 w/s` `float4` shortrow kernels, `0` removed, `0` violations).
- **Serving Config & EIR Receipts:** `docs/reference/kernel-manifests/serving-configs/C27-r16-gpu.serving-config.json`, `repos/epyc-inference-research/data/c26-campaign-20261130/{C27-R16-GPU-CHAMPION-BUILD-MANIFEST.json,SHORTROW-HIP-WAVE64-1-MI210.json,S1-WAVE30A-a85d71b87.patch}`.
- **`SHORTROW-HIP-WAVE64-1` CLOSED `[x]` (`GGML_HIP_SHORTROW_DEFAULT_MAX_COLS` promoted `8 -> 16`):**
  - Added 3 `float4`-vectorized `0`-spill `0 B` LDS `8/8 w/s` shortrow kernels (`sum_rows_f32_short_vec16` `21` VGPR, `soft_max_f32_short_nomask_c8_vec4` `31` VGPR, `soft_max_f32_short_nomask_c16_vec4` `36` VGPR) fixing `sumrows.cu:19-47` bypass and 32-bit `reduce_rows.cuh:20` indexing.
  - **Gates & `>2^31`-Element 64-bit Offset:** `ROCm0 TBO SUM_ROWS 4/4 PASS` & `SOFT_MAX 212/212 PASS` (both `CUT=8` & `CUT=16`), `test-p3-shortrow-plan` PASS; `540M x 4` (`2.16e9` elems, `8.64 GB`): `SUM_ROWS 8.48 ms` (`1,274 GB/s`, `max_err 7.45e-9`) & `SOFT_MAX 12.42 ms` (`1,391 GB/s`, `max_err 2.98e-8`; legacy `OPT=0` crashed HIP `invalid configuration argument`).
  - **Paired Wave64 Cutoff Sweep (`CUT=16` optimal vs `OFF`):** `sum_3p4Mx4` `4145.7 -> 70.17 us` (`59.08×`), `sum_3p4Mx8` `4149.7 -> 113.65 us` (`36.51×`), `sum_1p7Mx16` `2087.0 -> 104.71 us` (`19.93×`), `sum_ds41_512kx16` `654.1 -> 43.24 us` (`15.13×`), `sm_3p4Mx4` `4253.9 -> 95.74 us` (`44.43×`), `sm_3p4Mx8` `4261.7 -> 184.69 us` (`23.07×`), `sm_1p7Mx16` `2146.5 -> 238.33 us` (`9.01×`), `sm_ink2_65kx16` `100.1 -> 29.22 us` (`3.43×`).


## Wave 30B/30C (`C27-r17-GPU`, `DF2-SINGLE-SYNC-RING-1` & `Q8-SERVED-CKPT-COPY-1` CLOSED `[x]`, `MMID-UB-CEIL-2` Partial)

- **Permanent GPU Store (`C27-r17-GPU`, `66c620f8e` / `llama_version 10898`, EIR `8c416e6e6`):** `/mnt/raid0/llm/kernels/builds/gpu-20261202-66c620f8e-c27r17/` (`287/287` `SHA256SUMS` `8b266c6c8916658d70542ec17d30d8abc8b6751618172c3905bf3f11049b0e4f`, `282` ELF64 `$ORIGIN:/opt/rocm/lib` RUNPATH normalized, `4/4` `verify_ggml_linkage.sh` PASS, `verify_llama_cpp.sh` PASS, frozen `v10` untouched; HIP kernel resources `7,248/7,248` matched, `0` violations, `0` spills).
- **Serving Config & EIR Receipts:** `docs/reference/kernel-manifests/serving-configs/C27-r17-gpu.serving-config.json`, `repos/epyc-inference-research/data/c26-campaign-20261130/{C27-R17-GPU-CHAMPION-BUILD-MANIFEST.json,DF2-SINGLE-SYNC-RING-1-MI210.json,MMID-UB-CEIL-2-C21-VS-C27R17-MI210.json,S1-WAVE30B-66c620f8e.patch}`.
- **`DF2-SINGLE-SYNC-RING-1` CLOSED `[x]` (`PASS_DF2_SINGLE_SYNC_RING_1`):**
  - Landed GPU-resident `f_rnn` ring for `Inkling-2-Mini + DSpark` (`LLAMA_INK2_DSPARK_DEV_RING=1` default ON, Mode 1 `ggml_set_rows` + Mode 2 `ggml_get_rows`, zero D2H/sync/8× H2D), auto-enabled `DSpark41` `dev_inject` (`LLAMA_DFLASH_DEV_INJECT=auto`), SWA `ring_cap >= n_swa + block_size` safety assert (`speculative.cpp` + `llama-kv-cache-iswa.cpp`), `O(K)` (`<1 us`) lossless SpecFit adaptive depth stopper (`LLAMA_DSPARK_SPECFIT`, `LLAMA_DSPARK_SPECFIT_COSTS`, `LLAMA_DSPARK_SPECFIT_CUM=1`), and `LLAMA_SPEC_SYNC_STATS=1` witness instrumentation.
  - CPU unit tests `5/5` PASS (`test-p6-df2-single-sync 153/153`, `test-dflash-dev-select-inject 160/160`, `test-c27r6-champion-defaults 157/157`, `test-inkling2-dspark`, `test-ink2-v3-300tps`).
  - Paired MI210 greedy runs (`100%` SHA-256 parity across all `np=1` targets, `1.000` steady `ctx_dft` sync/cycle): `27B+DF2` `np=1` `111.15 -> 113.78 t/s (+2.37%)`, cycle `40.10 -> 38.99 ms (-1.11 ms)`, `ctx_dft` syncs/cyc `3.1833 -> 1.0722` (`573 -> 193`), `3/3` exact; `Ink2-IQ3_S+DSpark` `np=1` `114.07 -> 114.49 t/s (+0.37%)`, cycle `24.69 -> 24.61 ms`, `ctx_dft` syncs/cyc `4.0504 -> 1.0396` (`1,126 -> 289`, `551` skipped), `3/3` exact; `Ink2-NVFP4+DSpark` `np=1` `100.62 -> 101.11 t/s (+0.49%)`, cycle `25.82 -> 25.58 ms`, `ctx_dft` syncs/cyc `4.0662 -> 1.0364` (`1,228 -> 313`, `602` skipped), `3/3` exact (`np=4` multi-slot `92.95 -> 113.99 t/s` agg `+22.6%`, `ctx_dft 11.70 -> 1.08`/cyc, `ctx_tgt 38.08 -> 1.07`/cyc); hybrid `-ncmoe 37` `DS41 MXFP4 + DSpark` `d=0/1/2/4` `261.8/427.8/763.4/1132.6 ms` (`1.000/1.634/2.917/4.327×`), SWA assert PASS (`16384 >= 128+5`), `legacy_off 4.385 t/s` (`551.4 ms/cyc`, `30.93` `ctx_dft` sync/cyc) -> `singlesync_on` **`10.819 t/s` (`2.47×`, `211.5 ms/cyc`, `1.088` sync/cyc, `3,267` skipped)** -> `+ SpecFit O(K)` **`11.873 t/s` (`+9.74%`, `2.71×` vs legacy, `122.4 ms/cyc`, `89.64%` acc vs `53.86%`, `avg_d=0.66/4.0`, prompt 0 `+40.9%` `8.40->11.83 t/s`, `3/3` SHA-256 exact, `0.0000` KLD)**.
- **`Q8-SERVED-CKPT-COPY-1` CLOSED `[x]` (`FAIL_CORRECTNESS`):** Filed completed gate row `ak-c22-ckpt-copy-gate-gpu-20261125-r2` (`/mnt/raid0/llm/tmp/ak-c22-ckpt-copy-gate-gpu-20261125-r2/out/RESULT.json`, `/mnt/raid0/llm/tmp/ckpt-copy-gate-20261125.md`): `restore_test` OFF `save_us=18.94 ms` / `restore_us=7.55 ms` vs ON `save_us=34.74 ms` / `restore_us=14.40 ms` (`ckpt_fnv=159ffc00dc1b8f11`, `tok_fnv=d9c9ca763a5c2e69`, `156.9 MB`, `on_save_ms_big_median=14.35 ms`; refuting `0.9 s` premise), and `b0` served greedy parity `FAIL` (`0: MISMATCH`, `1: MISMATCH`, `2: IDENTICAL`; `scored_blocks=[]`, `TTFT/total/msr` ratios `null`). Do not fold `LLAMA_CKPT_PINNED`.
- **`MMID-UB-CEIL-2` Partial (keeps `[ ]` OPEN for Wave 31B):** `MMID-UB-CEIL-2-C21-VS-C27R17-MI210.json` (`EIR 8c416e6e6`): full ROCm0 `MUL_MAT_ID 854/854 PASS`, Wave 6 fixed `32x4 q8_0 n=512` (`0.9547 -> 1.0485×`) and improved `32x4 q4_0 n=512` (`0.8835 -> 0.9640×`), while intermediate `32x4 q4_0 n=32` (`0.6009×`, `224.345 -> 373.345 us`) and `32x4 q8_0 n=256` (`0.7955×`, `1355.525 -> 1703.89 us`) remain open for Wave 31B routing diagnosis.

---

## Wave 31A (`DF2-HIPGRAPH-VERIFY-1` CLOSED `[x]` `CLOSE_FUTILITY`), Wave 31B (`C27-r18-GPU`, `MMID-UB-CEIL-2` CLOSED `[x]`), & End-of-Day Wrap-Up

- **Wave 31A — `DF2-HIPGRAPH-VERIFY-1` CLOSED `[x]` (`CLOSE_FUTILITY`, EIR `d5ebc97cd`, `epyc-root` `e4a596f7c`):**
  - Receipt: `repos/epyc-inference-research/data/c26-campaign-20261130/DF2-HIPGRAPH-VERIFY-1-MI210.json` (on sealed `C27-r17-GPU` `66c620f8e` / `b10898`).
  - `rocprofv3` HIP-runtime + kernel trace proved both `Qwen3.8-27B+DFlash2` (`57` steady verify cycles, `100%` `hipGraphLaunch`) and `Inkling-2-Mini NVFP4+DSpark` (`89` steady cycles, `0` steady `hipLaunchKernel`) ALREADY execute inside HIP graphs.
  - Verify→Accept→Next host gap: **`0.512 ms / 40.749 ms = 1.26%` median (`1.83%` mean)** on `27B+DFlash2` (`< 3%` hard futility gate); **`0.904 ms / 25.972 ms = 3.48%` median (`3.29%` mean)** on `Ink2-NVFP4+DSpark`, of which `~0.61 ms` (`2.35%`) is dynamic non-capturable CPU accept/KV-cell/graph-rebuild work and only `~0.29 ms` (`1.13%`) is H2D DMA + sync (`< 3%` capturable ceiling).
  - Both implementation levers failed multi-model/`np=4` gates: Wave 28 `GGML_HIP_GRAPH_BUCKET_POOL` regressed `ink2_iq3s_np4 -8.87%` (SHA drift), `27b_df2_np4 -2.47%`, `35b_mtp_np4 -1.27%`; Wave 31A `GGML_HIP_COALESCE_H2D` (`hipDeviceSynchronize 133/218 -> 0`, `k_h2d_scatter_coalesced` `20 VGPR / 0 LDS / 0 spills / 8/8 occ`) won `27b_df2_np1 +2.48%` (`111.805 -> 114.577 t/s`, `-0.992 ms/cyc`, `3/3` SHA exact) and `ink2_iq3s_np1 +0.09%`, but regressed `27b_df2_np4 -9.88%` (`123.086 -> 110.925 agg`, `graphs_reused 177 -> 147`), `ink2_nvfp4_np4 -6.13%` (`129.16 -> 121.242`), `ink2_nvfp4_np1 -1.01%` (`102.025 -> 100.995`), and `35b_mtp_np1 -1.50%` (`195.87 -> 192.93`). Reverted Wave 31A edits; **`C27-r17-GPU` (`66c620f8e`) remained sealed MI210 GPU champion until Wave 31B**.
- **Wave 31B — `MMID-UB-CEIL-2` CLOSED `[x]` (`PASS_MMID_UB_CEIL_2`, `C27-r18-GPU` `c547e47f2` / `version 10899`, EIR `55d02e1ee`, `epyc-root` `1fe911301`):**
  - Permanent GPU store `/mnt/raid0/llm/kernels/builds/gpu-20261202-c547e47f2-c27r18` (`304/304` `SHA256SUMS` `2b9052c1...`, `4/4` `verify_ggml_linkage.sh` PASS, `7,248/7,248` matched HIP kernels `0` violations / `0` spills, `5/5` CPU unit suites PASS); receipt `repos/epyc-inference-research/data/c26-campaign-20261130/{MMID-UB-CEIL-2-WAVE31B-MI210.json,C27-R18-GPU-CHAMPION-BUILD-MANIFEST.json,S1-WAVE31B-c547e47f2.patch}`.
  - Promoted `GGML_HIP_MMID_EXPERT_MMQ=1` default-ON (`TILED_SK=0` stays OFF) + guarded `compact_wpr` (`n_experts < 64 && n_tokens > 16` -> MFMA `MMQ_MMID`): high-`n` `8/8 PASS` (`q4_0`/`q8_0` `n=16384..65536`, `0` aborts), `ROCm0 MUL_MAT_ID 854/854 PASS`, `4×2` `q4_0 n=4096 0.9944×` / `n=16384 0.9938×`, and `32×4` `q8_0 n=256 3.0056×` (`1414.76 -> 470.71 us`), `q8_0 n=512 2.2990×` (`1857.45 -> 807.94 us`), `q4_0 n=32 1.0102×` (`222.78 -> 220.53 us`).
- **End-of-Day Handoff Filing (`handoffs/active/rocm-kernel-authoring.md`):**
  - **`[x] Q8-W8-LIMITER-1`** (`LIMITER_MIXED`, `/mnt/raid0/llm/tmp/ak-27b-q8wv-w8-counters-gpu-20261125-r2/out/RESULT.json`, `complete: true`, `polar: PASS`, `450/450` cells, `0` rejected): `w8` medians `856.1 GB/s` (`52.3%` peak), `issue_busy=0.494`, `valu_busy=0.418`, `wait_any_frac=0.429`, `insts_per_wbyte=0.1014`, `frac_32b=0.000` (refuting partial-32B DRAM page touches), `ea_over_w=1.048`, plus all 6 shapes (`attn_q` `915.7`, `attn_qkv` `820.1`, `attn_out` `744.8`, `attn_gate` `800.2`, `ffn_gateup` `919.8`, `ffn_down` `892.0 GB/s`) & `w4`/`w1` contrast (`757.6`/`1158.6 GB/s`); next w8 design already landed via `Q8_MF V5I` + `Q8-MULTICOL-GEMV-1 [x]`.
  - **`[x] VERIFY-KERNEL-ROOFLINE-CENSUS-1`** (`CENSUS_COMPLETE`, `/mnt/raid0/llm/tmp/ak-27b-verify-kernel-roofline-census-gpu-20261124-r2/out/RESULT.json`, `/mnt/raid0/llm/tmp/verify-kernel-roofline-20261124.md`, `complete: true`, `polar: PASS`, `9/9` shapes `0.95-1.05x` bytes sanity): filed top-10 pooled recoverable-time table and mapped every top-10 kernel outside attention to its landed lever (`#1 q8wv` -> `Q8-W8-LIMITER-1`/`Q8-MULTICOL-GEMV-1`/`Q8_MF V5I`, `#2/#4/#5 mul_mat_vec_q` -> `q8m1_gemv`/`q8wv_mfma8`/`Q8_MF V5I`, `#3 gv_fattn_kernel` -> `RF7`/`gv7_rows`/`FA-MMA-DEQ-D512-1`, `#6 rms_norm` & `#8 k_bin_bcast` & `#10 quantize_q8_1` -> `AK-RF-27B-TAIL-FUSE-2`/`C26-MMQ-SCRATCH`, `#7 gated_delta_net` -> `GDN-SUBLAYER`, `#9 k_get_rows` -> `Q8-SERVED-IDLE-1`).

---

## Waves 32A / 32B / 33 (`C27-r19-GPU` SEALED, `3d9acf320` / `version 10900`)

- **Permanent GPU Store (`C27-r19-GPU`, `3d9acf320` / `version 10900`, EIR `672883e9d`):** `/mnt/raid0/llm/kernels/builds/gpu-20261202-3d9acf320-c27r19` (`308` lines in `SHA256SUMS` `be6ce2bab5f3e4dc74d2c48f0841389b50b34898d299c111b626d073cc11f73e`).
- **EIR Receipts (`672883e9d`):** `repos/epyc-inference-research/data/c26-campaign-20261130/{C27-R19-GPU-CHAMPION-BUILD-MANIFEST.json,WAVES32A-32B-33-C27R19-MI210.json,S1-WAVES32A-32B-33-3d9acf320.patch}`.
- **Gates (All PASS):**
  - `289` ELF64 RUNPATHs normalized
  - `verify_ggml_linkage.sh`: `4/4 PASS` (`llama-server`, `llama-bench`, `llama-perplexity`, `llama-cli`)
  - `verify_llama_cpp.sh`: `VERIFICATION PASSED` (frozen `production-consolidated-v10` untouched)
  - `check_hip_kernel_resources.py`: PASS (`matched=7248, candidate=7262, violations=0`)
  - `test-i8gemm-asm-dispatch`: `OK (0 failures)`
  - `TBO FLASH_ATTN_EXT`: `3450/3450 PASS` (`FA_CVT_VEC=1, WG1=1`)
  - `verify_i8gemm_accuracy`: `OK` (`0` failing configs across all 9 `.gfx90a.co` tiles × `ks={1,2,4}`, `nan=0, oob=0`)
- **Wave 32A (AITER Rank 3b, opt-in `GGML_HIP_I8GEMM_ASM=1` + `GGML_HIP_I8GEMM_ASM_CACHE_B=1`, `MIN_M=33`):**
  - 9 SHA-256-pinned retargeted `gfx90a` `I8gemm_bf16_perTokenI8_BpreShuffle` `.co` kernels + lifetime-safe VRAM-budgeted `BpreShuffle` cache (`mmq-q8-mf.cu` invalidation hook) + `MAX_K`/`FORCE_TILE` knobs.
  - `Qwen3.8-27B-Q8_0`: `p64` **`+86.9%`** (`408.6 -> 763.7 t/s`), `p128` **`+95.8%`** (`544.0 -> 1,064.9 t/s`), `p512` **`+32.4%`** (`1,260.1 -> 1,668.0 t/s`), `p2048` **`+32.1%`** (`1,258.7 -> 1,662.6 t/s`), `tg32` intact (`41.87 t/s`).
  - Explicit W8A8 tradeoff (truncating BF16 epilogue + per-token INT8 activation quant): 16c WikiText-2 `PPL 7.5555` (`EAR 93.09%`, `Same top-1 91.42%`) all layers / `PPL 7.5276` (`EAR 94.86%`, `Same top-1 93.90%`) with `MAX_K=5120` vs `7.4581` baseline -> kept opt-in (`default=0`).
- **Wave 32B (AITER Rank 4c, default-ON `GGML_HIP_FA_CVT_VEC=1`):**
  - Vectorized `fa_q8_0_cvt_bshd_vec<D, BF16>` Q8_0->F16/BF16 BSHD KV converter (`+0.60%` / `+0.78%` on `27B pp512 @ d32k/d64k`).
- **Wave 33 (Long-context FA, default-ON `GGML_HIP_VATTN_RF7_WG1=1` for `mt == 1 && n_kv >= 16384`):**
  - 1 WG/CU eliminates L2/HBM split contention: op-level `27B d128k nq1` **`1,216.8 GB/s (+7.7%, 74.3% HBM2e)`** contig / **`1,047.7 GB/s (+14.6%)`** strided; `35B d128k nq1` **`1,119.6 GB/s (+16.1%, 68.4% HBM2e)`** contig / **`954.5 GB/s (+25.2%)`** strided.
  - End-to-end ABBA (`C27-r18` vs `C27-r19`): `27B p512@d64k` **`+1.73%`** (`822.0 -> 836.2 t/s`), `27B p512@d32k` **`+0.89%`** (`991.6 -> 1,000.5 t/s`), `27B tg32@d64k` **`+0.62%`** (`33.28 -> 33.49`); `35B-A3B tg32@d64k` **`+2.95%`** (`142.73 -> 146.94 t/s`), `35B-A3B p512@d64k` **`+1.04%`** (`1,644.9 -> 1,662.0`), `35B-A3B p512@d32k` **`+0.97%`** (`2,037.2 -> 2,056.9`).
- **Falsified / Do-Not-Revive Entries (exact `rocprofv3` receipts):**
  - `gv7_coop_mt_kernel` (unshared multi-wave-group coop): exact `1/NT` slowdown (`555 GB/s` NT=2, `375 GB/s` NT=3) from TA/L1/VALU duplication.
  - `gv7_lds_coop_mt_kernel` (LDS-staged dequant-once coop): hit `0.000e+00` parity and literal `0` LDS bank conflicts (`b64` bijective XOR swizzle), yet still lost `-24.7%` (`635.7` vs `844.6 GB/s`) due to `192 KiB` LDS traffic + 2 barriers/64 keys (`SQ_WAIT_INST_LDS=1.08M`).
  - `gv7_mt_kernel` `mnext`-ahead prefetch: regressed `35B nq4` (`844.6 -> 783.7 GB/s`, `SQ_WAIT_INST_ANY 13M -> 23M`) and spilled 8 VGPRs on `NT=3`.
- **Remaining Long-Context FA Headroom (`VATTN-ROOFLINE-5` still open — next lever clearly identified):**
  - Real-serving strided `[D, H_kv, S]` KV vs per-head contiguous `[D, S, H_kv]` KV (`RF6 Candidate E` / `LLAMA_KV_HEAD_MAJOR=1`) measured **`+14.6%`** (`27B nq1`), **`+16.5%`** (`35B nq1`), and **`+12.0%`** (`35B nq4`) headroom on MI210.

## Waves 34 / 35A / 35B (`C27-r20-GPU` SEALED, `48b191b4c` / `version 10902`, `VATTN-ROOFLINE-5` CLOSED `[x]`)

- **Permanent GPU Store (`C27-r20-GPU`, `48b191b4c` / `version 10902`, supersedes `C27-r19-GPU` `3d9acf320`, parent commits `d181ea6f2` + `3d9acf320`, EIR `64873dcdf`):** `/mnt/raid0/llm/kernels/builds/gpu-20261203-48b191b4c-c27r20`.
- **EIR Receipts (`64873dcdf`):** `repos/epyc-inference-research/data/c26-campaign-20261130/{C27-R20-GPU-CHAMPION-BUILD-MANIFEST.json,WAVES34-35AB-C27R20-MI210.json,S1-WAVES34-35AB-48b191b4c.patch}`.
- **Gates (All PASS):**
  - `295` ELF64 `$ORIGIN:/opt/rocm/lib` RUNPATHs normalized
  - `verify_ggml_linkage.sh`: `4/4 PASS` (`llama-bench`, `llama-server`, `llama-perplexity`, `test-backend-ops`)
  - `verify_llama_cpp.sh`: `VERIFICATION PASSED`
  - `check_hip_kernel_resources.py`: PASS (`matched=7254, baseline=7262, candidate=7281, new=27, removed=8, violations=0`; `0` spills across all 17 `gv7` + `fa_q4_0_cvt` kernels)
  - `TBO FLASH_ATTN_EXT`: `3450/3450 PASS`
  - `verify_bench_q8q4` CPU-ref: `7/7 PASS` (`NMSE 6.44e-9..9.82e-5, nan=0`, includes `CK-tile nq=64`)
  - `W35A` bit-exact parity vs `C27-r19`: `100.00% exact` (`n=196620, max_abs=0.000e+00, nan=0`)
- **Wave 34 (RF6-E, commit `d181ea6f2`, opt-in `LLAMA_KV_HEAD_MAJOR=1`, default `0`):**
  - Per-head contiguous `[D, kv_size, H_kv]` KV layout with bulk per-head slab DMA state save/load.
  - `27B` 16c WikiText-2 KLD: `Mean KLD 0.000000`, `Same top p 100.000%`, `EAR 99.99875%`.
  - MI210 `27B tg32 @ d=128k` (`I8PC=0`): **`18.83 -> 30.46 t/s` (`+61.7%` ABBA)** (`A1=18.95, B1=30.09, B2=30.82, A2=18.71`); with `I8PC=1`: **`32.31 t/s`** (`+71.6%` vs `C27-r19` `HM=0`).
  - MI210 `27B tg32 @ d=64k`: `26.91 -> 32.87 t/s` (`+22.1%`; `+7.1%` vs best `A1` `30.69`).
- **Wave 35A (commit `48b191b4c`, default-ON, `100%` bit-exact `Q8_0/Q8_0`):**
  - `TRIM-1` 128-bit `asm volatile(+a)` AGPR tuple pin (`gv7_mt_kernel<3>` `512->440` regs; `gv7_rows_mt_kernel<3>` `189->0` spills) + `TRIM-2` 1-ahead mask prefetch before V-loads; `0` spills across all 17 kernels.
  - Op `27B d=128k nq=8`: **`808.6 -> 878.4 GB/s` (`+8.6%` vs `C27-r19`, `+35.2%` vs W26; `352.7 -> 324.7 us`)**.
- **Wave 35B (commit `48b191b4c`, opt-in via `-ctk q8_0 -ctv q4_0`, `GGML_HIP_GV_Q4V=1`, `GGML_HIP_FA_CK_HD256_Q4V=1`):**
  - Asymmetric `K=Q8_0, V=Q4_0` across `gv7*` (aligned 12-VGPR DPP partner-lane swap), `CK-tile hd256` (`fa_q4_0_cvt_bshd_vec`, 12 VGPR Occ=8), and `D=256` `fattn-vec` fallback.
  - KV VRAM: **`-23.5%` total KV (`-47.1%` V)**.
  - Op `Q8eq` bandwidth (`d=128k`): `27B nq=1` **`1,215.3 -> 1,517.6 GB/s` Q8eq (`+24.9%`, `187.9 us`, `92.6%` HBM2e)**; `27B nq=4` **`998.9 -> 1,223.1 GB/s` Q8eq (`+22.4%`, `233.2 us`, `74.7%` HBM2e)**; `35B nq=1` **`1,124.2 -> 1,334.1 GB/s` Q8eq (`+18.7%`, `106.9 us`)**; `35B nq=4` **`794.7 -> 917.3 GB/s` Q8eq (`+15.4%`, `155.5 us`)**.
  - 16c WikiText-2 KLD vs `Q8/Q8`: `27B` `PPL 7.4592 -> 7.4719 (+0.0127)`, **`Mean KLD 0.001482`**, **`Same top p 98.064%`**, **`EAR Pinsker floor 97.28%` (`PASS`)**; `35B` `PPL 7.3302 -> 7.3641 (+0.0339)`, `Mean KLD 0.006736`, `Same top p 96.716%`, `EAR Pinsker floor 94.20%` (`PASS`).
- **Falsified / Do-Not-Revive Additions (`Wave 35A`):**
  - `PF=2` 2-chunk unrolled ring (`809.1 GB/s`, `-5.5%` vs `PF=1` due to 17KB loop + backedge `vmcnt(5)`).
  - `WSTREAM-SCALES-Q8` (`0` byte/load savings).
  - `W8A8 INT8 QK/PV on gfx90a` (equal 32-cyc MFMA rate to fp16).
- **Track Status (`VATTN-ROOFLINE-5` CLOSED `[x]` & `v11` Freeze Readiness):**
  - Under the user-approved **2-consecutive-wave `< +3%` stopping rule** for the MI210 kernel-BW track (architectural/layout/precision levers and eval boxes carved out), after sealing Waves 34 + 35A + 35B in `C27-r20-GPU`, the MI210 kernel-BW track has hit the single-wave CDNA2 compute floor on `mt=3` and is **ready to freeze at `C27-r20-GPU` for `v11` convergence** while S1 executes remaining evaluation boxes (`MI210-BATCH-INVARIANCE-PROBE-1`, etc.).

### Today's S1 GPU Champion Lineage (`C27-r6` -> `C27-r20-GPU`)

| Wave | Champion Tag | `llama.cpp` SHA (`v`) | EIR SHA | `epyc-root` SHA | Key Deliverables / Closures |
|---|---|---|---|---|---|
| 21 | `C27-r7-GPU` | `dad79160d` (`10888`) | `fb7f861ea` | — | `S1-GDN-READ-GETROWS-ELIDE [x]` (`-98.7%` `k_get_rows_float`), 13-shape Tensile prefill overrides |
| 22 | `C27-r8-GPU` | `d3c836d57` (`10889`) | `3a318799b` | `6c4c1d66b` | `I8PC` direct-M1/GLU + wide `I8PC_F16_DIRECT`, `7.93×` `argmax_f32`, 7-op shexp+norm fuse, `YT=1` `q8m1_gemv` |
| 23 | `C27-r9-GPU` | `273ee24c3` (`10890`) | `5d6544b77` | `32d6d12d3` | 23-op `k_moe_red_shexp_add_rms_norm_mul_f32`, `q8m1_gemv_pair`, `q8pc_mul_mat_det_r64_m32` |
| 24 | `C27-r10-GPU` | `932491382` (`10891`) | `73d09a5a2` | `6679ab527` | Non-div-4 `argmax`, `ak_add_rms_norm_mul_f32_5120`, `k_fwht_set_rows_q8_0<64>`, `sigmoid+mul`, `Ink2` `q8_1` producer cache |
| 25 | `C27-r11-GPU` | `cf181197d` (`10892`) | `19bab3b5b` | `39a3d7e88` | Flat-grid `MMVF M1_PAIR`, `topk` `ds_swizzle`+DPP, `k_rms_norm_mul_rope_multi_256`, `gv7_merge_fwht64` |
| 26A | `C27-r12-GPU` | `9025436f2` (`10893`) | `d345bbc82` | `30f8d92ac` | `q8_m1_preq` L2-hot cache (`128 KiB` `{aq, ad}`); closed `MMVQ-GCN-NWARPS-NONQ8-1 [x]`; Wave 26B DF2 probe |
| 27 | `C27-r13-GPU` | `a3d86069c` (`10894`) | `e95d772ed` | `8e4a98a0d` | RF7 P1–P4 (`4-lane V-share`, pipeline, `gv7_merge`, `ROWS_INPLACE` `gv7_rows*` `0` spills) |
| 28A/B | `C27-r14-GPU` | `bcf9c7783` (`10895`) | `2dbf271bc` | `b9f66c8dd` | **`FA-MMA-DEQ-D512-1 [x]`** (`flash_attn_ext_mma_q` D=128..576) + `Ink2-NVFP4` MI210 baseline eval |
| 29A/B | `C27-r15-GPU` | `a8ae93177` (`10896`) | `5602bcf5b` | `7f03ca340` | `INK2-NVFP4-CDNA2-WPR-1` + `k_ink2_ctrl_apply_batched` fix + **`INK2-INLINE-BIAS-COMPACT-1 [x]`** |
| 30A | `C27-r16-GPU` | `a85d71b87` (`10897`) | `af3cd68b7` | `c65170738` | **`SHORTROW-HIP-WAVE64-1 [x]`** (`float4` `vec16`/`c8`/`c16`, `MAX_COLS=16`, `>2^31` 64-bit offset) |
| 30B/C | `C27-r17-GPU` | `66c620f8e` (`10898`) | `8c416e6e6` | `1a21f7a0a` | **`DF2-SINGLE-SYNC-RING-1 [x]`** + **`Q8-SERVED-CKPT-COPY-1 [x]`** + `MMID-UB-CEIL-2` partial |
| 31A | `C27-r17-GPU` | `66c620f8e` (`10898`) | `d5ebc97cd` | `e4a596f7c` | **`DF2-HIPGRAPH-VERIFY-1 [x]`** (`CLOSE_FUTILITY`; `GGML_HIP_COALESCE_H2D` reverted) |
| 31B | `C27-r18-GPU` | `c547e47f2` (`10899`) | `55d02e1ee` | `1fe911301` | **`MMID-UB-CEIL-2 [x]`** (`GGML_HIP_MMID_EXPERT_MMQ=1` + guarded `compact_wpr`, `854/854` PASS, `32×4 q8_0` `3.01×`/`2.30×`) |
| 32A/32B/33 | `C27-r19-GPU` | `3d9acf320` (`10900`) | `672883e9d` | `9785b60c0` | Opt-in AITER Rank 3b `I8gemm` `.co` (`27B p64 +86.9%`/`p128 +95.8%`), default-ON Rank 4c `fa_q8_0_cvt_bshd_vec`, default-ON Wave 33 `GGML_HIP_VATTN_RF7_WG1=1` (`27B d128k 1,216.8 GB/s`) |
| 34/35A/35B | **`C27-r20-GPU`** | **`48b191b4c`** (`10902`) | `64873dcdf` | *(this commit)* | **`VATTN-ROOFLINE-5 [x]`** — Wave 34 `LLAMA_KV_HEAD_MAJOR=1` (`+61.7%` `27B tg32@128k`), Wave 35A `TRIM-1`/`TRIM-2` (`27B d128k nq8` `878.4 GB/s` `+8.6%`, `0` spills), Wave 35B opt-in `K=Q8_0/V=Q4_0` (`-23.5%` KV VRAM, `27B nq1` `1,517.6 GB/s` Q8eq); sealed store `/mnt/raid0/llm/kernels/builds/gpu-20261203-48b191b4c-c27r20` |

### Next Steps
1. **Evaluation Boxes & `v11` Convergence:** MI210 kernel-BW track is ready to freeze at **`C27-r20-GPU` (`48b191b4c`)** under the 2-consecutive-wave `< +3%` stopping rule (hit single-wave CDNA2 compute floor on `mt=3`; architectural/layout/precision levers and eval boxes carved out). Execute remaining evaluation boxes (`MI210-BATCH-INVARIANCE-PROBE-1`, etc.) and fold sealed `C27-r20-GPU` (`48b191b4c`) with S2 pure-CPU champion for `v11` convergence.
2. **Deferred Operator-Cadence Wrap-Up Steps (per `.claude/commands/wrap-up.md`):** Step 3 index pruning/archival & index row regen (`INF-48` `Next action` refresh handed to owning session) and Step 5 wiki compilation sweep remain operator-invoked only.

---

## Final Pre-`v11` Freeze Pointer (2026-12-03)
- **`GPU Kernel-BW Track: FROZEN FOR v11 MERGE`** (`C27-r20-GPU`, `fork/experimental/c27r6-s1-gpu-bw-20261201 @ 48b191b4c` / `b10902`, `29` atomic commits atop `C27-r6` `339922d77`, store `/mnt/raid0/llm/kernels/builds/gpu-20261203-48b191b4c-c27r20`, `300` `SHA256SUMS` `0x906844be100d...`): see [`2026-12-03.md`](2026-12-03.md), [`C27-r20-gpu.serving-config.json`](../../docs/reference/kernel-manifests/serving-configs/C27-r20-gpu.serving-config.json), and `epyc-inference-research` `64873dcdf` + `789bc5e49` (`MI210-BATCH-INVARIANCE-PROBE-1` `np={1,4,8}` baseline). Ready for unified `production-consolidated-v11` merge alongside S2 `C27-r7-cpu-final` (`d8e3ccea4`, `0` backend-dir overlap, `4` shared files only).
