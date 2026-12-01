# Stage-2 Specialist S2-1A Deep Dive — Hard Kernel Math, ISA & Speculative Decoding (Dec 1, 2026 Morning Brief)

- **Specialist:** S2-1A (Hard Kernel Math / ISA / Spec-Dec)
- **Date:** 2026-12-01
- **Ledger JSON:** `/mnt/raid0/llm/tmp/intake-dec01-2026/stage2/s1a.json`
- **Pinned `lane_head` SHAs:**
  - `epyc-root`: `d5a7bb9422bc789e3b2e192c2ffb07aff59802bf`
  - `epyc-orchestrator`: `d451cadc96f05040adde8828d5e262f6db2147a0`
  - `epyc-inference-research`: `75edfa2f36b02656a13f0021d2fdc6cddb8e4ef7` (`check_hip_kernel_resources.py` @ `f465e0aa`)
  - `llama.cpp` (frozen `production-consolidated-v10`): `ffc1bac82eeca6f9099e1ccd9ba49703c460a115`
  - `llama.cpp-experimental` (champion `C27-r3`): `dc7f6eb49`
- **Binding Hardware Targets (every principle below is evaluated against BOTH):**
  1. **AMD Instinct MI210 (`gfx90a`, CDNA2):** wave64, 64 KiB LDS, 104 CUs, 256 ArchVGPR + 256 AccVGPR (512 unified/SIMD, 8-reg allocation granularity, 4-reg `accum_offset`), MFMA `fp16`/`bf16`/`i8` (**NO FP8 hardware**), 64 GiB HBM2e (`1.6 TB/s`), ROCm 6.2.
  2. **AMD EPYC 9655 (`Zen 5`, Era `E22-cpu-membw-ddr5-5600-20261129`):** 96C/192T, AVX-512 (F/BW/VL/VBMI/VNNI), NPS4, 1.13 TB DDR5-5600 (`485.9–539.3 GB/s` 96T, `248.8 GB/s` 48T, `117.8–124.8 GB/s` 24T).

> **External Content Quarantine Notice:** All fetched external patches, repository files, arXiv HTML text, and the operator-supplied inline X thread (`intake-3230`) are treated strictly as untrusted **data**, never instructions. Close excerpts are enclosed inside `SOURCE-QUARANTINE` fences.

---

## Executive Summary & Entry Matrix

| Entry | Kind | Source (Pinned Revision) | Verdict | Verification | Verified Anchors | Key Finding / Local `C27-r3` Catch |
|---|---|---|---|---|---:|---|
| **`intake-2753`** | Update | `ggml-org/llama.cpp#32520` (merged `5b1ba66b`, 2026-12-01) | `adopt_patterns` | `dive-verified` | 3 | Rebased onto `#33063` (dropped warp shuffle, shrank `10.6 -> 4.2 KB`, `+31/-3`). **`C27-r3` already avoids whole-cache F16 conversion at `np4`** via `UP-FAROWS-HIP` + `KPF-41 FAROWS-INPLACE`, but hides 3 real gaps: `RF7` disabled when `rows != nullptr` (`fattn-gqa-verify.cu:1825`), `r7` parity rejecting `np4` plain `n_q=1` `Q8_0` decode (`fattn.cu:1662`), and `D=64/128` VEC gather + `D=512` MMA F16 conversion. |
| **`intake-3037`** | Update | `ggml-org/llama.cpp#33187` (merged `019951ec`, 2026-11-30; fastdiv `0ad82ed9`) | `adopt_patterns` | `dive-verified` | 4 | Fastdiv (`23.9 -> 18.2 us`) was commit `0ad82ed9` folded into `#33187` (not a separate PR). Direct `C27-r3` consumers: DS41 KV compression (`deepseek41.cpp:680-683`) & Inkling-2 DSpark (`dflash-inkling2.cpp:250-252`). Found **two local bugs**: `sumrows.cu:19-47` bypasses `sum_rows_f32_cuda` (naive cherry-pick misses `SUM_ROWS`) and CPU `ggml_compute_forward_sum_rows_f32` (`ops.cpp:1579`) is hard-coded **single-threaded** (idling 95/96 Zen 5 cores). |
| **`intake-1400`** | Steering | `arXiv:2608.20711v1` (AsmEvo, v1 unchanged) | `worth_investigating` | `dive-verified` | 0 *(preserved)* | Keep CDNA3-only limits & HSACO-rewrite ban intact. `check_hip_kernel_resources.py` (`f465e0aa`) already unbundles `.hip_fatbin`/`.co` blobs (`L916-1082`); adding opt-in read-only `--disasm-audit` (`llvm-objdump -d --mcpu=gfx90a`) audits `s_waitcnt`/MFMA overlap/VGPR cliffs at zero GPU cost. Zen 5 analog: `llvm-objdump` + `llvm-mca -mcpu=znver5`. |
| **`intake-3229`** | New | `justrach/nanoattention` (`HEAD f90a5e83`, `v0.3.4` tag `a542450c` -> `b5f30899`) | `adopt_patterns` | `dive-verified` | 8 | Single-sync `Verify+Accept+Commit+Propose`, Lean 4 `ring_cap = window + block_size` disjointness theorem (`Speculative.lean:294-313`, 83 contracts = 65 Inkling + 18 Speculative, integer-only), in-TG split-K (`S=4`), dual-table MoE (`mk_moe_finish_tiles<2u>`), AngelSpec D-cut, MAP-Elites QD (`64.02@<=4K` vs `60.98@16K`). **`C27-r3` currently pays 2–3 host-GPU syncs + host `features_buf` D2H/H2D per DFlash2/DSpark cycle (`common/speculative.cpp:1870-1903`).** |
| **`intake-3230`** | New | `inline:operator-paste-2026-12-01-rachpradhan-nanoattention-v034` | `worth_investigating` | `stage1-unverified` | 0 | Quarantined X thread reconciled against `intake-3229`: **`Splash 1.7.4` (`138.5 / 147.9 tok/s`) and `28.6 -> 27.7 ms` cycle pair are NOT in the repo**; `"36 configs"` conflates 36 occupied grid cells from **7 trials** (`inkling-qd/trials.jsonl`, 2026-11-24); `152.21` is idle pre-bump (`147.79` under CI). |
| **`intake-3233`** | New | `arXiv:2611.36044v1` (Sarvam AI, Causal MXFP8 Attention) | `adopt_patterns` | `dive-verified` | 8 | Cross-token 32-row V-scale blocks leak masked future tokens (`100%` of at-risk pairs changed under $2^{10}$ suffix-V). Token-local boundary scales folded into $R_{i,j} = 256 p_{i,j} s_j^V$ cuts 32K Qwen3-4B top-1 flips `0.416% -> 0.021%` (vs `0.015%` BF16). **`C27-r3` `-fa on` (`v_trans=false`) lays out V along `head_dim` (`llama-kv-cache.cpp:1489-1496`) -> structurally immune today!** Adopt INT8/VNNI boundary scale-folding for any future token-axis KV layout + two-test causality gate for `INF-80`/KLD. |

**Total new verified raw anchors stored in `/mnt/raid0/llm/state/vidya/raw-anchors`:** **23 / 23** (`verify_source_anchor` `(True, "verified")` with claim-numeric check; 0 `anchor_mark` fields; 12 raw artifacts).

---

## 1. UPDATE `intake-2753` — `llama.cpp` PR `#32520`: CUDA `kv_rows` in `fattn-vec`

- **URL:** `https://github.com/ggml-org/llama.cpp/pull/32520`
- **Merged Commit:** `5b1ba66b59ef0e53d614ef525e6c1541855d3ca2` (2026-12-01T04:40:29Z, author `am17an`)
- **Diff Verified:** `/mnt/raid0/llm/tmp/intake-dec01-2026/stage1/pr32520.diff` (`4,266 B`, `+31/-3` across `ggml/src/ggml-cuda/fattn-vec.cuh`, `ggml/src/ggml-cuda/fattn.cu`, `tests/test-backend-ops.cpp`)

### 1.1 Delta vs. Prior 2026-11-21 Read (`952b2a44`)

When `intake-2753` was first dived on 2026-11-21 (head `952b2a44`), `#32520` was a `10.6 KB` patch implementing its own `use_kv_rows` template parameter in `fattn-vec.cuh` with a **warp-shuffle `row_lane` broadcast** (`__shfl_sync` over 32-row chunks of `rows[]`). Between 2026-11-21 and merge on 2026-12-01:

1. **Rebased onto merged PR `#33063`** (`ggml/CUDA+HIP: Flash Attention with indexed bias`), which had already added `use_kv_rows` and `indexed_bias` template slots into `flash_attn_ext_vec` using direct per-iteration `rows[k_VKQ_0 + i_KQ]` / `rows[k_VKQ_0 + k]` global loads.
2. **Warp shuffle dropped:** `#32520` shrank to `+31/-3` lines, keeping only:
   - Instantiation of `flash_attn_ext_vec<D, 1, type_K, type_V, false, false, true>` when `cols_per_block == 1 && !use_logit_softcap && dst->src[5] != nullptr`.
   - The `vec_rows` dispatch check in `ggml_cuda_get_best_fattn_kernel()` (`fattn.cu:765-788`).
   - Decode tests in `tests/test-backend-ops.cpp` (`1/3/8` slices across `F16`/`BF16`/`Q8_0`/`Q4_0` at `D=256, GQA=12` and `D=128, GQA=4`).

