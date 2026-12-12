# Wave-2a: MI210 overlap, DMA collectives, mKernel and UCCL-EP

Date: 2026-12-12. Origin: **intake-3932**, d06 Exposed Communication literature expansion. Entries intake-3961–3964 are discovered_via **dive**, each dependent on that Wave-1 ID. Preparation artifacts only; no handoff filing or inference run.

## Findings and attribution boundaries

**Keep the existing D06-HIP-AR-SDMA-CROSSOVER-1 probe and sharpen its controls.** Direct MI210 evidence confirms overlap interference, but neither paper supplies a measured MI210 PCIe SDMA/RCCL crossover. The current llama candidate already implements host-staged copies plus a device add kernel. UCCL supplies actual HIP EP synchronization code; mKernel supplies CUDA fusion designs that require substantial port work. None establishes a local serving speedup.

Read the full four registered fetched text snapshots. Repository code was inspected at mKernel `760bbd8534592aa5b6ea7f015ce7526c828ba68b` and UCCL `0f9e06ff3efaaee95a11bf59cd247ccc6288a783`; both HEADs match w2_manifest.json. JSON source_revision preserves the exact manifest effective URL; repository commit pins are supplementary evidence in notes, since the manifest effective URLs use mutable main. No installer, external script, build or GPU benchmark was executed.

## intake-3961 — actual MI210 results, without invented DMA findings

