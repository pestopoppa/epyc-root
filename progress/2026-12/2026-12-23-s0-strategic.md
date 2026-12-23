# 2026-12-23 — S0 Strategic progress

## Wave CY (2026-12-23T07:02Z)

- **Wave CY-1** (epyc-orchestrator@60a96a4d0; 119/119 pytest PASS; ruff 0): T4-v1.2 hardening.
  - Release manifest SHA-256/byte verification in `scripts/autopilot/t4_eval.py`.
  - Prefer `/mnt/raid0/llm/views/epyc-inference-research-main` oracle root (prevents 100% `scoring_failed`); `ORCHESTRATOR_T4_RESEARCH_ROOT` setdefault in `start_authority_daemon.py`.
  - Unconditional dev-only Tier-4 split clamping in `autopilot.py` (`_maybe_force_higher_tier_probe`, `_run_loop_inner`, dynamic `HIGHER_TIER_PROBE_TIERS` planner pressure).
  - `EXPECTED_N[4]=179` in `collect_multitier_incumbent_baseline.py`.
  - Dynamic T4 baseline discovery and labels in `src/api/routes/dashboard_autopilot.py`.
  - 11 new unit tests in `tests/unit/test_wave_cy1_t4_v12_hardening.py`.
- **Wave CY-2** (epyc-root@de8c951a9; 4/4 pytest PASS; `node --check` clean; LIVE on :8100): `dashboard/static/autopilot.html`.
  - Dynamic `t4Label(b)`.
  - `FETCH_MS` 4000 -> 10000.
  - Loaded Pareto/HV plots preserved on transient poll errors.

## Wave CZ (2026-12-23T07:19Z)

- **Wave CZ** (epyc-orchestrator@e44822e8f; 32/32 new unit tests PASS; 43/43 Wave CY-1+CZ PASS; ruff 0; zero benchmark names in src/):
  - Added `src/solo_isolation.py` (`is_strict_solo_forced`, `get_strict_solo_role`, `strict_solo_scope`, `strict_solo_stream`). Strict ContextVar isolation activates ONLY when `force_role` is set AND `allow_delegation` is explicitly `False`; normal AutoPilot is unchanged.
  - Closed cross-role leak paths in strict solo mode across `chat.py`, `chat_vision.py`, `worker_fast_routing.py`, `chat_pipeline/{direct_stage,repl_executor,routing,stream_adapter,vision_stage}.py`, `graph/decision_gates.py`, `llm_primitives/{inference,primitives}.py`, and `repl_environment/{combined_ops,context,routing}.py`.
  - EvalTower (`eval_t1`/`t2`/`t3`/`t4`/`evaluate`) forwards optional `force_role` and `allow_delegation`. Added `scripts/autopilot/run_solo_model_battery.py` (`--dry-run` verified: T1=100 rot 88, T2=500, T3=160, T4=179; automatic per-tier `leak_count` check; sidecar persistence). Added `tests/unit/test_wave_cz_solo_isolation.py` (32 tests).
- **Handoff to S3**: final sync SHA e44822e8f for the approved post-T1889 pause window:
  - Step A: seal T4-v1.2 (179q) stack baseline.
  - Step B: hermetic Qwen4-35B solo T1-T4 battery.
  - Step C: dashboard Qwen4-anchored reference update + over-escalation diff.
  - Then AutoPilot resume with Tier-4 probing (`AUTOPILOT_HIGHER_TIER_PROBE_TIERS=2,3,4`).

## Wave DA (2026-12-23T07:25Z)

- **Wave DA-1** (epyc-orchestrator@cbb8bc0d9; 15/15 pytest PASS; ruff 0; zero benchmark names in src/): added dynamic `_load_solo_model_refs()` in `src/api/routes/dashboard_autopilot.py`, scanning `artifacts/operator/qwen4_solo_t1_t4_baseline_*.json` and serving measured Qwen4-35B anchors per tier (T1-T4), IRT logit-shifted quality (DS41F +0.67/+0.58, Q38FN +0.20/+0.65/-0.13, LFM2.5 -1.15/-1.80/-2.10), and concurrency-matched live throughput ratios (0.036x, 0.22x, 1.00x, 2.51x). Fixed missing-journal `len(None)` fallback; added 4 unit tests in `tests/unit/test_wave_da1_solo_model_refs.py`.
- **Wave DA-2** (epyc-root@db6e9be42; 5/5 pytest PASS; `node --check` exit 0; LIVE on :8100): updated `dashboard/static/autopilot.html` with `soloRefsForTier` and dynamic bounds, labels, tooltips, and North Star crosshair. All four tiers automatically show measured Qwen4-35B and Qwen4-anchored refs when the solo battery receipt lands, with graceful legacy fallback when absent.
- **S3 post-T1889 reload target** updated to epyc-orchestrator@cbb8bc0d9 (one reload covers Wave CY-1 + CZ + DA-1).

