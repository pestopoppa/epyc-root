# W1-B: intake-3515 MoE expert correction (USMorgan14/moe-expert-correction @ 09cda40)

Lane head `d6f22d3`. Read depth: PARTIAL. Read in full: README, LAB-NOTES, the `kt_export`/`kt_apply` shaders, the CPU worker and hand-off code in `llama-kt.patch`, and the KL code in `MoeProto.cs`. Not read: the AVX2 Q5_K kernel body, the staging-ring and exact-Q4 prefill code, the Qwen4 patch beyond grep, and the PowerShell scripts.

**Verdict:** `knowledge_only`. Relevance is **low** for our hardware, revised down from Stage-1's high/P1. The method's ideas are sound and well instrumented. The capacity arithmetic rules out every target except Q38FN, and the author's own MMLU-Pro run shows that decode-time corrections recover nothing measurable.

## What the code actually does

- **Correction = replacement, not a residual-weight split.** `kt_apply.comp` computes `out[t] = moe_out[t] − Σ_{k∈mask} weighted[t][k] + y[t]`, where `y = Σ g_k·Q4_k` is the CPU result (patch L2626-2628, L2683-2699). Algebraically this equals adding `g·(Q4 − coarse)`. The CPU still reads full Q4_K_M experts (Q4_K gate/up, Q5_K down). The GPU still runs all 8 coarse experts, so no GPU work is saved. RapidMoE (intake-3543) instead splits each weight into a low-bit part and a residual part (search-result restatement only).
- **Synchronous and on the critical path.** `kt_export` runs right after the router and copies x, ids and gates (8.3 KB) to host-cached memory, with 64 trailer seq words. A spinning CPU worker computes the top-r experts by gate and writes y into device-local host-visible **BAR** memory. `kt_apply` is a `{1,1,1}` dispatch: one thread spins with an acquire load before `ffn_moe_out` is consumed. Two things hide the CPU work:
  - about 100 µs of GPU coarse-expert and shared-expert work (LAB-NOTES L291);
  - next-layer router-prediction prefetch into the CPU's L2/L3 during the 174-232 µs gap between layers.
  
  At r=3 the cost is still 3.6 ms per token over the coarse tier on the faster GPU (L679).
- **Timeout.** `LLAMA_KT_POLLS` defaults to 150000 **polls** ("about 25 ms"), so the budget is a count, not a clock. On a miss the GPU stream has spun for the full budget and the layer keeps all 8 coarse contributions. Slots are double-buffered by `seq&1`, so a stale answer is ignored. Misses were 1-3 of 147,384 per KL run and under 0.02% in MMLU-Pro, but they make outputs depend on timing (L548).
- **How KL is measured.** Decoding is teacher-forced, one token at a time, over 4 local documents × 1,024 tokens (4,096 positions). The reference is a Q4_K_M run on the CPU. KL(ref‖test) is computed over the reference's **top-40 logits plus one tail bucket** (`MoeProbe.cs:L38`, `MoeProto.cs:L170-180`), so it approximates full-vocabulary KL. The experts of 4 CPU layers are never corrected. For Qwen4: 13 × 512 chunks at `-ub 1`.
- **Qwen4-35B-A3B (L820-826).** At r=3, KL falls only 0.128 → 0.082 (−36%), against −68% on Qwen3.5. Decode is 50.1 tok/s at r=3 against 72 uncorrected (1 CPU layer).

## Operator-claim checks

