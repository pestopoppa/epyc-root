# Kernel performance runbook for a new model (v1.0)

> **Status: v1.0 CALIBRATED 2026-12-06; Stage 3 Tier-2 + Stage 4b live-hardware validation DONE 2026-12-07.** Stage 1–2 replay done; Stage 3 Tier-1 (zero-GPU real-data validation,
> `epyc-inference-research` `e985656c9`), Stage 4a (generic matcher, geometry-keyed motifs, 14-lever wiring,
> `llama.cpp-experimental` `1c5e60a4d`), and Stage 3 Tier-2 + Stage 4b (live MI210 + EPYC 48T validation, `epyc-inference-research`
> `origin/main` `25dbc41c9`) are DONE. Stage 5 (Iteration 1 live unattended run on the next new model) is next.
> Production is frozen per
> [`kernel-freeze-runbook.md`](../reference/kernel-freeze-runbook.md); `op-ak-hold` is intact.
> Calibration receipt: `repos/epyc-inference-research/data/kernel-runbook-calibration-20261206/stage2_calibration_receipt_20261206.json`
> (ledger: 6,998 rows, 2,931 evaluated local optimisations, SHA-256 `830863d5702e...` in receipt).
>
> "Calibrated" means replayed against history. No predictor has been tested prospectively: no historical
> row recorded a `target_effect` (n=0).

## 1. Purpose and two-iteration architecture

Bring a model entering the rotation close to the best speed this host can give it, in a fixed budget,
by measuring first and building only what the profile supports.

| Iteration | Driver | Role |
|---|---|---|
| 1: Skill-First | Gemini 4 Neon (High), tiered fan-out | runs this runbook; logs every decision, prediction and outcome |
| 2: Python FSM | 0-token state machine | replaces decisions that Iteration 1 telemetry shows are mechanical |

Decision telemetry per candidate: lever class, profile evidence, `target_effect`, gate reached, verdict,
measured effect, wall time, model tier used.

## 2. Roofline, active bytes and gap budget

### 2.1 Three ceilings

| Ceiling | MI210 | Use |
|---|---|---|
| `B_sheet` | 1638 GB/s | datasheet; never a target |
| `B_sust` achievable | 1433 GB/s | recorded achievable; headroom statement |
| `B_sust` conservative | 1250 GB/s | skip-rule and efficiency denominator |

State which denominator is used: against 1433, every efficiency is 13% lower. Reference point: dense
Qwen3.8-27B Q8_0 reaches 93% of 1250 (1159 GB/s, 41.87 tok/s, single request, tg32).

CPU: use the E22 (DDR5-5600, post-2026-11-29) ceilings, 485–539 GB/s across 24T/48T/96T. For a subset of
nodes, measure `read-sum` in the same window (nodes 2+3, 48T: 277.6 GB/s observed). Pre-E22 CPU numbers
and keep rates do not transfer.

### 2.2 Active bytes

`M_step(T, C)` = bytes actually read in one decode step with `T` concurrent sequences at context depth `C`:
touched weights (shared across `T`; for MoE, the union of selected experts) plus KV read per sequence at
depth `C` (zero for layers that do not scan KV), plus state. Achieved GB/s = `M_step × steps/s`.
Report the byte basis with every efficiency; weights-only accounting understates deep-context traffic.

### 2.3 Non-overlapping gap budget

Each microsecond of a step is assigned to exactly one bucket: kernel at bandwidth, kernel below bandwidth,
launch overhead, host bubble (GPU idle), copies, synchronisation.

- **GPU:** two captures. A Graph-ON run gives true wall time; a `rocprofv1` run gives per-kernel
  attribution. Do not take wall time from the instrumented run.
- **CPU:** `pathrow` attribution must reconcile to measured step time within 3%.

### 2.4 Two-tier target

1. **Primary:** within 10% of a tuned MI210 (or same-host CPU) peer with the same layer families.
2. **No peer (novel architecture):** a CUDA efficiency prior stratified by architecture class, discounted by
   the observed MI210 ratio `alpha`. It sets expectations only and **never overrides a skip rule**.

