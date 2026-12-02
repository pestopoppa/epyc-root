# 2026-12-02 — Session S3 (`antigravity-orch-ssot`)

Hardware partition: Light CPU only (`nice -n 19 taskset -c 20-23`, ports `18500-18599`, zero GPU, zero `llama.cpp` builds, zero heavy benchmarks).
Hybrid fan-out rule `136dd2bf0` active: Hydrogen (Low) pre-scouts before `--max-turns 20` Sonnet dispatches, exact-file `pytest -p no:cacheprovider -o addopts="" --tb=short`, batched `epyc-root` wrap-ups.

## Wrap-Up Checkpoint #3 (2026-12-02 ~08:31Z, Waves 4–5)

### Summary of Completed Work

| Task | Repo | Commit | Verification |
|---|---|---|---|
| **Priority 3: `epyc-web` S1 Waves 10–20 & S2 Waves 7b–11 sync** | `epyc-web` | `f98d279` | Synced all verified `PASS` receipts through S1 Wave 20 (`159cd237e`: 35B `tg64 135.76 +42.47%`, 27B `tg64 35.95 +17.25%`, DF2 `np4 192.52 +39.22%`, Ink2 W19 `75.00 +12.24%` / W20 `74.87 +10.94%`) & S2 Wave 11 (`ab8155573-w11`: Q38FN 48T `pp512 486.7 +35.2%`, `d64k 27.35 +143.1%` bit-exact; MTP D5 `d32k 38.10`, `d64k 37.31` with bit-exactness caveats); excluded 2 `FAIL_DRIFT` receipts; `node --check` + 20-lever JSON/assertion checks PASS |
| **HS-19d.P0: Offline multi-tool-call `/v1` passthrough & GGUF template probe** | `epyc-orchestrator` | `ed576df0` | Landed `src/api/routes/v1_parallel_tools_preflight.py` + `tests/unit/test_hs19d_p0_parallel_tool_calls.py` proving non-streaming & SSE multi-`tool_calls` passthrough + pure-Python GGUF `supports_parallel_tool_calls` header probe (tested on live Qwen3.6 GGUF header) + `audit_tap_tool_call_retention`; `8/8` pytest + `ruff` PASS |
| **HS-19d.P0 gap 1: `TapWriter` structured `tool_calls` retention** | `epyc-orchestrator` | `527d9982` | Added backwards-compatible `tool_calls` kwarg to `TapWriter.write_response` (`TOOL_CALLS_JSON:` structured record preserving `id`, `function.name`, `function.arguments` untruncated) + `parse_tap_tool_calls` helper in `src/runtime/inference_tap.py`; `40/40` `test_inference_tap.py` + `ruff` PASS |
| **HS-19d.P0 gap 2: End-to-end `/v1` `parallel_tool_calls` forwarding** | `epyc-orchestrator` | `39797318` | Added optional `parallel_tool_calls: bool \| None = None` to `OpenAIChatRequest` (`src/api/models/openai.py`), `primitives.chat_completion_call` (`src/llm_primitives/primitives.py`), and `openai_compat.py` `_call` (emitted only when explicitly set, byte-identical when omitted); `15/15` `test_hs19d_p0_parallel_tool_calls.py` + `25/25` isolated `test_guard_*`/`test_native_tool_*` + `ruff` PASS |

### Notes & Deferred Operator-Cadence Items
- Verified `D-RI-CONTAIN-T2` (`src/repl_environment/child_lane.py`, 1,359 lines, `83/83` `test_repl_child_lane.py` PASS) is already landed on `HEAD` behind `repl_child_lane`; parent box stays `[ ]` OPEN solely for `D-RI-CONTAIN-T3` (host cgroup controller delegation).
- Synced `dashboard/static/amd-ai-lab/{index.html,app.js,data/catalog.json}` directly from `epyc-web@f98d279`.
- Deferred operator-cadence Step 3 index pruning and Step 5 wiki compilation sweep per per-task wrap-up cadence.

## Wrap-Up Checkpoint #4 (2026-12-02 ~09:38Z, Wave 6)

### Summary of Completed Work

| Task | Repo | Commit | Verification |
|---|---|---|---|
| **Priority 3: `epyc-web` C27-r7-GPU & C27-r7-CPU split-store sync** | `epyc-web` | `65cc345` | Synced `C27-r7-GPU` (`dad79160d`, b10888, S1 Wave 21: 35B `tg64 144.31 +49.60%`, `np4 335.38 sum / 342.22 peak +21.59%`, 27B pure `np1 36.96 +18.01%`, `pp512 1246.42 +26.8%`, DF2 `np4 193.14 sum / 200.17 peak +37.41%`, Ink2 `tg64 76.52 +12.30%`) and `C27-r7-CPU` (`080508230`, b10893, S2 Wave 11 DS41: `d0 tg64 16.79 +5.13%`, `pp512 211.03 +6.53%`, `d8k q8_0 KV 15.87 +16.18%`, `d32k 15.43 t/s`, Q38FN MTP D5 `d32k 38.10` / `d64k 37.31 t/s`); `node --check app.js && node --check tests/browser.cjs` + 22-lever JSON/zero-leak checks PASS |
| **SSOT `c27_r7_20261202` split permanent store registration** | `epyc-inference-research` | `984565877` | Added explicit `c27_r7_20261202` profile (split CPU `080508230` + GPU `dad79160d` permanent stores under `/mnt/raid0/llm/kernels/builds/`, zero YAML anchors, frozen `runtime_defaults.binaries` untouched) in `orchestration/model_registry.yaml` + `_has_c27r5_or_newer` successor audit in `scripts/utils/serving_profile.py`; `23/23` `tests/test_serving_profile.py` + `ruff` + `--audit-registry --strict` (`IN_SYNC`, `0` drifts) + `check_evidence_durability.py` (`0` errors) PASS |
| **SSOT lean registry & `stack_priors` recompile (`c27_r7_20261202`)** | `epyc-orchestrator` | `dac7f7f3` | Ran `scripts/registry/stack_change_pipeline.py update && check` from `origin/main@984565877`: `summary: ok` (`0` errors, `placement feasibility is current`), `129/129` targeted pytest (`test_registry_compiler.py`, `test_tb6_kv_bytes_per_token.py`, `test_tb6_router_admission.py`, `test_serving_profile_guard.py`) PASS |
| **HS-19d.P0 gap 3: Stream + non-stream `TapWriter` `tool_calls` wiring** | `epyc-orchestrator` | `386f0e5c` | Added `_tap_record_tool_calls` in `src/llm_primitives/inference.py` wiring structured `result.tool_calls` into `TapWriter.write_response(..., tool_calls=...)` and `client_tool_calls` metadata on both `can_stream` and non-stream paths (byte-identical when no tool calls emitted, duck-typed stub safe); confirmed `0` direct `TapWriter` paths in `openai_compat.py`; `61/61` (`test_hs19d_p0_parallel_tool_calls.py` + `test_inference_tap.py`) + `ruff` PASS |

### Notes & Hub Refresh (`14ea4a6c1`)
- Mirrored `epyc-web@65cc345` (`index.html`, `app.js`, `data/catalog.json`) directly into `dashboard/static/amd-ai-lab/`.
- Ran designated-single-writer hub `EPYC_INDEX_WRITER=hub python3 scripts/handoffs/index_state.py` (`master-handoff-index.md` was >60 min stale / `1 problem(s)`), verified `--check` `0 problem(s)`, and refreshed `:8100` via `scripts/dashboard/refresh_hub_view.sh`.
- Deferred operator-cadence Step 3 index pruning and Step 5 wiki compilation sweep.

## Wrap-Up Checkpoint #5 (2026-12-02 ~09:50Z, Waves 7–8)

### Summary of Completed Work