## Wave DB (2026-12-23T10:01Z)

- **Wave DB-1** (epyc-root@31cc97524; 7/7 pytest PASS; `node --check` exit 0; LIVE on :8100): updated `dashboard/static/autopilot.html` with `pareto2dEnvelope()` so all tiers (T1-T4, All Tiers, and prior-rot refs) project only the strictly monotone 2D (quality × task_rate) Pareto frontier. 4D-only 2D-dominated points are muted unlabeled dots; frontier-only trial IDs are de-overlapped.
- **Wave DB-2** (epyc-orchestrator@b9a2df9f6; 298/298 pytest PASS across 8 files; ruff 0; zero benchmark names in `src/`): implemented three general production fixes from T4-v1.2 dev-only forensics:
  - Deterministic `normalize_unified_diff()` hunk line-count and fence normalizer in `src/graph/helpers.py` plus `chat._finalize` and `direct_stage.py` 6144-token / 2560-think budget with one same-role narration/truncation retry (repaired 11/12 broken dev diffs; 17/19 inline patch recall; 0 FP).
  - Strict-budget compaction steering onto the direct frontdoor with verbatim-path, exit-status, and char-budget directive (20/20 dev recall; 0 FP).
  - Multi-file code-impact caller audit routing to `coder_escalation` with tests/ completeness and schema directive (20/20 dev recall; 0 FP).
  - Added `src/classifiers/code_prompt_intent.py` and 36 unit tests in `tests/unit/test_wave_db2_prod_hygiene.py`.
- **Handoff to S3**: queued b9a2df9f6 for the exact Step B → Step C (AutoPilot resume) paused boundary, with zero extra pause.

## Wave DC (2026-12-23T10:12Z)

- Stage-4 Group A sweep across epyc-root, epyc-orchestrator, EIR, and epyc-web: closed 11 boxes with verified receipts (MITNC first-party licensing, third-party notices, SSE byte budgets, shell timeout/edit hygiene, T3Code evidence boundary, Muse-Engram comparator, Path 3 verifier schema, transport mutants, AutoPilot goodput ledger, frozen-manifest contamination audit, and speech AX clocks/taxonomy). Receipts record exact repository SHAs and test counts.
- Two boxes remain open with offline legs landed: UCE-Gemma CPU adapter/tests at epyc-orchestrator@08addb327 (8/8 PASS), pending live :8090 EG2 probe and real 62,311-row weights; managed OpenCode fake-upstream probe at epyc-orchestrator@05e47f511 (6/6 PASS), pending live :8000 paired spike during a non-contending window.
- S3 Step B → Step C reload SHA updated to epyc-orchestrator@13ad7516c.

## Wave DD (2026-12-23T11:53Z)