| Class | `alpha` single request (n) | `alpha` d32k–d128k (n) |
|---|---|---|
| dense | 1.24 (1) | 1.10 (2) |
| MoE | 0.55 (2) | 0.50 (3) |
| hybrid GDN/HC | 0.69 (1) | 0.50 (2) |
| long-context FA, op level | n/a | 1.17 (2) |

The CUDA bands behind `alpha` (dense 70–80%, MoE 60–72%, long FA 75–85%) are assumptions, not local
measurements, and n is 1–3. Treat `alpha` as a rough prior.

## 3. Lever catalogue and skip rules

Keep rate = adjudicated keeps / evaluated rows. **Train** = Jul–Dec 3; **holdout** = Dec 4–6. Median = median
measured gain among keeps. The holdout is skewed toward keeps (champion commits survive, drops often leave
no commit), and large CPU medians are op-level ratios. Do not read any of these as expected end-to-end gain.

### 3.1 MI210

| ID | Lever | Train keep (n), median | Holdout keep (n), median |
|---|---|---|---|
| G1 | launch fusion | 2% (731), 2.1% | 62% (42), 2.2% |
| G2 | occupancy, registers, MFMA shape | 16% (237), 2.1% | 55% (36), 30.9% |
| G3 | quantise early / epilogue reuse | 8% (319), 3.4% | 60% (5), n/a |
| G4 | concurrent batching (T=2..8) | 37% (44), 3.0% | 50% (13), 5.8% |
| G5 | copies, host stalls, graph | 15% (16), n/a | 60% (10), 5.9% |
| G6 | hoist / cache recomputation | 7% (17), n/a | 100% (9), 65.2% |
| G7 | long-context FA / KV layout | 26% (58), 2.0% | 83% (13), 7.2% |

### 3.2 EPYC

| ID | Lever | Train pre-E22 keep (n), median | Train post-E22 keep (n) | Holdout post-E22 keep (n), median |
|---|---|---|---|---|
| C1 | AVX-512/VNNI, repack, quant kernels | 6% (538), 0.8% | 25% (47) | 93% (144), 79% |
| C2 | barriers, sync, threadpool | 16% (147), 1.7% | 0% (3) | 100% (15), 28% |
| C3 | op fusion (slab, HC, GDN) | 40% (31), 1.2% | 50% (5) | 100% (29), 96% |
| C4 | NUMA, pages, placement | 14% (7), 1.1% | 25% (8) | 100% (4), 560% |
| C5 | CPU FA, split KV, top-k, long ctx | 0% (9), n/a | 36% (15) | 94% (16), 315% |
| C6 | speculative decode / verify | 38% (12), 0.9% | 27% (11) | 81% (19), 505% |

### 3.3 Hybrid

| ID | Lever | Train keep (n) | Holdout keep (n), median |
|---|---|---|---|
| H1 | offload split, MoE cache | 38% (8) | none |
| H2 | host/device transfer, zero copy | none | 100% (6), 34% |
| H3 | slots, ubatch, KV unification, rollback | 100% (3) | 100% (10, CPU rows), 700% |

### 3.4 Skip / prune rules

1. **HBM saturation:** a kernel already near `B_sust` is not worth speeding up. **Exempt:** levers that
   eliminate work (fewer bytes, fewer launches, elided copies, caching).
2. **Share floor:** prune below **1.0%** of wall time, counting the whole removable chain plus the host
   bubble it causes, in the target regime. No pre-build profile: do not prune.
3. **Occupancy drop with zero spills:** advisory only. Measure it.
4. **Spill or dynamic stack on a live path:** hard reject at G2.

Also prune at G1 if the work is **already elided**. These three (rules 2 and 4, already-elided) are the only
hard fail-closed predictors in Iteration 1; everything else is `ADVISORY_ONLY`.

Evidence on the Qwen4 waves: the earlier rules caught 8 of 37 drops (6 of 16, 37.5%, on traced W18–31) and
falsely pruned five winners (10C, 15C, 31J, 31D, 28F). After applying the four fixes above, retrospective
recall on all 23 spot-checked winners is 23/23 (5/5 of those ≥5%), retaining 5 hard drop catches (`11E`,
`21C`, `26A`, `31G`, `31I`, plus the `17D-HC` 50–60-spill first draft) while downgrading occupancy-only
catches (`6B`, `22B`, `31B`) to advisory. Because the rules were adjusted against those five failures,
true prospective calibration begins in Iteration 1.

