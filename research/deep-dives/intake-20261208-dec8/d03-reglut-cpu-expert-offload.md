# D03: RegLUT and GPU-initiated CPU expert offload

- **Intake IDs and sources:** intake-3684 (https://arxiv.org/abs/2612.08817v1), intake-3685 (https://github.com/oadtq/reglut @ `5f2bc53`), intake-3686 (https://arxiv.org/abs/2612.10247v1)
- **lane_head:** 204d5bb540ca46a5484b8304b159790418ef9de5
- **Date:** 2026-12-08

## Framing questions

1. **What decision could change?** Whether to port a partial-sum LUT kernel (INF-70, INF-80), and whether idle gaps belong in the C24 cpu-share diagnosis (INF-77). Answers: no port; yes, as one control arm.
2. **What transfers to MI210 and Zen 5?** Keeping accumulators in registers, which v11 already does in its dot kernels, and checking whether the CPU expert step depends on the GPU gap before it.
3. **What could overturn the headlines?** RegLUT's gain nearly vanishes on its only x86 chip. The uncore slowdown is absent in the paper's single-socket control, and our host has one socket.

## Verification

### intake-3684: RegLUT paper

| Claim | Verdict | Locator and evidence |
|---|---|---|
| Partial sums stay in registers while tables stay in L1 | CONFIRMED | Sec 4.4: R=16 rows, int16, widened every G_T groups. Code: `src/reglut_x86.cpp:163-200` |
| Up to 1.69x over Vec-LUT | PARTIAL | Table 9: M1 1.54-1.69x, Orin 1.15-1.28x, phone 1.14-1.24x, i7 1.00-1.10x |
| Memory-resident partial sums explain the gap | PARTIAL | App C.5: the L1 spill is a one-thread effect on the Orin. The widening pass and larger group also contribute |
| L1-sized table shared per thread group | NOT-FOUND-IN-SOURCE | Sec 4.5: one thread owns each token tile and builds its tables. With fewer tiles than threads, threads split K and reduce int32 sums |
| The cost model predicts the winner | PARTIAL | Sec 5.6: misses its preset bar on the Orin and picks the wrong winner with SDOT on M1 and 8 Elite. It ranks well when instruction counts differ by 2x |
| Applies beyond ternary | PARTIAL | Sec 6: smaller predicted gain at 2 bits, none at 4 bits |

### intake-3685: repository

| Claim | Verdict | Locator and evidence |
|---|---|---|
| Integrated in llama.cpp | PARTIAL | `patches/vlut_fork_x86_hook.patch` hooks `ggml_compute_forward_mul_mat` in the Vec-LUT fork at `7a813d9c`, for TQ2_0 weights and F32 activations only |
| Lookups use NEON TBL and AVX2 shuffles | OVERTURNED | Indexed vector loads plus adds at `src/reglut_x86.cpp:172,191,193` and `src/reglut_neon.cpp:126,128` |
| Bit-exact against a scalar reference | CONFIRMED | Built and run on this EPYC: 152 cases, 0 failures in each of 7 configurations, at 1-8 threads. Functional check only, no timing |
| Sharing scales to many threads | NOT-FOUND-IN-SOURCE | `MAXT = 64` (`src/reglut_x86.cpp:403,549`) disables sharing above 64 threads. The paper's balanced split is in the NEON file only (`:450-486`) |
| AVX-512 support | NOT-FOUND-IN-SOURCE | No `__m512` or `avx512` in `src/` or `bench/` |

### intake-3686: GPU-initiated expert offload

| Claim | Verdict | Locator and evidence |
|---|---|---|
| GPU phases slow the next CPU step 30-40% | CONFIRMED (two sockets) | Table 8: 204 us with no added gap, 289 us at 186 us, 392 us at 358 us. Table 11: uncore at 1.4 instead of 2.2 GHz |
| The same slowdown on one socket | OVERTURNED | Table 8: 255 and 253 us. Table 11: 264 and 266 us. Cause not found |
| Light DRAM traffic fixes it | PARTIAL | Continuous traffic: 211 us at the gap. Gap-only traffic: 272 us in the benchmark, yet effective in the server (Table 17) |
| The performance governor fixes it | OVERTURNED | Table 12: 282 us, against 280 us under powersave |
| Finer batch-1 split is bit-identical and faster | CONFIRMED | Sec 7.2 and Table 13: 196 to 156 us for six experts. Splitting the down projection was slower |
| 1.42-1.58x comes from the GPU-initiated hand-off | OVERTURNED | Table 15: the bridge with the same CPU and attention changes takes 18.3 ms, against 16.7 ms. The hand-off is worth 9% |
| Evidence about EPYC FCLK | NOT-FOUND-IN-SOURCE | The paper covers Intel uncore scaling only |

## Hardware and local code grounding

Local code is `production-consolidated-v11` @ `32a68f0`. Ratios below are arithmetic from assumed issue rates, not measurements.

### RegLUT on Zen 5

- **Advantage ratio.** With W=32 int16 lanes, D=64 and an assumed two 512-bit `vpdpbusd` per cycle, A = 5 x 32 x r_L / 128 = 1.25 r_L for ternary. The formula gives 1.0 r_L at 2 bits and 0.5 r_L at 4 bits. r_L is unmeasured on Zen 5; the i7 probe gave about 1.0.
- **L1 pressure.** A W=32 table is 243 x 32 x 2 = 15,552 bytes, so only 3 groups fit in our 48 KB L1D. The accumulators would flush every 3 groups, against 24 on the M1. W=16 fits 6.
- **Thread count.** A 512-token batch has 16 tiles at W=32. At 48 or 96 threads there are fewer tiles than threads, so every layer takes the K-split path with a reduction across all threads.
- **IQ quants.** The grid lookups at `ggml/src/ggml-cpu/iqk/iqk_gemm_iquants.cpp:1220-1240` expand an index into weight magnitudes, with signs stored separately. They are not activation partial sums, so the byte-index trick does not apply directly.
- **Already present.** `ggml/src/ggml-cpu/iqk/iqk_gemm_1bit.cpp:1640-1673` accumulates ternary IQ2_BN_R4 dot products in zmm registers. `ggml/src/ggml-cpu/arch/x86/repack.cpp:1921` is the multi-row IQ4_NL dot kernel. By contrast, stock TQ2_0 (`arch/x86/quants.c:2155`) is still AVX2 `maddubs`, so it would be a weak baseline.
- **Decode.** RegLUT hands N=1 to the stock kernel, so it does not touch bandwidth-bound single-token decode.

### RegLUT on MI210

- A table with one token per wave64 lane takes 243 x 64 x 2 = 31,104 bytes, so 2 groups fit in 64 KB of LDS.
- At an assumed 128 B/clk/CU, LDS returns 64 int16 sums, or 320 weight-token products per clock. FP16 MFMA peaks at 512 MACs per clock per CU from the assumed 181 TFLOPS rating. The lookup loses before address and add costs.
- This matches the paper's own rule against lookups on cores with wide matrix units.

### Expert offload on EPYC 9655 and MI210

- **Topology.** `lscpu` reports one socket with four NUMA nodes. The paper's one-socket control is the nearest analogue and predicts no slowdown. AMD fabric power management differs from Intel's, so this remains untested.
- **The C24 collapse is too large.** Local `cpu-share` 0.5 fell from 76.68 to 10.30 t/s, or 7.4x (`handoffs/active/deepseek-v41-flash-evaluation.md:59`). The paper's worst gap slowdown is 1.92x, so a similar effect could only be a contributor.
- **Confounder.** The host uses `acpi-cpufreq` with the performance governor, and cpuidle C2 (100 us latency) is enabled. Workers must spin in every arm, or core wake-up will look like a fabric effect.
- **Constraint.** `handoffs/active/CURRENT-CAMPAIGN.md:18-19` forbids reopening the FCLK BIOS investigation, and `/dev/hsmp` is absent. The probe is therefore timing only and cannot attribute a slowdown to FCLK.
- **Finer split already present.** `ggml/src/ggml-cpu/repack.cpp:4452` divides all (expert, block) units evenly across threads for one token, and `:4556` does so for 2-32 tokens. The non-repacked batch-1 path splits each expert across threads (`ggml/src/ggml-cpu/ggml-cpu.c:2382`).
- **Mailbox on MI210.** The paper recommends a completion word in device memory, an acquire before reading the result, and a bounded wait. Whether gfx90a needs the same placement was not checked.

## Derived Actionables Ledger

| Actionable ID | Source | Owning Handoff | Proposed Task / Probe / Decline | Hardware Target |
|---|---|---|---|---|
| A-D03-1 | intake-3684 | INF-80 | **monitor**: Ternary only: reopen if a ternary checkpoint becomes a serving candidate at batch >= 6. First gate is a kernel A/B against the existing AVX-512 VNNI IQ2_BN_R4 path. | Zen 5 |
| A-D03-2 | intake-3684 | INF-70 | **decline**: No partial-sum LUT port for IQ/K-quants. IQ grid lookups decode weights rather than sum activations, 4-bit has A = 0.5*r_L, and N=1 decode is excluded by the method. | Zen 5 |
| A-D03-3 | intake-3684 | INF-80 | **decline**: No LDS partial-sum table kernel. The assumed LDS ceiling (320 products/clk/CU) is below FP16 MFMA (512), before address and add cost. | MI210 |
| A-D03-4 | intake-3686 | INF-77 | **probe**: Add an idle-gap control to C24-MOE-CACHE-CPUSHARE-SMOKE: CPU expert step at gaps 0/50/186/358 us, with and without continuous light DRAM traffic, workers spinning in all arms. Close if the 186 us step is < 1.05x the 0 us step. | Zen 5 + MI210 |
| A-D03-5 | intake-3686 | INF-77 | **decline**: Finer batch-1 expert split is already in v11 (repack.cpp:4452 flat slab; ggml-cpu.c:2382 per-expert thread split). | Zen 5 |
| A-D03-6 | intake-3686 | INF-77 | **monitor**: GPU-initiated mailbox on ROCm: worth 9% in the source after CPU fixes. Revisit only if barrier_time_us dominates the C24 diagnosis; gfx90a host-atomic visibility must be tested first. | MI210 |
| A-D03-7 | intake-3686 | INF-45 | **decline**: No placement-rule change. The paper compares sockets; our four NUMA nodes share one socket and it has no NPS data. | Zen 5 |

## Dive-Surfaced Sources

All were observed in the fetched text. None of the arXiv IDs below appears in the local research or handoff files.

| URL/ID | Bearing Entry | What It Would Settle | Recommend |
|---|---|---|---|
| https://arxiv.org/abs/2512.17970 | intake-3684 | Whether codebook-indexed partial sums beat decode-then-multiply for grid quants on GPU | `ingest-and-dive`: Closest observed source to the IQ-grid question that RegLUT does not answer |
| https://arxiv.org/abs/2610.31913 | intake-3684 | Whether deferring weight decode reduces dot-product work for quantized weights | `ingest-and-dive`: Title bears directly on INF-70 dot kernels; content not read |
| https://arxiv.org/abs/2508.06753 | intake-3684 | How close 2-bit dot microkernels get to the hardware limit | `ingest-and-dive`: Cited as Intel 2-bit microkernels; a stronger x86 dot baseline than the i7 results |
| https://arxiv.org/abs/2611.23848 | intake-3686 | Cost of a programmable GPU-to-CPU invocation layer | `ingest-and-dive`: Informs A-D03-6 if the hand-off proves dominant |
| https://arxiv.org/abs/2502.03796 | intake-3686 | Default uncore behaviour during GPU phases | `decline`: Revisit only if A-D03-4 finds a slowdown |
| https://arxiv.org/abs/2512.06443 | intake-3684 | Vec-LUT baseline design | `decline`: Ternary edge kernel; same scope limit as RegLUT |
| https://github.com/kvcache-ai/ktransformers | intake-3686 | Implementation of the finer split and mailbox (PR 2251) | `decline`: The split is already covered locally; the PR was unmerged at writing |

Artifact audit: clean
