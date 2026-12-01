# Non-Inference Backlog — Round 2 (2026-05-19 audit refresh)

> **Fold destination** (BRF-T1-F3, BRF-T1-1, route 1a, 2026-11-02): renamed from `non-inference-backlog.md`; absorbs 6 handoff(s) as `## Track:` sections at the end of this file (`amd-ai-lab-website-publication.md`, `frontier-f4-continuity-backup.md`, `integration-test-coverage.md`, `loop-state-offraid-backup.md`, `refactoring-multirepo-2026-10.md`, `repo-readiness-scorer.md`). The body above the first track is the former `non-inference-backlog.md`.

**Status**: ACTIVE — rolling zero-inference backlog; closed items live in § Completed Scope. Round-2 baseline open: NIB2-18 (gated on DS-E1 evidence), NIB2-46 (gated on NIB2-32).
**Row**: RTG-22
**Domain**: routing-and-optimization

**Scratch**: `/mnt/raid0/llm/worktrees/codex-ni-*`, `/mnt/raid0/llm/worktrees/codex-ni05-*`, `/mnt/raid0/llm/worktrees/codex-ni06-*`, `/mnt/raid0/llm/worktrees/codex-ni07-*`; integration lane: `/mnt/raid0/llm/worktrees/codex-noninf-session-20261005`. Logs use individual writer shards. Plain custody and review roots: `/mnt/raid0/llm/tmp/codex-ni06-main-20261006/`, `/mnt/raid0/llm/tmp/codex-ni30-custody-20261006/`, `/mnt/raid0/llm/tmp/ni07-29-ci-recipe-20261006/`, `/mnt/raid0/llm/tmp/ni07-34-pii-header-preparation-20261006/`, `/mnt/raid0/llm/tmp/ni07-32-root-keep-20261006/`, `/mnt/raid0/llm/tmp/ni07-32-custody-20261006/`. Additional NI08 custody and review roots: `/mnt/raid0/llm/tmp/ni08_remaining_backlog_screen-20261007/`, `/mnt/raid0/llm/tmp/ni08-inf50-projection-finish-20261007/`, `/mnt/raid0/llm/tmp/ni08-audit-next-20261007/`; generated native product lane `/mnt/raid0/llm/worktrees/ni08-inf50-native-writer-product-20261007/`. Further own recipe and original publication custody: `/mnt/raid0/llm/worktrees/ni08-c26-native-recipe-20261007/`, `/mnt/raid0/llm/tmp/c106-root-wrap-publish-*`, `/mnt/raid0/llm/tmp/threeview-narrow-validation-*`, `/mnt/raid0/llm/tmp/intake175-narrow-validation-*`. WS58 current roots: `/mnt/raid0/llm/tmp/codex-ni-20261027-orch-registration-recovery-v2/`, `/mnt/raid0/llm/tmp/codex-ni-20261027-t1-launch-gate/`. · `/mnt/raid0/llm/tmp/refactor-01a16fc3/nib98-atomic/` (published proposal and unadopted owner packet; keep) · `/mnt/raid0/llm/tmp/refactor-01a16fc3/nib98-review-fixes-20261027/` (published unadopted test proposal and unapplied owner patches; keep) · `/mnt/raid0/llm/tmp/refactor-01a16fc3/nib98-loader-inventory-ready/` (held canary, evidence and proposals; keep)

**Cross-reference, 2026-05-06**: 6 standalone non-inference handoffs (NOT in NIB2 numbering) closed in parallel via Wave A/B/C — see `progress/2026-05/2026-05-06.md` § "6 standalone non-inference handoffs". These are tracked in their own handoff files; the closure pattern matches NIB2. Total non-inference closure throughput this audit cycle: 36 NIB2 + 6 standalone = 42 items.
**Created**: 2026-02 (Round 1, 18/18 complete → [`completed/non-inference-backlog-completed-through-2026-04-12.md`](../completed/non-inference-backlog-completed-through-2026-04-12.md))
**Refreshed**: 2026-04-17 (Round 2 catalogue from cross-cutting audit of all active handoffs)
**Supplemented**: 2026-04-21 (NIB2-31..34 added from handoff hygiene audit), 2026-04-22 (NIB2-40..48 from deep-dive integration pass), 2026-05-19 (NIB2-49..52 from May 2026 research cluster deep-dives)
**Priority**: MEDIUM (as a whole; individual items tagged HIGH/MED/LOW below)

---

> **2026-11-29 Compaction Note:** Closed checkboxes (`317`) and historical prose/tracks were archived verbatim to [`../archived/2026-11-pre-reset/engineering-hygiene-backlog.md`](../archived/2026-11-pre-reset/engineering-hygiene-backlog.md). All active open boxes below are preserved intact (including multi-line wrapped text).

## 2026-09-15 supplement — surfaced by the non-CPU-inference ROI dispatch
- [ ] **NIB2-77** (MED): **finish AutoKernel disk hygiene after the approved sweep and archive-backed retirement.**
      The exact `a49053c273ee` manifest's prequalified REMOVE rows were approved and applied. A separate
      content-addressed archive preserved all 224 reviewed dirty acceptance worktrees before their exact-path
      retirement; 224/224 have removal receipts. Free space rose by 359,176,167,424 bytes (about 334.5 GiB).
      Prospective acceptance cleanup and serial disk fail-close are published (`b65138a0` root;
      `142fd1e3` research). The **historical2026-09-15 count was187 lane worktrees registered against the frozen clone**; current audit does not establish disposition of the difference.
      audit their ownership and migrate/retire only through an individually reviewed procedure. Verify the
      prospective cleanup during the next completed acceptance run, rather than inferring it from unit tests.

## 2026-10-04 supplement — leak robustness and the harness-state hard rule (ak-ds41-main)
- [ ] **NIB2-94** (MEDIUM): **HF token hygiene after the 2026-10-20 argv exposure.** `chmod 600 /mnt/raid0/llm/cache/huggingface/token` (was mode 664; set to 600 by the 3c4ca599 wrap-up 2026-10-21, verified `stat` 600), then the operator decides rotation (the token sat in a curl argv, readable in `ps`, for about 68 minutes before the 16:33Z restart that moved it to a 0600 header file). Done when the mode is 600 and rotation is decided or declined. (filed 2026-10-20)
  - 2026-10-24 main chmod 600 on /mnt/raid0/llm/hf-cache/token (37 bytes, the HF token by size and location; contents never read); token rotation is an operator decision
  - *(2026-10-24, batch-b record.)* The named file `/mnt/raid0/llm/cache/huggingface/token` no longer exists (stat: no such file; no `token*` at depth 2); the 2026-10-21 "mode 600" check refers to a file since removed or moved. `/mnt/raid0/llm/hf-cache/token` was mode 664 (see the chmod line above). Also `/mnt/raid0/llm/tmp/dive-stage2g-kernels-20260925/hf-headers.tmp` is mode 644 (name suggests an HF auth header file; contents not read): chmod 600 or delete is still owed. Code audit (git grep of epyc-root, epyc-orchestrator, epyc-inference-research for Bearer, --token, huggingface-cli/hf login/download, HF_TOKEN, hf_token, curl -H with token): NO committed code passes an HF token in argv; HF_TOKEN is read from env and set as an `Authorization` header in-process via urllib in `scripts/utils/safe_download.py:129`, `scripts/utils/relay_sidecar_check.py:54`, and (orchestrator) `scripts/validate/backfill_registry_artifact_pins.py:48`. The 2026-10-20 exposure was an ad-hoc curl (about 68 minutes in a curl argv before the 16:33Z restart); nothing in repo code to fix. Not ticked: rotation decision still open.
  - *(workspace-f2 audit 2026-11-09.)* Operator decided 2026-11-09: delete `tmp/dive-stage2g-kernels-20260925/hf-headers.tmp` and rotate the token. Rotation is the operator's step.
  - *(workspace-f2 2026-11-09.)* Operator chose rotation again 2026-11-09 (supersedes the 2026-10-22 decline, 4b071084d). Stays open until rotated. Token now at hf-cache/token, mode 600.
      · inputs-missing: `/mnt/raid0/llm/cache/huggingface/token` `/mnt/raid0/llm/tmp/dive-stage2g-kernels-20260925/hf-headers.tmp`
