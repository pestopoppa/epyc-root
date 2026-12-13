# Phase 2 Sprint A.1 — `reasoning_content` Breaker Fix, `TOC-CMP-11` Budgets & Live 3-Tier `v13.1` Slice

- **Date:** 2026-12-13
- **Orchestrator fix:** `epyc-orchestrator@f97e335f` (`147 passed`, `ruff` clean, live on `:8000` `pid=1629479`; `:8070`/`:8083`/`:8074` untouched!)
- **Live slice JSON receipt:** `epyc-inference-research@e7e83fb6c` (`data/2026-12-13/PHASE2-A1-V13P1-LIVE-SLICE-20261213.json`)

## 1. Root Cause & Fix (`epyc-orchestrator@f97e335f`)

- **Circuit-breaker exemption (`NON_TRANSPORT_FAILURE_REASONS`):** `src/backends/llama_server.py`, `src/backends/concurrency_aware.py`, `src/llm_primitives/inference.py`, `src/api/health_tracker.py`, `src/roles.py` — empty-content streams with valid `reasoning_content` (`thinking_exhausted` / `reasoning_only`) are no longer classified as `connection_error` and never feed the HTTP circuit breaker.
- **`TOC-CMP-11` per-role defaults (`src/backends/repl_thinking_budget.py`, `src/backends/llama_wire/payloads.py`):** fast/direct/worker/strict-JSON turns (`frontdoor`, `worker*`, `toolrunner`, grammar/schema bodies) default to `chat_template_kwargs.enable_thinking=False` (caller explicit `True` wins); specialist/architect roles (`coder_escalation`, `architect_critic`, `architect_general`) emit `reasoning_budget_tokens` clamped below `max_tokens` (leaving guaranteed answer headroom) when thinking is active.
- **Tests:** `tests/unit/test_reasoning_stream_and_breaker.py` (34 new tests) + 6 existing thinking/budget/alarm/stream suites = **147 passed**, `ruff` clean.

## 2. Live 10-Case 3-Tier `v13.1` Slice Results (`0` Circuit-Breaker Trips!)

| Case | Tier / Role | HTTP | Pass | Wall | Decode `tg` | Notes |
|---|---|---|---|---|---|---|
| `t0_frontdoor_math` | `:8070` `frontdoor` | 200 | False | 1.01s | 131.7 t/s | Fast arithmetic slip (`11326` vs `11316` with `enable_thinking=False`) |
| `t0_frontdoor_repl_py` | `:8070` `frontdoor` REPL | 200 | **True** | 4.36s | 121.2 t/s | Live `run_python_code` computed exact `2870` |
| `t1_coder_8083_direct` | `:8083` `coder_escalation` | 200 | **True** | 1.86s | **95.4 t/s** | Clean `is_balanced(s)` Python, 0 breaker trips |
| `t1_coder_8083_bugfix` | `:8083` `coder_escalation` | 200 | **True** | 5.22s | **84.7 t/s** | Exact infinite-loop root cause + `lo = mid + 1` fix |
| `t1_critic_8083_direct` | `:8083` `architect_critic` | 200 | **True** | 8.80s | **55.7 t/s** | 842-char KV-unified systems critique |
| `t2_arch_8074_numa` | `:8074` `architect_general` | 200 | **True** | 6.98s | **14.5 t/s** | DS41F + Heretic LoRA, exact 48 physical cores + NUMA |
| `t2_arch_8074_math` | `:8074` `architect_general` | 502 | False | 3.65s | 0 | `thinking_exhausted` on small `max_tokens=256` — **0 breaker trips** (`:8074` stayed healthy!) |
| `t2_auto_route_code` | `:8000` -> `frontdoor` | 200 | **True** | 4.15s | **143.8 t/s** | Exact Kadane `max_subarray_sum` |
| `t1_hil_lb1a_json_array` | `:8070` `frontdoor` | 200 | **True** | 3.59s | **140.5 t/s** | **HIL-LB1a live PASS**: 20-item JSON array, 0 repetition false-positives |
| `t2_auto_route_systems` | `:8000` -> `frontdoor` | 200 | **True** | 10.36s | **141.5 t/s** | Exact CDNA2 wave64 `uint64_t` ballot explanation |

- **Totals:** `8/10` PASS, `9/10` HTTP 200, **`0` circuit-breaker trips**, `health_after: status="ok", models_loaded=3`.
- **Post-load thermals:** GPU 0 HBM `39–42 C`, GPU 1 HBM `45–49 C`, CPU `k10temp/Tctl=48.8 C`.
- **Follow-on note for Sprint A.2:** On `DS41F :8074` with small `max_tokens <= 256`, `reasoning_budget_tokens=0` wasn't honoured by `deepseek-v41-flash-epyc-v1.jinja` the same way `enable_thinking=False` is — when `bounded_reasoning_budget` returns `0`, also setting `chat_template_kwargs["enable_thinking"]=False` will eliminate the `max_tokens=256` DS41F edge case cleanly.
