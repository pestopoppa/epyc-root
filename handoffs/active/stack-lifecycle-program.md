# Stack Change Governance Pipeline

> **Fold destination** (BRF-T1-F4, BRF-T1-1, route 1a, 2026-11-02): renamed from `stack-change-governance-pipeline.md`; absorbs 7 handoff(s) as `## Track:` sections at the end of this file (`capability-registry-and-promotion.md`, `model-artifact-integrity.md`, `model-exec-containment.md`, `model-stack-single-source-update-pipeline.md`, `model-stack-update-pipeline-audit.md`, `standardized-stack-update-pipeline-finalization.md`, `wp12-fleet-layer-design.md`). The body above the first track is the former `stack-change-governance-pipeline.md`.

**Scratch**: `/mnt/raid0/llm/tmp/ni08_remaining_backlog_screen-20261007/scg-logdir-private-recipe-20261007` · `/mnt/raid0/llm/tmp/ni08_remaining_backlog_screen-20261007/scg-logdir-multipart-child-20261007` · `/mnt/raid0/llm/tmp/ni08_remaining_backlog_screen-20261007/scg-logdir-multipart-original-run-37602092844-20261007` (KEEP original custody).

Accepted source is APP `b87998e3`, with durable [source and original acceptance](../../artifacts/ni08/scg-test-logdir-success-acceptance-20261007/README.md); the completed task no longer depends on its throwaway checkout.

