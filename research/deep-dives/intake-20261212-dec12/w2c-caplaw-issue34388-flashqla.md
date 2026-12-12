# W2c — Capacity-Law Simulator, llama.cpp #34388 Multi-GPU Prompt Starvation, FlashQLA (GDN context parallelism)

Wave-2 literature expansion, 2026-12-12. Surfaced from intake-3917 (capacity-law), intake-3928 (multi-GPU prompt graphs), intake-3930 (GDN kernels).
Local refs: llama.cpp `fdfabc802` (v12) / `3443d45ce` (s1-v13-candidate); handoffs at `d740a2bd7`.

| ID | Source | Verdict | Relevance |
|---|---|---|---|
| intake-3968 | `Shriniwas410/capacity-law-serving` @ `d8a3289d` (repo, MIT) | reference_only | medium |
| intake-3969 | llama.cpp issue #34388 (CUDA graphs for split-model prompt ubatches) | investigate | high |
| intake-3970 | FlashQLA arXiv 2611.32039v1 (full HTML read incl. App. B–E) | investigate | medium-high |

---

## 1. intake-3968 — capacity-law-serving (Paper 2A, Qwen3-235B-A22B on 32 GB RAM)

### What the simulator actually does (`measurements/g2a_prefetch_235b.py`)
- **Trace format:** `measurements/traces/{code,general,math,medical}.npz`; key `experts` is int array **(L=94, T=2048, k=8)**, plus a `meta` JSON string (`model`, `top_k`, `num_experts=128`, `n_moe_layers=94`). Produced by `llama-moe-trace/moe-trace.cpp`, an eval-callback that matches tensor names `ffn_moe_topk-<layer>` exactly (and avoids `ffn_moe_topk_stream-`). It copies the non-contiguous top-k view row by row. Weights are not modified. Traces are greedy single-stream decodes, so they are **decode-only routing**.
- **Cache scope:** an independent cache per layer, with `cap = round(cap_frac*128)` and cap ∈ {8, 12, 16, 32}. Misses are summed over layers per token (752 loads/token).
- **Policies:** `lru` (list, MRU at tail), `static` (freq-pin top-cap), `belady` (full OPT), `belady_W8` (OPT that treats next-use > t+8 as ∞).
- **Prefetch semantics (`lru_with_prefetch`):** for each token, demand-insert the token's 8 experts first. Then prefetch `extra` through the **same `insert()` call**. **Prefetch always admits:** it charges a slot and evicts the LRU tail ("Demand-MIN / ISCA'18" framing). There is **no bypass / staging / non-charging arm.** The objective counts **demand misses only**; prefetch loads are reported separately (`prefetch_loads_per_tok_mean_layer`) and are not added to I/O.
  - `lag1` = re-insert the current set (a no-op by construction).
  - `lag2` = current set ∪ previous token's set.
  - `oracle_next` = the true t+1 set (non-causal).
- **Gate G2a:** the lag-2 recovery fraction of the (LRU − OPT_W8) gap at cap 12.5% (16 experts) must be ≥10%.

### Results (verified in `g2a_235b.json`)
At cap 16, LRU is 279.8 to 348.4 misses/tok, OPT_W8 is 179.4 to 232.5, lag-2 equals LRU **exactly** in all 4 domains, and oracle-next is 22.7 to 27.8. At cap 8 and 12, lag-2 is worse than LRU: code goes 490 → 638 at cap 8 (recovery −0.94) and 351 → 411 at cap 12 (−0.52).

### Dive correction (important for D03)
The headline "lag-2 recovers 0%" is **structurally vacuous at the gated cap**. Lag-2 only refreshes recency for experts used at t and t−1. With cap = 16 = 2·k, LRU already holds exactly the union of the last two tokens' sets, so every lag-2 insert hits and `pf_loads` is 0. Lag-2 is "recency reinforcement", not a *prediction* of t+1. The result shows that **re-touching past sets cannot beat LRU**. It does **not** show that causal prediction of t+1 (hidden-state / router-lookahead / draft-supplied) fails. Two further caveats:
1. Oracle-next "ceiling" (~280 → ~23) is a **latency-hiding** ceiling, not a byte-reduction ceiling. The prefetch loads (~3.7–4.8 per layer per token) are excluded from the objective.
2. OPT_W8 ≈ OPT (e.g. 179.4 vs 175.5). An 8-token lookahead captures essentially the whole Belady gap, and that is the regime a draft model provides.

