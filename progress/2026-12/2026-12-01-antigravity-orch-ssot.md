# 2026-12-01 — Session S3 (`antigravity-orch-ssot`)

Hardware partition: Light CPU only (`nice -n 19 taskset -c 20-23`, ports `18500-18599`, zero GPU, zero `llama.cpp` builds, zero heavy benchmarks).

## Wrap-Up Checkpoint #1 (2026-12-01 ~23:30Z)

### Summary of Completed Work

| Task | Repo | Commit | Verification |
|---|---|---|---|
| **Priority 1: DrafterSelectionError & Registry SSOT compilation** | `epyc-inference-research` | `755746151` | `21/21` `test_serving_profile.py`, `--audit-registry --strict` (`IN_SYNC`, `0` drifts), `check_evidence_durability.py` (`0` errors) |
| **Priority 1: Lean registry, descriptors & `stack_priors.yaml` recompile** | `epyc-orchestrator` | `702ce225` | `compile_lean` from `origin/main@755746151` (`0` `DrafterSelectionError`), `121/121` registry/priors/W-14 + `131/131` enrollment suite + `ruff` PASS |
| **Priority 2: `serving_profile.py` fail-closed guards & region-lock wiring** | `epyc-orchestrator` | `c05ff0d2` | `src/runtime/serving_profile_guard.py` wired into `orchestrator_stack.py`, `preflight_gate.py`, `eval_batch_serving_probe.py`, `bench_cache_performance.py`; `68/68` new + `113/113` targeted (`502` broad) pytest + `ruff` PASS |
| **Priority 3: `epyc-web` Wave 8/9/9b (`339922d77`) receipt sync** | `epyc-web` | `ec99207` | Synced 11 sealed receipts (`339922d77` b10873, permanent stores, LSA-CPU `+29.09%`, KVQ-KMEAN PPL `6.5186` vs `6.6172`, Ink2 32K `497.38`, 35B-A3B `np=16` `334.77`, Q38FN hybrid `62.91/54.94/50.44`); `node --check` + catalog schema/assertions PASS |
| **TD-18: Calibration receipt 2026-09-25 amendment (zero-inference)** | `epyc-orchestrator` | `6df19a00` | Full provenance & per-row audit fields, canonical `report_digest`, `reconstruct_deterministic_branch`, `detect_drift_mutations` in `calibration_receipt.py` & `measure.py`; `94/94` pytest + `ruff` PASS |
| **TD-30f: Repetition guard length-bias audit & fix (zero-inference)** | `epyc-orchestrator` | `4c1d482a` | Replayed 68 coherent docs (435 prefixes, 30–30k+ words): `0/435` unique-ratio FPs, fixed `2 -> 0` streaming Markdown-table header FPs in `inference.py`, added 100-word local-window recall checks in `quality_detector.py` & `anomaly.py`; `282/282` pytest + `ruff` PASS |
| **TD-29.M0a: `/completion` null-timings fix & prefill metric tests** | `epyc-orchestrator` | `cc4ed3b9` | Fixed `"timings": null` `AttributeError` on both batch & stream `/completion` paths in `llama_server.py`; end-to-end tests in `test_typed_decisions_prefill_metrics.py`; `176/176` pytest + `ruff` PASS |
| **SSOT Pillar 4: E22 DDR5-5600 physical NUMA shapes** | `epyc-orchestrator` | `fa00c687` | Added 9 E22 physical shapes (`GPU_Q1_LANE`, `GPU_LOCAL_Q1`, `HYBRID_NODE0_16T`, `CPU_24T_Q0..Q3`, `CPU_48T_HALF_A/B`) + `e22_shape_for_slot` in `stack_numa.py` and refreshed `placement_feasibility.json`; `141/141` pytest + `ruff` PASS |

### Deferred / Operator-Cadence Notes
- Per per-task wrap-up cadence, Step 3 index pruning and Step 5 wiki compilation sweep are deferred to operator-invoked `/wrap-up`.
- `tests/browser.cjs` headless Chromium launch requires host X11/NSS shared libs not installed in the devcontainer; static JS syntax + catalog JSON/assertion checks passed.
- Continuing immediately into Wave 3 (clearing the last `stack_change_pipeline.py check` error in `src/prompt_builders/constants.py`, SSOT Pillar 5 `stack_env.py` champion profile selection, and `TD-29.M3` `EXACTNESS_CRITICAL_TOOLS` schema trim).

## Wrap-Up Checkpoint #2 (2026-12-01 ~23:43Z)

### Summary of Completed Work

