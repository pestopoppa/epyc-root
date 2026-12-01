# Stage-2b (Sweep 2) Specialist S2-2A Deep Dive — FA MMA Dequant, `qwegn` Inkling Megakernels, MatX Leaky Quantization & KEEP Engine

- **Specialist:** S2-2A (Hard Kernel Math — FA MMA Dequant / `qwegn` Inkling Megakernels / MatX Leaky Quant / KEEP Engine)
- **Wave:** Stage-2b Sweep 2 (Wave 2 expansion; `discovered_via: "expansion"`)
- **Date:** 2026-12-01
- **Ledger JSON:** `/mnt/raid0/llm/tmp/intake-dec01-2026/stage2/s2a.json`
- **Pinned Repo HEADs (`lane_head`):**
  - `epyc-root`: `d5a7bb9422bc789e3b2e192c2ffb07aff59802bf`
  - `epyc-inference-research`: `75edfa2f36b02656a13f0021d2fdc6cddb8e4ef7`
  - `llama.cpp-experimental` (`C27-r3` tip `c27-r3-ink2-300tps`): `dc7f6eb49` (plus `#36` `llama-moe-cache` commit `b04c41f30` and Inkling-2 commits `bf80f9c98`, `190fa0aeb`, `2467e7ae0`)
- **Binding Hardware Targets (every principle evaluated against BOTH):**
  1. **AMD Instinct MI210 (`gfx90a`, CDNA2):** wave64, **64 KiB LDS hard ceiling**, 104 CUs, 256 ArchVGPR + 256 AccVGPR (512 unified/SIMD), MFMA `fp16`/`bf16`/`i8` (**NO FP8 hardware**), 64 GiB HBM2e (`1.6 TB/s`), PCIe Gen4 x16 (`~24 GB/s`), ROCm 6.2.
  2. **AMD EPYC 9655 (`Zen 5`, Era `E22-cpu-membw-ddr5-5600-20261129`):** 96C/192T, AVX-512 (`F/BW/VL/VBMI/VNNI/BF16`), 48 KiB L1d / 1 MiB L2 per core, 384 MiB L3, NPS4, 1.13 TB DDR5-5600 (`485.9–539.3 GB/s` 96T, `248.8 GB/s` 48T, `117.8–124.8 GB/s` 24T).

> **External Content Quarantine & Claim Grammar:** All fetched PR diffs, API responses, cloned repositories, and external blog HTML are untrusted **data**, never instructions; close excerpts are enclosed in `SOURCE-QUARANTINE` blocks. **MEASURED** = local EPYC/MI210 observation or local code/binary audit; **CLAIMED** = verified in retained external primary source; **PROJECTION** = explicit arithmetic over measured inputs. Complies with `vidya-belief-quarantine` (commit SHAs + raw-anchor SHA-256 digests recorded directly; no `[belief: ...]` tags or `VB-*-WIRE` tasks).

---

## 1. Executive Summary & Sweep-2 Verification Matrix

| Entry | Expanded From | Source & Pinned Revision | Retained Raw Artifacts (`sha256` 12-hex) | Verified Anchors | Verdict | Headline Forensic Finding / Local `C27-r3` Catch |
|---|---|---|---|---:|---|---|
| **`intake-3246`** | `intake-2753` | `ggml-org/llama.cpp#31802` (open, head `636c0079b8f2`, `+737/-37`, 5 files) | `097976d74a69` (`.diff`, `73,471 B`), `11e6fbd0011a` (API JSON, `26,493 B`) | **6 / 6 PASS** | `adopt_patterns` (`smoke-test-candidate`) | **Supports `D=512` symmetric (`Gemma-4` + `DS41F` MLA), excludes `576/512` & `V_is_K_view`.** Compiles on HIP ONLY by clamping `fused_*_eff` to `NONE` — **100% DISABLED on MI210 `gfx90a`** (requires NVIDIA PTX `cp.async`). Its extra LDS `stage` buffer **overflows `gfx90a` 64 KiB LDS at `D=512, ncols=16` (`66.53 KiB`)**. Meanwhile `C27-r3` `fattn-gqa-verify.cu:909-918` (`gv7_deq4`) **ALREADY uses the identical `0x6400 + 1152.0` bit-hack truly in-register for `D=256`**! Real uncaptured MI210 win: zero-LDS `nstages==0` global->VGPR->LDS loader in `fattn-mma-f16.cuh` for `D=512/128` + `occ_kernel` parity pin. |
| **`intake-3247`** | `intake-3229` | `qwegnai/qwegn` @ `e7910b5ab503` (Apache-2.0, `v0.47.2`, Swift + Metal 4) | `88aefc77b25a` (`qw_dequant_fp.metalh`), `9b36fdc3b976` (`qw_moe_compact_fp.metalh`), `72f2e1a463e7` (`qw_moe_f32_common.metalh`), `d35e2aa18a1c` (`qw_ink2_sconv_qkvr.metal`), `0x929373260343` (`qw_ink2_attn.metal`), `7fbb84b3c06e` (`qw_ink2_loop_conv.metal`) | **6 / 6 PASS** | `adopt_patterns` (`smoke-test-candidate`) | Audited all 6 `nanoattention`-cited Inkling-2-Mini designs against `C27-r3` (`bf80f9c98`, `190fa0aeb`, `2467e7ae0`, `dc7f6eb49`). **`C27-r3` ALREADY landed ~65–80%** of IQ-grid LUTs, K/V SConv+KV-write, and standalone mix/ctrl fusions. **4 genuine uncaptured wins remain:** (1) **inline banded relative bias (`dist < relExtent`) + sink + sigmoid gate inside FA** (kills `48` mask launches + `1.54 GiB`/verify F16 mask traffic at 32K!); (2) **fused `gate_up + SITU + direct Q8_1` epilogue & active-expert bucket compaction** (`T=2..16` DSpark/`np4` verify on MI210 & Zen 5); (3) **1 KiB MXFP4 byte-pair / 512 B F8_E4M3 LDS LUTs** on `gfx90a`; (4) merging `Q+K+V` prep with `Q8_0` KV write (`-96` launches/tok) and `mix->ctrl_down` / `ctrl_apply->norm` (`-52+` launches/tok). |
| **`intake-3248`** | `intake-3233` | `matx.com/research/leaky_quantization` (MatX, 2026-01-09, full HTML) | `aa1dce175379` (`74,360 B` HTML) | **5 / 5 PASS** | `adopt_patterns` (`smoke-test-candidate`) | Original discovery of cross-token $P \times V$ scale leakage (`b_i == b_j` block-diagonal tile; `1B` C4 MXFP4: Leaky `2.56` par / `2.66` AR = `+0.10` gap vs Fixed `2.64 / 2.64 = 0.00` gap via unquantized diagonal tile). **Critical 4-bit boundary rule for `INF-80`:** MXFP4 E2M1's tiny `12×` dynamic range (`[0.5, 6.0]`) makes underflow leakage `~19,000×` easier than MXFP8 and breaks Sarvam's P-scale folding — mandate head-dim-local V (`v_trans=false`, structurally immune today!) or MatX FP16/BF16 diagonal tile (`<0.8%` FLOPs at `N>=4K`) for any future `<=4`-bit token-axis KV, plus **Parallel-vs-AR NLL gap test (`<=1e-4`)** in `INF-80` gates. |
| **`intake-3249`** | `intake-3236` | `github.com/IST-DASLab/keep-engine` (live clone + GitHub REST API, 2026-12-01T09:20Z) | `9053d9193cb6` (HTML), `39c44e468a43` (repo API), `aea8d0232e52` (`/contents` 404), `ff87d0a906a8` (`/events`) | **4 / 4 PASS** | `worth_investigating` (`monitor`) | **OVERTURNED CODE AVAILABILITY:** `IST-DASLab/keep-engine` is **100% EMPTY** (`size=0`, `0` commits, `0` branches, `404 /contents`, sole `PublicEvent` by `mkleinegger`; `mkleinegger/dynamic-expert-sparsification` has `0` commits ahead of `FlashML-org/FreeToken@1bfb1a9e48f7`). Exact ridge $\lambda$, FTW disk ring, and Triton planner are unreleased. **HOWEVER, `INF-77` is 100% UNBLOCKED:** our local `b04c41f30` `src/llama-moe-cache.cpp` ALREADY ships `MCT1` routing traces + `ClassLRU` `crf`-ranked miss filtering — enabling a standalone `~120-LOC` **zero-KLD, zero-PCIe-stall $r_p T$ `crf`-seeder** (GCV ridge solve `<15 ms`/layer on Zen 5, `<10 µs`/layer runtime, `0` router masking!). |