- **Wave DD** (epyc-orchestrator@c9ecc8e7d; 186/186 pytest PASS across 9 files; ruff 0; zero benchmark/suite names in `src/`): surgical zero-loss `coder_escalation` over-routing cleanup, motivated by the hermetic `959q` Qwen4-35B solo vs stack 2x2 diff.
  - Added `_should_keep_on_frontdoor_over_coder()` in `src/classifiers/code_prompt_intent.py`, wired in `routing_decision.py` and enabled by `ORCHESTRATOR_FRONTDOOR_OVER_CODER_GUARD=1`. Read-only log/diff/dispatch analysis and non-code prose/factual QA now demote from `coder_escalation` to `frontdoor`; coding/patch/audit/STEM workloads are protected. T4-dev precision and recall: 20/20 diff review, 20/20 dispatch scoping, and 20/20 log forensics demoted; 0/20 codebase audit and 0/19 pinned bugfix cases touched. Also demoted 88q / 68.1 slot-min T2 non-coding over-routes.
  - Gated hardcoded `"```" + debug` `debug_specialist` promotion behind `ORCHESTRATOR_DEBUG_SPECIALIST_PROMOTION` (default 0); Qwen4 already solves 11/12 in 7s.
  - Protected frontdoor-pinned routes (`bounded_direct_tool`, `strict_budget_compaction`, `:long_doc_frontdoor`, `:frontdoor_non_code_demotion`) from `dm_post_frontdoor` / `uncertainty_gate` bounce-back to `coder_escalation` in `direct_stage.py`; left `architect_general` (DS41F) pre-routing 100% untouched.
  - Added 47 unit tests in `tests/unit/test_wave_dd_q38fn_overrouting.py`.
- **Handoff**: queued c9ecc8e7d with S3 for clean reload at the post-T1892 boundary; relayed operator approval (Option G1-A + D-1) to S4 for `COLAB-PRL-HARD-CODE-PILOT-1`.

## Wave DE (2026-12-23T15:08Z)

## Operator Decisions & Colab Audit (2026-12-23T15:46Z)

- **Operator decisions** (decision tool, coordinator `s0-strategic`): HG-4 Option B (Balanced 10% weekly); LB-6 T-conservative; W-28 Option C (abort only when first K=10 rows are all infra-failed); RTG100-OWNER-ROLES retired as superseded by active Antigravity S0–S4 hybrid-fanout topology.
- **Colab S4 queue audit:** closed COLAB-DISTILL-DWC-CDOPD-PILOT-1; Colab Waves 2–5 completed and promoted live on :8070 (EIR@e20ac562c, epyc-root@726020297, 113.96 t/s, -73.5% tokens). `#1 COLAB-PRL-HARD-CODE-PILOT-1` is the sole remaining unexecuted Colab GPU task.

- **Wave DE** (`epyc-orchestrator@ee4e74797`; 61/61 pytest PASS, ruff 0, zero benchmark names in `src/`/`scripts/`): enabled strict solo evaluation of `worker_fast` (`LFM2.5-1.2B` `:8102`) while preserving zero behavior change to normal production routing (`normalize_ingress_role("worker_fast") == Role.WORKER_GENERAL` outside strict solo).
  - Added `STRICT_SOLO_LITERAL_ROLES` + `resolve_strict_solo_role()` in `src/solo_isolation.py`, wired in `chat.py` and `routing_decision.py` (`select_initial_route`, `fence_nonserving_route`).
  - Isolated `worker_fast` strict solo from contention gate, content cache, CPU region lock, depth overrides, and warm-worker semaphore in `src/llm_primitives/{inference,primitives}.py` (independent 4-slot semaphore).
  - Added dedicated `worker-fast-isolated` 4x lane + `:8102` drain verification in `scripts/autopilot/eval_tower.py` and strict literal leak checking in `scripts/autopilot/run_solo_model_battery.py`.
  - Added `_overlay_lfm25_solo_refs()` in `src/api/routes/dashboard_autopilot.py` to overlay measured `lfm25_solo_t1_t4_baseline_*.json` per tier onto `/dashboard/api/pareto` (`measured: True`, `expandX: False`).
- **Handoffs**: queued `ee4e74797` + `LFM2.5-1.2B` solo `T1–T4` battery with S3 for the `T1896 -> T1897` paused boundary (~15:20Z); dispatched all 7 unblocked Colab backlog items (`colab-training-program.md`) in priority order to S4 per operator standing policy.

## Wave DF, Pareto Polish & LFM2.5 Solo Seal (2026-12-23T16:04Z)

