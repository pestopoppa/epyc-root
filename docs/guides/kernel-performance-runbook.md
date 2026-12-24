# Kernel performance runbook for a new model (v1.2)

> **Status: v1.2 UPDATED 2026-12-24.** The front door is now **Regime A (Bulk-First Macro-Blitz)** in
> [`bulk-kernel-optimization-runbook.md`](./bulk-kernel-optimization-runbook.md). It is mandatory: run `B0 -> B4`
> before any marginal iteration (`M5`). `M5` stays locked until the Macro-to-Micro Exit Gate passes and the operator
> opts in.
>
> Builds on:
> - `V14-LEVER-REGISTRY-AND-SPRAWL-GATE-1`: llama `aa4f5884e`, `339` levers.
> - The Dec 14–24 `AKX` gate suite: `gfx90a_hazard_gate`, `noisy_incumbent_receipt_check`,
>   `runbook_canary_abba_audit`, `megaverify_hip_contracts`, `evaluator/correctness`.
>
> No benchmarks were run for this revision. Historical v1.1 and v1.0 status follows unchanged.
>
> **v1.1 status: UPDATED 2026-12-14** — distils the Dec 7–14 sprints (blueprint: 4 read-only cross-family audits;
> no benchmarks run for this revision). Host is now **dual MI210** (§2.1). Standing champion:
> `production-consolidated-v13.1@b50185a54`. The Dec 7 Stage 4a branch (`1c5e60a4d`) was never folded into v13.1
> (merge base `7c367be77`); Stage 4a is being forward-ported onto `experimental/s4a-v13p1-lever-registry-20261214`.
> Until that branch passes the G0 branch capability preflight (§4), registry/witness/ddmin steps are `BLOCKED` on
> any v13.1-derived branch. Stage 5 (prospective Iteration 1 run) is still next. New v1.1 lever families and rules
> are `ADVISORY_ONLY` Iteration-1 priors unless marked hard. Landed: Wave 1 `epyc-root` runbook/skill/gates
> (this tree); Wave 2 `epyc-inference-research` `origin/main` @ `8a6645d54` LIVE (`bulk_planner.py`, `bulk_wave_driver.py`,
> `179 passed, 1 skipped`, `ruff` clean; builds on v1.1 Stage 3 CLIs `ccc60c5ba`: `check-capabilities`,
> fail-closed `attest-fold`); Wave 3 `llama.cpp-experimental` local branch
> `experimental/s4a-v13p1-lever-registry-20261214` @ `f5fc9294f` off `production-consolidated-v13.1@b50185a54`
> (static gates only; no live GPU/CPU smoke yet). Historical v1.0 status follows unchanged.
>
> **v1.0 status: CALIBRATED 2026-12-06; Stage 3 Tier-2 + Stage 4b live-hardware validation DONE 2026-12-07.** Stage 1–2 replay done; Stage 3 Tier-1 (zero-GPU real-data validation,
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

**Two-regime entry (v1.2):**
- Every run enters **Regime A** (`B0 -> B4`) in
  [`bulk-kernel-optimization-runbook.md`](./bulk-kernel-optimization-runbook.md) §2–§3, with hard rung preemption.
- This runbook's phases and gates are the per-candidate machinery inside each bulk wave.
- **Regime B** (`M5` marginal polish) is opt-in only, after the exit gate passes.

## 2. Roofline, active bytes and gap budget

### 2.1 Ceilings (single-MI210 unless stated)

| Ceiling | Single MI210 | Use |
|---|---|---|
| `B_sheet` | 1638 GB/s | datasheet; never a target |
| `B_sust` achievable | 1433 GB/s | recorded achievable; headroom statement |
| `B_sust` conservative | 1250 GB/s | skip-rule and efficiency denominator (per device) |
| large-GEMV measured | 1,251.7 GB/s | 87% of 1433 (EIR `ab77a28f2`) |
| small-GEMV latency floor | 271 / 502 / 781 GB/s | at `2048²` / `2048×5120` / `5120²`; small shapes are latency-bound |
| launch cost | ~3.4 µs/launch | `hipLaunchKernel` (`3109a64f7`) |
| FP16-MFMA compute | ~80 TF practical | best 82.42 TF folded EXL3 vs 78.78 TF hipBLAS FP16 (`17408×5120, M=512`, `2c6492071`) |

Large-`M` prefill levers skip against the **compute** ceiling, not HBM bandwidth.

**Dual-MI210 topology.** Attest ordinals before every run; `rocm-smi` order differs from HIP order:

| HIP ordinal | PCI BDF | NUMA | `rocm-smi` |
|---|---|---|---|
| `HIP 0` | `0000:43:00.0` | 1 | `GPU[1]` |
| `HIP 1` | `0000:23:00.0` | 2 | `GPU[0]` |

Record split mode (`DP2` / `layer` / `tensor` / hybrid) with every multi-GPU number.

State which denominator is used: against 1433, every efficiency is 13% lower. Reference point: dense
Qwen3.8-27B Q8_0 reaches 93% of 1250 (1159 GB/s, 41.87 tok/s, single request, tg32).

CPU: use the E22 (DDR5-5600, post-2026-11-29) ceilings, 485–539 GB/s across 24T/48T/96T. For a subset of
nodes, measure `read-sum` in the same window (nodes 2+3, 48T: 277.6 GB/s observed). Pre-E22 CPU numbers
and keep rates do not transfer.

**Cool-48T placement.** Run 48T CPU benchmarks on Nodes 2+3 (`numactl --interleave=2,3 --physcpubind=48-95`;
DIMMs 9–22 °C cooler than Nodes 0/1, `41d98b57a`); keep light services on `0-47`; log per-cell DIMM temps.
Never compare the legacy Node-1 crown (`--interleave=1,2,3`) with cool-48T numbers.

### 2.2 Active bytes

`M_step(T, C)` = bytes actually read in one decode step with `T` concurrent sequences at context depth `C`:
touched weights (shared across `T`; for MoE, the union of selected experts) plus KV read per sequence at
depth `C` (zero for layers that do not scan KV), plus state. Achieved GB/s = `M_step × steps/s`.
Report the byte basis with every efficiency; weights-only accounting understates deep-context traffic.

Multi-device and hybrid runs replace the scalar with resource vectors: `M_HBM[g]` (sharded + mirrored weights,
selected KV, indexer/state), `M_host[n]`, and directed transfers `M_H2D[g]`, `M_D2H[g]`, `M_peer[g,h]`. Count
MCT2 (`--moe-cache-mib`) banks at their padded size (`ggml_backend_buft_get_alloc_size`, `dac4cbfa2`).

- **Real-text MoE calibration (`C8`, `ab76250ef`):** real text touches 33.1–33.9 GB of distinct expert bytes vs
  20.97 GB for synthetic `llama-bench` prompts. Calibrate MoE `M_step` on real text only.
- **Speculative decode:** state bytes per *emitted* token (accepted + bonus), not per verify step.

### 2.3 Non-overlapping gap budget

Each microsecond of a step is assigned to exactly one bucket: kernel at bandwidth, kernel below bandwidth,
launch overhead, host bubble (GPU idle), copies, synchronisation.

- **GPU:** two captures. A Graph-ON run gives true wall time; a `rocprofv3` run gives per-kernel
  attribution (`gap_budget --rocprofv3-csv --wall-bench-json`). Do not take wall time from the instrumented
  run. Reconciliation `<= 15%` gate (single board observed 1.8%).
- **Multi-device:** reconcile the **critical-path** wall across GPU0 + GPU1 + CPU; never sum overlapping busy times.
- **CPU:** `pathrow` attribution must reconcile to measured step time within 3%.
- **Intra-kernel stalls:** the zero-LDS `s_memrealtime` probe (`f4c6f663e`) is compile-only so far; keep
  `AKX_WAVE64_PROBE_ENABLE=0` in release and timing builds.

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

### 3.3a New families (v1.1, `ADVISORY_ONLY` Iteration-1 priors; no keep rates yet)

| ID | Lever | Dec 7–14 evidence and constraints |
|---|---|---|
| G8 | activation-domain transform folding (Hadamard / trellis / EXL3) | folded wave64 GEMV 742.7 GB/s (`f8ff08389`); fused MFMA 82.42 TF (`2c6492071`); fused MoE 1.20–1.33× np=1, 4.26× np=16 (`cab0f9b60`) |
| G9 | dispatch-ladder and silent-fallback elimination | highest-ROI family: EXL3 `K=5` oracle 16.2×; `gv7_rows` 2.02× (`48822efca`); `KPF-42` dense fallback 52.9% → 0.0% (`ad776c3e0`); `Q4_MF_MAX`; QSA unified Q4 V guard (`707286a54`) |
| G10 | precision path and table selection on `gfx90a` | native fp64 RoPE (`fae61af3b`, 4.13e-7 vs 0.458 fp32 err at 1M/2M); TABLE16 IQ4_XS convert +8.55% `GET_ROWS` (`05ff1c1d9`) |
| G11 | MoE single-flight / decode-once / T-banded scheduling | Q4_K wave-40 single-flight (`fdfabc802`, 557 vs 544 t/s at −15 GiB VRAM); grouped variant opt-in (`80ef3b946`) |
| G12 | streaming int8 MFMA for k-quants (`Q4_MF`) | +21..44% pp4..24 (`406a6fffe`); must shape-gate `M >= 3` (−22.2% at `M=1`) |
| G13 | host-mapped / zero-copy weight residency | `LLAMA_PLE_PINNED=1` −10.73 GiB VRAM, bit-exact (`079088017`) |
| H4 | dual-MI210 (DP2 / layer / `-sm tensor` / sharded MoE) | DP2 first for throughput (+25–30%, `b703a9541`); HIP internal AllReduce over RCCL-SHM (`9300776de`); `-sm tensor` wins prefill (2.47×, `3160d1240`), layer split wins DS41F stability; never judge MoE cache by hit rate alone |

**C5/C3 refinements:** `CPU-QSA-ELIDE-ASYM-1` (`92cc6bbc2`, 3,888/3,888); `#33664` tiled quant-KV FA (`59f58fe0a`)
must be compared against the default IQK arm, not `iqk0`; `kshift` H2/H3 Hadamard fix (`f810599a6`); `K31A`
compact positions (`1b25fd07c`, hybrid HTTP 400 guard).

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

**v1.1 rules (hard unless noted):**
5. **Zero target-path engagement / already hoisted pre-op:** hard prune (`VERIFY-QUERY-ROT-HOIST-AUDIT-1`, `df75d8685`).
6. **Static-shape graph reuse:** a lever that makes per-step batch/verify `M` dynamic must report HIP-graph reuse
   count; reject if reuse drops without compensating work saved (`DF2-CONFIDENCE-TRUNC`, 433 → 180, −25..31%).
7. **Microbench gains carry zero promotion weight:** every G0/G4 receipt records `path_engaged`, `vram_delta_gib`
   and `build_flags`.
8. **Default-arm control:** never report a speedup only against a disabled arm (`#33664`: 1.4–3.0× vs `iqk0`,
   1.009×/0.984× vs default IQK).
9. **Acceptance change ≠ kernel speedup:** speculative/MTP comparisons need matched acceptance, prompt corpus and
   `finish_reason` distribution, plus a negative-workload arm.
10. **Commit-stamped receipts:** never overwrite a receipt filename across commits; keep performance, quality,
    instrument validity and artifact identity as separate verdicts.
11. **Feature overhead contracts:** availability/safety features (e.g. `HSF` `<= 3%`, `QSA_TOPK_SORT` opt-in)
    carry explicit overhead contracts distinct from the 0.995× default-ON floor. Never revert a correctness repair
    (e.g. `369c6be91`) to restore a corrupt faster baseline.

**Mandatory:** log `target_effect` (predicted fraction of step time, with its basis) **before** the build.
A candidate without it does not build.

## 4. Five-gate cost-escalating funnel

> **v1.2:** In Regime A, the gates run as the **Wave-33 batched-stack protocol**
> ([bulk runbook §4](./bulk-kernel-optimization-runbook.md#4-wave-33-bulk-execution-engine-every-b1b4-wave)):
> 1. Disjoint lanes pass a 7-gate offline pack.
> 2. One build is screened with batched `GGML_LEVER_OVERRIDE`/`GGML_LEVER_WITNESS` and `-ub 8` KLD.
> 3. A compound stacked ABBA runs, checked by `noisy_incumbent_receipt_check.py`.
> 4. On failure, `ddmin_bisect` isolates the culprit (0 rebuilds). On a pass with 4 or more levers, a LOO screen
>    prunes free-riders.
>
> Bulk ends only at the **Macro-to-Micro Exit Gate**
> ([bulk §5.2](./bulk-kernel-optimization-runbook.md#52-hard-macro-to-micro-exit-gate-all-4-must-hold)). `M5` is
> capped at 2 h of hardware time and 20 candidates, and a family halts after **8 consecutive `< 3%` attempts with 0
> KEEPs**.

| Gate | Check | Fails on |
|---|---|---|
| G0 | formation: mechanism, target symbol, falsifier, `target_effect`, executed-path hypothesis, pre-declared numeric bar; not a duplicate; branch capability preflight; topology/ordinal attestation | missing field, already measured, branch lacks registry |
| G1 | profile admission: skip rules 1–2 and 5, already-elided, fallback inventory, CPU `n_kv` vs L3 residency | hard rules above |
| G2 | compile and static: spills, dynamic stack, occupancy, MFMA hazard, header fan-out, Wave64 preflight, VGPR/graph reserve | spill, dynamic stack, MFMA hazard |
| G3 | isolated op bench and op correctness, boundary sweep, small-batch KLD | wrong output; no op gain is a warning |
| G4a | fast end-to-end corner screen at d=32k, thermal-gated | no gain at the target corner |
| G4b | capability-based matrix and correctness | regression ladder below |

**G0 branch capability preflight.** Before Phase 3, confirm `ggml/src/ggml-lever-registry.def`,
`ggml/src/ggml-canonical-match.cpp` and `GGML_LEVER_WITNESS` exist (and fire) on the champion-derived branch.
Attest topology: HIP ordinal, PCI BDF, NUMA node, split mode (§2.1).

**G1 fallback inventory (Phase 1, before any authoring).** `rocprofv3 --kernel-trace --stats` on the real
serving path; flag any kernel matching `oracle` / `generic` / `dense-fallback` above 1% share and verify the
executed attention/collective/quant route (never trust requested flags). CPU: check `n_kv` against L3 capacity;
`FA_ROW_PREFETCH` flipped sign between L3-resident d32k and DRAM-resident d64k.

**G2 static additions.**
- **CDNA2 MFMA hazard gate** (hard): `hazard.py` on every MFMA TU; no inline asm mixing SDWA with MFMA (`48ed21a46`).
- **Header-edit fan-out:** editing a shared `.cuh`/`.h` runs `check_hip_kernel_resources` on every includer TU (`a7c6140b4`).
- **AKX Wave64 lexical preflight** for CUDA ports: `scripts/autokernel/reciprocal_source_preflight.py --wave64` (`1b5eccc48`).
- **VGPR and graph-node/scratch reserve** for data-reuse and repool levers (`W32X-2tok` 250/256 VGPR → 1.61× slower; `561d81dd8`).

**G3 additions.** Tile/guard boundary sweep `M ∈ {bm-1, bm, bm+1, 2*bm-1}` with NaN/`0xa5`-poisoned outputs;
`-ub 8` small-batch KLD with cross-batch A/A floor; zero-KLD canary on an untargeted model for any dispatch-ladder
edit; `HIPBLAS_ATOMICS_NOT_ALLOWED` nondeterminism triage before blaming a kernel; greedy-SHA and MTP-acceptance
drift check; asymmetric K/V pair grid (`q8_0/q4_0`) plus FP32 GDN state invariant (`K5`); long-position FP64 RoPE
oracle.

**G4a/G4b thermal gates.** MI210: wait until HBM `<= 72 °C` before each cell, log `(hbm_c, junc_c, pwr_w, sclk_mhz)`
per cell, void any cell reaching `>= 90 °C` or showing clock/power droop (94 °C caused −30..45% fake regressions).
CPU: DIMMs `80 °C` is the fail-closed benchmark gate (stricter than the host `< 85 °C` safety policy).

(Gate IDs G0–G4 are distinct from MI210 lever IDs G1–G7.)

Historical `experiments.db` drops (n=1,502 evaluated drops): 41.9% (630/1,502) were caught before end-to-end
(32.2% G2 compile/spill, 6.9% G0/G1 structural/design, 2.8% G3 correctness/TBO; recomputed from ledger
refusal reasons). Of 881 measured end-to-end drops, 75.7% showed ≤0% effect.

**G4a depth rule.** For G7 and C5 (FA/KV) levers, also run **d=128k or the maximum that fits**. On isolated
A/B pairs, d32k predicted the d64k sign 81–86% of the time (rho 0.77–0.87) but the d128k sign only 50%
(rho 0.37, n=6; 75% over all 12 rows). All four above-noise sign flips were FA/KV changes. Example: KV
head-major read −3.8% at d32k and +61.7% at d128k.

**G4b matrix (capability-based, progressive, not Cartesian):** np × ctx × prefill; routine d128k, native
d256k, concurrent `4×64k`/`4×80k`/`4×128k` where VRAM fits. Ultra-long QSA: `np=1` native NIAH at
256k/512k/1M plus 2M filled decode, with `-ub 256` and `-ub 2048` as separate VRAM/throughput envelopes. Keep OOM,
clean refusal and unsupported distinct from FAIL. Also: `--kv-unified -np>=2` per-seq needle isolation (incl.
eviction/reuse and `R==n_kv` fork holes); tensor/sharded-MoE runs must cross `k_sel < n_comp`; KV/checkpoint
levers run the KPF/P15/repool lifecycle (`fresh → repeat → reuse → save → erase → restore`, P15 pressure TTFT +
peer p95 ITL, bounded repool graph-node reserve). State threads, np, context, metric and workload with every number.

**Correctness, two tiers**
- **Tier A (bit-exact claim):** bit-identical output, plus `0xa5` buffer poisoning and a tamper check that
  proves the test can fail.
- **Tier B (lossy):** 16-chunk KLD no worse than the A/A floor.

**Sampling:** pre-register pair count from stored noise and `target_effect` (`AK-EVAL-NPLAN`); futility-only
interim look (`AK-EVAL-FUT`, k=2). Every row declares a look at or before N/2.

**Bisect without rebuild:** every lever is declared in `ggml/src/ggml-lever-registry.def` with a runtime toggle;
`GGML_LEVER_WITNESS` proves each toggle took effect. On a stacked failure, `ddmin` over toggles via
`GGML_LEVER_OVERRIDE=disable=<csv>` (or `enable=<csv>`). The registry (14 Stage 4a lever groups wired) was built on
`experimental/s4a-generic-motifs-20261207` (`1c5e60a4d`, stacked on `experimental/s3-lever-registry-20261207` `4b87b4886`)
and is being forward-ported onto `experimental/s4a-v13p1-lever-registry-20261214` (off `b50185a54`).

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
- **Fail-closed fold attestation (v1.1):** non-empty versioned `manifest.json` with explicit per-substrate target
  list and explicit omission list; hash every executable and DSO; inspect `RUNPATH` (`$ORIGIN:/opt/rocm/lib`) and
  zero worktree `ldd` refs on **every ELF**; recompute `SHA256SUMS` and re-run smoke after any relink; minimal
  CPU/GPU ABBA vs the frozen predecessor with `LLGUIDANCE=ON` recorded. Public distribution Step 0 stays strictly
  downstream of operator cutover.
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

### Noisy-incumbent receipt review (intake-4249 / D03-A5) — manual, bounded; AutoKernel daemon stays HELD
1. Run `scripts/kernel_rnd/autokernel/noisy_incumbent_receipt_check.py <receipt.json>`; exit 0 pass, 1 warn, 2 reject.
2. Receipt must record `loop.autonomous_loop_enabled: false`; anything else is `REJECT_LOOP_NOT_HELD`.
3. Attach alternating A/A floor in the same window: unit, n_pairs>=2, floor_pct, same_window, raw_spread_pct.
4. Attach frozen gate snapshot: gate_params + sha256, frozen_at (<= trial start), commit_sha, threshold/CI/stop-rule fields.
5. Mutated params vs hash, or gate frozen after the trial, is `REJECT_MISSING_FROZEN_GATE` (post-hoc threshold drift).
6. Incumbent needs n_confirm>=2; a single-shot high-water mark is winner's-curse bias (`WARN_NOISY_INCUMBENT`).
7. Candidate |delta| must exceed floor_pct; CI must not overlap zero or the floor.
8. Re-measure the incumbent alongside the candidate; a drop below its recorded baseline flags regression-to-the-mean.
9. The re-evaluation mitigation is predicted/untested in the source; treat flags as review prompts, not proof.
10. Reuse `autokernel_aa_noise_floor.py` and `controller/gate_parameters.py` receipts; do not build a second harness.
