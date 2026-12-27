# 2026-12-26 — antigravity-s3-orch (`v14@3be46ad2a` Live Cutover & Post-Start Verification)

## Operator-Approved A1 Cutover (`v14@3be46ad2a`) — GREEN
- **Promoted binaries:** `/mnt/raid0/llm/kernels/production/{gpu,cpu}` -> `gpu-20261226-3be46ad2a-v14` & `cpu-20261226-3be46ad2a-v14` (`verify_kernel_store.sh` 4/4 PASS, `v13.1` archived for rollback).
- **Clean production deploy worktree:** `/mnt/raid0/llm/deploy/epyc-orchestrator-v14` @ `epyc-orchestrator@62e962d2a` (`EIR@f6587ce97`).
- **Pre-launch & rebalance commits landed:**
  - `epyc-orchestrator@0d116bb29`: aligned `ingest_long_context` to `frontdoor:8070` and added `ORCHESTRATOR_V14_DS41F_GPU_MOE_SPLIT`.
  - `EIR@ace99120a`, `epyc-orchestrator@a617ab49a`, `760e15d76`, `3eb2b1f1a`: pinned 40-hex HF revisions, promoted `:8083` to `Qwen3.8-27B-Q8_0`, recompiled lean registry/priors/descriptors/templates (`stack_change_pipeline.py check --run-promotion-gate` `205/205` PASS, `0` errors), scrubbed `ORCHESTRATOR_V14_*` leak in gate subprocess.
  - `EIR@f6587ce97`, `epyc-orchestrator@9c0304ea7`, `efbf80d09`: updated `binary_dir` to `v14@3be46ad2a`, fixed `:8070` `--ple` GGUF path, pinned `:8099` and `:8102` to GPU 1.
  - `epyc-orchestrator@5a59d8c4b`, `62e962d2a`: wired `--metrics` on `:8074` (`HSF-2`) and rebalanced `DS41F_DEFAULT_GPU_MOE_SPLIT` to `(0, 0)` (all dense/attn + MLA KV on `ROCm0+ROCm1`, all 40 routed MoE blocks on 48T NUMA-interleaved CPU) to clear `>=4.5 GiB` VRAM headroom on both GPUs (`64 passed`, `check_runtime_wiring.py` 4/4 PASS).
- **Live 9/9 port verification (all HTTP 200 `/health` + live 1-turn completions):**
  - `:8070` (`frontdoor`, `Qwen4-35B-A3B-Q4_K_M` + Q8_0 PLE + DF2-FT1 W4 + CD-OPD): `153.3 ms`, `59.6 t/s`, 'OK'
  - `:8083` (`architect_critic`/`coder_escalation`, `Qwen3.8-27B-Q8_0` + DFlash2-Q8_0, `--no-cache-idle-slots` verified): `1008.1 ms`, `43.0 t/s`, 'OK'
  - `:8102` (`worker_fast`, `LFM2.5-1.2B-Instruct-Q8_0`, GPU 1, 16 slots, 131k ctx): `19.2 ms`, `691.3 t/s`, 'OK'
  - `:8074` (`architect_general`, `DS41F-1214-AD-MXFP4`, `(0,0)` dual-GPU attn + 48T CPU MoE, `--metrics` live): `462.0 ms`, `31.3 t/s`, 'OK'; `/metrics` returns `llamacpp:requests_processing 0` & `llamacpp:requests_deferred 0`
  - `:8197` (`routing_decider_domain`, `elephant-1-decision.Q8_0`, GPU 0): `69.0 ms`, `156.9 t/s`, 'OK'
  - `:8198` (`routing_decider_priority`, `KnowLine-4B-Gen5.5` + DM-LoRA v3, GPU 0): `137.6 ms`, `119.8 t/s`, 'OK.'
  - `:8099` (`embedder_gpu`, GPU 1): `7.3 ms`, `dim=768`
  - `:8090` (`embedder`, CPU): `15.4 ms`, `dim=768`
  - `:8000` (`orchestrator` API): HTTP 200, `/config/attest` confirms `exec_containment`, `web_fetch_guard`, `exec_write_flags`, `derived_prefill_timeout`, `decision_model_routing_v2`, and `worker_fast_*` all `true`
