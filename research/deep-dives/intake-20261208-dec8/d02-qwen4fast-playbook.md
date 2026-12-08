# d02 — Qwen4 fast engine and optimization playbook

Intake IDs: intake-3683, intake-3696  
Sources: https://github.com/chenwainuo/qwen4_fast ; https://github.com/alesha-pro/inference-optimization-playbook/commit/8ae16c8eb924a9e4c3d4547f40b173d616104b35  
lane_head: 204d5bb540ca46a5484b8304b159790418ef9de5  
Date: 2026-12-08

1. Could bounded exact head selection, signed-IQ prefill, or accepted-prefix commit change the next experimental Qwen4 kernel probe?
2. Which packing, error-bound and sparse-memory principles transfer to MI210 wave64 and Zen5 SIMD despite absent native FP6/FP4 instructions?
3. Would long-history KL drift, conservative bound slack, low expert occupancy or a matched quality baseline overturn the speed headline?

## Evidence boundary

Read both assigned raw-text files in full. Read targeted implementation files from the explicitly requested shallow qwen4_fast clone at `8889a88cdc612a068d6017b7a3db43613de9b576`, stored at `/mnt/raid0/llm/tmp/dive-d02/qwen4_fast`. This floating-main revision is independently pinned here; the raw README fetch has no commit identity. No underlying Strata/Maya implementation was fetched. The playbook extraction lists twelve changed files but includes only four rendered file diffs; detailed case, hypotheses and chapter bodies are missing. Results below are author reports, not locally reproduced measurements. No builds, hardware runs, production changes, handoff edits or index writes occurred.

## intake-3683 verification

| Claim | Verdict | Exact Locator & Evidence |
|---|---|---|
| Cauchy-Schwarz screen plus BF16 verification exists | CONFIRMED | Raw README “100% Bit-Exact BF16 lm_head”; clone `csrc/kernels_w15.cuh:1210` computes row norm and quantization residual norm; `kernels_w16.cuh:1205` screens; `engine.cu:2446` invokes screen, exact verifier, argmax. |
| Universal exact top-k / exact complete logits | OVERTURNED | `engine.cu:2476` calls `k_lm_head_argmax_stage2`; `kernels_tc.cuh:4377` returns partition maxima. This is a greedy top-1 path, not a general k-th-order threshold or full distribution. |
| Fixed finite survivor buffer silently loses candidates | OVERTURNED | `kernels_tc.cuh:4047` capacity 32768; `:4395` sets overflow, then `limit = ovf ? VOCAB_SIZE : raw_cnt`; `:4411` uses full row index on overflow. Preserve this safety path. |
| “MXFP6 expert packing” | OVERTURNED | Raw README says “MXFP6 attention + MXFP8 shared weights + exact BF16 lm_head”; `engine.cu:4267` changes head/attention/shared flags, not expert format. `:828` binds routed gu/dn packed bytes and dual scales; `kernels_w16.cuh:1379` identifies NVFP4 MoE. MXFP6 low4/high2 packing is real for head/projections. |
| PLE pinned-host PCIe lookup is actual implementation | CONFIRMED | `engine.cu:225-226` mapped host allocation/device pointer; `kernels_iq_sm86.cuh:1710` hashes prior/current tokens, loads IQ4_NL blocks directly and unpacks BF16 embeddings. Raw text reports FP8 20.5 GB or IQ4_NL 10.7 GiB tables. |
| DFlash2 B=8 accepted-prefix rollback/commit exists | CONFIRMED | `engine.cu:1518` captures accepted-length graphs, `:2948` commits PLE/GDN and QSA tails, `:2983` appends target auxiliary hidden states to 5-layer DFlash2 cache; `kernels_dflash2.cuh:768` describes anchor plus seven draft tokens. |
| Native Qwen4 MTP verified in qwen4_fast | NOT-FOUND-IN-SOURCE | Inspected engine exposes DFlash2; native MTP parity belongs to Maya in intake-3696. Do not conflate drafters or hidden-state interfaces. |
| 319 us, 99.991% pruning means universal zero-loss speedup | PARTIAL | README reports those numbers, approximately 22 survivors and 94.51% HE for a stated preset; finite benchmark parity is not proof for all inputs/backends. Other README tables use different workloads/settings. |

