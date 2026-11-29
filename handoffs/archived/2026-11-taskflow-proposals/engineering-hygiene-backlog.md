# Archived unaccepted taskflow proposals from engineering-hygiene-backlog.md (2026-11-29)

- [ ] **WEB-3 — refresh evidence when measured:** if a frozen-kernel Flash-Next UD-IQ4_XS CPU np × context throughput sweep is produced, replace the card's unmeasured grid with its source-backed cells. The September 24 sweep was explicitly skipped by the operator; this task does not authorize running it.
      · class: inference
      · section: Next actions
  - [ ] **WEB-3.p1** [inference] refresh evidence when measured: if a frozen-kernel Flash-Next UD-IQ4_XS CPU np × context throughput sweep is produced, replace the card's unmeasured grid with its source-backed cells.… NEEDS-OWNER
        · done when: Verdict line is either 'WEB-3 PASS: grid cells replaced, each cited to the sweep source' or 'WEB-3 NO-OP: no frozen-kernel sweep artifact found; card unchanged; no sweep run'.
        · stop rule: Question: does a frozen-kernel Flash-Next UD-IQ4_XS CPU np x context sweep exist? Effect: replace grid cells only with source-backed sweep values. Error: missing or unsourced sweep. Checkpoint: one lookup. Stop on answer: no sweep means sto
        · proposed-by: taskflow 2026-11-20T11:13Z        · parent: WEB-3

