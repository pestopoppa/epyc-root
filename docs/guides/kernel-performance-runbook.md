# Kernel performance runbook for a new model (v1.3, consolidated)

> **Status: v1.3 UPDATED 2026-12-25 — single canonical SSOT (Dec 24–25 `v14` Macro-Blitz & NoCompiler/BFL distillation).**
> Folds in the Dec 24–25 `v14` Regime-A fast-reject priors (saved-logit backbone-vs-PLE/Engram KLD decomposition,
> exact-equivalence structural wins first, `1.75 bpw IQ1_M` KLD cliff, permanent co-resident spare-HBM hybrid over
> `190–233 s` cold swaps, `ROCm >= 4 MiB` SDMA threshold, and `--reasoning off` head-to-head specialist gates) plus
> `NoCompiler` + `BFL` verification & clean-room ISA-superoptimization discipline (§4.6, `AK-NOCOMPILER-CERT-AND-FP64-ORACLE-1`
> -> `AK-ISA-ASM-SUPEROPT-PILOT-1`, zero code reuse from `MITNC-1.0` `llm.asm`). No benchmarks were run for this doc revision.
>
> **v1.2 status: UPDATED 2026-12-24 — consolidated.** The former standalone Bulk-First runbook
> (Regime A v1.0, adopted 2026-12-24) is folded into §3 of this file; there is no second runbook. Every run enters
> **Regime A (Bulk-First Macro-Blitz, `B0 -> B4`, §3)** first. It is mandatory before any marginal iteration
> (`M5`). `M5` stays locked until the Macro-to-Micro Exit Gate (§3.3) passes **and** the operator opts in.
>
> **Governance:**
> - Frozen production stores (`/mnt/raid0/llm/kernels/production/`) are never touched. Freeze and promotion
>   belong to `kernel-promotion`; production is frozen per
>   [`kernel-freeze-runbook.md`](../reference/kernel-freeze-runbook.md).
> - `op-ak-hold` on the retired continuous search loop (`autokernel/loop/`) stays intact. Bulk campaigns are
>   **bounded**, granted windows. They use region-lock and slim rowflow for compute mutual exclusion and
>   `loop.autonomous_loop_enabled: false`. This runbook does not release the hold.
> - Builds on / integrates with:
>   - `v14` lever registry `V14-LEVER-REGISTRY-AND-SPRAWL-GATE-1` (llama `aa4f5884e`, `339` levers; EIR
>     `a6f277c91`). Experimental fold: llama `398afd226`.
>   - `epyc-inference-research/scripts/kernel_rnd/runbook/` (v1.1 Stage 3 CLIs `ccc60c5ba`: `check-capabilities`,
>     fail-closed `attest-fold`).
>   - The Dec 14–24 `AKX` gate suite (§3.2 Stage 1): `gfx90a_hazard_gate`, `noisy_incumbent_receipt_check`,
>     `runbook_canary_abba_audit`, `megaverify_hip_contracts`, `evaluator/correctness`.
> - Tool status: **Wave 2 LIVE** at `epyc-inference-research` `origin/main` @ `8a6645d54`:
>   `scripts/kernel_rnd/runbook/bulk_planner.py`, `scripts/kernel_rnd/runbook/bulk_wave_driver.py`, and
>   `tests/test_runbook_bulk_planner_and_driver.py` (69 new tests; `179 passed, 1 skipped`; `ruff` clean).
>   A missing tool is still `BLOCKED`; never substitute a hand-made verdict.
> - No benchmarks were run for the v1.2 revision or this consolidation.
>
> **v1.1 status: UPDATED 2026-12-14** — distils the Dec 7–14 sprints (blueprint: 4 read-only cross-family audits;
> no benchmarks run for this revision). Host is now **dual MI210** (§2.1). Standing champion:
> `production-consolidated-v13.1@b50185a54`. The Dec 7 Stage 4a branch (`1c5e60a4d`) was never folded into v13.1
> (merge base `7c367be77`); Stage 4a is being forward-ported onto `experimental/s4a-v13p1-lever-registry-20261214`.
> Until that branch passes the G0 branch capability preflight (§5), registry/witness/ddmin steps are `BLOCKED` on
> any v13.1-derived branch. Stage 5 (prospective Iteration 1 run) is still next. New v1.1 lever families and rules
> are `ADVISORY_ONLY` Iteration-1 priors unless marked hard. Landed: Wave 1 `epyc-root` runbook/skill/gates
> (this tree); Wave 2 `epyc-inference-research` `origin/main` @ `8a6645d54` LIVE (see above); Wave 3
> `llama.cpp-experimental` local branch `experimental/s4a-v13p1-lever-registry-20261214` @ `f5fc9294f` off
> `production-consolidated-v13.1@b50185a54` (static gates only; no live GPU/CPU smoke yet).
>
> **v1.0 status: CALIBRATED 2026-12-06; Stage 3 Tier-2 + Stage 4b live-hardware validation DONE 2026-12-07.**
> Stage 1–2 replay done; Stage 3 Tier-1 (zero-GPU real-data validation, `epyc-inference-research` `e985656c9`),
> Stage 4a (generic matcher, geometry-keyed motifs, 14-lever wiring, `llama.cpp-experimental` `1c5e60a4d`), and
> Stage 3 Tier-2 + Stage 4b (live MI210 + EPYC 48T validation, `epyc-inference-research` `origin/main`
> `25dbc41c9`) are DONE. Stage 5 (Iteration 1 live unattended run on the next new model) is next.
> Calibration receipt: `repos/epyc-inference-research/data/kernel-runbook-calibration-20261206/stage2_calibration_receipt_20261206.json`
> (ledger: 6,998 rows, 2,931 evaluated local optimisations, SHA-256 `830863d5702e...` in receipt).
>
> "Calibrated" means replayed against history. No predictor has been tested prospectively: no historical
> row recorded a `target_effect` (n=0).

## 1. Purpose, two-regime architecture, and empirical Pareto basis

Bring a model entering the rotation close to the best speed this host can give it, in a fixed budget,
by measuring first and building only what the profile supports.

