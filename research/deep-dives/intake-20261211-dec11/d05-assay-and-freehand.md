# d05 — ASSAY (paper + repo) and Freehand re-encounter

- lane_head: c887004f4e4e6382a29effad82190f434dd7ee1f
- date: 2026-12-11
- sources: intake-3882 (arXiv:2612.17171v1, FULL), intake-3883 (github.com/ymeng3/assay @ 40679631, FULL), intake-3348 (re-encounter, index entry only)
- pins: epyc-orchestrator @ 963f0f3c; epyc-inference-research @ 6c4dc27f8 (one receipt .md)

## Bottom line
- ASSAY's useful idea: test a harness edit by on/off continuations from the state where it first fires, on unseen tasks, with sequential stopping.
- Its admission rule is a loose Bayesian threshold. The paper's own audit admits 6 of 11 no-effect edits.
- The repo has no code, only a README.

## Claim verification — intake-3882
| # | Claim | Verdict | Evidence & locator |
|---|---|---|---|
|0| Prefix tree locates where pass/fail runs part | CONFIRMED (method) | §3.2: node = action + first 200 chars of observation; Beta(1+w,1+l); priority g²/(h+0.25)+0.5σ |
|1| Paired counterfactual runs from the same state | CONFIRMED | §3.3: replay prefix to first activation; local test ≤20 states × 2 pairs |
|2| Held-out sequential test with an exact test and alpha/beta | PARTIAL / alpha-beta NOT-FOUND | §3.4, A.4: P_adm = Pr[Bin(n10+n01+1,½) ≤ n10], a closed-form Dirichlet posterior, McNemar-like but not McNemar's exact test. Admit: P≥0.9, mean>0, n≥4. No alpha/beta; "does not control a frequentist error rate" |
|3| Stopping and sample size | CONFIRMED | Batches of 5, plan 20, stop at predictive agreement ≥0.99 (2,000 simulations), extend to 120 while undecided and mean ≥0.10. No power or sample-complexity analysis |
|4| Best in 8/8 settings with Qwen3.8-27B and DeepSeek V4.1-Flash | CONFIRMED among evolution methods | Table 1. AppWorld Flash is only +1.0 over the hand-written reference (83.1 vs 82.1). One search run per cell; test run twice, no intervals |
|5| +5.6 points average over strongest baseline | PARTIAL | Table 1 margins 8.5, 5.1, 4.0, 3.1, 10.4, 5.1, 4.8, 4.8 average 5.72 (my recompute), not 5.6. Best-of-N gap recomputes to 10.85, paper says 10.7. Direction holds |
|6| Cheaper than full reruns | CONFIRMED, narrow | §4.4: 35–52% fewer executor tokens per on/off pair; pair variance 0.07–0.54 of whole-trajectory. Fewer rollouts than every baseline in 7/8 (Table 3; exception SW 27B). Total tokens are not always lowest (Table 6, GAIA2 Flash: Assay 913.9M vs Best-of-N 856.7M) |
|7| Held-out gate is more sensitive than before/after scoring | CONFIRMED with cost | §4.3: 27/31 helpful admitted vs 12; also 6/11 no-effect admitted. The comparator's false admits are not reported |
|8| Ablations isolate each stage | PARTIAL | Table 2: Qwen3.8-27B, 2 benchmarks, variants run one round. The reference row equals the Table 1 full-run values (60.0, 89.2); the paper does not say it is one-round, so deltas may be confounded with round count |

### Gate behaviour under the null (my simulation, not in the paper)
Re-implementation of A.4 gate: 2,000 trials per row, seed 5, 200 predictive draws (paper: 2,000), unlimited held-out states.

| P(rescue) | P(regression) | admit rate | mean states |
|---|---|---|---|
|0.05|0.05|4.8%|15.7|
|0.10|0.10|8.9%|16.0|
|0.20|0.20|13.6%|16.0|
|0.20|0.10|41.9%|19.3|
|0.30|0.10|70.6%|20.1|

So the null admit rate grows with flip rate, and a true +10-point edit is admitted under half the time. The paper puts unchanged-harness flips at 18–29%.

## Claim verification — intake-3883
| # | Claim | Verdict | Evidence |
|---|---|---|---|
|0| Repo hosts ASSAY code | OVERTURNED | `git ls-files` at 40679631 lists only README.md; README says code "is being prepared" |
|1| License, dependencies, offline use on recorded trajectories | NOT-FOUND | No LICENSE, no manifest, no code. Nothing can run offline |

The paper's offline screen (trigger replay over logs, no model calls) is described well enough to reimplement. Estimating an effect still needs live continuations.