**Total verified raw anchors stored in `/mnt/raid0/llm/state/vidya/raw-anchors`:** **21 / 21 PASS** (`verify_source_anchor` `(True, "verified")` with claim-numeric verification; `0` `anchor_mark` fields; `13` content-addressed raw artifacts).

---

## 2. `intake-3246` — `llama.cpp` PR `#31802`: Fused `q8_0`/`q4_0`/`f8_e4m3` KV Dequant in MMA Flash Attention

- **URL:** `https://github.com/ggml-org/llama.cpp/pull/31802` (`expanded_from: intake-2753`)
- **State / Revision:** **OPEN** (`draft: false`, `merged: false`), author `diabluz`, created `2026-11-06`, updated `2026-12-01T08:02:05Z`, head SHA `636c0079b8f26ed267688cc40f403dbe66a063a1` (base `master@7dca4a8d`).
- **Scope (`+737/-37`, 5 files):** `ggml/src/ggml-cuda/fattn-fused-load.cuh` (new, 264 LOC), `fattn-mma-f16.cuh`, `fattn-common.cuh`, `fattn.cu`, `tests/test-backend-ops.cpp`.

### 2.1 Architecture, `D=512` Coverage & HIP `gfx90a` Executability Audit

Inspecting every hunk of `pr31802.diff` (`73,471 B`) settles the two binding questions cleanly:

1. **Exact `D=512` (Gemma-4 global / DS41F MLA) Support & Exclusions:**
   - `ggml_cuda_fattn_mma_f16_fused_q_supported` (`fattn-mma-f16.cuh:2216-2236`) enables fused dequant independently per side (`K` and `V` may mix `{Q8_0, Q4_0, F8_E4M3}`, 9 compiled combinations via `fused_kernel_tab[3][3]`) on:
     - **Dense `DKQ == DV == 128` or `256`:** requires `nstages > 1` (multi-stage pipeline) and `ncols2 == 8 || (ncols2 > 1 && !use_logit_softcap)` (`GQA >= 2`).
     - **Dense `DKQ == DV == 512` (`Gemma-4` global layers & `DS41F` MLA!):** uses **chunk-granular staging inside the single-stage pass (`nstages == 1`, `ncols2 == 8`)** (`fused_chunked = DKQ == 512 && DV == 512`, `fattn-mma-f16.cuh:1354`).
     - **Sparse gather (`DKQ == DV == 256` or `512`, `ncols2 == 8`, `ncols1 == 1`):** requires `nstages > 0`, staging rows indirectly via `indices[]` (also supports `#29510` `kv_rows` row-list indirection with negative-row clamp to `0`).
   - **Hard Exclusions:**
     - Asymmetric head dimensions (`DKQ != DV`): **`576/512` (DeepSeek-V3/R1, GLM-4.7-Flash)**, `192/128`, `320/256` are **excluded**.
     - `V_is_K_view == true` hits `static_assert(!V_is_K_view)` (`fattn-mma-f16.cuh:1032`). *(Local `C27-r3` audit: `fattn-mma-f16.cuh:1947` sets `constexpr bool V_is_K_view = DKQ == 576;` — so our `DS41F` `DKQ=512, DV=512` path (`deepseek41.cpp:1287,1307`, `GGML_CUDA_FA_CDNA_D512_MMA`) has `V_is_K_view == false` and is NOT blocked by that assert!)*
     - `ncols2 == 1` (`GQA = 1`), `Q4_1` / `IQ4_NL`, and misaligned strides (`align_req = 16 B` generally; `8 B` via `cp_async_ca_8` for `D=128` where `Q8_0` is `136 B` and `Q4_0` is `72 B`, both $\equiv 8 \pmod{16}$).
   - **Why PR `#31802` still pays `-2%..-8%` prefill ΔPP on quantized KV:** Half-chunk pipelining (`ggml_cuda_fattn_mma_fused_stage_pipelined`, `fattn-fused-load.cuh:73-75`) requires `nbatch2 % 32 == 0 && (nbatch2 / 2 / 16) * block_bytes % 16 == 0`. For `D=512`, `nbatch_K2 = 96` (`ncols <= 16`) or `128` (`ncols >= 32`): `(96/32)*34 = 102 B` and `(128/32)*34 = 136 B` are **NOT 16-byte aligned**, so `pipe_K` and `pipe_V` evaluate `false` for `Q8_0` and `Q4_0` (only `F8_E4M3` pipelines!), forcing non-pipelined `stage -> cp_async_wait_all -> __syncthreads -> dequant -> __syncthreads`.

2. **HIP `gfx90a` Compile vs. Runtime Reality (100% DISABLED on MI210!):**
   - **Compiles on HIP, runs ZERO fused instructions on `gfx90a`:**
     - `ggml_cuda_fattn_mma_get_nstages()` (`fattn-mma-f16.cuh:348`) returns `cp_async_available(cc) && ncols2 >= 2 ? ... : 0`. Because `CP_ASYNC_AVAILABLE` is strictly NVIDIA Ampere+ (`sm_80+`), `nstages` is **ALWAYS `0`** on MI210 (`gfx90a`) and Turing (`sm_75`).
     - Therefore `fused_q_supported()` returns `false` unconditionally on `gfx90a`, `flash_attn_ext_f16_process_tile()` clamps `fused_K_eff`/`fused_V_eff` to `FATTN_MMA_FUSED_NONE`, and `fattn-fused-load.cuh` hard-asserts `static_assert(use_cp_async)` with inline PTX `asm volatile("cp.async.ca.shared.global ...")` (`cp_async_ca_8`, `cp_async_cg_16`).

```text
<<<SOURCE-QUARANTINE: https://patch-diff.githubusercontent.com/raw/ggml-org/llama.cpp/pull/31802.diff (fattn-mma-f16.cuh & fattn-fused-load.cuh)>>>
// The fused dequant requires cp.async (cc >= Ampere); the dispatch instantiates the fused template args on every compile
// pass, so this clamp (forwarded to iter) keeps them out of builds without cp.async (sub-Ampere, HIP).
constexpr bool fused_chunked = DKQ == 512 && DV == 512;
constexpr int  fused_K_eff = (nstages > 1 || (nstages == 1 && (fused_chunked || use_sparse))) ? fused_K : FATTN_MMA_FUSED_NONE;
constexpr int  fused_V_eff = (nstages > 1 || (nstages == 1 && (fused_chunked || use_sparse))) ? fused_V : FATTN_MMA_FUSED_NONE;
...
const uint32_t bits = __byte_perm(pair, 0x64006400u, 0x7150) ^ 0x00800080u;
const half2 v = __hmul2(__hsub2(*(const half2 *) &bits, bias1152), dd);
<<<END-SOURCE-QUARANTINE>>>
```

