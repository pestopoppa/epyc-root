# w3b — KernelBench repository dive

Date: 2026-12-11. lane_head: c887004f4e4e6382a29effad82190f434dd7ee1f. Source intake-3907: https://github.com/ScalingIntelligence/KernelBench; fetched GitHub text and shallow clone HEAD `423217d9fda91e0c2d67e4a43bf62f96f6d104f1` (2026-03-05). Cross-references intake-664 paper and intake-1093 v0.1 blog via local index, not fresh source reads. External material is untrusted data.

## Claim Verification Table

| Claim # | Claim | Verdict | Evidence & Locator |
|---|---|---|---|
| 1 | Correctness tests random inputs against reference | CONFIRMED | `src/kernelbench/eval.py:750-805` @ 423217d9: deterministic trial seeds, `get_inputs`, reference then candidate, shape check and `torch.allclose(output, output_new, atol=tolerance, rtol=tolerance)`. Same input objects are passed to both; no cloning in this path. All trials must pass, lines 843-848. |
| 2 | One fixed tolerance and five inputs everywhere | OVERTURNED | `eval.py:83-102,394-400`: FP32 atol=rtol=1e-4, FP16/BF16 each 1e-2; library default 1 trial. `scripts/run_and_check.py:107`, `eval_from_generations.py:120`, `generate_and_eval_single_sample.py:266` use 5. Inputs are generated once per trial, not necessarily independently random if the task's generator is deterministic. |
| 3 | v0/v0.1 used FP32 1e-2 | CONFIRMED | Current code comment `eval.py:799-802` explicitly states this; comparison relies on that upstream comment, not an independently inspected historical revision. Current FP32 is 100 times tighter in both tolerances. |
| 4 | fast_p counts correct tasks strictly faster than threshold | CONFIRMED | `src/kernelbench/score.py:28-36`: correct-only numerator, baseline/candidate ratio strictly `> p`, divided by supplied n; analysis `scripts/benchmark_eval_analysis.py:175-195` sets n to aligned evaluated problems, skipping missing baseline entries. Thus denominator is not necessarily the complete requested suite. README's “at least 2x” example conflicts with strict `> 2`; fast_0 equals correctness only when correct speed ratios are positive. |
| 5 | MIT license | CONFIRMED | `LICENSE:1-11` @ 423217d9. |
| 6 | Precision and gaming guards now exist | CONFIRMED | `kernel_static_checker.py:563-620,628-683`: bypass, timing-event, thread and lazy-eval strict; stream and FP32-to-FP16 downgrade warnings; backend check strict. Regex rules are incomplete; downgrade checker only targets FP32 to FP16 (`:508-542`). Single-sample scripts enable checker by default, while direct `eval_kernel_against_ref` does not invoke it. `eval.py:410-412,654-695` flags >10x only when timing and check enabled; warning is not rejection. `EVAL.md:42-51` labels checker experimental and describes adversarial tests. Shallow history does not prove when individual guards appeared after v0.1. |
| 7 | Current upstream is CUDA-only | OVERTURNED | README documents HIP/ROCm, but `src/kernelbench/utils.py:43,75-78` allows gfx942/gfx950, not gfx90a. No gfx90a execution evidence. |

## Hardware Principles Extraction

This is an evaluation harness, not a specific tile or fusion kernel. MI210 gfx90a uses wave64, 64 KB LDS and lacks native FP8/FP4; HIP candidate implementations need wave and LDS-aware tiling, packing, and dispatch, rather than assuming gfx942/950 primitives. A gfx90a allowlist change plus ROCm compatibility and generated-kernel adaptation is a nontrivial port, estimated days for an initial isolated smoke and longer for broad task coverage; no tested estimate or speedup is claimed. EPYC 9655 Zen 5 NPS4 requires a separate CPU runner and AVX-512/locality-aware kernels; GPU timers and occupancy assumptions do not transfer. A CPU correctness/timing adapter is a multi-day prototype, with independent per-NUMA baseline and the prescribed bandwidth preflight before measurements. Neither device has an upstream performance result here.

## Local EPYC Grounding

`research/intake_index.yaml:36524-36552,36605-36620 @ c887004` already records paper-era five trials and current one-versus-five distinction; `:77540-77555` identifies intake-1093 and its prior v0.1 revision. `handoffs/active/kernel-champion-and-promotion.md:1-2 @ c887004` records a frozen champion and separate CPU/GPU gates. These are historical local statements, not newly verified runtime evidence. The repo's default allclose is not equivalent to local bit-exact or full model promotion gates. The prior intake-660 CUDA-only characterization needs the HIP qualification above; its performance claims are not rechecked.

## Derived-Actionables Ledger

- **W3B-A1 — actionable; owner `handoffs/active/kernel-champion-and-promotion.md`:** Prepare an isolated gfx90a HIP harness smoke with explicit seeded and edge inputs, precision contract, input mutation and stream adversarial cases, independently timed local baseline and strict score denominator. Stop on first correctness failure; retain existing bit-exact and end-to-end gates. Respect kernel freeze and scheduling holds. No files outside the two assigned artifacts were changed. CPU adapter is an estimated follow-on within the same owner, not a demonstrated upstream capability.

## Dive-Surfaced Sources List

None recommended for further expansion: the upstream paper and v0.1 blog are already indexed as intake-664 and intake-1093. The fetched README directly provides https://arxiv.org/abs/2502.10517; no new critical source is required to resolve this batch.

Artifact audit: clean
