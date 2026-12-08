# d09: MEMENTO, Ark Part 1, WhiteMatter

- **Intake IDs:** intake-3710, intake-3711, intake-3712, intake-3713 (re-encounter: intake-3530)
- **Sources:** https://arxiv.org/abs/2612.10360v1 · https://arshiaafzal.github.io/blog/2026/ark-part1/ · https://arxiv.org/abs/2608.18486v2 · https://github.com/Cy-47/White-Matter
- **lane_head:** `204d5bb540ca46a5484b8304b159790418ef9de5` · **date:** 2026-12-08
- **Local code read (read-only):** `/mnt/raid0/llm/llama.cpp` @ `32a68f07a` (production-consolidated-v11)

## Framing questions

1. **What decision could change?** Whether INF-59 reads the local Expected-Attention (EA) failure on the 27B as a verdict on eviction, or only on that scorer. MEMENTO evicts the attention layers of the same model family with a different score and does much better than EA.
2. **What transfers to MI210 / Zen 5?** Score entries with a forked "reread" sequence batched into decode. For WhiteMatter, a shared KV channel saves capacity but not decode bandwidth.
3. **What could overturn the headline?** "About 12% of KV, near full accuracy" holds for one model on two benchmarks, counts full-attention layers only, uses per-head ragged eviction, and has one seed.

## Bottom line

- **MEMENTO:** worth one INF-59 scorer arm after EA-POOL-SCREEN. It is not a drop-in: llama.cpp evicts whole positions, and the paper never tests position-level eviction. No UFH-01 harness change.
- **Ark blog:** adds no new method over intake-3530. Its decode speedup (3.35×) differs from the 3.8× on record.
- **WhiteMatter:** needs training from scratch. Monitor only.

## Verification table

### intake-3710 MEMENTO

| Claim | Verdict | Locator and evidence |
|---|---|---|
| Near full-cache accuracy at 12% of full-attention KV | PARTIAL | §4.2, Tables 2, 3, 9. Muse only: BrowseComp-Plus 51.0 vs 55.0; SWE-bench 71.5 vs 73.5 at 23%. Qwen3.8-27B: 48.5 vs 58.0, SWE 77.0 vs 83.5. Muse τ²: telecom 75.4 vs 92.1, banking 18.6 vs 43.3 |
| 12% as a share of the whole cache | NOT-FOUND-IN-SOURCE | Muse has 13 full-attention and 39 sliding-window (2048) layers (Table 6). Dive arithmetic: (13×4157 + 39×2048) / (13×35450 + 39×2048) ≈ **25%**, before the extra window rows kept for pending rereads |
| 1+ε forwards per decode step | PARTIAL | Table 15: 7.7 ms vs 6.6 ms StreamingLLM (+17%), Qwen3-8B, H200, 6 requests. First prompt and turn-boundary rereads run as separate forwards (App. A) |
| Beats eviction baselines | PARTIAL | True for Muse and Qwen3.8-27B on BrowseComp-Plus and τ². SWE-bench compares one baseline per model (Table 11). On Qwen3-8B it often loses (Tables 9–11) |
| Training-free score beats trained gates | CONFIRMED (as reported) | Tables 12, 13. In-domain DBTrimKV reaches 47.0 vs 51.0 |
| Throughput 4.2× at a fixed 24 GiB | CONFIRMED (narrow) | Table 15. The gain is batch capacity (6 vs 1 requests). One request alone runs at 0.92× full (Table 14). StreamingLLM reaches 4.8× |
| Request oracle keeps 69.6% at k=8 | PARTIAL | §3.1 text says 69.6; Table 1(b) says 69.3. Conclusion unchanged |

Other limits:
- One seed per cell. The default re-run inside the sweep gave 47.0 vs 51.0 (Fig. 2).
- No baseline against text-level compaction, summarisation or retrieval.
- No code link in the fetched text.
- Theorem 1 is conditional and covers one layer and one head with fixed representations.