| Task | Repo | Commit | Verification |
|---|---|---|---|
| **Wave 7 Track 1: `ni63_capacity_child` closure repair** | `epyc-orchestrator` | `c114b112` | Added `src/config/env_overlay.py`, `src/registry/stack_priors_compiler.py`, `src/registry/stack_priors_reader.py` (with exact `git hash-object` blob SHA-1s + SHA-256s) to `tests/fixtures/ni63_capacity_child/source_clone.py`; fixed all 5 pre-existing failures in `test_orchestrator_stack_import_is_argv_safe.py` (`5/5` PASS + `ruff`) |
| **Wave 7 Track 2: `TD-29` shadow `RequestScope` isolation fix** | `epyc-orchestrator` | `b8ac2f9b` | Gave `shadow_primitives` its own fresh `RequestScope` & private `_request_scope_ctx` `ContextVar` in `src/typed_decisions/tool_args_integration.py` so shadow calls never clobber foreground `total_calls`/`call_log`; fixed pre-existing `test_real_primitives_usage_ledger_isolated_during_shadow` (`51/51` PASS + `ruff`) |
| **Wave 7 Track 3 + Wave 8 Track 3: `TR-4.1/4.2/4.3/4.4` role-aware composition & consumers** | `epyc-orchestrator` | `9bb22915`, `c07f1260` | Created `src/routing/role_model_composition.py` (decoupled `(L + 3)` independent softmax, physical-model affinity table grounded in all 4 descriptor-v3 models from `model_descriptors.yaml`, `stack_priors.yaml` alias->physical resolver, `ROLE_TEMPLATE_DIRECTIVES`, `apply_role_template_guidance`, `extract_prior_role_from_request`, fail-closed `evaluate_verifier_short_circuit`) and wired default-OFF behind `ORCHESTRATOR_ROLE_AWARE_ROUTING` across `routing.py`, `chat_utils.py`, `direct_stage.py`, `delegation_stage.py`; `143/143` (`test_tr4_role_model_composition.py`, `test_pipeline_routing.py`, `test_episodic_store_assigned_role.py`) + `ruff` PASS |
| **Wave 8 Track 1: `epyc-web` `C27-r8-GPU` (`d3c836d57`, S1 Wave 22) sync** | `epyc-web` | `0d0263f` | Synced `C27-r8-GPU` (`d3c836d57`, b10889: bit-exact 0-env default 35B `tg64 144.45` / `148.26` warm r5, `np1 144.35 +7.48%`, 27B pure `37.56`, DF2 `np4 144.76 agg +2.85%`, 7.93x `float4` argmax, 7-op shexp mega-fusion `-40` launches/tok; opt-in `GGML_HIP_I8PC=1` approved 27B pure `40.62` / DF2 `87.67`, 16c PPL `7.4581` vs `7.4645`, EAR `99.54%`); `node --check` + 23-lever JSON/zero-leak checks PASS |
| **Wave 8 Track 2: SSOT `c27_r8_20261202` GPU + `c27_r7` CPU store registration + lean recompile** | `epyc-inference-research`, `epyc-orchestrator` | `656373f9a`, `4b83ecdb` | Registered explicit `c27_r8_20261202` split store (`gpu-20261202-d3c836d57-c27r8/bin` + `cpu-20261202-080508230-c27r7-cpu/bin`, frozen `runtime_defaults.binaries` untouched) in master `model_registry.yaml` (`23/23` `test_serving_profile.py`, `ruff`, `--audit-registry --strict` `IN_SYNC`, `0` durability errors) and recompiled lean registry & `stack_priors.yaml` via `stack_change_pipeline.py update && check` (`summary: ok`, `129/129` targeted pytest PASS) |

### Notes & Hub Mirror
- Mirrored `epyc-web@0d0263f` (`index.html`, `app.js`, `data/catalog.json`) directly into `dashboard/static/amd-ai-lab/`.
- Updated `TR-4.1` sub-bullet in `handoffs/active/routing-program.md`.
- Verified `index_state.py --check` (`0 problem(s)`) and refreshed `:8100` via `scripts/dashboard/refresh_hub_view.sh`.
- Deferred operator-cadence Step 3 index pruning and Step 5 wiki compilation sweep.

## Wrap-Up Checkpoint #6 (2026-12-02 ~10:03Z, Waves 9–10)

### Summary of Completed Work (`LOOP-89` D8 Test-Suite Consolidation & Dead-Code Hygiene)

| Task | Repo | Commit | Verification |
|---|---|---|---|
| **Wave 9 Track 1: `A6-15` `test_model_gate_report.py` monolith split** | `epyc-orchestrator` | `b4a5fdb0` | Split 455-line, 101-assert `test_build_report_blocks_on_underlying_fable5_gates` into 1 shared fixture + 12 focused per-section tests (longest 47 lines, all assertions preserved verbatim); `46/46` pytest + `ruff` PASS |
| **Wave 9 Track 2: `A6-15` simulated swap parametrization** | `epyc-orchestrator` | `67fd3ad6` | Parametrized 4 near-duplicate swap tests (`frontdoor`, `worker`, `vision`, `ingest`) via `_SWAP_CASES` table in `tests/unit/test_stack_change_pipeline_simulated_fixtures.py` (`-139` net LOC, all assertions preserved); `13/13` pytest + `ruff` PASS |
| **Wave 9 Track 3: `A6-16` `answer_resolution` facade deduplication** | `epyc-orchestrator` | `42577d64` | Removed 45 duplicate facade-path tests + 4 private `src.graph.helpers` imports from `tests/unit/test_graph_nodes.py` and migrated 15 unique cases directly onto `src.graph.answer_resolution` in `tests/unit/test_answer_resolution.py` (`-140` net LOC); `152/152` non-asyncio pytest + `ruff` PASS |
| **Wave 10 Track 1: `A6-06` retire dead `server_lifecycle` & `deepconf_runner`** | `epyc-orchestrator` | `f791a6b5` | Verified zero production importers; deleted `src/backends/server_lifecycle.py`, `src/test_time/deepconf_runner.py`, and their 2 unit test files (`-821` LOC); `import src.api, src.backends, src.test_time` OK |
| **Wave 10 Track 2: `A6-06` retire dead `procedure_scheduler.py`** | `epyc-orchestrator` | `96256838` | Verified zero production importers; deleted `orchestration/procedure_scheduler.py` (`530` LOC) and stripped scheduler-only tests/docs from `tests/unit/test_procedure_registry.py`, `orchestration/README.md`, and `docs/chapters/11-procedure-registry.md` (`-785` net LOC; note `escalation_sink.py` verified now live in `review_service.py` so kept); `15/15` `test_procedure_registry.py` + `ruff` PASS |
| **Wave 10 Track 3: `A6-08` zero-assert seeding replay tests + TUI patch fix** | `epyc-orchestrator` | `69f5be54` | Added concrete behavioral output/warning assertions to the remaining 3 zero-assert replay tests + strengthened legacy recovery check + fixed `scripts.benchmark.seeding_tui` `sys.modules` patch path in `tests/unit/test_seed_specialist_routing_main_and_retry.py`; `73/73` pytest + `ruff` PASS |

### Notes
- Net `-1,846` LOC removed across Waves 9–10 with `299/299` targeted pytest + `ruff` PASS.
- Updated `LOOP-89` sub-bullet in `handoffs/active/engineering-hygiene-backlog.md`; verified `index_state.py --check` (`0 problem(s)`) and refreshed `:8100`.
- Deferred operator-cadence Step 3 index pruning and Step 5 wiki compilation sweep.

## Wrap-Up Checkpoint #7 (2026-12-02 ~10:11Z, Waves 11–12)

### Summary of Completed Work (`LOOP-89` D8 `tests/support/` Extraction & Fixture Consolidation)

