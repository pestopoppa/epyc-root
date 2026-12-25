# Stage-2 dive w0c — run intake-20261225-dec25 (stage2-quality/v1)

Worker w0c covers three FULL units: the BFL narrow-kernels post (intake-4561), Datadog's BitsEvolve/Harmony post (intake-4562) and the Inferrax repo README (intake-4563, plus its GitHub page and LICENSE extras). Each source was read end to end through the receipt tool to the `COMPLETE` marker. Every figure and table ID listed in the sidecars has a review row in `w0c.json`.

<!-- ENTRY: intake-4561 -->
## intake-4561 — BFL "Narrow Kernels: Why We Don't Wait for Kernel Libraries"

**Verdict: adopt_patterns (medium).** The post explains how Black Forest Labs uses coding agents to write one kernel per (chip, dtype, shape regime) for FLUX 3 on B200 and H200. Every comparison runs the same FP8-rowwise math against the faster of torch.compile's default and max-autotune modes. Figure 1 gives geomean speedups of 1.60× per kernel, 1.33× per transformer block and 1.43× for the full model on B200. On H200 the same numbers are 1.21×, 1.14× and 1.29×. The per-kernel range bottoms out at 0.93× on H200, so a few kernels still lose. The full-model peak is 1.7×.

**Mechanisms.** The fused-epilogue case is the most reusable idea. The QKV projection, per-head RMSNorm, RoPE and the FP8 cast for attention all run in the GEMM epilogue. This works because the norm reduces over a single head, and a head fits inside one output tile. NCU on one F3-Large call (Figure 4) shows the fused kernel needs 1 launch and keeps the tensor pipe 91% busy. The three separate CUTLASS GEMMs need 3 launches and reach 80%, and eager PyTorch needs 41 launches and reaches 21%. The fused kernel actually moves slightly more DRAM than the CUTLASS arm (3.27 GB vs 2.53 GB per call). The gain comes from occupancy and from eliminating launches, not from saving bytes.

The LoRA kernel appends the r adapter slices to the K loop. One FP32 accumulator first sums the x·W slices (FP8/NVFP4 MMA) and then the xA·B slices (BF16 MMA). The epilogue rounds once, and the adapter output (xA)B is never written to HBM. Swapping adapters only swaps the TMA pointers. Measured overhead is 5.0% against a 4.2% FLOP bound. The compiled unfused path costs about 4× the bound (Figure 6). Folding the adapter into requantized NVFP4 weights is cheaper but gets the adapter's effect 126% wrong, versus 2.4% for the fused path. That is a strong argument against merge-then-quantize for low-bit adapters.

The join kernel computes attention-out and MLP-out into one accumulator. It all-reduces each finished tile over NVLink while later tiles are still computing, then applies the gated residual. Scaling efficiency from TP1 to TP8 is 90% on H200 and 72% on B200, against 40% and 38% under torch.compile. The long-tail kernels include:
- causal 3-D neighborhood attention at head dim 64: 5.9–6.5× faster than NATTEN on B200
- head-dim-512 attention adapted from FA4's MLA forward: up to 10.07×
- a fused nearest-2× upsample + 3×3 conv that never materialises the 4× tensor: up to 4.78×

**Catalog economics.** The catalog holds 13,273 precompiled variants: 9,342 on B200 and 3,931 on H200. On B200, 68% are communication-fused. Their count multiplies across model width, TP degree, LoRA rank, formats and M band. An M band is a range of M that shares one best tiling. Near-duplicate variants compress into a 42 MB wheel that loads lazily. Warmup falls from 40.3 s (cold Inductor) to 2.2 s, but 13 misses cost about 17 s of JIT (Figure 2). The cheapness of a single variant is what enables regime-local tricks. One example: prefetching the RoPE table during the K loop pays only at low K, where the epilogue outlasts the multiplies (Figure 3). There it cuts kernel time by up to 25%.

**Verification contract.** This is the strongest transferable piece. Agents cannot edit the references, checks or timing harness. Kernel outputs are compared by relative L2 error and cosine similarity against an FP64 PyTorch oracle or a library such as FlashInfer. Outputs are pre-filled with NaN so unwritten elements show up, and buffers carry canaries that catch out-of-bounds writes. Eager PyTorch is scored against the same oracle, and a kernel must be no worse than eager. That rule caught two Hopper FP8 routes whose error grows with K. Promoting their FP8 accumulators brought both within 7% of the correctly rounded output, at a 5% time cost (Figure 11). Above the kernel level, ship decisions come from same-seed model runs scored by PSNR/SSIM, then model-assisted and human evals. Agents work best on narrow tasks: one kernel, base-clock profiler metrics, good reference implementations (CUTLASS, QuACK, FA4, FlashInfer) and shared quirk notes.

