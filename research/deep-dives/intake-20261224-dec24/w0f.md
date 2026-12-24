# Stage-2 FULL dive — worker w0f (run intake-20261224-dec24, policy stage2-quality/v1)

<!-- ENTRY: intake-4510 -->
## intake-4510 — Locating the Errors That Matter in a Quantized KV Cache (KeepL0), arXiv 2612.38796v1

**Verdict:** adopt_patterns · **Relevance:** medium · **Read depth:** FULL (receipt COMPLETE, 4 chunks, 78,793 chars covering all nine sections, 20 tables, 7 figures, equations 1-11 and the reference list).

### Core mechanism

The paper starts from a striking equal-storage contrast. Qwen2.5-7B solves 84 of 100 GSM8K problems in BF16, two with an E4M3 unit-scale FP8 KV cache and 84 again with KIVI-4, although both compressed caches cost about half the BF16 bytes. The authors localize the failure to one tensor: rounding only the layer-0 keys drops the score to three, while rounding everything except those keys keeps it at 84. A grid-agnostic multiplicative-noise scan over 136 layers of four checkpoints agrees: only layer 0 of Qwen2.5-1.5B and 7B collapses.

The explanation is geometric. In Qwen2.5, layer-0 post-RoPE keys are dominated by a shared offset μ that carries 99.87% of their energy, coming mostly from the learned k_proj bias (bias norm 604.66 against a content-mean norm of 11.11). In exact attention a shared offset adds the same constant to every logit and cancels in the softmax. But FP8 spacing grows with magnitude, so the large offset decides where each key lands on a coarse grid. Two tokens with nearly equal residuals can round to opposite sides of a wide bin along μ. Eq. 4 gives the logit-difference change as qᵀ(e_t − e_u)/√d, and Eq. 7 shows that the variance of the parallel error component is amplified by (qᵀv)². Queries that align with the offset direction, which is common at layer 0, therefore magnify token-to-token variation in the rounding error along μ.

The paper tests this causally from both sides of the rounding step. After rounding, with layer-0 attention in FP32, removing only the error component parallel to μ removes 5.44% of prompt-key error energy and raises accuracy from 6% to 89%. Equal-energy random removals average 5.3%, and uniform shrinkage to the same norm gives 4% (Table 9, Figure 5). With BF16 attention the same removal still gives 5% to 81%. Before rounding, moving the grid origin while holding the FP8 scale fixed (subtract the prompt mean, round, add it back) restores 82 of 100. An equal-norm random shift gives 4 (Table 10). The matched-magnitude experiment (Figure 4, Eq. 5) sets the centered relative error δ to 0.1, 0.25 or 0.5 per head. At δ = 0.5 the model's own rounding direction produces 75× (7B) and 134× (3B) the KL of random directions, against 0.90× on Phi-3-mini. The conclusion is that error direction, not error norm, separates harmless from catastrophic quantization noise.

### Placement and the failure of reconstruction criteria

The most transferable methodological finding is in Sections 3.2-3.3 and 5.2. The centered reconstruction error δ (Eq. 2) ranks the last layer (27) of Qwen2.5-7B worst: 0.784 against 0.422 at layer 0. Attention-output NMSE agrees (0.200 vs 0.159). Only after the residual addition does the ranking flip (0.155 vs 0.028), and next-token KL is ~72× larger for layer 0 (Table 6). A KVTuner-style search guided by local error would therefore spend its extra bytes on the wrong layer. Functional calibration fixes this. It restores one K tensor in an otherwise-FP8 cache, measures the drop in teacher-forced answer cross-entropy on 32 training questions (Eq. 9), and picks layer 0 (gain 2.148 nats vs 0.064 for the runner-up). On 200 unseen questions this gives 169 correct, against 8 for the reconstruction-selected layer 27 and 8-8.2 for middle, last or random layers at the same 512 B/token (Table 12, Figure 6). Doubling to two protected tensors hides the bad first choice (6% to 86%), which is why the authors recommend ranking at the smallest supported budget.

### Quantitative results, ablations and limits