| Task | Repo | Commit | Verification |
|---|---|---|---|
| **Wave 11 Track 1: `A6-14` `SkillBank` + `temp_dir` consolidation** | `epyc-orchestrator` | `0c76e78c` | Created `tests/support/skill_bank.py` (`make_skill_bank`) and replaced 8 duplicated `SkillBank` + 10 `tempfile.TemporaryDirectory` fixtures across 6 test modules with `tmp_path` (`-65` net LOC); `122/122` pytest + `ruff` PASS |
| **Wave 11 Track 2: `A6-14`/`A6-13` `faiss`/`graph` `tmp_path` + dead hooks** | `epyc-orchestrator` | `c61bf62a` | Replaced 6 `tempfile.TemporaryDirectory` `temp_dir` fixtures in `test_faiss_store.py` & `test_graph_integration.py` with `tmp_path` and deleted dead module-level `pytest_configure`/`pytest_addoption` hooks in `tests/integration/test_cache_hits.py` (`-25` net LOC); `48/48` pytest (`4` skipped) + `ruff` PASS |
| **Wave 11 Track 3: `A6-14` `FakeLlamaServer` & `topology` extraction** | `epyc-orchestrator` | `eeb26e57` | Extracted `TIMINGS`/`FakeLlamaServer` into `tests/support/fakes.py` and `NODES`/`make_topology` into `tests/support/topology.py`, eliminating 4 cross-test imports across 6 test files; `120/120` non-asyncio pytest + `ruff` PASS |
| **Wave 12 Track 1: `A6-14` `stream_fakes` extraction + `Features` stub fix** | `epyc-orchestrator` | `c51b2be6` | Extracted `_FakeStream`/`_chunk`/`_role_config` into `tests/support/stream_fakes.py` (3 cross-test imports eliminated) and fixed 4 pre-existing `SimpleNamespace` `Features` stub failures in `tests/unit/test_stream_degeneration_guard.py`; `94/94` pytest + `ruff` PASS |
| **Wave 12 Track 2: `A6-14` `artifact_helpers` extraction** | `epyc-orchestrator` | `17733796` | Extracted `TEMPLATE`/`make_gguf`/`sha` into `tests/support/artifact_helpers.py`, eliminating 2 cross-test imports across 3 test files; `34/34` pytest + `ruff` PASS |
| **Wave 12 Track 3: `A6-14` `graph_helpers` extraction** | `epyc-orchestrator` | `55d14dca` | Extracted `MockREPLResult`/`MockREPLConfig`/`MockREPL`/`MockPrimitives`/`make_deps`/`make_state` into `tests/support/graph_helpers.py`, eliminating 2 cross-test imports across 3 test files; `73/73` non-asyncio pytest + `ruff` PASS |

### Notes
- `491/491` non-asyncio targeted pytest + `ruff` PASS across Waves 11–12; 6 new shared modules under `tests/support/` (`skill_bank`, `fakes`, `topology`, `stream_fakes`, `artifact_helpers`, `graph_helpers`), 11 cross-test module imports removed, 16 `tempfile.TemporaryDirectory` fixtures switched to `tmp_path`.
- Updated `LOOP-89` sub-bullet in `handoffs/active/engineering-hygiene-backlog.md`; verified `index_state.py --check` (`0 problem(s)`) and refreshed `:8100`.
- Deferred operator-cadence Step 3 index pruning and Step 5 wiki compilation sweep.

## Wrap-Up Checkpoint #8 (2026-12-02 ~10:17Z, Wave 13)

### Summary of Completed Work

| Task | Repo | Commit | Verification |
|---|---|---|---|
| **Priority 3: `epyc-web` `C27-r9-GPU` (`273ee24c3`, S1 Wave 23) sync** | `epyc-web` | `4365962` | Synced `C27-r9-GPU` (`273ee24c3`, b10890: bit-exact 0-env 35B `tg64 154.25` / `154.78` r5 `+59.89%` vs C27-r6, `np1 148.12 / 150.07 peak`, `np4 340.31 sum / 345.68 peak / 270.00 agg`, 27B pure `38.05`, Ink2 `np4 117.70 sum / 93.82 agg`; opt-in `GGML_HIP_I8PC=1` 27B pure `41.27` / DF2 `np4 180.51` deterministic, 64-row `r64_m32` ub=32 EAR `99.15%`, 23-op MoE mega-fusion + `q8m1_gemv_pair`); `node --check` + 24-lever JSON/zero-leak checks PASS |
| **SSOT `c27_r9_20261202` GPU + `c27_r7` CPU store registration + lean recompile** | `epyc-inference-research`, `epyc-orchestrator` | `4bff7efb2`, `15189349` | Registered explicit `c27_r9_20261202` split store (`gpu-20261202-273ee24c3-c27r9/bin` + `cpu-20261202-080508230-c27r7-cpu/bin`, frozen `runtime_defaults.binaries` untouched) in master `model_registry.yaml` (`23/23` `test_serving_profile.py`, `ruff`, `--audit-registry --strict` `IN_SYNC`, `0` durability errors) and recompiled lean registry & `stack_priors.yaml` via `stack_change_pipeline.py update && check` (`summary: ok`, `129/129` targeted pytest PASS) |
| **`LOOP-89` (`A6-14`): `embedder_capture` & `serving_registry` helper extraction** | `epyc-orchestrator` | `234d164d` | Extracted `tests/support/embedder_capture_helpers.py` & `tests/support/serving_registry_helpers.py` eliminating cross-test imports across 4 test files; `72/72` pytest + `ruff` PASS |

### Notes
- Mirrored `epyc-web@4365962` (`index.html`, `app.js`, `data/catalog.json`) directly into `dashboard/static/amd-ai-lab/`.
- Noted pre-existing `test_usage_provenance.py` / `test_usage_provenance_log.py` failures (16 tests: `No backend configured for role 'worker'` on `LLMPrimitives(model_server=...)`); left untouched pending dedicated fix.
- Verified `index_state.py --check` (`0 problem(s)`) and refreshed `:8100`.
- Deferred operator-cadence Step 3 index pruning and Step 5 wiki compilation sweep.

## Wrap-Up Checkpoint #9 (2026-12-02 ~10:23Z, Wave 14 + Full Hub Dashboard Regen)

### Summary of Completed Work

| Task | Repo | Commit | Verification |
|---|---|---|---|
| **Wave 14 Track 1: `A6-14` repoint 6 callers to existing `tests/support/`** | `epyc-orchestrator` | `83adb0c7` | Repointed 6 callers (`test_embedding_pool_cap_enforcement`, `test_embedder_placement_gate_scheduler`, `test_embedding_pool_client`, `test_prefix_index_flag_off`, `test_tool_call_parse_error_retry`, `test_launcher_artifact_integrity`) onto `tests/support/{topology,fakes,stream_fakes,artifact_helpers}`; `34/34` (+ `4/4` sync) pytest + `ruff` PASS |
| **Wave 14 Track 2: `A6-14` `aggregation`/`coherence`/`boundary_lint` helpers** | `epyc-orchestrator` | `146386c9` | Created `tests/support/{aggregation_helpers,coherence_helpers,boundary_lint_helpers}.py`, eliminating 7 cross-test imports across 9 test files; `154/154` pytest + `ruff` PASS |
| **Wave 14 Track 3: `A6-14` `actor_cli` & `kb_retrieval` helpers** | `epyc-orchestrator` | `43feb960` | Created `tests/support/{actor_cli_helpers,kb_retrieval_helpers}.py`, eliminating 6 cross-test imports across 6 test files; `139/139` non-asyncio pytest + `ruff` PASS |

### Notes & Full Hub Dashboard Refresh (`:8100`)
- Remaining `from tests.unit.test_*` cross-test imports dropped `40 -> 20` (`327/327` Wave 14 non-asyncio pytest + `ruff` PASS).
- Ran unconditional `EPYC_INDEX_WRITER=hub python3 scripts/handoffs/index_state.py` (`--check` `0 problem(s)`), pushed updated index/graph/handoff files, and ran `HUB_VIEW_GATE_QUIET_S=0 bash scripts/dashboard/refresh_hub_view.sh` so `/mnt/raid0/llm/views/epyc-root-main` regenerated `.index-state.json`, `.index-graph.json`, and `data/handoff_timeline.json` (verified live via `http://127.0.0.1:8100/api/hub_view`).

## Wrap-Up Checkpoint #10 (2026-12-02 ~10:32Z, Wave 15 + Full Hub Dashboard Regen)

### Summary of Completed Work

| Task | Repo | Commit | Verification |
|---|---|---|---|
| **Wave 15 Track 1: `A6-14` `oab_helpers.py` extraction** | `epyc-orchestrator` | `9f709ffb` | Extracted OAB7/OAB8 shared helpers & fixtures into `tests/support/oab_helpers.py` (clean module-binding fixture pattern, 0 `F811` / 0 `noqa`), eliminating 4 cross-test imports across 5 test files; `109/109` non-asyncio pytest + `ruff` PASS |
| **Wave 15 Track 2: `A6-14` `stack_pipeline_helpers.py` extraction** | `epyc-orchestrator` | `0767d8c6` | Extracted stack-pipeline shared helpers & autouse/named fixtures into `tests/support/stack_pipeline_helpers.py`, eliminating 4 cross-test imports across 6 test files; `199/199` pytest (`1` slow skip) + `ruff` PASS |
| **Wave 15 Track 3: `A6-14` `repl_fakes`, `v1_escalation` & `era_fence` helpers** | `epyc-orchestrator` | `9701689c` | Extracted `tests/support/{repl_fakes,v1_escalation_helpers,era_fence_helpers}.py`, eliminating 3 cross-test imports across 6 test files; `215/215` pytest (isolated `37/37` `test_hg5_server_escalation_surfacing.py`) + `ruff` PASS |

