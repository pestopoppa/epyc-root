# W3-A deep dive: HIP launch surface (7.17 Launch API, ROCm 6.2.1 header), bitwise-behaviour paper, Output-Space Hypothesis

- **Date:** 2026-12-05. **Wave:** wave3, shard `wave3a`. **Lane head:** `d6f22d341b7830db458b517f1aaf3f8b1913129d`.
- **JSON:** `/mnt/raid0/llm/tmp/dive-dec05-2026/wave3_shards/wave3a.json`. It holds 4 entries and 38 anchors. Every anchor was checked with `check_quote.check` (found and numeric_ok) by the builder, which fails closed.
- **Scratch:** `/mnt/raid0/llm/tmp/dive-w3a/`
  - `build_w3a.py` (anchor check and assembly)
  - `entries.json`, `operator_checks.json` (inputs)
  - `p3559.fold`, `p3562.fold` (line-folded reading copies)
  - No figures were produced.
- **Context read first:** `w2a-pdl-figure-hip-vocabsplit.md` and `w2b-vosti-racer.md`.
- **In-house code:** read with `git show` at llama.cpp v11 `32a68f07a`, read-only.
- **Local ROCm cross-check:**
  - `/opt/rocm` is `6.2.0-66`. Its `hip_runtime_api.h` matches the 6.2.1 doxygen line for line in every region read.
  - `libamdhip64.so.6.2.60200` was string-grepped.

## Answer to the operator: PDL on gfx90a

**Confirmed: the gfx90a replacement for PDL is fusion, or a persistent kernel that prefetches before an in-kernel barrier.** The ROCm 6.2 headers contain nothing a dependent kernel could use to start its weight-load prologue before its predecessor ends.

**What ROCm 6.2 does have** (6.2.1 header, quoted lines):
- **`hipLaunchAttributeID`** (`:1302-1306`) has three values: `AccessPolicyWindow = 1`, `Cooperative = 2` and `Priority = 8`.
  - They are reachable only through graph kernel-node attributes: `#define hipKernelNodeAttrID hipLaunchAttributeID` (`:1322`) and `hipGraphKernelNodeSetAttribute` (`:7458`).
  - **There is no `hipLaunchKernelEx`** in the 6.2.1 header or in the local 6.2.0 include tree (0 hits). There is no programmatic attribute.
- **One extended launch flag:** `#define hipExtAnyOrderLaunch 0x01` (`:801`), consumed by `hipExtLaunchKernel(..., int flags)` (`:6019`).
- **Cooperative launch:** `hipLaunchCooperativeKernel` (`:5673`) and `hipLaunchCooperativeKernelMultiDevice` (`:5687`), with flags `...NoPreSync 0x01` / `...NoPostSync 0x02`.
- **Stream priority:** `hipStreamCreateWithPriority` (`:2435`) and `hipDeviceGetStreamPriorityRange` (`:2450`).
- **CU-masked streams:** `hipExtStreamCreateWithCUMask` (`:2584`).
- **Stream wait/write value** (marked [BETA]): `hipStreamWaitValue32/64` and `hipStreamWriteValue32/64` (`:2662-2737`).

**New compared with W2-A: a programmatic graph-edge vocabulary is declared**, but it is not usable:
- The header declares `hipGraphKernelNodePortProgrammatic 1` and `hipGraphDependencyTypeProgrammatic = 1` (`:1640-1645`), and `hipGraphEdgeData`, which only `hipStreamBeginCaptureToGraph` consumes (`:6917-6920`).
- The local header comment says the port fires when all blocks "have performed `hipTriggerProgrammaticLaunchCompletion()` or have terminated".
- **That device function is declared nowhere** under `/opt/rocm/include`; the only hit is the comment line.
- So on 6.2 the port can only mean "terminated", which is ordinary completion. This is CUDA-name parity, not a mechanism.
- Whether the runtime honours the edge type is unverified: there is no CLR source on the host.

**The other primitives do not create overlap either:**
- `hipStreamWaitValue*` gates dispatch of later stream work. It cannot overlap a prologue.
- `hipExtAnyOrderLaunch` only drops ordering, and has no wait or signal (W2-A).

**Refinement (engineering inference, not measured):** one more legal shape belongs to the same family.
- **Setup:** the producer and the dependent kernel run on two streams with disjoint CU masks (`hipExtStreamCreateWithCUMask`).
- **Dependent kernel:** prefetches its weights, then spins on a producer flag in global memory.
- **Why it is the same family:** this is still "prefetch before an in-kernel barrier", split across two dispatches.
- **Deadlock-free only with disjoint CUs.**
- **Value on bandwidth-bound decode is small:** the prefetch competes for the same HBM bandwidth, so the gain is the launch gap at most.