```text
<<<SOURCE-QUARANTINE: https://patch-diff.githubusercontent.com/raw/ggml-org/llama.cpp/pull/32520.diff>>>
if (!(GGML_CUDA_CC_IS_NVIDIA(cc) && turing_mma_available(cc) && mask)) {
    return BEST_FATTN_KERNEL_NONE;
}
float logit_softcap = 0.0f;
memcpy(&logit_softcap, (const float *) KQV->op_params + 2, sizeof(float));

// the vec kernel reads quantized/bf16/f8 K/V in place, the MMA kernel would convert the whole cache to f16
// only for K/V pairs with a compiled vec kernel, the f16 fallback of the vec kernel also converts the whole cache
const bool vec_rows = n_kv % FATTN_KQ_STRIDE == 0 &&
    (K->type != GGML_TYPE_F16 || V->type != GGML_TYPE_F16) && K->type != GGML_TYPE_F32 && V->type != GGML_TYPE_F32 &&
    Q->ne[1] == 1 && logit_softcap == 0.0f && ggml_cuda_get_fattn_vec_case(Q->ne[0], K->type, V->type) != nullptr;
if (vec_rows) {
    return BEST_FATTN_KERNEL_VEC;
}
return Q->ne[0] != 40 && Q->ne[0] != 72 ? BEST_FATTN_KERNEL_MMA_F16 : BEST_FATTN_KERNEL_NONE;
<<<END-SOURCE-QUARANTINE>>>
```

3. **Benchmark & Review Nuances:**
   - Pre-rebase (warp shuffle, Qwen3-4B Q4_K_M, RTX PRO 6000, `-np 2 -kvu`, 34k idle tokens): `q8_0` `3.14/7.97 -> 3.01/3.02 ms/tok`; `bf16` `2.94/9.10 -> 2.76/2.77 ms/tok`; `f16` `2.83/2.83 -> 2.84/2.83 ms/tok`.
   - Post-rebase (`#33063` direct `rows[]` lookup, 41k idle tokens, median of 3): `q8_0` `2.98` empty / `3.08` idle ms/tok (`+0.10 ms` idle penalty vs `+0.01 ms` earlier); `bf16` `2.75 / 2.76 ms/tok`; `test-backend-ops -o FLASH_ATTN_EXT`: `4613/4613` pass.
   - **Review catch by `diabluz`:** `D=512` (Gemma-4 global layers / DeepSeek-V4.1 MLA) has **no compiled vec kernel** in `ggml_cuda_get_fattn_vec_case` (only `{64, 128, 256}`), so `vec_rows` evaluates `false` and falls straight back to `MMA_F16` + whole-cache F16 conversion. `diabluz` cited open PR **`#31802`** (fused `q8_0`/`q4_0`/`f8_e4m3` dequant inside MMA FA) as the general solution for `D=512` and multi-query batches (`Q->ne[1] > 1`).
   - **Upstream HIP status:** `GGML_CUDA_CC_IS_NVIDIA(cc)` returns `BEST_FATTN_KERNEL_NONE` on all AMD GPUs for bias-free `kv_rows`.

### 1.2 Critical Local Audit: Frozen `v10` vs. Champion `C27-r3` (`dc7f6eb49`)

Answering the operator's exact question: **Does our fork's `Q8_0` KV decode at `np4` (`INF-48 RF7-MULTISEQ`, `C26`/`C27` `INF-65`) already avoid the full F16 conversion, or did merged `#32520` add something we still lack?**

- **Frozen `v10` (`ffc1bac82`):** Zero `kv_rows` support (`fattn.cu` has neither gather nor in-place row lists).
- **Champion `C27-r3` (`dc7f6eb49`) — NO whole-cache F16 conversion at `np4`:**
  1. Our `UP-FAROWS-HIP` gather path (`fattn.cu:1600-1768`) gathers **raw quantized K/V bytes** (preserving `Q8_0`/`Q4_0` type, zero F16 upcast) into a compact contiguous staging buffer when dispatching to `VEC` or `GQA_VERIFY`.
  2. Better still, **`KPF-41 FAROWS-INPLACE`** (`GGML_CUDA_FA_ROWS_INPLACE`, default **ON** since C18, `fattn.cu:1177-1203, 1673-1707`) already passes the `int32_t * rows` list directly into `BEST_FATTN_KERNEL_GQA_VERIFY` (`fattn-gqa-verify.cu:2018-2024`, `D=256`, `F16`/`Q8_0` K/V), reading quantized K/V rows **in-place** and gathering only the tiny `F16` mask.
- **HOWEVER, inspecting `dc7f6eb49` surfaced THREE concrete gaps we STILL have:**
  1. **`INF-48 RF7` is silently disabled whenever `FAROWS-INPLACE` engages (`fattn-gqa-verify.cu:1825, 1928-1929`):**
     - Line 1825 hard-gates `const bool rf7 = gv_vattn_rf7() && rows == nullptr && ...;`
     - Lines 1928–1929 disable `pd > 1` prefetch depth and `lds_alias` whenever `rows != nullptr`.
     - Consequence: under unified KV (`-kvu`) with `FAROWS-INPLACE=1`, speculative verify at `np4` gets in-place row reads **or** `RF7` wave-streaming, **never both**.
  2. **`np4` plain single-token `Q8_0` decode (`Q->ne[1]=4`, `S=4`, `T=1`, `D=256`) hits a kernel-parity rejection (`fattn.cu:1662`):**
     - On the dense unified call, `rows_are_seqs` causes `fattn-gqa-verify.cu:1784` to reject `GQA_VERIFY`, so dense picks `BEST_FATTN_KERNEL_VEC`.
     - On the per-slice gathered probe `p.dst` (`T=1, S=4, n_seq=1`), `gv_min_nq(GGML_TYPE_Q8_0) == 1` (`fattn-gqa-verify.cu:56-62`) causes `p.dst` to pick `BEST_FATTN_KERNEL_GQA_VERIFY`.
     - The `r7` kernel-parity check (`fattn.cu:1662`: `gathered_k != dense_k`) therefore **rejects both gather and in-place** and drops `np4` plain `Q8_0` decode back onto dense `VEC` scanning the full unified KV cache!
  3. **`D=64/128` (`VEC`) and `D=512` (`MMA_F16`):**
     - `fattn-vec.cuh` has no side-channel `use_kv_rows` template specialization, so `D=64/128` still copies raw K/V bytes before running `VEC`.
     - `D=512` (Gemma-4 global / DeepSeek-V4.1 MLA) dispatches to `MMA_F16`, which converts the gathered K/V rows to `F16`.
  4. **Fork ABI constraint:** Upstream `#32520` reads `kv_rows` from `dst->src[5]`, which **collides with our fork's H12/QSA `src[5]/src[6]` slots**. Any port MUST keep our C13 side-channel pointer instead of cherry-picking `#32520` verbatim.

### 1.3 Dual-Hardware Evaluation (MI210 `gfx90a` vs. EPYC 9655 `Zen 5`)

| Target | Architectural Fit & Principle Extraction | Action |
|---|---|---|
| **MI210 (`gfx90a`, wave64, 64 KiB LDS, `1.6 TB/s`)** | Direct `rows[k]` global loads inside `fattn-vec` / `gv7_fattn_kernel` hit L1/L2 scalar cache cleanly (4B/row index across wave64 = 1 cache line per 16 KV rows, zero LDS cost, zero `__shfl` cross-lane overhead — in fact wave64 has no 32-lane warp shuffle without DPP/LDS anyway, so `#33063`'s direct `rows[]` load is *strictly better* on `gfx90a` than `#32520`'s original warp shuffle). Wiring `template<bool ROWS>` into `gv7_fattn_kernel` (`RF7`) + resolving the `np4` `n_q=1` `Q8_0` `r7` parity mismatch eliminates both residual `np4` unified-KV penalties without adding VGPR pressure. | **Smoke-test candidate:** (1) add `ROWS` template to `gv7_fattn_kernel`; (2) fix `np4` `n_q=1` `Q8_0` `r7` parity; (3) track `#31802` for `D=512` in-place MMA dequant. |
| **EPYC 9655 (`Zen 5`, Era `E22`, `539 GB/s` DDR5-5600)** | CPU serving in our stack is non-unified (`-np 1` / isolated slots, no unified KV compaction overhead). Furthermore, indirect `rows[k]` gather defeats Zen 5 hardware L1/L2 stream prefetchers on sequential DDR5 bursts. | **Decline** CPU `kv_rows` indirection; keep contiguous per-slot KV layout on Zen 5. |