**MI210 gfx90a analysis.** CDNA2 has no FP8 MFMA, so this dataflow runs as BF16 or INT8 MFMA. There is also no TMA-style asynchronous bulk copy. The overlap that Hopper gets from async loads has to come from software LDS double-buffering inside a wave64 workgroup. Accumulators sit in AccVGPRs rather than a separate tensor memory.

For per-head QK-norm + RoPE in the epilogue, take N-tile = head_dim = 128. The RMS reduction is then a row reduction across the waves that share the tile, done through a small LDS scratch of 128 rows × 4 B. Double-buffered BF16 A and B tiles of 128×32 take 32 KB of the 64 KB LDS. That leaves room either for a cos/sin slice or for computing sincos in registers. This is BFL's low-K prefetch trade, sized for our LDS rather than Blackwell's.

On MI210 the low-K regime is decode and verify (M ≤ 16). There, llama.cpp runs MMVQ/MMQ, and the epilogue is a larger fraction of runtime. The M-band idea maps onto our existing I8GEMM `MIN_M=33` switch and the MMQ `mmq_x` choice. BFL's evidence supports finer bands rather than one cutoff.

Our two MI210s are joined by PCIe Gen4 x16, not NVLink, so a TP=2 all-reduce would dominate much sooner than BFL's TP8 case. The join-kernel shape (reduce each tile as it finishes) is the right design only if TP serving is ever chosen over the current layer/expert split.

**Zen 5 analysis.** The K-concat LoRA trick maps cleanly onto IQK GEMV. In one pass over a ZMM FP32 accumulator, add the MXFP4 W-row dot product and the r-lane xA·B dot product. The F32 adapter vector is never written out. The live DS41F CPU lane applies a rank-1 LoRA on attention output by default (`build_cpu_48t_cool_nodes23_command(lora_path=...)`). For rank 1, the extra work is one FMA per output element. The benefit is small until adapters gain rank or become per-request.

**EPYC actionables.** (1) Extend the AK keep gate (`validate_poison`/`validate_canaries` already exist):
- an FP64 oracle per op
- a rule that the candidate's error may not exceed the reference path's error against that oracle
- a seeded "unpromoted accumulator" mutant that must fail as K grows
- judge files mounted read-only for agent workers

(2) Keep K-concat LoRA as a monitored IQK pattern. (3) Treat M-band tables plus low-K RoPE prefetch as gfx90a MMQ tuning hypotheses for models with per-head QK-norm.

<!-- ENTRY: intake-4562 -->
## intake-4562 — Datadog "Building the fastest, cheapest high-interactivity inference stack with BitsEvolve"

**Verdict: worth_investigating (medium).** BitsEvolve is an agent loop. A lead agent reads Datadog GPU Monitoring traces, sends out subagents that each test one change, then merges the promising changes and benchmarks them under load. It tuned Harmony, Datadog's own engine, behind NVIDIA Dynamo for Scout 1.1, a post-trained DeepSeek V4.1 Flash, on four B200s. Model weights, quantization and sampling were held fixed. Quality was checked on DeepJudge.

Results against a managed provider on identical hardware: 1.4–1.7× median and 1.5–3.6× P90 end-to-end speed, and 1.8× tokens per GPU dollar at matched interactivity. Median decode exceeded 1,300 tok/s at concurrency 1. P90 reached up to 925 tok/s/user, while the provider plateaued near 300.

On AgentX, speculation was forced to 3.51 tokens per cycle, so these runs exclude the tree-speculation gains. Harmony delivered 2.25× the tokens per GPU dollar of the best of 303 public InferenceX runs at the 200 tok/s/user P90 target. It delivered at least 43% more at every target up to 624.7 tok/s/user. Every headline number is vendor-reported, and the cost figures use InferenceX's GPU price estimates.

**Mechanism 1 — adaptive tree speculation (~5%).** DSpark's drafter emits base logits for all K positions at once, then a light sequential Markov head turns them into tokens. A second branch at a low-confidence position therefore only re-runs that head. Verification of the main branch uses block verification. If the target rejects x2, the fork x2′ pays off only when the replacement token z equals x2′.

