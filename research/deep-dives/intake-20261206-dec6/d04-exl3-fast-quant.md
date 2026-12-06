# d04-exl3-fast-quant (2026-12-06)

Entry: exl3fast (intake-3579). Pins: MiaAI-Lab/exl3-fast-quant ce20cf690010bb5efe8754e3d2d7114ffff25d28 (single commit, 2026-12-03); upstream turboderp-org/exllamav3 HEAD 1a572759cac402190a9a2b4e0d2cd0bed08c0896 (2026-12-04, v1.7.0 + 1). No GPU here: nothing was built or run.

## Claim table
| Claim | Verdict | Evidence |
|---|---|---|
| quantize_tiles 2.47x/2.17x/1.83x at K=2/3/4 | PARTIAL | Shape: 4,608 tiles, cb=1 mcg, 2x RTX PRO 6000 Blackwell sm_120, CUDA 13.3: 103.32->41.82, 87.25->40.22, 68.20->37.18 ms. Baseline is the pre-2026-09-12 upstream kernel (16-bit traceback, 512 threads). Upstream commit 03aed709 (first in v1.5.0) turned on its own optimized kernel "for every K on sm_120" (doc/env_vars.md). No comparison to upstream HEAD exists. |
| "0 bit diffs / 291 of 291" | PARTIAL | Compared quantize_tiles output (idx, decoded w) against outputs saved from the unmodified kernel: 32 (K 1..8 x cb 0..3) x 9 synthetic cases (rand b1/17/188/189/564, zeros, tied_const, tied_pattern, extreme) = 288, + 3 random 4,608-tile cases (K=2..4). The "extreme" case skips rows 0-1 (overflow rows, "no crash" only). cb=3 (TrellisMX, e4m3) does not exist in upstream history (git log -S empty); upstream has 24 instances (cb 0..2). v1.1.0 default (argmin fix, 8-wide) is not bit-exact vs unpatched by design and no committed record re-runs the 291 cases on it. Full pipeline is not bit-exact: S differs ~1e-5 (README attributes this to baseline RNG race), 1-GPU proxy_err mean 0.00570893 vs 0.00570895. |
| End-to-end 2.04x / 1.78x | PARTIAL | 587B-expert MoE (48x384, H=4608, I=2304), layers 0-1, 32 cal rows (62,560 tokens): 1,348.4 s (chunk 16) vs 757.7 s (chunk 24) vs 661.7 s (chunk 32). Chunk differs between arms (smaller traceback memory enables larger chunks), n=1 each. Peak VRAM GPU0 91,774 -> 85,988 MiB (-5.65 GiB) at chunk 24, but 89,348 at chunk 32 (GPU1 rises 70,236 -> 75,752). |
| argmin_cost off-by-1 fixed in v1.1.0 | PARTIAL / reattributed | See below: real in old upstream, fixed upstream 2026-09-12. |
| closed-form scale + warm g_scale | PARTIAL | Closed-form = upstream refit_scales (2026-09-19). Warm g_scale repo-only. |
| multi-GPU RNG race fixed | PARTIAL | Fix present; unfixed pattern still at upstream HEAD by reading; not reproduced. |
| 1.1T MoE at 2.5 bpw, 203,778 tokens, 11 domains | NOT-FOUND-IN-SOURCE | grep of repo for 1.1T, 2.5 bpw, 203778, 363 GiB, 11 domains: no hit. No artifact. |

## Mechanisms (what is in the source)
- Traceback edges: per edge only the K-bit branch index k is stored (temp_edges uint8). edges_bytes = edges>>2 for K<=2 (2 bits/edge), edges>>1 for K=3,4 (4 bits), edges for K>=5. Backward rebuilds prev_edge = (k<<(16-2K)) | (edge>>K), encoded = (k<<Kr)|edge. Per tile K=2: 1 MiB vs 4 MiB at 1 byte/edge.
- Argmin: update_min_h2 does __hlt2_mask(err2,min_err2) then (e&m)|(min&~m) on both the packed costs and the packed (k0|k1<<16); strict < keeps first-wins ties.
- Per-thread width: 4-wide = 2 half2 over 4 consecutive out_edge_idx sharing in_edge (K>=2); 8-wide (4 half2, uint4 cost store) for K=2,3 and cb 1..3 only. GB10 proof: K2 REG 64 STACK 0, 158.98->155.03 ms (+2.5%); K3 REG 40 STACK 0, 144.19->140.64; K4 8-wide REG 40 STACK 256, 141.46->288.80 ms, so kept 4-wide. 2,304 tiles, n not stated.
- Also: pass-1 write skip (i<128 rows of the first forward never read), thread 0 serial traceback into aliased smem then 256 threads decode in parallel, 1024 threads/block K=2 else 512 with __launch_bounds__(512,3), cb==3 linear-step fast path, 64-bit tile offsets, local_idx<0 guard.

