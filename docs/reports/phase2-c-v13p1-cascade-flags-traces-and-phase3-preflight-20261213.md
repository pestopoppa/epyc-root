# Phase 2 Sprint C & Phase 3 Autopilot Preflight Report (2026-12-13)

- **Kernel / Stack:** Live 4-tier `production-consolidated-v13.1@b50185a545b9a21511a828424ae4be5f69121d56` (`b11518`; `:8070`, `:8083`, `:8074` untouched; `:8000` reloaded cleanly `pid=1893095`, `status="ok"`, `models_loaded=3`).
- **Orchestrator Commit:** `epyc-orchestrator@b7f18706` (`230 passed`, `0` hermetic flag drift via `test_runtime_flag_spec.py`, `ruff` clean).
- **Receipts (`epyc-inference-research@554222d50`):**
  - `data/2026-12-13/PHASE2-C-EVALTOWER-CASCADE-20261213.json`
  - `data/2026-12-13/CF-AKV-0-AND-RI25-LIVE-V13P1-20261213.json`
- **Phase 3 Preflight Audit:** `docs/reports/phase3-autopilot-preflight-20261213.md`

## 1. Pruning Ledger Applied (`epyc-orchestrator@b7f18706`)

- **Promoted ON (`default_prod=True`, `default_test=False`):**
  - `thinking_budget_headroom` + **`DS41F_MIN_THINKING_BUDGET = 160` guard** in `src/backends/repl_thinking_budget.py`: keeps native thinking ON with `reasoning_budget_tokens >= 160` for `architect*` roles when `max_tokens >= 512` (eliminating `DS41F` `reasoning_budget_tokens=0` empty EOS), while preserving `budget=0 -> enable_thinking=False` on tight `max_tokens <= 256` calls.
  - `trajectory_artifact` (added to `PRODUCTION_FEATURE_WAVE_OVERRIDES`; gracefully no-ops if `ORCHESTRATOR_TRAJECTORY_ARTIFACT_DIR` is unset).
- **Role-scoped `frontdoor` `codemode_prompt_compact`:** Wired `prompt_compact_enabled(environ=None, *, role=None)` across `src/prompt_builders/codemode_prompt.py` and `src/prompt_builders/builder.py` so unset env applies compact C3 exclusively to `frontdoor` while explicit `0`/`1` overrides apply to all roles. (`default_prod` kept `False` to preserve `test_flag_surface.py` & `test_cm_compact_tokens.py` invariants until those expectations are updated.)
- **Deleted genuinely dead flags & stub (0 remaining repo refs):**
  - Removed `model_grading`, `swarm_fanout` (from `src/features.py`, `orchestration/runtime_flags.spec.yaml`, `test_feature_waves_bucket_a1.py`), and host-dropped `src/repl_environment/cow_fork.py` + `tests/unit/test_cow_sandbox_fork.py`.
  - **Safety correction vs Sprint B `src/`-only ledger:** Full-repo ref scan across `src/ + scripts/ + orchestration/` caught that 14 of the 17 `src/`-only `DELETE` candidates (`autopilot_*`, `staged_rewards`, `review_decision_shadow`, `memrl_dswap_bias_audit`) are actively consumed by `scripts/autopilot/` and `orchestration/repl_memory/` — preserved intact so Phase 3 Autopilot is unbroken.

## 2. Live Tier-2-First Structured Consultation Cascade & EvalTower `T0/T1/T2` (`EIR@554222d50`)

- Wired `src/proactive_delegation/consultation_cascade.py` into `src/api/routes/chat_pipeline/direct_stage.py` (`routing_strategy="tier2_first_consultation_cascade"` when `role="architect_general"`, `real_mode=True`, `escalation_compression=True`, `len(prompt) >= 12000` chars).
- **Live 12-case verification through `:8000` (`orch@b7f18706`):**
  - **`12/12` HTTP 200 (`0` circuit-breaker trips)**, **`11/12` (`91.7%`, Wilson `[0.6461, 0.9851]`) PASS**:
    - `T0` (`frontdoor` `:8070`): `3/3` PASS (`1.22–2.58s`, including 16-item unconstrained `HIL-LB1a` JSON).
    - `T1` (`coder_escalation` `:8083`): `2/2` PASS (`5.26–13.86s`, REPL Levenshtein + sum-of-squares).
    - `T2` short (`architect_general` `:8074`, `< 12k` chars): `1/1` PASS (`3.65s`, cleanly bypassed cascade and ran on `:8074`).
    - `T2C` long (`~18.5k` chars via `:8000` `architect_general` direct): **`6/6` triggered `tier2_first_consultation_cascade`**, **`6/6` resolved at Tier 2 (`coder_escalation`)**, **`5/6` PASS** (single miss: `t2c_02_numa_spill` swapped `--membind=0,1` vs `--membind=2,3`), median end-to-end wall **`12.30s` (`4.89×` speedup** vs Sprint B `60.16s` full `:8074`).
  - **Live observability verified:** `:8000` reloaded with `ORCHESTRATOR_TOC_SUPERSEDE_REPL_LOG=1` + `ORCHESTRATOR_RI25_DELEGATION_RECORD_CAPTURE=1` + `ORCHESTRATOR_TRAJECTORY_ARTIFACT_DIR`; confirmed live emission of full `['turn', 'repl_tool_use', 'repl_tool_result', 'final']` events in `/mnt/raid0/llm/tmp/sprint_c_trajectories/`.
  - **Post-run health & thermals:** `:8000/health` `status="ok"`, `models_loaded=3`, GPU 0 HBM `48–50 °C`, GPU 1 HBM `47–51 °C`.