### Notes & Automatic Hub Dashboard Refresh (`:8100`)
- Remaining `from tests.unit.test_*` cross-test imports across `epyc-orchestrator/tests/` dropped from `40 -> 9`.
- Ran unconditional `EPYC_INDEX_WRITER=hub python3 scripts/handoffs/index_state.py` (`--check` `0 problem(s)`), committed & pushed updated index/graph/handoff files, and ran `HUB_VIEW_GATE_QUIET_S=0 bash scripts/dashboard/refresh_hub_view.sh` (`regen=yes`, verified live via `http://127.0.0.1:8100/api/hub_view`).

## Wrap-Up Checkpoint #11 (2026-12-02 ~10:41Z, Wave 16 + Full Hub Dashboard Regen)

### Summary of Completed Work

| Task | Repo | Commit | Verification |
|---|---|---|---|
| **Runtime fix: duck-typed `TapWriter` stub fallback** | `epyc-orchestrator` | `91588fa3` | Added `TypeError` fallback in `src/llm_primitives/inference.py::_tap_record_tool_calls` for duck-typed `write_response(text)` stubs lacking `tool_calls` kwarg; `61/61` (`test_hs19d_p0_parallel_tool_calls.py` + `test_inference_tap.py`) + `26/26` isolated `test_openai_client_tool_mode.py` + `ruff` PASS |
| **Wave 16 Track 1: `A6-14` `thinking_lane_helpers.py` + `A1-06` fix** | `epyc-orchestrator` | `d4576344` | Extracted `tests/support/thinking_lane_helpers.py`, removed 2 cross-test `pytest_plugins` hooks & 3 cross-test imports across 4 test files, and fixed 2 pre-existing `A1-06` `chat.REPLEnvironment` patch-target failures in `test_repl_thinking_budget.py`; `96/96` pytest + `ruff` PASS |
| **Wave 16 Track 2: `A6-14` `reembed_eg2_helpers.py`** | `epyc-orchestrator` | `90499a2e` | Extracted `tests/support/reembed_eg2_helpers.py`, eliminating 3 cross-test imports across 4 test files (clean module-binding fixtures, 0 `noqa`); `89/89` pytest + `ruff` PASS |
| **Wave 16 Track 3: `A6-14` `launch_env_helpers.py` & `openai_tool_helpers.py`** | `epyc-orchestrator` | `6f6cd328` | Extracted `tests/support/{launch_env_helpers,openai_tool_helpers}.py`, eliminating 2 cross-test imports across 4 test files; `test_launch_env_every_branch` + `test_diag_env_override` + `test_openai_client_tool_mode` (`88+26` isolated) + `53/53` `test_v1_subagent_link.py` + `ruff` PASS |

### Notes & Automatic Hub Dashboard Refresh (`:8100`)
- Remaining `from tests.unit.test_*` cross-test imports across `epyc-orchestrator/tests/` dropped from `50+ -> 1` (leaving only pre-existing `test_usage_provenance_log.py`).
- Ran unconditional `EPYC_INDEX_WRITER=hub python3 scripts/handoffs/index_state.py` (`--check` `0 problem(s)`), committed & pushed updated index/graph/handoff files, and ran `HUB_VIEW_GATE_QUIET_S=0 bash scripts/dashboard/refresh_hub_view.sh` (`regen=yes`, verified live via `http://127.0.0.1:8100/api/hub_view`).


## Wrap-Up Checkpoint #12 (2026-12-02 ~10:49Z, Wave 17 + Zero Cross-Test Imports + Full Hub Dashboard Regen)

### Summary of Completed Work

| Task | Repo | Commit | Verification |
|---|---|---|---|
| **Wave 17 Track 1: `A6-14` `usage_helpers.py` + 16 worker-stub fixes** | `epyc-orchestrator` | `d4aefd58` | Extracted `tests/support/usage_helpers.py`, eliminated the final `from tests.unit.test_*` cross-test import across the entire repo (`1 -> 0`!), and wired `primitives._backends["worker"] = server` fixing 16 pre-existing provenance failures (`41/41` PASS + `ruff`) |
| **Wave 17 Track 2: `A6-14` 17 `topology.py` consolidations + 6 pre-existing stub fixes** | `epyc-orchestrator` | `7083fdf4` | Consolidated 17 duplicate `_registry_server_mode`/`_host_fleet_of` helpers across 12 test files onto `tests/support/topology.py` and fixed 6 pre-existing stub failures (`5` `active_region_holders(owners=...)` in `test_fleet_layer_dispatch.py` + `1` unpatched `state_store.BLACKLIST_PATH` in `test_autopilot_preflight_audit.py`); `361/361` non-asyncio pytest + `ruff` PASS |
| **Wave 17 Track 3: `A6-14` `tests/conftest.py` live-telemetry fixture collapse** | `epyc-orchestrator` | `703b272c` | Collapsed 4 identical session-scoped live-telemetry env fixtures into one table-driven `_disable_live_telemetry_env()` fixture (`-47` net LOC in `tests/conftest.py`, `ruff` clean) |

### Notes & Automatic Hub Dashboard Refresh (`:8100`)
- Cross-test module imports (`from tests.unit.test_*`) across `epyc-orchestrator/tests/` are now **0** (down from 50+ at Wave 11 start), and 22 pre-existing unit test failures were resolved in Wave 17 (`402/402` PASS across all 14 touched test files, `-129` net LOC).
- Ran unconditional `EPYC_INDEX_WRITER=hub python3 scripts/handoffs/index_state.py` (`--check` `0 problem(s)`), committed & pushed updated index/graph/handoff files, and ran `HUB_VIEW_GATE_QUIET_S=0 bash scripts/dashboard/refresh_hub_view.sh` (`regen=yes`, verified live via `http://127.0.0.1:8100/api/hub_view`).


## Wrap-Up Checkpoint #13 (2026-12-02 ~10:58Z, Wave 18 — LOOP-90 & LOOP-82 CLOSED + Full Hub Dashboard Regen)

### Summary of Completed Work

| Task | Repo | Commit | Verification |
|---|---|---|---|
| **Wave 18 Track 1: `LOOP-90` (`B5-15`) CLOSED** | `epyc-orchestrator` | `6dfba625` | Extended `load_scoped_era_rows()` for multi-scope iterables in `src/autopilot_core/instrument_era_guard.py`, aligned `src/api/routes/dashboard.py::_autopilot_era_regions()` onto it (fail-closed on malformed timestamps, removed unused `yaml` import), added regression tests (`24/24` PASS + `ruff`) |
| **Bonus bugfix: `MultitierState.retire_external_change`** | `epyc-orchestrator` | `322533c3` | Propagated `status="rejected_external_change"` and `blocked_reason` into `public_pending` inside `scripts/autopilot/multitier_state.py` before recording `multitier_last_rejected`, fixing pre-existing `test_fix2_external_change_is_not_overwritten` failure |
| **Wave 18 Track 2: `LOOP-82` (`B1-11`/`B1-16`) CLOSED** | `epyc-orchestrator` | `498d06d7` | Created `scripts/autopilot/autopilot_settings.py` (frozen `AutopilotSettings` + single `truthy()` parser), aliased all 43 module knobs in `autopilot.py` (`-56` net LOC), unified `actions.py::_multitier_runtime_enabled` + `_ActionContext.settings`, updated `STEPPING_STONE_ABLATION_PROTOCOL.md`, added `tests/unit/test_autopilot_settings.py` (`130/130` autopilot pytest incl. size ratchet + `ruff` PASS) |
| **Wave 18 Track 3: `LOOP-81` (`A6-13`) `requires_server` hook** | `epyc-orchestrator` | `57b99ff2` | Centralized `@pytest.mark.requires_server` skip hook in `tests/conftest.py::pytest_collection_modifyitems`, deleted duplicate per-class `skip_without_server` fixtures in `tests/integration/test_cache_{hits,integration}.py`, added regression test in `tests/unit/test_o8_ci_hygiene.py` (`26` passed, `6` skipped + `ruff`) |