- **Wave DF-UI** (`epyc-root@d7c2f924e`, `2/2` pytest, `node --check` 0): per-tier solo reference lines (`T1`–`T4` toggle, `T2` default on `All Tiers`, clean measured markers without `~`), tier-tinted transparent (`14–26%`) non-frontier Pareto dots.
- **Sealed `LFM2.5-1.2B` solo `T1–T4` receipt** (`epyc-root@ce7f3a536`, `pii_precommit.sh` `|seed` fix `cb2afb627`, `25/25` pytest): `959/959` hermetic `worker_fast` (`:8102`, `leak_count=0`, `14.4m`): T1 `0.988 @ 2,824 q/h`, T2 `1.003 @ 3,878 q/h`, T3 `0.900 @ 3,022 q/h`, T4 `0.353 @ 8,935 q/h`. Verified live on `:8000/dashboard/api/pareto` (`measured: True` across all 4 tiers).
- **Wave DF** (`epyc-orchestrator@e0be28e1d`, `113/113` pytest, `ruff` 0, zero benchmark names in `src/`/`scripts/`): implemented operator-approved `W-28 Option C` (`AUTOPILOT_EVAL_STARTUP_ABORT_K=10`), bounded `_is_code_impact_audit_prompt()` directive window + code-artifact check (`20/20` T4-dev audit, `0/500` T2 FP — fixed all `10` long-doc FPs!), and added `_is_read_only_analysis_prompt()` post-frontdoor guard (`60/60` T4-dev recall, preserving T2 `+14` rescues). Queued with S3 for next clean trial boundary.
- **S4 Colab closeout** (`COLAB-PRL-HARD-CODE-PILOT-1` `[x]`): closed fail-closed `DROP` (`EIR@ef9e17e62`, `epyc-root@b02a63840`, `47.16 CU` spent, `2,032.77 CU` left, `0.00 CU/hr`, 0 unexecuted Colab boxes remaining).

## Wave DG, DM-LoRA v2 Prep & Wave DH Stage-4 Sweep (2026-12-23T16:21Z)

- **Wave DG-UI** (`epyc-root@d7ef6890d`, `3/3` pytest, `node --check` 0): de-overlapped close left-side solo-model quality labels on T3 (`DS41F`/`Q38FN`) and T4 (`Qwen4-35B`/`Q38FN`) Pareto plots.
- **Wave DG** (`epyc-orchestrator@1c4be7f75`, `103/103` pytest, `ruff` 0, zero benchmark names in `src/`): added deterministic verify-and-accept Tier-0 speculative fast path on `worker_fast` (`:8102`) in `src/api/routes/worker_fast_tier0.py` + `direct_stage.py` (`worker_fast_tier0_verify`, default ON with `worker_fast_routing`); empirically verified `7/7 = 100%` accuracy (`ΔQ=+0` vs `T1896`, `8.8x` faster on accepted slice: `1.94m -> 0.22m`).
- **4-Way Counterfactual DM-LoRA v2** (`epyc-inference-research@feb8c79c5`, `26/26` pytest, `ruff` 0): built `extract_dm_counterfactual_v2.py` + `colab_dm_counterfactual_v2_lora.py` + verified `/mnt/raid0/llm/tmp/dm_lora_v2_counterfactual/` (`653` train / `115` val QIDs, `0` QID leakage, independently verified `0` overlap with all `60` production `T4-holdout` IDs; oracle `67.3% @ 16.3s/q` vs stack `61.6% @ 66.0s/q`). Dispatched to S4 Colab (`<= 15 CU` cap, Blackwell G4) — S4 acked and running now.
- **Wave DH Stage-4 UFH Sweep** (`intake-20261223-friend-t3-mesh`, `epyc-root@95e915d0a`): closed BOTH disjoint `[non-inference]` boxes in parallel (`51 passed, 1 skipped`, `ruff` 0): `UFH-ANTHROPIC-MESSAGES-INGRESS-1` (`epyc-orchestrator@6055de89c`) and `UFH-T3CODE-HARDENING-AND-EVIDENCE-WIRE-1` (`epyc-orchestrator@70678d242`). Reload target with S3 bumped to `70678d242` for the `T1898 -> T1899` paused boundary.