## Re-encounter — intake-3348 (Freehand)
- Re-surfaced 2026-12-11 at operator request (@vinrambone), per the dispatch brief. No new source was read; verdict `worth_investigating` unchanged.
- The index entry's `reported_results` is broken: a string exploded into one list item per character.
- `UFH-FREEHAND-METER-AND-TIMEOUT-1` is checked off (`handoffs/active/harness-program.md:50`).
- The quarantined inline bash-only claim is not used here.

## Hardware principles
No kernel, quantisation or layout content; no MI210 (gfx90a) or Zen 5 NPS4 port. The serving angle: replayed prefixes are shared between both arms, so prompt-cache reuse could cut prefill on llama.cpp. Not measured here.

## Local EPYC grounding
### Admission gate (`scripts/autopilot/skill_efficacy_paired_ab.py` @ 963f0f3)
- L291-315: historical and cluster-adjacent partitions fail if delta < -tau; target needs a positive gain ≥ `min_target_delta`.
- L316-455: `evaluate_partitioned_regression_gate`; confirmation rerun, A/A floor widens tau, tau sweep.
- L1610-1625: the only caller `git grep` found in `src` and `scripts` is this file's offline preflight on supplied rows.
- Module header: the paired A/B runner uses exact McNemar over whole runs on identical questions.

| | local gate | ASSAY |
|---|---|---|
|unit|whole run per item|continuation from first activation|
|items|target/historical/adjacent partitions|held-out states where the trigger fires|
|rule|delta thresholds + confirmation|Dirichlet posterior ≥0.9|
|stopping|fixed set|sequential with predictive futility|

Take the activation filter and the futility stop. Do not take the 0.9 threshold. State replay for filesystem-changing tasks was not assessed; ASSAY lists unrestorable environments as a limitation.

### Qwen4-35B-A3B tool surface (REPL, @ 963f0f3)
- `src/repl_environment/environment.py:478-600`: the model writes Python; builtins include `peek`, `read_file`, `grep`, `list_dir`, `run_shell`, `run_python_code`, `file_write_safe`, plus `TOOL`/`CALL`.
- `src/repl_environment/external_access.py:176-290`: `run_shell` is an allowlist (no bash/sh/python; git read subcommands only), with exec forms refused. It is not a general bash tool.
- `orchestration/model_registry.yaml:8288-8294`: `worker_general` allows file+data and forbids `write_file`. `:7884-7889`: `frontdoor` allows web+file+data.
- `edit_file` appears in policy name sets (`src/tool_policy.py:36-45`); I found no REPL builtin or `tool_registry.yaml` implementation of it. `write_file` is registered (`tool_registry.yaml:680`).
- So "bash-only vs read/write/edit" does not match our surface: it is already code-as-action with no edit tool.

### HARNESS-QWEN4-PROPERTY-ARMS-1 (`handoffs/active/harness-program.md:390`)
Done 2026-12-11. The receipt (`data/s3-phase2-20261211/HARNESS-QWEN4-PROPERTY-ARMS-1.md` @ 6c4dc27f8) reports default vs four-tool set at 100.0% / 100.0% resolved, 20 paired runs, via opencode. That is at ceiling, so it cannot separate the arms on resolve rate; it did not test our REPL or a bash-only arm. Tool membership of `minimal4` was not read.

## Derived-actionables ledger
| id | posture | owner | action / reason |
|---|---|---|---|
|D05-A1|actionable|handoffs/active/eval-tower-program.md|Add activation-conditioned scoring to the EVL-14 gate: record whether the artifact fired per item; report paired deltas on fired items beside the whole-partition delta|
|D05-A2|actionable|handoffs/active/eval-tower-program.md|Add a predeclared futility stop to paired A/B runs; calibrate its error rates by null simulation first|
|D05-A3|decline|eval-tower-program.md|Adopting P_adm≥0.9: loose under the null and in the paper's own audit|
|D05-A4|monitor|eval-tower-program.md|Prefix-replay branching: needs restorable state; revisit if code is released|
|D05-A5|monitor|research intake|Watch ymeng3/assay for code and a license|
|D05-A6|actionable|research intake (index owner)|Repair intake-3348 `reported_results`|
|D05-A7|decline|harness-program.md|New bash-only arm from this dive: no verified evidence here supports one|

## Dive-surfaced sources (from the paper's reference list; not found in the index by ID)
| source | would settle | bearing | rec |
|---|---|---|---|
|arXiv:2609.24972 (RRSI)|noise-floor admission versus our A/A floor|intake-3882|ingest-and-dive|
|arXiv:2610.28815 (scale racing)|racing as an alternative stopping rule|intake-3882|ingest-and-dive|
|arXiv:2602.07150 (randomness in agentic evals)|flip-rate priors for gate sizing|intake-3882|ingest-and-dive|
|arXiv:2610.02616 (VERSE)|replay-perturbation verification|intake-3882|decline: overlaps ASSAY; revisit with A4|

Artifact audit: clean
