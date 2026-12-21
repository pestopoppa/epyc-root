# 2026-12-21 research intake — `intake-20261221-dec21`

Landed 43 new entries `intake-4389`..`intake-4431` plus an in-place re-encounter update to `intake-4304` (MITNC-1.0 vs README MIT reconciliation, PR #8 cross-reference, live :8198 GPU `--lora` note).
Plan: `research/deep-dives/intake-20261221-dec21/stage3-plan.md`.

- **Quality:** `stage2-quality/v1` PASS exit=0, 0 findings, 0 waivers across 44 entries. SC76 audit: 344 claim groups, 0 `not_entailed` after 14 overrides.
- **New tasks (P1..P3):** `SPEC-ZE-TREE-PROTO-1`, `SPEC-TRIDENT-FREE-RUNNING-GATES-1`, `QSA-GLOBAL-LRU-WARMUP-REPLAY-1`.
- **Fold (no new box):** F1 Lanyon forensic audit (0 IEEE-754/Flocq proofs, 394 literal x0.0, 4 unproved bugs) into `autokernel-loop.md` as a correctness-authority governance rule.
- **Monitors:** M1 MZE relaxed speculative decoding (+12.1% tokens); M2 MFlashKV trained lookahead / FP4 Softmax Pool; M3 PTE-tuning cached GateViews (CPU BF16 only); M4 Laminar PMA pooling + pass^k reporting.
- **Declines:** Lazarus CRC cryptanalysis, Laminar biology weights (CC BY-NC 4.0), TRIDENT zero-writeback refiner.
- **Colab:** 0.0 G4-h added; 2,235.76 CU preserved.
- **Operator-approved follow-up `[non-inference]` tasks (2026-12-21):** `AK-ADVERSARIAL-BOUNDARY-ORACLE-1` (Lanyon F1 boundary fixtures) and `EVAL-PASS-POW-K-REPORTING-1` (Stanford `d44` unbiased `pass^k` repeatability in `eval_tower_summary_validator.py`).

### Batch A/B Wave 1 Audits & Closures — 2026-12-21T16:37Z
- **Receipts (`epyc-inference-research@25c72db30`, `13/13` targeted pytest PASS):** Filed `data/2026-12-21/{KVU-15B-CACHE-CREDIT-MISS-AUDIT-20261221,KVU-16A-V13-RECONCILIATION-AUDIT-20261221,MOE-CACHE-STRATA-HEAT-REPLAY-1-Q38FN-AUDIT}.{json,md}`.
- **Closed `[x]` (2 boxes):**
  - `KVU-16a` (`kv-cache-program.md`): **CLOSED SUPERSEDED** — live `:8083` (`PID 1577347`) serves `Qwen3.8-Flash-Next-EXL3-3.05bpw + DFlash2 Q8_0`; zero live servers run retired v10 `Qwen3.8-27B-Q8_0` (`EIR@25c72db30`).
  - `UFH14-LB1.1` (`harness-program.md`): **CLOSED DONE** — verified `62d712ed2` (`0daa3ca8d` cherry-pick, `common/sampling.cpp:351-358`) is an ancestor of promoted `v13.1@b50185a54` and `452887155` (`<initializer_list>`) is present at `tests/test-gdn-state-guard.cpp:13`.
- **Updated progress / stale notes (3 boxes):** `KVU-15b` (`:8083` at `130/200` credited calls, `80.0%` misses in both windows; `:8070` `fp_history` disabled by Wave AU), `MOE-CACHE-STRATA-HEAT-REPLAY-1` (exhaustive search confirmed 27 raw `INF-72-RT1` Q38FN shards absent on disk; DS41F `STOP_DS41F` `0/36`), and `CS-7` (cleared stale pre-arrival block; both `gfx90a` MI210s live in `/sys/class/kfd`, pending NUMA/PCIe/H2D receipt).
- **Batch B strict zero-speculative-closure audit summary:** Audited `100` open boxes (`41` `speech-and-multimodal.md`, `26` `amd-upstream-contribution.md`, `33` `harness-program.md` `UFH14-*`/pre-Dec): `1` verified closure (`UFH14-LB1.1`), `1` stale blocker note fixed (`CS-7`), remaining boxes genuinely open/blocked or requiring fresh evidence.

### Batch A Wave 2 Offline `llama.cpp` Closures — 2026-12-21T16:41Z
- **`V14-LEVER-REGISTRY-AND-SPRAWL-GATE-1`** (`kernel-champion-and-promotion.md`): **CLOSED `[x]`** — committed on isolated `llama.cpp` branch `experimental/v14-lever-registry-sprawl-20261221@aa4f5884e` (atop `f5fc9294f`/`b50185a54`, frozen `v13.1@b50185a54` untouched), ledger & patch pushed to `epyc-inference-research@a6f277c91`. Registered `307` post-`7c367be77` levers (`339` total), `lint_lever_sprawl.py` `330 -> 0` violations (`rc=0`), `test-lever-registry` & `test-canonical-matcher` PASS, `check_hip_kernel_resources.py` `57/57` matched / `0` new spills (byte-identical `gfx90a` objects).
- **`TD-SERVER-PRETEMP-GRAMMAR-PROBS-1`** (`routing-program.md`): **CLOSED `[x]`** — committed on isolated `llama.cpp` branch `experimental/td-pretemp-grammar-probs-20261221@edbba6a76` (atop `b50185a54`, frozen `v13.1@b50185a54` untouched), patch & receipt pushed to `epyc-inference-research@5641ea81d`. `test-td-pretemp-grammar-probs` PASS (`134` configs, `396/396` byte-identical greedy checks, `< 1e-5` `T=1` grammar-masked softmax parity), `test-sampling` PASS, `llama-server` CPU target compiled cleanly.

### Batch A Wave 3 Churn Closure & Boundary Wrap-Up — 2026-12-21T16:43Z
- **`HITL-R12-LANE-CONFLICT`** (`churn-pipeline.md`): **CLOSED `[x]`** — added opt-in `ROWFLOW_LANE_CONFLICT_REQUEUE` (default off `'0'`), pure `lane_conflict(running, waiter)`, `_running_from_grants(grants, allrows)`, `LANE-CONFLICT` logging, champion correctness gate exemption (`correctness` / `block-correctness` / `champion_correctness_gate`), and 4 new unit tests (`test_rowflow_rank_inversion.py`); `41/41` targeted Python 3.12 pytest PASS, `0` new ruff findings.
- **`JEV-3`** (`churn-pipeline.md`): re-verified `0` remaining module-level `_UNIT_RE`/`ADV_RX`/`OWN_TASK_RX` regexes in `publish_row.py`/`handoff_sessions.py` and `21/21` `test_churn_typed_classify.py` PASS; stays `[ ]` OPEN solely for live served-worker replay over saved `FAIL-*.json` fixtures (`0` files under `compute-flags/dryrun`).
- **Session Batch A + B Total:** `5` boxes closed `[x]` (`KVU-16a` SUPERSEDED, `UFH14-LB1.1` DONE, `V14-LEVER-REGISTRY-AND-SPRAWL-GATE-1` DONE, `TD-SERVER-PRETEMP-GRAMMAR-PROBS-1` DONE, `HITL-R12-LANE-CONFLICT` DONE), `1` new Colab Wave-4 task filed & dispatched to `S4-Colab` (`COLAB-QSA-SOFTMAX-POOL-INDEXER-1` @ `d46c0c76b`), `100` Batch B open boxes strictly audited (`0` speculative closures; `CS-7` stale pre-arrival block updated), `3` `epyc-inference-research` receipt commits (`25c72db30`, `a6f277c91`, `5641ea81d`), `0` lingering worktrees, `:8100` hub refreshed.
