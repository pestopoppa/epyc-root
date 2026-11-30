# Few-Row MMQ, Scheduler Scratch Sharing, MMQ Fusion & Quantization Safety on MI210 (`gfx90a`) and Zen 5

**Date:** 2026-11-29 · **Intake Entries Covered (9):** `intake-3053` (`#32224`), `intake-3063` (`#31533`), `intake-3064` (`#32065`), `intake-3069` (`#31898`), `intake-3070` (`#29948`), `intake-3079` (`#30489`), `intake-3080` (`#32344`), `intake-3081` (`#31247`), `intake-3082` (`#32566`)  
**Baselines Pinned:**
- `C23` = `/mnt/raid0/llm/llama.cpp-experimental @ 5b1b1b733` (`5b1b1b733334e7ec703672b38d0ee085cd6f21b0`)
- Companion tail-fusion branch: `c22-tailfuse2 @ 4237e37f4` (specifically `ef0a8864a` for `C24-TAILFUSE2-REHAB` G2)

**Target Hardware & Active Served Geometries:**
- **GPU:** AMD Instinct MI210 (`gfx90a`, CDNA2, 104 CUs, wave64, 64 KB LDS/CU, 16 KB L1/CU, 8 MB L2, 1.64 TB/s HBM2e, 256 ArchVGPR + 256 AccVGPR = 512 unified regs/lane, MFMA `16x16x16i8` / `32x32x8i8` / fp16, no FP8, no WMMA, ROCm 6.2)
- **CPU:** AMD EPYC 9655 (96C/192T Zen 5, native 512-bit AVX-512 + AVX-512 VNNI, NPS4, post-2026-11-29 Era `E22-cpu-membw-ddr5-5600-20261129` DDR5-5600 `485.9–539.3 GB/s` 96T / `248.8 GB/s` 48T / `117.8–124.8 GB/s` 24T)
- **Served GGUF Geometries (verified from headers on disk):**
  - `Qwen3.8-27B Q8_0`: dense, 64 layers, `K = 5120`, `N_ff = 17,408` (`ffn_down ≈ 94.7 MB > 6 MiB`), DFlash2 7-draft `ub = 8` (`np1`) / `ub = 32` (`np4`), prefill `ub = 512`.
  - `Qwen3.8-27B UD-Q4_K_M` (`EXL3-LB1b-C23`): dense mixed-quant — `34/64` homogeneous gate/up layers + `30/64` mixed-quant layers (`Q4_K`/`Q5_K`/`Q6_K`).
  - `Qwen3.6-35B-A3B-MTP Q8_0`: `qwen35moe`, 41 layers (`30` GDN + `10` FA + `1` MTP), `n_embd = 2048`, `expert_ff = 512`, `shared_ff = 512` (`ffn_down_shexp ≈ 1.11 MB <= 6 MiB`), `256` experts (`1.11 MB`/expert), `top-8`, verify `ub = 3..16`, prefill `ub = 512/2048`.
  - `Qwen3.8-Flash-Next` (`Q38FN` `UD-IQ4_XS`): `512` experts, `top-10`, hybrid CPU/GPU.
  - `DeepSeek-V4.1-Flash` (`DS41` `MXFP4`): `n_experts > 64`, MXFP4 experts (routes through `Q8_1` MMQ on non-Blackwell GPUs).

---

## Raw Artifact Provenance

All 9 PRs were read in full from disk (raw HTML, unified diffs, GitHub metadata JSON, and review comments):

