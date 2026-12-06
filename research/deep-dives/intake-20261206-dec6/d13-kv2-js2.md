# d13-kv2-js2: KV^2 (intake-3601) and JS^2 (intake-3602)

Dive date 2026-12-06. Lane head 5d731fe. Sources: ax-2610.03198 (arXiv v3 HTML), ax-2611.38629 (arXiv v2 HTML), both read in full from disk.

---
## Entry 1: KV^2, a self-refining KV cache (key `kv2`)

### Claim table
| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 0 | Training-free two-stage scorer: KeyDiff proxy picks probe tokens, reprocess only those, final score = max attention | CONFIRMED | Sec 3, Eq 2-4; 4K chunks, rho = final budget (Sec 4.1) |
| 1 | RULER 16K, 2%, Qwen3-8B: >40 points over next-best | CONFIRMED, narrowed | Table 4: KV2 62.19 vs KVzip 18.94 (+43.25); EA 16.50, KeyDiff 14.89. Llama 2%: 64.37 vs KeyDiff 52.23 (+12.1) |
| 2 | Best at 2-5%, still ahead at 10% | PARTIAL | LongBench yes (10%: 43.59 vs 41.30; 43.89 vs 41.62, "not conclusive"). RULER 16K: KVzip wins at 10% (82.39 vs 75.73; 78.33 vs 76.18) and 25% (92.60 vs 89.52; 92.64 vs 90.27) |
| 3 | Lower compression runtime and peak memory than full reconstruction | PARTIAL | Fig 6 only (no numbers in text); masking backend; no decode-time savings; buffers 20.7 MiB vs 512.5 MiB |
| 4 | Code released; runs on any backend | CONFIRMED / narrowed | URL in abstract; only HF + FA2 on A100/H100 tested |

### Settled questions (with locators)
- **Proxy scorer**: KeyDiff (key-geometry, no model, no training), linear in context, averaged over all layers and KV heads (Sec 3 Eq 2; App A "O(n_c)"). Alternatives Knorm, CUR, StreamingLLM and a random proxy are worse (Sec 5.2, Fig 7); the proxy only proposes queries, eviction is decided by stage 2.
- **Selection and reprocessing**: per 4K chunk, top n_q = floor(rho*|C|) positions are appended after the prefilled cache with position IDs following the context, run in one causal forward over the full cache (Sec 3). Final score s = max over probe queries of attention to the position (Eq 4), chunk-local softmax, sinks pinned at max, global lowest scores evicted as head-wise masks. rho defaults to the retained budget; the best rho actually rises with budget (Llama RULER 4K: 10/50/100% at 2/5/10%, Sec 5.3).
- **Query-agnostic and once per prefix**: the question is appended after compression, but the instruction and few-shot demos stay in the compressed context, so the paper calls it "task-aware, query-agnostic" (Sec 1, 4.1). "Once per reusable prefix" is the design motivation (Abstract, Sec 1); the paper does not time repeated reuse.
- **Budgets/models/benchmarks**: 2/5/10% (also 0.5/1/25/50/75% for RULER 16K), Llama-3.1-8B-Instruct and Qwen3-8B (Qwen2.5-7B-1M in appendix), RULER 4K/16K, NIAH, LongBench, InfiniteBench (10% subsample).
- **Exact numbers**: see table; LongBench avg Llama full 49.33: 2% 33.59, 5% 39.91, 10% 43.59 (next best 24.16 / 29.12 / 41.30). Qwen3-8B full 47.17: 32.97 / 38.28 / 43.89 (next best 16.59 / 22.61 / 41.62). Named next-best baselines: KVzip on RULER Qwen 2%, KeyDiff on RULER Llama 2% and LongBench Llama 2%, KVzip on LongBench Qwen 10%.
- **Runtime/memory vs full reconstruction**: faster and lower peak memory across chunk sizes in Fig 6 (Llama-3.1-8B, 124K ctx, H100, FP16, FA2); below 4K chunks overhead rises, above 4K probe set grows and OOMs. Numeric values are NOT-FOUND-IN-SOURCE (figure image). Physical vs nominal: full cache 15.14 GiB, nominal 2% = 0.303 GiB, masking keeps 15.14 GiB + 0.695 GiB mask metadata (Sec 5.1).
- **Failure cases**: KVzip better at 10-25% RULER 16K; mk_2/mk_3 near 0 for KV2 at 10% and below (Table 3/4); RepoBench-P exception (Sec 4.4); distractor-heavy variants hard for all; KV-retrieval in InfiniteBench collapses for all methods; refinement only helps weak proxies.
- **Code**: https://github.com/JohannesWesch/KVsquared (stated in the abstract; search snippet says kvpress-based, KVSquaredPress, KeyDiff default). Not read; listed as a surfaced source.

