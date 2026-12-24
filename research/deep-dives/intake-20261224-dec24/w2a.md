# Stage-2b Wave-2 dive — worker w2a (run intake-20261224-dec24, policy stage2-quality/v1)

Lane head `c84f3f5b7`. Three wave-2 expansions, all FULL depth, all with 100% read receipts in `receipts/w2a_reads.json`. Claim anchors are verbatim quotes from `text/<id>.txt` and are bound to each entry's `effective_url`.

<!-- ENTRY: intake-4550 -->
## intake-4550 — ISTA-DASLab Qwen3.8-Flash-Next-GSQ-RCO-Coder-GGUF

**Verdict:** worth_investigating · **Relevance:** high · **Novelty:** medium · expanded from intake-4519 (w1a).

**What it is.** w1a flagged this repository as the one new Qwen3.8-Flash-Next (Q38FN) artifact in the ISTA GSQ-RCO collection, because HF displayed roughly 117B parameters against a 177B base. The model card settles the question. This is a capability-targeted *expert prune* of the same base, not a different model. Flash-Next has 512 experts per layer across 48 layers with 10 active per token. The release removes half of the routed experts and keeps 256 of 512 per layer. The remaining weights are stored at 3.5 bpw. The base is 176.9B parameters and 354 GB at BF16. The release has two shards totalling 58.4 GB. Only the 29.6 GB transformer shard has to be resident. The second shard is a 28.8 GB per-layer n-gram table stored as IQ4_NL at 4.5 bpw, and it is neither pruned nor searched. The card says this table is a lookup and may be served from disk. The headline 1.89 bits per parameter is an effective rate: it spreads the removed experts over the original parameter count, so it reports pruning and quantization together.

**Method.** RCO chooses which experts to keep by optimizing the KL divergence between the pruned and unpruned model on calibration data. The card makes a GGUF-specific point that I found important. GGUF stores one expert count for the whole model, so every layer must keep the same number of experts. A single global budget would give ragged per-layer counts that the format can only represent with padding, and the padding gives back the memory saved. RCO therefore runs with one exact budget per layer. The layers are still optimised jointly against the full-model KL, and only budget enforcement is done per layer. This is a cleaner design than top-k-per-layer heuristic ranking, and it carries over directly to any capability-targeted prune we might want to make ourselves.

**Calibration determines what survives.** The vision story is the most instructive part of the card. A first search used only code and agentic calibration data. It removed the experts the vision pathway depends on, so image capability degraded substantially while coding scores were unaffected. The released build was searched with vision in the mixture and keeps the capability. For our use, this means a prune tuned for one role will quietly lose capabilities that other roles rely on. Any adoption has to be gated per role, and a coder-only gate would miss this kind of loss.

**Reported numbers (publisher, xhigh effort).**
- SWE-bench Verified: 82.80 BF16 vs 79.20 Coder, which retains 95.7%.
- LiveCodeBench v6: 87.43 for both, which retains 100.0%.
- An October 17, 2026 update raised SWE-bench Verified from 75.60 to 79.20 and LiveCodeBench v6 from 86.28 to 87.43. Only the first shard changed, so any earlier download of shard 1 is stale.
- Both suites are coding suites. The card states that general-task degradation is an accepted cost.

**Hardware lens.** Pruning reduces capacity. It does not reduce the bytes read per token: decode still touches 10 experts per token at 3.5 bpw. On Zen 5 DDR5 decode, which is bandwidth-bound, the per-token cost is therefore about the same as the unpruned GSQ-RCO build at equal bpw. The real benefit is residency. The 29.6 GB shard plus the 907,543,008-byte BF16 mmproj (listed in the HF tree extra) fit on one 64 GB MI210, with room left for KV. The 28.8 GB n-gram table can stay in host RAM. That puts a 176.9B-parameter base on a single gfx90a card plus host memory, which our current unpruned Q38FN placement cannot do. The HF tree also shows `IQ1_M/` and `tensor-allocation/` directories. The first-shard filename carries an IQ1_M label, and intake-4500 recorded IQ1_M as mmvq-only on HIP. Per-tensor kernel coverage on gfx90a is therefore the first thing to check.