Source: [Characterizing Compute-Communication Overlap](https://arxiv.org/abs/2507.03114v1), registered [HTML revision](https://arxiv.org/html/2507.03114v1), §IV–V.

The explicit MI210 FSDP result is **11.3% average compute-kernel slowdown, 23% peak**. The metric is `(compute_overlap − compute_isolated) / compute_isolated`; derived compute-time factors are **1.113× average, 1.23× peak**, not end-to-end factors or serving throughput losses. Workloads are GPT/LLaMA training, using PyTorch 2.4, ROCm 6.2 and RCCL on AMD; timings are averaged over 25 runs. This is CDNA2-relevant evidence, not a measurement of the local serving stack.

FSDP all-gather/reduce-scatter increases resource competition, with the reduction itself requiring computation; overlap ratios reach 42% across the evaluated configurations. Pipeline send/receive is less intensive. The paper attributes slowdown to shared-resource contention and examines power pressure; it does not isolate a quantitative MI210 CU-occupancy penalty. Its **18.9% mean / 40.0% maximum** compute slowdown is aggregate across devices/workloads. The explicit 40% example is **MI250**, GPT-3 13B, batch 8, with overlapping iteration latency 45% above the hypothetical ideal. The reported trend is that overlap beats sequential execution but falls short of interference-free ideal execution. Do not treat slower individual compute kernels as proof overlap hurts end-to-end latency.

**Requested crossovers and PCIe findings are absent from this source.** There is no SDMA mention, engine-selecting API, copy-engine benchmark, absolute startup microseconds, or MI210 RCCL-versus-copy bandwidth/latency crossover. The only PCIe occurrence is a bibliography title. §IV-A describes AMD interconnection as **Infinity Fabric, 300GB/s**, and §II explicitly describes MI210/MI250 fabric-connected systems. That stated topology cannot stand in for our stipulated two-card PCIe Gen4 path. Plot-only per-configuration values were not digitized or guessed from extracted text. The exact MI210 numeric values above are the explicit prose results.

## intake-3962 — ConCCL is MI300X precedent

Source: [Optimizing ML Concurrent Computation and Communication with GPU DMA Engines](https://arxiv.org/abs/2412.14335v2), registered [HTML revision](https://arxiv.org/html/2412.14335v2), §II, IV–VII.

The testbed is **8× MI300X**, fully connected Infinity Fabric: seven peer links per GPU, **64GB/s/link unidirectional**. MI300X is CDNA3 with **304 CUs, 14 DMA engines**, eight XCDs, per-XCD L2 and a memory-side Infinity Cache. These quantities and cache-coherence arguments are not an MI210 SDMA inventory or CDNA2 guarantee. Methodology uses rocBLAS/RCCL, independent streams, 15 executions with 6 warmups and 9 measured executions; the studied GEMMs are training-size LLaMA shapes plus synthetic communication pairings.

The **exact engine-selection API named is `hsa_amd_memory_async_copy_on_engine`**. Generic HIP/HSA interfaces are discussed; no specific `hipMemcpy*` name, full API argument/signal-dependency recipe or absolute startup latency is supplied. CPU submits commands into system-memory DMA queues; engines perform reads/writes. The implementation uses a direct collective: for all-gather, each GPU writes its owned buffer to every peer; all-to-all delivers peer-specific slices. These are data movement collectives, with no arithmetic reduction.

**Crossover evidence:** ConCCL PoCs are up to **4× slower below 32MB collective size** because CPU launch/synchronization cost is not amortized. At larger sizes, the text specifically says **all-gather reaches RCCL parity**. It states the smallest C3 communication size is 128MB; Table II lists larger aggregate-size tags, so per-rank versus collective-byte accounting must be explicit in any reproduction. There is no universal equality at exactly 32MB, no tabulated absolute latency/bandwidth crossover, and no MI210 cutoff. Do not import this threshold into decode-size AllReduce.

**CU contention:** isolated all-gather needs **32 CUs**, all-to-all **64 CUs** before further allocation stops helping; nominal defaults shown are 64 and 56 respectively. Taking corresponding CUs from compute-bound GEMMs causes up to **17–27% slowdown**, while some memory-bound GEMMs improve from cache behavior. Scheduling communication first prevents starvation by an already-launched GEMM. Resource partitioning delivers comparable gains; combining it with schedule prioritization adds no further benefit in that experiment. The paper's heuristic is based on isolated per-device CU-loss tables and roofline estimates, not universal CU ratios.

Baseline concurrency averages **1.13×** sequential performance, realizing **21% of ideal improvement**. ConCCL realizes **66%**; its resource-partitioned variant **72%**, with up to **1.67× speedup** reported overall. A percentage of available ideal improvement is not the same metric as percentage throughput gain. Plain DMA needs no communication-first CU scheduling because its data movement occupies separate engines. Memory-bound GEMM CU throttling can still help.

DMA eliminates CU occupation and, on this MI300X layout, L1/L2 traffic interference; **HBM contention remains**. §VII-B cache arguments rely on MI300X XCD L2 writeback to Infinity Cache at kernel completion. MI210 memory visibility must be established through its runtime/contracts and tests rather than inferred from that chiplet arrangement.

**AllReduce limitation:** engines expose no arithmetic. The paper does not implement DMA-only AllReduce. Its proposed hybrid is reduction/reduce-scatter on compute resources plus DMA all-gather; arithmetic-capable DMA is future hardware discussion. Our two-rank candidate uses another valid hybrid: exchange through host buffers and device-local addition. CPU orchestration also makes NUMA placement and host-submission overhead relevant to EPYC.

## intake-3963 — mKernel code reality and transferable fusion

Source: [mKernel](https://github.com/uccl-project/mKernel), pinned commit above. Inspected `Makefile`, `src/gemm_ar.cu`, `include/operators/gemm_ar/gemm_ar.cuh`, `include/comm/{atomic_u32.cuh,internode/d2h_fifo.cuh}` and launch/dependency files.

The README requires Hopper `sm_90a`; the pinned Makefile additionally has Blackwell `sm_103a`. Both use nvcc/CUDA; no HIP GPU choice exists in the inspected build. GEMM/AllReduce has four persistent CTA roles: compute, intra-node reduction, inter-send, inter-reduce/publish. Compute publishes tiles, intra-node CTAs reduce them, network CTAs submit ready chunks through a GPU-to-host FIFO, and receive CTAs combine arrivals. This is GPU-initiated networking with CPU proxies, not absence of CPU participation.

The concrete GEMM tile constants are **ROW_BLOCK=128, COL_BLOCK=256, RED_BLOCK=64**; two half-row output tiles make a **65,536-byte BF16 full output tile**. That is already the entire **64 KiB LDS budget of one MI210 CU**, before input staging, multiple pipeline stages, barriers or other shared state. Source uses TMA swizzling, semaphores, warpgroup execution, multicast IPC and NVIDIA MMA support. A gfx90a port needs new MFMA tiling, wave64 work assignment, smaller staged LDS footprint and suitable transport, not mechanical API renaming. These source-level constants are not paper benchmark claims.

`comm/atomic_u32.cuh` wraps PTX GPU/system acquire/release operations. `internode/d2h_fifo.cuh` packs command bodies before publishing headers, uses cached tails for backpressure and host atomics for consumption. Its GPU-scope release choice for host-pinned command publication is accompanied by an H100-specific cost rationale; **do not transplant that ordering choice into HIP**. Prove payload-before-ready visibility, multiwave producer completion, scope and buffer reuse on the target. Tile readiness and role ownership transfer conceptually; raw PTX and NVSwitch assumptions do not.

Build cost: implement MFMA/LDS compute pipeline, replace multicast/peer exchange and device atomics, adapt two-rank ownership, then validate each boundary. No blanket dismissal based on missing HIP plumbing. First test whether existing chunked AllReduce plus independent GEMM work gives a useful ceiling; only a measured residual gap warrants a persistent fused implementation.

## intake-3964 — real HIP EP support, gfx90a still unverified

Source: [UCCL-EP](https://github.com/uccl-project/uccl/tree/main/ep), pinned commit above. Inspected `ep/setup.py`, `include/{ep_configs.cuh,ep_utils.cuh,ep_event.hpp,d2h_queue_device.cuh}`, `src/{intranode.cu,internode_ll.cu}`, ROCm test Makefile and routing/correctness tests.

ROCm support is implemented. Setup chooses `PYTORCH_ROCM_ARCH`, then `TORCH_CUDA_ARCH_LIST`, then rocminfo, falling back to **gfx942**; set **gfx90a explicitly** for MI210. AMD compilation disables SM90 features and enables the aggressive atomic default. `ep_configs.cuh` defines **WARP_SIZE=64** and a full wave mask. `tests/Makefile.rocm` separately hardcodes gfx942 and would need an isolated experimental target override. Choosing the architecture proves neither compilation nor runtime correctness; neither was run here.

HIP synchronization uses workgroup acquire/release barriers, `__builtin_amdgcn_wave_barrier`, agent/system `__hip_atomic_*`, compiler fences and `s_waitcnt lgkmcnt(0) vmcnt(0)` before relaxed loads/stores on the aggressive path. Wait loops use AMD sleep/wakeup. The README warns of stale cross-GPU tail pointers and combine deadlock over XGMI without the aggressive path; treat this as upstream-observed failure mode, not a universal proof that every acquire/release operation on CDNA is invalid. No synchronization fix is assumed complete merely because one producer thread drained its own writes: multiwave participation must be verified.

`ep_event.hpp` records events and stream waits; dispatch/combine APIs offer `async_finish` and receive hooks. `d2h_queue_device.cuh` packs transfer commands and optionally delegates to an MSCCL++ FIFO. These give concrete completion/lifetime boundaries for overlapping communication with **independent** expert GEMMs. GPU initiation still has CPU proxy work in the RDMA path; this is not ConCCL-style SDMA collective offload.

Published AMD numbers concern MI300X/MI355X with xGMI and RDMA, not two MI210s over PCIe. MI210 has no native FP8/FP4 arithmetic; begin with BF16 dispatch/combine, audit unconditional FP8 headers/template instantiations and compilation costs separately. Transporting packed low-bit bytes would not add hardware arithmetic support. A peer-access failure is a host-staging engineering cost; it does not remove the method from consideration. No NIC requirement should be imported into an intra-node baseline without checking the actual initialization/build dependencies.

EP dispatch routes selected tokens; combine returns weighted expert outputs. These are **not tensor AllReduce semantics**. Integrating UCCL into llama MoE requires token layout/routing, buffers, stream/event/graph lifetime and dependency work. A separate stream cannot overlap an AllReduce with its own dependent next GEMM. Independent microbatch or expert work must exist, and splitting batches can shrink GEMMs enough to lose more MFMA throughput than communication overlap saves.

## Local overlap and novelty check

Read `ggml/src/ggml-cuda/allreduce.cu` at frozen **fdfabc802** and candidate **3443d45ce** with git show; inspected dispatcher context and d06's existing proposal. Frozen HIP returns nullptr/false from internal AllReduce stubs. Candidate adds HIP coherent mapped host buffers, system-scope flags, protected event rings, chunked D2H/peer-H2D and a device add kernel. Its copy-path default threshold is **1 MiB of wire bytes**, HIP inner capacity **4 MiB**, heuristic chunks **512 KiB–2 MiB**, minimum explicit chunk **256 KiB**. These constants are not measured optimum thresholds.

In the candidate, each H2D waits for its peer D2H chunk, but **addition begins after all H2Ds assemble the peer tensor**. Therefore this is transfer pipelining, not mKernel's tile-ready compute/reduction fusion. Events protect host-buffer and device scratch reuse. BF16 wire conversion changes byte counts and numerical semantics; keep precision fixed for dispatch tuning. Source comments identify copy-engine intent, but only an overlapping runtime trace can prove actual SDMA activity; no such evidence was collected here. Direct GPU peer DMA is not established by this host-staged implementation.

Searched active handoff markdown (including followed links) for ConCCL/UCCL/SDMA/internal-AllReduce and inspected the kernel promotion handoff; found no matching closure of this proposed crossover task. D06 already proposes **D06-HIP-AR-SDMA-CROSSOVER-1**; retain that identity rather than duplicating it. Scoped `ref-orch/src` searches found no UCCL/SDMA/RCCL/allreduce implementation, and source inspection supplies no EP consumer integration. This is a scoped overlap check, not an exhaustive audit of every repo or live process.

## Hardware principles: evaluate each on both targets

Ground truth: MI210 gfx90a/CDNA2, wave64, 64 KiB LDS/CU, 32 LDS banks, MFMA FP16/BF16/INT8, no native FP8/FP4; two PCIe Gen4 x16 cards. EPYC 9655: Zen5 AVX-512 including BF16/VNNI, NPS4, 1 MiB L2/core, 384 MiB aggregate L3 across CCDs, E22 DDR5-5600 ~539 GB/s. Aggregate L3 is not uniform shared storage.

| Extracted principle | MI210 application | Zen5 EPYC application |
|---|---|---|
| Measure overlap interference rather than assuming independent durations | Pair isolated compute, communication and overlap; preserve clocks/power and prove simultaneous activity | Pair CPU/proxy-only and concurrent DDR loads; remote NUMA traffic and CPU spin can dominate |
| DMA moves bytes off compute resources, not off memory/links | Existing copy-plus-add preserves arithmetic; verify SDMA and HBM/PCIe interference | DMA still consumes PCIe and host DDR; CPU AVX-512 reduction adds traffic and conversion costs |
| Payload-aware dispatch amortizes startup | Sweep real wire bytes around current cutoff; separate F32/BF16 semantics and graph paths | Coalesce submissions and aligned staging buffers; CPU startup and cross-NUMA traffic remain in latency |
| Schedule lower-resource work first or partition resources | Compare comm-first with GEMM-first only when dependencies permit; calibrate local CU masks instead of importing MI300X counts | Reserve domain-local proxy cores where useful; core partition does not partition DDR bandwidth |
| Tile/chunk readiness and persistent roles expose finer overlap | Rebuild MFMA wave64 pipeline within 64 KiB LDS and 32-bank constraints; avoid occupancy deadlock | Batch contiguous expert/token work for AVX-512; CCD-local producer/consumer queues avoid false sharing |
| Layout and buffer ownership determine safe fusion | Preserve peer-specific token order, inactive zeros, tails and aligned vector access; reduce output tile footprint | Cache-line-separated flags, contiguous vector sums and bounded L2 working sets; aggregate L3 is not a single staging pool |
| Scope-correct payload publication and completion | Prove release/acquire, wave/workgroup participation, wait counts and scratch reuse; no transplanted PTX shortcut | Host atomics and explicit lifetime protect DMA/proxy queues; isolate tail/head cache lines |
| Quant packing changes bytes and arithmetic | BF16 first; software low-bit conversion is an explicit cost, never hardware FP8/FP4 | AVX-512 BF16/VNNI layouts and scalar tails need separate conversion/error accounting |
| Graph-aware independent work is required | Preserve dependency/event boundaries; measure GEMM shrinkage from microbatch/expert splitting | Proxy batching and NPS4 placement trade dispatch latency against cache/DDR contention |

No local measurement was performed. Any later CPU benchmark must use E22 preflight and placement controls; any later GPU run needs an owned slot and runtime engine/residency evidence. Proposed build/test commands must use `nice -n 19 taskset -c 20-23`; none was needed for these artifacts.

## Bounded follow-through for the owning integrator

**Refine D06-HIP-AR-SDMA-CROSSOVER-1** in S1 research / `kernel-champion-and-promotion.md`. Freeze source/binary, ROCm, topology, payload, model/prompt/KV/batch/graph and wire-precision inputs. Use candidate CU-mapped versus copy-plus-add, RCCL-SHM and sequential controls; probe direct peer accessibility without changing IOMMU. First check tails/inactive shards, slot reuse, graph/non-graph and repeated adversarial timing. Match bit-exact expectations to unchanged arithmetic; any reduced-precision arm has separate predeclared oracle tolerance.

Sweep actual decode/prefill activation sizes around 1 MiB, and useful chunk sizes around 256 KiB–2 MiB. Record per-rank raw outputs, slowest-rank latency, comm-alone/GEMM-alone/overlap, full dependent-layer latency, CPU launch/sync, during-run power/engine activity and host-memory effects, including all invalid/failure/timeout denominators. Compare `Tcopy = Lcopy + transfer(B) + Tadd + Tsync` against CU time with measured overlap interference; do not model staged two-way traffic as a single ideal PCIe transfer. Pilot variance determines sample count and minimum useful effect before inferential A/B. Stop on correctness error, deadlock, futility or a resolved crossover; only a targeted-backend-test pass plus held-out/later serving replay can justify changing a threshold.

**W2A-GFX90A-BF16-EP-SMOKE-1**, same S1 research owner/destination, is a distinct MoE feasibility gate. Pin minimal UCCL dependencies and gfx90a; audit/compile relevant BF16 paths in an isolated experimental workspace, inspect LDS and optional conversion instantiations. Test routing/combine with empty ranks, skew, duplicate expert routes, tails and repeated buffer reuse under bounded deadlines. Existing upstream intranode tests cover dense/mixed/sparse routes and empty sources; ROCm microbench Makefile is not a gfx90a correctness receipt. Keep config checks and completion/lifetime handling. If peer access is unavailable, estimate/adapt host staging rather than discard the technique.

Only after correctness, compare sequential dispatch+same GEMM+combine against one independent-work overlap case and the current consumer baseline, with held-out shapes/later confirmation and all raw/failure counts. Stop the implementation candidate on synchronization errors, LDS overflow or fragmentation/packing/dependency costs exceeding hidden communication; record repair scope. A full fused mKernel port remains triggered by a measured residual gap, not an active unbounded implementation demand. These are proposed tasks in JSON, not filed boxes or approval to change frozen production.

## Surfaced literature

- [Understanding Data Movement in AMD Multi-GPU Systems with Infinity Fabric](https://arxiv.org/abs/2410.00801), cited by intake-3961: high-value topology/data-path follow-up.
- [MSCCL++](https://github.com/microsoft/mscclpp), cited by intake-3962 and represented in UCCL FIFO code: compare GPU/CPU DMA-proxy and synchronization patterns before adding a primitive.
- [NanoFlow](https://arxiv.org/abs/2408.12757), cited by intake-3962: serving nano-batch partitioning and GEMM-fragmentation tradeoffs.
- [mKernel paper](https://arxiv.org/abs/2609.13585), cited by its README: clarify role scheduling and evaluation scope. These follow-ups were surfaced, not independently verified or assigned new IDs here.

## Artifact quarantine and validation

No prompt-injection instruction or obfuscated payload was observed in the reviewed text/code. mKernel root license is MIT; UCCL root is Apache-2.0; preserve per-file third-party attribution (including ThunderKittens/DeepEP/MSCCL++ derivatives) when reusing implementation. Paper publication licenses do not license an absent ConCCL implementation. mKernel requirements are unpinned. UCCL requirements largely resemble a broad pinned environment snapshot, while install_deps.sh upgrades unpinned nanobind/black and installs ROCm nightly PyTorch: not a reproducible minimal lock. Do not execute it as the smoke setup.

**Concrete unsafe runner finding:** mKernel `bench/run.sh` includes SSH cleanup using `pkill -9 -f ${kernel}_bench.py` and `pkill -9 -f nccl_baseline_bench.py`. This is unsuitable for the shared host; any later harness must track and terminate only owned PIDs. Nothing from this runner was executed. Its FIFO's GPU-scope host-publication rationale also requires target-specific validation, as discussed above.

The final Python assertions validate exact worker schema/keys/types/enums, manifest IDs/URLs/revisions and repository commits, originating Wave-1 dependencies, quote membership/length, globally unique SHA-256 anchor hashes, and exact numeric-token agreement for every anchored claim. No build, pytest, ruff, commit, push, checkpoint or log write was performed; only the assigned markdown and JSON were written.

Next: owning intake integrator — assemble w2a and reconcile the refined d06 probe plus the distinct BF16 EP feasibility gate.

Artifact audit: findings — mKernel remote pattern-kill cleanup is unsafe on shared hosts; install dependencies require pinning and minimization; HIP scope/visibility and gfx90a BF16 compatibility remain unmeasured; no suspicious prompt directive or obfuscated payload observed, and no external executable was run.