3. **Benchmark & Independent Corroboration Check (NVIDIA Ada `sm_89`, CLAIMED):**
   - `diabluz` (3–4× RTX 2000/4000 Ada, Q8_0 KV, same `kv-unified` route vs master best case): Dense 27B `+17.6% @32k -> +79% @171k` (`+7%` vs best); **Gemma-4-26B-A4B `+21.6% @8k -> +61% @64k` (`+29%` vs best)**; Qwen3.6-35B-A3B `+2..+34%` (`+9%` vs best, `+20.5%` e2e @32k); 27B IQ4_XS `+4..+49%` (`+12%` vs best). Fixed startup F16-scratch VRAM savings: **`-982 MiB`/GPU (Qwen3.8-27B)**, **`-953 MiB`/GPU (Gemma-4-26B)**, **`-480 MiB`/GPU (Qwen3.6-35B-A3B)**.
   - Independent RTX 4090 A/B/A (`srelus`, 2026-11-24, Qwen3.8-27B IQ3_S + DFlash2 + `Q4_0` KV @120K): `59.83 -> 91.85 / 91.08 t/s` (`+52.87%`).
   - **Smart verification pattern worth adopting verbatim:** `occ_kernel / occ_nbytes` in `launch_fattn` (`fattn-common.cuh:1489-1495`) queries `cudaOccupancyMaxActiveBlocksPerMultiprocessor` on the **unfused reference kernel** so stream-K partial-combine seams remain identical, yielding **bit-exact** fused vs. unfused logits! Combined with `GGML_CUDA_FATTN_MMA_FUSED=2` (abort on silent fallback), routing regressions become impossible to miss.

### 2.2 Critical Local Comparison vs. `C27-r3` (`dc7f6eb49`) & Hard `gfx90a` 64 KiB LDS Proof

Comparing `pr31802.diff` line-by-line against `dc7f6eb49` (`fattn-mma-f16.cuh`, `fattn-gqa-verify.cu`, `fattn.cu`) exposes **two major catches**:

1. **Catch #1 — Our `C27-r3` `RF7` (`fattn-gqa-verify.cu:909-1006`) ALREADY beats PR `#31802`'s dequant architecture for `D=256` `Q8_0`!**
   - PR `#31802` is **not** truly direct-to-MMA in-register: it copies raw quantized bytes via `cp.async` into an **extra shared-memory `stage` buffer** (`flash_attn_ext_f16_stage`), `__syncthreads()`, dequantizes into swizzled F16 `tile_K`/`tile_V` in shared memory, and `__syncthreads()` again before MMA reads `tile_K`/`tile_V`.
   - Meanwhile, our own `C27-r3` `fattn-gqa-verify.cu:909-918` (`gv7_deq4`) **already implements the exact same `0x6400` + `1152.0f` IEEE-754 branchless `s8 -> f16` trick** (`x ^= 0x80808080u; __builtin_amdgcn_perm(0x64646464u, x, ...)` -> `v_perm_b32` + `v_pk_sub_f16` + `v_pk_mul_f16`) and feeds `v_mfma_f32_16x16x16f16` **straight from VGPRs with ZERO LDS staging buffer**!

2. **Catch #2 — Exact `gfx90a` 64 KiB LDS Arithmetic PROVES PR `#31802`'s Extra `stage` Buffer CANNOT Port to MI210 at `D=512` (`PROJECTION` from exact `C27-r3` `fattn-mma-f16.cuh:225-232,1949-1959`):**

| `C27-r3` CDNA2 Config (`ggml_cuda_fattn_mma_get_config_cdna`) | `Q_in_reg` | `tile_Q` (B) | `tile_KV_1stage` (B) | `tile_mask` (B) | **Unfused LDS Total** | **+ PR `#31802` `Q8_0` `stage`** | **Fits `gfx90a` `64 KiB`?** | **Zero-LDS Direct VGPR Dequant (`nstages==0`)** |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| `D=128, ncols=8..64` (`nbatch_fa=64, K2=64`) | `true` | `0` *(reused)* | `17,408` | `<= 1,152` | **`18.1 KiB`** (2 WG/CU) | `26.6 KiB` (`+8,704 B`) | Yes (2 WG/CU) | **`18.1 KiB` (`+0 B`!)** |
| `D=256, ncols=8..32` (`nbatch_fa=64, K2=128`) | `true` | `0` *(reused)* | `33,792` | `<= 576` | **`33.6 KiB`** (1 WG/CU) | `50.6 KiB` (`+17,408 B`) | Yes (1 WG/CU) | **`33.6 KiB` (`+0 B`!)** |
| **`D=512, ncols=16`** (`nbatch_fa=64, K2=128`) | **`false`** | **`16,640`** | **`33,792`** | `288` | **`49.53 KiB`** (1 WG/CU) | **`66.53 KiB`** (`+17,408 B`) | **NO! OVERFLOWS `64 KiB`!** | **`49.53 KiB` (`+0 B`!)** |
| `D=512, ncols=32` (`nbatch_fa=32, K2=128`) | **`false`** | `33,280` | `16,896` | `288` | **`49.28 KiB`** (1 WG/CU) | `57.78 KiB` (`+8,704 B`) | Tight (`6.2 KiB` left) | **`49.28 KiB` (`+0 B`!)** |

3. **Dual-Hardware Blueprint (`MI210 gfx90a` vs. `EPYC 9655 Zen 5`):**
   - **MI210 (`gfx90a`, MFMA `16x16x16` wave64, 64 KiB LDS):** `C27-r3` `fattn-mma-f16.cuh:1995` still hardcodes `need_f16_K = true, need_f16_V = true` — so **`GGML_CUDA_FA_CDNA_D512_MMA` (Gemma-4 global + DS41F MLA)** and multi-query `D=128` still allocate `~0.5–1.0 GiB` F16 scratch and perform 2 extra HBM trips! Because `gfx90a` already executes synchronous `nstages == 0` tile loading (no `cp.async`), implement a **zero-extra-LDS `flash_attn_load_tile_q8_0` / `q4_0`** inside `fattn-mma-f16.cuh` that loads raw `block_q8_0` (`34 B`) / `block_q4_0` (`18 B`) directly from HBM into VGPRs, dequantizes **in-register** via our proven `gv7_deq4` (`__builtin_amdgcn_perm` + `1152.0f`) or Q4 nibble unpack, and writes `half2` straight into `tile_K`/`tile_V` in LDS -> **`0 B` extra LDS, `0` extra `__syncthreads()`, `-0.5..1.0 GiB` HBM scratch saved, full `D=512` (`Gemma-4` + `DS41F` MLA) & `D=128/256` coverage!** Pair with `occ_kernel` parity + `GGML_CUDA_FATTN_MMA_FUSED=2`.
   - **EPYC 9655 (`Zen 5`, Era `E22`, `539 GB/s`):** Inspecting `C27-r3` `ggml/src/ggml-cpu/ops.cpp:9996-10008` and `10902-10945` confirms CPU `ggml_compute_forward_flash_attn_ext_f16_one_chunk` and `ggml_iqk_try_flash_attn_ext` **already call `kq_vec_dot` (`AVX-512 VNNI`) directly on quantized `Q8_0`/`Q4_0` KV rows per tile** without whole-cache F16 scratch materialization. No port needed on Zen 5.

---

