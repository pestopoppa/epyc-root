# DS41-VERIFY (`DeepSeek V4.1 Flash 1017` Verifier-First Optimization) — Stage-3 Audited Action Plan (Pre-Approval)

**Status:** PROPOSED (compiled and critically reviewed directly by the main Neon XHigh thread — awaiting operator approval before Stage 4; **zero writes** to `handoffs/`, `*-index.md`, or `progress/`).
**Repo HEADs Read:** `epyc-root@199269dcb`, `epyc-llama@32a68f07a` (`production-consolidated-v11` live), `epyc-inference-research` (`RT-6/7/10` + `moe_cache_keep_eldr.py` grounded).
**Hardware Targets (Dual-HW Binding):** AMD EPYC 9655 (`Zen 5`, 96C/192T, AVX-512BW/VNNI, 12x96 GB DDR5-5600 NPS4, `485.9-539.3 GB/s`) **AND** AMD Instinct MI210 (`gfx90a`, CDNA2, wave64, 64 GiB HBM2e, no FP8/FP4 MFMA, ~24 GB/s PCIe Gen4).
**Hold & Quarantine Compliance:** `vidya-belief-quarantine` enforced (0 belief tags); `op-ak-hold`, `autopilot-loop-hold`, and frozen `v11` binary protection respected; inline operator draft `intake-3390` quarantined as `stage1-unverified` (all external claims cite `dive-verified` `intake-3391`..`3430`).

## Subagent Fan-Out Accounting & Verification Audit

| Tier / Model | Count | Role |
|---|---:|---|
| Claude `opus` (`medium`) | **3** | Wave 1A (`EcoSpec`, `SpecBound`, `LTD`), Wave 1B (`IsoMoE`, `HiNa-MoE`, `CoX-MoE`), Wave 2B (`DeepSeek-V4 Report`, `CrossArch-Det`, `TPP-Nano`) |
| Claude `sonnet` (`low`/`medium`) | **7** | Codebase Grounding Scout (`epyc-llama@32a68f07a` + launchers), Wave 1C (`CollabMoE`/Apex, `DALI`, `MoEpic`), Wave 1D (`PagedMoE`, `AdaOffload`), Wave 2A (`Specter`, `AdaSpec`, `GammaTune`, `SVIP`), Wave 2C (`SPICE`, `LayerScope`, `SpecMD`), Wave 2D (`ExpertFlow-25`, `SeqMoE`, `MoE-Beyond`, `Fate`), Wave 3A (`TurboSpec`, `DISCO`, `DDD`) |
| Codex `gpt-6.1-sol` (`medium`) | **1** | Wave 1E (`SpecExperts`, `PrefetchSteered`, `MoE-SpAc`) |
| Codex `gpt-6.1-terra` (`low`/`medium`) | **4** | Handoff/Index Grounding Scout, Wave 1F (`FlashMemory-DS4`, `TreeSD-DS4`), Wave 2E (`MoE-Infinity`, `fMoE`, `NEO`, `ExpertFlow-24`), Wave 3B (`MoE-Gen`, `PredAllMoE`, `ST-MoE`) |
| Claude `haiku` (`low`) | **3** | 3 parallel independent Per-Claim Second-Reader Entailment Audits across all 222 stamped anchors |
| Main Thread (`Neon XHigh`) | **1** | Stage 1 discovery/dedup (`11` existing papers deduplicated cleanly), Wave 1-3 coordination, `validate_intake.py` anchor stamping (`222/222 verified`, `errs=0`), and drafting/review of this Stage-3 plan |
| **Total Workers** | **18** | **3 Stage-2 waves (natural termination at Wave 3, Wave Cap 4); 41 new entries (`intake-3390` inline draft + 40 `dive-verified` full-HTML arXiv papers `intake-3391`..`3430`); 222 stamped anchors (`validate_intake.sh` exit 0)** |

### Per-Claim Second-Reader Entailment Audit (`haiku` x 3 — Surfaced Disagreements)
- **Totals across 222 stamped anchors:** **`85 yes`, `82 partial`, `55 no`**.
- **Root cause of `no` rows (per `SKILL.md`, surfaced rather than auto-overturned):** 48 of 55 `no` flags came from multi-anchor shards (`intake-3405`, `3406`, `3411`, `3412`, `3421`, `3391-3395`) stamping `claim_index: 0` on supporting anchors that actually correspond to `key_claims[1..4]` (quotes themselves are 100% machine-verified in the raw HTML). One substantive numeric mismatch was caught on **`intake-3400` (`PagedMoE` §8.4.3)**: the quoted span cites `79x` while the claim stated `3.94-8.79x` (two distinct baselines in §8.4.3) — accordingly, `P4` cites only the qualitative direct-packed-MXFP4-read principle and never quotes either number as an EPYC forecast.

## Key Grounding Corrections to the Operator's `DS41-VERIFY` Draft

1. **CONFIRMED P0 LIVE BUG (§2.1):** `epyc-llama@32a68f07a` `src/llama-sync-plan.h:L63-97` (`K=min(n_max,n_costs-1)`) + `scripts/emergency_serve.py:L171-179` (`LLAMA_DSPARK_SPECFIT_COSTS=1.000,1.634,2.917,4.327` with `--spec-draft-n-max 4`, `-ncmoe 37 -t 16`) really makes **depth 4 unreachable**, maps depth-4 cost to depth 3, hides it behind a clamped `c4` log (`common/speculative.cpp:L1619-1622`), AND executes `llama_decode(ctx_dft)` at `speculative.cpp:L2327` before SpecFit truncates at `L2516` (`d=0` pays sunk draft cost). Routed directly to **`P1`** + **`P6`**.
2. **OVERTURNED PREMISE (§1.1, §4.1, §7.1, §7.2):** **`DS41F` (DeepSeek-V4.1) has ZERO hash-routed early layers.** `src/models/deepseek41.cpp:L109-111` explicitly states V4.1 has no token-hash MoE layers (`hash_layer_count=0`), corroborated by the primary DeepSeek-V4 report (`intake-3421`, which hash-routes 3 early layers on V4 only). Removed all exact-hash-layer shortcuts from **`P2`** and **`P5`**.
3. **STRENGTHENED ORACLE GATE (§4 / §7):** `EcoSpec` (`intake-3391`) cut only `31.4 -> 31.2` experts/layer (`~1%` of bytes, `~0.3 ms` on EPYC 9655) on DeepSeek-V3.1, and `SpecMD` (`intake-3416`) showed higher route-prediction accuracy did not yield faster caching. **`P2`** enforces the `>5%` held-out exact-route oracle gate before **`M2`** trained predictors (`R1`–`R5`) can open.
4. **SETTLED HYBRID ARCHITECTURE (§6):** Seven independent papers (`intake-3397/3398/3399/3401/3414/3415/3417`) prove copying an `18.8 MB` DS41 expert over MI210 PCIe Gen4 (`~783 us`) is **20–22x slower** than EPYC DDR5-5600 (`35–39 us`), requiring ~21 GPU uses to break even and ~8 layers of lookahead for a 5-row verify. **`P4`** locks static/slow-epoch hot-expert HBM residency + exact CPU cold execution, splits `CAFE-7` into route-pinned exactness + free-route KLD (`IsoMoE` `intake-3394`: `15.8%` route flips from CPU/GPU rounding!), and adds `SeqMoE`'s fixed-address HBM slot pool (`intake-3418`).
5. **NEW ZERO-COPY CPU NUMA LEVER (§5.2) & P0 DATE-PINNING (§2):** `HiNa-MoE` (`intake-3395`) enables zero-copy local-first scheduling over our existing 96T interleaved `mmap` (zero 269 GiB repack) in **`P3`**; `CrossArch-Det` (`intake-3411`) flags up to `37.6%` false divergence from unpinned chat-template dates, fixed in **`P1`**.

## Work Packets (`P1`–`P6`), Monitors (`M1`–`M3`) & Closures (`K1`–`K3`)

| Packet | Task or Posture | Owner | Class / Posture |
|---|---|---|---|
| P1 | **DS41-VERIFY-0-SPECFIT-AUDIT-1** — Repair confirmed live SpecFit depth-4 unreachability & clamped-log bug, charge sunk DSpark draft latency at d=0, pin chat-template date strings (avoiding up to 37.6% false divergence), and extend DS41-CONF.1 calibration harness with uncensored survival metrics. | `handoffs/active/deepseek-v41-flash-evaluation.md` | `[non-inference]` |
| P2 | **DS41-VERIFY-1-CENSUS-ORACLE-1** — Quantify exact DS41F verify-route expert-union bytes and upper-bound throughput headroom offline before authorizing any §7 learned routing predictor (EcoSpec cut only 31.4->31.2 experts/layer on DS-V3.1). | `handoffs/active/deepseek-v41-flash-evaluation.md` | `[non-inference]` |
| P3 | **DS41-VERIFY-2-CPU-MXFP4-NUMA-1** — Determine whether CPU DS41F verify cost can be bent via exact MXFP4 weight-once grouping, zero-copy NPS4 local-first scheduling over interleaved mmap, and CSA2 compression-boundary transactional rollback. | `handoffs/active/cpu-decode-roofline-program.md` | `[non-inference]` |
| P4 | **DS41-VERIFY-3-HYBRID-STATIC-PARITY-1** — Lock static/slow-epoch hot-expert HBM residency + exact CPU cold execution as the sole hybrid arm (closing on-demand PCIe decode paging), harden CAFE-7 parity & graph-safe slot pooling, and build a realistic critical-path HBM scorer. | `handoffs/active/deepseek-v41-flash-evaluation.md` | `[non-inference]` |
| P5 | **DS41-VERIFY-4-COST-CONTROLLER-SPEC-1** — Establish exact, zero-training cost-aware SpecFit & R0/R4 baselines (including np>1 multi-slot and zero-sync constraints) before any trained routing predictor is ever considered. | `handoffs/active/speculative-decoding.md` | `[non-inference]` |
| P6 | **DS41-VERIFY-0-LIVE-COST-CALIB-1** — Produce complete, same-era post-2026-11-29 measured SpecFit cost profiles (d=0..4 + true no-spec) and uncensored >=500-round DS41-CONF.1 calibration traces for both CPU-only and 1x MI210 hybrid lanes. | `handoffs/active/deepseek-v41-flash-evaluation.md` | `[inference]` |
| M1 | 2x MI210 Dual-GPU Hybrid Offload Sensitivity Arm (AdaOffload, MoE-Infinity, fMoE, NEO) | `handoffs/active/deepseek-v41-flash-evaluation.md` | `monitor` (no checkbox) |
| M2 | Trained Auxiliary Routing / Activation Predictors R1-R5 (SpecExperts, SeqMoE Forecaster, MoE-SpAc, ST-MoE) | `handoffs/active/deepseek-v41-flash-evaluation.md` | `monitor` (no checkbox) |
| M3 | Sub-Expert Vertical FFN Splitting & Nested Cross-Precision Storage (MoEpic, PagedMoE) | `handoffs/active/quantization-and-low-bit.md` | `monitor` (no checkbox) |
| K1 | Rejected Lossy / Routing-Altering Mechanisms (PSR, SpecExperts Shortcut, SPICE Surrogates, Fate INT2, SpecMD Dropping, Unguarded FlashMemory Eviction) | `handoffs/active/deepseek-v41-flash-evaluation.md` | `knowledge-only` (no checkbox) |
| K2 | Rejected Weak-Baseline / Non-Applicable Speculative & Accuracy-Inflated Papers (GammaTune, LTD RL, DDD, Specter Quantized-Copy Drafter, ExpertFlow-25, MoE-Beyond) | `handoffs/active/speculative-decoding.md` | `knowledge-only` (no checkbox) |
| K3 | Intel-AMX / PCIe-Only Baselines & Quarantined Operator Draft Anchor (TPP-Nano, CoX-MoE, ExpertFlow-24, Inline DS41-VERIFY Draft) | `handoffs/active/cpu-decode-roofline-program.md` | `knowledge-only` (no checkbox) |

### Safe Concurrency & Execution Sequence
- **Immediate Non-Inference Wave (S2 spare cores / S3, zero benchmark contention):** `P1` (`DS41-VERIFY-0-SPECFIT-AUDIT-1`) + `P3` (`DS41-VERIFY-2-CPU-MXFP4-NUMA-1`) can start in parallel immediately; `P2` (`DS41-VERIFY-1-CENSUS-ORACLE-1`) runs offline over retained `RT-10` traces right after `P1`, feeding `P4` (`HYBRID-STATIC-PARITY`) and `P5` (`COST-CONTROLLER-SPEC`) concurrently.
- **Bounded Inference Calibration Wave (S2 CPU slot + S1 MI210 slot, post-`P1`):** `P6` (`DS41-VERIFY-0-LIVE-COST-CALIB-1`) runs paired `d=0..4` + true no-spec sweeps and `>=500` uncensored `DS41-CONF.1` rounds.

## Detailed Immediate Work Packets (`P1`–`P6`)

### P1 — DS41-VERIFY-0-SPECFIT-AUDIT-1 (`handoffs/active/deepseek-v41-flash-evaluation.md` · `## Tasks`)

- **Project decision:** Repair confirmed live SpecFit depth-4 unreachability & clamped-log bug, charge sunk DSpark draft latency at d=0, pin chat-template date strings (avoiding up to 37.6% false divergence), and extend DS41-CONF.1 calibration harness with uncensored survival metrics.
- **Covered sources & ledger:** intake-3392, intake-3393, intake-3410, intake-3411, intake-3425 (`L01`).
- **Pinned implementation gap:** epyc-llama@32a68f07a src/llama-sync-plan.h:L63-97, common/speculative.cpp:L1602-1622,L2327,L2513-2541, tools/server/server-context.cpp:L43,L92-113; epyc-root@199269dcb scripts/emergency_serve.py:L171-179. — scripts/emergency_serve.py:L177-179 passes 4 SpecFit costs (1.000,1.634,2.917,4.327) with --spec-draft-n-max 4 while llama_specfit_select_depth computes K=min(n_max,n_costs-1)=3, making depth 4 unreachable and masking it via a clamped c4 log; llama_decode(ctx_dft) at speculative.cpp:L2327 runs before SpecFit truncation so d=0 pays sunk draft compute; chat-template date strings are unpinned in parity scripts.
- **Operational change & benefit:** Fail-closed SpecFit cost-table parser/validator + unit tests (d=0..K renewal-rate search with explicit sunk draft accounting and context/concurrency keying) + DS41-CONF.1 uncensored survival/temperature-scaling/entropy calibration harness + pinned template dates. (Eliminates silent mis-indexing of depth 3/4, prevents false parity regressions from dynamic dates, and establishes exact cost-aware calibration prerequisites before live measurements.)
- **Execution & hold conditions:** Offline non-inference code, unit tests, and launcher/registry reconciliation on S3/S2 spare cores (no frozen v11 mutation; experimental branch only).
- **Minimum-rigor controls & sufficiency:** Deterministic unit-test conformance: (1) missing/NaN/non-positive/sparse cost-table fail-closed rejection; (2) depth-4 winning synthetic fixture; (3) explicit d=0 sunk-draft vs true no-spec accounting; (4) LLAMA_SPEC_EXACT finite-temp mode audit; (5) pinned date-string regression test; (6) uncensored survival Brier/log-loss/regret fixture.
- **Stop/promotion rule & broader trigger:** Landed unit tests pass with 0 regressions; if DS41-CONF.1 calibration harness later shows calibrated survival fails to beat position-only + SVIP entropy on live P6 traces, keep confidence truncation disabled. Trigger: None (foundational P0 correctness repair independent of speedup).