- **Hardware & gate telemetry:**
  - `rocm-smi` VRAM: `GPU[0]` (`HIP:1`) `54.38/63.98 GiB` (**`9.60 GiB` FREE**, HBM `30-32 C`); `GPU[1]` (`HIP:0`) `57.03/63.98 GiB` (**`6.96 GiB` FREE**, HBM `31-36 C`) — both `>=4.5 GiB` PASS.
  - CPU temp: `k10temp/Tctl = 44.5 C` (`<80 C` PASS).
  - `stack_drift_check.py --v14 --json`: `"ok": true`, `argv_drift: []`, `feature_drift: []`, `live_process_count: 8`.
  - `check_runtime_wiring.py`: `4/4` PASS.
  - AutoPilot (`pid 3976014/3976016`): confirmed STILL PAUSED pending A2 solo `T1-T4` baselines.
- **`SEC-EXEC-POST-e3` live containment proof:** `161/161` `test_sec_exec*.py` PASS; live Landlock ABI 6 + seccomp `netdeny` canary confirmed `net_socket=DENIED:EACCES`, scratch `HOME`, `HF_HUB_OFFLINE=1`, and `DENIED:EACCES` on `/home/node/.cache/huggingface/token`, `.claude/settings.json`, `.codex/.personality_migration`, `.config/gh/hosts.yml`, `.ssh/id_ed25519.pub`, and `/proc/<api_pid>/environ`. Flagged follow-ups: (1) `os.path.realpath()` expansion in `credential_paths()` for symlinked `/home/node/.gemini`, (2) `SEC-EXEC-6` warning for `/home/node/.cache/huggingface/token` on host disk.
- **Closed Round-1 boxes:** `[x] PROD-3`, `[x] HSF-2`, `[x] UFH14-B1d`, `[x] UFH14-B4j`, `[x] SEC-ART-POST-f`, `[x] SEC-EXEC-POST-e3`.

## Round-2 Zero-GPU Progress (During A2 Solo Baselines)
- **`exec_sandbox` symlink hardening (`epyc-orchestrator@1f683b2e3`):** Resolved symlink targets in `credential_paths()` (excluding `/` and `VOLATILE_DIRS`), `36 passed`, `ruff` clean, live probe verified `/home/node/.gemini/config/config.json` -> `DENIED:EACCES`.
- **`[x] DHM-11` (`docs/design/dhm11-codex-opencode-hook-coverage-matrix-20261226.md`):** Calibrated 20-class Claude/Codex/OpenCode hook coverage matrix + PORT/DECLINE rulings (incl. absorbed `DHM-10` `pgrep_pattern` decline) + inert draft D9 guard ports & 10-row ratification checklist; zero live hooks touched.
- **`[x] AP-63` (`epyc-orchestrator@fec3c35c2`):** Default-ON explicit `parent_id`, canonical `run_manifest_sha256` stamping in `JournalEntry.__post_init__`, and `OP-41` `LANE_ARBITER_CONTRACT` (`broker_daemon_allowed=False`) in `start_authority_daemon.py` (`11 passed`, `ruff` clean, `check_runtime_wiring.py` 4/4 PASS).
- **`[x] W3e` (`epyc-orchestrator@11424ed13`):** Retired `-cost` tier-cost axis from Pareto dominance via `task_rate_3d_v8_no_cost` across archive, safety gate, live admission, and journal/snapshot replay while keeping 100% lossless 4D replay (`109 passed`, `ruff` clean, `check_runtime_wiring.py` 4/4 PASS; human-only YAML untouched).

## A2 Solo `T1-T4` Baselines (`v14@3be46ad2a`, AutoPilot PAUSED)
- **Run 1 (`:8083` `Qwen3.8-27B-Q8_0 + DFlash2-Q8_0`, full `939q`, `0` route leaks, `epyc-orchestrator@62e962d2a`):**
  - `T1` (`rot89`, 100q): `q=2.051`, `pass=67.0%`, `108.7 q/h`, `goodput=72.8 q/h`, `rel=98.0%`, `wall=55.2m`
  - `T2` (500q): `q=1.921`, `pass=60.2%`, `116.7 q/h`, `goodput=70.3 q/h`, `rel=94.0%`, `wall=257.0m`
  - `T3` (160q): `q=1.766`, `pass=58.1%`, `110.4 q/h`, `goodput=64.2 q/h`, `rel=98.8%`, `wall=87.0m`
  - `T4` (`all`, 179q): `q=1.691`, `pass=52.0%`, `60.2 q/h`, `goodput=31.3 q/h`, `rel=92.2%`, `wall=178.3m`
  - Archived at `artifacts/operator/qwen38_27b_solo_t1_t4_baseline_20261226.json` & EIR `data/2026-12-26/qwen38_27b_solo_t1_t4_baseline_20261226.json`; updated `dashboard/static/autopilot.html` `q38fn` diamond.
