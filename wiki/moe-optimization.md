# MoE Optimization

**Category**: `moe_optimization`
**Confidence**: verified (CPU MoE findings) · observation (2026-07-06 MI210 GPU MoE-MTP numbers — single-run, no P-GPU-1 per MEASUREMENT.md)
**Sources**: (+ sweep 2 sources, see its Source References; +3 on 2026-11-19, see the first Compiled Update) 52 native document references (source review 2026-10-07)

## Compiled update — 2026-11-27: Physical identity in expert-cache replay

- The proposed llama.cpp cache patch groups host-resident looped expert banks by backend device and the full expert tensor pointer vector. A physical bank shares capacity and LRU state, while each logical layer keeps its own graph-facing map refreshed after physical planning. The author's test uses Inkling-2-Mini with 48 logical and 16 physical MoE layers on RTX 2070. The earlier closed proposal bundled a separate eviction heuristic. The local replay compares deduplication and cache policies at equal capacity and charges PCIe upload alongside NUMA-local CPU fallback on the same routes. [intake-3011#record](../research/deep-dives/intake-nov27-kernel-systems/intake-3011.md).

### Source References (2026-11-27 research intake)

- [Verified dive digest](../research/deep-dives/intake-digests/2026-11-27-ids-3006-3024.md)
- [Run summary](../research/deep-dives/intake-nov27-kernel-systems/run-summary.md)
- [Approved Stage 3 plan](../research/deep-dives/intake-nov27-kernel-systems/stage3-plan.md)

## Compiled update — 2026-11-26: Ostinato static expert placement

**Scope**: Partial paper and artifact reviews, author-reported benchmarks and filed EPYC follow-ups.

Ostinato uses a static cross-layer GPU expert pool. Short tool turns send resident routes to GPU and cold routes to CPU, avoiding the cold-weight upload. Long prefills group routed rows by cold expert and upload each required expert once per forward. The paper's all-zero expert slots and device synchronization support a separate CUDA graph optimization. On one to four RTX 4090D GPUs with a dual-Xeon DDR4 host, the authors report median tool-turn waits 2.5–6.6× lower and session completion 1.36–3.83× faster under default baseline settings. Matching the weight-loading policy and the 512-token upload threshold narrows the session result to 1.30–1.94×. [Ostinato v2 review (intake-2991#record)](../research/deep-dives/intake-nov26-kernels/2611.11533.md).