## intake-3696 verification

| Claim | Verdict | Exact Locator & Evidence |
|---|---|---|
| Five signed IQ2/IQ3 down kernels improve live prefill | CONFIRMED | Added CHANGELOG line 5, README line 20: Strata `6328e2f1e`, single RTX 3090, GSQ-RCO pp8192 2248 → 5021 tok/s, pp2048 1630 → 4069; no repetition count in excerpt. Confirms reported result, not underlying implementation. |
| GSQ-RCO IQ3_XXS beats UD-Q4_K_XL on PPL | PARTIAL | Added `cases/README.md:67` says non-uniform GSQ-RCO beat 23 GB Q4_K_XL on PPL; no PPL numbers, corpus, explicit UD filename or quality protocol. `:48` identifies GSQ signed down formats in 39/40 layers and one IQ1_M gate/up layer. |
| Q8 dp4a drift 0.0033 → 0.217 over 2048 tokens | CONFIRMED | Added README line 30 gives ranges 0.0033–0.0037 at 24 prompt tokens, 0.186–0.217 at 2048, excluded from main. Do not turn range endpoints into one paired trajectory. |
| Maya exact off == mtp == on and prefill improvement | CONFIRMED | Added README line 21: UD-IQ4_XS pp8192 1460 → 3294 tok/s; p2048 on up to 176.0 UD / 220.1 GSQ tok/s. Output length, repeats and full parity transcript absent. |
| cp.async staging always improves IQ3 prefill | OVERTURNED | Added CHANGELOG line 5 explicitly lists cp.async-staged IQ3_S down loads among negative results. |
| “FP22” names an MI210-supported native numeric format | NOT-FOUND-IN-SOURCE | Only an implementation label “FP22 dense GEMM” is present; its decomposition/error model is absent. Treat as a source term to inspect, not a hardware capability. |

## Hardware & Local Codebase Grounding

Local root inspected at `204d5bb`; read-only llama.cpp at production SHA `32a68f07aa52a7ece99bcccd365119071bb7feea` (`32a68f0`). File references below identify source, not a built/running binary. Production remains frozen.

