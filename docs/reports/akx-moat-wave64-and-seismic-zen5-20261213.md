# AKX-MOAT-WAVE64-GUARD-1: static screen and Seismic comparison

2026-12-13. Scope: repository source review and synthetic CPU tests only. No
GPU, live server, compiler run, kernel modification, or performance measurement.

## Evidence boundary

The supplied [d04 audit](../../research/deep-dives/intake-20261213-dec13/d04-rocm-rewind-ultraquant-moat.md)
identifies five MOAT porting hazards. The preflight now exposes
`check_moat_wave64(text, bit_exact=True, build_flags=())` and an opt-in CLI
`--wave64` gate after source-manifest verification. Findings contain rule, line,
and explanation; checkout findings also identify the path. Explicit compiler
options use repeated `--build-flag=-ffast-math` arguments. `--allow-inexact`
disables only the floating-point contract screen, leaving wave64 checks active.

The gate screens narrow ballot declarations/casts and separate assignments,
explicit shuffle widths at most 32 or above 64 and warpSize assumptions,
shared arrays dimensioned by 32 or warpSize, platform macro ordering around
hip_runtime.h, and contraction/fast-math options under a bit-exact contract.
Comments and string examples are ignored for C++ patterns; quoted build flags
are deliberately inspected. Native implicit shuffle widths and explicit 64-lane
storage are accepted. Intentional subwave operations are review findings.

This is a lexical triage gate: macros, typedefs, alias/dataflow, conditional
preprocessor branches and externally supplied platform defines are not resolved.
It neither certifies runtime wave behavior nor proves numerical equivalence.
Build flags must be supplied by the caller. It scans manifest-listed C/C++/HIP
source suffixes only. The existing primitive contract module remains unchanged:
it validates catalogue records and numerical results, with no source/build input.
Its strict gate remains authoritative; a clean static screen cannot override it.

## Seismic versus the Zen 5 model

Magnitude pin: `61035d0bb25b60a8943b09f6bf5c556a570bc9ae`.
The comparison below uses the supplied [d05 audit](../../research/deep-dives/intake-20261213-dec13/d05-magnitude-and-gcpu.md),
not a fresh upstream checkout or an emitted assembly inspection. Its anchors are
`inference/seismic/compiler/src/compiler.rs`, compiler overview lines 38–59,
`cpu-tiers/src/lib.rs:43–49`, and `native-cpu/src/repack/program.rs:1586–1601`.
They establish candidate construction, analytical/feedback evaluation, CPU tier
selection and an AVX-512BW implementation. They do **not** establish universal
VNNI lowering, a particular instruction sequence for a selected tensor, or a
speedup over our CPU kernels. The AMD GPU route is Vulkan per that audit.

Local comparison inputs are the [primitive catalogue](../guides/akx-primitive-catalog.yaml)
and [Zen 5 repack/cost analysis](../../research/deep-dives/intake-nov29-kernels-evals/zen5-repack-mxfp4-vnni-and-hugepages.md),
especially sections 1.3 and 2.1. Catalogue provenance pins `3acafef49`; the
older repack analysis describes C23 `5b1b1b733`. These are historical mechanism
references, not verification of the currently serving binary or its dispatch.

| Dimension | Seismic evidence in d05 | Local Zen 5 comparison criterion |
|---|---|---|
| ISA selection | AVX-512/VNNI tiers; concrete AVX-512BW repack code | Prove selected ZMM/VNNI code, CPUID legality and quant-specific dispatch; tier names alone do not establish emitted instructions. |
| Quant arithmetic | General CPU compiler/repack machinery exists | Compare `quants.c` Q4_0×Q8_0 and `repack.cpp` Q4_K/Q8_0 primitives: packing, signedness correction, scales, integer overflow and FMA/reduction order. |
| Cost ranking | Analytical estimates plus feedback measurements are documented | Rank bytes moved, dequant/shift/shuffle work, spills, register tile pressure and reuse separately; vector width alone is insufficient. |
| Decode versus verify | No matched EPYC shape evidence in d05 | Single-row GEMV has low weight reuse; narrow multi-row verify needs its own tile. The historical analysis identifies `ne11=2..31` fallback hazards and load-time repack versus runtime conversion costs. |
| Numerical legality | No matching local oracle result established | Catalogue C-PRC-02/04 use relative 1e-5, C-PRC-03 relative 2e-5; C-ORD-02 allows one integer step at rounding ties. None is automatically a bit-exact promise. |
| Whole workload | Promotional acceleration lacks a matched local baseline | Include activation quantization, repack amortization, tails, memory placement and dispatch overhead before extrapolating a primitive result. |

Our qualitative cost model is `T >= max(bytes / sustainable_BW,
work / effective_compute_rate)` plus conversion, scheduling and synchronization
costs not hidden by overlap. That is a lower bound, not an additive cycle predictor.
The historical Zen 5 analysis warns that shifting LUT work into vector shifts
can increase execution-port pressure and that an AVX-512 build may still dispatch
a YMM GEMV. Seismic should therefore be screened for actual lowering and routing,
not credited with an improvement merely for selecting an AVX-512 tier.

Use the DDR5-5600 E22 memory era for any future CPU comparison; older bandwidth
figures and older champion behavior are not a current baseline. This note makes
no throughput claim, reuses no timings as a new result and runs no benchmarks.

## Bounded follow-through

A useful next experiment would select one common Q8_0 primitive and one narrow
verify shape, preserve exact tensor/packing/compiler inputs, inspect emitted CPU
code and dispatch, then compare against its declared oracle before timing.
Stop on unsupported semantics, a numerical failure, or scalar/fallback lowering
that already answers the capability question. Any later timing requires memory
preflight and matched thread, NUMA, context, concurrency and workload settings;
record sample count, expected effect versus noise and a fixed futility boundary.
No performance benefit is established by this static comparison.

Next: implementation owner reviews lexical findings and chooses a matched CPU
primitive for any separately authorized lowering experiment.
