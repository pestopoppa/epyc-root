# Wave 1B — Strata qwen4-opt, MiniMax-M4, MiniMax Sparse Attention

Source shard: `wave1_shards/wave1b.json` (25 claim anchors, all pass check_quote.py: found + numeric_ok).

## intake-3436 — Strata qwen4-opt fork - Qwen4-35B-A3B at 319.6 tok/s on a single RTX 3090 (fused 256x8 route+plan, sm_86 fusion defaults, native MTP pack)

Verdict: **worth_investigating** · credibility 2 · read depth FULL

**Reader should conclude:** Take the patterns, not the numbers: (1) a one-wavefront fused top-k+expert-plan kernel is a small, portable launch-count win for 256x8 MoE decode; (2) a draft-vocab-subset MTP head cuts head bytes ~6x (40,525 of 248,320 rows) but makes drafting blind to non-English/out-of-subset tokens - acceptance must be measured per language/code slice and confidence gates must not use subset-renormalized probability. Do NOT cite 279.6/319.6 tok/s as reproducible, and do NOT claim the fork ships a Qwen4-specific draft vocabulary.

| # | Claim | Status |
|---|---|---|
| 0 | Strata qwen4-opt reports 288.8 tok/s prose / 319.6 tok/s code decode for Qwen4-35B-A3B UD-IQ4_XS with 256K int8 KV + native MTP + CPU vision inside 23,954 / 24,576 MiB on one RTX 3090. | PARTIAL |
| 1 | UD-IQ4_NL fits 262,144-token q4_0 KV + MTP (Q4_0 + 40.5K vocab) in 23,708 / 24,576 MiB at 279.6 tok/s prose decode. | PARTIAL |
| 2 | qwen4-opt fuses Qwen4's 256x8 top-k routing and resident_plan into a single kernel launch (route_and_plan_256x8); upstream native_router fast path only handled 512x10. | PARTIAL |
| 3 | qwen4-opt enables STRATA_QFUSE=1, STRATA_Q8_INPLACE=1, STRATA_SMALL_UNR=3 and STRATA_Q8_SM60_BPS=6 as sm_86 defaults, plus lfuse_on(n >= 1), self_commit, Gated DeltaNet (gdn_ab_body) and native_bf16 GEMV optimizations. | PARTIAL |
| 4 | qwen4-opt packs the Qwen4 MTP Q8_0 GGUF into a Q4_0 + 40.5K EN draft-vocab runtime pack. | OVERTURNED |
| 5 | Pure T=1 decode (MTP off) improved from 165.6 to 181.4 tok/s and pp8192 prefill from 1,638.4 to 3,006.4 tok/s (+52.4%) over v0.2.25 + PR #7774. | PARTIAL |
| 6 | The per_layer_token_embd n-gram table stays in system RAM (--ple-io ram) and mmproj-F16 (858 MiB) runs on CPU via strata-vision at 0 MiB VRAM. | CONFIRMED |

Actionables:
- D4-W1B-01 (monitor): If/when the MI210 Qwen4-35B-A3B path gets a custom MoE decode kernel, fuse router top-8 + softmax-over-picks + shexp-gate row (LFUSE pattern) into one wave64 launch; use the LDS atomicMin/atomicAdd grouping (m8 variant), not __match_any_sync.
- D4-W1B-02 (knowledge_only): Policy for any draft-vocab-subset MTP/DFlash head on our stack: gate adoption on per-slice acceptance (code, CJK, other non-English, tool-call JSON) vs full-vocab head, and compute the draft-confidence gate on full-vocab-normalized mass (or add an out-of-subset logsumexp bucket).
- D4-W1B-03 (monitor): Concatenate ffn_gate_inp_shexp onto ffn_gate_inp in our GGUF load path so router + shared-expert gate are one mat-mul per layer (CPU + HIP).

## intake-3437 — MiniMax-M4 - Scaling Model Intelligence Under Compute Constraints (repo README + 78-page technical report)

Verdict: **worth_investigating** · credibility 3 · read depth PARTIAL