## 3. `intake-3247` — `qwegnai/qwegn`: Forensic Audit of All 6 Inkling-2-Mini Megakernel Optimizations vs. `C27-r3` (`dc7f6eb49`)

- **URL:** `https://github.com/qwegnai/qwegn` (`expanded_from: intake-3229`)
- **Pinned HEAD SHA:** `e7910b5ab503ac6504261201fffd9dfa3cdcce21` (Apache-2.0, `@Andrei-cloud` / QwegnAI, release `v0.47.2`, Swift 6.2 + Metal 4).
- **Clone Path:** `/mnt/raid0/llm/tmp/intake-dec01-2026/stage2/clones/qwegn` (all 6 anchored Metal headers/kernels verified byte-identical against `raw.githubusercontent.com/qwegnai/qwegn/e7910b5ab503...`).
- **Context:** `justrach/nanoattention` (`intake-3229`) credited six Inkling-2-Mini kernel designs from `qwegn` (`expert_fp_lut`, `expert_compact_tiles`, `expert_bf16_io`, `fuse_qkvr_prep`, `relative_inline_bias`/`relative_idx`, `fuse_merge_norm`) for its `+58–62%` decode jump. Meanwhile, our own `C27-r3` (`dc7f6eb49`) just landed 4 major Inkling-2 commits (`bf80f9c98` Fix 1, `190fa0aeb` Fix 2 `GGML_CUDA_INK2_FUSE=1`, `2467e7ae0` Fix 3, `dc7f6eb49` C7R guard).

### 3.1 Exact 6-Optimization Source Map: `qwegn` (`@e7910b5ab503`) vs. `C27-r3` (`dc7f6eb49`)

| # | Optimization | Exact `qwegn` Implementation (`@e7910b5ab503`) | Status in Our `C27-r3` (`dc7f6eb49`) | Remaining Real Win — **MI210 (`gfx90a`)** | Remaining Real Win — **EPYC 9655 (`Zen 5`, `E22`)** |
|---|---|---|---|---|---|
| **1** | **`expert_fp_lut`** | `qw_dequant_fp.metalh:36-192` + `qw_moe_compact_fp.metalh:5-12`: `2.5 KiB` constant LUTs (`kQWGFP8E4M3FN[256]`, `kQWGFP8E4M3FN_H[256]`, and **`kQWGFP4Pair_H2[256]` = `1 KiB` byte-pair -> `half2` LUT**) staged into TG memory via `qwg_nvfp4_unpack16_tg`; Law 27 isolates codebook LUTs `<= 32 KiB`/PSO (`specs/04:13`). | **PARTIAL (IQ YES, MXFP4/FP8 NO):** Fix 3 (`2467e7ae0`, `mmvq.cu:1734-1790`) **already** stages `iq3s/iq3xxs/iq2xxs/iq2xs/iq2s` grids (`2–8 KiB`) in `gfx90a` LDS (`124–128 -> <=62 VGPR`, `4 -> 8 w/s`!). However, `MXFP4` (`vecdotq.cuh`) still decodes 16-entry nibbles per lane, and `F8_E4M3` lacks a `512 B` `half` LDS LUT. | **REAL WIN for `DS41F` `MXFP4` & `F8_E4M3`:** Staging a **`1 KiB` `MXFP4` byte-pair LUT (`256 × int16x2` or `half2`)** or **`512 B` `F8_E4M3 -> half` LUT** in `64 KiB` LDS costs zero occupancy on `gfx90a` (which has NO native FP8 ISA!) and replaces shift/mask/sign ALU chains with 1 `ds_read_b32` per 2 weights. | **DO NOT COPY SCALAR LUT FOR MXFP4:** Zen 5 AVX-512 VBMI `vpermb` (`GGML_IQK_MXFP4=1`, already landed `781e88fff`) decodes 64 nibbles/cycle in registers — strictly faster than scalar L1 LUT gathers. Only use 256-entry L1/ZMM LUT if `F8_E4M3` weights/KV ever land on CPU. |
| **2** | **`expert_compact_tiles`** | `qw_moe_compact_fp.metalh:1-160`, `qw_moe_compact_shvq.metal:1-60`, `QWGemmMoE+CompactQWP.swift:86-210`: Active-bucket compact MoE for `T <= 16` (`32-row/TG`, `4 rows/simdgroup`) over `activeExperts`/`expertOff`/`sortedTok`, **fusing `gate + up + softcap SwiGLU` into 1 kernel** before `down` (`0` empty-expert TGs). *(Also ships lossy `qwg_ink2_router_union_prune` MoE-Spec in `qw_ink2_moe.metal:156`.)* | **PARTIAL (`MMVQ` batch=8 YES, FUSED `gate_up+SITU` & ACTIVE COMPACTION NO!):** Fix 3 raised `mmvq_mmid_max_batch_cdna` `5 -> 8` so Inkling-2 DSpark `n=8` stays off padded `J=16` MMQ, and Fix 2 fused standalone `SITU` (`k_ink2_situ`). **Still missing:** `C27-r3` splits `gate_up -> HBM -> k_ink2_situ -> HBM -> quantize_q8_1 -> down` (3–4 launches/visit) AND lacks active-expert weight-sharing compaction across tokens at `T=2..16`. | **#2 HIGHEST WIN:** (a) **Fuse `gate_up + SITU` (+ direct `Q8_1` quant!)** into `mul_mat_vec_q_moe` / `MMQ` epilogue -> kills `48` `k_ink2_situ` + `48` `quantize_q8_1` launches AND cuts intermediate HBM traffic `3.76×` vs FP32! (b) Active-expert compaction for `T=2..16` (DSpark `n=8` & `np4`) shares weight reads across tokens routed to the same expert! *(Decline lossy `router_union_prune` for KLD-gated serving.)* | **HUGE WIN for `DS41F` & `Inkling-2` Spec-Verify / `np4`:** Active-expert deduplication + fused `gate_up+SITU` in L1d directly attacks the `~5×` active-expert DDR5 read amplification that caused pure-CPU 96T `DS41F` DSpark to stop on futility (`#35a` checkpoint)! |
| **3** | **`expert_bf16_io`** | `qw_moe_f32_common.metalh:18-35,517`: `writeOutBF16 = (p.hasOut16 & 16u) != 0u` using IEEE-754 RNE `qwg_moe_f32_to_bf16`, halving MoE intermediate buffer bandwidth (`2 B` vs `4 B`). | **NOT IMPLEMENTED:** All `ggml` MoE intermediates (`gate_up`, `SITU`, `down_exps`, `MOE_WEIGHTED_REDUCTION`) stay **FP32 (`4 B/elem`)**. *(Fix 1 `bf80f9c98` added complementary `q8_1` input caching across `gate`/`up`.)* | **SUBSUMED BY `Q8_1` EPILOGUE / MODERATE FOR `down->combine`:** Writing `Q8_1` (`1.0625 B/elem`) directly from fused `gate_up+SITU` beats BF16 (`2 B/elem`) by `1.88×` and kills `quantize_q8_1`; BF16/FP16 `down_exps` output still halves `down -> weighted_reduce` HBM traffic. | **NATIVE ON ZEN 5 (`AVX512-BF16`):** `vcvtneps2bf16` or direct `SITU -> Q8_0/Q8_K` inside L1d keeps MoE intermediates 100% within each core's `48 KiB` L1d. |
| **4** | **`fuse_qkvr_prep`** | `qw_ink2_sconv_qkvr.metal:114-230` (`qwg_ink2_qkvr_sconv_static_fused`): **1 launch/layer** executes `Q`/`R` scale + L2 clip + $\tau$, `K`/`V` static K=4 SConv + ring state update + verify tap, `K` clip + `V` RMSNorm, and **direct `f16`/`int8`/`int4` KV cache write**. | **~65% ALREADY IN `C27-r3`:** Fix 2 (`190fa0aeb`, `inkling2-fuse.cu:61-116, 288-395`) already lands `k_ink2_clip`, `R`-clip inside `k_ink2_rel_bias_fa_mask`, and `k_ink2_conv_k4_head_post` (static + dynamic K=4 conv + rollback + K-clip/V-norm + `F16`/`F32` `SET_ROWS`). **Remaining gap:** `Q`, `K`, and `V` are still **3 separate launches/visit** (`144` vs `48`/tok) and `k_ink2_conv_k4_head_post` does **not** directly quantize `Q8_0`/`Q4_0` KV! | **CLEAN LOW-RISK WIN (`-96` launches/tok + direct `Q8_0` KV write):** Launch `Q` clip+$\tau$, `K` conv+clip+KV-write, and `V` conv+norm+KV-write in 1 wave64 grid (`nH + 2*nKV` WGs, zero cross-head sync), adding direct 32-lane `__shfl_xor` `Q8_0` block quant inside `k_ink2_conv_k4_head_post`! | **CLEAN BARRIER WIN:** Collapses `144 -> 48` threadpool barriers/tok across 48 visits on 96-core EPYC (`batch=1` barrier latency dominates tiny `hd=64/128` ops). |
| **5** | **`relative_inline_bias` / `relative_idx`** | `qw_ink2_attn.metal:200-245` (`qwg_ink2_gqa_attn`): Inside the KV attention loop, computes `dist = qPos - j`; if `dist < p.relExtent`, evaluates `dot(r[h], relProj[:, dist])` inline via `simd_sum` (`0` work for `dist >= relExtent`), initializes `(m, l)` with `sinkBF16`, and fuses post-attention `* sigmoid(gateBF16)`. **Zero materialized mask tensor!** | **NOT IN FA KERNEL (`C27-r3` STILL MATERIALIZES FULL `fa_mask`!):** Fix 2's `k_ink2_rel_bias_fa_mask` (`inkling2-fuse.cu:124-193`) fused the 9-op mask builder into 1 launch, **but STILL writes and re-reads the full `[n_kv, n_head, T]` F16 `fa_mask` buffer on every single visit!** At `32K` (`n_head=32, T=8` DSpark verify), that is `16 MiB` write + `16 MiB` read **per visit** (`× 48 visits = 1.54 GiB`/verify step!). | **#1 HIGHEST LONG-CONTEXT WIN (`>= 8K–128K`):** Computing `dot(r[h], rel_bias[d])` inline inside `fattn-vec` / `fattn-gqa-verify` (`s_r[nr]` in LDS/VGPRs; `dist >= relExtent` skipped!) **kills `48` mask launches + `1.54 GiB`/verify F16 mask HBM traffic at 32K**, plus fusing `sink` init & `* sigmoid(gate)` removes `48` more elementwise passes! | **MASSIVE LONG-CONTEXT WIN:** Eliminating `16 MiB`/visit materialized `fa_mask` keeps Inkling-2 attention working sets inside Zen 5 L2/L3 instead of thrashing DDR5-5600! |
| **6** | **`fuse_merge_norm`** | `qw_ink2_loop_conv.metal:581-740` (`qwg_ink2_attn_res_ctrl_norm`): Fuses Block AttnRes (`mix`) + RMSNorm + cross-pass controller pair-pack (`[RMSNorm(x), RMSNorm(msg)] -> BF16`) with all vectors (`blkReg`, `partReg`, `arReg`, `msgReg`) kept in registers (`H <= 4096`). | **~80% ALREADY IN `C27-r3`:** Fix 2 already lands `k_ink2_mix` (+ optional `1x`/`3x` norm), `k_ink2_ctrl_down`/`k_ink2_ctrl_apply` (`3X` batched), and `k_ink2_rms_norm_3x`. **Remaining gap:** On the **26+ looped visits (`[6..18]×3`)** where `mix()` feeds `control()` (`inkling2.cpp:366-381,545-547`), `C27-r3` runs `k_ink2_mix -> HBM -> k_ink2_ctrl_down` (recomputing `RMSNorm(mixed)`!) and `k_ink2_ctrl_apply -> HBM -> k_ink2_rms_norm_3x`. | **CLEAN SURGICAL WIN (`-52+` launches/tok):** Folding `k_ink2_mix` into `k_ink2_ctrl_down` (keeping `mixed` in VGPRs; `<= 48 VGPRs` at `H <= 4096`, `256` threads = 16 floats/lane -> 4–8 w/s!) and folding `rms_norm_3x` into `k_ink2_ctrl_apply` eliminates 2 launches + 3 HBM round-trips per controlled visit. | **L1D-RESIDENT FUSION:** At `H <= 4096` FP32 (`16 KiB`/vec), `mixed + msg + out` (`48 KiB`) fits 100% inside a single Zen 5 core's `48 KiB` L1d and eliminates `~78+` threadpool barriers/tok! |

