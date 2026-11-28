# [CPU] Support OpenMP parallel of grid loops

intake-3048#record · Sweep 2. [Primary source](https://github.com/tile-ai/tilelang/pull/3109)

## Evidence

Grid-loop parallelism is opt-in. C and LLVM use different runtime lowering paths. The trip-count threshold, thread cap and parallel-safety checks determine eligibility, including overlapping writes and opaque calls. Raw C loops may collapse eligible perfect nests.

- Grid-loop parallelization defaults to disabled. [pass_config.py L249](https://raw.githubusercontent.com/tile-ai/tilelang/df289bd85e22d3b3502721b908954d45f1895c9e/tilelang/transform/pass_config.py)
- A configurable minimum trip count keeps small grids serial. [pass_config.py L265](https://raw.githubusercontent.com/tile-ai/tilelang/df289bd85e22d3b3502721b908954d45f1895c9e/tilelang/transform/pass_config.py)

## Applicability and uncertainty

No Zen 5 timing is supplied. Control -O2, threads, NPS4 locality, dependencies and small trip counts. A CPU grid pragma has no direct MI210 effect. The default minimum trip count is zero; size alone serializes a nonempty eligible grid only with an explicit positive threshold.

MI210 uses CDNA2 MFMA and 64 KB LDS per CU. Count shared-memory traffic and bank conflicts for its actual layout. One-wave reductions may avoid scratch entirely. Zen 5 OpenMP grids require independent writes, NUMA placement and enough work per thread.

Read extent — Pinned compiler config, codegen and relevant transform/alias and nesting tests; no compiled local prototype.

## Derived actionables

**M10 · monitor**. When a CPU tile with provably independent outputs and material incumbent time appears, compare identical serial and grid-parallel builds under matched optimization and NPS4 placement.

The pass defaults off. Serial fallback for overlapping writes, opaque calls or tiny grids can erase a headline assumption. No Zen 5 timings exist in these sources. Use actual C/LLVM backend, thread cap, OMP placement, grid trip threshold, negative alias case, one-thread baseline and held-out tail sizes. Price OpenMP runtime and nested parallelism. No extrapolation to bandwidth-bound decode.

Owner and inspected implementation — [autokernel-akx-program](../../../handoffs/active/autokernel-akx-program.md). TileLang #3109 materialize_cpu_parallel_grid and C/LLVM lowerers; AKX CPU path.

## Sources surfaced

Expanded from [intake-3040#record](intake-3040.md).