| Iteration | Driver | Role |
|---|---|---|
| 1: Skill-First | Gemini 4 Neon (High), tiered fan-out | runs this runbook; logs every decision, prediction and outcome |
| 2: Python FSM | 0-token state machine | replaces decisions that Iteration 1 telemetry shows are mechanical |

Decision telemetry per candidate: lever class, profile evidence, `target_effect`, gate reached, verdict,
measured effect, wall time, model tier used.

### 1.1 Two regimes

| Regime | Rungs | Entry | Exit |
|---|---|---|---|
| **A — Bulk Macro-Blitz** | `B0 -> B4` | **Mandatory** for every new or under-tuned model or quant | Macro-to-Micro Exit Gate (§3.3) passes |
| **B — Marginal Polish** | `M5` | **Hard-locked** until `macro_exit_satisfied == true` **and** an explicit operator opt-in | `M5` breaker (§3.3), or fold |

Flow:
1. Phase 0: capability, GGUF, topology and baseline X-ray (30 min, no authoring).
2. Run `B0`, repeating until `B0` is clean.
3. Run `B1`.
4. Run the highest-`BPS` wave in `B2`, `B3` or `B4`.
5. Re-profile (§3.2 Stage 4), then evaluate the exit gate. If it is not satisfied, go back to step 4.
6. Once the exit gate passes, either fold (`attest-fold`) or, with operator opt-in, run `M5` and then fold.

The gates and phases in §5–§6 are the per-candidate machinery inside each bulk wave.

### 1.2 Empirical Pareto basis

Source: the `6,998`-row ledger `kernel_attempt_ledger_v1.jsonl`, which has `2,826` evaluated `LOCAL_OPT` rows,
`176` numeric KEEPs and `895` numeric DROPs, plus the Dec 4–24 campaigns.

| Tier (`measured_pct`) | Numeric KEEPs | Share of cum. log-gain | Numeric DROPs | Keep rate |
|---|---:|---:|---:|---:|
| T1 step-function `>= +25%` | 41 | 90.6% | 0 | 100% |
| T2 major bulk `+10..+24.9%` | 14 | 4.0% | 0 | 100% |
| T3 medium `+3..+9.9%` | 38 | 3.4% | 6 | 86.4% |
| T4 marginal `< +3%` | 83 | **2.0%** | **889 (99.3%)** | 8.5% |

- **`>= +10%` moves drove 94.6% of cumulative log-gain** across the 176 numeric KEEPs.
- **`< +3%` tweaks drove 2.0% of gain and 99.3% of numeric DROPs (`889/895`).** `G1` and `G3` together
  produced about 63% of the drop volume.

**Caveats:**
- Only `176/832` KEEPs carry a numeric effect.
- `74` Dec 4 git rows include `10×+` outliers that inflate the T1 share.
- Failed big hypotheses mostly drop before E2E (`HYPOTHESIS_REJECTED`, `SPILL_BUILD`) or measure `<= 0%`, so
  they are under-represented in the numeric DROP column.

These are retrospective priors, not prospective measurements. The qualitative split survives outlier removal.

## 2. Roofline, active bytes, and gap budget

### 2.1 Ceilings and dual-MI210 / Cool-48T topology (single-MI210 unless stated)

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

### 2.2 Per-resource and real-text (`C8`) active bytes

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

### 2.3 Critical-path non-overlapping gap budget (`rocprofv3` / `pathrow`)

Each microsecond of a step is assigned to exactly one bucket: kernel at bandwidth, kernel below bandwidth,
launch overhead, host bubble (GPU idle), copies, synchronisation.

- **GPU:** two captures. A Graph-ON run gives true wall time; a `rocprofv3` run gives per-kernel
  attribution (`gap_budget --rocprofv3-csv --wall-bench-json`). Do not take wall time from the instrumented
  run. Reconciliation `<= 15%` gate (single board observed 1.8%).
- **Multi-device:** reconcile the **critical-path** wall across GPU0 + GPU1 + CPU; never sum overlapping busy times.
- **CPU:** `pathrow` attribution must reconcile to measured step time within 3%.
- **Intra-kernel stalls:** the zero-LDS `s_memrealtime` probe (`f4c6f663e`) is compile-only so far; keep
  `AKX_WAVE64_PROBE_ENABLE=0` in release and timing builds.

The gap budget also feeds the bulk machinery: `gap_budget.detect_fallback_kernels` and `check_graph_reuse`
drive `B0` triggers (§3.1), and the `BPS` gain cap (§3.3) uses its critical-path shares.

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

## 3. Regime A: Bulk Macro-Blitz playbook (mandatory entry)

Agents and AutoKernel controllers start here. Lever IDs (`G*`, `C*`, `H*`) refer to §4.

### 3.1 Five-rung bulk ROI ladder (B0–B4) and hard rung preemption

**Hard Rung Preemption (machine-enforced):** never schedule rung `k+1` while rung `k` has an open candidate
with `expected_e2e_gain >= 5%` (for `B0`/`B1`) or `>= 10%` (for `B2`/`B3`). `B0` blocks everything. Each
trigger is a machine-detectable signature that takes 60 s or less to check.

#### B0 — Build flags, topology and silent-fallback elimination (`2×–16×`, 15–90 min)

| Trigger | Check | Action |
|---|---|---|
| Kernel matching `oracle\|generic\|fallback\|dense_fallback` above 1.0% GPU share | `gap_budget.detect_fallback_kernels(rocprofv3_csv)` | Fix dispatch predicate or add the missing quant/shape case first (EXL3 K=5 oracle `16.2×`) |
| FA unique KV BW below 15% of `B_sust`, or `k->type != v->type` refusal counter above 0 | `rocprofv3 --stats` + dispatch witness | Fix ladder ordering and the asymmetric KV predicate (`gv7_rows` `2.02×`, `48822efca`) |
| Missing canonical flags (`ROCWMMA_FATTN`, `CK_FMHA_HD256`, `IQK`, `LLGUIDANCE`) or registry capability | `phase_runner.py check-capabilities --repo TREE` (exit 2 = blocked) + `CMakeCache` diff | Clean rebuild with canonical flags before any measurement |
| Requested transport differs from executed transport, or the NUMA/multi-GPU placement is suboptimal | Topology preflight + AR backend witness | Lock topology (`DP2`/layer/tensor, Cool-48T Nodes 2+3, verified AR) before benchmarking |
| HIP graph disabled or unused, or a non-incremental host copy on unified KV | `rocprofv3` + `check_graph_reuse` | Fix graph capture or the config envelope before authoring kernels |

