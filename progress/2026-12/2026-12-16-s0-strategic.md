# Session Progress — 2026-12-16 (`s0-strategic`)

## Wave AJ + AJ.1: Live Telemetry Retirement, Long-Context/Symbolic Fixes, Empirical Pandora VoI Calibration & AutoPilot Distillation

- **Final `epyc-orchestrator` HEAD:** `01983053` (live on `:8000` `PID 251385`, `workers=6`, all 6 llama-servers warm & untouched)
- **Research receipt (`epyc-inference-research`):** `d4f361204` (`data/neurips26/pandora_voi_live_calib_20261216.json`)
- **Unified unit verification:** `84/84` (Wave AJ + Wave AI) & `67/67` (Wave AJ.1) targeted `pytest` PASS, `0` `ruff` warnings.

### Commits Landed
1. `70957dcb` (**AJ-4 — AutoPilot Distillation**): Exposed `repl_symbolic_guard=True`, `direct_concise_lookup=True`, and `pandora_voi.sigma_scale` (`[0.25, 2.0]`) across `src/features.py`, `config_applicator.py` (`HOT_SWAP_FEATURES` + `ENV_RESTART_KNOBS`), `numeric_swarm.py`, and `operator_seed_strategies.yaml` (`audit_identifiers()` PASS).
2. `d88cd33f` (**AJ-1 — Permanent `api_lifecycle_reducer_degraded` Fix**): Retired completed terminal `/chat` entries in `LiveTelemetryReducer` (`src/runtime/live_telemetry.py`) before capacity eviction while preserving fail-closed degradation on true active overflow — eliminates the ~1,500-request eviction bug that caused `T1629`/`T1630` 4-QID `eval_abandoned_requests`.
3. `e4060997` (**AJ-2 — Long-Context Exact-Lookup Hint & Symbolic REPL Guard**):
   - Added `_requires_symbolic_repl()` in `src/api/routes/chat_routing.py` blocking MemRL `route_with_mode()` demotion from `repl` → `direct` on multi-step symbolic state-tracking tasks.
   - Added tail-scoped (`prompt[-1200:]`) `_concise_lookup_hint()` in `src/api/routes/chat_pipeline/direct_stage.py` for exact lookup & MCQ prompts (avoiding false suppression from long-document body text).
4. `b18f502a` (**AJ-3 — Empirical 560-Row Pandora VoI Calibration**):
   - Calibrated per-route Gaussian residuals via `scripts/benchmark/calibrate_pandora_voi.py` on 560 real Wave 19 paired `(f, g)` rows (strict 60/40 chronological split: 336 cal / 224 val; de-biased `mu=0.0` on legacy winner-only rows to avoid selection bias; empirical `sigma`: `frontdoor=0.247`, `coder_escalation=0.283`, `architect_general=0.366`; held-out sidecar agreement `75.0%`; sidecar latency `p50=388.9 ms / p95=972.5 ms / mean=506.3 ms`).
   - Wired mtime-cached empirical loader (`orchestration/pandora_voi_calibration.json`) + `ORCHESTRATOR_PANDORA_VOI_SIGMA_SCALE` into `pandora_route()` (`routing_decision.py`) and expanded `_paired_route_shadow()` (`routing.py`).
5. `01983053` (**AJ.1 — Live-Smoke Micro-Patch**):
   - Fixed `select_initial_route -> inspect_gate` (`routing_decision.py`) to log full multi-route `g` vectors (all aligned routes) via `paired_fg()` instead of 1-key `{role: confidence}`.
   - Added `_symbolic_repl_prompt()` in `src/api/routes/chat_pipeline/repl_executor.py` (gated by `repl_symbolic_guard`) instructing REPL execution on symbolic state-tracking tasks.

### Live Verification on `:8000` (`01983053`)
- **`ruler` (`direct_concise_lookup=True`):** **`3/3 = 100% PASS`** (`ruler_niah_4096_28/0/1` exact values in `2.05–4.64 s`, up from `0/13 = 0%` in Wave 19).
- **Multi-route Pandora `(f, g)` telemetry:** Verified live in `logs/pandora_fg_telemetry.jsonl` — **13 aligned routes** logged in both `f_scores` and `g_scores` per request (`~275 ms` sidecar latency).
- **Empirical Pandora VoI hot-swap:** Verified live ON/OFF via `HotSwapApplicator` (`status=ok`, `calibration_source="empirical"`, `sigma_scale=1.0`, restored to `pandora_voi_routing=False`).
- **Live activity certificate:** `certificate_valid=True`, `degraded=False`, `request_evictions=0`, `worker_coverage.complete=True (6/6)`.
- **Hand-off:** Green-lit S3 (`b705f07d`) to launch **AutoPilot Wave 20** (`--max-trials 15`) on `01983053`.
