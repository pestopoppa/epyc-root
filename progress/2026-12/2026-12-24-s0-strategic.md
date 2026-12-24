# 2026-12-24 — S0 Strategic Coordinator

## KS-G4, KS-G5 & KS-G7 wrap-up (EIR@fd4d6f47b, EIR@bb3db6e81)

- **KS-G7 (KERN-V14-HIP-FP8-LDEXPF-AB-1) → `[x]` (`EIR@bb3db6e81`, `llama.cpp@9dd6e3db3`):** Ported PR `#33149` CDNA UE4M3 `v_ldexp_f32` into `common.cuh:894` (`0/256` bit mismatches, `8,503`-kernel diff `0` changes/`0` spills); inside WPR `vec_dot_nvfp4_q8_1_cdna2_half/_half_g4`, `v_ldexp_f32` saves 1–4 VGPRs at `0` occ gain (already max `Occ=8`) but regresses MI210 `n=1` decode by **`-7.50%`** (`36.15 -> 38.86 us`, `116/116` NVFP4 TBO PASS both arms). Verdict: keep `common.cuh` port + **keep WPR `cdna2_fast`**; archived `#33359` in `data/2026-12-24/gh_issue_33359*.json`.
- **KS-G5 (HIP-CDNA2-MMQ-STREAMK-AND-IQ4NL-1) → `[x]`, both arms DROP for default promotion (levers stay default-OFF):** `test-backend-ops` 0 failures (`1087/1087` + `16/16`); Arm 1 `GGML_HIP_MMQ_CDNA_NO_STREAMK` Qwen4 pp512 `+0.14%`, d4096 pp `+0.66%` (<`+3%` gate); Arm 2 `GGML_HIP_MMQ_IQ4_NL` IQ4_NL MUL_MAT n=512 `+6.71%`, n=4 `-6.09%`, flat on Qwen4-Q4_K_M. Data: `data/2026-12-24/HIP-CDNA2-MMQ-STREAMK-AND-IQ4NL-1.json`.
- **KS-G4 (SPEC-NS-ROLLBACK-AND-PADBLOCK-DET-1) → stays `[ ]` OPEN:** MI210 Qwen4-35B-A3B `--ns-selftest` OK; `rollback_seq_rm_np4` exact (diff=0); `--mutate-skip-snapshot` negative control caught (diff=0.409); `test-recurrent-state-rollback` `160/160` W=1..8. Fork/partial-restore GDN diff=1.22 attributed to hardcoded `cp.kv_unified=true` on Qwen4 QSA. Open only for `:8070`/`:8074` c_W headroom receipt after production restore. Data: `data/2026-12-24/SPEC-NS-ROLLBACK-AND-PADBLOCK-DET-1-MI210.json`.

- **T1907 (`numeric_trial`, `think_harder`, Tier 2, `505q`, `epyc-orchestrator@413dc437f` + `DM-LoRA v2`) — TIES ALL-TIME T2 CHAMPION (`335/505 = 66.34%`, `AUROC=0.9284`, `ECE=0.0603`):**
  - `q=2.0000`, `rel=0.9900` (`5/500` err), `wall=153.57m`, `task_rate=195.36 q/h`, `goodput=130.24 qph`, `agg_speed=51.49 t/s`, `tok/solved=1463`, `dm_cov=79.8%`.
  - Paired `505/505`: ties all-time T2 raw champion `T1880` (`335/505`, `+28/-28`), beats `T1896` (`+2`), `T1889` (`+4`), and confounded `T1904` (`+11`).
  - Routes: `frontdoor 213/271 (78.6%, 2.3k s)`, `coder_escalation 48/105 (45.7%, 4.5k s)`, `architect_general 71/122 (58.2%, 27.4k s = 80% of T2 wall)`, `proactive_delegation 1/1 (3/3 cumulative on Wave DJ)`, `worker_fast 1/1 (2/2 cumulative on Wave DG)`.
- **Wave DK (`epyc-orchestrator@5ae7e0763`, Unified Routing Effort Controller) LIVE on `T1908+`:**
  - Cleanly reloaded at `T1907 -> T1908` (`API_PID=1108577`, `SUP_PID=1109135`, `ORCHESTRATOR_ROUTING_EFFORT=quality` + all 6 `ORCHESTRATOR_DM_*` v2 vars + all 6 `worker_fast` flags `True` + `450s` locks + `MIN_GAP_TRIALS=6`).
  - Next: clean `T1909` (`T4:dev` at `quality`, testing Wave DJ compaction anchors + 1-subtask unwrap on `DM-LoRA v2`), followed by hot `POST /config` `balanced`/`fast` Pareto-mapping sweeps.
- **T1909 (`T1` frontier `q=2.040`, `rel=1.000`, `HV=334.66 +6.66`) & Wave DK.2 (`epyc-orchestrator@214fb1a38`, `52/52` pytest PASS, `ruff` 0):**
  - `T1909` (`chat.summarization_threshold_tokens=13112`, Wave DK `5ae7e0763` + `DM-LoRA v2`): hit `T1` frontier (`q=2.040`, `rel=1.000`, `wall=11.89m`, `ECE=0.0762`, `tok/solved=930`, `HV=334.6624`), launching `T1910` (`505q` T2).
  - Landed **Wave DK.2 (`214fb1a38`)**: wired `"routing_effort"` into `scripts/autopilot/actions.py` (authenticated hot `POST /config` + `finally:` reset), `scripts/autopilot/autopilot.py` (`AUTOPILOT_DEEP_EVAL_ROUTING_EFFORT` stamping + planner guidance), and `src/autopilot_core/action_identity.py` (distinct served-config identity per effort level so `fast`/`balanced`/`quality`/`max` plot as separate frontier points on `:8100/autopilot`). Coordinated with S3 for `T1910 -> T1911` pickup + clean `T4:dev` (`quality`) probe (`MIN_TRIALS_PER_TIER=4`).
- **T1910 (`505q` T2) & T1912 (`T1` frontier, `HV +18.63 -> 353.2932`) on Wave DK.2 (`epyc-orchestrator@214fb1a38` + `DM-LoRA v2`):**
  - `T1910` (`505q` T2, `chat.summarization_threshold_tokens=13112`): `328/505 = 64.95%` (`q=1.9735`, `rel=0.9820`, `wall=142.63m`, `210.34 q/h`, `AUROC=0.9139`, `ECE=0.0749`, `architect_general 70/122`, `proactive_delegation 2/2 = 5/5 (100%)` on Wave DJ, `worker_fast 1/1 = 3/3 (100%)` on Wave DG) -> `dominated`, rolled back in `T1911`.
  - Wave DK.2 (`214fb1a38`) live at `T1910 -> T1911` (`SUP` `MIN_TRIALS_PER_TIER=4, MIN_GAP_TRIALS=1`); **`T1912` (`escalation: max_retries=2, max_escalations=5`)** hit `T1` frontier (`q=1.920`, `rel=1.000`, `347.5 q/h`, `tok/solved=1033`, `dm_cov=81.5%`, **`HV=353.2932`, `+18.63`**) and launched **`T1913` (`505q` T2)** (`API_PID=1486898`, `214fb1a38`, `ORCHESTRATOR_ROUTING_EFFORT=quality`, all 6 `DM_*` v2 vars & 6 `worker_fast` flags verified). Coordinated with S3: let `T1913` finish untouched -> clean journaled `T4:dev` (`quality`) -> official journaled `AUTOPILOT_DEEP_EVAL_ROUTING_EFFORT=balanced` / `fast` Pareto sweeps.