- [ ] **BK-OBSERVE — confirm the next two 04:00 backups (11-10, 11-11) and the first 04:45 loop-state cron run with `/home/daniele/filesystem-agent/scripts/backup-health-check.sh`.** Owner: host owner. [no-belief: tooling-repair]
      · section: Tasks
  - [ ] **BK-OBSERVE.p1** [non-inference] confirm the next two 04:00 backups (11-10, 11-11) and the first 04:45 loop-state cron run with `/home/daniele/filesystem-agent/scripts/backup-health-check.sh`. Owner: host owner. [no-belief… NEEDS-OWNER
        · done when: backup-health-check.sh output recorded with a PASS or FAIL verdict for the 11-10 04:00 backup, the 11-11 04:00 backup, and the first 04:45 loop-state cron run.
        · stop rule: Question: did the 11-10 and 11-11 04:00 backups and the first 04:45 loop-state cron run pass backup-health-check.sh? Error: script exits nonzero or reports a missing or failed run. Checkpoints: after each of the three runs. Stop when all th
        · proposed-by: taskflow 2026-11-20T11:13Z        · parent: BK-OBSERVE

- [ ] **SCRATCH-LEASE-P3 — retire the old reapers once leases cover all scratch roots.**
  - *(workspace-f2 2026-11-09.)* No reaper can retire yet: leases only bound a KEEP veto, cover only top-level tmp/, and kernel_store_gc, worktree_salvage and reclaim_row ignore them. Coverage pinned in tests/test_scratch_lease_coverage.py.
  *(workspace-f2 2026-11-09 wrap-up.)* Still needed (see the 2026-11-09 note above). [no-belief: not-a-result]
      · section: 2026-11-05 operator-adhoc follow-ups (operator-adhoc-ops-20261105 wrap-up)
  - [ ] **SCRATCH-LEASE-P3.p1** [non-inference] Extend lease coverage from top-level tmp/ to every scratch root that tests/test_scratch_lease_coverage.py expects. NEEDS-OWNER
        · done when: `pytest tests/test_scratch_lease_coverage.py` exits 0 with no uncovered scratch root reported.
        · proposed-by: taskflow 2026-11-20T11:13Z        · parent: SCRATCH-LEASE-P3
  - [ ] **SCRATCH-LEASE-P3.p2** [non-inference] Make kernel_store_gc, worktree_salvage and reclaim_row check leases before removing anything. NEEDS-OWNER
        · done when: Each of the three functions has a lease check, and their tests plus tests/test_scratch_lease_coverage.py pass.
        · proposed-by: taskflow 2026-11-20T11:13Z        · parent: SCRATCH-LEASE-P3
  - [ ] **SCRATCH-LEASE-P3.p3** [non-inference] Retire the old reapers after the lease-coverage and lease-check children are done. NEEDS-OWNER
        · done when: Retired reaper entry points are removed or disabled, and grep finds no remaining call sites for them.
        · proposed-by: taskflow 2026-11-20T11:13Z        · parent: SCRATCH-LEASE-P3

- [ ] **TOOLPERM-DENY-DEFAULT — a role without `tool_permissions` gets no tools (startup warning), and every tool-using role gets an explicit allowlist.**
  - **External gate:** production relaunch (Pipeline relaunch queue item 1) plus the `contention_matrix.yaml` refresh. Signed package backup: `/mnt/raid0/llm/tmp/toolperm-deny-default-signed-20261111.patch`.
  - Proposed: architect_general and architect_critic get web, data and llm (no shell, code or system). coder_escalation and toolrunner get all tools, explicitly. worker_math gets math and data. The rest come from a per-role use audit.
  - Prepare per-role lists plus a before/after resolution diff for all roles, through stack-change, for one operator signature.
  - The registry edit is held by the orchestrator pre-commit contention-matrix freshness check; that matrix is stale for unrelated reasons. Refresh it, or land within the sign-off.
  - Prepared groundwork, uncommitted: worktree `/mnt/raid0/llm/worktrees/f2-toolperm-doc` has `ToolPermissions.all_tools`, the executor.py LEGACY note and a parity test. Snapshot script: `/mnt/raid0/llm/tmp/toolperm_snapshot.py`.
  - Owner workspace-f2.
  - *(workspace-f2 2026-11-11.)* **SIGNED by the operator** (decision tool), with one change: `http_post` is forbidden for architect_general and architect_critic, which keep read-only web.
    - Resolution: frontdoor 36 and worker_general 26, unchanged. coder_escalation and toolrunner 65, via explicit `all_tools`. Architects 35. worker_math 35 (math, data). Nine roles go to 0: worker_vision, vision_escalation, worker_summarize, ingest_long_context, both drafters and three `*_local` rows; 124 progress-log shards show no registry tool use by any of them. No role gains a tool. REPL builtins are unaffected.
    - Also added: `_resolve_role_alias`, so legacy alias role strings canonicalise instead of silently getting nothing.
    - Tests: 71 targeted tests pass. The broad sweep's 19 failures and 16 errors are identical to the pre-change baseline.
    - Diff: `/mnt/raid0/llm/tmp/toolperm-deny-diff.md`.
    - Package: uncommitted in worktree `/mnt/raid0/llm/worktrees/f2-toolperm-doc`. Backup: `/mnt/raid0/llm/tmp/toolperm-deny-default-signed-20261111.patch`, with its base sha in the `.base` file alongside.
    - Landing, operator choice (no `--no-verify`): wait for the contention-matrix refresh. It is item 1 of the production relaunch queue, `/mnt/raid0/llm/tmp/relaunch-queue-20261111/README.md`. Production stays down until after the v11 promotion and PaddleOCR.
    - Sequence: matrix refresh → workspace-f2 commits and pushes this package → orchestrator API reload at the inference owner's boundary.
    - AFC-V3C-PROD-TOOLS already uses the signed architect set. [no-belief: operator decision + code change, no measurement]
      · inputs-missing: `/mnt/raid0/llm/worktrees/f2-toolperm-doc`
      · section: 2026-11-05 operator-adhoc follow-ups (operator-adhoc-ops-20261105 wrap-up)
  - [ ] **TOOLPERM-DENY-DEFAULT.p1** [inference] Refresh `contention_matrix.yaml` so the orchestrator pre-commit contention-matrix freshness check passes for the signed toolperm package, without `--no-verify`. NEEDS-OWNER
        · done when: The pre-commit contention-matrix freshness check passes in worktree `/mnt/raid0/llm/worktrees/f2-toolperm-doc`, with no `--no-verify` used.
        · proposed-by: taskflow 2026-11-20T11:13Z        · parent: TOOLPERM-DENY-DEFAULT
  - [ ] **TOOLPERM-DENY-DEFAULT.p2** [inference] Commit and push the signed toolperm-deny-default package from worktree `/mnt/raid0/llm/worktrees/f2-toolperm-doc` as workspace-f2, on the base sha in the `.base` file. NEEDS-OWNER
        · done when: The remote branch contains the commit with `ToolPermissions.all_tools`, the executor.py LEGACY note and the parity test, and the 71 targeted tests pass on that commit.
        · proposed-by: taskflow 2026-11-20T11:13Z        · parent: TOOLPERM-DENY-DEFAULT
  - [ ] **TOOLPERM-DENY-DEFAULT.p3** [inference] Run `/mnt/raid0/llm/tmp/toolperm_snapshot.py` after the commit lands and compare its per-role tool counts with `/mnt/raid0/llm/tmp/toolperm-deny-diff.md`. NEEDS-OWNER
        · done when: Snapshot counts match the diff file: frontdoor 36, worker_general 26, coder_escalation and toolrunner 65, architects 35, worker_math 35, and nine roles at 0.
        · proposed-by: taskflow 2026-11-20T11:13Z        · parent: TOOLPERM-DENY-DEFAULT
  - [ ] **TOOLPERM-DENY-DEFAULT.p4** [inference] Record in the production relaunch queue README that item 1 is complete, and request the orchestrator API reload from the inference owner's boundary. NEEDS-OWNER
        · done when: `/mnt/raid0/llm/tmp/relaunch-queue-20261111/README.md` marks item 1 done with the commit sha, and the reload request is logged to the inference owner.
        · proposed-by: taskflow 2026-11-20T11:13Z        · parent: TOOLPERM-DENY-DEFAULT
  - [ ] **TASKFLOW-CANARY-FLAG-AB — measure the three guards (`repl_syntax_loop_breaker`, `repl_plan_narration_nudge`, `harness_failure_ratio_guard`) on a local-model agentic suite before any default-ON.** Needs inference with the stack up; on-vs-off, paired; reuse the taskflow canary r2 suite if it lands. Filed 2026-11-20.
  - [ ] **BW-SURF-CPU-STEP — replace derived CPU step_ms (A3B 40.4, Flash-Next 90.6 ms, `derived (unverified)`) with measured decode ms.** External gate: AutoKernel row c21-fold-cpu-20261124-r3 filing per-step ms (per-quarter served shape, label it so). Owner: RTG-22.
  - [ ] **BW-SURF-FLASHNEXT-CLASSES — Flash-Next q38fn per-class surfaces (shown as needs_measurement today).** External gate: AutoKernel AK-RF-C21-CENSUS-REFRESH (autokernel-loop.md), after the C21 gates; then verify the group reconciles or stays flagged unreconciled. Owner: RTG-22.