#### B1 — Geometry-keyed family inheritance (`1.3×–3×`, 1 stacked wave)

- **Trigger:** `g0_classifier.py --gguf MODEL` + a `ggml-canonical-match` dump show an existing `v14` family
  whose shape/type guard misses the incoming `(D, K, H_k, H_v, E, quant, T)`, or a per-quant lag above 1.5×
  vs `Q8_0`.
- **Families:** `moe-norm-wsum`, `hc-mix-batched`, `gdn-sublayer`, `Q4_MF`, `Q4W40`, EXL3 wave64/MFMA,
  `HIP-TABLE16`, `iqk` ZMM/VNNI, `C5` QSA.
- **Action:**
  1. Run one worker per disjoint family file and generalize the guards behind `ggml-lever-registry.def`.
  2. Compile **once** and witness-screen all levers in one batch (§3.2 Stage 2).
  3. Stack all winners in one compound ABBA (§3.2 Stage 3).

#### B2 — Execution-model and algorithmic step-functions (`1.5×–4.5×`, 1–2 parallel waves)

| Trigger (`m_step.py` + `gap_budget.py`) | Playbook |
|---|---|
| `agg_tp(np=4) / (4 × tp(np=1)) < 0.65`, or unbatched `T=2..8` ops above 10% share | Batched `T=2..8` blitz (`G4`) |
| More than 400 launches per token, or launch + sync + gap above 12% of step | Sublayer mega-fusion (`G1-mega`, `C3`, `G11`) |
| `M >= 3` reaches less than 35% of the 80 TF MFMA ceiling, or compressed quant runs below 50% of `Q8_0` | Transform folding and streaming MFMA (`G8`, `G12`, `C1`) |
| Trig, LUT or `lm_head` hotspot above 8% share | Precision path and two-stage blitz (`G10`, `flashhead`) |

#### B3 — Residency, KV and lifecycle (`1.2×–60×` serving, `2×–16×` capacity)

| Trigger | Playbook |
|---|---|
| Host bubble plus dead copies above 10% of critical-path wall time | Zero-copy and host-stall blitz (`G5`, `C2`): `GRAPH_FAST_REUSE`, in-place cache reads, barrier elision |
| VRAM above 85% of 64 GiB, or PCIe paging above 0 | Residency and bank-budget blitz (`G13`, `H4`): `LLAMA_PLE_PINNED`, `-ub 256` envelope, `MCT2` |
| `returning_reuse == 0`, or KV BW below 30% at `d >= 64k` | KV-layout and lifecycle blitz (`G7`, `C5`, `H3`): head-major KV, `KPF-64`, `P15` |

#### B4 — Novel-primitive 4-lane parallel blitz (only when `g0_classifier` flags unknown primitives)

Each lane owns its files exclusively. A manifest that assigns the same path to two lanes is rejected.

| Lane | Exclusive file ownership | Deliverable |
|---|---|---|
| **A** Attention / KV / sparse | `ggml-cuda/fattn*.cu`, `qsa-*.cu`, `ggml-cpu/ops.cpp` (FA block) | FA/QSA/MLA decode, gathered prefill, multi-seq isolation test |
| **B** MoE / GEMV / GEMM / quant | `ggml-cuda/mmq*.cu`, `mmvq*.cu`, `exl3*.cu`, `ggml-cpu/iqk/*.cpp` | Batched MoE, streaming MFMA / folded quant, tile-boundary test |
| **C** Recurrent / HC / norm / RoPE | `ggml-cuda/gdn-*.cu`, `*-hc-*.cu`, `norm.cu`, `rope.cu`, `ggml-cpu/hc-fuse-cpu.cpp` | Sublayer mega-fusion, `T=2..8` mix, FP32 state invariant |
| **D** Host / graph / collectives / lifecycle | `ggml-cuda.cu` (graph/dispatch), `llama-graph.cpp`, `llama-kv-cache*.cpp`, `server-context.cpp` | Graph reuse, zero-copy residency, AR transport, KPF/P15 |

### 3.2 Wave-33 four-stage bulk execution engine (every `B1`–`B4` wave)

In Regime A, the §5 gates run as this batched-stack protocol rather than one candidate at a time.

#### Stage 1 — Parallel disjoint authoring and the 7-gate offline pack (0 bench minutes)

Each lane works in its own worktree off the candidate base, and every toggle is registered in
`ggml/src/ggml-lever-registry.def`. All 7 gates must pass before the lane touches shared hardware.

| # | Gate | Pass | Provenance |
|---|---|---|---|
| 1 | `phase_runner.py check-capabilities` + `lint_lever_sprawl.py` (`--diff` and `--whole-tree --baseline-json`) | `READY`, `rc=0` | `ccc60c5ba`, `aa4f5884e` |
| 2 | `check_hip_kernel_resources.py`, fanned out over **every includer TU** of each edited `.cuh`/`.h` | 0 new spills, 0 scratch, 0 dynamic stack | `a7c6140b4` |
| 3 | EIR `scripts/analysis/gfx90a_hazard_gate.py` (`audit(disassembly)`) | 0 MFMA/SDWA/wait-counter hazards | `51c3902f1` |
| 4 | Root `scripts/autokernel/reciprocal_source_preflight.py --wave64` (CUDA ports) | clean | `1b5eccc48` |
| 5 | Root `scripts/autokernel/megaverify_hip_contracts.py` (`verify(Kernel)`) + EIR `scripts/analysis/akx_lachesis_litmus_and_sentryward.py` (`verify_litmus` where applicable) | all fixtures pass | `ea7916f34`; EIR `d5d6a6bdc` |
| 6 | Root `scripts/autokernel/runbook_canary_abba_audit.py`: poisoned `M ∈ {bm-1, bm, bm+1, 2·bm-1}`, NaN/`0xa5` | `validate_poison` + `validate_canaries` pass | `a2b837dfd` |
| 7 | EIR `scripts/kernel_rnd/autokernel/evaluator/correctness.py` (`evaluate_t0`, NaN/Inf/scale-aware) + `NoCompiler`/`BFL` exhaustive 65,536-pattern BF16/FP16 & FP64-oracle eager-ceiling checks (§4.6) | fail-closed on any mismatch or error above eager baseline | `7ab857e35`; `intake-4558/4561` |