- **Run 2 (`:8074` `DS41F-1214-AD-MXFP4`, calibrated `1/3` stratified `315/939` manifest `epyc-orchestrator@c43efd137`):** Active in parallel (`T1` `34/34` done, `T2` `36/167` running).
- **`[x] UFH-LINUX-CUA-SANDBOX-HARNESS-1` (`epyc-orchestrator@d56e1ca1b`):** Linux AT-SPI2 sandbox harness wired into `mcp_client.py` & `t3code_evidence_boundary.py` with strict fail-closed CAPTCHA/2captcha/Skypro/shell/plaintext-HTTP refusals (`12/12` PASS, `ruff` clean, `check_runtime_wiring.py` 4/4 PASS).

### Stage-4 Lane-1 Batch Wrap-Up (4 Boxes Closed)
- Closed `[x] AP-RAS-1SE-AND-GEPA-OMNI-1` (`epyc-orchestrator@475e30b31`, `21 passed`, `4/4` wiring PASS, `FOLD: wired@475e30b31`).
- Closed `[x] INF88-ZNVER5-AMDCLANG-1DAY-AUDIT-1` (`epyc-inference-research@047ab176a`, `6 passed`, closed cleanly `<2%`, `FOLD: offline-only@047ab176a`).
- Closed `[x] AK-AGENTV-FORUM-LINEAGE-1` (`epyc-inference-research@78e180805`, `5 passed`, `FOLD: offline-only@78e180805`).
- Closed `[x] EV-GOODHART-PR-TAU-PPI-1` (`epyc-orchestrator@8c96ddbc6`, `14 passed` + `66` adjacent passed, `4/4` wiring PASS, `FOLD: wired@8c96ddbc6`).

### Stage-4 Lane-1 Batch Wrap-Up (2 More Boxes Closed — 7/8 Done)
- Closed `[x] AK-KDA-ISOLATED-JUDGE-1` (`epyc-inference-research@4a041fa69`, `29 passed`, `FOLD: offline-only@4a041fa69`).
- Closed `[x] SEC-MODEL-4LAYER-L1L2-ADMISSION-1` (`epyc-root@8aedce5f4`, `23 passed`, `FOLD: wired@8aedce5f4`).

### Stage-4 Lane-1 COMPLETE (8/8 Boxes Closed)
- Closed `[x] SEC-MODEL-4LAYER-L3L4-MONTY-1` (`epyc-orchestrator@1ae4c77fc`, `292 passed` security/monty/features + `0` new regressions across `1,280`-test REPL suite, `4/4` wiring PASS, `FOLD: wired@1ae4c77fc`).

### Wave 2 Wrap-Up: HIL-6 Closed & AMD Upstream v14 Internal Staging Refreshed
- Closed `[x] HIL-6` (`epyc-root@6d23dab9d`, Option B bounded improvement loop decision + daemon HELD recorded in `docs/design/harness-improvement-loop-design-20261006.md`, `FOLD: offline-only@6d23dab9d`).
- Refreshed internal AMD upstream staging docs (`pr-draft-g1-and-aiter-template.md`, `independent-editorial-and-license-review.md`, `reviewer-readiness-checklist-20261226.md`) against `v14@3be46ad2a` with AI-assisted disclosure wording & human DCO gate (`EXTERNAL_PUBLICATION_AUTHORIZED: false`; external-filing boxes stay open `[ ]`).
- Closed `[x] UTM-M9` (`epyc-orchestrator@80df7bb4f`, `35 passed`, `4/4` wiring PASS, `FOLD: wired@80df7bb4f`).

### Wave 3 Wrap-Up: TD-1d.0 Settled, REPL Hygiene Fixed, & Round-2 v14 Staging Refreshed
- Closed `[x] TD-1d.0` (downgraded 09-17 n=1 result to `best-effort 6.4-9.6x, bar not cleared`; requires >=4 alternated current-worker reps, `FOLD: offline-only@9bc0359a7`).
- Refreshed Round-2 internal `v14@3be46ad2a` staging drafts (`ISSUE_H1/H2/H3/ATTNFACTOR.md`, `publication-and-mi350p-brief.md`, `d2-cpu-sparse-prefill-pr-draft-v14-20261226.md` at `epyc-root@9bc0359a7`; `EXTERNAL_PUBLICATION_AUTHORIZED: false`; external-filing boxes stay open `[ ]`).
- Fixed 3 pre-existing REPL unit test regressions (`test_repl_tap_meta.py` & `test_repl_spill_output.py`, `epyc-orchestrator@4c327f673`, `17 passed`).

