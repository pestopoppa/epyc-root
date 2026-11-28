# TileLang v0.1.16

intake-3040#record · Sweep 1. [Primary source](https://github.com/tile-ai/tilelang/releases/tag/v0.1.16)

## Evidence

The release spans Ascend PTO, CuTeDSL/NVRTC, newer ROCm SDK/casts, gfx1200 WMMA layouts, wave-aware reductions and optional OpenMP CPU grids. Two linked implementation PRs identify a relevant gfx90a positive control and distinct CPU compiler paths.

- Single-wave reductions can avoid the LDS reduction workspace. [ROCm / reductions](https://github.com/tile-ai/tilelang/releases/tag/v0.1.16)
- The CPU grid-loop parallelism is opt-in. [CPU backend](https://github.com/tile-ai/tilelang/releases/tag/v0.1.16)

## Applicability and uncertainty

The gfx1200 WMMA shared layout cannot simply be used for CDNA2 MFMA. Conversely, the single-wave reduction was actually checked on MI250X. The prior v0.1.15 MI210 build needed local shims. Release and direct PR evidence must stay separate; no release-level throughput result.

MI210 uses CDNA2 MFMA and 64 KB LDS per CU. Count shared-memory traffic and bank conflicts for its actual layout. One-wave reductions may avoid scratch entirely. Zen 5 OpenMP grids require independent writes, NUMA placement and enough work per thread.

Read extent — Release platform/highlight sections, cited reduction and OpenMP PR sources, pip SDK and cache-identity changes; no build.

## Derived actionables

**P9 · AKX-WAVE64-REDUCE-CODEGEN**. Compare retained MI210 TileLang build failures and archived reduction code with the tagged single-wave workspace predicate, recording exact compatibility requirements before any native trial.

The earlier MI210 build required compatibility shims. The upstream author checked MI250X at 6.2.4 on an earlier commit; the current local 6.2 build and hot-path eligibility remain open. Freeze one-wave and cross-wave reference reductions, targets 32 and 64, compiler and flags. Preserve rejected builds, emitted LDS/barriers and PyTorch scalar reference across sizes. Use an unchanged multi-wave case and held-out tail. A later isolated build must prove the same live operator saves time; four-to-two barriers alone never constitutes a speed result.

Owner and inspected implementation — [autokernel-akx-program](../../../handoffs/active/autokernel-akx-program.md). AKX-ALL-28 v0.1.15 compile record and TileLang #3959 reduce.cc.

**M10 · monitor**. When a CPU tile with provably independent outputs and material incumbent time appears, compare identical serial and grid-parallel builds under matched optimization and NPS4 placement.

The pass defaults off. Serial fallback for overlapping writes, opaque calls or tiny grids can erase a headline assumption. No Zen 5 timings exist in these sources. Use actual C/LLVM backend, thread cap, OMP placement, grid trip threshold, negative alias case, one-thread baseline and held-out tail sizes. Price OpenMP runtime and nested parallelism. No extrapolation to bandwidth-bound decode.

Owner and inspected implementation — [autokernel-akx-program](../../../handoffs/active/autokernel-akx-program.md). TileLang #3109 materialize_cpu_parallel_grid and C/LLVM lowerers; AKX CPU path.

## Sources surfaced

Selected companions: [intake-3047#record](intake-3047.md) — [ROCm] Skip the reduce workspace when all reducing threads share a wavefront; [intake-3048#record](intake-3048.md) — [CPU] Support OpenMP parallel of grid loops.