#### Stage 2 — Single-build batched witness and KLD screen

1. Merge the offline-passing lanes into **one** binary: 1 compile, not N.
2. Run `scripts/autokernel/run_p8_canaries.py --binary BIN --receipt JSON [--backend ROCm0]`.
3. Run targeted `test-backend-ops`, including the asymmetric `q8_0/q4_0` pairs.
4. Run a per-lever toggle screen on the same binary with `GGML_LEVER_OVERRIDE` and `GGML_LEVER_WITNESS=<json>`.
   Each lever must meet all of these:
   - `fired_count > 0`
   - `fallback_share <= 1.0%`
   - graph-reuse drop `<= 5%`, unless the work saved exceeds the drop
   - `-ub 8` KLD `PASS`
   - `vram_delta_gib` within budget
   - an untargeted-model zero-KLD canary passes, for any dispatch-ladder change
5. Turn off any lever that fails, using `GGML_LEVER_OVERRIDE=disable=<ids>`. Do not revert or rebuild.

#### Stage 3 — Compound stacked ABBA, noisy-incumbent check and `ddmin`/`LOO`

1. Turn on every lever that passed Stage 2 together, as one stack.
2. Run a thermally gated paired ABBA (thresholds in §5.3):
   - MI210: HBM `<= 72 °C` at start; void any cell at `>= 90 °C`.
   - EPYC: Cool-48T Nodes 2+3 with DIMMs below 80 °C.
   - MoE: real-text `C8` calibration (§2.2).
3. Check the receipt with `scripts/kernel_rnd/autokernel/noisy_incumbent_receipt_check.py RECEIPT` (exit 0 pass,
   1 warn, 2 reject; `81d46af6b`; full review in §5.6). It requires:
   - a same-window alternating A/A floor of at least 2 pairs
   - hash-pinned parameters
   - candidate delta and CI beyond the floor
4. Branch on the result:
   - **Pass** (`net_gain >= target_effect` and every G4 cell `>= 0.995×`): keep the whole stack. For stacks of
     4 or more levers, run `ddmin_bisect.loo_performance_screen` via `GGML_LEVER_OVERRIDE=disable=<k>` and prune
     free-riders at `<= 0%`.
   - **Fail, or any cell below `0.995×`:** run `ddmin_bisect.py` over `GGML_LEVER_OVERRIDE` (`O(log N)` trials,
     **0 rebuilds**). Apply a shape-guard fix within 45 min or drop the lever, then re-certify (regression
     ladder, §5.5).

#### Stage 4 — Closed-loop 60 s re-profile and re-rank

After any jump of `>= 15%`:
1. Capture a fresh 60 s `rocprofv3`/`pathrow` profile.
2. Recompute `m_step` and `gap_budget`, keeping clean graph-on wall time separate from instrumented attribution.
3. Re-rank `BPS` (§3.3).
4. Re-evaluate the exit gate (§3.3).

### 3.3 Bulk Priority Score (BPS), Macro-to-Micro Exit Gate, and `M5` circuit breaker

**Bulk Priority Score:**

```
BPS(c) = expected_e2e_gain_pct(c) × W_regime(c) × P_rung(rung) / (est_eng_hours(c) + 2 × est_hw_hours(c))
```

- `expected_e2e_gain_pct` is capped at `affected_critical_path_share_pct × max_theoretical_speedup_fraction`,
  taken from the latest `gap_budget`. A microbench number with no serving share is rejected.
- `W_regime` values:
  - `1.5`: concurrent `np=4/8`, long-context `d >= 64k`, or the primary production lane
  - `1.0`: `np=1` short
  - `0.5`: secondary or opt-in
- `P_rung` values: `B0 0.95`, `B1 0.80`, `B2 0.55`, `B3 0.65`, `B4 0.40`, `M5 0.10`.
- Hardware hours are weighted 2×, so scarce MI210 and Cool-48T time is penalized.

**Hard Macro-to-Micro Exit Gate (all 4 must hold):**

| # | Criterion | Threshold |
|---|---|---|
| 1 | Zero silent fallbacks | `fallback_share <= 1.0%` in every target cell (`np=1, 4/8`; `d=1k, 32k, 128k/256k/1M`) |
| 2 | Roofline attainment | within `10%` of the tuned same-host peer, **or** `>= 75%` `B_sust` (BW-bound) / `>= 65%` of `80 TF` (compute-bound); **and** `np=4` scaling efficiency `>= 65%` |
| 3 | Low overhead | `t_host_bubble_us + t_copy_recomp_us <= 8%` of critical-path wall time **and** HIP graph reuse `>= 95%` |
| 4 | Diminishing returns | top unattempted `B0–B4` candidate `expected_e2e_gain < 5%`, **or** 2 consecutive bulk waves net `< 5%` combined |

Pass: `macro_exit_satisfied = true` and verdict `BULK_OPTIMAL`. Then fold (§6.3), or run `M5` with operator opt-in.

**`M5` circuit breaker (Regime B, opt-in only):**
- Budget: `<= 2 h` hardware wall time and `<= 20` evaluated candidates.
- Halt a lever family (`G1`, `G2`, `G3`, …) after **8 consecutive `< 3%` attempts with 0 KEEPs**.
- Every marginal keep needs `noisy_incumbent_receipt_check.py` `rc=0`.

### 3.4 Programmable CLI driver contract (Wave 2 LIVE `8a6645d54`, EIR `scripts/kernel_rnd/runbook/`)

