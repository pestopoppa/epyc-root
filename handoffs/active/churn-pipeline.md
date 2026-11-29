# Churn Pipeline — dispatcher, backlogs, rows

**Status**: ACTIVE — split out of `coordination-and-churn-pipeline.md` on 2026-11-09 (RTG-34, operator decision "Split out churn, trim rest"); the dispatcher, backlog-generator and rowflow defect list.
**Domain**: routing-and-optimization
**Owner**: Pipeline (Pipeline Management)
**Scratch**: `/mnt/raid0/llm/tmp/compute-flags/` (runtime), `/mnt/raid0/llm/tmp/ws58-*` (scratch; reclaim at wrap-up)
**Back-pointer**: split from [coordination-and-churn-pipeline.md](coordination-and-churn-pipeline.md#track-churn-pipeline) (`## Track: churn-pipeline`, folded there 2026-11-02 from the former `churn-pipeline.md`, row RTG-62). Split justification (handoff-index-authoring.md rule 5): a different owner (Pipeline, not the coordination plane) and a first screen that no longer answered "what next?". Body moved verbatim; every box kept its text and ID.
**Created**: 2026-11-01 (ws58) · **Split**: 2026-11-09
**Parent index**: [routing-and-optimization-index.md](routing-and-optimization-index.md)

> Folded from `handoffs/active/churn-pipeline.md` @ `b1bf3f3f7ade` on 2026-11-02 (BRF-T1-F18, route 1a, operator D1/D5; retired row RTG-62 → RTG-34). Body moved verbatim, headings demoted two levels to nest under this track; every open and closed box kept its text and ID.

### Churn pipeline — dispatcher, backlogs, rows (ws58, opened 2026-11-01)

**Row**: RTG-100 · **Index**: routing-and-optimization-index.md · **Owner**: ws58 (calendar owner) · **Scratch**:
`/mnt/raid0/llm/tmp/compute-flags/` (runtime), `/mnt/raid0/llm/tmp/ws58-*` (scratch; reclaim at wrap-up)

The backlog-churn pipeline: `scripts/coordination/handoff_sessions.py` (dispatcher), `backlog_gen.py`, `rowflow/`,
`churn/`, `GOAL-codex-gen.md`. Canonical flow: `docs/guides/agent-workflows/backlog-churn-flow.md`. This is NOT the
session bus (`session-bus-thin-dispatcher.md`, RTG-34): operator guardrail 2026-11-01 — keep this handoff small.
**Deletion-first (operator guardrail, 2026-11-01).** Every item must REMOVE more than it adds (code paths, files, prompt
text, states, agent steps). Before building an item, its line here says what it deletes or replaces; an item that only
adds is merged into `handoff_sessions.py` / `rowflow.py` or dropped. No new daemons, buses, registries or lock types.
Net line count of `handoff_sessions.py`, `backlog_gen.py`, `rowflow/`, `churn/` and the number of running pipeline
processes are reported at each wrap-up and must go down or stay flat.
#### Dispatcher reliability from intake-2603 (dsh-superagent prototype; operator approved "All four" + DSH-5, 2026-11-01)
_Filed from `research/deep-dives/intake-2603-dsh-superagent-prototype.md` (`intake-2603#record`). Adopt the patterns,
not the component. Operator acknowledged the `scripts/coordination/**` code merge under ratified D9 (2026-11-01).
Owner: the `handoff_sessions.py` dispatcher (ws58). Zero compute._
#### Churn AI-free mechanization (2026-11-01; operator approved CAF-1..7 with the D9 acknowledgement)
#### Open at 2026-11-01 wrap-up (ws58)
- [ ] **CAF burn measurement**: tokens per completed task before/after CAF-1..7 via `churn/tokens_per_task.py`.
#### Typed decisions and Super-agent patterns from intake-2604/2615 (ws58 intake 2026-11-02; operator approved "Approve, go to Stage 4", D9 acknowledged for scripts/coordination)
- [ ] **JEV-3** [M] REPLACE the regex failure classifier (`rowflow/publish_row.py:82-104`, `UNKNOWN-FAILURE-CLASS`) and `handoff_sessions.work_state` regexes with the local native `src/typed_decisions/` path (TD-29: 18/18) returning a named label plus named park/stop reasons; replay of saved `dryrun/*/FAIL-*.json` is a regression check only, no new accuracy study (intake-2604#record). removes: `_UNIT_RE`/`ADV_RX`/`OWN_TASK_RX` regex classification, the UNKNOWN-FAILURE-CLASS fall-through, unnamed MAX_FAILS parking. Status 2026-11-02 (absorbs the deferral note): replacement commit 7b2b40b42 is kept but uncalled; the 1.5B native replay was unusable (constant answers, confidence 1.0) — re-run the replay with the served worker model before wiring the call.
#### 2026-11-02 wrap-up (ws58)
- [ ] **Sessions over-prepare instead of publishing**: measure per session over 48 h the rows PUBLISHED vs preparation artifacts written (packets, PREDECLARATION.md, dry-runs); any preparation step that produced no published row in 7 days is cut from the dispatcher's path. Done when the ratio is reported and at least one step is removed or justified.
- [ ] **RTG-18 graph checkbox-parse bug**: graph shows open=0, file has 12 open boxes.
- [ ] **Sub-quarter packing**: rows sized under one CPU quarter are not packed several-per-quarter, so quarters idle while sub-quarter rows queue (the packing agent that handled this was stopped). Owner: pipeline-mgmt. Next step: have the calendar keeper's grant writer bin-pack sub-quarter rows per `.claude/skills/inference-backlog-scheduling/` and prove it with a `queue_status.py` before/after. No packing handoff exists in `handoffs/active/` (searched 2026-11-17), so the box stays here. [too-big: grant-writer change spans the calendar keeper and the compute-filler policy, owned by workspace-58, and needs its sign-off before pipeline-mgmt edits it] [no-belief: scheduling-defect]
- [ ] **Rows published with a non-inference payload as compute rows** (e.g. gitnexus analyze held all 96 cores).
- [ ] **Row estimate_s vastly overstated**: fix estimator. Progress 2026-11-10: `eeb1a40b3` books by one booking duration (`book_s`), which bounds the overbooking, but the estimator itself is not fixed; box stays open.
- [ ] **PIPE-EVE-CHURN-UP-RUN** Run `churn_up.sh` with clearance so the watchdog guard and core.bare watcher start. [no-belief: tooling-repair]
- [ ] **PIPE-EVE-RAM-MARGIN** Raise RAM margin from 64 to 100 GiB with `ram_gib` injection. [no-belief: tooling-repair]
- [ ] **PIPE-EVE-VALIDATOR-REFS** Resolve the dangling validator cross-references (85 at the last count). [no-belief: tooling-repair]
- [ ] **PIPE-EVE-C6-WIRE-WT** Remove `worktrees/c6-wire-20261109` once its untracked `.tmp-c6-tests/` is cleared; bf94b0965 is landed, the gate says DIRTY. [no-belief: tooling-repair]
#### Stop-everything, disk reclaim and runbook (2026-11-02 afternoon, ws58)
- [ ] **1 half-cleaned worktree dir remains**: `/mnt/raid0/llm/worktrees/noninf-20260924/` (scratch dirs evl42, inf41, landing, qscorer, recompile, rtg09, rtg16 ...; not a registered git worktree). 2026-11-17 verified: `vgpr-compiler-ab-20260915`, `fix-pii-hook-numeric-json-20261021` are gone. Operator OK needed to remove it (nothing deleted here).
- [ ] **Dirty/unlanded trees under `tmp/` and `autokernel/` never processed** by the reclaim.
#### 2026-11-17 findings (pipeline-mgmt)
- [ ] **KEEPER-DRAIN-HOLDS-GPU** A multi-quarter row needing gpu-quiet+q2+q3 (inf75 W3) put the keeper into DRAIN for ~5.5 h, idling the MI210 (12:45–13:46Z) while six GPU-only rows were ready. Worked around by republishing W3 at rank 90. Fix: let a drain admit rows on resources the drained row cannot use yet, or cap drain length. Needs D9-ack. [no-belief: tooling-repair] — 2026-11-18: BACKFILL-IF-FITS already in rowflow plan(); 11-18 07:11Z idle was an empty CPU queue, not the drain. Pinned by tests in f4c8e4618; still check the original W3 GPU case. 2026-11-18 recurrence: CPU targets rka-a3b48-d-remeasure (mq2) + akx-all-13a (host) blocked by c15-fold-cpu until 21:54Z; drain held MI210+q3 ~6 h, c14-fold-gpu-r2 waited; cleared only when AK reranked the rows. Trace in /mnt/raid0/llm/tmp/pm-drain-gpu-20261118/.
- [ ] **JANITOR-QH-UNBOUND** `JanitorQuietHostSkip::*` (4 tests) fail with `QH: unbound variable` on clean origin/main (found 2026-11-18 during 935c42fe2); not in the deploy gate. Fix disk_janitor.sh / the test fixture. [no-belief: tooling-repair]
- [ ] **KEEPER-FAST-COMPLETE-FLAG** Flag `.complete rc=0` rows that end implausibly fast against their estimate (c12 r1 completed in 5 s vs 7 h; filler_run15 records futility exits as complete). Needs D9-ack (keeper side; engine is frozen). [no-belief: tooling-repair]
- [ ] **ROWLINT-DECLARED-THREADS-IGNORED** publish_row overwrites a spec `declared_threads` with the launcher scan (`launcher_threads`, rowflow.py ~L946); a job that computes `-t` at runtime (rka-a3b48-d-remeasure-20261118, 2026-11-18) reads as "threads unknown" and a justified timing row is refused. Either honour `declared_threads` when no scanned evidence exists, or make the refusal say "declared_threads is not evidence; put -t N / OMP_NUM_THREADS=N in launch.sh".
- [ ] **QSTATUS-GPU-QUIET-LABEL** queue_status prints "measured gpu-quiet=0% IDLE-HELD" for a GPU row that was 36% busy (codemode-ab-v2-27b-gpu-20261118, 2026-11-18); the figure is a token sample, not GPU utilisation, and drove a false idle-hold report. Show measured GPU util/VRAM or rename the field.
- [ ] **AUTONOMY-DIGEST-REVIEW** Per-turn Codex activity digest for the operator (commits, rows published, flagged promotion/production/human-only paths touched); the operator lacks visibility into Codex sessions (2026-11-18). Covers REPORT.md R7. [no-belief: tooling-repair]
- [ ] **HITL-R4-FRESH-CEILING** REPORT.md R4: apply the 15M token ceiling only to fresh threads; on a breach of a resumed thread, rotate fresh first. Pin with a test (HS-FRESHNEXT covered event resumes only). Needs D9-ack. [no-belief: tooling-repair]
- [ ] **HITL-R6-IDLE-NUDGE** REPORT.md R6: IDLE-WHY "no runnable row" >= 30 min on a bin with stale-blocked BACKLOG rows → bus-nudge the owning session, once per bin per 2 h. Needs D9-ack. [no-belief: tooling-repair]
- [ ] **HITL-R8-USAGE-RESUME** REPORT.md R8: auto-clear passed `paused_until` and restore width from `width_cap`; never raise `pace_multiplier`. Needs D9-ack. [no-belief: tooling-repair]
- [ ] **HITL-R9-BOUNDARY-PROMPT** REPORT.md R9: add the standing "file results, update handoffs, wrap-up, review unticked tasks" line to the end-of-turn prompt; index rows PREPARE only. [no-belief: tooling-repair]
- [ ] **HITL-R12-LANE-CONFLICT** REPORT.md R12: when two rows block on one grant, keep the running step-resumable row and requeue the other at the same rank; never when the waiter is a champion correctness gate. Gated on a week of AUTO-* logs with no operator reversal (REPORT §6). Needs D9-ack. [no-belief: tooling-repair]
- [ ] **KEEPER-RESIDENT-TENANT-ACCOUNTING** bb's embedder_gpu bring-up goes as a gpu-quiet row with a `resident_after` declaration. Add keeper resident-tenant accounting: a VRAM budget that subtracts declared resident tenants, plus a "measured with resident" tag on GPU rows so timing rows are labelled. Needs D9-ack (keeper side). [no-belief: tooling-repair]
- [ ] **PLACEMENT-DECLARE-ONLY-COST-BASED** Declare-only placement contract plus cost-based placement (D9 approved earlier; box stays open).
#### Containment learnings from the Fractal design (2026-11-07, operator: "learnings for the general churn pipeline — you should own those")
### Backlog
- [ ] **TASKFLOW-STAGE1** [non-inference] Taskflow Stage 1: build the redesigned dispatcher per /mnt/raid0/llm/tmp/dispatcher-redesign-20261119/DESIGN.md (Fable audit: current dispatcher bought 82 verdict ticks for 11.6B tokens).
- [ ] **HS-STAGE-C** [non-inference] Handoff standard Stage C (spec /mnt/raid0/llm/tmp/dispatcher-redesign-20261119/HANDOFF-STANDARD.md): content rewrites of failing boxes so the lint-OK canary reaches 45 percent (Stage B left it at 21.6), LLM proposals as NEEDS-OWNER children, compaction, generated index rows, ratify package for human-only docs.
#### Pipeline-mgmt 2026-11-19..20 landed work
- [ ] **RTG100-HS-C6-DROP** [non-inference] Drop the hand-written index rows once generated rows meet the C6 criteria (7 days at or above 90 percent; first sample 86.7 percent, not met).
- [ ] **RTG100-OWNER-ROLES** [operator-decision] Operator decides the owner-roles proposal (coordinator, pipeline-mgmt, thin autokernel, speech, reserved harness stub); 3 role-file drafts sit on local branch pm-owner-roles, unpushed (docs/design/owner-roles-*-20261120.md).
- [ ] **RTG100-GENFILE-HOOK-REFUSE** [non-inference] Flip the generated-index-file pre-commit hook from warn to refuse one week after it went live.
- [ ] **TF-ACCEPT-CD-CLEANUP** [non-inference] Deterministic cleanup of `cd X &&` acceptances in box briefs: rewrite to worktree-relative commands (86 committed + 56 uncommitted briefs fail rule f).
- [ ] **TF-DUPID-HS4** [non-inference] Resolve the duplicate box ID HS-4 (x3 occurrences) in harness-program: give each a unique ID and fix gate references.
- [x] **TF-DUPID-KPF-18-0D** [non-inference] Resolve the duplicate box ID KPF-18.0d (x4 occurrences) in kv-cache-program. ✓ 2026-11-29 [KPF-18.0d duplicates closed]
- [ ] **TF-DUPID-KPF-64-3** [non-inference] Resolve the duplicate box ID KPF-64.3 (x2 occurrences) in kv-cache-program.
- [ ] **TF-DUPID-DCP6** [non-inference] Resolve the duplicate box ID DCP-6 (context-and-token-economy and autopilot-program both carry one) so each is unique.
- [ ] **CODEX-BFCL-CJ3D-REPUBLISH** [non-inference] Republish codex-bfcl-cj3d-supported-27b-v1-20261120 with a measured estimate: the unmeasured estimate gave a 52 h grant on 8 cores; use about 4-6 h, a full quarter, max_window about 12 h, and re-raise when the codex lane has budget.
- [ ] **KEEPER-GRANT-CAP** [non-inference] Keeper cap: a maximum grant length for non-resumable rows, plus a warning on unmeasured estimates (origin: 52 h grant on 8 cores from an unmeasured estimate).
- [ ] **KEEPER-QUIET-GUARD** [non-inference] Add the quiet_guard_regions spec field so contention-guard rows stop showing as UNDERUSED in the keeper.
- [ ] **AKPL-P0** [non-inference] AK parallel loop P0: instrument the tail (per-stage durations and lock wait into RESULT) and build estimate-from-history (per-family runtime percentiles, p75 x 1.25, overrun flag above 1.5x) consumed by row_scaffold.py. Design: docs/design/autokernel-parallel-loop.md §4.
- [ ] **AKPL-P1** [non-inference] AK parallel loop P1: gate evaluator + verdict filer. Pure function RESULT.json + graph_kld_policy.json + bench floors + PPL contract -> verdict.json (PASS/FAIL/NOISE/FUTILITY with gate id, thresholds, observed values), no LLM; wired to watch_rows.sh/runend.py. Design: docs/design/autokernel-parallel-loop.md §4.
- [ ] **AKPL-P2** [non-inference] AK parallel loop P2: row-chain scaffolder + auto-republish. One candidate record -> build/oracle/timing/fold-check rows with lineage, supersedes and gate: deps; successor emitter on cap/rule change. Design: docs/design/autokernel-parallel-loop.md §4.
- [ ] **AKPL-P3** [non-inference] AK parallel loop P3: tail split (AK-TAIL-SPLIT) via rowflow. Lanes emit candidate records, the chain scaffolder publishes rows, the keeper packs them; only advance_champion CAS and the quiet timing row are exclusive; stale-lane rebase-and-recheck replaces redraw; --workers 1 legacy path kept. Design: docs/design/autokernel-parallel-loop.md §4.
- [ ] **AKPL-P5** [non-inference] AK parallel loop P5: hand-back verifier + failure classifier. Mechanical handback-checklist.md; AK-FAILRULE-1 taxonomy as rules with a cheap-model fallback; harness failures auto-routed to the pipeline inbox. Design: docs/design/autokernel-parallel-loop.md §4.
- [ ] **AKPL-P6** [non-inference] AK parallel loop P6: decision-needed detector. Unresolved gate:/hold/cap -> draft 3-option package for the owner to send. Design: docs/design/autokernel-parallel-loop.md §4.
- [ ] **TF-EARLY-END-CENSUS** [non-inference] Count the taskflow units in canaries r8a-r8g whose worker ended before its wall cap with an empty or partial diff and no verified verdict, and how many were re-run by hand, then apply the brief's build-or-decline rule to a typed resumable end state in dispatch.py that select.py re-admits (intake-2942 deferred-call resume, intake-2950 timer per parked unit, intake-2946 progress written by the harness rather than the worker)

> **2026-11-29 Compaction Note:** Closed checkboxes (`102`) and historical prose/tracks were archived verbatim to [`../archived/2026-11-pre-reset/churn-pipeline.md`](../archived/2026-11-pre-reset/churn-pipeline.md). All active open boxes below are preserved intact (including multi-line wrapped text).