## What upstream HEAD already has (compare against 1a572759)
| Item | Upstream HEAD | Repo |
|---|---|---|
| argmin reads final-step costs | YES since 03aed709 2026-09-12 (v1.5.0; also v1.6.7) | fix with opt-out flag |
| byte traceback (1 B/edge K>=2, 1 bit K=1) | YES | 2/4-bit packing for K=2..4: NOT upstream |
| pass-1 dead-store skip (pre_state>=0 or ri<L/2) | YES | same idea |
| packed integer cost<<16|pred min argmin | YES (K=4..8; K=2,3 use scalar half compares) | half2 mask+LOP3 select: NOT upstream |
| register-cached decoded codebook, 1024 threads | YES (values[NP][NC]) | procedural decode, 4/8-wide: different |
| parallel traceback decode | no (thread 0 decodes) | repo only |
| closed-form per-column scale | YES refit_scales (2026-09-19, default on, adds input-side su solve, no clamp) | post_ldlq_sv, batch path only, clamp [0.5,2] |
| warm-started g_scale | no (coarse 10 + fine 5 grid) | repo only |
| RNG race | pattern still present (global manual_seed, global finalize mutex) | thread-local Generator + per-H_data lock |
| cb==3 codebook | absent | present (fork) |
The patch does not apply to upstream HEAD (git apply --check fails on all four files) and its base matches no upstream commit I tested; the kernel header says cb=3 which upstream lacks. The community note is substantially right for the kernel; the not-in-mainline residue is 2/4-bit packing, half2 mask argmin, 8-wide, warm g_scale, RNG fix.

## v1.1.0 details
- Off-by-1: after forward() the buffers are swapped at the start of each step, so after step i=255 temp_costs holds step 255 and temp_costs_inc holds step 254. Old upstream argmin_cost() (in quantize_tiles_kernel.cuh) read temp_costs_inc[e], so the end state fed to the first backward(128,false,...) was minimised over step-254 costs. Fix reads temp_costs. Effect (GB10 sm_121, 16 Inkling-2-Mini NVFP4 experts 2304x1152, outlier Hessians): tile MSE -0.20% K=2, -0.12% K=3, -0.04% K=4; held-out out_S -0.20% K=2. Opt-out: -DEXL3_EXACT_UPSTREAM_ARGMIN_BUG. Upstream's own commit message calls it an "off-by-one error in selecting initial state (slightly reduced error for K=2)". Does not exist at HEAD.
- post_ldlq_sv: after LDLQ, A = had_r(wq), B = had_r(wr) (quantized and regularised weights back out of the right Hadamard); alpha_j = (A_j^T H B_j)/(A_j^T H A_j), clamp [0.5,2.0], sv *= alpha. It minimises (B_j - alpha A_j)^T H (B_j - alpha A_j) per column, i.e. the Hessian-weighted layer-output error, trellis held fixed. proxy_err -0.68/-0.55/-0.53% (K=2/3/4). Applied only in quantize_exl3_batch.
- fast_g_scale: 5-point grid step 0.075 around shared_in["g"] or prior {2:0.98,3:0.94,4:1.00}, parabolic refine, fallback to full search if min at grid edge. 1.59/1.54/1.55x scale-search speed. Weakness: priors come from one model family; the full search's coarse stage uses a 1/3 subsample over 0.1..1.9 while the fast path evaluates the full sample; no per-component quality delta published.
- Rejected by the author: shortened pass-1 (W64, 1.31x but MSE +0.66% at K=2), Hessian-weighted g_scale (+0.10%), two-pass LDLQ (-0.33%, 2x slower).