### Refinement of `D03-PREFETCH-RECONCILE-1` (DS41F 468B MXFP4 dual-MI210 + host cache)
- Keep the "charged prefetch" arm, but add the missing **bypass** arm: prefetch into a staging buffer that is promoted only on demand hit, with no eviction from the resident set. Add an **admit-on-second-touch** arm. Without these, a charged-admit replay can only reproduce F12's negative result.
- Replace lag-2 with a real causal predictor arm, and only with real inputs: a next-layer router on the current hidden state, or a draft-model lookahead. Report demand misses **and** total bytes moved (prefetch traffic included), because the D03 kill rule is on net benefit.
- Do not transplant numbers. Qwen3-235B has 128 experts, top-8, 94 layers; DS41F routing must come from our own traces. The trace format (L,T,k npz + meta) is cheap to adopt as the interchange format for our replay.
- Per-layer-independent caps match our per-layer ClassLRU scope. Their simulator has no cross-layer shared budget, and ours should test both.

### Hardware principles
| Principle | MI210 (2×, HBM 64 GiB each) | Zen 5 EPYC 9655 |
|---|---|---|
| Union demand U(k) > slots ⇒ extra I/O waves | Relevant only if experts stream over PCIe Gen4 (~25 GB/s/dir) into HBM; DS41F MXFP4 is resident, so this applies only to an over-HBM model | Relevant for mmap/NVMe streaming; our 1.13 TB DDR5 holds the models, so streaming is not the bottleneck |
| Prefetch that charges slots evicts the next token's needs at small caps | Applies to any HBM expert cache with host fallback | Applies to L3/NUMA-local expert replicas (384 MiB L3 is too small for expert caching; the principle maps to NUMA-node replica sets) |
| Lookahead ≈ 8 tokens captures OPT | A draft or MTP head supplies this for free in spec-decode | Same |

---

## 2. intake-3969 — llama.cpp #34388 (opened 2026-12-11, `--(by claude)` footer, status Backlog)