BitsEvolve draws z with an exponential race, which is the Gumbel-max view of sampling: each vocabulary token gets a random clock that rings sooner the more probable the token is. Using the same clocks as the draw that produced x2′ keeps both samples exact and makes them coincide more often than independent draws would. The race is used only for this one draw, so the main branch loses nothing. At temperature 0 both draws collapse to argmax, so the gain applies only to sampled decoding.

**Mechanism 2 — expert parallelism with replication (+3.4% at one user, +4.7% at two).** Harmony replaces per-expert tensor sharding with whole-expert placement:
- Experts likely to co-activate are kept apart, using router weight-vector similarity as the proxy.
- Hot experts are replicated across GPUs.
- The shared expert lives on every GPU and is costed as two routed experts, because its FP8 weights are about twice a routed FP4 expert's size.
- For each batch, the engine picks the assignment that minimises weight reads on the busiest GPU.

In one replayed layer, this cut a reduction-kernel wait from 23.9 µs to 2.4 µs. As concurrency rises, replication shrinks to free memory for KV cache.

**Mechanism 3 — post-routing adaptive GEMM pipelining (−20%).** The grouped down-projection for a 16-token verify batch spreads 40 tiles per expert over 148 persistent blocks of four 128-thread warpgroups. With 19 experts, the busiest block gets six tiles. Three warpgroups taking two tiles each free enough shared memory for four weight buffers and three activation buffers per warpgroup. Latency falls from 30.73 µs to 24.58 µs, about 20%. The warpgroup count and pipeline depth are chosen after routing, without recapturing CUDA graphs. PDL separately overlapped two expert grouped GEMMs: 36.26 µs of work finished in 24.54 µs.

**MI210 gfx90a analysis.** The adaptive GEMM idea uses only existing gfx90a features. Under a captured HIP graph, the grid and dynamic LDS size are fixed at capture time, but the kernel can read the per-batch distinct-expert count from device memory and branch uniformly. The branch picks how many wave64s per workgroup take tiles and how the fixed 64 KB LDS is split into weight and activation buffers.

The cost is occupancy. A workgroup that claims all 64 KB of LDS runs one per CU on MI210's 104 CUs. That fits decode/verify MMID, where weight streaming dominates and the MFMA units are mostly idle. The 19-expert example matches our DS41F and Q38FN verify batches of 8–16 tokens through `mul_mat_id`, where the number of active experts per step changes with routing. AKX-ALL-35 already separates MMID overlap and per-verify-width profiles, so the measurement plumbing exists.

gfx90a has no programmatic-dependent-launch primitive. The nearest analog to the PDL overlap is to run independent gate/up and down chains of different experts on parallel graph branches. The graph-capture briefs (`DF2-GRAPH-DIRECT-CAPTURE-1`) are where that probe would live.

**Zen 5 / hybrid analysis.** Replication plus least-load assignment matches the dormant ELDR/METRO multi-replica monitor. In our topology the replicas would sit in two MI210 HBM pools and NUMA-local DDR5. The static-pool replay already prices cold CPU execution at 8.2–17.4× better per byte than PCIe uploads. So the useful transfer is the per-batch assignment of an already-replicated hot expert to whichever device is less loaded. Moving weights on demand is the wrong half to copy.

The exponential-race coupling is a sampler-side change. It would sit behind the SPEC-DTREE-DICE sampler hook once tree-mask verification exists for DSpark/DFlash2. Our DS41F + DSpark n4 hybrid arm closed NO-GO in the KV program, so the tree speculation is a monitor item, not a lane change.

**EPYC actionables.** (A1, high) Prototype the device-side (waves, LDS-buffer-depth) branch in the gfx90a MMID kernel. Run ABBA on DS41F/Q38FN verify widths 8–16, gated on a ≥5% MMID improvement and bit-exact output. (A3, low) Add exponential-race replacement coupling when tree verify lands. Pattern note: hot-reloading kernels into a live server shortened their agent loop and is worth recording for when the AutoKernel hold lifts.

<!-- ENTRY: intake-4563 -->
## intake-4563 — erfanzar/inferrax (README + GitHub page + LICENSE)

**Verdict: monitor (low).** Inferrax is an MIT-licensed engine for Apple Silicon written in Rust and Metal 4.1. The extra LICENSE file confirms the standard MIT text. It serves MLX SafeTensors checkpoints straight from a read-only mmap, and its HTTP/SSE server is compatible with both the OpenAI and Anthropic APIs. At fetch time the GitHub page showed 13 commits and 51 forks, with topics including moe and speculative-decoding.

