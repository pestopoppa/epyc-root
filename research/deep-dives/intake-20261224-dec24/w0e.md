# Stage-2 dive — worker w0e (intake-20261224-dec24, stage2-quality/v1)

<!-- ENTRY: intake-4507 -->
## intake-4507 — PASTree: Pairwise-Scored Tree-Based Speculative Decoding for Block-Parallel Drafters

Source: https://arxiv.org/html/2612.38485v1 (Samsung Research, 23 Dec 2026). Read depth: FULL, covering the body, Tables 1–6, Figures 1–19, Algorithm 1, and Appendices A.1–A.8. Verdict: **adopt_patterns**, relevance **high**.

### Core mechanism

PASTree targets block-diffusion drafters such as DFlash-2 and DSpark. These drafters emit a whole block of draft logits in one forward pass, so each position's distribution is a marginal over the intra-block predecessors rather than a conditional on them. Existing tree builders (DDTree, and Bastion at a fixed size) rank each child by that marginal, so every parent at depth *t* gets the same ordering of children. The paper's example shows why this hurts: "Einstein" gets 0.74 under both "Albert" and "Marie", which wastes half of an 8-node budget on incoherent pairs.

The observation is that recent drafters already contain a module that scores adjacent token pairs. DFlash-2 has a path selector, S_t(T_{t-1},T_t) = U_t(T_t) + ⟨A(T_{t-1}) ⊙ H(h_t), B(T_t)⟩, and DSpark has a first-order Markov head. Taking a softmax of that pair score over the top-K (K=16) candidates at position *t*, given the actual parent, yields a first-order approximate conditional probability. Tree construction keeps the DDTree max-heap best-first loop (Algorithm 1: pop the best cumulative-product path, then push its top child and its next sibling) and only changes the `Score(p,c)` function. All D·K² pair scores are computed in one GPU batch and copied to the host, so tree building reduces to table lookups. The method needs no training.

The second contribution is on the systems side. The paper finds that a better tree does not translate into speed in a production server (SGLang 0.5.18) because verification overhead absorbs the gain. Two kernels address this:

1. **Tail-only tree attention mask.** FlashInfer's custom-mask API wants an [N_tree, N_c+N_tree] mask, but every tree node attends to the entire history. The modified kernel generates and loads only the [N_tree, N_tree] block and sends the history through the existing mask-free path.
2. **Inverse-free tree GDN.** In the chunkwise delta-rule system (I+L)U=V, L is non-zero only on ancestor pairs, so N=−L is a weighted ancestor-adjacency matrix and Nᵐ=0 for m>d (tree depth). The Neumann series therefore terminates exactly after d+1 terms with no convergence condition. Padded to 2^M terms with M=⌈log₂(d+1)⌉, it factorizes as ∏(I+N^{2^s}). Evaluating it takes M sequential steps of dense GEMMs (U←(I+X)U, X←X·X) instead of a triangular solve or a d- or T-long recurrent walk. The recurrent state is recovered by replaying only the accepted path, as in ReplaySSM.

### Quantitative results and ablations

Main evaluation (Muse-Glimmer-30B, H100, FP8, batch 1, greedy, tree size 48): PASTree reaches 4.50× average over autoregressive decoding, and 1.17× / 1.14× over the DFlash-2 chain and DDTree. Acceptance length is 1.33× DFlash-2 and 1.10× DDTree at the same budget, so with identical verify cost the scoring change alone yields 1.10× over DDTree. The mask kernel adds about 4% end to end; per Table 3 its verify-time gain grows from +2% at 2K to +13% at 32K.

The motivating measurements matter most for us. Table 1 shows tree attention costing 2.2×/3.2×/6.0× of autoregressive attention at 4K/16K/64K, against 1.2–1.3× for a chain. Table 2 shows the baseline GDN at 6.2×/8.8×/11.5× for 16/32/48 tokens. The GDN microbenchmark (Fig. 6) shows the inverse-free kernel nearly flat up to 56 tokens at depth 7, and 2.3× / 2.7× faster than tree-ReplaySSM and the inverse-based method at T=48.