- **T1913 (`505q` T2) & Wave DK.3 (`epyc-orchestrator@c7e062aff`, `29/29` pytest PASS, `ruff` 0) — Operator Probe Queue Unblocks Full Pareto Sweep:**
  - `T1913` (`505q` T2, `escalation`): `327/505 = 64.75%` (`q=1.9515`, `rel=0.9900`, `wall=135.81m`, `AUROC=0.9155`, `ECE=0.0618`, `proactive_delegation 6/6 (100%)` on Wave DJ, `worker_fast 4/4 (100%)` on Wave DG) -> `dominated`, rolled back in `T1914`.
  - Root-caused `T4:dev` starvation: `codex_critic` rejecting `deep_eval` under W8 pressure triggered `critic_reject_numeric_fallback`, which suppressed `higher_tier_probe_guard`.
  - Landed **Wave DK.3 (`c7e062aff`)**: strictly `deep_eval`-only atomic `src/autopilot_core/operator_probe_queue.py` hooked in `_select_preplanner_forced` (`AUTOPILOT_OPERATOR_PROBE_QUEUE=/mnt/raid0/llm/tmp/operator_probe_queue.json`, bypassed during pending multitier/rollback, tier-4 forced `split="dev"`). Staged 7-point sweep (`T4:dev quality`, `T4:dev balanced`, `T3 balanced`, `T4:dev fast`, `T3 fast`, `T2 balanced`, `T2 fast`) for pickup at the armed `T1915 -> T1916` pause boundary.
- **Wave DL (`epyc-orchestrator@04c0e3e7b`, `74/74` pytest PASS, `ruff` 0) & Live `:8100` Pareto Timeout Fix (`epyc-root@4b2667c49`):**
  - Root-caused operator report (`pareto?scope=current timed out after 10s`): cold `/dashboard/api/pareto` replay of `86 MB` `autopilot_journal_1.jsonl` measured **`16,611.7 ms`** (`>10s` browser `AbortController`) per cold uvicorn worker while synchronous `_plan_review_gate`/`_preprocess` blocked worker event loops and `autopilot.html` jammed 9 requests into Chrome's 6-connection HTTP/1.1 pool with zero retry.
  - Deployed immediate `:8100` fix (`epyc-root@4b2667c49`, live): prioritized `await pollPareto()` ahead of secondary slow panels + progressive timeout retry (`6s -> 10s -> 15s`).
  - Landed permanent backend fix **Wave DL (`04c0e3e7b`)**: cross-worker stat-keyed in-memory + atomic disk Pareto cache (`16,611.7 ms -> 1.13 ms`, **`14,730x` speedup**) + `asyncio.to_thread` offload of `_preprocess`, `_plan_review_gate`, `_baseline_promotion_summary`, and `_objective_policy_comparison_summary`. Coordinated with S3 for clean pickup at next `:8000` reload boundary (zero disruption to `T1916`).
- **T1916 (`505q` T2) & Wave DL (`epyc-orchestrator@04c0e3e7b`) LIVE + 7-Point Pareto Sweep Launching (`T1918+`):**
  - `T1916` (`codemode_bounds`, `505q` T2): `332/505 = 65.74%` (`q=1.9899`, `rel=0.9860`, `wall=147.85m`, `AUROC=0.9144`, `ECE=0.0694`, `proactive_delegation 7/7 (100%)` on Wave DJ, `worker_fast 5/5 (100%)` on Wave DG) -> `dominated`, rolled back in `T1917`.
  - **Wave DL (`04c0e3e7b`) LIVE** (`API_PID=2100476`, `SUP_PID=2101425`, `AUTOPILOT_OPERATOR_PROBE_QUEUE=/mnt/raid0/llm/tmp/operator_probe_queue.json`, all 6 `DM_*` v2 vars & 6 `worker_fast` flags verified): live `/dashboard/api/pareto?scope=current` dropped **`14.55s` cold -> `0.097s` (`97 ms`) warm**! `T1918` popped Queue Entry #1 (`T4:dev`, `routing_effort=quality`).
