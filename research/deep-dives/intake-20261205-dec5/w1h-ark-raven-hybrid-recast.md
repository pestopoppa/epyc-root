# W1-H deep dive: Ark (attention routing kernels), goombalab/ark, Raven, Hybrid-Recast

Lane head `d6f22d3` · 2026-12-05 · JSON: `/mnt/raid0/llm/tmp/dive-dec05-2026/wave1_shards/wave1h.json`
Scratch (byte models, anchor checks): `/mnt/raid0/llm/tmp/dive-w1h/` (`w1h_byte_models.py` → `.out`, `anchors.json`, `check_all.py` → `anchors_checked.json`, `build_json.py`).

| Entry | Read | Verification | Verdict | Relevance |
|---|---|---|---|---|
| intake-3530 Ark, arXiv 2612.06276 | FULL (references only skimmed) | dive-verified, 11/11 anchors pass | worth_investigating | medium (Stage-1 said high) |
| intake-3531 goombalab/ark | FULL (API metadata) + live re-check | dive-verified, 4/4 | worth_investigating (watch only) | medium |
| intake-3546 Raven, arXiv 2607.25357 | FULL (references only skimmed) | dive-verified, 8/8 | knowledge_only | low |
| intake-3529 Hybrid-Recast, arXiv 2612.04818 | PDF text read in full; quotes checked by hand | stage1-unverified (PDF-only, no anchors) | knowledge_only | low |

## Per-entry findings

### intake-3530: Ark, "Not Every Token Deserves Softmax"
- **Mechanism.** For each token, layer and KV group, a router `r = 1[σ(W_R x_t) > τ]` decides whether the entry is kept in a packed KV cache and read through the exponential kernel, or is folded into a normalized linear-attention state (`φ = 1+elu`, per-branch QK-RMSNorm, LoRA adapters on the linear branch only). Both branches share one scalar data-dependent decay and one denominator. There is no RoPE: position comes from the decay.
- **Router input and training (question a).** The router sees only the token's own layer input `x_t`, before any query arrives. `W_R` is one d-vector per (layer, KV group). Its loss is a KL divergence: the full decayed softmax attention on |Q| = 10 sampled queries is the teacher, and a relaxed mix of the two branches is the student. A one-sided pooled budget loss (target 10% kept) is added. The backbone is detached from this loss, and the router gets no language-modeling gradient. With |Q| = 0 the router compresses 99.76% of entries and recall collapses; |Q| = 1 is already enough (Table 10).
- **Trained from scratch only.** 400M/15B, 800M/32B and 2B/200B tokens on SlimPajama. No experiment fine-tunes or converts an existing model. Distillation-style conversion (LoLCATs, MOHAWK, Retrieval-Aware Distillation) appears only in Related Work.
- **Co-adaptation.** Forcing every entry into the KV cache (all-KV) cuts FDA from 71.9 to 35.7 and SWDE from 53.8 to 27.8 (Table 12). Moving only the answer tokens into the linear state cuts mean recall from 52.1 to 8.4 (Table 13). The two memories are trained jointly. Neither can be bolted onto a frozen model by itself.
- **Memory claims.** Recomputed from Table 1: −89.2 to −89.6% vs Transformers and −25.2 to −52.7% vs hybrids. These are element counts at 8K with the nominal 10% retention; measured retention is 10.6%. The FP32 state is counted as elements, and per-entry position and log-forget metadata are not counted.
- **Quality gaps.** At 2B on RULER NIAH-MK2 at 8K, Ark scores 15.6 against 46.2 for the NoPE Transformer and 84.4 for GDN 1:4 (Table 3). Ark is "competitive" on averages only.
- **Eviction comparison.** At equal memory, Ark beats the per-task best of StreamingLLM, H2O, SnapKV and AdaKV on nearly every column. Example: 800M FDA 81.3 vs 41.9. This agrees with our own result that training-free Expected Attention scored 1/32 at keep 0.8 on the hybrid 27B (`handoffs/active/long-context-program.md:L211 @ d6f22d3`).
- **Throughput (question b, baseline fairness).** Setup: 2B models, one H100, batch 8, 256 generated tokens, BF16, decode at a 64K prompt; the FA-4 baseline is a NoPE full-attention Transformer. A dive byte model of the same shape predicts an ideal **4.47×** vs FA and **1.34×** vs GLA 1:4. The paper measures 3.8× and 1.8×.
  - 3.8× is 85% of the ideal. The FA-4 baseline is therefore not crippled, even though FA-4 is Blackwell-first and its H100 decode path is unverified (adversarial search).
  - 1.8× is above the byte ideal, so about 25% of the gap to GLA comes from kernel efficiency, not memory.
  - No quality is reported at 64K, and the 2B model was trained at length 8192.