**hipLaunchKernelEx introduction version:** NOT-FOUND-IN-SOURCE.
- **Bounds:** it is absent from 6.2.1, and W2-A read it on the HIP 7.14.0 page.
- **3566 does not help:** the HIP 7.17.0 *Launch API* page does not document `hipLaunchKernelEx` or `hipLaunchAttribute` at all. Its contents end at `hipExtLaunchKernel`.

## Per-entry findings

### intake-3566: HIP 7.17.0 "Launch API" page

- **Verdict:** already_integrated. Relevance low, novelty low. **Read depth:** FULL (10,272 characters).
- **Entry points documented:** `hipConfigureCall`, `hipSetupArgument`, `hipLaunchByPtr`, `__hipPush/PopCallConfiguration`, `hipLaunchKernel`, `hipLaunchHostFunc`, `hipDrvMemcpy2DUnaligned` and `hipExtLaunchKernel`.
- **What the page says:**
  - `hipExtLaunchKernel` takes start/stop events plus `flags`. The only flag value is `hipExtAnyOrderLaunch` ("can be launched in any order").
  - `hipLaunchHostFunc` blocks later stream operations until it returns.
  - A launch of `gridDim x blockDim >= 2^32` work items is unsupported.
- **Stage-1 premise overturned:** the page does not settle the attribute set. Never cite it for `hipLaunchKernelEx`.

### intake-3567: ROCm 6.2.1 `hip_runtime_api.h` (doxygen source)

- **Verdict:** already_integrated. The fusion/persistent route is already in-house. Relevance medium, novelty medium.
- **Read depth:** PARTIAL. The 269K-character page was grepped. The regions read are listed in the JSON notes; memory, texture, module, occupancy and context APIs were not read.
- **Findings:** as in the section above.

### intake-3559: arXiv 2609.11356, "Taming Bitwise Behavior in GPU Kernels with Tensor Core"

- **Authors:** Yang and Sarkar (Georgia Tech); Riasanovsky and Deng (Meta).
- **Verdict:** adopt_patterns. Relevance medium, novelty high, credibility 2. **Read depth:** FULL, including appendices A–F.

**What is reconstructed:**
- The reconstruction targets **cuBLAS GEMM reduction order**, not tensor-core rounding.
- It records one GEMMDesc descriptor per (SM version, shape) with these fields: `instruction_k`, `use_fast_accum`, `k_loop_step`, split-K `span` and `k_cuts`, `partial_dtype` and `merge_dtype`, and the GEMV lane `layout`.
- The method has two steps:
  1. A runtime profile picks the kernel family.
  2. A cancellation probe settles the grouping: place `+L`, `−L` and a tiny `r` on an otherwise empty axis, and see where `r` is absorbed.
- **Result:** GB300 fp16 matches on 110,753 of 110,813 shapes. The other 60 are a real cuBLAS split-K tail bug: the dropped terms are exactly `K mod 64` (Appendix D).
- **The tensor-core instruction's internal semantics are assumed, not reconstructed:** one rounding over `instruction_k` exact products, assumed "for fp16, bf16 and tf32".
- rocBLAS is not reconstructed.

**Compiler enforcement:**
- The Triton backend gets a pinned balanced tree ("inner tree"). On AMD wave64 this is the same `row_shr` step sequence walked in the opposite direction (count up instead of down).
- A layout pass then treats layout as a free knob: 19 of 27 kernels on GB300 and H100 land within 10% of the free-order mode.
- **Cost (NVIDIA):** the bit-exact GEMM runs at 56–93% of cuBLAS above 5 GFLOP. The bit-exact fused GEMM + epilogue runs at 95–168% of cuBLAS plus a separate epilogue, mostly from removing one launch.

**Static checker:**
- **How it works:** one symbolic thread walks the assembly. Each output store's dependence tree is canonicalised (commutative children sorted, balanced trees collapsed to height) and hashed into a signature. Two kernels are equivalent when their signatures match.
- **Soundness:** no over-merges across 51,152 configs on GB300 and 4,500 on gfx942. It over-splits by 1.0–2.5 on reductions and GEMMs, and by 10.0 on flash-attention.
- **Soundness is relative to assembly**, not SASS or machine code.
- **AMD coverage:**
  - The **AMDGCN twin is graded on gfx942 (CDNA3) Triton output only**.
  - There is no gfx90a evaluation, no MFMA mention (0 hits) and no code URL.

