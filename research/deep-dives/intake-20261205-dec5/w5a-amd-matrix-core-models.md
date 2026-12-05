# W5-A deep dive: independent CDNA2 matrix-core model (3572) and the MMA-Sim repo (3573)

- **Date:** 2026-12-05. **Wave:** wave5, shard `wave5a`. **Lane head:** `d6f22d341b7830db458b517f1aaf3f8b1913129d`.
- **JSON:** `/mnt/raid0/llm/tmp/dive-dec05-2026/wave5_shards/wave5a.json` (2 entries, 15 anchors, all passed `check_quote`: found and numeric_ok). Builder: `/mnt/raid0/llm/tmp/dive-w5a/build_w5a.py`. No figures.
- **Context:** `w4b-mfma-bit-accurate-models.md` (MMA-Sim / intake-3570). Repo read at `b953d74`, never executed.

## Answers

**3572 independence.** Authors are Khattak and Mikaitis (University of Leeds) and Graziani (Argonne). They are not the MMA-Sim authors (Xie et al., Microsoft), whom they cite as prior work. Their models are MATLAB (`MATLAB Tensor Core v0.6`), not MMA-Sim code.

**3572 vs MMA-Sim on CDNA2: CONFIRMS.**

| Point | 3572 (Sec. 4.2) | MMA-Sim @ b953d74 |
|---|---|---|
| fp16 order | pairwise in groups of 4, `fl(c+fl(fl(p1+p2)+fl(p3+p4)))`; "confirms the results reported by (Xie et al., 2025)" | `ftz_mul_add.py` P=4: `s=(p0+p1)+(p2+p3)`, then `c=ftz_add(c,s)` per group |
| bf16 | `_1k` group 4, others group 2 | `sim.py:22-27`: P=2 for bf16 without `_1k`, else 4 |
| Internal precision | products converted to fp32 before accumulation (p1=2^128, p2=-p1 gives NaN), not wide as on CDNA1 | each mul and add is an fp32 RNE op |
| Subnormals | "not supported neither in input nor in the output"; flushed "after every fl" operation | `ftz_mul` flushes A, B to +0, product keeps sign; `c` flushed to +0 |
| Rounding | RNE | fp32 RNE |
| fp32 MFMA | sequential FMA (c+p1 first, then p2...), CDNA1 identical | `MMA_FMA` for f32/f64 (`sim.py:12-16`) |

- **Where 3572 differs from the Xie paper text:** the conclusion says "Our results match those reported in the GitHub repository but differ from those reported in (Xie et al., 2025)". The differences it spells out are CDNA3 (32 vs 31 fractional bits; the c=0 exponent of -126). CDNA2 pairwise-4 is explicitly confirmed. I found no quoted CDNA2 disagreement.
- **Cross-group order:** 3572 documents the order inside one group of 4 only. The chain into C across groups for k>4 is code-confirmed in MMA-Sim, not text-confirmed in 3572.
- **MI210 validation: closed for fp16/bf16.** "We perform this verification on the MI100, MI210 and MI250 for fp16 and bf16 input formats", with no mismatches for CDNA1/CDNA2 across 10 million vectors. This closes the wave4 NOT-FOUND for MI210, via the independent model (not MMA-Sim itself).
- **Coverage gaps.** Output is "strictly fp32", so fp64 MFMA and i8 MFMA are not covered. fp32 MFMA is described but was not in the stated randomized verification.

**3573 (MMA-Sim repo @ b953d74).**
- **License:** MIT (`LICENSE.txt:1-3`, Copyright Microsoft).
- **Install:** `pip install mmasim` (v2.1.2; `src/mmasim/pyproject.toml`: Python >=3.10, `torch>=2.9`, ninja). The GPU differential test also needs `pip install mmasim-kernels`.
- **CDNA2 instructions implemented** (`src/mmasim/mmasim/amd/isa_mfma.py:36-45`; arch table L85 adds the CDNA1 list):
  - New on CDNA2: `f64_16x16x4f64`, `f64_4x4x4f64`, and the five `bf16_1k` shapes (32x32x8, 32x32x4, 16x16x16, 16x16x4, 4x4x4).
  - Inherited from CDNA1 (15 shapes): f32 (5), f16 (5) and plain bf16 (5). Examples: `f32_16x16x16f16`, `f32_16x16x8bf16`.
  - **No i8 MFMA.**
- **Hardware-equivalence test:** `tests/equivalence/test_amd_cdna2.py:8-17` loops every CDNA2 suffix through `helper.random_test`.
  - Defaults: `trials=100` per instruction, one tile each, `device="cuda"` (ROCm PyTorch maps this).
  - Inputs are random raw int32 bits compared as raw bits; `allow_different_nan=True`; it raises on the first mismatch.
  - HIP kernels are JIT-compiled via `torch.utils.cpp_extension.load` with `--offload-arch=gfx90a` (`cdna2.py:7-12`). The Makefile hardcodes `/opt/rocm/bin/hipcc`, which exists on this host.