### Hybrid check (Qwen4-35B-A3B, 10 of 40 layers attention, GDN recurrent)
- The paper evaluates no hybrid model and never mentions recurrent layers (all three backbones are dense attention).
- What eviction means on a hybrid: the GDN state is a fixed-size summary that has already absorbed every prefix token; evicting attention KV does not touch it and needs no GDN recompute. The saving is attention KV bytes only, and the model afterwards runs with GDN layers seeing the full prefix summary while the 10 attention layers see a sparse subset (distribution shift is unmeasured). This reasoning is inference, not from the paper.
- Scoring cost caveat (inference): KV2's probe pass runs the whole model, so the GDN layers must process the probes from the end-of-prefix state without mutating it (fork or checkpoint the recurrent state, as the lane's prefix-fork work does). Attention scores come from the 10 attention layers only, so averaging KeyDiff over "layers" means over 10 layers.
- Gain per byte: operator-brief item 3 gives ~6,195 B/token Q4 KV across the 10 QSA layers. A 100K-token prefix is ~620 MB of KV; at 2% budget eviction frees at most ~0.6 GB (arithmetic on that figure). The lane's own monitor M6 (kv-cache-program.md:L993 @ 5d731fe) already says runtime eviction is dormant on hybrid GDN because of the PFXC-A4 constraint. Gain is real but small per prefix on MI210 (64 GB); it matters mainly for many parked prefixes or long np x ctx.
- Provisional: a hybrid-specific competitor exists (GateSight, arXiv 2610.14754, search result only).

### What the lane already has versus what KV2 adds
- Lane evaluates Expected Attention as the deployed selector (`llama_kv_compress`), which scored 1/32 on the hybrid 27B at keep 0.8 (long-context-program.md:L207-L212 @ 5d731fe), plus the attention-matching port ladder (long-context-program.md:L217-L219) and TriAttention as an optional comparator (L238). The KV-compression index entries mention KVzip only as a baseline of other papers (research/intake_index.yaml:L14141 @ 5d731fe); KeyDiff/KVzip are not lane scorers.
- KV2 adds a reconstruction-based, training-free scorer with a 2-5% win on dense models and a cheap-proxy stage. Expected Attention is a baseline inside KV2's tables (RULER 16K Qwen 2%: 16.50), so it is an indirect comparison on dense models only.

### MI210 and Zen 5 assessment
| Principle | MI210 | Zen 5 |
|---|---|---|
| Proxy KeyDiff (key cosine to mean key) | works; trivial reduction | works |
| Probe pass = rho*n_c appended queries, causal over full cache | works with change: FA-style kernels exist on gfx90a; needs state fork for GDN layers | works; prefill-shaped, ~rho x prefill cost per prefix, offline |
| Chunk-local softmax-max extraction (n_q x (m+n_q)) | works with change: small custom reduction, App A says it does not map onto blockwise kernels; moderate port | works; memory-bound but small (20.7 MiB buffer) |
| Physical compaction with ragged per-head lengths | blocked in the paper's backend (masking only); needs headwise compaction and ragged attention kernels, high port cost | same |

### Operator "Specifically" answers
Done above. Short form: scorer = KeyDiff proxy + reconstruction over rho fraction (8B models, compression-stage only, no learned model); budgets 2/5/10%; headline 62.19 vs 18.94 (Qwen3-8B, RULER 16K, 2%, next-best KVzip); LongBench best at 2-5%, narrow at 10%; code released; hybrid untested.

### Actionables ledger
1. Offline replay of KV2 vs deployed EA on one long agent prefix at 2/5/10% with a task-accuracy check (disposition: task; gate on EA-POOL-SCREEN so scorer resolution and mechanics are separated; needs a host run; count bytes saved with 10/40 KV layers).