```text
<<<SOURCE-QUARANTINE: https://raw.githubusercontent.com/qwegnai/qwegn/e7910b5ab503ac6504261201fffd9dfa3cdcce21/Sources/QWMetal/inkling2/qw_ink2_attn.metal>>>
const uint dist = qPos - j;
if (dist < p.relExtent) {
    float rb = (lane < p.dRel) ? rLane * float(relProj[size_t(lane) * p.relExtent + dist]) : 0.0f;
    score += simd_sum(rb);
}
<<<END-SOURCE-QUARANTINE>>>
```

### 3.2 Additional Architectural Signals Observed in `qwegn` (`@e7910b5ab503`)

- **Two-Tier Latent Sparse Attention (`.qwcache`, `docs/lsa-codebase-memory-whitepaper.md`):** Combines `Ward-512` (`arXiv:2610.42147`, already in index) with **capacity-balanced spherical `e-means` (`arXiv:2611.09501`, NOT YET IN INDEX!)**, `SHVQ{2,3,4}` spherical Hadamard codebooks, **Variational MTP (`arXiv:2610.26693`)**, and **Expert-Byte Adaptive Speculative Depth (`arXiv:2610.34440`)** — all three un-ingested papers are surfaced cleanly for Sweep 3 below.
- **Reduction-tree governance (`ADR-023`, `specs/04-hal-memory-and-metal-ceilings.md:40`):** Explicitly separates cross-split FP32 reduction-order tie-breaks from correctness bugs via `0-ULP` `T=1 == T=2..16` batch parity and `100%` `d=0 == dspark == dflash2` speculative self-consistency — directly matching our `C27` KLD + greedy-parity governance.

---

## 4. `intake-3248` — MatX Research: Future Leakage in Block-Quantized Attention

- **URL:** `https://matx.com/research/leaky_quantization` (`expanded_from: intake-3233`, published `2026-01-09`)
- **Authors:** Akshay Mishra, Reiner Pope, Sanjit Neelam, Daniel Heinlein, Vaclav Cvicek, Zaal Vasania, James Hill-Khurana (MatX).
- **Read Depth:** FULL (`matx_leaky_quantization.html`, `74,360 B`, verified SHA-256 `aa1dce175379`).

### 4.1 Exact Mathematical Failure Mode, Covert Underflow Channel & 1B C4 Proof