EPYC filed **MOE-STATIC-POOL-REPLAY** as a trace-only placement and capacity screen. Deduct runtime reservations from MI210 capacity, reconcile logged routes to resident, cold or unresolved, and count rows per cold expert and distinct upload bytes. Bound the layer join for NPS4-local CPU cold routes and compare it with GPU upload and mixed execution at the same placement. The intake contains no local runtime result. A favorable replay would support a parity and timing test with matched loading and phase-switch settings before a HIP graph port. [Filed replay brief](../research/deep-dives/intake-nov26-kernels/stage3-plan.md#p4--cpu-decode-roofline-program) · [Filing record](../progress/2026-11/2026-11-26-intake-nov26-kernels.md).

## Latest source review — 2026-10-07

### Measurement prerequisite for the conditional expert cache

The routing-tap handoff now owns RT-5: per-layer expert-selection shares on at least two workloads, with the proposed cache trigger requiring at least 60% of selections in the top 10% on both. This is a filed measurement, not an observed hot set. The [conditional MI210 cache port](../handoffs/completed/mi210-serving-program.md#track-mi210-big-model-and-acceleration-roadmap) additionally requires an accepted host-resident serving target; its `moe-direct` seeds wait for that port. The [routing instrument](../handoffs/active/cpu-decode-roofline-program.md#track-moe-routing-tap-and-locality-measurement) must supply the trace before the existing conditional cache discussion becomes an executable performance case.

## Source References

- [conditional MI210 cache port](../handoffs/completed/mi210-serving-program.md#track-mi210-big-model-and-acceleration-roadmap)
- [routing instrument](../handoffs/active/cpu-decode-roofline-program.md#track-moe-routing-tap-and-locality-measurement)
- [Fable5 window-2 findings 02 — OD-A rider](../handoffs/completed/mi210-serving-program.md#track-fable5-window2-findings-02-heterogeneous-gpu)

## Summary

Mixture-of-Experts models are central to our EPYC 9655 inference stack. The frontdoor (Qwen3-Coder-30B-A3B, 3B active of 30B total), architect_general (Qwen3-235B-A22B), and architect_coding (REAP-246B, 50%-pruned from Qwen3-Coder-480B-A35B) are all MoE architectures. The fundamental characteristic of MoE for CPU inference is that only a fraction of parameters are active per token, but all expert weights must reside in memory for routing. This creates a unique optimization space distinct from dense model compression: reducing the number of stored experts directly reduces model file size and memory bandwidth requirements without affecting per-token active compute.

REAP (Router-weighted Expert Activation Pruning) is the breakthrough technique in this space. Published at ICLR 2026 by Cerebras, REAP permanently removes entire experts based on a saliency score that combines router gate values with expert output norms, computed in a single calibration forward pass over 128-512 samples. No fine-tuning, no gradient computation. The theoretical grounding is clean: expert merging (HC-SMoE, M-SMoE) creates irreducible error proportional to router policy variability because the merged expert loses the router's input-dependent control, while pruning preserves surviving experts unchanged. The empirical evidence is decisive: at 50% compression, REAP achieves 0.557 coding accuracy vs HC-SMoE's 0.379, and on creative writing, merging catastrophically collapses to 0.008 while REAP maintains 0.718.

We deployed REAP in production with striking results. The 480B architect_coding model was replaced by REAP-246B (50% pruning), achieving 82% quality on our Claude-as-Judge benchmark -- a 9 percentage point improvement over the unpruned model at deployment quantization. Throughput improved 14% (8.0 vs 7.0 t/s) and memory dropped 44% (139 vs 250 GB). The improvement is counterintuitive but consistent with findings across the ecosystem: removing noisy/redundant experts reduces routing confusion. Kimi-Linear at 30% pruning gained +10 on AIME25. Cerebras's own 480B at 25% outperforms base on 6/14 benchmarks. The 480B model has been deleted from our system.

The ecosystem around REAP is maturing rapidly. Cerebras has published 30 official pre-pruned models across 7 families (Qwen3-Coder, DeepSeek-V3.2, Kimi-Linear, MiniMax, GLM-4.x, Step-3.5-Flash, GLM-4.5-Air). Community practitioner 0xSero has produced systematic pruning sweeps across GLM-4.7, MiniMax-M2.1, DeepSeek-V3.2, and INTELLECT-3, with validated calibration recipes and stress testing methodology. The CerebrasResearch/reap repository (Apache 2.0) supports direct CLI pruning of all Qwen3 MoE models.

A critical practical finding emerged from 0xSero's stress tests: the "Goldilocks zone" for MoE pruning is 30-40%, not the intuitive 20-25%. At 20%, pruning destabilizes routing without triggering clean redistribution (repetition loops at low temperature on MiniMax-M2.1). At 30%, the router fully adapts to the reduced expert set. At 50%, degradation begins (2 loops in stress test). This counterintuitive result -- that removing more experts can produce better quality than removing fewer -- is one of the most practically important findings for deployment decisions.

Extending techniques include EvoESAP (non-uniform cross-layer budget allocation via evolutionary search), Router Knowledge Distillation (lightweight retraining of router weights post-pruning), and MoNE (replacing pruned experts with constant-vector "novice" approximations). For our Qwen3+REAP stack, EvoESAP is not useful (actually hurts at 25%, negligible at 50% -- the headline +19.6% was on a different model+criterion combination). Router KD is modestly beneficial (16/25 benchmarks improved) and worth the 2-hour investment only at 50%+. MoNE is lower priority than direct pruning (no REAP comparison in the paper, only tested up to 16B models).

A newer entrant is Leanstral (Mistral AI), a 119B MoE with 6.5B active parameters using DeepSeek V3-style architecture (MLA + 128 routed experts + 1 shared expert). Leanstral is a near-ideal REAP candidate: 95% of its parameters are routed expert weights. For specialized Lean 4 proof engineering, where expert activation patterns likely cluster on a subset of experts, aggressive pruning at 75% + Q4_K_M could shrink the model from 68 GB to approximately 20 GB with projected 40+ t/s on EPYC. The `deepseek2` architecture is fully supported in llama.cpp, and community GGUFs are available.

The 2026-07-02 refresh surfaces five threads that sharpen the MoE picture. (1) A GPU has finally landed (MI210 installed 2026-07-02), reopening the CPU+GPU hybrid-MoE offload path (`-ot "exps=CPU"` / `--n-cpu-moe`) where GPU handles attention + dense FFN while NUMA-distributed CPU handles routed experts — but the PCIe expert-transfer bottleneck (which DGX Spark's unified memory would have eliminated) remains the binding constraint. (2) MoE-Spec's budgeted-verification mechanism is proven (+15.2% forward-pass on REAP-246B at B=40) but now has NO live consumer — the REAP role was removed from the production stack and the frontdoor runs zero spec-dec, so there is nowhere to deploy it. (3) CPU speculative decoding is architecture-gated: dense models win (1.84-3.2x measured via MTP) while pure-MoE-A3B is the worst CPU-MTP case (≤1.06x even on GPU) because expert-union verification overhead, not draft quality, is the wall. (4) DeepSeek-V4-Flash — a 284B/13B-active MoE with a genuinely new attention architecture (CSA + HCA + indexer + compressor + manifold-constrained Hyper-Connections) — was ported via the antirez fork and provisionally FAILED the throughput gate (9.13 t/s vs an 18 t/s Q4 floor that itself needs V4-arch-aware recalibration to ~8-12 t/s). (5) A LongCat scaling-law result reframes n-gram embedding scaling as a sparsity axis orthogonal to MoE with a superior Pareto frontier at high sparsity — a pretraining choice, not retrofittable, but a fit for our 1.1 TB DDR5 node.

## Key Findings

### 2026-07-02 Refresh — hybrid-MoE offload, embedding-vs-experts, V4-Flash port result, CPU-MTP wall

- **CPU+GPU hybrid MoE offload reopens with the MI210 arrival (2026-07-02), but the PCIe expert-transfer bottleneck is the binding constraint.** The `-ot "exps=CPU"` / `--n-cpu-moe N` levers are production-ready in llama.cpp: attention + dense FFN stay on GPU while routed experts route to NUMA-distributed CPU RAM, exploiting our 192 threads + 1.1 TB budget for expert compute. PCIe latency (~64 GB/s bidirectional), not CPU compute speed, is the bottleneck. A two-tier expert cache (LRU-hot experts pinned in VRAM, cold experts in CPU RAM; llama.cpp issue #20757) shows 12-14 t/s vs 0.5-1 t/s for pure CPU offload in proof-of-concept — the most impactful pending feature for a discrete-GPU MoE setup, still unmerged. hipBLASLt grouped GEMM bundles MoE expert matmuls into one kernel launch for +29% (CDNA3+ only). [gpu-acceleration-path.md](../handoffs/completed/mi210-serving-program.md#track-gpu-acceleration-path), [intake-310#record](https://huggingface.co/blog/Doctor-Shotgun/llamacpp-moe-offload-guide)

- **DGX Spark's unified memory would have eliminated the expert-offload PCIe bottleneck entirely — no Spark was acquired, so this remains the reference contrast, not a deployment.** On unified memory, expert weights are simply *there* (no CPU→GPU transfer): benchmarked MoE decode ~70 t/s single-chip (Gemma 26B MoE 69.9 t/s), obsoleting the entire `-ot "exps=CPU"` offloading paradigm for models that fit the 128 GB pool. The MI210 that did arrive is a discrete GPU, so the two-tier expert cache (not unified memory) is the relevant integration target. [gpu-acceleration-path.md](../handoffs/completed/mi210-serving-program.md#track-gpu-acceleration-path)

- **N-gram embedding scaling is a sparsity axis orthogonal to MoE, with a superior Pareto frontier at high sparsity — but it is a pretraining choice, not retrofittable onto our production GGUFs.** The LongCat scaling-law paper establishes: (1) embedding-scaling beats expert-scaling on the high-sparsity Pareto; (2) width amplifies while depth diminishes the advantage; (3) embedding params should be ≤50% of total; (4) n-gram sub-table vocab must deviate from integer multiples of the base vocab (collision rule). LongCat-Flash-Lite realizes this as a 68.5B-total / 2.9-4.5B-active MoE with ~31.4B (46%) in n-gram-embedding tables. All numbers are GPU-measured (8×H800); the CPU probe of the deployed checkpoint closed negative (below). n-gram-embedding-in-host-DRAM is a genuine fit for our 1.1 TB / 460 GB/s node. [intake-758](https://arxiv.org/abs/2601.21204), [engram-conditional-memory.md](../handoffs/completed/model-architecture-readiness-completed-20261107.md#track-engram-conditional-memory)

- **The n-gram-augmented MoE family runs on CPU at production rates, but is dominated by our incumbent on this stack.** LongCat-Flash-Lite Q4_K_M measured 37.08 t/s decode (above the 15 t/s abandon threshold, below the 60 t/s escalate threshold) and 53.8% sentinel quality — dominated by gemma4-26B-A4B MTP (66.7%, faster) on both axes for the worker_general role. The family verdict is positive (n-gram-keyed memory works at MoE-scale on CPU); the checkpoint verdict is negative (better-tuned alternatives already deployed). Track A closed; a paper-faithful frozen-backbone retrofit (Track B) is a separate GPU-gated research bet. [engram-conditional-memory.md](../handoffs/completed/model-architecture-readiness-completed-20261107.md#track-engram-conditional-memory)

- **CPU speculative decoding on MoE is architecture-gated: pure-MoE-A3B is the worst case (≤1.06x even on GPU); dense wins (1.84-3.2x measured).** Every upstream MTP/EAGLE speedup is GPU; on MoE the expert-union verification overhead — not draft quality — is the wall. Clean-host measurements: gemma-4-31B dense MTP hit 1.84x on prose and 2.55-3.19x on structured/code output; Qwen3.5-9B dense MTP 1.97x at 87% draft accept. By contrast Qwen3.6-35B-A3B MoE MTP is "worth_investigating, low EV" (the 26B-A4B MoE measured only 1.06x). Corroborating: trimming the draft LM-head -85% in kernel time (FR-Spec, intake-740) yields only +1-3% end-to-end on bandwidth-bound decode. This is the same expert-verification-overhead mechanism MoE-Spec attacks from the verification-budget side. [speculative-decoding-mtp-refresh.md](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh)

- **The MoE-verification wall reproduces on GPU too: for a GPU-resident MoE, PLAIN decode is the bar spec-dec must beat, and MTP does not clear it (2026-07-06, MI210, OBSERVATION).** On the Qwen3.6-35B-A3B frontdoor served fully on the MI210, single-stream decode is **~101 t/s PLAIN vs ~90 MTP** — MTP *loses* at every sampled temperature — because GPU-resident MoE plain decode already reads only ~active-expert bytes off 1.6 TB/s, so the draft+verify overhead isn't repaid (head-quant-independent; the loss is MoE-verify + GPU-resident overhead, not head dtype). This is the GPU analog of the CPU ≤1.06× pure-MoE wall above — MTP flips sign by **{arch × substrate}** (a win on GPU-*dense* and CPU-*dense*, a loss/wash on MoE-on-GPU). *Nuance:* after the MMVQ→MMQ verify-dispatch fix (`de447119f`) and a full output-temperature curve, MTP-on-GPU-MoE **converged to ~neutral (−1.6%) at production sampling temp 0.1–0.3** — the earlier "−12%" is stale — so it is a WASH (not worth enabling, no longer a reason to avoid); at batch on GPU-MoE, the spec-dec benefit degrades toward zero as the active-expert union widens and saturates compute (scoped to GPU-MoE by RULE-RESCOPE — does not hold for dense GPU block drafters like 27B+DFlash2). Detail in [Speculative Decoding](speculative-decoding.md) and [Hardware Optimization](hardware-optimization.md). [fable5-window2-findings-05c, moe-aggregate-deployment-wins-brief]

- **MoE-Spec's budgeted-verification mechanism is proven but has NO live consumer as of 2026-06-12.** The `--moe-spec-budget N` lever (aggregate routing softmax across the verification batch, shrink the active-expert union before argsort_top_k) verified +15.2% pp32 forward-pass on REAP-246B Q4_K_M at B=40 and +3.3% end-to-end. But the REAP role was removed from the production stack, the Coder-30B B=64 result was not robust across builds/cache states, and the frontdoor runs zero spec-dec today — there is nowhere to deploy it. Reopen is chained to first enabling frontdoor spec-dec and measuring α(Qwen3-1.7B → frontdoor) on CPU. New catalog-only successors: DSpark ([intake-738], utilization-keyed adaptive verification depth — GPU-concurrency-specific, largely inert on our concurrency-1 CPU decode), Graft ([intake-742], training-free prune-then-graft draft tree — EAGLE-3-based + GPU adjacency), SpecDec++ ([intake-620], adaptive drafting-γ — composes with MoE-Spec's verification budget). [moe-spec-cpu-spec-dec-integration.md](../handoffs/active/kernel-champion-and-promotion.md#track-moe-spec-cpu-spec-dec-integration)

- **DeepSeek-V4-Flash port attempt provisionally FAILED the CPU throughput gate; the 18 t/s floor needs V4-arch-aware recalibration.** Strategy B (run V4 on the antirez mainline-based fork as an auxiliary binary rather than translating 1347 LOC into ik_llama's older build-context API) executed 2026-05-30: download complete (153.32 GiB Q4), smoke PASS, but canonical decode clustered at 8-11 t/s (three independent measurements) against an 18 t/s Q4 floor — a **provisional FAIL**. The floor was calibrated by inverse-param-ratio from gemma4-26B-A4B without modeling V4's CSA/HCA/indexer/compressor overhead; the honest expected range is ~8-12 t/s, so the floor itself is the suspect number pending recalibration. V4 is a genuinely new architecture (hybrid Compressed-Sparse + Hierarchical Compressed Attention, manifold-constrained Hyper-Connections), 284B/13B-active, MIT-licensed, with an optional 3.6 GiB MTP-as-drafter sidecar. The larger DeepSeek-V4-Pro-DSpark (1.6T-total/49B-active, ~5.6× V4-Flash) is do_not_port — it blows the raid0 storage gate ([intake-739]). [deepseek-v4-flash-cpu-port.md](../handoffs/completed/deepseek-v4-flash-cpu-port.md), [intake-637](https://huggingface.co/antirez/deepseek-v4-gguf)

### 2026-07-17 Refresh — GLM-5.2 DSA runs DENSE-MASK (sparse-compute unrealized); Hy3 re-confirms the MoE-verify wall

- **Generic DeepSeek Sparse Attention (DSA) LANDED upstream (#23346), but on GLM-5.2 it runs "DSA-DENSE-MASK": the Lightning Indexer/top-k engages yet final attention still scales with full KV — the 1M-context sparse-compute value is NOT yet realized.** The long-tracked draft #21149 is superseded; `LLM_ARCH_DEEPSEEK32` and `LLM_ARCH_GLM_DSA` are registered in v6, and experimental-v7 `3dee86a5a` closed a real gap where GLM loaded indexer tensors but was never wired to `llama_kv_cache_dsa` (it fell through to ordinary KV). Even after wiring, a source audit + runtime scaling classify it as dense-mask: the generic DSA path computes `indexer_score`/`ggml_top_k` and passes `top_k` to `build_attn`, but that helper builds a `kq_mask_top_k` over the **full** KV length and calls `build_attn_mha()` over full cached K/V — no sparse gather. Runtime confirms it: with fixed `indexer_top_k=32`, current-source GLM-5.2 UD-IQ2_M prompt throughput *declines* with context (`23.81 → 21.04 → 17.28 t/s` at `2.9K/5.9K/11.9K` tokens). So "DSA supported + indexer enabled" ≠ sparse compute; treating GLM's 1M-context claim as locally cheap requires a real top-k-gather final-attention path (the open D2 contribution) or backend evidence that masked rows are skipped. Sources: [glm51-reap-cpu-evaluation.md](../handoffs/completed/glm51-reap-cpu-evaluation.md), [llama-cpp-dsa-contribution.md](../handoffs/active/rocm-kernel-authoring.md#track-llama-cpp-dsa-contribution), [progress 2026-07-17](../progress/2026-07/2026-07-17.md).
- **GLM-5.2 expert routing is near-uniform globally but has moderate layer-local hot sets — hypothesis-only, not decision-grade for offload/REAP.** A rebuilt-imatrix expert-count pass measured a near-uniform global aggregate (`top_32=17.1%`, normalized entropy `0.996`) but moderate layer-local concentration (median layer `top_32=55.6%`, max `70.5%`). The calibration corpus was tiny/repetitive, so this stays a hypothesis — do not unblock hot-expert GPU residency or REAP until a representative-workload profile repeats it. (GLM-5.2 at IQ2 is ~239 GB and never fits the MI210's 64 GB HBM, so any GPU path is expert-offload gated on exactly this skew profile.) Sources: [glm51-reap-cpu-evaluation.md](../handoffs/completed/glm51-reap-cpu-evaluation.md).
- **Hy3 (Tencent 295B-total / 21B-active, 192-expert top-8 MoE with a native MTP head) re-confirms the MoE-A3B expert-verification wall rather than breaking it.** The community "88.2% acceptance" was a `p_min=0.75` confidence-gated number a maintainer flagged as invalid; TRUE ungated greedy acceptance is ≈41% (IQ2_M) / 47% (f16), matching official vLLM 46.7%. Because 21B-active/top-8-of-192 widens the verify-step expert union, decode is BW-bound and the author's own Metal M3 Max run is net-neutral (23.27 vs 23.21 t/s) — EPYC is predicted net-neutral too. CUDA/GB10 gains (+13% H200, +27–58% DGX Spark) are compute-bound only. This is a NEGATIVE datapoint for CPU-MTP, corroborating the ≤1.06× pure-MoE-A3B row above; RAM is a non-constraint (IQ2_M ~100 GB ≪ 1.1 TB), disk is the limiter → download one quant. Sources: [speculative-decoding-mtp-refresh.md](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh).

### 2026-06-26 v6 cutover — MoE stack consolidated onto one kernel (production-consolidated-v6 + iqk); ik_llama deprecated

- **The production MoE serving stack was cut over 2026-06-26 onto a SINGLE kernel, `production-consolidated-v6`, which integrates ik_llama's `iqk_mul_mat` AVX-512 GEMM kernels (runtime-gated `GGML_IQK=1`).** This retires the prior two-kernel arrangement where the gemma MoE worker ran on a separate ik_llama.cpp binary; **ik_llama.cpp is now fully deprecated** (no second binary). The iqk kernels give ~+11% vs ik_llama on the gemma worker's quantized CPU decode. All MoE roles now share this kernel: the gemma-4-26B-A4B worker (external assistant-head MTP), the Qwen3.6-35B-A3B frontdoor/coder_escalation/worker_summarize (NEXTN self-draft, shared :8070 process), and the Qwen3.5-122B-A10B architect_general (NEXTN self-draft). References to `ik_llama.cpp` elsewhere on this page (e.g. the `deepseek4` support gate) now mean the consolidated v6 kernel.
- **Status (NOT verified production throughput):** v6+iqk cutover executed 2026-06-26 — config/governance converged (174 promotion-gate tests pass), canonical binary built; live throughput + garbage verification PENDING (operator deploy gate). Tracking: [v6-iqk-promotion.md](../handoffs/completed/v6-iqk-promotion.md).

### DeepSeek-V4-Flash GGUF Heterogeneous MoE Quant Reference (2026-05-28)

- **DeepSeek-V4-Flash GGUF is a concrete asymmetric MoE quantization reference, now with a first (provisionally-failing) CPU throughput datapoint.** The antirez GGUF card packages a 284B-parameter `deepseek4` MoE with per-tensor-role precision: routed experts at very low precision, shared/attention/output tensors at higher precision, and router tensors preserved in F16. The Q2 and Q4 variants are reported at 80.8 GiB and 153.3 GiB on disk, respectively, which fit the EPYC host. As of the 2026-05-30 Strategy-B port attempt, the Q4 variant measured 8-11 t/s canonical CPU decode (provisional FAIL vs an 18 t/s floor that needs V4-arch-aware recalibration — see the 2026-07-02 refinding above). Still a transferable heterogeneous-MoE quant recipe; the `deepseek4` arch is a structural rewrite into ik_llama's older API, not a hand-merge. Sources: [large-moe-expert-parallelism.md](../handoffs/active/cpu-decode-roofline-program.md#track-large-moe-expert-parallelism), [deepseek-v4-flash-cpu-port.md](../handoffs/completed/deepseek-v4-flash-cpu-port.md).

### REAP Core Technique

- **REAP beats merging by a wide margin at all compression levels**: At 50%, REAP achieves 0.557 coding accuracy on Qwen3-30B-A3B vs HC-SMoE 0.379 and M-SMoE 0.413. On creative writing, HC-SMoE catastrophically collapses to 0.008 while REAP maintains 0.718. Theoretical explanation (Theorem 1 in the paper): merging creates irreducible error proportional to Var[r(x)] (router policy variability) because the merged expert cannot produce different outputs for different inputs -- the input-dependent routing is lost. Pruning preserves surviving experts unchanged, maintaining the router's discriminative ability. [REAP deep-dive](../research/deep-dives/0xsero-reap-ecosystem-deep-dive.md)

- **25% pruning is near-lossless and sometimes beneficial**: Qwen3-Coder-30B-A3B REAP-25B scores HumanEval 94.5 vs baseline 92.1 (+2.4), HumanEval+ 89.0 vs 87.8 (+1.2), MBPP 87.3 vs 87.6 (-0.3), LiveCodeBench identical (35.2). Paper-wide mean at 25% is -2.8% on coding. Cerebras 480B at 25% outperforms base on 6/14 benchmarks (agentic tasks up 1.8-2.9 pts). Kimi-Linear at 30% gains +10 AIME25. The mechanism: removing noisy/redundant experts reduces routing confusion, effectively performing implicit regularization. [REAP deep-dive](../research/deep-dives/0xsero-reap-ecosystem-deep-dive.md)

- **The Goldilocks zone is 30-40%, counterintuitively not 20-25%**: 0xSero's MiniMax-M2.1 stress tests across 4 temperatures times 6 prompt types: REAP-20% produced 1 repetition loop (deprecated), REAP-30% zero loops (recommended), REAP-40% zero loops (recommended), REAP-50% 2 loops (deprecated). Low temperature (0.0-0.2) exposes loop failures; temp >=0.7 masks them. `math_word` prompts are most vulnerable. Hypothesis: 20% removes just enough experts to destabilize routing without triggering clean redistribution, while 30% forces the router to fully adapt. [REAP deep-dive](../research/deep-dives/0xsero-reap-ecosystem-deep-dive.md)

- **Calibration data determines which capabilities survive**: If calibration data lacks code, code-specialized experts appear unused and get pruned, destroying coding ability. 0xSero's validated recipe (1,360 samples): 51% evol-codealpaca (code gen), 24% xlam-function-calling (tool use), 24% SWE-smith-trajectories (agentic coding). Cerebras uses a similar composition for Qwen3-Coder models. For our stack, custom calibration from production orchestrator workload (agentic coding + tool calls + multi-turn conversations) would be optimal. [REAP deep-dive](../research/deep-dives/0xsero-reap-ecosystem-deep-dive.md)

- **Gate renormalization (paper v2) improves accuracy**: Simple post-pruning router gate adjustment reduces mean accuracy loss from 2.6% to 1.9% across benchmarks. No re-training required. [REAP handoff](../handoffs/completed/reap-moe-expert-pruning.md)

- **REAP output is standard safetensors**: The pruned model is a standard HuggingFace checkpoint with fewer experts per MoE layer. Direct `convert_hf_to_gguf.py` produces valid GGUF. Standard `qwen3moe` architecture string -- no custom code, compatible with any llama.cpp build b6810+. [REAP deep-dive](../research/deep-dives/0xsero-reap-ecosystem-deep-dive.md)

### REAP Production Deployment

- **246B deployed as architect_coding, replacing 480B**: REAP-246B (50% pruning of Qwen3-Coder-480B-A35B): 82% quality on Claude-as-Judge (+9pp over unpruned at deployment quant), 8.0 t/s throughput (+14%), 139 GB memory (-44%). Math improved +3, thinking improved +5 -- removing noisy experts helped reasoning. Only IP suite regressed (prompt leakage, -3). The 480B model was deleted. Deployed since 2026-03-29. [REAP handoff](../handoffs/completed/reap-moe-expert-pruning.md)

- **REAP-363B (25% pruned 480B) is NOT compelling for single-model deployment**: 93% of 480B speed at 6.54 t/s, 31 GB savings irrelevant at 1.13 TB RAM. Tree and lookup both harmful (approximately -22%). REAP on large MoE is a GPU VRAM optimization; our CPU RAM budget is not the bottleneck. Only valuable in concurrent-model RAM budgeting scenarios. [REAP handoff](../handoffs/completed/reap-moe-expert-pruning.md)

- **REAP-25B GGUF available off-the-shelf**: bartowski's `cerebras_Qwen3-Coder-REAP-25B-A3B-GGUF` in 26 quant variants. Q4_K_M at 15.19 GB (vs approximately 18 GB base = -16% memory, same 3B active params). Downloaded and benchmarked: dm=24 linear at 39.62 t/s (101% of base 30B), baseline without speculation at 33.21 t/s (15% faster than unpruned baseline). [REAP deep-dive](../research/deep-dives/0xsero-reap-ecosystem-deep-dive.md), [REAP handoff](../handoffs/completed/reap-moe-expert-pruning.md)

- **REAP replaces runtime expert reduction -- do NOT stack**: REAP permanently removes experts from the model file. Download the pre-pruned GGUF and skip `--override-kv n_expert` entirely. Stacking REAP with runtime expert reduction would double-prune and degrade quality. [REAP handoff](../handoffs/completed/reap-moe-expert-pruning.md)

### Extending Techniques

- **EvoESAP is not useful for Qwen3+REAP**: At 25% pruning, EvoESAP (non-uniform cross-layer budget via evolutionary search) actually hurts Qwen3 (Code Avg 0.580 vs 0.629 uniform REAP). At 50%, gains are only +0.010 Code Avg. The headline +19.6% MATH-500 result was ERNIE + Frequency criterion (weakest ranker), not REAP. REAP's uniform allocation is already near-optimal for Qwen3's 128-expert architecture. Not worth the 5-hour search cost. [REAP deep-dive](../research/deep-dives/0xsero-reap-ecosystem-deep-dive.md)

- **Router Knowledge Distillation: modest for REAP, worth 2h at 50%+**: Tested directly on Qwen3-30B-A3B at 62.5% retention (128 to 80 experts): 16/25 benchmarks improved but gains are small for REAP (the router already routes well post-pruning). Cost is only approximately 2h on A100 with 3000 samples and 0.04% of parameters updated. Larger gains for weaker compression methods (CFES, MoBE). Fine-grained MoEs with 128 experts (1.43T routing combinations) benefit most from re-training, so Qwen3 is in the right category. [REAP deep-dive](../research/deep-dives/0xsero-reap-ecosystem-deep-dive.md)

- **MoNE is lower priority than REAP**: Novice experts are constant vectors (mean expert output), not learned networks. Memory savings are essentially identical to REAP (expert FFN weights removed, novice overhead negligible). No direct REAP comparison in the paper. Only tested on models up to 16B. The "0.14 performance drop at 25%" claim was not from this paper (correction noted in deep dive). [REAP deep-dive](../research/deep-dives/0xsero-reap-ecosystem-deep-dive.md)

- **Double compression pipeline (prune + quantize) achieves approximately 6.5x**: 0xSero demonstrated REAP 50% + AutoRound W4A16 on GLM-4.7: 700 GB to 92 GB, running at 375 tok/s prefill and 38.5 tok/s gen on 8x RTX 3090. The pipeline preserves standard HuggingFace safetensors at every step, so each stage uses standard tooling. [REAP deep-dive](../research/deep-dives/0xsero-reap-ecosystem-deep-dive.md)

### Leanstral and New MoE Architectures

- **Leanstral is a near-ideal REAP candidate**: 95% of its 119B parameters (116B of 122B) are routed expert weights (128 experts, 2048 FFN each). At 75% pruning (32 experts retained) + Q4_K_M, the model shrinks from 68 GB to approximately 20 GB with projected 40+ t/s on EPYC. The key hypothesis: Lean 4 proof engineering is extremely specialized -- if expert activation patterns cluster on 20-30 experts (plausible for a narrow domain), aggressive pruning has minimal quality impact. Needs profiling with `--moe-expert-stats` on representative Lean 4 workloads. [Leanstral deep-dive](../research/deep-dives/leanstral-architecture-analysis.md)

- **Leanstral uses DeepSeek V3 architecture (MLA + MoE)**: `deepseek2` architecture string in llama.cpp, fully supported. Multi-head Latent Attention (MLA) with 256 kv_lora_rank reduces KV cache requirements independently of expert pruning. 32 standard attention heads, 1024 q_lora_rank, 64 qk_rope_head_dim. Community GGUFs at `jackcloudman/Leanstral-2603-GGUF` (Q4_K_M approximately 68 GB, Q8_0 approximately 126 GB). Vision encoder (Pixtral) is dead weight for proof tasks and could be stripped. [Leanstral deep-dive](../research/deep-dives/leanstral-architecture-analysis.md)

- **Leanstral beats Claude on FLTEval at 15x lower cost**: pass@2 of 26.3 vs Claude Sonnet 4.6's 23.7, at $36 vs $549 per run. FLTEval tests repo-scale proof engineering (completing FLT PRs), not function-level verification. Complementary to Goedel-Code-Prover-8B which is a prover (takes goal, produces tactic proof) while Leanstral is an agent (uses lean-lsp-mcp tool, reads repo context). [Leanstral deep-dive](../research/deep-dives/leanstral-architecture-analysis.md)

### Hybrid Models and MoE

- **Qwen3.5 hybrid is NOT supported by REAP officially**: Only `Qwen3MoeForCausalLM` in the REAP model registry. 0xSero applied REAP to Qwen3.5-35B-A3B (intake-236) but PPL increased +39% at only 20% pruning vs near-lossless on pure MoE. Hybrid models with 75% recurrent layers are much less tolerant because MoE layers interact with recurrent state -- pruning experts disrupts the recurrent-attention interplay more severely. Custom model_util mapping would be needed. [REAP deep-dive](../research/deep-dives/0xsero-reap-ecosystem-deep-dive.md)

- **REAP-pruned models enable speculative decoding where hybrids cannot**: REAP-25B is pure MoE (`qwen3moe` arch), so all speculation approaches work (dm=24 linear at 39.62 t/s, lookup safe at 37.91 t/s, tree hurts at 30.83 t/s). If the frontdoor role shifts from hybrid Qwen3.5-35B-A3B to REAP-25B, speculation becomes viable for the highest-volume role in the orchestrator. [REAP handoff](../handoffs/completed/reap-moe-expert-pruning.md)

### GLM-5.1 REAP and Expert Pruning Thresholds

- **GLM-5.1-555B-A14B-REAP GGUF is the first 555B MoE with published GGUF benchmarks.** 325GB Q4_K_M, 14B active parameters from 192 experts (top-8 routing), 88% Terminal-Bench, 66% SWE-bench Pro, 0% repetition loops. CPU-deployable via llama.cpp. Evaluation handoff created: glm51-reap-cpu-evaluation.md. [intake-427]

- **Expert count threshold finding confirms 25-30% as the pruning sweet spot.** 192/256 experts (25% prune) = stable with 0% degeneration; 154/256 experts (40% prune) = BROKEN with 29% degeneration. This aligns with the Goldilocks zone finding from 0xSero's MiniMax-M2.1 stress tests, independently confirming that 25-30% pruning is near-lossless while 40%+ risks catastrophic quality collapse on large-expert-count architectures. [intake-427]

### Frontier GLM-MoE-DSA and Kimi-K2 Targets — DSA-gated, asymmetric storage (2026-06-20)

- **GLM-5.2 (754B GLM-MoE-DSA, MIT) is now the PRIMARY GLM target, superseding GLM-5.1-REAP.** Per user direction 2026-06-20, the flagship coding/agentic GLM under evaluation is `zai-org/GLM-5.2` via unsloth dynamic GGUF quants, not the REAP'd 555B/192-expert GLM-5.1 (now a fallback datapoint). It is a 754B MoE + Dynamic Sparse Attention model with a 1M-token context window. Vendor-self-reported benchmarks (AIME 2026 99.2, GPQA-Diamond 91.2, SWE-bench Pro 62.1, Terminal Bench 2.1 81-82.7) are **observations** per MEASUREMENT.md, usable for hypotheses but never to gate keep/deploy decisions. [intake-699], [GLM-5.x eval handoff](../handoffs/completed/glm51-reap-cpu-evaluation.md)

- **The DSA cache/runtime gap, not storage, was the binding blocker for the entire GLM-5.x family.** That gap is now closed on current source: experimental-v7 `3dee86a5a` routes `LLM_ARCH_GLM_DSA` through `llama_kv_cache_dsa` and the DeepSeek32 DSA graph, and the current-source smoke returned `READY` with `Lightning Indexer enabled`. The remaining open work is sparse-compute profiling plus long-context quality, not basic wiring. [DSA contribution handoff](../handoffs/active/rocm-kernel-authoring.md#track-llama-cpp-dsa-contribution), [glm51-reap-cpu-evaluation.md], [intake-699]

- **GLM-5.2 escapes the storage gate via unsloth UD-IQ2; Kimi-K2.7-Code does not even at Q2_K — an asymmetric storage gate.** GLM-5.2's unsloth UD dynamic-quant ladder runs UD-IQ2_XXS/M ~238 GB and UD-Q2_K_XL 254 GB (vs Q4_K_M 466 GB, Q8_0 801 GB), so the IQ2 path fits the ~633 GB raid0 free with comfortable headroom. By contrast Kimi-K2.7-Code's GGUF set is Q4_K_M 620.7 GB / Q3_K_M 489.2 GB / Q2_K 373 GB — Q4_K_M is effectively non-viable against ~633 GB free, and even Q3_K_M (489 GB) leaves only ~144 GB. The "~480 GB headroom" figure earlier attached to Kimi was RAM, not disk. (Both fit the 1.1 TB RAM budget; the gate is disk, not memory.) [intake-699], [intake-703], [Kimi deferral addendum](../handoffs/completed/large-moe-expert-parallelism-completed-through-2026-05-28.md)

- **Kimi-K2.7-Code (~1T-total / 32B-active MoE) maps onto the deferred coder_escalation slot, but only its text path is fork-supported.** 384 experts (top-8 + 1 shared), 61 layers (1 dense), MLA attention, 256K context, coding-specialized. The model is now multimodal via a 400M MoonViT vision encoder (separate mmproj files), but **MoonViT is UNSUPPORTED in our fork** — there is no `moonvit` handling, so only the text path (deepseek2/MLA + kimi-k2 tokenizer) is plausibly runnable. CPU decode t/s on a ~1T MoE is unmeasured. Deferral stands behind storage + operator approval + a canonical CPU decode-t/s and coding-eval gate. [intake-703], [Kimi deferral addendum](../handoffs/completed/large-moe-expert-parallelism-completed-through-2026-05-28.md)

- **IndexShare cuts per-token FLOPs ~2.9x at 1M context by reusing one sparse-attention indexer across layers.** GLM-5.2 adds IndexShare (arXiv 2603.12201), which reuses the same sparse-attention indexer across every four sparse-attention layers rather than recomputing it per-layer. This is the only genuinely-new architectural technique in the GLM-5.2 point release (the 754B GLM-MoE-DSA base is otherwise carried over from GLM-5/5.1). It compounds the DSA value proposition that PR #21149 must unlock before any of it is realizable on CPU. [intake-699]

### Inter-process Expert Parallelism (CPU15 Phase 3, 2026-04-25)

After REAP made REAP-246B production-viable in absolute terms, the open question shifted to whether *single-stream* throughput on large MoE could exceed the 6.16 t/s Phase 0 baseline by sharding active expert compute across NUMA nodes. Phase 1/2 intra-process attempts (per-CCD expert sharding inside one llama.cpp process) all D3-failed: the fundamental limitation is ggml's sequential-per-op graph executor — even with sharding, all threads still execute op N together with global barriers, so per-NUMA parallelism isn't achievable inside one process. **Phase 3 escapes that constraint by running N independent llama.cpp processes connected via shared-memory IPC, each computing 1/N of experts at every MoE op.** The IPC primitive (`ep_dispatcher` library, [Phase 3.1 prototype](../../cpu-ep-prototype/)) achieves 0.73 μs RTT for 4 NUMA-pinned workers — ~200× under the viability threshold.

The integration into `llama.cpp-experimental:feature/cpu-ep-inter-process` landed 13 commits in one day: bootstrap fork at `ggml_cpu_init`, IPC harness inside `ggml_compute_forward_mul_mat_id`, expert slicing with parallel sum-reduce + merged broadcast, NUMA pinning, worker drone mode (workers skip non-MoE ops and receive src1+ids from master at each MoE op), multi-node pinning, lazy expert-tensor sharding (`ggml-ep-shard.{h,cpp}`), `GGML_EP_MASTER_ALL_NODES` for bandwidth-bound configs, plus a critical `#ifndef GGML_USE_OPENMP` guard fix that exposed earlier "throughput numbers" as measurement artifacts.

#### Production results

| Model | Total / Active | Baseline (96t, --numa distribute) | EP best | Δ | Verdict |
|-------|---------------|----------------------------------|---------|---|---------|
| gemma-4-26B-A4B-it Q4_K_M | 26B / 4B | 28.5 t/s | 30.3 (N=2 drone+shard) | +6% | Bit-exact ✓ |
| **Qwen3.6-35B-A3B Q8_0** | 35B / 3B | 9.93 t/s | **19.90** (N=2 drone+shard 48t) | **+100%** | Bit-identical PPL ✓ |
| REAP-246B-A35B Q4_K_M | 246B / 35B | 6.89 t/s | 0.1 (N=4 master-all-nodes) | −98% | EP doesn't help ✗ |
| MiniMax-M2.7 Q8_0 | 230B / 10B | 9.98 t/s | 7.72 (N=2 shard) | −23% | EP doesn't help ✗ |

The 32-chunk WikiText-2 PPL gate confirmed bit-identical perplexity between baseline and EP+drone+shard on Qwen3.6-35B-A3B (`[1]4.3289...[32]5.7225` in both runs). Visible token-level divergence in `llama-cli` was sampling-argmax jitter on FP-rounding-equivalent logits — the underlying probability distribution is identical.

#### Why EP wins on medium MoE and remains unresolved on >150B-class

**Wins on Qwen3.6-35B-A3B class** because compute, not bandwidth, dominates. With 3B active params and ~35 GiB Q8_0 model size, single-instance at 96t under-utilises the 4-NUMA bandwidth profile; EP at N=2 with each instance spanning 2 nodes lets master handle non-MoE compute fully while workers parallelise MoE — net 2× throughput.

**Current >150B outcome (REAP-246B / M2.7)**: EP regresses on measured configs, but aggregate-DDR saturation is not proven as the root cause. The strongest observed failure mode is thread oversubscription in master-all-nodes style configs (`96 + 24×3` threads on 96 physical cores), plus unresolved sync/imbalance effects. Root-cause closure now depends on CPU24 uncore/fabric counters and CPU23 regime coverage.

The fundamental issue: ggml's threadpool is fixed-size per process, so it can't dynamically resize between non-MoE phase (master-only active) and MoE phase (all instances active in parallel). Architectural fix would require dynamic threadpool resizing or phase-aware spin-parking — real engineering, deferred indefinitely.

#### Production deployment routing

| Total params | Mode | Reason |
|--------------|------|--------|
| < 50B MoE | EP N=2 drone+shard, 48t per instance | Compute-bound, parallelism wins |
| 50–150B MoE | EP N=2 drone+shard (validate first) | Likely benefits, bandwidth-edge |
| > 150B MoE | single-instance --numa distribute 96t (current) | EP regressions observed; attribution still open |
| Dense | single-instance | No MoE ops to parallelise |

#### Deferred memory and latency optimisations

- **Eager shard allocation (3.2(g.1))**: pre-allocate compact expert buffers at model-load time instead of lazily on first `mul_mat_id` call. Improves first-token latency on medium-MoE deployments. ~3-4 hours work.
- **`MADV_DONTNEED` on post-copy mmap pages (3.2(g.2))**: after `ggml_ep_shard_lookup` memcpys experts into the local anon buffer, `madvise(MADV_DONTNEED)` on the source mmap region releases the now-redundant page-cache pages. ~138 GB savings on REAP-246B-class. ~30 minutes work + PPL re-verify.

#### Architecture summary

The IPC machinery (`ep_dispatcher` 0.73 μs RTT, env-var bootstrap, NUMA pinning, drone mode, lazy shard) is **complete and correct**. The 13 commits constituting Phase 3.2 deliver a deployable EP capability for medium-MoE. For REAP-246B-class, treat closure as provisional pending CPU24 attribution rather than "bandwidth-saturation-closed."

[CPU15 handoff](../handoffs/active/cpu-decode-roofline-program.md#track-large-moe-expert-parallelism), [progress 2026-04-25](../progress/2026-04/2026-04-25.md)

### MoE Serving and Offloading Research

- **Flash-MoE (intake-166)**: Pure C/Metal inference engine for Qwen3.5-397B on MacBook Pro -- relevant as reference for memory-efficient MoE serving on consumer hardware. The architecture insights about expert caching may inform our NUMA expert placement strategy. [intake-166](https://github.com/danveloper/flash-moe)

- **FlashMoE SSD offloading (intake-167)**: ML-based cache replacement for SSD-offloaded experts. Not directly applicable (our models fit in RAM) but relevant if we need to run models exceeding 768 GB. Cache replacement strategies for hot/cold experts could inform NUMA-aware expert placement. [intake-167](https://arxiv.org/abs/2601.17063)

- **SpecMoEOff (intake-168)**: Hides offloading latency by overlapping expert loading with speculative decoding. Interesting architecture but not applicable -- our models are fully RAM-resident. The principle of overlapping expert loading with drafting could be relevant for future ultra-large models. [intake-168](https://arxiv.org/abs/2508.21706)

## Updates — 2026-04-28

### Large-MoE as primary CPU target (2026-04-26 reframe)

Per [`large-moe-expert-parallelism.md`](../handoffs/active/cpu-decode-roofline-program.md#track-large-moe-expert-parallelism). The single-instance vs concurrent gap on Coder-30B-A3B Q4_K_M is 2.13×: single-instance NPS4 best is 48.81 t/s vs concurrent 48×4t aggregate ~104 t/s. REAP-246B single-instance is 5.94 t/s and has no viable concurrent serving path due to NUMA memory contention.

Strategic reframe: shift the CPU-optimization target from 30B-class models (where concurrent NUMA-4-way already wins) to ≥100B sparse MoE where total params fit RAM but only a fraction are activated per token. Expert parallelism (EP) exploits the 4-way NUMA + 12-CCD topology to convert aggregate bandwidth to single-stream throughput — turning an aggregate-only win into a per-stream win.

### Inter-process EP Phase 3 results — honest baselines (2026-04-26)

Per [`large-moe-expert-parallelism.md`](../handoffs/active/cpu-decode-roofline-program.md#track-large-moe-expert-parallelism). 13 commits on `feature/cpu-ep-inter-process` during the 2026-04-26 session, with honest `--mmap 0` canonical baselines that supersede the earlier warmed-baseline artifact (which had inflated Qwen3.6-35B-A3B to +100%):

| Model | Class | Honest baseline | EP best | Δ |
|-------|-------|-----------------|---------|---|
| Qwen3.6-35B-A3B Q8_0 | frontdoor | 17.0 t/s | 19.90 t/s | **+17%** |
| Gemma-4-26B-A4B Q4_K_M | medium | 28.5 t/s | 30.3 t/s | **+6%** |
| REAP-246B Q4_K_M | large | 6.89 t/s | regress | neutral / regress |
| MiniMax-M2.7 Q8_0 | large | 9.98 t/s | regress | neutral / regress |

The earlier +100% Qwen3.6-35B-A3B result was a measurement artifact — warmed page cache on the EP run vs cold on the baseline. The honest +17% is bit-identical PPL (32-chunk WikiText-2 verified).

REAP-246B and MiniMax-M2.7 (>150B) attribution is **open** pending CPU24 uncore counters. Not bandwidth-saturation-closed — earlier "exhausted" framing was closure-inflation. The leading hypothesis is thread oversubscription in master-all-nodes configs (96 + 24×3 threads on 96 physical cores) plus unresolved sync/imbalance effects.

**Drone mode**: workers skip non-MoE ops and receive src1+ids from master at each MoE op. PPL bit-identical on Qwen3.6-35B-A3B Q8_0 (32-chunk WikiText-2 verified).

**Production routing decision**:

| Total params | Mode | Reason |
|--------------|------|--------|
| < 50B MoE | EP N=2 drone+shard, 48t per instance | Compute-bound, parallelism wins |
| 50–150B MoE | EP N=2 drone+shard (validate first) | Likely benefits, bandwidth-edge |
| > 150B MoE | single-instance --numa distribute 96t | EP regresses; attribution open |

### MoE-Spec verification-batch CPU mechanism

Per [`moe-spec-cpu-spec-dec-integration.md`](../handoffs/active/kernel-champion-and-promotion.md#track-moe-spec-cpu-spec-dec-integration) — see [speculative-decoding.md](speculative-decoding.md) for full mechanism description. The MoE-relevant points:

- Cache-aware, BW-bound mechanism: `--moe-spec-budget N` aggregates routing softmax across the verification batch and shrinks the active-expert union before `argsort_top_k`
- Verified +15.2% pp32 on REAP-246B Q4_K_M B=40 (Phase 1 forward-pass)
- End-to-end +3.3% on REAP-246B (Phase 2 v5 PGO; Amdahl-attenuated because drafter+accept-eval are unchanged)
- Mechanism rationale on EPYC: L3 (~32 MB per CCD × 12 = 384 MB) is far below total expert-weight footprint (REAP 138 GB at Q4_K_M). Per-batch top-B shortlist directly cuts DRAM expert-weight reads, the dominant cost per CPU24 attribution
- Final verdict: REAP-246B B=40 deployable behind env-gate; Coder-30B B=64 NOT deployable (mask-overhead/total-compute marginal, defer to Phase 3)

### Dynamic expert selection Phase 0 entropy probe NEGATIVE

Per [`moe-dynamic-expert-selection.md`](../handoffs/completed/moe-dynamic-expert-selection.md). The entropy-gated K candidate (vary number of active experts per token based on routing entropy) was falsified at Phase 0: routing distribution on Coder-30B is bimodal, not high-entropy-tail-distributed, so an entropy threshold cannot select a low-K vs high-K regime cleanly. Pathfinder deprioritized as offline.

Other candidates remain queued for Phase 0 diagnostic-only probes (~3–4 hours total):
- **Dynamic-skipping**: per-token β threshold (skip expert evaluation when gate weight is below threshold)
- **OD-MoE lookahead**: 84–91% prediction accuracy for next-token expert set, enabling prefetch

Both Phase 0 are diagnostic — measure prediction accuracy / threshold curves, then decide whether to invest in implementation.

### Per-CCD / per-process expert sharding variants (Phase 1+)

Per [`large-moe-expert-parallelism.md`](../handoffs/active/cpu-decode-roofline-program.md#track-large-moe-expert-parallelism). Two variants tracked under the EP umbrella:

- **Variant 1 — intra-process per-CCD**: reuses the CPU1 substrate (NPS4 + GGML_NUMA_WEIGHTS=1). Expert weights reorganized per-CCD so each CCD's threads pull from L3-local expert ranges. Composes with existing single-instance bandwidth wins.

- **Variant 2 — inter-process**: 4 instances (one per NUMA), with replicated attention/dense weights and expert dispatch via shared-memory IPC. This is the Phase 3 path that landed +17% on Qwen3.6-35B-A3B (above). Still has open attribution on >150B.

**Phase 3.4 candidate — 2DH ring-buffer**: port Tutel's 2DH (two-dimensional hierarchical) all-to-all (arxiv:2206.03382) to the CPU15 inter-process EP shared-memory ring for the 4-NUMA-node × 12-CCD topology. Target: reduce ~96 sync points/token to ~24, addressing the measured REAP-246B (-53% earlier baseline, neutral-regress now) and MiniMax-M2.7 (-23%) regressions on >150B MoE while attribution remains open.

## Actionable for EPYC

- **Deployed**: REAP-246B as architect_coding (50% prune of 480B). In production since 2026-03-29. 82% quality (+9pp), 8.0 t/s (+14%), 139 GB (-44%)

- **Ready to benchmark further**: REAP-25B Q4_K_M (15.19 GB, downloaded, initial benchmarks done). Run at temperatures 0.0/0.3/0.7 per 0xSero's loop-detection methodology. Test NUMA 4-way (fits trivially at 15 GB per quarter-machine). Verify quality gap vs frontdoor hybrid closes with 512+ max_tokens (Phase 2 showed 13pp gap was primarily truncation at 256 tokens)

- **Run REAP ourselves**: Use CerebrasResearch/reap CLI on Qwen3-Coder-30B-A3B at 25%/30%/40% with custom calibration from production orchestrator workload (agentic coding + tool calls + multi-turn). Convert each to GGUF Q4_K_M and benchmark. If 30-40% is safe on our workload, push to 50% + Router KD post-processing (2h investment)

- **Profile Leanstral expert activation**: Run Leanstral Q4_K_M with `--moe-expert-stats` on representative Lean 4 proof workloads. If activation clusters on 20-30 experts, REAP-75% is viable (68 GB to approximately 20 GB). Contingent on Lean 4 proving pipeline maturity

- **Apply REAP to architect_general**: Qwen3-235B-A22B is not in the official Cerebras inventory but is likely supported as Qwen3 family. Even 25% pruning would reduce from approximately 140 GB to approximately 105 GB Q4_K_M, potentially enabling better NUMA fit or concurrent loading

- **Priority**: MEDIUM. The big production win (246B deployment) is done. Further gains from REAP-25B quality validation, custom calibration, and Leanstral profiling are incremental. The highest-value next steps are in KV cache optimization (compaction and selection) rather than further MoE pruning

## Open Questions

- Does REAP-25B quality hold at low temperature (0.0-0.2) on our production workloads? The Goldilocks zone finding suggests low temp is the critical stress test for routing stability
- Can custom calibration from production orchestrator data improve over generic code datasets? Our workload mix (agentic coding, tool calls, multi-turn reasoning) differs from standard code benchmarks
- What is Leanstral's expert activation distribution on Lean 4 proofs? If highly clustered, REAP-75% is viable; if distributed, even 50% may degrade proof quality
- Does stacking REAP-25B with speculative decoding (dm=24) plus NUMA 4-way yield compound gains? 4x15GB instances = 60GB total, well within quarter-machine budget
- Can REAP be applied to Qwen3-235B-A22B (architect_general)? Not in Cerebras inventory but likely supported
- Will Cerebras publish REAP models for future Qwen3.5 hybrid architectures with improved hybrid tolerance?
- At what pruning level does Router KD become cost-effective? Currently "worth it at 50%+" but the exact crossover needs measurement on our models
- Can the double compression pipeline (REAP + quantization) be extended with KV cache compression for a triple stack (expert pruning + weight quantization + KV compression)?
- Does the two-tier expert cache (#20757) hold its 12-14 t/s proof-of-concept advantage on the MI210 discrete GPU with our largest MoE (246B-class attention footprint), and does it compose with hipBLASLt grouped GEMM or are they mutually exclusive paths?
- What is the correct V4-arch-aware throughput floor for DeepSeek-V4-Flash once CSA/HCA/indexer/compressor overhead is modeled — is the ~8-12 t/s measured range an acceptable operating point for an architect_general candidacy, or does the 18 t/s floor stand after recalibration?
- If frontdoor spec-dec is ever enabled, does MoE-Spec's +15.2% forward-pass gain survive on the frontdoor's actual verification batches, giving the mechanism a live consumer?
- Does the n-gram-embedding sparsity axis (embedding-scaling-beats-expert-scaling) ever justify a from-scratch pretraining or frozen-backbone retrofit on our node, given the CPU probe of the deployed LongCat checkpoint was dominated by gemma4-MTP?
- On CPU, is there any MoE architecture (vs dense) where MTP/spec-dec clears the expert-union verification wall, or is the ≤1.06x ceiling structural for pure-MoE decode?

## Related Categories

- [Speculative Decoding](speculative-decoding.md) -- REAP-pruned pure MoE models enable speculation where hybrid models cannot. REAP-25B at dm=24 achieves 39.62 t/s vs hybrid frontdoor at 19.6 t/s with no viable speculation
- [Quantization](quantization.md) -- REAP output is standard safetensors, directly compatible with GGUF quantization via `convert_hf_to_gguf.py`. Double compression pipeline (prune then quantize) achieves approximately 6.5x
- [KV Cache Optimization](kv-cache.md) -- MoE models have different KV patterns than dense; MLA (Leanstral's DeepSeek V3 architecture) reduces KV cache independently of expert pruning via low-rank latent attention
- [Hardware Optimization](hardware-optimization.md) -- NUMA 4-way parallelism delivers larger throughput gains than MoE pruning for models that fit in quarter-machine memory. REAP makes more models fit; the MI210 (2026-07-02) reopens CPU+GPU hybrid-MoE expert offload
- [Memory-Augmented Models](memory-augmented.md) -- n-gram-embedding-augmented MoE (LongCat-Flash-Lite / Engram) treats a deterministic lookup table as a sparsity axis orthogonal to routed experts; embedding-scaling can beat expert-scaling at high sparsity
- [Local Inference](local-inference.md) -- MoE serving via GGUF/llama.cpp: `deepseek4` V4-Flash port, `--n-cpu-moe` offload, per-role binary/spec-budget config live in the orchestrator launch path

## Source References

- [REAP Ecosystem Deep-Dive](../research/deep-dives/0xsero-reap-ecosystem-deep-dive.md) -- REAP algorithm and Theorem 1, Goldilocks zone (30-40%), 0xSero stress testing, calibration recipes, 30 Cerebras models, EvoESAP downgrade, Router KD assessment, MoNE rejection, double compression pipeline
- [Leanstral Architecture Analysis](../research/deep-dives/leanstral-architecture-analysis.md) -- 119B MoE (95% routed expert weights), MLA + DeepSeek V3 architecture, REAP candidacy at 75%, FLTEval results, CPU deployment estimates, complementary to Goedel-Code-Prover
- [REAP Handoff](../handoffs/completed/reap-moe-expert-pruning.md) -- 4-phase evaluation, 246B deployment (+9pp/+14%/-44%), REAP-25B benchmarks, 363B not compelling, answered 6 open questions, gate renormalization v2
- [GPU Acceleration Handoff](../handoffs/completed/mi210-serving-program.md#track-gpu-acceleration-path) -- Grouped GEMM for MoE on GPU (Stream-K, rocWMMA); CPU+GPU hybrid-MoE expert offload (`-ot "exps=CPU"` / `--n-cpu-moe`, two-tier expert cache #20757); MI210 installed 2026-07-02 reopening the discrete-GPU path; DGX Spark unified-memory contrast (not acquired)
- [MoE-Spec CPU Spec-Dec Integration Handoff](../handoffs/active/kernel-champion-and-promotion.md#track-moe-spec-cpu-spec-dec-integration) -- Budgeted-verification `--moe-spec-budget N` mechanism (+15.2% forward-pass on REAP-246B B=40), now NO live consumer (REAP role removed, frontdoor zero spec-dec); catalog successors DSpark/Graft/SpecDec++
- [Speculative-Decoding / MTP Refresh Handoff](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh) -- MoE-vs-dense CPU-MTP wall: dense 1.84-3.2x measured, pure-MoE-A3B ≤1.06x (expert-union verification overhead is the wall, not draft quality)
- [findings-05c lever × model-category matrix](../handoffs/completed/mi210-serving-program.md#track-fable5-window2-findings-05c-mi210-lever-category-matrix) -- MoE-on-GPU spec-dec verdict: frontdoor 35B-A3B single-stream PLAIN ~101 > MTP ~90 (PLAIN is the bar); MTP-on-GPU-MoE converged ~neutral at production temp (the −12% is stale); the {arch × substrate}-set spec-dec sign; MoE-aggregate FA-decode + bf16-for-aggregate config wins
- [MoE aggregate deployment wins brief](../handoffs/completed/moe-aggregate-deployment-wins-brief.md) -- ⏸ production HOLD; MoE-on-GPU plain-decode aggregate levers (`-fa 1` at B≥8, bf16-for-aggregate); low-batch expert `mmid`→MMQ forcing net-negative (MMVQ is the correct sparse low-batch expert kernel)
- [DeepSeek-V4-Flash CPU Port Handoff](../handoffs/completed/deepseek-v4-flash-cpu-port.md) -- Strategy-B port attempt: 284B/13B-active `deepseek4` MoE (CSA+HCA+indexer+compressor+manifold-HC), Q4 8-11 t/s provisional throughput FAIL vs 18 t/s floor (floor needs V4-arch-aware recalibration to ~8-12 t/s); ik_llama API-gap is a structural rewrite
- [Engram Conditional Memory Handoff](../handoffs/completed/model-architecture-readiness-completed-20261107.md#track-engram-conditional-memory) -- LongCat-Flash-Lite n-gram-augmented MoE (68.5B/2.9-4.5B-active, ~31.4B n-gram tables) CPU probe closed negative (37 t/s, 53.8% sentinel, dominated by gemma4-MTP); family viable, checkpoint not
- [intake-758](https://arxiv.org/abs/2601.21204) "Scaling Embeddings Outperforms Scaling Experts" (Meituan LongCat, arXiv 2601.21204) -- n-gram embedding scaling as a sparsity axis orthogonal to MoE with superior high-sparsity Pareto; embedding ≤50% of total; width amplifies / depth diminishes; scaling-law justification behind LongCat-Flash-Lite
- [intake-310#record](https://huggingface.co/blog/Doctor-Shotgun/llamacpp-moe-offload-guide) Doctor-Shotgun MoE offload guide -- `-ot "exps=CPU"` / `--n-cpu-moe` production-ready; PCIe latency is the bottleneck not CPU compute; two-tier expert cache 12-14 t/s vs 0.5-1 t/s pure offload
- [intake-637](https://huggingface.co/antirez/deepseek-v4-gguf) antirez/deepseek-v4-gguf -- 284B/13B-active `deepseek4` MoE, heterogeneous per-tensor-role quant (Q2 80.8 GiB / Q4 153.3 GiB), optional 3.6 GiB MTP-as-drafter sidecar
- [intake-738](https://github.com/deepseek-ai/DeepSpec/blob/main/DSpark_paper.pdf) DSpark (DeepSeek) -- semi-AR drafter + utilization-keyed adaptive verification depth; GPU-concurrency-specific, largely inert on concurrency-1 CPU decode; catalog-only, +26.7-30.9% accept-length vendor-reported
- [intake-742](https://arxiv.org/abs/2605.20104) Graft (arXiv 2605.20104) -- training-free prune-then-graft draft tree; MoE-Spec is tree-native so on-topic, but EAGLE-3-based + GPU adjacency; catalog-only until a CPU-refill variant is measured
- [intake-620](https://arxiv.org/abs/2405.19715) SpecDec++ (arXiv 2405.19715, COLM 2025) -- adaptive drafting-γ via per-token acceptance head; orthogonal-and-composable with MoE-Spec's verification budget (drafting side vs verification side)
- [intake-739](https://huggingface.co/deepseek-ai/DeepSeek-V4-Pro-DSpark) DeepSeek-V4-Pro-DSpark -- 1.6T-total/49B-active MoE (~5.6× V4-Flash); do_not_port (blows raid0 storage gate + `deepseek4` unsupported); track FP4/FP8-mixed quant + on-policy distillation only
- [Lean Proving Pipeline Handoff](../handoffs/completed/lean-proving-pipeline.md) -- Leanstral deployment context and Lean 4 integration
- [Inference Acceleration Index](../handoffs/archived/inference-acceleration-index-history-through-2026-06-19.md) -- REAP in context of broader inference optimization landscape
- [intake-181](https://arxiv.org/abs/2510.13999) REAP paper (arXiv:2510.13999, ICLR 2026) -- Core algorithm, pruning vs merging theorem
- [intake-183](https://github.com/0xsero) 0xSero GitHub -- 196 repos, community REAP practitioner, systematic sweeps
- [intake-184](https://huggingface.co/0xSero) 0xSero HuggingFace -- 28 REAP/AutoRound models, 216 followers
- [intake-185](https://github.com/CerebrasResearch/reap) CerebrasResearch/reap repository -- Apache 2.0, CLI for all Qwen3 MoE models
- [intake-186](https://huggingface.co/cerebras/Qwen3-Coder-REAP-25B-A3B) Cerebras pre-pruned Qwen3-Coder-REAP-25B-A3B -- 128 to 103 experts
- [intake-187](https://huggingface.co/bartowski/cerebras_Qwen3-Coder-REAP-25B-A3B-GGUF) bartowski GGUF quants -- 26 variants including Q4_K_M at 15.19 GB
- [intake-188](https://arxiv.org/abs/2603.06003) EvoESAP (arXiv:2603.06003) -- Non-uniform pruning, helps ERNIE not Qwen3
- [intake-189](https://arxiv.org/abs/2603.02217) Router Knowledge Distillation (arXiv:2603.02217) -- Lightweight router re-training
- [intake-190](https://arxiv.org/abs/2507.00390) MoNE (arXiv:2507.00390, ICLR 2026) -- Novice expert replacement
- [intake-235](https://mistral.ai/news/leanstral) Leanstral 119B (Mistral AI, Apache 2.0) -- MoE+MLA for Lean 4 proofs
- [intake-152](https://docs.vllm.ai/projects/recipes/en/latest/Qwen/Qwen3.5.html) Qwen3.5 serving recipe -- Hybrid MoE+Delta Net configuration
- [intake-166](https://github.com/danveloper/flash-moe) Flash-MoE -- Pure C/Metal inference for MoE on consumer hardware
- [intake-167](https://arxiv.org/abs/2601.17063) FlashMoE SSD offloading -- ML-based expert cache replacement
- [intake-168](https://arxiv.org/abs/2508.21706) SpecMoEOff -- Overlapping expert loading with speculation
- [intake-427] GLM-5.1-555B-A14B-REAP GGUF -- 325GB Q4_K_M, 14B active from 192 experts, 88% Terminal-Bench, 66% SWE-bench Pro, expert count threshold (25% safe / 40% broken)
- [intake-699](https://huggingface.co/unsloth/GLM-5.2-GGUF) GLM-5.2-GGUF (unsloth dynamic quants of zai-org/GLM-5.2) -- 754B GLM-MoE-DSA, MIT, 1M context, NOW the PRIMARY GLM target (supersedes GLM-5.1). DSA forward pass (PR #21149) is the gate, not storage; UD-IQ2 ~238 GB / UD-Q2_K_XL 254 GB / Q4_K_M 466 GB. New IndexShare indexer-reuse (arXiv 2603.12201) cuts per-token FLOPs ~2.9x at 1M ctx. Vendor benchmarks = observations.
- [intake-703](https://huggingface.co/mradermacher/Kimi-K2.7-Code-GGUF) Kimi-K2.7-Code-GGUF (mradermacher quants of Moonshot AI Kimi-K2.7-Code) -- ~1T-total/32B-active MoE (384 experts top-8 + 1 shared, MLA, 256K ctx). Q4_K_M 620.7 GB / Q3_K_M 489.2 GB / Q2_K 373 GB; storage near-blocker vs ~633 GB raid0 free. MoonViT vision encoder UNSUPPORTED in fork (text path only via deepseek2/MLA + kimi-k2 tokenizer).
- [GLM-5.x REAP CPU Evaluation Handoff](../handoffs/completed/glm51-reap-cpu-evaluation.md) -- GLM-5.2 now primary; WAIT-DSA disposition; UD-IQ2 storage-viable path; GLM-5.1-REAP demoted to fallback
- [llama.cpp DSA Contribution Handoff](../handoffs/active/rocm-kernel-authoring.md#track-llama-cpp-dsa-contribution) -- PR #21149 DSA forward-pass blocker (Lightning Indexer + sparse fattn) gating the GLM-5.x family + DeepSeek-V3.2; multi-model-for-one-effort leverage. **2026-07-17 update:** superseded by landed generic-DSA #23346 (`deepseek32`+`glm-dsa` archs); GLM wired to `llama_kv_cache_dsa` on `3dee86a5a`; runtime GLM-5.2 classified **DSA-DENSE-MASK** (top-k engages, final attention still scales with full KV) → remaining D2 = a real sparse-gather final-attention path
- [progress 2026-07-17](../progress/2026-07/2026-07-17.md) -- GLM-5.2 DSA-DENSE-MASK runtime evidence + GLM cache/runtime wiring; GLM expert-routing skew (near-uniform-global / moderate-layer-local, hypothesis-only); Hy3 ungated-greedy acceptance ≈41–47% net-neutral CPU-MTP re-confirmation
- [Large-MoE EP Handoff (completed, Kimi addendum)](../handoffs/completed/large-moe-expert-parallelism-completed-through-2026-05-28.md) -- Kimi-K2 deferral row + 2026-06-20 K2.7-Code specifics (footprints, MoonViT unsupported, storage pre-gate)
- [intake-449] OpenAI Privacy Filter (huggingface.co/openai/privacy-filter) -- 2026-04-23: **aggressive small-MoE sparsity reference**. 128 experts with top-4 routing in a 1.5B-total / **50M-active (3.3%)** bidirectional encoder — ~2.6× sparser than our Qwen3.5/3.6-35B-A3B (8.6% active). 96% F1 on PII-Masking-300k. Not for deployment (PII task is off-roadmap), but design reference if `project_learned_routing_controller` upgrades from dense MLP to MoE router. [Deep-dive](../research/deep-dives/openai-privacy-filter-pii-preprocessor.md)
- [intake-467] MegaBlocks (arXiv:2211.15841, Stanford/MosaicML, MLSys 2023) -- 2026-04-26: foundational dropless-MoE via block-sparse grouped GEMM with **blocked-CSR-COO + transpose-indices** encoding. Eliminates capacity-factor padding/dropping. Anchors CPU18 backlog item: port the **indexing scheme** (not the GPU kernel) into CPU2's AVX-512BW Q8_0 expert-GEMM path for padding-free CPU MoE expert dispatch. Compounds with already-shipped CPU2 +31.8% (1t) / +1-3% (12-96t) wins.
- [intake-470] Tutel (arXiv:2206.03382, Microsoft Research, MLSys 2023) -- 2026-04-26: **2DH (two-dimensional hierarchical) all-to-all** aggregates intra-node small-message expert dispatches first, then inter-node exchange. Adaptive parallelism on a unified parameter layout. Anchors CPU19 backlog item: port 2DH to CPU15 inter-process EP shared-memory ring for the 4-NUMA-node × 12-CCD topology. Target: reduce ~96 sync points/token to ~24, addressing measured REAP-246B (-53%) and MiniMax-M2.7 (-23%) regressions on >150B MoE while attribution remains open. Phase 3.4 candidate in [`large-moe-expert-parallelism.md`](../handoffs/active/cpu-decode-roofline-program.md#track-large-moe-expert-parallelism).
- [intake-471] Expert Choice Routing (arXiv:2202.09368, Google, NeurIPS 2022) -- 2026-04-26: **filed not_applicable**. Inverts dispatch (experts pick top-k tokens vs token picks top-k experts) for perfect load balance with no auxiliary loss. Three independent reasons: (1) training-time choice — our stack does no pre-training; (2) all production MoEs ship token-choice routers, cannot retrofit without retraining; (3) load-imbalance is largely absent on single-user CPU decode. Filed as literature reference only.

## 2026-05-04 Update — Probe B closes 122B-A10B + REAP-246B arch classes; opposite verdicts

### Qwen3.5-122B-A10B Q4_K_M — moe_q4_bw_bound_mbind_sensitive (NEW arch class)

Probe B (2026-05-04) closed the `architect_general` slot in v5 deployment draft (was `todo_or_undecided`). Single-instance 96t canonical, 4 configs × n=5:

| Config | avg t/s | σ % | Δ vs c0 | z |
|---|---|---|---|---|
| c0 default v5 | 12.041 ± 0.037 | 0.31% | baseline | — |
| c1 CPU1 stack | 12.065 ± 0.024 | 0.20% | +0.21% | 0.7 |
| **c2 mbind off** | **12.195 ± 0.051** | 0.42% | **+1.28%** | **3.0** |
| c3 c1+c2 | 12.048 ± 0.082 | 0.68% | +0.06% | 0.1 |

c2 (`GGML_NUMA_REPACK_INTERLEAVE=0`) wins +1.28% at z~3. CPU1 stack net-neutral; the two levers interact destructively (c3 = c1+c2 drops back to noise). Arch class: `moe_q4_bw_bound_mbind_sensitive`. Closest analogue is the Q8 frontdoor family (where mbind-off was +6%), distinct from Coder-30B "MoE Q4 sync-bound" (c1 wins +1.8%) and from REAP-246B "MoE Q4 DRAM-bound" (mbind-tolerant).

The mechanism: auto-mbind(MPOL_INTERLEAVE) on the CPU_REPACK buffer (Q8 8×8 NUMA fix, Session 15) is calibrated for some MoE classes but mildly hurts this one. With mbind disabled, weights spread via `numactl --interleave=all` first-touch — still distributed but via the kernel's default-interleave path. Mechanism still under investigation.

The bigger finding was production-wiring: 1× canonical 96t at 12.19 t/s vs production 2× cross-NUMA at 4.3 t/s/instance = **+184% per-request latency** unused. Wiring change LANDED in `epyc-orchestrator` commit `64101fd` (numa_instances 2→1, numa_ports `[8083,8183]→[8083]`).

Source: [data/cpu_optimization/2026-05-04-qwen35-122b-arch-probe/findings.md](../repos/epyc-inference-research/data/cpu_optimization/2026-05-04-qwen35-122b-arch-probe/findings.md), [findings_phase2.md](../repos/epyc-inference-research/data/cpu_optimization/2026-05-04-qwen35-122b-arch-probe/findings_phase2.md).

### REAP-246B-A35B Q4_K_M — moe_q4_dram_bound CONFIRMED

Probe B (2026-05-04) for `architect_coding` validates the v5 draft's existing `arch_class: moe_q4_dram_bound` + `env: {}` assignment. Same protocol as 122B:

| Config | avg t/s | σ % | Δ vs c0 | z |
|---|---|---|---|---|
| **c0 default v5** | **6.351 ± 0.003** | 0.05% | baseline | — |
| c1 CPU1 stack | 6.337 ± 0.005 | 0.08% | -0.23% | 2.49 |
| c2 mbind off | 6.361 ± 0.007 | 0.11% | +0.14% | 1.20 |
| c3 c1+c2 | 6.360 ± 0.005 | 0.09% | +0.14% | 1.40 |

All configs within ±0.25% — Probe B "all within ±2%" decision triggers "default v5". CPU1 stack mild distinguishable regression matches the existing CPU22 -0.8% noise observation. mbind-off non-significant uplift.

**Opposite verdict from 122B-A10B**: REAP is genuinely DRAM-bound; auto-mbind path is calibrated correctly for this class. The `moe_q4_dram_bound` v5 assignment stands.

Phase 2 wiring revalidation NOT pursued — RAM headroom precludes 4× per-NUMA-node (138 GB × 4 > per-node 290 GB budget); without a Phase 1 winning lever, Phase 2 has nothing to scale.

Source: [data/cpu_optimization/2026-05-04-reap246b-arch-probe/findings.md](../repos/epyc-inference-research/data/cpu_optimization/2026-05-04-reap246b-arch-probe/findings.md).

### Implication for arch-class taxonomy

Three distinct MoE Q4 sub-classes now empirically validated:

| Sub-class | Representative | Winning config | Why |
|---|---|---|---|
| **moe_q4_sync_bound** | Coder-30B-A3B | CPU1 stack (3-flag stable) +1.8% | barrier overhead is rate-limiting |
| **moe_q4_dram_bound** | REAP-246B-A35B | default v5 (no opt-in) | DRAM channels saturated; no software lever helps |
| **moe_q4_bw_bound_mbind_sensitive** | Qwen3.5-122B-A10B | mbind off (c2) +1.28% | auto-mbind calibration mismatched for this expert dispatch pattern |

The taxonomy is determined empirically per Probe B; do NOT assume a new MoE Q4 model fits one of these classes without measurement. The 35B-A3B is its own class (MoE Q8 BW-bound frontdoor, EP stack +17%).

## Compile Log

_Generated by `render_wiki.py restructure`: compile history, newest first. The sections above are the current state._

**Last compiled**: 2026-12-06 (intake Dec 5 + Dec 6 dive compile). Earlier: 2026-11-27 (kernel and systems research intake). Earlier: 2026-11-26 (research intake: Ostinato static expert placement). Earlier: 2026-11-19 (wrap-up sweep: A3B MI210 verify hotspots, A3B champion chain). Earlier: 2026-11-09 (AutoKernel wiki compile, ak-wrap d). Earlier: 2026-11-08 (operator wiki sweep, main-inf22). Earlier: 2026-11-01 (intake backfill, IDs ≤2060, workspace-58). Earlier: 2026-10-31 (operator wiki sweep, workspace-58): DS41 antirez-MXFP4 vs unsloth verdict, C6 MUL_MAT_ID correctness counts, DS41 IQK-FA divergence. Earlier: 2026-10-28 (ws58 delta since 2026-10-27 15:23Z; see newest Compiled Update). Earlier: 2026-10-27 (operator wiki sweep, workspace-58): the DS41 MXFP4 CPU_REPACK MMID premise stands at 1.783x slower than Q4_K iqk, and Q38FN arm P2 does not ship. Earlier: 2026-10-24 (wrap-up sweep 21, 3c4ca599 delta): the routing-tap schema ticks on its FILE ONLY criterion. Earlier: 2026-10-24 (wrap-up sweep 9, delta over 2026-10-23). Earlier: 2026-10-22 (wrap-up sweep 7: MoE expert-kernel correctness gate). Earlier: 2026-10-21 (wrap-up sweep 6, workspace-f8 delta). Earlier: 2026-10-21 (wrap-up sweep 3: routing-tap schema, MoE keeps in candidate C). Earlier: 2026-10-20 (wrap-up sweep 2: routing-tap replays). Earlier: 2026-10-07 — reviewed source backlog. Previous compilation metadata: 2026-09-26 (OD-A decided: KTransformers runtime declined for now; MI210 port investigation open via F7 source-only read, then F6); previous: 2026-09-17 (evening: the §5 pre-registration resolves on research main (`6cbdd856`); the driver was declined); earlier 2026-09-17 (afternoon: the MoE-Spec confirm is retargeted to qwen4exp on the AutoKernel champion); earlier 2026-09-17 (incremental: pre-registered MoE batched sweep: Q-A GO (E 1.021), Q-B bounded null (M2 0.619/0.655, MoE keeps ~62–66% of dense B=32 scaling), no dequant-kernel pivot; named targets were dense; GLM v16 candidate regressed); earlier: 2026-09-08 (evening): measured on ONE binary, the **MoE decodes faster than the smaller dense model** — Qwen3.6-35B-A3B beats Qwen3.8-27B by **+42.2% single-user and +73.6% peak aggregate** while being the larger file on disk (35.21 vs 27.05 GiB) — because decode is weight-bandwidth-bound and the MoE routes **8 of 256 experts** per token; and the MoE's concurrency curve does **not** turn over where the dense one does; earlier: 2026-09-08 (the INF-72 routing-locality instrument — SRP/SCH/EOR scope with chance baselines 3.13%/1.95%, the llama-moe-trace port's four adjustments, the bounded +1.58–2.03% reopen payoff, the ρ=2 residency budget, and the Qwen-fleet shared-expert census; earlier 2026-09-07 note: **llama.cpp has NO expert cache** — zero `expert_cache` occurrences in production-consolidated-v9 `@0db32c06e` or upstream b8185, and `-cmoe`/`-ncmoe` are load-time `tensor_buft_overrides`, so any published "llama.cpp expert-cache hit rate" or mmap MoE offload speedup is the Linux page cache at 4 KB granularity; plus the `T*(q*) = mS/B_H` latency-neutrality identity, under which any closed-form CPU/GPU miss-split is worth zero latency and pays only in freed residency; earlier 2026-08-16 note: **the production MoE decode kernel is a different instantiation from the one synthetic probes measure** — `mul_mat_vec_q<IQ2_XXS,1,true,false>` runs at 78 VGPR / 6 waves per SIMD vs the synthetic `<…,false,false>` at 63 / 8, which retires an earlier "IQ2_XXS MMVQ is not occupancy-limited" reading; the `mm_ids` wrapper is NOT the cost (Q8_0 = 25 VGPR on the same wrapper); 122B UD-IQ2_M decode attribution puts IQ2_XXS MMVQ at 16.42% / 85.60 µs median with a 6% spread; and the governed attribution runner hardcodes `-n 0`, making every governed rocprof-v1 capture to date prefill-only; plus the 2026-08-14 architect-residency batch — the 122B `-ncmoe` sweep declines monotonically with N (35.63 t/s at N=8 down to 19.28 at N=24), identifying the CPU-MoE tail as the whole cost, and **full UD-IQ2_M residency at 44.35 t/s beats Q4_K_M + `-ncmoe 8` by +24.5% decode / +32.4% prefill** with quality the sole open question — see top sections; earlier 2026-08-12 note: the `--moe-n-expert` fork patch resolves to **DROP** — stock v9 already reaches it via `--override-kv expert_used_count`, identically and with fewer copies; its motivating throughput numbers are v4/v5-era and unverified on v9; plus a roadmap-vs-deployment drift correction on the 122B's residency — see below; earlier 2026-07-20 note: adds the reasoning∝active MoE law, the production-representative GLM expert-routing-skew result, the IQ2 GPU big-MoE residency ladder, and the slot-fabric residency model; earlier 2026-07-17 note: adds GLM-5.2 DSA-DENSE-MASK runtime classification + expert-routing-skew hypothesis + Hy3 MoE-verify-wall re-confirmation; ⚠️ 2026-07-06 GPU MoE-MTP-negative note added under the CPU-MTP-wall finding — human review)

### Compiled Update — 2026-11-19 (wrap-up sweep): where the A3B MTP verify step spends its time on MI210, and the A3B champion-chain ratios

**Confidence: observation** (existing rocprofv3 traces and fold-gate result files; no new runs).

- **A3B Q8_0 MTP verify, n=4: 170.8 ms over 5 verify steps (34 ms/step).** Dense `mul_mat_vec_q` 26.9%, router `mul_mat_f` 13.4% (already in flight), `mul_mat_vec_q_moe` 13.2%, `quantize_q8_1` 9.0%, `k_bin_bcast` 7.0% (2595 launches of about 4.6 us), `rms_norm` 3.7%, `get_rows` 2.7%, argsort 2.3%.
- **The expert GEMV is below roofline, but only as an estimate.** `mul_mat_vec_q_moe<Q8_0,2>` (gate/up 36 us, down 40 us) reaches at most about 0.9-1.0 TB/s (55-61%) even if all 32 expert slots were distinct, and overlapping experts across the 4 tokens are re-read per warp. Proposed fix: group slots by expert so each expert's rows are read once for all tokens routed to it, and sweep a CDNA rows-per-block value (2 was tuned on NVIDIA); estimated +2-4% A3B MTP. The elementwise tail (fold MoE weight multiply and expert sum into the down epilogue, residual add into rms_norm) is estimated at +3-5%. Both are unmeasured.
- **The n>=2 router chain is the top-ranked lever (L1, 5.6% of the n=4 step).** The fused topk-moe path is refused at n>=2 by the `nrows==1` memory-range exemption although n=1 runs it in 8.6 us; candidate `C16-TOPK-STAGE` is prepared but not compiled. See [MI210 hotspots](../research/deep-dives/mi210-next-hotspots-20261118.md).
- **A3B Q8_0 whole-candidate GPU ratios (llama-bench, candidate / predecessor).** C7r to C8: pp2048 1.2407, pp8192 1.2925, tg128 0.9976, tg@d32k 1.0724. C8 to C9: tg128 1.0125, tg@d32k 1.0331, tg@d131k 1.0730. C9 to C10: all A3B cells within 0.992-1.0005. C12 to C14 has no A3B speed row, and C15 has no valid one yet. See [gain chain](../research/deep-dives/champion-gain-chain-v10-to-c15-20261118.md).
- **Q38FN (a QSA-attention MoE) CPU decode: the indexer, not expert or attention reads, is the context-growing part**, about 9 ms or 6-7% of a 32k step by a bytes/ops model (no measured per-op profile at depth). See [AKX-ALL-23](../research/deep-dives/akx-all-23-q38-topk-20261118.md).

#### Source References (2026-11-19)
- [MI210 next hotspots](../research/deep-dives/mi210-next-hotspots-20261118.md)
- [champion gain chain](../research/deep-dives/champion-gain-chain-v10-to-c15-20261118.md)
- [AKX-ALL-23 Q38FN top-k](../research/deep-dives/akx-all-23-q38-topk-20261118.md)

### Compiled Update — 2026-11-09 (AutoKernel wiki compile, ak-wrap d): MoE-relevant kernel status at C9

- **iq3s zmm candidate**: the AVX512 IQ3_S dot-gather (`821fce89f`, `706028a57`) rides in C10 candidate `7f1bd044b` with oracle BIT_EXACT_PASS and no speed claim; the per-node profiler comparison for seed 73 (`ak-iq3s-prof-c9-20261109`) failed its keeper dry run and is not queued, because a serving A/B cannot resolve the inferred +2-4% against 2.5-8.4% noise floors ([autokernel-loop](../handoffs/active/autokernel-loop.md), [kernel-champion](../handoffs/active/kernel-champion-and-promotion.md)).
- **Closed negative**: IQ4_NL and DSpine levers closed at C9 (the IQ4_NL down-projection lever flagged in the 2026-11-08 update is now closed); `GGML_HIP_Q8_WVSK_WIDE` ran 0.739-0.749x on the 27B at M=36 and the q8wv touch variant is about 5% slower ([kernel-champion](../handoffs/active/kernel-champion-and-promotion.md)).
- **Q38FN floors are SUSPECT** (serving 4.146%, 64k 1.448%, accepted by the operator with the noisy r4 window; disk-janitor reap is the likely cause), so Q38FN results measured against them are untrusted ([autokernel-akx-program](../handoffs/active/autokernel-akx-program.md)). The Q38FN C5-vs-C6 PPL row (3.4464 on all arms) is INVALID because `GGML_IQK=1` was omitted ([kernel-champion](../handoffs/active/kernel-champion-and-promotion.md)).
- **Verify cost** on hybrid targets is 2.39 ms/row on flat 8-16 row batches (OBSERVATION, flat chain not tree-masked), which withdrew the tree-lattice arm ([speculative-decoding handoff](../handoffs/active/speculative-decoding.md)).

#### Source References (2026-11-09 AutoKernel wiki compile)
- [autokernel-loop](../handoffs/active/autokernel-loop.md), [autokernel-akx-program](../handoffs/active/autokernel-akx-program.md), [kernel-champion-and-promotion](../handoffs/active/kernel-champion-and-promotion.md), [speculative-decoding handoff](../handoffs/active/speculative-decoding.md)

### Compiled Update — 2026-11-08 (operator wiki sweep, main-inf22): Q38FN expert-ordering is closed, the next CPU lever is the IQ4_NL down-projection

- **Expert ordering closed by analysis** (`/mnt/raid0/llm/tmp/c9-moe-order-reuse-20261108/`): Q38FN `mul_mat_id` already groups tokens by expert on the iqk and native paths, so grouping has about 0% ceiling. The CPU profiler's expert bytes are logical counts, so its bandwidth readings are artefacts; distinct reads need about 20-25 GB/s at pp512. No A/B was run.
- **Where the time is** (CPU profile, one quarter, 24 threads): expert matmul 42.9% of pp512 wall and 39.9% of pp2048; the 43 `ffn_moe_down` IQ4_NL tensors run the native per-row `vec_dot` path (439 of 1398 ms expert wall, about 14% of pp512). C9-Q38FN-IQ4NL-KERNEL adds an iqk kernel behind `GGML_IQK_IQ4NL_MOE`; the build `2c39ea15d` is BUILD_OK, the paired AB/BA performance and identity row has not produced a result.

#### Source References (2026-11-08 main-inf22 operator wiki sweep)
- `progress/2026-11/2026-11-08-main-inf22.md`
- `handoffs/active/kernel-champion-and-promotion.md` (C8 package boxes; rows filed with their RESULT.json paths)
- `handoffs/active/long-context-program.md` (YARN-NATIVE-WINDOW-GATE)

### Compiled Update — 2026-11-07 (operator wiki sweep, main-inf22): a fused-MoE op gate on uniform routing does not predict real routing

- **AK-ASM-H8B-E2E: NO_KEEP** (`4b341ae44`). The fused MoE gate kernel H8b (J cap 48, M≤8 guard) passed its op gate r2 at 1.29x, but end to end on A3B with real routing it lost: pp512 0.949x, pp1024 0.968x. The op gate fed **uniform** expert routing; real routing is **skewed** (a few hot experts carry most tokens), which changes per-expert M and removes the win. The H8b rule set was also chosen post hoc from r4 data. H8 r4 had already dropped at 1.098 (win only at M=512, 1.23x). AK-ASM-H8 / H8B-GATE dropped; branch `experimental/c8-h8b-20261106` kept for record.
- Lesson: MoE kernel op gates must replay a recorded real routing distribution (the routing tap), not uniform or random routing, before an e2e row is spent.
- AK-ASM-H11 topksoftmax asm (A3B router) kept: router graph 1.25x, A3B tg 104.8 vs 101.7 on C6; C6 bug fix `c650d06e0` (topk_moe_fusion read past the last node).

#### Source References (2026-11-07 main-inf22 sweep)
- `progress/2026-11/2026-11-07-main-inf22.md`, `progress/2026-11/2026-11-06-main-inf22.md`

### Compiled Update — 2026-11-01 (intake backfill, IDs ≤2060)

Verified research-intake findings (dive-verified entries not previously compiled into the wiki). Each bullet carries its anchored claim or `#record` citation; EPYC relevance is stated per entry.

- **Moondream 3 Preview** (intake-121#00) Compact MoE vision-language model, 9B total / 2B active, 32K context. Worth investigating as a small multimodal MoE for llama.cpp; the 2B-active footprint suits CPU decode.
- **Sparser, Faster, Lighter LLMs (Sakana blog)** (intake-530#record) L1 regularization on FFN activations during pretraining induces very high dynamic sparsity, with ReGLU and TwELL kernels; the blog says the benefit grows with scale. Worth investigating, but kernels are Hopper-only and need pretraining.
- **sparser-faster-llms repo** (intake-531#record) Hopper-only (SM 90A) CUDA kernels for TwELL activation-sparse gated MLPs, plus four SparseLM ReGLU checkpoints (0.5B-2B, Apache-2.0). Worth investigating for sparse-activation checkpoints on CPU, no ROCm kernel.
- **Hot-expert cache on consumer hardware** (intake-1185#record) Runtime cache pins most-activated MoE experts in leftover VRAM; claimed 25 to a peak 50.6 tok/s for a ~90 GB DeepSeek-V4-Flash on RTX 5090 + DDR5, but the 256k-context claim is not corroborated (every benchmarked config is shorter). Relevant analogue for MI210 + EPYC expert placement.
- **HOBBIT mixed-precision expert offloading** (intake-1200#record) Assignment premise wrong: a miss still fetches (cost (Bl/Bh)*C), not zero; precision chosen by gate magnitude (Pearson 0.99); expert loading is 85.5%-94.5% of inference time on the authors' devices. Verdict not_applicable.
- **llama.cpp PR #20905 MoE GEMV kernel** (intake-1410#01) Adds a dedicated mul_mat_vec_q_moe kernel and raises the MUL_MAT_ID MMVQ max batch from 4 to 8 per arch and quant, swept on MI60/MI50, MI100 and others. Already integrated; batch-1 decode is unaffected, only multi-token verify shapes (ne2 >= 2) matter for our 122B IQ2 MoE.
- **llama.cpp PR #27621 multi-token MoE GLU/top-k fusion** (intake-1420#03) Extends BS=1 MoE GLU and top-k router fusion to 2-8 token spec-decode verify (MTP/DFlash); the PR reports 2-22% E2E decode gains, largest at draft widths 2 and 4 (intake-1420#03), narrowed to NVIDIA-only data with no IQ2 and DGX Spark w4 only +0.1%. The fusion gate becomes ne2 <= get_mmvq_mmid_max_batch (intake-1420#01), so IQ2_XXS on CDNA fuses at ne2<=5; issue #28113 bisects an AMD HIP gfx1151 garbage-output regression to that line (CDNA unverified). Not in frozen v9 and a backport needs #27930 (SWIGLU_CLAMP); plausible low-single-digit gain for MTP verify on MI210 only if the GGUF has separate gate/up expert tensors.
- **ExLlamaV3 CPU expert decode and MoE CPU offload** (intake-1533#00) Docs expose --moe_cpu_offload and CPU ISA dispatch across scalar, AVX2, AVX-512BW, VNNI and VBMI (intake-1533#00), with hot experts streamed to GPU during prefill (intake-1533#01). Eligibility is mul1-only and not shown for MCG; throughput numbers are self-reported on named CPUs. EPYC 9655 satisfies the ISA tiers, making this a pattern for hybrid CPU-tail expert execution beside the MI210.
- **ExLlamaV3 PR #349 AVX-512BW CPU MoE tier** (intake-1538#00) Merged an AVX-512BW tier between AVX2 and VNNI/VBMI so AVX-512 systems without VNNI use 512-bit expert GEMV, with a flat tile-range scheduler for few-GEMV decode (intake-1538#01) and a cross-tier correctness test (intake-1538#02). Contributor-reported decode on a Xeon Gold 6148 rose from 4.3-4.9 to 11.7 tok/s (GLM-5.3-Flash) and 24.6 to 31.8 tok/s (Qwen3.8-Flash-Next); these are observations, not our measurements. EPYC 9655 has the VNNI/VBMI tiers, so the scheduler idea is the transferable part.
- **ExLlamaV3 PR #392 streamed single-row MoE decode** (intake-1539#00) Open, unmerged proposal: for whole-layer CPU offload, gather selected experts from the pinned host arena over PCIe and run the resident fused GPU kernel for single-row decode (intake-1539#00). Author-reported on one RTX 3060: Qwen3.8-Flash-Next 11.2 to 19.0 tok/s at k=4 and LFM2.5-8B-A1B 30.7 to 55.5 at k=1; the fused path is not bit-equivalent to the CPU worker (max relative diff ~4.7e-2). A pattern for CPU-GPU expert streaming on the MI210 host, pending a HIP port.
- **ExLlamaV3 PR #341 zero-copy streamed prefill arena** (intake-1540#01) Pinned expert arena is page-locked so streamed prefill DMAs contiguous expert blocks to GPU staging (intake-1540#01). Reattributed: the maintainer had already implemented the Linux core on main, and the merged PR mainly adds Windows support (intake-1540#02); the original ~2x WSL2 prefill gain predates that reimplementation. Experimental and opt-in.
- **GLM-5.3 official card and architecture** (intake-1549#01) Same base as GLM-5.2, with gains from post-training only (intake-1549#00); 78 hidden layers, 256 routed experts, 8 selected per token, 1 shared expert, 1 MTP layer (intake-1549#01), 753,329,940,480 parameters (the ~755.68 GB figure is repository storage, not parameters). Already integrated as the architecture reference for large-MoE storage and quant planning.
- **ExLlamaV3 CPU-MoE pinned arena and batched prefill reconstruction** (intake-1552#01) CPU offload covers routed experts in the first N MoE layers (mul1 codebook, K<=8); the commit adds an experimental default-off Linux pinned arena (memfd shared mappings, cudaHostRegister, intake-1552#01) and a default-on batched GPU reconstruction tier. The CPU path dispatches scalar through AVX-512 VBMI (Zen 4+ for VBMI, intake-1552#00 documents the knobs). Narrowed: the streaming and reconstruct work is CUDA-specific with no native HIP kernels, so MI210 would need a port.
- **ExLlamaV3 49983698: band-contiguous trellis swizzle default** (intake-1553#01) Makes band-contiguous trellis swizzling the default for all AVX-512 CPU MoE tiers (BW, VNNI, VBMI), excluding K8 and AVX2/scalar (intake-1553#01). Project docs report +45-75% cold-decode GEMV on a Threadripper 7960X, +40% for forced VNNI and +2-29% for BW on Skylake-SP, all author-reported on named machines; the real-weight cross-tier test skips if its ladder is absent. A directly relevant memory-layout idea for Zen 5 EPYC 9655 CPU expert GEMV.
- **vcruz305/exllamav3 mixed-K CUDA MoE ABI** (intake-1554#01) Unified mixed-K path with per-expert K arrays and pointer tables; rates serialize in half-bit units (intake-1554#01) and the ABI test only inspects source. Overturned: a universal single-launch reading does not hold at pinned HEAD, where row-tile bands may call the extension separately; a per-call row floor addresses a GB10 decode regression of 15.70-17.91%. Author reports 84-90 vs 61-65 wall tok/s on RTX PRO 6000, self-reported.
- **ExLlamaV3 c48bb5f: Windows pinned arena and PCIe probe** (intake-1556#00) Extends the default-off pinned CPU-MoE arena to Windows via named pagefile-backed sections with transactional attachment (intake-1556#01) and a sustained-bandwidth probe (0.5 s minimum, 2 s cap). Reattributed: the Linux zero-copy core and the 700 to 1850 tok/s observation belong to the parent lineage, not this delta. Windows/CUDA only; the probe pattern is reusable for PCIe-bound expert streaming.
- **ExLlamaV3 1c8aff47: deterministic MoE reduction, folded Hadamard** (intake-1557#01) Fused and batched expert outputs go to FP32 scratch slots and gather once in routing-k order (intake-1557#01); docs report bit-identical repeated prefill on Qwen3.8-Flash-Next, LFM2.5 and Qwen3-30B-A3B at no measurable cost, and folded reconstruction is ~4% faster but roughly doubles error vs an FP32 reference. Narrowed: the streamed CPU-offload fused tier stays atomic and the reconstruction fallback default contradicts the docs. Model for deterministic-reduction MoE gating.
- **vcruz305/exllamav3 5e0ba478: unified runtime-K MoE dispatch** (intake-1558#00) Device-resident per-expert K arrays and trellis/scale pointer tables enable unified mixed-K dispatch only with uniform codebook flags (intake-1558#00); the kernel switches to K-templated inner GEMMs at runtime. 'Single launch per layer' is not universal (row-band dispatch can issue several calls); 84-90 vs 61-65 tok/s is unsupported author observation, and the descendant commit notes a bszN assertion fallthrough, so this commit is defective.
- **ExLlamaV3 398729b7: sentinel fix in deterministic gather** (intake-1560#00) Five-line fix passes only the first num_ex rows of expert_start, slot_base and slot_kind to the deterministic gather, excluding the out-of-slice sentinel (intake-1560#00). The defect needs sliced experts (TP shard or CPU expert split), a nonlocal assignment and the all-fused sync bypass; no regression test was added. Relevant to CPU/GPU expert-splitting designs.
- **vcruz305/exllamav3 bb912e82: mixed-K low-batch crash fix** (intake-1561#00) With mixedk_unified, no BC graph and bsz < f_threshold every branch predicate was false and execution hit the terminal bszN assertion (intake-1561#00); the commit routes it correctly with a BSZN_FAIL diagnostic but adds no test. The reported DDS wall rates 86/80/72 vs static 95/76/68 tok/s lack model, hardware and protocol, so they are not evidence.
- **vcruz305/exllamav3 f6e42ecb: legacy escape hatch and GB10 launch** (intake-1562#00) EXL3_MIXEDK_LEGACY=1 is read per layer construction and disables unified mixed-K when the environment is stable (intake-1562#00). On one DGX Spark GB10 for Qwen3.8-Flash-Next EXL3 4.06 bpw the author reports 42.8 tok/s unified vs 46.6 grouped (+9%) and 46.9 with EXL3_MK_BPS=3, with no raw artifacts; the commit also bundles unrelated edits and three stale editor backups. Shows a unified kernel can lose to a grouped one at some shapes.
- **B12X PR 49 packed MCG Trellis MoE** (intake-1756#00) Closed PR implements a plan/bind/run lifecycle that wraps packed EXL3 tensors without repacking with one caller-owned scratch arena; CUDA-only (intake-1756#01), MCG not MUL1. Lifecycle design is portable, kernel is not.
- **MoESD sparse-MoE spec-dec model** (intake-1935#00) Spec-dec is ineffective for MoE at small batch because verifying gamma tokens activates more experts (N(t)=E(1-((E-K)/E)^t), uniform routing assumed). Roofline-fitted speedup model on vLLM/GPU only, Qwen2-57B-A14B up to 2.29x (intake-1935#record); nothing on batch 1 CPU or llama.cpp (intake-1935#record).
- **Qwen3.8-Flash-Next 5-of-10 expert INT4 card** (intake-1939#00) Routed experts cut from 10 to 5 of 512 (config num_experts_per_tok=5), healed by KL self-distillation of only the shared expert on 14,667 examples (intake-1939#03). Speed ~67-70 tok/s vs ~57 on one Spark (intake-1939#01). Correction: capability 49.3 vs 51.8 in table but ~47 in the card text (intake-1939#02); roofline ceiling ~65 tok/s at 273 GB/s without speculation (intake-1939#record).
- **Qwen3.8-Flash-Next architecture audit** (intake-1945#00) Main text model computes to 125.74B params with 6.04B active excl lm_head (intake-1945#01); PLE n-gram table is 51.2B params, ~5 KB gathered per token (negligible bandwidth, 102 GB bf16 capacity) (intake-1945#02). Correction: MTP head computes to ~2.6B vs the card's 4B, unexplained (intake-1945#03). GGUF IQ4_XS single-token decode measured 4.16 GB (intake-1945#04). EPYC: directly sizes the CPU decode roofline.

### Compiled Update — 2026-10-28 (ws58 delta): RT-10 DS41 routing trace prepared, not run

- RT-10 DS41 trace and RT-6/RT-7 analysis were **prepared with model-free verification only**: frozen C5 tool build `c72ec82f5` completed, two native CTests and selftest passed, and trace/analysis manifests are sealed in a private packet. No trace was collected and no locality claim follows. [handoff](../handoffs/active/cpu-decode-roofline-program.md#track-moe-routing-tap-and-locality-measurement)
- The iqk handoff records a prepared (not executed) one-repetition synthetic Q38FN decode profile comparison (C-L3-Q38FN-PROFILE-PREP); it does not reproduce the historical teacher-forced slowdown. [handoff](../handoffs/active/quantization-and-low-bit.md#track-iqk-iquant-enablement)
- INF-75 W5s census of `architect_general` counted target-only geometry (graphs 3/49/17; 1,224 primary tensors; MTP head excluded); acceptance withheld. [handoff](../handoffs/active/autokernel-akx-program.md#track-autokernel-cross-workload-keep-gate)

### Compiled Update — 2026-10-24 (wrap-up sweep 21, 3c4ca599 delta): the routing-tap schema ticks on its FILE ONLY criterion

**Confidence: verified.**

- **RT-5 (schema, validator, 16 tests, C++ change spec) is met and on research main** (`ce1a1f4e5` is an ancestor of origin/main). The tap itself shipped under RT-1, and its traces carry the shape RT-6/7/8 consumed (prefill vs decode legs, T = 1 and 3). The DS41 part (hash layers, 128-expert DSpark/MTP layers, int16 ids) belongs to RT-10, which keeps RT-6 and RT-7 open.

Sources: [moe-routing-tap-and-locality-measurement](../handoffs/active/cpu-decode-roofline-program.md#track-moe-routing-tap-and-locality-measurement).
### Compiled Update — 2026-10-24 (wrap-up sweep 21, workspace-58 delta): a cheap PPL screen for a faster Q38FN low-bit file

- **Arm P: change only the expert gate/up from IQ3_S to IQ4_XS.** The old uniform file's +17.8% PPL came from degrading tensors the UD file keeps at Q8_0 (attn, ssm, shared experts), so arm P keeps every other tensor at its UD type (96,970 vs 89,332 MiB). PPL P 2.9701 vs UD 2.9761, i.e. equal, measured without iqk.
- **The coherence half was void, not failed.** The harness ran without the serving env, so the default-ON fused decode made even the UD file produce garbage (see the FD-DIV-2 note in hardware-optimization). A v2 coherence run with the recipe env and the speed A/B (pp256 >= +27%, pp5 >= +19%, tg128 >= -2.0%, INDICATIVE on one quarter) are queued.
- **Routing skew on the frontdoor model (RT-9).** Qwen3.6-35B-A3B top-10% expert share is 0.50 / 0.42 / 0.46 (prefill; code / prose / reasoning) against a uniform 0.104, with 0 of 40 layers at >= 0.60, so the written decision rule (>= 0.60 on >= 2 workloads) is not met on that model. The DS41 arm (RT-10) keeps the box open.

Sources: [IQK i-quant enablement](../handoffs/active/quantization-and-low-bit.md#track-iqk-iquant-enablement), [MoE routing tap and locality measurement](../handoffs/active/cpu-decode-roofline-program.md#track-moe-routing-tap-and-locality-measurement), [CPU fused decoder blocks](../handoffs/active/kernel-champion-and-promotion.md#track-cpu-fused-decoder-blocks)

### Compiled Update — 2026-10-22 (wrap-up sweep 7): the repacked MXFP4 expert GEMV now has a real correctness gate
**Confidence: verified** for the gate run (named artifacts); **inferred** for the S1-S5 seed implications and W8b (not run).

- Every routed expert row on the DS41-1017 CPU server goes through `CPU_REPACK` -> `forward_mul_mat_id` -> `gemv_q4_b32_8x8_q8_0_lut_avx<block_mxfp4x8>`; AutoKernel seeds S1-S5 all change exactly this path, so a keep without a real-weight check could not be trusted.
- The W8c gate runs MUL_MAT_ID at widths 1-512 on real 1017 MXFP4 slices (8 experts, 6 used) in both CPU_REPACK and plain buffers; calibrated max anchor NMSE 2.93e-5, passed 2026-10-22 with engagement proven on all 8 cases.
- The repack copies all experts into about 276 GiB of anonymous RAM per server; `block_mxfp4` and `block_mxfp4x8` are both 17 B per 32 weights, so an in-place repack (W8b) is possible, but AK's capacity dimension is pass/fail so a memory-only win can never be kept by AK. W8b is not done.
- Expert-kernel speed work on 1017 (S1-S5, prefill surface W8a) is deferred until AK kernel work lands per the 2026-10-22 operator ruling.

#### Source References (2026-10-22 sweep 7)
- [handoffs/active/deepseek-v41-flash-evaluation.md](../handoffs/active/deepseek-v41-flash-evaluation.md)
- [progress/2026-10/2026-10-21-ak-repack-gate.md](../progress/2026-10/2026-10-21-ak-repack-gate.md)
- [progress/2026-10/2026-10-21-ds41-w8a.md](../progress/2026-10/2026-10-21-ds41-w8a.md)

### Compiled Update — 2026-10-21 (wrap-up sweep 6, workspace-f8 delta): CH-19 T3 speed screen: the fused up/gate node is not faster

**Confidence: verified** (recorded run, 0 invalid arms, marker-gated; `summary.txt`, `records.jsonl`, `provenance.json` under the out dir).

- **CH-19.2 ran 19:10-19:16Z** (5 ABAB pairs x r=3, `bench_canonical.sh`, Qwen3.6-35B-A3B-MTP-Q8_0, built from `57d96e2cb`, `build-ch19/`). ON/OFF medians (fused up+gate vs unfused): pp512 d0 0.9850 (0.9604-1.0472), tg128 d0 0.9958 (0.9737-1.0029), pp512 d8192 0.9901, tg128 d8192 0.9755 (0.9554-1.0088). OFF tg128 d0 56.74 t/s, ON 56.46. Not faster on any cell.
- **CH-19.3 filed**: by the CH-19 rule ("drop if within noise") the default-off hook is dropped unless the window floor shows a real regression; do not fold into the champion. Out `/mnt/raid0/llm/tmp/intake-fixes-20261020/t3-ch19-screen/20261021T191000Z/`.

#### Source References (2026-10-21 sweep 6)
- [handoffs/active/kernel-champion-and-promotion.md](../handoffs/active/kernel-champion-and-promotion.md#track-autokernel-champion-aggregate)
- [progress/2026-10/2026-10-21-workspace-f8.md](../progress/2026-10/2026-10-21-workspace-f8.md)
- [handoffs/active/CURRENT-CAMPAIGN.md](../handoffs/active/CURRENT-CAMPAIGN.md)

### Compiled Update — 2026-10-21 (wrap-up sweep 3: routing-tap schema, MoE keeps in candidate C)

**Confidence: verified** for the recorded schema/test deliverables and ledger entries; **observation** where a keep's gain was measured on a model since deleted.

- **Routing tap: schema, validator and C++ change spec landed; the tap itself is still RT-1.** epyc-inference-research `feat/rt21-20261020` @ `ce1a1f4e5` (merged to research main 2026-10-20) carries the schema, a validator, 16 tests and the C++ change spec. No tap data exists yet, so the placement replays in the sweep-2 section remain offline inputs only. ([MoE routing tap and locality measurement](../handoffs/active/cpu-decode-roofline-program.md#track-moe-routing-tap-and-locality-measurement))
- **GLM-5.3 MoE keeps were folded into candidate C, but they were measured on a model deleted 2026-09-22.** Folded: 16 clean picks including `moe-up-gate-safe-fusion` and `moe-fused-expert-cohorts`, the row-exact prerequisite `04ffb8ad0`, and `akm-moe-rowexact-weighted-slabs` re-ported by hand (active only when `mmid_rowexact`, Q4_K/Q5_K and cne1 <= `GGML_ROWEXACT_N`, so every other case is byte-identical). `akm-moe-rowexact-qact-2d-partition` (+18.168%) is SUBSUMED by the champion's flat activation grain blocks over `ne11 * ne12 * ngrain_row` in `ggml_iqk_try_mul_mat_id` (256-element grain for Q8_K activations versus the keep's fixed 128: same bytes, finer versus coarser balance only). ([autokernel champion aggregate](../handoffs/active/kernel-champion-and-promotion.md#track-autokernel-champion-aggregate); [llama.cpp v11 release manifest](../docs/reference/kernel-manifests/llama-v11-manifest.md))
- **Three DS41 MoE keeps were SUBSUMED, not applied.** `mmid-flat-qact-rows`, `mmid-qact-block-partition` (by `4348de400`), `mmid-verify-flat-slabs` and `mmid-deduplicate-empty-selection` (by `253e50c32`) were empty after conflict resolution because the champion's unledgered keeps carry the same optimisation; the slab path gates on `2 <= ids->ne[1] <= 8` with `slab_ok = false` whenever any active expert has `cne1 > 8`, which is exactly the earlier C112 shape gate, so that gate commit is not needed. Presence is proved by source greps plus the `GGML_MMID_SLAB` string gate. ([autokernel champion aggregate](../handoffs/active/kernel-champion-and-promotion.md#track-autokernel-champion-aggregate); [llama.cpp v11 release manifest](../docs/reference/kernel-manifests/llama-v11-manifest.md))
- **`test-rowexact-backend-toggle` mode `mmid` returns rc=3 on C, and the control/bisect says it is not a fold regression.** Toggling row-exactness off does not change the Q4_K 4-token x 8-expert output (difference_witness=0 at ROWEXACT_N 4/8/16/32, with and without `GGML_MMID_SLAB=0`). The champion cannot be a control (it lacks the test and the setter); building only the champion plus the prerequisite `5251e5cc6` gives the same result, so none of C's other 58 commits changes it. Dense-q8 and dense-f32 modes pass. ([autokernel champion aggregate](../handoffs/active/kernel-champion-and-promotion.md#track-autokernel-champion-aggregate); [llama.cpp v11 release manifest](../docs/reference/kernel-manifests/llama-v11-manifest.md))
- **Deterministic-batch MoE identity on C.** Qwen3.6-35B-A3B-MTP-Q8_0 greedy, MTP on, 3 prompts x 256 tokens: byte-identical to champion `dd3d9721c` on 3/3 with equal draft counters; MUL_MAT_ID 815/815 on the final build. ([autokernel champion aggregate](../handoffs/active/kernel-champion-and-promotion.md#track-autokernel-champion-aggregate))

**Sources (sweep 3):** [MoE routing tap and locality measurement](../handoffs/active/cpu-decode-roofline-program.md#track-moe-routing-tap-and-locality-measurement); [autokernel champion aggregate](../handoffs/active/kernel-champion-and-promotion.md#track-autokernel-champion-aggregate); [llama.cpp v11 release manifest](../docs/reference/kernel-manifests/llama-v11-manifest.md).

### Compiled Update — 2026-10-20 (wrap-up sweep 2): the routing tap becomes the input to two offline placement replays

**Confidence: inferred.** Every item is a filed, compute-gated task or a dormant trigger; nothing here is a measurement on our fleet. DeepInfer-derived numbers (the 1.65 baseline, the 5.7x fetch-versus-read ratio) come from the intake's own dive ledger and are vendor-reported or stage1-unverified.

- **The instrument is now the hub of three decisions.** INF-72's per-token routing tap (a port of `llama-moe-trace`, int16 expert ids, `-b 512`, SRP needs `ffn_moe_argsort`, strided-read hazard RT-3 BLOCKING) feeds RT-5 (expert skew, gates the conditional MI210 expert cache), and now RT-6 and RT-7. RT-4 is a documentary scope-out, accepted by an independent source check 2026-10-07 (the cacheable-by-design paper's serving numbers are one RTX 3070 with a 2.4 GB/s SSD and a projected, not deployed, PMS result; none transfer to EPYC).
- **RT-2.1 trace-shape rider.** The tap must keep token order and sample boundaries, tag each token prefill versus decode (and speculative block size), and cover deepseek41 including the 128-expert DSpark layers (int16), so `[steps, layers, experts]` counts can be derived. An aggregate-only dump is insufficient for the replays.
- **RT-6: offline expert-placement replay (numpy, no inference).** Bins are 4 NUMA nodes and 12 CCDs, T in {1, 3} decode plus one prefill-chunk row. Arms: DeepInfer's windowed per-step-peak policy, EPLB-global, a zero-lag exact-load oracle (UltraEP planning logic), MoonEP rank-level greedy, and the LPLB fractional LP as a bound only; each scored by per-step max/mean with the null model beside it and replication priced in copied bytes. Decision rule: if even the oracle or LP bound fails `1.65 / (best max/mean) >= 1.10` on 2 or more workloads, close as a negative (recorded in `large-moe-expert-parallelism.md`). Passing opens the CPU15-REVAL candidate with the EPLB planner as dispatch policy (CPU20 matrix, 3 reps, PPL gate).
- **RT-7: DS41 hot-expert residency curve h(k) on the MI210.** Offline from RT-1 traces, k in {39, 53, 63} experts per layer with greedy cross-layer allocation: share of top-6 selections covered by a static ranking learned on domain A and scored on domain B, plus top-set overlap between consecutive 1k-step windows. Opens the HIP MXFP4 expert-cache work (CAFE-7) only if h(53) >= 0.30 on 2 or more workloads and the HIP resident MXFP4 MoE kernel check passes; h < 0.23 closes it. This is a stricter, second gate beside RT-5's top-10%-share >= 60%.
- **Why two different instruments.** EPLB-style balancing is the right reference for NUMA-bin balancing (RT-6) and the wrong shape for CPU-versus-MI210 residency, which is a top-k coverage curve (RT-7). Per-step dynamic prefetch is excluded: the recorded fetch-versus-read break-even is about 5.7x a CPU read. UltraEP-style per-step planning is not a decode candidate (its authors exclude it; quota floor and byte-neutral replication at T = 1-4); revisit only if the oracle arm shows at least 1.10 headroom at T in {1, 3}.
- **Dormant triggers.** A MoE role with MI210-resident experts where MMQ_MMID tops the HIP route log (compare against a masked-layout kernel); a model with `n_group > 1` and `topk_group` routing entering the lineup; DS41-T7 delivering `t_cpu`/`t_gpu` per token-expert together with RT-7 passing (then CAFE-7 design with MoonEP's slot-pool layout as reference). No expert-parallelism reopen without a new bottleneck proof.
- **Hazard unchanged:** a broken flat read of a strided router tensor manufactures a plausible negative (every expert appearing exactly k times, sub-chance reuse). Check the chance baselines (3.13% for qwen35moe, 1.95% for qwen4exp) before reading any locality number.

Open questions: does `qwen4exp`/`glm5next` need graph-side work for the tap? How many 512-token samples per domain stabilise SRP/SCH on our fleet (the 2,048 figure is the source's)? Cross-refs: [KV Cache](kv-cache.md), [Hardware Optimization](hardware-optimization.md).

#### Source References (2026-10-20 sweep 2)

- [MoE routing tap and locality measurement](../handoffs/active/cpu-decode-roofline-program.md#track-moe-routing-tap-and-locality-measurement) — RT-1..RT-7, RT-2.1, dormant triggers.

### Compiled Update — 2026-09-26 (research-intake orch-prior-art): Fiddler and HybriMoE are now indexed as lineage only

Update 2026-09-26: Fiddler and HybriMoE are now in the index as lineage anchors only (intake-1811#record, intake-1813#record; stage1-unverified, knowledge_only). The inoculation still applies. The one Fiddler fact with dive-verified provenance comes via KTransformers' measurements of it: >7,000 CUDA kernel launches per decoded token and a 16% one-to-two-socket gain (intake-1808#00, intake-1808#02).

This amends the `T*(q*)` inoculation in the 2026-09-07 update below, which says none of Fiddler, HybriMoE, SMoE and FluxMoE were ingested. SMoE and FluxMoE remain un-ingested.

#### Source References (2026-09-26)

- [Fable5 window-2 findings 02 — OD-A rider](../handoffs/completed/mi210-serving-program.md#track-fable5-window2-findings-02-heterogeneous-gpu) — R-A10, the KTransformers decision package.
- `research/intake_index.yaml` — intake-1808 (dive-verified), intake-1811 and intake-1813 (stage1-unverified).

**Confidence:** verified for the index state; the two Fiddler numbers are KTransformers' measurements, not ours.

### Compiled Update — 2026-09-17 (evening): the §5 pre-registration is on research main; its driver is not

**Confidence: verified**: byte comparison recorded by the landing audit.

#### Key findings

- **The §5 #1 pre-registration and evidence resolve on research main.** The run's pre-registration commit
  `18d1d7c8` is on main as `6cbdd856`, as `data/s5-moe-batched-np-20260916/PREREGISTRATION.json`,
  byte-identical to the run's scratch copy. The top-up is `f5179054`. The Q-A GO / Q-B bounded-null result
  compiled below is unchanged.
  [sub-land-evidence](../progress/2026-09/2026-09-17-sub-land-evidence.md),
  [fable5-window2-findings-05-intake-sweep-and-roofline](../handoffs/completed/fable5-window2-findings-05-intake-sweep-and-roofline.md)
- **The driver was declined.** `s5_moe_batched_np_sweep.py` and its tmp `APPROVED` gate file hard-code
  scratch paths. It is preserved on research origin, not merged.
  [sub-gpuprep-port](../progress/2026-09/2026-09-16-sub-gpuprep-port.md),
  [sub-gpu-runner](../progress/2026-09/2026-09-16-sub-gpu-runner.md)

#### Source References (2026-09-17 evening)

- [sub-land-evidence](../progress/2026-09/2026-09-17-sub-land-evidence.md)
- [fable5-window2-findings-05-intake-sweep-and-roofline](../handoffs/completed/fable5-window2-findings-05-intake-sweep-and-roofline.md): annotated runner line.
- [sub-gpuprep-port](../progress/2026-09/2026-09-16-sub-gpuprep-port.md)
- [sub-gpu-runner](../progress/2026-09/2026-09-16-sub-gpu-runner.md)

### Compiled Update — 2026-09-17 (afternoon): the MoE-Spec confirm moves to qwen4exp on the champion

**Confidence: verified** for the ruling and the gating arithmetic; nothing has been measured.

#### Key findings

- **OP-INF40: operator Option A, then retargeted.** The confirm run was first queued on the 122B
  `architect_critic` after the AutoKernel quiet window (`d3449013`). It was then retargeted (`6f346ea3`) to
  Qwen3.8-Flash-Next (qwen4exp) served by champion `ef81196d5`. This follows the operator's *plan* to promote
  the champion to production and qwen4exp to `architect_critic`; nothing has been done on that plan yet.
  [moe-spec-cpu-spec-dec-integration](../handoffs/active/kernel-champion-and-promotion.md#track-moe-spec-cpu-spec-dec-integration)
- **The mechanism only fires when verification batches reach `moe_spec_min_batch` = 4.** That means MTP on
  with `--spec-draft-n-max` ≥ 3. The budget grid has to be sized for 512 experts × 10 used (e.g.
  {0, 64, 128, 256}) and pre-registered, with 5-rep alternating A/B/A/B per arm, the noise floor in t/s and %,
  a re-measured α, and the gate-skip control. `registry_patch_proposal.yaml` is applied or retired on the
  result. Two first-draft reasons about qwen4exp were wrong and were corrected before recording.
  [main-handoff-sweep](../progress/2026-09/2026-09-17-main-handoff-sweep.md)
- **The row is operator-gated twice**: by the end of the AutoKernel window and by an explicit go. It sits in
  the inference index as INF-40. [inference-research-index](../handoffs/active/inference-research-index.md)

#### Source References (2026-09-17 afternoon)

- [moe-spec-cpu-spec-dec-integration](../handoffs/active/kernel-champion-and-promotion.md#track-moe-spec-cpu-spec-dec-integration)
- [main-handoff-sweep](../progress/2026-09/2026-09-17-main-handoff-sweep.md)
- [inference-research-index](../handoffs/active/inference-research-index.md)

### Compiled Update — 2026-09-17: under batch, quantized MoE keeps Q4_K's lead but only ~62–66% of its dense sibling's scaling — a pre-registered bounded null, and no dequant-kernel pivot

**Confidence: verified** for the fable5 §5 #1 MoE-half sweep: it was pre-registered and frozen before the first launch, admissible on every launch, and its table is final under the stopping rule. It is a **proxy** measurement (`llama-batched-bench`, spec off, category BASELINE), never a headline. The distinct-expert counts are **arithmetic**, not measurements.

The question behind the sweep was: *does batching close GAP-A for a quantized MoE?* If it did not, a gfx90a Q4_K dequant kernel would become a throughput lever and not only a latency lever (the fable5 §8 pivot). The zero-inference threshold work split that question in two, because the earlier "proposed reading" merged them.

- **Q-A** holds the model and the token stream fixed and varies only the quant format. Its statistic is the erosion E = F(32)/F(1) of the Q4_K/Q8_0 speed ratio F. Q-A is the **only kernel trigger**.
- **Q-B** compares MoE batch scaling with the dense sibling's, via M2 = K_moe(32)/K_dense(32). It can trigger profiling only. The reason is arithmetic: under uniform routing, the distinct experts read per step grow from 8 at B=1 to ≈112 at B=32 for gemma-26B-A4B (128/8, ≈14×) and to ≈163 for Qwen3.6-35B-A3B (256/8, ≈20×). Dense weight traffic stays flat, so M2 < 1 is expected even with perfect kernels.

#### Key findings

- **The target list had to be corrected first: both originally named "MoE" targets are dense.** The GGUF headers of `gemma-4-31B-it-Q4_K_M` (arch gemma4) and `Qwen_Qwen3.6-27B-Q8_0` (arch qwen35; the MoE arch is `qwen35moe`) carry no expert keys, so the two files became the dense controls. `gemma-4-26B-A4B-it-Q4_K_M-current` is actually Q4_0 (header ftype=2) and should be avoided. ([fable5 §5](../handoffs/completed/fable5-window2-findings-05-intake-sweep-and-roofline.md), [sub-gpu-prep](../progress/2026-09/2026-09-16-sub-gpu-prep.md))
- **The pre-registration (Option A, operator-approved, frozen 2026-09-16T09:57Z).** Arms: G4 `gemma-4-26B-A4B-it-ORIG-Q4_K_M`, G8 `-ORIG-Q8_0`, Q8m `Qwen3.6-35B-A3B-MTP-Q8_0`, and the dense controls Dg4 `gemma-4-31B-it-Q4_K_M` and Dq8 `Qwen3.6-27B-MTP-Q8_0`. Dq8 is the MTP twin, so both Qwen arms carry the same unused head. n = 5 launches per arm, with one pre-committed top-up allowed. The noise band is δ_eff = max(8%, measured p95_dev), where the 8% is borrowed from the n=24 launch-unit serving floor (7.897%, CI [5.520, 11.322]%). Q-A: **GO** if E ≥ 0.92; **NO-GO** if E < 0.84 **and** F(32) < 1.0. Q-B: **PASS** if M2 ≥ 0.80, **FAIL** if M2 < 0.50. Anything with p95_dev > 16% is INVALID. The option the thresholds replaced (n=3, no noise band) could only ever have produced an observation. ([sub-s5-thresholds](../progress/2026-09/2026-09-16-sub-s5-thresholds.md))
- **Q-A: GO. Q4_K does not erode against Q8_0 under batch on gemma-4-26B-A4B.** E median **1.021** (n=5 pairs, range 0.993–1.063, p95_dev 4.06%). F(1) median 1.028, F(32) median 1.064, secondary E(16) 0.991. All 25 first-pass launches were admissible, with residency proven on each and peak KFD count 1. ([fable5 §5](../handoffs/completed/fable5-window2-findings-05-intake-sweep-and-roofline.md))
- **Q-B: a bounded null after the top-up.** Pooled n=10 per arm gives G4:Dg4 M2(32) = **0.619** (K32 7.98 vs 12.89) and Q8m:Dq8 M2(32) = **0.655** (K32 3.47 vs 5.30). The first-pass values were 0.602 and 0.648. Both sit mid-band, not within δ_eff of either edge. **Quantized MoE on the MI210 keeps about 62–66% of its dense sibling's B=32 decode scaling.** The top-up linkage receipt was taken before the first launch (rc 0). The first pass had none; a post-run `ldd` check PASSed. The table is final, and the sweep is not to be re-run without a new hypothesis. ([fable5 §5](../handoffs/completed/fable5-window2-findings-05-intake-sweep-and-roofline.md))
- **Consequences.** The §8 pivot does not fire. The status-quo ranking stands: "serve batched" (§6.1) ranks above the gfx90a Q4_K dequant kernel (§6.3). No serving recipe or `np` value changes. The MoE-half box stays **unticked**, because the pre-registered tick condition was GO + PASS and the result is GO + bounded null. ([fable5 §5](../handoffs/completed/fable5-window2-findings-05-intake-sweep-and-roofline.md))
- **Proxy speeds, median tok/s at B=1 → B=32 (never a headline):** G4 88.7 → 690.2, G8 84.0 → 647.9, Dg4 29.9 → 385.9, Q8m 100.0 → 340.0, Dq8 30.3 → 158.8. sclk dipped below 1700 MHz on 19/25 first-pass launches and 16/20 top-up launches, mostly on the dense arms. ([fable5 §5](../handoffs/completed/fable5-window2-findings-05-intake-sweep-and-roofline.md))
- **Relation to the 09-08 evening claim that "batching amortises the expert fetches".** That claim rests on **serving** K with MTP on: the 35B reached K(16) = 310.96/112.68 = 2.76 and was still climbing. The new result is a **spec-off proxy** K, and it must never be compared with serving K. Batched-bench also uses unseeded synthetic `std::rand()` tokens, which probably route less skewed than real text and bias Q-B toward FAIL. The two findings are consistent: an MoE keeps gaining throughput under batch, just less steeply than a dense model in this proxy. ([sub-s5-thresholds](../progress/2026-09/2026-09-16-sub-s5-thresholds.md))
- **GLM CPU AutoKernel: the first full candidate path completed, and it produced a regression.** v16 ran `akm-moe-fused-global-slab-balance` through the whole path: profile → planner → critic → patch → build/correctness → five-pair `matched_process_v2` CPU A/B. It measured **−0.953%** against retained anchor `34a8b446` with a 0.708% acceptance floor, so it was not kept, and the 27 retained keeps are unchanged. The reporting now labels a decisive negative as `regression` rather than `measured_null` (research `be6bbad9`). The CPU lifecycle census overran its diagnostic bounds during that A/B, so the A/B cannot support a clean-contention claim. ([codex-autokernel](../progress/2026-09/2026-09-16-codex-autokernel.md))
- **The architect_critic `moe_spec_budget: 128` proposal's gate is resolved** by operator ruling `ruling_op19_e8_chain_20260827`, which binds only at promotion. The registry integration itself is still not done. ([moe-spec handoff](../handoffs/active/kernel-champion-and-promotion.md#track-moe-spec-cpu-spec-dec-integration))

#### Open questions

- GO + bounded null leaves the routing-side levers (expert-grouped dispatch, occupancy) unprofiled. Profiling was pre-registered to fire only on FAIL, so any profiling now needs a new hypothesis.
- Does real-text routing skew change M2 enough to cross 0.80? The synthetic-token bias cannot be quantified from this sweep.

#### Sources

- [fable5-window2-findings-05-intake-sweep-and-roofline.md](../handoffs/completed/fable5-window2-findings-05-intake-sweep-and-roofline.md): the dense-target correction, the frozen pre-registration, and the first-pass and top-up results.
- [2026-09-16-sub-s5-thresholds.md](../progress/2026-09/2026-09-16-sub-s5-thresholds.md): the Q-A/Q-B split, the distinct-expert arithmetic, the noise-floor derivation and the proxy limits.
- [2026-09-16-sub-gpu-prep.md](../progress/2026-09/2026-09-16-sub-gpu-prep.md): the GGUF header scan showing the named targets are dense.
- [2026-09-16-codex-autokernel.md](../progress/2026-09/2026-09-16-codex-autokernel.md): the GLM v16 candidate regression and the reporting fix.
- [moe-spec-cpu-spec-dec-integration.md](../handoffs/active/kernel-champion-and-promotion.md#track-moe-spec-cpu-spec-dec-integration): the OP-19 ruling note.

### Compiled Update — 2026-09-08 (evening): the MoE decodes FASTER than the smaller dense model on the same binary — and that is architecture, not a kernel result

**Confidence: verified.** Both numbers came out of the *same* champion binary (`ef81196d5`) on the *same* MI210 within hours of each other, residency proven on every launch. The architecture facts are exact GGUF-metadata and tensor-name reads of the two model files.

| | Qwen3.8-27B-Q8_0 | Qwen3.6-35B-A3B-MTP-Q8_0 |
|---|---:|---:|
| `general.architecture` | `qwen35` — **dense** | `qwen35moe` — **MoE** |
| blocks · `embedding_length` | 65 · 5120 | 41 · **2048** |
| FFN | `feed_forward_length` 17408, **all of it per token** | `expert_feed_forward_length` 512 × **8 of 256 experts routed**, plus one shared expert of 512 |
| attention heads q/kv | 24 / 4 | 16 / 2 |
| GGUF on disk | 27.05 GiB (+1.92 GiB drafter) | **35.21 GiB**, no drafter file |
| single user (`np=1`) | 79.245 tok/s | **112.676 tok/s (+42.2%)** |
| best aggregate measured | 179.122 (np=8) | **310.958 (np=16, +73.6%)** |

#### The bigger file is the faster model, and the mechanism is bytes-read-per-token

Decode is **weight-bandwidth-bound**: the rate is set by how many bytes of weights must be read to emit one token, not by how many bytes the file occupies. The dense 27B reads essentially all of itself every token. The MoE routes **8 of 256 experts** (3.1% of the routed expert pool) plus one shared expert, so the great majority of its 35 GiB stays resident in VRAM and *untouched* on any given token — and it is smaller in every other dimension too: half the embedding width, roughly two-thirds the depth, half the KV heads.

> **Record this wherever the two numbers appear together: the 35B is faster because it is an MoE, not because the kernel is better on it.** A reader who takes "35B > 27B" as a kernel result concludes the champion scales with model size, which is the opposite of true.

#### The same mechanism sets the shape of the concurrency curve

The dense 27B's aggregate throughput turns over between 4 and 8 slots (+6.8% for ~half the per-user rate) — it saturates the memory system early. The MoE 35B was **still climbing at 16 slots** (+15.98% on its last measured step, 41.4 of 64 GiB VRAM) and its ceiling is unmeasured. At low batch an MoE is not bandwidth-saturated, so additional concurrent tokens route into expert reads already being paid for and **batching amortises the expert fetches**. This is the serving-side counterpart of the routing-locality work above: the same 256/8 geometry that makes a residency budget interesting is what makes the concurrency curve keep climbing.

**Consequence for operating points:** dense and MoE models in the same fleet do not share an `np` recommendation, and the difference is structural rather than a tuning artifact.

#### Source References (2026-09-08, evening — the 35B sweep)

- [`champion-max-performance-20260908.md`](../docs/design/champion-max-performance-20260908.md) — the canonical citable artifact; §6 is the 35B sweep (per-point `recipe_hash`, residency, exact conditions), §7 the architecture explanation.
- [`autokernel-champion-aggregate.md`](../handoffs/active/kernel-champion-and-promotion.md#track-autokernel-champion-aggregate) — both headline models in one place; HEAD-2/HEAD-3/HEAD-4 and MTP-27B-1.
- [`autokernel-unified-surface-program.md`](../handoffs/active/autokernel-loop.md#track-autokernel-unified-surface-program) — INF-73 U3: the recipe-expressiveness pattern and U3-EXPRESS.
- [`2026-09-08-ak-rebuild-20260828.md`](../progress/2026-09/2026-09-08-ak-rebuild-20260828.md) — the session log with the raw-artifact paths.

### Compiled Update — 2026-09-08: the routing-locality instrument (INF-72) — SRP/SCH/EOR scope, chance baselines, and the bounded payoff of a reopen

**Confidence: verified** (intake dive-verifications; the chance baselines are arithmetic); the program is compute-gated FILE-ONLY — nothing has run and no throughput claim is licensed by the instrument.

#### The instrument, and why this box needs its own number

INF-72 stands up a per-token MoE routing tap on our own fleet so that any offload, expert-cache or residency argument rests on a measured local number instead of a foreign paper's. The deliverable per MoE layer: a top-k expert-index tensor `[samples, tokens, top_k]` (SCH) plus per-expert rank/mask (SRP), with an **EOR/IR_t rider** — `|E_t ∩ E_{t-1}| / K` over the same top-k tensor SRP already consumes, free once the tap exists. The port of `llama-moe-trace` (MIT, `cacheable-by-design` @ `03366ef1`) supersedes the from-scratch build (`intake-1328#record` → `intake-1336#00`) with four verified adjustments: (1) **int16, not int8** — our 256/512-expert fleet overflows int8; (2) `-b 512` with the existing per-chunk `llama_memory_clear` yields the `[samples, 512, top_k]` geometry by reshape; (3) SRP additionally needs `ffn_moe_argsort` (cb-named at `src/llama-graph.cpp:1985`) while SCH needs only what the tap emits; (4) v9 covers `qwen35moe` and `qwen3next` but **not** `qwen4exp` / `glm5next` — an open question whether that gap closes on a newer experimental base.

**Chance baselines, mandatory so a locality number is interpretable**: 8/256 = **3.13%** (qwen35moe) and 10/512 = **1.95%** (qwen4exp), against DeepSeek-V2-Lite's 9.38% where ReMoE's baseline was already 2.91× chance. An EOR/IR_t result at or below 3.13%/1.95% is a negative and must be reported as one. `intake-1338#01`.

**The stride hazard** (cross-referenced in the 09-07 section above; substance here): a flat read of a strided router tensor manufactures a plausible-looking negative — every expert appearing exactly k times with sub-chance reuse. Fix: row-by-row `ggml_backend_tensor_get` at offset `i * t->nb[1]`, anchored in our own tree at `ggml/src/ggml.c:5373` / `src/llama-graph.cpp:1987` (`intake-1336#00`). This is a measurement-integrity item: the broken read produces exactly the failure "rule out the test method first" exists to catch. **Scope-out written so the numbers are never re-cited (RT-4)**: the source's bandwidth-wall and PMS-ceiling findings do not transfer (every systems number is an 8 GB VRAM card behind a 2.4 GB/s SSD; the speed projections are modelled, not deployed), and a good SCH does not license a throughput claim (`intake-1336#05`).

#### What a positive would be worth: the reopen payoff is bounded

The GLM hot-expert offload/REAP kill stands, and its reopen trigger was rewritten 2026-09-07: an **SRP/SCH measurement on per-token routing traces**, not "a cacheable Zipfian hot set" — the 2026-07-17 artifact is a cumulative per-expert histogram with no time axis, so it cannot observe segment-level locality (`intake-1328#00`), and corpus-mixing alone collapses the signal (per-domain entropy 0.79–0.85 → 0.9453 mixed; Gini 0.62–0.71 → 0.3889; top-10% share 0.42–0.58 → 0.252, recomputed from released traces, `intake-1336#01`). And a positive signal is not by itself a reopen: trained routing locality is worth **+1.58% to +2.03% end-to-end on this host** — ReMoE's best simulated µMiss reductions (7.34% @C=6 / 9.41% @C=12) applied to the intake-1318 expert path (20.96 ms of a 99.1 ms token), perfect-hit ceiling +27% = 10.09 → 12.80 t/s on qwen4exp (`intake-1338#03`) — and that is an UPPER bound assuming a fill-bound expert path, which ours is not. A ρ=2 residency budget against 64 GB was costed 2026-09-07 and deprioritised until SCH(ρ) has a measured knee: Qwen3.6-35B-A3B 256×8 → 16 resident routed experts/layer = 6.25% of the routed pool (not 12.5%); Qwen3.8-Flash-Next 512×10 → 20 = 3.9%; plus the shared expert, resident by definition. `intake-1328#04`.

#### The shared-expert census: nothing in the Qwen fleet is architecturally favourable

The census that makes the offload/caching question OPEN rather than settled: all three Qwen MoE families carry a **gated shared expert** — Qwen3.6-35B-A3B (qwen35moe, 256/8 + 1, 40 blocks), Qwen3.8-Flash-Next (qwen4exp, 512/10 + 1, 48 blocks), Qwen3-Next-80B (qwen3next, 512/10 + 1) — metadata keys and tensor patterns recorded in `intake-1328#record`. Consequences: the shared expert is resident by definition and enters no ρ budget, and the offload/caching question is open because nothing in this fleet has been measured on the axis — NOT because the architecture is favourable. The tap closes the axis with a local number; its output wires into the belief kernel on the write side (SC66).

#### Source References (2026-09-08, routing tap)

- [`moe-routing-tap-and-locality-measurement.md`](../handoffs/active/cpu-decode-roofline-program.md#track-moe-routing-tap-and-locality-measurement) — RT-1..RT-4 with the four port adjustments, the EOR rider, the chance baselines, the stride hazard, and the open questions.
- [`mi210-big-model-and-acceleration-roadmap.md`](../handoffs/completed/mi210-serving-program.md#track-mi210-big-model-and-acceleration-roadmap) — the rewritten reopen trigger, the ρ=2 budget, the OD-A evidence rider (FreeToken vs KTransformers), and the intake-1318/1328/1336/1338 dispositions.
- [`qwen38-flash-next-fp8-evaluation.md`](../handoffs/completed/qwen38-flash-next-fp8-evaluation.md) — the qwen4exp census half (`intake-1328#record`, `intake-1328#03`).

### Compiled Update — 2026-09-07: llama.cpp has NO expert cache, and closed-form CPU/GPU miss-splitting is worth zero latency

**Confidence: `verified` / `design_prior`** — the absence facts are exact greps of two named trees at exact commits (`verified`); the `T*(q*) = mS/B_H` latency-neutrality identity is a closed-form result, unmeasured on this host (`design_prior`). Both entries are **source-class inoculations**: they exist so the same derivation is not repeated on every MoE-offload paper that arrives.

#### There is no expert cache in llama.cpp — so a "llama.cpp expert-cache hit rate" is a page-cache measurement

Zero occurrences of `expert_cache` or "expert cache" in production-consolidated-v9 `@0db32c06e` across `src/`, `common/`, `ggml/src/` and `tools/`, and zero in upstream b8185's `common/arg.cpp`. The two flags that look like the feature are not it: `-cmoe` / `-ncmoe` (`common/arg.cpp:2530-2545`) are **load-time `tensor_buft_overrides`** — they decide, once, which expert tensors are placed on which backend. There is no capacity, no admission, no eviction, and nothing that can hit or miss at run time.

The consequence generalises to a whole class of papers. **Any paper reporting a "llama.cpp expert-cache hit rate", or an mmap-based MoE offload speedup, is measuring the Linux page cache at 4 KB granularity** — and only on a machine where the model does not fit in RAM. It is never a per-layer expert cache of capacity C, so its hit rate is not a routing-locality measurement and does not transfer to a host where the model is resident. Named consumers already in this wave's reference lists: **MoE-Infinity, HOBBIT, ProMoE, fMoE, FreeToken**. Read any of their llama.cpp baselines as a page-cache result before reading them as a routing result.

Pair this with the existing `-ncmoe` sweep at the 2026-08-14 section below — that is the same fact measured from our own side: pushing expert layers to CPU declines monotonically with N, because the placement is static and there is nothing adaptive to win. `intake-1338#00`, `intake-1338#04`.

#### `T*(q*) = mS/B_H` — a closed-form miss-split is worth zero latency by construction

The identity is general over **all** closed-form CPU/GPU miss-splitting schemes, not one paper's: any scheme that balances two concurrent branches under a linear residual-bandwidth model is worth **zero latency** versus simply running everything on the faster-per-byte branch. The optimum equalises the two branch times, and at that point the total is exactly what the fast branch alone would have taken — the split moves work, not time. **Its only payoff is whatever residency the slower branch leaves behind**, i.e. the freed capacity, which must then be valued on its own.

This is the cheapest available inoculation against **Fiddler, HybriMoE, SMoE and FluxMoE** — none of them ingested, and none of them needing to be, unless a paper's claim rests on something other than the split itself. When one of them reports a speedup, the question is not "is the arithmetic right" but "what is the non-split difference" — a different quantisation, a different residency set, a prefetch that changes the bandwidth model's linearity. `intake-1318#00`.

#### Cross-reference: reading MoE routing state wrongly manufactures a plausible negative

Both items above are about *not being fooled by someone else's measurement*. The mirror-image hazard on our own side — a flat read of a strided router tensor, whose tell-tale signature is **every expert appearing exactly k times with sub-chance reuse** — is recorded with its fix and its in-tree anchors in [`handoffs/active/cpu-decode-roofline-program.md`](../handoffs/active/cpu-decode-roofline-program.md#track-moe-routing-tap-and-locality-measurement) § stride hazard. Same failure family: MoE routing/expert state read wrongly yields a negative that looks entirely plausible.

### Compiled Update — 2026-08-16: the MoE decode kernel is a DIFFERENT kernel from the one synthetic probes measure — and on gfx90a that difference is 2 waves/SIMD

**Confidence: observation / `design_prior`** — the register figures are static reads of the shipped code object (exact, model-independent); the throughput figures are non-governed single captures. None of this is an AutoKernel `evaluation_event`.

#### `mul_mat_vec_q<_,1,true,false>` is the production MoE decode instantiation, and the template arguments decide the occupancy

llama.cpp's batch-1 quantized GEMV has four instantiations of the same source. MoE decode goes through the `mm_ids` variant (`<TYPE,1,true,false>`); a synthetic single-op smoke goes through `<TYPE,1,false,false>`. On gfx90a they are **not the same kernel**, and for IQ2_XXS they differ by exactly the boundary that matters:

| variant | VGPR | waves/SIMD | LDS | spill |
|---|---:|---:|---:|---:|
| `<IQ2_XXS,1,false,false>` (synthetic op path) | 63 | **8 — max** | 256 B | 0 |
| `<IQ2_XXS,1,true,false>` (**production MoE decode**) | 78 | **6** | 512 B | 0 |
| `<IQ2_XXS,1,false,true>` | 125 | 4 | 512 B | 0 |
| `<IQ2_XXS,1,true,true>` | 90 | 5 | 1024 B | 0 |

This **corrected an earlier reading in this project**: "IQ2_XXS MMVQ is not occupancy-limited" was concluded from the synthetic smoke's 8 waves. Production MoE decode runs at **6 of 8 waves, 75% of max**, with zero register spill in both. The generalisable rule: **a synthetic op capture is a different kernel from the production one until the template arguments are compared.**

**But the MoE indirection itself is not the cost.** On the identical `<_,1,true,false>` wrapper, Q8_0 fits in **25 VGPR**. The 78 is IQ2_XXS's own dequant state machine, not the `mm_ids` gather — so an "MoE overhead" framing of the low-bit deficit is wrong. What the MoE wrapper does is *select* the expensive instantiation. Full per-quant table and the mechanism (sign unpacking, not the codebook gather) are on [Hardware Optimization](hardware-optimization.md); the throughput consequence across the quant ladder is on [Quantization](quantization.md).

#### Attribution on the real 122B UD-IQ2_M, and a governed-runner defect it exposed

Two captures on the production `Qwen3.5-122B-A10B UD-IQ2_M`, clean frozen-v9 `0db32c06e` (build 10125), residency proven during (VRAM 57→58%, GPU 99–100%):

- **Prefill (governed, receipt `passed`)** — 25,888 dispatches, 5,586 ms kernel time, 732.8 t/s. Top kernels: `mul_mat_q<IQ2_XXS,64,false>` **40.01%** (752 dispatches, the MMQ batched path), `mul_mat_q<IQ3_XXS,…>` 18.85%, `gated_delta_net_cuda<128,…>` 11.04%, rocBLAS/Tensile MFMA `Cijk_…MT64x32x64_MI16x16x16x1` 8.85%.
- **Decode (NON-governed, no receipt, no durable identity)** — 245,246 dispatches, 3,158 ms, 39.40 t/s. `mul_mat_vec_q<IQ2_XXS,1,true,false>` is **16.42%** of decode kernel time across **6,063 dispatches at a 85.60 µs median**; IQ3_XXS 15.40%, Q5_K 13.52%, Q6_K 6.32%, `quantize_q8_1` 6.31%.

**The defect the pair exposed matters more than either number**: the governed attribution runner hardcodes `-n 0` in `bench_command()` (line 69), so **every governed rocprof-v1 attribution to date is prefill-only** — including the K28 attribution the path was validated on. A batch-1 decode question cannot be answered through it as written; the decode figures above therefore come from a non-governed companion run and carry no durable identity.

**The timing distribution is the most informative part**: per-dispatch duration is median 85,601 ns, min 83,520, max 88,801 — a **6% spread across 6,063 dispatches** at a single grid size. That is the signature of a throughput-limited kernel at a hard resource ceiling, not one with variable stalls.

A bandwidth figure exists but **rests on a stated assumption, not a measurement**: at 39.40 t/s with ~10B active params of a 124.6B-param model at 2.7 bpw, per-token active-weight traffic is ~3.4 GB → ~133 GB/s against the 1638 GB/s datasheet peak, **~8%**, consistent with the ~10.3% figure carried elsewhere. The assumption is the active-expert byte count; it is not derived from the trace and should be confirmed before it gates anything.

#### What this changes for low-bit MoE serving

MoE-IQ2 remains our worst roofline rung by roughly 2× (10.3% of spec / 11.8% of achievable bandwidth). Three consequences:

- **Routed-expert low-bit quantization is a CAPACITY play whose decode cost is now attributable.** The asymmetric-MoE recipes recorded on [Quantization](quantization.md) (routed experts at IQ2/IQ3, shared experts and attention held at Q8_0/Q5_K/Q6_K) buy HBM footprint. On this device, below the 64-VGPR boundary they do **not** buy decode speed — a single-model dense ladder measured decode getting *absolutely slower* as the format shrank past IQ4_XS. Direction agrees between the 8B dense ladder and this 122B MoE attribution; **magnitude does not transfer** — one model, non-governed, n=1.
- **The `v_perm_b32` sign-expansion lever is an occupancy lever with a hard threshold.** IQ2_XXS is 14 registers over 64. A reduction landing at 70 buys nothing, and spill is 0 everywhere so there is no slack — any attempt must report `vgpr_spill_count` beside occupancy or it is not evidence.
- **The exposure is LATENT, not absent.** No IQ-format role is GPU-resident today (since the 2026-07-31 cutover the resident architect is the 27B and the 122B is retained as a CPU critic), so the 6-vs-8-wave loss costs the live stack nothing right now. It flips the day any `IQ1_*`/`IQ2_*`/`IQ3_*`/`IQ4_*` GGUF becomes resident on ROCm0 in a serving role. Do not record this as "not a problem" in the meantime — that is how a latent exposure gets closed by mistake. The existing 122B IQ2 residency ladder numbers (43.7 t/s single / 148.7 agg@B32, PPL 5.02) stand as measured, but they were taken **with** this occupancy tax already priced in.

#### Source References (2026-08-16)

- [`artifacts/gpu-aux-baselines/a10_iq2_decode_attribution_20260812.md`](../artifacts/gpu-aux-baselines/a10_iq2_decode_attribution_20260812.md) — both 122B captures, the four-variant occupancy correction, the `-n 0` governed-runner defect, and the timing distribution.
- [`artifacts/gpu-aux-baselines/a10_iq2_vgpr_lever_20260812.md`](../artifacts/gpu-aux-baselines/a10_iq2_vgpr_lever_20260812.md) — the four IQ2_XXS instantiations, the Q8_0-on-the-same-wrapper control at 25 VGPR, and the zero-spill constraint.
- [`artifacts/gpu-aux-baselines/a10_quant_ladder_occupancy_knee_20260816.md`](../artifacts/gpu-aux-baselines/a10_quant_ladder_occupancy_knee_20260816.md) — the dense-model ladder whose direction the MoE attribution agrees with, and its caveat list.
- [`mi210-q8-dequant-gemv-roofline.md`](../handoffs/active/rocm-kernel-authoring.md#track-mi210-q8-dequant-gemv-roofline) — the MoE-IQ2 10.3%/11.8% rung, the latent-exposure tripwire, and the open kill-criterion probe on whether ~10% is an architectural floor.

### Compiled Update — 2026-08-14: full sub-4-bit residency beats partial expert offload on the 122B, and the CPU-MoE tail is the whole cost

**Confidence: observation** — frozen v9 `0db32c06e` / build `10125`, `llama-bench` on an idle MI210, single runs. **No P-GPU-1, so neither result is decision-gating**; the 12.19 t/s CPU comparison point is itself an observation.

#### The `-ncmoe` sweep: decode falls monotonically with every layer of experts pushed to CPU

`Qwen3.5-122B-A10B-UD-Q4_K_M` (72.88 GiB, does not fit 64 GB HBM) at `-ngl 99 -ncmoe N`, keeping attention, shared experts and hot layers in HBM while N layers' routed experts run on CPU:

| `-ncmoe N` | decode tg128 (t/s) | prefill pp512 (t/s) |
|---:|---:|---:|
| 8 | **35.63 ± 0.75** (2.92× vs 12.19) | **555.43 ± 6.01** |
| 16 | 25.18 | 395.81 |
| 24 | 19.28 | 315.89 |
| 32 | not captured (script exited) | 265.80 |

Op coverage was HIP-clean — no fallback warnings. **The monotone decline in N is the finding**: every additional layer of CPU-resident experts costs throughput proportionally, which identifies the **CPU-MoE tail** as the cost rather than any GPU-side inefficiency. A hybrid MoE placement is a capacity compromise that you pay for linearly.

#### And full IQ2 residency beats the best hybrid config outright

`Qwen3.5-122B-A10B-UD-IQ2_M` is **37.59 GiB — it fits entirely** — so at `-ngl 999` with no `-ncmoe` at all: **decode 44.35 ± 0.54 t/s (3.64× the CPU observation), prefill 735.08 ± 0.99 t/s**. That is **+24.5% decode and +32.4% prefill over Q4_K_M at `-ncmoe 8`**, and the mechanism is simply that full residency eliminates the CPU tail rather than shrinking it.

**The consequence for large-MoE serving is a preference order, not a throughput number**: if a sub-4-bit quantization gets the whole model into HBM, that beats a higher-precision quant with partial expert offload — on speed. **The open question is quality, and it is the only open question.** IQ2 vs Q4_K_M precision on this model has never been gated for the architect role, and the speed result creates exactly the pressure to skip that gate. Do not adopt on these numbers alone; see [Quantization](quantization.md) for why a low-bit rung's throughput ranking says nothing about its usability, and note that the same page's occupancy finding means sub-4-bit is **not** monotonically faster as it shrinks — IQ2 wins here because it *fits*, not because it is small.

#### Source References (2026-08-14)

- [fable5 window-2 findings-02 — heterogeneous GPU](../handoffs/completed/mi210-serving-program.md#track-fable5-window2-findings-02-heterogeneous-gpu) §5 — the M2 `-ncmoe` sweep, the M2b full-IQ2-residency comparison, and the explicit "quality, not speed" open question.
- [fable5 window-2 findings-05c — lever × category matrix](../handoffs/completed/mi210-serving-program.md#track-fable5-window2-findings-05c-mi210-lever-category-matrix) — the L15 sub-4-bit lever this confirms, and the MoE-category framing it sits in.
- [`mi210-q8-dequant-gemv-roofline.md`](../handoffs/active/rocm-kernel-authoring.md#track-mi210-q8-dequant-gemv-roofline) — the MoE-IQ2 roofline rung the residency argument runs against.

### Compiled Update — 2026-08-12: the expert-count fork patch is unnecessary — stock v9 already does it, and does it cheaper

**Confidence: verified** for the equivalence argument and the code archaeology; **stale** for the throughput numbers, which are v4/v5-era and have not been re-run on v9.

#### `--moe-n-expert` resolves to DROP, via an equivalence rather than a measurement

The fork's `--moe-n-expert` hard-mask commit (`86901388a`) was held for review as a capability the production kernel might be missing. It is not missing. Stock v9 provides it natively through `--override-kv <arch>.expert_used_count=int:N`, and the two are **numerically identical**: `ggml_argsort_top_k` sorts descending, so taking the top-N of a top-M selection is the same set either way. The fork version is strictly worse on cost — it pays extra `ggml_cont` copies per layer.

This is the second fork patch this week to resolve to DROP for a reason other than "already merged" (see [KV Cache](kv-cache.md) for the SWA one, which resolves to DROP because it *removes* a check). The pattern worth carrying: **before porting a fork's flag, ask what the stock kernel's generic override mechanism already reaches** — a config-level equivalent is cheaper than a code-level one and does not need re-validating at every promotion.

#### The expert-pruning throughput numbers are v4/v5-era and need re-running

The measurements that motivated the flag are retained but must be read with their era attached — **none has been re-run on v9**: Qwen3-Coder-480B-A35B 2.5 → 3.7 t/s (+48%), GLM-4.6-355B-A32B 2.2 → 3.0 (+36%), Qwen3-Coder-30B-A3B 26.6 → 33.6 (+26%), Qwen3-VL-30B-A3B 32.2 → 38.9 (+21%). The quality reading alongside them is the operative constraint and is coarse by design: **excellent at 50% of experts, degraded at 25%, gibberish at 12.5%**. That places the usable band well above the point where the speedups get interesting, which is consistent with the near-uniform GLM-5.2 routing skew recorded in the pass below.

#### A roadmap-vs-deployment drift correction

A roadmap line describing the 122B UD-IQ2_M as "measured viable, fully GPU-resident" is true as a *viability measurement* and **false as a description of the deployed stack**: since the 2026-07-31 cutover the GPU-resident architect is the 27B, and the 122B is retained as a CPU critic. The correction was routed to the owning document rather than self-edited. Read any large-MoE residency claim against the live lineup, not against the probe that established feasibility.

#### Source References (2026-08-12)

- [`llamacpp-v6-consolidation.md`](../handoffs/archived/llamacpp-v6-consolidation.md) — the `--moe-n-expert` DROP verdict, the `--override-kv` equivalence, and the retained era-stamped throughput table.
- [`large-moe-expert-parallelism.md`](../handoffs/active/cpu-decode-roofline-program.md#track-large-moe-expert-parallelism) — the CPU15 expert-parallelism disposition this sits inside.
- [`progress/2026-08/2026-08-12.md`](../progress/2026-08/2026-08-12.md) — the argsort equivalence derivation and the AXA-1 roadmap-drift correction.

### Compiled Update — 2026-07-20

New evidence pins down the MoE reasoning-vs-knowledge law and settles the offload/REAP viability gate for GLM-5.2 with a measured routing-skew profile. Confidence: `external` for the sparsity literature, `verified` for the routing-skew measurement, `observation` for all MI210 residency throughput.

#### Key Findings (2026-07-20)

- **Reasoning ∝ ACTIVE FLOPs; knowledge/memorization ∝ TOTAL params; reasoning is non-monotonic in sparsity** (intake-859 `2508.18672`, cred 5). Denser overtakes once active-param counts grow; raising total experts at fixed top-k degrades reasoning while raising top-k mitigates it; neither test-time compute nor GRPO rescues over-sparsity — it is architectural. This makes a **large-total / moderate-active MoE (122B-A10B)** the literature-default architect (active⇒reasoning, total⇒knowledge) and the 35B-A3B (3B active) the reasoning floor; on a bandwidth-bound CPU, an MoE reaching dense-level quality at ~1/10 active FLOPs is exactly why MoE wins. A mid-size MoE can Pareto-dominate a larger one at 1/3 the memory (Gemma-4-E4B ≈ Gemma-4-26B-A4B — intake-862 `2604.07035`, cred 2). ([architect-model-selection-2026-07-20](../docs/reference/architect-model-selection-2026-07-20.md))
- **The expert-routing-skew profile (the cheap gate for offload/REAP) came back near-uniform on GLM-5.2.** Production-representative run: 19.1M selections, **global `top_32=15.19%`, entropy 0.9987, Gini 0.066**, with only weak layer-local skew (median layer `top_32=39.19%`; all 256 experts used every layer). → generic GLM hot-expert GPU residency / REAP is **NOT justified** by current workload evidence (near-uniform ⇒ PCIe-streaming-latency-bound if attempted); reopen only with a narrower role-specific corpus. REAP and offload are the *same* skew analysis, different action (permanently prune cold experts vs stream them). ([mi210-big-model-and-acceleration-roadmap](../handoffs/completed/mi210-serving-program.md#track-mi210-big-model-and-acceleration-roadmap))
- **IQ2 big-MoE GPU residency ladder is two-for-two viable** (observation-grade): 122B UD-IQ2_M = 43.7 t/s single / 148.7 agg@B32 (2.2× / ~8–9× over ~20 t/s CPU-Q4, PPL 5.02); Qwen3-Next-80B-A3B i1-IQ2_M = ~55.8 single / 265 agg@B32, and because it is a GDN-hybrid with O(1) KV, 32K context fits comfortably and it is compute-bound at B≈96–128. IQ2 residency **caps at ~122B**; GLM-5.2 (~238 GB even at IQ2) never fits GPU-only → offload/REAP is the only GLM path. AirLLM-style per-token weight streaming is the anti-pattern (PCIe 7–14× slower than DDR5); the HBM win exists only when weights *reside* in HBM. ([mi210-big-model-and-acceleration-roadmap](../handoffs/completed/mi210-serving-program.md#track-mi210-big-model-and-acceleration-roadmap))
  - **Re-measured 2026-08-14 on frozen v9 (`0db32c06e`/`10125`): 44.35 ± 0.54 t/s single, prefill 735.08 ± 0.99, file size 37.59 GiB** — consistent with the 43.7 above, so the ladder reproduces across eras. **Do not reconcile these against the 39.40 / 37.06 t/s figures reported elsewhere**: those are decode runs taken *under a profiler* (`rocprof` attribution captures), which is a different instrument and a different number by construction. Quote the `llama-bench` figure for throughput and the profiled figure only for share attribution.
- **The slot-fabric residency model treats GPU MoE residency as a slot operation.** VRAM (64 GB) is the only scarce resource; CPU+RAM dual-residency is free (1.1 TB), so every teleport-eligible model stays hot in RAM permanently. A realistic 2-resident set is one big GDN (122B-IQ2 ~40 GB) + one small (35B-A3B IQ4) ≈ 58 GB — two big IQ2 don't co-fit. A Layer-2 residency actuator is the only VRAM-touching op (allowlist + N-dwell hysteresis + kill-switch), and every GPU MoE has a designated CPU fallback (GPU accelerates, CPU guarantees). ([heterogeneous-slot-fabric-residency](../handoffs/active/kv-cache-program.md#track-heterogeneous-slot-fabric-residency))

#### Open Questions (2026-07-20)

- Does a narrower *role-specific* corpus reveal a cacheable GLM hot-expert set that the production-representative profile averaged away?
- The GLM-5.2 endgame (expert-offload / REAP + IQ2-resident-experts + offload-cold-tail) remains operator-gated and unbuilt.
- Does dynamic IQ2 preserve the 122B-A10B's *reasoning* (not just knowledge)? The architect bench decides, and it re-gates the whole IQ2-residency-for-the-architect program.

#### Source References (2026-07-20)

- [architect-model-selection-2026-07-20.md](../docs/reference/architect-model-selection-2026-07-20.md) — reasoning∝active / knowledge∝total MoE law + ranking implication.
- [mi210-big-model-and-acceleration-roadmap.md](../handoffs/completed/mi210-serving-program.md#track-mi210-big-model-and-acceleration-roadmap) — GLM routing-skew result, IQ2 residency ladder, AirLLM anti-pattern.
- [heterogeneous-slot-fabric-residency.md](../handoffs/active/kv-cache-program.md#track-heterogeneous-slot-fabric-residency) — GPU MoE residency as a slot operation + CPU-fallback guarantee.
- [gpu-acceleration-path.md](../handoffs/completed/mi210-serving-program.md#track-gpu-acceleration-path) — CPU+GPU hybrid MoE expert-offload (`-ot exps=CPU` / `--n-cpu-moe`) machinery.
- intake-859 `2508.18672` (cred 5), intake-862 `2604.07035` (cred 2) — MoE sparsity/reasoning + deployment-aware Pareto-dominance.

### Compiled Update — 2026-09-26: OD-A Decided — KTransformers Runtime Declined for Now, MI210 Port Question Open

**Confidence: verified** for the source-level premises (dive-verified at kvcache-ai/ktransformers@c40722bf and sgl-project/sglang@c73f7077); building and running on Zen 5 or gfx90a is **untested**.

The OD-A decision package rests on three corrected premises:
- **The CPU half is source-portable to Zen 5.** kt-kernel's BF16/FP8/RAWINT4 AVX-512 backends and its GGUF path compile without AMX (the floor is AVX512F+BW). They sit behind AMX-named classes, which is why an earlier census missed them. This overturns the earlier "no AVX-512-native MoE operator family" finding (intake-1809#01; intake-923#record).
- **The paper's CPU prefill gain depends on AMX; its decode gain does not.** A Zen 5 CPU half would help decode and capacity, not long prefill (intake-1808#01). Expert Deferral is decode-only and batch-1 (intake-1808#04).
- **The GPU half has no gfx90a route through upstream SGLang.** Upstream's KT wrapper is API-broken against every kt-kernel ≥ v0.5.1 (intake-1818#2). Its documented ROCm build refuses any arch other than gfx942, gfx950 and gfx1250 (intake-1818#3).

Given the third premise, the recommendation changed from B (a build-only check first) to A (decline the runtime).

**The operator's ruling (OP-61)** takes option A's decline but does not close the port question: the runtime is declined for now, and the port investigation stays OPEN. In the operator's words: "If it works on nvidia hardware there must be an easy way to get it working on the mi210". The upstream-SGLang finding does not settle kt-kernel's own ROCm/HIP path, or a hipify / ROCm 6.2 port of the fork's GPU half. Two tasks cover them:
- **F7** is a bounded, source-only read. It classifies each of three questions as works-as-is, flag/config, hipify-mechanical, needs-port or blocked, with file:line, and gives an effort estimate per route in engineer-days.
- **F6** is the build-only check. It runs only if F7 names a build as the next step, and only in an isolated experimental checkout.

The second MI210 (~Oct 2026) is the test bed for anything beyond a build. Expert Deferral stays a technique behind F1.

The only third-party numbers for KT on EPYC compare different precisions and different lengths, so they are not a like-for-like verdict (intake-1810#05).

#### Source References
- [Fable5 window-2 findings 02 — OD-A rider](../handoffs/completed/mi210-serving-program.md#track-fable5-window2-findings-02-heterogeneous-gpu) — R-A10 (corrected premises, options, the operator decision), F7 and F6.
- [Orchestration prior-art Stage-3 plan](../docs/research-intake/orch-prior-art-stage3-plan-20260926.md) — P3-4 and the P3-OD-A-ROCm fill.
- [2026-09-26 orch-design progress](../progress/2026-09/2026-09-26-orch-design.md) — the OD-A outcome.

### Compiled Update — 2026-10-06 (evening): the cafe-llama CUDA MoE expert cache is unbuilt on HIP and unmeasured for skew

**Confidence: source-read only (cafe-llama.cpp `0ae77ef49`, intake-1925 dive); nothing built or run.** The fork's hook-based MoE expert cache registers for HIP in source although its document says CUDA only; six CUDA symbols have no HIP mapping; the only comparable number is +18.3% on a single GPU on an unstated host, and no expert-skew statistic is published. It is therefore a conditional rebuild (CAFE-7, trigger: measured routing skew of at least 60%, RT-5) rather than a candidate, and `moe-direct` CPU-fraction knobs are a hypothesis with no data (CAFE-8, only after CAFE-7). MoE-Spec expert budgeting was declined (lossy, GPU trees, ceiling already in-house).

Sources: [Oct 6 workspace-ec progress](../progress/2026-10/2026-10-06-workspace-ec.md), [MI210 roadmap handoff](../handoffs/completed/mi210-serving-program.md#track-mi210-big-model-and-acceleration-roadmap), [MoE routing tap handoff](../handoffs/active/cpu-decode-roofline-program.md#track-moe-routing-tap-and-locality-measurement), [speculative-decoding wiki update](speculative-decoding.md).

### Compiled Update — 2026-10-24 (wrap-up sweep 9, delta over 2026-10-23)

- **Routing tap ported and captured on two production MoE models.** `llama-moe-trace` on v10 (`42a0514db`): Qwen3.8-Flash-Next (48 layers, 512 experts, top-10) gave 794,623 token rows over 3 workloads. Adjacent-token reuse IR_t is 0.359/0.389/0.329 (code/prose/reasoning), 16.8-19.9x the 1.95% chance. Frontdoor Qwen3.6-35B-A3B (40 layers, 256 experts, top-8) was traced as RT-9.
- **Static hot-set premise is weak, so CAFE-7 does not trigger.** Top-10% expert share on the frontdoor is 0.503/0.419/0.463 prefill and 0.470/0.410/0.461 decode, 0 of 40 layers at the 0.60 gate (uniform 0.104). Flash-Next is 0.576/0.464/0.477 prefill and 0.604/0.475/0.481 decode (18 of 48 layers at 0.60 on code prefill); gate not met on either. DS41 is not covered (RT-10 needs a tap hook for the hash-routed layers).
- **Hot sets are workload-specific.** Cross-workload top-10% Jaccard is 0.02-0.08 (Flash-Next) and 0.028-0.134 (frontdoor) versus 0.054 random; a ranking learned on one workload scores h(53) of 0.049-0.163 on another (Flash-Next), near chance. Stationarity within a workload is high (frontdoor consecutive-block Jaccard 0.64 vs 0.115 random).
- **Reuse within a window is substantial.** Per-layer LRU hit rate on Flash-Next at k = 32/64/128/256 is 0.47-0.52 / 0.62-0.68 / 0.80-0.88 / 0.92-0.97; frontdoor 0.55-0.67 / 0.75-0.81 / 0.92-0.94 / 0.96-0.99. Co-activation exceeds independence by 0.47-0.51 of pair mass.
- **Static placement barely beats the null.** Rule value 1.65 / best realizable arm: at 4 NUMA bins T=1 is about 1.0 (frontdoor 0.99-1.02, contiguous 1.768 vs null 1.772 on Flash-Next), T=3 1.13-1.22, prefill 1.50-1.56; at 12 CCD bins T=1 is 0.54-0.63, T=3 0.67-0.79. Cross-domain calibration loses most of the gain (4 bins T=1 0.96-0.98). DeepInfer is a re-implementation, to be diffed against `policy.py` (RT-6.2).
- **Load-balance rider:** Flash-Next prefill MaxVio 19.2/15.9/12.9 (null 0.04); per 512-token chunk 41-48% of experts are inactive; MinVio is about 1.0 and carries no signal at this expert count.
- **DS41 1017 baseline plus MUL_MAT_ID microbench prepared (DS41-W5d), not armed.** Tests whether the MXFP4 CPU_REPACK path loses to the Q4_K iqk path by more than 3.0% at pp512 expert shapes (384 experts, 6 used); held behind the operator's DS41-1017 hold.

Sources: [MoE routing tap and locality](../handoffs/active/cpu-decode-roofline-program.md#track-moe-routing-tap-and-locality-measurement), [DS41 evaluation](../handoffs/active/deepseek-v41-flash-evaluation.md).

### Compiled Update — 2026-10-27 (operator wiki sweep, workspace-58)

**Confidence: verified** (microbench ratio, uncalibrated).

- **DS41-W5d: the served MXFP4 CPU_REPACK MUL_MAT_ID is 1.783x slower per layer than Q4_K iqk MMID at N=512** (95% CI 1.778-1.789; >1 in 6/6 rounds against a 1.03 bar), so the PREMISE_STANDS. N=1024 gives 1.785, N=4096 gives 4.07, and the native MXFP4 arm gives 2.448x. MMID is about 50.6% of the pp512 wall, with an S5 ceiling of about 22.2%. The absolute 1017 baseline (pp512 103.55 t/s; tg128 15.22 t/s) is INVALID_NOISY, so no baseline is quotable until W5d.1 re-runs it quietly. ([deepseek-v41-flash-evaluation](../handoffs/active/deepseek-v41-flash-evaluation.md); [2026-10-27 harvest](../progress/2026-10/2026-10-27-workspace-58.md); `/mnt/raid0/llm/tmp/ds41-1017-baseline-mmid-20261023/out/RESULT.json`)
- **Q38FN C-L3 arm P/P2 (expert gate/up IQ3_S -> IQ4_XS, everything else at its UD type): PPL GO, speed FAIL, no ship.** See [quantization](quantization.md). ([iqk-iquant-enablement](../handoffs/active/quantization-and-low-bit.md#track-iqk-iquant-enablement); [arm-P2 recipe](../docs/reference/agent-config/recipes/q38fn-armP2-20261024/PREDECLARED.md))

Sources: [deepseek-v41-flash-evaluation](../handoffs/active/deepseek-v41-flash-evaluation.md), [iqk-iquant-enablement](../handoffs/active/quantization-and-low-bit.md#track-iqk-iquant-enablement), [arm-P2 recipe](../docs/reference/agent-config/recipes/q38fn-armP2-20261024/PREDECLARED.md), [2026-10-27 harvest](../progress/2026-10/2026-10-27-workspace-58.md)

### Compiled Update — 2026-10-31 (operator wiki sweep, workspace-58)

**Confidence: verified** for filed decision and native correctness counts; no MoE speed result; no throughput claim.

- **DS41 serving weights stay antirez MXFP4 experts.** The unsloth V3.1 files share the same native MXFP4 routed experts (40/40 layers) but lower-precision dense tensors; only a Route A port (~300-450 LOC) or Route B converter (~200-300 LOC) could load them, and upstream deepseek41 prefix-reuse corruption is untested on our port. Revisit triggers are recorded for DS41 low-bit serving and port gates. ([source](../handoffs/active/deepseek-v41-flash-evaluation.md))
- **C6 MUL_MAT_ID: 815/815 OK on CPU and GPU cohorts.** On candidate 729599d69 CPU (IQK ACTIVE) and in the C5/C6 GPU property cohorts, MUL_MAT_ID rows were 815 OK; this is a source-gate correctness count, not a performance or MoE-throughput result. ([source](../progress/2026-10/2026-10-31-codex3-c6-r3-correctness.md))
- **IQK flash attention on DS41 changes logits slightly.** Step-0 logits differ at all 129,280 positions (max 0.4093) with 19/20 top-token overlap; forced-step flips were 2/65 on the open-ended prompt and 0/65 on the others. Fold remains unauthorized. ([source](../progress/2026-10/2026-10-28-inf12-lb49-ready.md))

Sources: [deepseek-v41-flash-evaluation](../handoffs/active/deepseek-v41-flash-evaluation.md) · [C6 CPU ops R3](../progress/2026-10/2026-10-31-codex3-c6-r3-correctness.md) · [LB4.9 FU06](../progress/2026-10/2026-10-31-codex-ni-lb49-fu06-closeout.md)

### Compiled Update — 2026-11-01 (intake dive digest backfill, batch b, workspace-58)

**Confidence: verified** — 8 dive-verified intake entries whose Stage-2 results lived only as fields in `research/intake_index.yaml`. Each bullet cites the entry in `#record` form; the full claims, anchors and corrections are in the run digest linked per heading.


#### Run 2026-10-20, IDs 2116–2190 — [digest](../research/deep-dives/intake-digests/2026-10-20-ids-2116-2190.md)

- intake-2123#record (DeepGEMM): Citable as a design reference for the Mega MoE dataflow (interleaved gate/up layout, in-epilogue SwiGLU with the topk weight folded before the down projection, static-shape masked grouping). Verdict adopt_patterns, integrated; linked to autokernel-champion-aggregate.
- intake-2134#record (EPLB): Citable for the algorithm (greedy hottest-per-replica replication, LPT equal-cardinality packing, divisibility switch between hierarchical and global) and as the reference arm of RT-6, not for balance or speed numbers. Verdict worth_investigating, integrated; linked to moe-routing-tap-and-locality-measurement.
- intake-2135#record (DeepEP): Citable for how EngramBuffer stores and fetches rows: GPU-initiated one-sided gets from a NIC-registered HBM or host-NUMA shard, one launch for all layers, per-layer wait hook, intra-forward overlap only. Verdict adopt_patterns, disposition monitor.
- intake-2138#record (UltraEP): Citable for exact post-gating planning as the alternative to history-window planning (authors measured the window failing on non-stationary prefill and training load) and the quota-driven threshold-search algorithm. Verdict adopt_patterns, integrated; linked to moe-routing-tap-and-locality-measurement.
- intake-2139#record (MoonEP): Citable for design only: exact-load per-layer planning with a strict per-rank token capacity, owner-push prefetch of redundant experts into a layer-shared slot pool, MXFP4-capable. No speed, overhead or balance numbers are carried. Verdict adopt_patterns, integrated.
- intake-2140#record (ROCm MORI): AMD-side proof that EP dispatch/combine and KV transfer exist as open ROCm libraries, limited to MI300/MI355 plus RDMA-NIC class, and a UMBP host-tier recipe using hipHostRegister mapped pieces. Verdict adopt_patterns, disposition monitor; linked to kv-unified-stack-rollout.
- intake-2141#record (UltraEP repository): The planner is a single-block GPU kernel with no CPU build of the quota algorithm; host code is only an EPLB-style legacy greedy. MIT-licensed and readable, so RT-6a can port the oracle to numpy. Verdict adopt_patterns, integrated.
- intake-2142#record (LPLB): Citable for the min-max replica-edge LP formulation, the at-most-one-replica-per-expert constraint, the authors stated limitations, and a fixed-5-iteration on-device IPM costing about 100 us. No throughput claim is carried. Verdict adopt_patterns, integrated.

### Compiled Update — 2026-11-01 (intake dive digest backfill, batch d, workspace-58)

**Confidence: verified** — 1 dive-verified intake entries whose Stage-2 results lived only as fields in `research/intake_index.yaml`. Each bullet cites the entry in `#record` form; the full claims, anchors and corrections are in the run digest linked per heading.


#### Run 2026-10-31, IDs 2546–2602 — [digest](../research/deep-dives/intake-digests/2026-10-31-ids-2546-2602.md)

- intake-2551#record (Looped MoE scaling laws): confirms the filing and supplies the numbers stage 1 omitted; the paper says nothing on deployment efficiency or bandwidth, and no checkpoint or code was found. Citable for the scaling-law form and the sparsity-recurrence interaction. Integrated via cpu-decode-roofline-program.

### Compiled Update — 2026-11-01 (intake dive digest backfill, batch a+c+e, workspace-58)

**Confidence: verified** — 3 dive-verified intake entries whose Stage-2 results lived only as fields in `research/intake_index.yaml`. Each bullet cites the entry in `#record` form; the full claims, anchors and corrections are in the run digest linked per heading.


#### Run 2026-10-20, IDs 2191–2213 — [digest](../research/deep-dives/intake-digests/2026-10-20-ids-2191-2213.md)

- intake-2195#record (ID Balancing paper): Full text checked the relay numbers individually: the ">50%" and ">12%" Top-3 claims are confirmed, while "8.4 -> 7.8" and "89.6%" are abstract/figure-only and MinVio is a training average. Worth investigating; linked to the moe-routing-tap-and-locality-measurement handoff.

#### Run 2026-10-22, IDs 2386–2458 — [digest](../research/deep-dives/intake-digests/2026-10-22-ids-2386-2458.md)

- intake-2449#record (ik fused softmax+topk PR): the PR is not flash attention; it implements MoE-router fusion only, overturning the Stage-1 framing as part of ik CPU FA work. Verdict worth_investigating; linked to autokernel-all-devices-all-dimensions.md.

#### Run 2026-10-22, IDs 2461–2493 — [digest](../research/deep-dives/intake-digests/2026-10-22-ids-2461-2493.md)

- intake-2487#record (MxMoE mixed-precision MoE quantization): Accuracy headline uses r=1 (no hardware term) and the hardware term is RTX-4090 CUDA tile profiles; arXiv id resolved from the repo README. Adopt-patterns; monitor; handoff iqk-iquant-enablement.

### Compiled Update — 2026-11-23 (operator wiki sweep): A3B MoE decode levers, V5I limits and the CPU row cliff

- **V5I does not accelerate A3B routed experts.** On A3B (Qwen3.6-35B-A3B-MTP Q8_0, 256 experts, 8 used) V5I only takes dense Q8_0 matmuls; routed experts run MUL_MAT_ID (MMVQ at n <= 8, split16 at 9-16). With about 1 token per touched expert (U(3)=23, U(12)=83 experts), the op is bound by unique-expert bytes (about 134 MB per expert across 40 layers), so an MFMA MUL_MAT_ID is about 0% for decode. The headline 0.988 was acceptance noise and a 3-pair early stop (round cost ratio 0.996). The target for the MoE op is >= 1000 GB/s at n >= 4 (about 780 GB/s at n=3 today; 1.4-1.6 ms per round recoverable). Sources: `docs/design/v5i-a3b-0988-diagnosis-20261122.md`, `docs/design/mi210-served-kernel-bandwidth-census-20261122.md`.
- **GPU row-cliff fix and topk fast path.** SPLIT16 replicated on C18 (A3B-MTP np4 round ratio 0.8366 [0.8269, 0.8462], about 1.20x) and `GGML_HIP_TOPK_FAST` KEEP (A3B-MTP e2e 1.138, TOP_K op 1297 to 26 us); the MMVF CDNA cap flip (`GGML_HIP_MMVF_CDNA_MAX_NE11=8`, A3B D=4 +13.6% earlier) is a C19 default-ON candidate. Draft length: D2 beats D4 per round at np4/8/16 by roughly 10-14% but the D2 knob gain stays under +3% (DROP_MULTI). Sources: `handoffs/active/kernel-champion-and-promotion.md`, `handoffs/active/autokernel-loop.md`, `handoffs/active/rocm-kernel-authoring.md`.
- **CPU analogue.** The A3B CPU gap census shows MUL_MAT_ID at 27.6% of plain decode wall and 36.0% with MTP, with row-cost jumps above 2x at 1 to 2, 2 to 4 and 4 to 8 rows. For Q38FN CPU verify, MoE rows sharing an expert already read it once; the marginal row (about 12 ms, about 1.12 GB of distinct experts) is at about 85% of the byte floor, so a weight-once verify kernel is closed with no box. Sources: `handoffs/active/cpu-decode-roofline-program.md`, `docs/design/q38fn-cpu-verify-weight-reuse-20261122.md`.

#### Source References (2026-11-23, operator wiki sweep)
- [v5i-a3b-0988-diagnosis-20261122](../docs/design/v5i-a3b-0988-diagnosis-20261122.md)
- [mi210-served-kernel-bandwidth-census-20261122](../docs/design/mi210-served-kernel-bandwidth-census-20261122.md)
- [q38fn-cpu-verify-weight-reuse-20261122](../docs/design/q38fn-cpu-verify-weight-reuse-20261122.md)
- [kernel-champion-and-promotion](../handoffs/active/kernel-champion-and-promotion.md)
- [cpu-decode-roofline-program](../handoffs/active/cpu-decode-roofline-program.md)

### Compiled Update — 2026-11-24 (operator wiki sweep, autokernel slice): expert-cache evidence, A3B census and MMID closures

- **A3B MUL_MAT_ID bandwidth.** At n=3 the expert matmuls read about 3.08 GB (U(3) about 23 experts x 134 MB) at about 780 GB/s, 1.38 ms/step recoverable at 1.2 TB/s ([census](../docs/design/mi210-served-kernel-bandwidth-census-20261122.md)). A3B expert dedup (MMID dedup) was dropped, and the router chunk keep was folded into C20 (np4 MMVF_CHUNK=8 B/A 1.0817) ([progress](../progress/2026-11/2026-11-24-autokernel.md)).
- **mul_mat_id abort at large ubatch.** CUDA keeps 4 bytes of shared memory per token and asserts above smpbo/4 tokens (25344 on GB10); derived gfx90a ceiling 16384 tokens, unreachable from any configured recipe (max ubatch 2048). The fix would be a separate fold next to MMID-HELPER-N10 (intake-2868#record).
- **Offloaded-MoE evidence does not transfer to a DRAM-resident A3B.** SpecMoE's resident draft pool wins because the pool sits in a faster tier than the verify path; S2-MoE and CCAMoE are all offload-only, no CPU-resident speedup measured (intake-2895#record, intake-2896#record, intake-2876#record).
- **Device expert cache exists upstream.** llama.cpp PR 31233 (merged 2026-11-06) ranks eight LRU classes by a decaying CRF score (half-life 128 tokens); the author reports +6% decode (QFN) and +7% (GLM) vs SLRU with 8% fewer uploads, warm cache, HIP not checked. Relevant only if an MoE needs a device expert cache on the MI210 (intake-2865#record).

#### Source References (2026-11-24, operator wiki sweep, autokernel slice)
- [bandwidth census](../docs/design/mi210-served-kernel-bandwidth-census-20261122.md), [progress 2026-11-24](../progress/2026-11/2026-11-24-autokernel.md), [PR 32177 dive](../research/deep-dives/intake-ak-1124/intake-2868-pr32177.md)
- [SpecMoE dive](../research/deep-dives/intake-ak-1124/intake-2895-specmoe.md), [S2-MoE dive](../research/deep-dives/intake-ak-1124/intake-2896-s2moe.md), [stage 2b PR 31233](../research/deep-dives/intake-2863/stage2b-pr31233-and-atomicchat-card.md)

### Compiled Update — 2026-11-25 (operator wiki sweep, second pass): A3B CPU census, resident-expert drafter closed, MMID KLD
**Confidence: verified** (filed rows with RESULT.json paths; N10 is a KLD-rule FAIL read as noise floor by the box note)
- A3B CPU gap census (A3B-CPU-GAP-CENSUS, ANSWERED): in served CPU decode of Qwen3.6-35B-A3B Q8_0 MUL_MAT_ID is 27.6% of decode wall (plain) and 36.0% (MTP), with per-row cost jumping >2x at 1->2, 2->4 and 4->8 rows; src1 quantize is only 1.86%. Shares at 24 threads differ from 96t/48t because barrier/dispatch share grows with threads ([source](../handoffs/active/cpu-decode-roofline-program.md)).
- Resident-expert drafter idea CLOSED (CDR-RT9-COVER-1): same-domain held-out coverage at 12.5% residency, layer mean 0.44-0.55 (prefill code 0.553 / prose 0.473 / reasoning 0.520; decode 0.507 / 0.439 / 0.490), all below the 0.6 gate; top-10% share gate met in 0/40 layers; cross-domain coverage 0.11-0.19, code-vs-prose Jaccard 0.03-0.05. A static 12.5% resident set does not hold, so the second-GPU expert-subset drafter monitor does not fire ([source](../handoffs/active/cpu-decode-roofline-program.md)).
- C21 A3B GPU fold gate (`c21-fold-a3b-gpu-20261124-r2`) is INCONCLUSIVE: A3B-mtp np1 tok/s ratio over C18 0.9914 [0.9812, 1.0016] (unattributed), floor 0.9916; A3B np4-mtp CI 1.030-1.264 (NO_LOSS, likely gain; H15 mean 1.147) ([source](../handoffs/active/kernel-champion-and-promotion.md)).
- AK-MMID-N10 KLD row `ak-mmid-n10-kld-gpu-20261125` filed FAIL_KLD at the fixed 0.003 rule but N10 sits at the noise floor: C21 A/A KLD 0.004953 (A3B) vs N10 0.003215; Q38FN A/A 0.032079 vs N10 0.031323. The fold is blocked pending an A/A-relative KLD gate, not dropped ([source](../handoffs/active/kernel-champion-and-promotion.md)).

#### Source References (2026-11-25, operator wiki sweep, second pass)
- [cpu-decode-roofline-program](../handoffs/active/cpu-decode-roofline-program.md) — A3B-CPU-GAP-CENSUS, CDR-RT9 close
- [kernel-champion-and-promotion](../handoffs/active/kernel-champion-and-promotion.md) — C21 A3B gate, N10 KLD
- [autokernel-akx-program](../handoffs/active/autokernel-akx-program.md) — A3B GPU candidate priority context

### Compiled Update — 2026-12-06 (intake Dec 5 + Dec 6 dives): expert correction and residual offload, capacity facts
**Confidence: inferred.** Author-reported figures; the CPU top-r KLD probe is designed, not run. intake-3515 was read partially (kernel bodies and prefill code unread).
- **MoE Expert Correction (`intake-3515`) is a replacement, not a residual, and its decode-time corrections did not move answers.** The CPU top-r experts at Q4 replace the GPU's 2-bit contributions (`out = moe_out - sum(weighted coarse) + y`); the GPU still runs all 8 coarse experts, so no GPU work is saved. The hand-off is synchronous and spin-waited with a 150,000-poll budget (not a clock), and misses make output timing-dependent. Author-reported on Qwen3.5-35B-A3B (B580 12 GB): r=3 KL 0.0199, 60.7 tok/s; MMLU-Pro r=3 ties the coarse arm exactly (60/60 questions), so KL gains do not transfer to answers; on Qwen4-35B-A3B r=3 recovers only 36% of KL (0.128 to 0.082) at 50.1 tok/s vs 72 uncorrected. Relevance low for this hardware: Qwen3.6/Qwen4-35B-A3B Q8_0 already fits (Qwen4 peaks at 37.09 GiB VRAM with the PLE table on host), DS41F's IQ2 copy is about 130 GiB; only Q38FN's IQ2 copy (about 26.9 GiB plus a 4.99 GiB skeleton) fits. A 25 ms miss is 4.4x a 7.3 ms MI210 A3B token. ([w1b-moe-expert-correction](../research/deep-dives/intake-20261205-dec5/w1b-moe-expert-correction.md))
- **RapidMoE is additive and needs the whole low-bit base resident in VRAM.** `intake-3543`: gate/up residual `X W^H = X W^Q + X W^R` (1.75-bit base + 2.5-bit residual = 4.25 bit), CPU adds the residual for the top-r experts and runs the high-precision down_proj; no timeout exists (0 grep hits); sync costs about 20% of decode. Author-reported on 2xA800 + Xeon 6326: R1 decode bs1 21.8 vs KTransformers 8.0 tok/s, accuracy at parity with Q4_K_M (not BF16), single runs; the "3.5x" includes batch-4 aggregate (2.73x at bs1; V3's stated 2.8x is not reproducible from its Table 8). Low-rank compensation `intake-3544` has no CPU compute and a DeepSeek-MoE-16B gain of only +2.30; MoBiLE `intake-3545`'s "negligible degradation" is overturned (GSM8K 0.641 to 0.608 and 0.515 to 0.448; 2 models evaluated). None fits DS41 (483 GiB) on a 64 GB MI210; in-house static `--n-cpu-moe` already beat a dynamic PCIe cache (12.78 vs 9.32 tok/s, DS41F 48T d1k). The designed probe (offline top-r correction KLD on CPU, stop if r=3 KLD is not at most 0.4x the r=0 KLD) is unrun. ([w1g-moe-residual-offload-literature](../research/deep-dives/intake-20261205-dec5/w1g-moe-residual-offload-literature.md))
- **Engine expert-spill designs (author-described).** Basalt (`intake-3584`) keeps experts hottest-first in page-locked RAM with adaptive swap rounds (up to 96 swaps, decay 0.85) and documents that swaps and CPU expert kernels make a row's bits depend on history and co-batched rows; tqLLM (`intake-3583`) `--exact off` is not reproducible run to run. Basalt's 32-stream 5,581 tok/s needs all experts resident on 32 GB and structured output. ([d07-tqllm-basalt-engines](../research/deep-dives/intake-20261206-dec6/d07-tqllm-basalt-engines.md))

#### Source References (2026-12-06, intake Dec 5 + Dec 6 dive compile)
- [w1b-moe-expert-correction](../research/deep-dives/intake-20261205-dec5/w1b-moe-expert-correction.md) — dive write-up cited above
- [w1g-moe-residual-offload-literature](../research/deep-dives/intake-20261205-dec5/w1g-moe-residual-offload-literature.md) — dive write-up cited above
- [d07-tqllm-basalt-engines](../research/deep-dives/intake-20261206-dec6/d07-tqllm-basalt-engines.md) — dive write-up cited above


### Compiled Update (2026-12-29, intake-20261229-dec29)

- **H-OPT eviction and prefetch.** Replay frozen DS41F/Q38FN traces against ExactClassLRU, full-future Belady OPT and Perfect H-OPT at horizons of 1–3 steps. Compare rejected-draft expert overlap with the eventual committed token against the last-token gate (target ≥5 percentage points higher). For experimental MI210 prefetch with GS-OFF, budget copies as `floor(s*W/c)`, where `W` is the available inter-layer window after demand copies and `c` is measured copy time. Start and cap `s` at 0.95, multiply by 0.8 on overrun with a 0.2 floor, and add 0.01 otherwise. The constrained-cache target is ≥3% lower paired TPOT over three pairs with bitwise greedy parity (intake-4961).
- **CPU inactive-row skip.** llama.cpp #35105 skips `src1` conversion for expert ID −1 when `ne11 == n_ids`, preserving conversion for broadcast inputs and zero outputs for inactive routes. The Cool-48T Nodes 2+3 hybrid test requires bitwise-identical logits and ≥2% lower CPU `MUL_MAT_ID` op time in the masked regime (intake-4963).
- **NPS4 staging.** Use #33248's ≤512 MiB pinned chunks and #33698's event-gated buffer reuse to stage from the NUMA node local to the MI210 PCIe root. Compare H2D against interleaved placement with a ≥10% bandwidth target. The resident DDR5 expert pool supplies the staging path. Track #35007's single-device prefill read-ahead separately (intake-4962, intake-5025, intake-5026).
- **Playbook and Maya #1068.** Replay CPU-cold compute against GPU-hot service using under-load DRAM and PCIe costs, staging lifetime, and the actual request length to amortize promotion. Census per-layer slots and legal swaps, count all routing picks and transfer service, and verify exactly-once ownership and fixed reduction order across devices. Report the crossover on frozen code and prose traces (intake-4975, intake-4976, intake-5031, intake-5050).
- **Basalt #5179.** Keep tail suppression default-off and evaluate share/gap settings against full-vocabulary KLD. Surviving picks keep their weights, drops contribute zero, and replacements use the lower gate score over the original selected-score denominator. Replay original-demand heat separately from realized execution and accepted-row recency so masked misses and rejected drafts have explicit accounting (intake-4977, intake-5032, intake-5051).
- **M5 patent monitor.** US20260203103A1 describes domain-grouped batching with restricted per-layer expert sets and overlapping staging for the next group. Measure distinct expert unions per speculative verify window and look for clustering on the live routers before assessing any domain-based serving design (intake-4978).

#### Source References (2026-12-29, intake-20261229-dec29)

- [stage3-plan](../research/deep-dives/intake-20261229-dec29/stage3-plan.md)
- [k0_hopt_llamacpp_moe](../research/deep-dives/intake-20261229-dec29/k0_hopt_llamacpp_moe.md)
- [k1_llamacpp_moe_prs](../research/deep-dives/intake-20261229-dec29/k1_llamacpp_moe_prs.md)
- [k0_playbook_basalt](../research/deep-dives/intake-20261229-dec29/k0_playbook_basalt.md)
- [k2_maya_basalt_prs](../research/deep-dives/intake-20261229-dec29/k2_maya_basalt_prs.md)
- [k0_patent_sleek](../research/deep-dives/intake-20261229-dec29/k0_patent_sleek.md)

### Compiled Update (2027-01-01, Dec 30-Jan 1 intakes: intake-5074..5285)

- **HIP expert mapping and bounds.** Upstream llama.cpp #36189 uses two-pass counting sort to group routed rows. S1 dropped its MI210 candidate after exact greedy parity and a decode regression. The staged v14.2.4 safety bundle includes #36431 int64 expert offsets and a short-tail MMQ guard addressing the #27792 out-of-bounds read (intake-5148, intake-5213, intake-5282).
- **CPU expert workspace and scheduling.** Upstream #36437 compacts expert-row maps into CSR-style workspace and #25048 distributes chunks with atomic work-stealing. The EPYC assay kept compact CSR default-on in staged v14.2.4 and rejected work-stealing after it ran 3.77× slower on the measured op (intake-5214, intake-5281).
- **Skewed and inactive routes.** SGLang #54307 uses full-K Marlin tiles for speculative expert verification and #55607 skips inactive expert-parallel routes on SM90. The local MI210 plan uses these as design inputs for skewed-routing and inactive-row cases. The preflight passed (intake-5219, intake-5279).
- **Partial expert residency.** Tundra v0.3.1 describes keeping some experts in VRAM and mapping pinned host overflow. TheTom #364 adds device-side paging from pinned slabs. The experimental EPYC FROST gfx90a port added an overflow table and passed sanitizer checks, then entered the staged v14.2.4 fold (intake-5209, intake-5268, intake-5283).
- **AMD grouped offload.** llm.asm describes a four-hit minimum for grouped GPU expert work and saturation at ±65504 before FP16 conversion. EPYC tested an independently written CDNA2 MFMA candidate with a tunable threshold. S1 recorded exact greedy parity and kept the candidate default-off (intake-5210, intake-5211).

#### Source References (2027-01-01, Dec 30-Jan 1 intakes)

- [Dec 30 Stage 3 plan](../research/deep-dives/intake-20261230-dec30/stage3-plan.md)
- [Dec 31 Stage 3 plan](../research/deep-dives/intake-20261231-dec31/stage3-plan.md)
- [Jan 1 Stage 3 plan](../research/deep-dives/intake-20270101-jan01/stage3-plan.md)
- [Jan 1 Stage 4 intake landing](../progress/2027-01/2027-01-01-research-intake.md)
- [Dec 30 intake digest](../research/deep-dives/intake-digests/2026-12-30-ids-5074-5147.md)
- [Dec 31 intake digest](../research/deep-dives/intake-digests/2026-12-31-ids-5148-5201.md)
- [Jan 1 intake digest](../research/deep-dives/intake-digests/2027-01-01-ids-5202-5285.md)
- [Jan 1 S1 MI210 assays and staged v14.2.4 fold](../progress/2027-01/2027-01-01-s1.md)
- [Jan 1 S2 EPYC assays](../progress/2027-01/2027-01-01-s2-cpu-v12.md)