### Surfaced sources
- https://github.com/JohannesWesch/KVsquared (ingest-and-dive)
- https://arxiv.org/pdf/2610.14754 GateSight, hybrid GDN eviction (ingest-and-dive; seen in search only)
- https://arxiv.org/pdf/2610.00412 EchoPress (decline for now)

Credibility 1 (<=12 months +1; peer review unverified in source: an EACL Findings claim appears only in a search summary; no independent replication found; adversarial search negative, provisional).

---
## Entry 2: JS^2, joint scheduling and speculative decoding (key `js2`)

### Claim table
| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 0 | Bottleneck shifts decode -> queueing with concurrency | PARTIAL | Abstract/Sec 2.3 Fig 3(a) (figure values not in text); LLM time 60.46-99.87% of job time (Table 3); SD break-even batch 28-64 (App B) |
| 1 | Per-iteration SD/non-SD switch with separate CUDA graphs, load from offline profile | CONFIRMED | Sec 3.1, 3.3 Eq 4-5 |
| 2 | Remaining-step estimator from plans, prompt state, trajectory matching | CONFIRMED, narrowed | Sec 3.2; 84.1% pair acc, 82.2% top-10% recall (Table 2) |
| 3 | 2.10x avg JCT vs best baselines | PARTIAL | max cell; range 1.18-2.10x; baseline = best of ThunderAgent non-SD/fixed SD/vLLM Dynamic SD/SGLang Adaptive SD per config |
| 4 | Comparable tail and throughput; low overhead | PARTIAL | qualitative Fig 8; overhead 0.08 ms/request |

### Settled questions
- **Bottleneck with concurrency**: only qualitative in text. Figure 3(a) numbers are NOT-FOUND-IN-SOURCE. Figure 3(b): sawtooth batch size from tool calls; SRTF shortens high-batch periods so batch falls under the SD threshold sooner. Toy example (Fig 6): SD-eligible time 1.0-1.5 s -> 4.5 s, avg JCT 11.88 s. Trace statistics: Azure avg 152.05 req/min peak 632; Qwen-Bailian avg 358.82 peak 488 (Table 5). Resource: 4090 supports 36-38 requests, A100 156-276 (Table 7).
- **Remaining-request estimator**: inputs are workflow, workload, step k, 4-bit keyword state (error, retry, completion, termination) of the newly added interaction content, previous state, and planned step count P if any. Plan available: P-k. Otherwise mean of (N_i - k) over matched history, hierarchical fallback (w,f,k,s_{k-1},s_k) -> (w,f,k,s_k) -> (w,f,k). Accuracy: Plan-and-Solve 1.000/1.000 (2,167 items), AgentFlow 0.748/0.630 (3,504), ReAct 0.756/0.673 (1,611), Mixed 0.841/0.822 (7,282). Oracle JCT 43.0 s vs 44.5 s (3.5% gap).
- **Scheduling rule**: when the router-proxy queue is non-empty, pick the queued task with the smallest predicted remaining steps (Eq 6); built into ThunderAgent's scheduler (paused-queue sort).
- **SD switch**: B_hat = B_running + B_resume (agent requests about to resume), SD iff B_hat <= B*; B* is the largest batch with measured SD speedup >= 1, profiled offline per model and hardware before engine startup. Applied at the next iteration; ASD draft-length policies still work inside the SD path.
- **Separate CUDA graph per mode**: Sec 3.1 states separate graphs for SD and non-SD prepared at initialization, worker executes the corresponding path each iteration. Nothing about slot count, batch-size buckets or re-capture. Table 4 shows draft_len=0 in vLLM/SGLang is not equivalent to non-SD (token mismatch), which motivates the switch.
- **Evaluation shape**: two 4-GPU servers (RTX 4090 24 GB TP2/TP4; A100-80GB NVLink TP1/2/4), Qwen3-14B, Qwen3-32B, Llama-3.3-70B-Instruct; ReAct, Plan-and-Solve, AgentFlow x MBPP, 2WikiMultihopQA, NL2Bash, Spider (1,000 traces); traces Azure and Qwen-Bailian; vLLM and SGLang. Drafters: NOT-FOUND-IN-SOURCE. Seven configurations in Fig 7.
- **Headline**: 2.10x = Qwen3-32B on the Qwen-Bailian sustained-load trace, relative to the best baseline in that configuration. Qwen3-14B Bailian 1.88x; Azure 1.18-1.64x; 4090 1.31-2.10x; A100 1.18-1.27x.
- **Tail/throughput**: P95 JCT comparable or lower, throughput comparable on A100 (Fig 8; images, no numbers). The author-acknowledged trade-off: the toy example has longer makespan.
- **Ablation** (A100 Qwen3-14B TP1): ThunderAgent 82.5 s; adaptive SD 72.0; JS2 SD switch 64.6; scheduler on ThunderAgent 55.1 (1.50x); both 44.5.
- **Overheads/limits**: +0.08103 ms/request; +3.25 ms sorting at 10,000 paused programs; limits: DFlash/DSpark not supported, sequential agents only, history needed, SD choice ignores acceptance rate (Sec 6). Code https://github.com/Wenz0101/JS2 (stated, not read).

