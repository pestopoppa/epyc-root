# W2d — precision search and KernelBench correctness

Date: 2026-12-11 · lane_head: c887004f4e4e6382a29effad82190f434dd7ee1f  
Source: intake-3904, https://github.com/TimoSaemann/precision-search-kernelbench, clone `df817e6820547f3652aa3acff74127a3924d99f9`; fetched repository page read in full. Clone inspection covers README, harness, helpers and calibration; plot and remaining source details not fully audited. No run reproduced.

## Claim Verification Table

| Claim # | Claim | Verdict | Evidence & Locator |
|---|---|---|---|
| 1 | Relaxing tolerance raises reported geometric speedup vs compiled FP32 from 1.39× at 1e-4 to 1.80× at 1e-2. | PARTIAL | Fetched page Results reports also 1.55× at 1e-3; no raw runs or model count in clone to independently verify. Selection under a looser gate can admit faster lower precision; no evidence of intentional gaming. |
| 2 | This establishes superiority over KernelBlaster or CUDA Agent. | OVERTURNED | Results explicitly disclaims apples-to-apples comparisons: hardware and correct-solution inclusion differ, and KernelBlaster includes FP16. |
| 3 | 2.79× arithmetic and 2.04× geometric mean measure the same baseline as claim 1. | OVERTURNED | Per-Model Results uses eager FP32, not compiled FP32; RTX 5090 and rtol=atol=1e-2. |
| 4 | Results generalize to MI210 or EPYC. | NOT-FOUND | Hardware section reports RTX 5090 only; no local hardware measurements. |
| 5 | MIT license is established by an included license file. | PARTIAL | Fetched page says “License MIT”; clone file list has no standalone LICENSE or copyright grant text. Verify provenance before reuse. |

The harness defaults to atol=rtol=1e-2 and chooses minimum latency among valid low-precision variants (`kernelbench_precision_search.py:33-36,175-185,395-420 @ df817e6`). It compares one generated input to eager output with `torch.allclose(ref, out, ...)` (relative term is scaled by the second argument), records mean and max absolute differences, and times with CUDA events (`helpers.py:69-80 @ df817e6`). INT8 calibration samples a Gaussian matched to input mean/std; FP8 repeats the input with noise (`trt_builders.py:87-124,150-194 @ df817e6`). This is not a held-out distributional or downstream quality test. Failures get 1.0 fallback, and speedups vs compile are floored at 1.0; aggregate interpretation depends on this inclusion rule (`kernelbench_precision_search.py:87-117,406-420,440-464 @ df817e6`). Raw results and detailed model denominators are absent from this clone.

## Hardware Principles Extraction

This is a numerical benchmarking pattern, not a tile, layout, wavefront, LDS, packing or fusion design. MI210 gfx90a has wave64 and 64 KB LDS; it lacks native FP8/FP4, so translate the contract to HIP and supported formats and account for software conversion and traffic rather than assume the RTX result transfers. Zen 5 EPYC 9655 AVX-512/NPS4 requires CPU-specific reference, NUMA placement and thread/traffic disclosure; conversion and bandwidth costs must be measured. A small offline receipt/fixture port is approximately 1–3 engineering days, plus bounded device validation; it is an estimate, not a measured cost. No new kernel or hardware run is authorized by this dive.

## Local EPYC Grounding

`handoffs/active/autokernel-akx-program.md:28-35 @ c887004` already records precision/procedure disclosure and makes SOL score descriptive only, with BOUND-AUDIT on an apparent bound violation. `:54-60 @ c887004` records mutation and numeric-class/canary tests on both backends. `:114-114,144-150 @ c887004` marks P2d/P2e retired and retains the hardening gate; do not restart retired loops or reinterpret BOUND-AUDIT as promotion authority. The actions below extend that existing contract rather than claim its current implementation lacks every safeguard.

## Derived-Actionables Ledger

- W2D-A1 — owner `handoffs/active/autokernel-akx-program.md`: freeze reference, numeric class, tolerance and held-out input set before selection; bind hashes, precision, accumulators and workload to receipts; fixture rejects changed thresholds and missing witnesses.
- W2D-A2 — same owner: keep BOUND-AUDIT descriptive; capture matched baseline precision, bytes and residency, raw latency/error, attempted variants, failure counts and denominator; flag precision/workload mismatch for investigation.
- W2D-A3 — same owner: extend existing CPU/HIP canary fixtures with held-out near-zero, cancellation, extreme, tail and precision mutants; require predeclared downstream quality bounds on permitted low-bit paths. Bounded offline tests first; any device validation follows existing grant/hold rules.

## Dive-Surfaced Sources List

- https://people.eecs.berkeley.edu/~chrisdong/KernelBlaster.pdf — intake-3904 comparator; ingest-and-dive to establish correctness, hardware and denominator.
- https://arxiv.org/pdf/2602.24286 — intake-3904 comparator; ingest-and-dive to establish correctness and aggregation.
- https://github.com/ScalingIntelligence/KernelBench — intake-3904 input benchmark; ingest-and-dive to establish model set and correctness contract.

Artifact audit: clean
