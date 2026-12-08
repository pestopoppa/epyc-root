# W2B: low-bit kernels and GPU-to-CPU hand-off

- **Intake IDs and sources:** intake-3739 (https://arxiv.org/abs/2512.17970v1), intake-3740 (https://arxiv.org/abs/2610.31913v1), intake-3741 (https://arxiv.org/abs/2508.06753v3), intake-3742 (https://arxiv.org/abs/2611.23848v1)
- **Discovered via:** expansion. 3739, 3740 and 3741 come from intake-3684; 3742 comes from intake-3686.
- **lane_head:** 204d5bb540ca46a5484b8304b159790418ef9de5
- **Date:** 2026-12-08

## Framing questions

1. **What decision could change?** The 2026-12-07 conclusion that low-bit experts are slow on MI210. Our HIP backend does not support `Q2_0`, so part of that model probably ran on the CPU.
2. **What transfers to MI210 and Zen 5?** The row-interleaved 2-bit layout from intake-3741. The partial-sum table (3739) and activation binning (3740) do not transfer.
3. **What could overturn the headlines?** A load log showing the `Q2_0` tensors on the GPU would refute the fallback finding. A large measured per-layer sync cost would raise the value of intake-3742.

## Verification

### intake-3739: CodeGEMM

| Claim | Verdict | Locator and evidence |
|---|---|---|
| Partial sums replace weight decode and cut work by about m/v | CONFIRMED | Sec 3, Eq 3. Requires output rows M >> 2^b |
| 8.93x on 70B "in the 2-bit configuration" | PARTIAL | Table 5: 49.1 vs 5.5 tok/s, but the CodeGEMM model is 2.500 bits and the baseline codebook overflows shared memory |
| 1.83x on 8B | CONFIRMED | Table 4: 228.3 vs 124.5 tok/s against AQLM-2x8 |
| Beats tuned decode kernels | PARTIAL | Table 2: 153 vs 163 us for QuIP# on 8B. Table 10: QuIP# wins several small shapes |
| Loses to FP16 only at large batch | PARTIAL | Sec 6 says above 32. Table 9 shows FP16 ahead at batch 4 (333 vs 405 us) unless a dequantization pass is charged to it |
| AMD or CPU evidence | NOT-FOUND-IN-SOURCE | A100 only |

### intake-3740: Decode Late, Multiply Once

| Claim | Verdict | Locator and evidence |
|---|---|---|
| Multiplications fall from n to 2^k | CONFIRMED | Proposition 1. The n additions remain |
| Works with block scales | PARTIAL | Sec 3.3: needs 2^k much smaller than the group size |
| Smaller hardware | PARTIAL | Table 6: the unshared unit is larger (161 vs 55 LUTs). The 4.6x saving is a projection with 16-way sharing |
| Faster bandwidth-bound inference | OVERTURNED | Sec 11: less arithmetic "does not by itself raise throughput" |
| CPU or GPU speedup | NOT-FOUND-IN-SOURCE | RTL sizing and synthetic software models only |

### intake-3741: 2-bit microkernels

| Claim | Verdict | Locator and evidence |
|---|---|---|
| Cheap unpack from an interleaved layout | CONFIRMED | Sec II-C: 1 shift, 2 ANDs and 4 shuffles produce 4 int8 vectors |
| Close to roofline on CPU | PARTIAL | Sec III-B: within 10-20% of int8 on ARL and ARLH; within 20-25% of peak for larger shapes on LNL |
| 1.8-3.9x over llama.cpp `Q2_0` | PARTIAL | Sec III-F. The text does not say whether the baseline used a SIMD kernel |
| Fused GPU kernel hides quantization cost | CONFIRMED | Sec III-C: within 5-15% of oneDNN int8, on GPUs with native int2 x int8 |
| AVX-512, server or AMD evidence | NOT-FOUND-IN-SOURCE | ROCm and SVE ports are future work |

### intake-3742: KIWI

| Claim | Verdict | Locator and evidence |
|---|---|---|
| Hand-off costs no more than a raw store | CONFIRMED | Table III: 1.92 us round trip for both on MI300X |
| Sub-microsecond one-way latency | PARTIAL | Not tabulated directly; half the round trip is 0.96 us |
| Scales with producer waves | CONFIRMED | Table III: 0.12 us per push at 1 and 1,024 waves |
| 2.3x lower expert-communication latency, 29% lower TPOT | CONFIRMED (multi-node) | Figs 7 and 8: two to eight nodes over RDMA |
| Benefit for CPU-computed experts or KV | NOT-FOUND-IN-SOURCE | Sec VII names sparse CPU work and storage I/O as possible uses, without data |

## Hardware and local code grounding

Nothing was timed for this dive. Ratios are arithmetic from source code, recorded results and the stated assumptions.

### Main finding: `Q2_0` cannot run on our MI210

- **Code.** `ggml/src/ggml-cuda/` has no `GGML_TYPE_Q2_0` at `184b8c9` or at the champion `4db1a4c`. The `MUL_MAT`/`MUL_MAT_ID` support switch in `ggml-cuda.cu` therefore returns false. `select_weight_buft` (`src/llama-model-loader.cpp:1213 @184b8c9`) then picks the next buffer type that supports the op, which is on the CPU.
- **Affected model.** GSQ-IQ3_XXS has 38 `Q2_0` tensors: 30 `ffn_down_exps` (6.59 GiB, from the GGUF headers) and 8 `ffn_down_shexp`.
- **Affected result.** The 2026-12-07 run on `184b8c9` gave 35.13 tok/s against 67.24 for UD-IQ4_XS, with `-ngl 49` and 16 CPU threads (EIR `9f982e91c`). It was attributed to slow `IQ2_*`/`IQ3_XXS` kernels.
- **Why the receipt missed it.** Its 43.54 GiB of "GPU weights" comes from GGUF offsets, not measured VRAM.
- **Confidence.** The missing support is certain from the code. Actual placement and its share of the slowdown are unconfirmed, because no load log was inspected.
- **Kernel shape if needed.** Spread four 2-bit fields into bytes, use `sdot4`, and take the -1 offset from the sum already stored in the q8_1 block. This needs no LDS table.

### 2-bit layout on Zen 5

- **Current state.** v11 aliases x86 `Q2_0` to scalar C (`ggml/src/ggml-cpu/arch-fallback.h:86 @32a68f0`). The champion has a one-row AVX-512 kernel (`arch/x86/quants.c:1014 @4db1a4c`), which is off unless `GGML_CPU_Q2_0_AVX512=1`.
- **Remaining cost.** That kernel reduces horizontally for every row. At K=640 each row has 10 blocks, so 2 of them take the slower one-block tail.
- **Proposed layout.** One zmm load holds 16 rows x 4 columns x 4 fields, or 256 weights. The same 11 operations (7 unpack, 4 `vpdpbusd`) then process 64 bytes, and each row keeps its own lane, so no horizontal reduction is needed.
- **Bandwidth need.** 539 GB/s over 96 cores is 5.6 GB/s per core, or about 1.4 bytes/cycle at an assumed 4 GHz. The paper's AVX2 kernel sustains 6.4 bytes/cycle on P-cores, so an interleaved kernel should be bandwidth-bound here.
- **Ceiling.** The one-row kernel gave +6.82% tg128 and +18.9% pp512 at 48 threads. If its 3x op speedup held in the live run, `Q2_0` now takes about 3.4% of decode and 9.5% of prefill. A perfect kernel would add at most +3.5% and +10.5%.

### Partial-sum tables for IQ grids

| Type | Effective code per group | int16 table for one group | Fits 64 KB LDS? |
|---|---|---|---|
| IQ2_XXS | 8 grid + 7 sign bits per 8 weights | 64 KB | No room for anything else |
| IQ2_XS | 9 + 7 bits per 8 weights | 128 KB | No |
| IQ2_S | 10 + 8 bits per 8 weights | 512 KB | No |
| IQ3_XXS | 8 + 4 bits per 4 weights | 8 KB | Yes, up to 8 groups (32 columns) |
| IQ1_S | 11 bits per 8 weights, signs included | 4 KB | Yes, up to 16 groups (128 columns) |

- **Build cost.** The local experts have 640 or 2560 output rows. That is fewer than the 4096 entries of IQ3_XXS, and about the same as or fewer than the 2048 of IQ1_S, so M >> 2^b fails.
- **No cache problem to fix.** MI210 already copies the grids into LDS (`ggml/src/ggml-cuda/mmvq.cu:1759-1788 @32a68f0`). IQ2_XXS takes 2 KB, against 1 MB for AQLM-1x16. A partial-sum read would replace a grid read one for one and save only the sign and `sdot4` work.
- **Zen 5.** Tables this large need gathers. Replacing gathers with `vpermi2b` already gave 2.1x on IQ3_S at 48 threads, so this would move backwards.

### Activation binning

- `vpdpbusd` performs 64 multiply-adds per zmm instruction, and `sdot4` performs 4 per lane (`ggml/src/ggml-cuda/common.cuh:730 @32a68f0`). Binning replaces each with several indexed or masked adds.
- Activation scales change every 32 values. At 4 bits that leaves 16 products per 32 weights, only a 2x reduction in multiplies.

### GPU-to-CPU hand-off

- **Current path.** For each cached MoE layer, the host reads the expert IDs and calls `ggml_backend_synchronize` (`src/llama-moe-cache.cpp:826-827 @32a68f0`). The cost of that sync has not been measured separately.
- **Scale.** At 76.68 tok/s a token takes 13.0 ms. One 1.92 us round trip in each of 48 layers is 92 us, or 0.7%.
- **Not the collapse.** `cpu-share` 0.5 runs at 10.30 tok/s, or 97.1 ms per token. The extra 84 ms is 1.75 ms per layer across 48 layers, hundreds of times the KIWI round trip.
- **Break-even.** Recovering 5% of a 13.0 ms token needs 0.65 ms, so the present sync would have to cost about 15.5 us per layer.
- **gfx90a fit.** The queue needs wave64 stores and a few registers, both available. It also needs host memory that is coherent during a kernel, and 8-byte slots that arrive whole over PCIe Gen4. Neither was tested on MI210.
- **Graph change.** To gain from it, a GPU kernel must wait for the CPU result inside the graph. ggml currently ends the GPU split instead, so this is more than a queue port.
- **KV callbacks.** Moving 1 MB at 24 GB/s takes about 42 us, so hand-off latency is not the limit.

## Derived Actionables Ledger

| Actionable ID | Source | Owning Handoff | Proposed Task / Probe / Decline | Hardware Target |
|---|---|---|---|---|
| A-W2B-1 | intake-3741 | INF-80 | **probe**: Recheck the MI210 leg of ISTA-GSQ-RCO-IQ3XXS-KLD-SPEED-1: read the load log for Q2_0 tensor placement and count graph splits. If the 30 Q2_0 ffn_down_exps are on CPU, mark the -47.8% tg128 / -67.6% pp512 comparison as confounded. | MI210 |
| A-W2B-2 | intake-3741 | INF-80 | **probe**: If A-W2B-1 confirms fallback, add HIP Q2_0 MUL_MAT and MUL_MAT_ID (2-bit spread, sdot4, offset from the q8_1 block sum; no LDS table). Gate: CPU parity in test-backend-ops, 0 spills, no CPU expert splits, then rerun the same -ngl 49 bench. | MI210 |
| A-W2B-3 | intake-3741 | INF-70 | **probe**: After C-L3-Q38FN Step 3 passes: 16-row interleaved Q2_0 x Q8_0 repack for MUL_MAT and MUL_MAT_ID. Gate: bit-exact to generic and op >= 1.5x the one-row AVX-512 kernel at K=640. Estimated ceiling is +3.5% tg and +10.5% pp. | Zen 5 |
| A-W2B-4 | intake-3739 | INF-80 | **decline**: No Psumbook kernel for IQ2/IQ3. Signs widen the code to 15-18 bits per 8 weights (IQ2) and experts have too few rows to repay the build. | MI210 + Zen 5 |
| A-W2B-5 | intake-3740 | INF-70 | **decline**: No scatter-accumulate kernel. VNNI and sdot4 already fuse multiply and add. | MI210 + Zen 5 |
| A-W2B-6 | intake-3742 | INF-77 | **probe**: Add one counter to C24-MOE-CACHE-CPUSHARE-SMOKE: host time from GPU split completion to CPU step start, and back, per layer. Consider a KIWI-style queue (A-D03-6) only if the recoverable part is at least 5% of token time. | MI210 + Zen 5 |
| A-W2B-7 | intake-3742 | INF-77 | **decline**: No GPU-initiated KV callbacks. PCIe transfer time dominates: 1 MB takes about 42 us at 24 GB/s, against a 2 us hand-off. | MI210 + Zen 5 |

## Dive-Surfaced Sources

All were observed in the fetched text.

| URL/ID | Bearing Entry | What It Would Settle | Recommend |
|---|---|---|---|
| https://github.com/AMDResearch/kiwi | intake-3742 | Whether the queue supports gfx90a and which host-memory flags it needs | `decline`: Revisit only if A-W2B-6 passes its 5% gate |
| https://github.com/naver-aics/codegemm | intake-3739 | Exact kernel tiling and build/read code | `decline`: Method does not fit IQ grids; observed in the text as github.com/naver-aics/codegemm |
| https://arxiv.org/abs/2606.26650 | intake-3741 | Whether post-training ternary quantization (CAT-Q) reaches usable quality | `decline`: No ternary serving candidate; kernel work here does not depend on it |
| https://prismml.com | intake-3741 | Independent quality of ternary Bonsai 27B against Qwen3.6-27B | `decline`: Vendor page; the Ternary Bonsai announcement is already in the intake index |
| https://github.com/intel/xetla | intake-3741 | Source of the fused Xe2 int2 kernel | `decline`: Depends on native int2 DPAS, which gfx90a lacks |

Artifact audit: clean