**Mechanisms.**
- **Selective expert residency.** The core argument: only 10 of 512 routed experts (1.95%) activate per token, so most of the checkpoint can stay on SSD.
- **Route-only prefill.** A ~0.8 ms router dispatch finds the exact top-k expert IDs. Multi-threaded storage reads then fetch only the missing experts while attention and the shared FFNs run.
- **Bounded SLRU slab pool.** A hard-bounded segmented-LRU pool keeps hot experts pinned, and one-off prefill scans evict cleanly. All reported runs show 0 B of macOS swap.
- **On-load requantization.** Shared weights are requantized on load, and the README includes a full-vocabulary KLD table: MXFP4 cuts shared weights to 2.67 GiB at mean KLD 0.07791, and int8-row gives 4.08 GiB at 0.00259.
- **Speculation.** DFlash2 and native MTP, with deferred state rollback.
- **Prefix cache.** Multi-checkpoint rolling prefix cache that is said to survive edited messages and reformatted tool JSON.

**Quantitative results (self-reported, M5 Max, greedy, 128 tokens).**

Qwen4-35B-A3B:
- 182.8 tok/s greedy and 274.9 tok/s with DFlash2, against 81.5 tok/s for MLX.
- TTFT rises from 55.4 ms to 71.0 ms on the coding prompt.

Mistral 5 95B-A7B (MTP acceptance about 61–66% across these rows):

| Expert cache cap | Peak footprint | Decode | Warm TTFT |
| --- | ---: | ---: | ---: |
| 12 GiB | 16.08 GiB | 25.5 tok/s | 572 ms |
| 16 GiB | 20.32 GiB | 52.8 tok/s | 253 ms |
| 19 GiB | 23.19 GiB | 91.1 tok/s | 166 ms |
| 28 GiB | 24.95 GiB | 160.1 tok/s | 105 ms |
| MLX full load | 42.62 GiB (+5.20 GiB swap) | 58.8 tok/s | 72–82 ms |

The headline "1.55× faster than full-RAM MLX" therefore compares against a baseline that is itself paging on a 64 GiB machine. Decode throughput falls steeply below the working-set size.

**Transfer to EPYC + 2x MI210.** The design solves a unified-memory problem: there is one pool, and SSD is the only place cold experts can go. Our host has a second compute tier for cold experts, the 96-core Zen 5 with NUMA-local DDR5 at about 460 GB/s. MOE-STATIC-POOL-REPLAY and its Checkpoint #18 replay compared four policies under identical route order:
- utility-greedy static MI210 pool
- capacity-matched LRU
- CPU-share hybrid
- unpatched `-ncmoe`

Dynamic PCIe Gen4 LRU was 1.29×–5.08× slower than a static pool with exact CPU cold execution. That is a measured technical non-transfer of the SLRU policy to the GPU tier.

DS41F is served RAM-resident on the CPU lane, so NVMe RAID0 streaming of experts would put a slower tier under a faster one. Route-only prefill with deduplicated uploads is already priced in our replay at 9.40× upload dedup. The remaining question is whether overlapping uploads with attention helps CAFE-7. Rolling prefix checkpoints are covered by llama.cpp `--cache-ram`/`--ctx-checkpoints`: the KS-G0 live gate showed a 119.5× prefill speedup on a RAM checkpoint hit, with exact output.

**Pixel 9 Pro / graphene tier.** A phone has unified LPDDR and UFS flash and no discrete cold-compute tier, so it matches Inferrax's topology. The bounded-cache curve above (16 GiB → 25.5 tok/s, 23 GiB → 91.1 tok/s) is the right shape for sizing an A3B-class MoE on a phone. The Metal 4.1 NAX kernels do not transfer; the residency policy does. Record it as a reference point for the graphene residency study (A4).

**EPYC actionables.** No change to the EPYC lanes. Keep the static-pool decision, and carry the bounded-cache curve into the planned graphene mobile consumer's residency screen.

## Expansion summary

Inferrax and the BFL post yield 41 GitHub link rows, all closed as skips with typed reasons:
- **BFL links:** NATTEN, the CUTLASS CuTe DSL example trees, QuACK, FlashInfer and the FLUX 3 Klein `dit.py` reference are baselines or dependencies (`baseline_or_dependency`).
- **Inferrax self-links:** subpaths, commits and forks of the in-run repo are `duplicate_alias`.
- **GitHub chrome:** topic, icon and report links are `outside_authorized_scope`.

None of these meets the bar for a wave-1 expansion: an own artifact directly relevant to gfx90a/Zen 5.
