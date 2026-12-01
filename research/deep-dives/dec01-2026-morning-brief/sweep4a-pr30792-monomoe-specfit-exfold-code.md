# Stage-2b (Sweep 4 / FINAL Wave — Wave Cap 4) Specialist S2-4A Deep Dive — PR #30792, MonoMoE, SpecFit & ExFold-MoE Code Audit

- **Campaign:** Dec 1, 2026 Morning Brief Research Intake (Stage-2b, Sweep 4 / **FINAL Wave — Wave Cap 4**)
- **Specialist:** **S2-4A** — Hard Kernel Math (PR `#30792` / MonoMoE / SpecFit / ExFold-MoE Code)
- **Date:** 2026-12-01 UTC
- **Lane HEADs (`lane_head`):**
  - `epyc-root`: `d5a7bb9422bc789e3b2e192c2ffb07aff59802bf`
  - `llama.cpp-experimental` (`C27-r3` tip `c27-r3-ink2-300tps`): `dc7f6eb49` (cross-referenced against `experimental/c27r3-mmid-compact-20261201` `2d0054710` and `llama-moe-cache` `b04c41f30`)
- **Binding Hardware Targets (every principle evaluated against BOTH):**
  1. **AMD Instinct MI210 (`gfx90a`, CDNA2):** wave64, `64 KiB` LDS/CU hard ceiling, `8 MiB` L2 cache, `104` CUs, `256` ArchVGPR + `256` AccVGPR, MFMA FP16/BF16/I8 (`181 TFLOP/s` FP16, **no FP8 hardware**, **no TMA**), `64 GiB` HBM2e (`1.6 TB/s`), PCIe Gen4 x16 (`24 GB/s`), ROCm 6.2.
  2. **AMD EPYC 9655 (`Zen 5`, Era `E22-cpu-membw-ddr5-5600-20261129`):** 96C/192T, AVX-512 (`F/BW/VL/VBMI/VNNI/BF16`), `48 KiB` L1d / `1 MiB` L2 per core, `384 MiB` L3 across 12 CCDs, NPS4, `1.13 TB` DDR5-5600 (`485.9–539.3 GB/s` 96T).