| Mechanism | MI210 gfx90a / CDNA2 | Zen5 EPYC 9655 / NPS4 | Local grounding / implementation cost |
|---|---|---|---|
| Exact bounded head selection | Replace native MXFP6/FP8 MMA with packed INT8 + residual bound or software-unpacked FP16 MFMA. Recompute bounds for actual stored reconstruction and accumulation arithmetic. Use wave64 native tiles or explicitly isolated 32-lane subgroups; do not mechanically change warp constants. | Use AVX-512 VNNI coarse score and FP32/BF16 survivor dots. BF16 pair-dot reduction order may differ from CUDA FMA; declare local reference arithmetic. Partition vocabulary rows, share only monotone lower bound, merge deterministic maxima. | Source `kernels_w15.cuh:1210`, `kernels_w16.cuh:1240`, `kernels_tc.cuh:4377`; local `ggml/src/ggml-cpu/arch/x86/quants.c:105` already provides VNNI unsigned×signed dot building blocks. Medium/high port cost; head bandwidth must dominate first. |
| FP6 packing | No native FP6, FP8 or FP4 tensor path. Decode low4/high2 e2m3 plus group-32 UE8M0 scales into FP16 tiles; block-32 semantics survive wave64. LDS staging is a cost to measure. | SIMD nibble/high-bit unpack and table conversion; compare compact read + unpack against existing Q6/IQ and FP16/BF16 layouts. AVX-512 alone does not provide native FP6 arithmetic. | Source `kernels_w15.cuh:1210-1274` has 1024 low-plane bytes + 512 high-plane bytes + 64 scale bytes per 2048-weight row, plus bounds. Routed experts use NVFP4. High cost for whole-engine port, moderate isolated head probe. |
| Signed-IQ fused prefill | Preserve codebooks, signs and sub-block scales: unpack exact small integer values into signed INT8, feed MFMA i32, apply each scale at its correct boundary. Requantizing full weights to Q8 is a different algorithm. Start 16×16×16 i8 wave64 mapping and compare FP16 fallback. | VNNI unsigned×signed requires correct sign handling/offset correction; AVX512-VNNI is not automatically signed×signed. Reuse activation tiles across expert rows; compare BF16 dot for sufficiently occupied expert batches. | `ggml/src/ggml-cuda/mma.cuh:1305-1315 @32a68f0` already dispatches CDNA2 to two `__builtin_amdgcn_mfma_i32_16x16x16i8` calls; `mmq-q8-w8.cu:534,660` supplies a lane-layout reference, not an IQ2/IQ3 implementation. Local x86 `quants.c:105,123` distinguishes signedness variants. Moderate per-format port, high coverage/dispatch cost. |
| Sparse PLE lookup | 64 GB HBM creates a third option: keep table resident if measured combined weights, KV and scratch fit. Compare HIP mapped pinned-host lookup vs explicit batched DMA vs HBM; zero-copy still moves bytes over PCIe. Check IOMMU/registration and NUMA placement. | Host table is ordinary RAM; bind lookup workers and first-touch allocations per NPS4 domain. Compare row sharding/replication of hot blocks and batched gather; cross-domain traffic can overwhelm sparse lookup savings. | Source `engine.cu:225` and `kernels_iq_sm86.cuh:1710` implement direct hash→row→IQ4_NL decode. Sixteen 128-element heads yield 2048-dimensional output per token. Low/moderate probe cost; do not copy the full table per token. |
| DFlash2 / native MTP | Port static shapes with HIP graph/event dependencies; NVIDIA PDL has no automatic substitute. Compare serial accepted-prefix commit before introducing overlap. Verify GDN recurrent/conv, PLE history and QSA index tail as one state boundary. | Parallelize draft/target only if they do not compete for the same memory bandwidth. Sweep fixed physical-core budgets within NPS4; measure useful accepted tokens per total wall time. | Source `engine.cu:2948-2983`; local `scripts/champion/fold_gates/fold_step_c.py:1-11 @204d5bb` requires real served `n_probs=0` path, fresh-server comparisons and teacher-forced fork probes. High integration cost; reuse existing INF-50 checks. |
| Chunked WY GDN / QSA | Preserve math and scaling, tile to wave64, use FP16 or INT8 MFMA where numerically valid. Deterministic QSA selection/tail handling matters independently of score acceleration. | Cache-block GDN state and vectorize recurrent update; sparse selected-KV gather can become memory-latency limited. | Source README names chunk-64 WY and Top-512 groups (=2048 KV tokens); `kernels_iq_sm86.cuh:1756` begins INT8 group scorer. No claim of locally integrated Qwen4 support. High port cost; only isolate if profile identifies bottleneck. |

### Bounds, tiling and exactness conditions

Let stored coarse vectors be ŵ and x̂. The portable bound is |w·x − ŵ·x̂| ≤ ||w−ŵ|| ||x̂|| + ||w|| ||x−x̂||, plus a conservative numerical accumulation/rounding allowance. The implementation uses this structure, a `2e-5 * ||x̂||` addition and `0.005` slack (`kernels_w16.cuh:1240,1303`). Those constants are not a portable proof. Maintain outward-rounded row norms/bounds; independently establish numeric allowance for MFMA/VNNI/reference reductions. Keep candidates with upper bound equal to threshold, define deterministic tie ordering, handle nonfinite inputs via full scan, and retain overflow full scan. For actual top-k, use a certified k-th lower bound and verify survivors; current argmax threshold cannot certify k>1. A full sampling distribution still needs logits or another validated algorithm.