### intake-3531: goombalab/ark
- Live re-check on 2026-12-05 with read-only `gh api`: contents return 404 "This repository is empty". The repo was created 2026-12-01T22:58:35Z, last pushed 2026-12-01T22:58:37Z, has size 0 and no license. The paper's "Code is available" line is not yet true, and no kernel can be read.

### intake-3546: Raven
- **Mechanism.** Raven uses routing slot memories. A dual key/value state holds M = 256 slots. A top-K sigmoid router (K = 32) with Gumbel noise and no load balancing writes each token into a few slots, and decay applies only to the written slots. Readout is softmax over the slots. Models are trained from scratch at 400M and 800M only.
- **Relation to Ark (same group).** Raven routes a token among slots *inside* a fixed-size state. Ark routes a token *between* a growing exact KV cache and a fixed state.
  - Raven's 400M UUID needle (NIAH-3) falls from 76.8 at 1K to 0.0 at 32K (Table 2). That is the fixed-memory limit Ark cites to justify keeping a KV cache.
  - Raven's sparse writes give strong NIAH-1 length generalization: 91.0% at 64K for 800M, against 45.2% for GDN.
- **Overturned in part.** The claim that the Raven hybrid "consistently outperforms SWA-RoPE" fails in the paper's own Table 4:
  - At 400M, SWA-RoPE wins FDA (68.1 vs 64.2), SQuAD (34.1 vs 31.4) and NIAH-3 at 1K/2K.
  - At 800M, SWA-RoPE wins NIAH-1 at 64K (69.0 vs 55.4).
  - The claim holds at 800M on FDA and SQuAD, and on NIAH-2 beyond 8K.

### intake-3529: Hybrid-Recast (PDF-only; quotes checked by hand against `pdf/2612.04818v1.txt`)
- **Recipe.** In Qwen3-8B, GQA is kept in even layers 0–34 plus layer 35 (19 layers), and the 17 odd layers 1–33 become Mamba2. Compatible weights are copied from the attention projections (p.3–4). Training then runs four stages (p.4–8):
  1. CPT on ~5B tokens with part of the backbone frozen.
  2. Offline JSD knowledge distillation (β = 0.5) for one epoch.
  3. Three length-ordered SFT rounds: 0–4k, 4k–16k and 16–24k tokens, with about 500k, 320k and 30k examples.
  4. On-policy distillation (OPD) on ~100k prompts.
  The authors give no per-stage token split beyond CPT and report no compute.
- **Quality.** GSM8K 93.48 vs 95.83 and MMLU-Redux 90.70 vs 92.80. This is a single run under an internally adapted protocol (p.9). Most of the recovery happens in OPD (p.10 Table 7). The 8B teacher beat 30B and 32B teachers (p.12).
- **Cache.** These are computed BF16 sizes, not measurements. Per token, the original model needs 144 KiB and the hybrid 76 KiB, plus 17.60 MiB of fixed state. The two break even at 265 tokens, and the saving approaches 47.2% at long context (p.10–11). The paper measured no latency, throughput or long-context quality (p.11, p.15).
- **Distillation speedup.** The 394.8 s → 9.3 s step time comes from transferring the teacher's hidden states instead of its logits (payload 4096/151936 = 2.70%; p.9, p.11). It is a cross-device communication saving, not a compute saving.

## Hard questions

**(a) Can Ark's keep/fold signal compact the KV of existing models without retraining?** Not directly. The paper trains from scratch only. The *fold* needs a linear branch that a frozen softmax model does not have, and the trained models depend on both memories (all-KV halves FDA). The *keep* half transfers better: the router is query-agnostic, sees only `x_t`, and is trained by a loss whose backbone inputs are detached.

- **Cheapest bridge.** Train a per-(global layer, KV group) logistic probe on a frozen Qwen3.8-27B. Label each key by its share of attention mass from about 10 sampled later queries. The dense-teacher sampler already in `scripts/lsa/lsa_pca_capture.py` (`long-context-program.md:L259 @ d6f22d3`) can produce those labels. The 16 global layers carry about 0.33M parameters at d = 5120.
- **What that bridge actually is.** Without a fold it is learned, write-time *eviction*. It competes with Expected Attention, which is our deployed selector (`long-context-program.md:L229-L235 @ d6f22d3`).
- **Training-free analog of the fold.** Attention Matching's NNLS β mass compensation plus OLS value refit (`AM-PORT-4`, `long-context-program.md:L216-L220 @ d6f22d3`).
- **Which one to build depends on a pending measurement.** `EA-POOL-SCREEN` (`long-context-program.md:L207-L214 @ d6f22d3`) decides whether our failures come from scoring or from eviction mechanics. If scoring: try the router probe (D5-W1H-01). If mechanics: only AM-style compensation can help.
- **Hybrid layout.** Our production hybrids already hold KV in only 16 global layers (`L217`). Ark's per-KV-group allocation would apply to those layers only.

