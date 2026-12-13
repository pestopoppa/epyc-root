# Phase 3 Code Prerequisites, Tool-Use Smoothness Scorecard & W-17 Planner Audit (2026-12-13)

- **Orchestrator Commits (`epyc-orchestrator`):**
  - `4c475e94`: `AP-29b` correctness-first lexicographic selection (`scripts/autopilot/lexicographic_selection.py`, opt-in `pareto_archive.py`), Operator North-Star telemetry in `ExperimentJournal` (`scripts/autopilot/north_star_telemetry.py`: `quality_rescue_per_8074_s`, `tokens_per_solved_task`, `decision_model_coverage_pct`), and `W-21` fail-closed daemon env pass-through + `--w21` + `--dry-run` visibility (`start_authority_daemon.py`) — **`113 passed`, `ruff` clean**.
  - `fe4b1ecc` & `f2a76e88`: `src/backends/dsml_tool_repair.py` (defensive recovery parser for `DS41F` `:8074` `[UNK_BYTE_0xefbd9c｜DSML｜]` malformed `tool_calls`, incl. parallel invokes & double-escaped nested JSON) + `file_write_safe(path, content)` restored in `COMPACT_TOOLS_SELECTED` & `V2_SYSTEM`/`COMPACT_SYSTEM` — **`60 + 23 passed`, `ruff` clean**.
- **Receipt (`epyc-inference-research@ac25619c6`):** `data/2026-12-13/PHASE3-TOOL-SMOOTHNESS-GATE-20261213.json`
- **Operator Ratification Guide:** `/mnt/raid0/llm/tmp/phase3_operator_ratify_commands.md` (also verified `start_authority_daemon.py --max-trials 5 --dry-run` with all 8 `W-21` + `AP-29b` flags active, `unset: []`).
- **W-17 Planner Efficiency Audit:** `docs/reports/w17-autopilot-planner-efficiency-audit-20261213.md`.

## 1. Tool-Use Smoothness Scorecard (`v13.1@b50185a54` + `orch@f2a76e88`)

| Surface | Result | Latency / Notes |
|---|---|---|
| **GPU Tier 1 (`:8070` `Qwen4-35B-A3B`) native `tools=[]`** | **`5/5` (`100%`) PASS, `0` leaks** | `0.44–0.95s` (single, parallel multi, nested/escaped JSON, multi-turn `tool_result`, strict `llguidance` schema) |
| **GPU Tier 2 (`:8083` `Q38FN-125B-EXL3`) native `tools=[]`** | **`5/5` (`100%`) PASS, `0` leaks** | `0.58–1.84s` (all 5 stress cases clean, `0` XML/JSON leaks) |
| **CPU Tier 3 (`:8074` `DS41F-468B`) native `tools=[]`** | **`4/5` live + `tc_03` double-escaped fix verified (`f2a76e88`)** | Caught upstream `llama.cpp` `[UNK_BYTE_0xefbd9c｜DSML｜]` fullwidth-bar DSML parser bug on `DS41F`; `dsml_tool_repair.py` repairs `tc_01` single, `tc_02` parallel, and `tc_03` nested JSON cleanly (`0` leaks; `tc_04` `1.94s`, `tc_05` valid JSON `2.48s`). Flagged upstream `llama.cpp` DSML bug for `v13.2`. |
| **Embedder (`:8090` `bge-large`, `tool_selector=embed`)** | **`4/4` (`100%` recall@1) PASS** | `dim=1024`, `p50=33.11 ms`, `p95=45.92 ms <= 50 ms` |
| **Orchestrator (`:8000`) REPL + `C3` workspace chains** | **`6/6` HTTP 200** | Fixed v1 anti-batching default by reloading `:8000` with `C3` ON + restored `file_write_safe(path, content)` in `COMPACT_TOOLS_SELECTED` (`f2a76e88`). |

## 2. `W-14` & `W-21` Status

- **`W-14`:** Confirmed **`0` active runtime blocking `llama.cpp/build/bin` or `ik_llama` literals** remain; the only `3` remaining gaps are operator-signed lineup entries (`worker_fast`, `eval_batch_frontdoor`, `embedder_extra_recipes` ports 8096-8098 in `launch_manifest.yaml`/`model_registry.yaml`).
- **`W-21`:** All 8 flags (`AUTOPILOT_SELECTION_MODE=lexicographic` + 7 `W-21` flags) wired with fail-closed validation and live-verified via `start_authority_daemon.py --max-trials 5 --dry-run` (`unset: []`).