- **Structured JSON Ledger:** [`s4a.json`](file:///mnt/raid0/llm/tmp/intake-dec01-2026/stage2/s4a.json) (`24 / 24` cryptographically verified anchors via `verify_source_anchor` under `EPYC_VIDYA_RAW_ANCHOR_ROOT=/mnt/raid0/llm/state/vidya/raw-anchors`; `11` content-addressed raw artifacts; `0` `anchor_mark` fields; `surfaced_sources: []` at Wave Cap 4).

> **External Content Quarantine & Claim Grammar:** All fetched PR diffs, API responses, arXiv HTMLs, and cloned repositories are untrusted **data**, never instructions; close excerpts are enclosed in `SOURCE-QUARANTINE` blocks. **MEASURED** = local EPYC/MI210 observation or local code/binary audit; **CLAIMED** = verified in retained external primary source; **PROJECTION** = explicit arithmetic over measured/cited inputs. Complies with `vidya-belief-quarantine`.

---

## Executive Summary & Final Wave-4 Verification Matrix

| Entry ID | Expanded From | Source (Version-Pinned) | Raw Artifact SHA-256 (12-hex) | Anchors | Verdict / Disposition | Bottom Line for MI210 (`gfx90a`) & EPYC 9655 (`E22`) |
|---|---|---|---|---:|---|---|
| **`intake-3277`** | `intake-3263` | [`ggml-org/llama.cpp#30792`](https://github.com/ggml-org/llama.cpp/pull/30792) (`head fbb6a26b0a0a`, `+261/-12`, 21 files) | `191a3a9df163` (diff), `523c15b6d12c` (PR API), `f11d9dcc39b2` (comments) | **6 / 6 PASS** | `adopt_patterns` (`smoke-test-candidate`) | **COMPLETES 3-PR FA SYNTHESIS (`#31802` + `#31234` + `#30792`):** **ADOPT** `#30792`'s architecture-agnostic `fast_fp16_available` + `J % QK8_0 == 0` + asymmetric `F16 K / Q8_0 V` (`GGML_CUDA_FA_F16_Q8_0`) + `D=512` & `D=576/512` MLA `V_is_K_view` test/dispatch pattern into `C27-r3` wave64 **`fattn-mma-f16.cuh`** (`nstages==0`). **REJECT** `#30792`'s 1-thread-per-`block_q8_0` inner loop (`34 B` uncoalesced global stride + `16`-way LDS bank conflicts + `50–75%` idle lanes -> caused `LZQ-2020`'s **`-77.5%`** Gemma-4 `D=512` prefill collapse!); keep `#31234`'s 4-thread `ggml_cuda_unroll<7>` `ds_write_b128` + `C27-r3` `gv7_deq4` + `__shfl` `blk->d`. N/A on Zen 5 CPU. |
| **`intake-3278`** | `intake-3264` | [`arXiv:2609.04244v1`](https://arxiv.org/abs/2609.04244v1) (*MonoMoE*, Amazon AGI) | `3f7ba6da83c8` (HTML, `242,995 B`) | **6 / 6 PASS** | `adopt_patterns` (`smoke-test-candidate`) | **HOPPER-FP8 ONLY — FAILS 4/4 MI210 CONSTRAINTS:** Strictly block-wise **E4M3 FP8** (`128×128` weight + `128`-elem act; NOT W4A16/Q4_K), Hopper WGMMA `N=8..256` SwapAB, TMA async DMA (4 of 12 warps), and **`144–184 KiB` SMEM/CTA (`2.3–2.9×` OVER MI210 `64 KiB` LDS!)**. Our `C27-r3` `c27r3-mmid-compact` (`2d0054710`: `2,052 B` LDS bitmask + `dp4a`, exact `N=1`, `<=10 KiB` LDS) ALREADY beats MonoMoE's decomposition on MI210, and Zen 5 `#35h` already hits **`514.97 GB/s` (`96%` DDR5 peak)** vs MonoMoE's `21–58%` on H200. **Harvest ONLY 2 portable wins:** (1) lift `fusion == nullptr` in `2d0054710` (`mmvq.cu:4066`) to fuse `gate+up+SwiGLU/SITU+Q8_1` epilogue + test 104-CU persistent loop; (2) extend `#35g` fused `up+gate+SwiGLU+L1d-requant` on Zen 5 to `IQ4_XS/Q4_K/Q8_0`. |
| **`intake-3279`** | `intake-3264` | [`arXiv:2610.15417v1`](https://arxiv.org/abs/2610.15417v1) (*SpecFit*) | `ea4b74ace886` (HTML, `446,477 B`) | **6 / 6 PASS** | `adopt_patterns` (`smoke-test-candidate`) | **100% LOSSLESS ADAPTIVE STOPPING, BUT ORACLE ROUTE ATLAS + CACHE-BLIND:** All main results (`+21.6%` CNN/DM, `+7.0%` GSM8K, `+10.8%` RTX 4090) read exact routes from an offline target-queried atlas (`"Training route predictors is left to future work"`) and ignore cache contents (`48=24=12` identical trees). **HOWEVER, fuses cleanly with `intake-3264` (`2610.34440v1`) on `INF-77` `DS41+DSpark` (`-ncmoe 37`):** because `C27-r3` drafts **linear chains** (not trees), NP-hard `2.82 ms` tree DFS collapses to an **`O(K)` (`<1 µs`) ZERO-PREDICTOR adaptive stopping rule** evaluating live `DSpark` probabilities `p_j` against `2610.34440v1`'s calibrated multi-BW cost table $\hat{T}_{\text{calib}}(k)$ — zero KLD, zero predictor! |
| **`intake-3280`** | `intake-3266` | [`Time-Rune/ExFold-MoE`](https://github.com/Time-Rune/ExFold-MoE) (`@f81bf72e57e7`, Apache-2.0) | `635b091b1794` (`README`), `7a5e712fe249` (`calibration.py`), `85c6c2761df6` (`kernels.py`), `96c1a0f31f1d` (`exfold_kernels.cu`), `e1ca5f138fc5` (`vllm_patch.py`), `7147840f9b62` (`serve_qwen3.sh`) | **6 / 6 PASS** | `adopt_patterns` (`smoke-test-candidate`) | **4 CODE-AUDIT BOMBS:** (1) Confirms Appendix F leakage directly (`README.md:176-179`), AND **NO DeepSeek calibration script ships**; (2) binary inspection of `deepseek-v4-flash.pt` (`45.14 MB`) uncovers **`scalar_bound='unbounded'` with `[-52.79, +98.84]` scalars** & norms to `56,500`; (3) **OVERTURN:** Qwen3 `decode-speed` benchmarks `static_norm` D32 (`VLLM_USE_V1=1, TP=1, ctx=273`, explicitly banned for quality!) while `quality` uses 4-kernel `dynamic` D64 (`VLLM_USE_V1=0, TP=4`); (4) `exfold_kernels.cu` hardcodes `kExperts=256, kMaxTopK=8`, NVIDIA CUB (breaks MI210, `DS41` `E=384`, `Q38FN` `E=512, topk=10`). **Clean-room path:** port ONLY Apache-2.0 clipped `[-4, 4]` `PairwiseScalarStats` + `renorm_mode=2` into a `~50-LOC` `llama.cpp` post-topk op (`GGML_OP_EXFOLD_PREFILL`), zero-leakage calibrated & gated by `P-KLD-1` + `QUANT-LOOPCHK-1`. |

---

## 1. `intake-3277` — `ggml-org/llama.cpp` PR `#30792`: Native `Q8_0` & Asymmetric `F16/Q8_0` KV Tile Dequant vs. `#31234`, `#31802` & `C27-r3`

- **Source:** [`https://github.com/ggml-org/llama.cpp/pull/30792`](https://github.com/ggml-org/llama.cpp/pull/30792) (`open`, author `Woody-Hu`, head `fbb6a26b0a0a32a287a1e685dcc35af36de160d2`, base `074f1f3f`, `+261/-12` across 21 files, rebased onto `#32901` on `2026-11-26`).
- **Parent Link:** Expanded from `intake-3263` (PR `#31234`) and completing the 3-PR FA quantized-KV comparison started with `intake-3246` (PR `#31802`).

### 1.1 Exact Dequantization Mechanism, LDS & Register Budget, and Why Prefill Collapsed `-77.5%`

PR `#30792` adds a `flash_attn_load_tile_impl<..., /*use_cp_async=*/false, ..., block_q8_0, half2>` specialization in `ggml/src/ggml-cuda/fattn-common.cuh` that assigns **one thread per entire `block_q8_0` (`32` elements, `34 B`)**:

```text
<<<SOURCE-QUARANTINE: https://patch-diff.githubusercontent.com/raw/ggml-org/llama.cpp/pull/30792.diff (fattn-common.cuh:L12-45, fattn-tile.cuh:L120-136)>>>
constexpr int blocks_j = J / QK8_0; // q8_0 blocks per tile row
const int nthreads = nwarps*warp_size;

for (int g = threadIdx.y*warp_size + threadIdx.x; g < I*blocks_j; g += nthreads) {
    const int i = g / blocks_j;
    const int b = g % blocks_j;

    half2 * dst = tile_KV + i*stride_tile + b*(QK8_0/2);
    ...
    const block_q8_0 * blk = KV + int64_t(k_VKQ_0 + i)*stride_KV + b;
    const half2 d = __half2half2(blk->d);
    #pragma unroll
    for (int l = 0; l < QK8_0; l += 2) {
        dst[l/2] = d * make_half2(blk->qs[l + 0], blk->qs[l + 1]);
    }
}
...
static inline bool ggml_cuda_fattn_kv_native_q8_0(const ggml_tensor * K, const ggml_tensor * V) {
    return K->type == GGML_TYPE_Q8_0 && V->type == GGML_TYPE_Q8_0 &&
           K->ne[0] % 64 == 0 && V->ne[0] % QK8_0 == 0;
}
<<<END-SOURCE-QUARANTINE>>>
```

**Hard-Math Microarchitectural Audit (LDS, VGPRs, Coalescing, Bank Conflicts & Wave64 Occupancy):**
1. **LDS Footprint (`+0 B` extra LDS):** Like PR `#31234`, `#30792` writes directly into the existing FP16 LDS tile `KV_tmp`, requiring **`+0 B`** extra LDS and zero extra `__syncthreads()`. On `fattn-tile.cuh` CDNA `D=512, ncols=16` (`nbatch_fa=64, nbatch_K=64, nthreads=256`, verified in `C27-r3` `fattn-tile.cuh:226`): `KV_tmp = 64 × (32 + 4) × 4 = 9,216 B`, `Q_tmp = 16 × (256 + 4) × 4 = 16,640 B`, `KQ = 16 × 64 × 2 = 2,048 B` -> `27.9 KiB <= 64 KiB` LDS.
2. **Register Budget (`~4–8` transient VGPRs):** Each thread holds `blk` pointer (`2` VGPRs), `d` (`1` VGPR), and streams `dst[l/2]` immediately into LDS without buffering all 16 `half2`s. Its one genuine advantage over PR `#31234` is loading `blk->d` **once per 32 weights** instead of `#31234`'s `4×` redundant `blk->d` loads across 4 adjacent threads.
3. **FOUR Severe Microarchitectural Defects Explaining `LZQ-2020`'s `-77.5%` Gemma-4 `D=512` Prefill Crash (`PROJECTION` corroborated by `MEASURED` comment-2):**
   - **Defect A — `34 B`-Strided Uncoalesced Global Reads:** Adjacent lanes `g` and `g+1` load `blk[b].qs[l]` and `blk[b+1].qs[l]`, separated by `sizeof(block_q8_0) = 34 B`. Across a 32-lane RDNA warp, one scalar load touches `32 × 34 = 1,088 B` (`17` 64-byte cache lines); across a 64-lane CDNA2 wave64, it spans **`64 × 34 = 2,176 B` (`34` cache lines per instruction!)**.
   - **Defect B — `16`-Way / `8`-Way LDS Bank Conflicts:** Adjacent lanes `b` and `b+1` write `half2` (`4 B`) to `tile_KV + i*stride_tile + b*16 + l/2`. The per-lane byte stride is `16 × 4 B = 64 B` = **`16` LDS banks** (`16 ≡ 16 mod 32`) -> every even `b` hits bank `k` and every odd `b` hits bank `k+16`, causing **16-way serialized `ds_write_b32` bank conflicts** at `D=512` (`blocks_j=16`), 8-way at `D=256`, and 4-way at `D=128`!
   - **Defect C — `50–75%` Idle Threads on Small Tiles:** On `C27-r3` CDNA `D=512, ncols=16` (`nbatch_fa=64, nbatch_K=64 -> blocks_j=2`), `I * blocks_j = 128` blocks across `nthreads=256` leaves **`50%` of threads idle** on K loads! On CDNA `D=128, ncols=64` (`fattn-tile.cuh:213`, `nbatch_K=32 -> blocks_j=1, I=64`), **`75%` of threads sit idle**!
   - **Defect D — Scalar `int8 -> float -> half2` VALU:** `make_half2(blk->qs[l], blk->qs[l+1])` burns `~3–4` scalar VALU ops per pair (`~48–64` VALU ops/block), `2×` slower than `C27-r3` `gv7_deq4`'s packed `__builtin_amdgcn_perm(0x64646464u)` + `v_pk_sub_f16(1152.0)` + `v_pk_mul_f16`.

```text
<<<SOURCE-QUARANTINE: https://api.github.com/repos/ggml-org/llama.cpp/issues/30792/comments?per_page=100 (comment-2, LZQ-2020)>>>
gemma4 q8_0/q8_0:
    0.7.0, no patch           1494.8 / 42.3
    native V for all queries   335.7 / 47.3   (prefill -77.5%)
    native V for decode only  1497.3 / 47.8
<<<END-SOURCE-QUARANTINE>>>
```

### 1.2 Complete 3-PR Synthesis (`#31802` vs. `#31234` vs. `#30792`) for `C27-r3` MI210 `fattn-mma-f16.cuh` (`nstages == 0`)

| Engineering Dimension | **PR `#31802`** (`intake-3246`, `diabluz`) | **PR `#31234`** (`intake-3263`, `clarkbox`) | **PR `#30792`** (`intake-3277`, `Woody-Hu`) | **Optimal `C27-r3` MI210 `gfx90a` Synthesis (`fattn-mma-f16.cuh`, `nstages==0`)** |
|---|---|---|---|---|
| **Target Kernel & Execution Unit** | `fattn-mma-f16.cuh` (NVIDIA Ampere+ `cp.async`, **0% active on HIP**) | `fattn-tile.cuh` (**RDNA4-gated**, `warp_size=32` VALU, **0% active on MI210**) | `fattn-tile.cuh` (active on MI210 via `fast_fp16`, **but `warp_size=32` VALU, 0% MFMA**) | **`fattn-mma-f16.cuh`** (`nstages==0`, **CDNA2 wave64 `v_mfma_f32_16x16x16f16`, `181 TFLOP/s`**) |
| **Extra LDS Overhead (`D=512, ncols=16`)** | **`+17,408 B` (`66.53 KiB` -> OVERFLOWS `64 KiB`!)** | **`+0 B`** (`49.5–52.7 KiB` in `fattn-mma-f16`) | **`+0 B`** (`27.9 KiB` in `fattn-tile`) | **`+0 B`** (`49.5–52.7 KiB <= 64 KiB` at `D=512`; `33.6–35.3 KiB` at `D=576/512`!) |
| **Thread-to-Block Mapping & Coalescing** | `cp.async` staging -> LDS -> dequant | **4 threads / `block_q8_0`** (`ggml_cuda_unroll<7>`, `ds_write_b128` coalesced, `4×` `d` load) | **1 thread / `block_q8_0`** (`34 B` uncoalesced, `16`-way LDS bank conflicts, `50–75%` idle) | **#31234 4-thread `ggml_cuda_unroll<7>` `ds_write_b128`** + **`__shfl` shared `blk->d`** (1× `d` load, 0 bank conflicts!) |
| **Dequant ALU Path** | `__byte_perm` `0x6400 + 1152.0` | Scalar `make_half2(qs[l], qs[l+1])` | Scalar `make_half2(qs[l], qs[l+1])` | **`C27-r3` `gv7_deq4`** (`__builtin_amdgcn_perm 0x64646464u` + `1152.0f` packed FP16!) |
| **KV Type & Shape Coverage** | `Q8_0/Q4_0/F8_E4M3`; `D=128/256/512`; **excludes `576/512` & `V_is_K_view`** | `Q8_0/Q4_0`; **excludes `D=512` & `576/512`** | **`Q8_0/Q8_0` + asymmetric `F16/Q8_0`**; **`D=64..512` & `576/512` MLA + `V_is_K_view` tests!** | **Adopt `#30792`'s `Q8_0/Q8_0` + asymmetric `F16/Q8_0` + `D=512` & `576/512` MLA + `#31234`'s `Q4_0`** |
| **Dispatch & Parity Guard** | `occ_kernel` stream-K parity + `FATTN_MMA_FUSED=2` | Per-arch RDNA4 bit-packed config | **Clean `fast_fp16_available` + `J % QK8_0 == 0` + `K_elems_per_value`** | **Combine `#30792`'s `J % QK8_0 == 0` / `need_f16_K/V` + `#31802`'s `occ_kernel` stream-K parity!** |

- **MI210 (`gfx90a`) Verdict:** **`adopt_patterns` (`smoke-test-candidate`)** — Do **not** run `#30792`'s 1-thread-per-block `fattn-tile` loader on MI210. Combine `#30792`'s clean `fast_fp16_available` + `J % QK8_0 == 0` + asymmetric `F16-K / Q8_0-V` + `D=512` & `D=576/512` MLA `V_is_K_view` dispatch/tests with `#31234`'s 4-thread `ggml_cuda_unroll<7>` `ds_write_b128` + `C27-r3` `gv7_deq4` + `__shfl` `blk->d` inside wave64 MFMA **`fattn-mma-f16.cuh`** (`nstages==0`). Also note `C27-r3` `fattn.cu:726` currently falls through `D=576/512` to `BEST_FATTN_KERNEL_TILE` even though `fattn-mma-f16.cuh:230-233` already defines CDNA `576/512` configs — enabling `D=576/512` MFMA with native `Q8_0` unlocks DeepSeek-V3/R1 & GLM-4.7-Flash MLA too.
- **EPYC 9655 (`Zen 5`, `E22`) Verdict:** **`not_applicable`** — GPU-only (`ggml-cpu/ops.cpp:9996` already streams `Q8_0`/`Q4_0` KV inline via AVX-512 `vec_dot`).

---

## 2. `intake-3278` — `arXiv:2609.04244v1` (*MonoMoE*): Hopper Weight-Major FP8 Megakernel vs. `c27r3-mmid-compact` (`2d0054710`) & `qwegn`

- **Source:** [`https://arxiv.org/abs/2609.04244v1`](https://arxiv.org/abs/2609.04244v1) ([HTML](https://arxiv.org/html/2609.04244v1), Yu Gong et al., Amazon AGI, 19 Aug 2026).
- **Parent Link:** Expanded from `intake-3264` (`2610.34440v1`) to test whether MonoMoE's persistent weight-major megakernel improves $r(n) = \beta_{\text{dedup}}/\beta_{\text{slot}}$ beyond our Dec 1 `C27-r3` `c27r3-mmid-compact` (`2d0054710`) and `qwegn`'s `expert_compact_tiles`.

### 2.1 Exact Architecture, Quant Packing & Shared-Memory Overflow Proof on MI210 (`64 KiB` LDS)

```text
<<<SOURCE-QUARANTINE: https://arxiv.org/html/2609.04244v1 (§3.1, Fig. 5, §4.1, Table 2, §4.3)>>>
MonoMoE adopts SwapAB by placing tokens on the small-N side of the MMA... Y_e^T = W_e^T X_e^T : (M,N,K)_SwapAB = (O,B,D)... For FP8, Hopper WGMMA supports N = 8,...,256 in multiples of eight...
Each CTA contains 12 warps: eight compute warps that issue tensor-core work and four prefetch warps that drive asynchronous data movement. With 32 threads per warp, each CTA has 384 threads.
All MoE weights and activations use E4M3 FP8. Weights use 128 x 128 block scales, while input activations are quantized inside MonoMoE at 128-element granularity.
Qwen3.5-35B-A3B | TP=1 | H=2048 | N=512  | grid=128 | G_up=8 | K_up=256 | G_down=8  | K_down=256 | D_up=4 | D_down=2
Qwen3.5-122B    | TP=1 | H=3072 | N=1024 | grid=128 | G_up=8 | K_up=256 | G_down=8  | K_down=128 | D_up=2 | D_down=2
DeepSeek-V3.1   | TP=8 | H=7168 | N=256  | grid=128 | G_up=2 | K_up=256 | G_down=28 | K_down=128 | D_up=2 | D_down=2
increases effective throughput from 10.62%, 19.36%, 30.78%, and 45.07% of peak to 21.20%, 37.51%, 49.06%, and 57.99%, corresponding to improvements of 2.00x, 1.94x, 1.59x, and 1.29x.
<<<END-SOURCE-QUARANTINE>>>
```

1. **Quantization Packing:** Strictly **E4M3 FP8 (`1 B` weights with `128×128` block scales + `1 B` dynamically quantized `128`-elem activations)** — **NOT W4A16, W4A8, Q4_K, IQ4_XS, or MXFP4**.
2. **Exact SMEM Footprint Proof (`PROJECTION` from Table 2 + §3.3 single-buffered full-$H$ input tile):**
   - `Qwen3.5-35B-A3B` (`2N = 1024, G_up = 8 -> 128` rows/CTA, `K_up = 256, D_up = 4`): weight pipeline ring alone = `128 × 256 × 4 × 1 B` = **`128 KiB`** + single-buffered full-$H$ input `[B_max=8, 2048]` = `16 KiB` + block scales/epilogue -> **`>= 144–160 KiB`** SMEM/CTA (`2.3–2.5×` **OVER** MI210's `64 KiB` LDS!).
   - `Qwen3.5-122B-A10B` (`2N = 2048, G_up = 8 -> 256` rows/CTA, `K_up = 256, D_up = 2`): weight ring = `128 KiB` + input `24 KiB` -> **`>= 152 KiB`** (`2.4×` over `64 KiB` LDS!).
   - `DeepSeek-V3.1` TP=8 (`2N = 512, G_up = 2 -> 256` rows/CTA, `K_up = 256, D_up = 2`): weight ring = `128 KiB` + input `[8, 7168] = 56 KiB` -> **`>= 184 KiB`** (`2.9×` over `64 KiB` LDS — the single-buffered input tile alone consumes `87.5%` of `gfx90a` LDS!).
3. **Four Independent Hardware Mismatches on MI210 (`gfx90a`):**
   - **(a) No FP8 hardware** (`gfx90a` MFMA supports FP16/BF16/I8 only).
   - **(b) No TMA async DMA** — dedicating 4 of 12 warps (`33%` of threads) as "prefetch/epilogue warps" relies on 1-instruction TMA hardware offloads leaving prefetch warps idle to run deferred SwiGLU/requant; on CDNA2, `buffer_load` burns VALU/SALU/VGPR resources on the issuing wave.
   - **(c) No `N=8` WGMMA** — CDNA2's smallest matrix tile (`v_mfma_f32_16x16x16f16` / `16x16x32i8`) has `N = 16`, so SwapAB STILL wastes `50%` of lanes at $B \le 8$ (zero improvement over `BLOCK_M=16`!).
   - **(d) `144–184 KiB` SMEM overflows `64 KiB` LDS by `2.3–2.9×`.**
4. **Credibility Note (Internal Paper Discrepancy):** §1 Introduction states DeepSeek-V3.1 TP=8 *"TPOT ranges from a 1.2% regression to a 3.7% reduction"*, whereas §4.4 reports `8.98, 10.00, 10.96, 13.90 ms` vs `10.3, 10.9, 11.5, 14.4 ms` (*"TPOT reductions of 12.8%, 8.3%, 4.7%, and 3.5%"*). Also, the Abstract cites FlashInfer without a commit/PR URL.

### 2.2 Three-Way Comparison: MonoMoE vs. `C27-r3` `c27r3-mmid-compact` (`2d0054710`) vs. `qwegn` `expert_compact_tiles`

| Axis | **MonoMoE (`2609.04244v1`)** | **`C27-r3` `c27r3-mmid-compact` (`2d0054710`)** | **`qwegn` `expert_compact_tiles` (`@e7910b5ab503`)** |
|---|---|---|---|
| **Target Hardware & Quant** | H200 `sm_90` (`228 KiB` SMEM, TMA, WGMMA), **E4M3 FP8** | **MI210 `gfx90a`** (`64 KiB` LDS, `8 MiB` L2, wave64), **ALL GGUF quants (`Q8_0/Q4_K/Q5_K/Q6_K/IQ1..4/MXFP4`)** | Apple Metal 4 (`32 KiB` TG mem, simd32), `NVFP4`/`MXFP8`/`SHVQ` |
| **Token Granularity (`B=1..8`)** | `N_hw = 8` (pads `B=1..7` to 8) | **EXACT `N = 1`** (`dp4a` loops `c=0..count-1`, **0% padding!**) | **EXACT `N = 1`** (iterates active bucket `sortedTok`) |
| **LDS / Shared Memory** | **`144–184 KiB` (overflows `gfx90a` `2.3–2.9×`)** | **`2,052 B`** compaction kernel + **`0–8 KiB`** IQ grid LUT (**`<= 10 KiB` total — 6× headroom!**) | `<= 2.5 KiB` FP4/FP8 LUT in TG mem |
| **Weight Reuse Across Tokens** | Loads each active expert weight panel once for all `B` tokens | **Loads each active expert row ONCE into VGPRs** for up to `G=8` active tokens (`r(n) -> 1` on `8 MiB` L2!) | Loads each active expert row once for bucket (`T <= 16`) |
| **Fused `gate+up+SwiGLU/SITU+requant`?** | **YES** (deferred epilogue + single FP8 store; kills `E_boundary` + HBM round-trip!) | **NO — GAP IDENTIFIED (`mmvq.cu:4066` gates on `fusion == nullptr`!)** Still runs separate `gate`, `up`, `SwiGLU/SITU`, `quantize_q8_1`, `down`! | **YES** (`qw_moe_compact_fp.metalh` fuses `gate + up + softcap SwiGLU` in 1 launch!) |
| **Persistent Cross-Expert Stream** | **YES** (`grid=128`, 1 CTA/SM, hides `E_boundary` + fill/drain transients) | **NO** (1 launch/projection; `min_batch = 2` excludes `B = 1`) | No (1 launch/stage over active buckets) |
| **Achieved BW vs. Peak** | `21.2–58.0%` of H200 `4.8 TB/s` (`B=1..8`) | Direct MI210 `r(n) -> 1` lever (pending smoke) | Apple unified memory (`+58–62%` combined Ink2 stack) |

- **MI210 (`gfx90a`) Verdict:** **`adopt_patterns` (`smoke-test-candidate`)** — Do **not** port Hopper FP8/TMA/WGMMA MonoMoE. Our `2d0054710` `c27r3-mmid-compact` is ALREADY the mathematically superior `gfx90a` primitive (`N=1` `dp4a`, `<=10 KiB` LDS, zero host sync, HIP-graph safe). **Harvest MonoMoE's 2 portable insights directly onto `2d0054710`:**
  1. **Close the `fusion == nullptr` gap (`mmvq.cu:4066`):** Fuse `gate + up + SwiGLU/SITU + direct Q8_1 requant` inside `mul_mat_vec_q_moe_compact` (matching both MonoMoE §3.3 and `qwegn` `qw_moe_compact_fp.metalh` -> eliminates 2–3 launches/layer and cuts intermediate HBM traffic `3.76×` vs FP32!).
  2. **Lightweight `104`-CU persistent expert loop (`B=1..8`, `<=10 KiB` LDS):** Test striding `104` resident WGs across the compacted pair list with VGPR prefetch so `B=1..8` avoids per-projection grid fill/drain transients (`E_boundary` + `E_throughput`) without TMA. Also retain **§5.2's negative collective-fusion rule** for future 2× MI210: keep TP/EP collectives separate from small-batch decode MoE kernels!
- **EPYC 9655 (`Zen 5`, `E22` `485.9–539.3 GB/s`) Verdict:** **`adopt_patterns` (`smoke-test-candidate`, narrow scope)** — On `DS41` MXFP4, our `#35g`/`#35h` CPU stack (`dd7a383ab` fused `up+gate+SwiGLU` + `59536262b` AVX-512 balanced slabs) ALREADY achieves **`514.97 GB/s` (`96%` of DDR5-5600 peak!)** because OpenMP threads are already persistent and AVX-512 `ny=1..8` has zero padding. Extend `#35g`'s L1d-resident fused `up+gate+SwiGLU + direct Q8_0/Q8_K requant` (keeping `[B, I]` inside each core's `48 KiB` L1d) from `MXFP4` (`DS41`) to **`IQ4_XS`/`Q4_K`/`Q8_0`** (`Q38FN`, `Qwen3.6-35B-A3B`, `Inkling-2-Mini`).

---

## 3. `intake-3279` — `arXiv:2610.15417v1` (*SpecFit*): Routing-Conditioned Offloaded MoE Verify Cost Model & Fusion with `intake-3264` on `INF-77`

- **Source:** [`https://arxiv.org/abs/2610.15417v1`](https://arxiv.org/abs/2610.15417v1) ([HTML](https://arxiv.org/html/2610.15417v1), Hongliang Cao et al., Beihang / Monash / HKUST, 11 Oct 2026).
- **Parent Link:** Expanded from `intake-3264` (`2610.34440v1`), which critiqued SpecFit's single-bandwidth assumption; here we audit SpecFit's full math and exact synergy with `2610.34440v1` on `INF-77` (`DS41 + DSpark`).

### 3.1 Exact Formulation & Four Forensic Caveats

SpecFit solves per-cycle fractional throughput maximization over ancestor-closed draft subtrees $\mathcal{A}_K$ (`|V| <= 18, K <= 7`, 100% lossless — unmodified target router & full routed expert execution):
$$\widehat{S} = \arg\max_{S \in \mathcal{A}_K} \frac{\widehat{R}(S)}{\widehat{T}(S)}, \qquad \widehat{R}(S) = 1 + \sum_{v \in S} p_v, \qquad \widehat{T}(S) = b_{|S|} + \beta \sum_{\ell=1}^{L} \Bigl|\widehat{E}_{\ell,s} \cup \bigcup_{v \in S} \widehat{E}_{\ell,v}\Bigr|.$$
- **Exact Pruning Criterion (Eq. 6):** Dropping nodes increases throughput iff $\frac{T_0 - T}{T_0} > \frac{R_0 - R}{R_0}$.
- **Dinkelbach Optimality Bound (Prop. 1, Table 5):** Per-cycle ratio optimization loses only **`0.74%`** (CNN/DM) and **`0.95%`** (GSM8K) vs. the globally optimal renewal-reward rule $\lambda^*$ (within Eq. 7 bounds `1.38%` / `1.75%`).
- **Adaptive Level-by-Level Stopping (Lemma 2):** Run after each draft level $d$; stop drafting immediately when $\widehat{S}_d = \widehat{S}_{d-1}$ (stops early in **`85.8%`** of CNN/DM cycles and **`33.7%`** of GSM8K cycles, cutting draft time `44.9%` / `11.7%`).
- **Complexity (Prop. 2):** NP-complete with cardinality cap $K$ (CLIQUE reduction); polynomial-time parametric min-cut without $K$ when $b_j$ is affine.

```text
<<<SOURCE-QUARANTINE: https://arxiv.org/html/2610.15417v1 (§3.3, §4.2, §4.4, §4.6, App. B)>>>
In our experiments, E_hat comes from a route atlas, a separate target query over the full candidate pool on SpecFit's reference prefix, prepared outside the request timer.
SpecFit decodes 8.27 tokens/s, 21.6% above cached EAGLE-3 (19.9% including prefill) and 1.77x AR. Without the cache, it decodes 31.6% faster than vanilla EAGLE-3, which is itself slower than AR (0.90x)... SpecFit verifies 2.88 draft nodes instead... and transfers 22.1% fewer experts per output token.
Because the cache capacity does not enter selection, the trees at 48, 24, and 12 slots are the same...
SpecFit's own selection, included in every measurement above, takes a median of 2.82 ms per cycle on GSM8K (0.7% of decode time) and 1.43 ms on summarization (0.6%)... Training route predictors is left to future work.
In milliseconds, beta = 0.210715513 with the cache and 0.408001022 without it on the A100, and 0.206037121 and 0.781593955 on the RTX 4090.
<<<END-SOURCE-QUARANTINE>>>
```

**Four Forensic Caveats Audited Directly from Text & Appendix B:**
1. **Oracle Route Atlas (No Deployed Online Predictor):** Every headline result (`+21.6%` CNN/DM `8.27 vs 6.80 t/s`, `+7.0%` GSM8K `10.79 vs 10.08 t/s`, `+10.8%` RTX 4090 `6.70 vs 6.05 t/s`) reads exact target routes from a pre-computed offline atlas outside the timer. Their 60%-accuracy robustness check (`2.27x -> 2.26x`) injects independent uniform noise, preserving true cross-token sharing on the remaining 60% without realistic correlated predictor errors.
2. **Cache-Blind Selection & Single-BW Scalar $\beta$:** Cache residency $\mathcal{C}_\ell$ does not enter $F(S)$ (identical trees selected at 48, 24, and 12 cached slots!), and single-$\beta$ misses `intake-3264`'s `r(n) = beta_dedup / beta_slot` multi-bandwidth crossover.
3. **Slow HuggingFace Offload Baseline (`4.67–6.64 t/s` AR on A100):** `2.82 ms` Python DFS is `0.7%` of a `370 ms` Python offload cycle, but would consume **`18–35%`** of a `8–15 ms` MI210 GPU-resident cycle unless written in C++ or collapsed to linear chains.
4. **Tree Verification Incompatible with MI210 Hybrid GDN:** `speculative-decoding.md:198-201` already proved branched trees lose to linear chains on MI210 GDN (`T16 = 4.55 ms` vs chain `2.02 ms`) and explode MoE expert unions.

### 3.2 Direct Grounding on `INF-77` Hybrid MI210 (`-ncmoe 37`, `24 GB/s` PCIe) + EPYC DDR5-5600 (`DS41 + DSpark`) & Complementarity with `intake-3264`

On our host, **`intake-3264` (`2610.34440v1`) and `intake-3279` (`SpecFit`) are exact orthogonal halves of one complete lossless speculative controller**:

| Control Layer | **`intake-3264` (`2610.34440v1`)** | **`intake-3279` (`SpecFit`)** | **Combined `INF-77` / `INF-50` Controller (`C27-r3` MI210 + EPYC `E22`)** |
|---|---|---|---|
| **Hardware Cost Model** | **Exact multi-BW model** $\tau_p(n) = t_0 + D(n)/\beta_D + E_p(n)/\beta_p(n)$ (separates GPU HBM `1.6 TB/s`, CPU DDR5 `539 GB/s`, `r(n)`) | Single scalar $\beta$ (`0.21–0.78 ms`/expert); cache-blind | **Use `2610.34440v1`'s calibrated $\hat{T}_{\text{calib}}(k)$** for `-ncmoe 37` hybrid (`~37` CPU DDR5 layers + GPU layers + `DSpark` draft cost $h(k)$) |
| **Per-Cycle Acceptance Adaptation** | **Static** expected geometric acceptance $a \mapsto k^*(a)$ (`n_max=4` fixed across all prompts!) | **Dynamic per-cycle** using exact draft probabilities $p_v$ (stops early `85.8%` on low-acc summarization vs `33.7%` on GSM8K!) | **Use SpecFit's exact Lemma 2 per-cycle ratio stop** with live `DSpark` probabilities $p_j$! |
| **Topology & Search Cost** | Linear chains ($O(K)$) | Branched trees (`2.82 ms` NP-hard DFS + oracle route atlas!) | **Linear chains (`DSpark` / `DFlash2`)** -> $\mathcal{A}_K$ has ONLY $K+1$ prefixes -> **$O(K)$ (`<1 µs`), ZERO route predictor, ZERO oracle atlas, `0.0000` KLD!** |

**Concrete `INF-77` Linear-Chain Fusion Rule (`~30 LOC` in `C27-r3` `DSpark`):**
At each draft step $d \in \{1, \dots, n_{\max}\}$ (`n_max=4..6`), `DSpark` already knows cumulative draft probabilities $p_1, \dots, p_d$. Evaluate SpecFit's Lemma 2 stopping condition directly against `2610.34440v1`'s offline-measured hybrid `-ncmoe 37` step times $\widehat{T}_{\text{calib}}(d)$:
$$\text{stop drafting at } d - 1 \quad\Longleftrightarrow\quad \frac{1 + \sum_{j=1}^{d} p_j}{\widehat{T}_{\text{calib}}(d)} \le \frac{1 + \sum_{j=1}^{d-1} p_j}{\widehat{T}_{\text{calib}}(d-1)}.$$
- **Why this matters directly for `DS41` (`INF-77`, Checkpoint #12):** On `DS41` hybrid `-ncmoe 37`, acceptance varies sharply by regime (`82.4%` at `d1k` `25.62 t/s` -> `69.0%` at `d64k` `23.31 t/s` -> `56–62%` at `np=4`, and lower on creative/summarization text!). Fixed `n_max=4` over-verifies `~30–40%` unnecessary CPU DDR5 MXFP4 expert unions (`~105 GB`/round at `np=4`!) whenever draft confidence drops; this `<1 µs` zero-predictor rule dynamically shortens low-confidence cycles while preserving full `n_max=4..6` on high-acceptance code/math cycles — **100% lossless (`0` KLD)**.
- **Conditional `llama-moe-cache` PCIe Extension:** Only if `C24-MOE-CACHE-CPUSHARE-SMOKE` keeps `llama-moe-cache` alive (`24 GB/s` PCIe Gen4 = **`22.5×` slower** than `539 GB/s` DDR5 and **`67×` slower** than `1.6 TB/s` HBM2e), fix SpecFit's cache-blindness by weighting ONLY cache misses: $F_{\text{miss}}(S) = \sum_\ell |\widehat{U}_\ell(S) \setminus \mathcal{C}_\ell|$ with $\beta_{\text{PCIe}} \approx 22.5\,\beta_{\text{DDR5}}$.
- **Pure-CPU `E22` (`96T` `DS41`):** Reinforces `intake-3264`'s proof that pure-CPU `DS41+DSpark` is unfavorable (`0.95×` at `n=6`, because `~5×` expert union beats `a=0.796` even with dynamic stopping); keep pure-CPU `DS41` non-speculative (`20.98 t/s` `np=1`, `84.3–90.7 t/s` `np=16`).

---

## 4. `intake-3280` — `Time-Rune/ExFold-MoE`: Full Code & Binary Artifact Forensic Audit (`Q38FN` / `DS41` Clean-Room Surface)

- **Source:** [`https://github.com/Time-Rune/ExFold-MoE`](https://github.com/Time-Rune/ExFold-MoE) (cloned `--depth 1` into `/mnt/raid0/llm/tmp/intake-dec01-2026/stage2/clones/ExFold-MoE`, pinned HEAD SHA **`f81bf72e57e7fc8126564b20ec5a82e8a128978b`**, **Apache License 2.0**, 50 files, `4,331` LOC, 2 binary artifacts).
- **Parent Link:** Expanded from `intake-3266` (`arXiv:2608.24938v1`) to audit official Triton/CUDA kernels, verify Appendix F IFEval/IFBench leakage in code, and design a zero-leakage KLD + `QUANT-LOOPCHK-1` audit for `Q38FN`/`DS41`.

### 4.1 Six Forensic Code & Binary Artifact Discoveries (Four Undisclosed in Paper!)

```text
<<<SOURCE-QUARANTINE: https://raw.githubusercontent.com/Time-Rune/ExFold-MoE/f81bf72e57e7fc8126564b20ec5a82e8a128978b/{README.md,scripts/serve_qwen3.sh,exfold/deepseek_v4/csrc/exfold_kernels.cu,exfold/deepseek_v4/vllm_patch.py}>>>
[README.md:176-179] The DeepSeek matrix was calibrated from 64 unlabeled inputs: 56 general instruction/code/math inputs and 8 benchmark inputs without labels. It is a transductive, benchmark-aware calibration artifact and does not modify model weights. Preserve this distinction when reporting results.
[README.md:209-212] The Qwen3 quality path uses dynamic batch-level decode selection. Its decode speed profile freezes the calibrated norm-selected D32 pool so the benchmark isolates the source-to-target remap and fused-MoE reduction used for the paper latency result. Do not use the static speed profile to produce quality scores.
[serve_qwen3.sh:34-44] decode-speed) export VLLM_USE_V1=1; TP=1; MAX_MODEL_LEN=273; MAX_NUM_SEQS=256; PREFILL_BUDGET=8; DECODE_BUDGET=32; DECODE_POLICY=static_norm; export EXFOLD_FORCE_PHASE=decode
[exfold_kernels.cu:13-15] constexpr int kExperts = 256; constexpr int kThreads = 256; constexpr int kMaxTopK = 8;
[vllm_patch.py:288-293] max_active_experts = weights.shape[0] * weights.shape[1]
if (decode_budget >= module.n_routed_experts or max_active_experts <= decode_budget): return weights, ids
<<<END-SOURCE-QUARANTINE>>>
```

1. **Confirmed Appendix F Leakage in Code + Missing DeepSeek Calibrator:** `README.md:176-179` explicitly confirms the 64-sample DeepSeek calibration included 8 benchmark inputs (while `evaluation/protocols.py:67-75` and `scripts/reproduce_quality.sh` STILL include `ifeval` and `ifbench` in the headline suite, and `README.md:173` even highlights `bash scripts/reproduce_quality.sh deepseek-v4 exfold ifeval,ifbench`). Worse, **NO DeepSeek calibration script ships anywhere in the repository** — only `scripts/calibrate_qwen3.py` (`127` LOC) + `exfold/qwen3/calibration.py` (`133` LOC) exist!
2. **UNDISCLOSED NUMERICAL HAZARD — Unbounded `[-52.79, +98.84]` Scalars in `artifacts/deepseek-v4-flash.pt` (`MEASURED` binary audit):**
   Inspecting raw pickle metadata and float32 storages of both shipped `.pt` binaries reveals two completely different calibration regimes:
   - `qwen3-30b-a3b.pt` (`6,318,414 B`, `format_version=1`, `[48, 128, 128]`): `loss_kind='relative_scalar_reconstruction_error'`, `ridge=0.001`, **clipped `[-4.0, +4.0]`** (`coeff` in `[-2.8103, 4.0000]`, `18.20%` unobserved pairs at sentinel `1e30`, `norms` in `[0.1680, 280.9243]`).
   - `deepseek-v4-flash.pt` (`45,135,873 B`, `format_version=2`, `[43, 256, 256]`): `pair_support='all_common_inputs'`, `loss_kind='sere_frobenius_distance_after_weighted_scalar'`, **`scalar_bound='unbounded'`**, with **`prefill_coeff`/`decode_coeff` spanning `[-52.7880, +98.8407]`**, `norms` in `[4.0176, 56499.8477]`, and byte-identical duplicated storage (`data/0 == data/2` `11.27 MB`, `data/1 == data/3` `11.27 MB`)! An unbounded `98.84×` scalar multiplier on an out-of-distribution MoE route is a severe loop/divergence hazard -> **hard-reject the shipped `.pt` artifact!**
3. **MAJOR OVERTURN — Qwen3 Quality vs. Decode-Speed Bait-and-Switch (`scripts/serve_qwen3.sh:14-44`):**
   - `quality` profile runs `VLLM_USE_V1=0`, `TP=4`, `MAX_MODEL_LEN=40960`, `DECODE_BUDGET=64`, **`DECODE_POLICY=dynamic`** (4 Triton kernels/layer: `_zero_importance`, `_accumulate_decode_importance`, `_select_decode_subset`, `_reroute_decode` in `exfold/qwen3/kernels.py:359-491`).
   - `decode-speed` profile switches to `VLLM_USE_V1=1`, `TP=1`, `MAX_MODEL_LEN=273`, `DECODE_BUDGET=32`, **`DECODE_POLICY=static_norm`**, **`EXFOLD_FORCE_PHASE=decode`** (1 trivial LUT lookup kernel `_static_decode_remap_kernel` over a frozen static top-32 norm pool that `README.md:210-212` explicitly warns has zero valid quality scores!).
4. **Code-vs-Paper Divergence on Prefill Selection:** Paper Eq. 10 claims prefill retains experts ranked by contribution magnitude $w_{i,e} h_e$. In actual code, NEITHER `exfold/qwen3/kernels.py:35-42` (`_project_prefill_kernel` takes slots `0..TARGET_K-1` directly) NOR `exfold/deepseek_v4/csrc/exfold_kernels.cu:48-59` (`prefill_kernel` insertion-sorts by raw `local_weights` alone) multiplies by `expert_norms` during prefill — `norms` are used ONLY in decode batch importance!
5. **Hard-Coded CUDA / Shape / Batching Exclusions Breaking Both `DS41` & `Q38FN`:**
   - `exfold/deepseek_v4/csrc/exfold_kernels.cu:13-15, 132, 220-223` hardcodes `kExperts = 256`, `kThreads = 256`, `kMaxTopK = 8`, and NVIDIA-only `cub::BlockRadixSort` (1 block of 256 threads) — fails `TORCH_CHECK` on both **`DS41` (`E=384`)** and **`Q38FN` (`E=512, topk=10`)**, and won't compile on ROCm without `hipcub` + rewriting the 1-thread-per-expert sort.
   - `exfold/deepseek_v4/vllm_patch.py:288-293` confirms in code that `ExFold-D` is a **100% hard no-op** whenever `B * topk <= decode_budget` (`B <= 10` on `DS41` `topk=6, D=64`; `B <= 6` on `Q38FN` `topk=10, D=64` -> ZERO benefit for `B=1` or `np=4`!).
   - Mixed prefill+decode batches **crash** on Qwen3 (`qwen3/vllm_patch.py:91-94`: `--no-enable-chunked-prefill` required) and **pad prefill back up to full `topk=6` with zero-weight duplicate IDs** on DeepSeek (`deepseek_v4/vllm_patch.py:344-368`), defeating prefill FLOP savings!
6. **What IS Clean & Reusable (Apache-2.0):**
   - `exfold/qwen3/calibration.py:9-133` (`PairwiseScalarStats`): clean `float64` source-norm-weighted closed-form ridge regression (`ridge=1e-3`, clipped `[-4.0, +4.0]`).
   - `exfold/deepseek_v4/csrc/exfold_kernels.cu:81-99` (`renorm_mode == 2`, `similarity_blend`): confidence gate $c_s = \mathrm{clip}(1 - \ell_{s \to t}, 0, 1)$ sending $w_s c_s s_{s \to t}^*$ to best retained target and falling back $w_s (1 - c_s)$ proportionally onto retained weights.
   - `exfold/artifacts.py:28-65` (`_loss_health`): fail-closed calibration sanity gate rejecting any layer whose median best-pair loss is `>= 0.9`.

### 4.2 Exact Clean-Room Integration Surface & Zero-Leakage `P-KLD-1` + `QUANT-LOOPCHK-1` Protocol (`Q38FN` & `DS41`)

Do **not** depend on PyTorch, vLLM, Triton, CUB, or the leaked `.pt` binaries. Both MI210 (`gfx90a`) and EPYC 9655 (`Zen 5` `E22`) share ONE tiny router-only integration seam inside `llama.cpp` with **zero edits to `MMVQ`, `MMQ`, `c27r3-mmid-compact`, or AVX-512 MXFP4 `mul_mat_id`**:

1. **Offline Zero-Leakage Calibration (`~80 LOC` C++/Python over `llama.cpp` tap):**
   - Collect per-layer `(expert_ids[T, k], unweighted_expert_outputs[T, k, H])` via a temporary `build_moe_ffn` tap across **strictly zero-leakage calibration text** (`32–64` sequences from `NARIQ-TRACE-CORPUS-1` local agent + `wikitext` calib splits — **ZERO IFEval, IFBench, GPQA-Diamond, or OlympiadBench prompts!**).
   - Solve `PairwiseScalarStats` (`float64` accumulators, `ridge = 1e-3`, **strictly clipped `[-4.0, +4.0]`**) + run `artifacts.py`'s `_loss_health` check (`worst_layer_median_best_loss < 0.9`).
   - Store compact FP16 tables: **`11.8 MiB`** for `DS41` (`40 × 384² × 2 B`) / **`25.2 MiB`** for `Q38FN` (`48 × 512² × 2 B`) — negligible on both `64 GiB` MI210 HBM and `1.13 TB` DDR5.
2. **Runtime Seam (`~50 LOC` post-topk `GGML_OP_EXFOLD_PREFILL` + optional host `np=16` CPU decode):**
   - **Prefill (`n_tokens >= 64`, `ExFold-P3` on `DS41` `6->3`, `ExFold-P5` on `Q38FN` `10->5`):** Insert right after top-K selection in `build_moe_ffn` (`src/llama-graph.cpp`), shrinking `[k, T]` -> `[target_k, T]` using `renorm_mode=2` (`similarity_blend`, clipped `[-4, 4]`). Works identically on **MI210 HIP** and **EPYC 9655 Zen 5 CPU**, cutting prefill MoE FLOPs **50%** with unchanged GEMM kernels!
   - **High-concurrency pure-CPU `DS41` decode (`np=16`, optional `ExFold-D64`):** `~40-LOC` host C++ dynamic top-`D` selector (`O(B·k + E log E + E·D)` = `<20 µs` on Zen 5!) strictly gated on `B * topk > D` and **hard-disabled** on `B=1`, `np=4`, and all lossless speculative verify paths.
3. **Mandatory `INF-80` Promotion Gate (before ANY opt-in flag ships):**
   - **`P-KLD-1`:** Measure held-out KLD, `same_top_p`, and `EAR` against unmodified prefill on clean `wikitext` + `NARIQ-TRACE-CORPUS-1` held-out splits (`gguf_recipe_scorer.py` harness).
   - **`QUANT-LOOPCHK-1` (`epyc-inference-research` `631073311`):** Run `scripts/benchmark/quant_loopchk.py score` on the frozen 20-prompt hard set (`gpqa_diamond_cot` 12 + `olympiadbench_hard_looping40` 8, `sha256=d555cd967e346e64`, `T=0`, `max_tokens=8192`). Reject if `cut_off` or `looped` exceeds `2×` reference OR mean generation length bloats `> 5%`.

---

## 5. Consolidated Actionable Backlog Mapping (`ACT-S4A-*`)

| Action ID | Source | Target Handoff | Posture | Crisp Actionable Scope |
|---|---|---|---|---|
| **`ACT-S4A-30792-1`** | `intake-3277` | [`rocm-kernel-authoring.md`](file:///workspace/handoffs/active/rocm-kernel-authoring.md) | `smoke-test-candidate` | Extend `ACT-S3A-31234-1`'s zero-extra-LDS `fattn-mma-f16.cuh` (`nstages==0`) `Q8_0/Q4_0` loader with PR `#30792`'s asymmetric `F16-K/Q8_0-V` (`GGML_CUDA_FA_F16_Q8_0`), `J % QK8_0 == 0` + `K_elems_per_value`, `D=576/512` MLA `V_is_K_view` tests, and 4-lane `__shfl` `blk->d` atop `gv7_deq4` (explicitly rejecting `#30792`'s 1-thread-per-block loop). |
| **`ACT-S4A-30792-2`** | `intake-3277` | [`kv-cache-program.md`](file:///workspace/handoffs/active/kv-cache-program.md) | `decline` | Decline enabling PR `#30792`'s 1-thread-per-`block_q8_0` loader in `fattn-tile.cuh` for MI210 `D=512/576` prefill (`34 B` uncoalesced loads + `16`-way LDS bank conflicts caused `-77.5%` Gemma-4 prefill crash; `warp32` VALU has 0% MFMA). |
| **`ACT-S4A-04244-1`** | `intake-3278` | [`rocm-kernel-authoring.md`](file:///workspace/handoffs/active/rocm-kernel-authoring.md) | `smoke-test-candidate` | Lift the `fusion == nullptr` exclusion in `C27-r3` `c27r3-mmid-compact` (`2d0054710`, `mmvq.cu:4066`) by adding a fused `gate+up+SwiGLU/SITU + direct Q8_1` epilogue to `mul_mat_vec_q_moe_compact` (`<=10 KiB` LDS, `N=1` `dp4a`) and A/B test a `104`-CU persistent active-expert loop for `B=1..8` on `Qwen3.6-35B-A3B` and `Inkling-2-Mini`. |
| **`ACT-S4A-04244-2`** | `intake-3278` | [`deepseek-v41-flash-evaluation.md`](file:///workspace/handoffs/active/deepseek-v41-flash-evaluation.md) | `smoke-test-candidate` | Extend Zen 5 `E22` `#35g`'s L1d-resident fused `up+gate+SwiGLU` (+ direct `Q8_0/Q8_K` requant) from `MXFP4` (`DS41`) to `IQ4_XS/Q4_K/Q8_0` (`Q38FN`, `Qwen3.6-35B-A3B`, `Inkling-2-Mini`). |
| **`ACT-S4A-15417-1`** | `intake-3279` | [`deepseek-v41-flash-evaluation.md`](file:///workspace/handoffs/active/deepseek-v41-flash-evaluation.md) | `smoke-test-candidate` | Implement a `~30-LOC` zero-predictor, 100%-lossless linear-chain `SpecFit + 2610.34440v1` adaptive draft stopper in `C27-r3` `DSpark` (halt at step $d$ when $(1+\sum_{j\le d} p_j)/\widehat{T}_{\text{calib}}(d) \le (1+\sum_{j<d} p_j)/\widehat{T}_{\text{calib}}(d-1)$); smoke-test on `DS41` `d1k/d64k` + summarization vs fixed `n_max=4`. |
| **`ACT-S4A-15417-2`** | `intake-3279` | [`speculative-decoding.md`](file:///workspace/handoffs/active/speculative-decoding.md) | `decline` | Decline porting SpecFit's tree-DFS bitmap selector and `12.6M` route predictor to MI210/Zen 5 (oracle-atlas dependent, `2.82 ms` Python DFS overhead, branched trees regress MI210 GDN + amplify MoE expert unions). |
| **`ACT-S4A-EXFOLD-1`** | `intake-3280` | [`quantization-and-low-bit.md`](file:///workspace/handoffs/active/quantization-and-low-bit.md) | `smoke-test-candidate` | Build a clean-room `~80-LOC` zero-leakage clipped `[-4, 4]` `PairwiseScalarStats` calibrator (`NARIQ-TRACE-CORPUS-1` / `wikitext` only) + `~50-LOC` post-topk `GGML_OP_EXFOLD_PREFILL` (`renorm_mode=2` `similarity_blend`) for `Q38FN` (`E=512, P5`) and `DS41` (`E=384, P3`), gated strictly on `P-KLD-1` + `QUANT-LOOPCHK-1`. |
| **`ACT-S4A-EXFOLD-2`** | `intake-3280` | [`deepseek-v41-flash-evaluation.md`](file:///workspace/handoffs/active/deepseek-v41-flash-evaluation.md) | `decline` | Reject ExFold-MoE's pre-baked `deepseek-v4-flash.pt` (transductive 8-benchmark leakage, unbounded `[-52.8, +98.8]` scalars, `E=256 != DS41 E=384`), reject `exfold_kernels.cu` (NVIDIA CUB, hardcoded `E=256/topk<=8`), and reject `ExFold-D` on `B=1`/`np=4` decode and lossless speculative verification. |

---

## 6. Wave Cap 4 Close-Out — Declined Follow-On Sources (`surfaced_sources: []`)

This is **Wave 4 (FINAL WAVE — Wave Cap 4)**. Zero further expansion dives are recommended (`surfaced_sources: []` across all 4 entries in `s4a.json`); all secondary references observed in these 4 primary sources are recorded as **declined at Wave Cap 4**:

| Entry | Declined Follow-On References (Recorded in `dive_corrections`) | Rationale |
|---|---|---|
| `intake-3277` | `llama.cpp` PRs `#30202`, `#32741`, `#32901`, `#26689` (SYCL BMG), issue `#30790` | Wave Cap 4 close-out; `#32901` is already merged upstream refactor, `#30202` is superseded by `#31802` (`intake-3246`), `#26689` is Intel SYCL-only. |
| `intake-3278` | `FlashMoE` (NeurIPS 2025), `SonicMoE` (`arXiv:2512.14080`), `DeepGEMM Mega MoE` (`#304`), `ThunderKittens` (`arXiv:2410.20399`), Kog MI300X blog | Wave Cap 4 close-out; all Hopper/Blackwell FP8/TMA or single-vendor token-major kernels (MonoMoE already beats FlashMoE `2.2–3.8×`, and `c27r3-mmid-compact` already covers MI210 GGUF `dp4a`). |
| `intake-3279` | `github.com/Chlience/SpecFit`, `DraftExpert` (`arXiv:2607.24434`), `SP-MoE` (`arXiv:2510.10302`), `MoE-Spec` (`arXiv:2602.16052`), `Pre-Attention Expert Prediction` (`arXiv:2511.10676`) | Wave Cap 4 close-out; our `C27-r3` linear-chain `SpecFit + 2610.34440v1` stopper needs neither SpecFit's Python tree-DFS code nor a trained 12.6M route predictor, and `MoE-Spec` is lossy. |
| `intake-3280` | OpenCompass commit `4df8be67`, Tulu-3 calibration corpus | Wave Cap 4 close-out; we already own `P-KLD-1`, `QUANT-LOOPCHK-1`, and zero-leakage `NARIQ-TRACE-CORPUS-1`. |