In block-quantized GEMM $A \times B$ with microscaling block size $k=32$, rows of $A$ and columns of $B$ share a per-block scale $s = f(x_0, \dots, x_{k-1})$ with $q_i = \text{round}(x_i / s)$ and $x_i \approx q_i \cdot s$:
1. **$Q \times K^\top$:** Blocked along **`head_dim`** -> strictly single-token -> **causal**.
2. **$P \times V$:** Blocked along **token positions**. Blocking $P$ is safe because the causal mask sets $P[i, j] = 0$ for all $j > i$. Blocking $V$ across $k$ consecutive tokens creates a strict block-index partition for query $i$ (`b_i = floor(i / k)`) and value $j$ (`b_j = floor(j / k)`):
   - **$b_i > b_j$ (past blocks):** Every position in $b_j$ strictly precedes block $b_i$ -> **zero leakage**.
   - **$b_i < b_j$ (future blocks):** Causal mask zeroes $P[i, j]$ -> **zero leakage**.
   - **$b_i = b_j$ (block-diagonal tile):** Query $i$ attends to $j \le i$, but $s$ (and therefore $q_j$) depends on ALL $k$ positions in block $b_i$, **including future tokens $> i$**!
3. **Why MXFP4 Leakage Is Dramatically More Severe Than MXFP8 (`PROJECTION`):**
   - In autoregressive decode, trailing slots are zero-padded so maxabs scale $s$ is unchanged; in parallel prefill, a future outlier inflates $s$ and forces earlier small values in the same block to **underflow to zero** — creating a covert channel the model actively learns to exploit during training!
   - Crucially, **MXFP4 E2M1** has positive representable values `{0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0}` — a dynamic range of only **`12×`** (vs. MXFP8 E4M3's `[2^-9, 448]` = **`229,376×`**!). A future token merely `12×` larger than an earlier value in the same 32-token block immediately obliterates the earlier value to `0.0` (`~19,000×` narrower dynamic-range margin than MXFP8!).
4. **MatX Unquantized-Diagonal Remedy & 1B C4 Validation (CLAIMED):**
   - **Remedy:** Multiply the $i$-th block-diagonal tile of $P$ and the $i$-th block of $V$ **unquantized**, while keeping block-quantized MXFP4 GEMM everywhere else (forward AND attention gradient).
   - **1B C4 Validation** (`8L`, `d_model=2048`, `d_head=128`, `d_ff=16384`, `16H`, `ctx=1024`, maxabs calibration, RTN forward / SR backward):
     - **Leaky:** Gradient norms spiked rapidly, parallel heldout loss dropped deceptively to **`2.56`**, but autoregressive 1-tok-at-a-time heldout loss degraded to **`2.66` (`+0.10` nats gap — worse than Fixed!)**.
     - **Fixed:** **`2.64` parallel / `2.64` autoregressive (`0.00` gap)**, stable grad norms.

```text
<<<SOURCE-QUARANTINE: https://matx.com/research/leaky_quantization>>>
So we can prevent future leakage by using unquantized P and V when multiplying the i-th tile of P with the i-th block of V, while using block quantized matrix multiplications everywhere else.
...
Model | Parallel | Autoregressive | Gap
Leaky | 2.56     | 2.66           | +0.10
Fixed | 2.64     | 2.64           | 0.00
...
Padding a block with zeros (like we do in autoregressive mode) won't change the selected scale. But adding outliers to the end (which can happen in parallel mode) makes the scale larger. Larger scales can cause earlier values to underflow.
<<<END-SOURCE-QUARANTINE>>>
```

### 4.2 Sharp Bit-Width Boundary vs. Sarvam AI (`intake-3233`) & Mapping to `INF-80` on MI210 & Zen 5

Comparing MatX (`intake-3248`) against Sarvam AI (`intake-3233`, `arXiv:2611.36044v1`) yields a **binding architectural rule** for our `INF-80` EXL3 / low-bit KV roadmap (`handoffs/active/quantization-and-low-bit.md`):

| Quantization Target / Bit-Width | Structural Status Today (`C27-r3` `dc7f6eb49`) | Safe Remedy if Token-Axis Blocking Is Used | MI210 (`gfx90a`) & EPYC 9655 (`Zen 5`) Cost |
|---|---|---|---|
| **EXL3 / GGUF Weights (`EXL3-LB1`, `Q4_K`, `IQ4_XS`, `MXFP4`)** | **100% Immune** (static weight matrices do not span token positions). | N/A | Zero overhead. |
| **Current `llama.cpp` `-fa on` KV (`Q8_0`, `Q4_0`, `IQ4_NL`)** | **100% Immune** (`v_trans=false` at `llama-model.cpp:2456`, `llama-kv-cache.cpp:1489-1496` -> 32-elem blocks run strictly along `head_dim`, per-token scales). | Default scale-orientation rule: **keep head-dim-local blocking** whenever feasible. | Zero overhead. |
| **Future `<=4`-bit Token-Axis KV (`MXFP4`, per-channel `Q4`, `EXL3-KV`, transposed-V)** | **HIGH LEAKAGE RISK** (E2M1 `12×` range triggers catastrophic underflow; Sarvam's $R_{i,j}=256 p_{i,j} s_j^V$ P-scale folding **fails** because 4-bit E2M1 cannot encode wide per-token $s_j^V$ ratios inside $P$!). | **MANDATE MatX Unquantized FP16/BF16 Diagonal Tile (`b_i == b_j`)** for all `<=4`-bit token-axis V blocks! | At `N >= 4K`, one 32-token diagonal tile is **`<= 0.78%`** of attention FLOPs (`0.10%` at 32K) on both `gfx90a` MFMA and Zen 5 AVX-512 — negligible inference cost! |
| **Future `>=8`-bit Token-Axis KV (`INT8` `gfx90a` MFMA `i8` / Zen 5 `vpdpbusd`)** | At risk if cross-token scales span causal boundary. | Either **MatX FP16 diagonal tile** OR **Sarvam token-local scale-folding into `INT8`/`u8` $R_{i,j}$** (`intake-3233`). | Zero F16 shadow buffer; exact prefix invariance. |

**Actionable `INF-80` Gate Addition (Test C, pairing with `intake-3233`'s Tests A+B):**
Before any new low-bit KV quant format, EXL3-KV, compressed-KV, or speculative-verify KV path (`DFlash2`/`DSpark` multi-token verify = parallel prefill against autoregressive KV!) promotes in `INF-80`:
1. **Test A (`intake-3233`):** Fixed-shape $2^{10}$ suffix-V scaling at coprime cuts $c_b = 32b + ((7b+1)\bmod 32)$ -> **`0` changed prefix logits**.
2. **Test B (`intake-3233`):** Full-vs-prefix top-1 flip rate `<= 1.5×` F16 baseline and mean KL `<= 4×` F16 baseline.
3. **Test C (MatX, `intake-3248`):** Heldout **Parallel-Prefill NLL vs. Token-by-Token Autoregressive NLL gap** over 16 sequences (`1K–4K`): require **`|NLL_parallel - NLL_ar| <= 1e-4` nats** — directly catching parallel/decode skew before it silently breaks `C27` KLD or speculative acceptance!

---

## 5. `intake-3249` — `IST-DASLab/keep-engine`: Empty-Repo Catch & Standalone Zero-KLD $r_p T$ Extraction for `INF-77`

- **URL:** `https://github.com/IST-DASLab/keep-engine` (`expanded_from: intake-3236`)
- **Audit Timestamp:** `2026-12-01T09:20Z` (verified via `git clone --depth 1`, `git ls-remote`, live HTML fetch, and GitHub REST API `/repos`, `/branches`, `/contents`, `/events`, `/issues`, `/pulls`, `/releases`).

### 5.1 Forensic Proof: `IST-DASLab/keep-engine` Is Completely Empty (Overturn of Paper Code-Availability Claim)

Despite `arXiv:2611.36547v1` Abstract asserting *"Code is available at https://github.com/IST-DASLab/keep-engine"*, live inspection on `2026-12-01` proves the repository is an **empty placeholder**:
- **GitHub HTML (`sha256:9053d9193cb6`):** Renders `"This repository is empty."`
- **GitHub REST API `/repos/IST-DASLab/keep-engine` (`sha256:39c44e468a43`):** `id: 1471966876`, `created_at: "2026-11-25T15:16:11Z"`, `updated_at: "2026-11-28T14:36:02Z"`, `pushed_at: "2026-11-25T15:16:12Z"`, **`size: 0`**, `stargazers_count: 0`, `forks_count: 0`, `language: null`, `license: null`.
- **`/branches`:** `[]` · **`/contents` (`sha256:aea8d0232e52`):** HTTP `404` `{"message": "This repository is empty."}` · **`git ls-remote`:** `0` refs · **`/issues`, `/pulls`, `/releases`, `/tags`:** all `[]`.
- **`/events` (`sha256:ff87d0a906a8`):** Single event `PublicEvent` (`id: 21581172564`) by `mkleinegger` (first author Maximilian Kleinegger).
- **Author Personal Account Cross-Check:** Querying `api.github.com/users/mkleinegger/repos` surfaced `https://github.com/mkleinegger/dynamic-expert-sparsification` (fork of `FlashML-org/FreeToken`, `updated_at: 2026-11-30T23:22:47Z`). Comparing against upstream via `api.github.com/repos/FlashML-org/FreeToken/compare/main...mkleinegger:dynamic-expert-sparsification:main` returns **`status: "identical", ahead_by: 0, behind_by: 0`** (`1bfb1a9e48f7`). **Zero KEEP commits exist anywhere publicly on GitHub as of 2026-12-01.**
- **Result:** Exact ridge $\lambda$ (also omitted across `arXiv:2611.36547v1` §4.1 & Appendix C.2!), calibration prompt scripts, FTW partial `O_DIRECT` disk ring, and the single-Triton-kernel placement planner **cannot be audited yet** (`verdict: worth_investigating`, `integration_disposition: monitor`, `credibility_score: 2`).

```text
<<<SOURCE-QUARANTINE: https://api.github.com/repos/IST-DASLab/keep-engine/contents & /repos/IST-DASLab/keep-engine>>>
{ "message": "This repository is empty.", "documentation_url": "https://docs.github.com/v3/repos/contents/#get-contents", "status": "404" }
...
"size": 0, "stargazers_count": 0, "watchers_count": 0, "language": null, ... "forks_count": 0
<<<END-SOURCE-QUARANTINE>>>
```

### 5.2 Local `INF-77` Audit: Standalone Zero-KLD $r_p T$ Warm-Pinning Oracle Inside `b04c41f30` `src/llama-moe-cache.{h,cpp}` (100% Unblocked!)

Crucially, `IST-DASLab/keep-engine` being empty **does NOT block `INF-77` (`C24-MOE-CACHE-CPUSHARE-SMOKE`)** from testing KEEP's one zero-KLD insight — because we neither want nor need FreeToken, FTW disk banks, or lossy router masking! Auditing our own landed `b04c41f30` (`src/llama-moe-cache.{h,cpp}`) proves EVERY building block is ALREADY in place:

1. **Calibration Data Collection (`0` New Instrumentation Required):**
   - `llama-moe-cache.cpp:640-700` (`write_trace_header` / `write_trace`) **already writes binary `MCT1` traces** containing exact per-layer `(il, n_used, ids[n_ids])` at every call!
   - Recording `MCT1` over `500–3,584` prompts gives exact prefill routing frequency $r_{p,\ell} \in \mathbb{R}^{1 \times K}$ AND decode routing frequency $d_{p,\ell} \in \mathbb{R}^{1 \times K}$ (optimizing hit-rate directly on $\sqrt{d_{p,\ell}}$ needs zero REAP weight-norm hooks!).
2. **Closed-Form Offline Ridge $\lambda$ via GCV (`<1 s` Total on EPYC 9655 CPU!):**
   - For each layer $\ell$, compute $G = R_\ell^\top R_\ell \in \mathbb{R}^{K \times K}$ ($K=384$ on `DS41F`, $K=512$ on `Q38FN`). One symmetric eigendecomposition $G = Q \Sigma Q^\top$ solves $T_\ell(\lambda) = Q (\Sigma + \lambda I)^{-1} Q^\top R_\ell^\top \sqrt{D_\ell}$ across an entire logarithmic grid $\lambda \in [10^{-4}, 10^2]$ in **`<15 ms`/layer on EPYC 9655** (`<0.8 s` across all 48 layers!) via exact Leave-One-Out / Generalized Cross-Validation — completely eliminating the undisclosed-$\lambda$ gap!
   - Artifact footprint (FP16): **`11.8 MiB`** (`DS41F`: $40 \times 384^2 \times 2\text{ B}$) / **`25.2 MiB`** (`Q38FN`: $48 \times 512^2 \times 2\text{ B}$).
3. **Exact Zero-KLD Hook in `llama_moe_cache` (`llama-moe-cache.cpp:25-235, 770-860`):**
   - In `llama_moe_cache::impl::copy()`, host already receives `ids` per layer. During prefill (`n_tokens > 1`), accumulate $r_{p,\ell}[e] \mathrel{+}= 1 / (k \cdot |p|)$.
   - At end of prefill, compute $\hat{y}_\ell = r_{p,\ell} T_\ell$ on host (**`147K–262K` FMAs/layer -> `<10 µs`/layer on Zen 5 AVX-512**, `<0.5 ms` total across all layers!).
   - **Zero-KLD, Zero-Stall Integration (`ClassLRU` `crf`-Seeding WITHOUT Router Masking):**
     - `moe_cache_lru::plan()` (`llama-moe-cache.cpp:195-235`) ranks miss admission under `--moe-cache-cpu-share` by **`crf[make_key(il, e)]`**: the lowest-CRF misses stay on CPU, while high-CRF misses get uploaded and promoted into high LRU classes (`class = floor(log2(crf))`, `half_life = 128.0` tokens).
     - Seeding `crf[il, e] = max(crf[il, e], alpha * max(0, y_hat[e]))` after prefill **costs `0.00 s` of blocking PCIe transfer** (unlike bulk pre-warm, which costs `1.43–1.61 s` over `24 GB/s` PCIe Gen4 for `32–36 GiB`!) and immediately lets `ClassLRU` admit predicted hot decode experts on their *first* miss while routing cold misses straight to Zen 5 DDR5-5600 via `--moe-cache-cpu-share`!
     - Because **zero router masking** occurs, output is **100% lossless (`0.0000` KLD, `0` greedy diffs, full `np>=4` safety)**!
4. **Dual-Hardware Reality Check (`MI210 24 GB/s PCIe` vs. `EPYC 9655 539 GB/s E22 DDR5`):**
   - **MI210 + EPYC Hybrid (`INF-77`):** Our `#36` `b04c41f30` benchmark already showed static `-ncmoe` beats dynamic PCIe caching on short contexts (`Q38FN` `44.85 vs 28.48 t/s`, `#35g` `59.23 t/s`; `DS41F` `12.78 vs 9.32 t/s`, `#35g` `25.62 t/s`). Therefore, gate the `~120-LOC` `crf`-seeding prototype strictly on whether `C24-MOE-CACHE-CPUSHARE-SMOKE` keeps `llama-moe-cache` alive for long-generation (`>= 1K–8K` tok) partial-fit workloads with high `--moe-cache-cpu-share` (`0.85–0.95`); **never** block prefill-to-decode transition on a `1.5 s` bulk PCIe upload!
   - **EPYC 9655 Pure-CPU (`1.13 TB` DDR5-5600):** **Decline completely** — zero models spill to disk, and masking or pinning experts in RAM cannot fit `67–269 GiB` of routed experts inside Zen 5's `384 MiB` L3 cache (`~0%` CPU speedup).

---

## 6. Consolidated Derived Actionables Ledger (Sweep 2A)

| # | Source | Owner Handoff | Posture | Action |
|---:|---|---|---|---|
| 1 | `intake-3246` | `rocm-kernel-authoring.md` | `smoke-test-candidate` | Implement zero-extra-LDS synchronous (`nstages==0`) global->VGPR->LDS `Q8_0`/`Q4_0` fused KV tile dequant inside `C27-r3` `fattn-mma-f16.cuh` for MI210 `gfx90a` (reusing `gv7_deq4` `__builtin_amdgcn_perm` `0x6400+1152.0`), targeting `GGML_CUDA_FA_CDNA_D512_MMA` (`Gemma-4` global & `DS41F` MLA) and `D=128/256` multi-query; pair with `occ_kernel` stream-K parity + `GGML_CUDA_FATTN_MMA_FUSED=2`. |
| 2 | `intake-3246` | `kv-cache-program.md` | `decline` | Decline verbatim PR `#31802` `cp.async` + LDS `stage` port (`0%` active on HIP, overflows `64 KiB` `gfx90a` LDS at `D=512, ncols=16`) and decline Zen 5 CPU FA rewrite (`ops.cpp:9996` already streams quantized KV via `vec_dot`). |
| 3 | `intake-3247` | `rocm-kernel-authoring.md` | `smoke-test-candidate` | Add inline banded relative-bias (`dist < relExtent`, `s_r[nr]` in LDS/VGPRs) + sink init + post-attention sigmoid output gate inside `C27-r3` `fattn-vec` / `fattn-gqa-verify` for Inkling-2-Mini (eliminating `48` `k_ink2_rel_bias_fa_mask` launches + `1.54 GiB`/verify F16 mask HBM traffic at 32K). |
| 4 | `intake-3247` | `rocm-kernel-authoring.md` | `smoke-test-candidate` | Fuse `gate_up + SITU + direct Q8_1` activation quantization epilogue inside `mul_mat_vec_q_moe` / `MMQ` (`-48` `k_ink2_situ`, `-48` `quantize_q8_1`, `3.76×` less intermediate HBM traffic), and prototype active-expert bucket compaction for `T=2..16` DSpark/`np4` verify on both MI210 and Zen 5 CPU. |
| 5 | `intake-3247` | `rocm-kernel-authoring.md` | `smoke-test-candidate` | Benchmark `1 KiB` `MXFP4` byte-pair LDS LUT and `512 B` `F8_E4M3` LDS LUT in `gfx90a` `MMVQ`/`MMQ` (keep VBMI `vpermb` on Zen 5); merge `C27-r3` `Q+K+V` prep with direct `Q8_0` KV write (`-96` launches/tok) and fuse `mix->ctrl_down` + `ctrl_apply->rms_norm_3x` on looped visits (`-52+` launches/tok). |
| 6 | `intake-3248` | `quantization-and-low-bit.md` | `smoke-test-candidate` | Add MatX's Parallel-Prefill vs. Token-by-Token Autoregressive NLL gap test (`|NLL_par - NLL_ar| <= 1e-4`, Test C alongside `intake-3233`'s Tests A+B) to `INF-80` KV-quant KLD gates, and codify head-dim-local V default / mandatory MatX FP16/BF16 diagonal tile for any `<=4`-bit token-axis V kernel on MI210 or Zen 5. |
| 7 | `intake-3249` | `deepseek-v41-flash-evaluation.md` | `monitor` | Record `IST-DASLab/keep-engine` as EMPTY placeholder (`2026-12-01`, `size=0`, `0` commits); passively monitor `IST-DASLab/keep-engine` and `mkleinegger/dynamic-expert-sparsification` for future code release. |
| 8 | `intake-3249` | `deepseek-v41-flash-evaluation.md` | `smoke-test-candidate` | Conditional on `C24-MOE-CACHE-CPUSHARE-SMOKE` retaining `llama-moe-cache`: prototype standalone `~120-LOC` zero-KLD $r_p T$ `ClassLRU` `crf`-seeder in `src/llama-moe-cache.cpp` + `60-LOC` Python GCV ridge solver over existing `MCT1` traces (zero router masking, `0.00 s` PCIe pre-warm stall) for long-gen (`>1K` tok) high-`cpu-share` hybrid runs. |

---

## 7. Sweep-3 (Wave 3) Surfaced Sources (Directly Observed in These 4 Sources Only)

| URL | Title | Bears On | Recommendation | Rationale / What It Settles |
|---|---|---|---|---|
| `https://github.com/ggml-org/llama.cpp/pull/31234` | `HIP: use q4_0 and q8_0 K/V in the tile kernel on RDNA4` (open) | `intake-3246` | **`ingest-and-dive`** | Directly cited by `am17an` on PR `#31802`; open HIP-native `Q4_0`/`Q8_0` KV FA PR (not in index) — settles non-`cp.async` AMD tile-kernel dequant layout and `gfx90a` portability. |
| `https://arxiv.org/abs/2611.09501` | *e-means: Capacity-Balanced Spherical Clustering and Vector Quantization for Long-Context Attention and MoE Compression* | `intake-3247` | **`ingest-and-dive`** | Directly cited in `qwegn` whitepaper §2.6/Refs (not in index); underpins `SHVQ{2,3,4}` MoE codebooks (`INF-80`) and `1M`-token coarse pool indexing. |
| `https://arxiv.org/abs/2610.34440` | *Expert-Byte Adaptive Speculative Depth for Mixture-of-Experts Language Models* | `intake-3247` | **`ingest-and-dive`** | Directly cited in `qwegn` whitepaper §3.2/§3.4 (not in index); byte-budget adaptive draft depth controller for `Qwen3.6-35B-A3B` & `Q38FN` (`INF-50` complement to AngelSpec D-cut). |
| `https://arxiv.org/abs/2610.26693` | *Variational Multi-Token Prediction for Lossless Speculative Decoding in Hybrid Language Models* | `intake-3247` | **`ingest-and-dive`** | Directly cited in `qwegn` whitepaper §3.4/§3.5 (not in index); lossless variational MTP verification cascade for hybrid models (`INF-50`). |
| `https://github.com/ggml-org/llama.cpp/pull/29846` | Prior upstream inline quantized KV dequant in FA PR (declined) | `intake-3246` | `decline` | Superseded by PR `#31802`; provenance only. |
| `https://arxiv.org/abs/2610.21375` | *Memorilla: Externalized Episodic Memory Adapters for Long-Horizon Language Agents* | `intake-3247` | `decline` | Requires expensive per-model training and loses verbatim syntax (`qwegn` whitepaper §1); lower priority than training-free LSA/KV methods. |
| `https://github.com/mkleinegger/dynamic-expert-sparsification` | `mkleinegger/dynamic-expert-sparsification` (First Author's FreeToken Fork) | `intake-3249` | `decline` *(monitor)* | Currently `0` commits ahead of `FlashML-org/FreeToken@1bfb1a9e48f7`; do not spend a Wave-3 dive slot until KEEP commits appear. |

*(Note: `intake-3248` `matx.com/research/leaky_quantization` contains zero external paper/repository links, so it surfaces `0` sources.)*
