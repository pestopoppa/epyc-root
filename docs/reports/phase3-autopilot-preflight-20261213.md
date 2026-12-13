# AutoPilot Phase 3 preflight audit (read-only), 2026-12-13

Sources: autopilot-program.md L52-71, holds.yaml, human_only_paths.yaml, start_authority_daemon.py (--dry-run, --preflight), preflight_audit.py, autopilot_state.json, journal shards. Nothing was modified or started.

## Verdict
**Autonomous launch is NOT unblocked.** Three independent gates block it:
1. `holds.yaml` `autopilot-loop-hold` (launch_only, since 2026-08-09). It lifts only on v11 promotion, anchored post-reboot baselines, and an operator relaunch authorization (W-11).
2. `autopilot_state.json` has `paused: true`, `pause_owner: operator`, with a pause token. An agent must not clear it.
3. `human_only_paths.yaml` lists `orchestration/instrument_eras.yaml` and `orchestration/autopilot_baseline.yaml` as human-only writes. Any era re-seat (ERA-RESEAT) or baseline apply needs an operator token.

The `rowprefix-v11-` hold (scope all-rows) also stays until the signed v11 promotion package exists. The two human_only_paths.yaml copies (views/epyc-root-main and epyc-root) were compared with `diff -q` and are identical.

## W-11..W-22 status
Statuses for W-14..W-22 are from the program doc plus the 2026-12-01 checkpoint #51 review (`AP-HOLD-RELEASE-REVIEW.json`). I did not re-verify them live, except where an evidence cell says so.

| Item | Status | Evidence |
|---|---|---|
| W-11 operator lifts HOLD | HUMAN_ONLY_GATE | The box is `[ ]`. `autopilot-loop-hold` is active. The lift needs a v11 promotion, post-reboot baselines and an operator authorization. |
| W-12 verify_llama_cpp / kernel_store / ggml_linkage | BLOCKED | Box `[ ]`. Checkpoint #51 lists it as BLOCKED_EXTERNAL. I did not run the verify scripts. |
| W-13 PaddleOCR-VL (PIP02) | PASS | Box `[x]`, ticked 2026-11-29 as a duplicate of PIP02-PADDLE-STACK-ENTRY. Checkpoint #51 still lists it as BLOCKED_EXTERNAL, so the two sources disagree. |
| W-14 registry/lineup final | NEEDS_CODE_FIX | The 2026-12-01 audit found 22 blocking gaps: 19 `llama.cpp/build/bin` literals and 3 unresolved lineup items (worker_fast, eval_batch_frontdoor, embedder extra_recipes). The registry patch is a stack-change source that needs an operator signature. |
| W-15 journal readers shard-aware | PASS | Checkpoint #51 PASS. `preflight_audit` reads shards via `journal_shards.py`. `restart_readiness_report` keeps its own chain-walker; the program says to re-check that choice at hold-lift. |
| W-16 SEQ gate and AP-55 plan | HUMAN_ONLY_GATE | Needs an operator decision. The daemon pins `SEQ_VERDICT=0`, `SEQ_P0_2_BRIDGE=1` and `AP55_PROMOTION_GATE=shadow`. Re-arming the SEQ gate is operator-only. |
| W-17 planner roster | HUMAN_ONLY_GATE | Needs an operator decision. The dry-run shows the sealed roster `codex2_no_claude_20260813.json` (sha a5896d4e…) with PRIMARY=codex and `ROSTER_POLICY_ACTIVE=1`. The daemon's own comment calls it temporary (Claude weekly tokens exhausted). |
| W-18 start only via daemon | PASS | Checkpoint #51 PASS. The daemon `--dry-run` works. `--preflight` returns `status: manual_attention`, meaning no live daemon is verified against current code. |
| W-19 belief ingest canary | HUMAN_ONLY_GATE | Needs an operator waiver under `vidya-belief-quarantine`. Without the waiver or the write-side captures, AP-DGM-* stay not_evaluable. |
| W-20 orchestrator reload / loop-safety | PASS | Checkpoint #51 PASS. |
| W-21 launcher flags | BLOCKED | The flags are not set anywhere in the launcher: the daemon dry-run payload has none of the W-21 env vars. `AUTOPILOT_SPEED_PHYSICAL_CEILING_TPS` has no value; it must come from the surface roofline (RTG-02). The holdout ID and DECLARED_AT must be declared before the first run. |
| W-22 stale tail row 1505 / trial counter | PASS | Live check. `trial_counter` is 1506. Row 1505 (journal shard `autopilot_journal_1.jsonl`, 507 rows) is `(killed)`, `deep_eval`, tier 0, `dominated`, dated 2026-08-09. `in_flight_trial` is null. The counter is consistent with row 1505, so it is just a dead stale row. |

