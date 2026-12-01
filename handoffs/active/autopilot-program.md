# AutoPilot: Continuous Recursive Optimization
**Row**: RTG-02
**Domain**: routing-and-optimization

> **Fold destination** (BRF-T7-F12, BRF-T7-1, route 1b, 2026-11-03): every former handoff of this plan target is a `## Track:` with its own gate marker: `autopilot-program`, `autopilot-sequential-allocation` (rows EVL-04 retired into RTG-02). The former `autopilot-program.md` body is `## Track: autopilot-program`; tracks those handoffs already had are lifted verbatim after their owner.

> **Fold destination** (BRF-T1-F20, BRF-T1-1, route 1a, 2026-11-02): renamed from `autopilot-continuous-optimization.md`; absorbs 11 handoff(s) as `## Track:` sections at the end of this file (`autopilot-dashboard-fidelity-audit-2026-07-22.md`, `autopilot-decision-plane-audit-2026-07-22.md`, `batched-edit-parallel-apply.md`, `bep-dcp-falsification-harness.md`, `evidence-plane-event-sourcing-and-narrative.md`, `evidence-plane-instrument-repair.md`, `evidence-plane-ledger-and-sequential-verdicts.md`, `loops-and-dashboards-audit-2026-07-05.md`, `objective-task-rate-goodput.md`, `orchestration-robustness-audit-2026-07-11.md`, `scaffold-autopilot-cost-lever-deployment.md`). The body above the first track is the former `autopilot-continuous-optimization.md`.

**Scratch**: `/mnt/raid0/llm/tmp/codex3-apme3-p66-checkpoint-20261031/` (checkpoint metadata scratch) · `/mnt/raid0/llm/tmp/ap-w66-preserve-quality-20261128` · `/mnt/raid0/llm/tmp/ap-w66-preserve-currentboot-20261128.ppQM6w1l` · `/mnt/raid0/llm/tmp/ap-w66-preserve-quality-20261128-r2`

> **Current checkpoint — 2026-09-25.** AutoPilot remains intentionally stopped; inference resources are operator-owned. Production baseline evidence is ratified on the frozen v10 kernel. Any restart remains a separate explicit operator action. The immediate research-intake path freezes the existing EPYC replay inputs under **AP-DGM-PROV**, runs the Shinka-style control in **SEQ-SHINKA-1**, and only then adds DGM/HGM formulas under **AP-DGM-SEL**. No selector, objective transform, or autonomous-science result has production authority.

> **Compaction boundary.** Completed implementation history, dated runtime checkpoints, and the full pre-compaction ledger moved to [the 2026-06-21 through 2026-09-25 history sibling](../completed/autopilot-continuous-optimization-history-2026-06-21-through-2026-09-25.md). Earlier history remains in [the through-2026-06-20 sibling](../completed/autopilot-continuous-optimization-history-through-2026-06-20.md). This active file retains every open task and the context attached to it.

**Created**: 2026-03-08
**Updated**: 2026-09-25
**Location**: `epyc-orchestrator/scripts/autopilot/`

**Priority**: MEDIUM — T6 inference-ready (rank 58), 110 open but autopilot is intentionally stopped and restart is a separate operator action.

> **2026-11-29 Compaction Note:** Closed checkboxes (`314`) and historical prose/tracks were archived verbatim to [`../archived/2026-11-pre-reset/autopilot-program.md`](../archived/2026-11-pre-reset/autopilot-program.md). All active open boxes below are preserved intact (including multi-line wrapped text).

## Track: autopilot-program

### Backlog
- [ ] **AP-POSTREBOOT-ALF-SMOKE** [inference] After the host reboot, run the ALFWorld-only AgentBench smoke: 5 episodes, AgentRL controller plus one worker, a local role served by llama-server via tool calls, no Redis (post-reboot sequence step 1; gated on the host reboot, an external event with no box).
      · done when: 5 episodes complete with a filed verdict.json, or a recorded failure naming the failing layer (controller, worker, tool-call path)
      · gate: none
      · owner: autopilot-backlog-session
- [ ] **AP-POSTREBOOT-LH-RUN** [inference] Run the Life-Harness evolve-from-scratch run on ALFWorld (about 710 solver episodes, 6 rounds; solver Qwen3.6-35B-A3B, improver the served architect model via the loopback proxy) BEFORE the Autopilot hold is lifted; book as measured rate x units + 25% (post-reboot sequence step 2).
      · done when: 6 rounds complete with per-round R4 decision records and the sealed TEST score filed, or a recorded stop naming the rule that failed
      · gate: AP-POSTREBOOT-LH-RIGOR, AP-POSTREBOOT-ALF-SMOKE
  - 2026-11-23 (main session) launch defaults, operator may override: size is about 1,010 solver episodes, not 710 (the extra 300 are the fresh-parent and disjoint-accept evals R1/R2 require); accept bar `--min-gain 2 --max-p 0.2` (an exact paired test), not the shipped +1, which on 50 tasks is within noise; `<W>` set from the solver's `-np` at booking. Smoke form: our `cli.py smoke --episodes 5` (35B-to-ALFWorld tool-call path); the AgentRL-controller form was classifier-denied for the subagent on 2026-11-23. The operator then ran `agentrl --help` themselves, and it works (controller v0.2.0, default port 5020). So the smoke row may add the controller form (`agentrl controller`, then the AgentBench `prepare_configs.py` step, still unexercised) under the operator's row launch.
  - **2026-11-23 PARKED / OPTIONAL (operator decision).** The full ALFWorld Life-Harness run is no longer on the path to the relaunch: the Life-Harness harness-optimization ideas are distilled into the Autopilot proposers instead (box AP-LH-DISTILL, done; ALFWorld as a small rotating EvalTower slice under AP-ALFWORLD-SUITE). This row stays filed so the run can still be launched on demand (AP-POSTREBOOT-LH-RIGOR code and the launch recipe above remain valid); nothing waits on it and no booking should be made unless the operator asks. [no-belief: operator decision]
      · owner: autopilot-backlog-session