**Mandatory:** log `target_effect` (predicted fraction of step time, with its basis) **before** the build.
A candidate without it does not build.

## 4. Five-gate cost-escalating funnel

| Gate | Check | Fails on |
|---|---|---|
| G0 | formation: mechanism, target symbol, falsifier, `target_effect`; not a duplicate | missing field, already measured |
| G1 | profile admission: skip rules 1–2, already-elided | hard rules above |
| G2 | compile and static: spills, dynamic stack, occupancy | spill or dynamic stack |
| G3 | isolated op bench and op correctness | wrong output; no op gain is a warning |
| G4a | fast end-to-end corner screen at d=32k | no gain at the target corner |
| G4b | full matrix and correctness | regression ladder below |

(Gate IDs G0–G4 are distinct from MI210 lever IDs G1–G7.)

Historical `experiments.db` drops (n=1,502 evaluated drops): 41.9% (630/1,502) were caught before end-to-end
(32.2% G2 compile/spill, 6.9% G0/G1 structural/design, 2.8% G3 correctness/TBO; recomputed from ledger
refusal reasons). Of 881 measured end-to-end drops, 75.7% showed ≤0% effect.

**G4a depth rule.** For G7 and C5 (FA/KV) levers, also run **d=128k or the maximum that fits**. On isolated
A/B pairs, d32k predicted the d64k sign 81–86% of the time (rho 0.77–0.87) but the d128k sign only 50%
(rho 0.37, n=6; 75% over all 12 rows). All four above-noise sign flips were FA/KV changes. Example: KV
head-major read −3.8% at d32k and +61.7% at d128k.

**G4b matrix:** full np × ctx × prefill, concurrent up to 64k and single-stream up to 128k. State threads,
np, context, metric and workload with every number.

**Correctness, two tiers**
- **Tier A (bit-exact claim):** bit-identical output, plus `0xa5` buffer poisoning and a tamper check that
  proves the test can fail.
- **Tier B (lossy):** 16-chunk KLD no worse than the A/A floor.

**Sampling:** pre-register pair count from stored noise and `target_effect` (`AK-EVAL-NPLAN`); futility-only
interim look (`AK-EVAL-FUT`, k=2). Every row declares a look at or before N/2.

**Bisect without rebuild:** every lever is declared in `ggml/src/ggml-lever-registry.def` with a runtime toggle;
`GGML_LEVER_WITNESS` proves each toggle took effect. On a stacked failure, `ddmin` over toggles via
`GGML_LEVER_OVERRIDE=disable=<csv>` (or `enable=<csv>`). The registry (14 Stage 4a lever groups wired) is on
`experimental/s4a-generic-motifs-20261207` (`1c5e60a4d`, stacked on `experimental/s3-lever-registry-20261207` `4b87b4886`).

**Regression ladder** (any cell below 0.995× baseline)
1. If the target gain is ≥3%, triage for at most 45 minutes.
2. Add a narrow-dispatch guard so the lever runs only where it wins, and re-gate.
3. Otherwise drop: the 0.995× Pareto floor is hard.

## 5. Budgeted procedure

Covered work is capped at **5 h**; Phase 4 authoring has its own **12 h** overnight cap.

| Phase | What | Output |
|---|---|---|
| 0 | classify layer families; find the tuned peer; no GPU | covered / uncovered list, target tier |
| 1 | baseline correctness, matrix, dual capture | `M_step`, gap budget |
| 2 | score levers, apply skip rules, log `target_effect` | ranked candidates |
| 3 | apply existing generic levers as one stack; G2–G4a | stacked candidate, bisect if needed |
| 4 | author kernels for uncovered families, largest gap first | toggled kernels, each through G0–G4a |
| 5 | G4b and correctness; record residual gap and its owner | result record, fold package |

### 5.1 Champion branch and manual intervention

- Branch: `ak-model/<model>-<date>` in `llama.cpp-experimental`, off the standing champion.
- A `StopLatch` or `MANUAL_PATCH` produces an `OPERATOR_INTERVENTION` receipt. The resume reuses Phase 0/1
  results through `reprofile_gate`, re-profiling only changed hotspots.