```
bulk_planner.py      (g0_classifier + m_step + gap_budget[detect_fallback_kernels, check_graph_reuse]
                      + optional canonical-match JSON)
   -> epyc.runbook.bulk_wave_manifest.v1  {rung, bps_score, lane A/B/C/D, rung_lock, macro_exit_gate,
                                           macro_exit_satisfied}
bulk_wave_driver.py  (Stage 1 offline pack -> Stage 2 batched witness/KLD -> Stage 3 ABBA + noisy-incumbent
                      -> ddmin_bisect | loo_performance_screen)
   -> epyc.runbook.bulk_wave_receipt.v1   {tree/artifact/workload identities, per-gate receipts, kept/dropped
                                           levers}
phase_runner.py attest-fold  (fail-closed fold attestation, §6.3)
```

Rules the driver enforces:
- Rung preemption (§3.1).
- Disjoint lanes: a manifest with overlapping lane file ownership is rejected.
- `M5` lock: `M5` is refused unless `macro_exit_satisfied == true` and `operator_opt_in == true`.
- `phase_runner` journaling on every attempt: `record-attempt` with mandatory `target_effect`, `record-phase`,
  and `check-stop`.

If a driver is missing from a checkout, run the same stages by hand with the CLIs named in §3.2; a missing gate
tool is `BLOCKED`, never a hand-made verdict.

## 4. Lever catalogue and skip rules

Keep rate = adjudicated keeps / evaluated rows. **Train** = Jul–Dec 3; **holdout** = Dec 4–6. Median = median
measured gain among keeps. The holdout is skewed toward keeps (champion commits survive, drops often leave
no commit), and large CPU medians are op-level ratios. Do not read any of these as expected end-to-end gain.

### 4.1 MI210

| ID | Lever | Train keep (n), median | Holdout keep (n), median |
|---|---|---|---|
| G1 | launch fusion | 2% (731), 2.1% | 62% (42), 2.2% |
| G2 | occupancy, registers, MFMA shape | 16% (237), 2.1% | 55% (36), 30.9% |
| G3 | quantise early / epilogue reuse | 8% (319), 3.4% | 60% (5), n/a |
| G4 | concurrent batching (T=2..8) | 37% (44), 3.0% | 50% (13), 5.8% |
| G5 | copies, host stalls, graph | 15% (16), n/a | 60% (10), 5.9% |
| G6 | hoist / cache recomputation | 7% (17), n/a | 100% (9), 65.2% |
| G7 | long-context FA / KV layout | 26% (58), 2.0% | 83% (13), 7.2% |

### 4.2 EPYC

| ID | Lever | Train pre-E22 keep (n), median | Train post-E22 keep (n) | Holdout post-E22 keep (n), median |
|---|---|---|---|---|
| C1 | AVX-512/VNNI, repack, quant kernels | 6% (538), 0.8% | 25% (47) | 93% (144), 79% |
| C2 | barriers, sync, threadpool | 16% (147), 1.7% | 0% (3) | 100% (15), 28% |
| C3 | op fusion (slab, HC, GDN) | 40% (31), 1.2% | 50% (5) | 100% (29), 96% |
| C4 | NUMA, pages, placement | 14% (7), 1.1% | 25% (8) | 100% (4), 560% |
| C5 | CPU FA, split KV, top-k, long ctx | 0% (9), n/a | 36% (15) | 94% (16), 315% |
| C6 | speculative decode / verify | 38% (12), 0.9% | 27% (11) | 81% (19), 505% |

### 4.3 Hybrid

| ID | Lever | Train keep (n) | Holdout keep (n), median |
|---|---|---|---|
| H1 | offload split, MoE cache | 38% (8) | none |
| H2 | host/device transfer, zero copy | none | 100% (6), 34% |
| H3 | slots, ubatch, KV unification, rollback | 100% (3) | 100% (10, CPU rows), 700% |

### 4.4 v1.1 advisory families (`ADVISORY_ONLY` Iteration-1 priors; no keep rates yet)

| ID | Lever | Dec 7–14 evidence and constraints |
|---|---|---|
| G8 | activation-domain transform folding (Hadamard / trellis / EXL3) | folded wave64 GEMV 742.7 GB/s (`f8ff08389`); fused MFMA 82.42 TF (`2c6492071`); fused MoE 1.20–1.33× np=1, 4.26× np=16 (`cab0f9b60`) |
| G9 | dispatch-ladder and silent-fallback elimination | highest-ROI family: EXL3 `K=5` oracle 16.2×; `gv7_rows` 2.02× (`48822efca`); `KPF-42` dense fallback 52.9% → 0.0% (`ad776c3e0`); `Q4_MF_MAX`; QSA unified Q4 V guard (`707286a54`) |
| G10 | precision path and table selection on `gfx90a` | native fp64 RoPE (`fae61af3b`, 4.13e-7 vs 0.458 fp32 err at 1M/2M); TABLE16 IQ4_XS convert +8.55% `GET_ROWS` (`05ff1c1d9`) |
| G11 | MoE single-flight / decode-once / T-banded scheduling | Q4_K wave-40 single-flight (`fdfabc802`, 557 vs 544 t/s at −15 GiB VRAM); grouped variant opt-in (`80ef3b946`) |
| G12 | streaming int8 MFMA for k-quants (`Q4_MF`) | +21..44% pp4..24 (`406a6fffe`); must shape-gate `M >= 3` (−22.2% at `M=1`) |
| G13 | host-mapped / zero-copy weight residency | `LLAMA_PLE_PINNED=1` −10.73 GiB VRAM, bit-exact (`079088017`) |
| H4 | dual-MI210 (DP2 / layer / `-sm tensor` / sharded MoE) | DP2 first for throughput (+25–30%, `b703a9541`); HIP internal AllReduce over RCCL-SHM (`9300776de`); `-sm tensor` wins prefill (2.47×, `3160d1240`), layer split wins DS41F stability; never judge MoE cache by hit rate alone |

`G9` is operationalised as rung `B0` (§3.1); `G8`/`G10`–`G12` map to `B2`, `G13`/`H4` to `B3`.

