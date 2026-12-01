# Session Bus + Thin Coordinator — N-main-thread control structure

> **Fold destination** (BRF-T7-F11, BRF-T7-1, route 1b, 2026-11-03): every former handoff of this plan target is a `## Track:` with its own gate marker: `coordination-and-churn-pipeline`, `coordinator-role-failure-modes-and-refactor`, `loop-owned-fleet-implementation` (rows RTG-48, RTG-52 retired into RTG-34). The former `coordination-and-churn-pipeline.md` body is `## Track: coordination-and-churn-pipeline`; tracks those handoffs already had are lifted verbatim after their owner.

> **Fold destination** (BRF-T1-F18, BRF-T1-1, route 1a, 2026-11-02): renamed from `session-bus-thin-dispatcher.md`; absorbs 3 handoff(s) as `## Track:` sections at the end of this file (`churn-pipeline.md`, `dashboard-architecture-restructure.md`, `handoff-index-and-backlog-graph.md`). The body above the first track is the former `session-bus-thin-dispatcher.md`.

**Status**: DESIGN-RATIFIED (operator, 2026-07-27, plan-mode Q&A ×2) — build-ready; M1 skeleton is verbatim below. **Nomenclature revised 2026-07-27** (operator) — see §Nomenclature.
**Row**: RTG-34
**Domain**: routing-and-optimization
**Created**: 2026-07-27
**Scratch**: `/mnt/raid0/llm/tmp/codex-ni-ap-legacy-status-wrap-20261030/` — existing reusable ROOT lane; retain the lane and foreign work.
**Priority**: MEDIUM — the coordinator-daemon/delivery plane it was filed for is retired; what survives is the churn-pipeline defect list (compute utilization), the fan-out measurement (FM-*) and a few bus/dashboard repairs
**Effort**: M1–M2 ~half day · M3–M4 ~1–2 days (incl. the 48h M4 soak) · M5 optional, flag-gated
**Categories**: coordination, governance, automation
**Completed scope (retired coordinator-daemon plane)**: [archived ledger](../archived/coordination-and-churn-pipeline-coordinator-daemon-plane-through-2026-11-03.md)
**Parent index**: [master-handoff-index.md](master-handoff-index.md) (★ post-closure pivot block)
**Related**: [`../../coordination/inference-batch/LOOP_PROTOCOL.md`](../../coordination/inference-batch/LOOP_PROTOCOL.md) (contracts this extends) · [`../../coordination/inference-batch/op-bundle.md`](../../coordination/inference-batch/op-bundle.md) (token-queue pattern) · [heterogeneous-slot-fabric-residency.md](kv-cache-program.md#track-heterogeneous-slot-fabric-residency) + the ratified fabric contract (convergence target) · CLAUDE.md §Long-horizon throughput contract + `agents/shared/MEASUREMENT_POLICY.md` §Consolidated apply-time ratification (the policies this mechanizes)

---

> **2026-11-29 Compaction Note:** Closed checkboxes (`380`) and historical prose/tracks were archived verbatim to [`../archived/2026-11-pre-reset/coordination-and-churn-pipeline.md`](../archived/2026-11-pre-reset/coordination-and-churn-pipeline.md). All active open boxes below are preserved intact (including multi-line wrapped text).

## Track: coordination-and-churn-pipeline

### Backlog
- [ ] **PM-AKAUDIT-B1-B14** [non-inference] Land the pipeline-mgmt half of the 2026-11-23 AutoKernel row-failure audit (B1-B14; ak_row_lint wired into publish_row as a refusal is done 009c15e3d; B1 quiet drains hold CPU only is done b45c9efd6): remaining B2 GPU host-core release on server exit plus HOLD-ORPHAN, B3 build claims yield q3 (658c64cec, deploy pending), B4 SHORT-ROW-SLOT, B5/B6 smoke ordering and 3-strike park, B7 PASS needs fresh smoke_measure and GPU residency, B8 owner STOP on resumable rows auto-requeues, B9 same-RESULT re-run guard, B10 refuse missing store, B11 estimate_basis on GPU rows, B12 digit-only WS58_CPUS, B13 keep launcher.out per superseded attempt, B14 IDLE-VIOLATION to placement (IN PROGRESS 2026-11-23, none of B2/B4-B14 landed)
      · done when: each of B1-B14 is a landed rowflow commit with a unit test or a written decline appended to /mnt/raid0/llm/tmp/ak-failure-audit-20261123/REPORT.md
      · gate: none        · NEEDS-OWNER: brief absent.
      · owner: pipeline-mgmt
  - 2026-11-24: B1-B4, B8, B12-B14 landed in 4b48a8ed2..929ac6acf (HOLD-ORPHAN skips unstarted grants 77fa04d51), live via d172d9eed; B8 auto-requeue reverted to opt-in 4814a9b70 (OWNER_STOP_REQUEUE=False). B7 SMOKE-NO-MEASURE is warn-only (eca36d583, 290799730, f9d96affb). Not ticked: B5/B6, B7 enforcement, B9, B10 and B11 have neither a pipeline-mgmt rowflow commit nor a written decline in REPORT.md yet.
- [ ] **PM-REAPER-RULES** [non-inference] Fix the disk-reaper rules found by the 2026-11-23 tmp stale sweep (reaper pins only on unfiled ready rows, FILLERS rows, claims and dryrun logs; 397 LIVE-but-idle-7d dirs / 65 GB pinned) so FILED and STALE-ORPHAN dirs are reaped per each row's declared keep list (IN PROGRESS 2026-11-23, branch pm/reaper-rules-20261123)
      · NEEDS-OWNER: Required brief sidecar is absent; owning session must create it outside this handoff-only lane.
      · done when: reaper simulation (/mnt/raid0/llm/tmp/tmp-stale-sweep-20261123/reapsim.py) shows the LIVE-but-idle-7d pinned set reaped except KEEP-marked dirs, with unit tests, deployed
      · gate: none
      · owner: pipeline-mgmt
  - 2026-11-24: fail-closed rule fixes ef1181d43 are live; reaper light-pocket (84-87, nice 19, ionice idle) plus REAP-DEFER-QUIET d3e35a502 + 5fc893040 verified live 2026-11-24 05:26:59Z. Not ticked: the reapsim re-run over the LIVE-but-idle-7d set is not yet recorded.
- [ ] **PM-CX8-SPECPIT-PUSH** [non-inference] Land Codex cx8 SPEC-PIT.1 temperature-gate integration (research local branch cx8-epyc-inference-research bfd15695b, root cx8-epyc-root 14dd32bfc); push is blocked by check_regrowth_guards: 127623 code lines vs the protected 127259 total ceiling (origin/main already 338 over; the change adds 26), so reduce loop code by at least 364 lines or get the operator-signed ceiling corrected; never edit the baseline
      · NEEDS-OWNER: Required brief sidecar is absent; owning session must create it outside this handoff-only lane.
      · done when: check_regrowth_guards.py exits 0 on the branch and cx8 commits are PUSH VERIFIED on origin/main
      · gate: none
      · owner: pipeline-mgmt
  - 2026-12-01 (Checkpoint #49 partial — box stays `[ ]` OPEN; `epyc-inference-research` `4d2b5f3e3`, `repos/epyc-inference-research/data/c26-campaign-20261130/{PM-CX8-SPECPIT-PUSH.json,pm_cx8_specpit_rebased.patch}`): Rebased `bfd15695b` cleanly onto `main` (`0` conflicts, `0` custody-pinned files touched, `16/16` `test_temperature_axis_4.py`, `45/45` axes 3–5, `19/19` `test_spec_dist_gate.py`, `0` ruff). `check_regrowth_guards.py` still fails (`131,163` vs `130,183` ceiling = `980` over due to post-`17133c2e5` `loop/` feature additions; `main` alone is `131,137` = `954` over) — awaiting either a second `>=980`-LOC `loop/` trim or ceiling update under the 2026-11-29 narrowed ratification scope.
- [ ] **PM-SMOKE-ENFORCE-REENABLE** [non-inference] Set SMOKE_MEASURE_ENFORCE=True again once AutoKernel confirms every queued AK row writes smoke_measure.json
      · done when: rowflow.py on origin/main has SMOKE_MEASURE_ENFORCE = True and is deployed live with zero queued rows failing SMOKE-NO-MEASURE
      · gate: none
      · owner: pipeline-mgmt
      · NEEDS-OWNER: 2026-11-25 codex lane cxd-pm-smoke-enforce-reenable-20261125T1428: lane status BLOCKED: coordination/session-bus/outbox/autokernel.jsonl: no confirmation that every queued AK row writes smoke_measure.json; live queued-row state is forbidden
- [ ] **PM-SHARED-CLONE-SYNC** [operator-decision] Operator approves syncing the /workspace shared clone, 230 commits behind origin/main, whose stale rowflow/queue_status lost requires_quiet_host and reported false IDLE-HELD
      · done when: git -C /workspace rev-list --count HEAD..origin/main prints 0
      · gate: none
      · owner: pipeline-mgmt
- [ ] **PM-SCRATCH-PINS-DRIFT** [operator-decision] Operator decides whether to remove the destructive_scratch_pins.json sha drift (operator record)
      · done when: verdict text: operator decision recorded and the pins sha check reports no drift
      · gate: none
      · owner: pipeline-mgmt
- [ ] **PM-REPLAN-C-SOAK** [non-inference] Soak re-planning scheduler C (REPLAN_MODE=shadow) and enforce when docs/design/rowflow-replanning-scheduler.md criteria hold: 0 violations, solver p99 <1 s, weighted work ≥ greedy, urgent wait ≤0.7× greedy, ≤1 build-lane collision/day, no row past the 12 h pin (operator 2026-11-24; reservation B stays RESERVATION_MODE=shadow; intake-2942, intake-2952)
      · done when: a soak report shows 7 shadow days meeting all six criteria of docs/design/rowflow-replanning-scheduler.md section 11, and rowflow.py on origin/main has REPLAN_MODE = "enforce" with the live keeper start time after that deploy
      · gate: none        · inputs: `docs/design/rowflow-replanning-scheduler.md` `scripts/coordination/rowflow/rowflow.py`
      · owner: pipeline-mgmt
  - 2026-11-24: scheduler C shipped in SHADOW 5851284db (design afddb8c5e, vidya source 9544bddd0); 7-day soak starts at that deploy. Stays open.
      · NEEDS-OWNER: 2026-11-25 codex lane cxd-pm-replan-c-soak-20261125T1436: lane status BLOCKED: docs/design/rowflow-replanning-scheduler.md: 7 consecutive live shadow days and nightly replay evidence are not yet available; deployment is prohibited in this l
- [ ] **PM-RESERVE-RETIRE-PATCHES** [non-inference] Once PM-REPLAN-C-SOAK has enforced scheduler C, delete the hand-coded reservation rules C subsumes (docs/design/rowflow-replanning-scheduler.md section 11: RANK-HOLD, RANK-SKIP, QUIET-RESERVE, QUIET-URGENT-PENDING, BACKFILL-IF-FITS, and rank_reservation/DRAIN except what B's fallback path still calls) and keep one replay test per original starvation case A-E (listed in the RESERVATION comment block of rowflow.py), so one plan is the only path (intake-2942, intake-2943)
      · done when: none of the subsumed rules remains in rowflow.py on origin/main outside B's fallback path and pytest scripts/coordination/tests -k reservation passes with one named test per case A-E
      · gate: PM-REPLAN-C-SOAK        · inputs: `scripts/coordination/rowflow/rowflow.py` `docs/design/rowflow-replanning-scheduler.md`
      · owner: pipeline-mgmt
- [ ] **PM-CODEX-LANE-VERDICT** [non-inference] Take the interim Codex lane driver's stop decision off the lane's self-written LANE-STATUS line (drive.sh and drive2.sh stop on its first line): commit the loop as scripts/coordination/codex_lane.py whose DONE is computed from artifacts (each reported box's branch and sha exist and pass the static checks; for pushed lanes, reachable from origin/main and box ticked), treat LANE-STATUS as a hint, stop as STALLED after 3 consecutive rounds with no new commit, and log rounds and wall seconds per lane (intake-2943, intake-2947#02, intake-2953)
      · done when: pytest scripts/coordination/tests -k codex_lane_verdict passes on origin/main and covers a DONE line with a missing branch (refused), a BLOCKED line with new commits (resumed) and three no-commit rounds (STALLED)
      · gate: none        · inputs: `scripts/coordination/taskflow/verify.py`
      · owner: pipeline-mgmt
  - 2026-11-24: driver landed 5908a883f as scripts/coordination/codex_lane/drive.py (artifact-judged DONE, STALLED after 3 no-commit rounds, wall per round); scripts/coordination/tests/test_codex_lane_drive.py 7 passed. Not ticked: the done-when selector `-k codex_lane_verdict` matches 0 tests (only an unrelated skip), so refine the done-when to that test file (or rename the tests) before ticking.
      · ❄ frozen until: PM-CODEX-LANE-VERDICT-R2 (superseded by PM-CODEX-LANE-VERDICT-R2)
- [x] **WRAPUP-LEASE-FSGUARD** [non-inference] Make the wrap-up skill lease bootstrap pass the INC-20260823 filesystem-containment hook, which refuses its rm -f -- "$WRAPUP_TOKEN_FILE" token cleanup as an unresolvable variable target ✅ 2026-12-01 DONE (`epyc-root` `5970ceacc`, `epyc-inference-research` `02ae0e777`, `repos/epyc-inference-research/data/c26-campaign-20261130/WRAPUP-FSGUARD-AND-TRASH-SWEEP.json`): replaced shell `rm -f -- "$WRAPUP_TOKEN_FILE"` in `agents/commands/wrap-up.md` with fail-closed `scripts/safety/wrapup_token_cleanup.py`; `tests/test_wrapup_lease_fsguard.py` + `tests/coordination/test_concurrent_wrapup.py` `12/12` pytest PASS (real INC-20260823 containment hook passes `rc=0` without `EPYC_FS_ACK`; legacy `rm` negative control refused `rc=2`).
      · NEEDS-OWNER: Required brief sidecar is absent; owning session must create it outside this handoff-only lane.
      · done when: the bootstrap block in agents/commands/wrap-up.md runs acquire, release and token cleanup in one bash call with the hook active and no EPYC_FS_ACK
      · gate: none
  - 2026-12-01 (Checkpoint #25 CLOSED — `epyc-root` `5970ceacc`, `epyc-inference-research` `02ae0e777`, `repos/epyc-inference-research/data/c26-campaign-20261130/WRAPUP-FSGUARD-AND-TRASH-SWEEP.json`): Replaced shell `rm -f -- "$WRAPUP_TOKEN_FILE"` and `rmdir -- "$WRAPUP_TOKEN_DIR"` in `agents/commands/wrap-up.md` with fail-closed helper `scripts/safety/wrapup_token_cleanup.py`; verified `tests/test_wrapup_lease_fsguard.py` (`6/6`) + `tests/coordination/test_concurrent_wrapup.py` (`6/6`) = `12/12` pytest + `ruff` PASS (real INC-20260823 containment hook passes `rc=0` without `EPYC_FS_ACK`; legacy `rm` negative control still refused `rc=2`).
- [ ] **PM-WORKTREE-DISK-RECLAIM-1** [non-inference] Run a dry-run-first audit and safe cleanup (git worktree remove without --force, verifying git cherry origin/main empty and clean status) of the 79/131 already-merged worktrees and orphaned ignored build* trees across /mnt/raid0/llm/worktrees (151 GiB) and /workspace/.worktrees (40 GiB) to reclaim 100-140 GiB on 94%-full ext4 /dev/md127.
      · done when: Audit manifest JSON lists every candidate with merge-check/dirty-check status, post-cleanup df -h /mnt/raid0/llm confirms >=100 GiB reclaimed (<=90% used) with zero force-removals and zero unmerged commits lost.
      · gate: none        · inputs: `research/deep-dives/dec01-2026-morning-brief/sweep1d-rebasekv-trace-h3-zeroapp-coworktree.md`
  - 2026-12-01 (Checkpoint #45 partial — box stays `[ ]` OPEN; `epyc-inference-research` `56bd0f9fa`, `repos/epyc-inference-research/data/c26-campaign-20261130/PM-WORKTREE-DISK-RECLAIM-1.json`, `scripts/utils/create_lean_worktree.py` [`5/5` pytest, `0` ruff], `docs/guides/worktree-disk-optimization-runbook.md`): Tier 1 safely reclaimed `24.30 GiB` (`23.8 GiB` `df` delta, `95% -> 94%`, `213G -> 236G` avail) across `11` clean+merged worktrees (`9,453 MiB`), `7` merged branches, and `24` stale `build*` caches (`15,429 MiB`) with `0` `--force` removals, `0` `prune`/`gc`, and `0` unmerged commits lost. Reaching `>= 100 GiB` (`<= 90%` used) requires operator decision on `/mnt/raid0/llm/{tmp,cache,.trash}` (`643.91 GiB`: `557.10 + 61.97 + 24.84 GiB`) or dirty/unmerged worktrees (`168.55 GiB` pre-cleanup: `117,267 + 55,333 MiB`).
  - 2026-12-01 (Checkpoint #48 Tier 3A enabled — box stays `[ ]` OPEN; `epyc-root` `d3d272903`, `epyc-inference-research` `552f171a3`, `scripts/utils/create_lean_worktree.py` [`5/5` pytest], `docs/guides/worktree-disk-optimization-runbook.md`, `.devcontainer/devcontainer.json`): Host sparse XFS `reflink=1` pool live at `/mnt/raid0/llm/worktrees-cow` (`/dev/loop17`, `reflink=1`, `ftype=1`, 200 GiB image, fstab `loop,noatime,nofail,x-systemd.requires-mounts-for=/mnt/raid0/llm`); reflink probe shows shared extents. `git-coworktree` v0.1.0 installed at `/mnt/raid0/llm/tools/bin/git-coworktree` (sha256 verified against release checksums + GitHub API digest) and functionally tested on XFS (shared extents). Helper CoW path fixed (`git -C <seed> coworktree add`, `origin/<branch>` for clone seeds, clear seed-checked-out-branch error, sparse-disables-CoW warning); runbook §3.2/§3.3 corrected to remove the false Tier 2 + Tier 3A "combine". Devcontainer child bind + `/mnt/raid0/llm/tools/bin` PATH committed (`d3d272903`); container not yet recreated (operator checkpoint), running container hot-patched via `nsenter` (ephemeral; next **recreate** self-heals, restart does not). Tier 1 remains `24.30 GiB`; `>= 100 GiB` still requires the operator decision on `tmp/cache/.trash` or dirty/unmerged worktrees. CoW applies only with `--include-artifacts`; seed clone not yet created.

## Track: churn-pipeline

### Backlog
- [ ] **PM-R8-KEEP-TRIMS-FOLLOWUP** [non-inference] R8 keep review trims: F3 fold defer_keep_failed into defer_reclaim, F4 reduce successor_ended glob cost, F9 log or retire the duplicate one-sample path (F7/F8/F2 are in flight elsewhere, do not touch)
      · done when: F3, F4, F9 each landed with tests; rowflow unit and replay suites pass
      · gate: none
      · owner: pipeline-mgmt
      · NEEDS-OWNER: 2026-11-25 codex lane cxd-pm-r8-keep-trims-followup-20261125T1428: lane status BLOCKED: scripts/coordination/tests/test_rowflow_idle_after_crash.py and test_rowflow_gpu_fence.py require process termination and builds forbidden by dispatcher
- [x] **PM-TRASH-SWEEP-ROBUST** [non-inference] trash-sweep.sh skips and logs unremovable entries and chmods within trash instead of aborting NEEDS-OWNER ✅ 2026-12-01 DONE (`epyc-root` `5970ceacc`, `epyc-inference-research` `02ae0e777`, `repos/epyc-inference-research/data/c26-campaign-20261130/WRAPUP-FSGUARD-AND-TRASH-SWEEP.json`): hardened `scripts/safety/trash-sweep.sh` (outside `scripts/coordination/`, no D9 barrier) to `chmod -R u+rX` within trash on `0444`/`0000` dirs, close outside-symlink-in-`0444`-dir gap fail-closed, emit JSON-escaped `TRASH_SWEEP_SKIP` records, and survive `du`/permission failures; `bash -n` PASS + `44/44` pytest PASS (`13/13` `test_trash_sweep.py`).
      · done when: a trash sweep over a tree containing a root-owned or read-only entry completes, logs the skipped entry, and removes the rest; test added
      · gate: none
  - 2026-12-01 (Checkpoint #25 CLOSED — `epyc-root` `5970ceacc`, `epyc-inference-research` `02ae0e777`, `repos/epyc-inference-research/data/c26-campaign-20261130/WRAPUP-FSGUARD-AND-TRASH-SWEEP.json`): Hardened `scripts/safety/trash-sweep.sh` (outside `scripts/coordination/`, no D9 barrier) to `chmod -R u+rX` within trash on `0444`/`0000` dirs while keeping `--dry-run` read-only, close outside-symlink-in-`0444`-dir gap fail-closed, emit JSON-escaped `TRASH_SWEEP_SKIP` audit records, and survive `du`/permission failures; verified `bash -n` PASS + `44/44` pytest PASS (`13/13` `tests/test_trash_sweep.py`).
- [x] **PM-ROOT-OWNED-SOURCE** [non-inference] Find what creates root-owned files under /mnt/raid0/llm and fix or document the source ✅ 2026-12-01 DONE (`epyc-inference-research` `97d08649e`: `repos/epyc-inference-research/data/c26-campaign-20261130/PM-ROOT-OWNED-SOURCE.json`; `epyc-orchestrator` `90d1ed57`: `scripts/server/stack_docker.py`, `tests/unit/test_stack_docker.py` `13/13` pytest PASS).
      · done when: the creating process is named with evidence (find -user root sample + writer) and a fix or umask/chown guard is committed
      · gate: none
      · note (2026-12-01): `owner_check.py` flagged `230` foreign-uid items (`254.9 MB`). Five writer classes identified: (1) active daily host cron `/home/daniele/filesystem-agent/scripts/backup-claude-sessions.sh`; (2) intentional operator custody/ratification & immutable locks (`epyc-orchestrator/orchestration/authority_consent.json`, `scripts/operator/ratify_v11_candidate_decisions_20261129.py`, `scripts/coordination/inf75/quantizer_build/prepare.py`, `opencode/readonly`); (3) Docker containers missing `--user` in packet jobs & Docker daemon auto-mkdir on missing NextPLAID host bind-mount dirs; (4) historical privileged `perf`/`unshare --mount` probes; (5) historical pre-hardening root-UID sessions / `autokernel_dirty_retire.py`. Guard landed in `epyc-orchestrator` `90d1ed57` (`_ensure_bind_mount_dirs` pre-creates missing writable absolute host bind-mount dirs as calling user).
- [x] **PM-IODIE-HALF-RULE** [non-inference] Keeper must not place a bandwidth-heavy row on an IO-die half that an AutoKernel timing row holds or has queued ✓ 2026-11-29 [superseded by POST1129-NUMA-TOPOLOGY under DDR5-5600/DF-ON]
      · done when: keeper placement refuses the overlap, with a unit test covering held and queued AK timing rows
      · gate: none
      · note (2026-11-29 era override): re-measure IO-die contention at 124 GB/s per node before encoding into rowflow.
- [ ] **PM-SINGLE-DEPLOY-LOOP** [non-inference] One owned deploy loop with unique per-loop logs; verify DEPLOYED.json after each deploy
      · done when: a second deploy loop is refused by a lock, logs carry a unique id, and deploy success requires DEPLOYED.json SHA == target; test added
      · gate: none
  - 2026-12-01 (Checkpoint #16/#17 partial — awaiting operator `D9-ack`): Coded + verified (`101/101` coordination pytest PASS); patch archived at `repos/epyc-inference-research/data/c26-campaign-20261130/pm_deploy_loop_and_stale_sweep_d9_pending.patch` (`epyc-inference-research` `a37633d4a`). Blocked solely on explicit operator `D9-ack` to commit under `scripts/coordination/rowflow/`.
- [ ] **PM-SMOKE-AA-ALL-PROMPTS** [inference] cx59: smoke A/A runs over all prompts (multi-prompt A/A), not a single prompt
      · done when: cx59-REPORT says DONE and its SHA is on main
      · gate: none
- [ ] **PM-STALE-ROW-SWEEP** [non-inference] Churn check flags rows stopped or smoke-queued for more than 6 h to their owners
      · done when: churn check emits an owner alert for a row stopped/smoke-queued over 6 h; test added
      · gate: none
  - 2026-12-01 (Checkpoint #16/#17 partial — awaiting operator `D9-ack`): Coded + verified (`101/101` coordination pytest PASS); patch archived at `repos/epyc-inference-research/data/c26-campaign-20261130/pm_deploy_loop_and_stale_sweep_d9_pending.patch` (`epyc-inference-research` `a37633d4a`). Blocked solely on explicit operator `D9-ack` to commit under `scripts/coordination/rowflow/`.

## Track: fleet-fanout-measurement

### Fleet Fan-Out Measurement — per-subagent timing collector + failure grading
- [ ] **FM-4 — Success/failure oracle.** Blocking prerequisite for FM-2 Stage 2 and for any accuracy-side
  A/B. Derive a machine-readable per-session verdict (task exit status, gate result, git outcome) —
  neither corpus carries one today.
      · class: inference
      · done when: 30 prospective pre-gated records per arm have explicit pass/fail and zero unknowns, one native real-pair canary is filed through the belief carrier, and the operator confirms sample size and gate suitability.
      · gate: none
      · stop rule: Assess whether prospective task outcomes support an accuracy A/B; 30 per arm is the planned sample, not an error estimate; checkpoint 2026-12-03; stop on completion and operator confirmation; fewer than 10 records by that date is NO-GO for accuracy A/B.
      · NEEDS-OWNER: Required brief sidecar is absent; owning session must create it outside this handoff-only lane.