### Notes & Automatic Hub Dashboard Refresh (`:8100`)
- Closed **2 full `[ ]` backlog boxes** in `handoffs/active/engineering-hygiene-backlog.md`: **`LOOP-90` (`[x]`)** and **`LOOP-82` (`[x]`)**, plus advanced `LOOP-81` (`A6-13` `requires_server` complete).
- Ran unconditional `EPYC_INDEX_WRITER=hub python3 scripts/handoffs/index_state.py` (`--check` `0 problem(s)`), committed & pushed updated index/graph/handoff files, and ran `HUB_VIEW_GATE_QUIET_S=0 bash scripts/dashboard/refresh_hub_view.sh` (`regen=yes`, verified live via `http://127.0.0.1:8100/api/hub_view`).


## Wrap-Up Checkpoint #14 (2026-12-02 ~11:07Z, Wave 19 — S2 Wave 12-13 C27-r7-CPU Full Sync + LOOP-89 A6-10 + Full Hub Dashboard Regen)

### Summary of Completed Work

| Task | Repo | Commit | Verification |
|---|---|---|---|
| **Priority 3: `epyc-web` S2 Wave 12–13 `C27-r7-CPU` (`287980f87`, `b10898`)** | `epyc-web` | `2e5e8fa` | Synced `data/catalog.json` (`25` levers, `0` private path leaks: Q38FN 48T 0-env `d0 pp512 455.70 / tg64 29.06` bit-exact, `d64k plain 26.97 / 2.10x`, `MTP D5 pn=19,370 41.37` peak `42.02`, DS41 `-mmp 1` `d8k q8_0 KV 14.68 +16.89%`) & `tests/browser.cjs` (`node --check` OK) + mirrored into `epyc-root/dashboard/static/amd-ai-lab/data/catalog.json` |
| **Priority 3: SSOT `c27_r10_20261202` + multi-digit `c27_r(\d+)` audit** | `epyc-inference-research` | `d42e5175e` | Registered explicit anchor-free `c27_r10_20261202` pairing `C27-r9-GPU` (`273ee24c3`, b10890) + `C27-r7-CPU Wave 12–13` (`287980f87`, b10898), upgraded `_has_c27r5_or_newer()` regex to `c27_r(\d+)` (`int >= 5`) with `c27_r4` negative control (`23/23` `tests/test_serving_profile.py`, `--audit-registry --strict` `IN_SYNC`, `0` durability errors, `ruff` clean) |
| **Priority 3: Lean registry & `stack_priors.yaml` recompile** | `epyc-orchestrator` | `bf46a232` | Recompiled `orchestration/model_registry.yaml`, `model_descriptors.yaml`, `derived/stack_priors.yaml`, and `docs/generated/current_stack_summary.md` (`summary: ok`, `topology_hash=e98d3fcf`) from `origin/main@d42e5175e`; `164/164` targeted registry/priors/guard pytest PASS |
| **Wave 19 Track 3: `LOOP-89` (`A6-10`) root `tests/conftest.py` consolidation** | `epyc-orchestrator` | `435921f4` | Promoted all 6 unit-only hermetic fixtures & 4 markers into root `tests/conftest.py` and deleted `tests/unit/conftest.py` (`-76` net LOC; `112` passed, `6` skipped across unit+integration+top-level tests, `ruff` clean) |

### Notes & Automatic Hub Dashboard Refresh (`:8100`)
- All 4 repos (`epyc-web`, `epyc-inference-research`, `epyc-orchestrator`, `epyc-root` mirror) are now 100% synced through **S1 Wave 23 `C27-r9-GPU` (`273ee24c3`, b10890)** and **S2 Wave 12–13 `C27-r7-CPU` (`287980f87`, b10898)**.
- Ran unconditional `EPYC_INDEX_WRITER=hub python3 scripts/handoffs/index_state.py` (`--check` `0 problem(s)`), committed & pushed updated index/graph/handoff/mirror files, and ran `HUB_VIEW_GATE_QUIET_S=0 bash scripts/dashboard/refresh_hub_view.sh` (`regen=yes`, verified live via `http://127.0.0.1:8100/api/hub_view`).


## Wrap-Up Checkpoint #15 (2026-12-02 ~11:16Z, Waves 20–21 — S1 Wave 24 C27-r10-GPU Full Sync + 5 LOOP-78 P5 Items + Full Hub Dashboard Regen)

### Summary of Completed Work

| Task | Repo | Commit | Verification |
|---|---|---|---|
| **Wave 20 Track 1: `LOOP-78` (`B2-01`/`B2-10`)** | `epyc-orchestrator` | `1d8d8840` | Extracted `_drain_scorer_parse_stats()` so `_aggregate_decision_partitions` drains once and preserves parse-failure counts (`parse_failure_scope="full_batch"`), and wired explicit `EVAL_NO_PROGRESS_TIMEOUT` / `EVAL_ORPHAN_CONTAMINATION` / `EVAL_BACKEND_DRAIN_UNPROVEN` infra reasons (`101/101` PASS + `ruff`) |
| **Wave 20 Track 2: `LOOP-78` (`B5-14`)** | `epyc-orchestrator` | `8cb5a5d4` | Created `src/autopilot_core/journal_fields.py` (`parse_ts`, `trial_id_of`, `as_float`) and deduplicated timestamp/row parsers across 7 core modules + `dashboard.py` + `tests/unit/test_journal_fields.py` (`95/95` PASS + `ruff`) |
| **Wave 20 Track 3: `LOOP-78` (`B3-09`)** | `epyc-orchestrator` | `edacb9ea` | Eliminated `_autopilot_attr` and all `sys.modules` back-reach from `scripts/autopilot/actions.py` via `_ActionContext.seq_hooks` (`301/301` PASS incl. size ratchet + `ruff`) |
| **Wave 21 Track 1: `epyc-web` S1 Wave 24 `C27-r10-GPU` (`932491382`, `b10891`)** | `epyc-web` | `3923912` | Synced `data/catalog.json` (`26` levers, `0` private path leaks: Ink2+dspark np1 `95.47 +24.87%` via capture-scoped `q8_1` producer cache & 3.2x argmax, 27B+DF2 `90.08`/`186.54`, 27B pure `38.65` bit-exact / `41.84` `I8PC=1`, 35B-MTP `149.90`/`335.56`) & `tests/browser.cjs` (`node --check` OK) + mirrored into `epyc-root/dashboard/static/amd-ai-lab/data/catalog.json` |
| **Wave 21 Track 2: SSOT `c27_r11_20261202`** | `epyc-inference-research` | `137b3da8c` | Registered explicit anchor-free `c27_r11_20261202` pairing S1 Wave 24 `C27-r10-GPU` (`932491382`, b10891) + S2 Wave 12–13 `C27-r7-CPU` (`287980f87`, b10898) (`23/23` `tests/test_serving_profile.py`, `--audit-registry --strict` `IN_SYNC`, `0` durability errors, `ruff` clean) |
| **Wave 21 Track 3: `LOOP-78` (`B2-M1`) + Lean registry recompile** | `epyc-orchestrator` | `bd0a1bb3`, `e6dfd185` | Added `decision_question_outcomes()` in `measurement_guards.py` wired into `paired_stats.py`, `sequential_verdict.py`, and `autopilot.py` (6 suites + `ruff` PASS); recompiled lean registry, descriptors, `stack_priors.yaml`, and `current_stack_summary.md` (`summary: ok`, `topology_hash=e98d3fcf`) from `origin/main@137b3da8c` (`164/164` PASS) |

### Notes & Automatic Hub Dashboard Refresh (`:8100`)
- All 4 repos are now 100% synced through **S1 Wave 24 `C27-r10-GPU` (`932491382`, b10891)** and **S2 Wave 12–13 `C27-r7-CPU` (`287980f87`, b10898)**.
- `LOOP-78` (`P5`) now has only 4 remaining items (`B2-18`, `B2-13`/`B2-06`, `B2-14`, `B2-07`).
- Ran unconditional `EPYC_INDEX_WRITER=hub python3 scripts/handoffs/index_state.py` (`--check` `0 problem(s)`), committed & pushed updated index/graph/handoff/mirror files, and ran `HUB_VIEW_GATE_QUIET_S=0 bash scripts/dashboard/refresh_hub_view.sh` (`regen=yes`, verified live via `http://127.0.0.1:8100/api/hub_view`).


