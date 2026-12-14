# w1a — Stage-2b Wave-1 Expansion: exact vs approximate DSA selection (from intake-4014 LIGER)

Date: 2026-12-14 · Lane head `c3309ebad` · Structured output: `/mnt/raid0/llm/tmp/dive-20261214/stage2/w1a.json`
Entries (all `discovered_via: expansion`): intake-4034 Liger-DSA repo · intake-4035 DoSA (arXiv 2610.13990v1) · intake-4036 Guess-Verify-Refine (arXiv 2604.22312v1)

## Bottom line
| id | exactness | where it pays off | fit with our QSA (32/32 KLD=0 bit-exact) | action |
|---|---|---|---|---|
| 4034 Liger-DSA | approximate (98.34% recall via 4014) | DSA prefill, B1, ≤128K | breaks certification; NVIDIA-only | **decline** (reference only) |
| 4035 DoSA | exact (certificate + recovery) | prefill ≥512K (2.74× indexer, 1.94× TTFT); decode only 1.06–1.26× | compatible in principle; no sparse prefill indexer to target | **defer** |
| 4036 GVR | bit-exact (radix fallback) | decode top-k, N≥16K (avg 1.88×, ≤2.42×; 0.68× at 8K) | compatible; targets `k_top_k_w34c` directly | **screen → QSA-GVR-TOPK-1 (S1)** |

## New measurement: temporal overlap on our own QSA traces
I replayed the raw `indexer_top_k` dumps at `/mnt/raid0/llm/tmp/qsa_topk_traces_20261212/`. Shape: Qwen4-35B-A3B Q4_K_M on MI210, 10 QSA layers (3,7,…,39) × 63 decode steps, 2051 indices/step. The record format is `int32 layer, int32 n, n×int32 sorted idx`. The metric is the raw adjacent-step set overlap, which is GVR's α with no positional shift:
- **32K: mean α = 0.604** (per-layer means 0.496–0.725; min 0.177; n=620 pairs)
- **130K: mean α = 0.547** (per-layer means 0.429–0.610; min 0.073; n=620 pairs)

GVR reports α ≈ 0.35–0.50 in DeepSeek-V3.2 layers 20–60 and about 1–2% in layers 0–1. Our QSA prior is **stronger**, and no layer collapses. Caveat: there is one prompt per depth and 63 steps. The traces hold only indices, not scores, so GVR's Phase-2 secant iteration counts cannot be replayed yet.

Codebase grounding is in `handoffs/active/long-context-program.md` (S1 Stage 1). `k_top_k_w34c` takes 6.38% of wall time at 256K and 9.16% at 704K. QSA passes 32/32 bit-exact with KLD=0.000000 under `TOPK_SORT=1` at 1M/2M. A 1.88× top-k would therefore save at most ~3–4.5% of decode wall at 256K–704K.

## intake-4034 Liger-DSA — code inspection
- **Complete kernels, not a placeholder.** There is one commit (`fb54a04`). All 91 file hashes in `RELEASE_MANIFEST.json` match. Only the docs, experiments and traces were deliberately omitted. Validation consists of 21 CPU tests plus 28 single-layer H200 replays. The manifest sets `gpu_serving_run: false`. Scope is DeepSeek-V3.2 only, B1, ≤128K, with CP/MTP off.
- **Coarse scan** (`kernels/coarse/scan.cu(h)`):
  - Each CTA covers 128 keys × 8 anchors with 256 threads, one warp per anchor. `Dim=128`.
  - Shape guards are enforced: `Q8 only` and `G8 vectors only` (16 vectors).
  - Keys use 48 B/key with 64-token pages.
  - The 3-bit codes are unpacked by `expand_key12` into u8 in a **shared-memory** tile `keys[128*36]`: 32 data words plus 4 pad words per row.
  - INT4 queries are sign-extended to s8 **into registers** once per tile.
  - The product is computed by PTX `mma.sync.m16n8k32.s32.u8.s8.s32`, followed by an affine fix `d=2c-7*sum`.
  - The score is converted to ordered bits. An 11-bit prefix feeds a 32-shard × 2048-bin histogram via `__match_any_sync` + `atomicAdd`. A 14-bit prefix is stored for stable tie-breaking.
  - ⇒ The d03 phrase "unpack-into-MMA" is **narrowed**: the keys are staged in LDS, and only the queries go straight into registers.
