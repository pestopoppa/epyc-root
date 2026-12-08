# T5.1 scaffold-then-nothink deploy-gate measurement protocol

> **STATUS: OPERATOR-APPROVED 2026-12-08 (T5.1)** — ratified via S3 Wave 28 (`epyc-orchestrator@135927be` adopts `epyc.scaffold_deploy_gate.v1` and approved thresholds; G3/G4 resolved at `fee25b88`).
> Nothing here authorizes inference, a registry edit, a flag flip or an era change.

- `protocol_id: epyc.scaffold_deploy_gate.v1`
- Row: RTG-02, `handoffs/active/autopilot-program.md` T5.1 (T5.2 merged into it)
- Lever: `scaffold_then_nothink`

## 0. Landed contracts and known gaps

| Step | `epyc-orchestrator` commit | Contract |
|---|---|---|
| T1.1 | `484dd556` | `src/api/routes/chat_pipeline/scaffold_composite.py`; flag `scaffold_then_nothink_composite`, default off |
| T2.1/T2.2 | `3036af60` | `q_reward.compute_reward` GPU term; `eval_tower._response_cost_tier` |
| T3.1/T3.2 | `995e6393` | `scaffold_eligible` episodic cell; `update_scaffold_eligibility` |
| T4.1 | `10335ce7` | `scripts/autopilot/replay_scaffold_eligibility.py` and its report |

**Blocking gaps. No gate run is valid until each is closed.** Found by reading source; none was exercised.

| # | Gap | Required fix |
|---|---|---|
| G1 | `src/autopilot_core/scaffold_nothink_composite.py` already defines `PROTOCOL_ID = "SCAFFOLD-NOTHINK-DEPLOY-GATE-v1"`. | Adopt this ID there, or the operator picks the old one (§5). |
| G2 | `evaluate_deploy_gate` there uses point estimates (accuracy margin 0.02, median cost ratio < 1). It has no CI, no `nothink` arm, no difficulty band and no error denominators. | Implement §2 and §3 with tests. Its verdict does not count for this protocol. |
| G3 | The composite's `cost_metrics` has no `role`. `compute_reward` then has no `baseline_tps` and applies no latency or GPU penalty. | Caller adds `role` = beneficiary role, which must have a baseline. |
| G4 | `gpu_generation_ms` defaults to 0 when the scaffold stage reports no `generation_ms`. | Treat missing or 0 on a composite row as an instrument failure. |
| G5 | `compute_reward` prefers `generation_ms` over `elapsed_seconds`. | Composite `cost_metrics` must not carry `generation_ms`, or wall-clock is lost. |
| G6 | The T1.1 executor takes no seed. | Pass the seed through both stage callables and record it. |
| G7 | The executor does not catch stage exceptions. | The runner records every failure as a row (§2.4). |
| G8 | T0.2 is open: no stack-managed GPU reasoner, and the handoff records its named weights as deleted. | Operator names and approves a reasoner; stack it. |

T4.1 found **0 paired rows in all 50 task classes**. No class is currently known to be eligible or saturated.

## 1. Arms and paired design

### 1.1 Arms

| Arm | Definition |
|---|---|
| `nothink` (N) | Beneficiary alone, `enable_thinking=false` |
| `ownthink` (O) | Same beneficiary, `enable_thinking=true` |
| `scaffold_then_nothink` (S) | Reasoner, then the same beneficiary with `enable_thinking=false`, as **one timed request** (`total_elapsed_s`) |

O is the incumbent that S is compared with. N classifies the cell and is the second quality reference.

### 1.2 Frozen before the first request

A run manifest records: question IDs with `task_class` and `difficulty_band` (`easy|medium|hard`), seeds, model and quant hashes, kernel build, launch flags, instrument era, scorer version, reasoner, beneficiary role, injection mode (`continue_final_message` or `system_context_advisory`, one per run), `scaffold_max_tokens`, `beneficiary_max_tokens` (defaults 512/512), O's token cap, temperature (0), timeouts, `gpu_cost_weight` (1.0), reference tiers and a bootstrap seed. Any change starts a new run; rows are not pooled across manifests.

### 1.3 Pairing

- Every question runs in all three arms with the same seed.
- Arm order is randomized per question. Prompt-cache state is the same for all arms.
- Runs are sequential on a quiet host with the same placement.
- The AutoPilot daemon is confirmed stopped (T0.1).
- The unit of analysis is the question. The stratum (cell) is `task_class × difficulty_band`.

### 1.4 Cell classification

Classification uses a **separate calibration split** of at least 20 pairs per cell, disjoint from gate questions. Selecting and testing on the same rows is not allowed.

