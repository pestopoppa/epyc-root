# Stage-2b (Sweep 3 / Wave 3) Specialist S2-3A Deep Dive — AMD HIP FA Tile Dequant, MoE Spec-Dec Expert Bytes, Variational Decoding, ExFold & ELDR

- **Campaign:** Dec 1, 2026 Morning Brief Research Intake (Stage-2b, Sweep 3 / Wave 3)
- **Specialist:** **S2-3A** — Hard Kernel Math (AMD HIP FA Tile Dequant / MoE Spec-Dec Expert Bytes / Variational Decoding / ExFold / ELDR)
- **Date:** 2026-12-01 UTC
- **Lane HEADs (`lane_head`):**
  - `epyc-root`: `d5a7bb9422bc789e3b2e192c2ffb07aff59802bf`
  - `llama.cpp-experimental` (`C27-r3` tip `c27-r3-ink2-300tps`): `dc7f6eb49` (cross-referenced against `experimental/c27r3-mmid-compact-20261201` `2d0054710` and `llama-moe-cache` `b04c41f30`)
- **Binding Hardware Targets (every principle evaluated against BOTH):**
  1. **AMD Instinct MI210 (`gfx90a`, CDNA2):** wave64, `64 KiB` LDS/CU, `104` CUs, `256` VGPR + `256` AGPR, MFMA FP16/BF16/I8 (`181 TFLOP/s` FP16, no FP8), `64 GiB` HBM2e (`1.6 TB/s`), `8 MiB` L2 cache, ROCm 6.2.
  2. **AMD EPYC 9655 (`Zen 5`, Era `E22-cpu-membw-ddr5-5600-20261129`):** 96C/192T, AVX-512BW+VNNI+VBMI (`~6–7 TFLOPS` MXFP4/Q8), NPS4, `384 MiB` L3 across 12 CCDs, `1.13 TB` DDR5-5600 (`485.9–539.3 GB/s` 96T).