An illustrative initial gfx90a signed-IQ tile is M=32 expert output rows, N=16 routed tokens, K=128 input elements. INT8 A+B staging is 4096+2048=6144 bytes; double buffering is 12288 bytes before quant metadata, bank padding and other scratch, below 64 KB LDS. INT32 accumulator footprint is 32×16×4=2048 bytes distributed across threads, before decoded codebooks/registers. This is a budget estimate, not compiled occupancy. Choose MFMA lane mapping from local `mma.cuh`, check spills/LDS bank conflicts and low-N waste. Dispatch sparse decode and low expert occupancy to vector/FP16 paths; a fast prefill tile is not automatically a fast decode kernel. Preserve per-format codebook decode before attempting fusion or async staging.

### KLD history-length comparison

`fold_row_guard.py:158-171 @204d5bb` sets GPU absolute gate 0.003; CPU gate uses A/A floor 0.040492 with 50% margin (effective 0.060738 in that helper). Thus source short-window 0.0033–0.0037 would already fail the local GPU threshold. Its long-window 0.186–0.217 would exceed both helper thresholds, but cross-model/corpus numbers do not establish local failure rates. This helper validates numbers; it does not establish the length or token mask of a running KLD evaluation. Inspected fold files do not resolve the active producer's continuous history; a claim that “our gate is only 24 tokens” would be invented.

Distinguish 2048-token context/history, scored-position count and generated continuation length. Audit all three plus state reset boundaries. Five independent chunks can miss drift if recurrent state resets between them. Use identical teacher-forced prefixes for distribution comparisons, plus separate unforced spec/nospec generation for acceptance/state parity; do not compare KL on diverged contexts. Probe at 24, 256, 1024 and 2048 positions over one uninterrupted history and a later multi-turn continuation. Per-window/worst-tail statistics accompany mean KL. Keep existing measurement math and ratified thresholds unchanged; this packet proposes experimental coverage, not policy edits.

## Derived Actionables Ledger

Owning handoffs below are proposed routing targets, not claims that task rows were filed or accepted. No handoff read/write is necessary for this worker packet.

| Actionable ID | Source | Owning Handoff | Proposed Task / Probe / Decline | Hardware Target |
|---|---|---|---|---|
| A-D02-1 | intake-3683 | kernel-champion-and-promotion (proposed routing) | probe: Experimental bounded-head argmax: MI210 INT8/FP16 screen plus exact BF16 survivors; Zen5 VNNI screen; prove outward error bounds, ties, NaN handling and overflow fallback before timing. | MI210 + Zen5 |
| A-D02-2 | intake-3683 | INF-50 (proposed routing) | probe: Qwen4 DFlash2 accepted-prefix replay: compare all GDN/PLE/QSA state and multi-turn tokens vs nospec; measure draft/verify/commit separately on MI210 and Zen5. | MI210 + Zen5 |
| A-D02-3 | intake-3683 | kernel-champion-and-promotion (proposed routing) | probe: Compare host-mapped, batched DMA and HBM-resident PLE; CPU local-NPS4 placement; retain sparse lookup semantics and report PCIe transactions, latency and memory budget. | MI210 + Zen5 |
| A-D02-4 | intake-3696 | kernel-champion-and-promotion (proposed routing) | probe: Preserve IQ2/IQ3 codebooks and per-block scales while unpacking signed int8 into gfx90a MFMA tiles; compare FP16 fallback and Zen5 VNNI/BF16 paths per quant and token occupancy. | MI210 + Zen5 |
| A-D02-5 | intake-3696 | kernel-champion-and-promotion (proposed routing) | probe: Audit actual KLD position masks and extend experimental coverage to continuous 2048-token recurrent histories with 24/256/1024/2048 checkpoints, matched teacher-forced tokens and generation parity. | MI210 + Zen5 |
| A-D02-6 | intake-3696 | kernel-champion-and-promotion (proposed routing) | probe: Verify GSQ-RCO IQ3_XXS vs UD-Q4_K_XL PPL on identical corpus/tokenizer/window and exact per-tensor manifests; no quality ranking from bits or model-size labels. | MI210 + Zen5 |
| A-D02-7 | intake-3683 | kernel-champion-and-promotion (proposed routing) | monitor: Software-decode MXFP6 projection/head layout on MI210 or Zen5 only after measured head/projection bandwidth bottleneck; compare against existing IQ/INT8 before broader port; routed experts are NVFP4, not MXFP6. | MI210 + Zen5 |
| A-D02-8 | intake-3696 | kernel-champion-and-promotion (proposed routing) | monitor: Keep cp.async staging negative result as a dispatch caution; revisit LDS double buffering only if profiling exposes unhidden loads at useful expert occupancy. | MI210 + Zen5 |