**C5/C3 refinements:** `CPU-QSA-ELIDE-ASYM-1` (`92cc6bbc2`, 3,888/3,888); `#33664` tiled quant-KV FA (`59f58fe0a`)
must be compared against the default IQK arm, not `iqk0`; `kshift` H2/H3 Hadamard fix (`f810599a6`); `K31A`
compact positions (`1b25fd07c`, hybrid HTTP 400 guard).

### 4.5 Skip / prune rules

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

### 4.6 Dec 24–25 `v14` Macro-Blitz Priors & NoCompiler/BFL Verification / ISA-Superopt Discipline (`v1.3`)

Every future model kernel sprint and AutoKernel authoring wave inherits two mandatory v1.3 additions distilled from
the Dec 24–25 `v14` sprint and `intake-20261225-dec25` (`w0b.md` / `w0c.md`):

#### A. Dec 24–25 `v14` Regime-A Macro-Blitz & Fast-Reject Priors
1. **Saved-logit KLD decomposition before blaming auxiliary tables:** Before modifying quantization packs or suspecting
   `PLE` / `Engram` tables, decompose full-vocabulary KLD on saved logits into **backbone quant error vs auxiliary-table
   (`PLE`/`Engram`) error** with an explicit BF16/Q8_0 auxiliary-table control arm.
2. **Exact-equivalence structural wins first:** Exhaust 0-bit-diff / exact-math structural wins before lossy heuristics
   or speculative rewrites — specifically: `DS41-CED` exact candidate tail, `O(1)` epoch-membership indexer
   parallelization, `tinyBLAS` small-`n` verify dispatch (`n = 5..7`), `hc_mixes` fused Q8, and
   `-ot per_layer_token_embd=CPU --ple Q8_0` host-resident embedding offload.
3. **`1.75 bpw IQ1_M` KLD cliff fast-reject (`0.49–0.87`):** For frontier and general serving roles, fast-reject
   `~1.75 bpw` (`IQ1_M`) candidates immediately if full-vocab KLD falls into the `0.49–0.87` cliff rather than spending
   MI210/EPYC ABBA budget optimizing throughput on an unpromotable quality tier.
4. **Permanent co-resident spare-HBM hybrid over `190–233 s` cold swaps:** Prefer permanently co-resident hybrid
   placement in spare HBM2e (holding hot non-expert/KV/draft surfaces resident) over dynamic cold model reloads; a
   `190–233 s` cold swap invalidates interactive latency SLOs regardless of peak steady-state tok/s.
5. **`ROCm >= 4 MiB` SDMA transfer threshold:** When pinning host-resident MoE experts or host-mapped buffers on MI210
   (`hipHostRegister` / removing `GGML_CUDA_NO_PINNED=1`), honor ROCm's `>= 4 MiB` SDMA threshold; small `<= 1 MiB`
   transfers hit CU-blit/launch stalls if pinned indiscriminately.
6. **`--reasoning off` wall-time + solve-rate head-to-head specialist gate:** Never promote a specialist model on
   reasoning-on accuracy alone; require a matched head-to-head matrix explicitly including `--reasoning off` wall time
   and solve rate against the standing generalist before promotion.

#### B. `NoCompiler` + `BFL` Verification & Clean-Room ISA-Superoptimization Discipline (`w0b.md` / `w0c.md`)
1. **Untrusted-search / trusted-replay verification (`AK-NOCOMPILER-CERT-AND-FP64-ORACLE-1`):** Treat every LLM-proposed
   kernel rewrite as an untrusted candidate verified by a small, trusted offline checker before any hardware run:
   - **Exhaustive `65,536`-input bit-level BF16/FP16 checks:** Replace random sampling with exhaustive verification across
     all `2^16` encodings (normals, subnormals, signed zero, infinities, NaNs) for unary/rounding transforms (e.g.,
     `autokernel-asm-retarget` R7 `bf16` CAS rounding).
   - **Contract-first integer loop preconditions:** Require explicit alignment, stride, aliasing, and non-overflow
     contracts plus bit-vector rewrite lemma checks on integer/bit-unpack loops.
   - **FP64-oracle no-worse-than-eager ceiling (`BFL`):** Compute an FP64 ground-truth reference and reject any fused or
     rewritten FP kernel whose max/RMS error exceeds the eager baseline error ceiling.
   - **NaN-prefill + `0xa5` canary OOB guards:** Pre-fill all output buffers with signaling NaN / `0xa5` poison bytes
     and surround live slices with guard canaries across `M ∈ {bm-1, bm, bm+1, 2·bm-1}` (`runbook_canary_abba_audit.py`).
2. **`M`-band dispatch & `gfx90a` micro-architectural envelope:** Specialize dispatch cleanly across `M`-bands (`M=1`
   decode, `M=2..8` verify/small-batch, `M>=16` prefill) rather than forcing one tile shape across regimes; on CDNA2
   `gfx90a` keep hot tiles inside 64 KiB LDS double-buffering + AccVGPR residency with epilogue fusion (e.g.,
   `HyperHadamard` MFMA butterfly reordering, QKV+RMSNorm+RoPE).
3. **Clean-room direct `__asm__` hot-loop superoptimization (`AK-ISA-ASM-SUPEROPT-PILOT-1`, gated on
   `AK-NOCOMPILER-CERT-AND-FP64-ORACLE-1`):** Adapt `nocompiler-dev/NoCompiler`'s Apache-2.0 search-and-prove workflow
   clean-room onto **`gfx90a` CDNA2** and **`Zen 5` AVX-512**, starting strictly on 1–2 hot integer/bit-unpack/dequant
   inner loops (`IQ4_XS` / `Q1_0` / `EXL3` / `FITQ2`) where exact bit-level/SMT + exhaustive `65,536`-pattern
   verification holds, and requiring FP64-oracle + `gfx90a_hazard_gate` (0 spills, 0 MFMA/SDWA hazards) + NaN-prefill/canary
   + paired ABBA for any FP/MFMA loop.
   - **Hard Governance Prohibition (`K3`):** **Strict zero code or derivative reuse from `alesha-pro/llm.asm`
     (`intake-3057`)**, which switched to `MITNC-1.0` ("MIT + NO CLAUDE") forbidding Claude-operated pipelines with
     derivative flow-down. All superoptimization tooling and emitted kernels must remain 100% clean-room Apache-2.0/MIT.