- **T1898 (`deep_eval` Tier 4 `dev`, `119q`, Wave DB-2+DD+DE `ee4e74797`) — FIRST LIVE JOURNALED T4 TRIAL BEATS `Qwen4-35B` SOLO BY `+4` NET (`+9` NET OVER STEP A):**
  - `63/119 = 52.94%` (`q=1.5882`, `rel=1.0000`, `0` errors), `wall=53.81m`, `task_rate=132.7 q/h`, `goodput=70.25 qph`, `AUROC=0.8124`, `HV=328.0012`.
  - Paired vs Step A `T4-v1.2 dev` (`54/119=45.38%`): **`+9` net (`17W-8L`)** — `t4_codebase_audit 7/20 -> 13/20 (+6)`, `t4_pinned_bugfix 3/19 -> 7/19 (+4, 0 regressions)`, `t4_tool_compaction 0/20 -> 1/20 (+1)`.
  - Paired vs `Qwen4-35B` solo `T4:dev` (`59/119=49.58%`): **`+4` net (`15W-11L`)** — wins on `codebase_audit +6`, `pinned_bugfix +3`, `tool_compaction +1`; losses solely on the 3 read-only analysis archetypes (`diff_review -3`, `dispatch_scoping -2`, `log_forensics -1`) now guarded by Wave DF (`70678d242`) running live in paired `T1899`.
  - Dev-only forensics caught 2 general-purpose bugs queued for Wave DJ: (1) `review_service.py:_aggregate_concatenate` wraps 1-subtask `proactive_delegation` outputs in `## S1 (worker_general)\n\n`, breaking JSON (`0/2`); (2) `strict_budget_compaction` (`1/20`) stays far under token budget (`27-88` words vs `166-220` tok cap) yet drops/brace-abbreviates verbatim file paths, URLs, commit SHAs, and `key=value` metrics.
- **4-Way Counterfactual `DM-LoRA v2` Staging & Wave DI (`epyc-orchestrator@b4a18df08`, `151/151` pytest PASS, `ruff` 0):**
  - S4 (`EIR@2e415607e`, `2.62 CU` -> `2,030.15 CU` left, `0.00 CU/hr`) delivered `KnowLine-4B-Gen5.5-dm-counterfactual-v2-r16-f16.gguf` (SHA-256 `24eed6e691fde726468fe9e0f5377ecdc6af162221b86e4df22b1dc553f0ead3`), verified on exact `:8198` binary and staged at `/mnt/raid0/llm/models/lora/KnowLine-4B-Gen5.5-dm-counterfactual-v2-r16-f16.gguf`.
  - Val (`115` QIDs, `0` T4-holdout overlap): `post_frontdoor` AUROC `0.8602` / cal ECE `0.0469` (`T=0.950`), `fast_worker_gate` AUROC `0.7619` / cal ECE `0.0667` (`T=1.267`), `pre_routing.route_tier` macro AUROC `0.7298` (`T=1.169`), `pre_routing.thinking_tier` macro AUROC `0.7157` / cal ECE `0.0618` (`T=6.176`), `post_specialist` AUROC `0.7206` (`T=1.736`).
  - Landed Wave DI (`b4a18df08`): per-edge `ORCHESTRATOR_DM_*_TEMPERATURE` overrides (backward-compatible fallback to `2.12`), default-OFF `evaluate_fast_worker_gate()` hook in `transition_gates.py` + `direct_stage.py`, and `scripts/analysis/eval_dm_lora_val_ab.py` (~10s live `:8198` v1 vs v2 A/B + `fast_worker_gate` P/R sweep) coordinated with S3 for the `T1899 -> T1900` pause boundary.\n
- **Wave DJ (`epyc-orchestrator@413dc437f`, `100/100` pytest PASS, `ruff` 0, zero benchmark names):**
  - `src/proactive_delegation/review_service.py`: `_aggregate_concatenate` returns single-subtask (`len(usable)==1`) output directly without prepending `## S1 (role)\n\n` (fixes JSON schema corruption observed on `proactive_delegation 0/2` in `T1898`; preserves headers for `>=2` subtasks).
  - `src/classifiers/compaction_entities.py` + `src/api/routes/chat_pipeline/direct_stage.py`: `<1 ms` general-purpose verbatim-literal anchor extractor (exit statuses, URLs, independent abs/rel path caps, mixed hex SHAs, verbatim `key=val` metrics) + tighter `2.5x` token-to-char compaction hint (`84/98 = 85.7%` generic anchor coverage, `13/20` full-hit on `T4-dev` tool outputs). Coordinated with S3 as target SHA (`413dc437f`, Wave DI+DJ) for the `T1899 -> T1900` pause reload.