### intake-3711 Ark Part 1 (blog)

| Claim | Verdict | Locator and evidence |
|---|---|---|
| Per (token, layer, KV group) routing to KV or a linear state | CONFIRMED | "Attention Routing Kernels". Matches intake-3530 |
| Competitive at 400M–2B with a fraction of the memory | NOT-FOUND-IN-SOURCE (Part 1 gives no table) | Intro only; results are in Part 2, not fetched |
| 3.35× faster decode than FlashAttention at 64K | PARTIAL | Intro. intake-3530 records 3.8× vs FA-4 NoPE at the same stated shape. Not reconciled: the baseline or version may differ |
| Router decides at write time and cannot revisit | CONFIRMED | "Why does the router decide from x_j alone?" |

### intake-3712 WhiteMatter v2

| Claim | Verdict | Locator and evidence |
|---|---|---|
| Half cache beats matched vanilla (5.9% / 4.3% PPL) | CONFIRMED (as reported) | §4.2. Up to 1.3B parameters and 10B tokens |
| 1.3B model "consistently outperforms" vanilla | OVERTURNED (wording) | Table 2: PIQA 69.53 vs 70.46 |
| Cyclic converges 12.5× faster than Jacobi | PARTIAL | §4.3: 4-layer, 78.6M-token, AR-trained reference. App. G, 8-layer cyclic-trained: 1.220 / 0.159 ≈ 7.7× |
| Same decode throughput, 39.4% less peak memory | CONFIRMED | §4.4, batch 64, RTX A6000 |
| Cheaper overall | OVERTURNED if read that way (the paper does not claim it) | Prefill throughput 31% of vanilla; prefill FLOPs 3.05–3.30×, training 2.32–2.50× (§4.4, §5) |

### intake-3713 White-Matter repo (README page only)

| Claim | Verdict | Locator and evidence |
|---|---|---|
| Model, cyclic attention operator, recipes, baselines | CONFIRMED (README statement) | README intro. Source not read |
| MIT licence | CONFIRMED | Repo page |
| Matches the paper's setup | PARTIAL | The default is now `use_dummy_token=False`; the paper uses a learned boundary token. `recipes/paper/` keeps the published settings; `recipes/paper_new/` uses L+1 sources |
| Published checkpoints | NOT-FOUND-IN-SOURCE | Examples use `/path/to/checkpoint` |

## Hardware and local grounding

### MEMENTO against our llama.cpp

- **Eviction granularity.** `src/llama-kv-compress.cpp:320-362 @ 32a68f0` ranks one score per position and calls `llama_memory_seq_rm` on ranges. That removes a position from every layer and head. MEMENTO ranks (layer, KV head, entry) under one global threshold. Table 5's "per-head" arm is still per-head selection, so **position-level MEMENTO is untested**.
- **Server wiring.** `tools/server/server-context.cpp:4146 @ 32a68f0` already calls the EA evictor. `src/llama-kv-compress.h` warns that closing position gaps desyncs the server prompt cache (K31).
- **Hybrid memory.** `src/llama-memory-hybrid.cpp:158-165 @ 32a68f0` removes from the recurrent store first. The paper keeps a copy of conv and recurrent state at each pending chunk end. A port would fork a scratch `seq_id` at the chunk boundary and batch it with the live sequence.
- **Credits.** The fused path (`src/llama-graph.cpp:3259 @ 32a68f0`) returns no attention weights. The non-fused path has a `kq_soft_max` callback (`:3363`), enough for an offline scoring probe. The paper's serving build stores each reread query and its log-sum-exp, then recomputes credits per chunk in one kernel.

### MI210 (gfx90a)

- Ragged per-head eviction needs a per-(layer, head) page table or compaction plus variable-length attention. The paper uses a CUDA FA-3 kernel with each (request, head) as its own sequence. The portable parts are the layout (surviving rows compacted to the front, per-head lengths) and a paired mask expressed as two lengths.
- The credit pass is a streaming max over softmax weights: wave64 over keys, one running max per key, no large LDS tile.
- The +17% step overhead is an H200 number. Do not carry it to MI210.