| Task | Repo | Commit | Verification |
|---|---|---|---|
| **TD-29.M3: `EXACTNESS_CRITICAL_TOOLS` JSON-mode shadow gate** | `epyc-orchestrator` | `b116ef80` | Wired opt-in `exactness_critical_only` / `TYPED_DECISIONS_EXACTNESS_CRITICAL_ONLY` gate + `is_exactness_critical_tool` / `filter_exactness_critical_tools` in `tool_args_integration.py`; `89/89` pytest + `ruff` PASS |
| **SSOT Pillar 5: `stack_env.py` champion profile surface override & normalization** | `epyc-orchestrator` | `a6fe2e64` | Added `profile_role`/`surface` (`EPYC_KERNEL_PROFILE_ROLE`/`EPYC_KERNEL_SURFACE`) selection (`frontdoor_mi210_vram`, `architect_general_hybrid`), wave-note stripping & metadata filtering in `stack_env.py`; `43/43` pytest + `ruff` PASS |
| **UTM-LB2.2: Projector JSONL ingestion into private trace DB** | `epyc-orchestrator` | `e84c50a7` | Added `EventSource.DEV_HARNESS`, `src/trace/ingest_projector.py`, `ingest-projector` CLI subcommand, verbatim `detail_json`, `(source_path, source_line)` dedupe, and hardened live-DB refusal; `42/42` pytest + `ruff` PASS |
| **`stack_change_pipeline.py check` 100% GREEN (0 errors)** | `epyc-orchestrator` | `14823f70` | Removed redundant retired `"architect_coding"` literal from `_ARCHITECT_ROLE_NAMES` in `src/prompt_builders/constants.py`; `29/29` `test_ct12_and_ct21.py` + `stack_change_pipeline.py check` `summary: ok` (`0` errors) |
| **TB-6-ROUTER: Wave 8 `frontdoor_mi210_vram` 35B-A3B MI210 surface & arm selector** | `epyc-orchestrator` | `8bd482ac` | Added `frontdoor_mi210_vram` (`Qwen3.6-35B-A3B-MTP-Q8_0`, `q8_0` KV `10880` B/tok, `draft_p_min=0.0`, Wave 8 peaks) + cross-model `select_best_gpu_arm` in `gpu_concurrency_admission.py`; `38/38` pytest + `ruff` PASS |
| **UTM-B1-MCP-SESSION: Fail-closed per-session MCP stdio launcher** | `epyc-orchestrator` | `b8648ee1` | Added `src/trace/mcp_session_launcher.py` + `scripts/mcp/launch_session_mcp.py` binding `ORCHESTRATOR_MCP_SESSION_ID` cleanly with fail-closed validation, `--dry-run`, and end-to-end `ms.*` isolation tests; `43/43` pytest + `ruff` PASS |
| **Registry SSOT: Upstream TB-6 `kv_bytes_per_token*` constants to master** | `epyc-inference-research` | `cb8609b13` | Upstreamed lean-only `kv_bytes_per_token*` & `optimal_gpu_serving` blocks into master `model_registry.yaml`; `21/21` `test_serving_profile.py`, `--audit-registry --strict` `IN_SYNC` (`0` drifts), `check_evidence_durability.py` `0` errors |
| **Registry SSOT: Recompile lean & dtype-aware `kv_dtype` lookup** | `epyc-orchestrator` | `ea400dbf` | Added `kv_dtype` matching to `resolve_registry_kv_bytes_per_token` + recompiled `model_registry.yaml`, `model_descriptors.yaml`, `stack_priors.yaml` from `origin/main@cb8609b13`; `109/109` (`test_tb6_kv_bytes_per_token` 13/13 + `test_tb6_router_admission` 38/38 + registry suite) + `stack_change_pipeline.py check` `summary: ok` (`0` errors) |

### Handoff Checkbox Sync (Checkpoint #2)
- Flipped `UTM-LB2.2` (`- [x]`, `epyc-orchestrator@e84c50a7`) and `UTM-B1-MCP-SESSION` (`- [x]`, `epyc-orchestrator@b8648ee1`) in `handoffs/active/memory-program.md` (`+2` flips; session cumulative `+4` flips).
- Added dated progress sub-bullets on `TD-29.M3` (`routing-program.md`) and `TB-6-ROUTER` (`context-and-token-economy.md`).
- Checked `/mnt/raid0/llm/epyc-inference-research/data/c26-campaign-20261130/`: no newer sealed receipts since `22:45Z` (`epyc-web@ec99207` + `dashboard/static/amd-ai-lab@94c1e0fc7` remain 100% synced).
- Deferred operator-cadence steps (Step 3 index pruning, Step 5 wiki sweep) per per-task wrap-up cadence.