## Wrap-Up Checkpoint #16 (2026-12-02 ~11:25Z, Waves 22–23 — LOOP-78 & LOOP-89 CLOSED + Full Hub Dashboard Regen)

### Summary of Completed Work

| Task | Repo | Commit | Verification |
|---|---|---|---|
| **Wave 22 Track 1: `LOOP-78` (`B2-18`)** | `epyc-orchestrator` | `0d0f339c` | Created `src/autopilot_core/env.py` (`env_float`/`env_int`), deduplicated `mutation_guards.stable_question_qid` onto `question_identity`, unified `eval_task_coverage_report.py` & `preflight_audit.py` onto `journal_shards.resolve_journal_paths`, added `tests/unit/test_autopilot_core_env_and_b218.py` (`61/61` PASS + `ruff`) |
| **Wave 22 Track 2: `LOOP-78` (`B2-13`/`B2-06`/`B2-07`)** | `epyc-orchestrator` | `5594eec9` | Added injectable `http_get`/`clock`/`sleep` drain poller seams + keep-alive `httpx.Client` reuse in `eval_tower.py` + `try/finally` writer close in `_eval_batch`, added `tests/unit/test_eval_tower_poller_b213.py` (`101/101` PASS + `ruff`) |
| **Wave 23 Track 1: `LOOP-78` (`B2-14`/`B2-18`/`B2-07`) CLOSED** | `epyc-orchestrator` | `bab74089` | Extracted `_unmeasured_result` & `_run_role_arm` (computing `_question_sidecar_status` once per role; `eval_calibration` kept separate per spec), deduplicated subset/resume identity onto `_question_identity_set(..., include_computed=False)`, wired `eval_tower._env_int` onto `autopilot_core.env`, dropped dead in-loop stores (`-66` net LOC, `105/105` PASS + `ruff`) |
| **Wave 23 Track 2: `LOOP-89` (`A6-07`) CLOSED** | `epyc-orchestrator` | `b3a6abcc` | Rewrote remaining 3 brittle source-text tests (`test_tool_call_parse_error_retry.py`, `test_codemode_explicit_final.py`, `test_gate_frontier_c_and_b.py`) into seam-level behavioral tests (`132/132` PASS + `ruff`) |

### Notes & Automatic Hub Dashboard Refresh (`:8100`)
- Closed **2 more full `[ ]` backlog boxes** in `handoffs/active/engineering-hygiene-backlog.md`: **`LOOP-78` (`[x]`, all 20 P5 items)** and **`LOOP-89` (`[x]`, all 10 D8 items)** — **4 full LOOP boxes closed today** (`LOOP-90`, `LOOP-82`, `LOOP-78`, `LOOP-89`).
- Ran unconditional `EPYC_INDEX_WRITER=hub python3 scripts/handoffs/index_state.py` (`--check` `0 problem(s)`), committed & pushed updated index/graph/handoff files, and ran `HUB_VIEW_GATE_QUIET_S=0 bash scripts/dashboard/refresh_hub_view.sh` (`regen=yes`, verified live via `http://127.0.0.1:8100/api/hub_view`).


## Wrap-Up Checkpoint #17 (2026-12-02 ~11:37Z, Waves 24–25 — LOOP-83 D2 CLOSED + stack_priors BOTH-mode fix + Full Hub Dashboard Regen)

### Summary of Completed Work

| Task | Repo | Commit | Verification |
|---|---|---|---|
| **Registry fix: `stack_priors.yaml` `BOTH` mode** | `epyc-orchestrator` | `19473d75` | Recompiled `orchestration/derived/stack_priors.yaml` & `docs/generated/current_stack_summary.md` under `ORCHESTRATOR_STACK_NUMA_MODE=both`, restoring sibling ports `8080`/`8180` (`frontdoor.q0`/`q1`) |
| **Wave 24: `LOOP-83` (`A1-07` Stage 1+2)** | `epyc-orchestrator` | `1a92588b` | Extracted `src/api/routes/dashboard_paths.py` (`DashboardPaths` + `PATHS`), pure IO-free `dashboard_insight_graph.py` (`build_insight_graph`), and 5-pass `dashboard_region_locks.py`, cutting `dashboard.py` by `-1,383` LOC (`346/346` PASS + `ruff`) |
| **Wave 25: `LOOP-83` (`A1-07` Stage 3) CLOSED** | `epyc-orchestrator` | `85602eb4` | Extracted `src/api/routes/dashboard_autopilot.py` and `src/api/routes/dashboard_live.py` (`-2,103` more LOC from `dashboard.py`, total `-3,486` LOC across 5 plane modules), verified all 36 routes identical, added `tests/unit/test_dashboard_planes_a107.py` (`349/349` across all 19 `test_dashboard_*.py` suites PASS + `ruff`) |

### Notes & Automatic Hub Dashboard Refresh (`:8100`)
- Closed **5th full `[ ]` backlog box today** in `handoffs/active/engineering-hygiene-backlog.md`: **`LOOP-83` (`[x]`, all 12 D2 items)** (joining `LOOP-90`, `LOOP-82`, `LOOP-78`, `LOOP-89`).
- Ran unconditional `EPYC_INDEX_WRITER=hub python3 scripts/handoffs/index_state.py` (`--check` `0 problem(s)`), committed & pushed updated index/graph/handoff files, and ran `HUB_VIEW_GATE_QUIET_S=0 bash scripts/dashboard/refresh_hub_view.sh` (`regen=yes`, verified live via `http://127.0.0.1:8100/api/hub_view`).


## Wrap-Up Checkpoint #18 (2026-12-02 ~11:46Z, Wave 26 — 3 Dec 2 `[non-inference]` Gate/Study Boxes CLOSED + Full Hub Dashboard Regen)

### Summary of Completed Work

| Task | Repo | Commit | Verification |
|---|---|---|---|
| **Wave 26 Track 1: `AP-LEARNABILITY-EFFICIENCY-GATE-1` CLOSED** | `epyc-orchestrator` | `c9b771ef` | Added per-model Wilson learnability filter (`wilson_interval`, `screen_model_learnability`, `filter_learnable_tasks_for_model` in `src/autopilot_core/rlvr_tiers.py`) + default-OFF efficiency-shaped reward & generous-budget (`>=256k`/4h, `<1.0pp` drop) fail-closed non-regression guard (`src/autopilot_core/measurement_guards.py`), plus `tests/unit/test_ap_learnability_efficiency_gate.py` (`9/9` PASS; `54/54` with existing `test_rlvr*.py` & `test_measurement_guards_b2m1.py`, `ruff` clean) |
| **Wave 26 Track 2: `ORCH-HOTPATH-PROFILE-GATE-1` CLOSED (`STOP_ON_FUTILITY`)** | `epyc-orchestrator` | `c9b771ef` | Landed reusable native hot-path gate (`src/runtime/native_hotpath_gate.py`: 10% share gate, `k%5==4` holdout, `ORCHESTRATOR_DISABLE_NATIVE_HOTPATH` kill-switch, `NativePortProvenance` sandbox/review guard) + `scripts/analysis/orch_hotpath_cprofile.py` + receipt `docs/reports/ORCH-HOTPATH-PROFILE-GATE-1-20261202.json` (`1.86 ms`/req = `0.7434%` of `250 ms` wall -> `STOP_ON_FUTILITY`, `8/8` PASS + `ruff`) |
| **Wave 26 Track 3: `HARNESS-TOOLWAIT-CONTAINMENT-STUDY-1` CLOSED (`M5: NO_GO`, `SPORK: NO_GO`)** | `epyc-orchestrator` | `c9b771ef` | Landed offline read-only trace replay (`scripts/analysis/harness_toolwait_containment_study.py`) loading `60`-tool live `orchestration/tool_registry.yaml` allowlist & replaying `data/trace/events.sqlite` + `logs/tool_call_audit.jsonl` + `logs/progress` (`170,793` eps / `89` tool-bearing / `114` calls: `23` RO, `91` mutating, `0` unknown; `tool_wait_share_pct = 3.93e-6%`, `containment_hit_rate = 0.0%` -> `M5 NO_GO`, `SPORK NO_GO`, `8/8` PASS + `ruff`) |