Apply in this order:

| Class | Rule | Role in gate |
|---|---|---|
| `saturated` (negative control) | N accuracy ≥ 0.90 | Must not regress |
| `nothink_works` (negative control) | N accuracy ≥ O accuracy | Must not regress |
| `eligible` | share of rows with (N wrong AND O decode tokens > 1000) ≥ 0.30 | Benefit must be shown |
| `other` | everything else | Not promoted |

The 1000 and 0.30 values are `GatingConfig` defaults. T4.1's minimum of 5 pairs is for reporting only. The 0.90 bar is new in this draft.

Negative controls are run with S forced on, so harm from a gating error is measured. A run needs at least one negative-control cell. T3.1 Q-values and T4.1 tables may nominate cells but never decide the gate.

## 2. Decision formulas

### 2.1 Quality

For question *i*, `y_X(i)` is 1 if arm X is correct, else 0, from the same deterministic scorer.

- `Δq_O = mean(y_S − y_O)`
- `Δq_N = mean(y_S − y_N)`

### 2.2 Blended cost

```
C_N = wall_s_N
C_O = wall_s_O
C_S = total_elapsed_s + gpu_cost_weight × gpu_generation_ms / 1000
R   = Σ C_S(i) / Σ C_O(i)          (over all pairs in the cell)
```

`total_elapsed_s` already includes the GPU stage as latency. The added term prices GPU occupancy, so it is counted twice on purpose. `wall_s` is client-observed request wall-clock, including CPU prefill and decode.

### 2.3 Reward and cost tier

**`compute_reward`** is computed for every arm as landed:

- Base is the configured success, partial or failure reward, less 0.1 per failed gate and 0.15 per escalation, plus plan-review adjustment.
- Cost terms apply only when that reward is > 0.
- `elapsed = generation_ms/1000` if > 0, else `elapsed_seconds`; then `+ gpu_cost_weight × gpu_generation_ms/1000`.
- `penalty = cost_penalty_lambda × max(0, elapsed / (tokens_generated / baseline_tps[role]) − 1)`.
- The quality-gap, memory-tier, duration (off while `cost_lambda_duration = 0`) and other landed terms also apply. The result is clamped to [−1, 1].

To keep arms comparable, N and O rows pass `elapsed_seconds` = request wall-clock and omit `generation_ms`. `tokens_generated` for S counts only beneficiary tokens.

Reward is **reported, not a pass criterion**. It saturates, ignores cost on failures, and divides by each arm's own token count. The gate uses `Δq` and `R`.

**`cost_tier`:** for responses with `composite_stage == "scaffold_then_nothink"`, `tier_S = min(4, max(1, beneficiary_tier + 1))`. A passthrough keeps its tier and is not an S observation. Every S row must show this value. At beneficiary tier 4 the cap hides the residency charge, so report that case explicitly. The tier is a capacity label and is not folded into `R`.

**Episodic update:** `scaffold_reward` gives −1 if S is wrong; +1 if S is correct and cheaper; +0.5 if correct, not cheaper and baseline wrong; −0.5 if correct, not cheaper and baseline right. Gate rows are not fed to the live store.

### 2.4 Denominators

Per cell and arm, report `planned = correct + wrong + model_error + timeout + cap_hit + infra_invalid`, with exactly one status per row.

- `model_error` (including empty scaffold or beneficiary error), `timeout` and `cap_hit` score **incorrect** and stay in the denominator. This holds even if a capped answer parses as correct.
- Their cost is the time actually consumed, including GPU time. A timeout is charged at least the timeout. If GPU time is unobservable after a failed scaffold stage, charge the scaffold stage wall-clock.
- `infra_invalid` (host, server or telemetry fault, shown independently of the answer) is rerun once for all three arms. If still invalid, the whole pair is excluded and listed.
- A cell with more than 5% excluded pairs, or any difference between arms in the cause of exclusion that is not explained, is invalid.

### 2.5 Confidence intervals

Paired percentile bootstrap over questions within a cell, 10,000 resamples, fixed seed. Each resample keeps a question's arms together. Intervals are two-sided 95%, widened for the planned looks to 98.3% each (Bonferroni over 3 looks). All cells named in the manifest are reported. A seed-repeat of one question is not an extra independent pair; average repeats within the question.

### 2.6 Pass bars

| Cell | Pass requires all of |
|---|---|
| `eligible` | at least 60 valid pairs; `LCB(Δq_O) ≥ −0.02`; `LCB(Δq_N) > 0`; `UCB(R) < 1.0` |
| `saturated`, `nothink_works` | **zero** questions where N or O is correct and S is wrong; no new S error, timeout or cap hit |