- **Serving (vLLM 0.11, Blackwell RTX PRO 5000/6000, eager Triton, 8 GiB):** KeepL0 keeps 294,320 of 299,568 FP8 slots and solves 85/100. KeepL0-KV (layer-0 K and V widened) keeps 289,232 slots and solves 82. The analytic retained fractions for L = 28 are 98.25% and 96.55% (Table 13, Eq. 10). Median decode rate stays within 1% of FP8 on four workloads (Table 15). BF16, FP8 and KeepL0 decode at about the same rate on this backend (1,002.6 / 1,000.1 / 1,002.1 tok/s at 128/16), so the result is throughput parity with FP8 rather than an acceleration.
- **Admission boundary:** in a 1-GiB test, 640 extra slots let one batch fit without preemption, giving +15.9% (268.3 vs 231.5 tok/s, Table 16). Under replayed Azure mixed arrivals the SLO outcome is mixed (3 wins, 9 ties, 4 losses), so the capacity gain is real but only matters near the boundary.
- **Long reasoning (R1 distills, MATH-500, Table 17):** full FP8 gets 0 everywhere. KeepL0 tracks BF16 (R1-7B 163 vs 167 at 8,192 tokens). The rotated-bias table repair ties KeepL0, while static prompt-mean centering falls 12-22.5% behind at long budgets, because RoPE rotates the bias differently at each position.
- **Code:** HumanEval on Qwen2.5-7B goes from 4 to 131/164 with E4-U (matching BF16) and from 0 to 130 with E5-U.
- **Limits:** beyond Qwen, KeepL0 moves GSM8K by ≤4 points in 11/12 comparisons (Table 18), with OLMo2 E5M2 the only material gain. At symmetric 4-bit, KeepL0 recovers only 36/200 against 130 BF16 on Qwen2.5-1.5B, because other layers now carry error. On Mistral-7B at token-wise 2-bit, single-layer protection gains under 1%, while KIVI-2's grouped offsets reach 544/1,319 (Table 20). Table 2 adds a quantizer-design result: per-group asymmetric offsets with token-axis key grouping recover Qwen 7B (82) without any BF16 window, while symmetric grouping fails.
- **Safety section (Section 2.5, Table 4, Figure 2):** harmful-label jumps on Qwen2.5-7B FP8 (WildGuard 0 → 30% with E4-C) are mostly degraded, repetitive output rather than real harmful assistance. The authors therefore score correctness directly. This is good methodology to copy: classifier counts are unreliable when generation degrades.

### Corrections to the operator steering

The steering summary is accurate on direction, but four points need narrowing:
1. KeepL0 stores layer-0 keys in **BF16**. FP32 appears only in the diagnostic layer-0 attention.
2. The 6% → 89% number is a post-rounding error-surgery diagnostic, not the deployable policy. The deployable result is 169/200 vs 9/200 (Table 12).
3. +512 B/token is the Qwen2.5-7B figure (4 KV heads × 128 dims × 1 extra byte).
4. "Fully portable to llama.cpp Q8_0/Q4_0" does not follow from the paper. The paper never tests block-scaled integer KV types, and the root cause needs a large learned key bias.

### Hardware transfer: MI210 gfx90a and EPYC 9655 Zen 5

**FP8 itself does not transfer.** gfx90a has no FP8 MFMA or conversion path, and the fork's `kv_cache_types` list (`common/arg.cpp:L306-L316` @ b50185a) contains no FP8 type, so nobody here runs unit-scale E4M3 KV. That does not make the paper irrelevant. The **principle** (an offset that cancels in exact attention can still decide rounding) applies to any quantizer whose grid step scales with the magnitude of the data inside a quantization group.

For llama.cpp's Q8_0 and Q4_0 KV, the group is 32 contiguous channels of one token with a symmetric absmax scale. If a large shared offset lives in a few channels, it inflates the absmax of its block and coarsens the step for every other channel in that block. In the paper's vocabulary this is "channel-axis" grouping, which Table 2 shows failing on Qwen2.5-7B at 4 bits even with asymmetric offsets. Q8_0's step is 1/127 of block absmax, roughly 16× finer than E4M3's relative spacing, which fits our measured q8_0 KV KLD of 0.000051 on the 27B. Q4_0 (step about absmax/8) is roughly 16× coarser than Q8_0, so q4_0 is where this paper's lesson bites.

The project has already done much of the transferable work. KVQ-KMEAN-SIM-1 (closed 2026-12-01) dumped post-RoPE K on the 27B full-attention layers. It found a 22-47% mean-energy share (not 99.87%, because Qwen3.x configs have `attention_bias` False) and a −41% simulated q4_0 KL from static mean removal. KVQ-LOCAL-AFFINE-AND-SCALE-GATES-1 covers rotated-bias subtract/restore (intake-3345). The served 27B runs q4_0 KV with V-only Hadamard rotation (C27-r5).