**(b) Kernel layout.**
- **Packed exponential branch.** One prefix scan per KV group packs the kept entries. Each entry stores its key, value, original position `p_j` (int32) and cumulative log-forget `L(p_j)` (fp32); at d = 128 BF16 that metadata adds about 1.6% to a 512 B entry. Decay enters as a logit offset `L(t) − L(p_j)`, so gaps between kept keys cost nothing. Sorted positions mean future tiles are skipped and only boundary tiles need a mask.
- **Linear branch.** It runs a log-space chunkwise recurrence over the full timeline, with kept keys set to −∞. It needs no metadata.
- **Decode.** When a token is kept, its step skips the `d_k×d_v` mean-matrix store, because decay cancels in the normalized mean.
- **Ragged KV.** Per-group lengths vary freely across layers and groups. That calls for split-KV decoding over variable-length per-group buffers with a persistent work queue.

| Principle | MI210 gfx90a | EPYC 9655 Zen 5 |
|---|---|---|
| Packed kept KV + original-position metadata | Port is direct: FA-decode over per-group packed buffers, wave64 split-KV; ragged lengths need a work queue | Same; per-core ownership of a (layer, group); AVX-512 BF16 dot products |
| FP32 linear state, `d_k×d_v` = 64 KiB per KV group at d = 128 | Fills exactly the 64 KB LDS of one CU: split `d_v` over 4 workgroups (16 KiB each) or stream from L2 | Small enough to stay cache-resident (2B model: 1.8M FP32 = 7.2 MB per sequence), so DRAM traffic is kept KV + weights |
| Decay as a logit offset (no RoPE) | Trivial | Trivial |
| Log-space chunk scores `LSE_d(log φq + log φk)` | Not MFMA-shaped unless the Triton kernel max-shifts into linear space; prefill cost unknown until code ships (D5-W1H-02) | Same concern for AVX-512/VNNI |
| BF16 KV, FP32 state, no FP8 | No precision blocker | No blocker |
| Decode byte break-even ≈ 136 tokens (d = 128, ρ = 0.1) | Applies once T̄ > 136 | Applies |

**(c) Hybrid-Recast on this box.**
- **Local conversion is not feasible.** Pushing 15B tokens through 8B parameters takes 4.9e20–7.4e20 FLOPs. At an assumed 40% of the MI210's 181 TFLOPS BF16 peak (vendor-spec recall), that is **79–118 days on one MI210**. A full fine-tune also needs about 131 GB of optimizer and weight state, against 64 GB of HBM.
- **What the released checkpoint would buy on the MI210.** Idealized, batch 1, Q8_0 weights of about 8.7 GB:

| Context | KV dtype | KV per request (original → hybrid) | Decode byte speedup | 64K slots in 50 GiB (original → hybrid) |
|---|---|---|---|---|
| 32K | BF16 | 4.50 → 2.39 GiB | 1.20× | n/a |
| 32K | q8_0 | n/a | 1.12× | n/a |
| 64K | BF16 | 9.00 → 4.77 GiB | 1.33× | 5 → 10 |
| 64K | q8_0 | n/a | 1.21× | 10 → 19 |

- The model was trained only to 24K, and Qwen3-8B's native window is below 64K.
- Our production 27B hybrid already uses 64 KiB per token of BF16 KV, derived from handoff constants (16 global layers × 4 KV heads × 256 dim). That is less than this converted 8B model's 76 KiB. Recommendation: knowledge_only.

## Operator-claim checks

| Claim | Status | Evidence |
|---|---|---|
| (17) Ark: a per-token router chooses between KV cache and linear state | CONFIRMED | Abstract; per token × layer × KV group |
| (17) Ark at 400M–2B: competitive, ~90% and 25–53% less memory | PARTIAL | Numbers confirmed (recomputed −89.2..−89.6% and −25.2..−52.7%). Narrowed: element counts at 8K; "competitive" fails on NIAH-MK2 |
| (17) Ark 64K decode: 1.8× vs GLA hybrid, 3.8× vs FA-4 | CONFIRMED | Sec 5.2: one H100, batch 8, 256 generated, BF16. Byte ideal 4.47× / 1.34× |
| (16) Hybrid-Recast: 17/36 layers, ~15B tokens | CONFIRMED | Abstract text and PDF p.3, p.6 |
| (16) Retains 97.5% GSM8K / 97.7% MMLU-Redux | CONFIRMED | PDF p.9 Table 6; internal protocol, single run |
| (16) Cache −35.0% at 1K, −45.7% at 8K | CONFIRMED | PDF p.11 Table 9; computed, not measured |
| (16) Distillation step 394.8 s → 9.3 s | CONFIRMED | PDF p.11 Table 10; cross-device communication saving only |

