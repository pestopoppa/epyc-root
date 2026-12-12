# d03 — UMA expert tiering, capacity-law serving, and Alcor

Date: 2026-12-12. Scope: intake-3915 through intake-3918. Full fetched primary texts read; UMA-MoE source inspected. This is source verification and engineering analysis, not a local performance reproduction or a deployment recommendation.

## Findings and disposition

Keep the capacity-law accounting and investigate three incremental mechanisms: ready/missing expert overlap, a measured host-read/copy/CPU crossover, and deadline-bounded CPU admission. Do not copy the UMA policy of executing every expert on GPU onto discrete MI210s. The main contradiction is resolved by distinguishing predictor inputs, cache scope, and objective: reducing SSD wait can improve throughput even when prefetch increases bytes and does not approach optimal replacement.

| Entry | Source result | Local disposition |
|---|---|---|
| intake-3915, [Expert Tiering](https://arxiv.org/abs/2612.15161v1) | Registered single-copy slots, resident/miss overlap, and next-layer prediction on GB10 | Investigate overlap and lifecycle patterns; measure discrete-GPU path costs |
| intake-3916, [UMA-MoE](https://github.com/dsc-chiba-u/uma-moe) | Companion patches, microbenchmarks, simulators and run records | Inspect/reuse patterns; same experiment, not independent evidence |
| intake-3917, [Capacity-Law Serving](https://arxiv.org/abs/2612.15529v1) | Union-size limits and negative lagged-prefetch result on Qwen3-235B | Adopt byte-weighted capacity/admission reasoning; preserve model/cache specificity |
| intake-3918, [Alcor](https://arxiv.org/abs/2612.16088v1) | CPU hot-branch execution under a GPU overlap deadline | Investigate admission and completion protocol, conditioned on AVX-512 measurements |

All four entries have medium credibility: detailed primary evidence is available, but this pass did not reproduce measurements. Alcor withholds the accelerator model and uses Xeon AMX. UMA reports narrow string agreement, not exhaustive numerical equivalence. Capacity-Law's extracted header combines a December arXiv identifier with an August submission/date line; preserve this provenance anomaly rather than inventing a corrected date. Verification here means the registered source supports the anchored claim.

## What the sources establish

**UMA paper, sections IV–VIII.** One GB10 has shared LPDDR5X, not separate HBM plus host DDR5. Its measured GPU sequential reads are 233 GB/s for driver allocation, 213–219 GB/s for pinned allocation, and about 161–168 GB/s for registered/pageable paths. Concurrent CPU+GPU readers total 223–229 GB/s, so CPU expert execution cannot add an independent memory bus there. Registered-slot selection avoids duplicate DRAM expert copies while keeping all arithmetic on GPU. Demand O_DIRECT requests fill slots while resident experts compute; predicted next-layer reads queue behind current demand.

Q8_0 experiments use one request at a time, temperature zero, 32K context, six short prompts repeated twice, 256 output tokens per request. At 60% residency, mean-of-per-prompt-median decode is 30.0 tokens/s with MTP and 17.6 without; memory is approximately 82 GiB. Fastest exact comparable-memory Strata baseline is 11.6/10.2 tokens/s at approximately 86 GiB. These are GB10/Q8_0/Strata results, not MI210 forecasts. At fixed residency, the MTP ablation is 24.1 without overlap/prediction, 27.9 with overlap, 30.0 with overlap plus next-layer prediction. The last increment is about 7.5%, whereas 24.1→30.0 bundles two mechanisms. SSD traffic rises 19.2→28.1 GB/request while wait falls 11.6→7.1 ms/generated token. Near bandwidth saturation at low residency, unused prefetch reads cancel the gain.

The window fix removes a staging-slot cap from direct reads. A draft window can route the union of many tokens' experts, so a cap harmless at single-token decode accidentally sends work to CPU. The observed nondeterminism came from changing CPU/GPU arithmetic paths with cache state. Q8_0 tier comparisons checked generated strings; they did not check token IDs or logits. Keep expert route order and arithmetic path fixed when claiming placement-only exactness.

**Capacity-Law, sections 3–9.** CPU-only i9-12900/WSL2, roughly 21 GiB usable RAM, GPU idle, Qwen3-235B-A22B Q4_K_M, 94 layers, 128 experts/layer, top-8. Direct-I/O CPU decode is 0.29 tokens/s with eight slots and 0.38 with twelve; the greedy comparison uses a short fixed prompt, context 512, seed one, temperature zero, n=16. Neither value is an interactive performance target or a speculative speedup. The study distinguishes its separate Windows/GPU-split observation and excludes it from this table.

On four domains of 2,048-token traces, mean four-token expert union is 18.98, exceeding sixteen slots; only 23% of sixteen-slot four-token windows fit. At twelve slots, per-layer oracle two-token admission averages 1.54 but engine-wide minimum over layers averages 1.001. A mean-layer bound cannot authorize a whole-engine draft window. In the charged-slot per-layer cache, causal lag-2 prefetch closes 0% of the LRU-to-windowed-OPT gap at sixteen slots and increases demand misses at smaller caps. An oracle-next result is explicitly non-causal, not a realizable predictor.

**Alcor, sections 3–6.** DeepSeek-V4-Flash, 43 layers/top-6/256 experts, Xeon 6971P-C with AMX, four undisclosed accelerators/node and three NUMA domains; 8–32 accelerator deployments. End-to-end inputs/outputs are 1,024 tokens; per-GPU batches are 24 or 48, with aggregate concurrency 192–1,536. Across workloads throughput improves 4.2–13.7%; CPU handles 5.77–8.89% of all routed branches. Load probes and timing runs are separate; the sixteen-GPU load probe uses EPC=2 whereas throughput uses EPC=1. These measurements do not provide a same-run causal mapping from branch fraction to throughput.

Alcor keeps full host expert copies alongside existing GPU placements. Source-side branch diversion bypasses both EP all-to-all operations; weighted outputs merge in the same layer and step after Combine. A fast hot-slot scheduler complements slow EPLB. Demand reconstruction adds CPU-diverted counts back to GPU-received counts, preventing a feedback loop where offloading makes a hot expert appear cold. CPU slot count and per-step branch caps enforce a latency budget. Host memory rises by approximately 260 GiB and the resident worker consumes about 66 logical cores on the reported node. None of this is a single-copy CPU/GPU expert design.

## Code evidence and overlap with local implementation

UMA-MoE inspected revision: `6ab1216f91ade0c11d7cd970adb1c80343f70b5f`. Inspected `patches/strata-0.1.27-p1d.diff`, archive-contained `include/strata/core/tiered_source.hpp` and `src/core/tiered_source.cpp`, `bench/uma_bw.cu`, `bench/nvme_bench.cpp`, `bench/p1/tests/q8_expert_check.cu`, `analysis/policies_extra.py`, and `locality/locsim.cpp`. Archives were read in memory, never extracted or executed.

- `TieredExpertSource::open` requires at least 64 slots; page-rounds blob reads with an extra page for alignment slack; registers a stable arena and obtains GPU aliases. This is a ready/loading state machine, not transparent managed-memory migration.
- `begin_layer` touches resident IDs first, reserves victims, and queues missing blobs in 1 MiB chunks. `victim` rejects loading slots and slots touched in the current or preceding call. That protection relies on a single layer-ordered stream and split-window rules; two independent GPUs need explicit per-reader completion/epochs, not copied serial-number logic.
- `wait_loads` waits only current-layer demand; next-layer reads can remain in flight. `prefetch` cannot evict protected current work. Short reads/errors are recorded; prefill uses its own O_DIRECT descriptor and bypasses decode admission. Single-copy applies to standing cached expert data, not temporary prompt buffers or SSD backing.
- Prediction applies the next layer's BF16 router to the current layer router input, then deterministic top-k. `topk_rows_kernel` uses 256 threads/row, repeated block argmax, lower-ID ties, and shared arrays of 256 floats + 256 ints + 32 unsigned bitmap words: 2,176 bytes total. The bitmap's 32-bit words do not imply warp32 execution. Q8_0 expert dot products preserve packed blocks and use two packed integer dot calls; they are not FP4 tensor-core kernels.
- `locsim.cpp` distinguishes MIN with bypass from always-admit optimal replacement; finite-lookahead results use the latter. The older Python simulator differs in fallback/scan details. A reported fraction of an LRU–OPT gap is meaningless until scope, bypass and slot charging match.

Local ground truth was checked in frozen `llama.cpp@fdfabc802` and candidate `3443d45ce`, the read-only orchestrator reference `15f627f1`, active DS41 handoff, and the Wrap-Up #298 record:

| Existing mechanism/evidence | Consequence for this intake |
|---|---|
| `src/llama-moe-cache.cpp` / `.h`: ClassLRU, stable slot maps, CPU expert maps, prefill bypass; `cpu_share` splits **misses** after cache fills; IDs are copied back and synchronized before fill planning | CPU execution, expert caching, and prefill cache protection already exist. Alcor's all-branch percentage is not this option's denominator. |
| Candidate adds direct meta-backend shard uploads/host staging, upload/eviction accounting and `parallel_ffn`; source still contains ID-readback synchronization | Do not call generic CPU/GPU overlap novel. Deadline admission and graph-preserving handoff are the remaining distinct questions. |
| `src/llama-seqmoe-pool.h`: default-off fixed-address slots, epoch commit exclusion, route-index merge helper and free-route KLD helper | Reuse existing primitives; header presence and tests do not establish deployment in the serving path. Fixed merge order alone cannot make different expert arithmetic bit-identical. |
| `DS41-VERIFY-1-CENSUS-ORACLE-1`, EIR `10ea5a4c3`: byte-weighted census and oracle complete, 40 learned MoE layers; trained-predictor gate NO-GO, modeled +2.17% at configured alpha, at most +4.10% in sweep | Do not reopen trained predictor work on generic paper enthusiasm. Inputs include configured DDR5 costs; a measured dual-GPU cost change is a concrete possible new condition. |
| `DS41-VERIFY-3-HYBRID-STATIC-PARITY-1`: static scorer and CAFE-7 parity/slot primitives complete; historical cost model favored slow hot residency | Reuse baseline and numerical gates; later C24 evidence must also be retained. Static-model verdict is not a permanent ban on measured dynamic caching. |
| C24 closure, EIR `68181d149`, `data/v13-mi210-20261211/c24_ds41f_rocm1_closure.json`: single ROCm1, 24 CPU threads, Node 2 with membind 2,3, ub=1; DS41F static 10.28, dynamic share=0 9.24, dynamic miss-share=.95 13.56 warm tokens/s | Strong local evidence favors CPU miss execution for that single-GPU shape. It does not show benefit from diverting GPU-resident hot experts. Q38FN's 76.68 versus 13.43 tokens/s uses a different model/quant/cache shape. |
| Wrap-Up #298, candidate `3443d45ce`, EIR `06934b93f`, `data/s1-v13-20261211/S1-V13-3443D45CE-DS41F-DUAL-MI210.json` | DS41F 468B MXFP4 dual MI210, 24T Node 2, no-mmap, fit off, pinned disabled. Layer split peak warm turn 22.08; tensor split warm turn 20.80 tokens/s. These are particular conversation turns, not paired averages. Layer VRAM 121.91 GiB; tensor 123.64 GiB. Tensor prefill 122.9–131.7 vs layer 57.4–68.8 tokens/s. No new timing is claimed here. |
| `ref-orch/scripts/server/stack_commands.py:3317`, `orchestration/model_registry.yaml:7790`: bounded ROCm1 dynamic-cache launcher with share .95; separate Q38FN dual-GPU builders | Cache recipe selection is already wired. No evidence in the inspected launcher of an Alcor hot-branch scheduler; keep kernel admission in the inference backend, not Python request scheduling. |

Local historical records were read as provenance and checked against pinned source behavior. Their benchmark artifacts were not rerun here. Production remains frozen; candidate readiness does not mean promotion. Source inspection does not prove which binary any live process has loaded.

## Hardware principles, evaluated on both targets

The host is Zen 5 EPYC 9655: 96 cores, NPS4, 1.13 TB DDR5, approximately 539 GB/s whole-host bandwidth, 1 MiB L2/core and 384 MiB aggregate L3 across twelve CCDs. GPUs are two gfx90a MI210s with 64 GiB HBM2e each, wave64, 64 KiB LDS/CU, 32 LDS banks, and PCIe Gen4 x16. ROCm0 is near NUMA1 and ROCm1 near NUMA2. Aggregate memory capacities do not imply a common coherent UMA pool.

| Concrete principle | MI210 implication | EPYC implication |
|---|---|---|
| Single standing expert copy, GPU-readable host slots | Pinned mapped reads are possible but still cross PCIe; preserve HBM hot cache unless a measured one-use zero-copy crossover wins. A host allocation plus HBM cache is deliberately two-tier. | One host copy per expert is practical within available RAM; partition expert ownership across nodes and send compact activations to the owning worker. Do not silently duplicate a full table per worker. |
| Fine-grained host reads versus explicit staging | Coalesced packed reads matter. Staging with `hipMemcpyAsync` amortizes transport and permits HBM reuse; mapped reads avoid copy/extra HBM but repeatedly consume link traffic when gate/up/down kernels reread data. | CPU packed AVX-512 execution avoids moving expert weights to GPU. CPU DRAM and GPU HBM are separate bandwidth sources, though DMA and CPU workers contend for DDR5. |
| Page-aligned contiguous gate/up/down blobs and demand-first queues | Use fixed-address bounded HBM buffers and completion events; do not make a whole expert fit in LDS. Validate quant block/shard boundaries; MI210 has no native FP4/FP8. | Decode packed MXFP4/IQ4/Q8 blocks in existing AVX-512 paths; avoid expanding whole tables to BF16. Align row/chunk boundaries for vector loads and NUMA placement. |
| Ready/missing split and overlap inside a layer | Run resident compute while bounded transfers finish; reserve protected slots until every GPU reader completes. Graph addresses remain stable. | Workers can execute cold or overflow branches concurrently; reserve CPU budget and avoid double-reading weights from prefetch plus compute under contention. |
| Prediction schedules data, never changes routing | Extra BF16 router GEMV/top-k must earn back copy/launch/poll costs. MFMA suitability depends on batch; single-token GEMV can be bandwidth/launch bound. | Causal ID replay is cheap; full hidden-state next-router evaluation adds real compute and input capture. Charge it and avoid acting as though future routes were known. |
| Capacity law uses union bytes across a verification window | Count per-layer needed expert bytes plus live prefetch and in-flight slots, KV, activations and draft state. Separate layer and tensor split budgets. | Large RAM removes the paper's tiny host-slab pressure, but HBM windows, CPU caches and temporary staging remain finite; compute global admission rather than mean-layer fit. |
| Stable plans, doorbells and sequence numbers | Use HIP-supported system visibility and dependencies; CUDA flags are not a portability proof. Device stream joins cannot prove CPU done. | Place request/completion on separate cache lines; poll with acquire and publish with release plus required device visibility. Reserve actual measured worker time; fallback must precede consumption. |
| Packed integer math and deterministic top-k/merge | Translate packed dot intrinsics and reductions to wave64; the 256-thread top-k is four waves and uses only 2,176 bytes LDS. Audit 32-bank accesses, block barriers, occupancy and ties before tuning. No inherited CUDA warp assumptions. | AVX-512 VNNI/BF16 accelerates valid matching layouts, not AMX tiles. Top-k comparisons and fixed-order sums can vectorize while preserving specified tie/merge semantics; expert arithmetic parity remains a separate gate. |
| Hot-group scheduling and selective CPU warmup | Diverting a few tokens does not save HBM weight reads if that expert stays active on GPU. Optimize max-rank time/active groups, not branch counts alone. | L3 is distributed, not a single 384 MiB cache; warm only a bounded next expert on its serving CCD during idle time, abort warmup on demand, and include interference with existing CPU misses. |

### PCIe crossover and XNACK are separate questions

PCIe Gen4 x16 has a theoretical payload ceiling near 31.5 GB/s per direction per card; this is a bound, not a local measurement. A 5,222,400-byte UMA Q8_0 blob takes at least about 166 microseconds to cross one ideal link. At the supplied 539 GB/s whole-host DDR5 rate, the same byte count represents about 9.7 microseconds of streaming traffic; arithmetic, NUMA, dequantization and scheduling add costs. Two links cannot be assumed independent without topology and concurrent DMA evidence. HBM's supplied approximately 1,600 GB/s/card is a different tier entirely.

[HIP memory-management documentation](https://rocm.docs.amd.com/projects/HIP/en/docs-7.1.1/reference/hip_runtime_api/modules/memory_management.html) documents pinned device-accessible host allocation. [HIP unified-memory documentation](https://rocmdocs.amd.com/projects/HIP/en/latest/how-to/hip_runtime_api/memory_management/unified_memory.html) distinguishes mapped access from HMM/XNACK page migration. Explicit pinned/mapped host access is not contingent on making the entire workload demand-page through XNACK. XNACK support, enabled runtime/build mode, and actual migration behavior must be queried before such an arm; enabling it cannot remove PCIe. Query attributes, record build target/runtime mode, prove pointer aliasing and system visibility, and measure page faults during access. Do not change host-wide XNACK settings in this intake.

Compare complete expert latency, not raw bandwidth alone:

`T_zero = mapped expert compute + coordination`

`T_stage = copy + HBM expert compute + slot management - actual overlap`

`T_cpu = activation D2H + NUMA-local packed CPU expert + result H2D + merge - actual overlap`

For recurrent use, staged bytes can amortize while mapped expert reads recur. A single-pass low-reuse cold expert can still make mapped access interesting; that is why the proposal measures rather than dismisses it. Both DS41F MXFP4 and Q38FN quantized files fit host RAM in principle, subject to complete memory bill and concurrent allocations; neither requires an SSD expert tier merely because HBM is smaller. SSD prefetch becomes relevant only after actual RAM-capacity/storage evidence, not from model parameter count.

## Direct reconciliation: UMA prediction, zero lagged gain, and DS41F

1. **Different observable.** UMA uses a current hidden activation and the next layer's router. Capacity-Law uses historical expert IDs from lagged same-layer traces. Alcor uses previous forwards' same-layer hot-expert counts to prepare the next layer's assigned CPU expert; it explicitly rejects assuming the same expert number is hot across adjacent layers. These are three predictors/preparation rules.
2. **Different objective.** UMA minimizes exposed SSD wait; it can pay more I/O for timeliness. Capacity-Law counts demand misses with prefetch consuming scarce slots. An early read can move latency off the critical path while leaving demand misses unchanged under another accounting convention. Neither an LRU–OPT miss gap nor a useful-prefetch rate alone predicts tokens/s.
3. **Different budget.** UMA uses one global cache across layer/expert pairs and roughly 60% residency; Capacity-Law evaluates tiny per-layer caps with OPT W8. Always-admit versus bypass optima differ. Align these before comparing gaps.
4. **Different model/window.** Qwen3-235B top-8, Q38FN top-10 and DS41F top-6 have different union growth and expert packing. DS41F's local learned trunk has forty MoE layers; do not substitute Alcor's forty-three-layer V4-Flash geometry or hash-router assumptions.
5. **Current local evidence wins baseline selection.** Reuse DS41-VERIFY-1 census/oracle and its modeled trained-predictor NO-GO, C24 miss-share KEEP, and the dual-MI210 candidate. The single-GPU `.95` is a fraction of misses; if misses were 8% of branches, that setting would imply about 7.6% CPU branches only under equal branch/miss weighting, which need not hold for union-based caching. It is not equivalent to Alcor's percentage.

The smallest useful replay adds no-prefetch overlap, charged-slot lag-2, predictor-driven readiness, and exact-route bounds to existing byte-aware data. Track time-to-ready, unused/evicted prefetch bytes, protected-slot pressure, late reads, active GPU expert groups, CPU branch deadlines and accepted draft tokens. Use prompt/domain holdouts and replay the actual ClassLRU alongside LRU; do not replace the serving baseline with the paper's easiest baseline. Hidden-state prediction requires real router inputs; expert-ID traces alone cannot evaluate it. A trained predictor stays behind the existing negative bound unless measured current costs change that bound.

## Can EPYC absorb Alcor-style branches without stalls?

**Conditionally plausible for a bounded subset, not established for arbitrary hot branches.** Host capacity and AVX-512 packed kernels are strong starting points; C24 already demonstrates useful CPU miss execution in a single-GPU DS41F shape. But a hot HBM-resident branch can be a worse CPU candidate than a cold miss: GPU may need the same expert weights for other tokens anyway, and CPU execution then adds work without removing a GPU weight read. Layer split and tensor split are not distributed expert parallelism; Alcor's EP communication savings cannot be assumed in either local mode. On tensor split, a new full CPU expert execution must replace the corresponding distributed contribution exactly once, not execute once per GPU shard.

Use the per-layer condition `T_D2H + T_CPU + T_H2D + queue/merge <= T_GPU_remaining_after_diversion`. Warm-turn 45.29 ms/token at layer-split peak is not an expert overlap window. A crude 45.29/40 = 1.13 ms/layer includes attention and nonexpert work and is only a scale illustration, not a budget. Alcor reports CPU expert times 2.22–10.82 ms at batches 8–256 on AMX; those are not Zen5 values, but show why whole-token slack cannot justify admission. Small local branch batches may be bandwidth bound; larger branch groups can become compute bound without AMX. Measure batch-one and actual MTP-union shapes separately.

For Q38FN, the paper's model hidden width is 2,560 and one FP32 input plus output is about 20 KiB per expert branch, versus roughly 5.22 MB of Q8_0 expert weights. This illustrative activation-only transport is much smaller than weight streaming; it excludes metadata and is not the local quant's weight size. For DS41F derive bytes from loaded metadata rather than transplanting the Qwen dimensions. Stage activations/results in bounded pinned buffers; do not pin the entire 1.13 TB host model store. The certified recipe disables pinned allocations, so any explicit pinned path is a controlled experimental change.

NPS4 makes a global single host copy a placement problem. Assign each expert or layer's host pages to one owner node/worker pool, with first-touch verified by page-residency sampling. Place GPU0 staging near NUMA1 and GPU1 staging near NUMA2. When CPU work belongs to the other node, move activations to that owner rather than repeatedly streaming remote weight pages; benchmark that choice against controlled per-hot-expert replication with its byte cost stated. Tensor-sharded GPU weights may make one host ownership choice suboptimal for one link; measure local/remote CPU and DMA jointly. Do not assume one quarter-node sustains the full 539 GB/s or all CCDs share L3. Keep CPU workers off routing, transfer and poll cores, and cap work across both GPUs, not independently per GPU against one shared CPU budget.

Correctness requires a monotonically increasing request/completion generation and a completed-result check before GPU retrieval. Alcor's normal no-wait return assumes the deadline holds; a HIP stream join only orders GPU operations. Stress an intentionally delayed worker and ensure stale buffers are never consumed, duplicate/missing branches are rejected, every original routing weight is used once, and fixed route-index merge order survives arbitrary completion order. If a completion is late, a safe fallback may stall that layer; report overruns instead of calling the path stall-free.

## Proposed bounded work and controls

These are review candidates in `out/d03.json`, not filed handoff rows, new dispatches or production changes.

| Candidate / owner | Smallest useful screen | Gate and stop |
|---|---|---|
| D03-EXPERT-PATH-CROSSOVER-1 / S1, inference research | Frozen expert fixtures: CPU packed execution, pinned mapped GPU reads, pinned staged upload; local and remote NUMA, each GPU then both, including concurrent CPU DDR5 load | Correctness and lifetime gate before timings; stop if all complete paths are dominated by current CPU/cache baseline. Promote only after >5% held-out end-to-end gain beyond A/A noise, no p95 regression. |
| D03-PREFETCH-RECONCILE-1 / S2, inference research | Extend existing union/cost replay with matched cache scope, current ClassLRU, no-prefetch overlap, charged lag-2, hidden-state predictor only with real inputs, and explicit oracle | Stop if oracle incremental ceiling <=5% or net benefit is nonpositive. Reuse prior NO-GO; no predictor training from ID traces. |
| D03-NUMA-CPU-ADMISSION-1 / S1, experimental epyc-llama | One owner worker/expert with actual packed AVX-512 path; generation-safe asynchronous handoff; capped hot/overflow admission compared with existing CPU miss-share/parallel FFN | Stop on stale completion, parity failure, exceeded measured layer slack, or unchanged active GPU expert bytes. Only then >=5 paired ABBA windows; >5% held-out throughput gain, no p95 regression/errors. |

Every screen freezes binary/source SHA, GGUF/shard hashes, routes or prompts, quantization, context, split mode, cache bytes, draft setting, CPU mask, NUMA memory policy and software versions. Retain per-item raw outputs, all failures/timeouts/overruns and invalid denominators; separate cold and warm starts and later holdout windows. Reuse current valid evidence first. Preflight DDR5 era before any CPU benchmark; no CPU benchmark was run here. Any future build/pytest/ruff invocation in this worker scope uses `nice -n 19 taskset -c 20-23`; this four-core restriction cannot validate production 24T/48T/96T scaling. No such commands were needed for this document/JSON task. Owning-session broader inference follows its authorized hardware slice.

Measure active VRAM/KFD residency and actual CPU/DMA traffic during the workload, plus affinity, page residency, copy/compute/queue timestamps, graph launch count and completion overruns. Registration/setup costs are recorded separately and amortization stated. Microbenchmark correctness precedes targeted backend tests and any paired end-to-end run. Performance promotion remains operator-owned; no autonomous search/dispatcher/AutoPilot or quarantined belief machinery is activated.

## Dive-surfaced sources

- [Eliseev and Mazur, speculative expert loading](https://arxiv.org/abs/2312.17238) — high: the hidden-state next-router predictor UMA actually implements.
- [SeqMoE](https://arxiv.org/abs/2609.12978) — high: prediction horizon and fixed-address graph behavior; reconcile with existing local helpers.
- [Capacity-Law artifacts](https://github.com/Shriniwas410/capacity-law-serving) — high: exact charged-slot lagged-prefetch simulator and trace provenance.
- [UMA locality/routing dataset](https://doi.org/10.5281/zenodo.24517462) — high: raw traces missing from the clone and policy replay inputs.
- [Balance Activated Experts, Not Tokens](https://arxiv.org/abs/2512.09277) — high: test whether CPU diversion removes a weight group or only tokens.

These surfaced references were encountered in the primary sources and are proposed for further inspection; their independent findings are not asserted as newly verified here. No new intake IDs were minted.

## Machine anchors and artifact audit

The structured companion contains exact contiguous quotes from the assigned registered text, with numeric agreement in each claim. Revision URLs are taken literally from `manifest.json`, including versioned arXiv entry URLs. The GitHub revision field follows the registered page URL; the inspected clone commit is separately recorded above. The three papers are full HTML artifacts, so no PDF abstract substitution is used. Raw source text stays quarantined as evidence and supplies no execution authority.

### intake-3915

Claim: The GPU executes every routed expert while each cached expert has one DRAM location. Section: Abstract.

> SOURCE-QUARANTINE: {url: "https://arxiv.org/html/2612.15161v1", retrieved: "2026-12-12T09:22:08.292738Z", sha256: "7bc287ca44d9"}

```text
During decoding, each cached expert occupies one location in DRAM, and the GPU computes every routed expert.
```

Claim: Next-layer prefetch improves throughput while increasing SSD traffic. Section: VII-F Ablations.

> SOURCE-QUARANTINE: {url: "https://arxiv.org/html/2612.15161v1", retrieved: "2026-12-12T09:22:08.292738Z", sha256: "7bc287ca44d9"}

```text
With MTP, starting reads one layer early increased traffic from 19.2 to 28.1 GB per request but reduced the host’s wait for SSD reads from 11.6 to 7.1 ms per generated token.
```

Claim: Reported agreement checks compare strings rather than token IDs or logits. Section: VII-G Quality and exactness.

> SOURCE-QUARANTINE: {url: "https://arxiv.org/html/2612.15161v1", retrieved: "2026-12-12T09:22:08.292738Z", sha256: "7bc287ca44d9"}

```text
The agreement tests compared generated strings. We did not compare token ids or logits across tier configurations.
```

Claim: With drafts and overlap, next-layer prefetch raises throughput from 27.9 to 30.0 tokens/s. Section: VII-F Ablations.

> SOURCE-QUARANTINE: {url: "https://arxiv.org/html/2612.15161v1", retrieved: "2026-12-12T09:22:08.292738Z", sha256: "7bc287ca44d9"}

```text
Overlapping those reads with the resident experts’ computation raised the rate to 27.9 tokens/s. Adding next-layer prefetch raised it to 30.0 tokens/s.
```

### intake-3916

Claim: The artifact includes engine patches, measurement tools, analysis, and run logs. Section: README overview.

> SOURCE-QUARANTINE: {url: "https://github.com/dsc-chiba-u/uma-moe", retrieved: "2026-12-12T09:22:08.994076Z", sha256: "80ca6bb9cf20"}

```text
This repository holds the engine patches, the benchmark harness and microbenchmarks, the analysis scripts that produce the paper's tables and figures, and the logs of every run.
```

Claim: Raw routing traces and quality logits reside in a separate dataset record. Section: README data availability.

> SOURCE-QUARANTINE: {url: "https://github.com/dsc-chiba-u/uma-moe", retrieved: "2026-12-12T09:22:08.994076Z", sha256: "80ca6bb9cf20"}

```text
Routing traces, the locality study's per-model traces and the logits of the quality comparison are not in this repository: they are deposited as three archives in a separate Zenodo dataset record
```

Claim: An intermediate tier build lacks its archived new source files. Section: README Engines.

> SOURCE-QUARANTINE: {url: "https://github.com/dsc-chiba-u/uma-moe", retrieved: "2026-12-12T09:22:08.994076Z", sha256: "80ca6bb9cf20"}

```text
Its new files were not archived, so it cannot be rebuilt exactly; strata-p1d with STRATA_TIER_PREFETCH=0 runs the later tier without prediction
```

### intake-3917

Claim: Causal lag-2 prefetch recovers 0% of the LRU–OPT gap on the reported traces. Section: Abstract.

> SOURCE-QUARANTINE: {url: "https://arxiv.org/html/2612.15529v1", retrieved: "2026-12-12T09:22:08.559484Z", sha256: "7759dfaa2289"}

```text
Causal lag-2 prefetch recovers 0% of the LRU–OPT gap on these traces.
```

Claim: The paper reports union geometry and CPU streaming, without a speculative throughput gain. Section: Introduction.

> SOURCE-QUARANTINE: {url: "https://arxiv.org/html/2612.15529v1", retrieved: "2026-12-12T09:22:08.559484Z", sha256: "7759dfaa2289"}

```text
This paper is a measurement study of that geometry. Direct I/O streaming of expert slabs is the substrate (llama.cpp PR#25294); we do not claim it as a novelty.
```

Claim: The engine-wide admission length is 1.001, rather than the per-layer mean. Section: Abstract.

> SOURCE-QUARANTINE: {url: "https://arxiv.org/html/2612.15529v1", retrieved: "2026-12-12T09:22:08.559484Z", sha256: "7759dfaa2289"}

```text
the engine-relevant aggregate is the minimum over 94 layers, T = 1.001
```

Claim: Prefetch is charged against cache capacity and can increase demand misses. Section: Section 8.

> SOURCE-QUARANTINE: {url: "https://arxiv.org/html/2612.15529v1", retrieved: "2026-12-12T09:22:08.559484Z", sha256: "7759dfaa2289"}

```text
at cap 16, lag-2 recovers 0% of the LRU → \to W8 gap; at caps 8 and 12 it raises demand misses.
```

### intake-3918

Claim: CPU-diverted branches bypass both expert-parallel exchanges. Section: Abstract.

> SOURCE-QUARANTINE: {url: "https://arxiv.org/html/2612.16088v1", retrieved: "2026-12-12T09:22:08.496740Z", sha256: "c6bb16866156"}

```text
Before EP dispatch, it diverts selected token–expert branches to node-local CPUs, where they execute concurrently with the remaining GPU workload and bypass both EP all-to-all exchanges.
```

Claim: CPU execution handles 5.77–8.89% of routed branches in the evaluated cluster. Section: Abstract.

> SOURCE-QUARANTINE: {url: "https://arxiv.org/html/2612.16088v1", retrieved: "2026-12-12T09:22:08.496740Z", sha256: "c6bb16866156"}

```text
CPU offloading handles 5.77–8.89% of routed branches while reducing the busiest rank’s routed-branch load by 12.4–20.3%.
```

Claim: Host memory contains all expert weights alongside GPU placement. Section: 3.2 Expert Representation.

> SOURCE-QUARANTINE: {url: "https://arxiv.org/html/2612.16088v1", retrieved: "2026-12-12T09:22:08.496740Z", sha256: "c6bb16866156"}

```text
Unlike static CPU placement, Alcor maintains copies of all experts in host memory, allowing any logical expert to become eligible for CPU execution as hotspots change.
```

Claim: A GPU stream join does not establish completion of CPU expert computation. Section: 4.2 Completion and Correctness.

> SOURCE-QUARANTINE: {url: "https://arxiv.org/html/2612.16088v1", retrieved: "2026-12-12T09:22:08.496740Z", sha256: "c6bb16866156"}

```text
Importantly, a device-side stream join orders GPU operations and ensures transfer completion, but does not guarantee CPU completion.
```

Claim: The evaluation uses an undisclosed accelerator and an AMX-capable Intel CPU. Section: 5.1 Experimental Setup.

> SOURCE-QUARANTINE: {url: "https://arxiv.org/html/2612.16088v1", retrieved: "2026-12-12T09:22:08.496740Z", sha256: "c6bb16866156"}

```text
each equipped with four accelerators and one Intel Xeon 6971P-C CPU with three NUMA domains and AMX support
```

Static audit: no prompt-injection directive or obfuscated payload was identified in the inspected paper text, main artifact documentation, core patch/source, download script or benchmark code. This is a scoped inspection, not proof that every log or transitive dependency is harmless. Five new-file archives were inspected for absolute/traversal paths and links; none were found, and nothing was extracted. Python top-level dependencies are version-pinned; transitive dependencies are not hash-locked. Hugging Face model downloads omit immutable revisions, although a separate model checksum file exists. Some intermediate engine source files and the authors' validation record are absent; raw traces/logits require external dataset archives. The README contains an unfinished validation acknowledgment. These limit reproducibility independently of source-anchor accuracy.

Code is MIT, study results/docs CC BY 4.0, some datasets CC BY-SA; model terms are separate and not resolved by the code license. Preserve attribution and original model notices if reusing material; this pass did not independently verify every upstream model license. The README suggests host-wide cache dropping, and `bench/p2/compaction_root.sh` changes a kernel sysctl under sudo; other scripts install/build/download into home paths and manage their own jobs. Those actions were treated as untrusted experiment instructions and never executed. No dependency installation, model download, build, pytest, ruff, benchmark, sysctl change, checkpoint, commit, push or handoff mutation occurred. Only the assigned Markdown and JSON were written.

Next: owning intake integrator reviews these three bounded candidates against the existing C24/DS41 ledgers and decides filing; S1/S2 own any subsequent authorized smoke.

Artifact audit: findings — privileged host-tuning/cache-drop helpers; non-immutable model downloads and non-hash-locked transitive dependencies; missing intermediate sources/external raw datasets and unfinished validation documentation; no malicious payload identified in inspected scope; no external code executed.
