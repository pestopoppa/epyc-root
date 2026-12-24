# Stage-2b Wave-1 dive — worker w1j (run intake-20261224-dec24, policy stage2-quality/v1)

Lane head `c84f3f5b7`; stack grounding against llama.cpp `b50185a`, orchestrator `c7e062a`, inference-research `478a778`. Both entries were expanded in wave 0 from intake-4511 (FlashAdapter-KV), which names LatentIndex its closest algebraic parent and cites the periodic-weak-spot paper for its mod-4 blind-spot diagnosis.

<!-- ENTRY: intake-4530 -->
## intake-4530 — LatentIndex: Cross-Layer Sharing with Layer-Specific Selection for Sparse Attention

**Verdict:** worth_investigating · relevance medium · novelty medium · read FULL (4/4 chunks, 73,097 extracted chars, appendices A–D) · dive-verified with 17 machine-verified anchors on `https://arxiv.org/html/2610.04635v1`.

### Mechanism

DeepSeek Sparse Attention (DSA) attaches a "lightning indexer" to every attention layer. The indexer scores the whole causal prefix with a small multi-head ReLU dot product, and the top-k positions (k = 2048) go to the main attention. That leaves two costs that grow with depth: every layer re-scans the prefix, and every layer keeps its own indexer key cache. IndexCache (arXiv 2603.12201, already referenced in our GLM-5.1 entries) removes both by letting "Shared" layers reuse an anchor layer's selected indices. The cost is that followers lose any say over which tokens they attend to.

LatentIndex keeps the shared storage of IndexCache but gives each layer its own selection. It does this by applying the MLA idea of latent sharing across layers instead of across heads. Within a group of G consecutive indexer layers, the anchor layer's RMS-normalized hidden state is projected once into a shared latent `c_t`: 64 rotary plus 128 NoPE dimensions on DeepSeek-V3.2. Only that latent is cached. Each group member has its own decoder `D(l)` that maps the latent to an effective indexer key. Because only dot products with the current query matter, the decoder is absorbed into the query, the same way MLA absorbs its key projection. A layer therefore scores the shared cache directly, keeps its own head weights and ReLU, and runs its own TopK. Rotary compatibility is enforced by restricting the RoPE decoder to complex linear combinations within each rotary frequency, so decoding commutes with position rotation and the latent can be cached already rotated.

The training-free instantiation is a closed-form ridge reduced-rank regression. The NoPE targets of all group members are fitted jointly, with a bias term. The RoPE targets are fitted per frequency in complex coordinates. Regularization strength is chosen on a held-out split by the strongest alpha within 0.5% of the minimum validation error. Calibration uses 50 training and 15 validation requests (655,360 and 245,760 tokens) drawn from FineWeb-Edu, GitHub code, OpenMathInstruct-2, SmolTalk and PG19. Sufficient statistics are accumulated in FP64 and solved in complex128, so the fit needs no gradient training and leaves the backbone untouched.

The hierarchical-selection (HS) variant adds a speed lever. The anchor scores the full prefix and keeps its top B = 8192 (its own top-2048 plus the next 6144). Each follower rescores only those candidates with its own absorbed query. Per query, a group of m layers then scores L + (m−1)·min(B, L) positions instead of m·L.

### Quantitative findings (publisher-reported, anchored)