### Bounded probe contract

Proposed implementation owner: experimental kernel owner for A-D02-1/3/4/5/6; INF-50 owner for A-D02-2. First freeze model/tokenizer/tensor-type manifest, raw source SHA, baseline build/source manifest, backend flags, corpus/prompt IDs and per-item outputs. No whole-engine clone adoption is implied. Reuse existing lane gates and stage these probes in experimental trees only.

A-D02-1: test adversarial near ties, zero/extreme/nonfinite inputs, deliberate survivor overflow and held-out real hidden states; stop at any incorrect selection or unbounded arithmetic case. Compare full BF16 reference head with the same local reduction/tie contract; timing follows correctness, not vice versa. A-D02-4: exact integer/codebook dequant and scaled-dot reference for every dispatched quant format precedes prefill timing; retain FP16 fallback at unsupported/low-occupancy shapes. Report all mismatches, unsupported formats and invalid cases in denominators.

A-D02-2/5: reuse matched spec/nospec and A/A controls, include accepted lengths 1..8, rejection boundaries, long history and a held-out second turn; save tokens, logits and state hashes per boundary. Stop on first reproducible hard fork or gate violation. A-D02-3: compare all three table placements with equal model/KV allocation, cold and warm lookup sets and observed PCIe transfers during execution; CPU preflight and domain placement are prerequisites. A-D02-6: matched tokenizer/corpus and identical scoring masks are required before PPL ranking.

For performance, use a small paired smoke slice with baseline self-variation first, save each pair and stop for futility if benefit is no larger than observed baseline variation. Advance to repeated/long A/B only after the targeted numerical and backend gates pass; no predicted token/s from RTX figures. Broader MXFP6 or LDS staging work is triggered only by a measured bottleneck, not by missing upstream plumbing.

## Cross-reference and novelty

Local `research/intake_index.yaml:457714-457908 @204d5bb` identifies intake-3106 as the previous `3295e9f` playbook (138 hypotheses, seven model cases), with earlier p_min=0.5 and checklist integration. This commit increments to 148/eight and adds Qwen4-specific signed-IQ prefill, quality and recurrence evidence. It is an incremental re-encounter, not grounds to reinstall the external skill. NVIDIA engine parity and Maya native-MTP parity are independent implementations, not mutual reproductions of every claim.

## Dive-Surfaced Sources

Only URLs literally observed in the assigned raw text are proposed below; Hugging Face model names without explicit URLs were not expanded into invented links. Unrelated observed links are omitted rather than declined.

| URL/ID | Bearing Entry | What It Would Settle | Recommend |
|---|---|---|---|
| https://github.com/alesha-pro/Strata | intake-3696 | Exact five signed-IQ prefill down-kernel implementations, codebook and scaling semantics at 6328e2f1e. | ingest-and-dive |
| https://github.com/mw00/project-maya/pull/1579 | intake-3696 | Long-horizon Q8 KL protocol, rejected changes, FP22 definition and native MTP rollback/parity. | ingest-and-dive |

Artifact audit: clean