- **What a ~1 h MI210 run needs:** an isolated venv with a ROCm PyTorch wheel >=2.9 plus ninja (torch is not importable in `epyc-orchestrator/.venv`), one MI210 slot, `pip install mmasim mmasim-kernels` (or an editable install from the clone), and then `python tests/equivalence/test_amd_cdna2.py`.
  - The default 100 trials per instruction should take minutes after compile; setup dominates the hour. Raise trials for a real gate.
  - Random raw bits rarely hit ties, cancellation or the 2^-126 flush edge. Add targeted vectors from 3572 and from the canary.
- **Keep-gate binding:** `autokernel-akx-program.md:L49 @ d6f22d3` is the `AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1` canary row. `:L424 @ d6f22d3` is `AKX-ALL-31.QDEC`. Both are in `## Track: autokernel-cross-workload-keep-gate`.

## Operator-claim checks

| Claim | Status | Evidence |
|---|---|---|
| 3572 independent of MMA-Sim | CONFIRMED | Leeds/Argonne authors; cites Xie et al. |
| CDNA2 model confirms MMA-Sim | CONFIRMED | 4.2.1 and 4.2.2; table above |
| MI210 validation exists | CONFIRMED (3572, fp16/bf16) | Section 5 quote |
| MMA-Sim has i8 CDNA2 | OVERTURNED | `isa_mfma.py:36-45`, no i8 |
| "~1 h MI210" | PARTIAL | Run time is minutes; the hour is env setup |

## Per-claim verdicts

| Entry | # | Status |
|---|---|---|
| 3572 | 0 independent MATLAB models, 10M vectors | CONFIRMED |
| 3572 | 1 pairwise-4 order, confirms Xie | CONFIRMED |
| 3572 | 2 bf16 group 4/2, fp32 products | CONFIRMED |
| 3572 | 3 subnormal flush | CONFIRMED |
| 3572 | 4 differs from Xie text, matches repo | PARTIAL (the stated differences are CDNA3) |
| 3572 | 5 MI210/MI250 verified | PARTIAL (fp16/bf16 only; MATLAB model) |
| 3573 | 0 pip, bit-wise identical, CDNA1-3 | CONFIRMED |
| 3573 | 1 `mmasim-kernels` + `tests/equivalence` | CONFIRMED |
| 3573 | 2 README example, 1000 iterations | CONFIRMED (the example is RTX Blackwell; no CDNA2 pass is claimed) |

## Performance principle x hardware

| Principle | MI210 gfx90a | EPYC 9655 Zen 5 |
|---|---|---|
| fp16/bf16 MFMA = fp32 RNE pairwise tree + flush after every op (3572, 3573) | Directly validated on MI210/MI250 for fp16/bf16 (3572) | CPU is the reference side only; MMA-Sim runs on CPU (`fma_cpu.cpp`, OpenMP) |
| Differential test harness | One slot, ROCm torch env, minutes | N/A |
| i8 and fp64 MFMA outside the models | i8: use exact enumeration; fp64 is in MMA-Sim but not in 3572 | N/A |

## Derived actionables

| ID | Disposition | Owner | Action |
|---|---|---|---|
| D5-W5A-01 | immediate | `autokernel-akx-program.md#track-autokernel-cross-workload-keep-gate` | Cite 3572 as the second, independent, MI210-validated source for FTZ-MULADD; scope fp16/bf16 only. |
| D5-W5A-02 | immediate | same | Run the D5-W4B-04 test with raised trials plus targeted FTZ-boundary vectors; adopt MMA-Sim as the CPU oracle if it passes. |
| D5-W5A-03 | knowledge_only | same | Keep i8 legs on INT-EXACT enumeration; MMA-Sim has no i8 model. |

## Adversarial pass

Two WebSearch queries for 3572. Hits were restatements (arXiv PDF, MIOpen docs); no critique or failed reproduction of either work surfaced (provisional). The search summariser wrongly doubted the authorship; the source text names Khattak, Mikaitis and Graziani.

## Dive-surfaced sources (wave cap)

| Source | Bears on | Recommend |
|---|---|---|
| github.com/north-numerical-computing/MATLAB-tensor-core | 3572, 3573 | decline: Stage-2b wave cap (4) reached |
| arXiv 2512.07004 (NVIDIA tensor core models) | 3572 | decline: Stage-2b wave cap (4) reached |

Artifact audit: clean