- **Storage.** With G = 4 on DeepSeek-V3.2, logical indexer-cache bytes fall from 8,052 to 3,132 per token (−61.1%). A native key is 132 B (128 FP8 values plus an FP32 scale), and a shared latent is 200 B (192 FP8 values plus two FP32 scales). G = 8 brings it to 1,732 B per token. The main-attention KV cache is unchanged. A design point that is easy to miss: the latent (192 dims) is *wider* than one native key (128 dims), so all of the saving comes from grouping, never from compressing a single layer.
- **Selection quality (Table 1).** Head-wise attention-mass recall beats IndexCache at every length, and the margin widens with context: +0.35 at 4K to +3.28 points at 128K on V3.2, and +0.16 to +1.57 on GLM-5. Native DSA stays ahead: 90.00 against 88.34 at 128K on V3.2.
- **Follower diagnostics (Figure 2a).** Under IndexCache, follower recall loss grows to 5.97–7.38 pp at 128K. LatentIndex cuts the average follower loss from 6.69 to 1.81 pp (−73%) but pays 1.32 pp on the anchor, because the anchor is approximated too.
- **Downstream (Tables 2 and 3).** On V3.2 the RULER averages are saturated (96.54 / 96.40 / 96.49 for DSA / IndexCache / LatentIndex). The one large RULER separation is GLM-5 at 128K: IndexCache 90.15, LatentIndex 96.81, DSA 96.74. LongBench moves by under one point (LatentIndex +0.73 over IndexCache on V3.2 and +0.30 on GLM-5). These are single runs without variance, so I read Table 3 as parity evidence only.
- **HS trade-off (Table 4).** Averaged over lengths, recall is 93.19 for HS, 93.48 for full LatentIndex and 91.54 for IndexCache, with RULER 96.58 and LongBench 54.81 for HS. Indexer decode time over all 61 indexers is 19.13–21.10 ms per token, against 48.28–52.06 ms for native DSA (2.30–2.72×) and 13.29–14.35 ms for IndexCache. These numbers time the indexer kernels only, using CUDA events around `indexer.forward` at batch 1 and TP8, so they evaluate indexer kernel time rather than end-to-end inter-token latency; main attention and MoE time are excluded. HS is therefore slower than index reuse and buys back about 1.65 recall points.
- **Training-aware (Figure 3, Table 6).** On DeepSeek-V2-Lite at 64K with G = 3, the warmup recall gap to DSA settles near 1.3–1.5 pp for LatentIndex against 4.4–4.7 pp for IndexCache. The sparse-training LM-loss curves are EMA-smoothed single runs. The recipe needs 8 GPUs for warmup and 64 GPUs for sparse training, which is beyond a single Colab chunk.

### Transferability to our stack

Our production sparse-attention model is **DeepSeek-V4.1-Flash (INF-77)**, not a DSA-native V3.2 or GLM-5 checkpoint. Reading `src/models/deepseek41.cpp` at `b50185a` shows that V4.1 already ships both halves of the LatentIndex idea in a model-native form:

1. **Cross-layer index reuse.** `index_source_layer_ids` (`hparams.dsv41_is_index_source`) marks which layers carry indexer weights; the other layers consume those selections.
2. **Hierarchical candidate selection.** Indexer scores are max-pooled over blocks of `dsv41_candidate_block_size`, the top `dsv41_candidate_topk_blocks` blocks are kept, and our `LLAMA_DSV41_CAND_COMPACT` path forwards those candidate rows to downstream indexers (L24/28/32/36).

HS is therefore **covered**. Latent sharing is a **concrete technical nontransfer** for V4.1: the training-free fit needs each layer's native indexer keys as regression targets, and V4.1's non-source layers have none. The `deepseek32` arch exists in our tree, so latent sharing stays on **monitor** for any future DSA-native lineup member.

On gfx90a the paper's E4M3 segmented scoring would map to FP16/BF16 MFMA because CDNA2 lacks FP8 MFMA. The payload ratio d_C/(m·d_I) = 37.5% per four-layer group is independent of element width, so the storage fraction would carry over to a BF16 port. On Zen 5, indexer scoring is DDR5-bandwidth bound; a shared 192-dim latent read once per group fits in a 32 MB CCD L3 only up to roughly 8K tokens.

The most useful import is the **measurement method**: head-wise attention-mass recall at a fixed budget, broken down by group offset. That metric sits between aggregate KLD and NIAH and can localize which layers lose oracle attention mass when candidates are shared.

### Recommendations

