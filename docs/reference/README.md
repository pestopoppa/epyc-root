# Reference Docs Index

> **Start here for any model swap, kernel cutover, rollback or retirement:**
> **[Stack Maintenance & Model-Promotion Runbook](models/MODEL_PROMOTION_RUNBOOK.md)** — canonical living policy (Last Verified 2026-12-29).
>
> - [§0 Executive gate table](models/MODEL_PROMOTION_RUNBOOK.md#section-0--1-page-executive-gate-table)
> - [§1 Role-by-role Day-0 checklist](models/MODEL_PROMOTION_RUNBOOK.md#section-1--role-by-role-day-0-promotion-checklist--production-failure-guards)
> - [§2 Per-model training / calibration / kernel playbook](models/MODEL_PROMOTION_RUNBOOK.md#section-2--per-model-optimization-training-calibration--kernel-playbook)
> - [§3 Dormant tricks catalog](models/MODEL_PROMOTION_RUNBOOK.md#section-3--dormant--transferable-research-tricks-catalog) · [§3.1 NO-GO graveyard](models/MODEL_PROMOTION_RUNBOOK.md#31-permanent-no-go--do-not-retry-graveyard)
> - [§4 Maintenance, anti-staleness & retirement policy](models/MODEL_PROMOTION_RUNBOOK.md#section-4--enforceable-stack-maintenance-anti-staleness--model-retirement-policy)

Active work lives in handoffs, not here: [handoffs/README.md](../../handoffs/README.md) → [master handoff index](../../handoffs/active/master-handoff-index.md).

## Subdirectories

| Directory | Contents |
|---|---|
| [models/](models/) | Promotion runbook (canonical) + historical GLM-5.3 notes (`glm53-*.md`, 2026-09) |
| [kernel-manifests/](kernel-manifests/README.md) | Kernel store manifests and serving configs |
| [autokernel/](autokernel/) | AutoKernel converters and artifacts |
| [speech/](speech/) | Speech / TTS / STT reference notes |
| [governance/](governance/) | Rule registry |
| [agent-config/](agent-config/) | Agent file logic |
| [harness-candidates/](harness-candidates/) | Harness candidate comparisons |
| [measurement-sufficiency/](measurement-sufficiency/) | Measurement-sufficiency case studies |
| [loop-specs/](loop-specs/) · [loop-canary-2026-10-25-harness/](loop-canary-2026-10-25-harness/) | Loop specs and canary harness |
| [non-inference/](non-inference/) | Non-inference boundary notes |
| [tensorfold-114-20261024/](tensorfold-114-20261024/) | TensorFold-114 seed proposals |

## Selected standing runbooks & contracts

- [kernel-freeze-runbook.md](kernel-freeze-runbook.md) · [kernel-store-incident-20261103.md](kernel-store-incident-20261103.md)
- [architect-bench-runbook.md](architect-bench-runbook.md) · [bulk-prepared-inference-runbook.md](bulk-prepared-inference-runbook.md)
- [model-probe-scoreboard.md](model-probe-scoreboard.md) · [model-download-test-audit-20261103.md](model-download-test-audit-20261103.md)
- [standalone-numa-guard.md](standalone-numa-guard.md) · [hip-fa-unsupported-shapes.md](hip-fa-unsupported-shapes.md)
- [constants-governance.md](constants-governance.md) · [agent-run-failure-triage.md](agent-run-failure-triage.md)
- [html-artifacts-index.md](html-artifacts-index.md)

Other top-level files here are dated audits, decision packets and contracts. Treat any dated file as a historical snapshot. Use the runbook for promotion workflow. [MEASUREMENT.md](../../MEASUREMENT.md) governs measurement protocols.