### Notes & Automatic Hub Dashboard Refresh (`:8100`)
- Closed **3 more full `[ ]` backlog boxes** across `autopilot-program.md`, `routing-program.md`, and `harness-program.md` (**8 full backlog boxes closed today**: `LOOP-90`, `LOOP-82`, `LOOP-78`, `LOOP-89`, `LOOP-83`, `AP-LEARNABILITY-EFFICIENCY-GATE-1`, `ORCH-HOTPATH-PROFILE-GATE-1`, `HARNESS-TOOLWAIT-CONTAINMENT-STUDY-1`).
- Ran unconditional `EPYC_INDEX_WRITER=hub python3 scripts/handoffs/index_state.py` (`--check` `0 problem(s)`), committed & pushed updated index/graph/handoff files, and ran `HUB_VIEW_GATE_QUIET_S=0 bash scripts/dashboard/refresh_hub_view.sh` (`regen=yes`, verified live via `http://127.0.0.1:8100/api/hub_view`).


## Wrap-Up Checkpoint #19 (2026-12-02 ~11:57Z, Wave 27 — S2 Wave 14 `C27-r7-CPU` 4-Repo Sync + `HARNESS-ULTRATERM-QUARANTINE-1` CLOSED + Full Hub Dashboard Regen)

### Summary of Completed Work

| Task | Repo | Commit | Verification |
|---|---|---|---|
| **Wave 27 Track 1: `epyc-web` S2 Wave 14 `C27-r7-CPU` (`1818711cf`, `b10901`)** | `epyc-web` | `3a32a36` | Synced `data/catalog.json` (`27` levers, `0` private path leaks: `Q38FN` 48T 0-env `d0 pp512 466.72 / tg64 29.59` peak `29.74`, `MTP D5 pn=19,370 42.59 t/s` peak `43.15` `+47.17%` vs `C27-r6` bit-exact, `DS41 -mmp 0 d0 tg64 16.77` peak `16.95`) & `tests/browser.cjs` (`node --check` OK) + mirrored into `epyc-root/dashboard/static/amd-ai-lab/data/catalog.json` |
| **Wave 27 Track 2: SSOT `c27_r12_20261202` + Lean Recompile** | `epyc-inference-research`, `epyc-orchestrator` | `e0c114b09`, `1b6cfe4e` | Registered explicit anchor-free `c27_r12_20261202` pairing S1 W24 `C27-r10-GPU` (`932491382`, b10891) + S2 W14 `C27-r7-CPU` (`1818711cf`, b10901) (`23/23` `tests/test_serving_profile.py`, `--audit-registry --strict` `IN_SYNC`, `ruff` clean); recompiled `epyc-orchestrator` lean registry, descriptors, `--numa-mode both` `stack_priors.yaml`, and `current_stack_summary.md` (`summary: ok`, `300/300` non-asyncio PASS incl. `test_port_hints_follow_current_both_mode_priors`) |
| **Wave 27 Track 3: `HARNESS-ULTRATERM-QUARANTINE-1` CLOSED** | `epyc-orchestrator` | `be4e3aca` | Landed fail-closed `src/autopilot_core/data_admission_guard.py` blocking `coding_baseline`, `usage=quarantine_only`, `training_admissible=false`, and missing/invalid `source_license_spdx` (while permitting inference-only Apache-2.0 adapters), wired into `export_rlvr_environment.py` & `distillation_pool_capture.py`, plus `scripts/analysis/ultraterm_quarantine_audit.py` + receipt `docs/reports/HARNESS-ULTRATERM-QUARANTINE-1-20261202.json` (`1,431` IDs reconciled: `522` SWE-style -> `CONFIRMED_QUARANTINED_POOL_ORIGIN`, `9` `tasksmith-*` -> `AMBIGUOUS_REQUIRES_ROW_MANIFEST`, `85/85` pytest + `ruff` PASS) |

### Notes & Automatic Hub Dashboard Refresh (`:8100`)
- All 4 repos are 100% synced through **S1 Wave 24 `C27-r10-GPU` (`932491382`, b10891)** and **S2 Wave 14 `C27-r7-CPU` (`1818711cf`, b10901)**.
- Closed **9th full `[ ]` backlog box today** (`HARNESS-ULTRATERM-QUARANTINE-1`, joining `LOOP-90`, `LOOP-82`, `LOOP-78`, `LOOP-89`, `LOOP-83`, `AP-LEARNABILITY-EFFICIENCY-GATE-1`, `ORCH-HOTPATH-PROFILE-GATE-1`, `HARNESS-TOOLWAIT-CONTAINMENT-STUDY-1`).
- Ran unconditional `EPYC_INDEX_WRITER=hub python3 scripts/handoffs/index_state.py` (`--check` `0 problem(s)`), committed & pushed updated index/graph/handoff/mirror files, and ran `HUB_VIEW_GATE_QUIET_S=0 bash scripts/dashboard/refresh_hub_view.sh` (`regen=yes`, verified live via `http://127.0.0.1:8100/api/hub_view`).


## Wrap-Up Checkpoint #20 (2026-12-02 ~12:19Z, Waves 28–32 — ALL 11/11 Dec 2 `[non-inference]` Intake Packets CLOSED `[x]` + Full Hub Dashboard Regen)

### Summary of Completed Work

| Task | Repo | Commit | Verification |
|---|---|---|---|
| **#1 `HARNESS-ULTRATERM-QUARANTINE-1` direct prefilter/exclusion wiring** | `epyc-orchestrator` | `57e32bfd` | Wired `data_admission_guard.py` directly into `src/autopilot_core/artifact_admission_prefilter.py` (`validate_candidate`) and `src/autopilot_core/learning_exclusions.py` (`classify_learning_exclusion`), `72/72` pytest + `ruff` PASS |
| **#5 `MOE-CACHE-RANKSERVE-1` CLOSED (`GO` Q38FN & DS41)** | `epyc-inference-research` | `90cf4cd17` | Extended `moe_cache_keep_eldr.py` with `RankServeHardwareModel` (Zen 5 E22 `360 GB/s` vs MI210 `24 GB/s` PCIe + `1200 GB/s` HBM), `RankServeCache` (savings-per-byte + admission-free temp GPU exec), and `C24-MOE-CACHE-CPUSHARE-SMOKE` diagnosis (`8/8` PASS + `ruff`); equal `6144 MiB` HBM (`0.0000 KLD`): Q38FN `2.615 ms` (`+85.26%` vs ClassLRU / `+84.61%` vs KEEP-warm, `-93.6%` PCIe -> `GO`), DS41 `7.723 ms` (`+87.00%` / `+86.57%`, `-98.2%` PCIe -> `GO`) |
| **#6 `AKX-EVALRATE-LINEAGE-1` CLOSED** | `epyc-inference-research` | `90cf4cd17` | Extended `qd_niche_archive.py` with `evaluated_candidates_per_hour` / `lock_wait_share_pct` telemetry (`HOLD_REDUCE_LOCK_WAIT` at `>=25%`), `parent_id` lineage & `ancestry_chain`, one-direction mutation guard, strict external-oracle check, and bounded `stepping_stones` retention (`14/14` PASS + `ruff`); replayed `153` `data/c26-campaign-20261130` candidates (`6` elites, `27` stepping stones, `0` holdout violations) |
| **#7 `EV-GREEDY-NOISE-RECEIPT-1` CLOSED** | `epyc-orchestrator`, `epyc-inference-research` | `d033cff6`, `90cf4cd17` | Landed provenance validator + MI210-vs-EPYC cross-device single-device-floor prohibition (`2612.01085v1` Study B) + AST global-RNG scanner in both repos (`183/183` + `16/16` PASS + `ruff`), remediated all 6 remaining orchestrator global `random.*` scorer sites (`0` violations), wired `provenance` into `autokernel_aa_noise_floor.py`, and audited `39` research ABBA/KLD receipts |
| **#8 `GPU-BW-ROCM-CLOCKS-RECEIPT-1` CLOSED** | `epyc-inference-research` | `90cf4cd17` | Added pure-stdlib read-only `scripts/utils/rocm_clocks_receipt.py` + `preflight_canonical.gate_rocm_clocks()` (`21/21` PASS + `ruff`); live `<0.4 s` zero-GPU-load dry-run receipt `GPU-BW-ROCM-CLOCKS-RECEIPT-1.json` (`card0`: `mclk=1600 MHz`, `sclk=1700 MHz`, `power_cap=300 W`, `junction=42->41 C`, `throttled=false`) |
| **#9 `QUANT-LOOPCHK-QWER-ACC-1` CLOSED** | `epyc-inference-research`, `epyc-root` | `90cf4cd17`, `docs/reports/` | Upgraded `quant_loopchk.py` (`<=3.5 bpw` fail-closed KLD + reasoning accuracy guard; QWER `-22.5 pp` flat-length collapse caught `100%`, `28/28` PASS + `ruff`), audited `Qwen3.6-35B-A3B` GGUFs (`shexp+nextn -> Q8_0` costs `+59.83 MiB` / `+0.29%`, unblocking `P9`), and archived `INT3 W3G128` feasibility memo (`HOLD_W3G128_UNTIL_LAQUANT_CODE_RELEASE_AND_P9_SHEXP_RESULTS`) |
| **#10 `LOOPED-FLASH-RESCORE-AND-PORT-NOTE-1` CLOSED (`M3: PARK`)** | `epyc-inference-research`, `epyc-root` | `de39cd6b3`, `docs/reports/` | Downloaded & offline re-scored all 10 `eval_flash_full` JSONLs (`731` paired items): `livecodebench_v6` `+8.00 pp` (`p=0.0043`) is `94.4%` (`17/18`) `T1` truncation relief (`both_stopped_subset` `T1` leads `3:1`, `p=0.625`); `humaneval_plus_direct` regresses `-4.27 pp` (`p=0.0391`); aggregate `+0.96 pp` (`p=0.4011` NS) at `~1.33x` net FLOPs -> archived `(T-1)*12` GDN + `(T-1)*4` QSA port-cost note with explicit **`PARK`** verdict for `M3` |
| **#11 `AKX-LOOM-GFX90A-WITNESS-1` CLOSED** | `epyc-inference-research` | `de39cd6b3` | Installed `hrx-loom==0.3.0` in isolated Python `3.12.15` venv on `glibc 2.39` (zero GPU queue): verified 6 HAL drivers + `cdna://`/`amdgpu://`/`task://`, `x86:znver5` compile (`OK (0)`), and `amdgpu:gfx90a` wave64 reduction HSACO (`27` insns, `144 B`, `3` VGPR, `0 B` LDS, `0` spills, `8/8` w/s, `4` `v_add_f32_dpp` + `2` `ds_bpermute_b32`, `9` CDNA2 `bf16` MFMA contracts) |