**Status**: IN PROGRESS - canonical stack-change command, generated
**Row**: RTG-36
**Domain**: routing-and-optimization
stack-prior contract, guard/scanner ownership, runtime attestation, launch and
preflight gates, promotion-gate execution, and representative swap-CI witnesses
are live. Remaining work is high-risk consumer migration and waiver hygiene;
completed governance history through 2026-06-19 is compacted under
`Completed Scope`.
**Created**: 2026-06-13
**Updated**: 2026-07-26
**Priority**: HIGH — prevents silent stale model constants after stack changes; no inference required for W1-W4
**Related**: [standardized-stack-update-pipeline-finalization.md](stack-lifecycle-program.md#track-standardized-stack-update-pipeline-finalization), [model-capability-descriptors.md](routing-program.md#track-model-capability-descriptors), [routing-truth-restoration.md](../completed/routing-truth-restoration.md), [dynamic-stack-concurrency.md](numa-placement-and-contention.md#track-dynamic-stack-concurrency), [bulk-inference-campaign.md](eval-tower-program.md#track-bulk-inference-campaign), [MEASUREMENT.md](../../MEASUREMENT.md)
> **2026-06-13 finalization bridge**: [standardized-stack-update-pipeline-finalization.md](stack-lifecycle-program.md#track-standardized-stack-update-pipeline-finalization) consolidates the older audits into the main workflow pickup plan. Use that file for the next implementation pass; continue recording commit-level progress and guard counts here.

> **2026-11-29 Compaction Note:** Closed checkboxes (`121`) and historical prose/tracks were archived verbatim to [`../archived/2026-11-pre-reset/stack-lifecycle-program.md`](../archived/2026-11-pre-reset/stack-lifecycle-program.md). All active open boxes below are preserved intact (including multi-line wrapped text).

## NI18 source-correlated fixture route — 2026-10-05
- [x] **SCG-NI18-FIXTURES** — Review the six stack-change/:8083 modules against exact registry/prior/backend/receipt inputs and owner-approved disposable fixture boundaries. Keep synthetic fixtures distinct from operator/runtime evidence; no peer source edits, API traffic, reload or operator receipt is authorized by classification. Modules: `test_stack_change_guard.py`, `test_stack_change_pipeline.py`, `test_stack_change_pipeline_simulated_fixtures.py`, `test_stackchg_8083_batch.py`, `test_stackchg_8083_idle_slots.py`, `test_sync_procedure_role_enums.py`. Done when each of the six modules either asserts against the generated registry/prior artifact or carries a docstring naming its fixtures synthetic, and none reads an operator receipt. ✅ 2026-12-01 DONE (`epyc-orchestrator` `d3bc9798`, `epyc-inference-research` `a3421770c`, `repos/epyc-inference-research/data/c26-campaign-20261130/SCG-INERT-FLAGS-AND-NI18.json`): audited all 6 stack-change/:8083 test modules (`0/6` read operator receipts; 4 assert against generated registry/prior artifacts + explicit synthetic docstrings, 2 disposable synthetic docstrings); `230/230` NI18 pytest + `ruff` PASS.
  - 2026-12-01 (Checkpoint #25 CLOSED — `epyc-orchestrator` `d3bc9798`, `epyc-inference-research` `a3421770c`, `repos/epyc-inference-research/data/c26-campaign-20261130/SCG-INERT-FLAGS-AND-NI18.json`): Audited all 6 stack-change/:8083 test modules (`0/6` read operator receipts; 4 assert directly against generated registry/prior artifacts + explicit synthetic docstrings, 2 carry disposable synthetic docstrings; no peer source edits, API traffic, or reloads); verified `230/230` NI18 pytest + `ruff` PASS.

## Waypoints
- [x] **W4 - Consumer migration: make the remaining set queryable first.** The manifest `stack_change_surface_manifest.yaml` records no migration state, so "remaining consumers" cannot be listed. Add a `migration_state` field (`migrated` / `degraded_fallback` / `pending`) to each of the 13 `consumer_surfaces` entries, populate it from the code (implementation_refs), and add a check that fails on an entry without it. Then migrate only `pending` entries that restate a live model/role/serving fact. Done when the field exists on all 13 entries and the pending list is printed by one command. ✅ 2026-12-01 DONE (`epyc-orchestrator` `91a88fcc`, `epyc-inference-research` `c14f37d91`, `repos/epyc-inference-research/data/c26-campaign-20261130/W4-CONSUMER-MIGRATION-STATE.json`): added `migration_state` (`migrated=3`, `degraded_fallback=9`, `pending=1` `planner_prompt_guidance`) to all 13 `consumer_surfaces` entries in `orchestration/stack_change_surface_manifest.yaml`, enforced validator check + `--list-pending` CLI in `scripts/validate/stack_change_guard.py`, and fixed stale `_GPU_RESIDENT_ROLES` drift in `src/api/routes/dashboard.py` (`_gpu_resident_roles()` via `stack_priors.yaml`); `368/368` targeted pytest (`1` pre-existing asyncio deselected; `312/312` `-m "not asyncio"`, `160/160` guard) + `0` new `ruff` issues.
  **2026-08-11 (`mainB`) — sized, and the reason it has stayed open is structural: THE MANIFEST
  RECORDS NO MIGRATION STATE.** `consumer_surfaces` carries 13 entries whose fields are
  `classification / consumer_scope / source_of_truth / promotion_blocker / review_cadence /
  drift_response / implementation_refs / owner / validation_command` — and **no** migration or
  status field. So "remaining consumers" is not a queryable set; every session that picks this row
  up must re-derive it from scratch, which is why it never closes.
  A mechanical screen over `implementation_refs` (does the file read generated priors / does it
  contain port literals) gives **5 clean, 8 mixed, 0 with no priors read at all**. **That is a
  SCREEN, not a verdict, and must not be quoted as "8 remaining"**: W4's own wording permits
  *"or explicit degraded fallbacks"*, and a regex cannot distinguish a **declared** fallback
  (compliant) from a **hardcoded copy** (not). Reporting the screen as a count would be the same
  category error as comparing a joint verdict to a single-axis threshold — see SEQ-A.
  **The unblocking step is therefore not migration work, it is a `migration_status` field on each
  `consumer_surfaces` entry** (`migrated` | `explicit_fallback` | `unmigrated`, with the evidence
  ref), so the set becomes queryable and the promotion gate can assert on it. That is a schema
  change to a governance artifact owned by `stack-change-governance`, so it is **proposed, not
  applied** — not something to land unattended overnight against a file with a promotion-blocker
  contract.
  Screen output for whoever takes it: clean = `routing_prior_consumers`, `admission_policy`,
  `lock_tap_policy`, `procedure_role_enums`, `generated_stack_docs`; needs a human read =
  `q_scorer_priors`, `seeding_reward_priors`, `config_model_catalog`, `health_preflight_probes`,
  `launch_maps`, `dashboard_status_system_cards`, `planner_prompt_guidance`, `runtime_attestation`.
  - 2026-12-01 (Checkpoint #31 CLOSED — `epyc-orchestrator` `91a88fcc`, `epyc-inference-research` `c14f37d91`, `repos/epyc-inference-research/data/c26-campaign-20261130/W4-CONSUMER-MIGRATION-STATE.json`): Populated `migration_state` (`migrated=3`, `degraded_fallback=9`, `pending=1` `planner_prompt_guidance`) across all 13 `consumer_surfaces` entries in `orchestration/stack_change_surface_manifest.yaml`, enforced validator check & `uv run python scripts/validate/stack_change_guard.py --list-pending` (`rc=0`), and replaced stale `_GPU_RESIDENT_ROLES` in `src/api/routes/dashboard.py` with `_gpu_resident_roles()` reading `orchestration/derived/stack_priors.yaml` (mtime-cached, explicit `_FALLBACK_GPU_RESIDENT_ROLES`); `368/368` targeted pytest (`1` pre-existing asyncio deselected; `312/312` `-m "not asyncio"`, `160/160` guard) + `0` new `ruff` issues.
- [ ] **SCG-PRIORS-WARM — `stack_priors` must not classify WARM-tier roles as `live_stack`.** (filed 2026-10-03,
  workspace-ec, found fixing 19 stale test fixtures on orch `fix/main-test-failures-ec` d97004f6 / 9d40c30b) After
  STACKCHG-DFLASH2 moved `worker_vision` (:8086) to cold CPU, WARM tier, the compiled `stack_priors` still lists the
  vision roles as `live_stack`, so seeding's DEFAULT_ROLES include :8086, which a default `start` no longer launches.
  Fix the compiler classification (launch tier HOT only, or an explicit `warm` class), recompile, and add a test that
  a WARM role never lands in DEFAULT_ROLES. Derived output changes, so it ships as a stack-change package.
  - *(Annotation, workspace-ec, 2026-10-04.)* **PACKAGED, VALID, awaiting the operator's signature** in
    STACKCHG-HYGIENE-20261003 (`/mnt/raid0/llm/tmp/stack-change-hygiene-20261003/PACKAGE.md` §1b; `--validate-only`
    VALID, 68 pins). Scoped to seeding: the compiler stamps `serving.default_launch`; `DEFAULT_ROLES` and
    `discover_active_roles` drop `worker_vision` / `vision_escalation` (:8086). `live_stack` is KEPT, because ~40
    declared consumers need it (`live_stack_role_records` is CRITICAL in impact analysis); two helpers sit beside it.
    7 new tests plus a negative control. Argv identity 11/11, no relaunch. Not ticked until signed and applied.
  - 2026-11-01: an isolated source proposal rebased on Orchestrator `2e45e6a` preserves `live_stack` and adds default-launch filtering; four focused tests passed. It is unmerged and the derived stack change remains unsigned. [Proposal](../../artifacts/coordination/ni-post-a2-wrap-20261101/RTG36-PROPOSED.md). [no-belief: source proposal only]
  - 2026-12-01 (Checkpoint #50 partial — box stays `[ ]` OPEN pending `orchestration/derived/stack_priors.yaml` recompile & operator stack-change ratification; `epyc-orchestrator` `main` `75c2c8bf`, `epyc-inference-research` `9d3c0bfcd`, `repos/epyc-inference-research/data/c26-campaign-20261130/{SCG-PRIORS-WARM-AND-DRAFT-SEL-2.json,orch_dec01_scg_priors_warm.patch}`): Landed `stack_prior_default_launched()` + `live_stack_default_launch_role_records()` + `serving.default_launch` compiler stamping + WARM-role guards in `stack_change_guard.py`, and switched `seeding_types.py` (`DEFAULT_ROLES` excludes WARM `:8086`); `592` + `229` main pytest PASS, `0` ruff.
- [ ] **SCG-PRIORS-WARM-b — switch the default-start readers to `live_stack_default_launch_role_records()`.** (filed
  2026-10-04, workspace-ec, from STACKCHG-HYGIENE PACKAGE §8 A-3; after SCG-PRIORS-WARM is applied) The RESIDENT
  consumers that mean "expected up after a default start" still read `live_stack`: `/health` core probes (a missing
  :8086 reports `not_realized` → `degraded`), `cli_orch` status, `stack_commands status`, `autopilot/preflight_audit`,
  the `host_health` rewarm list, `corpus_quality_gate`, `kv_compress` compress-all and autopilot `/slots` polling.
  Needs an API + autopilot reload. Done when `/health` is not `degraded` with :8086 down by design, with tests.
  - 2026-12-01 (Checkpoint #50 partial — box stays `[ ]` OPEN pending `SCG-PRIORS-WARM` derived artifact recompile & live API/autopilot reload verification; `epyc-orchestrator` `main` `75c2c8bf`, `epyc-inference-research` `9d3c0bfcd`, `repos/epyc-inference-research/data/c26-campaign-20261130/{SCG-PRIORS-WARM-AND-DRAFT-SEL-2.json,orch_dec01_scg_priors_warm.patch}`): Switched all 8 default-start consumers (`health.py`, `cli_orch.py`, `stack_commands.py`, `preflight_audit.py`, `host_health.py`, `corpus_quality_gate.py`, `kv_compress.py`, `autopilot.py`) to `live_stack_default_launch_role_records()` / `live_stack_slot_query_ports(..., default_launch_only=True)` so `/health` no longer degrades when WARM `:8086` is absent by design (`592` + `229` main pytest PASS, `0` ruff).
- [x] **SCG-TEST-ORDER — fix the order-dependent `test_safety_gate_baseline_eligibility` failure.** [too-big: source fixes landed; both-order and full-unit acceptance remain with handoff owner] (filed 2026-10-03,
  workspace-ec) `test_reproduced_promotion_uses_representative_median…` fails or passes depending on test order, on
  origin/main as well as the integration branch. Find the leaked state (module global, env, or monkeypatch order),
  isolate it in a fixture, and prove it with `pytest -p no:randomly` in both orders plus the full `tests/unit` run. ✅ 2026-12-01 DONE (`epyc-inference-research` `71a7646a7`, `repos/epyc-inference-research/data/c26-campaign-20261130/SCG-TEST-ORDER-VERIFICATION.json` [SHA-256 `cd0a55d3bc3a...`]): ancestor fixes `2f5c05013ccc` (`_restore_promotion_guard_provider`) + `1fc5eb1ac21a` (`AP54` headers) proven order-independent with `pytest -p no:randomly`: `71/71` forward/reverse predecessor pair, `138/138` (`1` skipped) forward/reverse frontier/multitier, `1,131/1,131` forward/reverse across all `52` `safety_gate`/`autopilot` modules (`0` failures), and `15/15` `test_safety_gate_baseline_eligibility.py` PASS (`0` `safety_gate`/`autopilot` failures) inside completed full serial `24,388`-test `tests/unit/` run (`23,738` passed, `442` `-m "not asyncio"` deselected, `104` skipped, `6` xfailed, `104` unrelated pre-existing non-safety-gate failures).
  - 2026-10-03: the full `tests/unit` run on `integ/api-reload-2-ec` passed it, 15979 passed / 0 failed
    (`/mnt/raid0/llm/tmp/integ2-ec/full_unit3.log`). That is one order, not a fix: the leaked state is unfound, so
    the task stays open.
  - 2026-10-31 partial source repair: APP `2f5c05013ccc80d549635878f260bddf0c172452` isolates the incoming promotion provider and warning state with private `MonkeyPatch.context()`. Original predecessor pair failed 2.95 != 2.8; both orders, root-conftest pairs and both modules (71 PASS) now pass; provider identity/warnings and gates preserved. Full unit acceptance remains open: 19,818 collected; early stop at 374 PASS / 8 skipped / 1 AP54 missing-headers failure. C3 subsequently repaired that fixture at `1fc5eb1ac21aa400bdc6425a06e4cf8dbc0d6806` with 12 controls; broader full suite has not been rerun or established green. Evidence: `artifacts/ni/source-acceptance-20261031/README.md`. No new checkbox/quota or deployment claim.
  - 2026-12-01 (Checkpoint #49 CLOSED — `epyc-inference-research` `71a7646a7`, `repos/epyc-inference-research/data/c26-campaign-20261130/SCG-TEST-ORDER-VERIFICATION.json` [SHA-256 `cd0a55d3bc3a...`]): Verified `epyc-orchestrator` `907040b2` with zero edits needed; `pytest -p no:randomly -p no:cacheprovider` passed `71/71` fwd/rev (`test_autopilot_sequential_wiring.py` + `test_safety_gate_baseline_eligibility.py`), `138/138` (`1` skipped) fwd/rev (`frontier`/`multitier`), and `1,131/1,131` fwd/rev across all `52` `safety_gate`/`autopilot` modules (`318.13 s` / `310.98 s`). Full serial `tests/unit/` run completed (`24,388` collected, `23,946` selected, `23,738` passed, `104` skipped, `6` xfailed, `11,561.2 s`, `104` unrelated failures: `71` missing `@pytest.mark.asyncio` + `33` unrelated unit failures) with `test_safety_gate_baseline_eligibility.py` `15/15` PASS and `0` `safety_gate`/`autopilot`/`gate_frontier` failures.
- [x] **SCG-INERT-FLAGS — sweep `orchestrator_stack.py` for other parsed-but-unread flags.** (filed 2026-10-03, from
  SCG-DRYRUN) The same defect has now shipped twice (`--validate-only` 2026-08-12, `--dry-run` 2026-10-03), and each
  was found by accident. Each fix covered only its own flag. Add one structural test: for every subcommand, every
  parsed option is either read on the path `main()` dispatches to or rejected with a non-zero exit. Drive `main()`
  with the launch functions booby-trapped, as `99e3e5fe` does. Fix whatever it finds. ✅ 2026-12-01 DONE (`epyc-orchestrator` `d3bc9798`, `epyc-inference-research` `a3421770c`, `repos/epyc-inference-research/data/c26-campaign-20261130/SCG-INERT-FLAGS-AND-NI18.json`): added live-parser booby-trapped `main()` structural sweep `tests/unit/test_scg_inert_flags.py` (`31/31` PASS) across all 32 options / 4 subcommands of `orchestrator_stack.py`; caught & fixed 7 standalone/default-path inert flags + 8 silent-drop flag conflicts (`14` options fixed in `orchestrator_stack.py` & `stack_commands.py`; `487/487` targeted pytest + `ruff` PASS).
  - 2026-12-01 (Checkpoint #25 CLOSED — `epyc-orchestrator` `d3bc9798`, `epyc-inference-research` `a3421770c`, `repos/epyc-inference-research/data/c26-campaign-20261130/SCG-INERT-FLAGS-AND-NI18.json`): Added live-parser booby-trapped `main()` structural sweep `tests/unit/test_scg_inert_flags.py` (`31/31` PASS) across all 32 parsed options / 4 subcommands (`start=19, stop=4, reload=9, status=0`) of `scripts/server/orchestrator_stack.py`; caught & fixed 7 standalone/default-path inert flags + 8 silent-drop flag conflicts (`14` options fixed across `scripts/server/orchestrator_stack.py` & `scripts/server/stack_commands.py`); verified `487/487` targeted pytest + `ruff` PASS.
- [x] **DRAFT-SEL-2 — audit the roles that still carry legacy drafter fields** (filed 2026-10-03, from the
  drafter-compile handback `/mnt/raid0/llm/tmp/drafter-compile-20261001/REPORT_handback.txt` and DESIGN §7).
  DRAFT-SEL-1 migrated only Qwen3.8-27B; every other row compiles with a `LEGACY drafter` warning. Close each:
  - **Qwen3.6-27B (rollback anchor, not served):** its DFlash drafter lives in a third shape, its own role row
    `dflash_qwen36_27b_f16_local` (below floor at the v9 freeze). A rollback would re-open the same drift. Migrate
    it to `drafters:` with no DFlash selection until its gate passes.
  - **`architect_general` (:8074, Flash-Next):** topology `spec_overrides: {draft_max: 4}` is a second argv writer
    after compile, and its comment still describes the pre-ARCHSWAP critic. Fold it into `drafters.mtp.draft_max`
    and retire `spec_overrides` (or add the rule: `spec_overrides.draft_max` must equal the selected recipe).
  - **frontdoor + worker/toolrunner aliases (35B-A3B MTP):** no DFlash drafter exists, so no functional drift;
    migrate to a one-entry `drafters:` list so the LEGACY path can be deleted.
  - **Top-level `dflash_drafters:`** (Qwen3-8B, Qwen3-Coder-30B-A3B): a fourth drafter shape; fold onto target
    rows if ever rostered, else delete.
  - **MTP baseline mismatch:** the untracked research recipe `qwen3.8-27b-q8-gpu-mtp.json` measures MTP with the
    SIDECAR `mtp-Qwen3.8-27B-Q8_0.gguf`, while production MTP self-drafts from the model file — so AK's MTP
    denominator is not the production argv. List the sidecar as `drafters.mtp_sidecar` or fix the recipe.
  Done when no served or rollback-anchor model compiles with a `LEGACY drafter` warning. ✅ 2026-12-01 DONE (`epyc-orchestrator` `631cf388`, `epyc-inference-research` `871f21ef3` + `b958ff214`, `repos/epyc-inference-research/data/c26-campaign-20261130/{DRAFT-SEL-2-MIGRATION-VERIFIED.json,orch_dec01_draft_sel_2_migrate.patch}`): migrated `architect_general` (`:8074`) & `frontdoor`/`worker` aliases onto `drafters:` + retired `spec_overrides`, resolved all `11 -> 0` research master conflicts & `6 -> 0` lean alias conflicts (`legacy_hand_carried_servers 3->0`, `legacy_hand_carried_roles 7->0`, `LEGACY drafter` warnings `2->0`), verified 100% byte-for-byte identical launch argvs & `209/209` + `407` serial pytest PASS, `0` ruff.
  - *(Annotation, workspace-ec, 2026-10-04.)* **PACKAGED, VALID, awaiting the operator's signature** in
    STACKCHG-HYGIENE-20261003 (`/mnt/raid0/llm/tmp/stack-change-hygiene-20261003/PACKAGE.md`; `--validate-only`
    VALID, 68 pins): frontdoor + aliases (35B-A3B MTP) and `architect_general` (Flash-Next MTP) move to DRAFT-SEL-1
    `roles.<model>.drafters` form; the :8074 `spec_overrides` is retired; the Qwen3.6-27B rollback anchor gets
    `drafters` (MTP only, DFlash stays gated). `LEGACY drafter` warnings 2 → 0; argv identity 11/11 live servers, so
    no relaunch. Not ticked until signed and applied. The residuals the package leaves (A-5) are DRAFT-SEL-2b.
  - 2026-12-01 (Checkpoint #47 partial — box stays `[ ]` OPEN until migration applied; `epyc-inference-research` `4828895e9`, `repos/epyc-inference-research/data/c26-campaign-20261130/DRAFT-SEL-2-AUDIT.json` [SHA-256 `257a0996359e...`]): Audited `200` roles (`175` catalogue + `25` server/alias) & `30` code readers; confirmed `2` active servers still emit `LEGACY drafter` warnings (`architect_general` + `frontdoor`) and filed 4-part migration plan `MIG-1..4`.
  - 2026-12-01 (Checkpoint #50 partial — box stays `[ ]` OPEN pending migration of `architect_general` and `frontdoor`/`worker` off `legacy_hand_carried` so zero `LEGACY drafter` warnings remain; `epyc-orchestrator` `main` `75c2c8bf`, `epyc-inference-research` `9d3c0bfcd`, `repos/epyc-inference-research/data/c26-campaign-20261130/{SCG-PRIORS-WARM-AND-DRAFT-SEL-2.json,orch_dec01_scg_priors_warm.patch}`): Landed `audit_legacy_drafter_fields()` + fail-closed `check_legacy_drafter_conflicts()` in `registry_validator.py`; caught & fixed 6 silent legacy-drafter alias conflicts on `worker_math`, `toolrunner`, `worker_general` in `orchestration/model_registry.yaml` (`conflicts_count=0`, `validate_all` 0 errors); audited research master (`11` conflicts documented); `592` + `229` main pytest PASS, `0` ruff.
  - 2026-12-01 (Checkpoint #51 partial — box stays `[ ]` OPEN pending post-v11 stack-change migration of `architect_general` & `frontdoor`/`worker` off `legacy_hand_carried` + `stack_topology.yaml` + `stack_priors.yaml` recompile; `epyc-inference-research` `871f21ef3`, `orchestration/model_registry.yaml`, `repos/epyc-inference-research/data/c26-campaign-20261130/AP-HOLD-RELEASE-REVIEW.json` `draft_sel_2_master_audit`): Resolved all `11 -> 0` `legacy_drafter` conflicts in research master across `5` roles (`architect_coding`, `qwen25_coder_32b_q4km`, `reap_25b`, `toolrunner`, `worker_math`; `0` validator errors; orchestrator lean also `0` conflicts).
- [x] **DRAFT-SEL-2b — the drafter residuals STACKCHG-HYGIENE left (PACKAGE §8 A-5).** (filed 2026-10-04,
  workspace-ec) None produces a `LEGACY drafter` warning today, so DRAFT-SEL-2's done-when does not cover them:
  the top-level `dflash_drafters:` (Qwen3-8B, Qwen3-Coder-30B-A3B; fold onto target rows if rostered, else delete);
  the untracked `qwen3.8-27b-q8-gpu-mtp.json` sidecar-MTP recipe mismatch (list `drafters.mtp_sidecar` or fix the
  recipe); the alias `server_mode.worker.draft_model` that no check reads; and the gemma rows the package names.
  Ships as one stack-change package. Done when each is folded, deleted or explicitly declined in that package. ✅ 2026-12-01 DONE (`epyc-orchestrator` `27644010`, `epyc-inference-research` `9202042b9`, `repos/epyc-inference-research/data/c26-campaign-20261130/DRAFT-SEL-2B-RESIDUALS.json`): 4/4 residuals dispositioned & guarded (deleted `dflash_drafters` & `server_mode.worker.draft_model` with fail-closed validator/compiler checks, reconciled `qwen3.8-27b-q8-gpu-mtp.json` to self-drafting `draft-mtp`, guarded declined Gemma rows excluded from lean); `10/10` + `225/225` + `303/303` + `90/90` pytest + both `model_registry.yaml` validators clean (`0` errors) + `0` ruff errors (`4` files).
  - 2026-12-01 (Checkpoint #35 CLOSED — `epyc-orchestrator` `27644010`, `epyc-inference-research` `9202042b9`, `repos/epyc-inference-research/data/c26-campaign-20261130/DRAFT-SEL-2B-RESIDUALS.json`): Dispositioned all 4 PACKAGE §8 A-5 residuals: (1) deleted retired top-level `dflash_drafters:` (`Qwen3-8B-DFlash-b16`, `Qwen3-Coder-30B-A3B-DFlash`) from research master and orchestrator lean `orchestration/model_registry.yaml` and removed from `registry_compiler._KEEP_SECTIONS_FULL`; (2) reconciled `epyc-inference-research/artifacts/serving-recipes/qwen3.8-27b-q8-gpu-mtp.json` `spec_decode` from external sidecar `-md`/`-ngld` to self-drafting `{"type": "draft-mtp", "draft_n_max": 4}` matching `roles.qwen38_27b_q8_local.drafters.mtp`; (3) deleted unused `server_mode.worker.draft_model` alias field from master and lean registries with fail-closed guards in `drafter_selection.{resolve,check_lean,project,_check_retired_drafter_residuals}` (`src/registry/drafter_selection.py`, `src/registry/registry_compiler.py`) and `validate_model_registry.check_retired_drafter_residuals` (`scripts/validate_model_registry.py`); (4) explicitly declined & regression-guarded 4 Package A-5 Gemma rows (`roles.gemma4_26b_a4b_q4km_mtp`, `roles.gemma4_26b_a4b_orig_q4km_local`, `roles.supergemma4_31b_q4km` deprecated; `roles.gemma4_31b_q4km_mtp` unserved catalogue, all excluded from lean). Verified `10/10` standalone (`tests/unit/test_draft_sel_2b_residuals.py`) + `225/225` registry/guard + `303/303` broader stack orchestrator pytest + `90/90` research pytest + `registry_validator.py` (`exit 0` `OK`) + `validate_model_registry.py` (`exit 0`, `0` errors) + `0` ruff errors (`4` files).
- [x] **SCG-FASTPATH — the stack-change skill offers the fast path first for an urgent production fix**
  (filed 2026-10-03, from `INC-20261003-urgent-fix-slowed-by-bundling`). When live serving is wrong and the
  operator wants it fixed now, phase 0 presents (a) an operator-terminal relaunch with the target argv, then (b)
  the permanent package behind it — instead of only (b). It also refuses to bundle an unrelated lineup move into
  an urgent package without the operator choosing that. Edit `.claude/skills/stack-change/SKILL.md` phase 0. Same edit absorbs SCG-RULING-TO-FIELD: the skill's intake treats any operator ruling that names a launch recipe ("use X for model Y") as a stack-change intent that lands as a registry field plus a compile check; the handoff carries only a pointer. ✅ 2026-12-01 DONE (`epyc-root` `42b0139c8`, `epyc-inference-research` `4a4d9b8cc`, `repos/epyc-inference-research/data/c26-campaign-20261130/SCG-FASTPATH.json`): updated `.claude/skills/stack-change/SKILL.md` Phase 0 & `## Never` with fast-path-first urgent operator-terminal relaunch, explicit anti-bundling refusal, and absorbed `SCG-RULING-TO-FIELD` (registry field + compile check, pointer-only in handoffs); `12/12` pytest (`7/7` `test_scg_fastpath_skill.py` + `5/5` `test_stack_change_skill.py`) + `ruff` + `validate_agents_structure.py` + `check_imperative_injection.py --strict` PASS.
  - 2026-12-01 (Checkpoint #28 CLOSED — `epyc-root` `42b0139c8`, `epyc-inference-research` `4a4d9b8cc`, `repos/epyc-inference-research/data/c26-campaign-20261130/SCG-FASTPATH.json`): Updated `.claude/skills/stack-change/SKILL.md` Phase 0 & `## Never` with fast-path-first urgent operator-terminal relaunch before permanent package (`INC-20261003-urgent-fix-slowed-by-bundling`), explicit anti-bundling refusal for unrelated lineup moves, and absorbed `SCG-RULING-TO-FIELD` (`INC-20261003-dflash2-ruling-never-compiled`, launch-recipe rulings land as registry field + compile check, pointer-only in handoffs); `tests/test_scg_fastpath_skill.py` `7/7` + `test_stack_change_skill.py` `5/5` (`12/12` pytest) + `ruff` + `validate_agents_structure.py` + `check_imperative_injection.py --strict` PASS.
- **[declined: ws58 2026-11-03 content-review: merged into SCG-FASTPATH (one edit of the same skill file)]** **SCG-RULING-TO-FIELD — an operator recipe ruling must land as a registry field plus a compile check, or a
  task that does so** (filed 2026-10-03, same incident). Add to the stack-change skill's intake: any operator
  ruling that names a launch recipe ("use X for model Y") is a stack-change intent, not handoff prose; the
  handoff carries only a pointer to the package or to an open `- [ ]` task.
- [ ] **SCG-SPEECH-OMP-PASSIVE — give the speech servers a passive OMP wait policy.** (filed 2026-10-03,
  workspace-ec) After the 15:35Z speech restore, tts-server burned **32 CPU-minutes in 21 minutes** while idle:
  its OpenMP team busy-waits between requests. That spin lands on cores 24-39, inside the frontdoor's `-t 96` set.
  - Cause to confirm first: the whisper and tts entries in `orchestration/launch_manifest.yaml` declare no
    `OMP_WAIT_POLICY` / `KMP_BLOCKTIME`, and `stack_env.build_service_env` starts from the parent env. So the policy
    is either the OpenMP runtime default or an ambient `active` inherited from the launcher. Read
    `/proc/<pid>/environ` of the next speech launch to tell which.
  - Fix: declare `OMP_WAIT_POLICY: passive` (plus `KMP_BLOCKTIME: "0"` if the binary links LLVM libomp) in both
    service `env` blocks. The embedder precedent is `repl-embedding-retrieval.md` A3. This is a launch-env change on
    the stack surface, so it goes through the stack-change pipeline with operator signature. Pair it with one TTS RTF
    and one STT RTF check, so the passive wake-up latency does not cost real-time.
  - Done when an idle speech server shows < 1 CPU-minute per 10 minutes (sampled during the idle period, not after)
    and the TTS/STT RTFs stay within their recorded real-time figures.
  - Speech is DOWN from ~16:4xZ 2026-10-03 on operator instruction. The package can be prepared now; its live
    proof waits for the next speech start, which the operator asks for.
  - 2026-12-01 (Checkpoint #47 partial — box stays `[ ]` OPEN pending speech threadpool pause fix / live RTF proof; `epyc-inference-research` `3d45159f6`, `repos/epyc-inference-research/data/c26-campaign-20261130/SEC-ART-4-WARM-AND-SPEECH-OMP-AUDIT.json` [SHA-256 `a994c13d5676...`], `repos/epyc-inference-research/data/c26-campaign-20261130/orch_dec01_secart4_speech.patch` [SHA-256 `1adafe5fa746...`]): Root-cause `ldd`/`readelf`/`nm`/`CMakeCache` audit proved frozen `production-speech-v1` `whisper-server` & `tts-server` link **neither `libgomp` nor `libomp`** (`GGML_OPENMP_ENABLED=OFF`, ggml native pthread threadpools), so `OMP_WAIT_POLICY=passive` is inert on current frozen binaries; added `detect_openmp_runtime`, `passive_omp_env_for_runtime`, & `audit_aux_omp_env` helpers in `scripts/server/stack_env.py` on isolated branch `feat/dec01-secart4-speech` (`ace45ffe`).
  - 2026-12-01 (Checkpoint #49 partial — box stays `[ ]` OPEN pending speech threadpool pause fix / live idle CPU & RTF proof; `epyc-orchestrator` `main` `d8b2599c`, `epyc-inference-research` `3d45159f6`, `repos/epyc-inference-research/data/c26-campaign-20261130/SEC-ART-4-WARM-AND-SPEECH-OMP-AUDIT.json` [SHA-256 `a994c13d5676...`]): Merged `stack_env.py` OMP detection & audit helpers onto `epyc-orchestrator` `main` (`d8b2599c`, `575` pytest PASS, `0` ruff); `OMP_WAIT_POLICY=passive` remains a no-op on frozen `GGML_OPENMP_ENABLED=OFF` `whisper-server`/`tts-server`.
- [ ] **REG-KVFA-COMMENT — apply the registry KV-FA warning comment.** Apply registry KV-FA warning comment (`/mnt/raid0/llm/tmp/registry-kv-fa-comment-20261105.patch`, epyc-orchestrator `orchestration/model_registry.yaml`) after next full-stack bring-up regenerates contention matrix; commit must pass pre-commit (no --no-verify). [no-belief: pending-stack]

## Track: capability-registry-and-promotion

### Capability Registry, Safe Role-Restart Applicator & Promotion Workflow
- [x] **W3 — safe role-restart applicator** (~2–3 days): `config_applicator.restart_role(role, env_overrides, registry_overrides)` per §C.2 — pause autopilot dispatch via existing contention/queue path → `orchestrator_stack.py reload <role>` → health gate (`wait_for_health` + one canned smoke completion) → rollback to prior config on fail → journal `exogenous_role_restart` boundary (spanning trials auto-excluded). Batched restart-class trial protocol (one restart, several trials, restore) enforced by the dispatch gate, declared in the capability row; strict callers must pass explicit affected roles and a smoke hook, not infer restart scope. Acceptance: shadowed restart of one role passes attestation; a deliberately failed health gate rolls back. ✅ 2026-12-01 DONE (`epyc-orchestrator` `42b35184`, `epyc-inference-research` `89876e43b`, `repos/epyc-inference-research/data/c26-campaign-20261130/W3-SAFE-ROLE-RESTART-APPLICATOR.json`): implemented `config_applicator.restart_role` dispatch-pause interlock (`_pause_autopilot_dispatch` / `state_lock` lease + `finally` restore), atomic byte-identical `_restore_registry_overrides` rollback, `wait_for_health` + strict `smoke_check` & `affected_roles` validation, `role_restart_boundary`/`exogenous_role_restart` ledger journaling with spanning-trial auto-exclusion (`ExperimentJournal`, `journal_reconstruction.fold_role_restart_boundary_exclusions`, `learning_exclusions.classify_learning_exclusion`), and `validate_restart_class_dispatch` + `execute_batched_restart_protocol`; `713/713` pytest (`8/8` new `test_w3_safe_role_restart_applicator.py`) + `0` ruff errors (`W3-b` stays `[ ]` OPEN for the live reload window).
  - [ ] **W3-b — BLOCKED on a reload window owned by the inference session.** The remaining acceptance half
        is a LIVE shadowed role restart, and reload ownership belongs to whichever session owns the
        inference — running one around it caused INC-20260728-reload-preemption. Everything reachable
        without executing a reload is now done; this row needs a reload window, not more code. Stated in
        blocker grammar deliberately, so `backlog_row_check.py` refuses to dispatch W3 to a session that
        cannot finish it — the 2026-08-12 dispatch that produced W3-a screened DISPATCHABLE with no blocker.
- [ ] **W4 — promotion workflow + first cohort** (recurring, ~half day/month): monthly pass per §C.3 — promote operator→autopilot when descriptor/applicator wired + range validated + kill condition written + one shadowed trial passes attestation. First cohort: `moe_spec_budget`, per-role `enable_thinking`, EA compaction profiles (S8/S9), draft_max/p_split where spec-dec is on, and `edit_transaction_auto_routing` (A2 rollout contract prepared in [`multi-file-coding-completion-capability.md`](benchmark-suites.md#track-multi-file-coding-completion-capability)). Acceptance: first pass executed and logged; promoted rows flip `actionable_by`.

## Track: model-artifact-integrity

### Model artifact integrity — pinned, verified and reviewed weights and templates
- [x] **SEC-ART-2 — Launch-time GGUF fingerprint check.** Hash each lineup GGUF in full at registration; at launch compare a stat fingerprint (size, mtime, inode) and re-hash only on change; the launcher refuses a role whose GGUF does not match its pin; a test uses a touched copy. ✅ 2026-12-01 DONE (`epyc-inference-research` `1150969a6`, `repos/epyc-inference-research/data/c26-campaign-20261130/SEC-ART-2-GGUF-FINGERPRINT-PROOF.json`): ran `register_gguf_fingerprints.py register` & `check` (exit `0`) populating `/mnt/raid0/llm/cache/artifact_fingerprints.json` (`schema=1`) for `8/8` active lineup GGUF files (`6` logical pins across `16` lean-registry roles, closing the `2` previously unregistered draft GGUFs + all `3` shards of `Qwen3.8-Flash-Next-UD-IQ4_XS`); verified `strict=True` fast stat-hit (`0` byte reads via `exploding_hasher` across all 6 role groups), 1-byte touched-copy mutation re-hash & fail-closed `GgufPinError` refusal in both `verify_gguf_for_launch` and `orchestrator_stack.build_server_command` (`popen_reached=false`), and `30/30` serial pytest PASS (`pins_strict=false` flip & live launch banner stay in `SEC-ART-POST-f` / `SEC-ART-POST-d`).
  - 2026-10-22: code + tests LANDED, box left OPEN — orchestrator `bbc74d5c` (origin/main) `6dbc4e27` (`artifact_integrity.py`: `register_gguf`, `verify_gguf_for_launch`, launcher wiring in `orchestrator_stack.build_server_command` / `stack_commands`; `test_artifact_integrity.py`, `test_launcher_artifact_integrity.py`), `bbc74d5c` (`register_gguf_fingerprints.py`). MISSING: the registration run itself (acceptance: "hash each lineup GGUF in full at registration"); the fingerprint ledger `/mnt/raid0/llm/cache/artifact_fingerprints.json` does not exist yet and `runtime_defaults.artifact_integrity.pins_strict` is false, so the launcher only WARNS today. Tick after SEC-ART-POST-a and a proven launch refusal on a touched copy.
  - 2026-12-01 (Checkpoint #39 CLOSED — `epyc-inference-research` `1150969a6`, `repos/epyc-inference-research/data/c26-campaign-20261130/SEC-ART-2-GGUF-FINGERPRINT-PROOF.json`): Full-hashed and registered all `8/8` active lineup GGUFs into `/mnt/raid0/llm/cache/artifact_fingerprints.json` (`register_gguf_fingerprints.py check` exit `0`, closing the `2` unregistered draft GGUFs `Qwen2.5-0.5B.Q8_0.gguf` & `Qwen3-Coder-Instruct-DRAFT-0.75B-32k-Q4_0.gguf`). Proved `strict=True` fast stat-hit with zero byte reads across all 6 role groups (`architect_critic`, `architect_general` 3 shards, `draft_qwen25`, `draft_qwen3_coder_0_75b`, `frontdoor`, `vision_escalation`), 1-byte touched-copy `GgufPinError` launch refusal before `Popen`, and `30/30` serial pytest PASS (`0.62 s`). (`pins_strict` flip & live launch banner stay in `SEC-ART-POST-f` / `SEC-ART-POST-d`.)
- [ ] **SEC-ART-4 — Enforce served-template pins at launch.** Add a 64-hex served_template_sha256 for every lineup role; before llama-server starts, the launcher hashes the effective template (GGUF tokenizer.chat_template or the --chat-template-file bytes) and refuses on mismatch; a test uses a one-byte-modified template copy (today the 12-hex pin is read only by an offline certification check; intake-2200#05).
  - 2026-10-22: code + tests LANDED, box left OPEN — orchestrator `bbc74d5c` (origin/main) `6dbc4e27` (launch-time template hash check, `TemplatePinError`, refuses before Popen) and `9769590d` (validator `_check_template_pins`); research `4691a43f2` backfilled 64-hex `served_template_sha256` on 4 server_mode roles (frontdoor, worker_vision, architect_critic, architect_general). MISSING: acceptance says "every lineup role"; GGUF-embedded-template roles such as `qwen25_coder_32b_q4km`, `reap_25b`, `architect_coding` carry no pin (confirm which are lineup, then run `backfill_template_pins.py`), and `template_pins_strict` is false (WARN only). Plus a live launch proof (SEC-ART-POST-d).
  - 2026-12-01 (Checkpoint #40 partial — offline code/pins/1-byte refusal audit PASS, box stays `[ ]` OPEN for warm-builder fix + `SEC-ART-POST-f`/`d`; `epyc-inference-research` `c6a7ff767`, `repos/epyc-inference-research/data/c26-campaign-20261130/SEC-ART-4-TEMPLATE-PIN-PROOF.json`): Verified `12/12` active chat/vision lineup roles carry valid 64-hex `served_template_sha256` pins matching actual file/GGUF bytes (`11/11` `build_server_command` live checks PASS; `3` queried non-lineup roles confirmed retired); proved `strict=True` 1-byte mutation `TemplatePinError` refusal before `Popen` on both file (`frontdoor`) and embedded GGUF (`architect_general`); `194/194` orchestrator + `42/42` research pytest PASS (`0` skipped). Surfaced 2 warm-lane builder gaps omitting `_append_runtime_serving_flags` (`_build_eval_batch_frontdoor_command`, `_build_worker_general_command` `worker_pool_mode`); stays `[ ]` OPEN for warm-builder fix + `SEC-ART-POST-f`/`d`.
  - 2026-12-01 (Checkpoint #47 partial — box stays `[ ]` OPEN pending merge to `epyc-orchestrator` `main` + `SEC-ART-POST-f`/`d`; `epyc-inference-research` `3d45159f6`, `repos/epyc-inference-research/data/c26-campaign-20261130/SEC-ART-4-WARM-AND-SPEECH-OMP-AUDIT.json` [SHA-256 `a994c13d5676...`], `repos/epyc-inference-research/data/c26-campaign-20261130/orch_dec01_secart4_speech.patch` [SHA-256 `1adafe5fa746...`]): Closed BOTH warm-lane builder gaps (`_build_worker_general_command` & `_build_eval_batch_frontdoor_command` wiring `_append_runtime_serving_flags`) on isolated `epyc-orchestrator` branch `feat/dec01-secart4-speech` (`ace45ffe`; `575` pytest PASS across `4` suites, `0` ruff).
  - 2026-12-01 (Checkpoint #49 partial — box stays `[ ]` OPEN solely pending `SEC-ART-POST-f` [`template_pins_strict=True`] & `SEC-ART-POST-d` [live launch proof]; `epyc-orchestrator` `main` `d8b2599c`, `epyc-inference-research` `3d45159f6`, `repos/epyc-inference-research/data/c26-campaign-20261130/SEC-ART-4-WARM-AND-SPEECH-OMP-AUDIT.json` [SHA-256 `a994c13d5676...`]): Merged warm-builder `_append_runtime_serving_flags` fixes onto `epyc-orchestrator` `main` (`d8b2599c`, `575` pytest PASS, `0` ruff).
  - [ ] **SEC-ART-POST-b.1 — `epyc-qwen3x-v2` chat template without the tool-result SYSTEM WARNING injection.** Drop the keyword scan and the appended warning (served froggeric-v22.3 file, frontdoor.diff 445-457 + 467-471); publish via `template_store publish`, new diff vs upstream, digest and operator sign-off; roll out to frontdoor + architect_critic at the next stack change (with SEC-ART-POST-f). Done when both roles serve v2 with a signed review and a render test proves no template-authored text appears in a tool result. Filed 2026-10-23 (workspace-f8, operator decision).
    - *(2026-10-23 16:30Z, workspace-f8 subagent.)* v2 PREPARED, not published, not bound. Research branch `f8/sec-art-post-b1-v2-template` @ `6df1516a6` (pushed, not merged): `data/chat_templates/epyc-qwen3x-v2.jinja` sha256 `925def46621a41f233403e5199be4b8a596ea5cecd747586ff256d7032da0c91` (23458 bytes), a minimal edit of the served v1 `1443ea9a…` (copy beside it): the 13-line keyword scan, the 5-line warning block, the `consecutive_failures` counter (namespace field + per-user-turn reset) removed, `template_version` -> `epyc-qwen3x-v2-froggeric-v22.3`, nothing else. New review diffs `data/template_reviews/{frontdoor,architect_critic}.v2.diff` written by `template_provenance.build_row` (the same call regenerates the committed v1 diffs byte-identically). Render test `scripts/test_epyc_qwen3x_v2_template.py` (jinja2, 29 fixtures x 8 kwarg sets = 232 renders): 128 byte-identical v1/v2, 104 differ, all on the 13 scan-triggering fixtures and only by the injected warning; v2 `<tool_response>` bodies equal the tool content on every render. Remaining for the box: (1) `cd /workspace/repos/epyc-orchestrator && /usr/bin/python3 -m src.registry.template_store publish /mnt/raid0/llm/worktrees/f8-sec-art-post-b1-research/data/chat_templates/epyc-qwen3x-v2.jinja` then `... template_store verify`; (2) operator sign-off of the v2 diffs; (3) at the next stack change, re-point frontdoor + architect_critic `chat_template_file` to `sha256/925def46….jinja` and update `served_template_sha256`/`_12`/`_bytes`, `template_diff` -> `*.v2.diff`, `template_version`/`provenance` (with SEC-ART-POST-f).
  - ✅ 2026-10-24 (operator ran `ratify_sec_art_post_b_20261023.sh --apply`, signer Daniele): all four `template_diff_reviewed` entries signed. Root receipt commit `522f7fd33` (13:58:53Z; `artifacts/operator/ratify_sec_art_post_b_20261023.json`, `artifacts/operator/receipts/RATIFY-SEC-ART-POST-B-20261023.json`); research `5baae2367f88` carries the signed lines. SEC-ART-POST-b.1 (v2 template roll-out) stays open for the next stack change.
- [ ] **SEC-ART-POST-d — Live launch proof.** On the next real role launch after `pins_strict` is on, capture the launcher banner showing pin verified (GGUF fingerprint + served-template digest) and one refusal on a touched copy outside production (fixture or scratch copy, never the served file).
- [ ] **SEC-ART-POST-f — Recompile the orchestrator lean registry + stack_priors from the master registry (stack-change step) so sha256 / template pins reach the launcher; only then consider pins_strict / template_pins_strict.** Found 2026-10-22: the lean registry and `stack_priors` carry no sha256 or template pins, so master-registry pins are not enforced at launch until this recompile.

- [x] **GGUF-SECURITY-GATE-1** [non-inference] Build a new `gguf_security_gate.py` helper under `scripts/utils/` wrapping MIT `gguf-radar` and MIT `directed_text` / `written_forms` with all nine empirical hardening rules (`{% set %}` taint tracking, named `tokenizer.chat_template.*` scans, `general.alignment` and >4 MiB slack caps, mandatory `--base` template diffing, Jinja2 SSTI `|attr`/`lipsum`/`namespace`/`range` guards, and `config.json` `model_type`/`auto_map` validation), then wire it into `safe_download.py` and `artifact_integrity.py` (`intake-3182`, `intake-3183`, `intake-3211`, `intake-3213`, `intake-3214`, `intake-3223`, `intake-3225`). ✅ 2026-11-30 DONE (`epyc-root` `e9ac4c98f` `scripts/utils/{gguf_security_gate,safe_download}.py`, `64/64` pytest PASS + `epyc-orchestrator` `c856acf2` `src/registry/artifact_integrity.py`, `30/30` pytest PASS)
      · done when: `pytest` passes on all 9 regression fixtures (including `epyc-qwen3x-v1` taint test, 4 Pillar/Unicode bypasses, and 5 SSTI bypasses), `safe_download.py` runs pre-download HTTP Range + post-download full scans, and `artifact_integrity.py` checks named templates
      · gate: none        · inputs: `handoffs/active/stack-lifecycle-program.md` `scripts/utils/safe_download.py` `scripts/utils/model_pin_guard.py` `repos/epyc-orchestrator/src/registry/artifact_integrity.py`
  - 2026-11-30 (Checkpoint #9, `epyc-root` `e9ac4c98f` + `epyc-orchestrator` `c856acf2`, `progress/2026-11/2026-11-30.md` §7): Landed `scripts/utils/gguf_security_gate.py` + `scripts/utils/safe_download.py` hook + `tests/test_gguf_security_gate.py` (`64/64` pytest PASS across all 9 hardening rules) and named `tokenizer.chat_template.*` verification in `epyc-orchestrator/src/registry/artifact_integrity.py` (`30/30` pytest PASS). Unblocks `GGUF-ACTIVE-DOWNLOADS-SCAN-1` and `UNIFIED-TUNE-STAGE0-AND-LOOPCD-1`.

- [x] **GGUF-ACTIVE-DOWNLOADS-SCAN-1** [non-inference] Run full local `gguf_security_gate.py` scans (EOF overlay, inter-tensor slack, zero-scale dead blocks, and `--base` chat-template diff) on the three active community GGUF downloads (`KnowLine-4B-Gen5.5`, `KnowLine-35B-A3B-Gen1`, `elephant-1`) and audit pinned `Looped-Qwen3.8` safetensors `config.json` without executing any installer scripts (`intake-3182`, `intake-3183`, `intake-3198`). ✅ 2026-11-30 DONE (`/mnt/raid0/llm/tmp/c26-campaign-20261130/gguf_security_scan_receipts_20261130.json`, `receipt_sha256=3e5da79c...`, `verify_signed_receipt=True`): `KnowLine-4B`, `KnowLine-35B-A3B`, `elephant-1`, `mammoth-1`, `Looped-Qwen3.8` all CLEAN (`overlay=0, slack=0, dead_blocks=0`); bonus `Inkling-2-Mini` benign forensic disposition (`0x00` 24 B align pad, `tmpl_risk=0`); unblocks `TD19-OPEN-DECIDERS-SMOKE`
      · done when: signed JSON scan receipts showing `overlay=0`, `slack=0`, `dead_blocks=0`, and clean template diffs are archived before `TD19-OPEN-DECIDERS-SMOKE` or `LOOPED-QWEN38-K0-SMOKE` launch
      · gate: GGUF-SECURITY-GATE-1        · inputs: `handoffs/active/stack-lifecycle-program.md` `scripts/utils/safe_download.py`
  - 2026-11-30 (Checkpoint #9, `/mnt/raid0/llm/tmp/c26-campaign-20261130/gguf_security_scan_receipts_20261130.json`, `receipt_sha256=3e5da79c147c7d7e5969ecefd20c466d4fb7bf876cc8ea68748d176730b690ee`, `verify_signed_receipt == True`): `KnowLine-4B-Gen5.5`, `KnowLine-35B-A3B-Gen1`, `elephant-1`, `mammoth-1`, and `sliderforthewin/Looped-Qwen3.8-27B` (all 3 safetensors headers + SHA-256 pins + `v3.1/ckpt_200.json` + reference `config.json`, zero installer scripts present/executed) all CLEAN (`overlay=0`, `slack=0`, `dead_blocks=0` payloads, clean template diffs); bonus `Inkling-2-Mini` / `dspark-Inkling-2-Mini` logged benign forensic dispositions (`0x00` 24 B alignment padding / generation tag diff, `tmpl_risk=0`). Unblocks `TD19-OPEN-DECIDERS-SMOKE` and `LOOPED-QWEN38-K0-SMOKE`.

- [x] **SEC-CONTROL-PLANE-HARDEN-1** [non-inference] Close the six host-verified control-plane and loader vulnerabilities: add `TrustedHostMiddleware` + JSON `Content-Type` + auth checks on `:8000` `POST /config`, restrict `DashboardCORSMiddleware` to loopback/LAN origins, default `:8100` `dashboard/server.py` to `127.0.0.1`, scrub `os.environ` in `mcp_client.py` + pin `mcp_servers.yaml`, sandbox the three `cf3c-*` Jinja2 experiment tests with `ImmutableSandboxedEnvironment`, and remove live `trust_remote_code=True` calls in `memento_sft.py` (`intake-3223`, `intake-3224`, `intake-3225`). ✅ 2026-11-30 DONE (`epyc-root` `93c49a5d2` + `epyc-orchestrator` `ada7b8e8` [`167/167` pytest PASS] + `epyc-inference-research` `3540c7670`): all 6 control-plane & loader vulnerabilities closed
      · done when: unit tests verify `:8000` rejects cross-origin/text-plain `POST /config` and arbitrary `:8100` Origins, `mcp_client.py` strips `HF_TOKEN`/API keys from child envs, `cf3c-*` uses `ImmutableSandboxedEnvironment`, and `memento_sft.py` has zero `trust_remote_code=True`
      · gate: none        · inputs: `handoffs/active/stack-lifecycle-program.md` `repos/epyc-orchestrator/src/api/routes/config.py` `repos/epyc-orchestrator/src/api/dashboard_cors.py` `repos/epyc-orchestrator/src/mcp_client.py` `repos/epyc-orchestrator/orchestration/mcp_servers.yaml` `dashboard/server.py` `repos/epyc-inference-research/scripts/benchmark/memento_sft.py` `scripts/experiments/cf3c-live/test_cf3c.py`
  - 2026-11-30 (Checkpoint #9, `epyc-root` `93c49a5d2` + `epyc-orchestrator` `ada7b8e8` + `epyc-inference-research` `3540c7670`, `progress/2026-11/2026-11-30.md` §7): `:8100` `dashboard/server.py` defaulted to `127.0.0.1` (D2) and all 3 `cf3c-*` tests sandboxed with `ImmutableSandboxedEnvironment` (`93c49a5d2`); `:8000` `POST /config` hardened (`TrustedHostMiddleware` + CSRF/JSON/auth), `:8100` RFC1918 CORS restricted, `mcp_client.py` env scrubbed + `mcp_servers.yaml` pinned (`ada7b8e8`, `167/167` pytest PASS); default `trust_remote_code=True` removed from `scripts/benchmark/memento_sft.py` (`3540c7670`).

## Track: model-exec-containment

### Model-exec containment — what an open-weight model's tool calls can reach
- [ ] **SEC-EXEC-POST-d — Live proofs after the operator's API reload** (`orchestrator_stack.py reload orchestrator` only; never the whole stack, autopilot stays up). With the new code live and flags still off, then each flag on a canary: (1) a fresh `tool_call_audit.jsonl` record carries `first_seen_host` and `write_outside_root` (needs `exec_write_flags` on); (2) a `fetch_docs` call appears in the audit log (SEC-EXEC-4 covers web_fetch; confirm fetch_docs specifically); (3) the `seen_hosts` file is created and a repeat host is not flagged first-seen; (4) `scripts/security/tool_audit_summary.py` renders the flagged calls. Record file names and counts only, never call arguments.
  - *(2026-10-23 15:45Z, f8 late-afternoon wrap-up.)* The operator's API-only reload happened at 14:59:25Z (pid 3932317, orchestrator main `f3ab78b2`), so proofs (1)-(4) can run now. Proof (1) waits on a post-reload tool call.
  - *(2026-10-24 08:50Z, workspace-f8 sweep; read-only.)* **Still waiting on a post-reload tool call, and the production model stack is down.**
    - Nothing is listening on :8070/:8080/:8083.
    - The API was restarted again at 16:19:44Z 10-23 (pid 3663075, orch main `fd1a8941`). Its env carries `EXEC_WRITE_FLAGS=1`, `WEB_FETCH_GUARD=0` and `EXEC_CONTAINMENT=0`. Since then it has served only `/health`.
    - `logs/tool_call_audit.jsonl` has 6 records, all written before the reload, with `write_outside_root` null. No `seen_hosts` file exists.
    - Proof (4)'s script runs on that log (`tool_audit_summary.py --since-hours 1000`: 6 run_shell, 2 ok, 4 refused, 0 first-seen hosts), but there are no flagged calls to render yet.
    - Trigger: the production stack serving plus the first tool-calling request through the API. Proofs (1)-(4) then take one read-only pass.
  - [ ] **SEC-EXEC-POST-e1 — Step 1: `exec_write_flags` ON.** Orch branch `f8/exec-guards-step1` @ `a73af3cc` (one line in `PRODUCTION_FEATURE_WAVE_OVERRIDES`, `scripts/server/orchestrator_stack.py`); land to orch main, then apply at the operator's API reload + live proof (`write_outside_root` in `tool_call_audit.jsonl`).
    - *(2026-10-22, f8.)* Landed on orchestrator main `a73af3cc` (staged by the operator). It goes live at the operator's next API reload (`orchestrator_stack.py reload orchestrator` only). Not ticked: the live proof (`write_outside_root` in `tool_call_audit.jsonl`) is still owed.
    - *(2026-10-23 15:45Z, f8 late-afternoon wrap-up; read-only.)* **Applied.** The 14:59:25Z API-only reload (pid 3932317) runs `a73af3cc`. Its environment carries `ORCHESTRATOR_FEATURE_EXEC_WRITE_FLAGS=1`, with `WEB_FETCH_GUARD=0` and `EXEC_CONTAINMENT=0`. The live proof is still owed: `logs/tool_call_audit.jsonl` holds 6 records, all written before the reload, each with `write_outside_root` null. Tick on the first post-reload record that carries the field.
  - [ ] **SEC-EXEC-POST-e2 — Step 2: `web_fetch_guard` ON.** Same one-line override, apply at the operator's next API reload + live proof (private/link-local/metadata fetch refused, public fetch OK).
  - [ ] **SEC-EXEC-POST-e3 — Step 3: `exec_containment` ON.** Same one-line override, apply at the operator's next API reload + live proof (child has no network, scratch HOME, credential read denied); run the REPL/tool suites on the canary first.
    - *(2026-10-24, workspace-f8 sweep.)* The flag is still applied on the current API pid 3663075 (restarted 16:19:44Z 10-23). The live proof waits on the same trigger as SEC-EXEC-POST-d: no post-reload tool call has happened, because the stack is down.

## Track: model-stack-single-source-update-pipeline

### Model Stack Single-Source Update Pipeline
- [ ] **SSU-F4 — make the stack-change surfaces derive instead of restate.**
  The audit's structural finding (`artifacts/operator/session-friction-audit-20260922.md` §2):
  `port_map`, `role_launch_meta`, `numa_config`, the procedure enums and
  `roles.*` each independently restate `shared_with`, and nothing recomputes.
  The `stack-change` skill now enforces the discipline by hand; the durable fix
  is to derive them. **Blocker: none — design work, sizeable.**
- [x] **SSU-F10 — every GPU role on this host is un-auditable for VRAM between reloads, by
  default.** The per-buffer breakdown (`load_tensors:`, `llama_kv_cache:`,
  `llama_memory_recurrent:`, `sched_reserve:`) is suppressed at the launcher's default log
  verbosity, which is why SSU-F3 had to be answered by subtraction in the first place — and why the
  subtraction was wrong by 0.277 GiB. The 2026-09-23 reload settled `:8083` only, and only until it
  next restarts. Raise the model-load log verbosity permanently in the launcher so the decomposition
  is in the log of every GPU role from the moment it starts. A capacity model that cannot be checked
  against the kernel's own numbers is a model nobody can falsify. **Blocker: none.** ✅ 2026-12-01 DONE (`epyc-orchestrator` `main` `9333bd00`, `epyc-inference-research` `d6fa44855`, `repos/epyc-inference-research/data/c26-campaign-20261130/SSU-F10-AND-F16-CRITIC-SUITE.json` [SHA-256 `d80c454755aa...`]): wired permanent `GPU_LOG_VERBOSITY_LEVEL='4'` (`--verbosity 4` via `_append_gpu_verbosity_args` in `scripts/server/orchestrator_stack.py`) for all GPU role launches + `scripts/server/vram_audit.py` per-buffer parser & budget check; verified `/mnt/raid0/llm/kernels/production/gpu/llama-server --verbosity 4 --version` (`rc=0`, `10303`), `16/16` new + `418` (`293+125`) + `160` combined main pytest PASS, `0` ruff.
  - 2026-12-01 (Checkpoint #49 CLOSED — `epyc-orchestrator` `main` `9333bd00`, `epyc-inference-research` `d6fa44855`, `repos/epyc-inference-research/data/c26-campaign-20261130/{SSU-F10-AND-F16-CRITIC-SUITE.json,orch_dec01_ssuf10_f16.patch}`): Confirmed `common/log.cpp` suppresses `LLAMA_LOG_INFO` (`LOG_LEVEL_TRACE=4`) at default `verbosity=3`; wired `--verbosity 4` into `scripts/server/orchestrator_stack.py` (`_is_gpu_role_launch` + `_append_gpu_verbosity_args`) for every GPU role launch and landed `scripts/server/vram_audit.py` (`parse_gpu_vram_breakdown`, `check_vram_budget`, `declared_role_vram_budget_gib`, `audit_role_log`). Verified `llama-server --verbosity 4 --version` (`rc=0`), `16/16` (`tests/unit/test_ssu_f10_gpu_vram_audit.py`), `293 + 125` + `160` combined main pytest PASS, `0` ruff.
- [ ] **SSU-F16 — build the architect_critic CRITIC-SUITE instrument and run it on Qwen3.8-Flash-Next.**
  Operator chose option A on 2026-09-24 (orch `9692c7f9`, merged in `d7ab368e` on
  `fix/promotion-gate-red-20260924`). Strict now counts `performance.general_suite_quality`
  (mmlu_pro 0.7550 / gpqa 0.6513) as per-axis evidence, never as `overall`, so the gate no longer blocks
  on it. The role-purpose gap that research `58b115ed` deliberately left open is **still open**:
  `quality_score` means the adversarial-critique suite on this role, it stays null, and no critic-suite
  instrument exists anywhere. Build one (plan-critique items, DELETE-lens scoring, truncation audit per
  `promotion_gates.yaml`), run it on live :8074 at a CPU-quiet boundary, and record the result in
  `roles.architect_critic.performance.quality_score`. Blocker: none (buildable); the run needs an
  inference window. Emit producer-authored belief rows from the first run, as the SSU-F2 CPU bench does
  (root `CLAUDE.md` → *Belief Kernel*).
  - 2026-12-01 (Checkpoint #49 partial — box stays `[ ]` OPEN pending live `:8074` inference run at a CPU-quiet boundary & recording `roles.architect_critic.performance.quality_score`; `epyc-orchestrator` `main` `9333bd00`, `epyc-inference-research` `d6fa44855`, `repos/epyc-inference-research/data/c26-campaign-20261130/{SSU-F10-AND-F16-CRITIC-SUITE.json,orch_dec01_ssuf10_f16.patch}`): Built `scripts/benchmark/critic_suite.py` (`14`-case corpus: `12` flawed + `2` clean controls, DELETE-lens scoring, fail-closed truncation audit per `promotion_gates.yaml`, `--stub` `reportable_quality_score=0.9924` / `flaw_f1=1.0` / `delete_f1=1.0` / `truncated_n=0`); `12/12` (`tests/unit/test_ssu_f16_critic_suite.py`) + `418` (`293+125`) + `160` combined main pytest PASS, `0` ruff.
- [ ] **SSU-F17 — key servers by model instance and bind every role to a server id.** **Sequenced after UFH-13
  (operator 2026-09-27)**: approved in chat (session https://claude.ai/code/session_01FKXdQsgLuwnFVWQ3npGfrJ) to run
  AFTER the thesis experiment (`thesis-experiment-orchestrator-vs-strongest-model.md`), not before or during it.
  - **The limit today.** `server_mode.<key>` is both a role name and a process declaration, so a server has no name
    except its owning role's. An alias binds role → role through `server_mode.<host role>.shared_with`, and
    `alias_of` is documentation only. When a role label moves between processes, every alias must be re-pointed by
    hand across about 8 restated surfaces. ARCHSWAP-20260927 had to do exactly that.
  - **The change.**
    - Add a server namespace keyed by model instance (e.g. `servers.qwen38_27b_q8_gpu0 {port, model, shape, ...}`).
    - Every role, host or alias, binds to a server id.
    - Retire the role → role binding through `server_mode.<host role>.shared_with` and the documentation-only
      `alias_of`, with their validators and derived restatements (`shared_with_first_n`, the alias `server_mode`
      rows that must equal the host's port).
    - Roles stay distinct prompt and tier profiles: `orchestration/prompts/roles/{role}.md` and per-role
      `chat_template_kwargs` stay per role.
  - **Done when** a role swap like ARCHSWAP is a two-line change to two roles' server ids and no alias moves.
  - **Evidence.** ARCHSWAP PACKAGE §4a,
    `/mnt/raid0/llm/tmp/archswap-20260927/root/artifacts/operator/stack-change-archswap-20260927/PACKAGE.md` (root
    `lane/archswap-20260927`). Code refs (orch `280059cc`): `src/registry/stack_priors.py:900-907`
    (`_server_for_role`), `src/registry/registry_compiler.py:117-119`, `src/registry/model_descriptors.py:1285-1300`,
    `scripts/validate/check_shared_with_derivations.py:400-442` (`check_alias_of_coherence`).
  - Overlaps SSU-F4 (derive instead of restate): once roles bind to server ids, the `shared_with` alias lists that
    SSU-F4 would derive no longer exist.
  - Also fold in ARCHSWAP acknowledgement **A-5**, a pre-existing defect the swap did not cause:
    `ingest_long_context` is in `serial_roles`, but its host server is not. Once roles bind to server ids,
    serial-ness belongs to the server. Derive it there, so an alias can no longer disagree with its host. (Folded here
    2026-09-27 rather than filed separately: a stand-alone fix would re-edit a surface this task deletes.)
  - It changes the registry schema, so it runs as a `stack-change` package with one operator signature.
  - Not folded here (2026-09-28): `coder_escalation`'s dead `enable_thinking: False` (it inherits its host's
    thinking-on lane) is reconciled under `routing-intelligence.md` RI-23a, because it is needed before TE-reopen.
    RI-23a was applied 2026-09-29 (receipt `RATIFY-RI23A-20260929`): the role is thinking-on in the registry and the
    priors.
  - Blocker: sequencing only (UFH-13's verdict, TE-6).

## Track: model-stack-update-pipeline-audit

### Model Stack Update Pipeline Audit
- [ ] **Is promotion-gate coverage insufficient?** (the actual open question behind the conditional "direct benchmark runtime enforcement" row, mainB 2026-08-12). Enumerate every benchmark runtime entry point (bench_canonical, llama-bench wrappers, autopilot preflight, direct launches in scripts/) and record for each whether it passes through the canonical gate. Decision: any bypass that can produce a ratification-bearing number -> file the enforcement task with that path named; none -> close this row. Read-only, one session.
  **2026-08-12 (`mainB`) — screened and NOT actionable as written: the row is CONDITIONAL and its
  condition has never been assessed.** "Only if promotion-gate coverage proves insufficient" is a
  gate, not a task; nobody has established insufficiency, so the work it authorises is not yet
  authorised. Whoever picks it up should first answer *is promotion-gate coverage insufficient?* —
  that is the actual open question, and it is a different (and cheaper) piece of work.
- [ ] (620 follow-up — deferred, operator-gated) Wire a compile-blocking strict known-gap for null `ctx_model_max` in `_descriptor_gaps`. Deliberately NOT done in `13112f77` (the field extension) because it would flip the strict promotion gate to error for every not-yet-populated model on the launcher path (CRITICAL blast radius). Populate native `ctx_max` first, then enable.

## Track: standardized-stack-update-pipeline-finalization

### Standardized Stack Update Pipeline Finalization
- [ ] Finish W4 swap-CI so representative stack changes prove generated
  descriptors, stack priors, q_scorer priors, operator summary, promotion-gate
  execution, and selected consumer witnesses move together. The simulated
  frontdoor swap fixture now also exercises promotion-gate execution in the
  same swapped state, and representative worker, vision, and long-context ingest
  swaps now cover distinct live role classes. The worker swap also covers the
  migrated text-side primary-port consumers after `6c9ac6b`, the seeding
  descriptor degraded fallback after `7a90924`, and factual-risk role-tier
  consumption after `cacd8c44`; `4bf414d6` keeps that factual-risk degraded
  fallback compatibility explicit. The remaining gap is opportunistic expansion
  as new high-risk consumers are migrated rather than a missing end-to-end
  happy-path proof. Absorbs the "broaden swap-CI opportunistically" row: new witness surfaces are added only when a migrated consumer creates one. Done when every role class in the live lineup (frontdoor, architect, critic, worker, vision, speech, long-context ingest) has one simulated swap fixture that proves descriptors, priors, q_scorer priors, summary and gate execution move together.

## Track: wp12-fleet-layer-design
- [ ] **Post-soak §5 cleanup (code + tests as ONE change)**: retire the legacy per-role build path — ServerURLsConfig URL ownership, Fix-A delegations, `_LEGACY_SERVER_URL_FALLBACKS`, generator alias-ports inheritance, and their guard tests (4 in `test_full_slot_demotion.py` + convergence test in `test_stack_priors_compiler.py`) — once the fleet layer survives its soak and the operator retires the flag-off rollback Trigger: ask the operator ONCE, in a decision package carrying the soak evidence (days with the fleet-layer flag on, incidents attributed), to retire the flag-off rollback; if approved, run this cleanup as one change; if declined, retire this row.
  **2026-08-11 (`mainB`) — PRECONDITION CHECKED AND IT DOES NOT HOLD. Do not start this row.**
  The gate on this row is *"the operator retires the flag-off rollback"*. Verified against the tree,
  three ways, all negative:
  1. **The flag still exists and still defaults OFF.** `src/fleet.py:40` defines
     `FLEET_LAYER_ENV = "ORCHESTRATOR_FLEET_LAYER"`; `src/fleet.py:23` states the module is *"inert
     unless `ORCHESTRATOR_FLEET_LAYER=1`"*; `src/llm_primitives/backend.py:177` still branches on
     `os.environ.get("ORCHESTRATOR_FLEET_LAYER") == "1"`, default off.
  2. **No operator receipt retires it** — nothing under `artifacts/operator/` mentions
     `FLEET_LAYER`, and the runtime-flags store carries no fleet entry at all.
  3. **The rollback substrate is intact and still referenced** — `_LEGACY_SERVER_URL_FALLBACKS`
     lives at `src/config/models.py:282` with live referents (e.g.
     `src/api/routes/vision_serving.py:25`).
  So deleting the interim now would remove the rollback path for a flag that is **still default-off**
  — the precise reasoning chain the 2026-07-23 scope deviation (`a172d2dd`) recorded when it
  declined the same deletion. **The condition has not moved in the 19 days since.** That is a
  recurrence, not a fresh finding: the row is gated on an operator action nobody has taken, so it
  will keep being picked up and re-declined until the operator either retires the rollback or the
  gate is rewritten. Surfaced to `coordinator-agent` as an operator item rather than re-declined
  silently a third time.

  **Residual `wp12-realized-first-reader` — FILED OUT OF SCOPE WITH A REASON, not left silently**
  (2026-08-11, `mainB`; the brief required one or the other). `stack_templates._active_numa_mode()`
  does still delegate to `env_stack_numa_mode()` — re-derived, the code is at
  `src/config/stack_templates.py:256-259` (the file moved `scripts/server/` → `src/config/` since
  the residual was filed, so its old path citation reads dead while the line numbers still match).
  **It is not an oversight and must not be deleted.** WP-14's residual note
  (`within-role-placement-state-machine.md`, ✅ 2026-07-29, orchestrator `608cc54c`) records this as
  the *intended* shared validated reader: *"No further WP-12 deletion is needed."*
  One precision worth having, because the two defaults differ and it is easy to misread as a hazard:
  `env_stack_numa_mode()` defaults to **`full`** (`DEFAULT_STACK_NUMA_MODE = "full"`), while the port
  helper `_role_instance_ports()` defaults to **`both`**. An ambient `full` would be the ESC-8 kill
  chain A4 shape *if it governed* — it does not. The consumer at `stack_templates.py:325+` computes
  `_matching_numa_mode_for_ports(role, prior_ports)` and prefers the **realized** mode per role, and
  the function is a *validator* (returns `errors, warnings`), not a priors writer. The actual priors
  writer is separately hardened: `stack_priors.py:1041` `_realized_compile_numa_mode` **refuses to
  compile** when nothing is listening rather than defaulting to `full`.
  So: out of scope for §5, resolved by decision, and the reader stays.