**Adversarial finding (vendor doc, WebSearch):**
- MI200 `MFMA_F16`, `MFMA_BF16` and `MFMA_BF16_1K` flush subnormal inputs and outputs to zero.
- The paper's fp16 probe value `r = 2^-15` is an fp16 subnormal, so **the probe as published would read zeros on gfx90a**.
- **Fix:** use an fp16-normal `r` with `L` scaled up (e.g. `r = 2^-14`, `L = 2048`). This keeps `r` below half an fp32 ulp at `L`.

**In-house fit:**
- On v11, `AMD_MFMA_AVAILABLE` covers all CDNA, including gfx90a (`common.cuh:266-268`).
- **MMQ** uses `mfma_i32_16x16x16i8` and `mfma_i32_32x32x8i8`. That is exact integer accumulation, so reduction order is irrelevant inside the MFMA and only the float epilogue matters.
- **The f16/bf16/f32 MFMA paths** (`mma.cuh:1051-1293`; mmf, FA) and every float warp reduction are where order decides the bits.
- **Our gate gap:** the AK race canary (L49 HIP arm, PASS 2026-12-04) checks 100 repeats of the *same* config only. It cannot see config-dependent order.

### intake-3562: arXiv 2609.19611, "The Output-Space Hypothesis" (Dirigo)

- **Authors:** Biberstein, Devietti and Naik (UPenn).
- **Verdict:** adopt_patterns. Relevance medium, novelty medium, credibility 2. **Read depth:** FULL.

**Method, in four steps:**
1. Trace PyTorch dispatches and CUDA launches (LD_PRELOAD, PTX blobs).
2. Merge the two traces in SSA form and trim the common prefix.
3. Execute symbolically over `tid` and `bid` bundles. Shared memory is modelled with barriers and SMT race checks, and shuffles are treated as barriers.
4. Back-project one output location to its inputs, then ask Z3 whether `e_A ≠ e_B` is satisfiable. A hit is replayed on the GPU before it is reported.

**What it can prove:** equivalence in real arithmetic at each checked location, across **fusion and changed grids**. Volta needs CTA alignment.

**What it cannot prove:** floating-point or bitwise equality. Floats are modelled as reals; integers as bitvectors.

**Scale and results:**
- Of 6,988 programs that pass differential testing, 600 are buggy; 97.3% of those are found within 2 minutes.
- 218 of 226 Check-stage bugs show up at the **first** location sampled.
- 58% of programs are projected to verify fully in under an hour on 40 workers; the worst case is up to 61,440 hours.
- 1,872 programs are unsupported (`__syncwarp`, `__ballot_sync`). The prototype is PTX-only on an RTX 2080 Ti.
- It is complete but not sound: 221 inequivalences could not be verified.
- Data-dependent addresses are out of scope. That excludes MoE routing and sparse attention.

**Smallest adoption step for our fused-vs-unfused gates:** the **location-priority heuristic plus targeted adversarial inputs**, not the engine (D5-W3A-05).

## Performance principle × hardware

| Principle (source) | MI210 gfx90a | EPYC 9655 Zen 5 | Cost / value |
|---|---|---|---|
| Overlap a dependent kernel's prologue with its predecessor (3566/3567) | No launch primitive on ROCm 6.2: no Ex launch, no programmatic attribute, the programmatic edge has no trigger. Use fusion, a persistent kernel with an atomic barrier, or CU-disjoint two-stream plus flag (inference) | N/A (one thread pool) | Known route / launch gap only |
| Bits are fixed by the dependence tree; tile sizes and pipeline depth are speed knobs, while instruction_k, split cuts and lane layout change bits (3559) | Holds for hand-written HIP. The parallel_blocks/split count and DPP/shuffle direction decide bits; int8 MFMA in MMQ is exact | Same for AVX-512 horizontal reductions and split-KV chunk = f(nth) (cf. D5-W2B-01) | Knowledge / high |
| Pinned balanced tree makes layout free (3559) | Portable rule for HIP warp reductions: fix the XOR/DPP order to count up, independent of block size | Fix the reduction tree independent of thread count | Medium / medium |
| +L/−L/r cancellation probe to classify configs (3559) | Portable as a test. Needs fp16-normal r (MI200 MFMA flushes subnormals) | Portable as is | Small / high |
| Static AMDGCN equivalence signature (3559) | Unvalidated on CDNA2 or hipcc output; unreleased | N/A | Large / unknown; monitor |
| Output-location targeting: corners, warp-boundary lanes, tensor ends, one per path condition (3562) | Portable as canary input design (lanes 63/64, last workgroup) | Portable (thread-chunk edges, 16-lane tail) | Small / medium |
| SMT equivalence over PTX (3562) | Not portable without a GCN symbolic model | N/A | Large / low |