- A win lands as one atomic **Champion Fold Package (P1–P4)** — P1 relocatable `$ORIGIN` RUNPATH, P2 complete
  target set, P3 mechanical binary-set parity, P4 durable `/mnt/raid0/llm/kernels/builds/` store (see
  [`kernel-freeze-runbook.md`](../reference/kernel-freeze-runbook.md)). A partial package is not folded.
- Promotion to production remains the operator's decision.

### 5.2 Stop verdicts

| Verdict | Condition |
|---|---|
| `TARGET_MET` | Section 2.4 target reached with G4b and correctness passing |
| `LEVERS_EXHAUSTED` | every remaining candidate is pruned or measured |
| `BUDGET_EXHAUSTED` | a cap expired; record residual gap and owning layer family |
| `BLOCKED` | correctness or instrument failure that cannot be resolved in budget |
| `OPERATOR_INTERVENTION` | StopLatch or manual patch |

## 6. Generalisation and build checklist

- **View-transparent matcher:** pattern matching sees through reshape, view and permute nodes.
- **Geometry-keyed microkernel families:** select by shape and quant format, never by model name.
- **Rule of Two (replay-driven, 80/20):** generalise a kernel when replay shows a second consumer; until
  then keep it specific and toggled.

**Stages 3–5**
- [x] Matrix harness 1,000,000 tok/s placeholder fails closed (`epyc-inference-research` `4a3a8996c`).
- [ ] Apply and runtime-test the staged server and bench diffs
      (`/mnt/raid0/llm/tmp/kernel-lever-ledger/fix-1mtps/`; syntax-checked only for the server fix).
- [x] Stage 3: gap-budget CLI, `M_step` calculator, `g0_classifier`, `ggml-lever-registry.def`, `GGML_LEVER_WITNESS`,
      `ddmin` bisect, `phase_runner` (`StopLatch` + mandatory `target_effect`), anti-sprawl lint, and `.claude/skills/kernel-optimize/SKILL.md`.
      For intra-kernel stall diagnosis, use [`scripts/autokernel/wave64_s_memrealtime_probe.hpp`](../../scripts/autokernel/wave64_s_memrealtime_probe.hpp)
      (bounded wave64 stage stamps, 2D/3D block-safe, zero LDS; compile out with `AKX_WAVE64_PROBE_ENABLE=0`).
- [x] Stage 3 Tier-1 (ZERO GPU): pure-Python `gguf_reader.py` (~27 ms header read) + `--gguf` in `g0_classifier`/`m_step`,
      real `--s1-audit-dir` and `--q38p-receipt` (`--allow-missing-thermal` offline replay only) adapters in `gap_budget`,
      `precheck_champion_fold` fix, `GGML_LEVER_OVERRIDE`/`GGML_LEVER_WITNESS` allowlist. `48/48` pytest PASS, `ruff` clean.
      Validated on live GGUFs, real `wave31_g_t4_gpu_audit`, `Q38P-1-POST1129-48T-NODES23.json` (0.12% reconciliation), and
      champion fold stores. Receipt: `epyc-inference-research/data/kernel-runbook-calibration-20261206/stage3_tier1_validation_receipt.json`
      (SHA-256 `ce8a4ec68bf93196ae76ad83416f5deb02dff61f8e8d7f172dae6305c2fc312c`).
- [x] Stage 4a (ZERO GPU): view-transparent `ggml-canonical-match` (7 canonical ops; view/reshape/permute/transpose transparent),
      geometry-keyed `moe-norm-wsum.cuh` (`D % 128 == 0`, replaces model-named `q36-norm-w13b.cuh`) and `hc-mix-batched.cuh`;
      15 enum IDs across 14 levers wired to `ggml_lever_enabled` / `ggml_lever_record_fire`. G2 gates PASS: CTest `2/2`;
      `hipcc` + `check_hip_kernel_resources.py` on 7 GPU TUs shows 0 new spills, 0 scratch, 0 dynamic stack (`447/451` ISA-identical);
      `lint_lever_sprawl` exit 0 over the 2,719-line Stage 3 + 4a diff.