**Reader should conclude:** M4 is a design reference, not a runnable artifact (weights unreleased). Port two inference-only ideas: speculative online softmax (needs only top-1 block first; ~10% of sparse-attention kernel time at best) and lookahead-driven KV/PLE prefetch as a hint. Do NOT claim MFlashKV latency neutrality is measured, do NOT assume our DS41/QSA indexers emit score-sorted blocks, and do NOT treat the 950DT-vs-GB300 comparison as apples-to-apples.

| # | Claim | Status |
|---|---|---|
| 0 | MiniMax-M4 is a natively multimodal MoE with 2.74T total parameters, 66B active parameters per token and a 1M-token context window. | CONFIRMED |
| 1 | MSA2 together with MFlashKV lets runtime KV caches be offloaded directly to SSDs without compromising latency. | PARTIAL |
| 2 | The model scales RL out across clusters with domain-expert models and scales back in via multi-teacher on-policy distillation (MOPD) into one model. | PARTIAL |
| 3 | On the Ascend 950DT accelerator M4 achieves higher throughput and lower latency than many smaller open-weight models running on GB300. | PARTIAL |
| 4 | Weights are not yet released (release status: 'soon'). | CONFIRMED |

Actionables:
- D4-W1B-04 (monitor): When a gather-based sparse attention kernel exists for DS41/Qwen4 QSA on MI210, add speculative online softmax: argmax-block-to-front after top-k (no sort), skip max/rescale, per-block violation flag with fallback; A/B vs standard online softmax with bit-exactness check.
- D4-W1B-05 (knowledge_only): Record layout rule: host/SSD KV tiers should use 4 KiB-aligned KV blocks (e.g. 16 tok x 256 B q8) so tier reads have zero amplification; and lookahead-hint prefetch (indexer of layer n run on layer n-2 residual) as an inference-only prefetch scheme.
- D4-W1B-06 (monitor): Re-dive MiniMax-M4 when weights + inference code land (vocab, MSA2 kernels, DSpark draft).

## intake-3461 — MiniMax Sparse Attention (MSA) - arXiv 2606.13392v2

Verdict: **adopt_patterns** · credibility 4 · read depth FULL

**Reader should conclude:** MSA is a trained architecture, not a drop-in for Qwen4 QSA or DS41 - adopt only kernel patterns (warp-heap top-k, exp-free selection, KV-outer Q-gather for large-G-free GQA prefill, LSE split-K combine). Do NOT call it 'MSA2' and do NOT cite its 14.2x/7.6x as achievable on MI210 (Hopper TMA/PDL, 1M context).

| # | Claim | Status |
|---|---|---|
| 0 | MSA reduces per-token attention compute by 28.4x at 1M context and achieves 14.2x prefill and 7.6x decoding wall-clock speedups on H800. | PARTIAL |
| 1 | MSA selects k = 16 blocks of B_k = 128 tokens, i.e. a 2,048-token key-value budget per query and GQA group. | CONFIRMED |
| 2 | The Index Branch adds only two projection matrices to standard GQA and selects blocks independently for each GQA group. | CONFIRMED |
| 3 | The sparse kernel uses KV-outer iteration with Q gather to maximize arithmetic intensity, with a two-kernel split and LSE combine using Programmatic Dependent Launch. | CONFIRMED |
| 4 | The TopK kernel has each of a warp's 32 lanes stream a 1/32 stride of the row and keep a k-element min-heap in shared memory. | CONFIRMED |
| 5 | Since softmax is order-preserving, the selection forward pass bypasses the max/exp/sum steps and passes raw scores to selection. | CONFIRMED |
| 6 | MSA-CPT converts a GQA checkpoint trained on 2.6T tokens with 400B tokens of continued training, the first 40B for indexer warmup. | PARTIAL |

Actionables:
- D4-W1B-07 (knowledge_only): For the MI210 DS41/QSA sparse kernels: block-level top-k (k<=128) via per-lane LDS heap + wave merge; token-level top-k (k=2048) stays radix-threshold. Add exp-free selection where any softmax precedes selection.
- D4-W1B-08 (immediate): Correct the intake label: 3461 is MSA (v1, arXiv rev v2); MSA2 lives only in the M4 report (intake-3437).

Artifact audit: clean