## Operator "Specifically" answers
1. Off-by-1: exactly the argmin read of temp_costs_inc (step 254) instead of temp_costs (step 255) in argmin_cost(), upstream quantize_tiles_kernel.cuh; MSE effect above; flag above; fixed upstream 2026-09-12, absent at HEAD and in v1.6.7.
2. INF-80 vendoring: the lane vendors EXL3 decode/inference only (EXL3-3 gfx90a oracle + wave64 GEMV, EXL3-4 MFMA, EXL3-5 mixed-K MoE, EXL3-6 llama.cpp CPU operator; handoffs/active/quantization-and-low-bit.md:L61-L87, L115 @ 5d731fe). The quantizer is not vendored: NARIQ-EXL3-FEAS-1 closed BLOCKED (:L272-L275 @ 5d731fe) on exllamav3-v1.6.7, refuses wave64 gfx90a, 32-lane shuffles, no CPU Viterbi, costed at 2-4 agent-days MI210 port or 40-110 min AVX-512 on 24T for Qwen3-4B (4.762e14 edge evals; matches 14,192,640 tiles x 2 passes x 256 steps x 65,536). The off-by-1 does not touch decode and is already absent from that pin. Upstream HEAD still rejects wave64 (arch_list.py "supports wave32 (RDNA) GPUs only"). Earlier intake-1533..1558 are decode/CPU-MoE/commit entries (titles only read), none a quantizer.

## Hardware lens
| Principle | MI210 (gfx90a, wave64) | Zen 5 (AVX-512, no FP16) |
|---|---|---|
| 2/4/8-bit traceback packing | works with change: byte-granular stores; the 4-wide uint16/uint32 pack is wave-agnostic; port cost small once kernel exists | works: vpmovwb/shift packing; traceback streamed per tile, ~1 MiB per tile at K=2 |
| branchless packed argmin | works with change: v_pk_fma_f16/v_pk_add exist but no packed compare-select; replace with upstream integer key (cost_bits<<16 | pred) and v_min_u32 (or v_pk_min_u16 on costs + one select; verify against CDNA2 ISA) | works: vcmpps k-mask + masked blend is native; fp32 costs (no AVX512-FP16); not bit-identical to GPU fp16 |
| 4/8-wide per thread, spill gate | works with change: re-tune; gfx90a has 512 VGPR budget per wave64 so K=4 8-wide may not spill, needs measurement; reductions become 64-lane | works: zmm unrolling; limit is 32 zmm registers, so 8-wide ~ 4 zmm of accumulators |
| closed-form scale | works: pure GEMM-level torch/BLAS code | works |
| warm g_scale | works (host logic) but needs its own quality gate | works |
| K=2 LDS | K=2 two cost arrays = 64 KiB = whole LDS: alias scratch as upstream ROCm path does | n/a (L2: 65,536 x 4 B decode LUT = 256 KiB) |

## Derived-actionables ledger
1. knowledge-only: future Qwen4 EXL3 quantization pins upstream >= v1.5.0 and does not use this repo.
2. monitor: scope MI210 wave64 port on upstream optimized kernel; this repo's packing and warm g_scale as optional deltas (needs host run).
3. decline: reproduce multi-GPU RNG race (no NVIDIA GPU on host).

## Dive-surfaced sources
- https://github.com/turboderp-org/exllamav3 : read in full from disk at the pinned SHA; decline further ingest.
Adversarial search (2 queries): no independent replication, criticism or mention of exl3-fast-quant found; negative is provisional.

### SOURCE-QUARANTINE
url: https://raw.githubusercontent.com/MiaAI-Lab/exl3-fast-quant/ce20cf690010bb5efe8754e3d2d7114ffff25d28/CHANGELOG.md | retrieved: 2026-12-06T10:18:21.105540Z | sha256: 9cd861a6e004
> After `forward(128, -1)` completes step `i = 255`, the final-step costs reside in `temp_costs`, while `temp_costs_inc` holds step `i = 254`. Upstream EXL3 read `temp_costs_inc`, feeding an off-by-1 edge into `backward(128, false, ...)`.

Artifact audit: clean