- **w1j-A3 (gated).** Add per-layer R_head as an offline INF-77 diagnostic. Compare cand-compact on against off, and the native candidate budget against twice that budget. The paper's B/k = 4 result (93.19 vs 93.48) is a prior for how much headroom the budget has.
- **w1j-A4 (knowledge).** Record that LatentIndex latent sharing is DSA-native only, so it is not re-dispatched as a V4.1 optimization.
- **Expansion.** Skip `github:mulabpku/transarch` (`already_expanded`: the sidecar has it in the KB and in this run). Local MI210/EPYC empirical evaluation is deferred to Stage 4.

<!-- ENTRY: intake-4531 -->
## intake-4531 — Periodic Weak Spots: Phase Sensitivity from Chunked KV-Cache Compression

**Verdict:** adopt_patterns · relevance high · novelty high · read FULL (9/9 chunks, all 65 PDF pages, 205,381 chars) · **custody `retained_pdf_unanchored` → verification stays `stage1-unverified`, `claim_anchors: []`.** Every number below stays out of Stage-3 claims. I use them only as qualitative priors for designing our own probes.

### Mechanism and thesis

Chunked KV compression, as in DeepSeek-V4's compressed sparse attention (CSA, windows of 8 at stride 4) and V4.1 (stride 2), summarizes every window of consecutive tokens into fewer cache entries. This gives each token a new coordinate, its **phase**: position mod stride. The summary is built before any query exists, so it is query-agnostic, and the same fact can be kept with different fidelity depending on where it falls relative to window boundaries. The paper names the resulting periodic variation in retrieval **phase sensitivity** and argues that averaged benchmarks conceal it.

### Evidence chain

1. **Behavioural, production models.** DeepSeek-V4-Flash-Base is asked to complete its own FP8 kernel code at `T.Cast(FP`. A decorative docstring filler of 24–39 tokens is prepended. The top-1 prediction flips between the correct "8" and an incorrect "32" with period four: "8" wins when L mod 4 ∈ {2, 3}. All 32 measurements at those residues favour "8", and 28 of 32 at the other residues favour "32". The post-trained V4-Flash-0731 and V4.1-Flash flip too, the latter on a two-token cycle. DeepSeek-V3.1-Base, which uses MLA without pooling, ranks 32 above 8 at only 4 of the same 64 inputs, each with |Δ| < 0.07. Two further examples (an Omarchy shell test and a SQL replay) show the same kind of periodic reversal.
2. **Controlled NIAH on production models (Table 7).** The prompts are 128K tokens with 16,000 key:value pairs and the target near 64K. Prompts are split into eight residue groups of the source-key position mod 8, with the mean and variance of target position matched across groups. V4-Flash-Base accuracy by residue runs 43.75 / 69.53 / 66.02 / 29.69 / 44.92 / 69.92 / 64.45 / 32.81, a 40.23 pp gap, and residues r and r+4 agree within 1.07–1.95 pp. Post-training narrows the gap (V4-Flash-0731 19.14 pp, V4-Pro-0813 14.84 pp). **V4.1-Flash: mean 92.38%, gap 6.09 pp, with all even residues (~95%) above all odd ones (~89.5%)** over 2,560 prompts per group.
3. **Controlled pretraining.** 23 compressed runs and 3 full-attention baselines on a Qwen3-0.6B backbone (28 layers, 100B tokens) share one training recipe. Every compressed model is periodic, and the period follows the **stride, not the window**: W8/S4 and W4/S4 both have period 4, W8/S6 period 6, W12/S12 period 12. The effect survives NoPE, uniform averaging, tied K/V, vector gates, open-tail local memory and the DeepSeek-style kernel, while full attention stays flat (gap ≤ 6.1 pp). The case for checking per-residue numbers: the W8/S8 model with eight KV heads matches its baseline in mean accuracy and validation loss, yet its worst residue is 9.9% against 58.4% for the baseline.
4. **Mechanism.** Mean-replacement KV-head knockouts at the scoring position hurt phases unevenly in compressed models and uniformly in full attention. In the W8/S8 reference, some scalar gates drift during pretraining toward **static offset preferences** (layers 14, 10 and 9 prefer early, middle and late offsets, with the value gate one offset later, like a bigram). Their knockout damage peaks at those phases. Cycling gate parameters by δ shifts the within-window weak spots by about δ phases (R² 0.66–1.00 excluding the boundary phase). It never repairs the **boundary phase**, where key and value straddle two windows (≤ 2.9% under every cycle), and it costs 3.3–18.4 pp of mean accuracy. Hence two asymmetries are at work: boundary straddling and within-window gate preference.
5. **Theory.** In an idealized induction model, Theorem 1 shows that every global minimizer over context-dependent but query-agnostic compressors is one-hot (hard adjacent key/value selection). Theorem 2 shows that gradient flow on linear gates from a small random initialization converges with high probability to a *static* route per head. Distinct routes across heads are not guaranteed, which matches the seed-dependent weak-spot locations in Figure 16. A two-head, two-phase toy model (Theorem 3) shows when complementary coverage does emerge.