- **Bitmap dedup** is Triton code in `pools.py` (`tl.atomic_or` on an *int32-per-key* bitmap, then a count/compact prefix-sum), not CUDA.
- **Decode histogram** is byte-preserved instrumentation of `deep_gemm/impls/sm90_fp8_paged_mqa_logits.cuh`. That kernel uses WGMMA, TMA and `__nv_fp8_e4m3`, with `HIST_BITS=11` (FP16-ordered bins) via `red.shared.add`. It requires `kNextN==1` and 512 math threads.
- **Top-k** is SGLang radix top-k (TopK=2048) with a new 10-bit coarse first pass.
- **MI210:** the coarse scan can be ported to INT8 MFMA on wave64. It needs about 18 KB of LDS out of 64 KB, and `match_any` would have to be emulated. The decode half is **blocked** because it is fused into an FP8 scorer, and gfx90a has no FP8.
- **EPYC:** u8×s8 maps to VPDPBUSD (AVX-512 VNNI). The repo has no CPU code.

## intake-4035 DoSA
- **Method:** a lossless certificate. A seed set lower-bounds the K-th score. Nonnegative head projections and joint residuals upper-bound the positive heads, and activation-informed aggregation bounds the negative heads. Refinement uses 4-query shared key streams, writes back compact score codes, and falls back to full-domain recovery on overflow or FP8 error flags.
- **Headline results:** up to 2.74× indexer speedup over SGLang and 1.69× over LiteTopK. TTFT improves by 1.94× and 1.50×.
- **Where the cost sits:** at ~1M tokens the indexer is 73.0% of prefill time on GLM-5.2 and 90.8% on DeepSeek-V3.2.
- **Decode:** only 1.06×, 1.11× and 1.26× at 256K, 512K and 1M.
- **Ablation:** without negative-head aggregation, candidate survival rises from 2.65% to 95.06% and indexer time is 9.51× higher.
- **Fit for us:**
  - Its exactness matches our certification bar.
  - Its gain is in prefill at ≥512K. At 128K it is only 1.19×.
  - Our llama.cpp DSA prefill is dense QK^T followed by a mask (deepseek32.cpp audit), so there is nothing to plug the certificate into yet.
  - It also requires (a) that the QSA indexer has the weighted-ReLU multi-head form (unverified) and (b) a re-derivation of the FP8 guards for Q8_0/BF16 keys.
- **Paper details:** the hardware is only stated as "NVIDIA GPUs". The authors disclose that the initial kernels were drafted with AI.

## intake-4036 GVR (NVIDIA, B200, TensorRT-LLM)
- **Algorithm:** Phase 1 computes previous-step Top-K stats (T0 = α·μ_hit + (1−α)·μ_miss). Phase 2 runs a secant count search, needing 1–2 passes in 84.3% of cases (≤4 passes in 99.4%). Phase 3 is a ballot-free collector. Phase 4 builds a 2048-bin SMEM histogram, then runs snap iterations.
- **Results:** bit-exact against torch.topk for N = 8K–131K. Average speedup is 1.88× (up to 2.42×), and TPOT improves by up to 7.52% at 100K with TEP8.
- **Synthetic B200 runs:** 0.68× at 8K, break-even at 16K, 1.75× at 131K.
- **Resources:** about 60 KB SMEM per CTA with `MAX_CANDIDATES=6144`. Exactness is conditional (Lemma 1) and is backed by a radix fallback.
- **MI210:** 60 KB fits in the 64 KB LDS but limits occupancy to 1 CTA/CU, so the candidate cap should shrink. The ballot-free design maps to wave64 `ballot`/`mbcnt`, and FP8 is not needed.
- **EPYC:** the counting passes are AVX-512 compare plus popcount, so the same approach works for the CPU LSA/QSA top-k.
- **Open issues:**
  - Our `:8070` runs MTP/DFlash2, so its decode top-k rows are M>1 verify batches. GVR lists MTP-aware decode as future work.
  - GVR's single-row prior would need to be adapted per draft position.

## Proposed
- **QSA-GVR-TOPK-1 (S1, screen)** in long-context-program.md:
  - Stage 0, no GPU: add score dumps to the existing trace hook and replay Phase 2/4 offline.
  - Stage 1: a HIP port behind an N≥16K switch with radix fallback. The gate is 32/32 KLD=0.000000.
  - Futility rule: stop if the median exceeds 2 count passes, or if the 256K upper bound is below 2%.
- **DoSA:** defer until the W1/D2 sparse prefill exists. **Liger-DSA:** decline.

## Dive-surfaced sources
- `https://github.com/NVIDIA/TensorRT-LLM` (`indexer_topk_decode`, the GVR code): **ingest-and-dive**. It is the porting reference.
- `https://github.com/llm-sys/flash-indexer` (DoSA code): **record-only** until there is a sparse prefill indexer.
- LiteTopK, DeepSelect and MISA (cited by DoSA): record-only. All are NVIDIA selection paths, and MISA is non-exact.