## Operator-claim checks

| Claim | Status | Evidence |
|---|---|---|
| `hipLaunchAttribute` set (for hipLaunchKernelEx) includes a PDL-like attribute | OVERTURNED | 6.2.1 `:1302-1306` = {AccessPolicyWindow, Cooperative, Priority}; 3566 (7.17) has no hipLaunchKernelEx/attributes |
| …includes a cooperative attribute | CONFIRMED | `hipLaunchAttributeCooperative = 2` (graph nodes only in 6.2.1) |
| ROCm version that introduced hipLaunchKernelEx | NOT-FOUND-IN-SOURCE | Absent in 6.2.1 and local 6.2.0; present at 7.14.0 (W2-A) |
| ROCm 6.2 has hipExtAnyOrderLaunch | CONFIRMED | `:801 #define hipExtAnyOrderLaunch 0x01` |
| ROCm 6.2 has cooperative launch (incl. multi-device) | CONFIRMED | `:5673`, `:5687`, flags `:795-796` |
| ROCm 6.2 has stream priorities | CONFIRMED | `:2435`, `:2450`, `:2553` |
| Something lets a dependent kernel start its prologue early on gfx90a | OVERTURNED | Programmatic edge declared without a device trigger; WaitValue gates dispatch |
| gfx90a PDL replacement = fusion or persistent kernel with in-kernel prefetch before a barrier | CONFIRMED (refined) | Plus the CU-disjoint two-stream flag-wait variant (same principle) |
| 3559 handles AMDGCN | PARTIAL | Twin checker, gfx942 only; no gfx90a, no MFMA |
| 3559 reconstructs tensor-core accumulation order/rounding | PARTIAL | Reconstructs the cuBLAS reduction-order descriptor; tensor-core rounding is assumed |
| 3562 proves fused-vs-unfused equivalence incl. floating point | PARTIAL | Fusion yes; floats are reals, so no FP or bitwise proof |

## Per-claim verdicts

| Entry | # | Claim (short) | Status |
|---|---|---|---|
| 3566 | 0 | Page ends at hipExtLaunchKernel; no Ex/attributes | CONFIRMED |
| 3566 | 1 | hipExtLaunchKernel flags = hipExtAnyOrderLaunch | CONFIRMED |
| 3566 | 2 | hipLaunchHostFunc blocks the stream | CONFIRMED |
| 3566 | 3 | no ≥2^32 work-item launches | CONFIRMED |
| 3566 | 4 | HIP 7.17.0 doc | CONFIRMED |
| 3567 | 0 | three launch attributes, none programmatic | CONFIRMED |
| 3567 | 1 | attributes via graph kernel-node calls; no hipLaunchKernelEx | CONFIRMED |
| 3567 | 2 | programmatic graph-edge vocabulary declared | PARTIAL (no device trigger) |
| 3567 | 3 | only ext flag hipExtAnyOrderLaunch | CONFIRMED |
| 3567 | 4 | cooperative + multi-device launch | CONFIRMED |
| 3567 | 5 | priority, CU mask, wait-value | CONFIRMED |
| 3559 | 0 | 110,753/110,813 cuBLAS bit-match; 60 = cuBLAS bug | CONFIRMED |
| 3559 | 1 | pinned tree; wave64 row_shr reversed | CONFIRMED (Triton only) |
| 3559 | 2 | 19 of 27 within 10% of free order | CONFIRMED (NVIDIA) |
| 3559 | 3 | static checker sound on 51,152 + 4,500 configs | PARTIAL (AMD = gfx942 only) |
| 3559 | 4 | tensor-core semantics assumed | CONFIRMED; narrowed by MI200 subnormal flush |
| 3559 | 5 | 56–93% bare, 95–168% fused | CONFIRMED (NVIDIA) |
| 3559 | 6 | soundness relative to assembly | CONFIRMED |
| 3559 | 7 | flash-attention over-split 10.0 | CONFIRMED |
| 3562 | 0 | 600/6,988 buggy; 97.3% in 2 min | CONFIRMED |
| 3562 | 1 | floats as reals | CONFIRMED |
| 3562 | 2 | handles fusion/regridding, unlike Volta | CONFIRMED |
| 3562 | 3 | 218/226 at first location | CONFIRMED |
| 3562 | 4 | 58% < 1 h; up to 61,440 h | CONFIRMED |
| 3562 | 5 | PTX/NVIDIA only; many unsupported | CONFIRMED |
| 3562 | 6 | data-independent control/addresses required | CONFIRMED |
| 3562 | 7 | complete, not sound | CONFIRMED |