- **T1899 (`deep_eval` Tier 4 `dev`, `119q`, Wave DF+DG+DH `70678d242`) — WAVE DF SLASHES `coder_escalation` `-50.7%`, LIFTS `task_rate +17.2%` & `goodput +16.3%`:**
  - `62/119 = 52.10%` raw (`62/118 = 52.54% ne`, `q=1.5763`, `rel=0.9916`, `1` timeout `t4_codebase_audit_1e67443c`), `wall=45.90m` (`-7.91m / -14.7%` vs `T1898`), `task_rate=155.55 q/h` (`+17.2%`), `goodput=81.73 qph` (`+16.3%`), `tok/solved=3212` (`-24.4%`), `rescue/8074s=0.1114` (`33x`).
  - Paired vs `T1898` (`63/119`): `8W-9L` (`-1` net = the 1 timeout): `t4_dispatch_scoping 12/20 -> 13/20 (+1)` & `t4_log_forensics 18/20 -> 18/20` both ran `20/20` on `frontdoor` (`0` `coder_escalation`!); `t4_diff_review 12/20` (`proactive_delegation 0/3`, fixed by Wave DJ); `t4_tool_compaction 1/20` (`frontdoor 20/20`, Wave DJ anchors now live); `t4_pinned_bugfix 7/19`; `t4_codebase_audit 13/20 -> 11/20 (-2, incl. 600s timeout).
- **Live `:8198` `DM-LoRA v1 vs v2` Head-to-Head Proof & Live Promotion (`epyc-orchestrator@413dc437f`, `API_PID=292280`, `SUP_PID=293057`, `:8198 PID=289364`):**
  - Apples-to-apples live `:8198` `Q8_0` eval (`115` val QIDs, `0` T4-holdout overlap, `0` errors on all 5 edges, archived in `EIR:data/dm-lora-v2-counterfactual-20261223/live_8198_{v1,v2}_val.json`):
    - `pre_routing.route_tier`: `acc 51.3% -> 67.8% (+16.5pp)`, `AUROC 0.617 -> 0.731 (+0.114)`, `ECE 0.177 -> 0.082`, `NLL 1.372 -> 0.867`.
    - `pre_routing.thinking_tier`: `acc 40.9% -> 73.0% (+32.2pp)`, `AUROC 0.583 -> 0.729 (+0.145)`, `NLL 1.013 -> 0.756` (`T=6.176`).
    - `post_frontdoor`: `acc 71.3% -> 77.4% (+6.1pp)`, `AUROC 0.827 -> 0.857 (+0.030)`, `ECE 0.061`, `NLL 0.557 -> 0.452` (`T=0.950`).
    - `fast_worker_gate`: `acc 70.4% -> 78.3% (+7.8pp)`, `AUROC 0.588 -> 0.765 (+0.177)`, `NLL 0.628 -> 0.467` (`T=1.267`; kept in `shadow` pending higher-precision enforce threshold).
    - `post_specialist` (`n=69`): `ECE 0.151 -> 0.082 (-0.069)`, `AUROC 0.771 -> 0.713` (`T=1.736`).
  - Promoted live on `T1900+`: `:8198` hot-swapped in `2.5s` onto `/mnt/raid0/llm/models/lora/KnowLine-4B-Gen5.5-dm-counterfactual-v2-r16-f16.gguf` (`scale=1.0`, all other 6 warm servers untouched); `:8000` + `SUP` reloaded to Wave DI+DJ (`413dc437f`) with all 6 `ORCHESTRATOR_DM_*` per-edge v2 env vars + `AUTOPILOT_HIGHER_TIER_PROBE_MIN_GAP_TRIALS=6` running autonomously toward live `T1 R89` + `T2` + modern `T3` + `T4:dev` validation.


- **T1901 (`deep_eval` Tier 3, `160q`, `epyc-orchestrator@413dc437f` + `DM-LoRA v2`) — `#1` ALL-TIME CLEAN T3 (`#2` RAW): `106/160 = 66.25%` (`q=2.0000`, `rel=0.9938`, `AUROC=0.9051`, `ECE=0.0885`):**
  - Paired vs `Qwen4-35B` solo T3 (`98/160 = 61.25%`, `q=1.8491`): **`+8` solved (`+5.0 pp` raw / `+5.4 pp` ne / `+0.151 q`)**.
  - Paired vs `T1877` (`101/160`, `q=1.8937`): **`+5` net (`17W-12L`)**; vs `T1871` (`102/160`, `q=1.9245`): **`+4` net (`17W-13L`)**.
  - `8` perfect `5/5 (100%)` suites (`aime25`, `gpqa_diamond`, `math`, `debugbench`, `agentic`, `long_context`, `needle_parameterized`, `real_suite_v1`); `frontdoor 63/80 (78.8%, 702s)`, `architect_general 34/56 (60.7%, 12,630s = 87% of wall)`, `coder_escalation 9/20 (45.0%, 1,134s)`, `wall=63.12m`, `task_rate=152.09 q/h`, `goodput=101.39 qph`, `tok/solved=1515`.

