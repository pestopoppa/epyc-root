# SSM Hybrid Architectures

**Category**: `ssm_hybrid`
**Confidence**: verified (CPU/arch findings) · observation (2026-07-06 MI210 bf16-GDN-state numbers — single-run, no P-GPU-1 per MEASUREMENT.md)
**Sources**: 20 documents

## Compiled update — 2026-11-27: Learned sliding-window projections for GDN and KDA

- SWGDN and SWKDA replace the depthwise Q/K/V convolution with learned width-four causal attention while preserving recurrence and chunkwise parallelism. The paper reports 12.1% lower combined 4K prefill and equal-length cached decode latency for SWGDN2-G1 versus GDN2 at batch one on an RTX 6000D. Recall and residual behavior vary by backbone and grouping. The approved monitor applies when a trained checkpoint with this mixer enters evaluation. [intake-3013#record](../research/deep-dives/intake-nov27-kernel-systems/intake-3013.md).

### Source References (2026-11-27 research intake)

- [Verified dive digest](../research/deep-dives/intake-digests/2026-11-27-ids-3006-3024.md)
- [Run summary](../research/deep-dives/intake-nov27-kernel-systems/run-summary.md)
- [Approved Stage 3 plan](../research/deep-dives/intake-nov27-kernel-systems/stage3-plan.md)

## Summary

Hybrid State Space Model (SSM) architectures -- specifically Qwen3.5's combination of Delta Net recurrent layers with standard attention layers -- present fundamental challenges for the EPYC inference stack. The core problem is that recurrent layers process tokens sequentially regardless of batch size, which destroys the efficiency of multi-token speculation, tree search, and any technique that relies on parallel token verification. This single architectural constraint has blocked every speculative decoding approach tested and forced the abandonment of MTP-1 speculation despite achieving 78.5% draft acceptance rate.

Qwen3.5-35B-A3B uses 75% Delta Net recurrent layers and 25% standard attention layers. The MTP-1 speculation handoff (now closed) documents exhaustive testing: the draft acceptance rate was excellent (78.5% exact match, 97.7% top-5) and the MTP-only eval cost was minimal (~10ms, 5% of full decode). However, 2-token verification batches cost 3-4x a single decode (560-816ms vs ~220ms) because recurrent layers cannot parallelize across batch tokens. Net speculation throughput was 0.56x baseline -- a 44% slowdown. Every other speculation approach was also ruled out: tree speculation (Approaches 0, A, C) failed on recurrent state costs, MoE self-draft failed on low acceptance, and attention-only draft produced incoherent output.

The only remaining theoretical option is Approach B (linearized Delta Net approximation) at ~40% viability, which is approximate and has been deferred. DFlash (intake-158, block diffusion drafting) validates that Qwen3.5-35B-A3B cooperates well with speculative decoding on GPU. The former SGLang/vLLM-only, no-llama.cpp/GGUF framing is obsolete: upstream llama.cpp merged `draft-dflash` in PR #22105 on 2026-06-28 and production carries the 2026-07-18 forward-port. That availability change does not alter the CPU no-go: Delta Net verification remains sequential and uneconomical.

SEAL control vectors are also incompatible with SSM-hybrid architectures. The SEAL concise reasoning experiment found that applying control vectors to Qwen3.5-35B-A3B (Gated Delta Net) causes catastrophic generation collapse to 1 token, while the same technique works normally on MoE (Qwen3-Coder-30B-A3B) and dense (Qwen2.5-Coder-32B) architectures. This means inference-time activation steering is not viable for SSM-hybrid models.

Nemotron-Cascade 2 (intake-237#record/238) provides direct benchmarking data: Mamba2 (in Nemotron) vs Delta Net (in Qwen3.5) on RTX 3090, with cascade RL training for small models. This is relevant for understanding the SSM landscape but the GPU-specific benchmarks do not transfer to CPU inference. The Qwen3.5 serving recipe (intake-152) provides configuration tips for hybrid MoE + Delta Net models but the tips are primarily GPU-oriented (vLLM, SGLang).

The Multiscreen architecture (intake-256) represents a potential future alternative -- it replaces softmax attention with absolute query-key screening, achieving sub-quadratic complexity while preserving the attention paradigm. Unlike Delta Net, Multiscreen would theoretically be compatible with existing KV cache and speculation infrastructure. However, no pretrained Multiscreen models exist and no llama.cpp implementation is available. Three additional cross-head attention mechanisms (IHA, MEA, KHA) from the 2026-04-12 research intake also offer alternatives, all requiring pretraining with no retrofit possible.

A deep dive on Memory Caching (intake-354) and Log-Linear Attention (intake-356) reveals a critical correction to the speculation bottleneck analysis: the real killer is sequential verification latency (220ms/token through 30 Delta Net layers, ~90% of round-trip cost), NOT state checkpoint size (50-100ms, ~5%). The recurrence nonlinearity `s_new = exp(g) * s_old + k(x) * beta * (v - s_old^T k)` prevents tree-masked cumulative sum factorization, forcing each token through all 30 layers sequentially. Verifying 6 draft tokens at 220ms each costs 1320ms vs 660ms autoregressive -- fundamentally uneconomical.

**Log-Linear Gated DeltaNet** (ICLR 2026, by Songlin Yang + Tri Dao + Yoon Kim) was tracked as the highest strategic priority of the SSM-hybrid stack on the claim that its logarithmically growing set of hidden states reduces state size 4-10x at 262K context. **RETRACTED 2026-08-12 against the released checkpoint: the comparison runs the other way — the released model replicates state across a 15-level set, so per layer its state is ≈15x LARGER than standard GDN (≈557 MB vs ≈37 MB over 21 layers at f32).** The "reduction" holds only against a softmax-attention KV cache, never against GDN's already-O(1) state. All three activation gates fired 2026-08-12 (the checkpoint has been public since 2026-02-13); the port-or-wait decision is the operator's, gated on a numerical oracle that does not exist yet, and the 2026-08-22/23 passes added Gates 4/5 and the fixed-15-level/16K-position bound. See the 2026-08-12 retraction and the 2026-08-22/23 sections below; readiness tracking lives in `log-linear-gated-deltanet-readiness.md`.

Memory Caching (intake-354) maps the growing-memory RNN design space -- O(L) fixed to O(NL) segmented to O(L²) full attention -- with GRM (Gated Residual Memory) and SSC (Sparse Selective Caching) as key variants. However, MC requires pretraining and its caching benefits are marginal against the 220ms/token verification bottleneck (saving ~50ms against ~1320ms total for 6-token verification).

The Qwen3.5 frontdoor benchmark sweep confirmed the frontdoor model's production characteristics: Q4_K_M baseline at 83% quality with 13.8 t/s average, with MoE6 lookup achieving 19.6 t/s. Spec decode was "a bust" for 35B due to SSM checkpoint overhead, and abliteration variants (Q4KS, Q5KS) showed degenerate looping behavior.

## Key Findings

- 75% of Qwen3.5-35B-A3B layers are Delta Net recurrent -- these process tokens SEQUENTIALLY regardless of batch size [mtp-speculative-decoding.md]
- MTP-1 speculation achieved 78.5% acceptance rate but 0.56x net throughput due to 3-4x verification batch cost [mtp-speculative-decoding.md]
- ALL speculation approaches exhausted for hybrid recurrent models: tree (0/A/C), MoE self-draft, attention-only draft, MTP-1 [mtp-speculative-decoding.md]
- SEAL control vectors cause CATASTROPHIC generation collapse (1 token output) on SSM-hybrid architectures [seal-concise-reasoning experiment]
- MTP layer itself uses full attention (gated Q, 16 heads), NOT Delta Net. It is 0.84B params (2.3% of total). Correctly marked non-recurrent in llama.cpp [mtp-speculative-decoding.md]
- Linearized Delta Net approximation (Approach B) is the only unexplored option at ~40% viability -- deferred as approximate [mtp-speculative-decoding.md]
- **CRITICAL bottleneck correction**: Sequential verification latency (220ms/token, ~90% of round-trip) is the real speculation killer, NOT state checkpoint size (50-100ms, ~5%). Recurrence nonlinearity prevents parallel verification [deep-dives/memory-caching-log-linear-attention.md]
- **Log-Linear Gated DeltaNet** (ICLR 2026): O(L log L) hidden-state set. **⚠ RETRACTED 2026-08-12 — the "4-10x state reduction" is mis-anchored: vs the released checkpoint the state is ≈15x LARGER than standard GDN (557 vs 37 MB over 21 layers at f32); the reduction holds only against a softmax KV cache.** Gates fired 2026-08-12 (checkpoint public since 2026-02-13); reference not runnable as shipped (port from `hattention/recurrent.py`); fixed 15 levels bound to 16K positions; port decision gated on a numerical oracle. See the 2026-08-12 / 2026-08-22 / 2026-08-23 sections. [intake-356; corrected by the 2026-08-12 readiness-gate re-check]
- Memory Caching (GRM/SSC) maps the growing-memory design space but requires pretraining and saves only ~50ms against ~1320ms verification -- marginal [intake-354, deep-dives/memory-caching-log-linear-attention.md]
- DFlash validates Qwen3.5-35B-A3B as a good spec-decode target on GPU (2.4-2.8x speedup on B200). Upstream llama.cpp now supports `draft-dflash`; the remaining CPU blocker is sequential Delta Net verification, not DFlash or GGUF availability [mtp-speculative-decoding.md]
- **bf16 Delta-Net recurrent state is a GPU aggregate lever — the campaign's one clean GDN kernel win (2026-07-06, MI210, OBSERVATION).** On gfx90a, storing the recurrent state in bf16 instead of fp32 **halves the state gather+scatter** (not just kernel compute), giving **+21.5% aggregate @B=32** on Qwen3.5-27B (162.8→197.8 t/s; drift PPL +0.0035%, byte-identical isolation, `test-backend-ops` 1103/1103) and generalizing across **all three GDN-hybrid sizes** — deployed frontdoor 35B-A3B **+17.7%**, architect 122B IQ2 **+16.4%** — plus the qwen3next-80B GDN family (+13.3%, first confirmation outside qwen3.5). Runtime-gated `GGML_CUDA_GDN_STATE_BF16` (default-off, byte-identical when off), commit `496e2f098`, carried onto the reconciled v7-candidate kernel. High-batch-only (B=1 neutral). This is a *serving* lever orthogonal to the CPU verification wall above — it does not unblock speculation, it makes the recurrent machinery cheaper on GPU. Detail in [Hardware Optimization](hardware-optimization.md). [fable5-window2-findings-05c, kernel-reconciliation-audit]
- Qwen3.5-35B-A3B frontdoor: Q4_K_M baseline 83% quality, 13.8 t/s. Spec decode is a bust. MoE6 lookup best acceleration at 19.6 t/s [qwen35-frontdoor-benchmark.md]
- Multiscreen architecture preserves attention paradigm with sub-quadratic complexity -- theoretically compatible with KV cache and speculation, but no implementations exist [multiscreen-attention-evaluation.md]
- IHA (Interleaved Head Attention) is the highest-priority watch item: FlashAttention-compatible, +112% RULER at 16K multi-key retrieval [multiscreen-attention-evaluation.md]
- **GLM-MoE-DSA wiring is now closed on current source; the remaining question is sparse-compute behavior.** Experimental-v7 `3dee86a5a` routes `LLM_ARCH_GLM_DSA` through `llama_kv_cache_dsa` and the DeepSeek32 DSA graph, and the current-source smoke returned `READY` with `Lightning Indexer enabled`. The open gate is D2 profiling to determine whether final attention is dense-mask or real sparse, plus the long-context quality path. `verified` (current-source smoke + source audit) [llama-cpp-dsa-contribution.md, glm51-reap-cpu-evaluation.md]
- **IndexShare reuses one sparse-attention indexer across every 4 sparse-attn layers**, cutting per-token FLOPs ~2.9x at 1M context (arXiv 2603.12201), introduced with GLM-5.2. It is an indexer-amortization lever stacked on top of DSA — a sparse-attention efficiency mechanism distinct from the linear/recurrent (Delta Net) family the page otherwise tracks. `external` (vendor/preprint) [intake-699]

## 2026-04-28 Update — Slot-Promotion Reopener (intake-490)

The "speculation is dead for Qwen3.5 hybrid on CPU" claim is being **reopened** under a NEW mechanism, not retracted. The 6 closed handoffs (mtp-speculative-decoding, ssm-hybrid-acceleration, ssm-checkpoint-speculation, tree-speculation-numa-drafting, dflash-block-diffusion-speculation, v3-hybrid-ssm-regression) all closed under a shared assumption: "verification batch = K × single-token cost because Delta Net layers are sequential". They are accurate under that assumption.

intake-490 (PyTorch SGLang blog, Dec 2025) introduces **slot promotion**: each draft token gets a private state slot computed as `S_new = S_parent + Δ(k,v,β,g)`; rejected slots are discarded, accepted slot is promoted. This is architecturally compatible with Delta Net (the recurrence is deterministic from a parent state plus new inputs). Combined with DFlash-style NUMA-parallel single-token verify (one candidate per NUMA quarter), the per-candidate cost drops from 450 MB clone (our prior `clone_cell` failure) to ~KB staged inputs, AND verification wall-clock for K candidates drops from `K × single-token` to `1 × single-token` per quarter. Closure-inflation policy compliance: gates A,B,C met under prior assumption (preserved); gate D unmet under new per-candidate-slot assumption (test target).

Phase 0 falsification probe is queued for the autonomous CPU-optimization agent's next session. Tracked at [`hybrid-ssm-slot-promotion-spec-dec.md`](../handoffs/completed/hybrid-ssm-slot-promotion-spec-dec.md). Cost model projects ~1.4× single-instance per-request latency on Qwen3.5-35B-A3B Q4_K_M if Phase 1 lands (trades aggregate-NUMA-4-way for per-request latency — right tradeoff for interactive workloads, wrong for batch).

### Slot-promotion outcome (CLOSED 2026-04-30)

Phase 1.0 GATE MET. Phase 1.1 dispatcher v1 LANDED (commit `d45126db5` on `feature/cpu-ep-inter-process` in llama.cpp-experimental, +386 LOC: alt-path selection, sequential pre-decode aux state sync, parallel aux decode threads, per-ctx sample-and-accept reducer, winner-state commit).

**Phase 1.1 ≥1.3× gate NOT MET on Qwen3.6-35B-A3B-Q8_0 + Qwen3-1.7B-Q8_0 drafter**. Canonical 3-prompt × 2-rep result: K=1 = 11.40 t/s mean vs K=4 dispatcher v1 = 7.42 t/s mean (K=4 is 35% slower). Divergent-tree sensitivity sweep across 4 (p_split, temperature) configs × 5 prompts (canonical 3 + creative haiku + open-ended consciousness) confirmed dispatcher engages 62 times — but **primary wins 60/62 (97%)**, with the 2 aux-winning rounds delivering just +1 marginal accepted token each. Per-round economics: ~22 ms K-parallel overhead vs ~2.5 ms expected savings = -20 ms/round net loss.

The cost-model projection (1.4× single-instance per-request latency, "trades aggregate-NUMA-4-way for per-request latency") was based on the assumption that K-parallel verify would deliver gain via aggregate decode parallelism. That assumption fails for this drafter/target pair: aux paths verify the SAME tokens primary already verifies in 97% of rounds, even at p_split=0.001 + temperature=0.7. The deeper issue is win-rate, not threading.

**Closure scope (per closure-inflation policy)**: mechanism is structurally net-negative for THIS drafter/target/workload class. Does NOT generalize to "K-parallel verify is dead" — different drafter models (larger drafter that produces alt branches more aligned with target sampling), different target models, different K values, and very different workload classes (long-form generation with frequent ambiguity) remain unevaluated.

**Disposition**: dispatcher v1 stays in tree as disabled-by-default (`--spec-numa-quarters` defaults to 1; `LLAMA_ARG_SPEC_NUMA_QUARTERS` env equivalent). The implementation is correct, race-free (parallel-aux-sync race condition was discovered + fixed by switching to sequential pre-decode sync), and costs nothing at K=1. Re-evaluate on different drafter/target pairs.

The 6.10× ceiling probe that motivated the reopener measured AGGREGATE THROUGHPUT across independent slots (NUMA-quarter splitting for 4× concurrent inference), not per-request K-parallel verify gain. These are two different mechanisms; the aggregate-throughput one is already deployed in production via the orchestrator's 4×24t splits.

CPU20 bundles: [`2026-04-30-state-sync-cost-probe/`](../repos/epyc-inference-research/data/cpu_optimization/2026-04-30-state-sync-cost-probe/) (canonical 3×2 + state-sync probe), [`2026-04-30-divergent-tree-sweep/`](../repos/epyc-inference-research/data/cpu_optimization/2026-04-30-divergent-tree-sweep/) (4 configs × 5 prompts engagement probe).

## Updates — 2026-04-28

### Closure-inflation correction on the 7 prior approaches

The 7 approaches catalogued in [`completed/ssm-hybrid-acceleration.md`](../handoffs/completed/ssm-hybrid-acceleration.md) — clone_cell, K-token-batch, MoE self-draft, attention-only draft, prefix prefetch, per-token speculation, multi-context replay — closed under a single shared assumption: **"verification batch = K × single-token cost because Delta Net layers are sequential, and per-candidate state cost is borne by full-state cloning"**. All 7 closures are preserved as accurate under that cost model. The slot-promotion reopener does NOT retract them; it tests a different cost model. This is a closure-inflation-policy-compliant correction: prior gates A/B/C met under prior assumption, gate D unmet under per-candidate-slot assumption.

### Per-candidate state slot mechanism

The core mechanism is the architectural fact that Delta Net's recurrence is deterministic from parent state plus new inputs:

```
S_new = S_parent + Δ(k, v, β, g)
```

This means a candidate token's state can be staged as ~KB of `(k, v, β, g)` inputs plus a pointer to `S_parent`, rather than as a ~450 MB clone of the full state (the failure mode of our prior `clone_cell` attempt). On rejection, the slot is discarded; on acceptance, the slot is promoted (`S_parent ← S_new` for the accepted branch).

This works because:
- Delta Net stores its state as a fixed-size matrix (not a growing KV cache)
- The `Δ` function is a small matrix-vector update parameterised by `(k, v, β, g)` that we already compute per-token in the standard non-speculative path
- Forking in the parent state is the same operation regardless of how many candidates fork from it

### DFlash-style NUMA-parallel single-token verify

Combined with the slot mechanism: one candidate per NUMA quarter processes its drafted token independently on isolated DRAM + L3 capacity. Each NUMA node holds its own `S_parent` snapshot and processes its candidate's `Δ` to produce the candidate `S_new`, then evaluates the verification logits.

This avoids the 3–4× batch-cost multiplication that plagued sequential recurrent replay on hybrid models in the K-token-batch approach (closed). Wall-clock for K candidates is `1 × single-token` per quarter rather than `K × single-token` sequential.

### Targets and projected operating point

Slot-promotion Phase 1 testing candidates: Qwen3.5-35B-A3B (75% Delta Net + 25% standard attention) and Qwen3-Next-80B-A3B (same hybrid topology, larger). Cost model projects ~1.4× single-instance per-request latency. This is a per-request gain, not aggregate — it trades the 6.7× NUMA-4-way aggregate for interactive-latency. Right tradeoff for interactive coding workloads, wrong for batch eval.

### Log-Linear Gated DeltaNet readiness (monitoring)

Per [`log-linear-gated-deltanet-readiness.md`](../handoffs/completed/model-architecture-readiness-completed-20261107.md#track-log-linear-gated-deltanet-readiness). Monitoring target (intake-356, ICLR 2026, by Songlin Yang + Tri Dao + Yoon Kim — the architecture creators). Gate criteria: pretrained checkpoint public + reference inference code available.

The strategic appeal of Log-Linear Gated DeltaNet is direct: the O(L log L) hidden state size is 4–10× smaller at 262K context (~2 GB → ~200–500 MB) and 20–25× smaller at 1M context. If state replay cost drops by the same factor, the verification-wall cost model assumption that closed the 7 prior approaches is fundamentally weakened — slot-promotion + Log-Linear could compound, or Log-Linear alone could unblock the K-token-batch approach. Currently blocked on pretrained models. Highest strategic priority for the SSM-hybrid stack independent of slot-promotion outcome.

### Multiscreen attention survey (cluster expansion)

Per [`multiscreen-attention-evaluation.md`](../handoffs/active/long-context-program.md#track-multiscreen-attention-evaluation). The sub-quadratic attention cluster has expanded beyond the original Multiscreen mechanism (replaces softmax with screening; 40% params; 2.3–3.2× latency at 100K context).

Highest-priority watch item: **IHA (Interleaved Head Attention)** — +112% RULER at 16K multi-key retrieval, FlashAttention-compatible. None of the cluster have GGUF implementations, and all are pretraining-required architectures (no retrofit possible to existing weights). Monitor for community reproductions and pretrained checkpoints.

The reason these are tracked under SSM-hybrid (and not under speculative-decoding or KV-cache) is that they preserve the standard-attention paradigm with sub-quadratic cost, which would theoretically be compatible with KV cache and speculation infrastructure — they are an alternative to Delta Net rather than to attention itself.

## Actionable for EPYC

- **Slot-promotion reopener CLOSED 2026-04-30**: the 6 prior closed handoffs remain accurate under their prior cost-model assumption (preserved). The per-candidate-slot assumption was tested end-to-end through Phase 1.1 dispatcher v1 (commit `d45126db5`, +386 LOC). Result: mechanism is functional and race-free, but **net-negative on Qwen3.6-35B-A3B + Qwen3-1.7B drafter** because primary wins 60/62 (97%) of K-parallel rounds across 4 (p_split, temperature) configs × 5 prompts. K=4 = 7.42 t/s vs K=1 = 11.40 t/s on canonical 3×2. Closure narrowly scopes to THIS drafter/target/workload class; does NOT generalize to "hybrid spec-dec dead" or "K-parallel verify is dead". Different drafters, targets, K values, and workload classes (long-form generation with frequent ambiguity) remain unevaluated.
- **Use lookup-based acceleration instead**: MoE6 lookup achieves 19.6 t/s vs 13.8 t/s baseline (+42%). This is the best acceleration available for Qwen3.5 on CPU.
- **Do NOT apply SEAL control vectors to SSM-hybrid models**: Catastrophic failure confirmed. Only apply to MoE (works: -7.5% tokens) and dense (neutral) architectures.
- **MTP-1 IS viable on dense attention-only models**: The 78.5% acceptance rate and ~5% MTP overhead would yield ~1.7x throughput on Llama, Mistral, standard Qwen2.5 architectures. Reuse the implementation for non-hybrid models.
- **Log-Linear Gated DeltaNet — gates FIRED 2026-08-12, port still not started**: the checkpoint has been public since 2026-02-13 (the pre-retraction "4-10x smaller state" rationale is withdrawn — the released state is ≈15x LARGER per layer than standard GDN). Port-or-wait is the operator's decision, gated on a numerical oracle; Gates 4/5 (device-agnostic oracle, ggml primitive or fallback) added 2026-08-22. Track via `log-linear-gated-deltanet-readiness.md`; see the 2026-08-12/22/23 sections above.
- **Monitor Multiscreen and IHA**: Both could provide sub-quadratic attention that is compatible with speculation. Watch for pretrained models and llama.cpp implementations.
- **If GPU serving is added**: DFlash becomes viable for Qwen3.5-35B-A3B (2.4-2.8x speedup reported on B200). Keep the MTP GGUF files for potential GPU use.
- **Consider dense model alternatives**: Qwen3.5-27B Q6K (dense, 2.54 avg quality, 9.4 t/s base, 13.1 t/s with spec k4) may offer better total throughput when speculation works.

## Open Questions

- Would a linearized Delta Net approximation (Approach B, ~40% viability) provide any practical speedup, or is the quality degradation from approximation too high?
- Will future Qwen model generations reduce the ratio of recurrent layers to make speculation viable?
- Can the Multiscreen architecture be retrofitted to existing model weights, or does it require pretraining from scratch?
- How does Nemotron-Cascade 2's Mamba2 compare to Qwen3.5's Delta Net on CPU inference specifically?
- Would REAP expert pruning on Qwen3.5 (removing routed experts to reduce model size) interact with Delta Net layer behavior?
- Is the released Log-Linear GDN's 15-level state set cheap enough to replay for net-positive speculation on CPU — and does that survive the corrected (≈15x larger, not smaller) state-size reading? (2026-08-12 retraction)
- Does the O(log L) level-set state work with q4_K_M weight quantization and q4/q8 KV cache quantization?
- Can a device-agnostic numerical oracle be built (Gate 4, 2026-08-22) — the reference ships Triton-only with a hard-coded absolute path for the level LUT, and the pure-PyTorch recurrent form is the port source?

## Related Categories

- [Speculative Decoding](speculative-decoding.md) -- MTP-1 failure is the primary consequence of SSM-hybrid architecture
- [KV Cache](kv-cache.md) -- Delta Net uses recurrent state instead of KV cache for its layers; Multiscreen would change KV dynamics
- [MoE Optimization](moe-optimization.md) -- Qwen3.5 is simultaneously MoE and SSM-hybrid; MoE acceleration (lookup) is the viable path
- [Training & Distillation](training-distillation.md) -- SEAL control vector incompatibility limits distillation options for hybrid models

## Source References

- [MTP speculative decoding handoff](/workspace/handoffs/completed/mtp-speculative-decoding.md) -- Complete history of all speculation approaches tested, timing results, root cause analysis, bug fixes
- [SEAL concise reasoning experiment](/mnt/raid0/llm/epyc-inference-research/docs/experiments/seal-concise-reasoning.md) -- Control vector catastrophic failure on Gated Delta Net
- [Multiscreen attention evaluation](/workspace/handoffs/active/long-context-program.md#track-multiscreen-attention-evaluation) -- Sub-quadratic attention alternative, watch item status, expanded mechanism cluster
- [Qwen3.5 frontdoor benchmark](/workspace/handoffs/completed/qwen35-frontdoor-benchmark.md) -- Production benchmark results, spec-decode bust confirmation, MoE lookup acceleration
- [intake-152](https://docs.vllm.ai/projects/recipes/en/latest/Qwen/Qwen3.5.html) Qwen3.5 serving recipe -- Configuration tips for hybrid MoE + Delta Net
- [intake-237#record/238] Nemotron-Cascade 2 -- Mamba2 vs Delta Net benchmarks, cascade RL
- [Log-Linear Gated DeltaNet readiness tracker](/workspace/handoffs/active/model-architecture-readiness.md#track-log-linear-gated-deltanet-readiness) -- Gate criteria, implementation plan, monitoring targets for Log-Linear GDN adoption
- [Memory Caching + Log-Linear Attention deep dive](/workspace/research/deep-dives/memory-caching-log-linear-attention.md) -- Bottleneck correction (verification not state copy), MC/Log-Linear analysis, llama.cpp implementation path
- [intake-354](https://arxiv.org/abs/2602.24281) Memory Caching: RNNs with Growing Memory -- GRM/SSC design space, O(NL) segmented caching
- [intake-356](https://arxiv.org/abs/2506.04761) Log-Linear Attention -- ICLR 2026, O(L log L) Gated DeltaNet variant by architecture creators
- [intake-256](https://arxiv.org/abs/2604.01178) Screening Is Enough -- Multiscreen architecture replacing softmax attention
- [intake-699](https://huggingface.co/unsloth/GLM-5.2-GGUF) GLM-5.2-GGUF (unsloth dynamic quants of zai-org/GLM-5.2) -- 754B GLM-MoE-DSA, MIT, 1M context; DSA forward pass unimplemented in our fork (dense-MLA fallback, gated on PR #21149); new IndexShare (arXiv 2603.12201) reuses the sparse-attn indexer across every 4 layers for ~2.9x FLOP cut at 1M context
- [llama.cpp DSA contribution handoff](../handoffs/active/rocm-kernel-authoring.md#track-llama-cpp-dsa-contribution) -- PR #21149 tracking; `LLM_ARCH_GLM_DSA` dense-MLA fallback; one forward-pass impl unlocks V3.2 + GLM-5.1 + GLM-5.2
- [GLM-5.1 REAP CPU evaluation handoff](../handoffs/completed/glm51-reap-cpu-evaluation.md) -- GLM-5.2 elevated to PRIMARY GLM-MoE-DSA target (supersedes 5.1); storage viable via UD-IQ2; gated on DSA forward pass
- [intake-490](https://pytorch.org/blog/hybrid-models-meet-sglang-more-than-full-attention/) PyTorch SGLang blog (Dec 2025) -- Slot-promotion mechanism for hybrid SSM speculation; per-candidate state slots via `S_new = S_parent + Δ(k,v,β,g)`; the basis for the 2026-04-28 reopener
- [Hybrid SSM slot-promotion reopener handoff](../handoffs/completed/hybrid-ssm-slot-promotion-spec-dec.md) -- CLOSED 2026-04-30: Phase 1.0 GATE MET, Phase 1.1 dispatcher v1 LANDED but mechanism net-negative on Qwen3.6-35B + Qwen3-1.7B (97% primary wins); dispatcher v1 stays in tree disabled-by-default
- [findings-05c lever × model-category matrix (L20 GDN)](../handoffs/completed/mi210-serving-program.md#track-fable5-window2-findings-05c-mi210-lever-category-matrix) -- GPU GDN levers: occupancy path NO-GO (theoretical occupancy already 100%; the ~42% is pure memory-latency), the one win is **bf16 recurrent-state** (+21.5% agg @B32, halves gather+scatter), generalizes across all GDN-hybrid sizes + qwen3next-80B
- [Kernel reconciliation audit](../handoffs/completed/kernel-reconciliation-audit.md) -- bf16-GDN-state kernel (`496e2f098`, `GGML_CUDA_GDN_STATE_BF16`) carried onto the reconciled v7-candidate; GPU (`ggml-cuda/gated_delta_net.cu`) and CPU/iqk subsystems disjoint

## Lightning Attention port — L2 + L3 COMPLETE, compile gate PASSED (2026-04-30 PM)

The port advanced from L1 scoping to a working compile-tested implementation across L2 (converter) and L3 (model variant).

### L2: GGUF converter (convert_hf_to_gguf.py) — +148 lines

- `BailingMoeLinearV2ForCausalLM` arch handler added with 17 tensor paths (verified by Python smoke test — all expected tensor paths resolve correctly)
- Token embeddings, QKV/gate/output per linear-layer (shape-dependent paths for linear vs softmax layers), attn_gate/attn_output_norm, MoE FFN family (`ffn_up_exps`/`ffn_down_exps`/`ffn_up_shexp`/`ffn_down_shexp`/router)
- Files: `convert_hf_to_gguf.py` (+21), `gguf-py/gguf/constants.py` (+26), `gguf-py/gguf/tensor_mapping.py` (+2), `src/llama-arch.cpp` (+3), `src/llama-arch.h` (+1), `src/llama-model.cpp` (+95)

### L3: Model variant (`src/models/ring-linear.cpp`) — ~205 LOC

- Derives directly from `llm_graph_context` (NOT from `llm_build_delta_net_base` — see L1 template strategy correction)
- Forward: `build_qkv → Q/K norm → partial NeoX RoPE → ggml_cont → arange/exp/repeat decay tensor g → ggml_gated_linear_attn(K,V,Q,g,state,scale) → state cpy → ggml_group_norm + per-channel mul → sigmoid gate from g_proj(input) → output proj`
- Softmax-layer branch reuses standard `build_attn()` — no new code
- Wired via: forward decl in `models.h`, `build_graph` dispatch after `KIMI_LINEAR`, RoPE type added to NEOX group, CMakeLists auto-glob via `file(GLOB models/*.cpp)`

### Compile gate PASSED (L3.7)

Build in `build_lightning/` on `llama.cpp-experimental` HEAD `23bcd6aaf`. Used low parallelism (`-j 4`) to leave EPYC headroom for parallel inference benchmarks. One compile error fixed in flight (`hparams.n_embd_head_k` → method-call form). 66 binaries built clean. `nm -D libllama.so` confirms `llm_build_ring_linear` constructor symbol present.

**Branch state on `feature/lightning-attention-port`**: 7 modified + 1 new file, ~366 LOC net. **No commits yet — working tree only.**

### Threading caveat (flag for L4)

GLA kernel partitions heads across threads. Ring-mini has H=16 heads. On EPYC 96-thread bind, only 16 of 96 threads do work per GLA call → severe underutilization on linear-attn layers. Investigate H-replication or chunked per-head dispatch at L4.

### Next gate

L4 inference smoke decode requires user approval per `feedback_no_concurrent_inference.md` AND a quiet inference window on EPYC.

Sources: [lightning-attention-port.md L2/L3 findings](../handoffs/active/model-evaluation-queue.md#track-lightning-attention-port), [progress/2026-04/2026-04-30.md PM section](../progress/2026-04/2026-04-30.md)

## Updates — 2026-04-29 (PM)

**Lightning Attention port unblocked via existing GLA op (intake-503)** — Audit of `llama.cpp-experimental` reveals `GGML_OP_GATED_LINEAR_ATTN` is already implemented (`ggml/src/ggml-cpu/ops.cpp:10605`), with `llm_build_delta_net_base` (`src/models/models.h:23`) hosting Qwen3.5/3.6/kimi-linear/qwen3next variants. Lightning Attention's only meaningful difference from GLA is fixed power-law decay vs learned per-token gating — feed `g` as a constant tensor, done. v1 port is **3-5 days using existing infrastructure**, not multi-week from scratch as initially framed.

Ant Group Ling-Linear-2.0 family (intake-503, arxiv:2510.19338): Ring-mini-linear-2.0 (16B/957M-active, M=4 hybrid ratio), Ring-flash-linear-2.0 (104B/6.1B-active, M=7). Reports ~1/10 inference cost vs 32B dense, AIME-25 86.51% Ring-flash. Open weights on HuggingFace. **No RULER/NIAH/LongBench published** — long-context claim rests on indirect reasoning benchmarks (yellow flag).

Ring-mini at 957M active is genuinely Q-scorer / drafter territory. A working port unlocks a candidate small drafter for spec-dec experiments — architecture mismatch with Qwen-GDN target (Ring uses Lightning Attention; Qwen uses Gated DeltaNet) is a research question, not a default-yes, but the size + reasoning quality combination is unusual.

Tracked at [`lightning-attention-port.md`](../handoffs/active/model-evaluation-queue.md#track-lightning-attention-port) — phases L1 scoping → L2 GGUF converter (~50 LOC) → L3 model variant (~150 LOC, derive `llm_build_ring_linear` from `llm_build_delta_net_base`, mirror `llm_build_kimi_linear` template) → L4 test (gated on inference approval) → L5 optional dedicated `GGML_OP_LIGHTNING_ATTN` op exploiting constant `g` for prefill speedup.

- [intake-503](https://arxiv.org/abs/2510.19338) Every Attention Matters — Ling-Linear-2.0 hybrid (M=4 / M=7) with Lightning Attention, FP8 LingHe kernels, MTP layers retained from Ling 2.0; open weights for Ring-mini (16B/957M-active) + Ring-flash (104B/6.1B-active)
- [Ling-Linear / Lightning Attention deep-dive](../research/deep-dives/ling-linear-lightning-attention-hybrid.md) — corrected effort estimate after GLA-op audit
- [Lightning Attention port handoff](../handoffs/active/model-evaluation-queue.md#track-lightning-attention-port) — active port via existing GLA op, L1-L5 phases

## Lightning Attention port — L1 scoping COMPLETE, GO verdict (2026-04-30)

The Ling-Linear-2.0 port advanced from "GLA-op finding" to a full L1 scoping pass. Six findings, all gates green:

### Architecture confirmed (intake-503, Ring-mini-linear-2.0)

- `model_type = "bailing_moe_linear"`, `architectures = ["BailingMoeLinearV2ForCausalLM"]` — NOT `"ling_linear"` as the original deep-dive guessed
- Linear-attn class: `BailingMoeV2LinearAttention`, kernel reference: `fla.chunk_simple_gla` + `fla.fused_recurrent_simple_gla` from `flash-linear-attention v0.3.2`. **FLA "simple GLA" = scalar per-head decay GLA = exactly what `ggml_gated_linear_attn` implements.**
- 20 layers, 16 Q heads, 4 KV heads, head_dim 128, `layer_group_size=5` (M=4 pattern: 4 linear : 1 softmax via `(layer_idx + 1) % 5 == 0`), `partial_rotary_factor=0.5` on softmax layers only, `max_position_embeddings=131072`
- 256 experts, 8 active per token, 1 shared, `first_k_dense_replace=1`

### GLA op semantics (mathematical correctness)

The recurrence kernel `ggml_compute_forward_gla_f32` accepts `g[t,h,i]` with full per-token, per-head, per-key-dim resolution. To express Lightning Attention's `S_t = γ_h · S_{t-1} + k_t v_t^T` (single per-head fixed scalar), set `g[t,h,i] = γ_h` for all `t, i`. **No shape mismatch, no kernel modification needed for v1.** Constant fill is a degenerate case the kernel handles correctly.

Decay formula extracted: ALiBi-style `(2^-0.5)^h` per-head, scaled by `1-(l-1)/(L-1)+1e-5` per-linear-layer, sign-flipped, exp'd at convert time.

### Template strategy CORRECTED (was wrong in original handoff)

The original recommendation to derive `llm_build_ring_linear` from `llm_build_delta_net_base` is **wrong**. The base class methods all dispatch to `ggml_gated_delta_net` (GDN), not `ggml_gated_linear_attn` (GLA):

| Op | Recurrence | Used by |
|----|-----------|---------|
| `ggml_gated_delta_net` (GDN) | `S_t = S_{t-1}(g_t I − β_t k_t k_t^T) + β_t k_t v_t^T` | kimi-linear, qwen3.5, qwen3-next, qwen3.5-moe |
| `ggml_gated_linear_attn` (GLA) | `S_t = g_t · S_{t-1} + k_t v_t^T` (element-wise per-(t,h,i)) | RWKV-6 (qrwkv mode only) |

Lightning Attention is mathematically a **degenerate-`g` GLA**, not a GDN special case. L3 template must mirror `llm_build_rwkv6_base::build_rwkv6_time_mix` (the only existing GLA consumer in tree), stripped of RWKV-specific time-shift/lerp/receptance machinery. Recommended L3 inheritance: derive `llm_build_ring_linear` directly from `llm_graph_context`, NOT from `llm_build_delta_net_base` and NOT from `llm_build_rwkv6_base`.

### Backend coverage (CPU-target green; pre-existing gaps elsewhere)

| Backend | Status |
|---------|--------|
| CPU (AVX/AVX-512/SVE/NEON + scalar) | ✅ `ggml/src/ggml-cpu/ops.cpp:10524-10702` |
| CUDA / HIP / MUSA | ✅ `ggml/src/ggml-cuda/gla.cu` (HIP+MUSA inherit via CMake glob) |
| SYCL | ✅ `gla.cpp` (106 LOC) |
| CANN | ✅ `aclnn_ops.cpp` |
| BLAS / zDNN / zenDNN | ✅ falls back to CPU |
| Metal / Vulkan / OpenCL / WebGPU / OpenVINO / Hexagon | ❌ pre-existing gaps from RWKV-6 |

For v1 CPU-only EPYC port: fully covered. For upstream contribution: same backend matrix as RWKV-6 already has — adding Lightning Attention does NOT introduce a new hole.

### Threading caveat

GLA kernel partitions heads across threads. For Ring-mini at H=16, EPYC 96-thread bind would have only 16 of 96 threads doing work per call → underutilization on linear-attn layers. **Flag for L4 throughput analysis.**

### Hybrid handling (M=4)

Periodic softmax layers reuse the standard `build_attn` path — no new code needed. The `if (hparams.is_recurrent(il)) { GLA path } else { build_attn path }` pattern from kimi-linear (line 120, 206) is reusable structurally even though we don't inherit from `delta_net_base`.

### Decision gate

**GO** for L2 (GGUF converter, ~50 LOC) + L3 (model variant, ~150 LOC). Both cleared to start, no inference required. L4 inference test path remains GATED on user approval. **Total port estimate: 3-5 days of focused work** for working `convert_hf_to_gguf.py --arch ling_linear` + `llama-cli` decode on Ring-mini Q4_K_M.

### Why this matters (activation value)

Ring-mini-linear-2.0 (16B/957M-active) opens **drafter territory** — 957M active = Q-scorer-class. Ring-flash-linear-2.0 (104B/6.1B-active) opens architect-tier territory. Both are CPU-friendly intermediate paths between full softmax (Qwen3) and pure SSM (Mamba/Jamba).

### Sources

- [intake-503](https://arxiv.org/abs/2510.19338) Every Attention Matters — Ling-Linear-2.0 (full architecture details)
- [`research/deep-dives/ling-linear-lightning-attention-hybrid.md`](../research/deep-dives/ling-linear-lightning-attention-hybrid.md) — corrected effort estimate after GLA-op audit
- [`handoffs/active/lightning-attention-port.md`](../handoffs/active/model-evaluation-queue.md#track-lightning-attention-port) — L1 scoping COMPLETE block + L2/L3 cleared
- HF source verification: https://huggingface.co/inclusionAI/Ring-mini-linear-2.0/raw/main/{config.json,modeling_bailing_moe_linear_v2.py,configuration_bailing_moe_linear_v2.py}
- GLA reference call site: `src/models/rwkv6-base.cpp:137` (qrwkv branch)

## Liquid LFM2 / LFM2.5 family — conv+GQA hybrid (2026-05-29)

The Liquid AI LFM2 family (intake-650 blog / 651 model card / 652 catalog / 653 tech report arXiv:2511.23404) is a conv+attention hybrid MoE distinct from the Qwen3.5 Delta Net and Nemotron Mamba2 lines tracked above. Deep dive: [`research/deep-dives/lfm2-lfm25-family-deep-dive.md`](../research/deep-dives/lfm2-lfm25-family-deep-dive.md).

- **Architecture**: LFM2.5-8B-A1B = 8.3B total / 1.5B active, 24 layers = 18 double-gated **LIV (Linear Input-Varying) short-conv** layers + 6 GQA attention layers (32 experts, Top-k=4, 131K context, own 128K `lfm2` BPE vocab). Tech report self-discloses the gated short-conv as "closely related to Mamba/Hyena/Griffin short-range components" — **novelty is LOW**; the real contribution is a hardware-in-the-loop NAS *finding*.
- **Regime-boundary insight (the reusable takeaway)**: the report's "minimal conv+GQA suffices, SSM/linear-attention operators do NOT help" claim is explicitly scoped to the **on-device 350M–2.6B / 32K-context edge regime**. This does NOT contradict intake-503 (Ling-Linear) / Minimax-01, whose linear-attention wins are at 16B–104B / long-context (100K+) — the two cleanly bound each other's regime.
- **llama.cpp**: `lfm2moe` arch support is **present in our HEAD** (`LLM_ARCH_LFM2MOE`, `LLM_TYPE_8B_A1B`, `Lfm2MoeForCausalLM`; upstream PR #16464 + follow-ups). Static source-tree check only — not yet smoke-loaded with a local GGUF. Official GGUF Q4_K_M = 5.16 GB. License `lfm1.0` = source-available (free commercial <$10M rev), non-blocker for self-host.
- **NOT a spec-dec drafter**: its own 128K `lfm2` vocab is incompatible with every production target tokenizer (Qwen3.6, gemma4); spec-dec requires exact tokenizer match; all production spec-dec is self-speculation (gemma4 MTP / REAP+draft). Standalone-only.
- **Deployment verdict**: no current production role has a gap a 1.5B-active edge model fills, so intake-651 was set to worth_investigating (not adopt_component). The 63.47 AA-Omniscience non-hallucination figure is a calibrated-**abstention** RL artifact (Accuracy 8.67, Index −24.70), not a knowledge win — though that calibrated-abstention behavior could suit a future router/triage role. **LFM2-ColBERT-350M** (late-interaction retriever) is a candidate vs GTE-ModernColBERT for `internal-kb-rag.md`, but is **PyLate/PLAID-only — NOT GGUF/llama.cpp/ONNX** (HF-only per Liquid docs).

Sources: [`research/deep-dives/lfm2-lfm25-family-deep-dive.md`](../research/deep-dives/lfm2-lfm25-family-deep-dive.md), [`handoffs/active/long-context-program.md`](../handoffs/active/long-context-program.md#track-multiscreen-attention-evaluation), [`handoffs/active/knowledge-pipelines.md`](../handoffs/active/knowledge-pipelines.md), intake-650/651/652/653.

## Nemotron-3-Ultra-550B — first in-RAM Mamba2-hybrid MoE with a CPU path (2026-06-12)

From the intake-694 open-weights roundup triage: **NVIDIA Nemotron-3-Ultra-550B-A55B** (hybrid Transformer-**Mamba2** MoE, 55B active, 1M ctx, MMLU 89.1). The deep-dive **corrects the roundup's "GPU/NVFP4-gated" framing**: CPU-runnable GGUFs already exist (unsloth / DevQuasar BF16 + Q4; **Q4_K_M ≈ 300 GB RAM, fits our 1.1 TB host**; build `-DGGML_CUDA=OFF`). This is **not** Log-Linear Gated DeltaNet and **does not fire the GDN readiness gate** — but it is the first production-scale Mamba2-hybrid MoE available as a concrete artifact to smoke-test the **hybrid-SSM CPU decode / state-management path** on our llama.cpp fork. **Pre-req before any load**: verify it doesn't hit the Nemotron-Nano `mamba-base.cpp:173 GGML_ASSERT` regression (ggml-org/llama.cpp#20570) that has bitten sibling Nemotron GGUFs; MTP is unsupported in GGUF. Flagged as a P1 own-entry follow-up.

Sources: [`research/deep-dives/2026-06-12-open-weights-roundup-followups.md`](../research/deep-dives/2026-06-12-open-weights-roundup-followups.md), [`handoffs/active/model-architecture-readiness.md`](../handoffs/completed/model-architecture-readiness-completed-20261107.md#track-log-linear-gated-deltanet-readiness), intake-694.

## GLM-5.2 / Dynamic Sparse Attention — the sparse-attention family's CPU blocker is the DSA forward pass (2026-06-21)

The sub-quadratic / sparse-attention family this page tracks (Multiscreen, IHA/MEA/KHA, and the GDN/Delta Net recurrent line) now has a concrete deployment-gated member: **GLM-MoE-DSA**, the architecture behind GLM-5.x and DeepSeek-V3.2. Unlike the linear/recurrent (Delta Net) mechanisms, DSA keeps the attention paradigm but selects a sparse top-k of keys via a learned Lightning Indexer — the same "preserve attention, cut cost" property that makes Multiscreen and IHA tracked here.

- **DSA forward pass is a dense-MLA fallback in our fork (verified).** `LLM_ARCH_GLM_DSA` loads the indexer tensors but does NOT run the Lightning Indexer / sparse fattn — it dispatches to dense MLA. This works for <8K context but means the 1M-context / long-context value collapses to short-context dense behavior. Any GLM-5.x or V3.2 quality result obtained today must be labeled **short-context dense fallback only**, never used to claim 131K/1M viability. Tracked via upstream **PR #21149** (fairydreaming; CPU/CUDA/Vulkan backends, token-gen sparse path only, no prompt-processing speedup yet). One DSA forward-pass implementation unlocks DeepSeek-V3.2 + GLM-5.1 + GLM-5.2 (multi-model-for-1 leverage). [llama-cpp-dsa-contribution.md](../handoffs/active/rocm-kernel-authoring.md#track-llama-cpp-dsa-contribution), [glm51-reap-cpu-evaluation.md](../handoffs/completed/glm51-reap-cpu-evaluation.md)

- **GLM-5.2 is the PRIMARY GLM-MoE-DSA target (intake-699), supersedes GLM-5.1.** 754B GLM-MoE-DSA, MIT, 1M context. Storage is NOT the blocker — the unsloth UD-IQ2 dynamic quant (~238 GB, vs Q4_K_M 466 GB) fits the ~633 GB raid0 free; DSA, not RAM/disk, gates deployment. GLM-5.1-REAP demoted to fallback comparison datapoint.

- **IndexShare (arXiv 2603.12201) is the genuinely-new technique in the 5.2 point release.** It reuses the same sparse-attention indexer across every 4 sparse-attn layers, cutting per-token FLOPs ~2.9x at 1M context — an indexer-amortization lever on top of DSA. External/preprint confidence (vendor-reported, no CPU measurement). Relevant here as a sparse-attention efficiency mechanism distinct from the Delta Net recurrent family, and a future consideration once the base DSA forward pass lands. [intake-699]

Sources: [`handoffs/active/rocm-kernel-authoring.md`](../handoffs/active/rocm-kernel-authoring.md#track-llama-cpp-dsa-contribution) "Research Intake Update — 2026-06-20", [`handoffs/active/glm51-reap-cpu-evaluation.md`](../handoffs/completed/glm51-reap-cpu-evaluation.md), intake-699, [deepseek-v32-dsa deep-dive](../research/deep-dives/deepseek-v32-dsa-llamacpp-pr21149.md).

## Compiled update — 2026-11-06 (intake-quant-compiler-20261106): chunked GDN prefill and its oracle

- **A chunked GDN graph already exists in the frozen tree**; what the GDN/Mamba-2 readiness line lacks is the fused kernel, the quantization boundaries, INT8 stored state and the rho/tau/eta knobs — not the algorithm (intake-2642).
- **The invariance algebra now has an executable spec.** `linquant/reference.py` is torch-only, float64, and maps exactly onto `chunk_core(family=delta, rho=1, tau=1, eta=0, read_post=False, qz=none)`, so it can serve as a CPU conformance oracle without weights (intake-2642).
- **State-precision asymmetry**: an INT8 carry costs linear attention ~8% perplexity but only ~0.2-0.8% for decaying mixers, because decay damps accumulated error; state traffic is about 0.17% of per-token bytes today, so this is a prior, not a task (intake-2641#record, intake-2645).
- **Filed work**: `GDN-ORACLE-1` (fp64 oracle) and `GDN-SHARE-1` (core-share profile that closes the LinQuant line below 5% of wall) in [model-architecture-readiness.md](../handoffs/completed/model-architecture-readiness-completed-20261107.md).

Sources: [repo dive](../research/deep-dives/quant-compiler-20261106/linquant-repo.md) · [LinQuant dive](../research/deep-dives/quant-compiler-20261106/linquant-paper.md) · [SSDi8 dive](../research/deep-dives/quant-compiler-20261106/ssdi8.md)

## Compile Log

_Generated by `render_wiki.py restructure`: compile history, newest first. The sections above are the current state._

**Last compiled**: 2026-12-06 (intake Dec 5 + Dec 6 dive compile). Earlier: 2026-11-27 (kernel and systems research intake). Earlier: 2026-11-01 (intake backfill, IDs ≤2060, workspace-58). Earlier: 2026-10-31 (operator wiki sweep, workspace-58): G16a native chunked gated-DeltaNet dispatch on MI210, INF-33 CPU seam, Bolt SSM-scan profile. Earlier: 2026-10-21 (wrap-up sweep 3 delta). Earlier: 2026-09-17 (addendum: Z12-COMMIT filed — the untracked GDN-2 low-rank static-analysis doc that informs B9 must be committed, with a verbatim backup held); earlier 2026-09-07 (incremental: **arXiv 2608.28444 is NOT evidence against our ρ = 4 topology** — it excludes hybrids with full-attention layers by construction (Section 4), lists them as future work (Section 5), concedes from-scratch training is out of scope (abstract), and its only Gated DeltaNet arms sit at MMLU chance after a 0.1B-token Alpaca conversion (Table 5); it points the SAME way as arXiv 2606.15378, its title invites exactly the citation it refutes, and three declines ride with it (reproduce SWA(64,4); a runtime `n_swa` override; treating the paper as evidence about the GDN hybrid topology) for the one reason that our instrument cannot apply a prefill mask; earlier: 2026-09-03: G1 closes the #27442 cross-backend question — 10/10 greedy cold-prefill trials across five prompt lengths and two prompt classes, first sampled token `248068` every time, so the empty-completion defect does NOT reproduce on our frozen v9 CPU path; the "live unknown" framing below is superseded, and the HIP GDN kernel remains a distinct untested implementation; earlier: 2026-08-23 wave-2 addendum: **the hybridization ratio is ρ = L/L_FA and production 10-of-40 is ρ = 4 — cite §2/Table 4, never the paper's own self-contradicting Appendix C.1; our production architecture is the LEAST massive-activation-exposed hybrid in that paper's entire dataset, with a ratio-matched Kimi Linear contrast that pins the cause on output gating rather than ratio — a DEPRIORITISATION record whose value is preventing work; and our GDN op-test length coverage and geometry coverage are DISJOINT sets, so neither implies the other**; earlier same-day evening wave-2 compile: MiniCPM-SALA — the paper is wrong about its own linear half (Simple GLA, not Lightning Attention) and a correctness-first port needs ZERO new ggml operators; the Gates 4/5 portability addendum (a device-agnostic oracle, a ggml primitive per mixer); GDN-2 at 1.0× state for +375.5M always-active params; #27018 `LLM_ARCH_MINIMAX_01` merged four days post-freeze and absent from our tree; the CoT-SFT amnesia hazard (arXiv 2606.11052) — a recall failure invisible to PPL+NIAH on our exact frontdoor architecture — and the strongest published argument AGAINST replacing our 10 full-attention layers with sparse ones (arXiv 2606.15378, seven of nine authors SALA co-authors); see bottom sections; earlier same-day: **K28 fused chunked GDN kernel closed as a measured no-go on the full-model ceiling — GDN is only ~12–15% of MI210 prefill device time, and the verdict survived the later discovery that a working CDNA2 kernel already existed upstream**; earlier 2026-08-12 note: **the headline reason to want Log-Linear GDN is inverted on the released checkpoint** — its state is ~15× *larger* than standard GDN, not 4–10× smaller; and all three activation gates fired, six months after the checkpoint went public, because three staleness reviews asserted "no checkpoint" without querying HuggingFace — see below; earlier 2026-08-08 note: LFM2.5-2.6B is a runnable worker challenger, not yet a replacement)

### Compiled Update — 2026-11-01 (intake backfill, IDs ≤2060)

Verified research-intake findings (dive-verified entries not previously compiled into the wiki). Each bullet carries its anchored claim or `#record` citation; EPYC relevance is stated per entry.

- **OpenMythos** (intake-420#01) Theoretical reconstruction hypothesizing a Recurrent-Depth Transformer where each loop is a latent chain-of-thought step. Worth investigating as a looped-depth idea; speculative, not a verified architecture.
- **LFM2 technical report** (intake-653#record) Hardware-in-the-loop search selects a minimal hybrid of gated short convolutions plus few GQA layers; LFM2-8B-A1B MoE (1.5B active) gets 64.84% MMLU and up to 2-3x faster CPU prefill/decode. Worth investigating for CPU decode on EPYC.
- **LFM2.5-2.6B launch** (intake-1006#record) 2.69B dense hybrid with 22 short-conv and 8 GQA blocks, 128K vocab and 131,072-token context, trained with multi-domain on-policy distillation and harness-randomized agentic RL. Dive verified it as an immediately testable worker_general challenger to gemma4; replacement not yet shown.
- **Native Hybrid Attention (NHA)** (intake-1275#03) Long-term context in m=64 KV slots updated by a gated linear RNN plus a w=32 sliding window under one softmax, one full-attention layer per 8-layer block. Released code includes qwen3_moe_nha, our production architecture family; v1 and v3 diffed numerically (340M averages, 2K context on SlimPajama).
- **kachua-mlsys: 1st place GDN track (MLSys 2026 FlashInfer)** (intake-1430#00) Organizer-confirmed 1st place in the Track C GDN Agent-Assisted category (upgraded from self-reported, narrowed to that category), human-led with an agent loop driving v4-v5 on B200 (intake-1430#00). Prefill uses Triton with 16/32-token chunks in UT/WY form and a Neumann-doubling triangular inverse via tensor-core matmuls; decode is a CUDA kernel tiled over V rows (2/4/8 by batch). Reference design for GDN kernels in the Qwen3.5/3.6 hybrids on the llama.cpp stack.
- **Qwen3.8 forced-reject GDN state drift** (intake-1745#01) With spec_accept_rate=0 divergence from base appears at token 13; beta alignment moves first divergence 13 to 23, localizing cumulative numerical drift but not proving one root cause. Hybrid GDN state needs bit-level parity checks under speculation.
- **SGLang PR 36014 verify-to-BF16 beta alignment (superseded)** (intake-1762#00) Made verification mimic BF16-rounded packed-decode beta; newer evidence shows the packed-decode round trip is the defect, so this direction would recreate the mismatch after FP32 decode.
- **SGLang issue 38975 packed GDN beta rounding** (intake-1763#00) Packed decode rounds an FP32 sigmoid through BF16 before the persistent state update, once per token; the reporter's 1,000-step recurrence shows removing it cuts relative error about four orders of magnitude (intake-1763#01, A100 direct kernel). Directly relevant to GDN-based hybrid models (Qwen3.5/3.8) where state precision matters.
- **SGLang PR 38977 FP32-beta repair** (intake-1764#00) Open PR removes the input-dtype round trip from GDN packed decode and KDA replay decode and tests against an FP32 oracle; no speed benchmark was run. Same finding as 38975.
- **SGLang PR 35725 ReplaySSM GDN commit** (intake-1768#00) DFlash and DSpark bypass the generic speculative commit function; the PR routes their direct GDN commit through the ReplaySSM fold. Author reports 194/200 in both H20 arms with 200/200 exact paired outputs, no speed result.
- **Qwen3.8-27B model card** (intake-1841#00) 64 layers as 16 x (3 x (Gated DeltaNet -> FFN) -> 1 x (Gated Attention -> FFN)), 24 Q / 4 KV heads, head dim 256; checkpoint 55,562,855,904 bytes including vision encoder and MTP. Architecture reference for the 27B hybrid; BF16 size narrowed to 55.6 GB.
- **Bole tree speculation for hybrid GDN** (intake-1847#00) Growing the verify tree from 8 to 64 nodes raises linear layers' share of the target forward from 4% to 27% (Qwen3.5-9B, A100), and engines materialize a full GDN state per node (Qwen3.5-27B ~144 MB per request). Warns that tree spec on hybrid models is state-memory bound.
- **RecoverSSM rollback for GDN spec-dec** (intake-1942#00) Verifies from a read-only checkpoint and keeps a small fp32 replay record instead of per-draft state snapshots. GB10 K=3: c=1 55.71-56.65 -> 54.37-54.38 ms per verify cycle, agent loop 1.31 -> 1.10 s/turn (-16%) (intake-1942#02). Caveat: at K=2 with PIECEWISE graphs c=1 decode was 1.9-4% slower (intake-1942#01); PR is open and unmerged (intake-1942#record). EPYC: relevant to hybrid SSM spec-dec state handling.

### Compiled Update — 2026-08-12: the state-size argument runs backwards, and the monitoring that should have caught it never ran

**Confidence: verified** for the artifact facts (tensor dims, config, license, gate dates, HuggingFace publication date) — these were read off the released checkpoint. **Inferred/undecided** for whether to port: that decision is explicitly the operator's and is gated on an oracle that does not exist yet.

#### RETRACTED: "Log-Linear GDN gives a 4–10× state-size reduction"

This page and its index entry have carried the 4–10× state reduction as the reason Log-Linear Gated DeltaNet could unblock hybrid-SSM speculation. **Measured against the actual released checkpoint, the comparison runs the other way.** Log-linear GDN replicates state across a 15-level set, so per layer its state is **≈15× larger** than standard GDN — **≈557 MB vs ≈37 MB** over 21 layers at f32.

The reduction claim is not fabricated, it is *mis-anchored*: it holds against a **softmax-attention KV cache**, which grows linearly in sequence length, and never against standard GDN, which is already O(1). The original bullet did not name its baseline, and that omission is what let the number face the wrong direction for months. Any planning that assumed log-linear GDN reduces *our* residents' state must be re-derived.

#### The checkpoint had been public for six months, and three reviews said it wasn't

`hanguo/log-linear-attention` has been public since **2026-02-13**. The handoff recorded "no pretrained checkpoint" from 2026-04-14, and **two later staleness reviews restated it** — under a standing monthly-cadence monitoring commitment. All three activation gates fired on 2026-08-12 when someone finally queried the API. The gate was not late upstream; **the monitoring never executed**, and a review that restates a prior status without re-deriving it is indistinguishable from one that checked.

Artifact facts as released: **795.690 M params, F32, ≈3.2 GB, 21 layers, hidden 1536, 6 heads, head_dim 192**. Licensing has a wrinkle worth recording — MIT ships *inside the model folder*, while the GitHub repository itself carries no LICENSE and reports `license: null`.

#### What is genuinely undecided

Neither the numerical oracle (`hattention_recurrent()` wired into the forward pass) nor the GGUF converter tensor map exists, and the operator decision on whether to port is explicitly gated behind the oracle. The sources do **not** settle whether log-linear GDN is worth porting; they settle that the reason previously given for wanting it was wrong.

#### Related: the verification wall this was supposed to relieve

Nothing in this pass changes the standing finding that sequential Delta Net verification, not draft availability, is the CPU blocker for hybrid-SSM speculation. What changes is that the state-size lever cannot be the argument for relieving it.

#### Source References (2026-08-12)

- [`log-linear-gated-deltanet-readiness.md`](../handoffs/completed/model-architecture-readiness-completed-20261107.md#track-log-linear-gated-deltanet-readiness) — the three fired gates, checkpoint identity and license, and the inverted state-size derivation.
- [`progress/2026-08/2026-08-12.md`](../progress/2026-08/2026-08-12.md) — the retraction in its session context and the "three gates fired and were never checked" framing.
- [`qwen36-27b-cpu-feasibility.md`](../handoffs/archived/qwen36-27b-cpu-feasibility.md) — CPU-side feasibility context for hybrid residents on this host.

### Compiled Update — 2026-08-08: LFM2.5-2.6B is a runnable worker challenger, not yet a replacement

**Confidence: verified for artifact identity, template behavior, and static runtime support; external for vendor benchmark numbers.**

LFM2.5-2.6B is a 2.69B dense hybrid with 22 short-convolution blocks, eight GQA blocks, a 128K
vocabulary, and 131,072-token context. The official repository publishes both Q4_K_M and Q8_0 GGUFs,
and frozen production-consolidated-v8 already contains LFM2 loading plus the specialized LFM2.5 Pythonic
tool parser. The official template always opens a reasoning section; separate LEAP sidecars omit that
reasoning prefill and tool rendering, so they are not interchangeable without a behavioral parity test.

The small footprint makes the model a credible `worker_general` challenger under EPYC's noncommercial
use, but neither vendor tables nor community anecdotes compare it with the actual Gemma4 26B-A4B
incumbent under one harness. The decision gate is therefore a matched three-arm run—official Q4_K_M,
official Q8_0, and unchanged Gemma4—with identical prompts, tool schema, seeds, limits, template, and
scorer era. Promotion depends on strict task success and tool compliance together with reasoning-token
overhead, retries, TTFT, prompt/decode throughput, peak memory, and complete wall time. No role alias,
registry, stack, or production process changes on architectural promise alone.

#### Source References

- [Architect Model Comparison Benchmark](../handoffs/active/model-evaluation-queue.md) — WG-LFM-1 matched Q4/Q8/Gemma decision contract
- Intake 1006 in [the research index](../research/intake_index.yaml) — launch article, mandatory reasoning, and benchmark caveats
- Intake 1014 in [the research index](../research/intake_index.yaml) — base model/config/license and frozen-v8 static support
- Intake 1019 in [the research index](../research/intake_index.yaml) — pinned official GGUF revision and artifact/template inspection

### Compiled Update — 2026-08-22: a fused chunked GDN kernel is a measured no-go on ceiling, not feasibility — and the ceiling survived the discovery that the kernel already existed upstream

**Confidence: verified** for the attribution numbers, the falsified-lever ledger, the upstream-PR facts and the checkpoint/reference-code readings (all measured on frozen binaries or read from primary source). All MI210 speed numbers remain **observation-grade** per `P-GPU-1` — no production-named rerun exists, and none is proposed; **v9 is FROZEN and no v9 change is proposed by any of this.**

#### K28 closed as a measured no-go: GDN is only ~12–15% of MI210 prefill device time, so no op speedup clears the bar

**The K28 fused-chunked-GDN-recurrence project (the `//TODO: Add chunked kernel` at `gated_delta_net.cu:191`) is COMPLETE with a no-go verdict, and no fused recurrence kernel was ever authored.** The accepted Phase-0 gate ran direct profiler attribution (schema `epyc.autokernel.rocprofv1_attribution.v1`) on the clean frozen-v9 HIP binary, Qwen3.6-35B-A3B Q8, physical gfx90a, graphs disabled:

| Prompt | GDN share of summed device-kernel time | Full-model ceiling under a deliberately optimistic 4× GDN op speedup |
|---:|---:|---:|
| p2048 | 15.397% | 11.548% |
| p8192 | 14.649% | 10.987% |
| p32768 | 12.180% | 9.135% |

The ceiling **declines with context** and reproduces the 2026-07-20 default-off HIP-event timing hook (15.45% / 14.64% GDN share at p2048/p8192 → 11.59% / 10.98% ceilings) instead of raising it — two independent instruments, one answer. Receipt: `/mnt/raid0/llm/autokernel/probes/k28-rocprofv1-attribution-20260811-r3/receipt.json`, SHA-256 `981306080a…74e74c5a0`; durable runner in epyc-inference-research commit `48350b24`. The default-off scaffold (branch `k28/prototype-20260720`) and the SGLang four-stage design notes are **reference material only, not latent implementation tasks**.

**The headroom was real — the kernel is serial-dependency-bound, not bandwidth-bound.** The K28.1 op microbench shows effective bandwidth *falling* with length (51.17 GB/s at 64 tokens → 26.87 GB/s at 1024, ~1.7% of MI210's ≈1.6 TB/s HBM peak), the fingerprint of a per-token serial loop that cannot amortize. And the generic-ggml chunked graph — which already dispatches its matmuls to matrix cores — still **loses** to the serial kernel by 6.30–6.69% full-model prompt, proving the bottleneck is op-launch/HBM round-trips (~144 launches per 1024 tokens at C=64), not matmul throughput. Headroom at the op level was never the question; **the model-level share was, and it caps everything.**

**Falsified-lever ledger (do not re-tread):** further GDN occupancy rewrite ✗ (occupancy is not the limit), compact-LDS ✗, graph-vs-fused policy switch ✗ (−6.30…−6.69%), single-stream BF16 state ✗ (neutral: −0.76/−0.79% prompt, +0.74% decode).

**Reconciliation with this page's findings-05c row ("the one win is bf16 recurrent-state, +21.5% agg @B32"):** both numbers are the *same* `GGML_CUDA_GDN_STATE_BF16` mechanism in two regimes. State bandwidth only dominates at **batch**; single-stream is dependency-bound and the mechanism is neutral there. "BF16-for-speed is dead" is true single-stream only — **batched-decode state bandwidth remains the live GDN lever** across the family (35B frontdoor +17.7%, 122B architect +16.4%).

#### The SOTA bar is four autotuned Triton stages, not a megakernel — and kernel names drift under you

**SGLang does not run one monolithic fused GDN kernel** (intake-1030#record, dive-verified against `sgl-project/sglang` main): it runs four separately-autotuned Triton stages behind one autograd wrapper — `chunk_local_cumsum` → `recompute_w_u_fwd` (WY/UT transform) → `chunk_gated_delta_rule_fwd_h` (state scan) → `chunk_fwd_o` — keeping chunk-local tensors on-chip between them. All four stage files are pure Triton with no `is_cuda` guard (necessary but not sufficient for gfx90a). A citation-hygiene lesson rode along: two intake sources name a `chunk_gated_delta_rule_fwd_kkt_solve_kernel` that **no longer exists in current source** (the stage is now `recompute_w_u_fwd_kernel`); neither was wrong when written, both are wrong now, and neither recorded the commit it was true at — **cite kernels by role and commit, and verify absence in the kernels tree, not the model tree.**

#### Post-closeout correction: the no-go's premise was already false when written — the measurement stands, the cost side collapsed

**K28's claim that "no CDNA2/ROCm-tuned GDN kernel exists … genuinely open territory" was false ten days before it was written.** llama.cpp **PR #24561** — a chunked MFMA prefill kernel for `GATED_DELTA_NET`, scoped explicitly to CDNA/gfx90a — was opened 2026-06-13 and closed *unmerged* 2026-07-10 on **maintenance/authorship grounds, not merit**: the ggml CUDA/HIP maintainer declined it as apparently machine-generated with no volunteer maintainer while confirming *"a 5-10% E2E improvement … on my NVIDIA/AMD hardware."* A third party independently measured **+11.8% / +12.1% prefill on 2× MI210** after four fixes. Applying Amdahl to the *measured* gfx90a op speedups (1.63–2.44×) gives a realistic **~6–9% full-model prefill** for our geometry — *below* the ceiling K28 already judged insufficient, so **the no-go verdict is unchanged; only the cost side changed** (two complete implementations exist versus the "weeks of authoring" the gate was framed against). Decode is unaffected by construction — both kernels gate off below 128/512 tokens per call.

Three non-obvious selection constraints, all read from frozen v9, for anyone who revisits:

1. **PR #26001 would never fire on our frontdoor**: it requires `K == 1`, and `--spec-type draft-mtp` makes `K = cparams.n_rs_seq + 1 > 1` (`src/models/delta-net-base.cpp:570`). **#24561 supports keep_rs/MTP by design** — the *closed* PR is the usable one on our exact configuration.
2. **#26001 has no AMD runtime path at all** — its dispatch gate is literally `GGML_CUDA_CC_IS_NVIDIA(cc_dev)`; the working gfx90a version exists only as an unmerged patch in a GitHub comment.
3. **#24561's `MIN_BLOCKS_PER_SM 3` occupancy floor keeps it dark at `-np 1` on our model**: 312 blocks needed on MI210's 104 CUs vs the 256 our 32 v-heads yield at `n_seqs=1`; it fires unmodified at `-np >= 2` (compile-time macro).

**A numerics caveat now attaches to any chunked adoption:** the chunked formulation is algebraically equivalent but **not floating-point equivalent** — error grows with chunk count and hence prompt length. Upstream widened its op-test NMSE gate from 1e-7 to 2e-7 and it **still fails on MI210 at T=2048** (2.97e-7 / 3.70e-7 at 128 chunks), while our own GDN correctness cases top out at 256 tokens. Today's fp32 sequential kernel is the most conservative option in the tree; adopting a chunked kernel means giving that up, and any adoption is `llama.cpp-experimental` work under the four-step promotion workflow.

#### Log-Linear GDN: the reference is not runnable as shipped — port from the pure-PyTorch recurrent form, which needs no lookup table

Extending this page's 2026-08-12 update (gates fired, state-size claim inverted): **gate 2 is satisfied as code but an executor who clones the repo and calls `.generate()` gets nothing.** Two concrete blockers, both read from source: (1) the only wired compute path is Triton/GPU (`mode == 'chunk'`, else `raise NotImplementedError`) — the pure-PyTorch `hattention/recurrent.py` is reachable only by editing the model; (2) `hattention/base.py` hard-codes an author-cluster absolute path for the cached L×L level-lookup matrix, and the in-repo fallback is an O(L²) Python double loop (≈2.7·10⁸ iterations at L=16384).

**The settled port consequence: port from `hattention/recurrent.py`, not the chunkwise kernels.** The recurrent form needs **no L×L LUT at all** — `HState.cascade_weak()` derives the level from per-level counters (`counts[level] == base**level` → carry), a ggml-friendly integer state machine; the LUT exists only to materialize the parallel/chunk-form mask. Two further checkpoint facts bound any deployment reading: the level count is a **fixed 15** (`attn.L [6, 15]`, = ceil(log2 16384)+1) with `max_position_embeddings` 16384 — a 262K-context claim needs 19 levels and therefore a **different checkpoint** — and the level set is constant in L. The port-or-wait decision itself remains the operator's, gated on a numerical oracle that does not yet exist (unchanged from 2026-08-12).

#### The GDN forgetting-fix design space now has four structurally distinct branches — easy to conflate, and the distinction is load-bearing

Recorded from the 2026-08-21 Stage-2b intake wave (dive-verified; no action attached):

| Branch | Lever | Entry | Standing |
|---|---|---|---|
| Grow the state | O(L log L) hidden states | intake-356#record | gates fired, port not started |
| Segment checkpoints | O(NL) | intake-354#record | reference only |
| Bounded exact side-cache | fixed state + bolt-on bounded cache | intake-1272#record (LTE), intake-1268#record (HOLA) | LTE opened the branch 8.5 months before HOLA |
| Fix the update rule | diagonal key-Gram preconditioner, state size unchanged | intake-1273#record (PGDN) | no checkpoint anywhere; activation gate closed |

**PGDN is the only branch with near-zero state cost** — one d_k vector per head against the existing d_k×d_v matrix (~0.8%), versus the log-linear branch's measured ~15× state *increase* — and the smallest llama.cpp delta of the four; but it adds weight tensors no pretrained GDN checkpoint contains, so it is inert until someone trains one. **Do not cite LTE as evidence the bounded-cache branch works**: its own Table 2 has plain GDN beating it 88.9 → 83.1 on RULER S-NIAH at 1.4B, the advantage inverts across its single scaling step, nothing is measured beyond its 4096 training length, and it was withdrawn from ICLR 2026.

**A ratio-convention trap for the m-a-p hybrid-band checkpoints:** their "N:1" means *one attention layer every N layers* (attention fraction 1/N), not a literal linear:full count — `hybrid-3-1` is 8 attention layers of 24. Our production 30-GDN + 10-attention (10-of-40) is therefore **"4:1" in their convention**, which is not one of their five trained arms; it sits between 3-1 and 6-1, inside their recommended band under either reading.

(The readiness tracker's 2026-08-21 measurement tasks — the #27442 first-token boundary sweep, the HOLA frozen-backbone retrofit and its hybrid-transfer A/B — are open, compute-gated work, not knowledge, and are deliberately not compiled here. The one settled fact from that cluster: whether the #27442 hybrid-cache defect reaches non-Metal backends is a **live unknown** — nobody anywhere has tested any backend but Metal, and the upstream reporter's own log refutes their cache-corruption diagnosis (intake-1279#record). **Superseded 2026-09-03**: the #27442 sweep is no longer open, and it is no longer a live unknown for our CPU path — G1 executed 2026-08-27 and returned a scoped negative (10/10 greedy trials, five prompt lengths, both prompt classes). See the 2026-09-03 entry at the foot of this page; the HIP path remains untested.)

#### Source References

- [K28 fused chunked GDN kernel research (COMPLETED)](../handoffs/completed/k28-fused-chunked-gdn-kernel-research.md) — the rocprofv1 attribution no-go, the serial-dependency diagnosis, the falsified-lever ledger, the SGLang four-stage finding, and the 2026-08-22 PR #24561/#26001 correction with the fp-numerics caveat.
- [Log-Linear Gated DeltaNet readiness tracker](../handoffs/completed/model-architecture-readiness-completed-20261107.md#track-log-linear-gated-deltanet-readiness) — the two runnability blockers, the port-from-`recurrent.py` consequence, the fixed-15-level/16K position bound, and the 2026-08-21 GDN branch map.
- intake-1030#record in [the research index](../research/intake_index.yaml) — the SGLang `fla/` four-stage enumeration and the kernel-name-drift lesson.
- llama.cpp PR #24561 and issue #20354 (cited from the K28 handoff) — the closed-unmerged CDNA chunked MFMA kernel with maintainer-confirmed 5-10% E2E, and the AMD register-pressure landmine that motivated the CDNA2 caution.
- epyc-inference-research commit `48350b24` + receipt `k28-rocprofv1-attribution-20260811-r3/receipt.json` (SHA-256 `9813060…`) — the durable attribution runner and the signed no-go evidence.
- intake-1272#record / intake-1273#record in [the research index](../research/intake_index.yaml) — the LTE caution (withdrawn, Table 2 inversion) and the PGDN fourth branch.

---

### Compiled Update — 2026-08-23 (evening): MiniCPM-SALA, the portability gates 4/5, and the two literature results that bound the hybrid architecture choice

**Confidence: verified** — the SALA reattribution reads the released checkpoint and code (`modeling_minicpm_sala.py`), corroborated by three independent implementers (vllm #44095/#48999, sglang #30360); the zero-new-operators table is a static read of frozen v9; the hazard and counter-argument rows are abstract-verified at the primary source through intake-1287#record.

#### MiniCPM-SALA: the paper is wrong about its own linear half, and a correctness-first port needs ZERO new ggml operators

MiniCPM-SALA (9B hybrid, 8 of 32 layers InfLLM-V2 block-sparse exact attention at 2 KV heads, the rest linear; Apache-2.0, rev `9180fe1d`) landed on the GLA path 2026-08-22 (intake-1287#record). **Read the artifact, not the prose**: the paper says "Lightning Attention" and cites Qin et al. 2024, but the released code calls `fla.ops.simple_gla` with a parameter-free ALiBi power-of-2 slope schedule — **constant-decay Simple GLA without the layer-scaled decay that distinguishes MiniMax's Lightning Attention**. Three independent implementers read it the same way. Reattribute to Simple GLA when citing the *mechanism*; keep "Lightning Attention" only when quoting the paper. **This helps us**: constant-decay GLA is exactly what `GGML_OP_GATED_LINEAR_ATTN` already implements (`ggml/include/ggml.h:569`; SIMD CPU f32 forward at `ops.cpp:10556`; CUDA `gla.cu` hipifies for gfx90a via the glob). The paper is also contradicted by its own checkpoint on QK-Norm (§2.1 claims it on all attention layers; the checkpoint has q_norm/k_norm on the 24 linear layers only).

**The correctness-first port table** (read from frozen `0db32c06e3e5`, 2026-08-23): constant-decay gated linear attention — already shipped; per-layer recurrent/attention hybrid memory — `llama-memory-hybrid.cpp` with `hparams.is_recr_impl` (`llama-hparams.h:153`), precedents `kimi-linear.cpp` and `qwen3next.cpp`; NoPE/QK-norm/attention output gates — all expressible today; InfLLM-V2 block-sparse top-k — **the only missing primitive, and the reference does not need it either** (the vendor instantiates ordinary dense attention for the sparse layers whenever CUDA is unavailable — a dense-fallback GGUF port is numerically correct and gives up only the sparse-prefill speedup, exactly as the vendor's own CPU path does). Closest template for the linear half: upstream PR **#27018** (`LLM_ARCH_MINIMAX_01`, lightning-attention decay slopes on hybrid recurrent memory), **merged 2026-08-14 — four days after our v9 freeze** — therefore absent from our tree, which carries `LLM_ARCH_MINIMAX_M2` but not `_01`; read it before writing any new arch handler. Tasks: **Z9** (write the ~30-line pure-PyTorch constant-decay simple-GLA recurrence so an HF CPU numerical oracle exists at all — today there is none: `fla.ops.simple_gla` is Triton and Triton needs a GPU stack this host does not have for gfx90a); **G18** (SALA port + CPU parity smoke on `llama.cpp-experimental` branched from the current production tip — never v9; 3 prompts × 32 tokens, all under `sparse_config.dense_len` = 8192 so both sides run dense; gate: token-identical output; filed, not run — both compute planes held); **B8** (blocked on G18: throughput, the NoLiMa 40.9-vs-23.86 adjudication, and an InfLLM-V2 block-sparse ggml op justified only if dense fallback makes prefill binding above ~32K — with the standing declines recorded: no port of `infllmv2_cuda_impl` to HIP (sm80-only), and no SALA adoption as a production model (9B dense vs our 35B-A3B, no reproduced number from anyone in six months)).

#### The portability gates: Gates 4 and 5, added 2026-08-22 to every GDN-branch candidate

Two further gates apply to every candidate on the GDN branch map because the original three **cannot tell apart three cases the wave put side by side** — they do not retract the 2026-08-12 activation. **Gate 4 — a device-agnostic (non-Triton) numerical oracle exists** (not just "reference code exists"): log-linear GDN has the code (`hattention/recurrent.py`, pure PyTorch) but it is not wired into the model — gate OPEN for log-linear too; Gated DeltaNet-2 (intake-1281) is the inverse (better decode path, no non-Triton path at all). **Gate 5 — a ggml primitive exists for every mixer type, or a numerically-correct fallback is identified**: SALA fires all three original gates yet needs the fallback clause (its block-sparse selection has no ggml op); log-linear GDN fails today (`ggml_log_linear_state_update()` and `ggml_log_linear_attention()` do not exist). **Why this is not bookkeeping:** gates 2 and 4 came apart in *opposite directions* on two candidates in a single wave — a gate list that scores both as "reference implementation available" cannot tell you which port has something to check its output against, and that is the distinction that decides whether a port is startable at all.

#### GDN-2 is the other end of the state-size axis: 1.0× state, +375.5M always-active parameters

The branch map had one data point on the state-size axis (log-linear's 15×). GDN-2 (intake-1281) replaces GDN's scalar delta gate with channel-wise erase/write gates; its recurrent state is **byte-identical in size** to GDN's and KDA's (Appendix E.1 matches all three at `H · d_k · d_v` = 262,144 floats per layer per batch element) — it changes *how the state is edited*, not how large it is. The cost moves elsewhere: two full-rank per-layer projections no pretrained GDN checkpoint contains, ≈ **+375.5M always-active dense parameters** ≈ **+12.5%** active parameters for **zero** state saving. **Quote the state-size axis and the active-parameter axis together or the comparison is meaningless**: log-linear buys context scaling with 15× state; GDN-2 buys update expressiveness with +12.5% active weights; PGDN buys it with ~0.8%. Z12 (Z, executable now) asks whether GDN-2's `b_proj`/`w_proj` can be low-rank factorized — the precedent is in our own tree (Kimi Linear already factorizes its decay projection; `LLM_TENSOR_SSM_F_A`/`F_B` at `llama-arch.h:473-474`).

#### The CoT-SFT amnesia hazard — a recall failure invisible to every instrument we routinely run

**`arXiv:2606.11052` (intake-1287#record, abstract verified at the primary source):** CoT-SFT *"systematically degrades long-context recall in hybrid linear-attention models… HypeNet-9B on NIAH-S2@256K decreases from 67.2% to 9.4%"*; the proposed fix, **QK-Restore** (restore `W_Q`/`W_K` from the pre-SFT checkpoint), is training-free. **Why it is a hazard for us and not a curiosity:** the damage is invisible to PPL and short-context evals, our standing quality case, and **the production frontdoor is exactly this architecture** — Qwen3.6-35B-A3B, 30 GDN + 10 full attention, a 256K-context serving role. Nothing in the repo has ever measured it. **G1** (highest-value compute row of the wave — no port, no new model, no training): RULER **S-NIAH-2** (essay haystack, numeric magic value) on the production artifact at 4K control / 32K / 64K / 128K, 50 trials per length, exact-match, per-question persisted; harness already on disk (`long_context_adapters.py`: `NeedleAdapter`'s essay haystack + `RULERAdapter`'s numeric needle = S-NIAH-2, a composition not a new harness); three mandatory server deviations (dedicated `-np 1 -c 262144` instance — the :8070 frontdoor is `-np 4` = 65,536 tokens/slot, so the 128K arm cannot run there; `--spec-type none`; `cache_prompt=false` greedy seed 42) and a mandatory **f16-KV control** (production is q8_0/q8_0 and "quantized KV damaged recall" predicts the same sign). **Gate: ≥ 10 pp below the 4K control at any of 32K/64K/128K with the paired 95% bootstrap CI excluding zero, surviving the f16-KV control** (≈ 2.4 SE at 50 trials; the published effect is 5.8× the threshold). **If the gate opens this is a PRODUCTION DEFECT — escalate to the operator, do not file it to a research backlog.** The probe measures the symptom; attribution (and the QK-Restore remedy) needs the Base weights — no Base `Qwen3.6-35B-A3B` GGUF is on disk, deliberately not a prerequisite for the probe. Scope note: the 67.2→9.4 figure is HypeNet-9B, not our model — it is a reason to *measure*, and the measurement is cheap.

#### The strongest published argument AGAINST replacing our 10 full-attention layers with sparse ones

**`arXiv:2606.15378`** (abstract-verified): *"long-range retrieval is mainly carried by full attention, whereas efficient attention shapes its optimization trajectory"*; different hybrids converge under sufficient training; and a named **"Large-Window Laziness"** effect (larger SWA windows *delay* retrieval-head formation in full-attention layers). Three things make it unusually strong as a counter-argument to the SALA-direction swap: **(1)** seven of nine authors are SALA co-authors — same-lab, and adversarial to SALA's own premise (SALA has no full attention above 8,192 tokens); **(2)** it directly contradicts the move the SALA branch proposes — our 10 full-attention layers are, on this account, *where the long-range retrieval lives*, and replacing them with sparse ones spends exactly the resource the paper says does the work; **(3)** if hybrids converge under sufficient training, SALA's 1:3 ratio is not what produces the result, and SALA ablates that ratio nowhere. Weakening it: abstract-level reading, same-lab provenance cuts both ways. **Consequence, recorded so it is not re-derived: the "swap the dense minority for a sparse minority" direction is argued against by the closest available literature, including its own proponents' lab — before any throughput question is even reached** (that ordering matters: B8 in the SALA handoff is gated on numerical correctness; even a clean correctness result does not make the architectural swap attractive).

#### Source References (2026-08-23 evening)

- [`lightning-attention-port.md`](../handoffs/active/model-evaluation-queue.md#track-lightning-attention-port) — the SALA reattribution (Simple GLA, constant-decay), the zero-new-operators table, Z9/G18/B8, the #27018 pointer and the standing declines
- [`log-linear-gated-deltanet-readiness.md`](../handoffs/completed/model-architecture-readiness-completed-20261107.md#track-log-linear-gated-deltanet-readiness) — Gates 4/5 addendum, the GDN-2 1.0×-state axis (with log-linear 15× and PGDN ~0.8% beside it), the B9 decline cross-reference
- [`multiscreen-attention-evaluation.md`](../handoffs/active/long-context-program.md#track-multiscreen-attention-evaluation) — the CoT-SFT amnesia hazard (arXiv 2606.11052), the G1 S-NIAH-2 probe protocol and gate, the efficient-attention counter-argument (arXiv 2606.15378)
- [`mi210-big-model-and-acceleration-roadmap.md`](../handoffs/completed/mi210-serving-program.md#track-mi210-big-model-and-acceleration-roadmap) — the one-assert GDN-2 ggml delta and #26001's K==1 constraint (cross-listed with [Hardware Optimization](hardware-optimization.md))
- [`k28-fused-chunked-gdn-kernel-research.md`](../handoffs/completed/k28-fused-chunked-gdn-kernel-research.md) — the #24561/#26001 correction: the no-go's MEASUREMENT stands, its premise about the state of the art did not

### Compiled Update — 2026-08-23 (wave-2 addendum): ρ = 4, the least MA-exposed hybrid measured, and an op-test suite that covers our length or our geometry but never both

**Confidence: verified** for every artifact fact — paper text, released checkpoints and our own FROZEN tree at `0db32c06e3e5` were read firsthand at Stage-2b. **Third-party for every performance and quality number**; nothing below was measured by us, none of it may gate a stack change under `MEASUREMENT.md`, and **no v9 change is proposed by any of it**. Figures that are *derived* rather than measured are labelled at the point of use. This section is an **addendum**: it carries only what the 2026-08-23 (evening) and 2026-08-22 sections above do not state, and points at them rather than restating them.

#### The hybridization ratio is ρ = L/L_FA, production is ρ = 4, and the defining paper contradicts itself in one sentence

`arXiv:2608.12149` §2 Preliminaries, p.3, defines it verbatim: *"Letting L_FA = |I_FA|, we define the hybridization ratio as rho = L/L_FA; thus, a rho:1 configuration contains one full attention layer per rho sequence-mixing layers."* Table 4 confirms the reading (Hybrid-3:1 = 16 linear + 8 full of 24). **Production Qwen3.6-35B-A3B is 10 full-attention layers of 40, therefore ρ = 4** — corroborated from our own code and not only from the paper: `src/models/qwen35moe.cpp:25-30` defaults `full_attn_interval = 4` and marks layer *i* recurrent iff `(i+1) % 4 != 0`, putting attention at {3, 7, …, 39}; `:33-36` switches n_layer 40 / 48 / 60 to 35B_A3B / 122B_A10B / 397B_A17B, the same three-row table the paper prints.

**Cite §2 and Table 4. Never cite Appendix C.1.** That appendix calls Qwen3.5 "a fixed 3:1 pattern" while stating *in the same sentence* that it has 40 layers with 10 full attention — ρ = 4 by the paper's own formula. It is using the informal literal "three GDN layers then one attention layer" sense. Two consequences, both of which bite: Qwen3.5 is **not** one of the M-A-P arms at all (it is a separately evaluated open checkpoint), and by the paper's own ρ it sits **between** the 3:1 and 6:1 arms — an arm nobody trained. The identical correction applies to the m-a-p convention, in which our stack is **`hybrid-4-1` at 1/4 attention** while their `hybrid-3-1` is a strictly denser 1/3-attention model. **"Our stack IS a 3:1 GDN hybrid" is retired**: anyone citing 2608.12149's or the m-a-p suite's `hybrid-3-1` findings as describing our topology is off by one arm.

The systematic ratio sweep behind those checkpoints (`arXiv:2507.06457`; 60 matched m-a-p arms + 2 transformer baselines, one corpus, one budget, one library) recommends a linear-to-full ratio between 3:1 and 6:1, and production sits inside that band under every reading — including its own gloss, "roughly one quarter of the layers to full attention". **That is a reason not to revisit our topology; it is not evidence that 1/4 is optimal.** No 4:1 arm was ever trained; the grid is token-matched rather than FLOP-matched, in the direction that flatters denser attention; the GDN 3:1 and 6:1 cells differ by 0.011 from single runs with no seeds or error bars; and that comparison additionally varies attention head count (16 vs 32) alongside ratio. What genuinely transfers is an **evaluation posture, not a number**: LM accuracy is insensitive to the ratio (Table 6 spread 0.008 across five ratios, six families, both scales) while **recall is the sensitive axis** — so any future topology change is gated on a recall measurement, never on a loss delta. Do not cite that paper's "72 models" (60 + 2 are released), its "nearly doubles RULER recall" (+17.5% by its own Table 7), or its vs-transformer margin (the baseline cell is internally inconsistent and the transformer baselines carry 4096 positions against GatedDeltaNet's 2048 on a long-context benchmark). One structural fact does license the comparison at all: their arms are generated by the same `(i+1) % N == 0` rule as our stack, so ours is placement-comparable to theirs. `intake-1280#record`, `intake-1285#record`.

#### Our production architecture is the least massive-activation-exposed hybrid in that paper's own data — a DEPRIORITISATION record

`arXiv:2608.12149` measures Qwen/Qwen3.5-35B-A3B base and instruct directly — our architecture one checkpoint generation back, confirmed identical from our own kernel. Peak first-token magnitudes:

| Model | ρ | Peak first-token magnitude |
|---|---:|---:|
| Qwen3.5-35B-A3B Base **and** Instruct | 4 | **30** (all six domain panels) |
| Qwen3.5-122B-A10B / 397B-A17B | 4 | 60 / 75 (120 on CodeSearchNet) |
| Kimi-Linear-48B-A3B Base / Instruct | ≈3.9 | **180–240 / 300** |
| Zamba2-1.2B | — | 300 |
| Nemotron-H-8B / 47B / 56B | ≈6.4 (56B) | 750–1800 |

**The Kimi Linear row is the load-bearing one.** It is ratio-matched to us — 27 sequence-mixing layers, 20 KDA + 7 MLA ⇒ ρ ≈ 3.9, essentially our topology — and reads roughly an order of magnitude hotter. **The difference is therefore attributable to output gating, not to hybridization ratio.** Qwen3.5's full-attention layers ship element-wise output gating (implemented in our own tree at `qwen35moe.cpp:349-354`), which the paper identifies as the dominant attenuator, and asymmetrically so: gating the full-attention layers "markedly attenuates" the spikes, while removing all GDN output gates produces "only a moderate increase". Across families the ratio trend does not hold at all — the sparsest-attention family measured shows the largest magnitudes, and the paper concedes magnitude "has no consistent monotonic relationship with parameter count" — so a ratio-based extrapolation to our stack is unsupported and only the direct Qwen3.5 measurement counts.

**Carry the caveat verbatim: these are UPPER BOUNDS on the plotted peak, read from the y-axis labels of Figures 19/20 — not tabulated values. The paper tabulates no peak magnitudes anywhere,** and its own Table 7 caption warns that comparisons are meaningful only within an architecture and scale.

**The value of this record is that it prevents future work, and it should be cited to close a line rather than open one.** The paper contains **no quantization experiment of any kind**: one related-work paragraph, four reference titles, no bit width, and critically **no median or typical-activation baseline anywhere**, so the max/median dynamic-range ratio — the one number a quantization argument needs — cannot be computed from it at any effort; the official repo independently confirms zero quantization code. Do not use it to move our KV-quantization posture in either direction. Two further cautions for anyone tempted: the phenomenon is measured in the **residual stream**, and in our architecture two RMSNorms sit between it and K (`qwen35moe.cpp:187` pre-attention RMSNorm, `:314` per-head QK-RMSNorm on K), so the honest prediction inverts the naive one — if anything leaks into a quantized KV cache it is **V**, which has neither norm nor RoPE, and the paper measures neither. And the gating-costs-retrieval result (NIAH-2 97.00 → 16.80, NIAH-3 63.60 → 5.00, perplexity flat at 13.78/13.80) is **single-run, single-seed 340M pretraining — an unbounded grep for "seed" returns zero and the bootstrap CIs resample inputs, not training runs**. Treat it as a strong hypothesis, not a result. `intake-1280#record`.

#### Why GDN-2 is declined, not merely unscheduled — the evidence half the state-size row above does not carry

The 2026-08-23 (evening) section states the cost shape correctly (1.0× state, ≈ +375.5 M always-active dense parameters ≈ +12.5%, derived from our GGUF header rather than measured). What it does not carry is **why the rule is declined on evidence rather than parked on compute**. The only independent matched comparison in existence — `arXiv:2607.07953`, ETH/CSCS, no shared authors, institution, harness or hardware, 350M/15B — puts **GDN-2 behind plain Gated DeltaNet in all four matched optimizer × stack pairs** (2.379 vs 2.356; 2.452 vs 2.433; 2.345 vs 2.321; 2.415 vs 2.397, every delta above that paper's own 1e-2 significance floor) and **~18% slower**, with KDA winning its sweep outright. The GDN-2 paper's own Table 3 has plain GDN beating it by **28.8 points at RULER S-NIAH-3 @4K** (60.6 vs 31.8) — the best recurrent model in that cell — a result its prose skips and its README drops by omitting the @4K column. And **it never runs the one control that would settle the margin**: it tests the Grazzi β ∈ [0,2] negative-eigenvalue variant *on itself* (Table 5, "no consistent gain at this scale") and never on its own plain-GDN baseline, so nobody knows whether a one-line change to GDN closes the whole gap. Counter-caveats, recorded so the decline is honest: the ETH study is a smaller-scale independent Megatron reimplementation with single runs, no seeds, and **no retrieval benchmark — precisely where GDN-2 claims its gain**. The disposition is *contested*, not refuted: **track, do not build**; the adoption signal to watch is `fla.models` gaining a `GatedDeltaNet2ForCausalLM`, not another paper. Its ggml delta is genuinely one relaxed assert (`GGML_ASSERT(src_beta->ne[0] == 1);`, `ggml/src/ggml-cpu/ops.cpp:10852`) plus ~4 lines, because channel-wise decay already ships for KDA and the HIP build globs `../ggml-cuda/*.cu` — **that documents an existing capability and must not be read as a proposal to open a port branch**. `intake-1281#record`.

#### SALA is O(N) memory at 8 KiB/token — it is not a bounded exact side-cache, and must not be filed as one

Extending the SALA row above with the fact most likely to be lost in a one-line summary: **SALA is not constant-memory.** Its 8 sparse layers retain the **full** KV cache — the paper names this the "sparse computation, dense storage" limitation and shrinks rather than solves it. Derived from the pinned config (8 layers × 2 KV heads × 128 head_dim × 2 for K+V × 2 bytes) that is **8,192 B/token = 8 KiB/token**, so 8 GiB at 1M and 16 GiB at 2048K, plus a constant ~48 MiB fp32 recurrent state. Against Qwen3-8B's verified 144 KiB/token that is an 18× KV reduction, which is what explains its OOM comparisons — but it is **O(N) with a small constant, not O(1)**. It therefore must **not** be filed under "bounded exact side-cache" alongside LTE and HOLA, whose entire claim is a *bounded* cache; conflating them imports a guarantee SALA does not make. Two supporting facts from the artifact: the sparse layers are **clustered, not interleaved** (indices 0, 9, 16, 17, 22, 29, 30, 31 — an adjacent pair at 16-17, an adjacent triple at 29-31, chosen by an algorithm and with the first and last layers deliberately unconverted), and below `sparse_config.dense_len` = 8192 SALA is a conventional dense-attention hybrid, so **every standard-benchmark number it reports was produced with the sparse layers running as full softmax**. `intake-1287#record`.

#### Two chunked-GDN traps that survive the 2026-08-22 correction

The `#24561` / `#26001` correction above stands unchanged and is not restated. Two things it does not say, both read firsthand from the frozen tree:

- **The log line `fused Gated Delta Net (chunked) enabled` is not evidence that a chunked kernel ran.** It is a **backend-agnostic graph-level probe message** (`src/llama-context.cpp:52-56`, defaulted on at `:250-251`), present in our own frozen v9, and our orchestrator logs carry it 14 times across ports on CPU builds — including on a port whose model is `general.architecture = qwen2` with **no GDN layers at all**. It means "this fused-op probe was not disabled". No chunked GDN kernel exists in **any** backend of v9 (ggml-cuda has only `gated_delta_net.cu/.cuh`, Metal only `kernel_gated_delta_net_impl`, Vulkan only `gated_delta_net.comp`, SYCL carries the same TODO, CPU is sequential). A second naming trap sits next to it: `ggml_compute_forward_gated_delta_net_one_chunk` (`ops.cpp:10995`) is a **thread work-partition** chunk over heads × seqs, not an algorithmic chunk over tokens.
- **`GGML_CUDA_GDN_STATE_BF16` narrows more than its own comment claims.** The file comment at `gated_delta_net.cu:4-8` says "only the HBM load/store of the state is narrowed". `dst` is typed `state_t` (`:23`), `attn_data = dst` (`:51`), and the attention output is written through `gdn_store<state_t>(attn_col * scale)` (`:121`, `:150`) — so **the lever narrows the attention OUTPUT to bf16 as well as the state**. It is default-off and byte-identical when off, so nothing is broken today; but this widens the blast radius of the standing rule that its 512-token coherence gate cannot see a long-prefill precision defect, and it is why stacking a chunked f16/bf16 kernel on top of it (two independent precision reductions on one op) is blocked rather than merely discouraged. `intake-1290#record`.

#### Our GDN op-test length coverage and geometry coverage are disjoint sets

The 2026-08-22 section records that "our own GDN correctness cases top out at 256 tokens". Read from the frozen tree at `0db32c06e3e5`, that understates the gap in the way that matters:

- `tests/test-backend-ops.cpp` holds **50** `test_gated_delta_net` **eval** cases — the ones that assert numerics — and the largest `n_seq_tokens` among them is **256**, at `test_gated_delta_net(GGML_TYPE_F32, 4, 64, 256, 1)`.
- The 512 and 1024 shapes exist **only** in `make_test_cases_perf()`. **Perf cases assert nothing.** Anyone grepping the file for "1024" will conclude we have coverage there; we do not.
- **Every eval case that reaches 64–256 tokens runs at `head_count = 4, head_size = 64`, while our production geometry — H = 32, d = 128 — appears in the eval set only at `n_seq_tokens = 1`. Long-token coverage and production-geometry coverage are disjoint sets, and neither one implies the other.**

Chunked-GDN numerical failures are reported in the 2048–8192-token band, **~8–32× above where our assertions stop**. This is why the numerics row (`G16` in [`log-linear-gated-deltanet-readiness.md`](../handoffs/completed/model-architecture-readiness-completed-20261107.md#track-log-linear-gated-deltanet-readiness)) leads with **new eval cases at 2048 / 4096 / 8192 at H = 32, d = 128** rather than with a benchmark: importing a chunked kernel and running the shipped shapes tests nothing, and would be a vacuous verification of exactly the kind this gap describes. Its gate is NMSE under the **unrelaxed** 1e-7 at every shape *or* byte-identical greedy output at every length — **a relaxed threshold is not a pass**, because relaxing it deletes the only signal the row carries. Any adoption is `llama.cpp-experimental` work under the four-step promotion workflow; **v9 is FROZEN and nothing above proposes touching it**. `intake-1290#record`.

#### Source References (2026-08-23 addendum)

- [`log-linear-gated-deltanet-readiness.md`](../handoffs/completed/model-architecture-readiness-completed-20261107.md#track-log-linear-gated-deltanet-readiness) — the ρ = L/L_FA record with the Appendix C.1 warning, the m-a-p `hybrid-4-1` correction, the GDN-2 state-vs-active-parameter rider, the `B9` decline, and the op-test coverage gap that shapes `G16`.
- [`multiscreen-attention-evaluation.md`](../handoffs/active/long-context-program.md#track-multiscreen-attention-evaluation) — the CoT-SFT amnesia hazard and `G1` probe contract (compiled in the 2026-08-23 evening section above, not restated here), and `Z12`, the zero-compute question of whether GDN-2's `b_proj`/`w_proj` can be low-rank factorized on the Kimi Linear `SSM_F_A`/`F_B` precedent already in our tree. **Z12-COMMIT is filed (2026-09-17):** the document that informs B9 (`epyc-inference-research/docs/gdn2-low-rank-static-analysis-2026-08-25.md`) is untracked on the research shared clone and on no ref, and must be committed; a verbatim copy (sha256 `5c3f5a42…d792`) is held in `/mnt/raid0/llm/backups/preserve-20260916/`.
- [`mi210-big-model-and-acceleration-roadmap.md`](../handoffs/completed/mi210-serving-program.md#track-mi210-big-model-and-acceleration-roadmap) — the one-assert ggml delta for a channel-wise gate, the `K == 1` selection constraint, `G15` (#24561 on MI210, with its `MIN_BLOCKS_PER_SM` occupancy trap) and `B5` (do not stack chunked on the BF16 state lever, with the attention-output correction).
- intake-1280#record, intake-1281#record, intake-1285#record, intake-1287#record, intake-1290#record in [the research index](../research/intake_index.yaml) — the dive-verified primary-source readings behind every figure above.

- [intake-1280](https://arxiv.org/abs/2608.12149) Massive Activations in Hybrid Linear Attention LLMs -- pre-attention spikes / inter-spike plateaus across 5 linear-attention architectures, 52 m-a-p checkpoints and 12 open checkpoints; defines rho = L/L_FA, so production 10-of-40 is rho = 4 (cite §2/Table 4, NEVER the self-contradicting Appendix C.1); measures Qwen3.5-35B-A3B directly and finds it the LEAST MA-exposed hybrid in the set (peak ~30 vs Kimi Linear 180-300 at ratio-matched rho ~ 3.9, Nemotron-H 750-1800), which pins the cause on FA output gating rather than ratio; contains NO quantization experiment, no bit width and no median, so no dynamic-range statistic can be derived from it
- [intake-1281](https://arxiv.org/abs/2605.22791) Gated DeltaNet-2: Decoupling Erase and Write in Linear Attention -- channel-wise erase/write gates at 1.0x recurrent state (H·d_k·d_v = 262,144 floats/layer, Appendix E.1, the paper's own control) but ~+375.5 M always-active dense params on our arch (~+12.5%, derived from our GGUF header); contested by arXiv:2607.07953 (ETH/CSCS) losing 4/4 matched pairs to plain GDN and ~18% slower, and by its own Table 3 (S-NIAH-3 @4K 60.6 vs 31.8); the beta-in-[0,2] control was run on itself but never on its baseline -- standing decline on evidence, not a compute block
- [intake-1285#record](https://arxiv.org/abs/2507.06457) A Systematic Analysis of Hybrid Linear Attention -- 60 matched m-a-p checkpoints + 2 transformer baselines built by the same (i+1) % N == 0 rule as our stack; LM accuracy insensitive to ratio (Table 6 spread 0.008) while recall is the sensitive axis; its recommended 3:1-6:1 band contains our rho = 4 under every reading, which is a reason not to revisit our topology and NOT evidence that 1/4 is optimal; do not cite "72 models", "nearly doubles RULER recall", or its vs-transformer margin
- [intake-1287#record](https://arxiv.org/abs/2602.11761) MiniCPM-SALA -- 9B sparse+linear hybrid, Apache-2.0, 8 of 32 layers block-sparse at clustered indices; linear half is constant-decay Simple GLA (NOT Gated DeltaNet) and memory is O(N) at 8 KiB/token (NOT a bounded exact side-cache -- do not file it alongside LTE/HOLA); the paper's "QK-Norm on all attention layers" is overturned by its own checkpoint (24 of 32, all linear); carries the CoT-SFT amnesia hazard (arXiv:2606.11052, HypeNet-9B NIAH-S2@256K 67.2% -> 9.4%, training-free QK-Restore fix)
- [intake-1290](https://github.com/ggml-org/llama.cpp/pull/26001) llama.cpp chunked Gated DeltaNet prefill kernels -- PR #24561 (CLOSED unmerged on maintenance grounds, CDNA/gfx90a by construction, keep_rs/MTP supported, maintainer-confirmed 5-10% E2E) is the only usable candidate here; PR #26001 gates on GGML_CUDA_CC_IS_NVIDIA and K == 1, which --spec-type draft-mtp never satisfies; the log line "fused Gated Delta Net (chunked) enabled" is a backend-agnostic graph probe present in our own v9 and is never evidence a chunked kernel ran; chunked adoption is a length-dependent fp regression against today's fp32 sequential kernel, and GGML_CUDA_GDN_STATE_BF16 narrows the attention OUTPUT as well as the state

- [`log-linear-gated-deltanet-readiness.md`](../handoffs/completed/model-architecture-readiness-completed-20261107.md#track-log-linear-gated-deltanet-readiness) — the 2026-08-12 gate firing and state-size inversion, the 2026-08-22 Gates 4/5 addendum and runnability blockers
- The page's own 2026-08-12 `### RETRACTED` section — the live sections above are reconciled to it, not to the original claim
- [`lightning-attention-port.md`](../handoffs/active/model-evaluation-queue.md#track-lightning-attention-port) — the GLA-path context (Ring-mini / SALA) that the corrected Summary's "matmul-rich parallel form" claims must be read against

### Compiled Update — 2026-09-03: G1 closes the #27442 cross-backend question — NOT reproducible on our frozen v9 CPU path

**Confidence: verified** — greedy, fixed-seed, cold-prefill trials with a self-hashed manifest; 10 of 10
trials agree.

#### Correction to the 2026-08-23 wave-2 entry

That entry called the #27442 empty-completion / hybrid-cache exposure a **live unknown** — "nobody anywhere
has tested any backend but Metal" — and deliberately left G1 uncompiled as open, compute-gated work. G1
executed on 2026-08-27 and the unknown is now a scoped negative result for our path. The earlier framing is
**superseded, not merely extended**.

#### The sweep and its result

Frozen v9 (`llama-completion` 10125 @ `0db32c06e`), frontdoor Qwen3.6-35B-A3B-MTP-Q8_0, greedy (`temp 0`,
fixed seed 27442), `cache_prompt=false` so every trial cold-prefills (v9 has no client-side
`--no-cache-prompt`), single sequence, no speculation. Five prompt lengths — **15,401 / 16,501 / 17,601 /
19,801 / 23,981 tokens** — crossed with two prompt classes: seeded pangram filler, and a meaningful document
ending in a real instruction.

**10/10 trials: the first sampled token was `248068` (`<think>`) on both classes at all five lengths.** A
valid EOS was never the first token, and no trial degenerated to an empty completion — the meaningful-prompt
arm visibly engaged the instruction rather than producing the upstream failure signature.

**Verdict: the #27442 empty-completion / hybrid-cache defect does not reproduce on our frozen v9 CPU serving
path** at these lengths, on either prompt class. This is also the only *greedy* trial that exists anywhere
against this defect; the upstream report and every prior discussion of it were sampler-`temp 0.3`,
uninstrumented, or Metal-only.

#### What it does not settle

The HIP GDN kernel is a **distinct implementation** still carrying a chunked-prefill TODO, so this CPU
result does not transfer to the MI210 serving path. B1 (repeat on HIP) is unblocked by this, but it remains
a choice rather than a requirement, and stays open.

**Transferable lesson:** an upstream defect report that cannot distinguish "never reproduced" from "never
tried the right test" is not evidence of safety. A small, deliberately designed boundary sweep — matched
prompt classes, several lengths bracketing the reported onset, greedy and fixed-seed, cold prefill — is
enough compute to convert a cross-backend correctness "live unknown" into a scoped, falsifiable verdict,
cheaply, before it silently gates every downstream hybrid/GDN decision.

#### Source References (2026-08-27 G1 boundary sweep)

- [`log-linear-gated-deltanet-readiness.md`](../handoffs/completed/model-architecture-readiness-completed-20261107.md#track-log-linear-gated-deltanet-readiness) —
  the G1 task result, trial design and manifest pointer (2026-08-27).
- [`frontier-f6-upstream-publication.md`](../handoffs/active/rocm-kernel-authoring.md#track-frontier-f6-upstream-publication) — the
  #27442 part-one artifact analysis this sweep completes; part two was recorded there as blocked on G1.
- `research/intake_index.yaml` `intake-1279#record` — the artifact-refuted upstream diagnosis (Metal-only,
  `n_prompt_tokens_cache = 0` on every request) that motivated the sweep.
- `data/g1-27442-20260827T1537Z/` — the self-hashed trial manifest; 10 claims ingested `Witnessed/Anchored`.

---

### Compiled Update — 2026-09-07: arXiv 2608.28444 is not evidence against ρ = 4 — it excludes our topology by construction

**Confidence: verified** for what the paper does and does not cover — its scope, exclusions, future-work
list and arms were read firsthand at Stage 2. **Third-party** for every number it reports; nothing here was
measured by us and none of it may gate a stack change under `MEASUREMENT.md`. **No v9 change is proposed.**
This is a **non-applicability record**: its whole value is preventing work.

#### The record

**arXiv 2608.28444 is NOT evidence against our ρ = 4 topology.** Four independent reasons, each sufficient
on its own:

- It **excludes hybrids with full-attention layers by construction** (Section 4). Our production
  architecture — 10 full-attention layers of 40 — is outside the paper's evaluated set, not a losing arm
  inside it.
- It **lists such hybrids as future work** (Section 5), which is the authors' own statement that the
  comparison has not been run.
- Its **abstract concedes that from-scratch training is out of scope**, so its arms are conversions, not
  matched pretrained models.
- Its **only Gated DeltaNet arms sit at MMLU chance** after a 0.1B-token Alpaca conversion (Table 5) — a
  conversion budget that cannot support any claim about GDN hybrid quality, in either direction.

Read for direction rather than for a verdict, it points the **same** way as
[arXiv 2606.15378](https://arxiv.org/abs/2606.15378): **full attention carries long-range retrieval.** That
is the position the 2026-08-23 (evening) section already records as the strongest published argument against
replacing our 10 full-attention layers, and this paper does not disturb it.

**The hazard is the title.** It invites exactly the citation this record refutes — someone reading only the
title will cite it as "SWA beats linear, so the GDN hybrid topology is wrong." It says no such thing about a
topology it declined to evaluate. Anyone about to cite 2608.28444 against ρ = 4 should stop here.
`intake-1340#04`.

#### Three declines, one reason

Our instrument **cannot apply a prefill mask** — frozen v9 evicts only inside the context-shift branch and
has no runtime window override — so none of the following can be made to bear on the question, and all three
are **declined**, not parked on compute:

| Declined | Reason |
|---|---|
| Reproduce SWA(64,4) | our instrument cannot apply a prefill mask |
| Implement a true runtime `n_swa` override | our instrument cannot apply a prefill mask |
| Treat 2608.28444 as evidence for or against the GDN hybrid topology | our instrument cannot apply a prefill mask |

The correct output of this paper is this record, not an investigation.

#### Source References (2026-09-07)

- `research/intake_index.yaml` `intake-1340#04` — the instrument-mismatch finding this record rests on, and
  the source of the four scope facts above.
- [`log-linear-gated-deltanet-readiness.md`](../handoffs/completed/model-architecture-readiness-completed-20261107.md#track-log-linear-gated-deltanet-readiness) —
  owner of the ρ = 4 record; carries the same rider.
- The 2026-08-23 (wave-2 addendum) section above — where ρ = L/L_FA and production ρ = 4 are established;
  not restated here.

### Compiled Update — 2026-10-06 (evening): on a hybrid model a context checkpoint is reusable only at or before the common prefix, and under Jet-Long it has never been seen to be reused

**Confidence: verified as observed in server logs (Qwen3.6-35B-A3B-MTP, CPU); the rule is read from the log lines, not from source; Jet-Long checkpoint reuse is a never-observed state, not a negative result.**

- **Rule.** Qwen3.6-35B-A3B is a gated-delta-net hybrid, whose recurrent state cannot be rewound token by token. The server keeps whole-state context checkpoints and, on a new request, tests each one against the common prefix: in the gate A logs a request sharing 157 tokens rejected the checkpoint at position 304 ("checking checkpoint with [304, 304] against 157") and restored the one at 153 (`n_past` 154, 63.1 MiB). A checkpoint beyond the common prefix is useless and is erased ("erased invalidated context checkpoint": 1881 lines across the logs searched, against 3 "restored" lines, one per gate A server). Practical consequence: prefix reuse on this family needs a checkpoint at or before the divergence point, and checkpoint spacing (`min spacing = 8192` in the Jet-Long test, 32 checkpoints by default) bounds how much prefill a restart saves. Do not plan prefix-cache savings for hybrids from the attention-only mental model.
- **Never observed under Jet-Long.** The save/restore test for the Jet-Long side cache (which `state_read` invalidates and rebuilds) was stopped at its first failure, so a checkpoint restore or slot restore with Jet-Long ON was never exercised; the crash is the small-ubatch abort recorded in [context-extension](context-extension.md). Treat "Jet-Long is safe with checkpoints and slot save" as unmeasured.
- **Spec-dec link.** The `n_rs_seq` setting selects between per-position recurrent snapshots (`n_rs_seq=4`, MTP and ngram+MTP arms) and checkpoint restore plus re-decode (`n_rs_seq=0`, the ngram-only arm: 220 restore lines against 0), which is also two different numerical paths; see [speculative-decoding](speculative-decoding.md).

Sources: [SAVE_RESTORE_TEST](../artifacts/yarn-ctx-20261006/jetlong/SAVE_RESTORE_TEST.md), [GATE_A](../artifacts/yarn-ctx-20261006/jetlong/GATE_A.md), [NO_DIVERGENCE](../artifacts/copyspec-20261006/NO_DIVERGENCE.md), [Oct 6 workspace-ec progress](../progress/2026-10/2026-10-06-workspace-ec.md).

### Compiled Update — 2026-10-07: prefill-only boundary checkpoints give the first observed hybrid prefix reuse

- v10 context checkpoints on a hybrid (GDN/recurrent) model land only at n-4 and n-16 of each prompt, so a follow-on turn that extends the prompt cannot restore one and does a full re-prefill (check (2) of the save/restore pre-test failed for this reason).
- A **prefill-only boundary request** closes the gap. On CPU 27B (fixed Jet-Long build, `-ub 16`, `--ctx-checkpoints 8`, `--cache-ram 8192`, DFlash2): a 3556-token prefix, then Q1 prompt_n 58 and Q1b prompt_n 74 (restored checkpoint 3539), then an extension prompt_n 2219.
- Slot save (280.8 MB, 70 ms) and restore (36 ms) into a fresh server: extension prompt_n equals the delta (2203), output byte-identical, DFlash2 acceptance 33/41 in both runs.
- Follow-on: HYBRID-PREFIX-REUSE (correctness on the serving port) in kv-unified-stack-rollout.md.

Sources: [pre-pause progress](../progress/2026-10/2026-10-07-workspace-ec.md), [SAVE_RESTORE_TEST](../artifacts/ec-wrapup-20261007/SAVE_RESTORE_TEST.md), [KV unified stack rollout](../handoffs/active/kv-cache-program.md#track-kv-unified-stack-rollout).

### Compiled Update — 2026-10-20: recurrent-state prefix caching in vLLM and llama.cpp, checkpoint-position lessons

**Confidence: external** (vendor PR and issue text, author-reported numbers, none reproduced here); the full synthesis is in [kv-cache](kv-cache.md#compiled-update--2026-10-20-hybrid-prefix-cache-survey-vllm-and-llamacpp-and-the-prefix-fork-recut).

- A recurrent state cannot be shared like attention KV: it is valid only at the exact position it was written, so every hybrid prefix-cache design reduces to where states are checkpointed. vLLM publishes one state at the final match-unit boundary (`intake-2061#record`), at a reactively discovered junction (`intake-2072#record`), or at a branch point under Marconi-style admission (`intake-2102#record`, `intake-2091#record`).
- With MTP/EAGLE the draft shifts the resume position by one unit; chunk end and published-state position must derive from one flag (`intake-2073#record`).
- Align-mode checkpoints materialised only at chunk ends give zero reuse for siblings that share less than the deepest chunk end; one fix stops chunks at every retained boundary (`intake-2108#record`, PR text says its branch is superseded).
- llama.cpp's slot file now persists context checkpoints and the draft state (`intake-2096#record`, upstream llama.cpp PR #30574), the upstream counterpart of the local prefill-only-boundary result recorded above.

Sources: [Progress 2026-10-20](../progress/2026-10/2026-10-20.md), [KV prefix fork and paged attention](../handoffs/active/kv-cache-program.md#track-kv-prefix-fork-and-paged-attention), [research intake index](../research/intake_index.yaml).

### Compiled Update — 2026-10-21: where the recurrent and hybrid `seq_cp` actually stand in our trees

**Confidence: verified (code read at four tagged revisions on 2026-10-20); no new measurement.** `llama_memory_recurrent::seq_cp` (`src/llama-memory-recurrent.cpp` 246-281, identical in v10 `ffc1bac82`, champion `dd3d9721c` and both KPF branches) ignores p0/p1 and makes the destination share the source's current tail cell, so a recurrent fork can only start at the source's current tail, not at an earlier junction. `llama_memory_hybrid::seq_cp` (152-155) calls both halves; the KPF branches add an attention-only share as a separate entry point and leave this one unchanged. `--cache-reuse` is force-disabled for recurrent memory. Checkpoints (pinned ones added only on the KPF branches) are therefore the only way to resume a hybrid model at an earlier boundary, consistent with the 2026-10-06 and 2026-10-07 findings above. The hybrid ubatch split is `split_equal(n_ubatch, !unified, n_rs_seq + 1)`. Always cite these lines with a tree tag (see the kv-cache page, 2026-10-21).

Sources: [KV prefix fork and paged attention](../handoffs/active/kv-cache-program.md#track-kv-prefix-fork-and-paged-attention) ("What already exists in our tree", KPF-DOC-1), [KV cache page](kv-cache.md), [Progress 2026-10-20](../progress/2026-10/2026-10-20.md).

### Compiled Update — 2026-10-31 (operator wiki sweep, workspace-58)

**Confidence: verified** for native correctness at the source gate (G16a) and diagnostic traces; G16 greedy A/B and keep-rs are open; no speed or promotion claim.

- **G16a closed: chunked log-linear GDN fires on MI210 for all eight H=32/d=128 cases.** All eight F32 cases passed at the unchanged 1e-7 NMSE gate (rc0, 1/1 tests). The T=2048/4096/8192 `n_seqs=2` variants each emitted `[gdn] chunked dispatch` with 512 blocks vs floor 312 (keep_rs=0, K=1) and five one-sequence controls also passed, with own-PID KFD/VRAM samples on the exact candidate HIP image. Raw logs expose no NMSE magnitudes, so none is recorded; G16b was not triggered, and G16 greedy A/B, keep-rs and champion integration stay open. ([source](../handoffs/completed/model-architecture-readiness-completed-20261107.md#track-log-linear-gated-deltanet-readiness))
- **INF-33 private fused_recurrent seam agrees with the CPU recurrence oracle.** Six CPU fixtures on pinned upstream 7f864415 (HGatedDeltaNet projections, short convs, gates, recurrent output) matched at rtol 3e-6, atol 2e-8, plus cache-continuation and refusal controls. Synthetic dimensions only: no Triton chunk-path, trained-checkpoint, ROCm or GGUF parity claim, and the checkpoint was not found locally. ([source](../progress/2026-10/2026-10-28-inf33-cpu-seam.md))
- **Bolt (Mamba/SSM hybrid) decode profile: 40-scan groups visible, per-op attribution unresolved.** The resegmented trace shows 97 observed groups of 40 SSM scans (94 in the steady sample); Bolt step busy is 20.51 ms against 33.92 ms server wall per step, versus Qwen3.8-27B plain 32.89 ms busy and 56.98 ms wall. In the frozen-v9 G15 table `gated_delta_net_cuda` was rank 3 at 16.69% of GPU time. These are diagnostics; no hardware-counter cause for Bolt's ~53 vs ~100 t/s gap vs Qwen3.6-35B-A3B Q8 is established. ([source](../progress/2026-10/2026-10-31-codex-ni-nemo-prof-reseg.md))

Sources: [log-linear-gated-deltanet-readiness](../handoffs/completed/model-architecture-readiness-completed-20261107.md#track-log-linear-gated-deltanet-readiness) · [G16a native](../progress/2026-10/2026-10-31-g16a-native.md) · [INF-33 CPU seam](../progress/2026-10/2026-10-28-inf33-cpu-seam.md) · [NEMO reseg](../progress/2026-10/2026-10-31-codex-ni-nemo-prof-reseg.md) · [AK-PM-16](../progress/2026-10/2026-10-30-codex-ni-ak-pm16-closeout.md)

### Compiled Update — 2026-11-01 (intake dive digest backfill, batch d, workspace-58)

**Confidence: verified** — 3 dive-verified intake entries whose Stage-2 results lived only as fields in `research/intake_index.yaml`. Each bullet cites the entry in `#record` form; the full claims, anchors and corrections are in the run digest linked per heading.


#### Run 2026-10-31, IDs 2546–2602 — [digest](../research/deep-dives/intake-digests/2026-10-31-ids-2546-2602.md)

- intake-2550#record (Qwenputer blog): DeepMind accuracy rows verified against the repo, but the claims that Qwen GDN layers act as RAM, NUPA 100% for the RISC-V model, and in-weights execution beating a tool are not carried (the tool arm matches or beats it, n=40). Integrated via autokernel-all-devices-all-dimensions.
- intake-2574#record (Qwenputer repo): stage-1 claims confirmed, with the exact write/read construction located in code; the GDN-as-RAM property is a statement about the gated delta rule structure with saturated alpha/beta, not a Qwen-specific finding. Integrated via autokernel-all-devices-all-dimensions and kv-prefix-fork-and-paged-attention.
- intake-2587#record (Hybrid models hide reasoning in RNN state): single-author, unreviewed blog with a single-task, small-seed result that beta<=1 GDN hybrids failed to generalise hidden state tracking; a CoT-monitorability note with no serving lever. Disposition knowledge_only; linked to cpu-decode-roofline-program.

### Compiled Update — 2026-11-01 (intake dive digest backfill, batch a+c+e, workspace-58)

**Confidence: verified** — 26 dive-verified intake entries whose Stage-2 results lived only as fields in `research/intake_index.yaml`. Each bullet cites the entry in `#record` form; the full claims, anchors and corrections are in the run digest linked per heading.


#### Run 2026-10-20, IDs 2063–2115 — [digest](../research/deep-dives/intake-digests/2026-10-20-ids-2063-2115.md)

- intake-2071#record (vLLM hybrid partial-hit RFC): partial hits plus tail checkpoint shipped; the spec-decode/async question is answered only by assertion in the RFC and resolved structurally in code. Verdict adopt_patterns; linked to kv-prefix-fork-and-paged-attention.md.
- intake-2072#record (vLLM Mamba junction-stop PR): junction-stop and prompt-bounded-publish mechanics usable for KPF-15/17 review; 0-of-84 figures are author-reported simulation only. Verdict adopt_patterns; linked to kv-prefix-fork-and-paged-attention.md.
- intake-2073#record (vLLM prompt-tail hit restore PR): lesson is a predicate mismatch with a measured cost; hit and TPS numbers are author-reported single runs, and the diff touches no drafter state. Verdict adopt_patterns; linked to kv-prefix-fork-and-paged-attention.md.
- intake-2074#record (vLLM stale Mamba spec blocks PR): failure class is publish-before-written with chunk-alignment-dependent trigger; counts are small-n and it is not a drafter-state bug. Verdict adopt_patterns; linked to kv-prefix-fork-and-paged-attention.md.
- intake-2075#record (vLLM Mamba align chunk PR): mechanism: a state is keyed at a position it was not captured at after a later chunk crossed the boundary; it is not evidence llama.cpp checkpoints are poisoned. Verdict adopt_patterns; linked to kv-prefix-fork-and-paged-attention.md.
- intake-2076#record (vLLM EAGLE resend boundaries PR): hazard: the last-logit cap and drafter drop are separate bounds, and stacking both on the identical-resend path costs a whole unit and can hit 0; the 64 figure was superseded. Verdict adopt_patterns; linked to kv-prefix-fork-and-paged-attention.md.
- intake-2077#record (vLLM hybrid Mamba prefix inconsistency fix): lesson: two independently correct safety bounds should be derived once in one helper, and a checkpoint grid resolved in one place for producer and consumer; no performance figure transfers. Verdict worth_investigating.
- intake-2078#record (vLLM mamba align + EAGLE test PR): section 3 is the clearest statement that a tail-only checkpoint cannot serve shared trunk plus private suffix; it is an unmerged test PR. Verdict adopt_patterns; linked to kv-prefix-fork-and-paged-attention.md.
- intake-2086#record (vLLM Kimi K3 prefix checkpoints PR): lessons: manager and worker share one validity predicate, key the checkpoint at the position actually captured, and a checkpoint step skipping scratch relocation creates unwritten registered blocks. Verdict adopt_patterns; linked to kv-prefix-fork-and-paged-attention.md.
- intake-2087#record (vLLM Mamba prefill checkpoints PR): splitting prefill at a state-capture boundary costs a second forward, which an in-kernel intermediate export avoids; TTFT figures are author single runs on Kimi-K3 and do not transfer. Verdict adopt_patterns; linked to kv-prefix-fork-and-paged-attention.md.
- intake-2088#record (vLLM Mamba state-block guard PR): records the failure class of a hash published at schedule time before the state is written, with abort as trigger; an unmerged AI-assisted draft validated on one machine. Verdict worth_investigating; linked to kv-prefix-fork-and-paged-attention.md.
- intake-2089#record (vLLM hybrid-Mamba e2e test PR 48970): closed, superseded test PR whose recall-based grading its author judged flaky; replacement #53189 should be checked instead. Verdict superseded.
- intake-2090#record (vLLM MTP prefix-caching accuracy bug): umbrella report whose 20% magnitude is the reporter claim only; fix attribution must come from the individual PRs. Verdict worth_investigating.
- intake-2091#record (vLLM Marconi-style admission PR): shared-prefix admission on hybrid caches is detected reactively and split at block_size floors; a design fact, with PR latency figures not a result for our fork. Verdict worth_investigating.
- intake-2092#record (vLLM hybrid prefix-cache 0% hit bug): the 0% figure is not current behavior: main with #37898 gets 40/64 on the same workload (author); residual issue is the block-granularity floor and detection lag. Verdict worth_investigating; linked to kv-unified-stack-rollout.md.
- intake-2099#record (vLLM hybrid MTP prefix-cache regression tests): not a ready logits oracle for KPF-17/18; only a few patterns copy over (cached-token-count invariant, same-engine cold control, live block size, boundary-straddling prompts). Verdict adopt_patterns; linked to kv-prefix-fork-and-paged-attention.md.
- intake-2100#record (vLLM align-mode never hits bug): not a corruption trigger and no evidence that priority scheduling disables align caching; useful only for which Mamba states exist in align mode; counts are third-party, one rig each. Verdict worth_investigating; linked to kv-prefix-fork-and-paged-attention.md.
- intake-2101#record (vLLM lost-shared-prefix metrics proposal): not landed behavior; value is a test pattern (negative control, per-request counter delta triad) and a hint that checkpoint retention is a policy knob; figures author-reported. Verdict adopt_patterns; linked to kv-prefix-fork-and-paged-attention.md.
- intake-2102#record (Marconi): cited only for the two-state admission rule and the recency + alpha*flop_efficiency utility; the 34.4x headline is against a per-block baseline we do not run. Verdict adopt_patterns; linked to kv-prefix-fork-and-paged-attention.md.
- intake-2106#record (llama.cpp hybrid checkpoint restore issue): the issue title and type differ from the surfacing description, and the proposed fix was rejected. Verdict superseded.
- intake-2108#record (vLLM Mamba align materialize PR 53479): overturned as a deliverable: PR is open and draft, and its own status comment says the branch is superseded pending #54076 and #54713. Verdict worth_investigating; linked to kv-prefix-fork-and-paged-attention.md.
- intake-2109#record (vLLM selective hybrid caching PR): confirmed in merged code: junction pinning, 3-tuple return from get_computed_blocks and reachable-boundary tails; one author retention claim narrowed. Verdict worth_investigating; linked to kv-prefix-fork-and-paged-attention.md.
- intake-2112#record (vLLM Mamba cache group block size fix): invariant: checkpoint cadence belongs to the recurrent state; DFlash never writes target blocks; the 0 to 100 percent reuse and -95 percent TTFT are not reproduced. Verdict adopt_patterns; linked to kv-prefix-fork-and-paged-attention.md.
- intake-2114#record (vLLM prefix_cache_retention_interval default PR): records the default change and its semantics (0 = latest replayable boundary only); the zero-reuse consequence is third-party single-setup. Verdict adopt_patterns; linked to kv-prefix-fork-and-paged-attention.md.

#### Run 2026-10-20, IDs 2191–2213 — [digest](../research/deep-dives/intake-digests/2026-10-20-ids-2191-2213.md)

- intake-2205#record (Qwen3.8-Next architecture design report): Dive harvested the inference-relevant mechanism set (QSA parameters, 4-branch Gated Residual read/write rule, n-gram placement, MTP acceptance) and confirmed the indexer-budget claim from intake-1945#record. Worth investigating; disposition monitor; handoffs cpu-decode-roofline-program and reasoning-compression.
- intake-2213#record (FlashQLA): Settled ops (chunked fwd/bwd only, no decode), algorithm (chunk 64, WY/UT, fused state carry, fp32 acc), vendor speedups with conditions and MIT licence; our v10 prefill is sequential on CPU and HIP. Monitor; handoffs mi210-big-model-and-acceleration-roadmap and cpu-prefill-compute-large-models.

### Compiled Update — 2026-11-23 (operator wiki sweep): hybrid-model prefix caching and position-independent caching (intakes 2758 to 2788)

- **Common principle across the replay family: log recurrent-layer inputs, recompute state, do not store state copies.** FrontierReplay (`intake-2758#record`, adopt-level relevance, integrated) shows that cutting prefill to obtain mid-prompt recurrent states inflates prefill scheduler steps 1.44-1.86x (1.05-1.09x on LongBench); 79-100% of reusable tokens end at an earlier turn boundary, so checkpoint positions are predictable at admission. Its split-free path logs inputs over a <=1024-token window and runs a state-only replay kernel that writes a bit-identical checkpoint; vs vLLM align mode it reports 1.11-4.26x goodput on one A800. The digest ties it to PR31669 and ReplaySSM ([digest 2026-11-21](../research/deep-dives/intake-digests/2026-11-21-ids-2752-2787.md), [FrontierReplay dive](../research/deep-dives/ak-intake-20261121/2611.26020v1.md)).
- **Approximate suffix replay wins only against a coarse checkpoint grid.** SuffixReplay (`intake-2765#record`, knowledge_only) replaces SGLang checkpoints with sparse anchors and replays the last k tokens; Qwen3.5-4B / Qwen3.6-27B-FP8 hold >=99% average task-score ratio at k=128 (single cells 88-95%), OLMo-Hybrid-7B needs k=512; in the SGLang-favourable case it is slower (174 vs 121 ms at 35K). Tail-Replay (`intake-2766#record`) replays the last 5% of cached FA-output hiddens from a zero state: 92.8-98.9% LongBench retained but OLMo cells drop to 78%; TTFT gains (9.1-14.3x at ~32K) are vs full prefill, not vs a checkpoint cache; a 4-page workshop note with no engine integration ([SuffixReplay dive](../research/deep-dives/ak-intake-20261121/2609.33477v1.md), [Tail-Replay dive](../research/deep-dives/ak-intake-20261121/2608.30310v2.md)).
- **Sparse Prefix Caching (`intake-2767#record`)** is exact checkpoint + exact suffix recompute, i.e. what llama.cpp's server already does (n_ctx_checkpoints=32 per slot) and what KPF-18 `checkpoint_at=[len(trunk)]` implements at one placement; its contribution is an O(NM) DP for checkpoint placement under a non-uniform overlap distribution. Evidence is thin (one layer group of Qwen-3.5-0.8B on an RTX 2080 Super) ([dive](../research/deep-dives/ak-intake-20261121/2605.05219v1.md)).
- **FlashStates (`intake-2772#record`, `intake-2787#record`, PDF entry `intake-2788#record`)** keeps a finished request's exact end state as a frontier checkpoint and lets a prefill chunk export one state per request per step (bit-identity contract: output and final state equal the no-export call; each exported state equals the cut-at-offset state). Export kernels are SM100-only; README numbers (2x B200, GLM-5.3-Flash NVFP4) are up to 3.02x decode / 3.14x prefill throughput. The PDF dive found in-chunk export was enabled only for the KDA backend in serving, so every GDN-model gain comes from end-of-request capture plus admission/eviction. For llama.cpp, whose checkpoint targets are known before the batch, export is structurally cheaper than input replay, but the route stays behind KPF-64-CUTS ([FlashStates repo dive](../research/deep-dives/ak-intake-20261121/flashstates-repo.md), [design doc dive](../research/deep-dives/ak-intake-20261121/flashstates-designdoc.md), [PDF dive](../research/deep-dives/ak-intake-20261121/flashstates-pdf.md)).
- **Position-independent caching (PIC) on GDN hybrids is approximate.** HYPIC (`intake-2774#record`, `intake-2783#record`): state composition is exact given identical layer inputs but drifts 8.92% rel L2 at depth on Qwen3.5-35B-A3B; GDN models land within +0.47/-0.56 points of full recompute at 8-token seams, TTFT 2.9-4.7x on 8xH20 SGLang; conv1d warm-up and seam exclusion match the in-house affine design (DESIGN.md sec 2.2/2.5). The code (SGLang v0.5.14 fork, Triton-only GDN, no ROCm, no numerical-exactness test) is released. LinearKV (`intake-2773#record`) finds a single cached last-chunk state ties exact composition on GDN models (gap <=0.013 Avg-F1); its headline collapse of exact composition is on Mamba-2 Granite, not Qwen. The NeurIPS "Bridging the Gap" HyPIC (`intake-2785#record`, monitor) is a different, abstract-only namesake (2x TTFT, no numbers) ([HYPIC dive](../research/deep-dives/ak-intake-20261121/2607.01299v3.md), [HYPIC repo dive](../research/deep-dives/ak-intake-20261121/hypic-repo.md), [LinearKV dive](../research/deep-dives/ak-intake-20261121/2608.11231v1.md), [neurips-152513 dive](../research/deep-dives/ak-intake-20261121/neurips-152513.md)).
- **Attention-only context-independent reuse does not transfer to hybrids.** KV Packet (`intake-2782#record`, monitor) recovers a mean 77.4% of full-recompute quality with trained header/trailer soft tokens, pure-attention models only; KVShareArena (`intake-2784#record`, declined) shows repair results do not transfer across receiver models and a cache from a different pretraining run costs up to 0.32 F1 ([KV Packet dive](../research/deep-dives/ak-intake-20261121/2604.13226v3.md), [KVShareArena dive](../research/deep-dives/ak-intake-20261121/2609.10266v2.md)).
- Quality evidence across all of these is task score (F1/ROUGE) only; none reports logits/KLD or token identity.

#### Source References (2026-11-23, operator wiki sweep)
- [digest 2026-11-21 ids 2752-2787](../research/deep-dives/intake-digests/2026-11-21-ids-2752-2787.md)
- [FrontierReplay](../research/deep-dives/ak-intake-20261121/2611.26020v1.md), [SuffixReplay](../research/deep-dives/ak-intake-20261121/2609.33477v1.md), [Tail-Replay](../research/deep-dives/ak-intake-20261121/2608.30310v2.md), [Sparse Prefix Caching](../research/deep-dives/ak-intake-20261121/2605.05219v1.md)
- [FlashStates repo](../research/deep-dives/ak-intake-20261121/flashstates-repo.md), [FlashStates design doc](../research/deep-dives/ak-intake-20261121/flashstates-designdoc.md), [FlashStates PDF](../research/deep-dives/ak-intake-20261121/flashstates-pdf.md)
- [HYPIC paper](../research/deep-dives/ak-intake-20261121/2607.01299v3.md), [HYPIC repo](../research/deep-dives/ak-intake-20261121/hypic-repo.md), [LinearKV](../research/deep-dives/ak-intake-20261121/2608.11231v1.md), [Bridging the Gap](../research/deep-dives/ak-intake-20261121/neurips-152513.md), [KV Packet](../research/deep-dives/ak-intake-20261121/2604.13226v3.md), [KVShareArena](../research/deep-dives/ak-intake-20261121/2609.10266v2.md)

### Compiled Update — 2026-11-24 (operator wiki sweep, autokernel slice): GDN snapshot-slot contract and C21 fused tree GDN

- **Snapshot-slot contract.** `ggml_gated_delta_net` guarantees only slot 0 when n_tokens > K; chunked-path backends (CUDA MMA, HIP RDNA3.5 and CDNA) may skip other slots. The in-house CDNA chunked kernel materialises the last K tokens as single-token chunks, and C21 whole-output tests (K=4/9 to n=2048, K=8..17) compare slots 1..K-1 and passed 25/25 on ROCm0. Do not port the upstream view restriction, because spec-decode rollback reads tail slots (intake-2867#record; [dive](../research/deep-dives/intake-ak-1124/intake-2867-pr32820.md)).
- **C21 fused tree GDN** uses K=1 or K=T at T<=16 and never depends on slots >0 in the n_tokens>K regime; chunked dispatch needs n_tokens>=64 (same dive). DTREE-GDN-BATCH stays unticked until the C21 fold lands ([progress](../progress/2026-11/2026-11-24-autokernel.md)).
- **GDN census terms.** 27B GDN recurrence is about 30 us/call at M=8 (56 at n=16) for about 1.46 ms/fwd, implied bandwidth about 200 GB/s with approximate bytes; GDN projections sit at 906-976 GB/s ([census](../docs/design/mi210-served-kernel-bandwidth-census-20261122.md)).

#### Source References (2026-11-24, operator wiki sweep, autokernel slice)
- [PR 32820 dive](../research/deep-dives/intake-ak-1124/intake-2867-pr32820.md), [bandwidth census](../docs/design/mi210-served-kernel-bandwidth-census-20261122.md), [progress 2026-11-24](../progress/2026-11/2026-11-24-autokernel.md), [v11 manifest](../docs/reference/kernel-manifests/llama-v11-manifest.md)

### Compiled Update — 2026-12-06 (intake Dec 5 dives): routed dual-memory attention, conversion-to-hybrid recipes, gather-and-aggregate heads
**Confidence: inferred.** All models below are trained from scratch or small; none is a Gated DeltaNet conversion of a model we serve. intake-3529 (Hybrid-Recast) is stage1-unverified (PDF read by hand), so no numbers from it are carried here.
- **Ark (`intake-3530`) cannot be bolted onto a frozen model, and its code is not out.** A per-(token, layer, KV group) router keeps an entry in a packed KV cache or folds it into a normalized linear state; trained from scratch only (400M/15B to 2B/200B tokens). Forcing all entries into the KV cache halves FDA (71.9 to 35.7) and SWDE (53.8 to 27.8), so the memories co-adapt. At 2B on RULER NIAH-MK2 8K it scores 15.6 vs 46.2 for a NoPE Transformer. Author-reported 64K decode 3.8x vs FA-4 and 1.8x vs GLA 1:4 (one H100, batch 8); a byte model here predicts 4.47x and 1.34x, so the FA baseline is not crippled. The "-90% memory" is element counts at 8K. `goombalab/ark` (`intake-3531`) was empty on 2026-12-05 (size 0, no license). Cheapest bridge for us would be a learned write-time eviction probe, which competes with the deployed Expected Attention rather than adding a fold. Raven (`intake-3546`): routing-slot memory (M=256, K=32); the claim that its hybrid "consistently outperforms SWA-RoPE" fails in its own Table 4 (400M FDA 68.1 vs 64.2; 800M NIAH-1 at 64K 69.0 vs 55.4). ([w1h-ark-raven-hybrid-recast](../research/deep-dives/intake-20261205-dec5/w1h-ark-raven-hybrid-recast.md))
- **Retrieval concentrates in a few heads, but only trained-from-scratch or small-model evidence exists.** Retrieval-Aware Distillation `intake-3557` converts Llama-3.2-1B/Qwen2.5-1.5B keeping the top 10-20 heads (10 heads, 2% of 512, gives coverage 95.0; SWDE 71.1 vs 78.6) at a cost of 12B tokens on 8xH100; long-context retrieval was not measured. Local conversion estimates here: about 14 days for a 1B student and about 311 days for a 27B on one MI210 (estimates at an assumed 40% of peak). HAM `intake-3558` trains from scratch (800M, 50B tokens) and loses long-needle recall (22 vs 92 at 16K). Gather-and-Aggregate `intake-3565` shows 10-20 heads govern retrieval in Transformers and Zamba2 hybrids (nine heads zeroed: MMLU 64.3% to 34.9%), not Gated DeltaNet; per-head ablation on short KV-retrieval prompts is the cheap probe, and a 16-global-layer probe on the 27B is a monitor. ([w2d-photon-critique-hybrid-distillation](../research/deep-dives/intake-20261205-dec5/w2d-photon-critique-hybrid-distillation.md), [w3b-vosti-code-margingate-asyncrl-ga](../research/deep-dives/intake-20261205-dec5/w3b-vosti-code-margingate-asyncrl-ga.md))
- **Our 27B hybrid already holds KV in only 16 global layers at 64 KiB per token (BF16, derived from handoff constants: 16 x 4 KV heads x 256 dim),** smaller than a converted Qwen3-8B hybrid's 76 KiB per token, so Hybrid-Recast-style conversion (4.9e20-7.4e20 FLOPs; 79-118 days on one MI210 by estimate) is knowledge-only. ([w1h-ark-raven-hybrid-recast](../research/deep-dives/intake-20261205-dec5/w1h-ark-raven-hybrid-recast.md))

#### Source References (2026-12-06, intake Dec 5 + Dec 6 dive compile)
- [w1h-ark-raven-hybrid-recast](../research/deep-dives/intake-20261205-dec5/w1h-ark-raven-hybrid-recast.md) — dive write-up cited above
- [w2d-photon-critique-hybrid-distillation](../research/deep-dives/intake-20261205-dec5/w2d-photon-critique-hybrid-distillation.md) — dive write-up cited above
- [w3b-vosti-code-margingate-asyncrl-ga](../research/deep-dives/intake-20261205-dec5/w3b-vosti-code-margingate-asyncrl-ga.md) — dive write-up cited above

### Compiled Update — 2026-12-29 (S2 `antigravity-cpu-v12`, native `llama.cpp` `LLM_ARCH_MOBIUS_FLASH` GDN recurrence & parity)
- **Native C++/HIP `LLM_ARCH_MOBIUS_FLASH` (`MOBIUS-FLASH-LLAMACPP-IMPL-1`, `EIR@6005f8359`, CPU + `gfx90a` `542/542` targets):** Implemented `mobius-flash` directly in `llama.cpp` (`src/models/mobius-flash.cpp`, `tools/mobius-eval/`, BF16/Q8_0/Q4_K_M + F16 LoRA converters) over `32` single-copy weight layers executing `44` logical slots (`3`-block FP32 half-step recurrence, `14/14` fail-closed contract checks verified rejected). Achieved **`30/30` argmax match** vs pure PyTorch `CPU_FP32` on **both** Zen 5 CPU (`BF16` `max_dp 6.07e-4` Base / `3.90e-4` Arm C LoRA) and native MI210 (`-ngl 99`, S1 verified `BF16` `1.39e-4` Base / `5.30e-4` LoRA, `61.4 ms` at `p=128`; `Q4_K_M` `4.80 GiB`, `max_dp 0.00739`). ([routing-program](../handoffs/active/routing-program.md), [2026-12-29-s2-cpu-v12](../progress/2026-12/2026-12-29-s2-cpu-v12.md))
- **Two load-bearing wire invariants for looped Qwen3.5 GDN hybrids in `llama.cpp`:**
  1. **GDN value-head broadcast permutation:** PyTorch groups `32` value heads as `2` adjacent heads per key head, whereas `llama.cpp` `qwen35.cpp` broadcasts tiled `[0..15, 0..15]`; permuting value heads (`[0,2,4,...,30,1,3,...,31]`) offline in the GGUF/LoRA converters across `attn_qkv`, `ssm_conv1d`, `attn_gate`, `ssm_alpha`, `ssm_beta`, `ssm_a`, `ssm_dt`, `ssm_out` (and their LoRA A/B factors) yields exact runtime parity with zero C++ overhead. ([2026-12-29-s2-cpu-v12](../progress/2026-12/2026-12-29-s2-cpu-v12.md))
  2. **`prefix_bidir` vs `full_bidir` attention:** Single-call `llama_decode(all_tokens)` runs `full_bidir` (up to `0.0455` prob drift vs production `prefix_bidir` where state never attends to question); exact production `prefix_bidir` is achieved natively in `llama.cpp` via two sequential `llama_decode(state_tokens)` + `llama_decode(question_tokens)` calls under `LLAMA_ATTENTION_TYPE_NON_CAUSAL`. ([routing-program](../handoffs/active/routing-program.md), [k1_mobius_contracts](../research/deep-dives/intake-20261229-dec29/k1_mobius_contracts.md))

#### Source References (2026-12-29, S2 `antigravity-cpu-v12` GDN / MOBIUS-1 Flash slice)
- [2026-12-29-s2-cpu-v12](../progress/2026-12/2026-12-29-s2-cpu-v12.md) — `MOBIUS-FLASH-LLAMACPP-IMPL-1` (`EIR@6005f8359`) parity & build receipt
- [routing-program](../handoffs/active/routing-program.md) — `MOBIUS-FLASH-LLAMACPP-LOOP-CONTRACT-1` & `MOBIUS-FLASH-LLAMACPP-PROMOTE-1`
- [k1_mobius_contracts](../research/deep-dives/intake-20261229-dec29/k1_mobius_contracts.md) — MOBIUS-1 Flash architecture & loop contract analysis