```text
- [ ] **DS41-VERIFY-0-SPECFIT-AUDIT-1** [non-inference] Repair the confirmed live SpecFit depth-4 unreachability bug (`epyc-llama@32a68f07a` `src/llama-sync-plan.h:L63-97`, `common/speculative.cpp:L1602-1622,L2513-2541`, `scripts/emergency_serve.py:L171-179` passing 4 costs for `--spec-draft-n-max 4` with clamped `c4` log): enforce fail-closed complete depth-keyed cost profiles `(context_bucket, concurrency, placement)` enumerating all `d=0..K` under long-run renewal rate (`intake-3393`, `intake-3425`), explicitly charge sunk DSpark draft latency (`speculative.cpp:L2327`) when `d=0` is selected, audit `LLAMA_SPEC_EXACT` (`tools/server/server-context.cpp:L43,L92-113`), pin chat-template date strings across all DS41 A/A and parity harnesses (`intake-3411`), and extend `DS41-CONF.1` offline analysis with fixed-depth uncensored survival Brier/log-loss/regret, per-position temperature scaling (`intake-3392`), and draft-entropy (`intake-3410`) comparators.
      · done when: Unit tests pass covering fail-closed SpecFit table validation, depth-4 winning synthetic selection, explicit d=0 sunk-draft accounting, LLAMA_SPEC_EXACT mode audit, pinned chat-template dates, and DS41-CONF.1 survival/temperature/entropy calibration fixtures (zero frozen v11 mutation).
      · gate: none        · inputs: `handoffs/active/deepseek-v41-flash-evaluation.md` `scripts/emergency_serve.py`
```
- **Brief:** `--where epyc-llama:src/llama-sync-plan.h, epyc-llama:common/speculative.cpp, epyc-llama:tools/server/server-context.cpp, epyc-root:scripts/emergency_serve.py` · `--approach` "Replace silent K=min(n_max,n_costs-1) truncation and clamped c4 logging with strict depth-keyed validation and full d=0..K renewal-rate enumeration; add unit tests for missing/invalid tables, depth-4 winner, d=0 sunk draft accounting, pinned date strings, and DS41-CONF.1 survival/entropy/temp-scaling metrics." · `--acceptance` "Verified: Unit tests pass covering fail-closed SpecFit table validation, depth-4 winning synthetic selection, explicit d=0 sunk-draft accounting, LLAMA_SPEC_EXACT mode audit, pinned chat-template dates, and DS41-CONF.1 survival/temperature/entropy calibration fixtures (zero frozen v11 mutation)."

### P2 — DS41-VERIFY-1-CENSUS-ORACLE-1 (`handoffs/active/deepseek-v41-flash-evaluation.md` · `## Tasks`)

- **Project decision:** Quantify exact DS41F verify-route expert-union bytes and upper-bound throughput headroom offline before authorizing any §7 learned routing predictor (EcoSpec cut only 31.4->31.2 experts/layer on DS-V3.1).
- **Covered sources & ledger:** intake-3391, intake-3400, intake-3401, intake-3421, intake-3426 (`L02`).
- **Pinned implementation gap:** epyc-llama@32a68f07a src/models/deepseek41.cpp:L109-111 (hash_layer_count=0; NO hash-routed early layers in V4.1); epyc-inference-research data/c26-campaign-20261130/RT10-DS41F-TRACE-MANIFEST.json. — Draft DS41-VERIFY assumed V4-style hash-routed early layers (overturned by deepseek41.cpp:L109-111 and DeepSeek-V4 report intake-3421), RT-7 reported unweighted object hit rates rather than byte-weighted hit rates (5-20 pp gap in PagedMoE intake-3400), and no offline exact-route oracle bounds attainable SpecFit uplift over context-conditioned C(d,z).
- **Operational change & benefit:** Build offline verify-route census and retrospective optimal-depth oracle (DISCO pattern intake-3426) over retained RT-10 + verify traces across all 40 learned MoE trunk layers using exact per-layer byte unions, concurrent CPU+GPU contention fits (AdaOffload intake-3401), and renewal-rate replay. (Prevents wasted ML/predictor engineering if expert-union variance yields <5% held-out gain (EcoSpec warning), while generating exact occupancy (m=1..8) and byte-weighted residency tables needed by P3 and P4.)
- **Execution & hold conditions:** Fully offline non-inference Python analysis over retained RT-10 / C26 traces first; optional live verify-route diagnostic tap capture gated behind P6.
- **Minimum-rigor controls & sufficiency:** Six-control offline replay floor: (1) prompt/domain/chronological holdout split (zero leakage); (2) matched byte accounting vs null uniform top-6/384; (3) counterfactual prefix timing via calibrated replay (never naive slicing); (4) renewal-rate denominator (total committed / total wall); (5) concurrent DDR5 contention penalty; (6) >5% held-out uplift stop/go gate above context-conditioned C(d,z).
- **Stop/promotion rule & broader trigger:** GO to M2 learned predictors ONLY if held-out exact-route oracle clears >5% renewal-rate gain beyond context-conditioned C(d,z) after conservative predictor overhead; otherwise close predictor research and retain traces for P3/P4. Trigger: M2 (learned R2/R3/R4 routing predictors) stays dormant unless this oracle clears >5% held-out uplift.

```text
- [ ] **DS41-VERIFY-1-CENSUS-ORACLE-1** [non-inference] Build the offline DS41F verify-route census and exact-route oracle over retained `RT-10` traces (`epyc-inference-research/data/c26-campaign-20261130/`) covering all 40 learned MoE trunk layers uniformly (correcting the overturned V4 hash-routed-layer premise per `deepseek41.cpp:L109-111` and `intake-3421`): compute per-layer expert-union curves `U_l(r)`, `m=1..8` occupancy histograms, byte-weighted (not object-count, per `intake-3400`) residency hit rates, concurrent-contention cost fits (`intake-3401`), and a retrospective optimal-depth upper bound (`intake-3426`) comparing no-spec, context-conditioned `C(d,z)`, and exact-route oracle under renewal rate (`intake-3391` warns DS-V3.1 union variance was ~1% bytes).
      · done when: Offline script produces `DS41-VERIFY-CENSUS-bytes-ledger.json` and `DS41-VERIFY-ORACLE.json` on prompt/domain holdout splits with <5% cost residual (or explicit residual accounting) and a clear GO/NO-GO verdict on the >5% held-out uplift gate for learned routing predictors.
      · gate: DS41-VERIFY-0-SPECFIT-AUDIT-1        · inputs: `handoffs/active/deepseek-v41-flash-evaluation.md` `repos/epyc-inference-research/scripts/benchmark/moe_cache_keep_eldr.py`
```
- **Brief:** `--where epyc-inference-research:scripts/benchmark/, epyc-inference-research:data/c26-campaign-20261130/` · `--approach` "Consume retained RT-10/RT-6/RT-7 artifacts uniformly across all 40 learned DS41F MoE layers (zero hash-layer assumption), restate residency as byte-weighted hits, fit global/context/oracle cost models with concurrent DDR5 contention, and compute retrospective optimal-depth renewal-rate headroom." · `--acceptance` "Verified: Offline script produces `DS41-VERIFY-CENSUS-bytes-ledger.json` and `DS41-VERIFY-ORACLE.json` on prompt/domain holdout splits with <5% cost residual (or explicit residual accounting) and a clear GO/NO-GO verdict on the >5% held-out uplift gate for learned routing predictors."

### P3 — DS41-VERIFY-2-CPU-MXFP4-NUMA-1 (`handoffs/active/cpu-decode-roofline-program.md` · `## cpu-decode-roofline-program`)