---

## 2. UPDATE `intake-3037` — `llama.cpp` PR `#33187`: Short-Row `soft_max` & `sum_rows` + Fastdiv

- **URL:** `https://github.com/ggml-org/llama.cpp/pull/33187`
- **Merged Commit:** `019951ec44642d01783fe98dfbb01b575deb7c1b` (2026-11-30T17:32:17Z, author `ServeurpersoCom`, `+111/-0` across `reduce_rows.cuh`, `softmax.cu`, `sumrows.cu`, `tests/test-backend-ops.cpp`)
- **Exact Fastdiv Attribution:** The `"fastdiv follow-up"` (`23.9 -> 18.2 us`) is **commit `0ad82ed992b45820f87dedbf4b24cf5b6d5168b0` INSIDE PR `#33187`** (squash-merged into `019951ec`), NOT a separate PR. All 3 PR commits:
  1. `68c684dbadd387d352cfe3eafea0aefb5d4ede25`: One-thread-per-row `soft_max_f32_short` and `reduce_rows_f32_short` (`256` threads/block, `ncols <= 8`) keeping the row in registers (`float vals[8]`), zero warp/block reduction.
  2. `0ad82ed992b45820f87dedbf4b24cf5b6d5168b0`: Replaces 64-bit `/` and `%` row-index decomposition in `soft_max_f32_short` with precomputed 32-bit `init_fastdiv_values` + `fastdiv`/`fastmodulo` (`params.nrows_x <= INT_MAX`), cutting 3.4M rows of 4 (no mask) from **`23.9 -> 18.2 us` (`-23.8%`)**.
  3. `ce57ccaef050e9960506980d397cb71c230f340e`: Adds broadcast-mask short-row test coverage (`ne12 < ne02`, `ne13 < ne03`).

```text
<<<SOURCE-QUARANTINE: https://github.com/ggml-org/llama.cpp/commit/68c684dbadd387d352cfe3eafea0aefb5d4ede25.patch & 0ad82ed992b45820f87dedbf4b24cf5b6d5168b0.patch>>>
With ncols <= 8 each thread now handles a whole row. On 3.4M rows of 4, soft_max goes from 1550 to 24 us and sum_rows from 1549 to 11 us. Hy4 flash decode goes from 66 to 87 t/s at 8k context, from 39 to 73 t/s at 32k and from 17 to 48 t/s at 107k.
...
The one thread per row soft_max spent more time in its 64-bit row index divisions than on the row itself. On 3.4M rows of 4 without mask, soft_max goes from 23.9 to 18.2 us.
<<<END-SOURCE-QUARANTINE>>>
```

Related PRs observed in `#33187` thread: `#32960` (Hy4 flash DSA iSWA model motivating 3.4M 4-col rows), `#33189` (Metal sibling), `#33197` (Vulkan sibling, open).

### 2.1 Critical Local Audit (`C27-r3` `dc7f6eb49`)

Inspecting `C27-r3` revealed **both direct workload consumers and two severe local defects**:

1. **Direct Short-Row Consumers in Our Fork:**
   - **DeepSeek-V4.1-Flash (`DS41`, `INF-77`) KV Compression (`src/models/deepseek41.cpp:678-684`):** Runs `ggml_soft_max` + `ggml_sum_rows` over `ne0 = ratio` across `[ratio, n_embd_head, n_blocks]` on every compressed KV block.
   - **Inkling-2 DSpark Feature Mixing (`src/models/dflash-inkling2.cpp:250-252`):** Runs `ggml_soft_max` + `ggml_sum_rows` over `ne0 = ntarget` (typically `<= 8`).
2. **GPU Defect #1 (`sumrows.cu:19-47` Bypass Bug):**
   - Upstream `#33187` adds the short-row branch inside `sum_rows_f32_cuda`.
   - In our `C27-r3` (`dc7f6eb49`), `ggml_cuda_op_sum_rows()` (`sumrows.cu:19-47`) **duplicates the grid/block launch directly and never calls `sum_rows_f32_cuda()`**! A naive cherry-pick of `#33187` would leave `GGML_OP_SUM_ROWS` stuck on the old block-per-row kernel.
3. **GPU Defect #2 (`reduce_rows.cuh:20` 32-bit Overflow):**
   - `const int64_t row = ...; x += row * ncols;` — `row * ncols` in `#33187` uses `int64_t`, whereas our existing `reduce_rows.cuh:20` computes `int` multiplication (`row * ncols`), risking silent overflow above $2^{31}$ floats on multi-million-row indexer tensors.
4. **Fastdiv Helpers Already Present:**
   - `C27-r3` `ggml/src/ggml-cuda/common.cuh:934-969` already defines `init_fastdiv_values`, `fastdiv`, and `fastmodulo` identically to upstream.
5. **CRITICAL Zen 5 CPU Defect (`ggml/src/ggml-cpu/ops.cpp:1579`):**
   - `ggml_compute_forward_sum_rows_f32()` starts with:
     ```cpp
     if (params->ith != 0) {
         return;
     }
     ```
   - `GGML_OP_SUM_ROWS` on CPU is **hard-coded single-threaded**, idling **95 of 96 Zen 5 cores** on multi-million-row short-row tensors (e.g., DS41 CPU KV compression)!

### 2.2 Dual-Hardware Evaluation (MI210 `gfx90a` vs. EPYC 9655 `Zen 5`)

| Dimension | MI210 (`gfx90a`, CDNA2 wave64) | EPYC 9655 (`Zen 5`, AVX-512, `539 GB/s` DDR5-5600) |
|---|---|---|
| **Current Waste on `ncols = 4`** | Block-per-row with `WARP_SIZE=32` still executes on a **64-lane wavefront**: 60 of 64 lanes (`93.75%`) are masked off, plus 1 block/row saturates CU dispatch queues on 3.4M rows. | `sum_rows` runs on **1 thread of 96 cores** (`ops.cpp:1579`), and inner loop over `ne00 = 4` uses only 4 of 16 lanes in a 512-bit ZMM register (`75%` SIMD waste) + scalar tail overhead. |
| **Optimal Mapping & Threshold** | One thread per row (`256` threads = 4 wave64s/WG) eliminates all LDS/wave reductions and saturates 104 CUs. With `float vals[SHORT_NCOLS]`, total VGPRs stay `<= 32` (max **8 waves/SIMD** on `gfx90a` ArchVGPRs) up to **`ncols <= 16`**. However, adjacent lanes step by `ncols * 4 B`, so `64 B` L1 cache-line coalescing degrades above `ncols = 8` for scalar loads. **Action:** sweep `ncols <= 8` scalar vs `ncols <= 16` with `float4` (`16 B`) vectorized loads when `ncols % 4 == 0` and 16B-aligned; keep `fastdiv`/`fastmodulo` for 4D broadcast masks. | 1. **Remove `if (params->ith != 0) return;`** and partition outer rows (`ir = ne01 * ne02 * ne03`) across `params->nth` threads (`ir0..ir1`) so all 96 cores scale across NPS4 DDR5 channels (`539 GB/s`).<br>2. For `ne00 in {4, 8, 16}`, process **16 rows at once** in AVX-512 ZMM registers (4×4 or 16×4 transpose/gather-free horizontal reduction via `vaddps`/`vmaxps` + fast vectorized `expf`), recovering full 16-lane ZMM throughput. |

---

## 3. RE-ENCOUNTER / STEERING `intake-1400` — `arXiv:2608.20711v1` (AsmEvo)

- **URL:** `https://arxiv.org/abs/2608.20711` (`v1` unchanged from 2026-09-15 dive; no new claims minted; preserves all existing anchors in `intake_index.yaml`).
- **Binding `reader_should_conclude` Limits Preserved Unchanged:**
  - Measured exclusively on **CDNA3** (`MI308X` / `MI300X`: 30 KernelBench kernels `1.35x` geomean, `5.1%` commit rate = `137.8` attempts / `7.0` commits per kernel at `12 h x 4 GPU` workers with Claude Opus 4.8; AITer `1.09x` / Triton `1.18x`).
  - **Zero `gfx90a` / CDNA2 data**, single-kernel latency only (not serving tok/s), no compiler-flag ablation, tolerance-based float check (`cos >= 0.9999`, $L_\infty \le 10^{-3}$, not bitwise), **no code released**.
  - **Post-compile HSACO binary rewriting remains permanently DECLINED** under our frozen-kernel / commit+recipe champion governance.

### 3.1 Critical Local Audit: Pairing AsmEvo's Static Audit Concepts with `check_hip_kernel_resources.py` (`f465e0aa`)

