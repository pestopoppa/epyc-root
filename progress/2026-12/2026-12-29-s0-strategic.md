# 2026-12-29 S0 strategic — operator decisions (20:34Z)
- YARN-E2 [x] RETIRED/CLOSED: use :8070 Qwen4-35B-A3B native 1M (9/9 NIAH), no YaRN swap of :8083.
- DHM-4 [x] RETIRED/CLOSED: pre-v14 Oct-2026 traces stale vs v14.2.2+.
- HS-STAGE-C [x] CLOSED: lift dry-run = 0 edits (no apply); lint compliance scoped to new/active boxes, 45% legacy target unreachable (cap 29.04%/24.95%). No task_lint code change.

## 21:11Z operator-approved frontier architecture boxes (S0)
- Filed RTG-PROPENSITY-IPS-OPE-1, RTG-DET-VERIFIER-FIRST-CASCADE-1, TD-33-KVPCSPL2-LIVE-ROUTING-1 in routing-program.md (all [non-inference], owner S3).
- Filed INF-THIN-HOTPROXY-WAL-TELEMETRY-1 in engineering-hygiene-backlog.md; design doc docs/design/thin-hotproxy-wal-telemetry-20261229.md.
- No live changes; all flags default-off.

### 21:18Z — Frontier Architecture Sweep (3/4 Closed + Phase 1 WAL Sink Landed) & v14.2.3 MI210 Verification
- **`RTG-PROPENSITY-IPS-OPE-1` [x] CLOSED:** `epyc-orchestrator@d439c6f17` (boundary propensity sampler/logger behind default-off `ORCHESTRATOR_FEATURE_ROUTING_PROPENSITY_LOG=0` + `scripts/routing/eval_routing_ope.py` IPS/SnIPS/DR CLI with 95% bootstrap CIs; 4/4 pytest incl. 20k synthetic recovery, ruff clean, `check_runtime_wiring 4/4 PASS`).
- **`RTG-DET-VERIFIER-FIRST-CASCADE-1` [x] CLOSED:** `epyc-orchestrator@7214de72e` (`src/verification/deterministic_cascade.py` + `src/features.py` default-off `ORCHESTRATOR_FEATURE_DET_VERIFIER_CASCADE=0`; 82/82 pytest [34 cascade + 48 features], 9 us median latency across 1,000 calls, ruff clean, `check_runtime_wiring 4/4 PASS`).
- **`TD-33-KVPCSPL2-LIVE-ROUTING-1` (S3):** `epyc-orchestrator@e41aac9a9` (22/22 pytest, fail-open <=25ms TTL-cached `/slots` telemetry for `:8070/:8083/:8074`, `check_runtime_wiring 4/4 PASS`; S3 closing box).
- **`INF-THIN-HOTPROXY-WAL-TELEMETRY-1` Phase 1 DONE:** Audited spec `docs/design/thin-hotproxy-wal-telemetry-20261229.md` (`epyc-root@eac81dc54`) + non-blocking SQLite WAL sink `src/telemetry/wal_sink.py` (`epyc-orchestrator@53ab85f0e`, 6/6 pytest, 1.6 us p99 `emit()`, `check_runtime_wiring 4/4 PASS`). Box stays open for Phase 2 thin Rust/Go hot-proxy go/no-go.
- **Path B `gpu-20261229-380a549f0-v14.2.3` MI210 Verification (S1):** Confirmed S2 `branch_local` Pass-1 frozen-core fix live on MI210 (`C_dp = 0.00135`, `roundtrip_diff = 0.00000000`, `GGML_HIP_MMQ_MAX_N=512` default). Awaiting S4 `MOBIUS-1 Flash DM-LoRA v6` export (imminent) -> S2 GGUF -> S1 2,354-prompt gate -> single `chattr` flip -> AutoPilot relaunch.