### Wave 2 Final Wrap-Up: INTAKE-INDEX-SHARD-1 Closed & D-RI-CONTAIN Parity Landed
- Closed `[x] INTAKE-INDEX-SHARD-1` (`epyc-root@ce79f64d7` — `55.32 MB` monolithic index sharded into 10 `<10 MB` range shards with byte-exact SHA-256 reconstruction across all 4,831 entries, 19 callers migrated, `54` acceptance tests PASS, `FOLD: wired@ce79f64d7`).
- Landed `D-RI-CONTAIN` parity fixes (`epyc-orchestrator@3aa547665`, `159/159` child-lane tests PASS, `4/4` wiring PASS; `D-RI-CONTAIN-T3` remains open pending host cgroup delegation).
- Landed `CH-28d` canonical path-independent `scripts/build/build_store.sh` recipe + offline tests (`epyc-root@3d629d54d`, `7 passed`; stays open solely pending next live twice-built `fold_gate.py mode=exact`).
- Closed `[x] V141-JEPA-SWM-RETRIEVAL-WIRE-1` (`epyc-orchestrator@a1500e2d0`, permanent `/mnt/raid0/llm/models/jepa-swm-ranker/student_ranker.pt` SHA-256 `431fbc84...` verified, default-OFF `jepa_swm_retrieval`, `_should_escalate` untouched, `127 passed`, `4/4` wiring PASS, `FOLD: wired@a1500e2d0`).

### A2 Solo Run 2 (`:8074` `DS41F-1214` `1/3` stratified) Archived (`EIR@46670b1d6`)
- `T1` (`34/34`, 100% clean, 0 leaks): `q=1.825` (95% CI `[1.50, 2.12]`), `50.4%`, `25.1 q/h`, `rel=82.4%`, `88.0m`.
- `T2` (`167/167`, 100% clean, 0 leaks): **`q=2.186`** (95% CI `[2.01, 2.36]`), `63.3%`, **`28.7 q/h`** (`goodput=18.2 q/h`), `rel=86.8%`, `351.2m` (`+0.265` over `Qwen3.8-27B` `1.921`).
- `T3` (`38/54` `circuit_open`) & `T4` (`54/60` `circuit_open`): invalidated by `:8000` `default_failure_threshold=3` circuit breaker cascade after 600s timeouts (`:8074` `PID 2162747` remained healthy); updated `dashboard/static/autopilot.html` (`DS41F-1214 (1/3 strat. measured)`) and escalated Option A vs B to S0.

### Wave 7 Wrap-Up: V141-KNOWLINE-TEMP-REFIT-AND-EKFAC-HYGIENE-1 Closed
- Closed `[x] V141-KNOWLINE-TEMP-REFIT-AND-EKFAC-HYGIENE-1` (`epyc-orchestrator@0cc20af4a`, `epyc-inference-research@a55ae900d`, `57+4 passed`, `4/4` wiring PASS, `FOLD: wired@0cc20af4a`).
- Also completed all 3 caller-wiring cleanups (`epyc-orchestrator@bb6bbfaaf`, `epyc-inference-research@30112493d`, `epyc-root@9e46ef1ea`) and solo circuit-open recovery backoff (`epyc-orchestrator@7c94ef612`).
- Closed `[x] V141-COLAB-JEPA-AUX-SFT-RECIPE-1` (`epyc-inference-research@1c1ce40b5`, permanent `/mnt/raid0/llm/models/lora/jepa-aux-sft-qwen3-1p7b-n600/` SHA-256 `168075a6...` verified, `98 passed` + `40` subtests, `ruff` clean, `FOLD: wired@1c1ce40b5`).

### Phase 1 Published: `epyc-web` `v14@3be46ad2a` (`b11551`) (`epyc-web@7b5c39a`)
- Compiled all 6 fresh `v14@3be46ad2a` GPU/Hybrid + 2 Cool-48T CPU cards (`4b2685c41`, `f760707a8`, `0f5a68748`, `e2a26ef55`, `a65fd97cf`, `829481085`, `2acf7224c`, `6a77f7544`, `68cef8fbf`, `feb23fc43`) + carried-forward unchanged `v13.1`/`v13` cards via `allowed_releases`.
- Refreshed `data/serving_scoreboard.json` (`era-v14` prepended preserving all 15 historical eras + `LFM2.5-1.2B`, `CD-OPD W5`, `pokka_mini_t4`, `CS-22.L1` levers), synced `dashboard/static/amd-ai-lab/`, passed `verify_web_release.py` **`G1..G5 PASS`** + full scoreboard/web pipeline pytest (`75 passed`, `0 failed`).