| Claim | Status | Evidence |
|---|---|---|
| llama.cpp Vulkan patch | CONFIRMED | `llama-kt.patch` vs llama.cpp 33aeb17; Qwen4 port vs 7a7142b |
| 2-bit experts on GPU, CPU top-3 at Q4 | CONFIRMED | README "3 most heavily weighted … 4 bits"; the 2-bit file is UD-IQ2_XXS gate/up merged with the author's own Q2_K downs |
| Swap via shared memory | CONFIRMED | Request in host-cached memory; answer in BAR device-local host-visible memory; the swap is a replacement |
| 25 ms fallback | PARTIAL | A count of 150k polls, not a timer; a miss stalls the GPU stream for the whole budget |
| Next-layer expert prefetch | CONFIRMED | `LLAMA_KT_PREDICT=3`, into CPU caches only; 63-65% of prefetches are cut short |
| B580 12 GB, i7-10700K, Qwen3.5-35B-A3B | CONFIRMED | Plus 32 GB DDR4-3200, Windows 11 |
| Q4_K_M offload 29 tok/s | CONFIRMED | `--n-cpu-moe 26`, 28.65 tok/s llama-bench (L278) |
| Pure 2-bit 76 tok/s, KL 0.064 | PARTIAL | Not pure: 4 layers' experts on the CPU, derived Q2_K-downs file, KL 0.0636 |
| r=2 67 tok/s, KL 0.026 | CONFIRMED | 66.6 tok/s (L676), KL 0.0256 (L646) |
| r=3 60 tok/s, KL 0.020, top-1 94.8% | CONFIRMED | 60.7 tok/s (L676), KL 0.0199, 94.8% (L646-648) |
| MMLU-Pro 78.1 / 76.2 / 75.9 / 76.9, within noise | CONFIRMED | L590-597: r=3 **ties** coarse exactly (60/60 questions); decode corrections recover none of the gap |
| ~46 tok/s after an 18K prompt | CONFIRMED (as stated) | README only, plus a passing mention at L785; no row with n or shape |
| Windows/Vulkan only | PARTIAL | The code has non-Windows branches, so Linux is untested rather than excluded; Vulkan and x86 intrinsics are the hard limits |

## Per-claim verdicts

| # | Claim | Verdict | Effect |
|---|---|---|---|
| 0 | ~60 vs ~29 tok/s | PARTIAL | narrowed: different CPU-layer shapes (26 vs 4), and the comparison is not at equal quality |
| 1 | 2-bit GPU copy + CPU top-3 at Q4, swapped in | CONFIRMED | narrowed: replacement; GPU work is not reduced |
| 2 | Shared memory, 25 ms fallback | PARTIAL | narrowed: poll-count budget, stalls the stream, makes output timing-dependent |
| 3 | Next-layer prefetch | CONFIRMED | unaffected |
| 4 | Speed/KL table | PARTIAL | narrowed: top-40+tail KL vs Q4_K_M on 4,096 tokens; Qwen4 recovery only 36% |
| 5 | MMLU-Pro | CONFIRMED | narrowed: KL gains do not transfer to answers |
| 6 | 46 tok/s after 18K | PARTIAL | uncertain |
| 7 | Windows/x86 only | PARTIAL | narrowed |
| 8 | 4 of 40 layers on CPU | CONFIRMED | unaffected |

## Performance principle × hardware

All figures below are projections from `/mnt/raid0/llm/tmp/dive-intake-3515/arith.py` (output in `arith_out.json` beside it).