## Derived actionables

| ID | Disposition | Owner | Action |
|---|---|---|---|
| D5-W3A-01 | knowledge_only | `kernel-champion-and-promotion.md#track-autokernel-champion-aggregate` | Record as settled: on ROCm 6.2 the PDL replacement is fusion or a persistent kernel with prefetch before a barrier. The CU-disjoint two-stream flag wait is the same principle. Budget no launch-flag or graph-edge PDL experiment. |
| D5-W3A-02 | monitor | same | On any move off ROCm 6.2, grep the installed header for hipLaunchKernelEx, a programmatic attribute and a *declared* `hipTriggerProgrammaticLaunchCompletion`. If all three exist, run a 30-minute gfx90a two-kernel overlap probe: n ≥ 20 graph replays, metric = consumer start − producer end (lower is better). |
| D5-W3A-03 | immediate | `autokernel-akx-program.md#track-autokernel-cross-workload-keep-gate` | Extend AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1 (`autokernel-akx-program.md:L49 @ d6f22d3`) with a cross-config reduction-order canary built on the +L/−L/r probe. Use fp16-normal r on gfx90a. Covers SOFT_MAX, FLASH_ATTN_EXT, MOE_WEIGHTED_REDUCTION and RMS_NORM, across block/split/nth configs. Metric: bitwise classes per op among configs the gate treats as interchangeable. |
| D5-W3A-04 | monitor | same | If the 3559 AMDGCN checker is released, run it on hipcc `--save-temps` gfx90a AMDGCN of the FA and mmf kernels in two configs each, and grade it against the D5-W3A-03 classes. Skip MMQ int8 MFMA bodies (exact). |
| D5-W3A-05 | immediate | same | Add an output-location adversarial canary to L49. Locations: first/last workgroup outputs, wave64 lanes 63/64, tensor ends (on CPU: chunk edges and the 16-lane tail). Inputs: zero everything outside the location's read set and give the read set large opposite-sign values. Prove it with a seeded off-by-one reduction bound that random inputs miss. Zero false positives allowed on champions. |

`AKX-ALL-31.QDEC` (`autokernel-akx-program.md:L424 @ d6f22d3`) stays the right tool for bit-level dequantization:
- **3559's checker:** integer dequant bit-paths become opaque syntax. *Inference:* then only identical text matches.
- **3562 (Dirigo):** it drops float rounding, which is exactly what decides the dequantized bits.

## Dive-surfaced sources

| Source | Bears on | Settles | Recommend |
|---|---|---|---|
| arXiv 2511.10909 (MMA-Sim, Xie et al. 2025; cited verbatim in 3559 as covering AMD CDNA1–CDNA3) | 3559 | Bit-accurate gfx90a MFMA semantics: one rounding per instruction or not, subnormals, accumulation precision | ingest-and-dive |
| https://rocm.docs.amd.com/projects/MIOpen/en/latest/conceptual/MI200-alt-implementation.html | 3559 | MI200 fp16/bf16 MFMA subnormal flush (sets the canary magnitudes) | ingest-and-dive |
| https://rocm.docs.amd.com/projects/HIP/en/docs-7.0.0/reference/hip%5Fruntime%5Fapi/modules/execution_control.html | 3566 | hipLaunchKernelEx at 7.0.0 (introduction bound) | decline (D5-W3A-02 re-checks the installed header instead) |
| arXiv 2511.12294 (ProofWright) | 3562 | Rocq proofs of PyTorch-vs-CUDA equivalence | decline (level-1 subset, CUDA-only, cost) |
| arXiv 2509.14279 (robust agentic CUDA benchmarking) | 3562 | Tolerance inadequacy | decline (already covered in intake-664) |

**Adversarial pass:** 5 WebSearch queries.
- **hipLaunchKernelEx version:** not settled.
- **3559:** restatements only, no replication.
- **MI200 MFMA numerics:** the subnormal flush, which narrows 3559 on gfx90a.
- **3562:** restatements only.

No independent replication or criticism of either paper surfaced (provisional).

Artifact audit: clean