## Live diagnostics
- `preflight_audit.py` passed 8 of 11 checks. The three failures:
  - Stack Change Gate: the `era_floor=E22-cpu-membw-ddr5-5600-20261129` check failed with `lineup_date=None`.
  - Web Search: 0 results.
  - Archive Authority: the state file was not found at `views/epyc-orchestrator-main/orchestration/autopilot_state.json`. The real state is under `/mnt/raid0/llm/epyc-orchestrator/orchestration/`. This is probably a path artifact of running from the view.
  - Also seen: `tokens_generated_estimate` was 0 in the seeding check, but this is not in the summary table.
- `restart_readiness_report.py` ran against the real state and journal. It exited without printing anything, so there is no restart-readiness verdict from it. This needs a rerun with `--json --strict` by someone who can read the exit code.
- State: `pareto_epoch_ts` is 2026-08-10 (instrument eras E16 v10). The `preflight_audit` gate reports `era_floor=E22-cpu-membw-ddr5-5600-20261129`, so the state sits on an older era than the floor. ERA-RESEAT is therefore needed, and it writes human-only `instrument_eras.yaml` / `autopilot_baseline.yaml`. `frontier_rerun_required` wants at least 16 completed current-era numeric trials (completed: 0).
- AP-29b: I only found the observe-only per-role token/elapsed capture (`role_cost_capture.py`, `hle_metrics.py` metric schema v2). I did **not** find a "lexicographic selection" implementation in `scripts/autopilot/*.py`, so I cannot confirm that part of the claim.
- AP-55: shadow mode is pinned in the daemon (`AUTOPILOT_AP55_PROMOTION_GATE=shadow`, `AP55_SEED_RERUN=0`). Flipping to enforce is pre-approved only after one shadow run plus `ap55_shadow_review.py --since <start>`.

## Env vars for a bounded 3-5 trial smoke
Set by the daemon itself (do not override):
`AUTOPILOT_AP55_PROMOTION_GATE=shadow`, `AUTOPILOT_AP55_SEED_RERUN=0`, `AUTOPILOT_SEQ_VERDICT=0`, `AUTOPILOT_SEQ_P0_2_BRIDGE=1`, `AUTOPILOT_AP3_ROLE_RESTART_ENABLE=scoped`, `AUTOPILOT_PLANNER_ROSTER_POLICY_ACTIVE=1`, the roster path and sha above, and the W6/tool-sentinel/stepping-stone flags.

W-21 flags to add at launch (all default-off; none are set today):
```
AUTOPILOT_SELECTOR_MENU_CAPTURE=1
AUTOPILOT_SELECTOR_HOLDOUT_ID=<declared id>
AUTOPILOT_SELECTOR_HOLDOUT_DECLARED_AT=<ISO ts, before first run>
AUTOPILOT_SELECTOR_PLANNER_PROPOSAL_MENU=1
AUTOPILOT_MUTATION_REQUIRE_SCREEN=1
AUTOPILOT_SPEED_PHYSICAL_CEILING_TPS=<RTG-02 roofline value; not guessed>
AUTOPILOT_PLANNER_NUMERIC_TELL=1
```
Launch form: `python scripts/autopilot/start_authority_daemon.py --max-trials 5`.

## Operator commands (not run)
There is no one-line command that lifts these, because they need operator actions I must not perform:
- Hold: remove the `autopilot-loop-hold` entry from `handoffs/active/holds.yaml` (operator edit, after v11 promotion).
- Pause: clear the operator pause on `autopilot_state.json` using the token `operator:c0dc4c0616344a348c63df041b3187d8`. I did not find the CLI for this and did not look further.
- v11 hold release: the signed `operator-ratify/rowprefix-v11-.json` package. That directory does not exist under `epyc-root`.
- Era/baseline: edit `instrument_eras.yaml` / `autopilot_baseline.yaml` with a granted operator token. After any edit to `human_only_paths.yaml`, repin the hash:
  `sha256sum coordination/session-bus/human_only_paths.yaml | awk '{print $1}' > coordination/session-bus/human_only_paths.sha256`