### Notes & Automatic Hub Dashboard Refresh (`:8100`)
- **ALL 11/11 Dec 2 morning intake `[non-inference]` packets (`#1`..`#11`) are now CLOSED `[x]` DONE** with zero GPU execution, zero autonomous loop launches (`op-ak-hold` / `autopilot-loop-hold` respected), and all anti-traps (`M6`, `K1`/`K2`) untouched (**16 full backlog boxes closed today**!).
- Ran unconditional `EPYC_INDEX_WRITER=hub python3 scripts/handoffs/index_state.py` (`--check` `0 problem(s)`), committed & pushed all handoff/report/progress/index files, and ran `HUB_VIEW_GATE_QUIET_S=0 bash scripts/dashboard/refresh_hub_view.sh` (`regen=yes`, verified live via `http://127.0.0.1:8100/api/hub_view`).


## Wrap-Up Checkpoint #21 (2026-12-02 ~13:12Z — `epyc-web` Deep-Linkable CUDA Reference Footnotes, Clean Public Polish, `C27-r11-GPU` Sync & Fastest Served Headlines)

### Summary of Completed Work

| Task | Repo | Commit | Verification |
|---|---|---|---|
| **Full `epyc-web` refresh off stale `C27-r5` labels & bandwidths** | `epyc-web`, `epyc-root` | `139d35b`, `790e9b9c2` | Updated `index.html`, `app.js` (dynamic `tracks.champion.short_label`), `data/catalog.json` (`tracks.champion`, GPU/CPU `effective_bandwidth.tiers`, `scoreboard[]`), and `tests/browser.cjs`; mirrored to `dashboard/static/amd-ai-lab/` |
| **Deep-linkable CUDA reference footnotes (`#cuda-refs` / `#fn-...`) & public visual polish** | `epyc-web`, `epyc-root` | `ac19520`, `b699c749e` | Traced every CUDA equivalent `%` of HBM peak in `mi210_bandwidth_census.json` / `mi210-served-kernel-bandwidth-census-20261122.md`; added 7 shareable footnote anchors (`#fn-cuda-dense-gemv`..`#fn-speculative-apparent`) with clickable markers & superscripts `[1]`–`[7]` and 11 live HTTP-200 verified public citations (arXiv, GitHub Discussions `#17621`/`#11733`, Stanford Hazy Research, Cursor Engineering). Compressed verbose envelope/callout/card copy, tucked NUMA flags and modal notes into `<details>` accordions, defaulted `#breakthroughs` to top-6 headlines with 1-click expand, and added `github.com/pestopoppa/llama.cpp` links across nav/hero/modal/footer (`0` private path or `intake-*` leaks) |
| **Advance `epyc-web` to `C27-r11-GPU` (`cf181197d`, b10892) + fastest served headlines at reasonable context + per-prompt modal breakdowns** | `epyc-web`, `epyc-root` | `68212d7`, `5c3fc1bfd` | Audited all 14 cards to show fastest **real served** performance at realistic context (eliminated synthetic `llama-bench tg64` / `d0` headlines): `Qwen3.8-27B` **`156.2 t/s`** (`np=1` peak DFlash2, with 5-regime modal breakdown separating `131–156.2` standard `n_max=15` `67.5%`-acc vs `90.1–92.4` Wave 25 hard prose `36%`-acc vs `39.0–41.8` pure), `Qwen3.6-35B-A3B` **`191.9 t/s`**, `Inkling-2-Mini` **`97.8 t/s`** (`135.1` `np=4`, `+17%` r11), `DS41 460B` **`15.9 t/s`** (`48T @ 8k`, `77%` STREAM), `Qwen3-VL-30B` **`50.6 t/s`** (`48T` served), `Q38FN 125B` **`50.0 t/s`** (`96T` / `43.2` `48T @ 19k`). Fixed `.metric strong` mid-unit wrapping (`white-space: nowrap`), validated `node --check`, `0` leaks, `0` bench headlines, mirrored to `dashboard/static/amd-ai-lab/`, and refreshed `:8100` |

### Repository State at Wrap-Up (`2026-12-02 ~13:12Z`)
- **`epyc-web` (`origin/main`):** `68212d7` (clean, pushed, `0` leaks, `28` current levers, `7` CUDA footnotes, `14` served cards)
- **`epyc-inference-research` (`origin/main`):** `19bab3b5b` (S1 Wave 25 `C27-r11-GPU` sealed atop our `de39cd6b3` Dec 2 intake packets)
- **`epyc-orchestrator` (`origin/main`):** `57e32bfd` (`c27_r12_20261202` BOTH-mode lean recompile + Dec 2 intake packets `#1..#4`, `#7`)
- **`epyc-root` (`origin/main`):** Checkpoint #21 + hub index regen + live `:8100` refresh (`behind=0`)

### Next Queued Items (for next session / continuation)
1. **SSOT sync of S1 Wave 25 `C27-r11-GPU` (`cf181197d`, b10892)** into `epyc-inference-research/orchestration/model_registry.yaml` and `epyc-orchestrator` lean registry + `--numa-mode both` `stack_priors.yaml` (so all 4 repos share the exact `C27-r11-GPU` + `C27-r7-CPU W14` champion profile).
2. **Optional private `:8100` kernel improvement dashboard view** (operator noted verbose kernel details belong on the private kernel improvement dashboard rather than public `epyc-web`).
3. **Optional `epyc-orchestrator` hygiene queue:** `proposed/m12k-probe-write/probe-write.patch` (`src/api/routes/chat_review.py` + native pytest), `src/` 29-error ruff zero-error sweep, and 2 `scripts/` `F821` fixes.
