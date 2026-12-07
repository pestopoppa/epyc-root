# Progress Log — 2026-12-07 S3 Orchestration & Harnessing

## `HARNESS-ADAPTER-PILOT-PREFLIGHT-1` — **DONE (`GO`)**
- **Receipt:** `epyc-inference-research@5f54b1fc8` (`data/c26-campaign-20261206/HARNESS-ADAPTER-PILOT-PREFLIGHT-1.json`); runner `epyc-inference-research@bb21fc82c` (`13/13` pytest, `0` ruff; fixed `post_sampling_probs=False` raw-logprob capture, `/health` URL normalization, and fail-closed all-zero logprob guard).
- **Direct Peer Coordination:**
  - S2 (`3b463a5a`) granted `CPU_48T` on Nodes 2+3 (`48-95`, port `18495`, immutable Wave 39 `6b4842a71` snapshot) for `time-swap` (`3` trials `restart_lora`: `convert=2.51s`, `restart=3.13s`, **`total=5.64s`**, `all_healthy=true`); returned `CPU_48T RELEASED` (`0` PIDs).
  - S1 (`1ac1c2e2`) granted `MI210` (`HIP_VISIBLE_DEVICES=0`) in isolated `/dev/shm/s3-rocm62-preflight-venv` (`torch 2.5.1+rocm6.2`, `peft 0.22.0`, `bfloat16`, no FP8) for 14-second `gpu-rescore`; returned `MI210 RELEASED` (`0` KFD PIDs) in `<35s`.
- **Measured CPU-vs-MI210 `|dlogp|` Drift (`23/23` exact-token-match prompts, `736` tokens, complete denominator):** `mean=0.0276`, `p50=0.0158`, `p95=0.0885`, `p99=0.1429`, `max=0.2606` nats (`load_success_cpu=true`, `load_success_mi210=true`, **`verdict=GO`**).
- **Next:** `HARNESS-ADAPTER-LOCAL-PILOT-1` is now technically unblocked (awaits operator task-suite selection); standing by for S1's post-certification `MI210 GRANTED` for Window 2 (`HARNESS-QWEN4-SAMPLER-AB-1`, 48-long-task JSONL pre-staged).

## Dec 7 Non-Inference Fan-Out Wave (7 / 7 Landed — 6 `[x]` + 1 Partial) [no-belief: build/landing]