## 3. `CF-AKV-0` & `RI-25` Live `v13.1` Trace Replay (`EIR@554222d50`)

- **`CF-AKV-0` (`BLOCKED_INSUFFICIENT_ORCHESTRATOR_TRACES`, stays `[ ]` OPEN):** Replayed all `133` Sprint B live `v13.1` trajectories (`74` multi-turn, max `7` turns / `3,986` prompt tokens): `0/20` long loops (`>=8` turns & `>16K` tokens), `0/285` steps `>48K`, and Sprint B traces lacked `repl_tool_use`/`repl_tool_result`. Now fixed live on `:8000` via `ORCHESTRATOR_TOC_SUPERSEDE_REPL_LOG=1` (verified emitting `repl_tool_use`/`repl_tool_result` during Sprint C EvalTower).
- **`RI-25` (`NO_DATA`, `0` records, stays `[ ]` OPEN):** `ORCHESTRATOR_RI25_DELEGATION_RECORD_CAPTURE` was `0` on `:8000`; now armed `=1` live on `:8000` so Phase 3 Autopilot accrues `epyc.ri25.delegation_record.v1` captures automatically.

## 4. Phase 3 Bounded Autopilot Preflight (`W-11..W-22`) — Operator Gates Surfaced

Full audit filed at `docs/reports/phase3-autopilot-preflight-20261213.md`. **Autonomous launch is blocked by 3 hard operator/human-only gates (not bypassed):**
1. **`holds.yaml`:** `autopilot-loop-hold` (`W-11`) and `rowprefix-v11-` are active.
2. **`autopilot_state.json`:** `paused: true`, `pause_owner: operator` (token `operator:c0dc4c0616344a348c63df041b3187d8`), `trial_counter: 1506` (row `1505` confirmed dead stale `(killed)` row, `W-22` PASS).
3. **`human_only_paths.yaml`:** Gates `orchestration/instrument_eras.yaml` and `orchestration/autopilot_baseline.yaml`; state sits on `E16 v10` vs `era_floor=E22-cpu-membw-ddr5-5600-20261129`, requiring operator-ratified `ERA-RESEAT`.
4. Additional pre-launch notes: `preflight_audit.py` passed `8/11` (Stack Change Gate `lineup_date=None`, Web Search `0` results, Archive Authority path when run from view); `W-14` has `22` registry/lineup gaps (`llama.cpp/build/bin` literals); `W-21` requires `AUTOPILOT_SPEED_PHYSICAL_CEILING_TPS` (from RTG-02 roofline) + `AUTOPILOT_SELECTOR_HOLDOUT_ID`; `AP-29b` lexicographic selection was not found in `scripts/autopilot/*.py` (only observe-only `role_cost_capture.py`).

## 5. Operator North-Star Telemetry Baseline (Sprint B/C Live Receipts -> Phase 3 Autopilot)

### 5.1 Quality-Rescue per `:8074` Second (`EIR@dc8a371b0` + `554222d50`)
| Strategy (`N=12` ~10k-tok incident bundles) | Solved | `:8074` Compute Invested | Solved / `:8074`-s | `:8074` Leverage vs Full |
|---|---:|---:|---:|---:|
| Full-context `:8074` (uncompressed `10,004` tok) | `12/12` (`100%`) | `721.9 s` (`60.16s`/case) | `0.0166` | `1.00×` |
| Structured `:8070 → :8074` (`336` tok, `budget=160`) | `12/12` (`100%`) | `453.6 s` (`37.80s`/case) | `0.0265` | `1.60×` |
| **Tier-2-First Cascade (`:8070 → :8083 → :8074` `budget=160`)** | **`12/12` (`100%`)** | **`37.8 s`** *(11 solved at `0.0s` `:8074`, 1 rescued)* | **`0.3175`** *(net rescue rate `0.0265` rescues/`:8074`-s)* | **`19.1×`** |

### 5.2 Tokens-per-Solved-Task & Decision-Model Coverage
- **Prompt tokens per solved task:**
  - `CM-COMPACT` (`frontdoor`, `EIR@945797c04`): cut median per-turn prompt tokens **`-55.97%`** (`1666 → 733.5`; Turn 1 `676–740`) while raising `frontdoor` pass rate `60.0% → 93.3%`.
  - Tier-2-First Structured Consultation (`EIR@dc8a371b0`, `554222d50`): cut downstream prompt tokens **`-96.64%`** (`10,003.5 → 336.0`) at **`4.89–7.17×`** wall speedup.
- **Decision-Model / Deterministic Coverage (Zero Full-LLM Routing Turns):**
  - **Pre-dispatch routing (`MemRL` / learned router):** `3/3` `T0` tasks routed via `strat=learned` (`0` LLM router turns).
  - **Tool selection (`tool_selector=embed` on `:8090` `bge-large`):** Active on `:8000` (`~26 ms`/call, zero LLM tool-menu turns).
  - **Cascade & escalation gating:** `should_use_consultation_cascade`, deterministic `parse_and_validate_brief` anchor backfill (`12/12` cases), and `should_escalate_to_tier3` execute in `<2 ms` pure Python (`0` extra LLM judge turns).
  - **Phase 3 Autopilot telemetry targets:** Log `quality_rescue_per_8074_s`, `tokens_per_solved_task`, and `decision_model_coverage_pct` (share of routing + tool selection + escalation + pre-dispatch decisions handled by `:8090` / `MemRL` / `HS-TD-1` / deterministic gates vs full-LLM turns) on every Phase 3 trial.
