---
name: kernel-optimize
description: Run the pre-budgeted, profile-driven kernel optimization runbook for a new or updated model on MI210 GPU, EPYC 9655 CPU, or hybrid placement on a llama.cpp-experimental branch. Use when a model enters the rotation or changes and needs kernel speed work; not for production promotion or freeze.
---

# Kernel Optimize

Measure first, build only what the profile supports, stop on a named verdict. Source of truth: [`kernel-performance-runbook.md`](../../../docs/guides/kernel-performance-runbook.md) (v1.0). Numbers and rules: [`runbook_gates.yaml`](runbook_gates.yaml).

## Role in the two iterations

- **Iteration 1 (this skill):** a Gemini 4 Neon (High) coordinator plans, reviews and decides. It routes subagents per [`antigravity-hybrid-fanout.md`](../../../.agents/rules/antigravity-hybrid-fanout.md):

  | Tier | Work |
  |---|---|
  | `haiku` / `flash` | mechanical glue, log extraction, receipts |
  | `sonnet` / `gpt-6.1-terra` | standard kernel authoring, regression triage |
  | `opus` / `gpt-6.1-sol` | ISA, spill and aliasing escalation |

- **Iteration 2:** a 0-token Python FSM takes over the decisions that telemetry shows are mechanical. So log **every** decision per candidate: lever class, profile evidence, `target_effect` and basis, gate reached, verdict, measured effect, wall time, model tier.

## Contract

Covered work (Phases 0-3 and 5) is capped at **5 h**; Phase 4 at **12 h** overnight.

```
0. classify   30m, 0 GPU   covered/uncovered layers, tuned peer, target tier
1. baseline   1h           preflight, correctness, full matrix, dual capture, M_step + gap budget
2. score      20m, 0 GPU   4 calibrated rules, target_effect logged
3. stack      1.5h         generic levers as 1 stack; G2 -> G3 -> G4a; bisect
4. author     <=12h        uncovered layers, largest gap first
5. qualify    1.5h         G4b, correctness, non-regression, fold package precheck
```

Stage 3 CLIs live in `epyc-inference-research/scripts/kernel_rnd/runbook/` (`m_step`, `gap_budget`, `g0_classifier`, `ddmin_bisect`, `phase_runner`, `lint_lever_sprawl`); the C++ registry (`ggml/src/ggml-lever-registry.def` + `GGML_LEVER_WITNESS`) is staged on `llama.cpp-experimental` branch `experimental/s3-lever-registry-20261207`. A missing tool is `BLOCKED`; never substitute a hand-made verdict.

**Stage status:** Stage 3 Tier-1 (zero-GPU real-data validation) is DONE at `epyc-inference-research` `e985656c9`. Stage 4a is DONE on `llama.cpp-experimental` branch `experimental/s4a-generic-motifs-20261207` (`1c5e60a4d`, stacked on `experimental/s3-lever-registry-20261207`). Stage 3 Tier-2 + Stage 4b live-hardware validation is DONE at `epyc-inference-research` `origin/main` `25dbc41c9` (live MI210 + EPYC 48T). Stage 5 is next.

**Tier-1 CLI flags:**
- `--gguf <model.gguf>` (`g0_classifier`, `m_step`): pure-Python GGUF v2/v3 header reader, no extra dependencies.
- `--s1-audit-dir <dir>` (`gap_budget`): real `s1-q4-fuse` GPU audit adapter.
- `--q38p-receipt <json>` (`gap_budget`): real `Q38P-1` CPU receipt adapter.
- `--allow-missing-thermal` (`gap_budget`): offline replay only. Never pass it on a live run.

**Tier-2 CLI flags (live dual capture, `gap_budget`, `epyc-inference-research` `25dbc41c9`):**
- `--rocprofv3-csv <kernel_trace.csv>`: `rocprofv3` kernel trace for the steady decode steps.
- `--wall-bench-json <llama-bench.json>`: Graph-ON wall-clock bench JSON. Reconciles `t_host_bubble_us` against the trace (limit `<= 3%` reported; `<= 15%` gate).

**Lever override syntax (`GGML_LEVER_OVERRIDE`):** `GGML_LEVER_OVERRIDE=disable=<csv>` turns the listed levers off at runtime; `GGML_LEVER_OVERRIDE=enable=<csv>` turns them on. Confirm each toggle with `GGML_LEVER_WITNESS`. Use `ddmin_bisect` to find the culprit; do not rebuild.

GPU and CPU runs need the usual device/region grant and the fan-out core and port partitions.

## Phase 0 — Classify (30m, 0 GPU)

```bash
python3 -m scripts.kernel_rnd.runbook.g0_classifier --model <model.json> [--ops <ops.json>] [--peers <peers.json>] [--out g0.json]
```

Primary target: within 10% of a tuned same-device peer with the same layer families. With no peer, the CUDA prior times `alpha` sets expectations only and never overrides a skip rule.

## Phase 1 — Baseline (1h)

1. CPU: `scripts/session/preflight_membw.sh` must pass with DIMMs below 80 C.
2. Baseline correctness, then the G4b np x ctx x prefill matrix with `np_ctx_depth_matrix.py` (`epyc-inference-research/scripts/benchmark/`): concurrent through 64k, single-stream through 128k.
3. Capture. **GPU:** two runs, Graph-ON for wall time and `rocprofv1` for attribution. **CPU:** `pathrow`, reconciled to step time within 3%. Hybrid: both.
4. Budget:

```bash
python3 -m scripts.kernel_rnd.runbook.m_step --spec <spec.json> --batch <T> --ctx <C> --lane <lane> --steps-per-s <X>
python3 -m scripts.kernel_rnd.runbook.gap_budget --lane <gpu|cpu> --timing <timing.json> [--attribution <rocprof.json>] [--resources <res.json>] [--read-sum-gbps <X> --peak-dimm-c <C>] [--candidates <cand.json>] --out gap_budget.json
```

State the byte basis and ceiling denominator with every efficiency, and threads, np, context, metric and workload with every number.

## Phase 2 — Score (20m, 0 GPU)

1. **Work elimination is exempt from HBM saturation** (fewer bytes or launches, elided copies, caching). Otherwise saturation is advisory.
2. **Share floor:** prune below 1.0% of wall time, counting the full removable chain plus its host bubble, in the target regime. No pre-build profile means no prune.
3. **Occupancy drop with zero spills** is advisory: measure it.
4. **Already elided:** hard prune.

A spill or dynamic stack on a live path is a hard reject later, at G2. Record `target_effect` (predicted fraction of step time, with basis) via `python3 -m scripts.kernel_rnd.runbook.phase_runner record-attempt --run-dir <dir> --json <attempt.json>` **before** any build. **No `target_effect`, no build.**

## Phase 3 — Generic stack (1.5h)

Apply surviving generic levers as **one stack** on `ak-model/<model>-<date>` in `llama.cpp-experimental`, off the standing champion.

| Gate | Run |
|---|---|
| G2 | `check_hip_kernel_resources.py` (GPU) + `python3 -m scripts.kernel_rnd.runbook.lint_lever_sprawl --registry ggml/src/ggml-lever-registry.def --diff <patch>` + `verify_ggml_linkage.sh` |
| G3 | `test-backend-ops` (TBO) + `0xa5` poison and tamper check + op bench + `GGML_LEVER_WITNESS` `fired_count > 0` per lever |
| G4a | fast d=32k corner screen; **G7 and C5 (FA/KV) levers MUST also run d=128k or max_fit** |

Pre-register pairs with `AK-EVAL-NPLAN`; futility-only look with `AK-EVAL-FUT` (k=2), at or before N/2. Verify witness with `python3 -m scripts.kernel_rnd.runbook.ddmin_bisect --witness-check <witness.json> --levers <CSV>`; on a stacked failure bisect via `ddmin_bisect.py` + `GGML_LEVER_OVERRIDE` without rebuilding.

**Q4 regression ladder** (any cell below 0.995x baseline):
1. Target gain >=3%: triage for at most 45 minutes.
2. Add a narrow-dispatch guard and re-gate.
3. Otherwise drop. The >=0.995x floor is hard.

## Phase 4 — Novel layers (<=12h overnight)

Author kernels for uncovered families, largest gap first. Each sits behind `ggml/src/ggml-lever-registry.def`, passes G0-G4a (including the depth rule) and the Q4 ladder. Select by geometry and quant format, never model name. When the cap expires, stop and record the residual gap and its owning layer family.

## Phase 5 — Qualify (1.5h)

1. G4b full matrix.
2. Correctness. **Tier A** (bit-exact claim): bit-identical, with poison and tamper proof. **Tier B** (lossy): 16-chunk KLD <= A/A floor.
3. Non-regression over the scope derived by `kernel_freeze_scope.py` (`epyc-orchestrator/scripts/validate/`).
4. Champion Fold Package precheck (`python3 -m scripts.kernel_rnd.runbook.phase_runner precheck-fold --build-dir <dir> --incumbent-dir <old>`): **P1** relocatable `$ORIGIN` RUNPATH, **P2** complete target set, **P3** binary-set parity, **P4** durable `/mnt/raid0/llm/kernels/builds/` store. A partial package is not folded.

## Manual intervention

Check `phase_runner check-stop --run-dir <dir>` between phases; a `StopLatch` or `MANUAL_PATCH` (`phase_runner ingest-manual --run-dir <dir> --tree-sha <sha> --changed-paths <csv>`) halts cleanly and writes an `OPERATOR_INTERVENTION` receipt. On resume, `reprofile_gate` reuses Phase 0/1 results, re-profiles only changed hotspots, and re-runs **only the invalidated G2-G4a gates**. Use `scripts/kernel_rnd/autokernel/reprofile_gate.py`, not the held copy under `autokernel/loop/`.

## Stop verdicts

| Verdict | Condition |
|---|---|
| `TARGET_MET` | target reached with G4b and correctness passing |
| `LEVERS_EXHAUSTED` | every remaining candidate is pruned or measured |
| `BUDGET_EXHAUSTED` | a cap expired; record residual gap and owner |
| `BLOCKED` | correctness or instrument failure unresolvable in budget |
| `OPERATOR_INTERVENTION` | StopLatch or manual patch |

## Never

- Touch frozen production kernels or `kernels/production/`. Freeze and promotion belong to [`kernel-promotion`](../kernel-promotion/SKILL.md), on the operator's request.
- Lift `op-ak-hold` on legacy `autokernel/loop/`.
- Build a candidate with no `target_effect`, or quote wall time from the instrumented capture.