- [ ] **AP-ALFWORLD-SUITE** [non-inference] Non-inference build plus a later inference slice: add ALFWorld as a small rotating EvalTower suite slice, using the Life-Harness native ALFWorld environment and loopback proxy from scripts/harness/life_harness/ (operator 2026-11-23; replaces the full Life-Harness run). The adapter is a non-compute build tested with fakes; the one 5-episode live slice is a later inference step booked as its own row after the smoke.
      · done when: an ALFWorld suite adapter for EvalTower lands (orchestrator commit SHA recorded) with fake-based tests passing, and one 5-episode live slice is filed with a verdict.json
      · gate: none
  - 2026-11-23 (audit follow-up) gate removed: the adapter build needs no compute and nothing in it waits on the smoke. The one 5-episode live slice in the done-when still follows AP-POSTREBOOT-ALF-SMOKE (it needs the smoke's proven ALFWorld tool-call path and is booked as its own inference row after it). [no-belief: gate correction]
  - 2026-11-23 BUILD DONE, box stays OPEN (live 5-episode slice pending AP-POSTREBOOT-ALF-SMOKE). Orchestrator commit `2a04aaf7` on main (rebased from `dd8a28ac` onto `4c07ffd5`). New `scripts/autopilot/alfworld_suite.py` (draw, subprocess runner, standalone CLI) and `scripts/autopilot/alfworld_episode_driver.py` (runs INSIDE the Life-Harness py3.10 venv, stdlib only, reuses AgentBench's env wrapper, task instruction text, `process_action` matcher and `take_action` tool; subprocess boundary = request JSON in, JSONL row per episode out); wiring in `eval_tower.py::eval_t1` and `actions._bsv2_seal_alfworld_test_split`. Flag `autopilot_alfworld_suite` (`AUTOPILOT_ALFWORLD_SUITE`, default off; FeatureSpec, `runtime_flags.spec.yaml`, `HOT_SWAP_FEATURES`, `program.md` Tier 2b row, chapter 01 row). Decisions: (1) DRAW = N (default 5) episodes from TRAIN `train_valid` only, never `new_std` (`draw_slice` raises on any other split), seeded stratified round-robin over the six task types, seed = hash(base seed, core rotation index) so paired arms share games inside a rotation block and the slice rotates between blocks, BSV-2 proposal/sealed qids skipped; (2) SCORING = env `won` = 1, else 0; statuses use the R4 vocabulary (`completed`, `solver_limit` = step cap / wall / context refusal, `candidate_error` = same action 3x, `infra_error` = endpoint or env failure, never scored); (3) BUDGETS = 30 model turns and 600 s per episode, batch wall n x 600 + 120 s, own-process-group kill on expiry, rollouts (= episodes) as the R5 unit; (4) ROUTING = the orchestrator API `POST <tower url>/v1/chat/completions` with client tool `take_action` (`AUTOPILOT_ALFWORLD_ROLE` -> `x_force_role`), `AUTOPILOT_ALFWORLD_ENDPOINT` overrides it, e.g. the Life-Harness solver loopback proxy `http://127.0.0.1:8400/v1` (`scripts/harness/life_harness/proxy.py`) for a bare llama-server; (5) REGISTRATION = qids `alfworld:<split>:<index>` (the Life-Harness `<split>:<index>` namespace with a suite prefix), rows in partition `alfworld` carry `status` and sit in `question_results` where `bsv2_accept_rigor` and the paired gate read them, every `new_std` qid joins the sealed set (R3), the T1 `core_id` gains `_alfw<n>_<hash>` (flag off: no draw, no rows, no new core_id, no details key); (6) the slice is OUTSIDE the scalar quality/speed aggregate on purpose (n=5 moves a rate by 0.2 per episode and its wall clock would pollute the speed objective), so no trial is kept or reverted on it alone. Tests: `tests/unit/test_alfworld_suite.py` 42 pass (real driver subprocess against a fake env adapter and a loopback fake model; no real env, no model), with test_features, test_runtime_flag_spec, test_config_applicator 162 pass. One no-model `smoke_alfworld.py` run in the venv confirmed the subprocess boundary (real reset, step, close on all six task types, 10 s); the real `AgentBenchAdapter` also loaded under the py3.10 venv (task text 1419 chars, `process_action` matched). Not run: a train-game env reset through the driver, and any model call (live-slice row). LIVE SLICE COMMAND (inference row, after the smoke has the solver served with `--jinja` and the 8400 proxy up): `cd <orchestrator checkout containing 2a04aaf7> && AUTOPILOT_ALFWORLD_ENDPOINT=http://127.0.0.1:8400/v1 AUTOPILOT_ALFWORLD_WORK_DIR=/mnt/raid0/llm/tmp/alfworld_suite python3 scripts/autopilot/alfworld_suite.py --out <row results dir> --seed 42 --rotation 0` (writes `slice_result.json` with success rate, episodes/hour, tokens/episode and the status split; exit 0 all verdicts, 6 any `infra_error` = re-run not score, 2 no slice drawn; 5 x 600 s worst case, book from the smoke's measured rate x 5 + ~25%). [no-belief: build/landing]
      · owner: autopilot-backlog-session

## 2026-11-09 audit refresh
- [ ] **AP-HOLD-RELEASE-REVIEW** (added 2026-11-09): Immediately before the operator lifts the Autopilot hold, re-review every box that waits on the hold. Re-read each box's premise against the then-current kernel, lineup, era and code before any run is armed; tick, rewrite or close as needed. Boxes to re-review:
  - **RTG-02 (this file) NEEDS-RUN boxes:** AP-27, BSV-2, BSV-3, AP-19b, AP-29, AP-48, AP-WM-1b, AP-CH-2, BT-5b, AP-54b, AP-56, AP-70, AP-DGM-PROV, AP-DGM-SEL, SEQ-SHINKA-1, AP-55-ARM, BEP-2, DCP-6-AP, W8, W8b, real_suite_v1 discriminability, W6f, W5 regime-profiled offered load, SEQ-3.
  - **RTG-09:** DAR-LAT-1, DAR-LAT-2, DAR-LAT-3, DAR-LAT-3i, P3-3, P3-4, LRC-1, TD-28, P4-2.
  - **EVL-47:** VB-AP-FIRST-CYCLE, VB-AP-SPINUP-AP3-SCOPED, VB-CANARY-B-FRONTIER, SC14-B, VB-AP70-ROTATION-READ, P1-PHASE2, and the Autopilot half of VB-REFOCUS-NONEMPTY-READ-PROOF.
  - **Restart-preconditions checklist (from the 2026-11-09 audit; each must be re-proved at hold-lift):**
    - [ ] **W-11** Operator explicitly lifts HOLD (P0.1) AFTER the next production kernel promotion + stack reorg.
    - [ ] **W-12** `verify_llama_cpp.sh` + `verify_kernel_store.sh` pass; served binary proven by digest/ggml linkage (`verify_ggml_linkage.sh`), VRAM sampled during GPU roles.
    - [x] **W-13** PaddleOCR-VL entered into the production stack for table regions, with ODL kept for everything else. This is box [PIP02-PADDLE-STACK-ENTRY](knowledge-pipelines.md), owned by pipeline-mgmt. Operator directive, 2026-11-10: AFTER the v11 production kernel promotion, BEFORE the Autopilot relaunch. That box must be ticked before HOLD is lifted. [no-belief: operator sequencing directive] ✓ 2026-11-29 [duplicate of canonical PIP02-PADDLE-STACK-ENTRY in knowledge-pipelines.md]
    - [ ] **W-14** Registry/launch_manifest lineup final; worker_fast, eval_batch_frontdoor, embedder `extra_recipes` resolved; literal `llama.cpp/build/bin` paths and ik_llama launcher text removed or proven unused.
      - *(2026-11-09, apr2-stack-ready: PARTIAL, not ticked)* Consumers traced and the diff prepared, not applied (the master registry is a stack-change source needing one operator signature; launch_manifest.yaml and orchestrator_stack.py are pinned by `stack_priors.yaml` `source_artifacts`, so even a comment edit needs a priors regeneration in the same commit). Package: `artifacts/analysis/stack-ready-kernel-store-paths-20261109/` (`01-research-master-registry.patch`, `02-orchestrator-text.patch`; both `apply --check` clean). Findings: `runtime_defaults.binaries.base_dir` is dead (every consumer overrides it from the kernel store); the seven `command_templates` literals are LIVE through `RegistryLoader.generate_command` (`src/formalizer.py:242`) and run the frozen tree's in-tree build, which still holds v9; orchestrator `70dbf5ea` adds a `{llama_bin_dir}` placeholder (store-resolved, inert until a template uses it) and the master patch switches the templates to it; the `optimal_gpu_serving.binary` build-hip paths are dated measurement records of what ran and stay. Also found, not fixed: `scripts/graph_router/reembed_episodic_store.py:44` hardcodes `llama.cpp/build/bin/llama-server`; `scripts/lib/executor.py:80,101` and `executor_paths.py:45,106` carry dead fallbacks. Remaining: operator signs the package inside the post-promotion stack-change; `launch_manifest.yaml` text goes through priors regeneration. [no-belief: partial, no measured claim] [2026-11-09 wrap-up verification: `70dbf5ea` is an ancestor of epyc-orchestrator origin/main; box state unchanged — landing is code only, acceptance still as the box states]
    - [ ] **W-15** Journal readers shard-aware. 2026-11-09 verified: `preflight_audit.py` (`_jsonl_paths`/`_load_jsonl`, :198-222) and `restart_readiness_report.py` (imports `_load_jsonl`, :855) DO read `autopilot_journal_1.jsonl`; the audit claim they read only the frozen shard was wrong. They used their own chain-walking helper; since `918b8143` (on origin/main) `preflight_audit` and `phase_status` read via `scripts/autopilot/journal_shards.py` (JRN-5); `restart_readiness_report` keeps its helper — re-check that choice at hold-lift. restart_readiness_report, seq_readiness_report, archive_authority_report all clean.
      - 2026-11-09 (apr2 rtg02-code) JRN-5 code done: epyc-orchestrator branch `apr2/rtg02-code-20261109` `918b8143`: `preflight_audit._jsonl_paths` (and so `restart_readiness_report._load_jsonl`) now delegates to `journal_shards()`/`resolve_journal_paths()`; `phase_status._journal_shards` (used by the readiness report's phase health, previously lexicographic) uses the numeric-sorted iterator. Tests: gap tolerance, sidecar exclusion, numeric order (29 + 33 passed). Checklist item stays open: it is re-proved at hold-lift. [2026-11-09 wrap-up verification: `918b8143` is an ancestor of epyc-orchestrator origin/main; box state unchanged — landing is code only, acceptance still as the box states]
    - [ ] Brand-new era fenced via operator ratify script (the era and baseline files are human-only): baseline reseated under the new era, E20 corpus (EV19) and current kernel; multi-tier T1/T2/T3 baselines re-proved vs the 2026-08-10 ratification.
      - *(2026-11-09, apr2-stack-ready: PARTIAL, not ticked)* Era half prepared: `scripts/operator/ratify_autopilot_relaunch_era_20261109.sh` appends one `autopilot_speed` row (default id `E21-autopilot-relaunch-speed`) after E20, with kernel identity and lineup sha256 as REQUIRED arguments (never defaulted), instrument fields carried from the latest autopilot_speed row, refusal if `--from` is not later than it or if the kernel is not a registered cpu_bench era, idempotency marker, unique anchors, diff preview, `.bak`, `--dry-run/--apply/--commit`, typed operator. `--dry-run`, `--apply --commit` and the re-run no-op were exercised on a copy only; the real file was not touched. The operator runs it at relaunch. Not covered: the `autopilot_baseline.yaml` reseat (needs post-promotion measurement under the new era) and `autopilot_state.json` (`pareto_epoch_ts`, `active_instrument_eras`), which the autopilot-side era-advance path writes. [no-belief: partial, ratifier prepared and not run]
    - [ ] **W-16** SEQ gate decided (SEQ_VERDICT, SEQ_P0_2_BRIDGE) and AP-55 shadow->enforce plan; AP55 stays shadow for the first run.
    - [ ] **W-17** Planner roster policy re-decided (`start_authority_daemon.py:109-113` pins a temporary two-Codex roster).
    - [ ] **W-18** Start only via `start_authority_daemon.py` (env-gated); no bare `autopilot.py start`; no other llama-server/autopilot live.
    - [ ] **W-19** Belief ingest canary armed; first post-hook trial verified; any new write-side capture (selector menu, decoding_id, holdout; see AP-DGM-PROV decision) shipped before the first model-producing run, else AP-DGM-* stay not_evaluable.
    - [ ] **W-20** Orchestrator API reload ownership per CLAUDE.md; orchestrator at current main, loop-safety C1-C3 in.
    - [ ] **W-21** **Flags to set in the launcher env at release (operator decision 2026-11-09; all default-off, observe-only or opt-in, none set while the hold stands):** `AUTOPILOT_SELECTOR_MENU_CAPTURE=1` (AP-DGM-PROV option A), `AUTOPILOT_SELECTOR_HOLDOUT_ID` (+ `AUTOPILOT_SELECTOR_HOLDOUT_DECLARED_AT`; the holdout must be declared before the first run), `AUTOPILOT_SELECTOR_PLANNER_PROPOSAL_MENU=1` (AP-DGM-PROV option C), `AUTOPILOT_MUTATION_REQUIRE_SCREEN=1`, `AUTOPILOT_SPEED_PHYSICAL_CEILING_TPS=<value>` (the value must come from the surface roofline summed over the eval's concurrency; see RTG-02 speed-physicality note, not guessed), `AUTOPILOT_PLANNER_NUMERIC_TELL=1`. Verify each took effect in the first trial's journal row or log before counting the run.
    - [ ] **W-22** Stale journal tail row 1505 "(killed)" / trial counter state (`autopilot_state.json`) checked before the first trial.
  - **2026-12-01 (Checkpoint #51 partial — box stays `[ ]` OPEN [`overall_ready_to_lift_hold=false`] until operator lifts hold [`W-11`]; `epyc-inference-research` `871f21ef3`, `scripts/analysis/ap_hold_release_review.py`, `tests/test_ap_hold_release_review.py`, `repos/epyc-inference-research/data/c26-campaign-20261130/AP-HOLD-RELEASE-REVIEW.json`):** Audited all restart preconditions (`4 PASS`: `W-15`, `W-18`, `W-20`, `W-22`; `5 BLOCKED_EXTERNAL`: `W-11`, `W-12`, `W-13`/`PIP02`, `ERA-RESEAT`, `W-21`; `4 NEEDS_OPERATOR_DECISION`: `W-14`/`W-24`/`DRAFT-SEL-2`, `W-16`, `W-17`, `W-19` waiver under `vidya-belief-quarantine`), `17/17` Dec-01 orchestrator items + `7/7` research items PASS (all new flags default-`False`), and waiting boxes (`24/24` `RTG-02`, `9/9` `RTG-09`, `7/7` `EVL-47` archived pre-reset under `vidya-belief-quarantine`).
- [ ] **W-23** AP-27: Formalize eval tower tiers (T0/T1/T2) as RLVR verification functions with deterministic reward signals per tier (state matching, not LLM-as-judge). **2026-07-11 partial scaffold**: `epyc-orchestrator` commit `7ee919d8` adds `src/autopilot_core/rlvr_tiers.py`, a pure observe-only reward contract with T0 binary, T1 calibrated continuous, and T2/T3 process-attributed reward views plus explicit blockers for missing calibration/process evidence. **2026-07-11 export slice**: `scripts/autopilot/export_rlvr_environment.py` exports prompt-free `ap27_rlvr_environment_row.v1` JSONL from EvalResult/journal artifacts for future RL training. **2026-07-11 report slice**: `EvalResult.to_grep_lines()` emits report-only `METRIC rlvr_*` lines without changing objectives, SafetyGate, Pareto, or journal schema. **2026-07-11 journal slice**: `epyc-orchestrator` commit `69445d43` adds observe-only `eval_details["rlvr_reward"]` journal payloads from the same deterministic contract via the lower-risk main-loop journal assembly point, avoiding the HIGH-risk `EvalTower._aggregate` path. This closes the code-only tier/reward design, offline export, report-only, and journal-payload pieces; AP-27 remains open for inference-dependent Ouro integration. **Implementation plan**: See [eval-tower-verification.md](eval-tower-program.md) EV-1–EV-7. Depends on EV-4 (calibration baseline) and P7 Ouro results.
  - 2026-12-01 (Checkpoint #50 partial — box stays `[ ]` OPEN pending inference-dependent Ouro integration and EV-4/P7; `epyc-orchestrator` `main` `ddf571b2`, `epyc-inference-research` `3250f8cbb`, `repos/epyc-inference-research/data/c26-campaign-20261130/{AP27-AND-AP-ME-1.json,orch_dec01_ap27_apme1.patch}`): Landed default-`False` `autopilot_rlvr_verifiers` (`src/autopilot_core/rlvr_verifiers.py`, T0/T1/T2 deterministic bounded `[0,1]` scalar + decomposed reward signals, fail-closed infra mask, prompt-free SHA-256 digests, observe-only in `safety_gate.py` & `autopilot.py`; `145` + `79` + `188` combined pytest PASS, `0` ruff).
- [ ] **AP-ME-1 — Per-operator context budgets.** `ShortTermMemory` (AP-22) is a single ~120-line
  budget shared across the whole loop. Give each operator its own bound. Seed values from the shipped
  OpenMLE-Evo config (`OpenMLE-Evo/tts_search/configs/search/airaevo.yaml`): global
  `max_related_cards 3`; improve `ancestor_k 3` / `sibling_k 3`; crossover `2` / `2`; debug
  `max_related_cards 8`. **Offline-first**: measure current per-operator context size before changing
  anything, so the change has a baseline to beat.
  - 2026-11-02 (ws58 BRF-T3-2, RPL-AP; zero inference): **offline baseline measured; the box stays open.** Code: orchestrator `95d663e5` `scripts/autopilot/operator_context_baseline.py` (+ `tests/unit/test_operator_context_baseline.py`, 4 tests). It re-renders, with the current `render_generated_stm`, the STM the controller saw before each of the 1,372 trials (both shards, supersessions folded) and attributes it to the dispatched operator. **Self-check:** the Running Hypotheses and Optimization Directions sections reproduce byte-identically the STM persisted at checkpoints t1425, t1500 and t1506. Failure Patterns differ only by the later AP-ME-6 typed-line rendering. **Baseline:** one shared bound (30 eligible entries / 2,000 tokens) for every operator. Median 1,970 tokens, p90 1,995; 63% of decisions truncated; **30 related cards** at the median against the OpenMLE seed of 3 (debug 8). Ancestor cards at the median: numeric_trial 3, structural_experiment 6, seed_batch 21, and 0 for prompt/code mutation and GEPA. Sibling cards are 0 (max 1) against the improve seed of 3. Failure cards at the median: 4–15 per operator. EPYC has no dispatched crossover or debug operator. Author inputs other than `description` (median 352 chars) are not journaled, and `mutation_author_context.v1.jsonl` has 0 records. **Residual:** implement the per-operator bound and measure it against this baseline. That second step needs prospective controller runs. Record: `docs/design/backlog-refactor-2026-11/t3-evidence/ap-me1-context-baseline-20261102.json`. [belief: cc]
  - **2026-11-09 (apr2 rtg02-code) not started; design finding:** the residual 'implement the per-operator bound' has no clean target. `operator_context_baseline.py` attributes the STM to the operator dispatched AFTER the controller saw it, so at render time the operator is not yet known; a per-operator STM bound can only apply to the mutation-author context (`mutation_author_context`, 0 records journaled), not to the controller STM. Decide which context the bound applies to before building it.
  - 2026-12-01 (Checkpoint #50 partial — box stays `[ ]` OPEN pending prospective controller runs measured against the baseline; `epyc-orchestrator` `main` `ddf571b2`, `epyc-inference-research` `3250f8cbb`, `repos/epyc-inference-research/data/c26-campaign-20261130/{AP27-AND-AP-ME-1.json,orch_dec01_ap27_apme1.patch}`): Landed default-`False` `autopilot_per_operator_context_budgets` (`stm_generated_view.py` + `short_term_memory.py` per-operator char/token budgets, deterministic priority eviction, and `ContextBudgetTelemetry`; flag OFF byte-identical; `145` + `79` + `188` combined pytest PASS, `0` ruff).
- [ ] **BSV-2 — Differential testing on accept.** Before promoting a mutation, run new vs old on the same sentinels and compare behavior (not just aggregate score). Prefer paired sequential execution under identical server/model snapshot for attribution; use parallel execution only when explicitly approved and when concurrency cannot contaminate latency measurements. Reuse the existing T0/T1 tower; the novelty is paired behavioral comparison. Gate on both scalar regression and signature diff severity. **2026-06-21 scaffold**: orchestrator `0943e7c0` adds `scripts/autopilot/bsv_paired_report.py`, a read-only paired report over already-journaled `question_results` vectors. It emits shared-qid coverage, McNemar/accuracy deltas, BSV signature severity, blockers, JSON/Markdown, and nonzero exit on a blocked candidate. Follow-up `5b29eead` adds `eval-result-pair`, so the same report can compare standalone paired-run EvalResult-like JSON artifacts without needing journal ingestion first. Orchestrator `939750c7` adds `scripts/autopilot/bsv_paired_runner.py`: a default-safe plan-only CLI that, with explicit `--run`, applies baseline/candidate params sequentially, evaluates the same core, writes baseline/candidate EvalResult JSON artifacts, restores baseline params by default, and emits the existing BSV paired report. Follow-up `a3570d8d` restores baseline params even when candidate application fails before candidate eval. Orchestrator `2bdb7abc` wires the mutation accept path behind default-off `AUTOPILOT_BSV2_ACCEPT_GATE`: prompt, GEPA, and code mutations run a pre-mutation baseline eval only when the flag is on, compare baseline/candidate EvalResult vectors through the paired-report backend, reject/revert on `gate_decision=block` or blocking signature severity, accept+annotate watch/pass cases, and preserve existing single-eval behavior when the flag is off. Remaining work is operator-approved live paired runs / rollout evidence before enabling the flag in production windows.
  - 2026-11-19 (autopilot-backlog-session) operator APPROVED the paired runs; row PREPARED and PARKED until the autopilot relaunch (after AP-JOURNAL-STALENESS-AUDIT): `/mnt/raid0/llm/tmp/bsv2-paired-20261119T082025Z/` (PREDECLARED.md: Stage A offline replay over ~160 journaled vector pairs for false-block and catch rates; live set AA-1, AA-2, ACC-976, REV-850/864/869/877/845; decision checks C1-C7; booking 15,700 s from August-era eval timings, re-derive at relaunch). Gap G1: the runner replays params only, so prompt/GEPA/code mutations need a patch materializer. Precond refuses until the stack is up with models loaded and autopilot paused. [no-belief: preparation]
  - 2026-11-19 (autopilot-backlog-session) code complete on main; remaining is an operator decision / live paired run (see operator batch 2026-11-19). [no-belief: audit]
- [ ] **BSV-3 — Conflict-aware acceptance.** When two independently-accepted mutations touch the same subsystem (prompt + routing, two prompts, prompt + tool policy, context packer + batch editor), flag potential *semantic* conflict for review rather than blind compose. **2026-06-21 observe-only ledger landed in orchestrator `168e9bd8`**: under `AUTOPILOT_BSV_OBSERVE=1`, frontier/safety-passing trials now append a bounded `bsv_mutation_dependency_ledger` state row and journal `eval_details.bsv_observe.mutation_dependency` / `conflict_report`, keyed by `subsystem`, `files_touched`, `prompt_sections_touched`, `feature_flags`, `behavior_signature_delta`, and `parent_trial`. Conflict severity increases on shared subsystem/file/section/flag overlap, blocking BSV deltas, different behavior surfaces, or disjoint/opposing sentinel movement across accepted mutations. Still observe-only/default-off; open work is production conflict-policy enforcement after BSV-2 paired-gate rollout evidence is available.
  - 2026-11-19 (autopilot-backlog-session) code complete on main; remaining is an operator decision / live paired run (see operator batch 2026-11-19). [no-belief: audit]
- [ ] **AP-19b — supervised first live `gepa_optimize` run (operator-watched), at next stack bring-up.** Operator decision 2026-07-25: blacklist stays lifted; the FIRST live exercise of the repaired path happens in a watched window before any unattended dispatch is relied on. One-shot run; watch the new ERROR path and the journal row. Risk posture verified: adapter evaluates in a SCRATCH prompt root (live frontdoor.md untouched during eval, `gepa_optimizer.py:92-113`), `_prompt_integrity_reason` guards at mutation creation AND apply, applies are git-snapshotted + auto-committed. Cold bring-up recipe: [`esc8-stack-restart-landmine-audit-2026-07-22.md`](../completed/esc8-stack-restart-landmine-audit-2026-07-22.md) § 2026-07-25. Corrected facts (absorbs AP-21): journals show only 8 gepa_optimize trials ever; the supervised run is the first real evidence, so judge GEPA on it, not on the historical no-op record.
- [ ] **AP-29 gate before wiring — narrowed.** `KnowledgeDistiller` has **zero non-test callers** (uninstantiated, not flag-off), so this is a free design change now. **The genuine ask is an episodic-only control arm** (retain + delete, abstraction disabled) that the distiller must beat. Justification: arXiv 2605.12978 feeds **ground-truth solutions** through a streaming consolidator and drops a 19-problem ARC-AGI slice from **100% → 52.6%** at R10 — the fault is provably in the rewriting step. Carry the authors' caveat (*"two repeats per question"*, *"point estimates … rather than formal error bars"*).
  - 2026-11-01 source checkpoint: APP `0162aa16098a3cc8c98247f238ac7f2c6f80e63a`, proof `a1f4942edff28dd99c108a1299395a3ec00be8f6`, adds a matched episodic-only control and abstracting candidate using separately created temporary StrategyStores. Original raw IDs, explicit deletions, embedder and retrieval options are shared; only the candidate is passed to abstraction, and caller-selected live stores are not accepted. Seventeen native model-free tests passed, including real KnowledgeDistiller candidate and matched native retrieval. The non-test caller tripwire remains. This establishes the experiment primitive, not a quality winner or production wiring; AP-29 stays open pending the actual authorized comparison. [Source and raw evidence](https://github.com/pestopoppa/epyc-orchestrator/tree/a1f4942edff28dd99c108a1299395a3ec00be8f6/docs/evidence/ap29-episodic-control-20261101). No new quota tick. [no-belief: implementation and fixture controls]
  - **PINNED 2026-08-12** — the gate premise is now a TRIPWIRE, not prose: orchestrator
    `015eb8e4`, `tests/unit/test_knowledge_distiller_tripwire.py`. It PASSES while
    `KnowledgeDistiller` has zero non-test callers and FAILS the moment anyone constructs one,
    so whoever wires AP-29 is forced to finish the chain rather than land a caller that quietly
    does nothing. AST-anchored on real `ast.Call` nodes, so a docstring mention cannot trip it.
    **Name trap recorded because it would have closed this row against the wrong class:**
    `scripts/autopilot/actions.py` wires an action called `distill_knowledge`, but it calls
    `EvolutionManager.distill` — a separate class that never touches `knowledge_distiller.py`.
    The module's own docstring claims it is "triggered every N=25 trials by the autopilot main
    loop"; that sentence describes `EvolutionManager`, not itself.
    *(Premise re-derived and mutation-checked independently by `mainC` before acceptance: zero
    real constructions by AST walk, and a construction added to a DIFFERENT tracked file than
    the author used fails the test.)*
  - **Already satisfied — do not file as asks**: raw-trajectory deletion (landed code does **reversible quarantine via validity decay**, `knowledge_distiller.py:316-319`) and unconditional consolidation (predicate is already MDL-gated, `:37-41`, `min_validity=0.10`). **Only the cadence trigger is unconditional.**
  - Prefer **grouped/batched** consolidation over per-checkpoint streaming; independently corroborated by intake-627 (parallel batch beats sequential online editing by +4.0/+6.8 pp).
- [ ] **AP-29b — Compare correctness-first LEXICOGRAPHIC selection against the scalarized cost-aware reward in chapter 08 by DETERMINISTIC REPLAY over already-persisted autopilot trials.** No new inference: rescore saved outcomes and rebaseline only the objective axis that changed — exactly what `agents/shared/MEASUREMENT_POLICY.md` → *Deterministic replay before regeneration* prescribes. Journal shards (`autopilot_journal.jsonl` + `autopilot_journal_1.jsonl`) already carry the per-trial outcomes this needs.
  - 2026-11-09 apr2 approved-routing: (a) replay comparison done in one era (metric_schema_version 1, `objective_policy_live=legacy_4d_v1`, `speed_metric_mode=aggregate_batch_tps`; 321 scored non-corrupted rows, 0.2 s CPU) via `scripts/analysis/ap29b_lexicographic_replay.py` (orchestrator `d19d44cd (branch sha; landed on origin/main as 3c6e646a/8d9dc78f, merge 837acd9b, 2026-11-09)`): lexicographic = quality gate, reliability gate, then Pareto rank over (cost low, speed high), vs proxy `quality - 0.15*max(0, 1 - speed/baseline_speed)`; Kendall tau 0.906, top-10 overlap 8/10, 0 of the proxy top-10 fail the gates, 13 of 321 rows survive both gates. Limits: journal `cost` is a single constant value in this era so the cost axis is vacuous, and baseline_speed/gates are era medians of the first 5 rows (my choice, not a spec). (b) capture landed: `eval_details` gains `per_role_tokens`, `per_role_elapsed_s`, `baseline_tps` when `metric_schema_version >= 2`; `hle_metrics.METRIC_SCHEMA_VERSION` 1 to 2. Bump readers: `experiment_journal.measurement_tuple` (era string becomes `metric-v2`, so a measurement-era split is intended), `bsv_observe`, `safety_gate.EvalResult` (copy the int only). Box stays open: capture has not yet produced rows, so a role-priced replay awaits the first Autopilot trials after hold. Review update (`8d9dc78f`): only `METRIC_SCHEMA_VERSION` is 2; harness/oracle/control payload schemas stay 1, so the era string is `metric-v2+harness-v1`; capture is wrapped and records `role_cost_capture_error` rather than aborting a journal write. [no-belief: replay descriptive on legacy era, source change]
  - 2026-11-09 apr2 second-pass: NOT STARTED. Chapter 08 (`epyc-inference-research/docs/chapters/08-cost-aware-rewards.md`) defines the scalarized reward for ROUTING Q-updates, `quality_base - lambda * max(0, cost_ratio - 1)` with `cost_ratio = elapsed / (tokens / baseline_tps[role])`, and the journal rows carry quality/speed/cost/reliability per trial but no per-role tokens and elapsed seconds. How that reward maps to an Autopilot TRIAL ranking, and what `lexicographic` orders on, is not specified in either place. Needs a short spec of both rankings (and which metric_schema_version eras are comparable) before a replay is meaningful.
- [ ] **W-24** **Decide the lineup status of `worker_fast` (8102), `eval_batch_frontdoor` (18070) and the
      embedder `extra_recipes` (8096-8098).** They are declared in the launch manifest and so are
      painted as expected services, but none are running. Hidden from the regions-lock panel as a
      display fix; whether they should remain declared is a stack-config decision.
  - **2026-11-09 audit (RTG-02):** `orchestration/launch_manifest.yaml:81` already marks `worker_fast: 8102` DEPRECATED (worker_pool); `eval_batch_frontdoor: 18070` (:79) and the embedder `extra_recipes` (:443) are still declared, and `worker_fast`/`eval_batch_frontdoor` still have launch entries (:300-312). "None are running" is unverified (stack down since the hold). Not an Autopilot item: route through the `stack-change` skill (one operator signature) as part of the post-promotion stack reorg; it is also a restart precondition in AP-HOLD-RELEASE-REVIEW. Decision needed (operator, inside stack-change): (A) delete worker_fast and eval_batch_frontdoor declarations and keep embedder recipes only if a role consumes them; (B) keep as declared-but-expected-down with an `expected_down` marker; (C) retire the embedder pool recipes too. Recommendation: A for worker_fast (already DEPRECATED) and re-decide the other two against the final lineup.
- [ ] **AP-58 — decide whether to reseed the speed axis on ANY eligible in-era frontier measurement**, since
      the same unreachability shape survives on the other early-return paths (`seq_inputs_unavailable`,
      `seq_not_confirmed`, the monotonic skip and the new `quality_not_measured`), so the speed fence stays
      open if quality never improves again after a speed-era boundary — a design decision, not a defect fix
      (`scripts/autopilot/safety_gate.py`) (found 2026-09-14, noninf sweep).
- [ ] **W-25** **`memories.sub_decision` is 0 / 59,337 with no producer anywhere.** Column + index
      (`episodic_store.py:330,335`), dataclass field (`:173`), `store()` parameter (`:379`), INSERT
      binding (`:527,557`), and a passing `test_episodic_store_sub_decision.py`. `grep "sub_decision="`
      across `src/ scripts/ orchestration/` excluding the store and backfill script -> **zero hits**.
      `scripts/memory/backfill_sub_decision.py` exists and has never been run. Exact twin of
      `model_id` and `assigned_role`. Three agents ran its test and none noticed the column is empty.
      - **RE-DERIVED 2026-08-12 (`mainC`) — the finding HOLDS and is worse than filed, but it is
        NOT closed.** Producers outside the store and the never-run backfill: still ZERO. A
        read-only count over the checkpoint store gives **0 non-null of 642,328 rows**, an order of
        magnitude more data than the 59,337 recorded here and still entirely empty.
      - **Why nobody noticed, which is the reusable part.** `test_episodic_store_sub_decision.py`
        is 312 lines and green: it covers the enum, the normaliser, the column-and-index migration,
        the classifier token map and the backfill script — **everything except whether anything
        writes the column on the live path.** A test can cover all the machinery and never touch
        the question of whether the machinery is REACHED.
      - **Instrumented, not fixed** (orchestrator `6aa083be`): added
        `tests/unit/test_sub_decision_producer_tripwire.py`, which passes while the gap exists and
        FAILS the moment a producer appears — forcing whoever wires it to confirm the column
        actually POPULATES (a call site is not population), settle the backfill question and close
        this row. A second test guards the other direction, since silently DELETING the column
        would also leave this row describing something that no longer exists. Deliberately not
        `xfail`/`skip`: both are invisible in a green run, and invisibility is the defect.
      - **Box left unchecked deliberately** — the column is still inert. This makes the gap
        self-announcing; it does not resolve it. The fix is still a decision: wire a producer, or
        retire the column and its machinery on purpose.
- [ ] **W-26** **Ten fully-built, fully-tested, zero-production-importer modules** (1-3 test importers, 0
      production importers), incl. `src/mutation_ledger.py`, whose docstring asserts "the autopilot
      accept-path consults the ledger" — it does not.
      - **RE-DERIVED 2026-08-12 (`mainC`) — the COUNT is wrong and the row cannot be acted on as
        written, because it asserts "ten" without naming them.** Over **368 modules under
        `src/`**, the true figure is **at least 20**, not ten.
      - **The exact number is METHOD-DEPENDENT, and I am reporting that rather than a single
        figure.** Two independent passes disagree: a stem-match scan gives **24**, a
        dotted-import scan gives **22**, and they **agree on 20**. Four modules appear only in
        the stem scan (likely over-match on common words — `model_grader`, `federation`,
        `verbalized_sampling`, `tool_output_compressor_mcp`) and two only in the dotted scan
        (`radix_cache`, `safe_pickle`, which the stem scan missed via relative/dotted import
        forms). **20 is the defensible floor; 26 is the union.** A single number here would
        have been false precision — I ran the second pass as a cross-check on my own method
        and it disagreed with the first, which is the only reason this caveat exists.
      - **But the raw 24 is not the answer either: some are ENTRY POINTS, where zero importers is
        correct.** `src/cli_orch.py` is a declared console script (`orch = "src.cli_orch:main"` in
        `pyproject.toml`), and `src/mcp_server.py` is launched as a server rather than imported.
        Anyone acting on a bare importer count would have "cleaned up" a shipped CLI. The real
        list is 24 minus the declared entry points, and it needs a per-module read before anything
        is deleted.
      - **The named instance is CONFIRMED and is the worst of the cluster.**
        `src/mutation_ledger.py`'s docstring states verbatim that *"the autopilot accept-path
        constructs MutationRecords and consults the ledger before composing a new mutation onto the
        live config"*. `git grep` for `mutation_ledger|MutationLedger` across `src/` and `scripts/`,
        excluding the module itself, returns **nothing**. So BSV-3 conflict-aware acceptance is not
        in effect anywhere — and unlike ordinary dead code, this module **describes itself as
        live**, so a reader grepping for how conflict-aware acceptance works concludes it is wired.
      - **Instrumented, not fixed** (orchestrator `tests/unit/test_mutation_ledger_tripwire.py`):
        fails the moment the claim is softened OR the integration is built, so the docstring and
        the code can never silently drift apart again. Mutation-checked against a tracked file.
      - **Box left unchecked deliberately** — nothing is fixed, and the decision is per-module:
        wire BSV-3, or retire the ledger and correct its docstring. Same for the other 23.
  - **2026-11-09 audit (RTG-02):** Missing fact: the ten (really >=20, <=26) are still not listed. The re-derivation above needs a deterministic script, not another prose count. Acceptance for the CODE-WORK step: a committed script `scripts/analysis/zero_importer_modules.py` (or similar) in epyc-orchestrator that walks `src/` and imports in `src/`+`scripts/` with both stem and dotted-path methods, subtracts declared entry points (`pyproject.toml` console scripts, `src/mcp_server.py`), and writes the list with a per-module wire-or-retire column. RTG-02 tried an inline `git show`-per-file scan and it exceeded 60 s, so the script must read the working tree. Confirmed again: `src/mutation_ledger.py` has no production importer.
  - **2026-11-09 (apr2 rtg02-code) lister built, box stays OPEN (the per-module wire-or-retire decision is not made):** epyc-orchestrator branch `apr2/rtg02-code-20261109` `e41d2cfe` `scripts/analysis/zero_importer_modules.py` + `tests/unit/test_zero_importer_modules.py` (5 passed, incl. the real-tree check: >=20 modules, `src.cli_orch` console script excluded, `src.mutation_ledger` listed). Run on the 2026-11-09 tree: 555 `src/` modules, **52 candidates (union), 50 zero by both methods**, 1 declared entry point excluded; 8 have a non-Python launcher reference (confirm as CLI/server before any retire). The count grew from the 2026-08-12 floor of 20. Regenerate with `python3 scripts/analysis/zero_importer_modules.py` (add `--format json`). [no-belief: enumeration script, no measurement]
- [x] **W-27** **Routing is not context-length aware.** Nothing inspects prompt length before choosing an ✓ 2026-11-29 [moved to active routing-program.md as RTG-W27-PREFIX-LEN-ROUTER]
      instance, so a long prompt landing on a narrow slot gets a hard 400 rather than being routed to
      a wider instance or to `ingest_long_context`. The frontdoor group is heterogeneous by design
      (`:8070` 16,384/req vs `:8080`/`:8180` 65,536/req before this change), so the same request
      succeeds or fails depending on which instance takes it.
- [ ] **P1 — THE CONTENTION MATRIX ADMITS A DIFFERENTLY-MEASURED PRIOR AS A ROLE-PAIR VERDICT.** [too-big: live n-way policy and matched geometry rebench need gate owner]
  `scripts/server/contention_matrix.py:306-313` has **inverted marker polarity**: when it substitutes
  a DISJOINT geometry for a downed primary it returns `(a, b, None)` — **no marker** — and it
  sets `"overlap_measured"` only in the FAITHFUL overlapping case. *(Verified by `mainC` at the
  source.)* So the marker fires on the honest measurement and is absent on the substituted one.
  **The consequence is already shipped.** `orchestration/contention_matrix.yaml:129-136` carries
  `frontdoor` + `ingest_long_context` measured on **disjoint HALVES** —
  giving `ratio 1.89, verdict "allow"`, unmarked. The codebase states the stakes itself
  (`src/scheduling/contention.py:528-536`): *the SAME pair overlapping node0-half primaries is 0.37
  BLOCK, on disjoint siblings 1.716 ALLOW — a role-keyed lookup cannot tell them apart.* `Pair`
  carries roles/ratio/verdict/samples/note and **no geometry**, and `pair_policy` keys on bare role
  names. The same file's `triples:` section still calls that pair catastrophic.
  So a favourable-geometry measurement enters the LIVE ADMISSION GATE as a general role-pair verdict.
  **TERMINOLOGY CORRECTED BY THE OPERATOR, and it makes this MORE live, not less.** I first wrote
  "disjoint quarters". There are **no quarter instances in production** — only halves and full.
  The shipped row is `cpu_list 0-47,96-143` vs `48-95,144-191`, **48 threads each = HALVES**,
  carrying legacy `label: "q0"/"q1"` quarter-era naming; the matrix holds **zero** 24-thread
  rows. *(Verified by `mainC`.)* So the favourable geometry is the CURRENT PRODUCTION SHAPE, not
  a retired one — the bad verdict is reachable today. **Sub-finding: the `q*` labels on
  half-sized instances are stale nomenclature that will mislead any reader — it misled me.**
  **OPERATOR HAS AUTHORISED A RE-BENCH (2026-08-12).** That is COMPUTE and `mainC` is lane
  `none`, so it is routed, not run here: it needs a compute-lane owner coordinating a region
  claim through `inference`. The re-bench must measure the pair in the OVERLAPPING geometry the
  gate will actually admit under, since the disjoint number is the one already on file.
  Repair alongside it — mark, refuse, or reroute to `n_way` — remains the gate owner's call.
  **UNOWNED for the code half; re-bench AUTHORISED and awaiting a compute lane.** Same subsystem and same class as the
  `contention_nway_restricted_count` label defect filed above: a value whose name asserts more than
  the measurement supports.
  - **2026-11-09 audit (RTG-02):** Anchor rot and half-fixed: `scripts/server/contention_matrix.py:306-313` is now `_enumerate_full_pairs` (`_bench_pair` at :230, `cmd_run` at :2085). The code half is FIXED by orchestrator `63f34e98` ("Measure contention pairs only on configured primaries", ancestor of origin/main): `cmd_run` now REFUSES a substituted geometry (`geometry_substituted ...`, :2100-2134) instead of benching it unmarked, and `orchestration/contention_matrix.yaml` no longer carries the `ratio 1.89 allow` row for frontdoor + ingest_long_context (now `ratio 1.716` as an n-way/triple entry at :308, `contains_heavy: true`). Remaining: the AUTHORISED (2026-08-12) overlapping-geometry re-bench of the pair, which is compute (see COMPUTE list), and whether the 1.716 allow row is a faithful verdict for the admitting geometry.
- [ ] **Operator decision on the 419 update-path rows.** The progress log records `old_q` for each, so
  the depression is arithmetically reversible — but reversing it would also undo every LEGITIMATE
  wrong-answer signal in the same set, and no predicate separates them. Recommended: materialise the
  419 `(memory_id, old_q, new_q, ts)` as a read-only artifact and let the operator decide. **Do NOT
  purge** — a purge needs a predicate and there is none; any proxy destroys real negative signal.
- [ ] **AP-48 — Add backlog-aware adaptive full/split admission after the E13 burst baseline.** Treat
      E13's guarded split policy for router-owned EvalTower traffic as the conservative burst anchor,
      not the final general scheduler. Build an admission policy that uses arrival pressure, physical
      frontdoor/worker queue depth, and calibrated probability of a frontdoor-terminal answer to choose
      `homogeneous_native_batch` versus `mixed_role_split` at request boundaries. It may schedule a full
      instance only while downstream pressure is absent; when pressure appears, drain rather than preempt
      the active full request and switch subsequent admissions to complementary halves. Evaluate direct-only,
      mixed-pipeline, and randomly paced arrivals separately. Any live adoption opens a new execution/speed
      era so E13 questions/hour is never mixed with the adaptive denominator.
  - **2026-11-09 audit (RTG-02):** E13 burst baseline predates v10 and the lineup change. Rewrite: the baseline must be re-collected on the v10 kernel-store binary (`kernels/production/cpu`) under the new era before this policy is designed against it; the admission-policy design itself is doable now, the evaluation needs a run (direct-only, mixed-pipeline, random-paced arrivals, separately).
- [ ] **AP-WM-1 — Shadow-test loop-native least-commitment diagnostics; do not add a live selector.**
  Build one immutable offline comparison over archived proposals that share a common candidate frame and
  predeclared empirical demand weights. Every row must declare vocabulary provenance (regimes, surfaces,
  outcomes, contradictions), excluded alternatives, abstraction-construction cost, and either a canonical
  representation or semantics-preserving recoding fixtures. Compare explicit unsupported-scope width,
  demand-weighted compatible-future mass, and the K-rho representation-aliasing diagnostic against current
  information gain, novelty, and a raw-impurity/simple weighted-minority baseline. Score against held-out
  regime transfer and falsifier resolution using matched one-factor interventions; report per-regime and
  per-surface Kendall direction, conditional predictive value, mean/90th/worst sign error, effective-pair
  count/noise floor, and recoding stability. If recoding changes the ordering or a new diagnostic adds no
  stable decision signal beyond the simpler baseline, retain the simpler baseline. No result may affect
  fitness, archive admission, promotion, or authority without a separately approved decision-grade protocol.
  - [ ] **AP-WM-1b — Execute over AutoKernel's first real matched archive, observe-only.** Consume the
    deterministic AK-WM-2a output only after clean instrument provenance, current v9 controls, the CPU IQK
    proposal, proposal-v3 frame receipts, and completed matched interventions exist. Synthetic regression
    rows are protocol tests, never decision evidence; this path gains no live selector authority.
    - **2026-11-09 audit (RTG-02):** Premise is dormant: it needs AutoKernel AK-WM-2a output, a clean instrument provenance, v9 controls (the incumbent is now v10; the box says v9), the CPU IQK proposal and proposal-v3 frame receipts, none of which exist, and the champion C9 / kernel-speed work is paused. Missing fact: owner is AutoKernel (autokernel-loop.md), not Autopilot. Re-read against v10 controls when AutoKernel resumes; no Autopilot action until then.
- [ ] **AP-CH-2 — Compare reset-free and episodic proposal generation at equal budget.** Use the same
  completed trajectories, proposer model, token/tool budget, candidate schema, evaluator, and held-out
  task set. Report valid-candidate rate, duplicate/oscillation rate, held-out lift, regressions, cost,
  and wall time. The upstream 25/100-step cadence is not a default; cadence is a declared experimental
  variable. No live AutoPilot resume or acceptance-policy change follows from this task.
- [ ] **P17.BT-5b — Full feedback-conditioned mutation pilot, GATED on 5a showing signal.** Ship in ONE
      change with (i) a prospective **write-side trace hook** persisting
      `(candidate_id, champion_id, preference, feedback_text, accepted, streak_index)`, and (ii) a
      **scrambled-feedback control arm** — non-optional, because `intake-1139` measured **Random
      Feedback scoring BELOW no-feedback at all**, so bad critique is a net negative rather than a
      degraded positive. Reusable acceptance test: that source's own alignment design (true feedback
      preferred over a scrambled control 81% of 400 comparisons, p<10⁻¹⁰).
- [ ] **P17.BT-5c — Log pair CONTENT, not just ids.** Persist winner/loser candidate IDs **and both
      candidate artifact texts** on every pairwise comparison. Rationale from `intake-1143`: post-hoc
      rationales are **retrofittable** from (prompt, chosen, rejected), so logging pair content
      preserves a future offline option that logging ids alone destroys. Our existing P17.BT corpus
      **cannot** be rescued this way — it lacks exactly these fields — which is precisely the point. [too-big: comparison writer depends on unfinished P17.BT-5a and 5b; handoff session owns integration]
  - 2026-10-31 source audit (codex-ni): this capture belongs at P17.BT-5b's prospective artifact-comparison writer, after P17.BT-5a shows signal. Neither writer exists on orchestrator main `bfa87454f482156b27b6e944af95bde46ddf4441`: `ParetoArchive.bt_tiebreak_topk()` compares numeric objective tuples, while `rubric_scoring.judge_ranking_stability()` derives fractional/tied preferences from scalar scores; neither receives candidate artifact text. These are not binary artifact comparisons to relabel. Research's static external pairwise adapter is a separate benchmark source. Keep this task open, with the content capture required when the P17.BT-5b writer is built; no quota completion or historical backfill. [no-belief: source dependency audit]
  - **2026-11-09 audit (RTG-02):** Missing facts: the writer does not exist (orchestrator `ParetoArchive.bt_tiebreak_topk()` compares numeric tuples; `rubric_scoring.judge_ranking_stability()` derives preferences from scalar scores); the capture must be built together with the 5b prospective writer. Schema to persist: `(trial_id, winner_candidate_id, loser_candidate_id, winner_text, loser_text, rubric/scorer id, era id)`. Acceptance: a unit test that a pairwise comparison emits a row containing both texts. Depends on 5b, so not standalone.
- [ ] **AP-54b — (COMPUTE-GATED, filed not run) wiki-fence A/B on eval rollouts.** Same eval suite
      with the knowledge fence armed vs. unarmed, paired per question. Also record touched paths in
      question results so the unarmed arm shows whether the wiki was read at all. Run only after the
      fence and path-recording land and the operator picks the arming mechanism (see AP-54).
      Owner: an eval-compute session.
- [ ] **AP-56 — Determinism certification before N=1 promotion.** llama-server fixed seed and fixed
      slot count; replay the baseline action chain and require identical trajectories before trusting a
      single-run verdict. External, descriptive: promotion rate 7.9% (1,223 decisions) → 25.2% (131)
      after determinism. Inference-gated; measure the local signal change first. `intake-1355#01`.
- [ ] **AP-63 (S3-AP-01) — close the two preconditions that have blocked the orx
      per-completion-refill shape since 2026-07-29 (rows at "Mine orx's experiment-tree lineage
      model" / "Mine orx's stacked bushes").** (a) Stamp the AP-1510 run manifest onto journal rows,
      not only the in-flight WAL marker; with it, make parent selection explicit (a stored parent
      id, not the same-species parent_trial heuristic). (b) The lane-arbiter precondition is
      re-pointed at **OP-41** alone: gflow, pueue and task-spooler were checked (intake-1369#record,
      intake-1382#record, intake-1383#record) and no off-the-shelf single-node queue models CPU/NUMA
      contention. OP-41 forbids any broker/scheduler/admission daemon until champion finalised →
      production promotion → host reboot, and the operator owns the design. (a) is unblocked
      zero-compute work; (b) is blocked on that named external sequence. intake-883#record.
  - **2026-12-01 PARTIAL — Clause (a) DONE, stays `[ ]` OPEN solely on Clause (b) (`OP-41` external sequence):** `epyc-orchestrator` `b15bad09`, `epyc-inference-research` `5df5145c9` (`AP63-AP65-AP67-AUTOPILOT-PRECONDITIONS.json`, `orch_dec01_ap63_ap65_ap67.patch`): added `JournalEntry.run_manifest_sha256` & `JournalEntry.parent_id`, `resolve_parent_id()`, and default-`False` `autopilot_explicit_parent_id` (`175/175` serial pytest PASS, `0` ruff).
- [x] **AP-65 (S3-AP-03) — decide whether _proxy_check binds.** It is the only leg built to catch a
      candidate whose entire gain is one easy suite, and it returns warnings, never violations ("an
      external checker whose output does not gate the loop", intake-1367#01). Either make it a
      violation at a stated threshold or record why a warning is the right strength. S3-AP-08's
      rotation-drop data is the empirical basis for any threshold. ✅ 2026-12-01 DONE (`epyc-orchestrator` `b15bad09`, `epyc-inference-research` `5df5145c9`, `AP63-AP65-AP67-AUTOPILOT-PRECONDITIONS.json`, `orch_dec01_ap63_ap65_ap67.patch`): empirical decision package across `1,372` retained journal rows (`12,066` per-suite counts: `85.88%` have `n<5`, `147/880` Tier-1 warnings incl. `10/57` frontier trials + rotation draws `rot73..rot75`) records why warning-only is the right default + adds opt-in calibrated threshold gate `AUTOPILOT_PROXY_CHECK_ENFORCE` (`175/175` serial pytest PASS, `0` ruff)
- [ ] **AP-67 (S3-AP-05) — planner-authored numeric trials must reach the sampler.** The
      explicit-params branch applies and evaluates without any study.tell, so NSGA-II is blind to
      every LLM trial. Record each completed explicit trial into the surface study
      (study.add_trial(create_trial(params, distributions, values)), tagged source=planner). Do NOT
      inject planner-authored FAILURES until AP-66 lands. intake-1372#05.
  - **2026-11-09 (apr2 rtg02-code) PARTIAL, default-off, box stays OPEN:** epyc-orchestrator branch `apr2/rtg02-code-20261109` `4b5765ca`. `NumericSwarm.record_planner_trial` adds a COMPLETE `source=planner` trial (native-qualified provenance, constraint attrs) and `finalize_numeric_trial` feeds it when `AUTOPILOT_PLANNER_NUMERIC_TELL=1` (marker bound to the result by params; failures NOT injected; 13 tests + `test_autopilot_numeric_apply.py` 35 passed). **Finding:** AP-9 limits an explicit planner numeric trial to ONE param, and a one-param trial on a multi-param surface cannot be added without a live-value fill (it would shrink NSGA-II's intersection search space, and `_cluster_select` fills missing params with 0.0), so only full-vector (single-param-surface) trials are told today. Closing the multi-param case needs a decision on where the other params' live values come from (`capture_reversible_param_preimage` needs the live API). [2026-11-09 wrap-up verification: `4b5765ca` is an ancestor of epyc-orchestrator origin/main; box state unchanged — landing is code only, acceptance still as the box states]
  - **2026-12-01 PARTIAL — Multi-param preimage fill DONE, stays `[ ]` OPEN until first live relaunch trial verifies end-to-end under `AUTOPILOT_PLANNER_NUMERIC_TELL=1`:** `epyc-orchestrator` `b15bad09`, `epyc-inference-research` `5df5145c9` (`AP63-AP65-AP67-AUTOPILOT-PRECONDITIONS.json`, `orch_dec01_ap63_ap65_ap67.patch`): added `_fill_planner_params_from_preimage`, fail-closed on missing/unattested preimage, strict refusal of planner failures (`175/175` serial pytest PASS, `0` ruff).
- [ ] **AP-70 (S3-AP-08) — rotation-boundary generalisation drop, observe-only.** At every
      core-rotation boundary, score the outgoing incumbent on both the outgoing and the incoming
      draw. Journal drop = q(outgoing) − q(incoming) with both rotation indices. Report mean drop ±
      SE over K boundaries, with K fixed before reading. No fitness/archive/baseline/promotion
      effect without a separately approved protocol. It is also the atypical-observation probe
      (intake-1379#record). intake-1378#record.
  - **2026-11-09 audit (RTG-02):** Verified partial only, left unticked: `a464a03e` is an ancestor of orchestrator origin/main; the observer runs only with `AUTOPILOT_CORE_ROTATION_STUDY_ID` set (`autopilot.py:5547` region per audit); K-boundary data needs a run under the new era.

      **Source-only partial, 2026-11-01:** Default-off AP-70 rotation-boundary instrumentation and
      its identity/refusal contracts are published in epyc-orchestrator `a464a03eca67d78b55f40d2a49eae8c09188226e`; [source evidence](https://github.com/pestopoppa/epyc-orchestrator/tree/29fdfc5a7cc229f1dcafee327f193b1623de0d32/artifacts/ap70-source-partial-20261101). Hosted run `41292163512` passed 50 source-contract tests. This remains source-only: no native K-boundary/model run, live AutoPilot or API reload, belief ingestion, or measured quality-drop/generalization conclusion. The observer is opt-in and prompt-incumbent scoped; unavailable, drifting, or unsupported identity is incomplete, and a model path hash does not authenticate model contents. No historical trial is backfilled. AP-70 stays open for prospective native readout and belief-reader/canary work. [no-belief: source implementation only; no new measurement]
- [ ] **AP-JOURNAL-STALENESS-AUDIT — review the autopilot journal for stale assumptions before any relaunch. DO LAST (operator 2026-11-19).** Autopilot has not run since 2026-08-09 (focus moved to autokernel and kernel performance, with large gains). Before autopilot runs again — not soon — audit `orchestration/autopilot_journal*.jsonl` (1,390 records, 2026-05-26 to 2026-08-09) and everything derived from it (priors, Pareto archive, strategy store, AP-71 lineage audit, MHS-8 census, BSV-2 per-trial timings, AP-72 ceilings from August-era throughput) for conclusions that the current kernels, lineup and code invalidate; purge or re-baseline what is stale. Owner autopilot-backlog-session. [no-belief: task filing]
  - 2026-11-19 AP-72 (autopilot-backlog-session): per-model speed ceiling table landed on orchestrator main (`a6f65249`; `orchestration/autopilot_speed_ceilings.yaml`: measured throughput_tps × slots × 1.10 — 27B 210.3, A3B 177.0, Flash-Next 58.0, VL 123.4 t/s), new flag `autopilot_speed_physical_bound` default OFF (operator chose the roofline×concurrency source; numbers shown before enabling). Note the values are achieved spec-decode rates, not pure bandwidth rooflines. TTFT/TPOT floors stay open (EvalResult has no per-trial TTFT/TPOT). [no-belief: table from existing priors, no measurement]
      · gate: none
  - 2026-11-23 (audit follow-up) gate set back to none: nothing in this audit needs AP-LH-DISTILL to be done first (it is landed anyway; operator order is only "DO LAST, before any relaunch"). Scope note: the audit must also cover the new journal fields `eval_details.details.harness_layer` and `eval_details.details.trace_replay_precheck` (skipped rows carry them under the same `details` path), and the trace-bank provenance fields `complete` / `source`; any `would_not_fire` row is suspect until a whole-trajectory capture exists (AP-LH-WHOLE-TRAJECTORY-CAPTURE). [no-belief: gate correction]
  - 2026-12-01 (Checkpoint #56 partial — box stays `[ ]` OPEN as DO-LAST pre-relaunch purge gate; `epyc-orchestrator` `e352b37e`, `epyc-inference-research` `7a3415a60`, `repos/epyc-inference-research/data/c26-campaign-20261130/AP-JOURNAL-STALENESS-AUDIT-REPORT.json`): Landed read-only `scripts/autopilot/audit_journal_staleness.py` (`4/4` pytest PASS); live audit proved `1,372/1,372` trials & `1,428/1,428` `strategies.db` rows pre-E22, and `autopilot_speed_ceilings.yaml` stale vs `C27-r5`/E22 + missing 4 models & all TTFT/TPOT floors.
- [ ] **AP-72 (S3-AP-10) — metric-event physicality bound in SafetyGate.** A trial whose reported
      speed exceeds a physical bound (tokens/s above the surface roofline ceiling, or TTFT/TPOT
      below a hardware floor) is invalid, not a keep. Scoring runs from the harness's own canonical
      request set, outside any planner-editable path. Autokernel refuses above-roofline proposals at
      critic time, but autopilot's safety_gate bounds quality only. intake-1392#07, #10.
  - 2026-11-19 (autopilot-backlog-session) code complete on main; remaining is an operator decision / live paired run (see operator batch 2026-11-19). [no-belief: audit]
  - **2026-11-09 (apr2 rtg02-code) PARTIAL, default-off, box stays OPEN:** epyc-orchestrator branch `apr2/rtg02-code-20261109` `653f9dbb`. `speed_physicality_leg` + `GateEvidence.speed_physical_ceiling`, same leg and position in `SafetyGate.check` and `verdict_from_evidence`; inert unless `AUTOPILOT_SPEED_PHYSICAL_CEILING_TPS` is set, then a reported speed above it is a violation (`speed_above_physical_bound`), independent of reliability suppression (19 tests + the pure-verdict parity tests passed). **Not done:** the ceiling VALUE (it must come from the surface roofline summed over the eval's concurrency; no number is guessed here), the TTFT/TPOT floors (no per-trial TTFT/TPOT on `EvalResult`), and the 'canonical request set outside planner-editable paths' half. [2026-11-09 wrap-up verification: `653f9dbb` is an ancestor of epyc-orchestrator origin/main; box state unchanged — landing is code only, acceptance still as the box states]
- [ ] **AP-DGM-PROV — Freeze the shared EPYC selector-replay package.** Snapshot the existing AutoPilot journals, candidate graph or cached proposals, task order, candidate and outcome bytes, incumbent policy, selector/scorer revisions, archive and endpoint tie-breaks, budgets, model/decoding identity, and time/task holdout. Record immutable manifest and artifact digests and write through `VB-DGM-1`; do not fetch or recreate the external DGM benchmark for this phase. The package is the one input consumed by `SEQ-SHINKA-1` and `AP-DGM-SEL`. Sources: intake-1625#record, intake-1638#record, intake-1663#record, intake-1684#record, intake-1685#record, intake-1686#record.
  - **Implementation checkpoint 2026-09-26:** root commits `37e74b28`, `f434bad5`, and `e8ca0811` add the immutable freezer, historical audit, deterministic fixture, strict `VB-DGM-1` receipts, and belief-kernel projection. The audit froze both complete journal shards at SHA-256 `1c5a665922de5c81c53cc6dd4218a9597123c1a1d42347344104683758f70dbc` and `9f9fd39b8ed1db90b073782b9fe4c57a368b6c6e9c9bef6d4819b4b98aec408a`; it verified 393 sequential rows, 141 candidate IDs, 30,240 question outcomes, and all 22 parent pointers outside the sequential subset. The task remains open because the source bytes do not contain the original eligible menus, resolved model/decoding identity, selector revision/tie-break record, predeclared holdout, or paired same-task/seed/evaluator outcomes for unchosen parents. The sealed audit and twelve-row missing-field receipt are under `/mnt/raid0/llm/artifacts/ri9-selector-replay-20260926/historical-final/` with disposition `not_evaluable`; no derived menu or holdout was promoted to observed evidence. Completion now requires prospective write-side capture during a model-producing campaign.
  - **2026-11-09 next-action rewrite (RTG-02 audit, verified against code):** there is no selector menu to capture today. The live parent choice is `select_lineage_parent` (`experiment_journal.py:607`, rule `latest_committed_baseline_promotion_same_species`), a deterministic latest-same-species rule called at `autopilot.py:11411`; it never builds or logs a set of eligible parents, and the journal/autopilot write path (`experiment_journal.py`, `autopilot.py`, `src/autopilot_core`) has no field for an eligible menu, `decoding_id` or holdout (verified by grep 2026-11-09; `decoding_id` appears only in unrelated report/OOD modules). "Prospective capture" therefore has no implementation target yet. The immediate step is the design decision below, not a run. Replay of the existing 393-row record stays `not_evaluable` (see AP-DGM-PROV checkpoint).
  - **Decision needed (where the menu lives):** (A) log the candidate set the existing rule already implicitly ranks (all committed baseline promotions of the same species) as an observe-only `eligible_parents` field on each journal row, with `decoding_id`/holdout tag; zero behaviour change, smallest, but the menu is a derived set rather than a real choice. (B) make `select_lineage_parent` a real stochastic/ranked selector over an explicit pool (sequential-resume candidate pool plus same-species promotions), logging the pool, scores and RNG seed; this is the only option under which DGM/Shinka/HGM comparisons are about real decisions, but it changes loop behaviour and needs its own gate. (C) capture planner proposals as the menu; richest but couples to the planner roster and cost. **Recommendation: A first (observe-only, shipped before the first model-producing run so the new era produces evaluable rows), then B only if the replay on A-rows shows the incumbent rule is a measurable bottleneck.**
  - **2026-11-09 (apr2 rtg02-code) option A SHIPPED default-off, observe-only; box stays OPEN:** epyc-orchestrator branch `apr2/rtg02-code-20261109` `5aecad2c` (`scripts/autopilot/experiment_journal.py`, `autopilot.py`, `tests/unit/test_ap_dgm_prov_selection_menu.py`; 47 passed with `test_ap63_run_manifest_lineage.py`). With `AUTOPILOT_SELECTOR_MENU_CAPTURE=1`, `select_lineage_parent` adds `lineage.selection_menu` to the journal row: the derived eligible-parent set (committed same-species promotions, newest event first), exclusion counts, `selector_revision`, `eligibility_tie_break`, `decoding_id` and a holdout marker; the test proves the returned selection is identical with capture on or off, fail-open on a capture error, journal not mutated. **Honest limits:** the menu is DERIVED, not a real choice (option B unbuilt); `decoding_id` is a digest of planner-side settings DECLARED in the environment (`AUTOPILOT_CODEX_*`, `AUTOPILOT_LOCAL_PLANNER_*`) and is `null`/`unresolved` when none are declared, never reconstructed; the holdout marker is `declared: false` unless `AUTOPILOT_SELECTOR_HOLDOUT_ID` (+ `_DECLARED_AT`) is set before the first run. **Still needed before the first model-producing run:** add `AUTOPILOT_SELECTOR_MENU_CAPTURE=1` (and the holdout id) to the launcher env at hold-lift (`start_authority_daemon.py` pins are not touched here), then verify the first journal row carries `lineage.selection_menu`. Options B and C untouched. [2026-11-09 wrap-up verification: `5aecad2c` is an ancestor of epyc-orchestrator origin/main; box state unchanged — landing is code only, acceptance still as the box states]
  - **2026-11-09 (apr2 selector-c) operator decision: options A and C chosen; option B NOT chosen; option C BUILT default-off, observe-only; box stays OPEN:** epyc-orchestrator branch `apr2/selector-c-20261109` `438cb770` (from origin/main `729b97dd`, which already holds option A). New flag `AUTOPILOT_SELECTOR_PLANNER_PROPOSAL_MENU`. `PlannerDecision.proposal_menu` (default `None`) records the proposals one planning cycle produced: `draft_primary`, `draft_fallback` (failover draft) and `critic_revised`, each with provider, action, `action_digest` and usability, plus `final_action_digest`/`final_action_stage` (None when the final action is a substitute no proposal produced) and the critic decision; `select_lineage_parent(..., proposal_menu=, dispatched_action=)` attaches it as `lineage.planner_proposal_menu` AFTER the parent choice is final, fail-open, linking the DISPATCHED action by digest (`dispatched_stage` is None after meta/quota/blacklist substitution) and carrying `selector_revision`, `decoding_id`, holdout. Flag unset: no `proposal_menu`, no new lineage key (pinned by test); flag set: `parent_trial_id` and every pre-existing lineage key identical (parametrised over before_trial_id and species). Tests: `tests/unit/test_ap_dgm_prov_planner_proposal_menu.py` (19) + option A's file + `test_autopilot_planner_coordinator.py` + `test_ap63_run_manifest_lineage.py`: 142 passed, run with the orchestrator venv python and system pytest on PYTHONPATH (the venv has no pytest; system python lacks fastapi for conftest). `gitnexus impact` unavailable (orchestrator not indexed); caller blast radius by grep: `select_lineage_parent` has one live caller (`autopilot.py`), `plan_with_providers` one, new params are keyword-only with defaults. **Honest limits:** the proposals are what the PLANNER offered for the trial slot, a menu over candidate ACTIONS, not over lineage parents; the parent rule is still the deterministic latest-same-species promotion, so DGM/HGM parent-selection replay still uses option A's menu and option C adds the proposal-selection decision (which proposal became the trial) as a second replayable decision. A primary-critic revision superseded by a fallback critic is not captured; draft proposals are collected only when the draft parses to an action. **Still needed at hold-lift:** set the flag (see AP-HOLD-RELEASE-REVIEW) and verify the first journal row carries `lineage.planner_proposal_menu`. Option B untouched. [no-belief: code landing default-off; no measurement claimed] [2026-11-09 wrap-up verification: `438cb770` is an ancestor of epyc-orchestrator origin/main; box state unchanged — landing is code only, acceptance still as the box states]
- [ ] **AP-DGM-SEL — Add DGM/HGM formulas to the shared selector replay after `SEQ-SHINKA-1`.** Reuse the exact frozen package, current-policy and score-only controls, holdout, raw per-decision outputs, complete invalid/failure/abstention denominator, and `VB-DGM-1` receipt. Vary only `{DGM transformed-score × inverse-valid-child, HGM clade/CMP}` after predeclaring cold-start semantics. Report parent-choice agreement, held-out continuation, time-split/bootstrap stability, and paired lineage outcomes. Stop if alternative policies choose the same parent on at least 95% of eligible decisions, differ without improving held-out continuation, or reverse across holdouts. A stable gain permits one bounded live paired follow-up; it grants no restart, policy switch, or production authority. Sources: intake-772#record, intake-1626#record, intake-1639#record, intake-1640#record, intake-1661#record.
  - **2026-11-09 operator decision (decision tool): AP-DGM-PROV options A and C chosen, B not chosen.** Both capture paths are built default-off (see the AP-DGM-PROV notes); this box still waits on the hold and on rows produced with `AUTOPILOT_SELECTOR_MENU_CAPTURE` and `AUTOPILOT_SELECTOR_PLANNER_PROPOSAL_MENU` set. Real stochastic selection over an explicit pool (B) is not on the table.
  - **Implementation checkpoint 2026-09-26:** the same root commits implement source-parameterized DGM weights and seeded HGM Beta Thompson sampling with explicit validity, prior, pseudo-descendant, cold-start, tie, and RNG semantics. The runner retains every invalid/failure/abstention, reports choice agreement, paired held-out and lineage outcomes, chronological blocks, cluster bootstrap stability, and the predeclared stop rules. Twenty-nine focused tests pass, including future-leak, derived-menu, missing-counterfactual, digest-tamper, and incomplete-holdout refusals. Synthetic results are conformance-only under `/mnt/raid0/llm/artifacts/ri9-selector-replay-20260926/fixture-results-acceptance/`; the historical effect screen remains open and inference-gated by the missing prospective fields recorded under `AP-DGM-PROV`.
  - **2026-11-09 (RTG-02 audit):** blocked on the AP-DGM-PROV decision above (no selector menu exists to capture; inference is not the first blocker). The "ALE trigger" is defined in the dormant `AP-RI-ALE-1` record: a stable held-out gain by this screen or AP-DGM-SEL.
  - **2026-11-09 audit (RTG-02):** Missing facts (RTG-02): inputs are the root freezer `scripts/research/selector_replay.py` (root commits `37e74b28`, `f434bad5`, `e8ca0811`); sealed audit at `/mnt/raid0/llm/artifacts/ri9-selector-replay-20260926/historical-final/` is `not_evaluable`; the journal/autopilot write path has no eligible-menu, `decoding_id` or holdout field today, so the box cannot become evaluable until the AP-DGM-PROV decision ships its capture.
- [ ] **W-28** **OPERATOR DECISION, deliberately not taken by the subagent:** `:1960` also says reliability
  should have collapsed the run long before 70 questions. Early abort is a live-control-loop policy
  change — *how many consecutive infra-failed rows should abort an in-flight batch, and abort or
  continue-and-mark?* `RELIABILITY_FLOOR = 0.8` already blocks such a run at the gate (as RETRY),
  but only at the END, after the questions are spent. Everything not depending on that answer is done.
  - **2026-11-09 audit (RTG-02):** Anchor `:1960` is unresolvable (no file named). The T1 batch is `eval_tower.py`; the "0% correct over 70 questions" incident is cited at `eval_tower.py:6139` (comment), `RELIABILITY_FLOOR = 0.8` is at `safety_gate.py:150`, and there is NO early-abort in `eval_tower.py` (no consecutive-infra-failure counter found). Decision needed (operator): (A) abort the in-flight batch after N consecutive infra-failed rows and mark the run `infra_aborted` (recommended N=10 and continue-and-mark never); (B) continue-and-mark every row and let the end-of-batch RELIABILITY_FLOOR gate decide (today); (C) abort only when the first K rows are all infra-failed (startup outage). Recommendation: C (catches the 2026-08-03 API-down case with the least policy change).
- [ ] **W-29** **OPERATOR EDIT NEEDED — `human_only_paths.yaml` still calls safety gates unenforceable.**
  Its `conceptual:` block lists "safety gates" as prose-only; that is now **partially false**.
  Agent-typed execution of a derived copy IS enforced by `check_operator_apply_copy.sh`; daemon,
  cron and subprocess execution remain OS-level-only (separate uid / read-only mount). The file is
  human-amendment-only and the trust-boundary hook correctly refused the subagent, so this needs the
  operator. **Known scope limits, stated rather than implied:** a quoted or variable-expanded path
  is invisible (quoted runs are blanked so mentions stay legal — the same trade `check_process_
  pattern_kill.sh` makes), and a copy rewritten from scratch scores low and passes, deliberately.
  This does not make the gate unbypassable; it makes the CHEAP bypass — `cp` + `sed`, minutes of
  work, which is what actually happened — fail.
- [ ] **Behaviour change to ratify or reverse:** operator applies can no longer be run **from a
  worktree** (verified: exit 2 from a live worktree; ordinary worktree work and worktree pytest are
  unaffected, exit 0). Defensible — an apply mutates global state and should run from the canonical
  tree — but it is a real change and five mains work in worktrees. Operator call.
- [ ] **AP-55-ARM** — after one AutoPilot run in shadow (mode A), report how often enforce
      would have held a promotion (from the recorded shadow verdicts), then arm enforce plus
      seed re-runs (`AUTOPILOT_AP55_PROMOTION_GATE=enforce`, `AUTOPILOT_AP55_SEED_RERUN=1`).
      The operator pre-approved option B for after that review (2026-09-16). Needs the AutoPilot
      merge train (`sub/autopilot-train-20260916`, which carries the within-noise AP-55 hold fix
      `f76e65cd`) on orchestrator main first. Filed 2026-09-17 from `2026-09-16-sub-gate-frontier.md`.
      - 2026-09-17 **prepared, not flipped** (orchestrator `cd79b80e`; the train is on main as
        `a1a0251a`). **Gap closed:** in shadow mode `_holds()` returns `[]`, so the recorded
        `eval_details.ap55_promotion_gate.hold` is False on every row and its rate reads 0% no
        matter what. Each trial now also records `would_hold_enforce` (plus reasons) and
        `would_hold_strict`, using the same rule; an errored gate would hold.
        `start_authority_daemon.py` now pins `AUTOPILOT_AP55_PROMOTION_GATE=shadow` and
        `AUTOPILOT_AP55_SEED_RERUN=0`, so an inherited variable cannot arm the shadow run.
        **Runbook:**
        1. Run `python3 scripts/autopilot/ap55_shadow_review.py --since <shadow-run start ISO ts>`.
           It is read-only and reports would-hold count and rate over gated trials, attempted
           promotions and committed promotions, plus a reason histogram. Exit 3 means no shadow
           verdict is in the window, so flip nothing. Rows written before the counterfactual
           field are re-derived and labelled `reconstructed`.
        2. Report the committed-promotion figure.
        3. **The switch:** in `start_authority_daemon.py` `AUTHORITY_ENV`, set
           `AUTOPILOT_AP55_PROMOTION_GATE` `"shadow"` → `"enforce"` and `AUTOPILOT_AP55_SEED_RERUN`
           `"0"` → `"1"`.
        4. Restart through the wrapper; it binds only from then.

        Runbook copy: orchestrator `docs/autopilot/gate-frontier-live-scope-2026-09-16.md`.
        Live journal today: 0 gated rows, exit 3 (no shadow run yet). Tests:
        `test_ap55_arm_review.py` (7) and a launcher pin test.

## Track: autopilot-dashboard-fidelity-audit-2026-07-22

### Autopilot / Orchestrator Dashboard Fidelity Audit — 2026-07-22
- [ ] **W-30** **[C1 fix #2] Manifest writer intent-not-realized gap** — writer lives in
  `scripts/server/runtime_facts_manifest.py` (other-agent ownership); ESC-8 fixes
  already rewrote the writer to derive `selected_servers` from realized state, but
  the live manifest still shows an empty lineup — verify separately.
  **2026-08-11 (`mainB`) — screened, NOT actionable as written: the observation is CONFOUNDED and
  must not be "fixed".** `/mnt/raid0/llm/tmp/orchestrator_runtime_facts.json` (generated
  `2026-08-11T08:19:56Z`) does carry `selected_servers: None` — but **the stack is down**: nothing
  is listening on 8070/8072/8085/8080/8180 (checked). A writer that derives from *realized* state
  is **supposed** to emit an empty lineup when nothing is realized, so an empty manifest is
  evidence the ESC-8 rewrite WORKS, not that it failed. The row was filed while a lineup was
  presumably up, and re-reading it against a down stack inverts its meaning.
  Distinguishing "writer broken" from "nothing running" requires a live stack, i.e. **compute** —
  `inference`-owned, not this lane. Leaving the box open and untouched; re-verify during the
  P0-0 relaunch window, when a realized lineup exists to compare against.
  Related trap already recorded at P0-0 (`numa-topology-cutover-resume-20260730.md`): the derived
  priors are likewise a faithful record of a halves-only launch, not a corrupted file.
  - **2026-11-09 audit (RTG-02):** Missing fact: `scripts/server/runtime_facts_manifest.py` exists; the check needs a realized lineup, so it can only run in the relaunch window (add to the stack bring-up verification), owner = whoever runs the relaunch. Acceptance: with the stack up, `selected_servers` equals the set of healthy launched roles.
- [ ] **W-31** **[C1 fix #3] One env / one SoT across the `--workers 6` pool** — process/launch
  concern (`scripts/server/*`), out of dashboard-file ownership.
  - **2026-11-09 audit (RTG-02):** Missing facts: no owner and no failing evidence recorded; cannot be verified with the stack down. Acceptance: with the API up, each of the 6 uvicorn workers reports identical env for the stack-relevant keys (diff of `/proc/<pid>/environ` for captured PIDs). Owner: whoever owns `scripts/server/orchestrator_stack.py` at relaunch.

## Track: autopilot-decision-plane-audit-2026-07-22

### Autopilot Decision-Plane Adversarial Audit — 2026-07-22
- [ ] **EV-CONF-2 — salient-token confidence source** (filed 2026-07-23): math AUROC 0.40 both arms = geomean anti-discrimination (length confounding). Build answer-token/salient-token confidence; re-baseline math AUROC before any math-domain confidence use. See ESC-7 draft §5.
  - *(2026-10-29, Codex refactor preparation.)* The original 200-row stratified manifest was reproduced byte-for-byte. The current orchestrator venv lacks `datasets`; a private loader resolved the historical bare GSM8K name to `openai/gsm8k`, then the unmodified adapter recovered all 1,819 questions. The original dataset SHA-256 and all 200 sampled qids passed the existing strict checks. The resulting private `--questions-jsonl` file was independently reopened through the actual probe loader: `/mnt/raid0/llm/tmp/codex-ev-conf2-20261029/questions.jsonl`, SHA-256 `798e4f3b973ffb7c153a1438904abec6cc81cc1a1b1a86a0db5a62221a6ee0af`. No inference was run. The current worker registry names Qwen; the original probe-era registry was extracted from orchestrator commit `88a2902d`, and its unmodified role loader resolves the original Gemma target, matching assistant and declared sampling. Future launchers should pin `/mnt/raid0/llm/tmp/codex-ev-conf2-20261029/registry-88a2902d.yaml` (SHA-256 `033d442fa14505fa9b2a667d3bf8089501e033a93ce023dfbf285f2ef3e87320`) and independently verify the live model. The original model and matching assistant remain absent. The historical September 21 GPU recipe predates SW-9 and does not contain the speculative-probability fix; its B-mtp arm is explicitly an artifact control, so that alone does not invalidate the original protocol. C5 source contains SW-9 and its later library exports the new sampler signatures; a fixed-kernel comparison would be separate and still needs a real behavioral smoke. Exact model identity and reconstruction notes: `/mnt/raid0/llm/tmp/codex-ev-conf2-20261029/FINDINGS.md`. This is preparation, not a math rebaseline. [no-belief: model-free preparation only]
  - *(2026-11-24, scorer v2.)*
    - **Do not run the probe on `sample_manifest.json`.** It was drawn from v1 `math_verify` labels, and 86 of its 100 "E7c-wrong" rows are right under `strict_finals_v2_20261124` (orchestrator `4110ed1c`).
    - **Use the v2 manifest:** `orchestration/reports/ev_conf2_probe/sample_manifest_v2.json` at orchestrator `ec0ba432`, sample sha `e42594f4…bf161f6`. It was drawn with seed 42 from the v2 replay labels.
    - **Use `--reweight-prevalence 0.9721`** (v2 scored-only accuracy, 1637/1684), not 0.7886.
    - **Strata:**
      - `v2_wrong` has 65 rows, the whole achievable set: 42 wrong in both arms, 5 in worker_general only, 12 in worker_math only, and 6 where worker_general errored. The label therefore means "wrong under v2 in at least one E7c arm".
      - `v2_right` has 100 rows, drawn from 1625.
      - AUROC has 65 negatives, so its CI will be wide.
    - **Arms:** A and B are unchanged. The probe still needs an inference slot.
    - **Premise:** the "AUROC 0.40, length confounding" premise above is a v1-label figure. The v2 re-score gives AUROC 0.46/0.47 and tokens AUROC 0.60/0.68. Any v2 AUROC is an observation and lifts nothing on its own.
    - **exact_match:** the v2 replay shows zero flips on all 344 seeding-diagnostics rows plus the 39 short_mk_voting completions with stored full text. CT-1/CT-1b store 200-character tails only, so they can't be re-scored. [no-belief: model-free preparation and replay of stored answers]
  **Scoping (2026-07-23):** (a) Candidate sources, cheapest first: ANSWER-SPAN geomean (confidence
  over only the final-answer tokens — directly attacks length confounding; the boxed/final-answer
  extractor from SCORE-03/16 already locates the span); salient-token (min-prob or high-entropy
  decision tokens); self-consistency proxy (k-sample agreement — costs k× inference, last resort).
  (b) BLOCKER: per-token logprobs are NOT persisted (sidecar stores only the aggregate geomean) —
  offline re-scoring of E7c is impossible; EITHER extend the sidecar to persist the top-1 logprob
  vector per row (cheap, do first) THEN a ~200-row math probe suffices to compare sources, OR run
  a fresh instrumented probe. (c) Success gate: candidate source AUROC materially >0.5 on the math
  probe with ECE not degraded; then re-baseline math via a full arm and amend P-CAL. (d) Owner:
  eval-tower program, post-EV-BASELINE-E7 in priority order unless the operator promotes it.
  - **2026-09-16 (sub-evconf2): blocker (b) closed on the capture side.** Orchestrator `b98dee18` on branch
    `sub/evconf2-20260916`, merged to orchestrator `main` at `d8b915ee`.
    - What landed:
      - `scripts/autopilot/token_confidence.py` stores, per question-result sidecar row, the sampled-token logprob
        vector and the truncated top-k entropy vector (u16 millinats, 2 B/token, capped at 8192 tokens by
        keeping the head quarter plus the tail), plus the answer-span token indices from the SCORE-03/16
        `debug_scorer` extractors.
      - The key is additive (`token_logprobs`), so old sidecars stay readable. It is on by default;
        `AUTOPILOT_EVAL_TOKEN_LOGPROBS=0` turns it off.
      - Pure confidence sources: full/real-token/answer-span geomean, answer-span min, salient min-prob,
        high-entropy top-10%, and mean-entropy. Entropy is available because `n_probs=5` →
        `top_logprobs=5`. It is a lower bound from the top-k plus the lumped residual.
      - Offline tool `scripts/analysis/confidence_source_compare.py`: AUROC plus bootstrap CI, closed-bin ECE,
        paired ΔAUROC against the legacy geomean, and `--reweight-prevalence`.
      - 21 tests pass. The neighbouring eval tests pass too (406).
    - **FINDING (observation; source-read plus offline re-read of the E7c sidecar): the E7c math AUROC 0.40 is
      probably a speculative-decoding instrument artifact, not length confounding.**
      - llama.cpp `server-context.cpp` sets `result.prob = 1.0f; // set later` and `// TODO: set result.probs`
        for every draft-accepted token. The same code is in v7 (the E7c kernel) and v9.
      - E7c `worker_general`/`worker_math` both ran gemma-4-26B-A4B-it-ORIG-Q4_K_M with `draft-mtp`
        (`draft_max=2`) on the 4 CPU quarters.
      - In the E7c worker_general sidecar, 1335/1684 scored rows have `confidence == 1.0` at 6 d.p. and there
        are only 52 distinct values. The implied total NLL of a ~330-token derivation has a median of
        0.0005 nats, which real token probabilities cannot produce.
      - Mechanism: the geomean ≈ a handful of real tokens diluted by p=1 placeholders, so longer outputs look
        more confident. That matches the observed `-tokens_generated` AUROC of 0.58 (0.59 for worker_math).
      - The rounding also moves the sidecar-derived AUROC to 0.437, against the in-memory 0.401. ECE
        reproduces exactly.
      - Implication: every confidence source is void on any spec-on run, including the EV-4c code AUROCs if
        frontdoor ran MTP. The capture now marks placeholders (`n_placeholder`) and excludes them from the
        real-token sources. A kernel fix (populating accepted-token probs from the verify batch) is
        `llama.cpp-experimental` work.
    - **Probe spec (the next step; needs inference, not run):**
      - Rows: 200 math rows from the E7c dataset (sha256 `38e582cf…`, GSM8K+MATH-500). Draw 100 rows that E7c
        worker_general scored wrong and 100 it scored right (qid join, seed 42), so AUROC has about 100
        negatives. Score with `math_verify`, `production_temp_seed42`, `top_logprobs=20`.
      - Arms, same rows in each, served serially from ONE server:
        - **A, spec OFF.** This is the measurement.
        - **B, the same GGUF with `draft-mtp` ON.** This is the artifact control: it should reproduce
          AUROC < 0.5 with `n_placeholder` > 0.
      - Model and role: to be comparable with E7c, use **gemma-4-26B-A4B-it-ORIG-Q4_K_M in the
        worker_general role** with the E7c prompt path (`/v1/chat/completions`). Kernel and device differ
        from E7c (v7 CPU vs v9 HIP), so comparability is WITHIN the probe. Arm B stands in for E7c's
        instrument, and per-qid answer agreement with E7c is reported.
      - Read: `confidence_source_compare.py question_results.<arm>.jsonl --reweight-prevalence 0.7886`.
        Scoping (c) is read by a human from the per-source AUROC CI and ΔECE.
      - Runner gap: `eval_batch_serving_evaltower_window.py --mode math_rebaseline --n 200` can only draw
        unstratified rows, and only through the orchestrator role. A spec-off test port therefore needs
        either a stratified-qid option plus a role→test-port override, or a small direct llama-server
        driver that reuses the adapter, `score_answer_or_error` and `_EvalQuestionJsonlWriter`.
    - **GPU feasibility:**
      - Yes. gemma-4-26B-A4B Q4_K_M (16.8 GB) is proven correct on the MI210 HIP path, under MTP too
        (observation, `project_mi210_hip_graph_capture`). About 72k generated tokens per arm means minutes,
        not hours.
      - Qwen3.8-27B-Q8_0 (the live architect_general/coder_escalation on :8083) and Qwen3.6-35B-A3B-MTP-Q8_0
        (37.8 GB) also fit and are proven, but they are NOT E7c-comparable. Use them only as a
        generalization arm, and only with spec OFF, because the live :8083 runs MTP.
      - Serving on the GPU needs a spec-off test-port launch. That is an inference slot and a region claim,
        not a stack change.
  - **2026-09-16 (sub-evconf2-probe): runner gap closed and belief writer wired, zero inference.**
    - Orchestrator `f2e9ee07` + `7cc118da` (branch `sub/evconf2-probe-20260916`, from `b98dee18`, merged to `main` at `88a2902d`):
      `scripts/analysis/confidence_probe.py`, the direct driver.
      - Sample: seeded stratified draw (100 E7c-wrong and 100 E7c-right worker_general rows, seed 42). Row ids and
        qids are committed in `orchestration/reports/ev_conf2_probe/sample_manifest.json` (sample sha `66763b0b…`,
        source 1684 scored at 0.7886). The driver refuses to run if the dataset sha drifts from E7c `38e582cf…` or
        any qid drifts.
      - Requests: any OpenAI-compatible `--endpoint` over `/v1/chat/completions`, with the worker_general
        per-request sampling taken from the backend's own `_apply_deterministic_sampling` over the registry
        (temp 0.3, top_k 40, top_p 0.95, rp 1.1, seed 42). The direct-stage cap (2048) and stop list are used,
        the closing `</answer>` tag is restored, and `top_logprobs=20` is set. Scoring uses `math_verify`.
      - Persistence: rows go through `_EvalQuestionJsonlWriter` with the `token_logprobs` capture plus a `probe`
        key, one row at a time and resumable. `serving_identity.<arm>.json` records `/v1/models`, `/props` and
        `/slots`. `/props` `speculative.*` is recorded but untrusted, because llama-server fills it from
        sampling defaults.
      - **Arm A fails closed (exit 3)** on `/slots` speculative=true, on `timings.draft_n>0`, or on any
        placeholder token, and the offending row goes to `rejected.<arm>.jsonl`. Arm B refuses a server that
        never speculates.
      - Tests: 18 mocked-endpoint tests; the 342 neighbouring unit tests pass.
    - **Capture fix in the same commit:** the direct stage stops on `</answer>`, so the token stream ends inside
      the tag, and `locate_answer_span` then included the `<answer>` tag tokens in the "answer span". A new
      `unterminated_answer_tag` rule mirrors `_restore_stripped_answer_stop`.
    - **Runner recipes** (`confidence_probe.py --print-recipes`; NOT run):
      - Common launch: `env -u HSA_OVERRIDE_GFX_VERSION LD_LIBRARY_PATH=<build-fold-ef81196d5/bin>
        OMP_NUM_THREADS=1 taskset -c 184-191 …/build-fold-ef81196d5/bin/llama-server -m
        gemma-4-26B-A4B-it-ORIG-Q4_K_M.gguf --device ROCm0 -ngl 99 --jinja --reasoning off -fa on -ctk q8_0
        -ctv q8_0 -c 16384 -np 1 -t 8 -tb 8 -ub 512 --no-mmap --metrics --slots`.
      - **A-specoff** runs on :18381 with the common launch unchanged.
      - **B-mtp** runs on :18382 and adds `-md gemma-4-26B-A4B-it-assistant-v6-Q8_0.gguf -ngld 99 -devd ROCm0
        --spec-type draft-mtp --spec-draft-n-max 2 --spec-draft-p-min 0.0`.
      - Flag spellings were checked against the champion `libllama-common.so` strings.
      - Order: re-hash the binary, run `verify_ggml_linkage.sh`, then the `--manifest-only` dry draw. Then for
        each arm serially: launch, probe, `compare --out`, and the belief capture. Sample VRAM and KFD during
        each arm, and kill only the captured PID.
    - **Belief writer VB-EVCONF2:** root `c8c68662` (branch `sub/evconf2-root-20260916`, merged at root `1e1de5fb`, fix `4fe47225`). See
      `vidya-belief-substrate-program.md`.
    - **Contamination sweep:** the EV-4c code baselines were also served with `draft-mtp` on (frontdoor
      `draft_max=4`), but show no 1.0 saturation (0/820, 2/817), so their contamination is unmeasured, not
      absent. The citation list is in `progress/2026-09/2026-09-16-sub-evconf2.md`, and the caveat task is
      VB-EVCONF2-CAVEAT.
  - **2026-09-16 (wrap-up):** both orchestrator branches are merged (`d8b915ee`, `88a2902d`); the capture
    takes effect at the next AutoPilot restart / API reload. The A-specoff / B-mtp probe itself is still
    inference-gated and not run, so this box stays open.
  - **P-CAL caveat — operator decision 2026-09-16, option (a):** the ratify script merged at root `17619015`
    (`scripts/operator/ratify_pcal_specdec_contamination_20260916.sh`, wrapper
    `scripts/operator/run_pcal_ratify_20260916.sh`). **Waiting on the operator to run
    `run_pcal_ratify_20260916.sh`** (human-only trust boundary). Detail:
    `progress/2026-09/2026-09-16-sub-pcal-ratify.md`.
  **Intake 2026-09-23 (jev-exl3):** (i) before launching a separate spec-off server, test whether a per-request
  `"speculative.n_max": 0` on the live v10 server yields fully populated per-token probs — the probe's fail-closed checks on
  draft_n>0 and placeholder tokens detect a miss (intake-1521). (ii) External expectation for the spec-OFF math arm:
  mean-token-prob AUROC 0.690 on GSM8K (8-SLM range 0.662-0.723), ~0.72 across GSM8K/MultiArith/SVAMP, near-random on
  AQuA; a spec-OFF result near or below 0.5 points at the instrument first (intake-1525).
  - 2026-11-09 apr2 second-pass: re-checked, no code left to write here. The capture side (`scripts/autopilot/token_confidence.py`), the pure sources (answer-span geomean/min, salient min-prob, high-entropy, mean entropy) and the offline comparer (`scripts/analysis/confidence_source_compare.py`) are landed with tests (`tests/unit/test_ev_conf2_token_confidence.py`, `test_ev_conf2_confidence_probe.py`). What remains is the instrumented ~200-row math probe and the speculative-decoding-probability question: both need inference. Not edited further.

## Track: batched-edit-parallel-apply

### Batched Structured Editing + Parallel Apply Fan-out
- [ ] **BEP-2 / J8 — CPU latency A/B for the legacy structured patchset path.** Head-to-head bench: batch-edit mode vs interleaved Root LM loop on a coding/edit workload — measure round-trip count, total prefill tokens, end-to-end latency, bundle/context size if DCP is enabled, patch-parse failure rate, apply failure rate, verification pass rate, and quality. This no longer gates practical multi-file coding remediation because the separate `force_mode="edit"` transaction has already solved that blocker. Run BEP-2/J8 only if its answer would change whether the legacy `batch_edit_mode` patchset path is kept, retired, or exposed as a narrow task-class knob. First run an offline replay with already-known patches to estimate deterministic apply overhead; then run inference. *(Inference-gated — prepare commands, user runs; standalone llama-bench only for raw speed per `feedback_speed_verify_via_llama_bench`.)*
- **[declined: ws58 2026-11-03 content-review: merged into BEP-2 as its conditional]** **BEP-3 — Autopilot search-space knob.** If BEP-2 is positive, expose batch-vs-interleaved as a StructuralLab boolean (or per-role/per-task-class knob) so autopilot can find where each wins. Wires into autopilot-continuous-optimization search space. The knob must be task-class aware because run-test-iterate tasks may require interleaving while mechanical multi-file edits may benefit from batching.
- [ ] **BEP-5 — Sandbox-before-disk + granular accept/reject (general).** Generalize Meta-Harness Tier-2's git-commit-before / ast-validate discipline beyond the 4-file allowlist into a general "stage in sandbox/worktree → reviewable diff → independent verify → accept/reject per file or hunk → commit" apply path. Safety-gated — design most carefully (autonomous general code edits). Use base-hash preconditions to reject stale patches, forbid edits outside the declared scope, and always run a whole-repo verification pass after per-file verification because cross-file errors are invisible to isolated checks.
  - **2026-11-09 (apr2 third-pass) PARTIAL, default-off, box stays OPEN (safety-gated):** epyc-orchestrator branch `apr2/third-pass-20261109` `edea850d`. `src/batch_edit_review.py` (`review_patchset`) adds the general apply path in front of the existing `batch_edit_runner` sandbox: declared-scope allowlist (an out-of-scope, absolute, `..` or rename-target path rejects the whole set before staging), full-tree sandbox, per-file base-hash precondition (stale files rejected, never rebased), reviewable unified diff per file, per-file or per-HUNK accept/reject through an injected `decide`, dependency-rejected cascade, optional per-file verify, then a WHOLE-REPO verify over the accepted set (failure rejects everything accepted; a missing whole-repo verifier means not promotable; no `decide` means nothing accepted). It never writes the live tree or commits: promotion stays `promote_sandbox`. Flag `BEP5_REVIEW_ENABLED` (`review_enabled()`), nothing imports the module yet. 13 new tests plus the 23 `test_batch_edit_runner.py` tests pass (`--noconftest`). **Not done:** the commit step, a reviewer implementation (the `decide` callback is an interface; no autonomous approver is built, by design), the production whole-repo verifier, and any wiring into an autonomous edit path, which is the part needing "most careful" design review. [no-belief: source and fixtures only] [2026-11-09 wrap-up verification: `edea850d` is an ancestor of epyc-orchestrator origin/main; box state unchanged — landing is code only, acceptance still as the box states]

## Track: bep-dcp-falsification-harness

### BEP-2 / DCP-6 Falsification Harness
- [ ] **DCP-6-AP — deploy attestation + inference gate:** launch-code provenance is satisfied (`server_launch_git_sha=eeb8cce`, ancestor of `2e2e0d3` and `756c96b`; current API `git_sha=27e09a1`). Orchestrator `670aab4` records the 2026-06-19 `dcp6a-deploy-boundary-check` attestation with GitNexus drift clean and all 6 API workers sampled, but it is not a clean deploy gate because **feature-flag intent diffs remain** and the run still needs an **operationally clean host-quiet window**. Clear that remaining attestation warning at the next host-quiet boundary, then run inference and record top-up rate, token overhead, and success deltas.
  - **Two of the three original caveats are FALSIFIED — do not re-raise them** (falsified by `mainC` 2026-08-13; annotated here 2026-08-16). Original wording: *"...because ~~llama-server executable paths are deleted~~, feature-flag intent diffs remain, and ~~`AUTOPILOT_TOOL_SENTINELS` is absent from the API parent env~~."* Evidence: (a) `/mnt/raid0/llm/llama.cpp/build/bin/llama-server` **exists**, rebuilt 2026-08-10 22:40; (b) `AUTOPILOT_TOOL_SENTINELS` **is set at launch** — `/mnt/raid0/llm/epyc-orchestrator/scripts/server/orchestrator_stack.py:2198` `env["AUTOPILOT_TOOL_SENTINELS"] = "1"`. The 2026-06-19 attestation text is retained above as the historical record; the blocker list is what changed.
  - **2026-11-09 audit (RTG-02):** Premise stale: the cited API `git_sha=27e09a1` and `server_launch_git_sha=eeb8cce` provenance, and the 2026-06-19 `dcp6a-deploy-boundary-check` attestation, describe a pre-v10 stack. Production now serves llama.cpp from the kernel store (`/mnt/raid0/llm/kernels/production/{cpu,gpu}` -> `kernels/builds/*-20260921-ffc1bac82/bin`); the in-tree `llama.cpp/build/bin` binary is v9 and does not serve. The "falsified caveat" about the in-tree binary is moot. Rewrite: at the next host-quiet window, redo the attestation against the then-current API git_sha and the kernel-store digest (`verify_kernel_store.sh`, `verify_ggml_linkage.sh`), clear any feature-flag intent diffs, then run the DCP-6 inference gate and record top-up rate, token overhead and success deltas.
      · class: inference
      · done when: fresh deploy attestation against current API git_sha and kernel-store digests (`verify_kernel_store.sh`, `verify_ggml_linkage.sh`) passes with zero feature-flag intent diffs at a host-quiet window, and the DCP-6 inference gate records top-up rate, token overhead, and success deltas
- **[declined: ws58 2026-11-03 content-review: optional by its own text]** **J8 optional provenance**: run the legacy batch-edit vs interleaved-REPL A/B only if the batch-edit path itself still needs a keep/kill result. It is no longer a blocker for multi-file coding completion.

## Track: evidence-plane-event-sourcing-and-narrative

### Evidence Plane — Event-Sourced Runtime + Narrative Regeneration
- [ ] **W3 — rotation snapshots** (impl 3.2, ~1 day): journal segments per 1000 trials chained with a snapshot row (full reconstructed view + policy version); rebuild = snapshot + tail fold. **W3a snapshot-event substrate landed 2026-06-14** in `epyc-orchestrator` `5561f48`: `ExperimentJournal` supports typed append-only `journal_snapshot` ledger rows with `through_trial_id`, `policy_version`, `actor`, `parent_snapshot_hash`, computed `snapshot_hash`, and a snapshot payload; `journal_snapshot_events()` and `latest_journal_snapshot_event()` return loaded snapshot events in ledger order. Snapshot rows do not count as trials and do not advance `next_trial_id`. **Read-only replay diagnostics landed 2026-06-14** in `26d875e`: pure `src/autopilot_core/journal_snapshot_replay.py` plus standalone `scripts/autopilot/journal_snapshot_replay.py` validate the latest `journal_snapshot` hash, count tail trials, compare a snapshot archive payload to current-policy prefix replay when an archive payload exists, and warn when post-snapshot supersession events target the snapshot prefix. **Default-dry-run builder landed 2026-06-14** in `5035987`: `scripts/autopilot/journal_snapshot_create.py` reconstructs the current full-journal archive payload, reports readiness, refuses duplicate/up-to-date snapshots unless `--force`, and appends a `journal_snapshot` only with explicit `--append`. One live append-only runtime event was then created with `python3 scripts/autopilot/journal_snapshot_create.py --append`, covering trial `804` with hash prefix `6b48abcf6923` at about `2026-06-14T01:25:24Z`; `journal_snapshot_replay.py --strict` verified `1` snapshot event, hash `match`, replay `archive_prefix_match`, and `tail_trials=0`. **Bounded replay readiness reporting landed 2026-06-14** in `48d0ec1`: snapshot replay diagnostics now report `bounded_replay_readiness` as `current`, `tail_unverified`, `prefix_invalidated`, or `not_ready`, while preserving hash and replay status separately; strict CLI mode now requires readiness `current`, not merely archive-prefix match. **Current-snapshot authority consumption landed 2026-06-20** in `f945f15`: `_journal_archive_payload_for_authority()` now uses the latest snapshot archive directly when `archive_payload_from_current_snapshot()` proves the snapshot is hash/prefix verified and has no post-snapshot tail; otherwise it keeps the existing full-journal replay path. **Representative replay-state snapshot live append completed 2026-06-20**: after `0c3c25ed`, a controlled append-only runtime snapshot was created through trial `892` while trial `893` was mid-eval, with hash `235ca94c4855`, parent `389faac1994f`, replay-state version `representative-replay-state-v1`, and `37` clusters. `journal_snapshot_replay.py --strict` verified `3` snapshot events, hash `match`, replay `archive_prefix_match`, `bounded_replay_readiness=current`, and `tail_trials=0`. The already-running W4/W6 AutoPilot process still predates the consumer code and was not restarted; the next controlled restart can consume the current snapshot directly, while future post-892 tails still rely on the bounded tail-fold path. Remaining acceptance: demonstrate bounded startup cost after a controlled restart and keep verifying post-snapshot tails as new trials accrue.
  - 2026-09-16: **segment chaining landed** in `epyc-orchestrator` `b7a61c02` (branch `sub/autopilot-evidence-20260916`, merged as orchestrator `753343f5`).
    - **Segment snapshots.** `ExperimentJournal.record()` now appends a `journal_snapshot` row (policy `journal-segment-snapshot-v1`, actor `experiment_journal.segment_rollover`) as the LAST row of the closing shard whenever the next trial starts a new 1000-trial segment. The row is parented on the previous snapshot hash and carries `snapshot.segment` metadata. It fails open, is skipped when a snapshot already covers the segment, and can be turned off with `segment_snapshots=False`. The build costs about 3.7 s per rotation on the live journal (dry run, 1372 trials).
    - **Chain verification.** `verify_snapshot_chain()` checks hash, parent linkage and monotonic `through_trial_id` across the whole chain. The live chain is `ok`: 7 events, head at trial 1458.
    - **Proof.** `tests/unit/test_journal_segment_snapshots.py` (10 tests) shows snapshot + tail fold == full fold on a 3-segment fixture, with and without a tail supersession.
    - **Two defects fixed.**
      - Prefix replay counted post-snapshot tail-only supersessions, so it reported false `archive_prefix_drift`.
      - The authority path consumed any verified snapshot whose `objective_policy` matched, ignoring `exclude_before_ts` and deinflation. An unscoped snapshot could therefore have handed pre-epoch entries to the live frontier. The new `_snapshot_scope_matches()` fails closed.
    - **Scoped snapshots**, follow-up `06cf82dc`.
      - Segment snapshots are folded under the live authority scope: objective policy plus `pareto_exclude_before_ts`. The scope is synced from state at startup and before each trial write, and active deinflation disables snapshots.
      - Diagnostics verify a prefix under the scope the snapshot recorded in its own payload.
      - The tail fold honours the recorded epoch and returns `None` if a tail row predates it.
      - Tests (14 total) cover a scoped snapshot verifying and being consumed under a matching live scope, and a mismatched scope falling back to full replay.
    - **Live finding (read-only).** The latest live snapshot, through trial 1458 (`terminalize_e8_speed_frontier.py`, 2026-07-27), is `prefix_invalidated`.
      - Under scope-aware replay, the only remaining difference is `t0_audit` (2 entries in the snapshot vs 0 in the replay). The terminalizer payload is not a pure fold, so the invalidation is correct.
      - Live startup therefore stays on full replay.
      - The live state epoch (`pareto_exclude_before_ts=1786378983`, 2026-08-10) is later than every journaled trial (the last is 2026-08-09, #1505), so the live frontier is currently empty of journal rows either way.
    - **Remaining acceptance.** The post-restart bounded-startup demonstration after the first automatic segment snapshot.
    - **Deploy.** Takes effect at the next AutoPilot restart; the first automatic segment snapshot lands at the 1999 → 2000 rollover.
  - **2026-11-09 audit (RTG-02):** Remaining scope stated: only the post-restart bounded-startup demonstration after the first automatic segment snapshot (1999 to 2000 rollover) remains; all code is landed and the live chain verifies (head trial 1458, `prefix_invalidated` so startup uses full replay). With the new era the journal restarts its counter story: re-check whether the 1000-trial segmentation still applies before running. Needs a run to reach the 2000-trial rollover or a synthetic fixture run.
- [ ] **W6 — strategy provenance** (impl 4.2, ~2 days, needs W1): `strategies.db` rows gain `evidence_trial_ids`; `retrieve()` filters rows citing superseded/excluded trials (extend the AP-28 staleness pattern, ledger-keyed); distill must cite trial-ids per insight or the insight is skipped/quarantined. Partial read-side guards: `005e836` makes `distill_knowledge` consume `entries_with_supersessions()` when available; `0f07644` makes `StrategyStore.retrieve()` accept `excluded_trial_ids` and derives initial exclusions from the folded journal view; `8a98868` adds the additive SQLite `evidence_trial_ids` column, stores analyzed/distilled trial IDs on StrategyStore entries, filters retrieval when any evidence trial intersects the folded journal exclusion set, broadens `_build_mutation_context` exclusions to corrupted, non-`ok`, explicitly excluded, and learning-excluded folded rows, and falls back to `source_trial_id` for legacy rows with empty evidence lists. **Per-insight evidence requirement landed 2026-06-14** in `e78a380`: the distillation prompt requires each insight to carry `evidence_trial_ids`; `EvolutionManager.distill()` validates those IDs against the analyzed rows, permits only the single-row fallback for one-row distillations, skips ungrounded multi-trial insights, and returns `status: skipped` if no grounded insight remains. **Promotion evidence propagation landed 2026-06-14** in `433f6e8`: `KnowledgeDistiller` reads evidence IDs from source rows and carries them through raw-to-pattern and pattern-to-convention promotions, so retrieval quarantine by excluded evidence IDs also hides promoted pattern/convention rows whose underlying evidence is superseded or excluded. **Folded evidence-view centralization landed 2026-06-18/19** in `327218c` and `de07542`: `excluded_strategy_evidence_trial_ids()` is the shared quarantine helper, `StrategyStore.retrieve_for_journal()` computes exclusions from the supplied journal, and `_build_mutation_context()` routes through that wrapper with a legacy-test-double fallback. **Convention audit-table evidence propagation landed 2026-06-19** in `5544a6e`: dedicated `strategy_conventions` audit rows now store, migrate, list, and propagate `evidence_trial_ids` during MDL compression and raw-to-pattern promotion. **Legacy quarantine fallback fail-closed behavior landed 2026-06-19** in `15f3ec8`: `KnowledgeDistiller` and `StructuralLab` now raise if a caller supplies a journal or explicit excluded-trial set but the injected store lacks `strategy_entries_for_distillation()` or `strategy_rows_for_compression()`, so journal-aware promotion cannot silently fall back to raw SQL. **Journal-keyed frontier strategy projection landed 2026-06-19** in `887de60`: AutoPilot no longer writes B1 frontier strategy rows before `journal.record()`; it records the `JournalEntry` first, then projects the row through deterministic `StrategyStore.store_frontier_journal_entry()` IDs (`journal-frontier-trial-<id>`), skipping non-frontier, non-`ok`, bug-corrupted, or learning-excluded rows and making retry/restart projection idempotent. **Frontier strategy generated-projection audit/sync landed 2026-06-19** in `d9dd372`: `StrategyStore.frontier_journal_projection_report()` audits folded-journal frontier rows against deterministic StrategyStore projections, `sync_frontier_journal_entries()` inserts only missing safe rows, and `scripts/autopilot/strategy_projection_report.py --strict` now reports a clean live view (`expected=59`, `projected=59`, `missing=0`, `unexpected=0`, `mismatch=0`). Remaining W6/W1 work: any future strategy-consumer audits before declaring full closure.

## Track: evidence-plane-instrument-repair

### Evidence Plane — Instrument Repair (Phase-0 hotfixes + pool sampling)
- [ ] **W6 — rotating audit block** (impl 2.2, 1 day): +10 fresh stratified pool questions/trial, trial-id-seeded; overfit alarm (core-delta vs audit-delta correlation) + pool-level estimator. **Current-lineage code substrate branch-ready 2026-06-14**: stacked on W5 in worktree `/mnt/raid0/llm/tmp/core-v2-current-refresh-20260614`, branch `feat/w6-rotating-audit-block-current-20260614`, commits `20a1573` (`Add default-off W6 rotating audit block`) and `1b9cbb2` (`Add W6 audit block report`). Adds default-off `AUTOPILOT_W6_AUDIT_BLOCK=1`, `AUTOPILOT_W6_AUDIT_N`, and `AUTOPILOT_W6_AUDIT_EVERY_N_TRIALS`; `dispatch_action()` threads `trial_counter` into `EvalTower`; T1 appends deterministic trial-id-seeded audit rows, journals compact per-qid `partition` fields, and exposes partition quality/count summaries in `eval_details.details`. The report tool reads partitioned journal rows and emits read-only core-vs-audit quality/divergence diagnostics. **Live-tree no-inference check 2026-06-15**: focused W6 pytest passed (`7 passed, 15 deselected`), and current-journal `audit_block_report.py` found `trial_count=701`, `audited_trial_count=0`. **Standalone W6 plumbing probe 2026-06-15**: `AUTOPILOT_W6_AUDIT_BLOCK=1 AUTOPILOT_W6_AUDIT_N=2 AUTOPILOT_W6_AUDIT_EVERY_N_TRIALS=1 AUTOPILOT_EVAL_CONCURRENCY=1 timeout 600s uv run python scripts/autopilot/core_v2_calibrate.py --calibration-id w6_audit_plumbing_20260615T082700Z --out-jsonl /mnt/raid0/llm/tmp/w6_audit/w6_audit_plumbing_20260615T082700Z.jsonl --n 5 --repeats 1 --seed 42 --trial-id-base 910010` wrote one standalone row with reliability `1.000`, partition counts `core=5` and `audit=2`, report `orchestration/reports/w6_audit_plumbing_20260615T082700Z.{json,md}` (`audit_quality_0_3=1.5`, `core_quality_0_3=1.8`). The aborted larger `3x100` smoke produced no JSONL row and is not evidence. **Shadow-only guard 2026-06-15**: Orchestrator `a4d510a` added default-on `AUTOPILOT_W6_AUDIT_SHADOW_ONLY=1`, so future W6 audit rows remain in the per-question ledger/reporting partitions while decision metrics stay paired-core-only unless the operator explicitly sets `AUTOPILOT_W6_AUDIT_SHADOW_ONLY=0`. **Startup hygiene 2026-06-15**: Orchestrator `51268f7` makes direct AutoPilot startup repair archive-authority drift from journal fold before lifecycle saves; validation included 58 archive/recovery/preflight tests, full preflight `11/11`, and no-trial start/shutdown. **Live collection posture 2026-06-20**: after trials `889/890` exposed that default eval fanout could overrun the current full-only fleet, orchestrator `c13e5ae` added live-fleet-capped default eval concurrency plus compact `error_detail` telemetry; focused validation passed (`44` pytest tests, ruff, diff-check). Orchestrator `9a634a95` adds W6 audit visibility to aggregate restart readiness, with `--require-w6-audit` blocking on the active gaming alarm. Current run `autopilot_w4w6_codex_pair_after_alias_20260620T172927Z` is live with `AUTOPILOT_W6_AUDIT_BLOCK=1`, `AUTOPILOT_W6_AUDIT_N=10`, `AUTOPILOT_W6_AUDIT_EVERY_N_TRIALS=1`, `AUTOPILOT_W6_AUDIT_SHADOW_ONLY=1`, and `--max-trials 930`; durable evidence is recorded through trial `901`, with heartbeat trial `902` active. Remaining W6 acceptance needs clean alarm-free audit evidence before any overfit/generalization policy claim.
  - **2026-11-09 audit (RTG-02):** Verified partial only, left unticked: code is on origin/main (`eval_tower.py:6878,7010`) and the daemon pins `AUTOPILOT_W6_AUDIT_BLOCK=1`, `AUDIT_N=10`, `SHADOW_ONLY=1` (`start_authority_daemon.py:98-101`), but the box names its own remaining acceptance: clean alarm-free audit evidence before any overfit/generalization claim, which needs a run. The worktree path and short SHAs in the box no longer resolve. Counts as shadow-wired, not done.
- [ ] **W8 — promotion evals** (impl 2.4, ~1 day wiring): `confirmed` candidates trigger a fresh stratified n=200–500 draw; promotion needs core-confirmed AND promotion-delta CI excluding regression. Acceptance: per MEASUREMENT.md P-QUAL-PROMO. **2026-07-05 report-plane status**: sparse-baseline false AP-24 failures are repaired in orchestrator `b2deb1b5`, benign `seq_accumulating` AP-24 `excluded` snapshots stay active in W8 trajectory reporting in `076699ff`, and the replay-eligibility refresh in `b8cb6e26` makes benign excluded accumulating candidates replayable in planner evidence. A fresh sidecar audit found the reports agree and no safe report-only bug remains. The stale `seed_batch` blocker state is superseded by the live `a13a2948` candidate-generation canary: trial `1194` produced a replayable `chat_pipeline` numeric attempt with applied threshold `0.8742715026951258`, then reverted on `tool_use` regression and blacklisted only that exact param. W8 remains open until a keepable replayable candidate gets sequential confirmation and fresh promotion-eval proof.
  - **2026-11-09 audit (RTG-02):** Premise superseded: promotion is now staged multi-tier. The daemon pins `AUTOPILOT_MULTITIER_PROMOTION=1` (`start_authority_daemon.py`, "staged-multitier-v1": T1 screens, matched T2/T3 evidence binding, then a final fresh T1 baseline-promotion draw). The "fresh n=200-500 draw" wording is the pre-multitier design; acceptance should be re-read as P-QUAL-PROMO satisfied via that staged path. The `a13a2948` canary and trial 1194 are Jun-Jul 2026 history. Stays open until a keepable candidate passes the staged path in a new-era run.
- [ ] **W-32** **(Z) Fix the llama-server log retention hole.** [too-big: retention ownership and missing-window cause require subsystem investigation] A correctness question about production
      (upstream #27442, disclosed 2026-08-20) **could not be answered from retained evidence**: no
      llama-server or orchestrator log on disk is newer than 2026-08-11, a nine-day gap spanning
      disclosure. Where the frontdoor log *does* cover, it is clean — 11,670 timing lines, zero
      instances of the failure signature, six healthy requests at ≥16K including one at 64,019 prompt
      tokens — which is a genuinely useful negative, but only for its window.
      Fix retention for `epyc-orchestrator/logs/llama-server-*.log`.
      **Recorded so it is not re-raised as a detector gap:** the `empty_generation` detector
      (`llama_server.py`, `_is_empty_long_generation`) is **active** at its 30 s default and its logger
      channel is retained. Because the failure occurs on a *cold full prefill* — minutes of CPU at
      17K+ tokens — that threshold is comfortably exceeded, so the detector is **not blind** to the
      mechanism and its silence is meaningful. Retention is the gap; the detector is not.

  - Historical partial checkpoint, 2026-10-30 (not task completion): orchestrator `4cd6622f37079f44477ed3f138cc99639ef71685` changes the remaining legacy shell truncation to append and adds a UTC launch boundary, matching the current stack launcher. The prior checkpoint reported a redirect fixture and syntax check, but that implementation commit contains no relevant production-retention regression test. No copy-truncate/rotation/cron/deletion or service operation was applied. This prevents loss of already emitted bytes across that launch path; historical missing windows cannot be reconstructed and emission/external-deletion guarantees are not inferred. [Evidence](../../artifacts/compute/refactor-c5-r3-and-source-closures-20261030.json).

  - Reopened 2026-10-31 after the operator audit: the redirect change is in an uncalled legacy script; the real production-path retention gap remains undiagnosed, with no relevant regression test. Production already appended before that legacy change. Diagnose the actual path, implement the fix and test it. Original task text and historical missing-window limitation remain unchanged. [Git evidence](../../artifacts/engineering/tick-integrity-20261031/log-retention-reopen.json). [no-belief: correction of premature completion; hygiene only]

  - Partial source checkpoint, 2026-10-31 (original task remains open): APP implementing `df0fd72bb4f7f43ab5cf5dd9cd949edf9d604e89`, published on main `448c6294388d471287ce38fc94f0e2805647fd81`, fixes a separate present-day production-wrapper default-path defect: the wrapper supplies its checkout only as a fallback after `.env` evaluation, preserving explicit environment/conditional `.env` settings and other shared-library callers. Actual shell controls pass 10/10, focused Ruff/shell checks and required `make gates` pass. This does not demonstrate that this wrapper caused the August gap: the actual stack already appended before that window, retained launch receipts begin in October, and no historical cleanup/rotation mechanism has been established. [Scoped Git evidence](../../artifacts/engineering/log-retention-wrapper-20261031/EVIDENCE.json); [regression source](https://github.com/pestopoppa/epyc-orchestrator/blob/df0fd72bb4f7f43ab5cf5dd9cd949edf9d604e89/tests/unit/test_production_launcher_paths.py). No task closure or quota credit. [belief: cc]

## Track: evidence-plane-ledger-and-sequential-verdicts

### Evidence Plane — Per-Question Ledger + Sequential Verdicts (+ game layer)
- [ ] **W8b — live candidate evidence after guard deploy**: continue W8 candidate attempts under the live selectable-action coordinator plus outcome-stall guard. Verify a keepable replayable candidate, then collect sequential confirmation and fresh promotion-eval evidence. The old restart/local-worker verification clause is superseded by the current `local_frontdoor`/local_worker` canary and selectable-action coordinator.
  - **2026-11-09 audit (RTG-02):** Premise stale: the `local_frontdoor`/`local_worker` canary is the pre-reorg lineup and `local_worker` no longer exists; the last real trial was 1503 (2026-08-09). Rewrite: continue W8 candidate attempts after relaunch under the staged multi-tier path (see W8 note) and the then-current lineup; no verification clause survives from the old canary.

## Track: loops-and-dashboards-audit-2026-07-05

### Audit — Kernel-R&D loop + Orchestration Autopilot loop (and both dashboards)
- [ ] **Fix `real_suite_v1` discriminability BEFORE certifying OP-1** (forward work from the audit above) — root-cause the run-instability first (two runs on the *same* 50 qids scored 0/50 vs 35/50 — scorer nondeterminism? substring-scorer brittleness [[feedback_substring_scorer_comma_brittle]]? seed/sampling handling?), then raise n / de-saturate so MDE < 0.15. Re-run `scripts/analysis/eval_suite_discriminability.py` to confirm. **Owner: eval-tower / parallel inference session** (validation needs eval runs). **Blocks OP-1** (§A00 #1 in the master index).

## Track: objective-task-rate-goodput

### Objective: task_rate Axis + Goodput Frontier Rebuild
  - [ ] **OPERATOR DECISION — goodput vs raw rate on axis 1.** Not mine to take, and it is bigger
    than a scoring tweak: per the 2026-08-11 rider, a metric change is structurally an **ERA
    BOUNDARY** and should be recorded as an era row rather than an edit. Three options: (a)
    quality-scaled goodput replaces raw rate on axis 1; (b) raw rate stays and a quality floor
    gates admission; (c) status quo, accepting that ~1 row in 6 enters at zero quality.
    **Recommend (b) plus a separate fix**: a floor addresses the dominance hole without redefining
    a banked axis, and the 231 absent-quality rows are a DATA defect that a metric change would
    silently paper over — `or 0.0` should distinguish absent from zero regardless of which option
    is chosen, or the same 231 rows will re-enter under goodput scored as zero goodput.

    **Independent half DONE ✅ 2026-09-14 (RTG-23, `epyc-orchestrator` `fb16d860`, zero inference).**
    `or 0.0` no longer scores absence as a measurement on ANY axis: `quality_from{,_row}` return
    `None` for absence (matching the `seq_task_rate_qph` convention), `_row_axis` reads a bare 0.0 on
    a row whose eval never ran as absence, the row builders return None and the live builder raises
    `UnmeasuredObjectiveError` when any declared axis is unmeasured, and `objectives_measurable` now
    delegates to the builder it gates (it checked the rate only). Consumers report absence as absence
    (dashboard `task_rate_status="quality_unmeasured"`, null goodput; planner evidence `n/a`).
    Replay over BOTH journal shards (1,372 trial rows, journals unmodified): builder-refused rows
    0 → 225, T0 audit entries 318 → 233, frontier sizes UNCHANGED (legacy 11/4/1, rate 13/8), and
    zero-quality frontier points 0 before and 0 after. The 231 falsy-quality rows are 225 rows whose
    eval never ran (224 T0 sentinel + 1 bug-corrupted T1) plus 6 genuine measured zeros — so the
    objection's DATA half is closed and its frontier half was never realised on current data. The
    DOMINANCE hole (a max-rate point cannot be dominated however bad its quality) is untouched and
    still needs option (a), (b) or (c). Downstream consumers carry the distinction: `551d0e48` stops
    `eval_batch_serving_evaltower_window.py` and `run_real_suite_v1_evaltower_window.py` defaulting
    `goodput_qph` to 0.0. Tests: `tests/unit/test_objective_absent_quality.py` (12) plus one per
    window script; `pytest tests -k "tier_spec or pareto or frontier or objective"` 155 passed /
    0 failed (143 on origin/main, same 0 failures).
- [ ] **W3e — retire the tier-cost axis from dominance** (deferred out of W3). The original
      W3 scope included dropping `-cost`; that is what made the vector 3-D and is blocked by
      the positional consumers above. Doing it means fixing `safety_gate.py:2303` and
      `pareto_archive.py`'s `[2]`/`[3]` reads to be axis-NAME-driven rather than positional.
      Until then `-cost` stays a dominance axis and the frontier is wider than intended.
      **2026-09-16 (`sub-autopilot-safety`) — the positional-consumer blocker is REMOVED; the axis
      drop itself is NOT done (box stays open).** Orchestrator `635a3467`, branch
      `sub/autopilot-safety-20260916`, unmerged. `TierSpec.axes`
      (`quality, rate, neg_cost, reliability`) plus `tier_specs.objective_value()`, which raises
      `ObjectiveShapeError` on a wrong-shape tuple. Converted: every `pareto_archive.py` semantic read
      (summary, summary_text, tier_overview, stepping stones + text, geometry + text, BT tiebreak key,
      parent utility), and in `safety_gate.py` `_pareto_frontier_context` and the reproduced-promotion
      override (now `promotion_fields_from_objectives`, which refuses any shape mismatch, not just
      `len < 4`). Behaviour is identical on real archives: `tests/unit/test_w3e_axis_name_reads.py`
      replays `legacy_4d_v1` + `task_rate_4d_v1` archives reconstructed from the stored journal
      (361 entries each) against golden values captured with the pre-W3e code (frontier ids, full
      dominance-pair sha256, every read), plus a forward test with a cost-less 3-axis tier.
      Targeted suites: 301 passed.
      **Remaining to finish W3e:** a new objective policy whose `TierSpec` drops `neg_cost` (axes +
      `objectives_from` + 3-D reference point), with its instrument-era stamp and frontier epoch
      fence. Positional `[0]`/`[1]`-only readers remain; they are unaffected by dropping axis 2:
      `journal_reconstruction.py:282` (deinflate), `progress_plots.py`, `dashboard.html`
      (`paretoDominates4` loops over 4 slots; a 3-D tuple still compares correctly, since both
      missing values read as 0).
      **Finding (not changed; this lane kept behaviour identical):**
      `safety_gate._pareto_archive_for_safety_guard` replays the journal under the DEFAULT
      `LEGACY_OBJECTIVE_POLICY` with no `exclude_before_ts`. So the archive-max guard and the
      "source trial is a same-tier frontier representative" promotion check run on the legacy t/s
      frontier, not the live `task_rate_4d` frontier, and over pre-flip rows too. Moving the guard to
      the live policy has a coupled hazard: the promotion override copies axis 1 into `speed` →
      `frontdoor_speed`, which would then hold q/h against the t/s 0.8× throughput floor (live
      `frontdoor_speed` today is 23.89, i.e. still t/s). Both must change together.
      **2026-09-16 (`sub-gate-frontier`):** the coupled finding is fixed on orchestrator branch
      `sub/gate-frontier-20260916` (on top of `sub/autopilot-safety-20260916`), **built, under review,
      unmerged**; box stays open (the axis drop is still to do). Detail:
      [`progress/2026-09/2026-09-16-sub-gate-frontier.md`](../../progress/2026-09/2026-09-16-sub-gate-frontier.md).
      **Operator decision D2 (2026-09-16):** option (c) — journal clean trials so they can be frontier
      representatives (today the candidate is journaled after `update_baseline`, so a clean trial never
      is one) — with option (b), N≥3 reproductions, as the interim promotion rule until (c) lands.
      **(c)+(b) built 2026-09-16 (operator decision; branch `sub/gate-frontier-20260916`, in the AutoPilot
      merge train, not yet on main):** clean trials are journaled as frontier representatives and handed to
      the promotion guard before the decision; an empty live frontier needs >= 3 comparable reproductions
      (`AUTOPILOT_EMPTY_FRONTIER_MIN_REPRO`); `promotion_rule` is recorded per trial; the guard fails closed on
      an unreadable archive. Served-config identity: explicit deltas, and for mutations the mutated-file sha
      (`f083a0cd`). Next restart: every tier starts under rule (b). The W3e axis drop itself is still open.
  - **2026-11-09 audit (RTG-02):** Blocker sentence completed: the positional-reads blocker is REMOVED (`635a3467`, verified). Remaining: a new objective policy whose `TierSpec` drops `neg_cost` (axes, `objectives_from`, 3-D reference point) with its instrument-era stamp and frontier epoch fence. That is an era/policy change, so it must be bundled into the new-era ratification, not applied standalone.
- [ ] **W6d — decide whether the mix should be production-traffic-weighted rather than
      equal thirds.** Equal thirds was chosen as a clean default; a production-representative
      mix would make qph track real throughput more closely. Needs the production task-tier
      distribution, which was not established — the investigation was cut short. Cheapest to
      change while a frontier is already restarting.
- [ ] **W6f — re-establish the T1 quality baseline on the new instrument.** Cleared
      2026-08-04 because equal thirds is a harder mix than the old T1-heavy draw and holding
      1.5357 would score every new trial as a regression and block all promotion. Old values
      preserved in state under `_pre_equal_thirds_baseline_record`. Blocked on trials landing
      on the new instrument; will self-seed via the SG-3/B3a explicit-seed path.
- [ ] **W5 — regime-profiled offered load (NEXT INSTRUMENT ERA, pairs with batching
  integration; operator design decision 2026-07-27).** The trial eval's single fixed arrival
  pattern (closed-loop concurrency-3) means task_rate measures one operating point; configs
  can win that point while being wrong for sparse single-request traffic. Resolution chosen:
  regime-ADAPTIVITY stays in the router/placement layer (WP-12 burst machinery + placement
  surfaces are already AutoPilot-trialable); regime-REPRESENTATIVENESS moves into the eval —
  a small offered-load profile set (sparse-1 / steady-3 / burst-N), task_rate per profile,
  dominance on the steady profile or an F1-real-task-corpus-weighted mix. Explicitly REJECTED:
  baking regime-switching into the scalar (unauditable, newly gameable; violates
  one-number-one-protocol). The `offered_load` field landed in W3c future-proofs rows/panels
  for this.

## Track: orchestration-robustness-audit-2026-07-11

### Orchestration Robustness Audit — why fixes don't stick
- [ ] P0.1 operator run/pause decision on autopilot candidate species
- [ ] **W-33** P0.2 P2 amendment bundle signed (rate-axis era-fence first) + discriminability gate + P3 canary
- [ ] **W-34** P0.3 era-fenced blacklist purge + tool/delegation lever re-exploration
- [ ] **W-35** W1 runtime-facts consumption follow-up: remaining runtime-facts-backed reader consolidation stays open for surfaces beyond the validated stack-service slice; a live reader insertion for `/mnt/raid0/llm/tmp/orchestrator_runtime_facts.json` was prototyped and reverted after `gitnexus impact active_stack_numa_mode --repo epyc-orchestrator --direction upstream` returned HIGH risk (`22` upstream impacts across dashboard health/topology/node detail/snapshot/tap flows). Re-enter only with explicit acceptance of that blast radius; do not paper over this with another env/PID fallback.

## Track: scaffold-autopilot-cost-lever-deployment

### Scaffold CoT Cost-Lever — Autopilot Deployment (DESIGN Handoff)
- [ ] **T0.1 — Confirm AutoPilot is stopped before touching `scripts/autopilot/*` or the registry.** *(Precondition restated 2026-08-11 by `mainC`: this read "coordinate with the live autopilot agent", and there is no such agent — AutoPilot is intentionally stopped and has been since its last run, so the step could never be satisfied as written. Verify the daemon is down directly, e.g. no `autopilot.py` process and no journal activity, rather than coordinating with anyone.)* Get operator approval for the capability-registry row (CLAUDE.md: no registry changes via sub-agents without explicit operator request). *Accept:* written go-ahead recorded here.
  - **2026-11-09 correction (RTG-02 audit):** the "stopped since 2026-07-27" date above is wrong. The true last run is **2026-08-09T19:29Z (trial 1503**; 1504 numeric_swarm skipped, 1505 "(killed)"). Journal shards: `orchestration/autopilot_journal.jsonl` (trials 0-999, frozen 2026-06-27) and `orchestration/autopilot_journal_1.jsonl` (trials 1000-1505). Proof of stopped remains a direct process/journal check, not coordination.
  - **2026-11-09 audit (RTG-02):** Verification command (read-only, no pkill): check no `autopilot.py` PID via `ps` on a captured PID or the daemon pidfile, and that `autopilot_journal_1.jsonl` mtime is still 2026-08-09; record the result here.
- [ ] **T0.2 — Stand up the GPU reasoner as a stack-managed service.** Add `start_scaffold_reasoner()` to `scripts/server/orchestrator_stack.py` mirroring `start_whisper()` (:1836): launch `/mnt/raid0/llm/llama.cpp-mi210-hip/build-hip/bin/llama-server` with `Qwable-v1.IQ4_XS.gguf`, pick a stable port, health-probe. Add a `scaffold_reasoner` entry to `orchestration/model_registry.yaml` with `device: gpu`. *Accept:* `orchestrator_stack.py status` shows the reasoner healthy; a manual `/v1/chat/completions` to its port returns a `<think>` block. *(No autonomous llama-bench — speed characterization needs a per-run go-ahead, `feedback_speed_verify_via_llama_bench`.)*
  - **2026-11-09 audit (RTG-02):** Premise stale (verified): `/mnt/raid0/llm/llama.cpp-mi210-hip` does not exist; the GPU llama-server is `/mnt/raid0/llm/kernels/production/gpu/llama-server` (symlink to `kernels/builds/gpu-20260921-ffc1bac82/bin`, v10), launched with its own `LD_LIBRARY_PATH`. `start_whisper()` is now at `scripts/server/orchestrator_stack.py:3298` (not :1836). The `Qwable-v1.IQ4_XS.gguf` weights are DELETED (graveyard row `orchestration/model_registry.yaml:754-760`, `deleted: 2026-07-26`; `/mnt/raid0/llm/models/Qwable-v1-GGUF` is absent), and the registry entry is a note block, not a role. A `scaffold_reasoner` role also needs `stack-change`. Rewrite: first re-download or choose another GPU reasoner (a build/download cost, not a decline reason); then launch from the kernel store. Needs the T0.1 go-ahead and the operator-run stack-change.
- [ ] **T1.1 — Build the scaffold-then-nothink composite executor.** New path (verify attach point in `src/api/routes/chat_pipeline/`): call `scaffold_reasoner` → inject its output (assistant-prefix `continue_final_message` **or** system/context advisory — the study's mode answer is distribution-conditional, so make it a parameter) → call the beneficiary with `enable_thinking=false` (via the backend path in `src/backends/llama_server.py`). Issue as **one timed request** so `elapsed_s` (`eval_tower.py:1063`) captures both stages. *Accept:* one composite request returns the beneficiary's answer with the scaffold visible in the trace; beneficiary decode-token count is in the ~100–175 band the study observed.
  - **2026-11-09 audit (RTG-02):** Anchor rot: `eval_tower.py:1063` no longer holds `elapsed_s`; the per-row `elapsed_s` is now around `eval_tower.py:1415-1439`. Re-resolve by symbol before building. Depends on T0.2 (now blocked on the reasoner weights).
- **[declined: ws58 2026-11-03 content-review: merged into T1.1]** **T1.2 — Attach it to the reasoning-effort ladder.** Wire the composite as one rung in `src/graph/think_harder.py` (`_build_think_harder_config`, :130) rather than a parallel mechanism, so per-role ROI tracking (`_expected_think_harder_roi`, :29) already covers it. *Accept:* `think_harder` can select `scaffold_then_nothink` as an effort level for an eligible role.
- [ ] **T2.1 — Decide + implement the blended-cost representation.** Resolve the §3.1/§3.2 split: (i) ensure the composite request's total wall-clock (GPU gen + CPU prefill + CPU decode) lands in the `speed` axis via the single-timed-request design (T1.1); AND (ii) extend the episodic `cost_metrics` contract in `orchestration/repl_memory/q_reward.py` to carry a **second-device term** (GPU `generation_ms`) so `compute_reward`'s `cost_ratio` reflects blended cost, not just the beneficiary's single-role wall-clock. Options: a composite pseudo-role with a blended `baseline_tps`, or an additive GPU-cost term. *Accept:* a scaffold trial and an ownthink trial on the same task produce `cost_ratio`/`speed` values whose ordering matches the study's blended-cost inequality (scaffold cheaper in the over-reason regime).
- **[declined: ws58 2026-11-03 content-review: merged into T2.1]** **T2.2 — Verify the Pareto `cost` axis is not misused.** Confirm the scaffold does **not** get mis-scored on the memory `cost_tier` axis (`eval_tower.py:1383-1385`) as if it were free — the GPU residency is a real capacity cost. Decide whether the reasoner's residency should raise the composite route's `cost_tier`. *Accept:* documented decision + `cost_tier` assignment for the composite route.
- [ ] **T3.1 — Add the scaffold-eligibility signal to episodic memory.** Introduce a `sub_decision`/`action_type` value (e.g. `scaffold_eligible`) in `src/classifiers/subdecision_taxonomy.py` + `orchestration/repl_memory/episodic_store.py` and a `retrieve_for_scaffold_eligibility` (or reuse `retrieve_for_routing`, `retriever.py:160`) keyed on task embedding × `difficulty_band` (`src/classifiers/difficulty_signal.py`). *Accept:* store/retrieve round-trips a scaffold Q-value for a (task-class, difficulty) cell; unit test alongside `tests/unit/test_episodic_store.py`.
- **[declined: ws58 2026-11-03 content-review: merged into T3.1]** **T3.2 — Reward wiring so Q-values learn the gate.** Ensure the composite route's outcome feeds `q_reward.compute_reward` (T2.1) so `update_q_value` (`episodic_store.py:618`) reinforces "apply scaffold" only where it wins (correct **and** blended-cost-cheaper). *Accept:* replay of a synthetic weak-and-overthinking trace drives the scaffold Q-value up; a saturated-task trace drives it down (matches the headroom-conditional finding).
- [ ] **T4.1 — Offline replay to learn the gating policy from existing traces.** Use the read-only journal replay path (`scripts/autopilot/journal_snapshot_replay.py` → `src/autopilot_core/journal_snapshot_replay.py`, `build_snapshot_replay_diagnostic`) and/or `scripts/autopilot/core_v2_select.py` to replay historical task traces and estimate, per task-class, where nothink fails + the beneficiary over-reasons (the eligible regime) — **without** live daemon perturbation. *Accept:* a per-task-class eligibility table with support counts, written to a report under `orchestration/reports/`.
- **[declined: ws58 2026-11-03 content-review: merged into T4.1]** **T4.2 — Register the lever (operator-gated).** After T0.1 approval, add a `scaffold_then_nothink` row to `orchestration/capability_registry.yaml` (kind per the §3.4 fork decision; `promotion_state: placeholder`; `kill_condition` written; roles = the eligible beneficiaries). Validate with `scripts/registry/compile_capability_registry.py` + `tests/unit/test_capability_registry.py`. *Accept:* loader accepts the row; row stays `placeholder`/gated until the measurement gate (§8) passes.
- [ ] **T5.1 — Codified measurement protocol for the deploy gate** (see §8). *Accept:* protocol-id assigned; quality-parity + blended-cost recipe written, operator-approved.
- **[declined: ws58 2026-11-03 content-review: merged into T5.1]** **T5.2 — Canary / shadow rollout.** Shadowed trials on the eligible task-classes only; verify no regression on the saturated/nothink-works classes; then promote the registry row past `placeholder` per W4 preconditions. *Accept:* canary meets the §8 gate; W4 (1) applicator wired, (2) range validated, (3) kill_condition, (4) shadowed trial attested — all satisfied.

## Track: autopilot-sequential-allocation

### Autopilot Sequential Verdicts — the allocation rule, not the effect, was the binding constraint
  - [ ] SEQ-B1 — **OPERATOR DECISION**: keep the joint gate, or move the rate axis to advisory. This
    - **2026-11-09 era rewrite (RTG-02):** SEQ-B1 numbers came from E8/core_v1 (E16..E20 since, rate axis carries wall-clock since E18). Re-pose the joint-gate question with fresh numbers under the new era; the decision stays human-amendment-only. The relaunch will use a brand-new instrument era, set by an operator ratify script because `orchestration/instrument_eras.yaml` and `orchestration/autopilot_baseline.yaml` are human-only (agents never edit them). E8-era premises here (core_v1 trials, E8 numbers, "E_quality 11.55 vs 20") are historical and must be re-derived under the new era before this box is acted on; the box stays open only for that reason.
        changes what counts as a promotion, so it is a measurement-trust-boundary change and is
        **human-amendment-only** per MEASUREMENT.md. Note that under a joint gate, a candidate that
        buys quality with throughput can never be promoted — which may be exactly what you want.
- [ ] **W-36** SEQ-3c — **First sequential verdict in the relaunch era.** After the Autopilot relaunch (new instrument era set by the operator ratify script), run the sequential allocator from a fresh pool to a confirm/reject verdict on the new-era top candidate; no pre-relaunch trials are carried in. Record trial count and final E here. Gate: Autopilot relaunch. [inference] est: provisional, pilot: first 20 trials of the new era. [no-belief: future run]
  - **2026-11-09 era rewrite (RTG-02):** SEQ-3 premise is dead: its 393 trials are core_v1/E8 and eras run through E20 (`instrument_eras.yaml:571`); the "~9 more trials" figure does not transfer. The relaunch will use a brand-new instrument era, set by an operator ratify script because `orchestration/instrument_eras.yaml` and `orchestration/autopilot_baseline.yaml` are human-only (agents never edit them). E8-era premises here (core_v1 trials, E8 numbers, "E_quality 11.55 vs 20") are historical and must be re-derived under the new era before this box is acted on; the box stays open only for that reason.

    **The "~9 more trials" figure is only valid inside `core_v1`, and `core_v1` is over.**
    All 393 sequential trials carry `core_id: core_v1`, spanning 2026-06-18 → 2026-07-16. The
    current era is **E8** (`instrument_eras.yaml:166`, from 2026-07-25T18:38:43Z, scope
    `eval_quality`), which explicitly opens *"a fail-closed E8 AutoPilot rebaseline hold: pre-v8/E7
    baseline and MAD observations are historical priors until an operator-ratified E8
    quality-baseline reseed writes fresh values and windows."* `core_v1` has no era row at all —
    the only `core_id` the registry declares is `core_v2` (E4).

    Folding E8-instrument z's into a `core_v1` e-process would mix non-comparable evidence, which is
    the exact defect the era registry exists to prevent. So there are two honest paths:
- [ ] **W-37** **Decide whether to re-arm the sequential gate.** Currently `AUTOPILOT_SEQ_VERDICT=0`
  - **2026-11-09 era rewrite (RTG-02):** Daemon env today is `AUTOPILOT_SEQ_VERDICT=0`, `AUTOPILOT_SEQ_P0_2_BRIDGE=1` (`start_authority_daemon.py:96-97`); the "max E_quality 11.55 vs 20" evidence is E8-era. Re-evaluate re-arming only after the first new-era trials. The relaunch will use a brand-new instrument era, set by an operator ratify script because `orchestration/instrument_eras.yaml` and `orchestration/autopilot_baseline.yaml` are human-only (agents never edit them). E8-era premises here (core_v1 trials, E8 numbers, "E_quality 11.55 vs 20") are historical and must be re-derived under the new era before this box is acted on; the box stays open only for that reason.
      (operator unblock, 2026-08-04) because an unreachable gate meant AutoPilot could not ratchet at
      all. Re-arming changes what counts as a promotion -> human-amendment-only. **On current
      evidence re-arming would RE-BLOCK the ratchet rather than restore it**: post-fix the binding
      constraint is the QUALITY axis (max `E_quality` 11.55 vs bar 20). Coupled switch:
      `AUTOPILOT_SEQ_P0_2_BRIDGE` `1 -> 0` makes the rate axis binding again (advisory today).
- [ ] **SEQ-SHINKA-1 — Run the first policy screen over the shared selector-replay package.** Consume the immutable journal/candidate graph, incumbent policy, outcome bytes, task order, holdout, and digests frozen by `AP-DGM-PROV`; do not generate a second candidate campaign. Compare the incumbent with rank power-law and weighted score-times-inverse-offspring selection under the same eligible decisions, evaluator calls, proposer tokens/cost, and wall budget. Write per-decision choices and held-out continuation through `VB-DGM-1`, retaining invalid, failed, and abstained decisions in the denominator. Report choice agreement separately from outcome change and test time-split or bootstrap stability where the 393-trial / 141-candidate record permits it. Stop if policies select the same parent on at least 95% of eligible decisions, if differences do not improve held-out continuation over the incumbent and score-only controls, or if gains reverse across holdouts. A stable gain permits one bounded live paired follow-up and release of the ALE trigger; it does not authorize a selector change. Sources: intake-779#record, intake-1595#record, intake-1596#record.
  - **2026-11-09 operator decision (decision tool): AP-DGM-PROV options A and C chosen, B not chosen.** Both capture paths are built default-off (see the AP-DGM-PROV notes); this box still waits on the hold and on rows produced with `AUTOPILOT_SELECTOR_MENU_CAPTURE` and `AUTOPILOT_SELECTOR_PLANNER_PROPOSAL_MENU` set. Real stochastic selection over an explicit pool (B) is not on the table.
  - **Implementation checkpoint 2026-09-26:** root commits `37e74b28`, `f434bad5`, and `e8ca0811` implement separate seeded rank-power-law and weighted score-times-inverse-offspring screens over one immutable package. `replay-both` seals two five-arm receipts plus one aggregate digest; fixtures prove denominator retention, paired continuation checks, chronological blocks, cluster bootstrap stability, and all stop rules. The real 393-row record cannot support the screen without inventing eligible menus, holdout assignment, model/decoding identity, or unchosen-parent outcomes, so the historical task remains open and inference-gated by prospective capture rather than being reported as a null result.
  - **2026-11-09 (RTG-02 audit):** blocked on the AP-DGM-PROV decision above (no selector menu exists to capture; inference is not the first blocker). The "ALE trigger" is defined in the dormant `AP-RI-ALE-1` record: a stable held-out gain by this screen or AP-DGM-SEL.

## Track: promptforge-mutation-safety-contract

### PromptForge mutation safety contract (RTG-55)
- [ ] **MHS-8 — tighten the apply gate to "only screened effects apply"**, since only `MutationEffect.UNSAFE`
      is refused today so `UNKNOWN` — the default on a hand-constructed `CodeMutation` — still applies; needs
      an audit of every construction site (`scripts/autopilot/species/prompt_forge.py`, apply gate)
      (found 2026-09-14, noninf sweep).
  - 2026-11-19 (autopilot-backlog-session) code complete on main; remaining is an operator decision / live paired run (see operator batch 2026-11-19). [no-belief: audit]
      - **2026-11-09 (apr2 rtg02-code) PARTIAL, default-off, box stays OPEN:** epyc-orchestrator branch `apr2/rtg02-code-20261109` `451f8b8c`. The premise is partly stale: `UNKNOWN` (risk 1.0) is already refused at apply because the default risk gate is 1.0 and cannot be loosened (`test_apply_refuses_unknown_effect`). What was still open: a hand-built mutation with an ASSIGNED benign effect applied. `propose_code_mutation` now stamps a digest of the screened content and verdict (`CodeMutation.screen_stamp`); with `AUTOPILOT_MUTATION_REQUIRE_SCREEN=1`, `apply_code_mutation_in_context` refuses a mutation whose stamp does not match (hand-built, or edited after screening). Construction-site audit pinned as a test: production builds a `CodeMutation` in exactly two places (the screened proposal, and the multitier rollback in `actions.py`, a revert that never goes through the apply gate). 9 new + 240 existing mutation tests passed. Tick when the flag is decided on at hold-lift. [2026-11-09 wrap-up verification: `451f8b8c` is an ancestor of epyc-orchestrator origin/main; box state unchanged — landing is code only, acceptance still as the box states]

## Track: lab-reliability-ladder
- [ ] **W3 — reliability ladder** (ongoing): `scripts/lab/promote_job.py` enforcing shadow → reviewed → autonomous from logged stats (shadow ≥10 runs scored vs a cloud-reference run; autonomous only for read_only report-class jobs at ≥90% accept-rate over 20 reviewed runs) — acceptance: promotion only via the script; every (input, local output, cloud reference, verdict) tuple saved as F3 gold data. **Gate scaffold landed current branch 2026-06-14**: cherry-picked from branch-ready `775d230`/`78f9b93` into `epyc-orchestrator` `5ab007f`/`bad8bb9`, adding promotion evaluation/reporting over `lab_task_record.v1` + `lab_review_verdict.v1`, cloud-reference/gold-tuple requirements, read-only autonomous restrictions, guarded jobs-file mutation, and `scripts/lab/record_verdict.py` for `lab_gold_tuple.v1` rows. **Promotion-ladder hardening landed 2026-07-06**: `epyc-orchestrator` `9ca7061c` now rejects stage skips/downgrades, requires operator-reviewed evidence for autonomous promotion, and requires referenced F3 gold tuple files to exist when evaluating from the queue path. Remaining W3 acceptance: collect real shadow/reviewed verdicts and use the script as the only promotion path. Operator 2026-11-07: keep open — nightly accumulation continues (≤2 of 10 scored shadow verdicts per job so far).
  - **2026-11-09 audit (RTG-02):** Exit criterion already stated in the box (shadow >=10 scored runs vs a cloud reference; autonomous only at >=90% accept over 20 reviewed runs); operator 2026-11-07 kept it open (nightly accumulation, at most 2 of 10 scored shadow verdicts per job so far). Not an Autopilot item and needs no Autopilot hold-lift; ownership suggestion: lab handoff index. Audit claim "no exit criterion" was wrong.