## 5. Five-gate funnel (G0–G4b), correctness, and regression ladder

In Regime A these gates are executed in batch by the Wave-33 engine (§3.2): Stage 1 covers G0–G2 and the
offline part of G3, Stage 2 the batched G3 screen, Stage 3 G4a/G4b. In Regime B (`M5`) they run per candidate.
(Gate IDs G0–G4 are distinct from MI210 lever IDs G1–G7.)

### 5.1 Gate table

| Gate | Check | Fails on |
|---|---|---|
| G0 | formation: mechanism, target symbol, falsifier, `target_effect`, executed-path hypothesis, pre-declared numeric bar; not a duplicate; branch capability preflight; topology/ordinal attestation | missing field, already measured, branch lacks registry |
| G1 | profile admission: skip rules 1–2 and 5, already-elided, fallback inventory, CPU `n_kv` vs L3 residency | hard rules above |
| G2 | compile and static: spills, dynamic stack, occupancy, MFMA hazard, header fan-out, Wave64 preflight, VGPR/graph reserve | spill, dynamic stack, MFMA hazard |
| G3 | isolated op bench and op correctness, boundary sweep, small-batch KLD | wrong output; no op gain is a warning |
| G4a | fast end-to-end corner screen at d=32k, thermal-gated | no gain at the target corner |
| G4b | capability-based matrix and correctness | regression ladder below |

**G0 branch capability preflight.** Before Phase 3, confirm `ggml/src/ggml-lever-registry.def`,
`ggml/src/ggml-canonical-match.cpp` and `GGML_LEVER_WITNESS` exist (and fire) on the champion-derived branch
(`phase_runner.py check-capabilities`, exit 2 = blocked). Attest topology: HIP ordinal, PCI BDF, NUMA node,
split mode (§2.1).

**G1 fallback inventory (Phase 1, before any authoring).** `rocprofv3 --kernel-trace --stats` on the real
serving path; flag any kernel matching `oracle` / `generic` / `dense-fallback` above 1% share and verify the
executed attention/collective/quant route (never trust requested flags). CPU: check `n_kv` against L3 capacity;
`FA_ROW_PREFETCH` flipped sign between L3-resident d32k and DRAM-resident d64k.

**G2 static additions.**
- **CDNA2 MFMA hazard gate** (hard): `hazard.py` on every MFMA TU; no inline asm mixing SDWA with MFMA (`48ed21a46`).
  The Stage 1 form is `gfx90a_hazard_gate.py` (§3.2).
- **Header-edit fan-out:** editing a shared `.cuh`/`.h` runs `check_hip_kernel_resources` on every includer TU (`a7c6140b4`).
- **AKX Wave64 lexical preflight** for CUDA ports: `scripts/autokernel/reciprocal_source_preflight.py --wave64` (`1b5eccc48`).
- **VGPR and graph-node/scratch reserve** for data-reuse and repool levers (`W32X-2tok` 250/256 VGPR → 1.61× slower; `561d81dd8`).

**G3 additions.** Tile/guard boundary sweep `M ∈ {bm-1, bm, bm+1, 2*bm-1}` with NaN/`0xa5`-poisoned outputs;
`-ub 8` small-batch KLD with cross-batch A/A floor; zero-KLD canary on an untargeted model for any dispatch-ladder
edit; `HIPBLAS_ATOMICS_NOT_ALLOWED` nondeterminism triage before blaming a kernel; greedy-SHA and MTP-acceptance
drift check; asymmetric K/V pair grid (`q8_0/q4_0`) plus FP32 GDN state invariant (`K5`); long-position FP64 RoPE
oracle.

Historical `experiments.db` drops (n=1,502 evaluated drops): 41.9% (630/1,502) were caught before end-to-end
(32.2% G2 compile/spill, 6.9% G0/G1 structural/design, 2.8% G3 correctness/TBO; recomputed from ledger
refusal reasons). Of 881 measured end-to-end drops, 75.7% showed ≤0% effect.

### 5.2 Depth rule and capability matrix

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

### 5.3 Thermal gates (single source for all ABBA, G4a and G4b cells)

MI210: wait until HBM `<= 72 °C` before each cell, log `(hbm_c, junc_c, pwr_w, sclk_mhz)` per cell, void any cell
reaching `>= 90 °C` or showing clock/power droop (94 °C caused −30..45% fake regressions).
CPU: run on Cool-48T Nodes 2+3 (§2.1); DIMMs `80 °C` is the fail-closed benchmark gate (stricter than the host
`< 85 °C` safety policy).

### 5.4 Correctness tiers and sampling

- **Tier A (bit-exact claim):** bit-identical output, plus `0xa5` buffer poisoning and a tamper check that
  proves the test can fail.
- **Tier B (lossy):** 16-chunk KLD no worse than the A/A floor.

**Sampling:** pre-register pair count from stored noise and `target_effect` (`AK-EVAL-NPLAN`); futility-only
interim look (`AK-EVAL-FUT`, k=2). Every row declares a look at or before N/2.

### 5.5 Regression ladder and `GGML_LEVER_OVERRIDE` bisect

**Bisect without rebuild:** every lever is declared in `ggml/src/ggml-lever-registry.def` with a runtime toggle;
`GGML_LEVER_WITNESS` proves each toggle took effect. On a stacked failure, `ddmin` over toggles via
`GGML_LEVER_OVERRIDE=disable=<csv>` (or `enable=<csv>`). The registry (14 Stage 4a lever groups wired) was built on
`experimental/s4a-generic-motifs-20261207` (`1c5e60a4d`, stacked on `experimental/s3-lever-registry-20261207` `4b87b4886`)
and is being forward-ported onto `experimental/s4a-v13p1-lever-registry-20261214` (off `b50185a54`).

**Regression ladder** (any cell below 0.995× baseline)
1. If the target gain is ≥3%, triage for at most 45 minutes.
2. Add a narrow-dispatch guard so the lever runs only where it wins, and re-gate.
3. Otherwise drop: the 0.995× Pareto floor is hard.

