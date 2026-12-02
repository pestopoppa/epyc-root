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