### Profile & root cause
- Setup: `-sm layer`, Qwen4-35B-A3B Q8_0, 4× V100 NVLink, driver 550.144.03 / CUDA 12.4. Prompt ubatches run eagerly because the KV cache grows, so graph properties change on every call, warmup never completes, and `use_cuda_graph` stays false.
- With eager launches, the CPU **blocks in `cudaLaunchKernel` once ~960 kernels are queued on one GPU**. The single host thread then cannot feed the other GPUs, so they idle.
- nsys, 32k prompt, 2 GPUs: 5.98 s of 7.12 s inside `cudaLaunchKernel` (143 µs/launch vs 4.7 µs); GPU idle 26% / 37%. `CUDA_SCALE_LAUNCH_QUEUES=4x` (#19042) had no effect.
- Prototype results:
  - 4 GPUs: pp8192 3395 → 3915 and pp16384 2813 → 3554 at `-ub 2048`; pp8192 3306 → 4781 at `-ub 512`.
  - 2 GPUs: pp16384 1976 → 2436.
  - Perplexity is identical (6.1180).
  - The first prompt is slower because of graph build.
- **Second root cause (hybrid models):** the first ubatch of a sequence emits a recurrent-state clear (`ggml_fill_inplace` on a zero-sized view later). Topologies therefore alternate between 331 and 313 nodes, and each re-instantiation costs 26–105 ms CPU. The fix keeps ≤4 executables per graph chunk and tries `cudaGraphExecUpdate` against each kept executable before instantiating a new one.
- Scope of the proposal: prompt graphs (matmul ≥256 tokens), from the 2nd call, **only on GPUs that received a tensor from another GPU**, VMM pool only, **CUDA only (not HIP or MUSA)**. Opt-out via `GGML_CUDA_DISABLE_PROMPT_GRAPHS=1`.

### Local overlap
`3443d45ce` `ggml-cuda.cu:7701` carries the **same warmup rule**: two calls without a property change. HIP adds more invalidators: `fa_asm_sig`, `gdn_sublayer_mode`, `ink2_fuse_mode`. Our 2×MI210 `-sm layer` prompt path is therefore also eager. Our GDN-hybrid models (Qwen4-35B-A3B, Qwen3.x) hit the same 2-topology alternation. DS41F (MLA/MoE, not hybrid recurrent) should not alternate, but it grows KV the same way. kv-cache-program already records alternating HIP-graph topologies (KVU-16h). Upstream will not ship this for HIP, so `D05-HIP-RECEIVER-PROMPT-1` remains ours.

### Refinement of `D05-HIP-RECEIVER-PROMPT-1`
1. **Measure the mechanism first.** Use rocprofv3 `--hip-trace --kernel-trace` per device and report:
   - the `hipLaunchKernel`/`hipModuleLaunchKernel` host-time distribution (p50/p99);
   - the in-flight kernel count per device at the onset of blocking;
   - per-GPU idle fraction.

   The ROCm queue-depth threshold is unknown; 960 is a CUDA/driver-550 number. The existing >5%-of-prompt-time gate stays.
2. Under `-sm layer`, the receiving stage on ROCm1 waits on the hand-off copy. Starvation would appear as ROCm0 idle gaps while the host is stuck launching ROCm1 work, or vice versa.
3. If GO, copy the design: a bounded executable cache (≤4, matched by successful `hipGraphExecUpdate`, not by key), prompt-shape-only, opt-out env. Account first-request instantiation cost separately, since the issue saw 26–105 ms per instantiation on CUDA.

### Hardware principles
| Principle | MI210 | Zen 5 |
|---|---|---|
| Host launch-queue backpressure serialises multi-device feeding | Likely present (single host thread drives both HIP streams); threshold unmeasured. Mitigations: graphs, or one host thread per device | N/A to compute. Host-thread pinning matters: ROCm0→NUMA1, ROCm1→NUMA2 per [host] memory |
| Graph re-instantiate cost ≫ update cost | hipGraphInstantiate cost on ROCm 7 is unmeasured locally for prompt-sized graphs. The DF2-HIPGRAPH-VERIFY-1 decode numbers are not transferable | — |
| Topology-alternation caches | Applies to the GDN hybrid state-clear node | — |

---

## 3. intake-3970 — FlashQLA (Alibaba/ZJU; TileLang; code at github.com/QwenLM/FlashQLA)

### Mechanisms (full read)
1. **Boundary-state preprocessing (KCP baseline).** The chunk update is affine, S_c = M_c S_{c−1} + E_c. Each partition does a zero-state rollout to get S̃ and a cumulative M. A sequential correction then fixes the input states, and all partitions run the main pass in parallel. In FLA KCP, preprocessing is 50.8% of forward time (8 GPUs, 1M tokens).
2. **Decay-aware preparation (approximate).** Each (boundary, head) gets a decay window K from cumulative log-gate sums, with TOL = e^−10. Strong-decay heads use a truncated zero-state rollout over only the last K chunks and skip M accumulation. In the measured models, 66.9% (Qwen3.8-27B) and 80.7% (Qwen3.8-2.4T-A95B) of heads have windows < 8K tokens. This is **not exact**: truncation error is bounded by e^−10 times the M̄ products. The paper gives only "limited numerical error in practice", with no KLD/PPL table.
3. **Auto CP.** Per-kernel latency is modeled as t = a·depth + b·CTAs + c, fitted by least squares from 4 measurements. Candidate partition lengths l_max ≈ H·ΣL / (w·N_sm) are searched near wave boundaries, and CP is enabled only if the predicted time is lower. It picks the oracle configuration in 94.4% of inference workloads with 0.15% mean regret.
4. **Dual CP.** Intra-card summaries are composed into inter-card summaries, then an all-gather and a hierarchical correction run. Preprocessing drops from 8.617 to 1.907 ms; there is 6.45× strong scaling at H = 16.
5. **Kernel design.**
   - Gate-independent inverse A' = (I + StrictLower(B K Kᵀ))⁻¹, with A = Γ A' Γ⁻¹.
   - Transition update M̄ ← M̄ − Kᵀ A' B K M̄, accumulated in FP32 with low-precision matmuls; the gate is tracked in the log domain.
   - Chunk-level fused KKᵀ + WY solve.
   - Fused recurrence + output.
   - Producer/consumer warp specialisation.
6. **Results.**
   - Single GPU: forward 1.7–3.1×, backward up to 4.4× vs FLA.
   - Real Qwen3.8-2.4T-A95B, TP8: 3.25× at 32K and 3.56× at 64K, but end-to-end TTFT only ~5%.
   - Optimisation breakdown: 1.45× from kernels alone → 2.81× with intra-CP → 3.67× with decay-aware → 14.30× with 8 GPUs.

### Scalar gate is the enabler (dive note)
The Γ-factoring and the log-domain gate separation need a **scalar per-head gate** (GDN1). KDA's channel-wise gates are explicitly out of scope ("FlashQLA focuses on GDN"). Our `gated_delta_net.cu` chunked path is also "Non-KDA", so it matches.

**Numerical caveat:** A = Γ A' Γ⁻¹ reintroduces 1/γ inside a chunk. Our C8-6 kernel deliberately exponentiates only bounded differences G_t − G_s ≤ 0 ("no 1/G, no overflow"). Porting the factorisation to fp32 on gfx90a needs a γ_min clamp or a check of the per-chunk dynamic range. Strong-decay heads are exactly the ones whose Γ⁻¹ blows up within 64 tokens.

### Local overlap (`3443d45ce` `ggml-cuda/gated_delta_net.cu` C8-6-GDN-CHUNKED; CPU `ops.cpp` chunked GDN)
- We already have:
  - kernel 1 `gdn_ch_prep`, parallel over (chunk, head, seq);
  - kernel 2 `gdn_ch_scan`, sequential over chunks with blocks over (head, seq, 16·NCT v-columns);
  - chunk 64, fp32 MFMA `v_mfma_f32_16x16x4f32`.
- **v-column splitting is an exact extra parallel axis that FlashQLA does not use.** S's v-columns are independent. For a 32-v-head model at d_v = 128 / NC = 16 this gives 256 scan blocks vs 104 CUs (≈2.5 waves) already at batch 1. Intra-card CP's main payoff (low H per GPU under TP) is therefore smaller for us. We do not run TP; `-sm layer` keeps all heads on each card.
- Inter-card Dual CP does **not** apply to `-sm layer`: layers are split, not sequence, and GDN layers live wholly on one card.
- The residual opportunity is the **sequential scan length** at 32K–128K single-sequence prefill. Its share of TTFT is unmeasured, and the paper's own e2e gain is only ~5%.

### Hardware principles
| Principle | MI210 gfx90a (wave64, 104 CUs, 64 KB LDS) | Zen 5 EPYC 9655 (96C, NPS4, AVX-512) |
|---|---|---|
| Affine state summaries → sequence-parallel recurrence (exact CP) | Applicable as a 2–4-partition intra-card split of `gdn_ch_scan`. A 128×128 fp32 M per partition-head is 64 KB, which is the entire LDS, so M must live in registers/HBM, and M accumulation costs ~1 extra matmul per chunk. Worth it only if the scan has < 1 wave of blocks | **Most promising venue**: 96 cores ≫ heads×col-blocks for single-seq long prefill. Partition the sequence across CCDs, compute S̃/M per partition in L2-resident tiles (M 64 KB fp32 fits in the 1 MiB L2), then a short sequential correction. NPS4: keep each partition's K/V on its local node |
| Decay-aware truncation (approximate, TOL e^−10) | Cuts prep cost for strong-decay heads. Lossy, so it must pass our KLD-vs-A/A floor gate per [faster ≈ quality] | Same; the cheaper prep helps the CPU most, since the CPU is compute-bound in prefill |
| Gate separation + FP32-accumulated M̄ | We are fp32-MFMA end to end already, so the low-precision rounding problem is absent. bf16 MFMA prep would need this trick | AVX-512 BF16 dot plus fp32 accumulators; the same additive update form applies |
| Wave-aware partition choice (l_max ≈ H·L/(w·N_sm)) | Use N_sm = 104 CUs; occupancy is wave64-limited by LDS/VGPR. The latency model (a·depth + b·CTAs + c) is portable and cheap to fit | Replace N_sm with cores per NUMA node (24) |
| Producer/consumer warp specialisation | gfx90a has no TMA/async-copy warp specialisation like Hopper; emulate with LDS double-buffering only. Low value | N/A |

---

## Proposed tasks (summary)
- **D03-PREFETCH-RECONCILE-1 (refine):** add bypass/staging and admit-on-2nd-touch arms, plus byte-inclusive accounting; drop lag-2 as the "causal" representative. Kill unchanged.
- **D05-HIP-RECEIVER-PROMPT-1 (refine):** rocprofv3 host-launch blocking profile on 2×MI210 `-sm layer` (Qwen4-35B-A3B hybrid and DS41F); ≤4-executable cache design if GO.
- **GDN-SCAN-SHARE-PROBE-1 (new, S1+S2):** measure the `gdn_ch_scan` / CPU chunked-scan share of TTFT at 32K/64K/128K single-sequence. Exact sequence-CP is a prototype only if the scan is >15% of TTFT.

Artifact audit: clean. capacity-law-serving @ `d8a3289d` is MIT (LICENSE checked). The repo has no install hooks, network fetches, or obfuscated payloads in the inspected Python/C++ (the simulator is pure numpy; `moe-trace.cpp` is a read-only eval-callback). The shell helpers hardcode the author's WSL paths and are not to be executed. The `engine/patches/*.py` files rewrite a llama.cpp tree and were not run. Issue #34388 ends with a `--(by claude)` footer, meaning the text is AI-authored and the numbers are self-reported and unreviewed upstream. FlashQLA is an arXiv HTML read only; its code repo is not cloned or audited. No prompt-injection content was found in any fetched text.