### 5.6 Noisy-incumbent receipt review (intake-4249 / D03-A5) — manual, bounded; AutoKernel daemon stays HELD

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

## 6. Budgeted procedure, manual intervention, champion fold, and build checklist

### 6.1 Phase budgets

Covered work is capped at **5 h**; Phase 4 authoring has its own **12 h** overnight cap. Phase 0 is the 30 min
Regime A X-ray (§1.1); Phases 3–4 run inside bulk waves (§3.2).

| Phase | What | Output |
|---|---|---|
| 0 | classify layer families; find the tuned peer; no GPU | covered / uncovered list, target tier |
| 1 | baseline correctness, matrix, dual capture | `M_step`, gap budget |
| 2 | score levers, apply skip rules, log `target_effect` | ranked candidates |
| 3 | apply existing generic levers as one stack; G2–G4a | stacked candidate, bisect if needed |
| 4 | author kernels for uncovered families, largest gap first | toggled kernels, each through G0–G4a |
| 5 | G4b and correctness; record residual gap and its owner | result record, fold package |

### 6.2 Champion branch, manual intervention and stop verdicts

- Branch: `ak-model/<model>-<date>` in `llama.cpp-experimental`, off the standing champion.
- A `StopLatch` or `MANUAL_PATCH` produces an `OPERATOR_INTERVENTION` receipt. The resume reuses Phase 0/1
  results through `reprofile_gate`, re-profiling only changed hotspots.

| Verdict | Condition |
|---|---|
| `BULK_OPTIMAL` | Regime A exit: Macro-to-Micro Exit Gate passes (§3.3); fold or opt into `M5` |
| `TARGET_MET` | Section 2.4 target reached with G4b and correctness passing |
| `LEVERS_EXHAUSTED` | every remaining candidate is pruned or measured |
| `BUDGET_EXHAUSTED` | a cap expired; record residual gap and owning layer family |
| `BLOCKED` | correctness or instrument failure that cannot be resolved in budget (includes a missing gate tool) |
| `OPERATOR_INTERVENTION` | StopLatch or manual patch |

### 6.3 Champion fold and Phase 5 fail-closed fold attestation

- A win lands as one atomic **Champion Fold Package (P1–P4)** — P1 relocatable `$ORIGIN` RUNPATH, P2 complete
  target set, P3 mechanical binary-set parity, P4 durable `/mnt/raid0/llm/kernels/builds/` store (see
  [`kernel-freeze-runbook.md`](../reference/kernel-freeze-runbook.md)). A partial package is not folded.
- **Fail-closed fold attestation (v1.1, `phase_runner.py attest-fold`):** non-empty versioned `manifest.json` with
  explicit per-substrate target list and explicit omission list; hash every executable and DSO; inspect `RUNPATH`
  (`$ORIGIN:/opt/rocm/lib`) and zero worktree `ldd` refs on **every ELF**; recompute `SHA256SUMS` and re-run smoke
  after any relink; minimal CPU/GPU ABBA vs the frozen predecessor with `LLGUIDANCE=ON` recorded. Public
  distribution Step 0 stays strictly downstream of operator cutover.
- Promotion to production remains the operator's decision.
- **Cross-refs (AutoKernel / build tools):** build recipe `scripts/build/build_store.sh` (canonical path-independent `$ORIGIN` RUNPATH + `-ffile/-fmacro/-fdebug-prefix-map` + pre-configure UI-dist pin; flags `--dry-run --src --build-dir --cpuset --jobs --prev-ui-dist`; `scripts/kernel_build/build_store.sh` is a thin shim); KDA isolated Landlock+seccomp judge with anti-output-caching perturbed replay `repos/epyc-inference-research/scripts/kernel_rnd/autokernel/kda_isolated_judge.py`; run-scoped forum, verification-debited GPU-credit ledger and monotonic git-lineage rewards `repos/epyc-inference-research/scripts/kernel_rnd/autokernel/agentv_forum_lineage.py`; MI210 gfx90a + EPYC Zen 5 hardware sheet `repos/epyc-inference-research/scripts/kernel_rnd/autokernel/hardware_notes_gfx90a_znver5.md`.

### 6.4 Generalisation principles

- **View-transparent matcher:** pattern matching sees through reshape, view and permute nodes.
- **Geometry-keyed microkernel families:** select by shape and quant format, never by model name (basis of `B1`).
- **Rule of Two (replay-driven, 80/20):** generalise a kernel when replay shows a second consumer; until
  then keep it specific and toggled.

### 6.5 Stage 1–5 historical build checklist

- [x] Stages 1–2: ledger replay and calibration (receipt in the v1.0 banner).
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
- [x] v1.1 Waves 1–3 (2026-12-14): see v1.1 banner (`8a6645d54`, `ccc60c5ba`, `f5fc9294f`).
- [x] v1.2 Regime A Bulk-First (2026-12-24): EIR Wave 2 `bulk_planner.py` + `bulk_wave_driver.py` LIVE (`8a6645d54`);
      consolidated into this single runbook the same day (zero-GPU / offline verification only).
- [x] v1.3 Dec 25 distillation (2026-12-25): folded Dec 24–25 `v14` Macro-Blitz fast-reject priors (saved-logit KLD
      decomposition, exact-equivalence structural wins first, `1.75 bpw IQ1_M` KLD cliff, co-resident spare-HBM hybrid
      over `190–233 s` cold swaps, `ROCm >= 4 MiB` SDMA threshold, `--reasoning off` specialist gate) and `NoCompiler` +
      `BFL` verification & clean-room `__asm__` ISA-superopt discipline (`§4.6`, `AK-ISA-ASM-SUPEROPT-PILOT-1`, zero
      `MITNC-1.0` `llm.asm` reuse).
- [ ] Stage 5 (NEXT): Iteration 1 live unattended run on the next new model (with decision telemetry, entering Regime A),
      prospective re-calibration, and cutover of proven mechanical transitions into the Iteration 2 0-token Python FSM.

**Limits.** A new layer design still needs hand authoring; this runbook bounds that work and reports the
residual. It does not release the autonomous `autokernel/loop/` hold.