| Principle | MI210 gfx90a | EPYC Zen 5 NPS4 |
|---|---|---|
| Dual-precision residency: full low-bit expert copy on the GPU, high-precision copy in RAM | **Capacity decides.** Qwen3.6-35B-A3B Q8_0 is 35.21 GiB and already fits (sweep1b L86 @ d6f22d3). Qwen4-35B-A3B Q8_0 peaks at 37.09 GiB of VRAM with ~27 GiB spare (model-evaluation-queue.md:L236 @ d6f22d3), so there is no capacity motive. DS41F's IQ2 copy is ~130 GiB (IQ1_S ~99 GiB) plus an 8.78 GiB skeleton, which fits neither 1× nor 2× MI210. **Only Q38FN fits:** an IQ2 copy of ~26.9 GiB plus a 4.99 GiB skeleton = 31.9 GiB. | 1.13 TB of RAM holds any high-precision copy |
| Replace the top-r gated coarse contributions | One fused kernel: subtract the masked weighted coarse outputs and add y; trivial in HIP | CPU top-r selection and Q8_0/IQ4_XS gate/up/down with the AVX-512 VNNI kernels already in the CPU champion |
| Intra-layer overlap (export after the router, apply before the consumer) | HIP serializes kernels on the same stream, which matches the source's ordering. The window is short: an A3B Q8_0 layer takes ~182 µs in total at 136.95 t/s (speculative-decoding.md:L68 @ d6f22d3), and the routed+shared-expert window is an assumed 30-80 µs (unmeasured) | r=3 Q8_0 for the A3B shape = 9.56 MiB per layer: **~99 µs** on one 24T node, ~55 µs at 48T, **~37 µs** if experts are row-split NUMA-local across 4 nodes. Q38FN r=3 Q8_0 = 13.9 MiB per layer: 136 / 73 / 47 µs on the same three lanes |
| Hand-off by in-kernel polling, no driver calls | Spin kernel on fine-grained coherent `hipHostMalloc` memory or a BAR-mapped buffer (BAR size unverified). HIP graphs need a device-side seq counter instead of a push constant. Payload is 8 KB each way, 0.34 µs at 24 GB/s; ~4.7-5.4 µs round trip ⇒ **0.19-0.26 ms per token**, ~3% of a 7.3 ms token | The worker spins on pinned cores, kept off the SMT siblings of llama.cpp threads (the source measured the same lesson) |
| Bounded wait with coarse fallback | A 25 ms miss = **4.4×** a 7.3 ms MI210 A3B token, so the budget must be tied to the window (~2-5× the expected CPU time). Timing-dependent output needs an A/A KLD floor | A shared host makes stalls likely (the source's misses were page faults) |
| Next-layer router-prediction prefetch | n/a | Prefetches into L3 (32 MB per CCD) in idle gaps. Useless for pure-CPU decode, which has no idle gaps and is bandwidth-bound |
| IQ2 grid copied into LDS per workgroup | Short 512-input expert rows make the per-workgroup grid copy (2-8 KB in 64 KB of LDS) dominate. Benchmark the HIP IQ2 mmvq path against Q2_K before choosing | n/a |
| Scheduler graph-split hand-off cost (111-222 µs per round trip on B580) | Probably the floor behind our `--moe-cache-cpu-share 0.5` collapse of −86.6% (deepseek-v41-flash-evaluation.md:L59 @ d6f22d3); measure it | n/a |

## Derived actionables

| ID | Action | Disposition | Owner |
|---|---|---|---|
| D5-W1B-01 | MI210 hand-off microbenchmark: (a) per-layer HIP graph-split cost using a tiny CPU island per layer; (b) a single-workgroup spin kernel on fine-grained host memory vs BAR memory, 8 KB round trip, n=2,000 | monitor (hybrid MI210 deprioritized) | deepseek-v41-flash-evaluation.md |
| D5-W1B-02 | Q38FN CPU-only gate: KLD of an IQ2-expert hybrid GGUF vs the UD-IQ4_XS reference, with the A/A floor, plus an emulated r=3 replacement. Build on the MI210 only if r=3 KLD is within a predeclared multiple of the floor AND the projected decode beats the 76.68 t/s moe-cache hybrid | monitor | cpu-decode-roofline-program.md#track-moe-routing-tap-and-locality-measurement |
| D5-W1B-03 | Record: no IQ2+correction for Qwen3.6/Qwen4-35B-A3B (Q8_0 fits) or DS41F (IQ2 copy ~130 GiB). The Qwen4 slowdown is the open all-HBM PLE ablation | knowledge_only | model-evaluation-queue.md |
| D5-W1B-04 | Check the IQ2 vs Q2_K expert matvec cost on HIP before any IQ2-resident path | knowledge_only | quantization-and-low-bit.md#track-iqk-iquant-enablement |

## Dive-surfaced sources

| Source | Settles | Recommendation |
|---|---|---|
| arXiv 2511.15015 (DynaExq) | Static usage-based expert precision vs per-token upgrade | decline: RT-7 and MOE-STATIC-POOL-REPLAY already cover usage-based residency |

RapidMoE (intake-3543), IsoMoE (intake-3394), low-rank compensation (intake-3544), MoBiLE (intake-3545) and HOBBIT (intake-1200) are already in the index.

**Adversarial pass.** Two WebSearch queries found no independent replication or critique of this repository. RapidMoE's residual-split design appears only as a restatement in search results.

Artifact audit: clean