**Mechanism outcomes.**
- Adopt the pruned build as an eval-tower candidate for `cpu-gpu-hybrid` (evidence: intake-2206).
- Adopt the n-gram-shard-off-resident-set placement as an INF-70 probe for `epyc-cpu`.
- Monitor RCO per-layer budgets as tooling for our own role-targeted prunes (intake-2470).
- Strata is already covered as intake-1934.

**Actions.**
- w2a-A2: load-check and kernel coverage on HIP and Zen 5.
- w2a-A1, after A2: A/B against the unpruned GSQ-RCO Q38FN on coder suites plus one general suite, with KLD against the A/A floor.

**Expansion.** Of the five sidecar links, four are already in the KB (Q38FN GSQ-RCO intake-2206, RCO intake-2470, GSQ intake-2465, Strata intake-1934). The fifth is the entry's own banner asset, a duplicate alias. All five are skipped.

<!-- ENTRY: intake-4553 -->
## intake-4553 — AMDResearch/AMD-DMA-Latte

**Verdict:** worth_investigating · **Relevance:** medium · **Novelty:** medium · expanded from intake-4523 (w1e, DMA-Latte paper, MICRO 2026).

**What it is.** This is the official artifact for the DMA-Latte paper. It implements all-gather and all-to-all on AMD system-DMA (sDMA) engines. These engines move data across GPU HBM and xGMI links while leaving the compute units free for kernels. The repo sweeps transfer sizes from `MIN_SIZE` (default 128 bytes) to `MAX_SIZE`, doubling at each step, and prints one CSV row per size: size, time in µs, algbw and busbw. It discards the first 5 iterations as warmup. Each run then validates correctness: buffers are pre-filled with deterministic patterns and the results are compared element by element on the CPU. That validation step makes the benchmark trustworthy as a measurement tool rather than just a timing loop.

**The four packet strategies.**
- `pcpy` (parallel copy, one engine per destination) is the baseline.
- `bcst` uses a broadcast packet: one command writes to 2 destinations.
- `swap` does a bidirectional in-place exchange in a single DMA command.
- `b2b` issues all of a GPU's destination copies back-to-back on one engine.

The README states that `bcst`, `swap` and `b2b` cut DMA command count and synchronization overhead relative to `pcpy`. `PRELAUNCH=1` queues commands ahead of time and triggers them with a memory write, which takes command creation out of the latency-critical window. `SYNC_TYPE` picks the completion primitive; the default is 2, an SDMA 64-bit atomic decrement that is HSA compatible. Per-variant speedups are in `PERFORMANCE.md`, a separate file the README links to. The paper dive in w1e already covers the paper-side results.

**The p2p phase breakdown is the piece we can use.** The `p2p`/`latency` mode times a single GPU-to-GPU copy in four phases:
- control: CPU command creation and ring submission
- schedule: doorbell handover
- copy
- sync: completion propagation

The README states that the non-copy phases dominate at small transfer sizes. This matters for our hybrid serving. KV block moves, expert-weight staging and host↔device shuffles in `cpu-gpu-hybrid` placements are often small. If fixed launch overhead dominates there, batching transfers (the `b2b` idea) and pre-launching them are the right levers. Raw bandwidth tuning would not help.

**Hardware lens.** The primary target is gfx942 (MI300X/MI325X/MI355X) in SPX mode. The README lists MI210 (gfx90a) as supported and calls round-robin engine assignment fine for MI210, so the code should build and run on our ROCm stack with no engine map. Two local facts decide what the measurements mean:
1. Whether our two MI210s are joined by an xGMI bridge or only by PCIe. Check this first with `rocm-smi --showtopo`.
2. Which Zen 5 cores issue the commands. The control phase is CPU-side, so the benchmark should be pinned like the serving process.

Packet-level support for broadcast and swap on gfx90a still has to be confirmed from the source tree. The queue infrastructure is adapted from kfdtest under MIT, and the repo itself is MIT (Copyright 2026 AMD), so licensing raises no issue.

