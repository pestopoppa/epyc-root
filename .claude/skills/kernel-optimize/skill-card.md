# Skill card: kernel-optimize

Layout follows the AMD skill-card plus `evals/evals.json` convention adopted from intake-2745#record (amd/skills).

| Field | Value |
|---|---|
| Name | `kernel-optimize` |
| Entry point | [`SKILL.md`](SKILL.md) |
| Owner | Iteration 1 coordinator (Gemini 4 Neon, High) with tiered subagents |
| Scope | Optimize kernels for a new or updated model on MI210, EPYC 9655 or hybrid placement |
| Evals | [`evals/evals.json`](evals/evals.json) |
| Gates | [`runbook_gates.yaml`](runbook_gates.yaml) |

## What it does
Classifies layer families, profiles a baseline into a non-overlapping gap budget, prunes and ranks
levers with logged predictions, gates them cheapest first, and ends on one named stop verdict.

## When to use
- A new or updated model needs kernel speed work on a `llama.cpp-experimental` branch.

## When not to use
- Production promotion or freeze (use `kernel-promotion`).
- The autonomous `autokernel/loop/` (held by `op-ak-hold`).
- A one-off benchmark with no optimization goal.

## Inputs and outputs
- Inputs: model GGUF, placement, standing champion branch, tuned peer if one exists.
- Outputs: gap budget, decision telemetry, gate receipts, `ak-model/<model>-<date>` branch,
  fold package precheck, stop verdict.

## Bundled resources
`runbook_gates.yaml`. Stage 3 CLIs live outside the skill and must exist before a run.

## Status (v1.2, 2026-12-24)
Bulk-First entry:
- Every run starts in Regime A (`B0 -> B4`) via `bulk_planner.py`, with hard rung preemption.
- Waves run through the Wave-33 batched-stack protocol (`bulk_wave_driver.py`).
- `M5` marginal polish stays locked until `macro_exit_satisfied` and an operator opt-in.
- Guide: [`kernel-performance-runbook.md` §3](../../../docs/guides/kernel-performance-runbook.md#3-regime-a-bulk-macro-blitz-playbook-mandatory-entry) (Regime A Bulk Macro-Blitz).
- Gates: `runbook_gates.yaml` `bulk_regime` (schema 1.2).

## Status (v1.1, 2026-12-14)
Synced to runbook v1.1: dual MI210, champion `production-consolidated-v13.1@b50185a54`, Stage 4a forward-port on
`experimental/s4a-v13p1-lever-registry-20261214`, Stage 5 next. New gates: branch capability preflight, `rocprofv3`
fallback inventory (`G9`), MI210 HBM `<= 72 C` / void `>= 90 C`, CPU DIMM `80 C`, MFMA hazard, Wave64 preflight,
boundary sweep, fail-closed fold attestation. Trigger eval: `data/eval/skill_trigger_kernel_optimize.csv`.

## Safety and limits
- Never touches frozen production kernels.
- Budget caps: 5 h covered work, 12 h Phase 4, 45 min regression triage.
- Not yet executed end to end; skip rules are calibrated retrospectively, not prospectively.
