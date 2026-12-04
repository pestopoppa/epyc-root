# Wave 1D Deep Dive — XPool, TensorLean, TensorRace (2026-12-04)

Shard: `wave1d` · lane head `5c00afcea` · all three entries read in full (FULL read depth) and checked against the source text by the dive (dive-verified) · verdict for all three: **adopt_patterns**.
Anchor audit: 28/28 claim anchors re-checked with `check_quote.py` against `sources/` (found=true, numeric_ok=true, sha256 match).

---

## 1. XPool (intake-3452, arXiv 2612.05921)

*Zero-Redundancy, Near-Zero-Overhead Multi-Tier KV Pool for Sparse-Attention LLM Serving* — Jiang, Yang, Hu, Liu, Liu, Zhu. Novelty medium · relevance medium · credibility 3.

**What it is.** An exclusive GPU/host KV pool: each main KV entry lives in exactly one tier, so capacity is C+G. On top of that it adds:
- prefill-heat initial placement
- bucket-based LRU (32 cold buckets × 8 epochs, plus a hot class)
- in-graph miss/victim/slot resolution
- side-stream bidirectional exchange hidden under the MoE phase (8 CTAs)
- pause-gated 1 MiB chunked D2H ingestion
- an exposed-overhead model: `T_exposed=(1-ρ)(T_dec+V_wb/B_D2H+V_rc/B_H2D)`

**Headline results.** Compared with GPU-only serving on the same engine, throughput rises by +42.0–62.6% and the active decode batch grows by up to 3.44×. Compared with SGLang+HiSparse, throughput rises by 1.18–2.51×. These numbers come from an 8-GPU DP8/EP8 node with MTP=3 and 3P1D PD disaggregation. There is no code release.

**Key caveat.** The capacity win assumes G/C≈95%. On our host G/C is about 5.6% (64 GB HBM vs 1152 GB DDR5), so exclusive pooling adds only about 5.6% capacity and makes D2H writebacks mandatory.

## 2. TensorLean (intake-3453, arXiv 2612.05654)

*Formal Verification of Production GPU Kernels* — Qiang, Yang, Rong, Gu. Novelty high · relevance medium · credibility 4.

**What it is.** Tensor-level specs (requires / spec_math / spec_mut / spec_layout / spec_tol) are lowered to PTX Hoare triples. The checker builds a symbolic happens-before graph with occurrence counting, applies 7 well-formedness conditions, and proves termination and deadlock freedom. Round-off bounds are permutation-invariant, and tile-loop invariants are inferred over semirings.

**Coverage.** 2,078 instances of 143 kernels (FA-2/3/4, DeepGEMM, Liger):
- 1,180 instances proved correct
- **66 previously unknown bugs** found in 888 instances
- on a 91-bug suite: 89/91 found, vs ≤52 for the best baseline
- median 40 s per instance, max 78 min

### 66-bug taxonomy

The taxonomy has 8 classes, and 7 were observed (no miscompilation). A bug can belong to several classes, so the counts sum to 107. The counts come from Fig 19 with an **inferred** label mapping: re-check against the PDF before citing them.

| Class | Count | Typical trigger | HIP/EPYC gate mapping |
|---|---|---|---|
| Memory access | 42 | non-tile-multiple dims (D=80 under kHeadDim=96), M%128≠0 | shape fuzz + guard-band canaries (frame condition), optional ROCm ASan |
| Numerical | 22 | all −inf first block (Liger NaN), 128K+ ctx offsets | masked-row / −inf / ≥128K cases, allclose vs fp64 |
| Undefined behavior | 13 | PTX UB, div/shift edge cases | host-side `requires` guards |
| Uninitialized memory | 10 | partial output coverage | NaN-poison outputs, two-poison run |
| Algorithm | 8 | optional-feature combos (paged KV + GQA) | feature-combination grid |
| Data race | 8 | missing barriers, latent races | repeat-launch bitwise determinism |
| Non-termination | 4 | deadlocks | per-case watchdog |