### Zen 5

- A 2-token decode batch shares the weight stream, so ε may be small while decode is bandwidth-bound. Not measured; the paper has no CPU run.
- The reader adds a second query pass over K. The credit recompute is another K-only pass of B queries per chunk; AVX-512 BF16 can score it per head in L2-sized key blocks.
- Prefill is the larger cost: agent turns would pay about one extra forward over most input tokens.

### INF-59 and UFH-01

- `handoffs/active/long-context-program.md` EA-POOL-SCREEN asks "scoring or mechanics?" and records EA at 1/32 at keep 0.8 on the hybrid 27B. The paper's Qwen3.8-27B τ² retail result for EA is 6.1 vs 86.0 full, and MEMENTO's is 64.0. This points to scoring, but with per-head eviction and a different harness.
- UFH-01: the method lives inside the server and cannot be applied from the harness. The useful harness lesson is a caution: what is dropped before the query is known cannot be recovered. The paper does not compare against harness compaction.

### WhiteMatter

- **Capacity, not bandwidth.** Each layer still reads one channel (§3.1), so KV bytes read per token match vanilla. Only stored KV halves. On both machines this helps context capacity, not decode speed.
- **Weight accounting (dive arithmetic, D=1792, L=28, k=14, p=2).** Halving the KV projections saves about 45M weights; the K and V routers add about 19.7M. The net 25M matches 1.351B − 1.326B.
- **Zen 5.** Per token the router reads 14×1792 values per branch and the pool mixes 28 states into 14 channels. This is small next to a 1.3B weight stream.
- **MI210.** The cyclic strided causal mask is a tiling rule: query rows are `q + g·n`, key tiles past the last query are skipped, boundary tiles are masked. The repo ships a portable PyTorch backend and a CUDA TileLang backend. It matters only if we train or serve such a model.

## Derived Actionables Ledger

| Actionable ID | Source | Owning Handoff | Proposed Task / Probe / Decline | Hardware Target |
|---|---|---|---|---|
| A-D09-1 | intake-3710 | INF-59 | Probe, after EA-POOL-SCREEN files: offline reread-score keep sets on saved 27B prefixes (non-fused attention dump), aggregated to **positions**, against EA and random-span on the 60-item harness at keep 0.8. Futility: stop if teacher-forced KL is no better than EA on the first prefixes | MI210 |
| A-D09-2 | intake-3710 | INF-59 | In the same dump, also score per-(layer, head) keep sets. The gap to position-level decides whether ragged attention work is worth designing | MI210 / Zen 5 |
| A-D09-3 | intake-3710 | UFH-01 | Decline a harness change now; no harness-level mechanism and no comparison with compaction | n/a |
| A-D09-4 | intake-3711 | INF-59 | Monitor under the existing M13 trigger. Reconcile 3.35× with 3.8× if Part 2/3 is ingested | n/a |
| A-D09-5 | intake-3712, 3713 | INF-59 | Monitor. Reopen if a pretrained WhiteMatter checkpoint of served scale appears | MI210 / Zen 5 |

## Dive-Surfaced Sources

| URL / ID | Bearing Entry | What It Would Settle | Recommend |
|---|---|---|---|
| arXiv 2605.09649 (DBTrimKV) | intake-3710 | Whether trained gates close the gap with less in-domain data | decline |
| arXiv 2601.17668 (Fast KVzip) | intake-3710 | Gate recipe behind the weak baseline | decline |
| arXiv 2605.26797 (Latent Recurrent Transformer) | intake-3712 | Whether one interleaved sweep is enough for feedback training | decline |
| arXiv 2605.26297 (agentic workload characteristics) | intake-3712 | Decode vs prefill share in agent traffic, which prices reread and prefill costs | decline |

Artifact audit: clean