**Layout.** On MI210 the vLLM paged-stride allocator is moot. `src/llama-kv-cache.cpp:L445` allocates one K tensor per layer (`cache_k_l%d`), so a per-layer type override only means choosing `type_k` per `il`. The real gfx90a blocker is the flash-attention dispatch. A layer-0 f16 K with q8_0/q4_0 V would need the mixed `FATTN_VEC_CASES_ALL_D(GGML_TYPE_F16, GGML_TYPE_Q8_0)` instance, which is compiled only under `GGML_CUDA_FA_ALL_QUANTS` (`fattn.cu:L432-L494`). Otherwise `K->type != V->type` is rejected (`fattn.cu:L684`). The simplest gfx90a design is therefore KeepL0-KV: layer 0 entirely f16. llama.cpp has no shared block table, so the extra V bytes cost only one layer's V tensor, not slots across a pool, and wave64/64 KB LDS tiling stays unchanged because each layer keeps a homogeneous K/V type.

**Zen 5.** On EPYC, CPU flash attention converts K and V through per-type paths, and decode is bandwidth-bound (~460 GB/s across NPS4). Widening one of ~64 layers adds about 1/(2L) of KV bytes, which should sit inside the run-to-run noise of our CPU decode benchmarks (to be confirmed by measurement). The added AVX-512 conversion work for an f16 layer is negligible.

The practical upshot is that the mechanism matters only for models with a big layer-0 key bias: Qwen2/2.5 and R1-Distill-Qwen. Every Qwen2.5 role in `orchestration/model_registry.yaml` @ c7e062a is DEPRECATED since 2026-05-06. DeepSeek-V4.1 uses an MLA latent cache, where the per-head-offset geometry does not directly apply.

### Codebase grounding summary

- `llama.cpp` @ b50185a: `src/llama-kv-cache.cpp:L445` (single `type_k` across layers), `src/llama-kv-cache.cpp:L624-L653` (split `LLAMA_ATTN_ROT_K`/`LLAMA_ATTN_ROT_V`), `src/llama-kvq-dump.cpp` (`LLAMA_DUMP_POST_ROPE_KQ_DIR`), `ggml/src/ggml-cuda/fattn.cu:L432-L494,L684` (mixed K/V gating).
- `epyc-inference-research` @ 478a778: `scripts/benchmark/kvq_kmean_sim.py` (exact ggml Q4_0 simulator, the right host for the new arms).
- `epyc-orchestrator` @ c7e062a: `scripts/server/stack_commands.py:L1078` maps `kv_type_k` → `-ctk`; a per-layer override would need a new runtime key here, plus attestation in `scripts/attest/generate_attestation.py:L274`.
- KB: intake-2870 (Zhang 2611.30027, layer-0 BF16 restores FP8 but not 4-bit), intake-3345 (2612.03029, rotated-bias subtract), intake-1291 (Alignment Collapse).

### Actionable recommendations

- **KVQ-L0-FUNCAL-1 (adopt, P2, CPU quarter only):** extend `kvq_kmean_sim.py` with functional calibration. For each 27B full-attention layer and for the 35B-A3B, restore that layer's K to f16 inside a q4_0 KV simulation and record the drop in teacher-forced answer cross-entropy on 32 questions. Report that ranking next to the reconstruction-error ranking. This is the paper's clearest result (reconstruction picks 8/200, functional picks 169/200), and it costs no GPU time.
- **KVQ-DIRECTION-ARMS-1 (adopt, P3):** add parallel-to-mean error-removal and matched-δ random-direction arms to the same simulator. A rounding/random KL ratio far above 1 flags an offset-driven failure that reconstruction metrics hide.
- **KVQ-L0-PERLAYER-TYPEK-SCOPE-1 (monitor, P3):** scope, without building, a per-layer KV-type override in the fork, preferring whole-layer f16 to avoid mixed-type FA on HIP. Trigger only if KVQ-L0-FUNCAL-1 finds a dominant single layer (≥10× runner-up gain) or a Qwen2-architecture model returns to the registry.
- **KVQ-QWEN2-BIAS-GUARD-1 (monitor, P3):** at stack load, warn when a GGUF with `blk.0.attn_k.bias` is launched with q4_x/q5_x KV, and require an f16-KV KLD gate before promotion.
- **Expansion:** expand KVTuner (arXiv 2502.04420), which is absent from the KB and is the direct precedent for per-layer KV precision placement. Skip 2611.30027, 2606.09864 and KIVI (already expanded) and the same-author provenance paper 2609.38706 (outside scope).

### Credibility

The paper is careful. It reports paired bootstrap intervals, fixes placements on 32 training questions before testing on 200 unseen ones, uses held-out leave-one-out checks, controls for energy and history, and openly reports null results on Phi-3-mini and non-Qwen models. Weaknesses: small evaluation sets (100-200 questions), greedy decoding only, an eager Triton backend rather than fused kernels, and some scores settled by assistant-aided review (14 of 6,400 changed). The headline effect is huge on Qwen2.5 and confined to models with a large layer-0 key bias. That supports adopting its diagnostics and placement method rather than treating KeepL0 as a universal KV-quant fix.