Other findings:
- 57 of the 66 bugs corrupt outputs or crash. The other 9 are latent.
- 18 bugs sit in compile-time branches and affect only 1–45 instances each, so every compiled variant has to be gated.
- Upstream tests missed all 66 bugs because they used fixed small, aligned shapes (for example, DeepGEMM tested only M=4096).

## 3. TensorRace (intake-3462, arXiv 2612.03145)

*Verifying Data-Race Freedom of Modern GPU Kernels* — Yang, Rong, Qiang, Gu. Novelty high · relevance low · credibility 4.

**What it is.** A happens-before graph over sync, atomic, async and barrier operations:
- 5 well-formedness conditions give each node a static occurrence count, used as a sound estimate of the barrier phase.
- The SMT encoding uses integer timestamps.
- A quantifier-free bit-vector alias pre-check gives 1.6× and removes 78% of the full queries. All optimizations together give 20×.
- Functional constraints are checked at runtime.

**Results.** 345 kernels, 4,372 configurations:
- 25 new races: 12 harmful (9 of them compiler-introduced) and 13 benign
- 24/24 harmful races caught on the real-world suite
- GPUVerify is unsound on two Megatron-LM races

**Corrections.** The input is TVM TIR, not PTX or AMD ISA. TensorRace has **no bank-conflict modelling** (this overturns the premise in the brief), no wave-width modelling and no cross-block sync. The stage-1 author list was also corrected.

---

## Dual-HW applicability (MI210 gfx90a / EPYC 9655)

| Item | MI210 (gfx90a, 64 GB HBM, PCIe4 ~24 GB/s/dir) | EPYC 9655 (Zen 5, 1152 GB DDR5 ~486–539 GB/s) |
|---|---|---|
| XPool C+G capacity | ✗ G/C≈5.6%. Use GPU-as-Cache (HiSparse-style), not exclusive pooling. DSV4.1 weights do not fit. | Host tier is the natural place for cold KV. CPU-side attention over host KV avoids PCIe (knowledge-only). |
| XPool exchange hiding | B terms are ~2.6× worse than the paper's 63 GB/s. Est. ~35 µs/layer (batch 32, 2% miss): hideable only under a small-active MoE window. QSA block-granular misses inflate V_rc. | n/a |
| XPool in-graph mgmt | Maps to HIP graph capture | n/a |
| XPool FP8 MLA KV | No FP8 MFMA: storage-only FP8 plus software dequant | n/a |
| TensorLean semantics | ✗ PTX-only (mbarrier/TMA/wgmma/tcgen05 have no gfx90a analogue). Wave64 lockstep removes the missing-`__syncwarp` deadlock class; `s_barrier` in divergent code and LDS reuse still apply. | AVX-512 kernels share classes 1–3 and 7 (tail/masked loads) |
| TensorLean bug-trigger grid | ✓ applies directly to AK HIP gates | ✓ applies to CPU AK rows |
| TensorRace | Async-phase core has no target. `s_waitcnt vmcnt(N)` ≈ `wait_group(N)` only for hand-written asm. The alias pre-check catches LDS stride collisions. TileLang has a ROCm backend. | ✗ not applicable (OpenMP races are a different tool class) |

## Claim ledger

All anchors are page-and-quote and were re-verified 2026-12-04.

### XPool (intake-3452)