On the hybrid Qwen3.8-27B, the gains are smaller:

- DDTree is slower than the DFlash-2 chain.
- PASTree (Alg) alone is still slower than the chain.
- Only the GDN kernel (+1.13×) lifts PASTree above it (1.05× vs DFlash-2, 1.19× vs DDTree). Table 4 shows that kernel gaining +17% at T=24, rising to +33% at T=48.
- HumanEval saturates the block-8 bound (acceptance about 7.6), so trees cannot amortize there.

Other results:

- **MoE (Qwen3-30B-A3B):** 2.22× vs 4.50× on the dense model at similar acceptance. Every extra tree token touches more experts, and DDTree falls below the chain (1.99× vs 2.10×).
- **DGX Spark (low bandwidth):** the algorithm-only gain is larger (1.19× vs 1.13× on H100) and the kernel gain is marginal.
- **Long context (2K–96K):** PASTree beats DDTree by up to 1.42× at 96K. Without the mask kernel, both trees fall behind the chain from 64K.
- **Multi-request:** the tree stays ahead of the chain up to max batch 7, versus 2 for DDTree.
- **Agentic τ-bench:** 4.04× with acceptance 5.51, vs 3.51× / 4.00 for DFlash-2.
- **DSpark generalization:** 1.24× over DSpark.
- **Per-iteration breakdown:** tree target time is +8% over the chain (DDTree: +10%), and draft time is unchanged.

### Codebase grounding

The production fork `llama.cpp` `production-consolidated-v13.1@b50185a` already contains the PASTree scoring rule. `common_dtree_build_greedy` (`common/speculative-tree.cpp`), behind `LLAMA_DTREE_POLICY=1` and landed under DTREE-TREE-QUALITY, works over the DFlash2 selector lattice (`src/llama-dflash-select.h`: "transition scores (top_k x top_k, predecessor-major)"). It calls `softmax_d(scores(j, path.back()))`, which is a parent-conditioned softmax over the top-K, and grows the tree best-first by cumulative product. The paper's PASTree (Alg) is the same rule; the only difference is that our heap pushes all K children per pop instead of using lazy sibling expansion, which selects the same nodes.

That policy filed a KEEP_CANDIDATE on 27B DFlash2 (G12/L tok/s 1.0266, CI [1.0100, 1.0432]). The offline simulator gave W16 mean length 5.83 for probability-greedy vs 5.62 static vs 5.09 chain, which matches the paper's +10% over a static/marginal tree. However, the default is still policy 0 (static paths). PASTree is independent evidence that the greedy pair-scored policy should become the default, and **PASTREE-POLICY-DEFAULT-1** is the paired gate for that.

GDN tree verification also exists. `gated_delta_net.cu` has the AK-DTREE-2 parent-link record mode and the `GGML_HIP_GDN_FUSED_TREE` fused variant (DTREE-GDN-BATCH, folded into v11 and the champion), and `ggml-cpu/ops.cpp` has the same tree walk plus `[RS-REPLAY]`. Both walk columns sequentially from the parent's snapshot, so the number of serial steps scales with T, not with depth, and the paper's depth-bounded reformulation is new to us. For attention, `llama_kv_cache::set_input_kq_mask_tree` writes only the in-tree cells, but over a full n_kv × n_tokens host mask that is uploaded every ubatch and read by every FA layer. That is the same "mask over the entire context" waste the paper removes, though in a different form (host fill plus upload plus per-tile mask reads, rather than a FlashInfer custom-mask kernel). The fattn mask-skip logic only skips fully masked tiles; it does not avoid reading all-zero history mask tiles.

### Hardware transfer — MI210 (gfx90a) and Zen 5 EPYC

