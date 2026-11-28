# [ROCm] Skip the reduce workspace when all reducing threads share a wavefront

intake-3047#record · Sweep 2. [Primary source](https://github.com/tile-ai/tilelang/pull/3959)

## Evidence

Use the target wave size instead of a fixed 32-lane threshold. Three tests passed with this patch on MI250X/gfx90a, ROCm 6.2.4. In one generated attention K step, barrier count fell from four to two. The author tested the pre-rebase base plus patch.

- The author tested the change on MI250X gfx90a under ROCm 6.2.4. [Approach, validation](https://github.com/tile-ai/tilelang/pull/3959)
- The generated K step used 2 barriers instead of 4. [Approach, generated flash-attention code](https://github.com/tile-ai/tilelang/pull/3959)

## Applicability and uncertainty

No throughput measurement and no stock v0.1.16 qualification on the local ROCm 6.2.0 installation. A HIP comparison may already reduce entirely in wave registers. Validate both one-wave and multi-wave cases.

MI210 uses CDNA2 MFMA and 64 KB LDS per CU. Count shared-memory traffic and bank conflicts for its actual layout. One-wave reductions may avoid scratch entirely. Zen 5 OpenMP grids require independent writes, NUMA placement and enough work per thread.

Read extent — PR body, reduce.cc guard and 61-line correctness/codegen test; no MI210 build.

## Derived actionables

**P9 · AKX-WAVE64-REDUCE-CODEGEN**. Compare retained MI210 TileLang build failures and archived reduction code with the tagged single-wave workspace predicate, recording exact compatibility requirements before any native trial.

The earlier MI210 build required compatibility shims. The upstream author checked MI250X at 6.2.4 on an earlier commit; the current local 6.2 build and hot-path eligibility remain open. Freeze one-wave and cross-wave reference reductions, targets 32 and 64, compiler and flags. Preserve rejected builds, emitted LDS/barriers and PyTorch scalar reference across sizes. Use an unchanged multi-wave case and held-out tail. A later isolated build must prove the same live operator saves time; four-to-two barriers alone never constitutes a speed result.

Owner and inspected implementation — [autokernel-akx-program](../../../handoffs/active/autokernel-akx-program.md). AKX-ALL-28 v0.1.15 compile record and TileLang #3959 reduce.cc.

## Sources surfaced

Expanded from [intake-3040#record](intake-3040.md).