| # | Claim | Locator | Status | Effect |
|---|---|---|---|---|
| 0 | C→C+G capacity, 2.05× at G/C=95% | Sec 3.2 / Fig 1b | CONFIRMED | unaffected |
| 1 | 32 cold buckets × 8 epochs + hot class | Sec 5.2 | CONFIRMED | unaffected |
| 2 | In-graph victim selection 3.38–3.95× faster, up to +6.40 pp victim reuse | Sec 7.6.1 | PARTIAL | narrowed: trades quality for speed |
| 3 | Hit rate 93.69% → 98.09%, >98% through 8,191 tokens | Sec 7.5 / Fig 8 | CONFIRMED | unaffected |
| 4 | Exchange 167.4 µs hidden under 211.8 µs MoE | Sec 7.4 / Fig 7b | PARTIAL | narrowed: steady state only (~2% miss), 14–21% slack |
| 5 | Unhidden exchange: +28% step time, −22% throughput | Sec 3.3 | CONFIRMED | unaffected |
| 6 | Pause gate: +14% 3P1D decode | Sec 7.3 / 7.6.5 | CONFIRMED | unaffected |
| 7 | 1 MiB chunks: 40.38 GB/s, 11.12 µs drain | Sec 7.6.5 / Fig 11 | CONFIRMED | unaffected |
| 8 | +62.6% (15,853 → 25,776 tok/s) | Sec 7.2 / Fig 6 | PARTIAL | narrowed: conditional on G≈C |

### TensorLean (intake-3453)

| # | Claim | Status | Effect |
|---|---|---|---|
| 0 | 2,078 instances / 1,180 proved / 66 bugs | CONFIRMED | unaffected |
| 1 | 8-class taxonomy, 7 observed | CONFIRMED | unaffected |
| 2 | Per-class counts 42/22/13/10/8/8/4 | PARTIAL | uncertain: inferred Fig 19 mapping |
| 3–10 | 57/66 corrupt/crash; practical triggers; 18 compile-branch bugs; tests missed all 66; Liger −inf NaN; push/pull model; 89/91 vs ≤52; 40 s median, 78 min max | CONFIRMED | unaffected |

### TensorRace (intake-3462)

| # | Claim | Status | Effect |
|---|---|---|---|
| 0–6 | 345 kernels, 25 races; 5 WF conditions; timestamp HB; alias 1.6×/−78%, 20× total; runtime functional constraints; 9 compiler-introduced races; 24/24 harmful races caught | CONFIRMED | unaffected |
| 7 | Scope limits; no bank-conflict modelling | PARTIAL | narrowed: overturns the bank-conflict premise |

## Derived actionables

| Ledger ID | Action | Disposition | Owner |
|---|---|---|---|
| D4-W1D-01 | For sparse-attention models on MI210 with host KV offload: GPU-as-Cache + bucket LRU + prefill-heat placement. Model with Eq. 2 at B=24 GB/s before building. | monitor | kv-cache-program.md |
| D4-W1D-02 | Pause-gated, 1 MiB-chunked, dual-stream copy submission for any concurrent CPU→GPU streaming | knowledge_only | kv-cache-program.md |
| D4-W1D-03 | AK correctness boundary grid: non-tile-multiple dims, all −inf / masked rows, ≥128K offsets, on every compiled variant (MI210 + EPYC) | **immediate** | autokernel-loop.md |
| D4-W1D-04 | AK gate canaries + NaN-poison coverage + repeat-launch determinism + watchdog | **immediate** | autokernel-loop.md |
| D4-W1D-05 | ROCm ASan (gfx90a:xnack+) as an opt-in OOB gate at promotion | monitor | kernel-champion-and-promotion.md |
| D4-W1D-06 | Port TensorLean PTX semantics / Lean proofs to gfx90a | decline | autokernel-akx-program.md |
| D4-W1D-07 | Generated-code race check if AK adopts TileLang/Triton-ROCm | knowledge_only | autokernel-akx-program.md |

## Dive-surfaced sources

| Source | Bears on | What it settles | Recommend |
|---|---|---|---|
| arXiv 2608.07009 — HiSparse | 3452 | GPU-as-Cache topology, the right fit when G≪C (our host) | ingest-and-dive |
| arXiv 2610.29820 — UlaCache | 3452 | Concurrent zero-redundancy design; whether the bucket-LRU quality loss is avoidable | ingest-and-dive |
| arXiv 2611.22280 — XM-Sparse | 3452 | NVLink pool variant | decline (needs NVLink/X-Mem hardware) |
| github.com/TensorLean/TensorLean | 3453 | Exact bug list and Fig 19 class mapping | decline (PTX not portable) |

Artifact audit: clean