**Inverse-free GDN on gfx90a.** At our depths (DFlash2 D=7, so M=3) and T≤48, each head needs N (48×48 FP32, 9 KB), X² scratch (9 KB), U/V (48×128 FP32, 24 KB) and K (48×128 BF16, 12 KB). That is about 54 KB, which fits in the 64 KB LDS with one workgroup per head; at T≤32 there is room for double buffering. The squarings and (I+X)U products map onto MFMA `v_mfma_f32_16x16x16bf16` or 32×32×8 FP32 on wave64 with 4 wavefronts tiling the 128-wide value dimension. FP8 is not needed. The gating terms (exp of cumulative g along the ancestor path) and β fold into L, and the S0 contribution (V − K·S0 with decay) is a dense GEMM that our fused kernel already performs.

The catch is the operating point. We run T12/T16 today. The paper's smallest measured size is T=24 (+17%), and our existing fused tree kernel keeps all columns in registers with one S0 read per layer (T16 GDN 3.619 ms per round, round saving 2.25 ms). The fused kernel stays the incumbent until wider trees become the optimum. Hence **PASTREE-GDN-NEUMANN-SIM-1** is staged: CPU reference first, then a HIP wave64 microbenchmark at T=16–48, and a kernel only if T≥24 wins the policy sweep.

**Zen 5 AVX-512 (NPS4).** The per-head 128×128 FP32 state (64 KB) stays L2-resident (1 MB per core), and GDN heads already parallelize across cores. The GPU's problem, sequential steps starving parallel compute, does not exist here. The series costs extra O(T²·d) work plus M passes, against a rank-1 update per token that runs at L1/L2 bandwidth. That is a concrete non-transfer, so it is declined for `epyc-cpu`, while the CPU tree walk plus RS-REPLAY remains covered.

**Tail-only mask.** This transfers to both platforms. On gfx90a FA (tile and MMA paths), the history KV tiles can take the mask-free branch, and the mask tensor shrinks to [n_tokens, n_tree]. On the CPU FA path, the per-row mask add over n_kv disappears for history columns, and the host mask build (already AVX-512 vectorized via `kv_fast_mask_near_avx512`, but for 2D-position (IMRoPE) batches `stock_2d` forces the stock loop when `ubatch->parent != nullptr`) shrinks. This is a long-context lever matching INF-59 regimes, so **PASTREE-ATTN-PROF-1** profiles the mask share first.

**Bandwidth regime.** The DGX Spark result (low bandwidth, algorithm gain dominates, kernel gain marginal) predicts that on the ~460 GB/s EPYC CPU, acceptance-length gains matter more than verify-kernel gains. The CPU GEMM knee also comes early, so CPU trees should stay narrow.

**MoE.** The expert-union tax applies directly to A3B and DS41-class targets. **PASTREE-MOE-TREE-TAX-1** folds it into the existing DS41-VERIFY cost controller rather than opening new work.

### Recommendations

1. **PASTREE-POLICY-DEFAULT-1 (high).** Run a paired MI210 ABBA of greedy pair-scored trees vs static vs chain on 27B DFlash2 (and Qwen4 DFlash2), and promote `LLAMA_DTREE_POLICY=1` to the default if it clears the floor. No new code is needed.
2. **PASTREE-ATTN-PROF-1 (medium).** Run rocprofv3 on FA verify at 8K/32K/64K. If the mask is at least 5% of attention time, prototype the tail-only mask in HIP fattn and CPU FA.
3. **PASTREE-GDN-NEUMANN-SIM-1 (medium, gated).** Build an FP32 reference of the depth-bounded factorization against the AK-DTREE-2 walk, then a wave64 LDS/MFMA microbenchmark. Build the kernel only if T≥24 trees win.
4. **PASTREE-MOE-TREE-TAX-1 (low).** Add the per-round expert-union count to the DS41/A3B verify-cost inputs.

Expansion: CaDDTree (arXiv:2606.01813, cost-aware diffusion draft trees) is not in the KB and is marked for Stage-2b because it bears on the DTREE-B width controller. DDTree (intake-2667), ReplaySSM (intake-2771), SpecLA (intake-2709) and Bastion (intake-2710) are already in the KB. SpecForge is a training dependency, and SpecDiff-2 needs a diffusion-LM drafter we do not serve. The paper links no author code repository.
