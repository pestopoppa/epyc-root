# 2026-12-22 S0 Strategic Log

## Wave-6 offline CPU screens (`epyc-inference-research@91a30e125`)

Receipts: `data/wave6-offline-screens-20261221/<ID>.{json,md}` (present in that commit).

- Closed `[x]` (4):
  - `UNIPREFILL-QSA-INDEXER-RETENTION-SCREEN-1` — `BOUND_REPORTED_FOR_GATED_IMPL`; 32K median retention `9.38%`/`10.55%`, 256K `0.391%`.
  - `LSA-COVERAGE-PROXY-SCREEN-1` — `DROP`; CAP-B AUROC `0.9723`/`0.9757` passes, but overhead `3.9865%` > `2.0%` gate.
  - `QUANT-ALPHAQ-HTSR-PRIOR-1` — `DROP`; real Spearman `rho=+0.2981`, `p=0.2295`, `n=18`.
  - `BIRCH-FARFIELD-OFFLINE-ARM-1` — `birch_hp` `8.47x` KL reduction at `9.97%` bytes (candidate `GO`); top-level script verdict `DROP` due to control arms outside the `8-12%` band.
- Kept `[ ]` OPEN with receipts (2):
  - `QSA-LIGER-GROUPING-RECALL-SCREEN-1` — `PARTIAL` / measured `DROP` at 256K (recall `0.9544-0.9900` < `0.995`; FLOPs `1.579-1.876x` < `2.0x`); awaits operator waiver of uncaptured 1M depth.
  - `QSA-LEASE-AND-QUEST-OFFLINE-SCREEN-1` — `BLOCKED_MISSING_TENSORS`; per-step indexer Q + weights `w` and V/full K not captured; no fabricated `w=1`.

## T1854 completion

- Full Tier 2 run: `AUROC=0.9818` (new all-time T2 record), `5/5` tool sentinels, `3,915/3,915` `:8074` clean.
- `:8102` produced `128` completions at `73.9ms / 431.9 t/s`.

## Post-T1854 serving updates

- `W5-dfusion-H` TRIDENT gate: not promoted. Faster live champion `W4-scaleup-H n_max=7` (`B=4 113.96 t/s`) and `W5-r32` retained.
- `:8000` reloaded to `epyc-orchestrator@02127f1c7` (Wave CO + Wave CP). `.t4_sealed_baseline` `HV=51.07` live on `:8100/autopilot`.
- `36q` `T4-v1.1` Wave CO dev verification running.
- **2026-12-22T08:51Z — Closed `[x]` `QSA-LIGER-GROUPING-RECALL-SCREEN-1` as `DROP`** (operator waived uncaptured 1M depth after 256K failed both `<0.995` recall and `<2.0x` FLOP gates across all layers/groups; `epyc-inference-research@91a30e125`).
### 2026-12-22T09:47Z — `T1863` All-Time T2 Quality Record (`q = 2.0104`), Dashboard Solo Refs (`dc10b1fb3`) & Wave CQ (`epyc-orchestrator@7196be029`)
- **Dashboard (`epyc-root@dc10b1fb3`, `3/3` pytest PASS, `node --check` PASS, `0` ruff):** Added grounded `LFM2.5-1.2B` (`worker_fast` `:8102`, `q ~ 1.25`, `~2,400 q/h` right-edge off-scale indicator) solo reference in `dashboard/static/autopilot.html`, annotated all solo refs `(T1/T2 est.)`, and suppressed `T1/T2` solo refs on the `T4 (Live Work)` tab for clean auto-zoom.
- **`T1863` (`505q` T2, `:8070 scale = 0.0` + Wave CO/CP + `W4-scaleup` + Wave CM):** Shattered all-time full-T2 non-error quality record **`q = 2.0104`** (`67.01%` ne core / `67.28%` total, `36W-0T-2L` both-ne across all 38 historical T2s), `frontdoor 189/224 = 84.4% (0 err, :8070 107.9 t/s)`, `5/5` tool sentinels, `4,401/4,401` `:8074` clean, `:8102` all-time record `166` live completions (`73.7ms / 437.2 t/s`).
- **Wave CQ (`epyc-orchestrator@7196be029`, `26/26` targeted pytest PASS, `ruff` exit `0`):** Forensics showed `14/108` `architect_general` calls in `T1863` (and `11/101` even in `T1841`) died at `285–322s` under `concurrency=4` due to `cpu_region_lock.py:97` (`240s`) and `chat_delegation_config.py:410` (`300s`) despite `0/138` `:8074` server failures and `600s` EvalTower timeout. Raised defaults cleanly to `450.0s` / `480.0s` (still strictly clamped by shorter caller `request_deadline - 15s`) and queued with S3 for the post-`T1865` boundary reload (including unsetting legacy `ORCHESTRATOR_INFERENCE_LOCK_TIMEOUT*=240` in supervisor env).

