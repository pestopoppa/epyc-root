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