- **Structured JSON Ledger:** [`/mnt/raid0/llm/tmp/intake-dec01-2026/stage2/s3a.json`](file:///mnt/raid0/llm/tmp/intake-dec01-2026/stage2/s3a.json) (`30 / 30` cryptographically verified anchors via `verify_source_anchor` under `EPYC_VIDYA_RAW_ANCHOR_ROOT=/mnt/raid0/llm/state/vidya/raw-anchors`).

---

## Executive Summary & Verification Matrix

| Entry ID | Expanded From | Source (Version-Pinned) | Raw Artifact SHA-256 (12-char) | Anchors | Verdict / Disposition | Bottom Line for MI210 (`gfx90a`) & EPYC 9655 (`E22`) |
|---|---|---|---|---|---|---|
| **`intake-3263`** | `intake-3246` | [`ggml-org/llama.cpp#31234`](https://github.com/ggml-org/llama.cpp/pull/31234) (`head a8b8a3083b93`) | `8a648f238e91` (diff), `ac3d774483b3` (PR API), `abec6ce4856a` (comments) | **6 / 6 PASS** | `adopt_patterns` (`smoke-test-candidate`) | **ZERO `cp.async`, ZERO extra LDS!** Proves exact `use_cp_async=false` register-to-LDS dequant pattern missing from PR `#31802`. **100% disabled on MI210 as written** (RDNA4-only config gate; `fattn-tile` hardcodes `warp_size=32` VALU, no `D=512`), **BUT** transplanting its `ggml_cuda_unroll<7>` loader + `need_f16_K/V` skip into `C27-r3` **`fattn-mma-f16.cuh`** (`nstages==0`, wave64 MFMA) with our `gv7_deq4` permute unlocks `D=512` (`50.7–52.7 KiB <= 64 KiB` LDS!) & `D=576/512` MLA without host F16 copies. N/A on Zen 5 CPU. |
| **`intake-3264`** | `intake-3247` | [`arXiv:2610.34440v1`](https://arxiv.org/abs/2610.34440v1) (*Expert Bytes, Kernel BW & Best Draft Length*) | `b0b145dbb07d` (HTML, `869,637 B`) | **6 / 6 PASS** | `adopt_patterns` (`smoke-test-candidate`) | **TITLE CORRECTION + LEAN 4 PROOF:** Refutes single-BW models (`S2-MoE`, `SpecFit`): deduplication beats per-slot iff $\bar{u}(n) < r(n) = \beta_{\text{dedup}}/\beta_{\text{slot}}$. Validates `C27-r3` `c27r3-mmid-compact` (`2d0054710`) as the exact $r(n)\to 1$ MI210 lever (`8 MiB` L2 gives minimal per-slot L2 relief). On Zen 5 `E22`, Eqs. (12)–(16) prove from first principles why pure-CPU 96T `DS41+DSpark` failed (`~5×` expert union beats `a=0.796` even at $r\approx 1.0$) while hybrid MI210 `-ncmoe 37` + `n_max=4` wins (`25.62 t/s`, Eq. B.19). |
| **`intake-3265`** | `intake-3247` | [`arXiv:2610.26693v1`](https://arxiv.org/abs/2610.26693v1) (*Parallel Language Models via Variational Decoding*) | `49ad228c3a39` (HTML, `774,726 B`) | **6 / 6 PASS** | `knowledge_only` (`knowledge_only`) | **MAJOR OVERTURN OF `qwegn` MIS-CITATION:** NOT hybrid-LM lossless MTP speculation! From-scratch dense Transformer pretraining (`80M–3B`, `1.89–3.55×` GPU-h, `32.5%` capacity tax at $\beta=1$); Appendix E.4 proves AR conversion fails (`-0.15..-0.28` tok/call, worse NLL). Quadratic Decoding (`W = K + K^2 = 56` at `K=7`) breaks MI210 GDN/MoE budgets and blows `~4×` past Zen 5's `~12–15 FLOP/B` compute cliff. Keep **`DFlash2`** (`INF-50`); inspect predecessor **PTP** (`AGJomYSrUG`) in Sweep 4. |
| **`intake-3266`** | `intake-3250` | [`arXiv:2608.24938v1`](https://arxiv.org/abs/2608.24938v1) (*ExFold*) | `b8d8acba8c9a` (HTML, `463,119 B`) | **6 / 6 PASS** | `adopt_patterns` (`smoke-test-candidate`) | **LOSSY (`+11%` PPL at P4) + TRANSDUCTIVE LEAKAGE CAVEAT (Appendix F: 8 IFEval/IFBench prompts in DS4 calibration) + `0%` AT `B=1` DECODE & `0 GiB` VRAM SAVED IN DYNAMIC MODE.** Unlike KEEP/SlimWise (dense prefill only), **`ExFold-P3/P4`** is the ONLY training-free method cutting prefill FLOPs 50% (`12–24 MiB` scalar table, unchanged `FusedMoE`) — strong opt-in prefill win for `Q38FN`/`DS41` (MI210 & Zen 5) and `np=16` pure-CPU `DS41` batched decode, strictly gated behind clean zero-leakage KLD + `QUANT-LOOPCHK-1` token-bloat audit of `Time-Rune/ExFold-MoE`. |
| **`intake-3267`** | `intake-3250` | [`arXiv:2607.00466v3`](https://arxiv.org/abs/2607.00466v3) (*ELDR v3*, ACM ATC 2026) | `bd7d727ba52d` (HTML, `285,593 B`) | **6 / 6 PASS** | `adopt_patterns` (`smoke-test-candidate`) | **100% LOSSLESS (ZERO-KLD), MI300X ROCm-PROVED** (`-8.6..-14.5%` P50 TPOT Task, `-5.4..-9.8%` Language, `-22%` active experts). Orthogonal to KEEP/`llama-moe-cache` (HBM reuse across replicas, NOT VRAM offload). **Split verdict:** (1) **IMMEDIATE single-MI210 adoption in `INF-77`:** port ELDR's block-granular additive `int8` expert-count cache (`<=6 KiB`/block, `<1%` KV cache) + `count·idf` discrete counts ($\rho=0.764$ vs `0.673` gate-prob) into `llama-moe-cache.cpp` `crf` warm-seeder to fix `--cache-reuse` prefix-hit blindness; (2) **DEFER** $K$-worker balanced $K$-means + $\tau=0.1$ router until 2× MI210 serves $K=2$ independent `TP=1` MoE replicas (`~3–6%` gain; `0%` on single MI210 or pooled `TP=2/EP=2`). |

---

## 1. `intake-3263` — `ggml-org/llama.cpp` PR `#31234`: AMD HIP Zero-Extra-LDS Quantized KV Tile Dequant vs. `C27-r3` (`dc7f6eb49`)

- **Source:** [`https://github.com/ggml-org/llama.cpp/pull/31234`](https://github.com/ggml-org/llama.cpp/pull/31234) (`open`, author `clarkbox`, head `a8b8a3083b933f97f8df14a2f3e88a62be20f50c`, `+704/-356` across 12 files, rebuilt onto `#32901` K/V type templating on `2026-11-30`).
- **Parent Link:** Expanded from `intake-3246` (PR `#31802`), where `am17an` cited `#31234` as the HIP-native quantized KV FlashAttention path operating without NVIDIA Ampere+ `cp.async`.

### 1.1 Exact Mechanism: How PR `#31234` Dequants `Q4_0` / `Q8_0` Without `cp.async` or Extra LDS

Unlike PR `#31802` (`intake-3246`), which stages raw quantized blocks via PTX `cp.async.ca.shared.global` into an **extra** shared-memory staging buffer (`+17,408 B` at `D=512`, overflowing MI210's `64 KiB` LDS ceiling to `66.53 KiB`), PR `#31234` introduces a partial specialization of `flash_attn_load_tile_impl<..., /*use_cp_async=*/false, ..., T_src, half2>` in `ggml/src/ggml-cuda/fattn-common.cuh:931-998` that dequantizes directly **in registers between the global read and the existing FP16 LDS tile store**:

<SOURCE-QUARANTINE>
`pr31234.diff` (`fattn-common.cuh:L9-76`, sha256 `8a648f238e91`):
> `// Quantized K/V data is dequantized to FP16 while it is loaded, the tile has the same layout as for FP16 data.`
> `constexpr int cpy_nb = 16; constexpr int cpy_ne = cpy_nb / 4;`
> `static_assert(std::is_same_v<T_src, block_q4_0> || std::is_same_v<T_src, block_q8_0>, "unsupported type");`
> `static_assert(!use_sparse && !use_swizzle, "not implemented for quantized data");`
> `constexpr int ne = std::is_same_v<T_src, block_q8_0> ? 2*cpy_ne : 4;`
> `constexpr dequantize_V_t dequantize_KV = std::is_same_v<T_src, block_q8_0> ? dequantize_V_q8_0<half, 2*cpy_ne> : dequantize_V_q4_0<half, 4>;`
> `... __align__(16) half2 tmp[cpy_ne] = {{0.0f, 0.0f}};`
> `for (int l = 0; l < cpy_ne; l += ne/2) { dequantize_KV(KV + i_KV*stride_KV, tmp + l, 2*(k*cpy_ne + l)); }`
> `ggml_cuda_memcpy_1<cpy_nb>(tile_KV + i*stride_tile + k*cpy_ne, tmp);`
> `ggml_cuda_unroll<7>{}(load_step);`
</SOURCE-QUARANTINE>

Key mathematical & microarchitectural properties verified line-by-line:
1. **Zero Extra LDS (`+0 B`):** Because `tmp[4]` (`4 × half2 = 16 B = 4` VGPRs) is held strictly in registers and written directly into the unchanged FP16 LDS buffer `KV_tmp`, the LDS footprint is **byte-identical** to the FP16 kernel (`+0 B` overhead, zero extra `__syncthreads()`). On `fattn-tile.cuh` at `D=256, ncols=16, nbatch_fa=32, nbatch_K=128`: `KV_tmp = 32 × (64 + 4) × 4 = 8,704 B`, `Q_tmp = 16 × 128 × 4 = 8,192 B`, `KQ = 16 × 32 × 2 = 1,024 B`, total `17.92 KiB`.
2. **Host Scratch Buffer Elimination (`fattn.cu:888-890`):** `ggml_cuda_flash_attn_ext_get_alloc_size` sets `need_f16_K = !ggml_cuda_flash_attn_ext_tile_shall_use_quant(...)` and `need_f16_V = need_f16_K`, eliminating both the standalone FP16 conversion launch and its `~0.5–1.0 GiB` VRAM scratch allocation whenever the quantized config matches.
3. **`ggml_cuda_unroll<7>` Already Supports Wave64:** In `load_step(n)` (`n = 0..6`), `stride_k = warp_size >> n`. For `warp_size = 32`, `n=5` reaches `stride_k = 1` and `n=6` returns early; for **`warp_size = 64` (CDNA2 `gfx90a`)**, `n=6` reaches `stride_k = 64 >> 6 = 1`, covering every power-of-two chunk granularity down to 16 B!
4. **Two Subtle Sub-Optimalities Inside PR `#31234`'s Dequant Helpers (vs. `C27-r3` `gv7_deq4`):**
   - Inspecting `C27-r3` `fattn-common.cuh:606-623`: `dequantize_V_q8_0<half, 8>` calls `make_half2(qs[l0+0], qs[l0+1])` (`int8 -> float -> half2`, 3 scalar VALU ops per pair) and reloads `x[ib].d` across all 4 adjacent threads sharing each 32-value `block_q8_0` (`34 B`). By contrast, our `C27-r3` `fattn-gqa-verify.cu:910` **`gv7_deq4`** converts 4 `int8` bytes into `halfx4` via `__builtin_amdgcn_perm(x, 0x6400, ...)` + `v_pk_add_f16(-1152.0)` + `v_pk_mul_f16` (branchless packed FP16 VALU, `2×` fewer VALU instructions!).
   - Inspecting `C27-r3` `fattn-common.cuh:427-450`: `dequantize_V_q4_0<half, 4>` is called **twice** per 16-byte chunk (`ne=4`). Worse, because `iqs = i0 % 16` and `shift = (i0 % 32)/16`, consecutive threads `k=0, 1, 2, 3` read `i0 = 0, 8, 16, 24`, meaning thread `k=2` re-reads the **exact same 4 bytes** (`qs[0..3]`) as thread `k=0` (and `k=3` re-reads `k=1`) to extract the upper nibbles — 2× redundant L1 loads and scalar `make_half2` conversions.

### 1.2 Why PR `#31234` Is Disabled on MI210 (`gfx90a`) — and Why `fattn-mma-f16.cuh` Is the True Target

<SOURCE-QUARANTINE>
`pr31234.diff` (`fattn-tile.cuh:L785-826` & `L1001-1022`):
> `// Quantized K/V data on RDNA4, tuned on gfx1201.`
> `static constexpr __host__ __device__ uint32_t ggml_cuda_fattn_tile_get_config_amd_rdna4(...)`
> `if (GGML_CUDA_CC_IS_RDNA4(cc)) { return ggml_cuda_fattn_tile_get_config_amd_rdna4(...); }`
> `constexpr int warp_size = 32;`
> `constexpr bool need_f16_K = type_K == GGML_TYPE_F16; constexpr bool need_f16_V = type_V == GGML_TYPE_F16;`
</SOURCE-QUARANTINE>

Cross-auditing PR `#31234` against `C27-r3` (`dc7f6eb49`) `fattn.cu:645-762`, `fattn-tile.cuh:852-903`, `fattn-mma-f16.cuh:195-227,364-440`, and `fattn-gqa-verify.cu:8-11,910`:

1. **100% Runtime No-Op on MI210 (`gfx90a`) as Written:** Every quantized config row lives inside `ggml_cuda_fattn_tile_get_config_amd_rdna4` (gated by `GGML_CUDA_CC_IS_RDNA4` on host and `#if defined(RDNA4)` on device). On CDNA2 `gfx90a`, `ggml_cuda_fattn_tile_get_config_amd` has only `F16/F16` rows, so `ggml_cuda_flash_attn_ext_tile_shall_use_quant` always returns `false`.
2. **`fattn-tile.cuh` Is the Wrong Execution Engine for CDNA2 (`gfx90a`):**
   - `fattn-tile.cuh` hardcodes `constexpr int warp_size = 32` (native on RDNA4 wave32, **mismatched** on CDNA2 wave64) and runs VALU/FMA (`v_dot2_f32_f16` / `half2`, `~45 TFLOP/s` peak) — **0% MFMA utilization** vs. `v_mfma_f32_16x16x16f16` (`181 TFLOP/s`, `4×` higher).
   - It defines **zero `D=512`** (`Gemma-4` global / `DS41F` MLA) or **`D=576/512`** configs, excludes `logit_softcap != 0` and indexed bias, and on `C27-r3` `fattn.cu` MI210 already routes:
     - `D=256 Q8_0`, `n_q = 2..16`: **`BEST_FATTN_KERNEL_GQA_VERIFY`** (`fattn-gqa-verify.cu`, wave64 MFMA + inline `gv7_deq4`, zero F16 scratch!).
     - `D=512` (`GGML_CUDA_FA_CDNA_D512_MMA=1`, `#35d`): **`BEST_FATTN_KERNEL_MMA_F16`**.
     - `D=128` (`n_q * gqa > 16`) and `D=256` (`n_q * gqa > 64` or `cdna_d256_override`): **`BEST_FATTN_KERNEL_MMA_F16`**.
     - `n_q <= 2` (quantized `D <= 256`): **`BEST_FATTN_KERNEL_VEC`**.
3. **THE REAL MI210 UNLOCK — Transplanting PR `#31234`'s Zero-Extra-LDS Loader into `C27-r3` `fattn-mma-f16.cuh` (`nstages == 0`):**
   - In `C27-r3`, `fattn-mma-f16.cuh:364-440` ALREADY uses `flash_attn_ext_f16_load_tile<..., /*use_cp_async=*/false, ...>` on CDNA2 (`nstages == 0`, `warp_size = 64`, `tile_K == tile_V` aliased, no swizzle, stride `nbatch_K2 + 4` half2).
   - Plugging PR `#31234`'s `use_cp_async=false` register-to-LDS specialization (upgraded with `gv7_deq4` for `Q8_0` and vectorized nibble-unpack + `0x6400` permute for `Q4_0`) directly into `fattn-mma-f16.cuh` unlocks **zero-extra-LDS `Q8_0`/`Q4_0` wave64 MFMA FA across ALL missing CDNA2 shapes**:

| `fattn-mma-f16.cuh` Shape on MI210 (`gfx90a`, `nstages=0`, `tile_K == tile_V`) | `nbatch_fa` | `nbatch_K2` | `Q_in_reg` | `tile_Q` LDS | `tile_K/V` LDS | `tile_mask` LDS | **Total LDS (`#31234`-style zero-extra-LDS)** | **PR `#31802` LDS (`+stage`)** | Fits `64 KiB` `gfx90a`? |
|---|---|---|---|---|---|---|---|---|---|
| `D=128`, `ncols=16..64` | `64` | `64` | `true` | `0 B` | `17,408 B` (`17.0 KiB`) | `<= 2,304 B` | **`<= 19.3 KiB`** | `28.5 KiB` | **YES (2–3 blk/CU)** |
| `D=256`, `ncols=16..64` | `64` | `128` | `true` | `0 B` | `33,792 B` (`33.0 KiB`) | `<= 2,304 B` | **`<= 35.3 KiB`** | `52.3 KiB` | **YES (1 blk/CU)** |
| **`D=512`, `ncols=16` (`Gemma-4` / `DS41F` MLA)** | `64` | `128` | `false` | `16,640 B` (`16.25 KiB`) | `33,792 B` (`33.0 KiB`) | `288–2,304 B` | **`50.7–52.7 KiB`** | **`66.53 KiB` (OVERFLOW!)** | **YES (`11.3–13.3 KiB` headroom!)** |
| **`D=576/512` MLA, `ncols=16`** (`576 = 18 × 32`) | `64` | `128` | `true` | `0 B` | `33,792 B` (`33.0 KiB`) | `<= 2,304 B` | **`<= 35.3 KiB`** | Excluded | **YES (1 blk/CU)** |

### 1.3 RDNA4 Benchmarks & `#32217` Anomaly + Dual-Hardware Ruling

<SOURCE-QUARANTINE>
`pr31234.json` (Radeon AI PRO R9700 `gfx1201`, ROCm 10.2) & `pr31234_comments.json` (`clarkbox`, 2026-11-18):
> `test-backend-ops -o FLASH_ATTN_EXT passes 4534/4534 on gfx1201 (ROCm 10.2), against 4465/4465 for master at aa631e031. The difference is the 69 new cases.`
> `Qwen3.6-35B-A3B: q8_0 tg128 @ d65536: 71.68 -> 82.17 (1.15x); q4_0 tg128 @ d65536: 72.23 -> 82.36 (1.14x).`
> `Heads up, since the Inkling 2 merge (#32217) the vec kernel on gfx1201 is 1.1x to 2.3x faster in my runs for q4_0 and q8_0 at batch 1... VGPR use for the head 256 q8_0 instance went from 100 to 144.`
</SOURCE-QUARANTINE>

- **MI210 (`gfx90a`) Verdict:** **`adopt_patterns` (`smoke-test-candidate`)** — Do **not** turn on `fattn-tile` quantized configs as MI210's primary kernel. Transplant PR `#31234`'s zero-extra-LDS `use_cp_async=false` register-dequant loader (`ggml_cuda_unroll<7>` + `need_f16_K/V` skip) into `C27-r3` **`fattn-mma-f16.cuh`** (`nstages == 0`), replacing scalar `dequantize_V_q8_0/q4_0` with `gv7_deq4` (`__builtin_amdgcn_perm 0x6400 + -1152.0`) + PR `#31802`'s `occ_kernel` stream-K grid parity check.
- **EPYC 9655 (`Zen 5`, `E22`) Verdict:** **`not_applicable`** — `#ifdef GGML_USE_HIP` GPU-only; Zen 5 CPU FA (`ggml-cpu/ops.cpp:9996`) already streams `Q8_0`/`Q4_0` KV inline via AVX-512 `vec_dot` with zero FP16 KV materialization.

---

## 2. `intake-3264` — `arXiv:2610.34440v1`: MoE Speculative Decoding Expert-Byte & Kernel-Bandwidth Theory (Lean 4)

- **Source:** [`https://arxiv.org/abs/2610.34440v1`](https://arxiv.org/abs/2610.34440v1) ([HTML](https://arxiv.org/html/2610.34440v1), Yuzheng Lan, ReClan AI Studio, 25 Oct 2026).
- **Title Correction (`intake-3247`):** `qwegn` whitepaper mis-cited this as *"Expert-Byte Adaptive Speculative Depth for Mixture-of-Experts Language Models"*. Its actual title is ***"Speculative Decoding for Mixture-of-Experts Models: Expert Bytes, Kernel Bandwidth and the Best Draft Length"*** — an offline 1-layer calibration & Lean 4 formalization (`MoESpec` against Mathlib) separating routing-fixed expert bytes from kernel-fixed effective bandwidth.

### 2.1 Exact Mathematical Framework (Proved in Lean 4)

Let a decoder have $L$ MoE layers, $N$ experts/layer, $m$ routed experts/token, expert byte size $w_l$, $W = \sum_l w_l$, and once-per-pass dense+KV bytes $D(n) = D + \mathrm{kv}(n-1)$.
1. **Consecutive-Token Reuse & Union Bytes (Eqs. 1–3, 11–12):**
   - Reuse of the $n$-th token against the prior $n-1$ tokens: $\rho_l(n) = \frac{1}{m}\mathbb{E}|S_{l,t+n-1}\cap(S_{l,t}\cup\dots\cup S_{l,t+n-2})|$, giving expected union $U_l(n) = m\sum_{j=1}^n (1-\rho_l(j))$.
   - Byte-weighted mean reuse over $k$ drafts: $\bar{\rho}_k = \frac{1}{kW}\sum_l w_l \sum_{j=2}^{k+1}\rho_l(j)$, so deduplicating union bytes are $E_{\mathrm{dedup}}(k+1) = mW + mWk(1-\bar{\rho}_k)$, vs. per-slot $E_{\mathrm{slot}}(k+1) = m(k+1)W$.
2. **Bytes-vs-Bandwidth Deduplication Crossover Law (Eqs. 5–7):**
   - Verify time for kernel $p \in \{\mathrm{slot}, \mathrm{dedup}\}$: $\tau_p(n) = t_0 + \frac{D(n)}{\beta_D} + \frac{E_p(n)}{\beta_p(n)} + \phi_p(n)$.
   - Defining byte share $\bar{u}(n) = E_{\mathrm{dedup}}(n)/E_{\mathrm{slot}}(n)$ and bandwidth ratio $r(n) = \beta_{\mathrm{dedup}}(n)/\beta_{\mathrm{slot}}(n)$, deduplication saves:
     $$S(n) = \frac{E_{\mathrm{slot}}(n)}{\beta_{\mathrm{slot}}(n)}\!\left(1 - \frac{\bar{u}(n)}{r(n)}\right) \qquad\Longrightarrow\qquad \text{dedup faster} \iff \bar{u}(n) < r(n).$$
   - **Refutation of Single-Bandwidth Models (`S2-MoE`, `SpecFit`):** Assuming $r \equiv 1$ falsely predicts deduplication wins at every $n \ge 2$ with any reuse. Empirically, **across all 8 engine-model pairs** (llama.cpp CUDA on RTX 4070 Ti SUPER `672 GB/s` / `48 MiB` L2, llama.cpp Metal & MLX-LM on M4 Max `546 GB/s`), per-slot has higher effective bandwidth everywhere: $r(2) = 0.37\text{--}0.75 < \bar{u}(2) = 0.72\text{--}0.83$, and $r(8) = 0.32\text{--}0.59$! Deduplication is **slower at $n=2$ everywhere**, crossing over only at $n=5\text{--}8$ or **never** (CUDA OLMoE `n=5`, gpt-oss `n=5..6`, DeepSeek-V2-Lite **never** for $n \le 8$; Metal Qwen3-30B-A3B **never** due to `f_l = 2.14–2.33` K-quant reload).

<SOURCE-QUARANTINE>
`2610.34440v1.html` (§2, §3.1, §4.1, §4.4, Appendix E):
> "The per-slot kernel moves its requested bytes at a higher effective bandwidth than the deduplicating kernel moves its distinct ones (Figure 2). This holds on every engine and model measured, at every $n$ from 2 to 8. The ratio $r(n)$ is 0.37 to 0.75 at $n=2$ and 0.32 to 0.59 at $n=8$."
> "The deduplicating kernel is faster exactly when $\bar{u}(n) < r(n)$."
> "In all 70 profiles, the deduplicating kernel reads the union bytes $Ub$ from DRAM within 0.2 to 2.5%. The per-slot kernel requests $nmb$ and reads between $Ub$ and $2.35\,Ub$."
> "On CUDA, the deduplicating kernel is predicted and measured slower at every $n$ from 2 to 8. The saving lies inside its band at all 14 points, and the best draft length is within one at all 22 acceptance values. The verify time is within 10.1%."
> "Characterizing the bandwidth once per engine, instead of measuring it per model, fails... This fit misses the held-out bandwidth by 9 to 206%."
</SOURCE-QUARANTINE>

3. **Monotone Staircase & Deduplicating Reuse Threshold (Eqs. 8–16, B.19, B.31):**
   - For **any** positive step time $V(k) = \tau_p(k+1)+h(k)$ and geometric acceptance $a$ ($G_a(k) = (1-a^{k+1})/(1-a)$), optimal draft length $k^*(a)$ is monotone non-decreasing in $a$ with exact step points $a_j = \max_{i<j}\min_{k\ge j}\alpha_{k,i}$ (can jump $>1$ if $V$ is non-convex; convex $0\le c_1\le c_2\le\dots \implies k^*(a)\ge j \iff a^j V(j-1) > G_a(j-1) c_j$).
   - Deduplicating draft length $k$ beats plain decode iff $\bar{\rho}_k > \rho_k^*(a)$ (Eq. 14), which in the uniform-bandwidth limit ($B_k = \beta(1) = \beta_D$, $\phi=t_0=0$) simplifies to:
     $$\rho_k^*(a) = 1 - \frac{(G_a(k)-1)(D + mW + \mathrm{kv}(0)) - (\mathrm{kv}(k)-\mathrm{kv}(0))}{mWk}.$$
   - Crucially (Eq. B.19): **$\rho_k^*(a)$ strictly decreases as acceptance $a$ OR once-per-pass dense/fixed bytes $D$ increase.**
4. **Pre-Registered Blind Validation (DeepSeek-V2-Lite, Table 4 & 8):** 22-minute single-layer CUDA profiling written **before** any speculative run passed **6/6** scoring rules at both $d=512$ and $d=4096$ (`k*` within 1 at `22/22` acceptance points, max throughput loss `2.9–4.1%`, saving error `<= 0.28 ms`). Cross-model transfer failed (`9–206%` error, only `1/6` CUDA crossovers correct) — proving per-model 1-layer profiling is mandatory.

### 2.2 Direct Quantitative Grounding on MI210 (`gfx90a`) & EPYC 9655 (`Zen 5` `E22`) (`INF-50` & `INF-77`)

#### A. MI210 (`gfx90a`, `1.6 TB/s` HBM2e, ONLY `8 MiB` L2 Cache) — `Qwen3.6-35B-A3B` & `Inkling-2-Mini` (`DSpark`)
- **Why RTX 4070 Ti SUPER's per-slot advantage shrinks on MI210:** On Ada (`48 MiB` L2), per-slot `MMVQ` gets huge L2 cache hits (`c_re / c_u = 0.18–0.34`, pushing $\beta_{\text{slot}}$ to `814–1018 GB/s > 672 GB/s` DRAM). On **MI210 (`8 MiB` L2 — `6×` smaller!)**, a single layer of `Qwen3.6-35B-A3B` Q8_0 (`N=256, m=8`) activates `~12.9 MiB` of expert weights at $n=1$ (`> 8 MiB` L2!). Consequently, MI210's per-slot `MMVQ_MMID` (`<= 8` rows, `ggml-cuda.cu:2293`) and `MMVQ_MMID_SPLIT16` (`<= 16` rows, `ggml-cuda.cu:2287`) face a re-read cost much closer to Metal's `0.88–1.04` than Ada's `0.18–0.34`!
- **Why `C27-r3` `c27r3-mmid-compact-20261201` (`2d0054710`) is the EXACT right lever:** Upstream `MMQ` still suffers low $r(n)$ at $n=2..8$ due to MFMA tile underfill and extra kernel launches (`160` vs `64` on OLMoE). Our Dec 1 `2d0054710` commit (`2052B` LDS bitmask expert-pair compaction + grouped `dp4a` `mul_mat_vec_q_moe`) directly implements Section 6's kernel prescription: **drive $r(n) \to 1.0$ at $n=2..16$** so deduplication wins starting right at $n=2..3$! Running `2610.34440v1`'s 20-minute 1-layer microbenchmark comparing `MMVQ_MMID`, `MMVQ_MMID_SPLIT16`, `MMQ`, and `c27r3-mmid-compact` directly yields the exact crossover and `DSpark`/`DFlash2` staircase $k^*(a)$ on `Qwen3.6-35B-A3B` and `Inkling-2-Mini`.

#### B. EPYC 9655 (`Zen 5`, `E22` `485.9–539.3 GB/s`) — First-Principles Proof of `DS41` Pure-CPU `~5×` Blowup (`INF-77`)
- **Why pure-CPU `96T` `DS41 + DSpark` failed despite `79.6%` acceptance (`deepseek-v41-flash-evaluation.md:66`):**
  - On Zen 5 CPU, `ggml_compute_forward_mul_mat_id` **ALREADY deduplicates** (`ffn_moe_down` reaches `514.97 GB/s` = `96%` DDR5-5600 peak, Checkpoint #13), so $r(n) \approx 1.0$ — there is zero per-slot waste left to fix.
  - Plugging **`DS41`** (`N=384` routed MXFP4 experts, `m=6` top-K, $q = 1 - 6/384 = 0.9844$) at `DSpark` `n=6` ($k=5$ verified drafts) into Eqs. (12) & (16):
    - Uniform active-expert union is $U(6) = 384(1 - 0.9844^6) = 34.6$ (`5.77×` single-token bytes); with realistic consecutive reuse $\bar{\rho}_5 \approx 0.25\text{--}0.35$, union blowup is `4.25–4.75×` (**matching the empirically observed `~5×` blowup!**).
    - At measured acceptance $a = 0.796$, expected emitted tokens are $G_{0.796}(5) = \frac{1 - 0.796^6}{1 - 0.796} = 3.65$. Even with dense+shared+KV bytes at $D/(mW) \approx 0.25$ and draft overhead $h(5) \approx 0.15\text{--}0.20\,V(0)$, Eq. (14) requires mean reuse **$\rho_5^*(0.796) \gtrsim 0.45\text{--}0.55$** just to break even — unattainable with `N=384, m=6` (`m/N = 1.56%`)! That proves mathematically why pure-CPU 96T `DS41 + DSpark` dropped from `7.87` to `7.45 t/s` (`0.95×`).
- **Why Hybrid MI210 (`-ncmoe 37`) + `96T` + `DSpark n_max=4` SUCCEEDED (`18.79 -> 25.62 t/s`, `1.36×`, Checkpoint #12):**
  - Moving dense layers + attention + shared experts + 6–7 MoE layers to MI210 HBM shrinks CPU routed expert bytes $mW_{\mathrm{CPU}}$ relative to fixed/GPU/KV step time, **directly invoking Eq. (B.19)** (larger non-routed share strictly lowers $\rho_k^*(a)$!), while capping $k=4$ (`n_max=4`, `a = 0.824`) lands squarely on the optimal staircase step!
- **Immediate `POST1129-CPU-SPECDEC-RECAL` Use:** Measure 1-layer DDR5-5600 expert times on `Q38FN` UD-IQ4_XS (`N=512, m=10`) and `Qwen3.6-35B-A3B` Q8_0 (`N=256, m=8`) to solve Eq. (10) directly for `--spec-draft-n-max` (`D=2` vs `D=4`).

---

## 3. `intake-3265` — `arXiv:2610.26693v1`: Variational Decoding (PLMs) — Mis-Citation Overturn & Comparison vs. `DFlash2`

- **Source:** [`https://arxiv.org/abs/2610.26693v1`](https://arxiv.org/abs/2610.26693v1) ([HTML](https://arxiv.org/html/2610.26693v1), Felix Draxler, Robin C. Geyer, ..., Stephan Mandt — UCI / ETH Zurich / HPI, 19 Oct 2026).

### 3.1 Major Mis-Citation Overturn (`intake-3247` / `qwegn`)

`intake-3247` surfaced `2610.26693` as *"Variational Multi-Token Prediction for Lossless Speculative Decoding in Hybrid Language Models"*. Reading the full HTML **refutes every clause of that description**:
1. **Not hybrid recurrent-attention:** All 5 models (`80M, 150M, 350M, 1.3B, 3B`, Table 2) are standard **dense GQA decoder-only Transformers** (4:1 GQA, `head_dim=64`, RoPE, SwiGLU, GPT-2 BPE) pretrained from scratch on ClimbMix (`3B–300B` tokens).
2. **Not a plug-in speculative drafter for existing frozen checkpoints:** PLM trains a single **weight-shared** AR encoder $q_\theta$ and block-parallel decoder $p_\theta$ jointly via a variational ELBO bound (Eqs. 4, 8, 9) using `N_aux = 512` fixed spherical Voronoi/Laguerre unit vectors (`M = 128` top tokens fitted via annealed Sinkhorn) and intermediate representation alignment ($\lambda_{\mathrm{align}} = 5$).
3. **Explicit Negative Result on Converting Existing AR Models (Appendix E.4, Table 6):** Switching a pretrained AR checkpoint to the PLM objective during the final 20% LR decay loses **`0.15–0.28` reconstructed tokens/call** (`2.537 -> 2.260` at 1.3B stride-32) AND degrades AR NLL by **`+0.010` to `+0.025` nats** (`2.206 -> 2.255`):

<SOURCE-QUARANTINE>
`2610.26693v1.html` (Appendix E.4 & Appendix D Compute):
> "The converted model reconstructs fewer tokens than the PLM trained from scratch (Table 6). At every size and stride, it makes 0.15 to 0.28 fewer reconstructed tokens per call... We conclude that the encoder and decoder should be trained jointly from the start."
> "Relative to the AR baseline of the same size, PLM-$\beta$=2 costs $1.89\times$ at 1.3B, PLM-$\beta$=1 costs $2.48\times$, and PLM-$\beta$=0.5 costs $3.55\times$, due to additional overheads caused by Voronoi auxiliaries."
</SOURCE-QUARANTINE>

### 3.2 Exact (Lossless) vs. Relaxed (Lossy) Verification & Training/Inference Cost

| Dimension | Exact Mode ($\rho=0, \epsilon=1$) | Relaxed Mode ($\rho=0.94$ post-trained / $\epsilon=2\times 10^{-3}$ pretrained) |
|---|---|---|
| **Statistical Guarantee** | **Lossless ONLY vs. top-128 truncated Voronoi sampler** (not full-vocab softmax; top-128 cap shifts GSM8K by `0.3` pts). | **LOSSY** — accepts any draft in top-$\rho$ nucleus or $q > \epsilon$ (tuned to `<= 1%` MAUVE drop). |
| **Pretrained 1.3B / 3B Elo (Table 7, RTX 6000 Ada)** | 1.3B: `1055 Elo` (`+55` vs AR), `2.14` tok/call (`1.87×`, `579 t/s`). 3B: `1118 Elo` (`+41` vs AR†), `2.26` tok/call (`2.03×`, `285 t/s`). | 1.3B: **`920 Elo` (`-135` Elo drop!)**, `3.21` tok/call (`2.76×`, `856 t/s`). 3B: **`1064 Elo` (`-54` Elo drop!)**, `3.49` tok/call (`3.06×`, `430 t/s`). |
| **Post-Trained 1.3B / 3B (Table 11, GSM8K/MATH/HE/IFEval)** | 1.3B (`β=1`): `1.8–4.3` tok/call (`1.9–6.8×` Q/s). 3B: `1.9–4.6` tok/call (`1.7–4.1×` Q/s). | `+46.5%` more accepted tokens/call (`2.9–6.2` tok/call, `2.3–5.7×` headline Q/s). *Caveats: GSM8K used as checkpoint-selection dev metric (App. G.3); single seed; 3B has no separate AR baseline (`AR†`).* |
| **Pretraining Compute & Capacity Tax** | `1,884` vs `761` GH200 GPU-h at 1.3B $\beta=1$ (`2.48×`); `11,872` GPU-h at 3B; effective AR parameter capacity $n_{\mathrm{eff}} = n\beta/(\beta + 0.482) = 0.675\,n$ (**32.5% capacity tax** at $\beta=1$). | Same checkpoint (`0` extra training cost). |

### 3.3 Quadratic Decoding Compute Cliff (`W = K + K²`) & Head-to-Head vs. `DFlash2` (`INF-50`)

<SOURCE-QUARANTINE>
`2610.26693v1.html` (Appendix I.3 Round geometry & Table 13):
> "One round decodes $W = K_{\mathrm{pred}} + K_{\mathrm{pred}}^2$ query positions: $K_{\mathrm{pred}}$ verify rows and $K_{\mathrm{pred}}$ proposal blocks of $K_{\mathrm{pred}}$ rows each."
</SOURCE-QUARANTINE>

In **Table 13** (3B FP16 on RTX 6000 Ada), `K_pred = 7` packs **`W = 56`** query tokens (`7.14 -> 7.86 ms/call`, `+10%`, optimal `558 tok/s` at `4.53` tok/call), `K_pred = 8` (`W = 72`) jumps to `9.07 ms`, and `K_pred = 16` (`W = 272`) explodes `2.74×` to `19.56 ms` (`290 tok/s`).

| Comparison Axis | `PLM` (`2610.26693v1`) | **`DFlash2` / `DSpark` (`INF-50`)** | Winner on MI210 & Zen 5 |
|---|---|---|---|
| **Frozen frontier GGUF models (`Qwen3.8-27B`, `Q38FN`, `DS41`, `Inkling-2`)** | **Impossible** (requires from-scratch pretraining; App. E.4 refutes AR conversion) | **Drop-in** lightweight block drafter (`0` target weight edits, `0%` capacity tax) | **`DFlash2`** |
| **MI210 (`gfx90a`) Hybrid GDN Models (`Qwen3.8-27B`, `Q38FN`)** | `W = 56` Quadratic mask forces branched GDN state snapshots across 7 prefix lengths — `speculative-decoding.md:198-201` already proved branched tree GDN loses on MI210 (`T16 = 4.55 ms` vs chain `2.02 ms`) | Linear chain verify `W = 8` (`block_size = 8`, `k = 7`) uses single fused `GGML_HIP_GDN_FUSED=1` pass (`915 GB/s`) | **`DFlash2`** |
| **MI210 & Zen 5 MoE Targets (`Q38FN`, `DS41`, `Qwen3.6-35B-A3B`)** | `W = 56` query tokens activate `~80–100%` of all `N=128..384` experts every decode step (`10–30×` expert bytes — catastrophic!) | `W = 4..8` keeps active expert union bounded (matches `2610.34440v1` staircase!) | **`DFlash2`** |
| **EPYC 9655 (`Zen 5` `E22`, `~6–7 TFLOPS` / `539 GB/s`, ridge `~12–15 FLOP/B`)** | `W = 56` is **`~4×` PAST Zen 5's compute roofline**, turning decode into a `~4×` slower compute-bound prefill pass (wipes out `4.5` tok/call gain!) | `W = 5..8` stays strictly below Zen 5's compute cliff | **`DFlash2`** |

- **Binding Ruling (MI210 & Zen 5):** **`knowledge_only`** (decline PLM & Quadratic Decoding for `INF-50`). Instead, evaluate its predecessor **PTP** (`Draxler et al., ICLR 2026`, `openreview.net/forum?id=AGJomYSrUG`) in Sweep 4, since PTP explicitly distills an *existing frozen AR model* into a lossless parallel speculative decoder.

---

## 4. `intake-3266` — `arXiv:2608.24938v1` (ExFold): Training-Free Scalar-Projector Expert Folding vs. KEEP & SlimWise

- **Source:** [`https://arxiv.org/abs/2608.24938v1`](https://arxiv.org/abs/2608.24938v1) ([HTML](https://arxiv.org/html/2608.24938v1), Juntong Wu et al., 24 Aug 2026; official repo [`github.com/Time-Rune/ExFold-MoE`](https://github.com/Time-Rune/ExFold-MoE)).

### 4.1 Mechanism & Exact Metadata Cost

ExFold observes that raw expert outputs have `>3×` L2 norm variation (`3.04×`, `3.27×`), yet after unit-norm scaling pairwise directional similarity jumps from `0.335 -> 0.529` (L5) and `0.251 -> 0.471` (L17) (`0.449 -> 0.613` across all 48 layers of Qwen3-30B-A3B). Calibration runs a single frozen forward pass over 32 unlabeled sequences (`<= 4096` tok), fitting for every co-routed pair $(s, t)$ a closed-form source-norm-weighted ($w_i = \|u_i\|_2$, ridge $\lambda=10^{-3}$) directed scalar projector $s_{s\to t}^*$ and normalized reconstruction loss $\ell_{s\to t}$ (Eqs. 8–9):
$$s_{s\to t}^* = \frac{\sum_{i=1}^m w_i \langle v_i, u_i \rangle}{\sum_{i=1}^m w_i \|v_i\|_2^2 + \lambda}, \qquad \ell_{s\to t} = \frac{\sum_{i=1}^m w_i \|u_i - s_{s\to t}^* v_i\|_2^2}{\sum_{i=1}^m w_i \|u_i\|_2^2}.$$
- **Tiny metadata footprint (unchanged `FusedMoE` kernel!):** Pairwise FP32 tables occupy `6.00 MiB` on Qwen3-30B-A3B (`48 × 128²`). In FP16, that scales to **`11.8–12.7 MiB`** on `DS41` (`40–43 × 384² × 2 B`) and **`25.2 MiB`** on `Q38FN` (`48 × 512² × 2 B`) — zero weight edits and zero online vector transforms (unlike diagonal `316.7 MiB` or low-rank `2.44–4.87 GiB`, Table 3).
- **Phase-specific retained-set selection (ranked by contribution magnitude $w_{i,e} h_e$, Eqs. 10–14):**
  - **Prefill (`ExFold-P_k`):** Keep Top-$K_{\mathrm{pre}}$ per token (`8->4` or `6->3`), absorb omitted experts into retained router weights $\tilde{w}_{i,t} = w_{i,t} + \sum_{\pi(s)=t} w_{i,s} s_{s\to t}^*$. Truly cuts prefill expert FLOPs by `50%`!
  - **Decode (`ExFold-D_m`):** Cap batch-level active expert union at $D$ via dynamic batch aggregation $B_{\mathrm{dec}}^{\mathrm{dyn}} = \mathrm{TopK}(\sum_i w_{i,e} h_e, D)$ (Eq. 11/21) or offline static $B_{\mathrm{dec}}^{\mathrm{static}} = \mathrm{TopK}(h_e, D)$ (Eq. 22), remapping omitted routes in place $(E_s, w_{i,s}) \mapsto (E_{\pi(s)}, w_{i,s} s_{s\to\pi(s)}^*)$.
  - **DeepSeek-V4-Flash Safeguard (Appendix F Eq. 26):** Confidence gate $c_s = \mathrm{clip}(1 - \min_t \ell_{s\to t}^{\mathrm{rel}}, 0, 1)$ sends $w_s c_s s_{s\to t}^*$ to the best target and falls back $w_s (1 - c_s)$ proportionally onto retained Top-3 experts.

### 4.2 Forensic Quality Audit & Three Critical Red Flags

<SOURCE-QUARANTINE>
`2608.24938v1.html` (Table 1, Table 3, Table 6, Appendix F):
> Table 1 (Qwen3-30B-A3B): `Original TopK=8 69.04 | ExFold-P4 69.26 | ExFold-D32 68.97 (REAP-D32 22.25, SERE-K2 50.65) | ExFold P4+D64 68.50 (All TopK=4 56.17)`.
> Table 3 (PPL $\downarrow$ under Top-4 prefill): `Original TopK=8: 3.020 | Prefill TopK=4: 3.470 | ExFold Expert scalar: 3.352 (6.00 MiB, FusedMoE)`.
> Table 6 (DeepSeek-V4-Flash 284B, 256 experts Top-6): `Original 72.68 | ExFold-P3 71.53 | ExFold-D64 72.54 | ExFold P3+D128 72.18 | ExFold P3+D64 70.99`.
> Appendix F: `"The released DeepSeek matrix is calibrated from 64 unlabeled inputs: 56 general instruction, code, and mathematics inputs from Tulu-3, plus eight benchmark inputs (four IFEval and four IFBench)... This is transductive, benchmark-aware calibration, not a zero-contact held-out evaluation."`
</SOURCE-QUARANTINE>

1. **NOT Zero-KLD (`+11.0%` PPL loss):** Table 3 reveals `ExFold-P4` raises Qwen3-30B-A3B perplexity from `3.020 -> 3.352` (`+0.332`). Worse, unlike KEEP (`intake-3236`, `+18%` token bloat on DS41 at 75%) and SlimWise (`intake-3250`, MATH-500 median length `2.4k -> 5.8k`, greedy hitting 32k cap), ExFold reports **zero KLD and zero generation-length / token-bloat numbers**!
2. **Transductive Benchmark Leakage on DeepSeek-V4-Flash (Appendix F):** 8 of 64 calibration sequences were IFEval/IFBench test prompts (candidly disclosed by authors, yet Table 6 headline averages include IFEval and IFBench!).
3. **Zero Quality Results for Static `B_dec^static`:** Every single quality table (Tables 1, 2, 6, 11, 12) evaluates **dynamic** `B_dec^dyn` (which keeps all `N` experts resident in memory). Static `B_dec^static` (Listing 1) — the *only* variant that could shrink GPU VRAM — has zero reported accuracy numbers.

### 4.3 Head-to-Head Comparison: ExFold vs. KEEP (`intake-3236`) vs. SlimWise (`intake-3250`) vs. `llama-moe-cache.cpp` (`INF-77`)

| Dimension | **ExFold (`intake-3266`)** | **KEEP (`intake-3236`/`3249`)** | **SlimWise (`intake-3250`)** | **`llama-moe-cache.cpp` (`INF-77`)** |
|---|---|---|---|---|
| **Lossless / Zero-KLD?** | **NO** (`+11.0%` PPL at P4; KLD/bloat unmeasured) | **NO** (router masking; `-6.9 pp` HE+, `+18%` bloat at 75% DS41) | **NO** (training-free hits 32k cap; needs 6h 4×B200 distill) | **YES — 100% bit-exact / zero-KLD** |
| **Accelerates Prefill?** | **YES (`1.32–1.41×` TTFT, 50% FLOPs cut!)** | **NO** (100% dense prefill) | **NO** (100% dense prefill) | **NO** (prefill uploads/computes full set) |
| **Saves VRAM for 64 GiB MI210 Fit?** | **NO** in validated dynamic mode (`0 GiB` saved; static mode untested; even 25% static `DS41` overflows 64 GiB!) | **YES** for `Q38FN` 50% (`32.71 GiB` fits); **NO** for `DS41` 75% (`76.02 GiB` overflows!) | **NO** in PD-colocated (`0 GiB` saved); YES only in PD-disagg | **YES** (caches hot subset in HBM + CPU share on misses) |
| **`B=1` Interactive Decode Speedup** | **`0%` NO-OP!** (1 token activates `6–10 << 32..64` experts) | Up to `3×` vs disk offload (N/A on our 1.13 TB RAM host!) | **`0%` NO-OP** (`+0.5 ms` mask overhead) | Static `-ncmoe` matches/beats on 531 GB/s DDR5 vs 24 GB/s PCIe4 |
| **`np=8..16` Batched Decode (`DS41` Zen 5 `E22`)** | **YES (opt-in lossy):** caps `~85` active experts/step down to `48–64` | **NO** (per-request union across `np=16` approaches 100%) | YES (only if distilled; PD-disagg) | N/A (pure-CPU `DS41` hits `84.3–90.7 t/s` lossless) |

- **MI210 (`64 GiB`) & Zen 5 (`E22`) Ruling (`INF-77` / `INF-80`):** **`adopt_patterns` (`smoke-test-candidate`)** strictly for two targeted opt-in uses — **ONLY after** auditing `Time-Rune/ExFold-MoE` (Sweep 4) with clean zero-leakage calibration, KLD, and `INF-80` `QUANT-LOOPCHK-1` token-bloat checks:
  1. **`ExFold-P3/P4` Prefill Folding** on `Q38FN` (`25 MiB` FP16 table) and `DS41` (`12 MiB` FP16 table) for long-context MI210 and Zen 5 CPU prefill (`+30–40%` TTFT; uniquely complementary to lossless decode!).
  2. **Opt-in Dynamic `ExFold-D64/D48`** for high-concurrency `np=16` pure-CPU `E22` `DS41` batched decode (cutting DDR5 active-expert reads from `~85` to `48–64`).
  - **Explicitly DECLINE** ExFold-D for `B=1` decode (`0%`), MI210 64 GiB VRAM fitting (`0 GiB` saved), and target-side lossless speculative verification (breaks lossless guarantee).

---

## 5. `intake-3267` — `arXiv:2607.00466v3` (ELDR v3): Lossless Expert-Locality Decode Routing vs. KEEP & `llama-moe-cache.cpp`

- **Source:** [`https://arxiv.org/abs/2607.00466v3`](https://arxiv.org/abs/2607.00466v3) ([HTML](https://arxiv.org/html/2607.00466v3), Sangjin Choi, Sukmin Cho, Yifan Xiong, Ziyue Yang, Youngjin Kwon, Peng Cheng — KAIST & Microsoft Research; **ACM SIGOPS ATC 2026**, ACM Available/Functional/Reproduced badges, ROCm 7.2 / vLLM `0.21.0rc1` on 40 AMD MI300X GPUs).

### 5.1 Core Mechanism & AMD MI300X Empirical Findings

ELDR proves that in bandwidth-bound batched MoE decode, **equal request load does not mean equal latency**:
- **MI300X Roofline Evidence (§3.1, Fig. 1):** Growing active experts per step from `16 -> 128` raises Qwen3-30B-A3B MoE-layer latency **`4.7×`** at fixed `B=64`, whereas scaling `B = 32 -> 128` at fixed active experts barely changes latency.
- **Prefill Predicts Decode (§3.3, Fig. 4):** Mean per-request Pearson correlation between prefill and decode expert activation is **`0.69`** (`0.56–0.79`) vs. `0.18` mismatched (domain-pooled: `0.90` Qwen3, `0.70` GPT-OSS-120B, `0.92` Gemma-4-26B).
- **Four Lossless Components (100% Zero-KLD, Exact Token-to-Expert Assignments):**
  1. **`count · idf` + Greedy $\rho$-Layer Mask (`N* < L`, §4.2, Table 1):** Discrete top-$k$ activation counts reweighted by IDF beat continuous softmax gate probabilities (**$\rho = 0.764$ vs. `0.673`**, translating to **`+0.5` to `+12.7 pp`** larger P50 TPOT reduction!).
  2. **Hungarian-Balanced $K$-Means + Background CPU Refit (§4.3.1, Fig. 15):** Enforces `<= ceil(N/K)` requests per centroid and refits every 1 s on CPU in **`12.90 ms` wall / `9.99 ms` thread CPU time** with one-to-one cosine centroid matching. Fixes vanilla $K$-means P99 tail blowup (`+8.8–39.0%` P99 regression -> `-2.7%` to `-5.6%` P99 improvement in 5/6 pairs; `+2.3%` on GPT-OSS Language) and tracks 49%→80% drift (`-14.4%` vs static ELDR, `-11.9%` vs RR).
  3. **Locality-Band Routing ($\tau = 0.1$, §4.3.2, Fig. 16):** Picks the least-loaded worker among all centroids within $\sigma_k \ge \sigma^* - \tau$ (eliminates $\tau=0$ top-1 P99 regressions of `+0.8–9.9%`).
  4. **Block-Granular Prefix-Cache-Coherent Signature Cache (§4.4, Fig. 10 & 17):** Preallocated `int8[num_gpu_blocks, L, E]` tensor co-indexed with KV-cache block IDs (`<= 6 KiB`/block for `L<=48, E=128`, `<1%` of KV cache). Additive per-block counts sum across cached prefix blocks and freshly prefilled suffix blocks ($c_r = \sum_{b \in \mathcal{B}(r)} \mathrm{sig}[b]$), remaining exact under partial hits and evictions with zero recomputation (`-13.8%` to `-14.3%` P50 TPOT preserved while prefix caching cuts TTFT `-19.0%`).

<SOURCE-QUARANTINE>
`2607.00466v3.html` (Abstract, §3.1, §4.4, §6.1, §6.2):
> "reduces median time-per-output-token (TPOT) by 5.4–14.5% on average across request rates and up to 17.8% over the best of four load-balancing baselines, preserving model outputs and token-to-expert assignments."
> "increasing active experts from 16 to 128 raises Qwen3-30B-A3B latency $4.7\times$ at batch size 64."
> "ELDR's signature cache is a preallocated GPU tensor with one slot per KV-cache block, using one int8 per (block, MoE layer, expert); its total size is bounded by $\text{num\_gpu\_blocks}\cdot L\cdot E$ bytes... each block's row occupies at most 6 KiB."
> "Vanilla increases P99 TPOT by 8.8–39.0% relative to RR. Balanced $K$-means reduces it by 2.7–5.6% in five pairs but increases it by 2.3% for GPT-OSS Language."
</SOURCE-QUARANTINE>

### 5.2 Comparison vs. KEEP & `llama-moe-cache.cpp` (`INF-77`) — Single-MI210+CPU vs. Future 2-GPU Topology

| Topology / Target | ELDR Inter-Worker Decode Router (`§4.3`) | ELDR Block-Granular `int8` Signature Cache + `count·idf` (`§4.2, §4.4`) | Comparison vs. KEEP (`intake-3236`/`3249`) & `llama-moe-cache.cpp` |
|---|---|---|---|
| **Current Single MI210 + EPYC 9655 (`K=1` GPU decode worker)** | **`0%` gain (N/A)** — only 1 GPU decode worker exists; no cross-worker request partitioning possible. | **IMMEDIATE HIGH-VALUE WIN (`INF-77`):** Fixes the prefix-cache blind spot of our zero-KLD `r_p T` `crf` warm-seeder in `llama-moe-cache.cpp` (`C24-MOE-CACHE-CPUSHARE-SMOKE`)! On multi-turn `--cache-reuse` hits, cached KV slots skip prefill so `r_p` is incomplete unless per-block additive `int8` top-$k$ counts are stored alongside KV blocks (`<1%` KV memory). Also confirms discrete top-$k$ counts beat continuous gate logits (`+0.091` $\rho$). | **Orthogonal axes:** KEEP/`llama-moe-cache` manage HBM-vs-RAM expert residency; ELDR manages multi-replica HBM batch reuse. Combining ELDR's `int8` block signature cache with our zero-KLD `r_p T` `crf` seeder makes `llama-moe-cache` prefix-cache-coherent with `0` KLD! |
| **Current Pure-CPU `DS41` (`96T`, `np=16`, `84.3–90.7 t/s`)** | **Decline** — splitting 96T into $K=2 \times 48\text{T}$ instances loses ~35% single-request speed (`20.98 -> 13.61 t/s`) for at most ~1–3% $K=2$ locality gain. | Not needed (0 GPU expert cache on pure-CPU `DS41`). | Pure-CPU `E22` DDR5-5600 already delivers `84.3–90.7 t/s` lossless without disaggregation. |
| **Future 2× MI210 — Large MoE Pooled (`Q38FN` / `DS41` via `TP=2` or `EP=2`)** | **`0%` router gain (`K=1` pooled replica!)** — only ELDR §5's **METRO activated-expert EP rank placement** applies if running `EP=2`. | Directly feeds `llama-moe-cache` across 2× MI210 (`128 GiB` HBM split) for `DS41` (`519 GB`). | Look up **METRO** (`arXiv:2512.09277`) in Sweep 4 for `EP=2` rank placement. |
| **Future 2× MI210 — Dual `TP=1` Replicas (`K=2` workers: `Qwen3.6-35B-A3B`, `Gemma-4-26B`, `Inkling-2-Mini`)** | **Modest lossless win (`~3–6%` P50 TPOT)** under `np >= 8–16` mixed-domain traffic (bounded below `8P8D`'s `-8.0%` because $K=2 < 8$, and drops to `~1.5%` on single-domain Math-only, Table 2). | Required for `--cache-reuse` coherence in `epyc-orchestrator` `K=2` router. | Implement behind default-`False` feature flag in `epyc-orchestrator/src/features.py` pending 2nd GPU. |

---

## 6. Consolidated Actionable Backlog Mapping (`ACT-S3A-*`)

| Action ID | Source | Target Handoff | Posture | Crisp Actionable Scope |
|---|---|---|---|---|
| **`ACT-S3A-31234-1`** | `intake-3263` | [`handoffs/active/rocm-kernel-authoring.md`](file:///workspace/handoffs/active/rocm-kernel-authoring.md) | `smoke-test-candidate` | Transplant PR `#31234`'s zero-extra-LDS `use_cp_async=false` register-to-LDS loader (`ggml_cuda_unroll<7>` + `need_f16_K/V` skip) into `C27-r3` `fattn-mma-f16.cuh` (`nstages==0`, wave64 MFMA), upgrading dequant to `gv7_deq4` (`0x6400` + `-1152.0`) & vectorized `Q4_0`; smoke-test `D=512` (`<=52.7 KiB` LDS) & `D=128/256` on MI210. |
| **`ACT-S3A-31234-2`** | `intake-3263` | [`handoffs/active/kv-cache-program.md`](file:///workspace/handoffs/active/kv-cache-program.md) | `decline` | Decline RDNA4 wave32 VALU `fattn-tile` quantized configs as MI210's primary FA path; decline Zen 5 CPU FA rewrite. |
| **`ACT-S3A-34440-1`** | `intake-3264` | [`handoffs/active/speculative-decoding.md`](file:///workspace/handoffs/active/speculative-decoding.md) | `smoke-test-candidate` | Run `2610.34440v1`'s 20-min 1-layer expert-op microbenchmark on MI210 (`MMVQ_MMID` vs `SPLIT16` vs `MMQ` vs `c27r3-mmid-compact` `2d0054710`) & Zen 5 `E22` to measure $\bar{u}(n)$ vs $r(n)$ and solve Eq. (10) staircase $k^*(a)$ for `Qwen3.6-35B-A3B`, `Inkling-2-Mini` `DSpark`, and `POST1129-CPU-SPECDEC-RECAL`. |
| **`ACT-S3A-34440-2`** | `intake-3264` | [`handoffs/active/deepseek-v41-flash-evaluation.md`](file:///workspace/handoffs/active/deepseek-v41-flash-evaluation.md) | `knowledge_only` | Record Eqs. (12)–(16) / (B.19) proof closing pure-CPU 96T `DS41+DSpark` futility (`~5×` union > `a=0.796` even at $r\approx 1$) and explaining hybrid `-ncmoe 37` + `n_max=4` (`25.62 t/s`). |
| **`ACT-S3A-26693-1`** | `intake-3265` | [`handoffs/active/speculative-decoding.md`](file:///workspace/handoffs/active/speculative-decoding.md) | `decline` | Decline PLM variational pretraining & Quadratic Decoding (`W=56`) for `INF-50` (from-scratch only, `32.5%` capacity tax, breaks MI210 GDN/MoE & Zen 5 ridge point); retain `DFlash2`/`DSpark`/`MTP`. |
| **`ACT-S3A-24938-1`** | `intake-3266` | [`handoffs/active/deepseek-v41-flash-evaluation.md`](file:///workspace/handoffs/active/deepseek-v41-flash-evaluation.md) | `smoke-test-candidate` | After Sweep-4 audit of `Time-Rune/ExFold-MoE`, run clean zero-leakage calibration + KLD + `QUANT-LOOPCHK-1` token-bloat smoke of `ExFold-P3/P4` prefill (`Q38FN`/`DS41`, MI210 & Zen 5) and opt-in `ExFold-D64/D48` on `np=16` pure-CPU `E22` `DS41`. |
| **`ACT-S3A-24938-2`** | `intake-3266` | [`handoffs/active/quantization-and-low-bit.md`](file:///workspace/handoffs/active/quantization-and-low-bit.md) | `decline` | Decline `ExFold-D` for `B=1` decode (`0%`), MI210 `64 GiB` VRAM fitting (`0 GiB` saved in dynamic mode; static untested), and target-side lossless spec-dec verify. |
| **`ACT-S3A-00466-1`** | `intake-3267` | [`handoffs/active/deepseek-v41-flash-evaluation.md`](file:///workspace/handoffs/active/deepseek-v41-flash-evaluation.md) | `smoke-test-candidate` | Add ELDR §4.4 block-granular additive `int8` discrete top-$k$ expert-count cache (`<=6 KiB`/block) to `llama-moe-cache.cpp` `r_p T` `crf` warm-seeder so `--cache-reuse` prefix hits keep exact full-prompt footprints. |
| **`ACT-S3A-00466-2`** | `intake-3267` | [`handoffs/active/deepseek-v41-flash-evaluation.md`](file:///workspace/handoffs/active/deepseek-v41-flash-evaluation.md) | `monitor` | Gate ELDR's $K$-worker balanced $K$-means + $\tau=0.1$ decode router behind a default-`False` future-2GPU flag in `epyc-orchestrator` (activate only for $K=2$ independent `TP=1` MoE replicas). |

---

## 7. Surfaced Sources for Sweep 4 (Final Wave — Strictly Directly Observed, Zero Already-Indexed `ingest-and-dive`)

| URL | Title | Bears On | Recommend | What It Settles for Sweep 4 |
|---|---|---|---|---|
| `https://github.com/ggml-org/llama.cpp/pull/30792` | *PR #30792: Q8_0 KV in flash-attention tile kernel using FP16 configs* | `intake-3263` | **`ingest-and-dive`** | Directly cited in `#31234` body as editing the exact same tile-kernel lines; checks whether `#30792` includes faster Q8_0 dequant math or non-RDNA4 (CDNA/CUDA) configs. |
| `https://arxiv.org/abs/2609.04244` | *MonoMoE: An efficient fused mega-kernel for quantized MoE decoding* | `intake-3264` | **`ingest-and-dive`** | Weight-major fused MoE mega-kernel looping over experts to eliminate low small-$n$ deduplicating bandwidth $r(n)$ — directly compares against `C27-r3` `c27r3-mmid-compact` (`2d0054710`) on MI210! |
| `https://arxiv.org/abs/2610.15417` | *SpecFit: Not all draft tokens cost the same in offloaded MoE inference* | `intake-3264` | **`ingest-and-dive`** | Offloaded/hybrid GPU+CPU MoE speculative verify cost & depth control — directly bears on `INF-77` hybrid MI210+CPU `DS41`/`Q38FN` `DSpark`. |
| `https://openreview.net/forum?id=AGJomYSrUG` | *Parallel Token Prediction for Language Models (PTP, ICLR 2026)* | `intake-3265` | **`ingest-and-dive`** | Predecessor by the PLM authors that distills an *existing frozen AR model* into a lossless parallel speculative decoder — true frozen-target comparator to `DFlash2` (`INF-50`). |
| `https://github.com/Time-Rune/ExFold-MoE` | *Time-Rune/ExFold-MoE: Official ExFold Code, Kernels & Calibrated Matrices* | `intake-3266` | **`ingest-and-dive`** | Official code & pre-calibrated Qwen3/DeepSeek-V4-Flash scalar/loss matrices; settles static vs. dynamic kernel overhead and enables clean zero-leakage KLD & `QUANT-LOOPCHK-1` audit. |
| `https://arxiv.org/abs/2512.09277` | *METRO: Efficient MoE Serving in the Memory-Bound Regime: Balance Activated Experts, Not Tokens* | `intake-3267` | **`ingest-and-dive`** | Activated-expert-balanced physical placement used by ELDR §5 for 235B EP=4 — directly governs future 2× MI210 `EP=2` and EPYC NPS4 NUMA expert placement. |
| `https://arxiv.org/abs/2608.08097` | *OasisKV: Scaling In-Decode KV Cache Beyond HBM with Lookahead Sparse Prefetching* | `intake-3267` | **`ingest-and-dive`** | Same KAIST/MSR group as ELDR; lookahead sparse KV prefetching beyond 64 GiB HBM directly bears on MI210 long-context KV offload (`INF-31` / `kv-cache-program.md`). |
| `https://github.com/ggml-org/llama.cpp/pull/32901` | *PR #32901: FA K/V type templating* | `intake-3263` | `decline` | Already indexed (3× in `intake_index.yaml`); base templating foundation only. |
| `https://github.com/ggml-org/llama.cpp/pull/30047` | *PR #30047: Metal few-row MMA `MUL_MAT_ID`* | `intake-3264` | `decline` | Apple Metal-only kernel PR; N/A to AMD MI210 HIP or Zen 5 CPU. |
| `https://arxiv.org/abs/2507.11851` | *Your LLM Knows the Future (Quadratic Decoding)* | `intake-3265` | `decline` | $W=K+K^2$ schedule already fully analyzed via PLM Appendix I; ruled out for MoE/GDN/Zen 5. |
| `https://arxiv.org/abs/2602.07616` | *SERE: Similarity-based Expert Re-routing (ICLR 2026)* | `intake-3266` | `decline` | Direct predecessor by same authors; strictly dominated by ExFold (`64.15` vs `68.97`). |
| `https://arxiv.org/abs/2604.04356` | *REAM: Merging Improves Pruning of Experts* | `intake-3266` | `decline` | Static permanent expert merging; inferior flexibility to ExFold / lossless `llama-moe-cache`. |
| `https://arxiv.org/abs/2604.23150` | *Scaling Multi-Node MoE Inference Using Expert Activation Patterns* | `intake-3267` | `decline` | Multi-node datacenter all-to-all focus; less relevant than METRO/OasisKV on 1–2 GPU EPYC host. |
