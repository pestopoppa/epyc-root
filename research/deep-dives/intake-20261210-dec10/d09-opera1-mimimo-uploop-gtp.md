# Stage-2 deep dive d09: Opera-1, MiMiMo, UpLoop and GTP

Lane head: `1447dcc2fd393ecb75dafaa9ee7c2ffd28703969` (supplied revision). Source revisions and exact quotations are in the accompanying JSON.

## Claim verification

| Intake | Verification and limitations |
|---|---|
| 3829 Opera-1 | Confirmed Astra judge, GRPO-style updates, rank-32 attention LoRA, ~90–110 steps, judge Elo Kimi 1119, Inkling 1085, Astra 1033, real 1000; 67% is Kimi vs Astra judge preference. Same judge trains and evaluates, and favors Astra over real messages while humans prefer real messages; 72% agreement on held-out pairs is imperfect. Blog reports no training GPU-hours or released adapters, code or private Slack data in the inspected extract. INF-89: monitor, no justified Colab allocation; an independent replication needs a concrete cost and data plan. |
| 3830 MiMiMo | Confirmed ~700B HySparse2, twice through self-decoder layers 2–23, only routed experts tied; +0.74% vs +38% depth-upcycling parameters at same second-pass compute. DeepSWE 23.0% → 44.0%, 11–36% fewer tokens/rollout across benchmarks, and 11% lower validation loss for repeated-source trajectories. Rounded figures imply +21.0 pp; abstract states maximum +20.9 pp: unresolved precision/reporting contradiction. These are quality and token counts, not measured local throughput. |
| 3849 UpLoop | Confirmed per-layer gated residual loops with depth-aware loss, Qwen3-4B SFT ~13B tokens; reported R=3 memory ~73–81 GiB. Paper says code and model will be released soon; release and GPU-hours not established by extract. An off-host single-GPU experiment is not costed or proven to fit INF-89; 13B tokens is not a GPU-hour estimate. |
| 3824 NVIDIA GTP | Confirmed parameter all-gather scheduled per GEMM; internal 2T MoE at 8K, 12,288 GB300, 13.0 model EFLOP/s, 98% weak scaling from 4,096 GPUs, PP1/MBS1. GTP can also compose with pipeline parallelism. Distributed all-gather optimization has no direct application to single MI210, single EPYC or INF-89 single-GPU Colab; no extrapolated local speedup. |

## Derived-actionables ledger

| Sources | Disposition / owner | Trigger and smallest next action |
|---|---|---|
| 3829 | Monitor / INF-89 | Revisit on reproducible artifacts, data rights and cost; require independent blinded human holdout and bounded resource estimate before a pilot. |
| 3830, 3849 | Monitor / speculative-decoding M1 | Retain existing local K0 accuracy-parity trigger. If reproducible suitable weights appear and K0 clears, compare paired quality, draft acceptance and end-to-end throughput with incumbent; separately cost training. |
| 3824 | Knowledge-only / inference-research | Preserve per-GEMM scheduling as distributed-training knowledge; revisit with a multi-device training need. |

## Dive-surfaced sources

- https://arxiv.org/html/2610.25004v2, cited by MiMiMo; already intake-3849.
- https://github.com/NVIDIA/Megatron-LM, identified by GTP as implementation; repository revision and implementation not independently inspected.

Artifact audit: clean — JSON anchors checked as exact extracted-text substrings and aligned by index; no claim of external artifact availability beyond inspected texts.