Zero observed regressions on a finite sample does not prove a zero rate. Report the count and the upper 95% bound (about `3/n`). These cells are never made eligible, whatever their cost.

The 0.02 margin is tight for 60 pairs: a few discordant questions will fail the cell. That is intended to fail closed; the operator may amend n or the margin before the run, not after.

**Lever verdict:** PASS if at least one eligible cell passes, no negative control regresses and §0 is closed. Promotion covers only the passing `(task_class, difficulty_band, beneficiary, reasoner, injection mode)` tuples.

## 3. Stop and kill conditions

Looks happen at 20, 40 and 60 valid pairs per eligible cell. Thresholds are fixed now.

| Condition | When | Action |
|---|---|---|
| Stop on answer: all eligible bars met | at 40 or 60 | Cell passes; stop. No pass at 20. |
| Futility: `LCB(R) ≥ 1.0`, or `UCB(Δq_O) < −0.02`, or `UCB(Δq_N) ≤ 0` | any look | Cell fails; stop |
| Futility: point `R ≥ 1.0` and `Δq_N ≤ 0` | at 20 | Cell fails; stop |
| Cell still undecided | at 60 | `INCONCLUSIVE`; not promoted |
| Any negative-control regression (§2.6) | immediately | **Kill the run**; lever stays off |
| S `model_error + timeout + cap_hit` exceeds O's by more than 5 points, with at least 20 pairs | any look | Cell fails; stop |
| G3, G4 or G5 violation, wrong `cost_tier`, thinking output from the S beneficiary, or manifest drift | immediately | Run invalid; fix and rerun in full |

Negative controls run first and are interleaved afterwards, so harm shows early.

**Live `kill_condition`** (text for the registry row):

> Disable `scaffold_then_nothink_composite` if any paired shadow check on a saturated or nothink-works cell finds S wrong where N or O is right; or if over the last 40 paired shadow checks of a promoted cell the S−O accuracy delta is below −0.02 or the blended cost ratio is at least 1.0; or if any composite row lacks a positive `gpu_generation_ms`; or if the reasoner is unhealthy.

## 4. W4 promotion checklist

T4.2 adds a `scaffold_then_nothink` row to `orchestration/capability_registry.yaml` with `promotion_state: placeholder`, only after operator approval. This protocol does not add it.

The registry has no `active` state. Its states are `placeholder → candidate → promoted`; "active" here means `promoted`.

- [ ] Operator approved this protocol (§5) and the T4.2 row
- [ ] §0 gaps G1–G8 closed, with tests
- [ ] Gate run passes; evidence records `protocol: epyc.scaffold_deploy_gate.v1`, manifest hash and raw rows
- [ ] **W4-1** Applicator wired
- [ ] **W4-2** Range validated against this protocol (only passing tuples)
- [ ] **W4-3** `kill_condition` (§3) written in the row, with an enforcing monitor
- [ ] **W4-4** T5.2 shadow trial attested: user-visible answers stay on the incumbent, passing cells and negative controls are both sampled, and §2 bars and §3 kills hold
- [ ] The registry's evidence-plane Phase 1 gate is met
- [ ] Operator sign-off for the `promoted` flip

Rows must carry the fields in `replay_scaffold_eligibility.py`'s paired schema: `qid`, `task_class`, `nothink_correct`, `ownthink_tokens`, `ownthink_correct`, `nothink_wall_ms`, `ownthink_wall_ms`, `composite_correct`, `composite_wall_ms`, `gpu_generation_ms`, `status` (`infra_error` for §2.4 `infra_invalid`, so the replay skips it). This protocol adds `difficulty_band`, `seed`, per-arm status and `cost_tier`.

## 5. Operator approval block

Agents must not fill in this block. This draft touches no human-only file; `orchestration/instrument_eras.yaml` and `orchestration/autopilot_baseline.yaml` remain human-amendment-only. If the run or promotion changes the reward distribution or needs a new era, the operator ratifies that separately.

| Decision | Draft default | Operator choice |
|---|---|---|
| Protocol ID (G1) | `epyc.scaffold_deploy_gate.v1` | |
| Saturated bar | N ≥ 0.90 | |
| Quality margin / min pairs | 0.02 / 60 | |
| Cost bar | `UCB(R) < 1.0` | |
| `gpu_cost_weight` | 1.0 | |
| Reasoner for T0.2 (G8) | none named | |

```
Decision:            [ ] APPROVE   [ ] APPROVE WITH AMENDMENTS   [ ] REJECT
Amendments:
Operator:
Date:
Approved file sha256:
```