- **Wave CQ.2 — Lock Timeout `180s -> 450s` Override Alignment (`epyc-orchestrator@4777bef45`, `10:01Z`, `27/27` targeted pytest PASS, `ruff` exit `0`):** Follow-up to S3's `/proc/571335/environ` audit after reloading `7196be029` during `T1866`: aligned `scripts/server/orchestrator_stack.py:3094-3095` (`ORCHESTRATOR_INFERENCE_LOCK_TIMEOUT_{EXCLUSIVE,SHARED}_S` `env.setdefault` `"180" -> "450"`) and `src/runtime/inference_lock.py:113` (`180.0 -> 450.0`) with Wave CQ's `480s` Phase-A / `450s` CPU region lock budget, with regression tests in `tests/unit/test_wave_cq_phase_a_queue_budget.py`. Cleared S3 to arm graceful post-`T1866` pause, reload `:8000` + `SUP` onto `4777bef45`, verify `/proc/<pid>/environ` `450s` + `:8070 scale=0.0`, and resume `T1867+`.

- **Wave CS — Bounded Same-Trial Transient-Infra Tail Retry (`epyc-orchestrator@f05bc6bcb`, `10:27Z`, `32/32` targeted pytest PASS, `ruff` exit `0`):** Per operator meta-efficiency directive, implemented single-commit, same-trial bounded tail retry in `scripts/autopilot/eval_tower.py` (`AUTOPILOT_TRANSIENT_INFRA_MAX_RETRIES=1`, `AUTOPILOT_TRANSIENT_INFRA_MAX_BATCH_FRACTION=0.10` / min `3` circuit breaker; strict allowlist for clean server-side `admission_queue_timeout`, `DeadlineExhausted; phase=A`, HTTP `502/503/504`, and connect errors — excluding wrong answers, 4xx, crashes, and orphan-risk `read_timeout`; main-thread review also hardened HTTP 4xx/5xx matching against numeric latency tokens like `400.2s`/`503s` and fixed monotonic serial progress counts). Preserves 1-row sidecar persistence, charges full retry wall time to `eval_wall_s` and `elapsed_s`, and logs `transient_infra_retried_n` / `transient_infra_recovered_n` in `EvalResult.details` (`tests/unit/test_wave_cs_transient_infra_retry.py`, `15` new + `17` existing sidecar/persistence tests PASS). Notified S3 to pull `>= f05bc6bcb` at the post-`T1866` boundary.

- **Wave CR — Sealed `T4-v1.2` (`179q`) Deterministic Benchmark/Scorer Fixes (`epyc-inference-research@e13abab4f`, `epyc-orchestrator@982d2694d`, `10:36Z`, `40/40` EIR + `24/24` orch targeted pytest PASS, `ruff` exit `0`):** Before AutoPilot's first `T4` trial, eliminated 3 deterministic false-negative bugs caught in `T4-v1.1` forensics (`14/178` baseline false negatives): (1) `oracles.py:oracle_codebase_audit` blind symmetric parent-path inference from `'path:symbol'` + prompt clarification in `git_harvesters.py` (uniform `_AUDIT_BODY_CHARS=12000` across gold & distractors, zero formatting tell), (2) `session_harvesters.py` explicit literal `"inference" or "non-inference"` enum in `dispatch_scoping`, and (3) `oracles.py:_extract_patch` unclosed diff-fence handling + `_py_apply` 0-hunk rejection. Built & sealed immutable `/mnt/raid0/llm/data/eval/t4_live_work_v1/t4_v1.2.jsonl` (`chmod 444`, `179q`: `119` dev / `60` holdout across all 6 archetypes `30/30/30/30/30/29`, `3/3` gold-validated, `SHA-256 9166aa3abf7d10d2...`, manifest `data/t4-live-work/t4_live_work_v1.2.manifest.json`; `t4_v1.1.jsonl` untouched). Refreshed `/mnt/raid0/llm/views/epyc-inference-research-main` -> `e13abab4f` and `/mnt/raid0/llm/views/epyc-orchestrator-main` -> `982d2694d`; queued S3 to pick up Wave CQ.2 + Wave CS + Wave CR (`982d2694d`) together at the post-`T1866` reload.