- [x] **NIB2-98** (MEDIUM): **enforce the one-DS41-class-server memory rule in tooling, not only in briefs.** A DS41-1017 CPU server holds ~276 GiB private RAM (MXFP4 repack) + ~463 GiB mapped; two concurrent ones triggered the 2026-10-21 earlyoom kills. Add a launcher/region-lock preflight that refuses a load when MemAvailable − expected footprint < 100 GiB (the rule ratified by RATIFY-HOST-MEMORY-RULES-20261021). (filed 2026-10-21) ✅ 2026-12-01 DONE (`epyc-orchestrator` `16220699`, `epyc-inference-research` `affca9fc0`, `repos/epyc-inference-research/data/c26-campaign-20261130/NIB2-98-HOST-MEMORY-PREFLIGHT.json`): landed fail-closed `scripts/server/host_memory_preflight.py` + `tests/unit/test_nib2_98_host_memory_preflight.py` wired into `preflight_gate.py`, `stack_commands.py`, and `orchestrator_stack.py`, enforcing `RATIFY-HOST-MEMORY-RULES-20261021` (`MemAvailable - expected_footprint_gib >= 100.0 GiB` floor, single concurrent DS41-class CPU server exclusivity across all sessions, DS41 MXFP4 repack footprint model); `481/481` pytest across 4 suites (`25` new + `148` + `146` + `162`) + `0` ruff errors (`5` files).
  - 2026-12-01 (Checkpoint #38 CLOSED — `epyc-orchestrator` `16220699`, `epyc-inference-research` `affca9fc0`, `repos/epyc-inference-research/data/c26-campaign-20261130/NIB2-98-HOST-MEMORY-PREFLIGHT.json`): Created `scripts/server/host_memory_preflight.py` and `tests/unit/test_nib2_98_host_memory_preflight.py`, wired into `scripts/server/{preflight_gate,stack_commands,orchestrator_stack}.py`, enforcing fail-closed `MemAvailable - expected_footprint_gib >= 100.0 GiB` safety floor, single concurrent DS41-class CPU server exclusivity (`>= 200.0 GiB` private RAM or DS41 target cmdline across all sessions), and DS41-1017 MXFP4 CPU repack footprint estimation (`~276.0 GiB` RssAnon floor / `0.60x` multi-shard GGUF). Live read-only probes: `DS41-1017 MXFP4 9-shard` (`expected=280.2923 GiB`, `headroom=751.5427 GiB`, `ALLOWED`), `Qwen3.6-35B-A3B Q8_0` (`expected=38.7255 GiB`, `headroom=993.2498 GiB`, `ALLOWED`). Verified `481/481` pytest (`0` failed) + `0` ruff errors (`5` files).
- [x] **GAP-POOL-1** (operator directive 2026-10-25 ~20:35Z, after an idle 1 h 15 m gap): standing pool of 6-10 armed short gap-filler rows (CPU and GPU) plus a gap-fill admission rule (pool rows may start under a HOLD only if they end before its quiet_not_before - 300 s). ✅ 2026-12-01 DONE (`epyc-root` `c5a04f74c`, `epyc-inference-research` `043827ca5`, `repos/epyc-inference-research/data/c26-campaign-20261130/GAP-POOL-1-STANDING-POOL.json`): landed `docs/guides/agent-workflows/gap-filler-pool.yaml` (`8` armed short `C27-r3` `dc7f6eb49` / `10829` rows: `4` CPU on `q1` / `q2+q3`, `4` GPU on `mi210_0,136-143` / `mi210_0,40-47,136-143`, `max_duration_cap_s=900`, `0` frozen `v10` rows), fail-closed `scripts/handoffs/gap_pool_admission.py` (`quiet_not_before - 300 s` guard margin), `compute-fillers.md` docs update, and `tests/checks/test_gap_pool_admission.py`; `21/21` pytest + `0` ruff errors + `--validate-pool --json` (`rc=0`).
  - 2026-12-01 (Checkpoint #40 CLOSED — `epyc-root` `c5a04f74c`, `epyc-inference-research` `043827ca5`, `repos/epyc-inference-research/data/c26-campaign-20261130/GAP-POOL-1-STANDING-POOL.json`): Built standing pool `docs/guides/agent-workflows/gap-filler-pool.yaml` (`8` `C27-r3` `dc7f6eb49` rows under `E22-cpu-membw-ddr5-5600-20261129`: `4` CPU `240–480s` est / `max 780s`, `4` GPU `240–360s` est / `max 600s`, `<=900s` cap, `0` frozen `v10` rows) and fail-closed `scripts/handoffs/gap_pool_admission.py` (`quiet_not_before - 300 s` guard margin); verified `21/21` pytest (`tests/checks/test_gap_pool_admission.py`), `0` ruff errors, and `gap_pool_admission.py --validate-pool --json` exit `0`.
- [ ] **NIB2-102** (HIGH): **`orchestrator_stack.py start` recompiles the lean registry and model descriptors from the STALE shared research clone.** `scripts/server/stack_commands.py` `cmd_start` (~line 1420) hardcodes `/mnt/raid0/llm/epyc-inference-research/orchestration/model_registry.yaml`, and `src/registry/registry_compiler.py` (`DEFAULT_MASTER_PATH`), `src/registry/registry_loader.py` (fallback) and the `model_descriptors.py` CLI default to it too. The shared clone is ~18 commits behind and the operator chose not to sync it, so the next stack bring-up would serve from a stale master and silently drop ratified declarations (e.g. RATIFY-CTXCKPT-HYBRID-20261024 `ctx_checkpoints: 32`). The compile pipeline already reads research origin/main by default (orch `17db9a6b`, `src/registry/research_origin.py`); route these readers through the same resolver, with a test that `start` compiles from origin/main. This changes what a stack start serves (from stale to current master), so the owner confirms with the operator before landing and the stack owner restarts at their own boundary. Found 2026-10-24 by a 3c4ca599 subagent; owner workspace-58 after the handover. (filed 2026-10-24)
- [ ] **LR-8** — **merge the periodic cleanups into one tick.** LR-6a is accepted; isolated non-inference source preparation is now available. Fresh source review finds the report-only `codex_retention_reaper.py` is already a daily heavy-phase duty with the CPU-region interlock; do not duplicate it or enable apply. The remaining gap is the standalone `opencode_event_reaper.sh` loop: integrate its existing `once` duty, preserving the 1800-second cadence and fail-closed present/unobservable VACUUM guard; unify failure/blind alarms and adjust the keeper/registry contract consistently. Scope remains only opencode's `event` table in idle sessions, never sessions/messages/parts or harness transcripts. Keep the current daemon running until a reviewed owning-session runtime handover. Published tick source is consumed by the refreshed read-only view, so preparation must remain inactive by default to prevent dual schedulers. [Activation evidence and bounded next step](../../artifacts/operator/decisions/OP73-host-activation-20261006/acceptance/README.md).

## Cross-references
- [x] **NIB2-83** (MED) — after ETR-1 (era E17) `task_failed` rows score 0, and `task_failed` is the RESIDUAL class (any error `infra_failure_reason` does not recognise). Once post-E17 eval rows exist, histogram their error texts and move any platform-caused shape into `INFRA_ERROR_PATTERNS`/provenance classes, so an unrecognised infra error is not scored as an agent failure. ✅ 2026-12-01 DONE (`epyc-orchestrator` `7d1f2b0f`, `epyc-inference-research` `9f2a0a092`, `repos/epyc-inference-research/data/c26-campaign-20261130/NIB2-83-INFRA-ERROR-HISTOGRAM.json`): built deterministic residual error histogram analyzer (`scripts/analysis/nib2_83_error_histogram.py`) scanning `367` canonical JSONL files / `212,235` rows (`4,425` post-E17); added `15` `INFRA_FAILURE_REASONS`, `6` `INFRA_PROVENANCE_CLASSES`, and `43` `INFRA_ERROR_PATTERNS` + bounded HTTP regex in `src/autopilot_core/measurement_guards.py` (100% synced with `src/autopilot_core/typed_outcome.py`), eliminating `100%` of direct platform residuals (`90 -> 0`) and `479` unwrapped bare-message platform rows (`6 -> 0` post-E17) while retaining `1,093/1,093` genuine agent failures (`0` false positives) and `184/184` scorer/dataset defects (`96/96` new + `404/404` combined pytest + `ruff` PASS).
  - 2026-10-31 source partial: ROOT `7a2115fd52ad830eaf90b138003062258f4ed759` fixes the standalone residual reader to consume native Boolean error/error_detail, clean scored-row disposition omission and canonical full era/policy identities. Source-bound native writer integration passed 6/6; the original seven controls passed once as regressions, with their historical source-map/receipts unchanged and explicitly unable to qualify the changed helper. Unconfigured discovery skips explicitly. Git proof: `artifacts/engineering/nib83-native-reader-20261031/proof.json`. No genuine post-E17 evaluation cohort was established in the three inspected source-declared locations; the full attempt denominator remains UNKNOWN, direct sidecar policy remains unbound, raw error text stays private, and no classifier, era rule, live journal or grade changed. NIB2-83 remains OPEN with no completion credit. [no-belief: native-schema reader compatibility controls only]
  *(workspace-f2 2026-11-09 wrap-up.)* Blocked: needs post-E17 `task_failed` eval rows to histogram, and none exist yet. [no-belief: not-a-result]
  - 2026-12-01 (Checkpoint #29 CLOSED — `epyc-orchestrator` `7d1f2b0f`, `epyc-inference-research` `9f2a0a092`, `repos/epyc-inference-research/data/c26-campaign-20261130/NIB2-83-INFRA-ERROR-HISTOGRAM.json`): Built deterministic residual error histogram analyzer (`scripts/analysis/nib2_83_error_histogram.py`) scanning `367` canonical JSONL files / `212,235` rows (`4,425` post-E17); added `15` `INFRA_FAILURE_REASONS`, `6` `INFRA_PROVENANCE_CLASSES`, and `43` `INFRA_ERROR_PATTERNS` + bounded HTTP regex in `src/autopilot_core/measurement_guards.py` (100% synced with `src/autopilot_core/typed_outcome.py`), eliminating `100%` of direct platform residuals (`90 -> 0`) and `479` unwrapped bare-message platform rows (`6 -> 0` post-E17) while retaining `1,093/1,093` genuine agent failures (`0` false positives) and `184/184` scorer/dataset defects (`96/96` new + `404/404` combined pytest + `ruff` PASS).

## 2026-10-28 supplement — idle-compute incident (workspace-58 wrap-up)
- [ ] **NI-IDLE-REFILL-WATCHER** the keeper's 120 s `allocate` tick already arms READY rows onto idle bins and logs `IDLE-WHY`; the only gap is a zero-token owner nudge (bus message plus flag file) when a bin stays idle with READY rows past a grace period. Owner: Pipeline. (workspace-f2 audit 2026-11-09: text corrected) [no-belief: tooling-repair]
  *(workspace-f2 2026-11-09 wrap-up.)* Still needed: no zero-token owner nudge for a bin idle with READY rows exists. [no-belief: not-a-result]
      · class: non-inference

## 2026-10-28 loop redesign follow-ons (workspace-58)
- [ ] **LOOP-5B** — the other three LOOP-5 metrics are still `unknown` in `loop_metrics.py`: idle-h (keeper emits point alerts only), failed-at-entry rate (filing-due is deduplicated, no admission-attempt ledger) and operator messages (no authorized human-message producer); keeper/quarter-writer patches are not applied live. Done when each reports an observed value on a real day. [no-belief: tooling-repair]
  - 2026-10-31 source checkpoint: the opt-in event producer and read-only daily report now have 51 integrated tests; standalone launchers with telemetry disabled need no new file or EXIT trap. Keeper/quarter-writer patches are source-pinned proposals for the owner, not applied live. Kernel-accounted CPU idle-hours exclude iowait and are not whole-resource wall-clock idle; missing coverage and human-message counts remain UNKNOWN. The original task remains open pending adoption and real daily coverage. [Review package](../../artifacts/engineering/loop5-source-20261031/ADOPTION.md). [no-belief: source and synthetic controls]
  *(workspace-f2 2026-11-09 wrap-up.)* Re-checked `scripts/handoffs/loop_metrics.py` (0d6afca01), left open: decision results, idle-h and failed-at-entry rate are produced, but `operator_messages` is reported `unknown` ("no authorized human-message metadata producer"), so the box's fourth metric is not delivered, and the 10-31 note still holds that keeper/quarter-writer patches are not applied live. Tick needs an authorized operator-message producer and a day of real coverage. [no-belief: tooling-repair]
      · class: non-inference
- [ ] **LOOP-7**: get owner confirmations for the 58 UNCLEAR KEEP dirs (8.1 GiB) in `/mnt/raid0/llm/tmp/disk-audit-20261028/KEEP-AUDIT-20261028.md`; reclaim the unconfirmed ones after the 7-day rule. [no-belief: tooling-repair]
  - *(workspace-f2 2026-11-09.)* 2 of 58 dirs trashed (0.94 GiB); the rest were recent, referenced, or otherwise held.
  *(workspace-f2 2026-11-09 wrap-up.)* Disk table `/mnt/raid0/llm/tmp/rtg22-loop7-20261109.md`: of the remaining UNCLEAR dirs, 10 gone, 2 referenced, 23 owner-known (4.97 GiB), 23 unclaimed (0.02 GiB); nothing removed. [no-belief: tooling-repair]
      · class: non-inference
- [ ] **LOOP-11** keeper must run the arm checks BEFORE starting the launcher: `rowflow.py` `arm_one()` spawns the poller and `admit()` checks `grant_ok_launcher` only afterwards, and a refusal kills nothing, so it still leaves orphan pollers. Owner: Pipeline. (workspace-f2 audit 2026-11-09: text corrected) keeper-frozen-20261109: `rowflow.py` now stops a verified, job-free poller when a refusal parks the row or RE-ARM replaces it; arm_one still runs before admit. rowflow2 is shadow-only and spawns no poller, so whoever adds its arming must carry this rule at cutover. Open until deployed. [no-belief: tooling-repair]
- [ ] **LOOP-12** the keeper is supervised by `churn/ws58-keeper-watchdog.sh`, but the watchdog itself has no supervisor and has not been tested against a real session crash; grant writers no longer exist. Owner: Pipeline. (workspace-f2 audit 2026-11-09: text corrected) keeper-fixes-20261109: `churn_up.sh --supervise-watchdog` added on the branch (not deployed); the idempotent supervisor itself is on origin/main (1219d4438, `churn/churn_up.sh` + `tests/test_churn_up_supervision.py`) and starts at the next churn_up, whose deployment is unverified; not yet tested against a real session crash, box stays open. [no-belief: tooling-repair]
      · class: non-inference
      · inputs-missing: `churn/churn_up.sh` `churn/ws58-keeper-watchdog.sh` `tests/test_churn_up_supervision.py`
- [ ] **KEEPER-CLASS-FIX — keeper/placement class fix** (in flight, class-fix agent, deploying via `deploy_rowflow.sh` only): #1 reclaim idle use-holds / release-on-phase; #2 evidence contract; #3 per-row pinned engine dir; #5 single state model; #6 idle SLO with a fixed alarm route. Friction review: `docs/reports/coordination/keeper-friction-review-20261105.md`. (2026-11-05, operator-adhoc-ops-20261105 wrap-up 2). [no-belief: tooling-repair]
  - 2026-11-05 14:09Z: evidence contract, packing, GPU token for all GPU users, host-view 2-sample foreign-VRAM gate, smoke PASS terminal, compute-binary thread evidence, withdrawn-row filing deployed (fdb7348fe, 3e9d53426; gate 285 unit / 24 replay). Day replay idle GPU-h 8.87→7.34, idle q-h flat ~2.0. #1/#3/#5/#6 still open; not ticked. [no-belief: tooling-repair]
  - (2026-11-05, operator-adhoc-ops-20261105 wrap-up 4): packing 75e930e05 (smoke whole-quarter reservation only for rows runnable now); width regression fix eae8228a3 + 9218dffd1 (thread evidence from the job's imports, smoke footprint never width evidence, declared quarter is a floor, cpu rows never gpu-quiet, explicit regions/shape_override verbatim) replacing the class-fix regression that shrank multi-core CPU rows to 4 cores and gave STT5 r5 gpu-quiet. rowflow.py is now FROZEN at 9218dffd1 (d40bb65bb); remaining #1/#3/#5/#6 land in rowflow2 (ROWFLOW2-SHADOW). Not ticked. [no-belief: tooling-repair]
- [ ] **AUTOFILE-PATH-RECONCILE — reconcile the keeper auto-file and rowflow2 `file_step` filing paths into one queue/writer (owner Pipeline).** Two writers remain. [no-belief: tooling-repair]
      · class: non-inference
- [ ] **FILING-OWNER-LESS-LOCK — two appenders (`churn/auto_file.py`, `rowflow2.py`), no lock; a cross-writer duplicate row is possible** (each dedups only against a snapshot it read earlier). Done when one writer owns the file or both take a flock. [no-belief: tooling-repair]
  *(workspace-f2 2026-11-09 wrap-up.)* Still open: current code only appends to `filing-owner-less.jsonl` (churn/auto_file.py:179 and rowflow2.py:1713, no rewrite left), but the two appenders run with no lock and no single owner, so the box's append/locked single-writer clause is not met. Tick when one writer is chosen or both take a flock. [no-belief: tooling-repair]
      · class: non-inference
      · inputs-missing: `churn/auto_file.py`
- **ROWFLOW-SIMPLIFY — cut `rowflow.py` line count (3756→3867 after the class fix) with the replay gate (285 unit / 24 replay) green before and after.** (2026-11-05, operator-adhoc-ops-20261105 wrap-up 3) [no-belief: tooling-repair] [declined: operator 2026-11-05 rowflow.py frozen at 9218dffd1; simplification is the rowflow2 rebuild, ROWFLOW2-SHADOW; Fable pass-3 audit 83ed78d8d]
- [ ] **ROWFLOW2-SHADOW — build rowflow2 (~900 lines, per the pass-3 simplification audit 83ed78d8d) and run it in shadow beside frozen rowflow.py for one week, then cut over.** Done when: a week of shadow decisions diffed against rowflow.py with every divergence explained, replay gate green, operator-approved cutover via deploy_rowflow.sh. (2026-11-05, operator-adhoc-ops-20261105 wrap-up 4) [no-belief: tooling-repair]
      · class: non-inference
      · roll-up: children carry the work
  - [ ] **ROWFLOW2-SHADOW-WEEK** — run `scripts/coordination/rowflow2/run_shadow.sh` for 7 CONSECUTIVE days (clock restarted 2026-11-09 after the 11-08 reboot killed it; earliest cutover ~2026-11-16; first started 2026-11-05) and review each `diff-<date>.md` in `/mnt/raid0/llm/tmp/rowflow2-shadow/`; classify every disagreement; close the design-doc gaps (stop-file check, live CLI, filler successor, D11/D12, unmapped rows). Criteria: `docs/design/rowflow2-20261105.md` → *Switch-over criteria*. Also from the first diff: `lsa-oracle-reference-build-f6dddb7-20261104` was GRANTed 378× by the live keeper on 11-05. (2026-11-05, operator-adhoc-rowflow2) [no-belief: tooling-repair]
    - (2026-11-09): the shadow DIED 2026-11-08 ~08:26Z (host reboot, nothing restarted it) and was restarted 2026-11-09T11:04Z; `churn_up.sh` now starts it at bring-up (idempotent via ps). The 7-consecutive-day clock RESTARTS from 2026-11-09; earliest cutover ~2026-11-16. Diffs 2026-11-05..11-07 remain valid evidence for the disagreement classification. [no-belief: tooling-repair]
  - [ ] **ROWFLOW2-CUTOVER** — after the shadow week passes: one deploy at a grant-quiet boundary, then delete the P3.3 mechanisms in one commit and lift the `deploy_rowflow.sh` freeze. Hold-price gating is the operator's call (accept / separate budget / drop holds). (2026-11-05, operator-adhoc-rowflow2) [no-belief: tooling-repair]
    - (2026-11-05, operator-adhoc-ops-20261105 wrap-up 5): hold-price gating DECIDED by the operator: plain backfill-if-fits (59f09b81e) replaced the daily hold budget (3ee751108; overengineering). SMT-sibling and timing-row hold rules kept (3ee751108). Shadow pid 2159473.
        · class: non-inference
- [ ] **ROWFLOW-IDLE-GRACE-FIELD — a row may declare `idle_grace_s`.** The IDLE-HELD owner warning (4b78e3716) uses one fleet threshold; rows with a legitimate idle phase (GPU warm-up, long CPU prefill before a GPU leg) warn falsely. Add an optional declared field, validated by publish lint, defaulting to the current threshold. (derived at wrap-up 6, operator-adhoc-ops-20261105) [no-belief: not-a-result]
  *(workspace-f2 2026-11-09 wrap-up.)* Still open: `docs/design/rowflow2-20261105.md:58` rejected a per-row idle-grace field; closing this needs a Pipeline decision to either overturn that or decline the box. [no-belief: not-a-result]
      · class: non-inference
- [ ] **TOKEN-AUDIT-6-PER-ROW-ACCOUNTING — per-row token accounting at filing** (audit `docs/reports/coordination/token-efficiency-audit-20261106.md` recommendation 6, not landed). Make `file_result.py` attribute rollout tokens to the row via `churn/tokens_per_task.py` and write the figure into the filing record. (wrap-up 9) [no-belief: not-a-result]
  - (2026-11-09): PARTIAL, left open: `file_result.py` writes `rec["tokens"]` (owner-session tokens, completed, tokens/task via `tokens_per_task.compute`) into every filing record. Rollouts are attributable per SESSION per day, not per row, so true per-row attribution still needs rollout-window to row-run-window matching. [no-belief: not-a-result]
  *(workspace-f2 2026-11-09 wrap-up.)* Still open: `file_result.token_accounting` (381b409e2) is per session-day; the box asks for per-row attribution. [no-belief: tooling-repair]
      · class: non-inference
      · inputs-missing: `churn/tokens_per_task.py`
- [ ] **TOKEN-AUDIT-7-CIRCUIT-BREAKER — circuit breaker on repeat failures** (audit recommendation 7, not landed). A row that fails smoke or arming 3 times is parked and its successors are paused until an owner clears it. (wrap-up 9) [no-belief: not-a-result]
  - *(workspace-f2 2026-11-09.)* Per-row parking landed in rowflow.py (MAX_FAILS=3); the pause-successors half was removed on purpose. Tick if the operator accepts per-row parking.
  *(workspace-f2 2026-11-09 wrap-up.)* Still open: per-row parking exists (MAX_FAILS=3) but the successor pause does not. [no-belief: not-a-result]
      · class: non-inference
- [ ] **CORE-BARE-FLIP-ROOT-CAUSE — find what sets `core.bare=true` on the shared clones.** It flipped twice (2026-11-06 21:19Z and 23:04Z); b1a763a6a added the health alarm and the repair/prune/gc guards (befd08c2b, c3efeb6a7) but not the cause. A flip-capture watcher is armed; done when a captured flip names its writer, then fix that writer. (wrap-up 9) [no-belief: not-a-result]
      · class: non-inference

## 2026-10-28/29 results-filing mechanism, loop daemons and disk follow-ons (workspace-58)
- [ ] **LOOP-25 — disk forecast in the depth alarm.** Project free space from the ARMED and READY `est_output` values plus the overnight growth rate. Alarm before free space crosses the 150 GiB admission floor. Overnight 10-28/29, every admission refused and compute sat idle. Without the 122B delete, free space would have fallen from about 200 to about 137 GiB. [no-belief: tooling-repair]
  *(workspace-f2 2026-11-09 wrap-up.)* Standalone forecast built on unpushed branch `rtg22-loop5-25` (1ef7299f0, not landed): its first live run alarmed at a projected 21 GiB, which is unreliable because ARMED rows are unfiltered and 503 rows lack `est_output`; the depth-alarm wiring (`ws58-ready-depth.sh`) lives outside git. Box stays open. [no-belief: tooling-repair]
- **[declined: ws58 2026-11-03 content-review: a standing rule (never block unattended), already in project memory]** **LOOP-26 — never use a blocking operator question during unattended hours.** File a decision package (master operator queue plus a bus message) and keep working. Write the rule into `agents/shared/SESSION_LIFECYCLE.md` or the compute-owner-takeover reference. Origin: the 2026-10-29 filing gap in LOOP-14. [no-belief: tooling-repair]
- [ ] **LOOP-38 — tmux-based Codex liveness and nudge, replacing channel files.** ws58 reached the idle "Goal stalled" sessions via tmux send-keys (agent:2 NI, agent:3 refactor, agent:4 codex3); make state detection and the nudge a tool, not a manual step. `scripts/coordination/codex_pane_liveness.py` is on main with mocked tests; not yet run against live tmux and channel files are not replaced, box stays open. [no-belief: tooling-repair]
      · class: non-inference
- [ ] **LOOP-41 — remaining ~67 blocked worktrees.** Re-run the gate after they age out (about 11-20 to 11-27) and remove the clean+landed ones; ledger `WORKTREE-WRAP-20261030.md`. [no-belief: tooling-repair]
- [ ] **LOOP-52** `epyc.ready.v2` is gone; every session publishes through `publish_row.py` (`epyc.row.v3`). Done when `queue_status.py` shows at least 2 runnable READY rows per bin per worker (SCOREBOARD.md is frozen at 11-01). Owner: Pipeline. (workspace-f2 audit 2026-11-09: text corrected) [no-belief: tooling-repair]
      · class: non-inference
- [ ] **LOOP-54 — GitHub CI back to green; stop the failure-email flood** (operator 11-01; ws58 CI audit). F1: root `tests` red on main since 10-27 (vidya fixtures; ws58 fix in flight). F2: branches forked before 561e6ae9b still run on every push; owners merge main (codex3-root-lane, m4-c3, lb49, lane/codex-refactor-*). F3: research actor-wire regression (codex3). F4: task workflows fail on the hosted runner (NI). F6: EVL-38 cron (NI). F8: orchestrator Dependabot (refactor). Done when every main is green and no owner branch is red. (workspace-f2 2026-11-09: F4 disabled, 66 stale workflows with no file on main turned off by operator decision; newest completed `tests` run on main is cancelled, not success, and F2 branches have not run in 9+ days, so the box stays open.) [no-belief: tooling-repair]
  - *(workspace-f2 2026-11-09.)* F1 fixed on main (5 tests/vidya failures). Still red until the operator applies `artifacts/operator/staged/ratification-exemptions-add-20261109.json`; the dashboard step then runs for the first time. F3 green; F6 workflow gone; F2 branches and F4 stale registrations remain.
  - *(workspace-f2 2026-11-09.)* Root `tests` is green on main from d69e5165d onward. F2 branches and F4 stale workflow registrations remain.
  - *(workspace-f2 2026-11-09.)* F2: none of the four branches has run in 9+ days. F3 and F8 last seen green or passing, F6 workflow gone. F4: 66 registered workflows have no file on main; disabling them is the operator decision.
  - *(workspace-f2 2026-11-09.)* Newest completed tests run on main is success (42647528635); four consecutive successes since d69e5165d; exemptions ratified at a69312d5b. Remaining: codex3-root-lane red from 10-31 and a salvage branch failure.
  *(workspace-f2 2026-11-09 wrap-up.)* Root `tests` is green on main; still red: 4 stale owner branches (F2), so the box stays open. [no-belief: tooling-repair]
      · class: non-inference
- [ ] **LOOP-58** `rowflow.publish` refuses a null or empty `decision_rule`/`result_path` (rowflow.py:770-771), but the legacy migration path (rowflow.py:1101-1105) substitutes placeholders so such rows still pass. Close that path or accept it; the qual-v2 package is not installed. Owner: Pipeline. (workspace-f2 audit 2026-11-09: text corrected) rowflow2 now refuses a `MIGRATED:` decision_rule unless legacy-mapped; the live migration path is unchanged, box stays open until cutover. [no-belief: tooling-repair]
      · class: non-inference
- [ ] **HUB-SUPERVISOR-STALE-ALARM — alarm when `.git/epyc-view-refresh.json` stops advancing.** A dead supervisor writes no failure, so the view froze unnoticed from 13:02 to 14:28 on 2026-11-09 and the page still read 0 behind. Done when a stale report degrades `/api/health` and the page, with a negative control. Owner: Pipeline. [no-belief: tooling-repair]
      · inputs-missing: `.git/epyc-view-refresh.json`
- [ ] **PIN-CLOSURE-CHECK — installer must verify every file the pinned scripts source is pinned.** On 2026-11-09 a pin without `observer_guard.sh` passed install and killed every supervisor pass. Done when the installer refuses an incomplete closure, or runs `once` against the pin before swapping cron. Owner: Pipeline. 2026-11-09 partial (763f9ed9a, 82ef9c06d): the pin now includes `observer_guard.sh` and `env.sh` and the pin test seeds them, but the installer still has no closure check, so box stays open. [no-belief: tooling-repair]
- [ ] **KERNEL-SUMS-WRITER — add a build/stage step that writes SHA256SUMS, then backfill the 55 non-production builds.** Operator chose this 2026-11-09; wait for AutoKernel's disposition of the C5/C6 objcopy leftovers and c9fold unlisted binaries. Owner: AutoKernel. [no-belief: tooling-repair]
      · class: non-inference
- [x] **R18-MANIFEST-REPIN — review the drift in `scripts/vidya/producers/r18_inputs/comparator-dependencies.json` and re-pin deliberately before the next R18 capture.** `schemas.py` changed 11-06, `/usr/bin/perl` differs, `/usr/bin/python3.13` is absent here. Owner: AutoKernel (handed over 2026-11-09). [no-belief: tooling-repair] ✓ 2026-11-29 [quarantined: vidya-belief-quarantine]

## Track: amd-ai-lab-website-publication

### Backlog
- [ ] **WEB-1 — operator publication choice:** provide the contact destination (email, booking link, or contact page) and confirm the reviewed page is ready for public GitHub Pages launch. Recommendation: use a dedicated contact email unless a booking flow already exists. This choice is needed to make the services section actionable and to fix the public launch point.
  - *(workspace-f2 audit 2026-11-09.)* Operator decided 2026-11-09: hold launch; the site stays private and WEB-2 stays gated.
      · section: Next actions
- [ ] **WEB-2 — publish the reviewed snapshot:** configure GitHub Pages for the private `epyc-web` repo under the available plan, verify its public URL, connect the GoDaddy domain, then check HTTPS, links, responsive layout, and that no private research paths or credentials are exposed.
      · section: Next actions

## Track: loop-state-offraid-backup

### Backlog

## Track: refactoring-multirepo-2026-10

### Backlog


- [x] **CANVAS-SPEC10-CONFORMANCE-1** [non-inference] Fix all four JSON Canvas 1.0 conformance bugs in `src/canvas_export.py` and `src/canvas_import.py`: deduplicate shared node IDs, emit Spec 1.0 node/edge fields without leaking `label` onto non-`group` nodes, remove hypothesis/evidence grid overlap + stale docstring, and enforce strict integer coordinate, enum, and required-field validation (`intake-3191`). ✅ 2026-11-30 DONE (`epyc-orchestrator` `77e5a46d`; `src/canvas_export.py`, `src/canvas_import.py`, `tests/unit/test_atomic_hotswap_canvas_skillbank.py`): `249/249` pytest PASS; shared node dedup, Spec 1.0 round-trip schema validation, non-overlapping grid, and strict int/enum/required-field guards verified
      · done when: `pytest` covers shared-evidence/symptom dedup, Spec 1.0 round-trip schema validation, non-overlapping bounding boxes, and strict rejection of float/bool coordinates or missing required fields
      · gate: none        · inputs: `handoffs/active/engineering-hygiene-backlog.md` `repos/epyc-orchestrator/src/canvas_export.py` `repos/epyc-orchestrator/src/canvas_import.py`
  - 2026-11-30 (Checkpoint #9, `epyc-orchestrator` `77e5a46d`, `progress/2026-11/2026-11-30.md` §7): Fixed all 4 JSON Canvas 1.0 conformance bugs in `src/canvas_export.py` and `src/canvas_import.py` (shared node ID dedup, Spec 1.0 node/edge fields without non-group `label` leak, non-overlapping hypothesis/evidence layout, strict integer/enum/required-field validation); `249/249` pytest PASS (`tests/unit/test_atomic_hotswap_canvas_skillbank.py` + `tests/test_canvas_import.py` + suite).

- [ ] **HYG-PROSE-TO-LINT-AND-AK-CHECKLIST-1** [non-inference] Convert top 5 recurring `AGENTS.md` / `INCIDENT_LOG.md` review fixes into CI lints with actionable diagnostics (`All Code Is Slop`, attacking `DHM-5` prose bloat) and distill a `<80`-line EPYC `E22` / MI210 Experiment-Hygiene Checklist from `intake-3106` excluding Zen 2 / GeForce inversions (`intake-3109`, `intake-3106`).
      · done when: all 5 CI lints pass positive/negative fixtures cleanly on `/workspace`, and the `<80`-line EPYC/MI210 checklist is written under `docs/guides/agent-workflows/` without increasing always-on prompt tokens
      · gate: none        · inputs: `handoffs/active/engineering-hygiene-backlog.md` `AGENTS.md` `docs/reference/agent-config/INCIDENT_LOG.md`
  - 2026-11-30 (OP-D3 option A operator-approved): distill compact `<80`-line EPYC `E22` / MI210 `gfx90a` Experiment-Hygiene Checklist under `docs/guides/agent-workflows/` (referenced on demand, 0 always-on tokens); do NOT install raw `alesha-pro/inference-optimization-playbook` skill verbatim (6 Zen 2 / GeForce inversions).
  - 2026-11-30 (Checkpoint #8, `epyc-root` `506ad4617`, `progress/2026-11/2026-11-30.md` §6): Landed 43-line `docs/guides/agent-workflows/epyc-mi210-experiment-hygiene.md` (`OP-D3`, `0` always-on tokens). Companion `scripts/checks/agent_hygiene_lint.py` (`89/89` pytest PASS, `0` findings across `1,614` scripts) awaits `D9-ack` for its 1-line `exempt` row in `scripts/coordination/observer_registry.json`.

- [ ] **LOOP-60** RESUME-5: repair CI infrastructure early; keep K4's post-prune size ratchet after K3. Reconcile baseline collection/failure identities rather than accepting aggregate counts.
- [ ] **LOOP-61** RESUME-6: reconcile current INF64 retained-module manifest and live belief-source contracts before each deletion stage; include retained `campaign.py` and dynamic/cross-repo consumers as closure roots.
      · section: Resumed execution (2026-10-24, session 01a16fc3)
- [x] **LOOP-62** RESUME-7: fix the separate mixed-alias cold-import cycle. Randomized 16 aliases fail when imported concurrently at orchestrator baseline `84f6f6f1` and O3; same-alias 24-thread races and canonical identity tests pass. Original mixed test is at orchestrator `5886e5ae:tests/unit/test_inference_lock_concurrent_import.py`; existing O3 tests do not establish cross-module cold-import safety. ✅ 2026-12-01 DONE (`epyc-orchestrator` `71348d6f`, `epyc-inference-research` `da293cdfc`, `repos/epyc-inference-research/data/c26-campaign-20261130/LOOP-62.json`): root-caused 4 interacting CPython `importlib._bootstrap` concurrency races across all 16 compat aliases; landed `_CompatAliasFinder` + `_AlwaysRedirectSpec` + race-safe shims across all 16 aliases (`23/23` new + `522/522` pytest + `0/200` 24T cold-import stress failures + `ruff` PASS).
      · class: non-inference
      · section: Resumed execution (2026-10-24, session 01a16fc3)
  - 2026-12-01 (Checkpoint #23 CLOSED — `epyc-orchestrator` `71348d6f`, `epyc-inference-research` `da293cdfc`, `repos/epyc-inference-research/data/c26-campaign-20261130/LOOP-62.json`): Root-caused 4 interacting CPython `importlib._bootstrap` concurrency races across all 16 compat aliases; landed `_CompatAliasFinder` + `_AlwaysRedirectSpec` + race-safe shims across all 16 aliases; verified `23/23` new + `522/522` pytest + `0/200` 24T cold-import stress failures + `ruff` PASS.
- [ ] **LOOP-63** Merge `refactor/hermetic-tests` into epyc-orchestrator main (every orchestrator branch contains it)
      · class: non-inference
      · section: Review and merge what is already pushed
- [ ] **LOOP-64** Adversarial review, then merge, of `refactor/config-registry` (O3)
      · class: non-inference
      · section: Review and merge what is already pushed
- [ ] **LOOP-65** Adversarial review, then merge, of `refactor/request-path` (O1 stage 1)
      · class: non-inference
      · section: Review and merge what is already pushed
- [ ] **LOOP-66** Adversarial review, then merge, of `refactor/test-hazards` (O7 partial; its 3 commits have no test report: run the suites first)
      · class: non-inference
      · section: Review and merge what is already pushed
- [ ] **LOOP-67** Adversarial review, then merge, of `refactor/autopilot-gate` (P2; B2-03 changes what is admitted to learning: review as a decision-semantics change)
      · class: non-inference
      · section: Review and merge what is already pushed
- [ ] **LOOP-68** Adversarial review, then merge, of `refactor/autopilot-loop` (P1 stage 1, test harness)
      · class: non-inference
      · section: Review and merge what is already pushed
- [ ] **LOOP-69** Adversarial review, then merge, of `refactor/scripts-cleanup` (O6; finish the A5-11 WIP commit and run the suites for the A5-01/A6-19/A5-05 deletions first)
      · class: non-inference
      · section: Review and merge what is already pushed
- [ ] **LOOP-70** Merge `refactor/autokernel-loop-bugs` only after the AutoKernel launch hold lifts, with a deliberate re-pin (workspace-58); finish the C1-05 WIP first (regression test + loop suite)
      · class: non-inference
      · section: Review and merge what is already pushed
- [ ] **LOOP-71** Delete the superseded `claude/vigilant-thompson-shpyh0` branches in epyc-root and epyc-orchestrator (operator)
      · class: non-inference
      · section: Review and merge what is already pushed
- [ ] **LOOP-72** O1 (rest): [A2-02, A2-M1, A2-M2, A2-03, A2-05, A2-11, A2-16]
      · section: Wave 1: bugs, hazards, ruled deletions
- [ ] **LOOP-73** O5: Dashboard request-path cost and silent-empty panels [A1-04, A1-08, A1-13, A1-11, A1-21]
      · section: Wave 1: bugs, hazards, ruled deletions
- [ ] **LOOP-74** O7 (rest): [A6-M1, A6-03, A6-12, A6-11, A6-17]; A6-13 belongs to O8 only.
      · section: Wave 1: bugs, hazards, ruled deletions
- [ ] **LOOP-75** P4: Autopilot satellites: one-shot scripts, dead modules, small bugs [B4-03, B4-02, B4-19, B4-20, B4-13, B2-16, B4-16, B4-12, B4-06, B4-08, B4-09, B4-15, B4-M1, B4-M2, B4-04, B4-05]
      · section: Wave 1: bugs, hazards, ruled deletions
- [ ] **LOOP-76** K1: AutoKernel live-loop bugs and red tests; remaining [C1-24, C2-06]; C1-05 tested/reviewed on `refactor/autokernel-rollback-reviewed-01a16fc3`, held unmerged (RESUME-3).
      · class: non-inference
      · section: Wave 1: bugs, hazards, ruled deletions
- [ ] **LOOP-77** K2: AutoKernel evaluator/execution integrity package remains open; C4-05 remains incomplete.
      · section: Wave 1: bugs, hazards, ruled deletions
- [ ] **LOOP-78** P5: Autopilot evaluator: ONE batched era event (operator decision 2026-10-24) [B5-03, B2-01, B2-M1, B2-M2, B2-10, B5-06, B5-07, B2-19, B2-04, B2-05, B2-06, B2-07, B2-08, B2-14, B2-15, B2-18, B2-12, B2-13, B5-14, B3-09]
      · section: Wave 2: decision-dependent and structural
- [ ] **LOOP-80** K4: AutoKernel regrowth guard and CI repair (operator decision 2026-10-24) [C2-04, C5-02, C3-05, C1-02, C1-M3, C5-01, C6-01, C5-14, C6-13, C3-11, C2-02, C6-16]
      · section: Wave 2: decision-dependent and structural
- [ ] **LOOP-81** O8: Orchestrator CI, honest gates, and the ni63 pin design (operator decision 2026-10-24) [A6-04, B1-M3, B5-10, B5-17, A6-13]
      · section: Wave 2: decision-dependent and structural
- [ ] **LOOP-82** D1: Decompose the autopilot loop (_run_loop_inner) behind the P1 safety net [B1-02, B1-05, B1-12, B1-10, B1-06, B1-07, B1-11, B1-16, B1-18, B1-19]
      · section: Wave 2: decision-dependent and structural
- [ ] **LOOP-83** D2: API layer: openai_compat and /chat de-duplication [A1-05, A1-06, A1-15, A1-19, A1-20, A1-12, A1-10, A1-14, A1-16, A1-18, A1-09, A1-07]
      · section: Wave 2: decision-dependent and structural
- [ ] **LOOP-84** D3 (rest): [A2-22, A2-06, A2-09, A2-07, A2-08, A2-10, A2-14, A2-15, A2-17, A2-18, A2-19, A2-20, A2-21]
      · section: Wave 2: decision-dependent and structural
- [ ] **LOOP-85** D4: AutoKernel run.main decomposition [C1-03, C1-M1, C1-01, C1-08, C1-10, C1-11, C1-12, C1-13, C1-16, C1-17, C1-18, C1-19, C1-20, C1-21, C1-23, C1-09, C1-07, C2-14, C2-15, C2-16]
      · section: Wave 2: decision-dependent and structural
- [ ] **LOOP-86** D5: Config / registry / runtime consolidation [A3-03, A3-10, A3-11, A3-12, A3-13, A3-14, A3-17, A3-18, A3-20, A3-21, A3-22, A3-23, A3-24, A3-25]
      · section: Wave 2: decision-dependent and structural
- [ ] **LOOP-87** D6: REPL / tools consolidation [A4-09, A4-12, A4-10, A4-17, A4-05, A4-11, A4-13, A4-15, A4-16, A4-18, A4-19, A4-20, A4-21, A4-22, A4-23, A4-M2]
      · section: Wave 2: decision-dependent and structural
- [ ] **LOOP-88** D7: Orchestrator scripts structure (src<->scripts layering, sys.path, duplicated helpers) [A5-03, A5-08, A5-09, A5-13, A5-14, A5-15, A5-20, A5-24, A5-25, A5-M3]
      · section: Wave 2: decision-dependent and structural
- [ ] **LOOP-89** D8: Orchestrator test-suite consolidation [A6-10, A6-05, A6-06, A6-07, A6-08, A6-14, A6-15, A6-16, A6-20, B5-18]
      · section: Wave 2: decision-dependent and structural
- [ ] **LOOP-90** D9: Autopilot remaining structure (actions, planner, journal, reports) [B3-10, B3-11, B3-13, B3-14, B3-17, B3-18, B3-19, B3-20, B3-21, B3-22, B3-24, B3-25, B4-07, B4-10, B4-11, B4-14, B4-17, B4-18, B5-04, B5-05, B5-11, B5-15]
      · section: Wave 2: decision-dependent and structural
- [ ] **LOOP-91** D10: AutoKernel remaining structure (controller, evaluator, execution, schemas, tests) [C3-04, C3-06, C3-07, C3-08, C3-09, C3-10, C3-12, C3-15, C3-16, C3-17, C3-19, C3-20, C3-21, C3-22, C3-M2, C4-04, C4-07, C4-09, C4-12, C4-13, C4-14, C4-15, C4-17, C4-18, C5-09, C5-10, C5-11, C6-02, C6-06, C6-10, C6-11, C6-12, C6-14, C6-15, C6-18, C2-07, C2-10, C2-11]
      · section: Wave 2: decision-dependent and structural
- [ ] **LOOP-92** A5-10, A5-16, A5-17, A5-19: restructure `scripts/server/orchestrator_stack.py`. Blocked: a live path on the host (workspace-58, 2026-10-24); run when that file is quiet
      · section: Deferred, each with its blocker
- [ ] **LOOP-93** Re-enable the AutoKernel guards workflow in GitHub after K4 lands (operator click)
      · section: Deferred, each with its blocker

## Track: repo-readiness-scorer

### Backlog
- [ ] **SCRATCH-LEASE-P4 — delete dead `cleanup_scratch` paths.**
  *(workspace-f2 2026-11-09 wrap-up.)* Blocked on SCRATCH-LEASE-P3 (the old reapers cannot be deleted before they retire). [no-belief: not-a-result]
      · class: non-inference
      · section: 2026-11-05 operator-adhoc follow-ups (operator-adhoc-ops-20261105 wrap-up)
- [ ] **GRANT-UNFILED-SUCCESSORS — 12 disk-refused rows need owner successors and 4 need cancel confirmation (table: /mnt/raid0/llm/tmp/rtg22-grant-unfiled-20261109.md).** [no-belief: tooling-repair]
      · section: 2026-11-05 operator-adhoc follow-ups (operator-adhoc-ops-20261105 wrap-up)
- [ ] **INTAKE-VALIDATE-86 — `bash scripts/validate/validate_intake.sh` reports 86 dangling cross-reference errors in `research/intake_index.yaml` (found 2026-11-09).** They pre-date and are unchanged by the class C correction verdicts (same 86 with and without that change). Resolve or explicitly decline each dangling reference; DONE WHEN the validator exits 0. [no-belief: tooling-repair]
      · section: 2026-11-05 operator-adhoc follow-ups (operator-adhoc-ops-20261105 wrap-up)
- [ ] **WG-TOOLPERM-DRIFT — worker_general web exposure: `executor.py:159` ROLE_PERMISSIONS grants `web`, the registry row says `web_access: false`.** Trace which source the production chat and REPL path enforces for worker_general. Make the other agree with it, or document why they differ. Code reading only. Owner workspace-f2. ✅ 2026-11-11 Traced: production enforces model_registry `tool_permissions`; executor.py ROLE_PERMISSIONS is legacy, off the serving path. Reconciliation (LEGACY note, deny-default) [moved: TOOLPERM-DENY-DEFAULT]. [no-belief: code trace, no measurement]
  - *(workspace-f2 2026-11-11.)* Traced. Production enforces `model_registry.yaml` `roles.*.tool_permissions` through `src/registry/production.py:53`, then `load_permissions_from_registry` (`src/registry/tool_registry.py:370`), then the cascading policy. `executor.py` ROLE_PERMISSIONS is legacy, off the serving path; its only consumer is a `stack_commands.py:2853` print. worker_general resolves to 26 tools with no web.
  - Wider finding: a role with no `tool_permissions` gets an empty policy chain, so ALL 65 tools, including `run_shell`, `http_post` and `python_eval`. 13 of 15 roles are in that state; only frontdoor (36) and worker_general (26) are restricted. Operator decision 2026-11-11, after a corrected count: **deny unlisted roles plus explicit per-role allowlists**, via TOOLPERM-DENY-DEFAULT below. [no-belief: code trace, no measurement]
      · class: non-inference
      · section: 2026-11-05 operator-adhoc follow-ups (operator-adhoc-ops-20261105 wrap-up)
- [ ] **AGENTFILE-INJECT-DEPLOY — deliver the measured agent-file operating point to worker_general and architect_general in production.** Before this change, no production path gave a local model any agent file: `agent_file_compression_operating_point` was validated, never applied (trace 2026-11-12). Operator decision 2026-11-12: wire it for both roles.
  - **External gate:** production relaunch (Pipeline relaunch queue item 1) plus the `contention_matrix.yaml` refresh; lands with TOOLPERM-DENY-DEFAULT. Signed package backup: `/mnt/raid0/llm/tmp/toolperm-deny-default-signed-20261111.patch`.
  - Code is landed on epyc-orchestrator 440ed243c, behind `agent_file_injection`, which defaults OFF (flag-off prompts are byte-identical; this is tested):
    - `src/config/agent_files.py` `resolve_agent_file`: an explicit per-role value only;
    - `src/prompt_builders/agent_file.py`;
    - injection in `builder.py:267` and `:696`, `chat_pipeline/direct_stage.py:139` and `chat_delegation_reports.py:98`;
    - role allowlist `ORCHESTRATOR_AGENT_FILE_ROLES`, default `worker_general,architect_general`.
  - Signed package, still to do, landing with TOOLPERM-DENY-DEFAULT after the production relaunch:
    1. model_registry.yaml: worker_general gets `agent_file_compression_operating_point: aggressive`; architect_general gets a provenance note, re-measured on Qwen3.8-Flash-Next v3c 2026-11-12 (the old value came from Qwen3.5-122B). Keep the per-server copies near yaml ~2064 and ~2125 consistent.
    2. DONE 2026-11-13: the AFC-Q36-AGENTFILE-CTX-REFUSAL directive is ratified on main (a81fc882e). The deployed aggressive variant is byte-identical to the measured file.
  - [ ] Enable and land the signed package: steps 1-4 above (registry value + provenance note, optional AFC-Q36-AGENTFILE-CTX-REFUSAL directive, `ORCHESTRATOR_AGENT_FILE_INJECTION=1`, reload at the inference owner's boundary). Blocked on the production relaunch (matrix refresh, queue item 1).
  - Owner workspace-f2.
      · class: non-inference
      · roll-up: children carry the work
        · class: non-inference
      · section: 2026-11-05 operator-adhoc follow-ups (operator-adhoc-ops-20261105 wrap-up)
- [ ] **LINEUP-CTX-DEPTH-CURVE [inference] — after the NEXT production kernel promotion (v11), measure decode versus context depth for the three lineup models.** Models: Qwen3.6-35B-A3B Q8_0, Qwen3.8-Flash-Next UD-IQ4_XS, Qwen3-VL-30B-A3B Q4_K_M.
  - Why: INF-85 W3 r3 (2026-11-11) published tg128 at depth 0, single stream, 96t, no MTP: 57.01, 25.59 and 84.42 tok/s. That is a best case, not serving throughput.
  - Gated on the v11 promotion: operator 2026-11-11, "we'll do the context-depth curve after the next production kernel promotion". Do not run it on v10.
  - When it runs: P-BENCH-1 with `-d` depths of roughly 0, 4k, 16k and 32k, n=10, quiet-host.
  - Owner workspace-f2.
      · section: 2026-11-05 operator-adhoc follow-ups (operator-adhoc-ops-20261105 wrap-up)