### Figures (sidecar IDs)

- **figure-1** maps to the Table 7 caption (per-residue accuracies above).
- **figure-2** maps to Figure 16 (gate preference against knockout across seeds 42–45). Each seed has four to six statically concentrated heads between layers 4 and 18, but no layer hosts one in all four seeds. Weak-spot locations are therefore checkpoint-specific, so each checkpoint needs its own per-residue profile rather than a fixed phase blacklist.

### Transferability to our stack

This paper bears directly on two production paths. **INF-77** serves V4.1-Flash through our own CSA/HCA port (`src/llama-kv-cache-dsv4.cpp`, V4.1 compress ratios {0, 1, 2}). **Qwen4-35B-A3B QSA** scores 4-token pooled pages. Both have a fixed stride, and our quality gates (KLD, passkey, NIAH) average over positions, so a periodic weak spot would be invisible to them.

There is also a stack-specific use beyond model quality. The vendor V4.1-Flash residue profile (even > odd, stride 2, measured on vLLM TP8) gives a **port-fidelity oracle**. If our compressor pooled windows from a shifted origin, or handled the open tail differently from the reference, our per-residue profile would shift or invert while aggregate KLD could still pass. Our V4.1 path also block-pools indexer scores into candidate blocks of 8, which is a second fixed stride; whether it adds its own periodicity is an open hypothesis that the same probe would test.

Hardware changes only the probe's cost. All residue variants of one logical example share a long prefix up to the padding point, so on the MI210 + EPYC hybrid path the extra variants are mostly prefix-cache hits plus short decodes. Local MI210/EPYC empirical evaluation is deferred to Stage 4.

### Recommendations

- **w1j-A1 (queued, INF-77).** Run a phase-resolved NIAH on our llama.cpp V4.1-Flash at 32K and 64K: eight residue groups mod 8, matched first two moments of target position, fixed query position (App. C.1 recipe), 256 prompts per group. Report per-residue accuracy, the best–worst gap and the mean |Acc(r) − Acc(r+2)|, and compare the shape with the vendor profile.
- **w1j-A2 (queued, amends w0g-A1).** Add In-sequence Padding (vary inter-record gaps at a fixed total) next to Prefix Padding for the QSA Δ4 probe, and attribute a gap to the stride only when residues r and r+S agree. This separates a stride effect from the distractor-lockstep confound and from sampling noise.
- **Monitor (Colab).** Training-time mitigations (uniform pooling, overlapping windows, gate cycling) narrow or move weak spots but none removes them. Revisit only if our PHOTON chunk-pooling training resumes.
- **Expansion.** Skip `hf:model:deepseek-ai/DeepSeek-V4-Flash-0731` (`baseline_or_dependency`: it is the code-prompt source and an evaluated baseline, superseded by V4.1 in our lineup). Skip `hf:dataset:agentlans/high-quality-english-sentences` (`baseline_or_dependency`: filler corpus at revision 5dfcb23, fetch only if exact replication is wanted when implementing w1j-A1).