- **T1922 (Queue #1 of 7-point effort Pareto sweep: `T4:dev`, `routing_effort=quality`, `epyc-orchestrator@04c0e3e7b` Wave DJ+DK.3+DL + `:8198` DM-LoRA v2) — ALL-TIME T4:dev RECORD:** `66/119 = 55.46%` raw (`66/118 = 55.93%` non-error, `q=1.6780`, `rel=0.9916`, 1 timeout), `wall=45.73m`, `task_rate=156.13 q/h`, all-time T4 goodput `87.33 qph` (`+24.3%` vs `T1898`), `tok/solved=2745` (`-35.4%` vs `T1898`), `rescue/8074s=0.5349`.
  - Paired `119/119` deltas: `+7` vs Qwen4-35B solo (`59/119`), `+12` vs Step A T4-v1.2 (`54/119`), `+3` vs `T1898` (`-8.08m` faster), `+4` vs `T1899` (identical wall).
  - Suite highlights proving Wave DJ live: `t4_tool_compaction 1/20 -> 4/20` (`4.0x` jump), `t4_diff_review 12/20 -> 13/20` (`proactive_delegation 1/2` vs `0/5` prior), `t4_codebase_audit 13/20` (0 timeouts), `t4_dispatch_scoping 13/20`, `t4_log_forensics 18/20` (`90%`), `t4_pinned_bugfix 5/19` (1 timeout).
  - Queue #2 (`T1923: T4:dev`, `routing_effort=balanced`) auto-popped at `10:05:57Z` in `0.07s` (zero restarts); 5 remain: `T3 balanced`, `T4:dev fast`, `T3 fast`, `T2 balanced`, `T2 fast`.
- **Strategic completion receipts (2026-12-24):**
  - `ORCH-RAMPMETER-SALT-SESSION-GATE-1` — `epyc-orchestrator@455cc6957`; 13/13 pytest PASS, ruff 0; default-OFF session gate and replay tool reuse `ToolWaitHistogram`; collapse none `0.62` vs RampMeter `0.00` / SALT `0.35` / Tandem `0.54`, zero livelock and bounded wait.
  - `KV-ATP-REF-CONTROLLER-AND-PROTOCOL-1` — `epyc-inference-research@f884f25ed`; 8/8 pytest PASS, ruff 0; faithful Path-A/Path-B ATP + Value-Norm + Ada-KV global Top-B, `BlindContextProtocol` anti-leakage, dual iso-cap/matched-retention receipt `data/kv-atp-ref-20261224/atp_ref_receipt.json` at 2628/4096 = 35.8% below cap.
  - `SPEC-GDN-NEUMANN-SIM-AND-SPECULATORS-1` — `llama.cpp@9e5b94933` (`fork/production-consolidated-v13.1`); 32/32 pytest PASS, ruff 0; FP32 PASTree Neumann vs AK-DTREE-2 max abs err `2.98e-7` on deep/branching trees, opt-in `remap_speculators_dflash2`, zero kernel edits.

- **KVQ-KEEPL0-FUNCAL-AND-KVTUNER-1** — `epyc-inference-research@361fe2326`; 12/12 pytest PASS, ruff 0; KeepL0/KVTuner simulator, KLD startup guard, KV override scope; 28.6 KB receipt; M5 awaits real post-RoPE K/Q captures.
- **ORCH-CARTA-PLAN-AND-AISIM-MATRIX-1** — `epyc-orchestrator@823883c05`; 6/6 new + 137/137 existing compaction pytest PASS, ruff 0; default-OFF pending token-span plan + fail-closed AISim matrix.
- **MEM-MEMAP-NSI-EXEC-SELECTOR-1** — `epyc-orchestrator@1ac2000c3`; 19/19 new + 62/62 existing pytest PASS, ruff 0; default-OFF 5-stage MemAP-lite + NSI merge gate; top-5 hit rate 1.0 at 10/100/1000 vs 0.4/0.0/0.0 baseline.
- **QSA-FAKV-XLAYER-AND-MLI-SCREEN-1** — `epyc-inference-research@724be7234`; 12/12 pytest PASS, ruff 0; FAKV-XLAYER-ALIGN NO-GO (M2 permanently closed at 0.00 CU); QSA-MLI-XLAYER-OVERLAP GO (Jaccard 0.400 at 32K, 0.349 at 130K; unblocks M3 QSA-MLI-STREAM-1, tail steps 0.086/0.056).
- **HARN-DS41F-1214-RENDER-AND-INKLING-GRAMMAR-1** — `epyc-orchestrator@2e4f6aa1a`; 50/50 hermetic + 54/54 full opt-in pytest PASS, ruff 0; 17/20 render fixtures byte-identical, 2 template gaps, 1 vision-disabled; Inkling #32381 scope + opt-in Pier allowlist parser/design note; default bwrap unchanged.
- **T1923 (Queue #2 of 7-point effort Pareto sweep: `T4:dev`, `routing_effort=balanced`, 119q, `epyc-orchestrator@04c0e3e7b` + DM-LoRA v2) — TIES ALL-TIME T4:dev RECORD WITH ZERO ERRORS & ZERO `:8074` CALLS** (verified `2026-12-24T10:52Z`): `66/119 = 55.46%` raw (`q=1.6639`, `rel=1.0000`, 0 errors), `wall=45.95m`, `task_rate=155.39 q/h`, `goodput=86.19 qph`, `agg_speed=66.77 t/s`, `tok/solved=2789`, `dm_cov=64.7%`, 0 `architect_general` (`:8074`) calls.
  - Paired `119/119` vs `T1922` quality (`66/119`): `+11/-11` (net 0). New all-time suite records: `t4_tool_compaction 4/20 -> 6/20` (`30.0%`, `6x` vs `T1898`/`T1899`), `t4_pinned_bugfix 5/19 -> 8/19` (`42.1%`, `+3` vs `T1922`); `t4_dispatch_scoping 13/20`, `t4_log_forensics 18/20` (`90%`), `t4_codebase_audit 10/20` (`-3`), `t4_diff_review 11/20` (`-2`).
  - Routes: `frontdoor 48/76 (63.2%, 1532s)`, `coder_escalation 18/39 (46.2%, 8689s)`, `proactive_delegation 0/4`. Wall matched `T1922` because T4:dev had only 1 `:8074` call in quality (`Q38FN` dominates T4 wall). `T1924` (Queue #3: `T3 balanced`) started `10:52:05Z` with zero restarts; it tests balanced speedup where quality spent `12.6k s` on `:8074`. Four remain: `T4:dev fast`, `T3 fast`, `T2 balanced`, `T2 fast`.
- **T1924 (Queue #3 of 7-point effort Pareto sweep: `T3`, `routing_effort=balanced`, 160q, `epyc-orchestrator@04c0e3e7b` Wave DK + DM-LoRA v2) — STRICT PARETO DOMINANCE SLAM DUNK** (verified `2026-12-24T11:36Z`): `106/160 = 66.25%` raw (`106/159 = 66.67%` non-error, `q=2.0000`, `rel=0.9938`, 1/160 error), `wall=43.88m` (`-19.24m` / `-30.5%` vs `T1901`), `task_rate=218.77 q/h` (`+43.8%`), `goodput=145.85 qph` (`+43.9%` vs `T1901`), `agg_speed=64.73 t/s` (`+59.9%`), `AUROC=0.9023`, `ECE=0.1089`, `tok/solved=1705`, `dm_cov=71.2%`.
  - Mechanism proven: `:8074` (`architect_general`) calls fell `56 -> 34` (`-39.3%`) and elapsed time fell `12,630s -> 6,644s` (`-47.4%`). Demoted calls shifted to `coder_escalation` (`20 -> 37`, accuracy `45.0% -> 54.1%`) and `frontdoor` (`80 -> 86`, accuracy held at `79.1%`).
  - Paired `160/160` strict dominance: vs `T1901` (T3 quality, `106/160`, `63.1m`, `101.4 qph`) tied `+6/-6`, `19.2m` faster (`+43.9%` goodput); vs `T1902` (T3 quality, `103/160`, `64.8m`, `95.9 qph`) `+3` solved (`+10/-7`), `20.9m` faster (`+52.0%` goodput); vs `T1877` (Wave CW, `101/160`, `46.7m`, `129.7 qph`) `+5` solved (`+17/-12`) and `2.8m` faster (`+12.5%` goodput); vs Qwen4-35B solo (`98/160`) `+8` solved (`+5.0pp` raw / `+5.4pp` non-error).
  - Strong candidate for new default `ORCHESTRATOR_ROUTING_EFFORT=balanced`, pending `T1927` (`T2 balanced`) confirmation. Queue #4 (`T1925: T4:dev fast`) auto-popped at `11:36:03Z` in `0.06s`; 3 remain: `T3 fast`, `T2 balanced`, `T2 fast`.
- **T1925 (`T4:dev fast`)** — 3-for-3, `66/119`, `rel=1.000`, `45.46m`, `70.78 t/s`; caught 2 leaked `:8074` calls in `fast`. `T1926` (`T3 fast`) in flight.
- **MEM-UCE-GEMMA-CPU-CONTRACT-AND-INDEX-1** — `epyc-orchestrator@78628322f`; 15/15 pytest PASS, ruff 0; CPU EG2/index receipt filed, sparse concept index DROP (SkillBank recall@3 0.264 vs dense 0.389 / TF-IDF 0.375; NMI 0.211 vs 0.385 / 0.344), M3 UCE/LRC-1 dormant.
- **UFH-T3CODE-MANAGED-OPENCODE-SPIKE-1** — `epyc-orchestrator@da5d4ebc2`; Landlock-confined OpenCode fake-upstream smoke, 30/30 pytest PASS incl. 17/17 DH-2 security tests, ruff 0, zero live :8000/:8070 calls; explicit DEFER, handoff remains open pending optional t3 CLI install and paired run.
- **QUANT-LOYAL-TQ1-FWHT-PORT-1** — `llama.cpp fork/experimental/v14-loyal-tq1-fwht-20261222@c7d0fd087`; full offline v14 explicit-post Hadamard + gfx90a TQ1_0 port done (19 files, +1129/-14; frozen v13.1 untouched), HIP compile PASS and CPU parity/arch ctests PASS; handoff remains open solely for Kernel Sprint live MI210 packed-GGUF KLD/IFEval.

- **Wave-2 verified handoff completions (2026-12-24):** PAW-2 (`epyc-inference-research@0fc838a81`), YARN-1M (`@0fc838a81`), search trajectory capture (`epyc-orchestrator@ef6349a19`), W-26 (`epyc-orchestrator@6bf446676`), and TD-30d (`epyc-inference-research@ea8891d74`) are complete and checked off with receipts in their handoffs. KVU-24, W3 rotation snapshots, and D-c1 received dated implementation evidence and remain open for their explicitly recorded live/remaining acceptance work.


## Wave 3 wrap-up (2026-12-24)

- Wave DK: fixed fast-mode `:8074` leak at `epyc-orchestrator@bc184cd07` (AP-9; 35/35 pytest PASS).
- W3: closed rotation snapshot/deepcopy optimization at `epyc-orchestrator@7e100ffc0` (17/17 pytest PASS).
- KVU-24: migrated per-role NUMA callers at `epyc-orchestrator@540692bc2` (31/31 pytest PASS); remains open pending live wiring cutover verification.
- CJ-17: completed zero-compute BEAM plumbing at `epyc-inference-research@f4456cadc` (163/163 pytest PASS); remains open for compute-gated agreement run.
- LOOP-80: HEAD audit verified 11/12 K4 items already done (61/61 pytest PASS); only C6-16 remains gated on C6-08 and operator workflow enable.

## Wave DK Queue #5 — T1926 (2026-12-24)

- **T1926 (`T3 fast`, 160q):** 103/160 = 64.38% (`q=1.9313`, `rel=1.0000`, zero errors) in 31.10m (-50.7%, 2.03x faster), 308.7 q/h (+103.0%), ALL-TIME T3 GOODPUT RECORD 198.74 qph (+96.0% vs T1901 quality, +53.2% vs T1877), 93.06 t/s. `:8074`: 22 calls / 3,012s (-76.2%), 14/22 = 63.6% precision; +5 vs Qwen4-35B solo. Completes textbook 3-point concave T3 Pareto frontier (106@63.1m → 106@43.9m → 103@31.1m). Queue #6 T1927 (T2 balanced) is now running.

## Wave 4 wrap-up (5/5 verified and pushed, 2026-12-24)

- HSF-1 closed `[x]` (`epyc-orchestrator@49273ce1c`, 7/7 pytest); intake-537 RLM OS-hardened prompt arm closed `[x]` (`epyc-orchestrator@4d61be0cd`, 74/74 pytest).
- embeddinggemma-2 `model_registry` pooling cls→mean fix (`epyc-orchestrator@1f2690b68`, 33/33 pytest, `topology_hash=e98d3fcf`).
- UFH14-C1 holistic audit (`epyc-inference-research@a97491ff1`, 3/3 pytest); LOOP-91 D10 C3-16/C3-21 slice (`epyc-inference-research@d7a147077`, 521 passed, 0 regrowth violations).

## Wave 5 wrap-up (4/4 verified and pushed, 2026-12-24)

- WRAP-9 closed `[x]` (`epyc-inference-research@b6e534a57`, within-arm re-derivation inconclusive; archive replay included, 3/3 pytest PASS, ruff 0); TOC-CMP-8 closed `[x]` as DEFER and P3 disposition audited (`@4b53ddfbb`, both 6/6 pytest PASS, ruff 0).
- AMD-UP-0/3/4 ledger, scout and provenance/license audit (`@35962408d`, 3/3 pytest PASS, ruff 0); LOOP-91 C4-14/C4-17 evaluator/statistics slice (`@c4440a512`, 189/189 pytest PASS, 0 regrowth violations, 4/4 suite floors PASS, ruff 0).

## Wave 6 wrap-up (2026-12-24)

- EXL3-6c7: `llama.cpp@a4afc0571` verified portable VNNI/VBMI target attributes and landed balanced register-resident 5/6-row blocking plus VBMI decode for 9–30-row MoE groups (~3–5% 1T VBMI speedup); bit-exact VBMI/VNNI/scalar tests ALL PASS, 168 ISA + 136 thread comparisons with 0 bad. Items 1, 2 and 5 remain open.
- LOOP-91: `epyc-inference-research@631e5e4c7`, `@03d14d7e4`, `@7b1012f39`, and `@0c30dc95f` closed C3-15/22, C3-08/09, and C6-18 slices; 5,282 tests preserved, 0 regrowth violations, 4/4 suite floors PASS. Remaining D10 items stay open.

## Wave 7 wrap-up (2026-12-24)

- Wave DK 3-tier paired counterfactual analyzer and DM-LoRA v3 minimum-cost-passing label builder landed at `epyc-orchestrator@a798a51b9` (5/5 pytest PASS, ruff 0). Live dry-run on T3 `T1901`/`T1924`/`T1926`: McNemar `p=1.00` quality vs balanced and `p=0.58` balanced vs fast; oracle min-cost role 114/160 (+8 over quality) with architect calls 56→15 and 1.49x speedup ceiling. T4:dev `T1922`/`T1923`/`T1925`: oracle 84/119 (+18 headroom) purely from frontdoor vs coder_escalation routing, with 0 architect calls.
- LOOP-91 C6-18 reached 100% package-wide closure at `epyc-inference-research@56d0109c2`: -351 net LOC across 80 files; cumulative 261 test files / -1,055 net LOC, 208/208 pytest PASS, 0 regrowth violations, 4/4 suite floors PASS.

## Wave 8 Kernel-Sprint-Prep wrap-up (2026-12-24)

- Seven pushed offline deliverables recorded; all seven handoff checkboxes stay `[ ]` pending Kernel Sprint live MI210/CPU runs. DS41F cooling-safe planner/dry-run landed at `epyc-inference-research@7e5e54a89` (6/6 pytest, ruff 0); DSV4 compressed-cache clear backport at `llama.cpp@ac15ee6c3` (q8_0/f16 CPU ctests 2/2, mutation-verified; live `:8074` paired check remains).
- v14 speculative/kernel legs: DSpark/DFlash2 strided anchors + lm_head skip at `llama.cpp@4f57c93ca` (3/3 ctest, 200/200 parity); direct graph capture at `@ab8f7e3e9` (host fixture and gfx90a compile PASS); unified tree/top-k host guard at `@63c1fc4a3` (2,002 exact picks, 1,998 fallbacks; device kernel/wiring remain); exact ZE tree drafting at `@b59ff3b90` (1.2M draws, L1<=0.01448).
- Opt-in DS41F-1214 candidate v2 Jinja template landed at `epyc-orchestrator@e3f8a9f4b`, fixing think-keep byte 188 and reverse-results byte 2001 to 19/19 byte-exact parity; 69 passed / 4 skipped, ruff 0. Live `:8074` untouched.

## Wave DK Queue #6 — T1927 & S4 ROUTE-ACT-PROBE Closure (2026-12-24)

- **T1927 (`T2 balanced`, 505q, `epyc-orchestrator@04c0e3e7b` + `DM-LoRA v2`):** 313/505 = 61.98% (`q=1.8554`), ties all-time T2 reliability `0.9960` (2/500 err), ALL-TIME T2 records in wall `91.41m` (-40.5% vs `T1907`), task rate `328.20 q/h` (+68.0%), goodput **`202.98 qph`** (+17.6% over `T1889`), and speed **`87.87 t/s`** (`AUROC=0.8543`, `ECE=0.1697`). Smoking-gun paired diagnosis vs `T1907` (+16/-38, net -22): `p(architect_consult) < 0.55` over-pruned `:8074` by -94.3% (`122 -> 7` calls, `27.4k s -> 992s`), losing -19 on competition math/reasoning while coding/verifiers rose +5. Points to calibrating `balanced` cutoff to ~`0.40-0.45` + `DM-LoRA v3` Platt calibration. Queue #7 (final) `T1928` (`T2 fast`) running now.
- **S4 `ROUTE-ACT-PROBE-DEADEND-SCREEN-1` closed `[x]` (`EIR@8ecc249f7`, `epyc-root@23320db0f`, `12.44 CU`, `0.00 CU/hr`):** fail-closed hard-abort `DROP` (`false_abort 15.5%` > `5%` on Gate b), with strong underlying residual signal (`0.8068` pre-gen AUROC / `0.8203` stacked `+0.1473` over TF-IDF EG2; `0.7356` mid-turn AUROC `+0.1697` over entropy, `40%` caught by turn 2, `2.96` turns saved; **`0.7745` = `98.8%` native retention TransLatent Procrustes `L10` cross-model transfer**).

## Wave 9 + dashboard/telemetry (2026-12-24)

- ERNIE-ROCM-NEXT prep (`epyc-inference-research@3a45bba8d`), CS22-ALIGNMENT missing-input audit (`@5cce19070`), and LOOP-91 C6-06/C6-11/C6-15 (`@6a633d62d`) recorded; boxes remain open. Dashboard/telemetry: `epyc-orchestrator@c2eea2cb5` `--tau-sweep`, `@7f8c84b1e` per-question `p_architect_consult`/`dm_probs` passthrough, and `@529fa6c73` `frontier_hygiene` T2/T3/T4 deep_eval active-cohort fix. Eight completed/blocked offline boxes were honestly re-tagged for their remaining inference, operator-decision, or external gates; no checkbox closures.

## Wave 10 (2026-12-24)

- EXL3-6c7 closed `[x]` at `llama.cpp@f154bd71a` (fork/experimental/exl3-cpu-6c7-20261224; prep-barrier skip, opt-in `--merge-gate-up` with per-segment `suh`, opt-in `--indexer` K3 Q/K split; test-exl3 + test_exl3np ALL PASS; verifier 9/9 re-emitted). No pinned synthetic speedup yet; real-model speed/KLD stays in EXL3-6c5/EXL3-7 [inference].
- LOOP-91 advanced in `epyc-inference-research@3ba86106a` (C4-15, C4-07, C3-07) and `@2e9c9f2de` (C2-11, C3-M2); LOOP-91 remains `[ ]`.
- Research-intake Wave-9B (non-inference partition: 8 closed, 5 operator-decision, 2 inference) landed at `epyc-root@4900512b1`.

## Wave DK Queue #7 FINAL — T1928 & 7-of-7 Pareto Sweep Completion (2026-12-24)

- **T1928 (`T2 fast`, 505q, `epyc-orchestrator@04c0e3e7b` + `DM-LoRA v2`):** 321/505 = 63.56% (`q=1.9113`, `rel=0.9920`), wall **87.61m** (first sub-90m full T2), task rate 342.41 q/h, goodput **218.15 qph** (all-time T2 goodput record), speed **90.82 t/s** (first >90 t/s T2), AUROC 0.8658, ECE 0.1321.
- **Dominance:** T1928 strictly dominates T1927 (`T2 balanced`) on quality (+8 solved, 321 vs 313) and speed (-3.8m wall, +15.2 qph). Fast semantics block architect pre-routing but keep post-frontdoor fallback rescue (37 calls, 56.8% precision, -4,561 s coder thrash).
- **Compact 3x3 (solved / q / wall):**

| Tier | quality | balanced | fast |
|---|---|---|---|
| T4:dev (119q) | 66 / 1.678 / 45.7m (`T1922`) | 66 / 1.664 / 46.0m (`T1923`) | 66 / 1.664 / 45.5m (`T1925`) |
| T3 (160q) | 106 / 2.000 / 63.1m (`T1901`) | 106 / 2.000 / 43.9m (`T1924`) | 103 / 1.931 / 31.1m (`T1926`) |
| T2 (505q) | 335 / 2.000 / 153.6m (`T1907`) | 313 / 1.855 / 91.4m (`T1927`) | 321 / 1.911 / 87.6m (`T1928`) |

- All 7/7 Wave DK Pareto trials (`T1922`..`T1928`) are complete. Operator probe queue is empty; AutoPilot resumes autonomous operation from `T1929`.
- **772q Paired Counterfactual + Solo-Enriched `DM-LoRA v3` Dataset (`/mnt/raid0/llm/tmp/wave_dk_784q_counterfactual/dm_v3_labels_784q_with_solos.jsonl`, verified `119/119` T4:dev exact, `0` holdout leak):**
  - Combined 784q (`T2+T3+T4:dev`): `quality` `507/784` (`64.7%`, `15,745s`, `115.9 qph`, `186` arch calls `67.2%` share) vs `balanced` `485/784` (`61.9%`, `10,874s`, `160.6 qph`, McNemar `p=0.0399`) vs **`fast` (fallback-rescue)** `490/784` (`62.5%`, `9,850s` `-37.4%`, **`179.1 qph` `+54.5%`**, `64` arch calls, McNemar `p=0.1293`).
  - Solo-enriched Oracle (`772` paired incl. `Qwen4-35B` + `LFM2.5-1.2B` solo runs): **`578/772` (`74.9%`, `+71` over `quality`) at `1.61×` speedup ceiling** — min-cost role distribution: `worker_fast: 175` (`22.7%`!), `frontdoor: 313`, `coder_escalation: 72`, `architect_general: 18` (`-90.3%` vs `quality` `186`!), `unsolved: 194`. On `T4:dev` (`119q`): `frontdoor: 61`, `coder_escalation: 18`, `worker_fast: 8`, `architect_general: 0` (`87/119` oracle vs `66/119` current, `+21` GPU-routing headroom).

## Post-Sweep Operator Approvals (2026-12-24 16:25Z)

- **A1 — routing_effort split:** 4-tier routing_effort split (`quality` / `balanced` / `fast` [fallback-rescue] / `ultra_fast` [zero-architect]); reload `:8000` after the current AutoPilot trial finishes.
- **A2 — S4 Colab DM-LoRA v3:** dispatch (~17m / ~2.6 CU, immediate teardown) on the 772q solo-enriched minimum-cost labels (0 holdout leak) + Platt calibration.
- **A3 — Kernel Sprint sequencing:** pause AutoPilot after the current trial → 4s zero-CU `:8198` sweep + `:8000` reload → validate DM-LoRA v3 on 1 quick T2+T3+T4:dev triad → immediately enter Cooling-Safe Kernel Sprint (48T vs 48T+1xMI210 vs 48T+2xMI210; HARD NO 96T).
- **A4 — Retirements & deferrals:** retire ERNIE-ROCM-NEXT (superseded by Qwen-Image-2.1); defer Wave-9B operator-decision packets (AMD-UP D1-D7, YARN-E2, HS-STAGE-C) until post-Kernel-Sprint.

## DM-LoRA v3 Complete & Post-T1930 Pre-Staging (2026-12-24 17:26Z)

- **Orchestrator commits:** `epyc-orchestrator@4ac426fde` — 4-tier routing_effort split (`ultra_fast` | `fast` [fallback-rescue] | `balanced` | `quality` | `max`); 41/41 pytest, ruff 0. `epyc-orchestrator@64cabac49` — `score_8198_tau_and_gate_a.py` idle-`:8198` val/tau* scorer, byte-exact prompt parity on v2+v3 val; 6/6 pytest, ruff 0.
- **Research commit:** `epyc-inference-research@a5f15e773` — DM-LoRA v3 counterfactual extractor/trainer/tests ingesting all 10 Wave DK sidecars + escalated rescue attribution; four_way_qids 24→177 (7.4x), oracle 517→575/768 (74.9%), 0 T4 holdout leak; 18/18 pytest, ruff 0.
- **S4 Colab DM-LoRA v3 COMPLETE & torn down to 0.00 CU/hr** (A100-SXM4-40GB; 3 epochs / 966 steps; 5.45 CU total ≤ 6.0 CU cap; 1,993.58 CU remaining).
  - GGUF: `/mnt/raid0/llm/models/lora/KnowLine-4B-Gen5.5-dm-counterfactual-v3-r16-f16.gguf` (42,485,632 B, SHA-256 `e68773563efea5bee53f21315e8f19b965c30ed69232acd6a1596e5e4dfa88c5`); archive `/mnt/raid0/llm/tmp/colab_results/dm_lora_v3_counterfactual/`.
  - Held-out val (n=455): `fast_worker_gate` AUROC 0.8887 (+0.1268 vs v2), ECE 0.0814 (T=1.8415). `pre_routing.route_tier` AUROC 0.8193 (architect_consult 0.8807, hard_code_math 0.7984, simple_worker 0.8059, uncertain 0.7921), ECE 0.0867 (T=3.1112). `post_frontdoor` AUROC 0.8026, ECE 0.1052 (T=4.3523). `post_specialist` AUROC 0.6748, ECE 0.1055 (T=5.4099).
- **Kernel Sprint Gate #0:** CPU llama-server (`v14-dsv4-cache-clear-20261224@ac15ee6c3`) pre-built & verified at `/mnt/raid0/llm/tmp/ks_builds/gate0_dsv4_cache_clear_cpu/bin/llama-server` (SHA `cd299d0d…`; `test-kv-cache-dsv4-interleave` PASS q8_0 byte-exact).
- **6-branch v14 merge dry-run:** 5/6 auto-clean; only a trivial `tests/CMakeLists.txt` conflict on `v14-loyal-tq1-fwht-20261222`.
- Live triad eval (T2+T3+T4:dev) still pending; no checkbox flipped.

## DM-LoRA v3 Live Rollout, Triad #1 T1932 Record & v14 gfx90a Pre-Build (2026-12-24 19:19Z)

- **Live Q8_0 `:8198` `v2` vs `v3` verification (`0` errors across `1,338` calls each):**
  - `v2` smoking gun confirmed: `p(architect_consult) >= 0.25` was `0.0%` across `646` T2+T3 questions.
  - `v3` near-exact BF16 parity & `< 0.10` calibrated ECE on all 5 heads (`fast_worker_gate` AUROC `0.8915` ECE `0.0594` `T=1.84`; `pre_routing.route_tier` AUROC `0.8176` ECE `0.0871` `T=3.11`; `thinking_tier` ECE `0.0425` `T=9.78`; `post_frontdoor` AUROC `0.7997` ECE `0.0945` `T=4.35`; `post_specialist` AUROC `0.6771` ECE `0.0877` `T=5.41`).
- **Live `:8000` reloaded (`epyc-orchestrator@64cabac49` + `:8198` `DM-LoRA v3` + `ORCHESTRATOR_DM_FAST_WORKER_GATE=enforce @ 0.80`):** `frontier_hygiene` (`529fa6c73`) verified live on `/dashboard/api/pareto?scope=current` across all 4 tiers (`T1:[1909,1912,1929]`, `T2:[...,1927,1928]`, `T3:[...,1924,1926]`, `T4:[1922,1925]`).
- **`T1932` (Triad #1 `T4:dev quality`, `119q`) ALL-TIME T4 RECORD:** **`69/119 = 57.98%`** (`q=1.7395`, `rel=1.0000` `0` err, `45.41m` fastest, **`91.16 qph`**, **`75.83 t/s` `+14.8%`**, `frontier`, `dm_probs` live `95/119`): `+3` vs `T1922` (`v2`), **`+10` (`+8.40pp`)** vs `Qwen4-35B` solo (`59/119`), `+15` (`+12.60pp`) vs Step A (`54/119`). Routes: `frontdoor 45/74`, `coder_escalation 22/40 (55.0%, +7.6pp)`, `proactive_delegation 1/4`, `architect_general 1/1 (100%, 55.7s)`.
- **Kernel Sprint `v14` `gfx90a` HIP+CPU pre-build ready:** merged 5-branch candidate sealed at `/mnt/raid0/llm/tmp/ks_builds/v14_sprint_gpu_gfx90a/bin/` (`RUNPATH [$ORIGIN:/opt/rocm/lib]`, `SHA256SUMS`, `4/4` host unit tests PASS, zero GPU contact).

## DM-LoRA v3 Triad #2 T1933 Frontier (`T3 fast`, 2026-12-24 20:02Z)

- **`T1933` (`T3 fast`, `160q`, `epyc-orchestrator@64cabac49` + `DM-LoRA v3` + `fast_worker_gate=enforce@0.80`) HIT `frontier`:** **`104/160 = 65.00%`** (`104/159 = 65.41%` ne, `q=1.9623`, `rel=0.9938`), `wall=42.83m`, `task_rate=224.17 q/h`, `goodput=146.62 qph`, `agg_speed=74.10 t/s`, **`AUROC=0.9259` (`+0.0969` vs `T1926`)**, **`ECE=0.1041` (`-0.0502` vs `T1926`)**, `dm_cov=76.9%` (`+5.7pp`).
- **Live proof of `DM-LoRA v3` + `worker_fast` enforcement:** **`worker_fast` (`LFM2.5-1.2B`) `5/5 = 100.0%` in `6.08s` (`1.2s/q`)**, **`frontdoor` `61/73 = 83.6%` (`+6.4pp` vs `T1926`)**, `proactive_delegation` `2/2 = 100%` (`10/10` cumulative Wave DJ), `coder_escalation` `22/53`, `architect_general` `14/27`. Paired: `+1` vs `T1926` (`v2 T3 fast`), `-20.3m` faster vs `T1901` (`quality`), **`+6` vs `Qwen4-35B` solo T3**.
- Triad #3 FINAL **`T1934` (`T2 fast`, `505q`)** in flight (`20:01:59Z`) with `PAUSED_ARMED_FOR_KERNEL_SPRINT: True` (`ETA ~21:30Z`).

## DM-LoRA v3 Triad #3 FINAL T1934 Frontier (3-for-3!) & Kernel Sprint Handoff (2026-12-24 21:49Z)

- **`T1934` (`T2 fast`, `505q`, `epyc-orchestrator@64cabac49` + `DM-LoRA v3` + `fast_worker_gate=enforce@0.80`) HIT `frontier`:** **`320/505 = 63.37%`** (`q=1.9168`, `rel=0.9860`), `wall=106.33m`, `task_rate=282.15 q/h`, `goodput=180.28 qph`, `agg_speed=75.56 t/s`, **`AUROC=0.9457` (`+0.0799` vs `T1928`)**, **`ECE=0.0644` (`-0.0677` vs `T1928`)**, `tok/solved=1570`.
  - **`worker_fast` (`LFM2.5-1.2B`) live enforce breakthrough:** **`38/49 = 77.6%` accuracy (`9.8%` of T2) in `73.4s` (`1.50s/q`, `2.9×` solo baseline `26.6%`)**, **`frontdoor` `187/228 = 82.0%` (`+8.9pp` vs `T1928`)**, `proactive_delegation 1/1` (`11/11` cumulative), `coder_escalation 70/157 (9,544s, -3.3k s vs T1928)`, `architect_general 24/69 (13,007s)`.
- **3-for-3 `DM-LoRA v3` Triad COMPLETE (`T1932` sole T4 frontier `69/119`; `T1933` T3 frontier `104/160`; `T1934` T2 frontier `320/505`).**
- **QUANT-LOYAL-TQ1-FWHT-PORT-1 unblocked (`llama.cpp fork/experimental/v14-loyal-tq1-fwht-20261222@d26351eff`):** fixed `qwen35` stripped `blk.64` MTP loader failure (`TENSOR_SKIP | TENSOR_NOT_REQUIRED`), verified against exact published `LoyalAI/loyal-6gb@5a1e0aad` header via sparse fixture + `13/13` synthetic checks + `test-tq1-fwht-parity` PASS (`0.000e+00`).
- **AutoPilot cleanly paused (`trial_counter=1935`), entering Cooling-Safe Kernel Sprint (`48T` vs `48T+1xMI210` vs `48T+2xMI210`, HARD NO `96T`).**

## Kernel Sprint Wave A — Gate #0 LIVE PASS (`LLAMA-DSV4-CACHE-CLEAR-COMPRESSED-1`, 2026-12-24 21:55Z)

- **`KS-G0` PASS (`llama.cpp@ac15ee6c3`, `epyc-inference-research@ad46ec4bf`):** Live 403 GiB `DS41F-1214-AD-MXFP4` + `Uncensored-LoRA` (`48T` Nodes 2+3, `-np 2`, `--cache-ram 8192 --ctx-checkpoints 8`, `-ctk q8_0 -ctv q8_0`, `ds41f_1214_candidate_v2.jinja`): cold load `130.42s`, v2 template live chat PASS (`391`), 6/6 2-slot interleaved calls coherent & exact (`0` errors, `18.27 t/s` 1-slot), `cache_prompt=false` gate clean, and post-interleave Slot 0 repeat hit RAM checkpoint with **`119.5×` prefill speedup (`18,078 -> 151.3 ms`, `10.1×` wall `20.82 -> 2.07s`) and bit-exact greedy match**. Box flips `[x]` on post-sprint `:8074` cutover.

## Kernel Sprint Wave A — Gate #1 CLOSED `DS41F-HYBRID-SWAP-ROOFLINE-1` (`NO_GO_ON_DEMAND_SWAP`, 2026-12-24 22:33Z)

- **Closed `[x]` (`epyc-inference-research@61d094be0`, strictly `48T` Nodes 2+3 `48-95`, NO `96T`, `GPU 38–45°C`):**
  - `arm_cpu48`: `tg128 12.32/12.15/12.00 t/s`, `pp512 207.7/201.8/193.7 t/s` (`d=0/4k/16k`), `0s` swap (resident).
  - `arm_hybrid48_1gpu` (`7/40` exp `54.2 GiB`): `tg128 15.24/14.95/14.82` (`+23.0%`), `pp512 99.2/100.2/80.7` (`-50.3%`), load `190.5s` -> `4K+1K` is `4.8s` SLOWER than CPU; `4K+2K` needs `N*=18`.
  - `arm_hybrid48_2gpu` (balanced `7+7=14/40` exp `~108 GiB`): `tg128 16.61/16.59/16.38` (`+36.5%`), `pp512 119.1/92.4` (`-41%/-52%`), load `232.9s` -> `4K+1K` needs `N*=28`, `4K+2K` needs `N*=8`, cache-hit `2K` needs `N*=6`.
  - **Verdict:** `NO_GO_ON_DEMAND_SWAP` — keep resident `48T` CPU `:8074` + `KS-G0` `--cache-ram 8192` (`119.5×` prefill speedup, `0s` swap).

## KS-G2 & KS-G3 wrap-up (EIR@6703c3028)

- **KS-G2 (QWEN4-PLE-OFFLOAD-AND-Q8-AB-1) → `[x]`:** `data/2026-12-24/QWEN4-PLE-OFFLOAD-AND-Q8-AB-1.json`. GPU IQ4_NL 145.25 t/s (32.504 GiB target / 36.668 GiB +DFlash2) vs CPU-offloaded PLE IQ4_NL 140.97 t/s (-10.683 GiB VRAM, -2.95%) vs `--ple` Q8_0 141.00 t/s (+0.000 GiB VRAM, +0.02% vs CPU IQ4_NL = zero Q8 decode penalty). Q8_0 PLE cuts KLD vs BF16 0.090397→0.059175 (-34.54%, EIR@ae2bf89d3); np=4 DFlash2 +2.66%. Operator cutover choice pending.
- **KS-G3 (DF2-GRAPH-DIRECT-CAPTURE-1 & DF2-SKIP-ANCHOR-LMHEAD-1) → `[x]` DROP:** `data/2026-12-24/KS-G3-V14-DFLASH2-DIRECT-CAPTURE-ABBA.json`. All 7 arms 5/5 bit-exact (`mean_acc=0.4807`); `#34702` direct capture measured 218.28 vs 218.31 t/s (-0.01%, fails >=+3% GO); `#34734` `llama_dflash2_project` `ggml_pad_ext` regressed VRAM `+1.890 GiB` (248,320×2,048×4 B duplicate compute buffer) for `-0.55%` speed -> REJECTED.
- **KS-G3 open items:** DSPARK-ANCHOR-STRIDED-VIEW-1 (MI210 Qwen4 leg 5/5 exact after `eb237a79b`) and DTREE-UNIFIED-GRAPH-AND-TOPK-D2H-1 (`63c1fc4a3` +1.60% vs v13.1, 5/5 exact) stay `[ ]` OPEN.
- **KS-G6 (QSA-NKV-BOUNDARY-PARITY-SWEEP-1) → `[x]`(`EIR@2d9b82608`):** `data/2026-12-24/QSA-NKV-BOUNDARY-PARITY-SWEEP-1.json`. Qwen4-35B-A3B-Q4_K_M MI210 gfx90a fused QSA vs Zen 5 EPYC 9655 48T CPU reference, 12 n_kv lengths {2047..12291} × np=1/np=4: `240/240` (`100.0%`; 48/48 np=1 + 192/192 np=4) exact greedy token identity; dense-to-sparse `width=2051` boundary max KLD `<= 8.3e-5` (np=1 all-12 max KLD `<= 1.04e-4`); zero unexplained divergence at block/chunk boundaries. `tests/test_qsa_nkv_boundary_parity.py` 3/3 pytest PASS, ruff 0.

### Wrap-up C2/C3 — Kernel Sprint dispatch (2026-12-24)

- **DS41F-V13P1P1-FOLD-V14-1 → `[x]` CLOSED:** KS-G0 live `DS41F-1214` 403 GiB load+decode smoke, `EIR@ad46ec4bf` (`fork/experimental/v14-dsv4-cache-clear-20261224@ac15ee6c3` atop `398afd226`): `exact_match_round1=true`, `119.5x` prefill cache hit, `0` cross-slot wipe. Complements `398afd226` dual-schema fold + `LLAMA_LLGUIDANCE=ON` + `21/21` ctest (`EIR@9ea2d4af8`).
- **KS-C2 (`EIR@7dc86e0c7`):** GDN-MXR-PREFILL-INV-1 live MI210 `rocprofv3` Qwen4-35B-A3B pp2048/8192/32768: `gdn_ch_prep=77.88 us/call` = `1.53%` total GPU / `25.6%` of fused prep+scan (vs `gdn_ch_scan` `4.44%`); `>=3%` ceiling alive. HIP-FA-SPLITKV-MERGE-AND-LAYOUT-1 initial gfx90a bench `combine_alone=3.02/4.01/6.10/10.27 us/iter` at `n_splits=4/8/16/32`. Both stay `[ ]` OPEN.
- **KS-C3a (`EIR@7dc86e0c7`):** CPU-TINYBLAS-N67-TAIL-1 48T Nodes 2+3 rebuild `ks_c3a_tinyblas_n67_cpu`: `test-tinyblas-n67-parity` `6,720/6,720` bit-exact (`0/2,326,320` diff, `memcmp=0`); Qwen4-Q4_K_M pp5..8 flat `-0.30%..+0.34%`. Stays `[ ]` OPEN.
- **Kernel Sprint formal dispatch:** S1 → HIP:1 + items 16-21 (GDN-MXR-PREFILL-INV-1, HIP-FA-SPLITKV-MERGE-AND-LAYOUT-1). S2 → 48T Nodes 2+3 + items 24-31 (CPU-TINYBLAS-N67-TAIL-1 Q8_0/IQ4_NL n=5,6,7 ABBA closure).
- **CPU-TOPP-PREFILTER-BENCH-1 DONE → DROP (`EIR@4b94536c8`):** PR #34538 max-30 pre-filter saves ≤0.0097 ms/tok on served top_k=40 chains (GO gate ≥0.3 ms/tok not met); keep top_k=40 guardrail on served requests; stock vs PR 128/128 full-vocab sets match (max_abs_err=5.96e-8).
- **KS-C1 (`MI210-KV-F16-VS-Q8-DEPTH-CURVE-1`) CLOSED `[x]` (`NO_KEEP`):** `EIR@4b564fb91` — all 8/8 MI210 `8K..128K x np=4` cells clean (`0` faults), `f16/f16` only `+2.79%@64K / +3.37%@128K` (`+5.36 GiB` VRAM) vs `>=10%` GO gate; transferred `HIP_VISIBLE_DEVICES=0` + `0-15` to S1 (S1 now owns both MI210 GPUs).