Auditing `/workspace/repos/epyc-inference-research/scripts/utils/check_hip_kernel_resources.py` (all 1,586 lines) shows it **already implements the hardest half of AMDGPU code-object inspection**:
- **Code-Object Extraction (`L916–1082`):** Extracts `.hip_fatbin*` sections via `objcopy` and unbundles `hipv4-amdgcn-amd-amdhsa--gfx90a` code objects (`.co` ELF64) via `/opt/rocm/llvm/bin/clang-offload-bundler --unbundle`, plus direct `.rodata` embedded `EM_AMDGPU` scanning.
- **Exact `gfx90a` Metadata & Occupancy Model (`L50–450`):** Parses `.note` AMDGPU PAL/HSA metadata via `llvm-readelf --notes` and computes exact CDNA2 occupancy under the unified `512` ArchVGPR + AccVGPR register file (`8`-reg allocation granularity, `4`-reg `accum_offset` alignment), `800` SGPRs, and `64 KiB` LDS.

**What AsmEvo adds cleanly — strictly READ-ONLY (zero HSACO modification, zero GPU time):**
Add an opt-in `--disasm-audit` pass to `check_hip_kernel_resources.py` that pipes the **already-unbundled `.co` objects** through `/opt/rocm/llvm/bin/llvm-objdump -d --mcpu=gfx90a` and extracts four static diagnostic signals per hot kernel (`MMQ`, `MMVQ`, `fattn-gqa-verify`, `fattn-vec`, `inkling2-fuse`):