| Intake ID | Upstream PR | Status / Commit | Diff Size | Raw HTML (`bytes`) | Raw HTML SHA-256 |
|---|---|---|---:|---:|---|
| `intake-3053` | [`ggml-org/llama.cpp#32224`](https://github.com/ggml-org/llama.cpp/pull/32224) | `MERGED` `2026-11-28` (`8d19519d4`, head `99a4438bc`) | `+514/-17` (3 files) | 606,193 | `6caad35113ba76c3adb48fab0c03a3cc5740db94458ed6cc2a8231f73992260d` |
| `intake-3063` | [`ggml-org/llama.cpp#31533`](https://github.com/ggml-org/llama.cpp/pull/31533) | `MERGED` `2026-11-12` (`0fb8f1577`, head `bc9e2c52a`) | `+1073/-29` (10 files) | 1,107,475 | `38e61ff572170272db3d75844b3d7771648c5e28f0c31e8f02d55dc0b6605fbb` |
| `intake-3064` | [`ggml-org/llama.cpp#32065`](https://github.com/ggml-org/llama.cpp/pull/32065) | `MERGED` `2026-11-17` (`8777c0c83`, head `501669ea7`) | `+320/-97` (6 files) | 525,505 | `9460da985f3c0ffb4fad2748b73bc18ee3749dd649de338ae3c4596309f14303` |
| `intake-3069` | [`ggml-org/llama.cpp#31898`](https://github.com/ggml-org/llama.cpp/pull/31898) | `MERGED` `2026-11-25` (`ea7229481`, head `f414f73b2`) | `+127/-6` (3 files) | 447,103 | `da31f35ce0ffa26da434447cf68c09155b34c10b6799d405294fc8e0bfcf262c` |
| `intake-3070` | [`ggml-org/llama.cpp#29948`](https://github.com/ggml-org/llama.cpp/pull/29948) | `MERGED` `2026-10-25` (`c49edf096`, head `d63ccd4f2`) | `+442/-181` (6 files) | 1,369,475 | `f633438476b39eaf6d4f2dd8503c4dfd2dd319e8f84c9dd816da3731f865368c` |
| `intake-3079` | [`ggml-org/llama.cpp#30489`](https://github.com/ggml-org/llama.cpp/pull/30489) | `OPEN` (`2026-10-30` rebase on `3c809f443`, head `730f04257`) | `+531/-31` (6 files) | 384,735 | `5492cb1453fb7320bac5d5b085690a3ce45c042b8c22f77bb2f42b42bcf2d5c6` |
| `intake-3080` | [`ggml-org/llama.cpp#32344`](https://github.com/ggml-org/llama.cpp/pull/32344) | `MERGED` `2026-11-16` (`05db09a4d`, head `ea60380b6`) | `+16/-3` (1 file) | 632,276 | `4b59e298e0557abc939df40ce997bd4dd591397e7ab596ddeadc7b4547daf5ac` |
| `intake-3081` | [`ggml-org/llama.cpp#31247`](https://github.com/ggml-org/llama.cpp/pull/31247) | `MERGED` `2026-11-03` (`8fc037672`, head `caa05706b`) | `+16/-14` (1 file) | 763,731 | `6944bb52ca046a67844b37910a4936f9174e9cf8a5e8309a6c8ba05b30ed1cba` |
| `intake-3082` | [`ggml-org/llama.cpp#32566`](https://github.com/ggml-org/llama.cpp/pull/32566) | `MERGED` `2026-11-23` (`46f4da217`, head `e7db70f5b`) | `+2/-2` (1 file) | 280,773 | `27cd5ecfaeed67ec304a2c770f83761dbd38c15137d498c6866e787f0c9a1121` |

---

## Executive Summary & C24 Action Matrix

| Entry / PR | C23 (`5b1b1b733`) Hunk Check | Direct MI210 (`gfx90a`) Verdict | Zen 5 EPYC 9655 Verdict | Recommended C24 Action |
|---|---|---|---|---|
| **`intake-3069` `#31898`** (`add_scratch` in `graph_optimize`) | 1/9 clean (C23 lacks `graph_optimize_params` + `add_alloc_dep`) | **P0 ARCHITECTURE.** Fixes C23's 5 `AK-GAP2-Q81-REUSE` blind spots (0% hit rate on MoE `MUL_MAT_ID`, `q8wvsk`, `q8wp`, `q8mf`, `MMQ`, uncaptured runs). Saves ~45–55% of A3B `quantize_q8_1` launches (`~1.4–1.7 ms/step`) + ~128–192 launches/step on 27B! | **MEDIUM.** Enables `ggml-cpu` `add_scratch` activation-quant reuse across `ne11=2..8` MTP verify & non-adjacent/MoE siblings (beyond `AK-Q38FN-CPU-GDNPROJ-FUSE`). | **PORT INFRA (~70 LOC) + WIRE CONSUMER IN C24** for `C24-A3B-QUANT-Q81-MULTIROW` & `C24-TAILFUSE2-REHAB`. |
| **`intake-3079` `#30489`** (Fuse GLU into MMQ `Q8_1` quantize) | **9/24 clean** (`quantize.cu` 5/7, `quantize.cuh` 1/1 clean!) | **P0 HIGH — OUT-OF-THE-BOX HIP `gfx90a`!** Zero NVIDIA intrinsics; +0 LDS, +4 VGPRs; preserves `AKX-ALL-31 v2`. Saves `328 MB–1.31 GB` F32/step on A3B prefill, covers `DS41 MXFP4`, 27B `ub=12..128`, and all 30/64 mixed-quant UD layers. Strictly complementary to G2 (`ef0a8864a`, `ub<=16`). | **LOW-MED.** Design transfer (`GLU -> quantize_row_q8_K`) for CPU prefill. | **PORT INTO C24 (~150 LOC) WITH ALL 4 C23 DISPATCH GUARDS** (protect `q8wp`/`q8mf`/`q8wvsk`/`q8_skinny`/`AK-MMID-SPLIT16`!) + port 8-node forward-window matcher to `G2`. |
| **`intake-3082` `#32566`** (Zero-block `amax==0` guard) | 0/1 clean (C23 lacks `quantize_mmq_few_store`) | **P0 LIVE BUG EXPOSED IN C23 `quantize_mmq_q8_1` (`quantize.cu:500-506`)!** Active on EVERY `MMQ`/`MMQ_MMID` call (`127/0 = +Inf`, `0*Inf = NaN` → C++ UB / LLVM `fptosi` poison!). All 7 custom `q8*` quantizers are `amax==0` safe, but vulnerable to HIP-FTZ subnormal underflow (`0 < amax < 1.49e-36f`). | **NONE.** | **IMMEDIATE 2-LINE C24 BUGFIX** in `quantize.cu:500-506` (`d = amax/127.0f; d_inv = d > 0.0f ? 127.0f/amax : 0.0f;`) + harden `d == 0.0f` in `q8*` quantizers. |
| **`intake-3081` `#31247`** (Exact quantized-int8 `DS4` sum) | 0/3 clean (replaced by `AKX-ALL-31 v2` + `C6-Q4-MMVQ-FIX`) | **DO NOT CHERRY-PICK — C23 IS STRICTLY SUPERIOR!** C23's raw `int16` `qsum` decoded in FP32 avoids `#31247`'s FP16 `±inf` overflow (`|x|~3e4..6e4`) and is 12-bit exact. **FREE SPEEDUP EXPOSED:** C23 still runs dead `float sum = xi` in `quantize_q8_1<true>`/`1d<true>`, and `IQ1_S` (`vecdotq.cuh:1279`) is the ONLY float `ds.y` reader left! | **NONE** (CPU already stores `d * sum(q)`). | **REJECT RAW PORT; LAND C24 CLEANUP:** fix 1-line `IQ1_S` reader + delete dead `sum = xi` reduction (skip sum completely for `Q8_0`!) + fix `D2S6` (`Q2_K`). |
| **`intake-3064` `#32065`** (CUDA few-row MMQ for `MUL_MAT_ID`) | N/A (CUDA `mmq-few.cu`) | **ADOPT COMPACTION PATTERN, REJECT 16-COL MFMA FOR A3B `Q8_0`!** At `ub=4..16`, A3B has only `1.05–2.8` tokens/expert (65–93% MFMA column waste; even RTX PRO 6000 saw `+2%` raw kernel time on `35B-A3B Q8_0`). **HIGH VALUE:** port `#32065`'s `2,052 B` LDS bitmask `pairs` compaction + quantizer onto an **EXPERT-GROUPED `mul_mat_vec_q_moe` `dp4a` kernel**! | **MEDIUM.** Prioritize `ny=2,3,4` multi-RHS streaming ZMM `Q8_0`/`IQ4_XS` + short-K (`K=512`) row-parallelism (`POST1129-CPU-SPECDEC-RECAL`). | **DESIGN EXPERT-GROUPED `dp4a` + LDS BITMASK COMPACTION FOR C24 A3B** (fuses `mm_ids_helper` + `quantize_q8_1`, deduplicates hot-expert weights across 8 MB L2, replaces 2-launch `SPLIT16`). |
| **`intake-3070` `#29948`** (Fused gate/up + GLU in MMQ) | 21/78 clean | **MED-HIGH ONLY WITH CDNA2 `R=2` PORT.** `#29948` is NVIDIA Turing+ & dense-only (`GGML_ASSERT(!ids)`), and `R=8` breaks on `gfx90a` MFMA. Setting **`R = 2`** aligns 100% with wave64 `nrows=2` loaders (0 divergence, +0 LDS, +0 AGPRs, ~+2–4 VGPRs!). Highest MI210 payoff is **MoE `A3B` prefill (`ub >= 17`, 98.5% CU eff.)** and homogeneous `UD-Q4_K_M` (`>= 85%` gate). | **NONE.** | **DEFER RAW PORT; DESIGN CLEAN-ROOM CDNA2 `R=2` VARIANT** for MoE prefill (`ub >= 17`) + `EXL3-LB1b` K-quants, paired with `#32344` & `#31047`. |
| **`intake-3080` `#32344`** (Fix 15–50% HIP MoE regression) | 0/3 clean (C23 predates `#29948`/`#31047`) | **MANDATORY C24 INVARIANT.** Unfused C23 uses `stream_k=true` (100% of `mmq-config-cdna.cuh`) & pre-`#29948` XY order, so C23 is NOT regressed. **HOWEVER**, any fused MMQ (`has_fusion=true`) forces MI210 off `stream_k` onto `block_nums_xy_tiling`, requiring `rows_innermost = (args.ids_dst != nullptr)`! | **NONE.** | **HARD INVARIANT** on any C24 `#29948` or `#31047` port to MI210. |
| **`intake-3063` `#31533`** (CUDA few-row MMQ BS 2–24) | N/A (CUDA `cp.async`) | **ADOPT `src1` MMA-FRAGMENT LAYOUT (~44% LEVER).** `cp.async` ring is NVIDIA-only; on MI210 pair pre-quantized `16x16x16i8` `src1` layout (`int4` coalesced straight into VGPRs, 0 LDS) with C23's coalesced LDS (`q8mf` V3) or in-place packed weights (`q8wp`/`I8PC`). | **MEDIUM.** Narrow-N `Q8_K`/`Q8_0` `src1` L1D/L2 packing + per-quant `N`-crossover recalibration (`POST1129-CPU-SPECDEC-RECAL`). | **ADOPT `src1` FRAGMENT-LAYOUT PRINCIPLE** in `q8wp`/`q8mf` & future K-quant verify kernels. |
| **`intake-3053` `#32224`** (HIP few-row MMQ WMMA RDNA3/4) | N/A (RDNA3/4 WMMA) | **NEGATIVE TRANSFER PROOF FOR DIRECT LOADS; SUPERSEDED ON `Q8_0`.** Direct global loads across 16 rows × 4 lanes/row **FAIL 2–3× on CDNA2** (`IMbackK` Nov 15 CDNA port perf-negative; our `q8wm` `0.30x–0.48x` due to 3× TA/L1 tag amplification in 16 KB L1!). `Q8_0` superseded by `q8wv`/`q8mf`/`q8wp`. K-quants (`9–15%` MMVQ / `23–31%` MMQ roofline) have headroom ONLY with coalesced LDS/repack. | **MEDIUM.** Direct weight streaming + per-quant `N`-crossover gates (`POST1129-CPU-SPECDEC-RECAL`). | **DECLINE DIRECT-LOAD CDNA PORT; RECORD NEGATIVE RESULT** (prevents repeating `q8wm` / `IMbackK` trap). |

---

# PART A — Few-Row Quantized GEMM Lineage (`#31533`, `#32224`, `#32065`)

## 1. `intake-3063` (`ggml-org/llama.cpp#31533`) — CUDA Few-Row MMQ for BS 2–24

### 1.1 Architecture & Performance Attribution (`pr_31533.diff`)

- **Problem solved:** At speculative-decoding verify widths (`2..24` cols, e.g., DFlash2 7-draft = 8 cols), MMVQ repeats scalar `dp4a`/dequant/scaling per column while MMQ (`128`-row tiles + stream-K fixup + block-wide `__syncthreads` per K step) underfills SMs and pays heavy barrier/fixup overhead.
- **Kernel geometry (`mul_mat_q_few<type, ncg, nmt>`, `+1073/-29`, 10 files):**
  - `MMQ_FEW_NCOLS = 8` cols/group (`mma.sync.aligned.m16n8k32` `tile<16,8,int>`, or `m16n8k16` for `Q6_K`/`Q3_K`), `MMQ_FEW_MAX_NCG = 3` (`2..24` cols), `MMQ_FEW_NROWS = 16`, `MMQ_FEW_NWARPS = 4` (`128` threads, `__launch_bounds__(128, 1)`).
  - **Tall 32-row tiles (`nmt = 2`)** only when `ncg == 2` (`9..16` cols), `nrows_x >= nsm * 32`, and `type ∈ {Q3_K, Q4_K, Q5_K, IQ3_S, IQ4_NL, IQ4_XS}` (halves `src1` loads/weight-byte; excluded for `Q6_K`/`Q8_0` SMEM limits and `ncg == 3` register spills).
  - **8 supported quants & per-type `min_ncols` gates (`mmq-few.cu:908-939`):** Ampere–Blackwell (`RTX 5090` tuned): `Q3_K: 3`, `Q5_K: 3`, `Q4_K: 4`, `IQ4_NL: 4`, `Q6_K: 4`, `Q8_0: 5`, `IQ3_S: 5`, `IQ4_XS: 6`. DGX Spark (`GB10`): `IQ4_NL: 8`, `IQ4_XS: 8`, other 6 types: `2` (plus requires address-order `ggml_cuda_prefetch_l2` loop before K-loop). Requires `K = ne00 >= 8*QK_K` (`2048`), `ne00 % (nunits_stage * QK_K) == 0`, 16 B `src1` alignment.
- **Dedicated `src1` MMA-fragment layout (`quantize_mmq_few_q8_1`, `quantize.cuh:24-31`, `144 int4 = 2,304 B` per 256-K × 8-col group):**
  - `qs: int4[4][32]` — `[j][lane]` packs B fragments of sub-blocks `2j` & `2j+1` for lane `(g=lane/4, t=lane%4)`. Every lane loads all 8 sub-blocks straight into registers via **4 coalesced 16 B `int4` loads (`0` SMEM)**.
  - `ds: int4[4][4]` — `[t][j]` packs `d` (`D4`) or `(d, sum)` (`DS4`, exact quantized-int8 sum per `#31247`) aligned directly to `C.x[0..3]`. Zero-pads cols `>= ne1`.
- **Per-warp `cp.async` SMEM ring (`mmq-few.cu:618-735`):** Each of the 4 warps owns an independent SMEM ring (`nstages = 3` for `Q6_K`, else `2`; `nunits_stage = 1` for `Q6_K`/`ncg>2`/`nmt>1`, else `2` = 512 values/stage) using `cp_async_cg_16<0>` (16 B global→SMEM DMA bypassing L1, 0 registers), odd-16B-multiple padded SMEM strides for unaligned block sizes (`Q6_K` 210 B, `Q3_K`/`IQ3_S` 110 B), **pre-PDL weight prefetch** (`mmq_few_is_constant` overlapping weight DRAM fetch with `quantize_mmq_few_q8_1`), **zero `__syncthreads()` inside the K-loop**, and a single deterministic epilogue SMEM reduction across warps `1..3` → warp `0` (no stream-K fixup kernel).
- **Measured attribution & speedups:**
  - RTX 5090 `Qwen3.8-27B` 8 tokens: tuned MMQ `+0.4%`, per-warp-K MMQ `-4.8–5.4%`, `mmq-few` **`-14.3%`** Q4_K matmul time — **~44%** from `src1` MMA-fragment layout, **13–20%** from pre-PDL weight copies, **~36–43%** from zero-barrier per-warp structure.
  - SPEED-Bench coding (`Qwen3.8-27B UD-Q4_K_M` + DFlash2 7-draft, 80/80 faster): RTX 3090 Ti **`1.344x`** (`58.87→43.81 ms/step`, `57.58→77.70 tok/s`), RTX PRO 6000 Max-Q **`1.183x`** (`27.86→23.54 ms`), RTX 5090 **`1.180x`** (`23.92→20.26 ms`, `141.50→170.67 tok/s`), DGX Spark **`1.106x`** (`103.36→93.43 ms`). Independent SM80 CMP 170HX (`mercant1982`): Q4_K `ub=8` latency **`-69.0%` to `-70.3%`**.
  - Reviewer follow-up (`anujj` `discussion_r4511053404`): adding gate/up+GLU fusion + single-launch `q/k/v` & GDN `qkv/z/alpha/beta` delivered an additional **`1.11x`/pass (`1.07x`/step)** because fixed quantize+launch+tail overhead dominates tens-of-microsecond `2..24`-col matmuls.

---

## 2. `intake-3053` (`ggml-org/llama.cpp#32224`) — HIP Few-Row MMQ with WMMA (RDNA3/3.5/4)

### 2.1 Steering-Note Verification Audit

| Steering Claim | Verdict | Primary-Source Evidence & Forensic Nuance |
|---|---|---|
| Merged `2026-11-28`, commit `8d19519` | **CONFIRMED** | `mergedAt: 2026-11-28T12:27:37Z`, `mergeCommit: 8d19519d4a956485a4bc8b513d724b735ca7546e`, 3 commits (`f5b0a5a` Aman Gupta, `566e61c` & `99a4438` Carl Philipp Klemm / `IMbackK`), merged by `CISC`. |
| "`mul_mat_q_few_wmma` on RDNA3 16×16×16 int8 WMMA, Q4_K/Q5_K/Q6_K/IQ4_NL up to 16 cols, own 16-col `src1` layout, direct global rows (register ring slower), `<=216` VGPRs no scratch" | **CONFIRMED (with RDNA4 scope)** | Verbatim in PR body & diff (`+514/-17`, 3 files). `half` template flag specializes `<=8` cols (skips `v >= 4` loads/accumulators on RDNA3). Excludes `Q8_0` (*"only beat MMQ above 16 columns"*), `ncg=2` (`32` cols spilled on ROCm 7.2), `has_ids` (`MUL_MAT_ID`), `ne00 < 8*QK_K` (`<2048`), and `ne00 % QK_K != 0` (caught by `thelittlefireman` `discussion_r4621370217` for `IQ4_NL` block size 32). `<=216 VGPRs, no scratch` measured on `gfx1151` ROCm 7.2.4 initial commit (not re-reported after `mma.cuh`/RDNA4 refactor). |
| "Qwen3.8-27B UD-Q4_K_M on Radeon 8060S: `ub8 70.2->92.7 t/s (1.32x)`, `ub8` pass `114->86 ms`, `ub12/16 1.03-1.04x`" | **CONFIRMED** | Verbatim (`llama-bench -p 576 -n 0 -ub 4,8,12,16,18,24`, 3 rounds, ROCm 7.2.4): `ub4 50.6→50.9 (1.00x)`, `ub8 70.2→92.7 (1.32x)`, `ub12 123.8→128.0 (1.03x)`, `ub16 162.2→168.0 (1.04x)`, `ub18 121.6→121.7`, `ub24 159.3→159.2`; master `ub8` `114 ms` (worse than `ub12/16` `97–99 ms`) → `86 ms`. |
| **"Hardware: RDNA3.5 only; no WMMA on `gfx90a`, does not run on MI210; maintainer requested an MFMA variant"** | **OVERTURNED on "RDNA3.5 only"; PARTIAL on MFMA!** | **MAJOR CATCH:** On Nov 14–15 (`commit 566e61c`), `IMbackK` refactored `#32224` onto `mma.cuh`, added **RDNA3.0 (`gfx1100`, RX 7900 XTX)** tuning, AND ported + enabled **RDNA4 (`gfx1201`, RX 9070 XT / AI PRO R9700)**! Merged gate (`mmq-few.cu:431-433`): `GGML_CUDA_CC_IS_RDNA3(cc) \|\| GGML_CUDA_CC_IS_RDNA4(cc)`. Three tuning tables (`L403-429`): RDNA4 (`Q4_K/Q5_K 3–16`, `Q6_K 5–16`, `IQ4_NL 6–16`), RDNA3.0 (`Q4_K/Q5_K 2–16`, `Q6_K/IQ4_NL 5–16`), RDNA3.5 (`Q4_K 3–16`, `Q5_K 3–8`, `Q6_K 6–16`, `IQ4_NL 7–16`). `pp64` `ub=8` speedups: **RX 7900 XTX** `llama 8B Q4_K_M 1.84x` (`424.16→778.68`), `Q5_K_M 1.67x`, `qwen35 27B Q5_K_M 1.58x` (`132.44→209.25`), `Q6_K ub16 1.33x` (note `granitemoe 3B.A800M IQ3_S` regressed `0.91x`); **AI PRO R9700 (RDNA4)** `llama 8B Q4_K_M 1.88x` (`334.63→628.42`), `Q5_K_M 1.72x`, `qwen35 27B Q5_K_M 1.68x` (`99.85→167.30`), `Q6_K 1.42x`. **CRITICAL CDNA FINDING:** `IMbackK` actually **tried a straight CDNA MFMA port on Nov 15 (`issuecomment-6892281778`) and reported it was PERF-NEGATIVE even with tuning!** |

### 2.2 Five Core Architectural Principles & Three-Architecture Memory-Physics Comparison (NVIDIA vs RDNA3/4 vs MI210 CDNA2)

The 5 core principles in `#32224`: (1) **Transposed MMA operands (`A = src1, B = src0, C = A @ B` `J_MAJOR`)** so lane `l` decodes weight row `l%16` and receives outputs for that exact row `l%16`, keeping `src0` scales 100% lane-local with 0 shuffles/LDS weight staging; (2) **Dedicated 16-col `src1` layout** (`qs: int4[8][16][2]`, `ds: int4[8][2][2]`, zero-padded cols `>= ne1`, `half` flag for `<=8` cols); (3) **Small `16`-row tiles** with K split across warps + single epilogue LDS reduction (3–7 KB LDS vs MMQ's 128-row LDS staging); (4) **Direct global weight loads** (beating a VGPR-buffered ring on RDNA3/4); (5) **Per-arch, per-quant column-range crossover gates**.

| Architectural Dimension | NVIDIA Ampere–Blackwell (`#31533`) | AMD RDNA3/4 (`#32224`) | AMD MI210 CDNA2 (`gfx90a`, `C23`) |
|---|---|---|---|
| **MMA operand transpose (`A=src1, B=src0`)** | `m16n8k32` (`tile<16,8>`) | `16x16x16i8` WMMA (`cols = 2v + l/16` RDNA3; `8*(l/16)+v` RDNA4) | **EXACT MATCH on `v_mfma_i32_16x16x16i8`** (`C23 mma.cuh:107-151,1423-1434`): lane `l` holds `src0` row `l%16`, K-quarter `l/16` (4 int8), receives `C` for row `l%16`, cols `4*(l/16)+v` (`v=0..3`) — **100% lane-local scales!** Avoid `32x32x8i8` for `M <= 16` (wastes 50% MFMA throughput; dropped in `mmq-q8-mf.cu:51,68`). |
| **Register capacity** | 255 regs/lane (16-col/24-col ceiling) | 256 VGPRs/lane (`<=216` VGPR cap → 16-col ceiling) | **2× CAPACITY:** **256 ArchVGPR + 256 AccVGPR (AGPR) = 512 unified regs/lane.** `16x16x16i8` accumulates into 4 AGPRs, freeing VGPRs (`q8wp`: 96 VGPRs, 0 spill, occ 5). |
| **Async global→SMEM DMA & cache hierarchy** | `cp.async.cg.shared.global` (16 B/lane, bypasses L1, 0 regs) → 2–3-stage SMEM ring guarantees coalesced 128 B sectors. | No `cp.async`; VGPR ring overflowed 256 VGPRs. **32 KB L0/WGP + 32–96 MB Infinity Cache (MALL L3)** absorbed uncoalesced direct global loads! | **HARD FAIL FOR DIRECT GLOBAL LOADS (DOUBLE INDEPENDENT PROOF)!** (a) `IMbackK`'s Nov 15 straight CDNA port on `#32224` was **perf-negative**; (b) our own MI210 **Design 4 (`q8wm`, `GGML_HIP_Q8W8=3`, `q8-w8-design-note-20261125.md:75-105`)** built this exact `16x16x16i8` direct-load pattern on 27B Q8_0 `w=8`, cutting wave-inst/B **3×** (`0.034` vs `0.101`) at 47–68 VGPRs & occ 7–8, and **STILL LOST 2–3× (`0.48x` MW2, `0.30x` MW4 vs `q8wv`)!** **Physics:** wave64 split across 16 rows × 4 lanes/row (`stride 5,440 B` Q8_0 / `2,304–4,096 B` K-quants) touches 32–48 partial 64 B lines (**3× TA/L1 tag amplification**), thrashing MI210's tiny **16 KB L1/CU + 8 MB L2**! |
| **Verify width `w=8` column utilization** | `ncg=1` (8-wide native!) | `half` flag zero-pads/skips upper 8 cols of 16-wide WMMA | **C23 BEATS `#32224`'s `half` split:** `q8wm`/`q8wp` pack **2 block parities into the 16-wide A tile** (`c' = 8*parity + col`), so ALL 16 cols of `16x16x16i8` do useful work at `w=8` (97.2% of 27B DFlash2 calls) with zero padding waste! |
| **Optimal MI210 (`gfx90a`) design & quant status** | — | — | **NEVER use direct global loads.** Use (a) **coalesced `buffer_load_dwordx4` → single-buffer LDS + 3-deep VGPR pipeline** (`mmq-q8-mf.cu` V3, 70–104 KB/CU in flight) OR (b) **in-place MFMA-packed weights** (`q8wp`/`I8PC`, 1 KB contiguous `dwordx4`, 0 VRAM overhead), **PLUS `#31533`'s 44% lever**: pre-quantized `16x16x16i8` `src1` layout loaded straight into VGPRs (`0` LDS). **Q8_0:** superseded by C23 `q8wv`/`q8mf`/`q8wp` (`Q8-W8-LIMITER-1`; note `intake-2720` `#32266` failed 27B Q8_0 because GCN `gfx906` only, rows `<=1024`, `N=9..24` excludes `w=8`). **K-quants (`Q4_K/Q5_K/Q6_K/IQ4_NL`):** C23 `mmvq.cu:766-776` gets only **9–15% HBM roofline** and MMQ **23–31%** at `ne11=5..8` — real headroom IF MI210 serves K-quant dense models, using coalesced LDS/repack. |

- **Zen 5 EPYC 9655 Transfer (485.9–539.3 GB/s DDR5-5600):** Three principles transfer directly to CPU verify widths (`N=2..8`, e.g., `Q38FN` MTP `D=4` → width 5): (1) pack `src1` into narrow-N `Q8_K`/`Q8_0` column tiles resident in L1D/L2; (2) stream weights `src0` directly from DDR5 without heavy GEMM repacking; (3) recalibrate **per-quant `N`-range crossovers** (1-col GEMV vs narrow-N `iqk` tinyBLAS vs full GEMM) in `POST1129-CPU-SPECDEC-RECAL` now that DDR5 bandwidth jumped 3.5× (`155 → 539 GB/s`).

---

## 3. `intake-3064` (`ggml-org/llama.cpp#32065`) — CUDA Few-Row MMQ for `MUL_MAT_ID` (MoE)

### 3.1 Single-Kernel LDS Expert-Pair Compaction & Short-K Row-Split (`pr_32065.diff`)

- **Zero-host-sync compaction + quantization (`quantize_mmq_few_id_q8_1`, `quantize.cu:591-677`):** Replaces BOTH `mm_ids_helper` and `quantize_mmq_q8_1` with **1 kernel launch** (`ggml_cuda_mul_mat_id_needs_sync == false`, CUDA/HIP-graph safe).
  - **Shared memory:** `(2 * n_experts + 1) * sizeof(int)` = **only `2,052 B` (~2 KB) for 256 experts** (trivial inside MI210's 64 KB LDS).
  - **Algorithm (`n_tokens <= 32`, 1 bit/token):** (1) Zero `unsigned int tokens[n_experts]`; scan `nentries = n_tokens * n_expert_used` and `atomicOr(&tokens[e], 1u << token_idx)` (safe since top-K selects distinct experts per token). (2) Warp 0 runs `warp_prefix_inclusive_sum` over `ceil(n_experts / WARP_SIZE)` experts (4 experts/lane on wave64 MI210!), accumulating `ceil(__popc(tokens[e]) / 8)` pairs per expert → `pair0[e]` and `npairs` (experts stay in ID order, entries ranked ascending by `rank = __popc(tokens[e] & ((1u << token_idx) - 1u))`). (3) Block `(0,0)` emits `pairs` (`10 ints/pair`: `expert`, `count ∈ [1..8]` or `0` tail, `8` entry indices) bounded tightly by `npairs_max = min(nused + (nentries - nused)/8, n_experts * ceil(n_tokens/8))`. (4) Every block `(entry_idx, k_chunk)` looks up `pair_idx = pair0[e] + r/8`, `col = r%8` and scatters quantized `float4` slices of `src1` straight into `vy[pair_idx]` in MMA-fragment layout. *(Broadcast gate/up `ne11==1` quantizes each token `n_expert_used` times — acceptable at `ub<=24` since `src1 <= 192 KB` stays L2-resident.)*
- **Short-K row-split (`mmq_few_ksplit = !has_ids || nunits >= 8`):** For short `K < 2048` (specifically **Qwen3.6-35B-A3B `ffn_down_exps`, `K = 512`, `nunits = 2`**), the 4 warps **split rows instead of K** (**64 rows/block**, 16 rows/warp, **zero epilogue `__syncthreads()`**).
- **Dispatch & Q4_K vs Q8_0 split:** On Ada/Blackwell, starts at `get_mmvq_mmid_max_batch + 1 = 9`, and **gate+up stay on fused MMQ** (`#29948`), so `#32065` runs ONLY on `ffn_down_exps` at `ub = 9..24`.
  - `Qwen3.6-35B-A3B Q4_K_M`: RTX 5090 **`1.072x–1.079x`** (`ub=12–16`), `1.055–1.062x` (`ub=18–24`), flat `0.998–1.004x` (`ub=4–8` MMVQ); DGX Spark **`1.029–1.099x`** (`ub=2..8`). `Qwen3-30B-A3B` `ffn_down` (`K=768`, `768 % 512 != 0`) stays on MMQ.
  - **`Qwen3.5-35B-A3B Q8_0` on RTX PRO 6000 (`am17an`, exact match to our served A3B Q8_0 quant):** `ub=4,8`: `0.99x`; `ub=12,16`: **`1.02x`** (`1481→1516`, `1797→1837 t/s`); `ub=18,24`: `1.01x`. With `GGML_CUDA_PDL=0` at `ub=16`, **`nsys` showed few-row down-proj + quantize took ~2% MORE kernel time than MMQ + helpers** — the `+2%` e2e gain came **entirely from fewer launches and overlap**, not faster compute!

### 3.2 Exact Transfer to Served `Qwen3.6-35B-A3B-MTP-Q8_0` (MI210 + Zen 5)

| Verify `ub` (Workload) | `(tok, slot)` Entries | Uniform `E[Active Experts]` | Uniform Mean Tok/Exp | Skewed Mean Tok/Exp | `C23` (`5b1b1b733`) MI210 Dispatch |
|---|---:|---:|---:|---:|---|
| `ub = 4` (MTP `D=3`) | 32 | 30.6 | **1.05** | ~1.3–1.7 | `MMVQ_MMID` (`mul_mat_vec_q_moe`, 1 launch) |
| `ub = 5` (served MTP `D=4`) | 40 | 37.6 | **1.06** | ~1.4–1.8 | `MMVQ_MMID` (1 launch) |
| `ub = 8` (DFlash2 / `np2×D=3`) | 64 | 57.5 | **1.11** | ~1.5–2.1 | `MMVQ_MMID` (1 launch) |
| `ub = 16` (`np4×D=3` / `np2×D=7`) | 128 | 102.0 | **1.25** | ~1.9–2.9 | `MMVQ_MMID_SPLIT16` (2 launches of `8+8`, default ON C18+) |
| `ub = 17..24` (`np4×DFlash2`) | 136..192 | 107..136 | 1.27..1.41 | ~2.1–3.5 | `MMQ_MMID` (`mm_ids_helper` [256 blks] + `quantize_scatter` + `MMQ` [256 exp]) |

- **Why a straight MFMA `mul_mat_q_few` port is WRONG for MI210 A3B Q8_0 (`ub=4..16`):** With `1.05–2.8` tokens/active expert, an 8- or 16-col MFMA tile wastes **65–93%** of its width on zero padding; Q8_0 is bandwidth-bound (`1.11 MB`/expert, active set `34–113 MB` overflows MI210's 8 MB L2!), and `AK-MMID-SPLIT16` (`ggml-cuda.cu:2197`, `mmvq.cu:670-683`) already prevents the `ub=9..16` MMQ cliff.
- **HIGH-VALUE MI210 TRANSFER:** Adopt `#32065`'s **single-kernel `2,052 B` LDS bitmask `pairs` compaction + quantizer**, paired with an **EXPERT-GROUPED `mul_mat_vec_q_moe` `dp4a` kernel** (NOT 16-col MFMA!):
  - Each block consumes 1 compacted `(expert, count <= 8, entries[])` pair (`gridDim.y = npairs_max`), streams that expert's `Q8_0` weights **ONCE** from HBM into VGPRs, and runs `v_dot4_i32_i8` (`dp4a`) across ONLY the `count` active tokens — **0% empty-column padding, 100% hot-expert weight deduplication across MI210's overflowing 8 MB L2, 1 launch replacing `SPLIT16`'s 2 launches at `ub=9..16`, fuses `mm_ids_helper` + `quantize_q8_1` (`C24-A3B-QUANT-Q81-MULTIROW`), and pairs cleanly with `#32215` DPP + `readlane(63)` on `mmvq.cu:1715`**! For `ffn_down_exps` (`K=512`, `16` Q8_0 blocks = 1 wave64 iteration), splitting rows across warps mirrors `mmq_few_ksplit=false` (0 epilogue `__syncthreads`).
- **Zen 5 EPYC 9655 Transfer (`POST1129-CPU-SPECDEC-RECAL`):** `ggml-cpu` already buckets tokens per expert and dispatches exact `ny = count(expert)`. Prioritize **multi-RHS `ny = 2, 3, 4` streaming ZMM kernels (`Q8_0`, `IQ4_XS`)** + **row-parallelism across cores** for short `K=512` `ffn_down_exps` under post-11-29 `485–539 GB/s`.

---

# PART B — Scheduler Scratch & MMQ Fusion Ecosystem (`#31898`, `#29948`, `#30489`, `#32344`)

## 4. `intake-3069` (`ggml-org/llama.cpp#31898`) — Scheduler `add_scratch` in `graph_optimize`

### 4.1 Backend-Agnostic Architecture (`pr_31898.diff`)

`#31898` (`+127/-6`, 3 files: `ggml-backend-impl.h`, `ggml-backend.cpp`, `tests/test-alloc.cpp`) adds one callback to `struct ggml_backend_graph_optimize_params`:

```c
struct ggml_tensor * (*add_scratch)(void * user_data, size_t nbytes,
                                    struct ggml_tensor * first,
                                    struct ggml_tensor * last);
```

- Reserves `nbytes` (`GGML_ASSERT(nbytes > 0)`) as a 1D `GGML_TYPE_I8` tensor inside the backend's normal compute buffer, allocated right before `first` (`GGML_OP_NONE` on `split->backend_id`) and kept live via `alloc_deps[last]` until after `last` completes (both in post-optimized graph order). Enforces fail-closed checks `"add_scratch: last is before first"` and `"add_scratch: first is not a node of the graph"`.
- **Structural wins over private `cudaMalloc` pools:** (1) Automatically counted by `--fit`; (2) recycled across layers by `ggml-alloc`; (3) capture-independent (works with and without HIP graphs); (4) unlocks **four consumers** (`am17an` C2/C3): shared `src1` `quantize_q8_1` (`q/k/v`, GDN `qkv/z/alpha/beta`, `gate/up`), shared `mul_mat_id` routing (`ids_src1`/`ids_dst`/`expert_bounds`), direct fused producer-epilogue write of quantized `q8_1`/`fp4` into down-proj `src1` (*"already worth 6% prefill"*), and cuBLAS/CUTLASS workspace handles. Backend stores the returned `ggml_tensor *` in `first->extra` or a per-context map (prefer per-context `unordered_map` to avoid `extra` collisions with meta-backend `#28999`).

### 4.2 Exact `C23` (`5b1b1b733`) Blind-Spot Audit & MI210/Zen 5 Payoff

`C23` already carries `AK-GAP2-Q81-REUSE` (`mmvq.cu:2306-2584`, `GGML_HIP_Q8_1_REUSE_BATCH=1` default ON), **but it has FIVE structural blind spots**:

| Kernel Path in `C23` (`5b1b1b733`) | Quantizes `src1`? | Caches `src1_q8_1` Across Siblings? | Exact C23 Code Proof & Failure Mode |
|---|---|---|---|
| `mmvq.cu` dense (`ids==nullptr`, `ne11<=8`, `ne12==1`) | Yes (`quantize_row_q8_1_cuda`) | **HIP graph capture ONLY** (`curr_stream_no==0`) | `mmvq.cu:2517-2573`: private `cudaMalloc` `mmvq_q8_1_graph_arena` (invisible to `--fit`, never frees mid-graph!). **0% hits outside capture** or multi-stream. |
| **`mmvq.cu` MoE (`ids!=nullptr`, `MMVQ_MMID` & `SPLIT16`)** | Yes (multi-row `ne12 = ub`!) | **NO — 0% HIT RATE!** | **`mmvq.cu:2518,2520` hard-requires `ids==nullptr && ne12==1`!** Every A3B layer quantizes the exact same `ffn_norm` (`[2048, ub]`) **3–4× separately** (`gate_exps`, `up_exps`, `gate_shexp`, `up_shexp`) = **82–123 redundant multi-row launches/step!** |
| `mmq-q8-wvsk.cu` (27B `M=5..11`, default ON) | Yes (`q8wv_quantize` `L336`) | **NO** | Fresh pool alloc + `q8wv_quantize` on every `q/k/v`, `qkv/z`, `gate/up` call! |
| `mmq-q8-w8.cu` (`q8w8`/`q8wp`, `M=8` / `I8PC`) | Yes (`q8wp_prep` `L1276`, `q8w8_quantize` `L1314`) | **NO** | Fresh pool alloc + prep on every call! |
| `mmq-q8-mf.cu` (`q8mf` `M=9..16`) & `mmq.cu` (`MMQ`/`MMQ_MMID`) | Yes (`q8mf_pre_i8`, `quantize_mmq_q8_1`, `mm_ids_helper`) | **NO** | Re-quantizes `src1` & re-runs `mm_ids_helper` on EVERY `gate_exps` + `up_exps` call! |

- **Direct impact on `C24-A3B-QUANT-Q81-MULTIROW` (`3.1 ms/step = 9.1%`):** Keying `add_scratch` by base tensor (`src1->view_src ? src1->view_src : src1`, plus `(ne10_padded, n_rows_total, q4k_isum, layout)`) lets all 4 `ffn_norm` consumers share **ONE** `quantize_q8_1` launch (**-75%** on `ffn_norm`, **~45–55%** total A3B `quantize_q8_1` launches = **`~1.4–1.7 ms/step`** before DPP speedup!) AND shares `mm_ids_helper` routing + `quantize_scatter_mmq_q8_1` across `gate_exps`/`up_exps` at `ub >= 17` and prefill.
- **Direct impact on `C24-TAILFUSE2-REHAB` (27B Q8_0):** Eliminates **~128–192 quantize launches/step** across 64 layers (`q/k/v`, `qkv/z`, `gate/up`) AND gives fused `rms_norm + q8mf_pre_i8` / `G2` SwiGLU-into-`q8mf_pre_i8` a `--fit`-tracked, layer-recycled destination buffer.
- **Zen 5 EPYC 9655 Transfer:** `C23`'s `AK-Q38FN-CPU-GDNPROJ-FUSE` (`ggml-cpu.c:4758-4955`, default OFF) merges only adjacent `ne11==1` `Q8_0`/`F32` siblings. `add_scratch` lets `ggml-cpu` share `quantize_row_q8_K`/`q8_0` across **non-adjacent siblings, `ne11=2..8` MTP verify, and MoE `gate_exps`/`up_exps`/`shexp`** under post-11-29 `485–539 GB/s`.
- **C23 patch applicability:** `1/9` hunks exact-clean (C23 uses older 2-arg `graph_optimize`). Small, self-contained **~70-line backport** of `add_alloc_dep` + `add_scratch` + `test_graph_optimize_scratch`.

---

## 5. `intake-3070` (`ggml-org/llama.cpp#29948`) — Fused FFN Gate/Up + GLU in MMQ

### 5.1 Architecture, Scope Correction & Exact CDNA2 `gfx90a` `R = 2` Port Proof

**SCOPE CORRECTION:** `#29948` (`+442/-181`, 6 files, merged `2026-10-25`) implements **DENSE `MUL_MAT` ONLY** (`mmq.cu:175`: `GGML_ASSERT(gate && !ids && ...)` — `anujj` C5 noted the `MUL_MAT_ID` extension `+10.2%` GB10 / `+6.1%` 5090 landed separately) and **NVIDIA Turing+ ONLY** (`turing_mma_available`, `#ifdef TURING_MMA_AVAILABLE`). It covers 5 quants (`Q4_K`, `Q5_K`, `Q6_K`, `Q8_0`, `IQ4_XS`), 4 GLU ops (`SWIGLU`, `GEGLU`, `SWIGLU_OAI`, `SWIGLU_CLAMP`), requires `ne01 % 128 == 0` (`!fallback`) and **wave efficiency `>= 90%`** (since fused MMQ cannot split K via stream-K), and gained `+7.1%` (`Q4_K_M`), `+7.3%` (`Q8_0`), `+7.4%` (`IQ4_XS`) on GB10 `Qwen3.8-27B pp16384`.

- **Single-accumulator row interleaving:** Alternates chunks of `GGML_CUDA_MMQ_FUSION_ROWS = 8` rows of `up` and `gate` inside the existing `I = 128` SMEM `tile_x` (producing `I_dst = 64` output rows/block). Inner MMA loop, SMEM size, and `sum[]` stay unchanged; write-back applies GLU directly from registers.
- **Why `R = 8` BREAKS on MI210 `gfx90a` MFMA — and the exact 1-constant CDNA2 fix (`R = 2`):**
  - Verified from `C23 mma.cuh:107-151,508-527` (`v_mfma_i32_16x16x16i8`, `tile<16,16,int,DATA_LAYOUT_J_MAJOR>`, `ne = 4`): `get_i(l) = 4*(threadIdx.x/16) + l` (`l ∈ 0..3`), `get_j(l) = threadIdx.x % 16`. With `R = 8`, lanes `0..31` hold only `up` and `32..63` hold only `gate` (never paired in-lane!).
  - **Setting `GGML_CUDA_MMQ_FUSION_ROWS = 2` on `AMD_MFMA_AVAILABLE` (`[up0, up1, gate0, gate1, ...]`):**
    1. **Write-back pairing:** Every lane `t` holds `sum[0,1] = up[2*(t/16)+0..1, t%16]` and `sum[2,3] = gate[2*(t/16)+0..1, t%16]` — **`sum[idx]` and `sum[idx + ne/2]` pair 100% in-lane with ZERO shuffles**!
    2. **Tile-loader coalescing (`mmq-load-tiles.cuh:412-426,652-665`):** On wave64 `gfx90a`, BOTH `load_tiles_q8_0` and `load_tiles_q4_K` use `threads_per_row = 32`, `nrows = 2` (`i = i0 + 2*threadIdx.y + threadIdx.x/32`, `i0 % 16 == 0`). Thus **`(i / 2) % 2 == threadIdx.y % 2` — completely independent of `threadIdx.x`!** Even waves load 2 contiguous `up` rows, odd waves load 2 contiguous `gate` rows (**ZERO warp divergence, SGPR-uniform pointer, identical coalescing to unfused CDNA2 MMQ!**).
    3. **Exact `gfx90a` resource cost (`mmq-config-cdna.cuh:42-90`, `nthreads=512`, `occ=1`):** **`+0 B` LDS** (`~48 KB <= 64 KB`), **`+0` AGPRs**, **`~+2–4` VGPRs + `+2` SGPRs** (unchanged 1 WG/CU = 8 wave64/CU occupancy!).
- **MI210 (`104 CUs`) model coverage & C23 catches:**
  - `Qwen3.8-27B Q8_0` (`nty=272`): `ub=1..8` intercepted by `Q8_W8`/`Q8_WVSK` (MUST exclude in `should_fuse_mul_mat_q`!); `ub=9..128` sits at `272/(3*104) = 87.2%` (**rejected by `#29948`'s `>= 90%` gate** — needs `>= 85%` on CDNA2!); `ub >= 256` runs hipBLAS.
  - `Qwen3.8-27B UD-Q4_K_M` (`EXL3-LB1b-C23`): applies to `34/64` homogeneous layers (`95.1–98.1%` eff. at `ub=192,256`; `87.2%` at `ub=5..128`); `30/64` mixed-quant layers fall to `#30489`/G2.
  - **`Qwen3.6-35B-A3B Q8_0` (`ub >= 17` & ALL prefill):** `256 × 8 = 2048` tiles → **`98.5%` CU efficiency** — **HIGHEST MI210 PAYOFF** once extended to `MUL_MAT_ID` + `#32344` + `#31047`!
  - **C23 `I8PC`/`q8ip` catch:** `ggml_cuda_mmq_load_tiles_q8_0` (`mmq-load-tiles.cuh:385-393`) uses `ggml_cuda_mmq_q8_0_blk` to decode negative `stride` for V5I packed Q8_0; any C23 port must route through it. C23 hunk check: `21/78` clean (predates `prec_src1` NVFP4, `add_alloc_dep`, `SWIGLU_CLAMP`).

---

## 6. `intake-3079` (`ggml-org/llama.cpp#30489`) — Fuse GLU into MMQ `Q8_1` Activation Quantization

### 6.1 Architecture & Out-of-the-Box HIP `gfx90a` Portability (`pr_30489.diff`)

- **Mechanism (`+531/-31`, 6 files, `OPEN` head `730f04257`):** Adds compile-time `ggml_glu_op op` to `quantize_mmq_q8_1<ds_layout, scatter, op>`. Right after loading `float4 xi` (`gate`), loads `float4 u` (`up`) and runs `quantize_glu_apply<op>` in registers before `amax`/`q`/`ds4`/`d2s6`, eliminating the standalone `GLU` launch and full F32 write+read. Supports all 4 GLU ops, split/packed/swapped layouts, all 3 DS layouts (`D4`, `DS4`, `D2S6`), and both dense `{GLU, MUL_MAT}` and routed MoE `{GLU, MUL_MAT_ID}` (`static_assert(!scatter || op == GGML_GLU_OP_COUNT)`).
- **Forward-window matcher + overlap guards (`ggml-cuda.cu:103-146`):** Scans `j ∈ [i + 1, min(i + 8, cgraph->n_nodes))` (essential in MoE where a shared expert can intervene between `GLU` and `MUL_MAT_ID`!), verifying `ggml_can_fuse_subgraph_ext` AND checking every intervening node `k ∈ (i, j)` with `ggml_cuda_tensors_overlap` so `dst` never aliases `nodes[k]`/inputs and non-noop `nodes[k]` never overwrites `weight`/`ids`.
- **Upstream speedups & numerics:** RTX 4090 (2235 MHz): pre-`#29948` `+1.8%` (`GLM-4.7-Flash Q4_K`), `+1.0%` (`Qwen3.5-35B-A3B Q4_K_S`), `+1.7%` (`Qwen3.8-27B UD-Q4_K_XL`); rebased ON TOP OF `#29948`+`#31188` (`3c809f443`): still `+1.28%` (`30B-A3B Q2_K`), `+1.13%` (`Kimi-Linear-48B IQ3_XS`), `+1.64%` (`GLM-4.7 Q5_1`), `+0.70%` (`27B UD-Q4_K_XL`). Pascal P40: `+0.6–0.8%`. **Bit-identical** (`0` diffs across `52,428,800` routed MoE floats and `5,242,880` dense floats).
- **100% HIP `gfx90a` portable:** Zero NVIDIA intrinsics, `+0 B` LDS, `+4` VGPRs + `+4` SGPRs (zero occupancy impact), **100% preserves C23 `AKX-ALL-31 v2` raw-int16 `qsum`** (`quantize.cu:512-547`). Hunk check vs C23: **9/24 exact-clean** (`quantize.cu` 5/7, `quantize.cuh` 1/1 clean; ~150-LOC clean C24 port).

### 6.2 Strict Complementarity with `C24-TAILFUSE2-REHAB` G2 (`ef0a8864a`) & Four Mandatory C23 Guards

| Dimension | `C24-TAILFUSE2-REHAB` G2 (`ef0a8864a`) | Upstream `#30489` (`730f04257`) | Combined C24 Strategy |
|---|---|---|---|
| **Quantizer / Route** | `q8mf_pre_i8` → packed `Q8_0` `q8mf6` V5 (`q8ip_is_packed`) | `quantize_mmq_q8_1` → `MMQ` & `MMQ_MMID` (incl. `q8ip_is_stage`) | **Disjoint regimes — ship BOTH!** |
| **`Qwen3.8-27B Q8_0`** | `ub = 1..16` (DFlash2 `ub=8`, ~0.29 ms/verify) | `ub = 12..128` (`np4×DF2=32`: saves `142.6 MB` F32 + 64 launches; `ub=128`: `570.4 MB`; `ub>=256` is hipBLAS) | G2 covers np1 verify; `#30489` covers np4 verify & medium `ub`. |
| **`Qwen3.8-27B UD-Q4_K_M`** | NO | **YES — ALL `ub=5..256` (`Q4_K/Q5_K`) & `5..128` (`Q6_K`), incl. ALL 30/64 mixed-quant UD layers** (`1.14 GB` F32 saved at `ub=256`) | Covers 100% of layers `#29948` cannot touch. |
| **`Qwen3.6-35B-A3B Q8_0` & `DS41 MXFP4`** | NO | **YES — ALL 41 A3B routed layers at `ub >= 17` & prefill (`328 MB–1.31 GB` F32 saved/step)** + `ffn_down_shexp` (`ub=17..128`) + all `DS41 MXFP4` prefill! | **Highest immediate zero-MMA-port MI210 win!** |
| **Matcher** | Adjacent `(i, i+1)`, split non-swapped `SWIGLU` only | Forward window `8` nodes + overlap guard; 4 GLU ops; split/packed/swapped | Port `#30489`'s forward-window matcher & overlap guard to `G2` too! |

**FOUR MANDATORY C23 GUARDS BEFORE PORTING `#30489` (`5b1b1b733:ggml-cuda.cu:2067-2236`):**
1. **Guard #1 — Dense custom Q8_0 kernels (`ub=5..16`, DEFAULT ON!):** Raw `#30489` checks only `!should_use_mmvq && should_use_mmq`, which on CDNA2 Q8_0 is `true` for `ne11 = 5..128` — silently hijacking C23's 6 pre-MMQ fast paths: `Q8_W8_INPLACE` (**CORRECTNESS BUG:** `q8wp` layout CANNOT be read by `ggml_cuda_mul_mat_q`!), `Q8_MF_INPLACE` (where G2 runs), `Q8_W8`, `Q8_MF`, **`Q8_WVSK` (DEFAULT ON `5..11`, >6 MiB — 27B DFlash2 `ffn_down`!)**, and **`Q8_SKINNY` (DEFAULT ON `5..16`, <=6 MiB — A3B `ffn_down_shexp`!)**. Explicitly reject dense `#30489` whenever any of those 6 predicates fires (while keeping `MMQ_Q8_INPLACE` / `q8ip_mmq_handles` eligible).
2. **Guard #2 — MoE `AK-MMID-SPLIT16` (`ub=9..16`, DEFAULT ON!):** Replace `get_mmvq_mmid_max_batch` (`= 8`) with **`ggml_cuda_mmvq_mmid_effective_max_batch`** (`= 16`) so `#30489` does not hijack A3B `np4+MTP` (`ub=9..16`) from `MMVQ_MMID_SPLIT16` into slower `MMQ_MMID`!
3. **Guard #3 — Missing C23 helpers:** Omit/add `SWIGLU_CLAMP`, add 6-line `ggml_cuda_is_aligned(t, align)`, wire `disable_fusion`.
4. **Guard #4 — CH-9 route logging:** Emit `ggml_cuda_log_mul_mat_route(dst->op == GGML_OP_MUL_MAT_ID ? "MMQ_MMID_GLU" : "MMQ_GLU", ...)` inside `ggml_cuda_try_fuse` (matching `neurall/llama.cpp b5787d6` lesson).

---

## 7. `intake-3080` (`ggml-org/llama.cpp#32344`) — Fix 15–50% HIP MoE Regression with `#29948`

### 7.1 Root Cause & Mandatory MI210 C24 Fusion Invariant (`pr_32344.diff`)

- **Why `#29948`'s `(ntx, nty, ntzw)` flip devastated HIP MoE (`#31599` `gfx906` `-15% to -50%`, `#31603` `gfx1010` `-20%`):**
  1. **Zero L2 weight reuse:** When `args.ids_dst != nullptr`, consecutive `jt` blocks belong to **different experts** reading disjoint weights `x[expert(jt), it]` (and destroy L2 reuse of the active expert's `y` tile).
  2. **Heterogeneous-runtime ACE/SPI scheduling collapse:** AMD's workgroup dispatcher schedules `blockIdx.x` fastest across CUs. With `jt = blockIdx.x`, adjacent blocks dispatched onto a CU carry wildly varying active token counts `col_diff ∈ [0..J]`, stranding short waves behind long ones.
- **Exact fix (`+16/-3` in `mmq.cuh`):** Under `GGML_USE_HIP`, sets `const bool rows_innermost = args.ids_dst != nullptr;` → launches `dim3(nti, args.ntj, ntzw)` for HIP MoE (all `nti` row tiles of ONE `(expert, col_tile)` share identical `col_diff` + shared `y` tile in L2) while keeping `dim3(args.ntj, nti, ntzw)` for dense MMQ, and fixes `GGML_ASSERT((rows_innermost ? args.ntj : nti) <= 65535);`.
- **Measured recovery:** `gfx906` (`stream_k=false`): `+3.65%–5.21%` on `Qwen3.5-35B-A3B Q4_K_XL` and `+2.34%–6.09%` on `gpt-oss-20b MXFP4` vs master `de32b26`; `+22.64%–25.81%` on A3B vs pre-`#29948` (`a55c16e`); dense control `Qwen3-14B Q8_K_XL` preserved (`-0.09% to -0.22%`). `gfx1010` (`RX 5700 XT`): `181 t/s` (`713319e`) → `286 t/s` (`#31047` `tile_spec`) → `287 t/s` (`#32344`).
- **Exact `C23` (`5b1b1b733`) status & 4 HARD C24 INVARIANTS:** C23 is **NOT currently regressed** (`mmq-config-cdna.cuh` sets `stream_k=true` on 100% of valid types, and `mmq.cuh:1304` still uses pre-`#29948` `(nty, ntx, ntzw)`). **HOWEVER, because `if (has_fusion || !config.stream_k)` forces ANY fused MMQ kernel on MI210 off `stream_k` onto `block_nums_xy_tiling`, every C24 `#29948` port on MI210 MUST enforce:** (1) `rows_innermost = (args.ids_dst != nullptr)` under `GGML_USE_HIP`; (2) matching `jt`/`it` decode in `mul_mat_q`; (3) `GGML_ASSERT((rows_innermost ? args.ntj : nti) <= 65535)`; (4) co-land `#31047` `tile_spec` compaction so uncompacted 256-expert grids don't launch >50% empty blocks.

---

# PART C — Quantization Numerical Exactness & Zero-Block Safety (`#31247`, `#32566`)

## 8. `intake-3081` (`ggml-org/llama.cpp#31247`) — Exact Quantized-Int8 `Q8_1` Correction Sum

### 8.1 Math, Accuracy & ROCm False-Alarm Resolution (`pr_31247.diff`)

- For offset/min quants ($A_j = d_A q_{A,j} + m_A$, quantized activation $\hat{B}_j = d_B q_{B,j}$), the exact dot product is $\sum A_j \hat{B}_j = d_A d_B \sum q_{A,j} q_{B,j} + m_A \cdot (d_B \sum q_{B,j})$. Upstream CUDA previously stored `half(sum(original B_j))`, causing quantization error $\sum(B_j - d_B q_{B,j})$ to fail to cancel. `#31247` (`+16/-14` in `quantize.cu`) switches `quantize_q8_1` and `quantize_mmq_q8_1` (`DS4` + `D2S6`) to `half(d * sum(q))`:
  - Tesla T4 `Q4_1` (`k=32`): CPU–CUDA NMSE `5.36123e-4 → 6.07016e-8` (**8,832×**), RMSE vs double-precision ref `0.0411916 → 0.0054600` (**~7.5×**), `1891/1891` `MUL_MAT` pass.
  - DGX Spark GB10 (`Qwen3.8-Flash-Next UD-Q4_K_XL`, 580 WikiText-2 chunks vs cuBLAS): batched KLD **`0.02655 → 0.02548` (-4.0%, ~4σ)**, top-token `94.02% → 94.21%`; 1-token (32 chunks) KLD `0.03531 → 0.03266`.
  - ROCm `gfx1151` false alarm (`fff7d1bc` C3–C5): initial 0/6 vs 6/6 on downstream `paracetamol` patches did NOT reproduce on pristine upstream `951d465` on ROCm 10.1.0 `gfx1151` (both arms passed 6/6).

### 8.2 Complete `C23` (`5b1b1b733`) Audit: Why C23 Beats `#31247` + Free Speedup Exposed!

**DO NOT CHERRY-PICK `#31247` INTO C23 (`0/3` hunks clean):** C23 already carries `C6-Q4-MMVQ-FIX isum` (`9e9d7f291`), `AKX-ALL-31.EDGE-HIP-NONFINITE` (`0fda49340`), and `AKX-ALL-31 v2` (`84310c7f8`):

| Path / Quant in `C23` (`5b1b1b733`) | Current C23 Implementation | Comparison vs `#31247` | Action |
|---|---|---|---|
| **MMQ `DS4`** (`Q4_0/Q4_1/Q5_1/Q4_K/Q5_K/IQ1_S`) | `quantize.cu:512-547` (`AKX-ALL-31 v2`): stores **raw `int16` `qsum`** (`__short_as_half(short(qsum))`, `\|qsum\|<=4064`); consumers decode `d * float(int16)` in **FP32**! | **C23 STRICTLY SUPERIOR:** `#31247`'s `half(d * sum_q)` **overflows to `±inf` in FP16** at `\|x\|~3e4..6e4` (`d*sum_q ~ 1e6 > 65504`, re-breaking `AKX-ALL-31`!) and rounds >2048 to 11-bit mantissa; C23 is 12-bit bit-exact! | **KEEP C23!** Never overwrite with `#31247`! |
| **MMVQ `Q4_K`** | `quantize.cu:23-25,71-81,135-151` (`q4k_isum=true`): raw `int16` `qsum` decoded in FP32. | **C23 STRICTLY SUPERIOR.** | **FREE SPEEDUP** (below). |
| **MMVQ `Q4_0/Q4_1/Q5_0/Q5_1/Q8_1/Q5_K/Q2_K`** | `vecdotq.cuh:120-271,374,586`: ignore `ds.y`, compute exact `dp4a(0x01010101, u)` in FP32. | **C23 STRICTLY SUPERIOR** (already passes T4 `Q4_1`). | Already closed. |
| **MMQ `D2S6` (`Q2_K` only)** | `quantize.cu:490-498,540`: still stores unquantized `half(sum(xi))`. | **Residual gap #1** (`Q2_K` not served). | Optional 8-line hygiene fix. |
| **MMVQ `IQ1_S`** | `vecdotq.cuh:1279-1280`: **verified via full repo grep to be the SINGLE remaining float `block_q8_1::ds.y` reader in all of `ggml-cuda`!** | **Residual gap #2.** | **1-line fix** (`q8_1_mmq_ds4_d_dsum`) unlocks cleanup below! |

- **FREE C24 SPEEDUP EXPOSED (`quantize.cu:61-84,115-179`):** Even when `q4k_isum == true`, C23 still runs the entire **dead `float sum = xi` warp/DPP reduction** (3 extra `ds_swizzle` + 2 extra `v_add_f32_dpp` in `quantize_q8_1_1d`!) before overwriting `sum` with `qs_sum`! Fixing the single `IQ1_S` line (`vecdotq.cuh:1279`) lets C23 **delete `float sum = xi` completely**, compute `qsum` ONLY for `Q4_K`/`IQ1_S` (**skipping ALL sum reductions for `Q8_0` on 27B & A3B — directly speeding up `C24-A3B-QUANT-Q81-MULTIROW`!**), and **eliminate the `q4k_isum` cache split** in `AK-GAP2-Q81-REUSE` / `#31898` `add_scratch`!

---

## 9. `intake-3082` (`ggml-org/llama.cpp#32566`) — Zero-Block `d=0` / `0/0` NaN Handling

### 9.1 Defect & Exhaustive 10-Quantizer Audit of `C23` (`5b1b1b733`)

In upstream `quantize_mmq_few_store()` (`#32566`, `+2/-2`), an all-zero block (`amax == 0.0f`, guaranteed on zero-padded columns) yields `d_inv = 127.0f / 0.0f = +Inf` → `0.0f * (+Inf) = NaN` → `(int8_t) roundf(NaN)` (**C++ UB / LLVM IR `fptosi` `poison`**, which `-O3` can propagate into `sum_q`!). Upstream fixed `quantize_mmq_few_store()` ONLY and **missed `quantize_mmq_q8_1()`**!

| Quantizer Kernel in `C23` (`5b1b1b733`) | File & Line | `amax == 0.0f` Safe? | Subnormal / HIP-FTZ Safe (`0 < amax < 1.49e-36f`)? | C24 Verdict |
|---|---|---|---|---|
| **`quantize_mmq_q8_1`** (ALL `MMQ`, `MMQ_MMID`, `scatter`, `#30489`!) | `quantize.cu:500-506` | **NO — LIVE BUG IN C23!** Unguarded `127.0f / amax` → `+Inf`, `0*Inf = NaN` → UB `poison` fed straight into `AKX-ALL-31 v2` `qsum`! Triggers whenever `ne10 % 512 != 0` or any activation block is zero! | **NO** (`0 < amax <= 3.73e-37f` overflows `127/amax` to `+Inf` even with `#32566`'s guard!) | **IMMEDIATE 2-LINE C24 FIX:** `const float d = amax / 127.0f; const float d_inv = d > 0.0f ? 127.0f / amax : 0.0f;` (guarantees `d >= FLT_MIN` → `d_inv <= 8.5e37 < FLT_MAX`!). |
| `quantize_q8_1` & `quantize_q8_1_1d` (`MMVQ` / `MMVQ_MMID`) | `quantize.cu:66-67,138-139,160-161` | **YES** (`amax == 0.0f ? 0 : roundf(xi / d)`) | Edge risk under HIP FTZ (`d` flushes to `0` while `amax != 0`) | Harden ternary to `d == 0.0f` (0 extra insts). |
| `q8wv`, `q8w8`, `q8wm`, `q8wp`, `q8mf_pre_i8`, `q8sk` (6 custom C23 Q8_0 quantizers) | `mmq-q8-{wvsk,w8,mf,skinny}.cu` | **YES** (all 6 check `amax == 0.0f`) | Same tiny HIP-FTZ edge risk | Safe today; harden to `d == 0.0f` opportunistically. |
| `q8pc_pack` (`I8PC`) & `quantize_mmq_{nvfp4,mxfp4}` | `mmq-q8-mf.cu:1298-1304`, `quantize.cu:183,265,282` | **YES** (`s > 0.0f` / `!(amax > 0.0f)`) | **YES** | 100% safe (model pattern). |

---

## 10. Derived-Actionables Ledger

| Action ID | Source Entries | Proposed Concrete Action | Target Owning Handoff | Hardware Scope | Proposed Disposition |
|---|---|---|---|---|---|
| **DA-MMQ-1** | `intake-3069` (`#31898`) | Backport `add_alloc_dep` + `add_scratch` (~70 LOC in `ggml-backend-impl.h` / `ggml-backend.cpp` + `test_graph_optimize_scratch`), then replace capture-only `mmvq_q8_1_graph_arena` with lifetime-scoped scratch tensors covering `MMVQ`, **`MMVQ_MMID` (`ids != nullptr`, 0% hit rate today)**, `q8wvsk`, `q8wp`, `q8mf`, and `MMQ`/`MMQ_MMID` (also sharing `mm_ids_helper` routing). | `kernel-champion-and-promotion.md` (`C24-A3B-QUANT-Q81-MULTIROW`, `C24-TAILFUSE2-REHAB`) & `rocm-kernel-authoring.md` | MI210 (`gfx90a`) | **Adopt component (P0)** — ~1.4–1.7 ms/step on A3B + ~128–192 launches/step on 27B |
| **DA-MMQ-2** | `intake-3079` (`#30489`) | Port GLU→`quantize_mmq_q8_1` fusion (~150 LOC + `GLU_MUL_MAT`/`SWIGLU_MUL_MAT_ID`/`REUSE` tests) into C24 **with all 4 C23 dispatch guards** (exclude 6 custom dense Q8_0 paths incl. `q8ip_is_q8wp`/`Q8_WVSK`/`Q8_SKINNY`, use `ggml_cuda_mmvq_mmid_effective_max_batch` for `SPLIT16`, add `ggml_cuda_is_aligned` & CH-9 route log). Keep `C24-TAILFUSE2-REHAB` G2 (`ef0a8864a`) for `ub<=16` and port `#30489`'s 8-node forward-window matcher + overlap check to G2. | `kernel-champion-and-promotion.md` (`C24-TAILFUSE2-REHAB`) & `rocm-kernel-authoring.md` | MI210 (`gfx90a`) — A3B prefill (`328 MB–1.31 GB` saved), 27B `ub=12..128`, `UD-Q4_K_M`, `DS41 MXFP4` | **Adopt component (P0)** — out-of-the-box HIP `gfx90a` |
| **DA-MMQ-3** | `intake-3082` (`#32566`) | Land immediate 2-line UB bugfix in `C23/C24` `quantize_mmq_q8_1` (`quantize.cu:500-506`: `const float d = amax / 127.0f; const float d_inv = d > 0.0f ? 127.0f / amax : 0.0f;`) and harden `amax == 0.0f` → `d == 0.0f` in `quantize_q8_1` & custom `q8*` quantizers. | `rocm-kernel-authoring.md` (`INF-48`) / `engineering-hygiene-backlog.md` | MI210 (`gfx90a`) | **Immediate zero-risk bugfix (P0)** |
| **DA-MMQ-4** | `intake-3081` (`#31247`) | Reject raw `#31247` cherry-pick (would regress `AKX-ALL-31 v2` FP16 overflow immunity & 12-bit precision). Instead land C24 cleanup: switch `vecdotq.cuh:1279` (`IQ1_S`) to `q8_1_mmq_ds4_d_dsum`, delete dead `float sum = xi` reduction in `quantize_q8_1`/`quantize_q8_1_1d` (skip sum completely for `Q8_0`!), unify `q4k_isum` cache key, and optionally move `D2S6` (`Q2_K`) to quantized `sum_q`. | `kernel-champion-and-promotion.md` (`C24-A3B-QUANT-Q81-MULTIROW`) & `quantization-and-low-bit.md` | MI210 (`gfx90a`) | **Adopt cleanup / reject raw port (P1)** |
| **DA-MMQ-5** | `intake-3064` (`#32065`), `intake-3063` (`#31533`) | Prototype an **expert-grouped `mul_mat_vec_q_moe` `dp4a` kernel** fed by `#32065`'s `2,052 B` LDS bitmask `pairs` compaction + quantizer (with `K=512` row-split and `#32215` DPP) for `Qwen3.6-35B-A3B Q8_0` `ub=4..16` (replacing 2-launch `SPLIT16`, deduplicating hot-expert weights across overflowing 8 MB L2, zero MFMA empty-column padding). | `rocm-kernel-authoring.md` (`INF-48`) / `kernel-champion-and-promotion.md` | MI210 (`gfx90a`) — A3B MTP/np4 verify | **Adopt pattern (P1)** |
| **DA-MMQ-6** | `intake-3070` (`#29948`), `intake-3080` (`#32344`) | Design clean-room CDNA2 **`R = 2`** interleaved gate/up+GLU MMQ variant targeting `A3B` MoE prefill (`ub >= 17`, 98.5% CU eff.) and homogeneous `UD-Q4_K_M` (`>= 85%` eff. gate), **hard-requiring all 4 `#32344` invariants** (`rows_innermost = args.ids_dst != nullptr` under `GGML_USE_HIP`, matching `it`/`jt` decode, `gridDim.y <= 65535`, co-land `#31047` `tile_spec`) plus C23 `ggml_cuda_mmq_q8_0_blk` negative-stride routing. | `rocm-kernel-authoring.md` (`INF-48`) / `kernel-champion-and-promotion.md` | MI210 (`gfx90a`) — MoE prefill & K-quant dense | **Trigger-gated / C24+ design (P2)** |
| **DA-MMQ-7** | `intake-3053` (`#32224`), `intake-3063` (`#31533`) | Record negative transfer verdict against direct-global-load MFMA on CDNA2 (double proof: `IMbackK` Nov 15 + C23 `q8wm` `0.30x–0.48x`). Retain `src1` `16x16x16i8` fragment-layout pre-quantization (`int4` straight into VGPRs, 0 LDS) for coalesced-LDS (`q8mf`) / in-place-packed (`q8wp`/`I8PC`) kernels and any future K-quant verify kernel. | `rocm-kernel-authoring.md` (`Q8-W8-LIMITER-1`) | MI210 (`gfx90a`) | **Knowledge only / adopt layout pattern** |
| **DA-MMQ-8** | `intake-3069`, `intake-3064`, `intake-3063`, `intake-3053` | On Zen 5 EPYC 9655 (`485.9–539.3 GB/s` DDR5-5600): (a) evaluate `ggml-cpu` `add_scratch` for `ne11=2..8` MTP & non-adjacent/MoE `Q8_K`/`Q8_0` activation sharing; (b) recalibrate per-quant `N`-crossover thresholds and prioritize `ny=2,3,4` multi-RHS streaming ZMM `Q8_0`/`IQ4_XS` + short-K `K=512` row-parallelism. | `cpu-decode-roofline-program.md` (`POST1129-CPU-SPECDEC-RECAL`, `POST1129-CPU-NONWEIGHT-LEVERS`) | Zen 5 EPYC 9655 | **Adopt patterns (P2)** |

---

## 11. Wave-Cap-4 Declined Sources

All newly surfaced upstream PRs/issues/repos bearing on these 9 entries that were NOT expanded within the 4-wave cap (recorded in each bearing entry's `dive_corrections`):

| Source URL | Surfaced From | Bearing Entry | Note / Reason for Wave-Cap-4 Decline |
|---|---|---|---|
| `https://github.com/ggml-org/llama.cpp/pull/31047` | `#32344` (`om1n` C1), `#30489` HTML | `intake-3080`, `intake-3079` | MoE MMQ `tile_spec` compaction eliminating empty expert column tiles (`gfx1010` `181→286 t/s`); queue first in future intake when C24 touches MoE MMQ. |
| `https://github.com/ggml-org/llama.cpp/pull/31188` | `#30489` (`SongXiaoXi` C7) | `intake-3079`, `intake-3070` | Upstream follow-up extending `#29948` gate/up+GLU MMQ fusion (`MUL_MAT_ID` / extra types, rebased in `3c809f443`); declined at wave-cap-4. |
| `https://github.com/ggml-org/llama.cpp/pull/18538` | `#31898` (`ORippler` R4) | `intake-3069` | Upstream CUDA cross-node activation-quantization-reuse PR unlocked by `#31898`; declined at wave-cap-4 (already have concrete C23 `AK-GAP2-Q81-REUSE` design). |
| `https://github.com/ggml-org/llama.cpp/pull/32440` | `#31898` HTML | `intake-3069` | Closed PR returning `ALLOC_FAILED` on MMQ pool OOM; declined at wave-cap-4. |
| `https://github.com/ggml-org/llama.cpp/pull/32392` | `#29948` HTML (`danbev`/`JohannesGaessler`) | `intake-3070` | Raise shared-mem limit only for launched MMQ kernel; CUDA-specific optimization, declined at wave-cap-4. |
| `https://github.com/ggml-org/llama.cpp/pull/29953` | `#29948` (`JohannesGaessler` RC7) | `intake-3070` | MMQ padding / `fallback=false` simplification + `J_best - 1` expert-bounds OOB fix; declined at wave-cap-4. |
| `https://github.com/ggml-org/llama.cpp/pull/28702` | `#29948` & `#30489` body | `intake-3070`, `intake-3079` | Earlier rejected dual-accumulator gate/up+GLU MMQ fusion attempt; superseded by `#29948`. |
| `https://github.com/ggml-org/llama.cpp/issues/31599` | `#32344` body | `intake-3080` | HIP `gfx906` MoE prefill regression issue closed by `#32344`; core findings already captured in `#32344`. |
| `https://github.com/ggml-org/llama.cpp/pull/32385` | `#32344` HTML cross-ref | `intake-3080` | AMD `MUL_MAT_ID` even-column fix (downstream sync mention); declined at wave-cap-4. |
| `https://github.com/ggml-org/llama.cpp/pull/32380` | `#32344` HTML cross-ref | `intake-3080` | KV-cells O(1) scan avoidance (downstream sync mention); unrelated to MMQ, declined at wave-cap-4. |
| `https://github.com/ggml-org/llama.cpp/pull/32308` | `#32224` timeline | `intake-3053` | RDNA3.5-only MMVQ `ne11` dispatch crossover alongside `#32224`; non-CDNA, low MI210 value. |
| `https://github.com/stew675/llama-cpp-rdna-boosts/discussions/393` | `#32224` / blog comments | `intake-3053` | Community `gfx1100` (RX 7900 XTX) benchmark discussion; non-CDNA, monitor-only. |
| `https://github.com/ggml-org/llama.cpp/pull/31028` | `#31533` (`am17an` + `ORippler`) | `intake-3063` | Combined GDN `alpha/beta` projection in new GGUFs (`qwen4exp`); declined at wave-cap-4. |
| `https://github.com/ggml-org/llama.cpp/pull/32610` | `#31533` & `#32065` HTML | `intake-3063`, `intake-3064` | CUDA few-row MMQ for NVFP4 (Blackwell FP4 only — MI210 lacks FP4/FP8); declined at wave-cap-4. |
| `https://github.com/ggml-org/llama.cpp/pull/31398` | `#31247` HTML cross-ref | `intake-3081` | Open GPU kernel fusion for `prism.hadamard` input rotation; orthogonal to `Q8_1` sum, declined at wave-cap-4. |
| `https://github.com/fff7d1bc/paracetamol` | `#31247` (`fff7d1bc` C5) | `intake-3081` | Downstream ROCm `gfx1151` patch stack (`hip-qwen4exp-pipeline.patch`/`decode.patch`); non-CDNA, declined at wave-cap-4. |
| `https://github.com/ggml-org/llama.cpp/pull/32636` | `#32566` HTML cross-ref | `intake-3082` | MoE-cache graph node reserve (downstream sync mention); orthogonal to zero-block quantization, declined at wave-cap-4. |