### What the lane already has versus what is new
- Exists: SpecFit batch/curve controller spec and an offline simulator (INF50-QWEN4-DFLASH2-AND-SPECFIT-CONTROLLER-1, speculative-decoding.md:L263-L265 @ 5d731fe; brief at handoffs/active/briefs/INF50-QWEN4-DFLASH2-AND-SPECFIT-CONTROLLER-1.md); confidence-budget arms at np=4 measured 0.968-0.982x of best baseline, default off (speculative-decoding.md:L101 @ 5d731fe); Wave 31 diagnosis that HIP-graph reuse breaks when active slot count changes (llama-context.cpp:1850, llama-graph.h:865-935; progress/2026-12/2026-12-05-s1.md:L46 @ 5d731fe) and the 31.99 -> 63.63 ms collapse (L28); Wave 31 non-spec np=1/4/8 step times (L71-L79).
- New from JS2: (1) an explicit hard on/off switch (not just draft length) decided from running + about-to-resume batch against a profiled B*; (2) a pre-captured graph per mode; (3) agent-level SRTF by predicted remaining steps, which the lane has no equivalent for.
- Not new: batch-size-aware speculation (lane has the Nightjar/AdaEDL/DSDE-derived controller spec).

### MI210 and Zen 5 assessment
| Principle | MI210 | Zen 5 |
|---|---|---|
| On/off threshold from B* | works; B* must be profiled per np and ctx on gfx90a (paper's A100 52 vs 4090 28 shows hardware dependence) | works; profile with thread count, no graphs, near zero port cost |
| Separate graph per mode | works with change: hipGraph capture exists, but the lane's reuse breaks on slot-count change, so key by (slot count x spec mode) and cap the cache; graph memory cost unmeasured | not applicable (no graphs); mode switch is a branch in the decode loop |
| Remaining-step SRTF | works; scheduler-level, hardware-independent | works |
| Whether SD gain at np=4/8 exists at all | MI210 np=4 DFlash2 data shows confidence-budget arms slightly below best baseline; B* near or below 4 on that data is plausible but unproven | CPU np is small; policy mainly np=1 on/off by acceptance |

### Operator "Specifically" answers
Per-mode graph is a one-sentence detail (Sec 3.1); the Wave 31 reuse break is a separate problem (slot-count keyed) that JS2 does not address. The measurement of the bottleneck is Fig 3(a) with no extractable numbers.

### Actionables ledger
1. Policy table at np=1/4/8 from retained data (disposition: task). Caveat: Wave 31 rows contain no speculation arm, so cells lacking a DFlash2/MTP run need a host run.
2. Design a (slot count x spec mode) HIP graph cache as the reuse-break fix shape (disposition: task; needs a host code read).
3. Replay retained agent traces for remaining-step SRTF (disposition: monitor; queueing is rare in a mostly single-user lane).

### Surfaced sources
- https://github.com/Wenz0101/JS2 (ingest-and-dive)
- https://arxiv.org/pdf/2602.13692 ThunderAgent (decline)
- https://arxiv.org/html/2610.37230 TAO (decline)

Credibility 2 (<=12 months +1, Alibaba co-authors +1; no peer review, no independent replication; adversarial search negative, provisional; search shows a v1 page, v1-vs-v2 differences not compared).

Artifact audit: clean
