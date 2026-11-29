# EPYC Handoff — Master Index

**Purpose**: **routing only.** Find your domain index, then your row. This file owns no backlog rows —
it is the cheapest hop, so it stays short. Work lives in the domain indices; history lives in `progress/`
and `handoffs/completed|archived/`.

> **Live campaign state** (2026-11-29 post-reboot memory-BW era, `v11` ship sequence, active holds):
> [`CURRENT-CAMPAIGN.md`](CURRENT-CAMPAIGN.md) — read it before touching the production stack or CPU benchmarks.

> **UFH-13 (thesis experiment) — ACTIVE (operator unparked 2026-10-29):**
> Queued immediately after `v11` bring-up with a non-deleted escalation trigger
> ([`thesis-experiment-orchestrator-vs-strongest-model.md`](thesis-experiment-orchestrator-vs-strongest-model.md)).
> Executing it unfreezes the 6 downstream tracks marked `❄ FROZEN 2026-09-27`.

## Domain indices

| Domain | Index | Scope |
|--------|-------|-------|
| Inference research | [inference-research-index.md](inference-research-index.md) | Kernels, quantization, serving performance, models (CPU **and** GPU) |
| Routing / autopilot / stack | [routing-and-optimization-index.md](routing-and-optimization-index.md) | Orchestrator, registry, stack lifecycle, autopilot, fleet coordination |
| Research & evaluation | [research-evaluation-index.md](research-evaluation-index.md) | Benchmarks, scorers, audits, research programs |
| User-facing harness | [user-facing-harness-index.md](user-facing-harness-index.md) | REPL/UX, prompting, memory, output compression |
| Pipelines & integration | [pipeline-integration-index.md](pipeline-integration-index.md) | Ingestion, document/RAG pipelines, knowledge base |
| Reviewer control plane | [reviewer-control-plane-index.md](reviewer-control-plane-index.md) | Reviewer roles, capability gates, control-plane policy |

**Exactly one index owns each handoff.** A handoff listed twice is a defect — `index_state.py --check`
fails on it. Cross-domain relevance is a `Deps` edge, never a second row.

## Operator decision queue

Decisions only the operator can make. Standing holds live in [`holds.yaml`](holds.yaml), not here.
Historical resolved/pruned operator items are preserved in [`../archived/2026-11-pre-reset/master-handoff-index.md`](../archived/2026-11-pre-reset/master-handoff-index.md).

| ID | Decision | Owner | Open since |
|----|----------|-------|-----------|
| OP-RESET-RATIFY | Sign single consolidated trust-boundary reset script (`scripts/operator/ratify_20261129_reset.sh`): post-2026-11-29 memory-BW era in `instrument_eras.yaml`, Vidya quarantine, intake throttling, feature-flag discipline, narrowed ratification boundary. | [CURRENT-CAMPAIGN.md](CURRENT-CAMPAIGN.md) | 2026-11-29 |
| OP-V11-PROMOTE | Sign `v11` production kernel promotion (`C23` (`5b1b1b733`, includes `V6R-4c`), once paired post-reboot `v10` vs `v11-rc` serving smoke completes) and authorize bringing the live stack up. | [v11-promotion-checklist.md](v11-promotion-checklist.md) | 2026-11-29 |
| OP-83 | `DHM-4`: label the 30-item private pilot set, then run `dhm4_pilot_check.py`; the other 70 only if it prints `PROCEED_TO_70`. | [memory-program.md](memory-program.md) DHM-4 | 2026-10-22 |
| OP-29 | OPEN (reconfirmed 2026-11-26: keep open, no downloads now). Video generation scope (165 GB download). | [model-evaluation-queue.md](model-evaluation-queue.md) EVL-02 | 2026-08-30 |

## Standing contracts

`/workspace/MEASUREMENT.md` (adopted) · `instrument_eras.yaml` (epyc-orchestrator `orchestration/`) ·
[`holds.yaml`](holds.yaml) (single hold source) ·
current architecture review: [fable5-findings-00-executive-summary.md](../completed/fable5-findings-00-executive-summary.md).

## Backlog state (generated)

Regenerate with `python3 scripts/handoffs/index_state.py`. Per-handoff detail lives in `handoffs/active/.index-state.json`.

<!-- BEGIN GENERATED index_state -->
| Domain | Handoffs | Open | Blocked | Oldest advance |
|--------|----------|------|---------|----------------|
| inference-research | 12 | 495 | 7 | 2026-11-18 |
| pipeline-integration | 1 | 2 | 0 | 2026-11-17 |
| research-evaluation | 3 | 123 | 2 | 2026-11-20 |
| reviewer-control-plane | 1 | 27 | 0 | 2026-11-24 |
| routing-and-optimization | 9 | 494 | 11 | 2026-11-05 |
| user-facing-harness | 2 | 105 | 1 | 2026-10-03 |
<!-- END GENERATED index_state -->

## Reporting

On completing a row: flip the checkbox in the owning **handoff**, update the row's `Next action` in its
domain index, append to `progress/YYYY-MM/`. Then run `python3 scripts/handoffs/index_state.py` to
refresh generated state and `--check` before committing. Numbers use the claim grammar in
[`MEASUREMENT_POLICY.md`](../../agents/shared/MEASUREMENT_POLICY.md).