## Per-claim verdicts

| Entry · claim | Status | Note |
|---|---|---|
| 3530 · 0 routing into two memories | CONFIRMED | Sec 3.1 |
| 3530 · 1 router: no LM gradient, KL + budget only | CONFIRMED | Sec 3.2 |
| 3530 · 2 trained from scratch; no conversion experiment | CONFIRMED | Sec 5 / App. A.1 |
| 3530 · 3 90% / 25–53% less memory | PARTIAL | Element counts at 8K; needle gaps |
| 3530 · 4 3.8× / 1.8× at 64K | CONFIRMED | Throughput only, no 64K quality |
| 3530 · 5 packed tiles, boundary-only masking | CONFIRMED | App. C.1 |
| 3530 · 6 beats training-free eviction at equal memory | CONFIRMED | Exception: 2B NoPE+AdaKV wins SWDE |
| 3530 · 7 all-KV halves FDA/SWDE | CONFIRMED | Table 12 |
| 3530 · 8 limitations: write-time routing, linear growth at 1/10 | CONFIRMED | Sec 9 |
| 3530 · 9 break-even ~136 tokens | CONFIRMED | Idealized logical-access model |
| 3530 · 10 GDN 1:6 leads hardest needles | CONFIRMED | Tables 1, 3 |
| 3531 · 0–3 created / pushed / size 0 / no license | CONFIRMED | Live re-check: still empty |
| 3546 · 0–4 mechanism, router, K = 32 of 256, NIAH-1 91.0 vs 45.2, from scratch | CONFIRMED | |
| 3546 · 5 "consistently outperforms SWA-RoPE" | PARTIAL | Table 4: 400M FDA/SQuAD/short NIAH-3; 800M NIAH-1 at 64K |
| 3546 · 6–7 SWA-RoPE row; NIAH-3 → 0.0 at 32K | CONFIRMED | Dive-added claims |
| 3529 · 0–7 all claims | CONFIRMED (by hand, PDF pages) | Cache figures computed, not measured; no long-context evaluation |

## Derived actionables

| ID | Action | Disposition | Owner |
|---|---|---|---|
| D5-W1H-01 | After the EA-POOL-SCREEN verdict: if "scoring", add a write-time learned-router probe arm (frozen 27B, 16 global layers, Ark sampled-query labels, AM-PORT-2B 60 items at keep 0.8/0.5 vs Expected Attention). If "mechanics", skip it and rely on AM-PORT-4 | monitor | `handoffs/active/long-context-program.md#track-attention-matching-kv-compaction` |
| D5-W1H-02 | When goombalab/ark ships code, read the packed-decode and log-space kernels. Record whether intra-chunk scores are MFMA-shaped and how ragged per-group work is partitioned | monitor | `handoffs/active/kv-cache-program.md#track-kv-prefix-fork-and-paged-attention` |
| D5-W1H-03 | Raven: knowledge only (routing/forgetting decomposition; the fixed-state NIAH-3 limit) | knowledge_only | `handoffs/active/long-context-program.md#track-attention-matching-kv-compaction` |
| D5-W1H-04 | Hybrid-Recast: knowledge only. No local conversion, no checkpoint evaluation. Keep the hidden-state-transfer distillation trick as the default for cross-device teacher–student runs | knowledge_only | `handoffs/active/model-evaluation-queue.md#track-model-evaluation-queue` |

## Dive-surfaced sources

| Source | Bears on | What it settles | Recommend |
|---|---|---|---|
| arXiv 2602.11374, Retrieval-Aware Distillation for Transformer-SSM hybrids | 3530 | Head-level bridge from a pretrained model; not in the intake index | ingest-and-dive |
| arXiv 2603.22325, Hybrid Associative Memories (HAM) | 3530 | Closest prior to Ark (named in Ark's related work); not in the intake index | ingest-and-dive |
| arXiv 2603.05451, FlashAttention-4 | 3530 | Fairness of the H100 baseline; already referenced in the index | decline |
| huggingface.co/CMBTech/CMB-Qwen3-Hybrid-Mamba2-8B | 3529 | Released checkpoint (PDF p.1) | decline |
| dev.co listing: Amazon Mamba2-primed-HQwen3-8B-Instruct | 3529 | An independent Qwen3-8B → Mamba2 conversion (restatement page) | decline |

## Adversarial pass
- Ark: 2 searches. No replication or critique found. FA-4 is Blackwell-first, and no source confirms an optimized H100 decode path; the byte model bounds the effect.
- Raven: 1 search. A NeurIPS 2026 poster and the authors' blogs only; no third-party reproduction.
- Hybrid-Recast: 1 search. No third-party mention.

Artifact audit: clean