- **DONE (`[x]`):** `AKX-INTRAKERNEL-WAVE64-PROBE-1` (`epyc-root@f4c6f663e`; real `hipcc --offload-arch=gfx90a` zero-LDS `s_memrealtime` probe + Stage-3 runbook link, `4/4` pytest, `0` ruff).
- **DONE (`[x]`):** `AKX-WAVE64-STATIC-AND-DISPATCH-GATE-1` (`epyc-inference-research@253cf2102`; `37` fixtures `18` hazard/`19` clean, `tp=15/fp=2/tn=17/fn=3`, `4` rules `HOLD` / `1` `GO`, permissive Bash hook `REJECTED`, `9/9` pytest, `0` ruff).
- **DONE (`[x]`):** `AK-OFFLINE-BACKUP-PROMOTION-CENSUS-1` (`epyc-inference-research@2999f6fe5`; `55` hashed files / `203` outcomes, false-prune `3/6` revised / `0/2` unchanged, backup rescue `6/6` bisected, slot-saving upper bound `19/155=12.3%` sensitive to `14` bisect arms, no matched ABT replay -> **`verdict=DROP`**, `7/7` pytest, `0` ruff).
- **DONE (`[x]`):** `SPEC-COREDRAFT-NP48-OFFLINE-SCREEN-1` (`epyc-inference-research@654b1fd8b`; floor-guarded Dinkelbach matches brute force on `400` cases & fixes D08 counterexample, `6.9 us` p50 / `9.6 us` p95 at `np=8, d_max=7`; held-out `np=4/8` geomean **`+1.44%`** vs `>= +5%` gate -> **`verdict=DROP`**, `27/27` pytest, `0` ruff).
- **DONE (`[x]`):** `EVL-JUDGE-ELISION-AND-BEHAVIOR-GATE-1` (`epyc-orchestrator@0f6cf260`; `50`-site `JUDGE_SITE_AUDIT` finding `25` silent cuts, start/middle/end `>4,000`-char fail-closed `inconclusive` elision guard, `<=Q3` behavioral-drift & refusal-ablated-pack exclusion checklist codified in `eval-tower-program.md`, `26/26` pytest, `0` ruff).
- **DONE (`[x]`):** `CTX-INSTRUCTION-STATIC-AND-ABLATION-AUDIT-1` (`epyc-inference-research@ee618e1bb`; read-only `29`-file / `329,574` B static inventory, zero ratified edits, `AGENTFILE-INJECT-DEPLOY` reconciled, pre-registered 3-arm blind paired ablation protocol + cache-aware formula, `3/3` pytest, `0` ruff).
- **PARTIAL (`[ ]`):** `HARNESS-PHASE-SAMPLER-SEAM-1` (`epyc-orchestrator@19d08a5e`; orchestrator phase-sampler seam + `30/30` pytest PASS / `0` ruff, default-OFF byte-identical; stays `[ ]` pending C++ mid-generation decoder switching in `epyc-llama:tools/server/server-task.cpp` by S1/S2).
- **Bulk Inference Readiness (staged in `/mnt/raid0/llm/tmp/s3_bulk_inference/`):** `198`-task Stage-2 sampler manifest (`164` HumanEval + `34` MBPP) + disjoint `60` train / `150` held-out pilot manifests + turnkey `run_bulk_qwen4_sampler_ab.py` with built-in `--auto-tap` HTTP proxy, crash-resumable `--resume` JSONL checkpointing, Python subprocess grader, and 100-task `<3 pp` `min_p` futility early stop (offline mock-server self-test PASS).
- **DONE (`[x]`):** `PIPE-EVE-RAM-MARGIN` (`epyc-root@e689fc52e`: `scripts/coordination/ram_admit.sh` `MARGIN_GIB=100` + regression test, `5/5` pytest PASS, `0` ruff).
- **DONE (`[x]`):** `TASK-LINT-LANE-ROOT-1` (`epyc-root@ed52ef4ab`: `task_lint_core.py` resolves `REPOS['']` against its checkout root + `tests/lint/test_task_lint_lane_root.py`, `11/11` pytest PASS, `0` ruff on new test).
- **DONE (`[x]`):** `ROWLINT-DECLARED-THREADS-IGNORED` (`epyc-root@4e1fd3723`: confirmed Option 1 `shapefix 2026-11-22` keeps `spec['declared_threads']` authoritative, pinned 3-case regression test in `scripts/coordination/tests/test_rowflow.py`, `9/9` pytest PASS).
- **PARTIAL (`[ ]`):** `KVU-5` (`epyc-orchestrator@a0df461f`: `PreemptionCoordinator` with bounded slot-save hook, verified native drain, idempotent same-`request_id` requeue, and no-starvation cap; `19/19` pytest PASS, `0` ruff; stays `[ ]` pending live runtime admission wiring).
- **PARTIAL (`[ ]` Step-0):** `HSF-3` (`epyc-inference-research@c21c94252`: `150`-file SHA-256-verified census, `10/10` pytest PASS, `0` ruff; all production classes `0` qualified sessions -> `deferred_insufficient_n` pending prospective HS-4 P0.4/HS-14 traffic).
- **PARTIAL (`[ ]`):** `HSF-4` (`epyc-inference-research@b1c247bfd`: analytic `GB/PFLOP` crossover table + log-mined `alpha(B)` histogram, `7/7` pytest PASS, `0` ruff; reload beats re-prefill by `>200x` at MI210 H2D `28.9 GB/s`; stays `[ ]` pending per-role log coverage, measured prefill `rho`, and measured DRAM restore rate).
- **DONE (`[x]`):** `INTAKE-DEC6-ANCHOR-REFETCH-1` (`epyc-root@77ca15571`: restored `602` host raw-anchor marks into `/mnt/raid0/llm/state/vidya/raw-anchors`, **`603/603`** anchors in `intake-3574..3627` verified, `source_unavailable` `602 -> 0`, full `validate_intake.py --check-anchors` exit `0`).
- **DONE (`[x]` — 7 / 7 Dec 7 non-inference complete!):** `HARNESS-PHASE-SAMPLER-SEAM-1` (`epyc-orchestrator@57846b59` wiring S2's C++ `llama-server` seam `experimental/cpu-lane-phase-sampler-seam-20261207@7338cbfc0` `202/202` PASS; `34` unit + `5` integration pytest PASS, `0` ruff; default-OFF byte-identical; unblocks `HARNESS-QWEN4-PHASE-SAMPLER-ARM-1`).

## `HARNESS-ADAPTER-LOCAL-PILOT-1` — **DONE (`NO_GO`, `-8.00 pp`)** [no-belief: eval-gate]
- **Receipt:** `epyc-inference-research@77d393b54` (`data/c26-campaign-20261207/HARNESS-ADAPTER-LOCAL-PILOT-1.json`); runner `epyc-inference-research@f2efe8de4` (`32/32` pytest, `0` ruff).
- **Batched Hardware Execution (`1,240/1,240` rollouts, `0` errors):**
  - Window B1 (S2 CPU 48T `8e6fd5ea3` only): screened `90` disjoint MBPP candidates × `6` = `540` rollouts (`41` mixed-pass survivors -> `PROCEED`, top `30` selected) AND banked `150`-task `base` held-out arm (`79/150 = 52.67%` in `6.3 min`).
  - Window B2 (joint S1 MI210 `bf16` + S2 CPU 48T): `50` sync GRPO groups (`42` live LoRA `r=32` updates, `8` zero-var skips) completed in **`29.7 min`** (`39.75 s/step`: `rollout=31.49 s`, `train_mi210=3.38 s`, `swap_cpu=4.88 s`; `MI210 RELEASED` with `0` KFD PIDs immediately after Step 50).
  - Window B3 (S2 CPU 48T only, `6.3 min`): `150`-task `trained_lora` (`group_0048/adapter.gguf`) held-out arm = **`67/150` (`44.67%`)**; `CPU_48T RELEASED` (`0` PIDs).
- **Verdict (`NO_GO`):** **`delta = -8.00 pp`**, 95% bootstrap CI **`[-14.67, -1.33] pp`** (`both=59`, `base_only=20`, `lora_only=8`, `neither=63`; failed approved `>= +10.0 pp` & `CI_low >= +5.0 pp` go rule). Commonly-solved (`n=59`) tokens `106.4 -> 101.6` mean (`83 -> 75` med), tool calls `1.14 -> 1.14`. Qwen4 120-step projection (`HARNESS-ADAPTER-QWEN4-OWN-RL-EXPLORE-1`): `202.8 s/step` (`6.76 h / 0.28 d` at pilot episode length), gated off by pilot `NO_GO`.
- **Window 2 Partial (`HARNESS-QWEN4-SAMPLER-AB-1`):** `reasoning-off-probe` **`HTTP 200`** (`0.21 s`, zero Jinja error), `10/10` `--auto-tap` PASS; caught Wave 33 `4290d0064` `SIGBUS` after `253.2 MiB` prompt-cache eviction (`--no-mmap --cache-ram 0` clean 30+ min) and `np=8` (`34.7 tok/s`) wall-clock confound vs clean `np=4` (`60.6 tok/s`, `30,001` tok in `483 s < 600 s`); `MI210 RELEASED` (`0` KFD PIDs) 14 min early.

## Non-Inference Exhaustion Fan-Out — Wave 1
- **DONE (`[x]`):** `CH-RATIFY-COMMIT-HINT` (`epyc-root@52e19d87b`: `ratify_changed_paths` helper wired into 5 `ratify_*.sh` commit hints; `tests/test_ratify_commit_hint.py` `2/2` pytest PASS, `0` ruff, `bash -n` PASS).
- **DONE (`[x]`):** `EV-21` (`epyc-orchestrator@5221e215` wiring verified; `tests/unit/test_coder_escalation_pregate.py` at `epyc-orchestrator@c6aa85fc`; `28/28` pytest PASS across 3 suites, `0` ruff).
- **PARTIAL (`[ ]`):** `LOOP-58` (`epyc-root@a8c70c483`: rowflow2 non-empty `decision_rule` guard + tests, `38/38` pytest PASS / `0` ruff; stays `[ ]` pending ROWFLOW2-CUTOVER).
- **PARTIAL (`[ ]`):** `CM-COMPACT` Step 1 (`epyc-orchestrator@e9cef6fc`: compact C3 arm + audit + tests, `2/2` pytest PASS / `0` ruff; `116,212 -> 96,442` tokens = `-17.01%`; stays `[ ]` pending Step 2 inference booking).
- **PARTIAL (`[ ]`):** `WP-15` (`epyc-root@3fda611e9`: `scripts/analysis/wp15_replay.py` + tests, `11/11` pytest PASS / `0` ruff; `933` dispatch / `275` serving_call / `208` joined; stays unjudgeable pending WP-15.3 live windows).
- **PARTIAL (`[ ]`):** `MEM-DSWAP-BIAS-AUDIT-1` (`56/56` audit tests already green on HEAD; `memt.gguf` absent on host, external artifact blocker).

## Non-Inference Exhaustion Fan-Out — Wave 2 [no-belief: build/landing]
- **DONE (`[x]`):** `RM-3` (`epyc-orchestrator@d48dd695`, Pareto quality-vs-cost promotion rule + Wilson CIs, `4/4` pytest, `0` ruff); `CJ-24` (`epyc-root@58c73eca5`, `docs/protocols/cj24-mathsmith-formalizer-protocol.md`).
- **PARTIAL (`[ ]`, non-inference prep complete):** `M16-FLAGSRC-APPLY` (`epyc-root@b218ae322`, 9 entries / `HC-FLG-01..13`); `CT-19-INJPOLICY-RELOAD` (`epyc-orchestrator@aa61af5d`, `6/6` pytest, `0` ruff); `UFH14-B4j` (`epyc-root@ee1dada0a`, §3.9 `PFX-SEL-1` spec); `UFH14-LB1.1` (`epyc-root@9b28a4bc1`, `llama-v11-manifest.md` fold-ledger entry).

## Non-Inference Exhaustion Fan-Out — Wave 3 [no-belief: build/landing]
- **DONE (`[x]`):** `EV-23` (`epyc-orchestrator@ace42350`, 26/26 new + 895 regression pytest, 0 ruff).
- **PARTIAL (`[ ]`, non-inference prep landed):** `UFH14-B1d` (`epyc-orchestrator@1fae1dd0`, 230 PASS); `KVU-16i` (`epyc-orchestrator@7c85ff81`, 9/9 PASS); `YARN-AGG-1` (`epyc-root@8902435a7`); `TOKEN-AUDIT-7-CIRCUIT-BREAKER` (`epyc-root@f31073f3b`, 5/5 & 130/130 PASS).
- **VERIFIED ALREADY ACCOUNTED FOR (`[ ]` unchanged):** `REPL-EMB-R3` (`epyc-orchestrator@HEAD` `lightweight_gat.py:25` verified 28/28 PASS; stays `[ ]` pending EG2 training); `SPEC-STOP-EQ7-1` (`epyc-inference-research@0a637d31d` INCONCLUSIVE already recorded; stays `[ ]` per two-axiom rule); `EXL3-6c5a` (10-04 raw vectors gone + missing E model digest per `23689fecc`; stays `[ ]` unrecoverable without new quota).

## Operator Triage & Retirement Wave (12 Boxes Closed) [no-belief: operator-decision]

Operator-approved on 2026-12-07; all 12 boxes flipped `[ ]` → `[x]` in `handoffs/active/`:
1. `LOOP-71` — DONE: superseded remote branch `claude/vigilant-thompson-shpyh0` deleted in epyc-root and epyc-orchestrator. [no-belief: operator-decision]
2. `TOKEN-AUDIT-7-CIRCUIT-BREAKER` — DONE: per-row 3-failure parking and owner escalation (`MAX_FAILS=3`), epyc-root@f31073f3b. [no-belief: operator-decision]
3. `SPEC-STOP-EQ7-1` — CLOSED DROP: Eq. 7 adds no gain over fixed p_min=0.75 (9a05b4840, 0a637d31d). [no-belief: operator-decision]
4. `EXL3-6c5a` — CLOSED RETIRED-UNRECOVERABLE: raw vectors deleted, original E digest unrecorded; 27B EXL3 parked. [no-belief: operator-decision]
5. `MEM-DSWAP-BIAS-AUDIT-1` — DONE/CLOSED: dswap/dzero audit landed, 56/56 PASS on HEAD; memt.gguf leg retired. [no-belief: operator-decision]
6. `AMS-TCAP-1` — CLOSED RETIRED: ThinkingCap-Qwen3.8-Flash-Next (95.5 GB) superseded by Qwen4; not downloaded. [no-belief: operator-decision]
7. `AMSB-C390-1` — CLOSED RETIRED: Qwen3.8-27B-Coder390 (~29 GB) superseded by Qwen4; not downloaded. [no-belief: operator-decision]
8. `INK2-INKBLOT-ART` — CLOSED PARKED/RETIRED: Inkblot-2-mini download declined. [no-belief: operator-decision]
9. `HARNESS-ADAPTER-MERGE-EVAL-1` — CLOSED PARKED/RETIRED: local GRPO pilot NO_GO (-8.00 pp); super-adapter download declined. [no-belief: operator-decision]
10. `YARN-AGG-1` — CLOSED PARKED/RETIRED: spec at epyc-root@8902435a7; 12 GB oolong-synth download declined. [no-belief: operator-decision]
11. `TD-23.D1` — CLOSED PARKED/RETIRED: d1-2B download and CH-36 /v1/systemone fold declined. [no-belief: operator-decision]
12. `KVU-1a` — CLOSED DEFERRED/RETIRED: opencode limit patch retired in favor of v11 /v1/models context_length. [no-belief: operator-decision]
- **DONE (`[x]`):** `EV-26` (`epyc-orchestrator@567446d9`, default-OFF `_extract_with_paddleocr` VL backend + 22 unit tests, `83 passed`, `0` new ruff; verified on-disk `PaddleOCR-VL-1.6-GGUF`).
- **PR OPEN (`[ ]`):** `RC-6a` (`https://github.com/pestopoppa/epyc-root/pull/12`, `pr/rc6a-measurement-prev1-20261207@1e58ae9f4`, awaiting operator merge & §2 ratification).
- **PARTIAL (`[ ]`, code landed):** `KVU-24` (`epyc-orchestrator@90c08e04`, model-keyed capability cards + opt-in `stack_numa.py` resolver, `94 passed`, `0` ruff).
- **PARTIAL (`[ ]`, code landed):** `KVU-11c` (`epyc-orchestrator@4a5db554`, opt-in `ORCHESTRATOR_TTS_NATIVE_THREADS=1` dropping `SHIM_NPROCS`, `14` new + `68` related PASS, `0` ruff; paired with S2's `qwentts@aca703283` HIP build).

## Sequential Download & Prep Completions + Qwen4 Remediations [no-belief: build/landing]
- **DONE (`[x]`):** `CJ-2a` (`livecodebench/code_generation_lite` `test5.jsonl` 167 rows + `test6.jsonl` 175 rows = 692 MB in `/mnt/raid0/llm/datasets/livecodebench_v5_v6/`; materialized `questions_livecodebench_v6_v5_hard_n53.json` `53/53` PASS, `391` stdin cases).
- **DONE (`[x]`):** `DATAFILTER-8B-PREP` (`JoyYizhu/DataFilter` -> `DataFilter-8B-Q8_0.gguf` `0e4e37eb...` & `DataFilter-8B-Q4_K_M.gguf` `9855c43d...`, both `[CLEAN]` `gguf_security_gate.py`, HF special-token round-trip PASS, 3/3 IB2 fixture D-1/D-2 dry-run PASS; unblocks `DATAFILTER-8B-SMOKE`).
- **LANDED (`epyc-orchestrator@ad09e17c`):** Qwen4 `np4`/`np8` capability card quirks, opt-in `derive_decode_timeout_s`, and opt-in `apply_reasoning_budget_payload` (`reasoning_budget_tokens`), `78 passed`, `0` ruff.

## MI210 Window 3 Completion — `HARNESS-QWEN4-SAMPLER-AB-1` (`[x]`) & `HARNESS-QWEN4-PHASE-SAMPLER-ARM-1` MI210 Leg (`DROP`) [no-belief: eval-gate]
- **Receipts:** `epyc-inference-research@f431f4287` (`HARNESS-QWEN4-SAMPLER-AB-1.json`, `HARNESS-QWEN4-PHASE-SAMPLER-ARM-1-MI210.json`); unified S1 MI210 binary `c1db8492b`, `-np 4 --no-mmap --cache-ram 0 -c 131072`, `4,254` calibrated calls + `56` archived monolith rows, `0` crashes, `MI210 RELEASED` verified `0` KFD PIDs.
- **`HARNESS-QWEN4-SAMPLER-AB-1` (`[x]` DONE — `KEEP OFFICIAL DEFAULT`):** `10/10` tap match; `reasoning-off` `HTTP 200` (`0.178 s`); calibrated 48-task screen `0/384` hangs; Stage-2 (`198×3`, `min_p=0.1` arms futility-dropped @ `n=100`): `t1.0_p0.0` **`93.43%`** (`0.0%` hangs) vs `t0.6_p0.0` `92.42%` (`-1.01 pp`) vs `t0.2_p0.0` `92.42%` (`-1.01 pp`, `0.51%` hangs `3/594`).
- **`HARNESS-QWEN4-PHASE-SAMPLER-ARM-1` (MI210 leg `DROP`, awaiting S2 CPU leg):** `phase_t0.90_a0.60` `91.92%` (`-0.51`/`-1.52 pp` → `DROP`), `phase_t0.93_a0.60` `94.95%` (`+2.53`/`+1.52 pp`, `< +3.0 pp` gate without loop reduction → `DROP`); `1,284` calls with live `timings.phase_sampler` telemetry verified.
- **Bugfix (`epyc-orchestrator@88abcee9`):** fixed S2's double-BOS catch (`"add_bos": False` on `<|begin_of_text|>`-prefixed `/completion` prompts in `src/security/datafilter_sanitizer.py`, `16 passed`, `0` ruff).

## Final Session Summary & Handoff State (2026-12-07T22:06Z) [no-belief: session-wrapup]
- **Session Role:** S3 Orchestration / Harnessing / SSOT (`antigravity-s3-orch`, conv `b705f07d-7d64-4358-809a-dfb41cfbd4f4`).
- **Boxes Closed `[x]` (39 total across Dec 6, Dec 7, Waves 0–4, Operator Triage, Sequential Downloads & MI210 Window 3):**
  - **Dec 6 Queue (8 `[x]`):** `AMD-AI-LAB-TRACE-RECEIPTS-1`, `AMD-AI-LAB-EXPORTER-LEVER-DRIFT-1`, `AMD-AI-LAB-CHAIN-TIMELINE-1`, `HARNESS-ADAPTER-ADOPT-ARTIFACT-AUDIT-1`, `EV-TTC-ADOPTION-RECEIPT-1`, `EXL3-SAGE-KHIST-FIXTURE-1`, `HARNESS-ADAPTER-PILOT-PREFLIGHT-1` (`GO`), `HARNESS-ADAPTER-LOCAL-PILOT-1` (`NO_GO`, `-8.00 pp`, `1,240/1,240` rollouts, `EIR@77d393b54`), plus `HARNESS-QWEN4-SAMPLER-AB-1` (`KEEP OFFICIAL DEFAULT` `t=1.0, top_p=0.95, top_k=20, min_p=0.0`, `93.43%`, `0.0%` hangs, `4,254` calibrated calls, `EIR@f431f4287`).
  - **Dec 7 Queue (7/7 `[x]`):** `AKX-INTRAKERNEL-WAVE64-PROBE-1`, `AKX-WAVE64-STATIC-AND-DISPATCH-GATE-1`, `AK-OFFLINE-BACKUP-PROMOTION-CENSUS-1` (`DROP`), `SPEC-COREDRAFT-NP48-OFFLINE-SCREEN-1` (`DROP`), `EVL-JUDGE-ELISION-AND-BEHAVIOR-GATE-1`, `CTX-INSTRUCTION-STATIC-AND-ABLATION-AUDIT-1`, `HARNESS-PHASE-SAMPLER-SEAM-1` (`epyc-orchestrator@19d08a5e` + `57846b59`).
  - **Hub Waves 0–4 + Downloads (12 `[x]`):** `PIPE-EVE-RAM-MARGIN`, `TASK-LINT-LANE-ROOT-1`, `ROWLINT-DECLARED-THREADS-IGNORED`, `INTAKE-DEC6-ANCHOR-REFETCH-1` (`602 -> 0` missing raw anchors), `CH-RATIFY-COMMIT-HINT`, `EV-21`, `RM-3`, `CJ-24`, `EV-23` (`epyc-orchestrator@ace42350`), `EV-26` (`epyc-orchestrator@567446d9`), `CJ-2a` (`livecodebench/code_generation_lite` v5/v6 + materialized `n=53` hard slice), `DATAFILTER-8B-PREP` (`JoyYizhu/DataFilter` `Q8_0`/`Q4_K_M` GGUFs `[CLEAN]` -> unblocked S2's `DATAFILTER-8B-SMOKE`, closed `[x]`).
  - **Operator-Approved Triage / Retirement Closures (12 `[x]`):** `LOOP-71` (deleted remote `claude/vigilant-thompson-shpyh0` in both repos), `TOKEN-AUDIT-7-CIRCUIT-BREAKER`, `SPEC-STOP-EQ7-1` (`DROP`), `EXL3-6c5a` (`RETIRED-UNRECOVERABLE`), `MEM-DSWAP-BIAS-AUDIT-1` (`DONE / CLOSED`), `AMS-TCAP-1` (`RETIRED`, avoided 95.5 GB download), `AMSB-C390-1` (`RETIRED`, avoided ~29 GB download), `INK2-INKBLOT-ART` (`PARKED/RETIRED`), `HARNESS-ADAPTER-MERGE-EVAL-1` (`PARKED/RETIRED`), `YARN-AGG-1` (`PARKED/RETIRED`, spec filed `8902435a7`, avoided 12 GB download), `TD-23.D1` (`PARKED/RETIRED`), `KVU-1a` (`DEFERRED/RETIRED`).
- **Additional Landed Code / Specs / PRs (Boxes Kept `[ ]` at Hard Gate):**
  - `epyc-orchestrator` (`15` commits through `88abcee9`): `KVU-5` (`a0df461f`), `CM-COMPACT` Step-1 (`e9cef6fc`, `-17.01%`), `CT-19-INJPOLICY-RELOAD` (`aa61af5d`), `UFH14-B1d` (`1fae1dd0`), `KVU-16i` (`7c85ff81`), `KVU-24` (`90c08e04`, model-keyed capability cards), `KVU-11c` (`4a5db554`, opt-in `--threads` dropping `SHIM_NPROCS`), Qwen4 operational remediations (`ad09e17c`: `np4`/`np8` capability card quirks, `derive_decode_timeout_s`, opt-in `reasoning_budget_tokens`), and DataFilter double-BOS fix (`88abcee9`).
  - `epyc-root` & `epyc-inference-research`: `HSF-3` Step-0 (`EIR@c21c94252`), `HSF-4` (`EIR@b1c247bfd`), `LOOP-58` (`a8c70c483`), `WP-15` (`3fda611e9`), `M16-FLAGSRC-APPLY` (`b218ae322`), `UFH14-B4j` (`ee1dada0a`), `UFH14-LB1.1` (`9b28a4bc1`), `HARNESS-QWEN4-PHASE-SAMPLER-ARM-1` MI210 GPU leg (`DROP`, `EIR@f431f4287`, awaiting S2 `2×24T` CPU leg).
  - **Operator PR Open:** `RC-6a` PR #12 (`https://github.com/pestopoppa/epyc-root/pull/12`, `pr/rc6a-measurement-prev1-20261207@1e58ae9f4`) staging `P-REV-1` + Cohen's κ / abstention estimand in `MEASUREMENT.md`.
- **Peer Coordination Outcomes:** Jointly unblocked S2's `PFXC-SAVE-2` (`[x]`, promoted onto `champion/llama-cpp@184b8c93f`), `KVU-11c` HIP build prereq, and `DATAFILTER-8B-SMOKE` (`[x]`); released MI210 to S1 with `0` KFD PIDs enabling `champion/llama-cpp` promotion `d3154ebb5 -> 184b8c93f`.
- **Clean Exit State:** `0` background tasks, `0` `wt-s3-*` temp worktrees, `0` held GPU/CPU processes, `591 GiB` free on `/mnt/raid0`, `:8100` synced and `index_state.py --check` `0 problem(s)`.
- **Next-Session Follow-Ups:** (1) Operator merge + §2 `✅` ratification of `RC-6a` PR #12; (2) S2 closure of `HARNESS-QWEN4-PHASE-SAMPLER-ARM-1` once its `2×24T` CPU leg completes; (3) Bundle `UFH14-B1d`, `UFH14-B4j`/`KVU-16f`, `KVU-24` live caller migration, `KVU-11c` speech v2, `EV-26` PaddleOCR-VL table path, and Qwen4 `reasoning_budget_tokens` into the single post-v11 + Qwen4 stack-change package.

## RC-6a closed + post-v11 stack-change bundle filed [no-belief: build/landing]
- `RC-6a` PR #12 merged (`8fb19af91`); box `[x]`.
- Filed `docs/design/stack-change-post-v11-qwen4-bundle-20261207.md`. Not ready to enable: B decode, D and G are unwired; F is whole-document, not table-region; B prefill window gate and C live state are open (doc §0).