- **Project decision:** Determine whether CPU DS41F verify cost can be bent via exact MXFP4 weight-once grouping, zero-copy NPS4 local-first scheduling over interleaved mmap, and CSA2 compression-boundary transactional rollback.
- **Covered sources & ledger:** intake-3395, intake-3405, intake-3406, intake-3411, intake-3421, intake-3428 (`L03`).
- **Pinned implementation gap:** epyc-llama@32a68f07a ggml/src/ggml-cpu/ggml-cpu.c:L4500-4512 (GGML_IQK_MXFP4 ne[1]<=4), L6022,L8562-8564 (WSUM_FOLD), src/models/deepseek41.cpp:L695-712,L1183. — Live grounding showed GGML_IQK_MXFP4=1 has an ne[1]<=4 branch without proven weight-once expert weight reuse and WSUM_FOLD default-on status is contradictory; RT-6 placement replay lacks HiNa-MoE's zero-copy local-page-affinity arm over existing 96T interleaved mmap; CSA2 partial-acceptance rollback across compression boundaries lacks explicit unit tests.
- **Operational change & benefit:** Audit and microbench MXFP4 MUL_MAT_ID weight-once reuse + batch-invariance across the ne[1]<=4 switch (intake-3411/3421) + resolve WSUM_FOLD default + add HiNa-MoE zero-copy local-first interleave arm (intake-3395) to RT-6 replay + add TreeSD-DS4 branch-isolated CSA2 compression-boundary rollback unit tests (intake-3406; keeping MRCR dense-retrieval guard against FlashMemory's 76%->48% collapse, intake-3405). (Targets real CPU DDR5-5600 byte reuse and NPS4 cross-node traffic without a 269 GiB duplicate repack, while hardening speculative rollback correctness on DS41F CSA2 long context.)
- **Execution & hold conditions:** Offline code audit, RT-6 placement replay, and synthetic CPU kernel/rollback unit tests first (zero 96T production contention); live S2 EPYC 9655 timed microbench gated behind S2 CPU slot + preflight_membw.sh.
- **Minimum-rigor controls & sufficiency:** Deterministic conformance + microbench rigor: (1) trace-driven m=1..8 occupancy microbench (not all-same-expert synthetic); (2) batch-invariance bit-parity check across ne[1]<=4 switch; (3) /proc/numa_maps verification on MXFP4 17-byte page crossings; (4) CSA2 partial/zero/EOS rollback bit-parity vs serial replay; (5) no regression to plain decode; (6) >=2% isolated / >=5% E2E keep rule.
- **Stop/promotion rule & broader trigger:** If MUL_MAT_ID audit proves weight-once reuse is already active near unique-byte floor and NPS4 remote-access fraction is negligible, close pure CPU streaming/placement levers and focus on P4/P5. Trigger: Module-based host buffering (MoE-Gen, intake-3428) enters live testing ONLY if trace-driven occupancy shows >15% batchable expert overlap at np>=4 without violating interactive latency SLO.

```text
- [ ] **DS41-VERIFY-2-CPU-MXFP4-NUMA-1** [non-inference] Audit and harden exact CPU DS41F verification paths (`epyc-llama@32a68f07a`): (1) inspect `GGML_IQK_MXFP4=1` (`ggml-cpu.c:L4500-4512`) and `WSUM_FOLD` (`L6022,L8562-8564`) to verify weight-once expert streaming across `m=1..8` real trace occupancies and test batch-invariance across the `ne[1]<=4` kernel switch (`intake-3411`, `intake-3421`); (2) add a zero-copy `HiNa-MoE` local-page-affinity arm (`intake-3395`, keeping 96T interleaved mmap with zero 269 GiB repack and verifying MXFP4 17-byte page-boundary `/proc` NUMA maps) to `RT-6` placement replay; and (3) add `TreeSD-DS4`-style branch-isolated CSA2 compression-boundary rollback unit tests (`intake-3406`, preserving dense-retrieval MRCR parity against `intake-3405` eviction loss).
      · done when: Audit report + offline tests pass verifying exact MXFP4 weight-once/WSUM_FOLD behavior and ne[1]<=4 batch invariance, RT-6 replay outputs NPS4 local-first vs interleave remote-traffic metrics, and CSA2 compression-boundary partial-acceptance rollback matches serial replay bit-for-bit.
      · gate: none        · inputs: `handoffs/active/cpu-decode-roofline-program.md` `repos/epyc-inference-research/tests/test_rt6_rt7_replay.py`
```
- **Brief:** `--where epyc-llama:ggml/src/ggml-cpu/ggml-cpu.c, epyc-llama:src/models/deepseek41.cpp, epyc-inference-research:tests/test_rt6_rt7_replay.py` · `--approach` "Trace GGML_IQK_MXFP4 ne[1]<=4 weight loads and WSUM_FOLD default flags, add a batch-invariance unit test across m=1..8, extend test_rt6_rt7_replay.py with HiNa-MoE zero-copy local-first interleave scoring, and add CSA2 partial-acceptance compression-boundary rollback tests." · `--acceptance` "Verified: Audit report + offline tests pass verifying exact MXFP4 weight-once/WSUM_FOLD behavior and ne[1]<=4 batch invariance, RT-6 replay outputs NPS4 local-first vs interleave remote-traffic metrics, and CSA2 compression-boundary partial-acceptance rollback matches serial replay bit-for-bit."

### P4 — DS41-VERIFY-3-HYBRID-STATIC-PARITY-1 (`handoffs/active/deepseek-v41-flash-evaluation.md` · `## Tasks`)

- **Project decision:** Lock static/slow-epoch hot-expert HBM residency + exact CPU cold execution as the sole hybrid arm (closing on-demand PCIe decode paging), harden CAFE-7 parity & graph-safe slot pooling, and build a realistic critical-path HBM scorer.
- **Covered sources & ledger:** intake-3394, intake-3396, intake-3397, intake-3398, intake-3399, intake-3400, intake-3401, intake-3411, intake-3414, intake-3415, intake-3418 (`L04`).
- **Pinned implementation gap:** epyc-inference-research scripts/benchmark/moe_cache_keep_eldr.py; handoffs/active/deepseek-v41-flash-evaluation.md:L51-85 (C24-MOE-CACHE-CPUSHARE-SMOKE, MOE-CACHE-RANKSERVE-1). — Seven independent papers prove on-demand PCIe expert transfer (~783 us vs ~35-39 us DDR5, ~21-use break-even) loses at DS41 decode; CAFE-7 lacks a split route-pinned vs free-route KLD parity contract (IsoMoE intake-3394 proved rounding flips 15.8% of MoE routes), direct-packed MXFP4 check (PagedMoE intake-3400), and graph-safe fixed-address slot pool (SeqMoE intake-3418); existing offline scorer lacks concurrent CPU+GPU contention and sublinear CPU scaling (Apex Fig. 3c intake-3397).
- **Operational change & benefit:** Upgrade moe_cache_keep_eldr.py with concurrent critical-path max(CPU, GPU+copy) per-HBM-byte scoring + MoEpic local-exchange with rollback (intake-3397/3398/3399/3401/3415) + author CAFE-7 exactness & SeqMoE fixed-address HBM slot-pool spec (route-pinned exactness with -ffp-contract=off & fixed top-6 merge order + free-route KLD gate + direct-packed MXFP4 read check; warning against CoX-MoE micro-batch expert re-reads, intake-3396). (Prevents silent free-route parity blowups, avoids PCIe dynamic-cache regressions (like C24's 9.32 vs 12.78 tok/s loss), preserves HIP graph capture, and replaces optimistic 1.73x linear ceilings with measured critical-path sizing.)
- **Execution & hold conditions:** Offline non-inference scorer upgrade + CAFE-7 kernel/parity specification now; MI210 resident MXFP4 kernel benchmark gated to S1 MI210 slot.
- **Minimum-rigor controls & sufficiency:** Six-control offline/parity rigor: (1) equal-HBM budget accounting via MemoryBill (no double-counting GPU layers/DSpark/KV); (2) route-pinned exact parity + free-route KLD split; (3) direct-packed MXFP4 read witness (no BF16 staging); (4) fixed top-6 merge order + PCIe activation-transfer pricing; (5) concurrent CPU+GPU DDR5 contention term; (6) held-out domain/chronological hot-set stationarity.
- **Stop/promotion rule & broader trigger:** If offline critical-path scorer shows <1.05x net speedup at realistic residual MI210 HBM (4-24 GiB after DSpark/KV/attention) or CAFE-7 parity/overhead fails, retain whole-layer -ncmoe static placement. Trigger: M1 (2x MI210 dual-GPU sensitivity) opens ONLY after 2nd MI210 installation and single-MI210 CAFE-7 + static hot-expert validation.

```text
- [ ] **DS41-VERIFY-3-HYBRID-STATIC-PARITY-1** [non-inference] Upgrade `epyc-inference-research/scripts/benchmark/moe_cache_keep_eldr.py` and the `CAFE-7` MI210 contract for static/slow-epoch hot-expert HBM residency with exact CPU cold execution (closing on-demand PCIe decode transfer given the ~20-22x PCIe-vs-DDR5 penalty and ~21-use break-even in `intake-3397`, `intake-3401`, `intake-3414`): (1) score per-HBM-byte critical-path savings `max(CPU, GPU+copy)` with concurrent CPU+GPU DDR5 contention (`intake-3401`, `intake-3415`), byte-weighted hit rates (`intake-3400`), sublinear CPU scaling check (`intake-3397` Fig. 3c), `MoEpic` local-exchange rollback (`intake-3399`), and `CoX-MoE` micro-batch re-read guard (`intake-3396`); and (2) specify `CAFE-7` split parity (`IsoMoE` `intake-3394` & `CrossArch-Det` `intake-3411`: route-pinned exactness with `-ffp-contract=off` and fixed top-6 merge order + free-route KLD gate), direct-packed MXFP4 read witness (`intake-3400`), and `SeqMoE` fixed-address HBM slot pool with ID-to-slot indirection (`intake-3418`) to preserve HIP graph capture.
      · done when: Updated `moe_cache_keep_eldr.py` + unit tests emit equal-HBM static-vs-whole-layer critical-path rankings on held-out DS41 traces (accounting for concurrent DDR5 contention and residual VRAM), and the `CAFE-7` split-parity + direct-MXFP4 + fixed-slot-pool spec/test harness passes offline.
      · gate: DS41-VERIFY-1-CENSUS-ORACLE-1        · inputs: `repos/epyc-inference-research/scripts/benchmark/moe_cache_keep_eldr.py` `repos/epyc-inference-research/tests/test_moe_cache_keep_eldr.py`
```
- **Brief:** `--where epyc-inference-research:scripts/benchmark/moe_cache_keep_eldr.py, epyc-inference-research:tests/test_moe_cache_keep_eldr.py` · `--approach` "Add concurrent max(CPU, GPU+copy) critical-path byte-weighted scoring and MoEpic local-exchange optimizer to moe_cache_keep_eldr.py; define CAFE-7 split route-pinned/free-route KLD parity, direct-packed MXFP4 witness, and SeqMoE fixed-address HBM slot-pool indirection tests." · `--acceptance` "Verified: Updated `moe_cache_keep_eldr.py` + unit tests emit equal-HBM static-vs-whole-layer critical-path rankings on held-out DS41 traces (accounting for concurrent DDR5 contention and residual VRAM), and the `CAFE-7` split-parity + direct-MXFP4 + fixed-slot-pool spec/test harness passes offline."

### P5 — DS41-VERIFY-4-COST-CONTROLLER-SPEC-1 (`handoffs/active/speculative-decoding.md` · `## speculative-decoding-mtp-refresh`)

- **Project decision:** Establish exact, zero-training cost-aware SpecFit & R0/R4 baselines (including np>1 multi-slot and zero-sync constraints) before any trained routing predictor is ever considered.
- **Covered sources & ledger:** intake-3404, intake-3408, intake-3417, intake-3419, intake-3420, intake-3425, intake-3427, intake-3429, intake-3430 (`L05`).
- **Pinned implementation gap:** epyc-llama@32a68f07a src/llama-sync-plan.h:L63-97, common/speculative.cpp:L2513-2541; handoffs/active/speculative-decoding.md. — Current SpecFit uses one static 1D cost array with no np>1 batch awareness (AdaSpec intake-3408), no d=0 sunk-draft goodput comparator (TurboSpec intake-3425 omits d=0), no zero-training R0 spatio-temporal history baseline (intake-3429/3430/3404), and no zero-training Fate next-layer router baseline (intake-3420) for R4; papers like ExpertFlow/MoE-Beyond used misleading binary all-inactive accuracy.
- **Operational change & benefit:** Implement offline SpecFit controller simulation comparing exact-routing-only zero-training baselines: TurboSpec+d=0 non-linear renewal controller, AdaSpec per-request np>1 depth scheduler, R0 EWMA/ST-MoE history cost lookup, and Fate zero-training next-layer router probe (scored strictly on top-k recall/F1, byte-union MAE, and renewal-rate regret; zero extra device syncs per DDD intake-3427). (Captures most low-hanging cost-aware scheduling wins with zero ML training, zero routing approximation, and near-zero latency overhead, while setting a rigorous floor for M2.)
- **Execution & hold conditions:** Fully offline non-inference Python simulation/replay using P2 census outputs; live runtime wiring gated behind P6 measured cost curves.
- **Minimum-rigor controls & sufficiency:** Six-control replay rigor: (1) strict exact target routing & sampler preservation; (2) chronological + domain holdout; (3) renewal-rate throughput + p95 latency/SLO; (4) top-k recall/F1 + byte-weighted cost MAE (banning binary yes/no accuracy); (5) explicit sync & controller latency overhead budget; (6) fallback to corrected average-cost SpecFit / true no-spec under uncertainty.
- **Stop/promotion rule & broader trigger:** Adopt the winning zero-training controller into runtime SpecFit ONLY if held-out replay shows >=5% renewal-rate uplift over corrected static SpecFit with <0.5 ms controller overhead; reject any learned R1-R5 predictor that fails to beat both R0 and Fate + P2's >5% oracle gate. Trigger: M2 trained auxiliary predictors stay dormant unless P2 oracle + P5 zero-training ceiling both demonstrate >5% residual recoverable uplift.

```text
- [ ] **DS41-VERIFY-4-COST-CONTROLLER-SPEC-1** [non-inference] Build an offline exact-routing-only SpecFit controller & zero-training baseline benchmark over `DS41-VERIFY-1-CENSUS-ORACLE-1` traces comparing: (1) `TurboSpec` goodput control (`intake-3425`) extended with `d=0` sunk-draft vs true no-spec comparison and non-linear expert-union cost; (2) `AdaSpec` multi-slot `np>1` per-request depth scheduling (`intake-3408`); (3) `R0` sliding-window/EWMA + `ST-MoE` spatio-temporal route-history cost estimation (`intake-3404`, `intake-3429`, `intake-3430`); and (4) `Fate` zero-training next-layer router probe (`intake-3420`, excluding lossy INT2 fallback) as the mandatory `R4` floor, enforcing zero extra per-step syncs (`intake-3427`) and top-k recall/F1 + renewal-rate regret metrics (banning inflated binary accuracy per `intake-3417`, `intake-3419`).
      · done when: Offline controller simulation + unit tests report held-out renewal-rate throughput, p95 latency, depth-choice regret, and controller overhead across all 4 zero-training baselines vs corrected static SpecFit and no-spec, issuing a GO/NO-GO verdict before any runtime or trained-predictor work.
      · gate: DS41-VERIFY-1-CENSUS-ORACLE-1        · inputs: `handoffs/active/speculative-decoding.md` `handoffs/active/deepseek-v41-flash-evaluation.md`
```
- **Brief:** `--where epyc-inference-research:scripts/benchmark/, epyc-llama:src/llama-sync-plan.h` · `--approach` "Implement a deterministic offline SpecFit replay harness over DS41-VERIFY-1 traces benchmarking TurboSpec+d=0, AdaSpec np>1, R0 EWMA/ST-MoE history lookup, and Fate zero-training router probe under exact routing and renewal-rate regret." · `--acceptance` "Verified: Offline controller simulation + unit tests report held-out renewal-rate throughput, p95 latency, depth-choice regret, and controller overhead across all 4 zero-training baselines vs corrected static SpecFit and no-spec, issuing a GO/NO-GO verdict before any runtime or trained-predictor work."

### P6 — DS41-VERIFY-0-LIVE-COST-CALIB-1 (`handoffs/active/deepseek-v41-flash-evaluation.md` · `## Tasks`)

- **Project decision:** Produce complete, same-era post-2026-11-29 measured SpecFit cost profiles (d=0..4 + true no-spec) and uncensored >=500-round DS41-CONF.1 calibration traces for both CPU-only and 1x MI210 hybrid lanes.
- **Covered sources & ledger:** intake-3392, intake-3393, intake-3401, intake-3410, intake-3411, intake-3425 (`L06`).
- **Pinned implementation gap:** epyc-llama@32a68f07a (production-consolidated-v11); scripts/emergency_serve.py:L171-187 (hybrid -ncmoe 37 -t 16). — Historical C27-r17 cost curve omitted depth 3, mixed 16T emergency hybrid with historical 96T C26 numbers, never separated d=0 sunk draft from true no-spec, and DS41-CONF.1 has remained deferred without fixed-depth uncensored traces.
- **Operational change & benefit:** Run bounded paired calibration sweeps on experimental v11-based build after P1 lands: measure every depth d=0,1,2,3,4 plus true no-spec at d1k and d32k under pinned chat-template dates (intake-3411) and preflight_membw.sh, separately for CPU-only (48T/96T) and Hybrid (MI210 + 16T/48T), logging >=500 uncensored rounds for DS41-CONF.1. (Replaces broken 4-element SpecFit tables and mismatched historical baselines with exact same-era cost curves and real survival probabilities to drive P2/P4/P5 decisions.)
- **Execution & hold conditions:** Bounded inference calibration run gated behind P1 landing and respective S2 (CPU) / S1 (MI210) hardware slots under region-lock + preflight_membw.sh; zero frozen v11 binary mutation.
- **Minimum-rigor controls & sufficiency:** Six-control empirical floor: (1) preflight_membw.sh & clock/thermal receipt; (2) pinned chat-template dates & fixed seeds; (3) matched prompt/domain holdout splits; (4) separate true no-spec vs d=0-with-sunk-draft vs d=1..4 arms; (5) uncensored fixed-depth exposure logging (>=500 rounds); (6) stop-on-futility if CPU-only DSpark fails to beat true no-spec at every depth d=1..4.
- **Stop/promotion rule & broader trigger:** Stop-on-answer once complete d=0..4 + no-spec cost profiles (CV <=4%) and >=500 uncensored calibration rounds are recorded; stop-on-futility for CPU-only DSpark if all depths d=1..4 regress vs true no-spec by >3% across all prompt domains. Trigger: Feeds directly into P2 live-trace validation and P5 live runtime wiring.

```text
- [ ] **DS41-VERIFY-0-LIVE-COST-CALIB-1** [inference] Run a bounded same-era (`preflight_membw.sh`, pinned chat-template dates per `intake-3411`) SpecFit & `DS41-CONF.1` calibration sweep on an experimental post-`v11` build (`DS41-VERIFY-0-SPECFIT-AUDIT-1`): measure every depth `d=0,1,2,3,4` plus true no-spec (without draft compute) at `d1k` and `d32k` separately on **CPU-only (S2 48T/96T)** and **Hybrid (S1 MI210 + 16T/48T)**, collecting `>=500` uncensored fixed-depth verify rounds (`p_min=0`) to calibrate native DSpark confidence vs position-only, temperature-scaled (`intake-3392`), and draft-entropy (`intake-3410`) survival curves under renewal rate (`intake-3393`, `intake-3425`).
      · done when: Signed calibration JSON records complete `d=0..4` + true no-spec ms tables (CV <=4%) for both CPU-only and hybrid recipes plus >=500-round uncensored `DS41-CONF.1` Brier/log-loss/regret report, with a clear stop-on-futility verdict for CPU-only speculation.
      · gate: DS41-VERIFY-0-SPECFIT-AUDIT-1        · inputs: `handoffs/active/deepseek-v41-flash-evaluation.md` `scripts/emergency_serve.py`
```
- **Brief:** `--where epyc-inference-research:scripts/benchmark/, epyc-root:scripts/emergency_serve.py` · `--approach` "Execute paired d=0..4 + true no-spec depth sweeps under region-lock and preflight_membw.sh with pinned template dates for CPU-only and 1x MI210 hybrid tracks, then log >=500 uncensored fixed-depth verify rounds for DS41-CONF.1 survival calibration." · `--acceptance` "Verified: Signed calibration JSON records complete `d=0..4` + true no-spec ms tables (CV <=4%) for both CPU-only and hybrid recipes plus >=500-round uncensored `DS41-CONF.1` Brier/log-loss/regret report, with a clear stop-on-futility verdict for CPU-only speculation."

## Dormant Monitors (`M1`–`M3`) & Knowledge-Only Closures (`K1`–`K3`)

- **M1 (`monitor` · `handoffs/active/deepseek-v41-flash-evaluation.md`):** 2x MI210 Dual-GPU Hybrid Offload Sensitivity Arm (AdaOffload, MoE-Infinity, fMoE, NEO) (intake-3401, intake-3413, intake-3422, intake-3423). *Trigger:* Trigger ONLY after second MI210 is installed, host PCIe switch topology is verified (bandwidth doubles only across separate switches), and single-MI210 static hot-expert baseline (P4) completes. *Basis:* Closed as dormant monitor: second MI210 is not yet installed; single-MI210 static hot-expert + CPU cold path takes precedence (P4).
- **M2 (`monitor` · `handoffs/active/deepseek-v41-flash-evaluation.md`):** Trained Auxiliary Routing / Activation Predictors R1-R5 (SpecExperts, SeqMoE Forecaster, MoE-SpAc, ST-MoE) (intake-3402, intake-3404, intake-3418, intake-3430). *Trigger:* Trigger ONLY if P2 offline exact-route oracle clears >5% held-out renewal-rate uplift beyond context-conditioned C(d,z) AND P5 zero-training R0/Fate baselines leave >5% recoverable gap net of predictor overhead. *Basis:* Closed as dormant monitor: EcoSpec (intake-3391) showed ~1% expert-union byte variance on DeepSeek-V3.1 and SpecMD (intake-3416) showed higher route recall did not guarantee faster caching; oracle headroom must be proven first.
- **M3 (`monitor` · `handoffs/active/quantization-and-low-bit.md`):** Sub-Expert Vertical FFN Splitting & Nested Cross-Precision Storage (MoEpic, PagedMoE) (intake-3399, intake-3400). *Trigger:* Trigger ONLY if whole-expert static HBM residency hits severe fragmentation at small residual budgets (4-16 GiB) or operator explicitly authorizes a lossy nested-precision tier. *Basis:* Closed as dormant monitor: DS41F currently targets exact MXFP4 semantics and whole-expert static placement; PagedMoE dynamic precision is lossy and SSD-to-DRAM driven.
- **K1 (`knowledge-only` · `handoffs/active/deepseek-v41-flash-evaluation.md`):** Rejected Lossy / Routing-Altering Mechanisms (PSR, SpecExperts Shortcut, SPICE Surrogates, Fate INT2, SpecMD Dropping, Unguarded FlashMemory Eviction) (intake-3402, intake-3403, intake-3405, intake-3414, intake-3416, intake-3420). *Basis:* Closed as knowledge-only / declined mechanism: altering MoE routing or substituting low-rank/INT2 experts violates DS41-VERIFY's exact target semantics (SPICE lost 3.0-3.5 pts GSM8K; FlashMemory dropped 76%->48% on MRCR). Portable exact scheduling/cost pieces are already extracted into P3/P4/P5.
- **K2 (`knowledge-only` · `handoffs/active/speculative-decoding.md`):** Rejected Weak-Baseline / Non-Applicable Speculative & Accuracy-Inflated Papers (GammaTune, LTD RL, DDD, Specter Quantized-Copy Drafter, ExpertFlow-25, MoE-Beyond) (intake-3393, intake-3407, intake-3409, intake-3417, intake-3419, intake-3427). *Basis:* Closed as knowledge-only: GammaTune benchmarks against average of depths 1-24 with no cost model; Specter requires a full quantized target copy as drafter (inapplicable to DSpark); ExpertFlow/MoE-Beyond report inflated all-inactive binary accuracy (~98.4% trivial on 6/384) and simulator-only numbers; DDD real gain is +4% with sync-per-check overhead. Extracted methodological lessons (renewal rate, sync budget, lookahead bound) are preserved in P1/P4/P5.
- **K3 (`knowledge-only` · `handoffs/active/cpu-decode-roofline-program.md`):** Intel-AMX / PCIe-Only Baselines & Quarantined Operator Draft Anchor (TPP-Nano, CoX-MoE, ExpertFlow-24, Inline DS41-VERIFY Draft) (intake-3390, intake-3396, intake-3412, intake-3424). *Basis:* Closed as knowledge-only: TPP-Nano is Intel AMX BF16-only (no Zen5 MXFP4/int8 decode eval); CoX-MoE targets AMX offline batching (micro-batch re-read caution captured in P4); ExpertFlow-24 relies on PCIe dynamic prefetch; intake-3390 is the operator's inline draft handoff (`stage1-unverified`), whose verified actionable items are independently grounded in P1-P6 via dive-verified intake-3391..3430 and live epyc-llama@32a68f07a.

## Complete recommendation mapping

| Ledger row | Source or review | Retained recommendation | Terminal plan mapping |
|---|---|---|---|
| L01 | intake-3392, intake-3393, intake-3410, intake-3411, intake-3425 | Repair confirmed live SpecFit depth-4 unreachability & clamped-log bug, charge sunk DSpark draft latency at d=0, pin chat-template date strings (avoiding up to 37.6% false divergence), and extend DS41-CONF.1 calibration harness with uncensored survival metrics. | P1 DS41-VERIFY-0-SPECFIT-AUDIT-1 |
| L02 | intake-3391, intake-3400, intake-3401, intake-3421, intake-3426 | Quantify exact DS41F verify-route expert-union bytes and upper-bound throughput headroom offline before authorizing any §7 learned routing predictor (EcoSpec cut only 31.4->31.2 experts/layer on DS-V3.1). | P2 DS41-VERIFY-1-CENSUS-ORACLE-1 |
| L03 | intake-3395, intake-3405, intake-3406, intake-3411, intake-3421, intake-3428 | Determine whether CPU DS41F verify cost can be bent via exact MXFP4 weight-once grouping, zero-copy NPS4 local-first scheduling over interleaved mmap, and CSA2 compression-boundary transactional rollback. | P3 DS41-VERIFY-2-CPU-MXFP4-NUMA-1 |
| L04 | intake-3394, intake-3396, intake-3397, intake-3398, intake-3399, intake-3400, intake-3401, intake-3411, intake-3414, intake-3415, intake-3418 | Lock static/slow-epoch hot-expert HBM residency + exact CPU cold execution as the sole hybrid arm (closing on-demand PCIe decode paging), harden CAFE-7 parity & graph-safe slot pooling, and build a realistic critical-path HBM scorer. | P4 DS41-VERIFY-3-HYBRID-STATIC-PARITY-1 |
| L05 | intake-3404, intake-3408, intake-3417, intake-3419, intake-3420, intake-3425, intake-3427, intake-3429, intake-3430 | Establish exact, zero-training cost-aware SpecFit & R0/R4 baselines (including np>1 multi-slot and zero-sync constraints) before any trained routing predictor is ever considered. | P5 DS41-VERIFY-4-COST-CONTROLLER-SPEC-1 |
| L06 | intake-3392, intake-3393, intake-3401, intake-3410, intake-3411, intake-3425 | Produce complete, same-era post-2026-11-29 measured SpecFit cost profiles (d=0..4 + true no-spec) and uncensored >=500-round DS41-CONF.1 calibration traces for both CPU-only and 1x MI210 hybrid lanes. | P6 DS41-VERIFY-0-LIVE-COST-CALIB-1 |
| L07 | intake-3401, intake-3413, intake-3422, intake-3423 | Monitor 2x MI210 Dual-GPU Hybrid Offload Sensitivity Arm (AdaOffload, MoE-Infinity, fMoE, NEO) | M1 |
| L08 | intake-3402, intake-3404, intake-3418, intake-3430 | Monitor Trained Auxiliary Routing / Activation Predictors R1-R5 (SpecExperts, SeqMoE Forecaster, MoE-SpAc, ST-MoE) | M2 |
| L09 | intake-3399, intake-3400 | Monitor Sub-Expert Vertical FFN Splitting & Nested Cross-Precision Storage (MoEpic, PagedMoE) | M3 |
| L10 | intake-3402, intake-3403, intake-3405, intake-3414, intake-3416, intake-3420 | Record Rejected Lossy / Routing-Altering Mechanisms (PSR, SpecExperts Shortcut, SPICE Surrogates, Fate INT2, SpecMD Dropping, Unguarded FlashMemory Eviction) as knowledge-only / declined | K1 |
| L11 | intake-3393, intake-3407, intake-3409, intake-3417, intake-3419, intake-3427 | Record Rejected Weak-Baseline / Non-Applicable Speculative & Accuracy-Inflated Papers (GammaTune, LTD RL, DDD, Specter Quantized-Copy Drafter, ExpertFlow-25, MoE-Beyond) as knowledge-only / declined | K2 |
| L12 | intake-3390, intake-3396, intake-3412, intake-3424 | Record Intel-AMX / PCIe-Only Baselines & Quarantined Operator Draft Anchor (TPP-Nano, CoX-MoE, ExpertFlow-24, Inline DS41-VERIFY Draft) as knowledge-only / declined | K3 |

## Stage-3 filing payload

```json
{
  "format_version": 2,
  "entry_updates": [
    {
      "id": "intake-3390",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "DS41-VERIFY Stage-3 K3: inline operator draft quarantined as stage1-unverified; every grounded mechanism independently routed to P1-P6 via dive-verified intake-3391..3430 + live epyc-llama@32a68f07a."
      ]
    },
    {
      "id": "intake-3391",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/deepseek-v41-flash-evaluation.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "DS41-VERIFY Stage-3 P2: EcoSpec ~1% DS-V3.1 expert-union reduction enforces >5% offline oracle headroom gate before any §7 predictor."
      ]
    },
    {
      "id": "intake-3392",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/deepseek-v41-flash-evaluation.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "DS41-VERIFY Stage-3 P1/P6: SpecBound per-position temperature scaling added as DS41-CONF.1 calibration baseline (noting missing calibration metrics in paper)."
      ]
    },
    {
      "id": "intake-3393",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/deepseek-v41-flash-evaluation.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "DS41-VERIFY Stage-3 P1/P6/K2: LTD throughput-over-acceptance & context-keyed cost curve adopted under renewal rate; RL policy declined in K2."
      ]
    },
    {
      "id": "intake-3394",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/deepseek-v41-flash-evaluation.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "DS41-VERIFY Stage-3 P4: IsoMoE 15.8% CPU/GPU routing divergence drives CAFE-7 split route-pinned exactness (-ffp-contract=off, fixed top-6 merge) + free-route KLD gate."
      ]
    },
    {
      "id": "intake-3395",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/cpu-decode-roofline-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "DS41-VERIFY Stage-3 P3: HiNa-MoE zero-copy local-first scheduling over interleaved mmap added to RT-6 NPS4 placement replay (AMX kernel skipped)."
      ]
    },
    {
      "id": "intake-3396",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/deepseek-v41-flash-evaluation.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "DS41-VERIFY Stage-3 P4/K3: CoX-MoE micro-batch expert re-read warning & Eq. 7-9 cost model folded into P4; AMX offline batching closed in K3."
      ]
    },
    {
      "id": "intake-3397",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/deepseek-v41-flash-evaluation.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "DS41-VERIFY Stage-3 P4: CollabMoE/Apex max(CPU, GPU+copy) model & Fig. 3c sublinear CPU scaling (-19% time for -31pp share) temper §6.1 ceiling."
      ]
    },
    {
      "id": "intake-3398",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/deepseek-v41-flash-evaluation.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "DS41-VERIFY Stage-3 P4: DALI solver overhead evidence (55% exact / 4.5% greedy) locks placement optimization strictly offline."
      ]
    },
    {
      "id": "intake-3399",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/deepseek-v41-flash-evaluation.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "DS41-VERIFY Stage-3 P4/M3: MoEpic per-layer local-exchange optimizer with rollback folded into P4; vertical FFN splitting monitored in M3."
      ]
    },
    {
      "id": "intake-3400",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/deepseek-v41-flash-evaluation.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "DS41-VERIFY Stage-3 P2/P4/M3: PagedMoE 5-20 pp object-vs-byte hit gap & direct-packed MXFP4 read witness folded into P2/P4 (lossy dynamic precision in M3; haiku flagged 79x vs 3.94-8.79x discrepancy)."
      ]
    },
    {
      "id": "intake-3401",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/deepseek-v41-flash-evaluation.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "DS41-VERIFY Stage-3 P2/P4/P6/M1: AdaOffload concurrent CPU+GPU DDR5 contention cost model adopted in P2/P4/P6; 2x MI210 sensitivity monitored in M1."
      ]
    },
    {
      "id": "intake-3402",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "DS41-VERIFY Stage-3 M2/K1: SpecExperts execution shortcut rejected in K1 (violates exact routing); hidden-state prefetching deferred to M2 pending P2 oracle."
      ]
    },
    {
      "id": "intake-3403",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "DS41-VERIFY Stage-3 K1: Prefetch-Steered Routing cache-biased routing bonus violates DS41-VERIFY exact target semantics invariant."
      ]
    },
    {
      "id": "intake-3404",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "DS41-VERIFY Stage-3 P5/M2: MoE-SpAc historical activation utility baseline folded into P5 R0 evaluation; async prefetch deferred to M2."
      ]
    },
    {
      "id": "intake-3405",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/cpu-decode-roofline-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "DS41-VERIFY Stage-3 P3/K1: FlashMemory-DS4 76%->48% MRCR drop enforces dense-retrieval parity guard in P3; unguarded eviction declined in K1."
      ]
    },
    {
      "id": "intake-3406",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/cpu-decode-roofline-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "DS41-VERIFY Stage-3 P3: TreeSD-DS4 branch-isolated CSA2 scratch & atomic accepted-path commit folded into P3 compression-boundary rollback tests."
      ]
    },
    {
      "id": "intake-3407",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "DS41-VERIFY Stage-3 K2: Specter requires a full quantized target copy as drafter (inapplicable to DSpark); expert-wise verify ordering already covered in P3."
      ]
    },
    {
      "id": "intake-3408",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "DS41-VERIFY Stage-3 P5: AdaSpec per-request multi-slot (np>1) adaptive depth control folded into P5 offline SpecFit controller suite."
      ]
    },
    {
      "id": "intake-3409",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "DS41-VERIFY Stage-3 K2: GammaTune ignores verification cost and benchmarks against average of fixed depths 1-24 rather than best fixed depth or no-spec."
      ]
    },
    {
      "id": "intake-3410",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/deepseek-v41-flash-evaluation.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "DS41-VERIFY Stage-3 P1/P6: SVIP draft-entropy stop signal added as zero-training comparator in DS41-CONF.1 calibration."
      ]
    },
    {
      "id": "intake-3411",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/deepseek-v41-flash-evaluation.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "DS41-VERIFY Stage-3 P1/P3/P4/P6: CrossArch-Det fixed-order FP32 parity contract + P0 pinned chat-template dates (preventing 37.6% false divergence) adopted across P1/P3/P4/P6."
      ]
    },
    {
      "id": "intake-3412",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "DS41-VERIFY Stage-3 K3: TPP-Nano targets Intel AMX BF16 dense matmul with no Zen5 AVX-512 MXFP4/int8 decode evaluation."
      ]
    },
    {
      "id": "intake-3413",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "DS41-VERIFY Stage-3 M1: MoE-Infinity activation-aware offloading retained as dual-GPU/offload reference in M1."
      ]
    },
    {
      "id": "intake-3414",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/deepseek-v41-flash-evaluation.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "DS41-VERIFY Stage-3 P4/K1: SPICE ~21-use PCIe break-even & exact CPU cold fallback folded into P4; lossy low-rank surrogates (-3.0 to -3.5 GSM8K) rejected in K1."
      ]
    },
    {
      "id": "intake-3415",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/deepseek-v41-flash-evaluation.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "DS41-VERIFY Stage-3 P4: LayerScope ICS'26 GPU-vs-CPU per-expert cost model & break-even gate folded into P4 offline scorer."
      ]
    },
    {
      "id": "intake-3416",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "DS41-VERIFY Stage-3 K1: SpecMD lossy expert dropping/biasing rejected; finding that higher prediction accuracy did not improve caching reinforces M2 oracle gate."
      ]
    },
    {
      "id": "intake-3417",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "DS41-VERIFY Stage-3 P5/K2: ExpertFlow-25 lookahead formula proves MI210 PCIe needs ~8-layer lookahead for 5-row verify; inflated binary accuracy rejected in P5/K2."
      ]
    },
    {
      "id": "intake-3418",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/deepseek-v41-flash-evaluation.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "DS41-VERIFY Stage-3 P4/M2: SeqMoE fixed-address HBM slot pool + ID-to-slot table adopted in P4 CAFE-7 spec; history-only forecaster deferred to M2."
      ]
    },
    {
      "id": "intake-3419",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "DS41-VERIFY Stage-3 K2: MoE-Beyond is simulator-only with contradictory metric definitions and inflated binary accuracy."
      ]
    },
    {
      "id": "intake-3420",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "DS41-VERIFY Stage-3 P5/K1: Fate zero-training next-layer router probe adopted as mandatory R4 floor in P5; lossy INT2 fallback & 4x PCIe overfetch rejected in K1."
      ]
    },
    {
      "id": "intake-3421",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/deepseek-v41-flash-evaluation.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "DS41-VERIFY Stage-3 P2/P3: DeepSeek-V4 technical report confirms V4 3-layer hash routing vs DS4.1's zero hash-routed layers and CSA/HCA compression-cache rollback boundaries."
      ]
    },
    {
      "id": "intake-3422",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "DS41-VERIFY Stage-3 M1: fMoE latency-memory trade-off retained in M1 dual-GPU/offload sensitivity monitor."
      ]
    },
    {
      "id": "intake-3423",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "DS41-VERIFY Stage-3 M1: NEO asymmetric CPU-GPU offloading retained in M1 sensitivity monitor."
      ]
    },
    {
      "id": "intake-3424",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "DS41-VERIFY Stage-3 K3: ExpertFlow-24 PCIe dynamic prefetch baseline superseded by static hot-expert + CPU cold path on EPYC 9655."
      ]
    },
    {
      "id": "intake-3425",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "DS41-VERIFY Stage-3 P1/P5/P6: TurboSpec goodput controller adopted as P5 baseline extended with d=0 sunk-draft check and non-linear expert-union cost."
      ]
    },
    {
      "id": "intake-3426",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/deepseek-v41-flash-evaluation.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "DS41-VERIFY Stage-3 P2: DISCO retrospective optimal-depth upper bound folded into P2 exact-route oracle (flat-cost assumption rejected for DS41)."
      ]
    },
    {
      "id": "intake-3427",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "DS41-VERIFY Stage-3 P5/K2: DDD sync-per-check hazard enforced in P5 MI210 graph-replay budget; inflated 44% headline (+4% real gain) declined in K2."
      ]
    },
    {
      "id": "intake-3428",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/cpu-decode-roofline-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "DS41-VERIFY Stage-3 P3: MoE-Gen module-based batching trigger recorded in P3 for np>=4 overlap check (8-31x offline GPU headline not portable to interactive CPU)."
      ]
    },
    {
      "id": "intake-3429",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "DS41-VERIFY Stage-3 P5: Prediction Is All MoE Needs sliding-window/EWMA load tracking adopted as zero-training R0 baseline in P5."
      ]
    },
    {
      "id": "intake-3430",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "DS41-VERIFY Stage-3 P5/M2: ST-MoE spatio-temporal history statistics folded into P5 R0/R4 evaluation; simulated custom-accelerator prefetch deferred to M2."
      ]
    }
  ],
  "opportunity_reviews": {
    "P1": {
      "project_objective": "Repair confirmed live SpecFit depth-4 unreachability & clamped-log bug, charge sunk DSpark draft latency at d=0, pin chat-template date strings (avoiding up to 37.6% false divergence), and extend DS41-CONF.1 calibration harness with uncensored survival metrics.",
      "implementation_ref": "epyc-llama@32a68f07a src/llama-sync-plan.h:L63-97, common/speculative.cpp:L1602-1622,L2327,L2513-2541, tools/server/server-context.cpp:L43,L92-113; epyc-root@199269dcb scripts/emergency_serve.py:L171-179.",
      "gap": "scripts/emergency_serve.py:L177-179 passes 4 SpecFit costs (1.000,1.634,2.917,4.327) with --spec-draft-n-max 4 while llama_specfit_select_depth computes K=min(n_max,n_costs-1)=3, making depth 4 unreachable and masking it via a clamped c4 log; llama_decode(ctx_dft) at speculative.cpp:L2327 runs before SpecFit truncation so d=0 pays sunk draft compute; chat-template date strings are unpinned in parity scripts.",
      "operational_change": "Fail-closed SpecFit cost-table parser/validator + unit tests (d=0..K renewal-rate search with explicit sunk draft accounting and context/concurrency keying) + DS41-CONF.1 uncensored survival/temperature-scaling/entropy calibration harness + pinned template dates.",
      "benefit_direction": "Eliminates silent mis-indexing of depth 3/4, prevents false parity regressions from dynamic dates, and establishes exact cost-aware calibration prerequisites before live measurements.",
      "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "execution_conditions": "Offline non-inference code, unit tests, and launcher/registry reconciliation on S3/S2 spare cores (no frozen v11 mutation; experimental branch only).",
      "closure_basis": "Immediate bounded work retained as P1 (DS41-VERIFY-0-SPECFIT-AUDIT-1); live serving activation gated on acceptance criteria."
    },
    "P2": {
      "project_objective": "Quantify exact DS41F verify-route expert-union bytes and upper-bound throughput headroom offline before authorizing any §7 learned routing predictor (EcoSpec cut only 31.4->31.2 experts/layer on DS-V3.1).",
      "implementation_ref": "epyc-llama@32a68f07a src/models/deepseek41.cpp:L109-111 (hash_layer_count=0; NO hash-routed early layers in V4.1); epyc-inference-research data/c26-campaign-20261130/RT10-DS41F-TRACE-MANIFEST.json.",
      "gap": "Draft DS41-VERIFY assumed V4-style hash-routed early layers (overturned by deepseek41.cpp:L109-111 and DeepSeek-V4 report intake-3421), RT-7 reported unweighted object hit rates rather than byte-weighted hit rates (5-20 pp gap in PagedMoE intake-3400), and no offline exact-route oracle bounds attainable SpecFit uplift over context-conditioned C(d,z).",
      "operational_change": "Build offline verify-route census and retrospective optimal-depth oracle (DISCO pattern intake-3426) over retained RT-10 + verify traces across all 40 learned MoE trunk layers using exact per-layer byte unions, concurrent CPU+GPU contention fits (AdaOffload intake-3401), and renewal-rate replay.",
      "benefit_direction": "Prevents wasted ML/predictor engineering if expert-union variance yields <5% held-out gain (EcoSpec warning), while generating exact occupancy (m=1..8) and byte-weighted residency tables needed by P3 and P4.",
      "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "execution_conditions": "Fully offline non-inference Python analysis over retained RT-10 / C26 traces first; optional live verify-route diagnostic tap capture gated behind P6.",
      "closure_basis": "Immediate bounded work retained as P2 (DS41-VERIFY-1-CENSUS-ORACLE-1); live serving activation gated on acceptance criteria."
    },
    "P3": {
      "project_objective": "Determine whether CPU DS41F verify cost can be bent via exact MXFP4 weight-once grouping, zero-copy NPS4 local-first scheduling over interleaved mmap, and CSA2 compression-boundary transactional rollback.",
      "implementation_ref": "epyc-llama@32a68f07a ggml/src/ggml-cpu/ggml-cpu.c:L4500-4512 (GGML_IQK_MXFP4 ne[1]<=4), L6022,L8562-8564 (WSUM_FOLD), src/models/deepseek41.cpp:L695-712,L1183.",
      "gap": "Live grounding showed GGML_IQK_MXFP4=1 has an ne[1]<=4 branch without proven weight-once expert weight reuse and WSUM_FOLD default-on status is contradictory; RT-6 placement replay lacks HiNa-MoE's zero-copy local-page-affinity arm over existing 96T interleaved mmap; CSA2 partial-acceptance rollback across compression boundaries lacks explicit unit tests.",
      "operational_change": "Audit and microbench MXFP4 MUL_MAT_ID weight-once reuse + batch-invariance across the ne[1]<=4 switch (intake-3411/3421) + resolve WSUM_FOLD default + add HiNa-MoE zero-copy local-first interleave arm (intake-3395) to RT-6 replay + add TreeSD-DS4 branch-isolated CSA2 compression-boundary rollback unit tests (intake-3406; keeping MRCR dense-retrieval guard against FlashMemory's 76%->48% collapse, intake-3405).",
      "benefit_direction": "Targets real CPU DDR5-5600 byte reuse and NPS4 cross-node traffic without a 269 GiB duplicate repack, while hardening speculative rollback correctness on DS41F CSA2 long context.",
      "owner": "handoffs/active/cpu-decode-roofline-program.md",
      "execution_conditions": "Offline code audit, RT-6 placement replay, and synthetic CPU kernel/rollback unit tests first (zero 96T production contention); live S2 EPYC 9655 timed microbench gated behind S2 CPU slot + preflight_membw.sh.",
      "closure_basis": "Immediate bounded work retained as P3 (DS41-VERIFY-2-CPU-MXFP4-NUMA-1); live serving activation gated on acceptance criteria."
    },
    "P4": {
      "project_objective": "Lock static/slow-epoch hot-expert HBM residency + exact CPU cold execution as the sole hybrid arm (closing on-demand PCIe decode paging), harden CAFE-7 parity & graph-safe slot pooling, and build a realistic critical-path HBM scorer.",
      "implementation_ref": "epyc-inference-research scripts/benchmark/moe_cache_keep_eldr.py; handoffs/active/deepseek-v41-flash-evaluation.md:L51-85 (C24-MOE-CACHE-CPUSHARE-SMOKE, MOE-CACHE-RANKSERVE-1).",
      "gap": "Seven independent papers prove on-demand PCIe expert transfer (~783 us vs ~35-39 us DDR5, ~21-use break-even) loses at DS41 decode; CAFE-7 lacks a split route-pinned vs free-route KLD parity contract (IsoMoE intake-3394 proved rounding flips 15.8% of MoE routes), direct-packed MXFP4 check (PagedMoE intake-3400), and graph-safe fixed-address slot pool (SeqMoE intake-3418); existing offline scorer lacks concurrent CPU+GPU contention and sublinear CPU scaling (Apex Fig. 3c intake-3397).",
      "operational_change": "Upgrade moe_cache_keep_eldr.py with concurrent critical-path max(CPU, GPU+copy) per-HBM-byte scoring + MoEpic local-exchange with rollback (intake-3397/3398/3399/3401/3415) + author CAFE-7 exactness & SeqMoE fixed-address HBM slot-pool spec (route-pinned exactness with -ffp-contract=off & fixed top-6 merge order + free-route KLD gate + direct-packed MXFP4 read check; warning against CoX-MoE micro-batch expert re-reads, intake-3396).",
      "benefit_direction": "Prevents silent free-route parity blowups, avoids PCIe dynamic-cache regressions (like C24's 9.32 vs 12.78 tok/s loss), preserves HIP graph capture, and replaces optimistic 1.73x linear ceilings with measured critical-path sizing.",
      "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "execution_conditions": "Offline non-inference scorer upgrade + CAFE-7 kernel/parity specification now; MI210 resident MXFP4 kernel benchmark gated to S1 MI210 slot.",
      "closure_basis": "Immediate bounded work retained as P4 (DS41-VERIFY-3-HYBRID-STATIC-PARITY-1); live serving activation gated on acceptance criteria."
    },
    "P5": {
      "project_objective": "Establish exact, zero-training cost-aware SpecFit & R0/R4 baselines (including np>1 multi-slot and zero-sync constraints) before any trained routing predictor is ever considered.",
      "implementation_ref": "epyc-llama@32a68f07a src/llama-sync-plan.h:L63-97, common/speculative.cpp:L2513-2541; handoffs/active/speculative-decoding.md.",
      "gap": "Current SpecFit uses one static 1D cost array with no np>1 batch awareness (AdaSpec intake-3408), no d=0 sunk-draft goodput comparator (TurboSpec intake-3425 omits d=0), no zero-training R0 spatio-temporal history baseline (intake-3429/3430/3404), and no zero-training Fate next-layer router baseline (intake-3420) for R4; papers like ExpertFlow/MoE-Beyond used misleading binary all-inactive accuracy.",
      "operational_change": "Implement offline SpecFit controller simulation comparing exact-routing-only zero-training baselines: TurboSpec+d=0 non-linear renewal controller, AdaSpec per-request np>1 depth scheduler, R0 EWMA/ST-MoE history cost lookup, and Fate zero-training next-layer router probe (scored strictly on top-k recall/F1, byte-union MAE, and renewal-rate regret; zero extra device syncs per DDD intake-3427).",
      "benefit_direction": "Captures most low-hanging cost-aware scheduling wins with zero ML training, zero routing approximation, and near-zero latency overhead, while setting a rigorous floor for M2.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Fully offline non-inference Python simulation/replay using P2 census outputs; live runtime wiring gated behind P6 measured cost curves.",
      "closure_basis": "Immediate bounded work retained as P5 (DS41-VERIFY-4-COST-CONTROLLER-SPEC-1); live serving activation gated on acceptance criteria."
    },
    "P6": {
      "project_objective": "Produce complete, same-era post-2026-11-29 measured SpecFit cost profiles (d=0..4 + true no-spec) and uncensored >=500-round DS41-CONF.1 calibration traces for both CPU-only and 1x MI210 hybrid lanes.",
      "implementation_ref": "epyc-llama@32a68f07a (production-consolidated-v11); scripts/emergency_serve.py:L171-187 (hybrid -ncmoe 37 -t 16).",
      "gap": "Historical C27-r17 cost curve omitted depth 3, mixed 16T emergency hybrid with historical 96T C26 numbers, never separated d=0 sunk draft from true no-spec, and DS41-CONF.1 has remained deferred without fixed-depth uncensored traces.",
      "operational_change": "Run bounded paired calibration sweeps on experimental v11-based build after P1 lands: measure every depth d=0,1,2,3,4 plus true no-spec at d1k and d32k under pinned chat-template dates (intake-3411) and preflight_membw.sh, separately for CPU-only (48T/96T) and Hybrid (MI210 + 16T/48T), logging >=500 uncensored rounds for DS41-CONF.1.",
      "benefit_direction": "Replaces broken 4-element SpecFit tables and mismatched historical baselines with exact same-era cost curves and real survival probabilities to drive P2/P4/P5 decisions.",
      "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "execution_conditions": "Bounded inference calibration run gated behind P1 landing and respective S2 (CPU) / S1 (MI210) hardware slots under region-lock + preflight_membw.sh; zero frozen v11 binary mutation.",
      "closure_basis": "Immediate bounded work retained as P6 (DS41-VERIFY-0-LIVE-COST-CALIB-1); live serving activation gated on acceptance criteria."
    },
    "M1": {
      "project_objective": "2x MI210 Dual-GPU Hybrid Offload Sensitivity Arm (AdaOffload, MoE-Infinity, fMoE, NEO)",
      "implementation_ref": "handoffs/active/deepseek-v41-flash-evaluation.md; intake-3401, intake-3413, intake-3422, intake-3423.",
      "gap": "Closed as dormant monitor: second MI210 is not yet installed; single-MI210 static hot-expert + CPU cold path takes precedence (P4).",
      "operational_change": "Dormant monitor only; Trigger ONLY after second MI210 is installed, host PCIe switch topology is verified (bandwidth doubles only across separate switches), and single-MI210 static hot-expert baseline (P4) completes.",
      "benefit_direction": "Avoids premature engineering until prerequisites/oracle clear.",
      "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "execution_conditions": "Trigger ONLY after second MI210 is installed, host PCIe switch topology is verified (bandwidth doubles only across separate switches), and single-MI210 static hot-expert baseline (P4) completes.",
      "closure_basis": "Closed as dormant monitor: second MI210 is not yet installed; single-MI210 static hot-expert + CPU cold path takes precedence (P4)."
    },
    "M2": {
      "project_objective": "Trained Auxiliary Routing / Activation Predictors R1-R5 (SpecExperts, SeqMoE Forecaster, MoE-SpAc, ST-MoE)",
      "implementation_ref": "handoffs/active/deepseek-v41-flash-evaluation.md; intake-3402, intake-3404, intake-3418, intake-3430.",
      "gap": "Closed as dormant monitor: EcoSpec (intake-3391) showed ~1% expert-union byte variance on DeepSeek-V3.1 and SpecMD (intake-3416) showed higher route recall did not guarantee faster caching; oracle headroom must be proven first.",
      "operational_change": "Dormant monitor only; Trigger ONLY if P2 offline exact-route oracle clears >5% held-out renewal-rate uplift beyond context-conditioned C(d,z) AND P5 zero-training R0/Fate baselines leave >5% recoverable gap net of predictor overhead.",
      "benefit_direction": "Avoids premature engineering until prerequisites/oracle clear.",
      "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "execution_conditions": "Trigger ONLY if P2 offline exact-route oracle clears >5% held-out renewal-rate uplift beyond context-conditioned C(d,z) AND P5 zero-training R0/Fate baselines leave >5% recoverable gap net of predictor overhead.",
      "closure_basis": "Closed as dormant monitor: EcoSpec (intake-3391) showed ~1% expert-union byte variance on DeepSeek-V3.1 and SpecMD (intake-3416) showed higher route recall did not guarantee faster caching; oracle headroom must be proven first."
    },
    "M3": {
      "project_objective": "Sub-Expert Vertical FFN Splitting & Nested Cross-Precision Storage (MoEpic, PagedMoE)",
      "implementation_ref": "handoffs/active/quantization-and-low-bit.md; intake-3399, intake-3400.",
      "gap": "Closed as dormant monitor: DS41F currently targets exact MXFP4 semantics and whole-expert static placement; PagedMoE dynamic precision is lossy and SSD-to-DRAM driven.",
      "operational_change": "Dormant monitor only; Trigger ONLY if whole-expert static HBM residency hits severe fragmentation at small residual budgets (4-16 GiB) or operator explicitly authorizes a lossy nested-precision tier.",
      "benefit_direction": "Avoids premature engineering until prerequisites/oracle clear.",
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "execution_conditions": "Trigger ONLY if whole-expert static HBM residency hits severe fragmentation at small residual budgets (4-16 GiB) or operator explicitly authorizes a lossy nested-precision tier.",
      "closure_basis": "Closed as dormant monitor: DS41F currently targets exact MXFP4 semantics and whole-expert static placement; PagedMoE dynamic precision is lossy and SSD-to-DRAM driven."
    },
    "K1": {
      "project_objective": "Rejected Lossy / Routing-Altering Mechanisms (PSR, SpecExperts Shortcut, SPICE Surrogates, Fate INT2, SpecMD Dropping, Unguarded FlashMemory Eviction)",
      "implementation_ref": "handoffs/active/deepseek-v41-flash-evaluation.md; intake-3402, intake-3403, intake-3405, intake-3414, intake-3416, intake-3420.",
      "gap": "Closed as knowledge-only / declined mechanism: altering MoE routing or substituting low-rank/INT2 experts violates DS41-VERIFY's exact target semantics (SPICE lost 3.0-3.5 pts GSM8K; FlashMemory dropped 76%->48% on MRCR). Portable exact scheduling/cost pieces are already extracted into P3/P4/P5.",
      "operational_change": "Knowledge-only / explicit decline record; zero checkbox.",
      "benefit_direction": "Prevents re-deriving rejected lossy/routing-altering or weak-baseline mechanisms.",
      "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "execution_conditions": "Complete; no further action.",
      "closure_basis": "Closed as knowledge-only / declined mechanism: altering MoE routing or substituting low-rank/INT2 experts violates DS41-VERIFY's exact target semantics (SPICE lost 3.0-3.5 pts GSM8K; FlashMemory dropped 76%->48% on MRCR). Portable exact scheduling/cost pieces are already extracted into P3/P4/P5."
    },
    "K2": {
      "project_objective": "Rejected Weak-Baseline / Non-Applicable Speculative & Accuracy-Inflated Papers (GammaTune, LTD RL, DDD, Specter Quantized-Copy Drafter, ExpertFlow-25, MoE-Beyond)",
      "implementation_ref": "handoffs/active/speculative-decoding.md; intake-3393, intake-3407, intake-3409, intake-3417, intake-3419, intake-3427.",
      "gap": "Closed as knowledge-only: GammaTune benchmarks against average of depths 1-24 with no cost model; Specter requires a full quantized target copy as drafter (inapplicable to DSpark); ExpertFlow/MoE-Beyond report inflated all-inactive binary accuracy (~98.4% trivial on 6/384) and simulator-only numbers; DDD real gain is +4% with sync-per-check overhead. Extracted methodological lessons (renewal rate, sync budget, lookahead bound) are preserved in P1/P4/P5.",
      "operational_change": "Knowledge-only / explicit decline record; zero checkbox.",
      "benefit_direction": "Prevents re-deriving rejected lossy/routing-altering or weak-baseline mechanisms.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Complete; no further action.",
      "closure_basis": "Closed as knowledge-only: GammaTune benchmarks against average of depths 1-24 with no cost model; Specter requires a full quantized target copy as drafter (inapplicable to DSpark); ExpertFlow/MoE-Beyond report inflated all-inactive binary accuracy (~98.4% trivial on 6/384) and simulator-only numbers; DDD real gain is +4% with sync-per-check overhead. Extracted methodological lessons (renewal rate, sync budget, lookahead bound) are preserved in P1/P4/P5."
    },
    "K3": {
      "project_objective": "Intel-AMX / PCIe-Only Baselines & Quarantined Operator Draft Anchor (TPP-Nano, CoX-MoE, ExpertFlow-24, Inline DS41-VERIFY Draft)",
      "implementation_ref": "handoffs/active/cpu-decode-roofline-program.md; intake-3390, intake-3396, intake-3412, intake-3424.",
      "gap": "Closed as knowledge-only: TPP-Nano is Intel AMX BF16-only (no Zen5 MXFP4/int8 decode eval); CoX-MoE targets AMX offline batching (micro-batch re-read caution captured in P4); ExpertFlow-24 relies on PCIe dynamic prefetch; intake-3390 is the operator's inline draft handoff (`stage1-unverified`), whose verified actionable items are independently grounded in P1-P6 via dive-verified intake-3391..3430 and live epyc-llama@32a68f07a.",
      "operational_change": "Knowledge-only / explicit decline record; zero checkbox.",
      "benefit_direction": "Prevents re-deriving rejected lossy/routing-altering or weak-baseline mechanisms.",
      "owner": "handoffs/active/cpu-decode-roofline-program.md",
      "execution_conditions": "Complete; no further action.",
      "closure_basis": "Closed as knowledge-only: TPP-Nano is Intel AMX BF16-only (no Zen5 MXFP4/int8 decode eval); CoX-MoE targets AMX offline batching (micro-batch re-read caution captured in P4); ExpertFlow-24 relies on PCIe dynamic prefetch; intake-3390 is the operator's inline draft handoff (`stage1-unverified`), whose verified actionable items are independently grounded in P1-P6 via dive-verified intake-3391..3430 and live epyc-llama@32a68f07a."
    }
  },
  "opportunity_scan": [
    {
      "scan_id": "S1",
      "source_ref": "intake-3392, intake-3393, intake-3410, intake-3411, intake-3425",
      "implementation_ref": "epyc-llama@32a68f07a src/llama-sync-plan.h:L63-97, common/speculative.cpp:L1602-1622,L2327,L2513-2541, tools/server/server-context.cpp:L43,L92-113; epyc-root@199269dcb scripts/emergency_serve.py:L171-179.",
      "mechanism": "DS41-VERIFY-0-SPECFIT-AUDIT-1 — Repair confirmed live SpecFit depth-4 unreachability & clamped-log bug, charge sunk DSpark draft latency at d=0, pin chat-template date strings (avoiding up to 37.6% false divergence), and extend DS41-CONF.1 calibration harness with uncensored survival metrics.",
      "consumer": "handoffs/active/deepseek-v41-flash-evaluation.md (Tasks)",
      "application": "Fail-closed SpecFit cost-table parser/validator + unit tests (d=0..K renewal-rate search with explicit sunk draft accounting and context/concurrency keying) + DS41-CONF.1 uncensored survival/temperature-scaling/entropy calibration harness + pinned template dates.",
      "disposition": "actionable",
      "ledger_ids": [
        "L01"
      ],
      "basis": "Eliminates silent mis-indexing of depth 3/4, prevents false parity regressions from dynamic dates, and establishes exact cost-aware calibration prerequisites before live measurements."
    },
    {
      "scan_id": "S2",
      "source_ref": "intake-3391, intake-3400, intake-3401, intake-3421, intake-3426",
      "implementation_ref": "epyc-llama@32a68f07a src/models/deepseek41.cpp:L109-111 (hash_layer_count=0; NO hash-routed early layers in V4.1); epyc-inference-research data/c26-campaign-20261130/RT10-DS41F-TRACE-MANIFEST.json.",
      "mechanism": "DS41-VERIFY-1-CENSUS-ORACLE-1 — Quantify exact DS41F verify-route expert-union bytes and upper-bound throughput headroom offline before authorizing any §7 learned routing predictor (EcoSpec cut only 31.4->31.2 experts/layer on DS-V3.1).",
      "consumer": "handoffs/active/deepseek-v41-flash-evaluation.md (Tasks)",
      "application": "Build offline verify-route census and retrospective optimal-depth oracle (DISCO pattern intake-3426) over retained RT-10 + verify traces across all 40 learned MoE trunk layers using exact per-layer byte unions, concurrent CPU+GPU contention fits (AdaOffload intake-3401), and renewal-rate replay.",
      "disposition": "actionable",
      "ledger_ids": [
        "L02"
      ],
      "basis": "Prevents wasted ML/predictor engineering if expert-union variance yields <5% held-out gain (EcoSpec warning), while generating exact occupancy (m=1..8) and byte-weighted residency tables needed by P3 and P4."
    },
    {
      "scan_id": "S3",
      "source_ref": "intake-3395, intake-3405, intake-3406, intake-3411, intake-3421, intake-3428",
      "implementation_ref": "epyc-llama@32a68f07a ggml/src/ggml-cpu/ggml-cpu.c:L4500-4512 (GGML_IQK_MXFP4 ne[1]<=4), L6022,L8562-8564 (WSUM_FOLD), src/models/deepseek41.cpp:L695-712,L1183.",
      "mechanism": "DS41-VERIFY-2-CPU-MXFP4-NUMA-1 — Determine whether CPU DS41F verify cost can be bent via exact MXFP4 weight-once grouping, zero-copy NPS4 local-first scheduling over interleaved mmap, and CSA2 compression-boundary transactional rollback.",
      "consumer": "handoffs/active/cpu-decode-roofline-program.md (cpu-decode-roofline-program)",
      "application": "Audit and microbench MXFP4 MUL_MAT_ID weight-once reuse + batch-invariance across the ne[1]<=4 switch (intake-3411/3421) + resolve WSUM_FOLD default + add HiNa-MoE zero-copy local-first interleave arm (intake-3395) to RT-6 replay + add TreeSD-DS4 branch-isolated CSA2 compression-boundary rollback unit tests (intake-3406; keeping MRCR dense-retrieval guard against FlashMemory's 76%->48% collapse, intake-3405).",
      "disposition": "actionable",
      "ledger_ids": [
        "L03"
      ],
      "basis": "Targets real CPU DDR5-5600 byte reuse and NPS4 cross-node traffic without a 269 GiB duplicate repack, while hardening speculative rollback correctness on DS41F CSA2 long context."
    },
    {
      "scan_id": "S4",
      "source_ref": "intake-3394, intake-3396, intake-3397, intake-3398, intake-3399, intake-3400, intake-3401, intake-3411, intake-3414, intake-3415, intake-3418",
      "implementation_ref": "epyc-inference-research scripts/benchmark/moe_cache_keep_eldr.py; handoffs/active/deepseek-v41-flash-evaluation.md:L51-85 (C24-MOE-CACHE-CPUSHARE-SMOKE, MOE-CACHE-RANKSERVE-1).",
      "mechanism": "DS41-VERIFY-3-HYBRID-STATIC-PARITY-1 — Lock static/slow-epoch hot-expert HBM residency + exact CPU cold execution as the sole hybrid arm (closing on-demand PCIe decode paging), harden CAFE-7 parity & graph-safe slot pooling, and build a realistic critical-path HBM scorer.",
      "consumer": "handoffs/active/deepseek-v41-flash-evaluation.md (Tasks)",
      "application": "Upgrade moe_cache_keep_eldr.py with concurrent critical-path max(CPU, GPU+copy) per-HBM-byte scoring + MoEpic local-exchange with rollback (intake-3397/3398/3399/3401/3415) + author CAFE-7 exactness & SeqMoE fixed-address HBM slot-pool spec (route-pinned exactness with -ffp-contract=off & fixed top-6 merge order + free-route KLD gate + direct-packed MXFP4 read check; warning against CoX-MoE micro-batch expert re-reads, intake-3396).",
      "disposition": "actionable",
      "ledger_ids": [
        "L04"
      ],
      "basis": "Prevents silent free-route parity blowups, avoids PCIe dynamic-cache regressions (like C24's 9.32 vs 12.78 tok/s loss), preserves HIP graph capture, and replaces optimistic 1.73x linear ceilings with measured critical-path sizing."
    },
    {
      "scan_id": "S5",
      "source_ref": "intake-3404, intake-3408, intake-3417, intake-3419, intake-3420, intake-3425, intake-3427, intake-3429, intake-3430",
      "implementation_ref": "epyc-llama@32a68f07a src/llama-sync-plan.h:L63-97, common/speculative.cpp:L2513-2541; handoffs/active/speculative-decoding.md.",
      "mechanism": "DS41-VERIFY-4-COST-CONTROLLER-SPEC-1 — Establish exact, zero-training cost-aware SpecFit & R0/R4 baselines (including np>1 multi-slot and zero-sync constraints) before any trained routing predictor is ever considered.",
      "consumer": "handoffs/active/speculative-decoding.md (speculative-decoding-mtp-refresh)",
      "application": "Implement offline SpecFit controller simulation comparing exact-routing-only zero-training baselines: TurboSpec+d=0 non-linear renewal controller, AdaSpec per-request np>1 depth scheduler, R0 EWMA/ST-MoE history cost lookup, and Fate zero-training next-layer router probe (scored strictly on top-k recall/F1, byte-union MAE, and renewal-rate regret; zero extra device syncs per DDD intake-3427).",
      "disposition": "actionable",
      "ledger_ids": [
        "L05"
      ],
      "basis": "Captures most low-hanging cost-aware scheduling wins with zero ML training, zero routing approximation, and near-zero latency overhead, while setting a rigorous floor for M2."
    },
    {
      "scan_id": "S6",
      "source_ref": "intake-3392, intake-3393, intake-3401, intake-3410, intake-3411, intake-3425",
      "implementation_ref": "epyc-llama@32a68f07a (production-consolidated-v11); scripts/emergency_serve.py:L171-187 (hybrid -ncmoe 37 -t 16).",
      "mechanism": "DS41-VERIFY-0-LIVE-COST-CALIB-1 — Produce complete, same-era post-2026-11-29 measured SpecFit cost profiles (d=0..4 + true no-spec) and uncensored >=500-round DS41-CONF.1 calibration traces for both CPU-only and 1x MI210 hybrid lanes.",
      "consumer": "handoffs/active/deepseek-v41-flash-evaluation.md (Tasks)",
      "application": "Run bounded paired calibration sweeps on experimental v11-based build after P1 lands: measure every depth d=0,1,2,3,4 plus true no-spec at d1k and d32k under pinned chat-template dates (intake-3411) and preflight_membw.sh, separately for CPU-only (48T/96T) and Hybrid (MI210 + 16T/48T), logging >=500 uncensored rounds for DS41-CONF.1.",
      "disposition": "actionable",
      "ledger_ids": [
        "L06"
      ],
      "basis": "Replaces broken 4-element SpecFit tables and mismatched historical baselines with exact same-era cost curves and real survival probabilities to drive P2/P4/P5 decisions."
    },
    {
      "scan_id": "S7",
      "source_ref": "intake-3401, intake-3413, intake-3422, intake-3423",
      "implementation_ref": "handoffs/active/deepseek-v41-flash-evaluation.md; intake-3401, intake-3413, intake-3422, intake-3423.",
      "mechanism": "2x MI210 Dual-GPU Hybrid Offload Sensitivity Arm (AdaOffload, MoE-Infinity, fMoE, NEO)",
      "consumer": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "application": "Dormant monitor only; Trigger ONLY after second MI210 is installed, host PCIe switch topology is verified (bandwidth doubles only across separate switches), and single-MI210 static hot-expert baseline (P4) completes.",
      "disposition": "context-only",
      "ledger_ids": [
        "L07"
      ],
      "basis": "Closed as dormant monitor: second MI210 is not yet installed; single-MI210 static hot-expert + CPU cold path takes precedence (P4)."
    },
    {
      "scan_id": "S8",
      "source_ref": "intake-3402, intake-3404, intake-3418, intake-3430",
      "implementation_ref": "handoffs/active/deepseek-v41-flash-evaluation.md; intake-3402, intake-3404, intake-3418, intake-3430.",
      "mechanism": "Trained Auxiliary Routing / Activation Predictors R1-R5 (SpecExperts, SeqMoE Forecaster, MoE-SpAc, ST-MoE)",
      "consumer": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "application": "Dormant monitor only; Trigger ONLY if P2 offline exact-route oracle clears >5% held-out renewal-rate uplift beyond context-conditioned C(d,z) AND P5 zero-training R0/Fate baselines leave >5% recoverable gap net of predictor overhead.",
      "disposition": "context-only",
      "ledger_ids": [
        "L08"
      ],
      "basis": "Closed as dormant monitor: EcoSpec (intake-3391) showed ~1% expert-union byte variance on DeepSeek-V3.1 and SpecMD (intake-3416) showed higher route recall did not guarantee faster caching; oracle headroom must be proven first."
    },
    {
      "scan_id": "S9",
      "source_ref": "intake-3399, intake-3400",
      "implementation_ref": "handoffs/active/quantization-and-low-bit.md; intake-3399, intake-3400.",
      "mechanism": "Sub-Expert Vertical FFN Splitting & Nested Cross-Precision Storage (MoEpic, PagedMoE)",
      "consumer": "handoffs/active/quantization-and-low-bit.md",
      "application": "Dormant monitor only; Trigger ONLY if whole-expert static HBM residency hits severe fragmentation at small residual budgets (4-16 GiB) or operator explicitly authorizes a lossy nested-precision tier.",
      "disposition": "context-only",
      "ledger_ids": [
        "L09"
      ],
      "basis": "Closed as dormant monitor: DS41F currently targets exact MXFP4 semantics and whole-expert static placement; PagedMoE dynamic precision is lossy and SSD-to-DRAM driven."
    },
    {
      "scan_id": "S10",
      "source_ref": "intake-3402, intake-3403, intake-3405, intake-3414, intake-3416, intake-3420",
      "implementation_ref": "handoffs/active/deepseek-v41-flash-evaluation.md; intake-3402, intake-3403, intake-3405, intake-3414, intake-3416, intake-3420.",
      "mechanism": "Rejected Lossy / Routing-Altering Mechanisms (PSR, SpecExperts Shortcut, SPICE Surrogates, Fate INT2, SpecMD Dropping, Unguarded FlashMemory Eviction)",
      "consumer": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "application": "Knowledge-only / explicit decline record; zero checkbox.",
      "disposition": "context-only",
      "ledger_ids": [
        "L10"
      ],
      "basis": "Closed as knowledge-only / declined mechanism: altering MoE routing or substituting low-rank/INT2 experts violates DS41-VERIFY's exact target semantics (SPICE lost 3.0-3.5 pts GSM8K; FlashMemory dropped 76%->48% on MRCR). Portable exact scheduling/cost pieces are already extracted into P3/P4/P5."
    },
    {
      "scan_id": "S11",
      "source_ref": "intake-3393, intake-3407, intake-3409, intake-3417, intake-3419, intake-3427",
      "implementation_ref": "handoffs/active/speculative-decoding.md; intake-3393, intake-3407, intake-3409, intake-3417, intake-3419, intake-3427.",
      "mechanism": "Rejected Weak-Baseline / Non-Applicable Speculative & Accuracy-Inflated Papers (GammaTune, LTD RL, DDD, Specter Quantized-Copy Drafter, ExpertFlow-25, MoE-Beyond)",
      "consumer": "handoffs/active/speculative-decoding.md",
      "application": "Knowledge-only / explicit decline record; zero checkbox.",
      "disposition": "context-only",
      "ledger_ids": [
        "L11"
      ],
      "basis": "Closed as knowledge-only: GammaTune benchmarks against average of depths 1-24 with no cost model; Specter requires a full quantized target copy as drafter (inapplicable to DSpark); ExpertFlow/MoE-Beyond report inflated all-inactive binary accuracy (~98.4% trivial on 6/384) and simulator-only numbers; DDD real gain is +4% with sync-per-check overhead. Extracted methodological lessons (renewal rate, sync budget, lookahead bound) are preserved in P1/P4/P5."
    },
    {
      "scan_id": "S12",
      "source_ref": "intake-3390, intake-3396, intake-3412, intake-3424",
      "implementation_ref": "handoffs/active/cpu-decode-roofline-program.md; intake-3390, intake-3396, intake-3412, intake-3424.",
      "mechanism": "Intel-AMX / PCIe-Only Baselines & Quarantined Operator Draft Anchor (TPP-Nano, CoX-MoE, ExpertFlow-24, Inline DS41-VERIFY Draft)",
      "consumer": "handoffs/active/cpu-decode-roofline-program.md",
      "application": "Knowledge-only / explicit decline record; zero checkbox.",
      "disposition": "context-only",
      "ledger_ids": [
        "L12"
      ],
      "basis": "Closed as knowledge-only: TPP-Nano is Intel AMX BF16-only (no Zen5 MXFP4/int8 decode eval); CoX-MoE targets AMX offline batching (micro-batch re-read caution captured in P4); ExpertFlow-24 relies on PCIe dynamic prefetch; intake-3390 is the operator's inline draft handoff (`stage1-unverified`), whose verified actionable items are independently grounded in P1-P6 via dive-verified intake-3391..3430 and live epyc-llama@32a68f07a."
    }
  ],
  "actionable_additions": [],
  "steering_reconciliation": [
    {
      "seq": 1,
      "stage": 1,
      "verbatim": "I have drafted a handoff with ideas on how the CPU session S2 can potentially make progress advancing the performance of the DS41F model. Please run the research intake skill on my draft handoff.",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "Grounded every section of DS41-VERIFY (§§0-7.3) against epyc-llama@32a68f07a and 40 dive-verified arXiv papers into structured packets P1-P6 + monitors M1-M3 + explicit declines K1-K3.",
      "ts": "2026-12-04T00:15:00Z"
    },
    {
      "seq": 2,
      "stage": 1,
      "verbatim": "Accept all recommended deep dives and literature exapansions for up to four Stage 2 waves.",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "Executed 3 Stage-2 waves (16 Wave 1 + 18 Wave 2 + 6 Wave 3 = 40 full-HTML arXiv papers, 222 stamped anchors; natural termination at Wave 3 within Wave Cap 4).",
      "ts": "2026-12-04T00:15:00Z"
    },
    {
      "seq": 3,
      "stage": 1,
      "verbatim": "Let me know when Stage 3 plan is ready for my review. Leverage the fanout policy aggressively please but use your main session to draft the stage 3 plan",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "Fanned out 18 parallel workers across Claude Opus/Sonnet/Haiku and Codex gpt-6.1-sol/terra; compiled and validated this format_version 2 Stage-3 plan directly on the main Neon XHigh thread and stopped pre-approval.",
      "ts": "2026-12-04T00:15:00Z"
    },
    {
      "seq": 4,
      "stage": 1,
      "verbatim": "DS41-VERIFY §2: Immediate correctness and calibration audit (SpecFit 4-cost depth mismatch, d=0 sunk draft cost, LLAMA_SPEC_EXACT, DS41-CONF.1 survival calibration).",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "Confirmed live bug in src/llama-sync-plan.h:L63-97 + scripts/emergency_serve.py:L171-179; split cleanly into offline repair/tests (P1) and bounded live calibration sweep (P6).",
      "ts": "2026-12-04T00:15:00Z"
    },
    {
      "seq": 5,
      "stage": 1,
      "verbatim": "DS41-VERIFY §4: Verify-route census and exact-route oracle (>5% held-out uplift gate before predictor training).",
      "disposition": "planned",
      "plan_ref": "P2",
      "reason": "Routed to P2 DS41-VERIFY-1-CENSUS-ORACLE-1 with overturned hash-layer premise corrected (V4.1 has 0 hash layers) and EcoSpec/PagedMoE/DISCO/AdaOffload rigor.",
      "ts": "2026-12-04T00:15:00Z"
    },
    {
      "seq": 6,
      "stage": 1,
      "verbatim": "DS41-VERIFY §5: Exact CPU verifier optimization (expert-major weight-once MXFP4 at m=1..4, NUMA placement without 269 GiB repack, sparse attention/CSA2 rollback).",
      "disposition": "planned",
      "plan_ref": "P3",
      "reason": "Routed to P3 DS41-VERIFY-2-CPU-MXFP4-NUMA-1 (MXFP4/WSUM_FOLD audit + ne[1]<=4 batch invariance + HiNa-MoE zero-copy local-first NPS4 arm + TreeSD-DS4 CSA2 rollback tests).",
      "ts": "2026-12-04T00:15:00Z"
    },
    {
      "seq": 7,
      "stage": 1,
      "verbatim": "DS41-VERIFY §6: Hybrid static hot-expert HBM residency + CPU cold execution + CAFE-7 parity & pipelining (plus 2x MI210 sensitivity).",
      "disposition": "planned",
      "plan_ref": "P4",
      "reason": "Static hot-expert + CPU cold path locked as sole hybrid arm in P4 (with IsoMoE split parity, SeqMoE fixed slot pool, AdaOffload contention scorer); 2x MI210 sensitivity recorded in M1.",
      "ts": "2026-12-04T00:15:00Z"
    },
    {
      "seq": 8,
      "stage": 1,
      "verbatim": "DS41-VERIFY §7: Route-aware SpecFit controller & bolt-on frozen-DSpark auxiliary routing predictor ladder (R0-R5, exact target routing preserved).",
      "disposition": "planned",
      "plan_ref": "P5",
      "reason": "Exact zero-training controllers & R0/Fate baselines routed to P5; trained R1-R5 predictors gated in dormant monitor M2 behind P2 oracle; lossy/routing-altering papers explicitly declined in K1.",
      "ts": "2026-12-04T00:15:00Z"
    }
  ],
  "outcome_reviews": {
    "L01": {
      "required_outcome": "Repair confirmed live SpecFit depth-4 unreachability & clamped-log bug, charge sunk DSpark draft latency at d=0, pin chat-template date strings (avoiding up to 37.6% false divergence), and extend DS41-CONF.1 calibration harness with uncensored survival metrics.",
      "review_status": "preserved",
      "review_basis": "Main Neon XHigh review confirms DS41-VERIFY-0-SPECFIT-AUDIT-1 in handoffs/active/deepseek-v41-flash-evaluation.md (Tasks) preserves the required operational outcome with exact code/literature bindings.",
      "task_refs": [
        {
          "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
          "task_id": "DS41-VERIFY-0-SPECFIT-AUDIT-1",
          "task_text": "- [ ] **DS41-VERIFY-0-SPECFIT-AUDIT-1** [non-inference] Repair the confirmed live SpecFit depth-4 unreachability bug (`epyc-llama@32a68f07a` `src/llama-sync-plan.h:L63-97`, `common/speculative.cpp:L1602-1622,L2513-2541`, `scripts/emergency_serve.py:L171-179` passing 4 costs for `--spec-draft-n-max 4` with clamped `c4` log): enforce fail-closed complete depth-keyed cost profiles `(context_bucket, concurrency, placement)` enumerating all `d=0..K` under long-run renewal rate (`intake-3393`, `intake-3425`), explicitly charge sunk DSpark draft latency (`speculative.cpp:L2327`) when `d=0` is selected, audit `LLAMA_SPEC_EXACT` (`tools/server/server-context.cpp:L43,L92-113`), pin chat-template date strings across all DS41 A/A and parity harnesses (`intake-3411`), and extend `DS41-CONF.1` offline analysis with fixed-depth uncensored survival Brier/log-loss/regret, per-position temperature scaling (`intake-3392`), and draft-entropy (`intake-3410`) comparators.",
          "acceptance": "Unit tests pass covering fail-closed SpecFit table validation, depth-4 winning synthetic selection, explicit d=0 sunk-draft accounting, LLAMA_SPEC_EXACT mode audit, pinned chat-template dates, and DS41-CONF.1 survival/temperature/entropy calibration fixtures (zero frozen v11 mutation)."
        }
      ]
    },
    "L02": {
      "required_outcome": "Quantify exact DS41F verify-route expert-union bytes and upper-bound throughput headroom offline before authorizing any §7 learned routing predictor (EcoSpec cut only 31.4->31.2 experts/layer on DS-V3.1).",
      "review_status": "preserved",
      "review_basis": "Main Neon XHigh review confirms DS41-VERIFY-1-CENSUS-ORACLE-1 in handoffs/active/deepseek-v41-flash-evaluation.md (Tasks) preserves the required operational outcome with exact code/literature bindings.",
      "task_refs": [
        {
          "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
          "task_id": "DS41-VERIFY-1-CENSUS-ORACLE-1",
          "task_text": "- [ ] **DS41-VERIFY-1-CENSUS-ORACLE-1** [non-inference] Build the offline DS41F verify-route census and exact-route oracle over retained `RT-10` traces (`epyc-inference-research/data/c26-campaign-20261130/`) covering all 40 learned MoE trunk layers uniformly (correcting the overturned V4 hash-routed-layer premise per `deepseek41.cpp:L109-111` and `intake-3421`): compute per-layer expert-union curves `U_l(r)`, `m=1..8` occupancy histograms, byte-weighted (not object-count, per `intake-3400`) residency hit rates, concurrent-contention cost fits (`intake-3401`), and a retrospective optimal-depth upper bound (`intake-3426`) comparing no-spec, context-conditioned `C(d,z)`, and exact-route oracle under renewal rate (`intake-3391` warns DS-V3.1 union variance was ~1% bytes).",
          "acceptance": "Offline script produces `DS41-VERIFY-CENSUS-bytes-ledger.json` and `DS41-VERIFY-ORACLE.json` on prompt/domain holdout splits with <5% cost residual (or explicit residual accounting) and a clear GO/NO-GO verdict on the >5% held-out uplift gate for learned routing predictors."
        }
      ]
    },
    "L03": {
      "required_outcome": "Determine whether CPU DS41F verify cost can be bent via exact MXFP4 weight-once grouping, zero-copy NPS4 local-first scheduling over interleaved mmap, and CSA2 compression-boundary transactional rollback.",
      "review_status": "preserved",
      "review_basis": "Main Neon XHigh review confirms DS41-VERIFY-2-CPU-MXFP4-NUMA-1 in handoffs/active/cpu-decode-roofline-program.md (cpu-decode-roofline-program) preserves the required operational outcome with exact code/literature bindings.",
      "task_refs": [
        {
          "owner": "handoffs/active/cpu-decode-roofline-program.md",
          "task_id": "DS41-VERIFY-2-CPU-MXFP4-NUMA-1",
          "task_text": "- [ ] **DS41-VERIFY-2-CPU-MXFP4-NUMA-1** [non-inference] Audit and harden exact CPU DS41F verification paths (`epyc-llama@32a68f07a`): (1) inspect `GGML_IQK_MXFP4=1` (`ggml-cpu.c:L4500-4512`) and `WSUM_FOLD` (`L6022,L8562-8564`) to verify weight-once expert streaming across `m=1..8` real trace occupancies and test batch-invariance across the `ne[1]<=4` kernel switch (`intake-3411`, `intake-3421`); (2) add a zero-copy `HiNa-MoE` local-page-affinity arm (`intake-3395`, keeping 96T interleaved mmap with zero 269 GiB repack and verifying MXFP4 17-byte page-boundary `/proc` NUMA maps) to `RT-6` placement replay; and (3) add `TreeSD-DS4`-style branch-isolated CSA2 compression-boundary rollback unit tests (`intake-3406`, preserving dense-retrieval MRCR parity against `intake-3405` eviction loss).",
          "acceptance": "Audit report + offline tests pass verifying exact MXFP4 weight-once/WSUM_FOLD behavior and ne[1]<=4 batch invariance, RT-6 replay outputs NPS4 local-first vs interleave remote-traffic metrics, and CSA2 compression-boundary partial-acceptance rollback matches serial replay bit-for-bit."
        }
      ]
    },
    "L04": {
      "required_outcome": "Lock static/slow-epoch hot-expert HBM residency + exact CPU cold execution as the sole hybrid arm (closing on-demand PCIe decode paging), harden CAFE-7 parity & graph-safe slot pooling, and build a realistic critical-path HBM scorer.",
      "review_status": "preserved",
      "review_basis": "Main Neon XHigh review confirms DS41-VERIFY-3-HYBRID-STATIC-PARITY-1 in handoffs/active/deepseek-v41-flash-evaluation.md (Tasks) preserves the required operational outcome with exact code/literature bindings.",
      "task_refs": [
        {
          "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
          "task_id": "DS41-VERIFY-3-HYBRID-STATIC-PARITY-1",
          "task_text": "- [ ] **DS41-VERIFY-3-HYBRID-STATIC-PARITY-1** [non-inference] Upgrade `epyc-inference-research/scripts/benchmark/moe_cache_keep_eldr.py` and the `CAFE-7` MI210 contract for static/slow-epoch hot-expert HBM residency with exact CPU cold execution (closing on-demand PCIe decode transfer given the ~20-22x PCIe-vs-DDR5 penalty and ~21-use break-even in `intake-3397`, `intake-3401`, `intake-3414`): (1) score per-HBM-byte critical-path savings `max(CPU, GPU+copy)` with concurrent CPU+GPU DDR5 contention (`intake-3401`, `intake-3415`), byte-weighted hit rates (`intake-3400`), sublinear CPU scaling check (`intake-3397` Fig. 3c), `MoEpic` local-exchange rollback (`intake-3399`), and `CoX-MoE` micro-batch re-read guard (`intake-3396`); and (2) specify `CAFE-7` split parity (`IsoMoE` `intake-3394` & `CrossArch-Det` `intake-3411`: route-pinned exactness with `-ffp-contract=off` and fixed top-6 merge order + free-route KLD gate), direct-packed MXFP4 read witness (`intake-3400`), and `SeqMoE` fixed-address HBM slot pool with ID-to-slot indirection (`intake-3418`) to preserve HIP graph capture.",
          "acceptance": "Updated `moe_cache_keep_eldr.py` + unit tests emit equal-HBM static-vs-whole-layer critical-path rankings on held-out DS41 traces (accounting for concurrent DDR5 contention and residual VRAM), and the `CAFE-7` split-parity + direct-MXFP4 + fixed-slot-pool spec/test harness passes offline."
        }
      ]
    },
    "L05": {
      "required_outcome": "Establish exact, zero-training cost-aware SpecFit & R0/R4 baselines (including np>1 multi-slot and zero-sync constraints) before any trained routing predictor is ever considered.",
      "review_status": "preserved",
      "review_basis": "Main Neon XHigh review confirms DS41-VERIFY-4-COST-CONTROLLER-SPEC-1 in handoffs/active/speculative-decoding.md (speculative-decoding-mtp-refresh) preserves the required operational outcome with exact code/literature bindings.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "DS41-VERIFY-4-COST-CONTROLLER-SPEC-1",
          "task_text": "- [ ] **DS41-VERIFY-4-COST-CONTROLLER-SPEC-1** [non-inference] Build an offline exact-routing-only SpecFit controller & zero-training baseline benchmark over `DS41-VERIFY-1-CENSUS-ORACLE-1` traces comparing: (1) `TurboSpec` goodput control (`intake-3425`) extended with `d=0` sunk-draft vs true no-spec comparison and non-linear expert-union cost; (2) `AdaSpec` multi-slot `np>1` per-request depth scheduling (`intake-3408`); (3) `R0` sliding-window/EWMA + `ST-MoE` spatio-temporal route-history cost estimation (`intake-3404`, `intake-3429`, `intake-3430`); and (4) `Fate` zero-training next-layer router probe (`intake-3420`, excluding lossy INT2 fallback) as the mandatory `R4` floor, enforcing zero extra per-step syncs (`intake-3427`) and top-k recall/F1 + renewal-rate regret metrics (banning inflated binary accuracy per `intake-3417`, `intake-3419`).",
          "acceptance": "Offline controller simulation + unit tests report held-out renewal-rate throughput, p95 latency, depth-choice regret, and controller overhead across all 4 zero-training baselines vs corrected static SpecFit and no-spec, issuing a GO/NO-GO verdict before any runtime or trained-predictor work."
        }
      ]
    },
    "L06": {
      "required_outcome": "Produce complete, same-era post-2026-11-29 measured SpecFit cost profiles (d=0..4 + true no-spec) and uncensored >=500-round DS41-CONF.1 calibration traces for both CPU-only and 1x MI210 hybrid lanes.",
      "review_status": "preserved",
      "review_basis": "Main Neon XHigh review confirms DS41-VERIFY-0-LIVE-COST-CALIB-1 in handoffs/active/deepseek-v41-flash-evaluation.md (Tasks) preserves the required operational outcome with exact code/literature bindings.",
      "task_refs": [
        {
          "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
          "task_id": "DS41-VERIFY-0-LIVE-COST-CALIB-1",
          "task_text": "- [ ] **DS41-VERIFY-0-LIVE-COST-CALIB-1** [inference] Run a bounded same-era (`preflight_membw.sh`, pinned chat-template dates per `intake-3411`) SpecFit & `DS41-CONF.1` calibration sweep on an experimental post-`v11` build (`DS41-VERIFY-0-SPECFIT-AUDIT-1`): measure every depth `d=0,1,2,3,4` plus true no-spec (without draft compute) at `d1k` and `d32k` separately on **CPU-only (S2 48T/96T)** and **Hybrid (S1 MI210 + 16T/48T)**, collecting `>=500` uncensored fixed-depth verify rounds (`p_min=0`) to calibrate native DSpark confidence vs position-only, temperature-scaled (`intake-3392`), and draft-entropy (`intake-3410`) survival curves under renewal rate (`intake-3393`, `intake-3425`).",
          "acceptance": "Signed calibration JSON records complete `d=0..4` + true no-spec ms tables (CV <=4%) for both CPU-only and hybrid recipes plus >=500-round uncensored `DS41-CONF.1` Brier/log-loss/regret report, with a clear stop-on-futility verdict for CPU-only speculation."
        }
      ]
    },
    "L07": {
      "required_outcome": "Monitor 2x MI210 Dual-GPU Hybrid Offload Sensitivity Arm (AdaOffload, MoE-Infinity, fMoE, NEO)",
      "review_status": "closed-with-basis",
      "review_basis": "Closed as dormant monitor: second MI210 is not yet installed; single-MI210 static hot-expert + CPU cold path takes precedence (P4). (M1 in handoffs/active/deepseek-v41-flash-evaluation.md; Trigger ONLY after second MI210 is installed, host PCIe switch topology is verified (bandwidth doubles only across separate switches), and single-MI210 static hot-expert baseline (P4) completes.).",
      "task_refs": []
    },
    "L08": {
      "required_outcome": "Monitor Trained Auxiliary Routing / Activation Predictors R1-R5 (SpecExperts, SeqMoE Forecaster, MoE-SpAc, ST-MoE)",
      "review_status": "closed-with-basis",
      "review_basis": "Closed as dormant monitor: EcoSpec (intake-3391) showed ~1% expert-union byte variance on DeepSeek-V3.1 and SpecMD (intake-3416) showed higher route recall did not guarantee faster caching; oracle headroom must be proven first. (M2 in handoffs/active/deepseek-v41-flash-evaluation.md; Trigger ONLY if P2 offline exact-route oracle clears >5% held-out renewal-rate uplift beyond context-conditioned C(d,z) AND P5 zero-training R0/Fate baselines leave >5% recoverable gap net of predictor overhead.).",
      "task_refs": []
    },
    "L09": {
      "required_outcome": "Monitor Sub-Expert Vertical FFN Splitting & Nested Cross-Precision Storage (MoEpic, PagedMoE)",
      "review_status": "closed-with-basis",
      "review_basis": "Closed as dormant monitor: DS41F currently targets exact MXFP4 semantics and whole-expert static placement; PagedMoE dynamic precision is lossy and SSD-to-DRAM driven. (M3 in handoffs/active/quantization-and-low-bit.md; Trigger ONLY if whole-expert static HBM residency hits severe fragmentation at small residual budgets (4-16 GiB) or operator explicitly authorizes a lossy nested-precision tier.).",
      "task_refs": []
    },
    "L10": {
      "required_outcome": "Record Rejected Lossy / Routing-Altering Mechanisms (PSR, SpecExperts Shortcut, SPICE Surrogates, Fate INT2, SpecMD Dropping, Unguarded FlashMemory Eviction) as knowledge-only / declined",
      "review_status": "closed-with-basis",
      "review_basis": "Closed as knowledge-only / declined mechanism: altering MoE routing or substituting low-rank/INT2 experts violates DS41-VERIFY's exact target semantics (SPICE lost 3.0-3.5 pts GSM8K; FlashMemory dropped 76%->48% on MRCR). Portable exact scheduling/cost pieces are already extracted into P3/P4/P5. (K1 in handoffs/active/deepseek-v41-flash-evaluation.md).",
      "task_refs": []
    },
    "L11": {
      "required_outcome": "Record Rejected Weak-Baseline / Non-Applicable Speculative & Accuracy-Inflated Papers (GammaTune, LTD RL, DDD, Specter Quantized-Copy Drafter, ExpertFlow-25, MoE-Beyond) as knowledge-only / declined",
      "review_status": "closed-with-basis",
      "review_basis": "Closed as knowledge-only: GammaTune benchmarks against average of depths 1-24 with no cost model; Specter requires a full quantized target copy as drafter (inapplicable to DSpark); ExpertFlow/MoE-Beyond report inflated all-inactive binary accuracy (~98.4% trivial on 6/384) and simulator-only numbers; DDD real gain is +4% with sync-per-check overhead. Extracted methodological lessons (renewal rate, sync budget, lookahead bound) are preserved in P1/P4/P5. (K2 in handoffs/active/speculative-decoding.md).",
      "task_refs": []
    },
    "L12": {
      "required_outcome": "Record Intel-AMX / PCIe-Only Baselines & Quarantined Operator Draft Anchor (TPP-Nano, CoX-MoE, ExpertFlow-24, Inline DS41-VERIFY Draft) as knowledge-only / declined",
      "review_status": "closed-with-basis",
      "review_basis": "Closed as knowledge-only: TPP-Nano is Intel AMX BF16-only (no Zen5 MXFP4/int8 decode eval); CoX-MoE targets AMX offline batching (micro-batch re-read caution captured in P4); ExpertFlow-24 relies on PCIe dynamic prefetch; intake-3390 is the operator's inline draft handoff (`stage1-unverified`), whose verified actionable items are independently grounded in P1-P6 via dive-verified intake-3391..3430 and live epyc-llama@32a68f07a. (K3 in handoffs/active/cpu-decode-roofline-program.md).",
      "task_refs": []
    }
  },
  "proposed_tasks": [
    {
      "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "task_text": "- [ ] **DS41-VERIFY-0-SPECFIT-AUDIT-1** [non-inference] Repair the confirmed live SpecFit depth-4 unreachability bug (`epyc-llama@32a68f07a` `src/llama-sync-plan.h:L63-97`, `common/speculative.cpp:L1602-1622,L2513-2541`, `scripts/emergency_serve.py:L171-179` passing 4 costs for `--spec-draft-n-max 4` with clamped `c4` log): enforce fail-closed complete depth-keyed cost profiles `(context_bucket, concurrency, placement)` enumerating all `d=0..K` under long-run renewal rate (`intake-3393`, `intake-3425`), explicitly charge sunk DSpark draft latency (`speculative.cpp:L2327`) when `d=0` is selected, audit `LLAMA_SPEC_EXACT` (`tools/server/server-context.cpp:L43,L92-113`), pin chat-template date strings across all DS41 A/A and parity harnesses (`intake-3411`), and extend `DS41-CONF.1` offline analysis with fixed-depth uncensored survival Brier/log-loss/regret, per-position temperature scaling (`intake-3392`), and draft-entropy (`intake-3410`) comparators."
    },
    {
      "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "task_text": "- [ ] **DS41-VERIFY-1-CENSUS-ORACLE-1** [non-inference] Build the offline DS41F verify-route census and exact-route oracle over retained `RT-10` traces (`epyc-inference-research/data/c26-campaign-20261130/`) covering all 40 learned MoE trunk layers uniformly (correcting the overturned V4 hash-routed-layer premise per `deepseek41.cpp:L109-111` and `intake-3421`): compute per-layer expert-union curves `U_l(r)`, `m=1..8` occupancy histograms, byte-weighted (not object-count, per `intake-3400`) residency hit rates, concurrent-contention cost fits (`intake-3401`), and a retrospective optimal-depth upper bound (`intake-3426`) comparing no-spec, context-conditioned `C(d,z)`, and exact-route oracle under renewal rate (`intake-3391` warns DS-V3.1 union variance was ~1% bytes)."
    },
    {
      "owner": "handoffs/active/cpu-decode-roofline-program.md",
      "task_text": "- [ ] **DS41-VERIFY-2-CPU-MXFP4-NUMA-1** [non-inference] Audit and harden exact CPU DS41F verification paths (`epyc-llama@32a68f07a`): (1) inspect `GGML_IQK_MXFP4=1` (`ggml-cpu.c:L4500-4512`) and `WSUM_FOLD` (`L6022,L8562-8564`) to verify weight-once expert streaming across `m=1..8` real trace occupancies and test batch-invariance across the `ne[1]<=4` kernel switch (`intake-3411`, `intake-3421`); (2) add a zero-copy `HiNa-MoE` local-page-affinity arm (`intake-3395`, keeping 96T interleaved mmap with zero 269 GiB repack and verifying MXFP4 17-byte page-boundary `/proc` NUMA maps) to `RT-6` placement replay; and (3) add `TreeSD-DS4`-style branch-isolated CSA2 compression-boundary rollback unit tests (`intake-3406`, preserving dense-retrieval MRCR parity against `intake-3405` eviction loss)."
    },
    {
      "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "task_text": "- [ ] **DS41-VERIFY-3-HYBRID-STATIC-PARITY-1** [non-inference] Upgrade `epyc-inference-research/scripts/benchmark/moe_cache_keep_eldr.py` and the `CAFE-7` MI210 contract for static/slow-epoch hot-expert HBM residency with exact CPU cold execution (closing on-demand PCIe decode transfer given the ~20-22x PCIe-vs-DDR5 penalty and ~21-use break-even in `intake-3397`, `intake-3401`, `intake-3414`): (1) score per-HBM-byte critical-path savings `max(CPU, GPU+copy)` with concurrent CPU+GPU DDR5 contention (`intake-3401`, `intake-3415`), byte-weighted hit rates (`intake-3400`), sublinear CPU scaling check (`intake-3397` Fig. 3c), `MoEpic` local-exchange rollback (`intake-3399`), and `CoX-MoE` micro-batch re-read guard (`intake-3396`); and (2) specify `CAFE-7` split parity (`IsoMoE` `intake-3394` & `CrossArch-Det` `intake-3411`: route-pinned exactness with `-ffp-contract=off` and fixed top-6 merge order + free-route KLD gate), direct-packed MXFP4 read witness (`intake-3400`), and `SeqMoE` fixed-address HBM slot pool with ID-to-slot indirection (`intake-3418`) to preserve HIP graph capture."
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **DS41-VERIFY-4-COST-CONTROLLER-SPEC-1** [non-inference] Build an offline exact-routing-only SpecFit controller & zero-training baseline benchmark over `DS41-VERIFY-1-CENSUS-ORACLE-1` traces comparing: (1) `TurboSpec` goodput control (`intake-3425`) extended with `d=0` sunk-draft vs true no-spec comparison and non-linear expert-union cost; (2) `AdaSpec` multi-slot `np>1` per-request depth scheduling (`intake-3408`); (3) `R0` sliding-window/EWMA + `ST-MoE` spatio-temporal route-history cost estimation (`intake-3404`, `intake-3429`, `intake-3430`); and (4) `Fate` zero-training next-layer router probe (`intake-3420`, excluding lossy INT2 fallback) as the mandatory `R4` floor, enforcing zero extra per-step syncs (`intake-3427`) and top-k recall/F1 + renewal-rate regret metrics (banning inflated binary accuracy per `intake-3417`, `intake-3419`)."
    },
    {
      "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "task_text": "- [ ] **DS41-VERIFY-0-LIVE-COST-CALIB-1** [inference] Run a bounded same-era (`preflight_membw.sh`, pinned chat-template dates per `intake-3411`) SpecFit & `DS41-CONF.1` calibration sweep on an experimental post-`v11` build (`DS41-VERIFY-0-SPECFIT-AUDIT-1`): measure every depth `d=0,1,2,3,4` plus true no-spec (without draft compute) at `d1k` and `d32k` separately on **CPU-only (S2 48T/96T)** and **Hybrid (S1 MI210 + 16T/48T)**, collecting `>=500` uncensored fixed-depth verify rounds (`p_min=0`) to calibrate native DSpark confidence vs position-only, temperature-scaled (`intake-3392`), and draft-entropy (`intake-3410`) survival curves under renewal rate (`intake-3393`, `intake-3425`)."
    }
  ]
}
```
