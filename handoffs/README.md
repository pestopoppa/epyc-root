# Handoff Documents

Handoff documents track work-in-progress for future sessions or agents. Start with the active master index, then follow the domain index that owns the work.

## Directory Structure

```
handoffs/
├── active/       # Currently active work and active coordination indices
├── blocked/      # Work awaiting dependencies or operator action
├── completed/    # Completed work retained for historical reference
└── archived/     # Historical or superseded work retained for reference
```

## Current Entry Points

> **Model swaps, kernel cutovers, rollbacks and retirements:** follow the canonical [Stack Maintenance & Model-Promotion Runbook](../docs/reference/models/MODEL_PROMOTION_RUNBOOK.md) (Day-0 gates, per-model levers, dormant-trick triggers, NO-GO graveyard).

| Scope | Entry Point |
|-------|-------------|
| All active work | [active/master-handoff-index.md](active/master-handoff-index.md) |
| Routing, orchestration, autopilot, stack config | [active/routing-and-optimization-index.md](active/routing-and-optimization-index.md) |
| Inference speed, benchmarks, model acceleration, CPU/GPU kernels, NUMA | [active/inference-research-index.md](active/inference-research-index.md) |
| Reviewer control plane | [active/reviewer-control-plane-index.md](active/reviewer-control-plane-index.md) |
| Agent UX, Hermes, conversation management | [active/user-facing-harness-index.md](active/user-facing-harness-index.md) |
| Research, evaluation, monitoring | [active/research-evaluation-index.md](active/research-evaluation-index.md) |
| Capability pipelines: vision, PDF, Lean, TTS, KB-RAG | [active/pipeline-integration-index.md](active/pipeline-integration-index.md) |
| Blocked work | [blocked/BLOCKED.md](blocked/BLOCKED.md) |
| Model promotion, stack maintenance & retirement policy | [../docs/reference/models/MODEL_PROMOTION_RUNBOOK.md](../docs/reference/models/MODEL_PROMOTION_RUNBOOK.md) |

## Handoff Lifecycle

```
CREATE   → scripts/handoffs/new_handoff.py <slug> --row <ID> --domain <d>  (standard anatomy; header carries **Row**/**Domain**/**Scratch**)
WORK     → boxes via handoff_box.py add, ticks via churn/wrapup.py (done-when checked), progress/YYYY-MM/YYYY-MM-DD.md
BLOCKED  → box level: `· gate: <ID>` (blocked is derived); file level: holds.yaml (operator) or handoffs/blocked/
FREEZE   → handoff_box.py freeze (`· ❄ frozen until: <event>`); a frozen box is never dispatched
SPLIT    → handoff_box.py split-file past 6,000 lines / 3 tracks (writes .moves.jsonl; rows repoint by text_sha)
COMPACT  → handoff_compact.py, operator-invoked /wrap-up sweep only (old ticks -> ### Done lines + handoffs/archived/)
OWNER    → ownership belongs to the handoff; sessions are replaceable (the dispatcher spawns a new owner when needed)
COMPLETE → extract findings, move to handoffs/completed/, and update every index that linked it
ARCHIVE  → move superseded or historical material to handoffs/archived/
```

## On Task Completion

When a handoff task is complete:

- [ ] Extract durable technical findings to the relevant docs, wiki, or research deep-dive.
- [ ] Record key metrics in the relevant benchmark/result artifact.
- [ ] Record process summary in today's `progress/YYYY-MM/YYYY-MM-DD.md`.
- [ ] Once the whole handoff is complete, move it from `active/` or `blocked/` to `completed/` or `archived/`.
- [ ] Update the owning domain index. Change [active/master-handoff-index.md](active/master-handoff-index.md) only if routing changes.
- [ ] Update [blocked/BLOCKED.md](blocked/BLOCKED.md) if any dependency changed.
- [ ] For Stage 4 intake filings, swaps, rollbacks, retirements, adapter/template/kernel changes, trigger changes or NO_GO/DROP verdicts: update the [Model-Promotion Runbook](../docs/reference/models/MODEL_PROMOTION_RUNBOOK.md) (§3 / §3.1 rows and a §4.5 review record).

## Validation

Run `scripts/validate/check_handoff_freshness.sh` to find aging handoffs. Run a link-coverage audit before major wrap-up work so newly created handoffs are not stranded outside the indices.