- **T1902 (`deep_eval` Tier 3 replicate, `160q`) & T1904 (`505q` T2, confounded) on `epyc-orchestrator@413dc437f` + `DM-LoRA v2`:**
  - `T1902` (clean T3 replicate): `103/160 = 64.38%` (`q=1.9434`, `rel=0.9938`, **new all-time T3 `ECE=0.0625`**, `AUROC=0.9156`, `wall=64.82m`, `proactive_delegation 1/1 = 100%` post-Wave DJ). Back-to-back T3 mean (`T1901`+`T1902`): **`104.5/160 = 65.3%` (`q=1.972`, `rel=0.994`)**, `+6.5` over `Qwen4-35B` solo (`98/160`).
  - `T1904` (`505q` T2, confounded by AutoPilot candidate `delegation.specialist_turn_n_tokens_default=927`, rolled back on `T1905`): `324/505 = 64.16%` (`q=1.9372`, `rel=0.9880`, `AUROC=0.9153`, `ECE=0.0739`, `wall=132.19m`, `task_rate=226.95 q/h`, `proactive_delegation 1/1`, `worker_fast 1/1`).
  - Cross-trial diagnostic (`T1901/T1902/T1904`): `DM-LoRA v2` lifted calibration to all-time highs (`AUROC 0.915+`, `ECE 0.0625–0.0739`), while sharper calibrated temperatures (`0.950`/`1.169`) against old `T=2.12`-era thresholds increased `architect_general` volume `+41%` on T2 (`85 -> 120` calls, `23.9k s`) and `34–35%` share on T3 (`53–56/160`) — directly motivating the unified Routing Effort Controller (`Wave DK`) proposed to the operator.

- **Operator Directives (`22:57Z`): Wave DK (Unified Routing Effort Controller) & Cooling-Safe `DS41F-HYBRID-SWAP-ROOFLINE-1` Filed:**
  - Dispatched **Wave DK** (`effort in {fast, balanced, quality, max}`, default `quality` = zero drift) across `routing_decision.py` / `chat.py` / `transition_gates.py` / `direct_stage.py` / `POST /config` / AutoPilot `config_applicator.py` to control architect admission + `delegated` loops and map the concave modern Pareto frontier.
  - Filed **`DS41F-HYBRID-SWAP-ROOFLINE-1`** in `handoffs/active/kernel-champion-and-promotion.md` scoped strictly to **`48T` vs `48T+1x MI210` vs `48T+2x MI210`** (NO 96T arm due to unresolved cooling constraints) plus exact page-cache GPU unload/reload wall-time measurements.

- **Wave DK (`epyc-orchestrator@5ae7e0763`, `128/128` pytest PASS, `ruff` 0) — Unified Routing Effort Controller LANDED:**
  - `src/routing/effort_controller.py`: `effort in {fast, balanced, quality, max}` (`quality` default = exact zero drift vs `413dc437f`), wired across `ChatRequest.routing_effort`, hot `POST /config`, `routing_decision.py` (calibrated `p(architect_consult)` floor), `chat.py` (`delegated` loop gate), `transition_gates.py` + `direct_stage.py` (escalation threshold deltas & `DS41F` effort scaling `0.50x/0.75x/1.0x/1.25x`), and AutoPilot `config_applicator.py` (`ORCHESTRATOR_ROUTING_EFFORT`). Coordinated with S3 to reload at the clean post-`T1907` boundary and map `balanced`/`fast` Pareto points without interrupting `T1907`.