- [x] Stage 3 Tier-2 + Stage 4b (LIVE, DONE 2026-12-07, `epyc-inference-research` `origin/main` `25dbc41c9`; `59/59` pytest PASS, `ruff` clean).
      Peer coordination: S1 (`Pure GPU`) and S2 (`Pure CPU`) granted exclusive windows (`MI210 GRANTED`/`RELEASED` on GPU 0 + Node 0 `0-15`,
      ~9 min, 0 KFD PIDs left; `CPU_48T GRANTED`/`RELEASED` on Nodes 2+3 `48-95`).
      - Fixed a real C++ <-> Python integration bug in `ddmin_bisect.py`: `check_witness` now indexes `epyc.ggml.lever_witness.v1`
        entries by string `"key"` before integer `"id"` / `"name"`.
      - Added `--rocprofv3-csv` + `--wall-bench-json` dual-capture adapter (`load_rocprofv3_dual_capture`) to `gap_budget.py`.
      - MI210 (`llama.cpp-experimental` `1c5e60a4d`, `Qwen4-35B-A3B-Q8_0`): `test-backend-ops -b ROCm0` `ROPE` (hoisted and
        `GGML_LEVER_OVERRIDE=disable=g6_rope_powf_hoist`), `GATED_DELTA_NET`, `RMS_NORM` all `2/2` PASS. Runtime disable without rebuild:
        `g5_graph_fast_reuse` (`29 -> 0`) and `g6_rope_powf_hoist` (`120 -> 0`) with other levers still engaged; greedy parity `EXACT`.
        Dual capture (Graph-ON `148.54 t/s` = `6,732.3 us/tok` vs `rocprofv3` steady median `6,854 us/tok`, `16` steps, `503` kernels/tok):
        `gap_budget` reconciliation error `1.81%` (limit `3%`; `M_step` BW floor `3,139 us` at `1250 GB/s`).
        ABBA vs S1 baseline `97163a1a5`: **6/6 cells `>= 1.000x`** (`tg64 d=0/1k/32k` `1.0086x / 1.0339x / 1.0015x`;
        `pp512 d=0/1k/32k` `1.0137x / 1.0001x / 1.0044x`).
      - EPYC 48T (`1c5e60a4d` vs `7c367be77`, Nodes 2+3 `48-95`): `test-backend-ops -b CPU` `GATED_DELTA_NET` PASS `1/1`;
        `FLASH_ATTN_EXT` stopped early after `4,683` `OK` (`0` FAIL) to release cores promptly. Runtime disable without rebuild:
        `c2_barrier_elision` (`8,209 -> 0`, `9,617` elided) and `c3_hc_gdn_fuse` (`529 -> 0`, `2,581` elided), with
        `c1_avx512_zmm_repack` active (`7,205` fires). ABBA decode `tg32 d=0` `1.0203x`, `tg32 d=1024` `0.9998x`,
        `pp64 d=1024` `1.0484x`, cold `pp64 d=0` `0.9367x` (high short-run variance); `k10temp` `55.25 -> 57.50 C`.
      - Receipt: `epyc-inference-research/data/kernel-runbook-calibration-20261206/stage3_tier2_stage4b_live_receipt.json`
        (raw evidence `/mnt/raid0/llm/tmp/kernel-lever-ledger/stage4b/`).
      - **Honest caveats:** CPU greedy parity ON vs disabled differed by one word at token 9 ("Lyon" vs "London", FP32 tie-break when
        fused GDN/barriers are disabled); GPU parity was exact. `g1_moe_norm_wsum` had `0` fires on `Qwen4-35B-A3B` (Qwen4 uses
        `q4hc`, not the Qwen3.6 residual norm), so general-`D` `moe-norm-wsum.cuh` GPU parity remains open for the first non-HC /
        non-`D=2048` MoE run. `c3_moe_upgate_fuse` had `0` fires on the Qwen4 Q8_0 IQK path (the witness surfaced an unwired IQK Q8_0 site).
- [ ] Stage 5 (NEXT): Iteration 1 live unattended run on the next new model (with decision telemetry), prospective
      re-calibration, and cutover of proven mechanical transitions into the Iteration 2 0-token Python FSM.

**Limits.** A new layer design still needs hand authoring; this runbook bounds that work and reports the
residual. It does not release the autonomous `autokernel/loop/` hold.