**Mechanism outcomes.**
- Adopt the p2p phase-breakdown probe on our MI210 pair for `cpu-gpu-hybrid` (action w2a-A3, owner kv-cache-program).
- Monitor `b2b` and `PRELAUNCH` for `text-serving` until the probe shows control and schedule dominating at our copy sizes.
- Monitor broadcast and swap packets. Two-GPU collectives are a small term in our current serving shapes.

**Expansion.** Both sidecar links point at the entry's own repository. One is the clone/citation URL already in this run. The other is a BibTeX parsing artifact with a trailing brace. Both are skipped as duplicate aliases.

<!-- ENTRY: intake-4554 -->
## intake-4554 — ZhangShuai1230/CaDDTree

**Verdict:** worth_investigating · **Relevance:** high · **Novelty:** low · expanded from intake-4528 (w1h, CaDDTree paper).

**What it is.** This is the official code for Cost-Aware Diffusion Draft Trees. Each decoding round, CaDDTree picks the throughput-optimal draft-tree budget using a provably efficient greedy algorithm. w1h already dove the paper and recounted its tables: CaDDTree beats the DDTree oracle in 16 of 32 cells, ties in 2 and is slower in 14. The paper is therefore covered. This dive asks what the code adds beyond it. The README is short (2,136 bytes), and its value is the profiling and fitting protocol.

**The protocol, step by step.**
1. Profile verification latency once per (model, hardware) pair, measuring how verification latency scales with draft-tree size.
2. Measure the per-round draft-model latency Cd. This step is launched with `torchrun --nproc_per_node=8`.
3. Fit a convex cost model from the verification profile and Cd (in seconds), written to `cost_models/<model>_convex.pt`.
4. Run the benchmark. The example uses math500 at temperature 0.0. Supported datasets are math500, gsm8k, aime25, humaneval, mbpp, livecodebench, mt-bench and alpaca.

Pre-fitted cost models are provided only for Qwen3-4B and Qwen3-8B on 8× A800. The README says to re-run Steps 1–3 when the same models run on different hardware. That instruction tells us the cost curve is the hardware-specific part, while the greedy rule itself is portable. All experiments ran on 8× A800 in bfloat16. flash-attn has to be installed from a prebuilt wheel matching the local PyTorch and CUDA versions.

**Provenance detail.** The LICENSE (MIT) names Liran Ringel as copyright holder. Ringel is the DDTree author, while the repository belongs to ZhangShuai1230. The most likely reading is that CaDDTree is built on the DDTree codebase. That is useful for porting: diffing this repo against upstream DDTree should isolate the cost-aware delta to a small set of files, mainly the profiling scripts, the fit script, and the stop rule inside the tree builder.

**Hardware lens and overlap with our stack.** Our llama.cpp fork at `b50185a54` already has `common_dtree_build_greedy` (speculative-tree.cpp:157) and a `common_dtree_auto` chooser. The greedy stop is therefore covered. What we lack is a locally measured cost curve. On the MI210, the verify-latency curve against node count has steps that follow the HIP MMQ batch tiles. The 27B role always runs dflash2, so that pairing is the first profile to take. On Zen 5, verification is DDR5-bandwidth-bound: the curve stays flat while the weight stream dominates and rises once activations and attention over the tree start to matter. The A800 cost files do not transfer to either device. The useful move is to port Steps 1–3 to llama-server timings (prompt-eval on synthetic trees over a context grid) and feed the fitted curve into `common_dtree_auto::choose`.

**Mechanism outcomes.**
- Greedy per-round stop: covered, with mapped evidence in our llama.cpp fork.
- Per-(model, hardware) convex verify-cost profiling: adopt for `text-serving` (action w2a-A4, owner speculative-decoding).
- The same protocol for CPU verification on EPYC: monitor, since the seeded autopilot guardrail says GPU tree shapes do not carry over to CPU unmeasured.

**Expansion.** The run listed no sidecar candidates. The audit found one GitHub dependency link, the flash-attention releases page, which is an install dependency with no method content. It is skipped as baseline_or_dependency.