### 21:30Z — Second-Opinion Audit, Leakage Fix, Assay 6-Stage Ladder & 8-Source Research Intake
- **`DM-CAPTURE-LEAKAGE-FIX-1` [x] CLOSED (`epyc-orchestrator@fd52dbad8`):** Confirmed code-level latent leakage at `capture_dm_lora_v6_counterfactuals.py:645`, verified `0/75` newly captured rows in `dm_lora_v6_train.tar.gz` affected (S4 `MOBIUS-1 Flash DM-LoRA v6` run clean!), patched `executing_specialist` to decouple input feature from `oracle`/`route`, added invariance regression test (`18/18` pytest, `ruff` clean, `check_runtime_wiring 4/4 PASS`).
- **`KRN-ASSAY-6STAGE-PROMOTION-LADDER-1` [x] CLOSED:** Landed `docs/policy/kernel-promotion-ladder.md` + S0-hardened `scripts/champion/assay_promotion_gate.py` (fixed missing `parity_pass`, `NaN`/`Inf` comparison bypasses, `bool` spoofing, mode check) + `tests/test_assay_promotion_gate.py` (`10/10` pytest, `ruff` clean).
- **Filed & Dispatched:** `RTG-DECOUPLED-UTILITY-SCORER-1` dispatched to S3 (`20-23`, ACK'd & running); `DM-REPLAY-GAP-BRANCHING-EVAL-1` and `EVAL-FACTORIAL-INTERACTION-STUDY-1` filed in `handoffs/active/`; full 8-source research intake (`INFRAMIND 2606.11440`, `BOute 2602.10729`, `Dyserve 2607.02942`, `Assay 2612.31832`, `The Replay Gap 2608.08239`, `Rayline ARC-1.0`, `Cascade Routing 2410.10347`, `Cognify 2502.08056` + cross-check `intake-1797` `HW-Router`) dispatched to `S5: Research`.

### 23:11Z — 10/10 Stage-4 Pure-CPU Architecture-Review Pre-AutoPilot Sweep CLOSED (11 min total)
- Landed all 10 pure-CPU `[non-inference]` Stage-4 boxes from `intake-20261229-arch-review` (`epyc-root@661412ac2`) in two strictly disjoint parallel waves (Wave A 8-way + Wave B 2-way, `0` GPU, `0.00 CU` Colab, `0` merge conflicts):
  1. `[x] AKX-ASSAY-INDEPENDENT-AUDIT-AND-REVALIDATE-1` (`epyc-root@88221cf6e`, `15/15` pytest)
  2. `[x] AP-BOUTE-COGNIFY-SEARCH-EFFICIENCY-1` (`EO@7103a7d2f`, `6/6` pytest, `4/4` wiring)
  3. `[x] RTG-SHERLOCK-VULNERABILITY-AND-SPEC-VERIFY-1` (`EO@c6c79254c`, `7/7` pytest, `4/4` wiring)
  4. `[x] RTG-CASCADE-GAMMA-MIX-AND-LAMBDA-STOP-1` (`EO@393524ebd`, `8/8` pytest, `4/4` wiring)
  5. `[x] EV-TRAJECTORY-REPLAY-VALIDITY-1` (`EO@252fff956`, `36/36` pytest, `4/4` wiring)
  6. `[x] RTG-TRAJECTORY-OPE-AND-BRANCH-SCHEMA-1` (`EO@0a3de0a7f`, `11/11` pytest, `4/4` wiring)
  7. `[x] RTG-INFRAMIND-DYSERVE-REGIME-GUARDS-1` (S3: `EO@6b2737c02`, `57/57` pytest, `4/4` wiring)
  8. `[x] RTG-KAIROS-PRIORITY-AND-TIMESLOT-KV-1` (`EO@e7628ee19`, `57/57` pytest, `4/4` wiring)
  9. `[x] RTG-ARAGOG-ABLATION-AND-ACCURACY-SET-1` (`EO@ee32e8e65`, `53/53` pytest, `4/4` wiring)
  10. `[x] ARC-4LEG-CONTRACT-AND-SHADOW-CONSUMER-1` (S3: `EO@07c58ac84`, `98/98` pytest, `4/4` wiring)
- Pre-AutoPilot code queue is 100% clear; awaiting ONLY S4 `MOBIUS-1 Flash DM-LoRA v6.1` finish -> S1 ~4-min `BF16 -c 4096` gate -> S1 `v14.2.3` fleet bring-up -> S3 `:8000` `NI=0` reload + `epyc-web` scoreboard refresh -> AutoPilot `T2 -> T3 -> T4` unpause!

### 23:28Z — `[x] INF-ROLE-TIER-LATENCY-DB-1` CLOSED (`EO@9dfe0b814`, `EIR@38baf4bfb`)
- Merged S1 live `v14.2.3` MI210 sweep (`12` cells, `120` requests) + S2 live `v14.2.2` `:8074` CPU sweep (`3` cells) into `orchestration/v1423_role_tier_latency_db.json`.
- Real held-out `c=2` P95 MAE dropped **`1981.5 -> 1069.6 ms` (`-46.0%`)**; across all 15 live contention cells MAE dropped **`4911.7 -> 1138.6 ms` (`-76.8%`, `4.31x`)**; `65/65` pytest, `4/4` wiring.