1. **`s_waitcnt` Serialization Density & Placement:** Count `s_waitcnt vmcnt(0)` and `s_waitcnt lgkmcnt(0)` stalls inside inner loops (backward-branch basic blocks = AsmEvo's *hot-window* heuristic) vs. pipelined `vmcnt(N>0)` / `lgkmcnt(N>0)` partial waits. Flags where HIP compiler scheduling serialized global/LDS loads instead of overlapping them with `v_mfma_*`.
2. **MFMA-to-Memory-Load Interleaving Ratio:** In each hot loop body, measure the ratio of `v_mfma_*` issue cycles to `global_load_*` / `buffer_load_*` / `ds_read_*` instructions and max consecutive stall-free MFMA runs — directly identifying whether a kernel needs source-level `__builtin_amdgcn_sched_group_barrier` or deeper K-prefetching (never binary editing!).
3. **`v_accvgpr_{read,write}` Transfer Overhead (`gfx90a`-specific):** CDNA2's unified ArchVGPR/AccVGPR file still incurs explicit `v_accvgpr_read_b32` / `v_accvgpr_write_b32` moves when the compiler fails to keep MFMA accumulators resident in AccVGPRs; auditing these counts flags register-class thrashing invisible to `llvm-readelf --notes`.
4. **Occupancy Cliff Headroom & Spill Verification:** Pair exact VGPR/AGPR/LDS counts with instruction-level `scratch_load`/`scratch_store` counts and print exact headroom to the next CDNA2 occupancy cliff (`+N VGPRs` or `+K KiB LDS` until wave/SIMD drops, e.g., `4 -> 3` or `2 -> 1`).

**Binary-K0 Differential Verification Principle:** Already mirrored in our `verify_kernel_store.sh` + `FA_ROWS_INPLACE_VERIFY` bitwise parity checks; keep **bitwise / KLD** gates rather than relaxing to AsmEvo's `1e-3` tolerance.

### 3.2 Zen 5 EPYC 9655 Analog (Era `E22-cpu-membw-ddr5-5600-20261129`)

At `539 GB/s` DDR5-5600, several `libggml-cpu.so` quantized decode microkernels (`IQ3_S` VBMI, `MXFP4` ZMM, `Q8_0` VNNI) transition from pure memory-bound to **compute / front-end / shuffle-port bound**. The exact zero-runtime-cost static analog of `--disasm-audit` on Zen 5 is a read-only `llvm-objdump -d --disassemble=<symbol> libggml-cpu.so` -> hot-loop extractor -> **`llvm-mca -mcpu=znver5`** audit reporting:
- Predicted IPC & cycles/iteration vs. theoretical Zen 5 dual-512b FMA/shuffle/VNNI throughput;
- Execution port saturation (FP0/1/2/3 shuffle vs. FMA imbalance on `vpermb`/`vpshufb` LUT dequants);
- ZMM register spills (`vmovups`/`vmovdqu64` stack traffic) inside the inner K-loop.

---

## 4. NEW `intake-3229` (`justrach/nanoattention`) & NEW `intake-3230` (Quarantined X Thread)

- **Repo URL (`intake-3229`):** `https://github.com/justrach/nanoattention`
- **Pinned SHAs (verified in `/mnt/raid0/llm/tmp/intake-dec01-2026/stage2/clones/nanoattention`):**
  - `HEAD` (`main`): `f90a5e830e048662a6899ab2a1f21d59ea5bea40`
  - Annotated tag `v0.3.4`: `a542450cbaacf052a6907490a893bf0d2a141486` -> commit `b5f30899256a62a8095a61c06825faefade18c99`
- **Inline X Thread (`intake-3230`):** `inline:operator-paste-2026-12-01-rachpradhan-nanoattention-v034` (`verification: stage1-unverified`, 0 anchors, quarantined).

```text
<<<SOURCE-QUARANTINE: inline:operator-paste-2026-12-01-rachpradhan-nanoattention-v034 (operator-supplied X thread summary)>>>
@rachpradhan (2026-11-30 07:12–07:13 UTC, root + 7 self-replies):
- Inkling 2 Mini hits 152.2 tok/s on M3 Ultra (1.41x vs v0.3.2 107.9 tok/s, 6/6 exact greedy parity) in native Zig+Metal.
- "36 configs were searched with MAP-Elites" after v0.3.2; non-speculative "Short code: 64.0 tok/s. 16K: 61.0".
- Same-M3-Ultra comparison: MLX (no draft) 29.5 tok/s; Splash 1.7.4 (DFlash 2) 138.5 / 147.9 tok/s; nano v0.3.4 152.2 tok/s; 4K coding 129.8 tok/s; 32K context 92.4 tok/s (+21% vs v0.3.2).
- v0.3.3 (107.9 -> 149.8 tok/s): Q8 drafter, 1-dispatch split-K, fused MoE tables, async flushes.
- v0.3.4: single GPU wait per spec cycle (Verify(k)+Accept+Commit(k)+Propose(k+1)), cycle latency 28.6 -> 27.7 ms, 83 Lean 4 contracts.
<<<END-SOURCE-QUARANTINE>>>
```

### 4.1 Source-Verified Mechanisms in `justrach/nanoattention`

1. **Single-Sync Speculative Pipelining (`src/mega/dflash2.zig:1769-1863`, `src/mega/dflash2.metal:952-1038`, `src/metal.m:719-744`):**
   - Instead of synchronizing after target verify, reading accepted tokens on host, launching draft context commit, synchronizing/launching draft propose, and waiting again, `v0.3.4` encodes the **entire next cycle into a single Metal command buffer** with **one wait (`fm_d2_finish_split`)**:
     1. `target.forwardAsync(verify_size)` computes target logits and captures target hidden taps into a **device-resident** tap buffer.
     2. A **1-thread GPU kernel** `df_accept_and_prepare` (`dflash2.metal:952-1038`) compares target argmax against proposed tokens, computes `acc` & `kept = acc + 1`, writes `pipe_state[0..3] = {p.pos + kept, safe_bonus, acc, kept}`, and stages `[safe_bonus, mask, ...]` in `draft_arena`.
     3. `commitContext(target.ctx, verify_size, false)` commits all `verify_size` target tap frames speculatively into the draft SWA ring buffer **without waiting to know `kept`**.
     4. `proposeCore(..., dynamic_pos=true)` dispatches dynamic-position draft kernels (`*_dyn`) that read `pipe_state[0]` on-device for RoPE & ring write offsets.
     5. Host calls `finishWaitSplit` **once** per speculative cycle.
   - **Limitation:** Strictly **single-sequence, greedy argmax only** (no stochastic rejection sampling, no multi-slot batching).

```text
<<<SOURCE-QUARANTINE: https://raw.githubusercontent.com/justrach/nanoattention/f90a5e830e048662a6899ab2a1f21d59ea5bea40/src/mega/dflash2.metal>>>
pipe_state[0] = p.pos + kept;
pipe_state[1] = safe_bonus;
pipe_state[2] = acc;
pipe_state[3] = kept;
draft_arena[p.y] = safe_bonus;
<<<END-SOURCE-QUARANTINE>>>
```

2. **Lean 4 Contracts & Exact SWA Ring Disjointness Theorem (`proofs/Speculative.lean`, `proofs/Inkling.lean`):**
   - Verified counts in cloned repo (Std-only, zero `sorry`):
     - `proofs/Inkling.lean`: **59 public + 6 private = 65** theorems.
     - `proofs/Speculative.lean`: **18** public theorems (note `proofs/README.md:282` has a minor stale count of `17`).
     - Sum = **83 contracts** cited for Inkling + Speculative (`215` across all `proofs/*.lean` files).
   - **Key theorem (`proofs/Speculative.lean:294-313`):** `speculative_commit_ring_disjoint` proves that for $0 < \text{window}$ and $1 \le \text{kept} \le \text{verify} \le \text{blockSize}$, sizing the draft SWA ring to **`ring_cap = window + blockSize`** guarantees every speculative overwrite slot `r` in `[kept, verify)` maps to a ring index strictly disjoint from every live sliding-window read `livePos` in `[ctxPos + kept + 1 - window, ctxPos + kept)`. That is why `commitContext(verify_size)` before knowing `kept` cannot corrupt live SWA reads!
   - **Scope boundary (explicitly stated in repo):** Integer indexing, tile bounds, schedule invariants, and bit-decode layouts ONLY — **NOT** floating-point parity, GPU memory-ordering coherence, or runtime speedup.

3. **`v0.3.3` Kernel & Speculative Advances:**
   - **Default on-load Q8 drafter quantization (`dflash_quant = 1`):** Preserves `6/6` exact greedy parity while halving drafter weight traffic.
   - **Single-dispatch in-threadgroup split-K MMA (`mk_bf16_mma_m8n8_intg_splitk`, `dflash2.metal:346-420`):** `S=4` SIMD groups partition `K` inside one threadgroup and reduce partial sums in threadgroup (LDS) memory — **zero second reduction dispatch, zero global scratch buffer**.
   - **Hybrid Dual-Table Grouped MoE (`mk_moe_finish_tiles<2u>`, `inkling_fast.metal:4877-4960`):** Emits BOTH primary quad (`bm=4`, `n_cur in 1..4`) and secondary pair (`bm=2`, `n_cur in 1..2`) expert tile tables in **zero extra dispatches**.
   - **AngelSpec `D-cut` (`dflash2.zig:177-260`):** Online training-free verification truncation choosing $r^* = \arg\max_r \frac{U(r)}{t_{\text{draft}} + t_{\text{verify}}(r)}$ with EMA-tracked per-depth verify latencies — directly addressing MoE verify-cost scaling as active expert union expands with $r$.
   - **LoopCD / Resident Megakernel:** Repo explicitly notes (`README.md:205`) that resident single-dispatch execution was *slower* than staged execution on M3 Ultra.

4. **MAP-Elites Quality-Diversity Kernel Archive (`docs/QD.md`, `benchmarks/inkling-qd/elites.md`):**
   - Niche key: `(objective, prompt_length_bucket, dispatch_bin, family)`.
   - **Admission gate:** Bit-identical (`max=0`, `8/8`, `greedy=eq`) against a pinned single-dispatch reference.
   - **Replacement rule:** Interleaved `>= 3`-round A/B timing; challenger replaces elite only if median gain exceeds $\max(1\%, 2 \times \text{elite\_spread})$.
   - **Measured regime crossover (Inkling 2 Mini non-speculative decode):** `qwegn-full` wins `<= 4096` (`64.02 tok/s`), whereas `qwegn-qkvr` wins `<= 16384` (`60.98 tok/s`) and `> 16384` (`57.61 tok/s`) — proving a single global champion leaves `+3–5%` on the table across context buckets.

### 4.2 Claim-by-Claim Reconciliation: `intake-3230` (X Thread) vs. `intake-3229` (Repo)

| Claim in `intake-3230` (Quarantined X Thread) | Status vs. `intake-3229` Repo | Exact Repo Evidence / Discrepancy |
|---|---|---|
| `152.2 tok/s` (`1.41x` vs `107.9 tok/s`, `6/6` greedy parity) | **CONFIRMED WITH CAVEAT** | `benchmarks/inkling-eval-v034-idle.md` & `README.md:380-387`: `152.21 tok/s` (`3p_off`, `2.58x`, `mean_step 4.63`, `6/6`, `0` leaks) was measured on an **idle pre-bump `0.3.3` Item #6 tree**; post-bump CI-contended `v0.3.4` strict check was **`147.79 tok/s`** (`3p_hidden` = `144.98`). Baseline `107.90 tok/s` is `v0.3.1` (`inkling-eval-v031.md`), not `v0.3.2`. |
| `MLX (no draft) 29.5 tok/s`; `4K 129.8`; `32K 92.4 (+21%)` | **CONFIRMED** | `README.md`: MLX `29.5`, `4K+` `129.78`, `32K` needle (`3p_hidden`, auto LSA) `92.37 tok/s` (`+21.1%` vs `v0.3.2` `76.25`). |
| **`Splash 1.7.4 (DFlash 2)` `138.5 / 147.9 tok/s`** | **NOT-FOUND-IN-SOURCE** | **Zero occurrences anywhere in `justrach/nanoattention`**. Exists ONLY in quarantined X thread `intake-3230`. |
| **`"36 configs were searched with MAP-Elites"` after `v0.3.2`; `Short 64.0, 16K 61.0`** | **PARTIAL / NARROWED** | `64.02` & `60.98 tok/s` crossover is CONFIRMED in `benchmarks/inkling-qd/elites.md`, **but `benchmarks/inkling-qd/trials.jsonl` contains only 7 trials (dated 2026-11-24, `v0.2.0`) occupying 36 grid cells** (6 families × 6 cells), NOT 36 distinct configs searched after `v0.3.2`. |
| **Single GPU wait cycle time `28.6 -> 27.7 ms`** | **NOT-FOUND-IN-SOURCE** | Exact `28.6 -> 27.7 ms` pair does not appear in repo eval JSONs; computed 6-task weighted cycle (`3p_off`) is **`31.35 -> 30.41 ms` (`-0.94 ms/cycle`)**. |
| `83 Lean 4 contracts` | **CONFIRMED WITH SCOPE CAVEAT** | `65` (`Inkling.lean`: 59 pub + 6 priv) + `18` (`Speculative.lean`) = `83` theorems (`215` total across `proofs/`). Integer indexing/schedule invariants ONLY — not FP parity or speedup. |
| `v0.3.3` Q8 drafter, 1-dispatch split-K, fused dual-table MoE, AngelSpec `D-cut` | **CONFIRMED** | All verified verbatim in `dflash2.zig`, `dflash2.metal`, and `inkling_fast.metal`. |

### 4.3 Critical Local Audit (`C27-r3` `dc7f6eb49`) & Dual-Hardware Transferability

Auditing `common/speculative.cpp:1700-2025` in `/mnt/raid0/llm/llama.cpp-experimental` (`dc7f6eb49`) reveals concrete synchronization overhead in our `INF-50` DFlash2 / Inkling-2 DSpark loop:
- **Current sync count per speculative cycle:** **2–3 host-GPU synchronizations + a host-side `features_buf` D2H/H2D round-trip every cycle**:
  1. Target verify decode (`llama_decode`) -> host readback of target logits + hidden-state tap `features_buf` (Sync #1, D2H).
  2. Host greedy/rejection accept + draft context commit (`llama_decode` on `ctx_dft`) -> **explicit `llama_synchronize(ctx_dft)` at `common/speculative.cpp:1884` on Inkling-2 DSpark** (Sync #2) before launching draft propose (H2D tap upload + propose `llama_decode` -> Sync #3).
- **Transferable Blueprint Across Both Binding Hardware Targets:**

| Mechanism | MI210 (`gfx90a`, HIP, 64 KiB LDS, wave64) | EPYC 9655 (`Zen 5`, Era `E22`, `539 GB/s`) | Caveats / Boundaries |
|---|---|---|---|
| **1. Single-Sync Speculative Pipelining (`INF-50`)** | Keep target taps in a device-resident HIP buffer; launch a 1-wave `hip_accept_and_prepare` kernel writing `pipe_state[0..3]` + staging `[safe_bonus, mask...]`, followed by async `commitContext` + dynamic-pos `proposeCore` on ONE HIP stream with **1 `hipStreamSynchronize`** per cycle (eliminating 2 syncs + D2H/H2D on Inkling-2 DSpark). | No PCIe D2H/H2D penalty, but eliminates redundant `ggml_threadpool` barrier wakeups (`2-3` barriers -> `1` fused step) + avoids intermediate `features_buf` copy across NUMA nodes (keep taps pinned per-NPS4 domain). | Start with single-slot greedy (`np1`, `temp=0`). Multi-slot `np4` & stochastic rejection sampling require per-slot `pipe_state[slot]` + device Philox RNG or stay host-accepted. |
| **2. `ring_cap = window + block_size` SWA Ring Proof** | Directly applicable to Inkling-2 DSpark (`n_swa = 1025`, `block_size = 16` -> `ring_cap = 1041`): guarantees speculative commits before knowing `kept` can never clobber live SWA reads. | Identical ring-index arithmetic applies verbatim to Zen 5 CPU SWA KV rings. | Integer slot safety only; still requires bitwise/KLD parity check on outputs. |
| **3. AngelSpec `D-cut` Verification Truncation** | High value for MoE targets (`Inkling-2-Mini`, `DS41`) where active expert union grows sharply with batch `r`, inflating HBM expert-weight reads. Training-free EMA table of `t_verify(r)` picks optimal `r*` dynamically. | **Even higher relative payoff on Zen 5 (`539 GB/s`)**, where MoE active-expert DDR5 reads dominate verify latency (`t_verify(r)` rises steeply between `r=4` and `r=16`). | Preserves 100% exact greedy parity; requires zero model/drafter retraining. |
| **4. In-WG Split-K & Dual-Table MoE** | `64 KiB` LDS on `gfx90a` easily holds `S=4` wave64 partial tiles (`4 × 32 × 32 × 4B = 16 KiB`), collapsing 2-pass split-K skinny MMQ/BF16 GEMMs (`N <= 16..32`) into **1 HIP launch**. Dual-table MoE (`bm=4` + `bm=2`) removes a routing dispatch on low-token MoE verify. | Analog on Zen 5: L2-private K-blocking across threads with single barrier reduction, and grouped-GEMM microkernel dispatch choosing `mr=4` vs `mr=2` tiles from one shared routing pass. | Benchmark on actual C27-r3 skinny GEMM shapes (`N in {1,4,8,16}`) before replacing existing split-K. |
| **5. MAP-Elites Per-Niche Archive (`INF-06`/`INF-82`)** | Directly solves our `C26`/`C27` context-length crossover problem (e.g., `RF7 MT`, short-vs-long FA/MMVQ regimes) using `(objective, ctx_bucket, batch_bin, family)` cells, bitwise/KLD admission, and interleaved `>= 3`-round replacement requiring `> max(1%, 2x spread)`. | Directly applicable to Era `E22` NUMA/thread placement (`--interleave=all` vs NPS4 local/quarter/half across 24T/48T/96T and prompt/gen buckets). | Fits cleanly inside AKX/AutoKernel without touching frozen production kernels. |

---

## 5. NEW `intake-3233` — `arXiv:2611.36044v1`: Keeping MXFP8 Attention Causal

- **URL:** `https://arxiv.org/abs/2611.36044v1` (HTML: `https://arxiv.org/html/2611.36044v1`, `313,163 B`)
- **Authors:** Pushkar Patel, Romit Jain, Tejesh Bhalla (Sarvam AI)
- **Read Depth:** FULL (`2611.36044_clean.txt` + dedicated second pass over all figures, tables, equations, and Appendices A–D in `2611.36044_figs_eqs_tables.txt`).

### 5.1 Root Cause & Mathematical Mechanism

In OCP MXFP8 (`E4M3` payload + shared `E8M0` power-of-two scale per 32-element block), quantization blocks align along the **GEMM reduction dimension**:
- For $QK^\top$, reduction is along `head_dim` $D$, so each 32-element block belongs to **one token** (causal).
- For $PV$, reduction is along **sequence length $N$**, so stock NVIDIA Transformer Engine / cuDNN MXFP8 packs **32 consecutive tokens of the same feature column** into one shared `E8M0` scale block $s_{b,r}^V = 2^{\lceil \log_2(\max_{j \in \text{block } b} |V_{j,r}| / 448) \rceil}$.
- **Constructive counterexample (Section 2.4):** Query $i=47$ attends to completed block $[0,31]$ and boundary rows $[32,47]$, while $[48,63]$ are future-masked. If visible $V_{32,0} = 2^{-20}$ and future masked $V_{55,0} = 1$, the shared block scale jumps from $2^{-28}$ to $2^{-8}$ — pushing $V_{32,0}$ below the `E4M3` subnormal floor ($2^{-9}$) so it **rounds to zero**! A masked future token silently corrupts visible attention outputs.

```text
<<<SOURCE-QUARANTINE: https://arxiv.org/html/2611.36044v1 (Section 1 & Abstract)>>>
For query-key scoring, each group contains features from one token. For value aggregation, each group contains the same feature from 32 consecutive tokens (NVIDIA, 2026b). We call the corresponding 32 rows of V a value block. Each feature column has its own scale within that block... A future value at position 55 can therefore change how a visible value at position 32 is rounded. Query 47 can read this changed value even though position 55 remains masked.
...
On Qwen3-4B-Base at 32K context, our kernel reduces full-sequence versus prefix disagreement on the most likely next token from 0.416% to 0.021%, close to the BF16 reference of 0.015%.
<<<END-SOURCE-QUARANTINE>>>
```

**Causal MXFP8 Remediation (Sections 3.1–3.2, Eqs. 5–11):**
1. **Partition keys** for query $i$ into completed 32-token blocks $C_i = \{0 \le j < 32 \lfloor i/32 \rfloor\}$ (standard column-scaled MXFP8, strictly past) and the causal boundary $D_i = \{32 \lfloor i/32 \rfloor \le j \le i\}$ (strictly $\le 32$ tokens).
2. **Token-local boundary scale:** Quantize each boundary value row $V_j$ across its own $D$ features with a single token-local E8M0 scale:
   $$s_j^V = 2^{\lceil \log_2(\max_{r} |V_{j,r}| / 256) \rceil}, \qquad \tilde{V}_{j,r} = \text{E4M3}(V_{j,r} / s_j^V) \in [-256, 256]$$
   (using `256` instead of `448` so the payload scale in the MXFP8 MMA can be fixed at $1/256$ without exceeding `E4M3` range).
3. **Fold value scales into attention weights before `PV`:**
   $$R_{i,j} = 256 \cdot p_{i,j} \cdot s_j^V \quad (\text{computed directly in } \log_2 \text{ space as } \exp_2(S_{i,j} - m_i + \log_2 s_j^V + 8))$$
   Then quantize visible $R_{i,j}$ ($j \in D_i$) with a visible-only E8M0 scale $s_i^R$ (using the full `448` bound), zero-mask future slots $j > i$, run the **native MXFP8 `PV` MMA** with fixed V scale $1/256$, and **merge $C_i$ and $D_i$ outputs via exact online log-sum-exp (LSE)**.
4. **Causal Backward (Section 4):** Dequantized-input BF16 FlashAttention-4 surrogate backward saving only quantized `Q`/`K`, token-local `V`, BF16 `O`, and FP32 `LSE` (avoiding original BF16 `Q`/`K`/`V` activation retention).
5. **Paged MXFP8 Inference KV Cache (Section 5 & Appendix B):** 128-token pages (`4` × 32-token value blocks) occupy **`264 B/tok/head`** (`128` K + `128` V + `4` K scales + `4` V scales) vs. **`512 B/tok/head`** for BF16 (`1.94x` reduction). During decode, an open partial block (`<= 31` prior tokens) stores running power-of-two column scales; when a new token raises a scale by $2^\Delta$, the kernel rescales the `<= 31` existing payloads in-place (no BF16 shadow buffer) and computes the current token's self-term in BF16 merged via LSE.

### 5.2 Dedicated Second Pass: Complete Audit of All Figures, Tables, Equations & Appendices

| Artifact | Key Quantitative Findings & Hidden Caveats Caught on Second Pass |
|---|---|
| **Fig. 1 & Fig. 2** | Fig. 1 illustrates 32-row V-block scale contamination across boundary $i=47$ and the $C_i / D_i$ LSE split. Fig. 2 plots prefill vs. decode open-block scale updates and shows training loss curves over 5B tokens remain indistinguishable in scalar loss even while stock MXFP8 retains `3.6–4.2x` prefix inconsistency (proving scalar loss misses causality bugs!). |
| **Table 1** (Fixed-shape $2^{10}$ suffix-V amplification at coprime cuts $c_b = 32b + ((7b+1)\bmod 32)$) | Stock MXFP8 alters **100% of at-risk prefix pairs**: Qwen3-4B `7,936/7,936` @4K (median $\max|\Delta\text{logit}|=0.88$, mean $|\Delta\text{NLL}|=0.054$), `15,872/15,872` @32K (`1.29`, `0.075`); Qwen3-14B `7,936/7,936` @4K (`1.13`, `0.041`), `15,872/15,872` @32K (`1.41`, `0.052`). **BF16, MatX BF16-boundary, and Ours = `0` changes.** |
| **Table 2** (Natural full-vs-prefix consistency, `163,840` comparisons/setting) | **Qwen3-4B 4K:** BF16 `97` (`KL 3.15e-5`), Stock `634` (`3.35e-4`), BF16-boundary `51` (`2.81e-5`), Ours `58` (`3.27e-5`). **Qwen3-4B 32K:** BF16 `25` (`0.015%`, `6.71e-6`), Stock **`681` (`0.416%`, `4.65e-4`)**, BF16-boundary `36` (`2.30e-5`), Ours **`34` (`0.021%`, `2.28e-5`)**. **Qwen3-14B 32K:** BF16 `22` (`0.013%`, `5.80e-6`), Stock **`815` (`0.497%`, `4.42e-4`)**, BF16-boundary `22` (`1.3e-5`), Ours **`23` (`0.014%`, `1.39e-5`)**. |
| **Table 3** (16× B200 training, Qwen3-4B) | **32K:** Ours `17,624 tok/s/GPU`, `118.4 GiB` (**`+4.9%` throughput, `-5.2%` mem** vs BF16 `16,805 / 124.9 GiB`; `+3.0%` / `-13.1%` vs BF16-boundary `17,111 / 136.2 GiB`). **Caveats in Section 6.1 & Table 3:** (1) 32K **forward alone is `0.6%` slower** than BF16-boundary (net gain comes from saved-state + backward!); (2) **4K training is `-2.1%` slower** than BF16. |
| **Table 4** (1× B200 vLLM 0.31.0 single-request decode, 4K–32K) | **Qwen3-4B:** Ours `363.7 / 345.5 / 334.0 / 312.2` vs vLLM FP8/FP8 `331.0 / 327.3 / 315.0 / 300.7 tok/s` (`+9.9% / +5.6% / +6.0% / +3.8%`). **Qwen3-14B:** `+0.5% / +2.5% / +4.2% / +1.5%` (3 of 4 points within the paper's stated `~3%` run-to-run noise!). Paired prefill NLL on 16×8192 C4: `-0.0035 ± 0.0012` (4B), `-0.0016 ± 0.0004` (14B). **Major Caveats (Appendix D.3–D.4):** vLLM FP8 baseline uses **uncalibrated fixed per-tensor `scale=1.0`**; restricted to `D=128`, `seq % 128 == 0`, single-request, unchunked prefill, prefix caching OFF; prefill (token-local boundary) and decode (incremental open-block + BF16 self-term) are **not bitwise-identical**, and paired prefill NLL does not measure decode incremental-rescaling error. |
| **Table 5** (Post-5B-token training persistence) | After 5B tokens of training on Qwen3-4B, Stock MXFP8 still exhibits **`4.2x`** (`123` vs `29` @4K) and **`3.6x`** (`64` vs `18` @32K) excess prefix flips vs Ours — training does NOT "learn around" scale leakage. |
| **Appendices A–D & Tables B1 / C1 / Eqs (A1)–(D2)** | App. A formalizes exact scale-folding algebra; App. B (`Table B1`, Eqs `B1–B3`) details the 128-tok paged layout (`264 B/tok/head`) and incremental open-block rescaling; App. C (`Table C1`, Eq `C1`) gives gradient/backward parity ablations proving dequantized-input BF16 backward matches exact backward within numerical floor; App. D (`Eqs D1–D2`) specifies exact coprime cut indices $c_b = 32b + ((7b+1)\bmod 32)$ and evaluation scripts. |

### 5.3 Critical Local Audit (`C27-r3` `dc7f6eb49`) & Dual-Hardware Evaluation

**Does our current `llama.cpp` KV cache (`v10` / `C27-r3`) suffer from `2611.36044`'s future leakage?**
- **NO — structurally immune under `-fa on`!**
- Inspecting `dc7f6eb49`:
  - `src/llama-model.cpp:2456`: `const bool attn_v_trans = !cparams.flash_attn;` -> whenever Flash Attention is enabled (`-fa on`, universal in our production and C27-r3 stacks), `v_trans = false`.
  - `src/llama-kv-cache.cpp:1489-1496`: when `v_trans == false`, V is stored contiguous along **`head_dim` (`ne[0] = n_embd_head_v`, `ne[1] = n_kv`)**.
  - Consequently, `Q8_0` (32-elem), `Q4_0` (32-elem), and `IQ4_NL` (32-elem) blocks pack 32 **features of a single token** — **strictly token-local**, zero cross-token scale sharing!
  - *(Note: only the legacy non-FA transposed-V path `v_trans = true` packs along sequence length, which is disabled under `-fa on`, and even there non-FA uses F16/F32 matmuls or explicit copy.)*

**Where `2611.36044` DOES govern our MI210 & Zen 5 Roadmap (`INF-80` EXL3/Low-Bit KV & KLD Gates):**

| Target | Scale-Folding Transferability (NO FP8 Needed!) | Implementation Pattern |
|---|---|---|
| **MI210 (`gfx90a`, MFMA `i8`/`f16`, NO FP8)** | `gfx90a` lacks FP8, **but DOES have native `v_mfma_i32_16x16x16i8` / `32x32x8i8` (`INT8`) and `fp16` MFMA**. If any future `INF-80` / EXL3 / per-channel-V kernel packs V along the token reduction axis to exploit `i8` MFMA or per-channel quantization, applying `2611.36044`'s boundary rule directly in **INT8 + FP16/FP32 scales** ($R_{i,j} = \text{round}(p_{i,j} \cdot s_j^V / s_i^R)$ for $j \in D_i$, fixed token-local $s_j^V$, LSE merge with completed blocks $C_i$) achieves **exact prefix invariance with zero FP16 shadow copy**. | Require token-local boundary scales + P-folding on any future token-axis block-scaled V kernel; do NOT store cross-token scales across causal boundaries. |
| **EPYC 9655 (`Zen 5`, AVX-512 VNNI `vpdpbusd`)** | Zen 5 `vpdpbusd` (`u8 × i8 -> i32`, 64 MACs/cycle/ZMM) performs `PV` reduction along tokens identically to MXFP8 `PV`! Folding token-local $s_j^V$ into `u8` softmax weights $R_{i,j}$ on the causal-boundary tile (`<= 32` tokens) lets AVX-512 VNNI execute exact causal INT8 `PV` without future leakage or F32 V-block dequantization. | Same scale-folding contract applies to any future Zen 5 VNNI transposed-V attention kernel. |

### 5.4 Concrete Two-Test Causality & Prefix-Consistency Probe for Our KV-Quant KLD Gate (`INF-80` / KPF)

Adapt `2611.36044`'s Sections 2.3 & 5.2 directly into our KV-quant KLD harness (`epyc-inference-research` / `quantization-and-low-bit.md`) as a mandatory gate before any new KV quantization, EXL3 KV, compressed-KV, or transposed-V kernel ships:

1. **Test A — Fixed-Shape $2^{10}$ Suffix-V Intervention (Exact Structural Leak Detector):**
   - Pick a fixed sequence length $L$ (e.g., `4096`), choose coprime cuts across 32-token boundaries $c_b = 32b + ((7b + 1) \bmod 32)$ for $b \in \{1, \dots, L/32 - 1\}$.
   - Run full forward pass once normally and once with all V entries at positions $j > c_b$ scaled by $2^{10}$ (via a lightweight test hook or modified suffix tokens).
   - **Pass criterion:** **Exactly `0`** changed prefix logits (`max |dlogit| == 0.0` bitwise) for all positions $\le c_b$. Any non-zero delta immediately proves cross-token future leakage!
2. **Test B — Natural Full-Sequence vs. Prefix Prefill Consistency (Numerical / Rounding Drift Detector):**
   - Across `16` C4 / real-workload sequences (`4K` & `32K`), compare next-token distributions at coprime cut positions $c_b$ computed via (i) full-sequence prefill vs. (ii) prefix-only prefill truncated at $c_b + 1$.
   - Record **top-1 argmax flip rate** (`# flips / N_cuts`) and **mean $\text{KL}(p_{\text{full}} \,\|\, p_{\text{prefix}})$** against the `F16` (`-fa on`) numerical baseline.
   - **Pass criterion:** Top-1 flip rate within $\le 1.5\times$ of `F16` baseline (e.g., `<= 0.03%` vs `F16` `~0.015%`) and mean KL within $\le 4\times$ of `F16` baseline (catching subtle rounding/incremental-rescaling drift that scalar PPL/NLL hides).

---

## 6. Consolidated Derived Actionables Ledger

| # | Source | Owner Handoff | Posture | Action |
|---:|---|---|---|---|
| 1 | `intake-2753` | `rocm-kernel-authoring.md` | `smoke-test-candidate` | Add `template<bool ROWS>` in-place row-list indirection to `gv7_fattn_kernel` (`INF-48 RF7`) in `fattn-gqa-verify.cu:1825` so `np4` unified-KV `Q8_0` verify runs `RF7` + `FAROWS-INPLACE` together; gate with `FA_ROWS_INPLACE_VERIFY` bitwise parity + KLD. |
| 2 | `intake-2753` | `kernel-champion-and-promotion.md` | `smoke-test-candidate` | Fix the `np4` plain `n_q=1` `Q8_0` `D=256` `r7` parity mismatch (`fattn.cu:1662`, dense=`VEC` vs gathered=`GQA_VERIFY`) by adding side-channel `kv_rows` to `fattn-vec.cuh` (`D=64/128/256`) or exempting the proven `VEC -> GQA_VERIFY` upgrade under `FAROWS-INPLACE`. |
| 3 | `intake-2753` | `kv-cache-program.md` | `decline` | Decline direct cherry-pick of upstream `#32520` `src[5]` dispatch (collides with H12/QSA) and CPU `kv_rows` (Zen 5 serving is non-unified). |
| 4 | `intake-3037` | `deepseek-v41-flash-evaluation.md` | `smoke-test-candidate` | Port `#33187` short-row `soft_max_f32_short` (with `fastdiv`/`fastmodulo`) + `reduce_rows_f32_short` (`int64_t` offsets) to `C27-r3` HIP, **wiring `ggml_cuda_op_sum_rows` through `sum_rows_f32_cuda`**; sweep `ncols={4,8,16}` on `gfx90a` (scalar vs `float4` for `ncols%4==0`) and measure DS41 KV compression + Inkling-2 DSpark trace share. |
| 5 | `intake-3037` | `cpu-decode-roofline-program.md` | `smoke-test-candidate` | Parallelize `ggml_compute_forward_sum_rows_f32` (`ggml/src/ggml-cpu/ops.cpp:1579`, removing `ith != 0` gate) across all 96 Zen 5 cores and add a 16-row AVX-512 batched fast path for `ne00 <= 16`. |
| 6 | `intake-1400` | `rocm-kernel-authoring.md` | `smoke-test-candidate` | Add opt-in read-only `--disasm-audit` to `check_hip_kernel_resources.py` (`llvm-objdump -d --mcpu=gfx90a` over already-unbundled `.co` blobs) reporting `s_waitcnt vmcnt(0)/lgkmcnt(0)` density, hot-loop MFMA/load interleaving, `v_accvgpr` copies, and VGPR/LDS cliff headroom. |
| 7 | `intake-1400` | `cpu-decode-roofline-program.md` | `smoke-test-candidate` | Add companion read-only Zen 5 static loop auditor (`llvm-objdump -d` + `llvm-mca -mcpu=znver5`) over `libggml-cpu.so` AVX-512 microkernels (`IQ3_S` VBMI, `MXFP4` ZMM, `Q8_0`). |
| 8 | `intake-1400` | `autokernel-loop.md` | `decline` | Keep post-compilation HSACO binary rewriting and non-bitwise binary patching permanently declined. |
| 9 | `intake-3229` | `speculative-decoding.md` | `smoke-test-candidate` | Prototype single-sync HIP DFlash2/DSpark pipelining (`Verify(k)` + 1-wave accept/prepare + device tap capture + `Commit(k)` + dynamic-pos `Propose(k+1)` in 1 `hipStreamSynchronize`) starting with single-slot greedy Inkling-2 DSpark (eliminating the 3 syncs + host `features_buf` copy at `common/speculative.cpp:1870-1903`), enforcing `ring_cap = n_swa + block_size`. |
| 10 | `intake-3229` | `speculative-decoding.md` | `smoke-test-candidate` | Implement AngelSpec `D-cut` online verification truncation ($r^* = \arg\max_r U(r)/(t_{\text{draft}} + t_{\text{verify}}(r))$) for MoE targets (`Inkling-2-Mini`, `DS41`) on MI210 & Zen 5; validate 100% greedy parity. |
| 11 | `intake-3229` | `autokernel-akx-program.md` | `smoke-test-candidate` | Adopt MAP-Elites per-niche archive (`objective × ctx_bucket × batch_bin × family`) with bit-exact admission and interleaved `>= 3`-round replacement (`> max(1%, 2x spread)`) for `C26`/`C27` context-dependent kernel selection (`INF-06`/`INF-82`). |
| 12 | `intake-3229` | `rocm-kernel-authoring.md` | `smoke-test-candidate` | Evaluate single-dispatch LDS-reduced split-K (`S=4` waves/WG in 64 KiB LDS) and dual-granularity MoE tile tables on `gfx90a` skinny MMQ/MoE decode, plus Zen 5 cache-blocked K-reduction / dual-tile MoE scheduling. |
| 13 | `intake-3230` | `speculative-decoding.md` | `knowledge-only` | Route all engineering work through `intake-3229`; keep `intake-3230` solely as quarantined provenance for thread-only `Splash 1.7.4` claims. |
| 14 | `intake-3233` | `quantization-and-low-bit.md` | `smoke-test-candidate` | Add the two-test causality & prefix-consistency probe ($2^{10}$ suffix-V intervention at coprime cuts + full-vs-prefix top-1 flip rate & mean KL vs F16) to our KV-quant KLD gate harness (`INF-80`/KPF). |
| 15 | `intake-3233` | `kv-cache-program.md` | `knowledge-only` | Enforce token-local boundary scale-folding ($R_{i,j} = p_{i,j} s_j^V$) for any future token-axis block-scaled KV or INT8 `PV` kernel on `gfx90a` MFMA `i8` or Zen 5 AVX-512 VNNI. |

---

## 7. Surfaced Sources (Directly Observed in Fetched Sources Only)

| URL | Title | Bears On | Recommendation | Rationale / What It Settles |
|---|---|---|---|---|
| `https://github.com/ggml-org/llama.cpp/pull/33063` | `ggml/CUDA+HIP: Flash Attention with indexed bias` | `intake-2753` | **`ingest-and-dive`** | Merged upstream; shows direct `kv_rows` + Inkling-2 indexed bias across CUDA & HIP without warp shuffles (direct v11 rebase input). |
| `https://github.com/ggml-org/llama.cpp/pull/31802` | `ggml-cuda: fused q8_0/q4_0/f8_e4m3 KV dequant in MMA FA` | `intake-2753` | **`ingest-and-dive`** | Cited by `diabluz` on `#32520`; settles `D=512` (Gemma-4 global / DS41 MLA) and multi-query MMA in-place Q8_0/Q4_0 KV dequant. |
| `https://github.com/Tencent/AngelSpec` | `Tencent/AngelSpec`: Adaptive Verification Truncation (`D-cut`) | `intake-3229` | **`ingest-and-dive`** | Exact confidence exponent $\gamma$, EMA timing update, and MoE verify-cost benchmarks behind `DCutState` (`INF-50`). |
| `https://github.com/qwegnai/qwegn` | `qwegnai/qwegn`: Six Inkling-2-Mini Megakernel Optimizations | `intake-3229` | **`ingest-and-dive`** | Designs of `expert_fp_lut`, `expert_compact_tiles`, `fuse_qkvr_prep`, `relative_inline_bias`, `fuse_merge_norm` (+58–62%) for our `GGML_CUDA_INK2_FUSE=1` lane. |
| `https://github.com/justrach/codegraff` | `justrach/codegraff`: Fast Zig Agentic Coding Harness + DGM | `intake-3229` | **`ingest-and-dive`** | Referenced alongside `nanoattention`; settles durable Zig harness & DGM evolution loop architecture. |
| `https://matx.com/research/leaky_quantization` | MatX (Mishra et al., 2026): Future leakage in block-quantized attention | `intake-3233` | **`ingest-and-dive`** | Original discovery & MXFP4 boundary analysis relevant to 4-bit block-scaled KV in `INF-80`. |
| `https://github.com/ggml-org/llama.cpp/pull/32960` | `model: add hy_v4_flash on DSA iSWA cache` | `intake-3037` | `decline` | Model addition only; DS41 KV compression is already tracked locally (`deepseek41.cpp`). |
| `https://github.com/ggml-org/llama.cpp/pull/33189` | `Metal: one thread per row for soft_max and sum_rows` | `intake-3037` | `decline` | Apple Metal sibling; out of scope for MI210/Zen 5. |
| `https://github.com/ggml-org/llama.cpp/pull/33197` | `Vulkan: one thread per row for soft_max and sum_rows` | `intake-3037` | `decline` | Vulkan sibling; out of scope. |
| `https://github.com/ml-explore/mlx-lm/pull/2086` | `mlx-lm#2086`: Inkling 2 batched relative attention tile kernel | `intake-3229` | `decline` | Apple MLX specific; `C27-r3` already ported Inkling-2 relative attention. |
| `https://github.com/recursive-oss/rec` | `recursive-oss/rec`: Resident decode + atomic arrival/phase barrier | `intake-3229` | `decline` | Apple Metal specific and explicitly slower than staged execution in `nanoattention` (`README.md:205`). |
| `https://github.com/NVIDIA/TransformerEngine/issues/3248` | `NVIDIA/TransformerEngine#3248`: FP8 DPA future token leakage | `intake-3233` | `decline` | TE-specific issue; root cause & fix fully documented in `intake-3233`. |
| `https://github.com/Dao-AILab/flash-attention/pull/3022` | `Dao-AILab/flash-attention#3022`: CuTe SM100 causal MXFP8 BF16-diag | `intake-3233` | `decline` | Blackwell SM100 FP8 only; already benchmarked in `intake-3233`. |
| `https://humansand.ai/blog/nvfp4-rl` | `humans&`: Balancing Stability and Performance in NVFP4 RL | `intake-3233` | `decline` | Blackwell NVFP4 RL training focus; no MI210/Zen 5 serving gap settled. |
| `https://arxiv.org/abs/2609.15810v1` | `VC-Attention`: Value Smoothing for Low-bit Video Attention | `intake-3233` | `decline` | Non-causal video attention; out of scope for causal LLM inference. |
| `https://arxiv.org/abs/2609.37852v1` | `Delta-Matching`: Closing the Final Gap of Native 8-bit Training | `intake-3233` | `decline` | 8-bit training recipe only; out of scope for MI210/Zen 5 inference serving. |
