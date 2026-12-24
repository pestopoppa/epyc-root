# Bulk kernel optimization runbook (Regime A: Bulk-First Macro-Blitz)

> **Status: v1.0 ADOPTED 2026-12-24.** This is the required first stage of
> [`kernel-performance-runbook.md`](./kernel-performance-runbook.md) v1.2. Agents and AutoKernel controllers start
> here, in Regime A (`B0 -> B4`). Marginal polish (`M5`) stays locked until the Macro-to-Micro Exit Gate (§5.2)
> passes **and** the operator opts in.
>
> **Governance:**
> - Frozen production stores (`/mnt/raid0/llm/kernels/production/`) are never touched. Freeze and promotion
>   belong to `kernel-promotion`.
> - `op-ak-hold` on the retired continuous search loop (`autokernel/loop/`) stays intact. Bulk campaigns are
>   **bounded**, granted windows. They use region-lock and slim rowflow for compute mutual exclusion and
>   `loop.autonomous_loop_enabled: false`.
> - Integrates with:
>   - `v14` lever registry `V14-LEVER-REGISTRY-AND-SPRAWL-GATE-1` (llama `aa4f5884e`, `339` levers; EIR
>     `a6f277c91`). Experimental fold: llama `398afd226`.
>   - `epyc-inference-research/scripts/kernel_rnd/runbook/` (`ccc60c5ba`).
>   - The Dec 14–24 `AKX` gate suite (§4 Stage 1).
> - Tool status: **Wave 2 LIVE** at `epyc-inference-research` `origin/main` @ `8a6645d54`:
>   `scripts/kernel_rnd/runbook/bulk_planner.py`, `scripts/kernel_rnd/runbook/bulk_wave_driver.py`, and
>   `tests/test_runbook_bulk_planner_and_driver.py` (69 new tests; `179 passed, 1 skipped`; `ruff` clean).
>   A missing tool is still `BLOCKED`; never substitute a hand-made verdict.

## 1. Empirical Pareto basis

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

## 2. Two-regime architecture

| Regime | Rungs | Entry | Exit |
|---|---|---|---|
| **A — Bulk Macro-Blitz** | `B0 -> B4` | **Mandatory** for every new or under-tuned model or quant | Macro-to-Micro Exit Gate (§5.2) passes |
| **B — Marginal Polish** | `M5` | **Hard-locked** until `macro_exit_satisfied == true` **and** an explicit operator opt-in | `M5` breaker (§5.3), or fold |

Flow:
1. Phase 0: capability, GGUF, topology and baseline X-ray (30 min, no authoring).
2. Run `B0`, repeating until `B0` is clean.
3. Run `B1`.
4. Run the highest-`BPS` wave in `B2`, `B3` or `B4`.
5. Re-profile (Stage 4), then evaluate the exit gate. If it is not satisfied, go back to step 4.
6. Once the exit gate passes, either fold (`attest-fold`) or, with operator opt-in, run `M5` and then fold.

## 3. Five-rung bulk ROI ladder

**Hard Rung Preemption (machine-enforced):** never schedule rung `k+1` while rung `k` has an open candidate
with `expected_e2e_gain >= 5%` (for `B0`/`B1`) or `>= 10%` (for `B2`/`B3`). `B0` blocks everything. Each
trigger is a machine-detectable signature that takes 60 s or less to check.

### B0 — Build flags, topology and silent-fallback elimination (`2×–16×`, 15–90 min)

| Trigger | Check | Action |
|---|---|---|
| Kernel matching `oracle\|generic\|fallback\|dense_fallback` above 1.0% GPU share | `gap_budget.detect_fallback_kernels(rocprofv3_csv)` | Fix dispatch predicate or add the missing quant/shape case first (EXL3 K=5 oracle `16.2×`) |
| FA unique KV BW below 15% of `B_sust`, or `k->type != v->type` refusal counter above 0 | `rocprofv3 --stats` + dispatch witness | Fix ladder ordering and the asymmetric KV predicate (`gv7_rows` `2.02×`, `48822efca`) |
| Missing canonical flags (`ROCWMMA_FATTN`, `CK_FMHA_HD256`, `IQK`, `LLGUIDANCE`) or registry capability | `phase_runner.py check-capabilities --repo TREE` (exit 2 = blocked) + `CMakeCache` diff | Clean rebuild with canonical flags before any measurement |
| Requested transport differs from executed transport, or the NUMA/multi-GPU placement is suboptimal | Topology preflight + AR backend witness | Lock topology (`DP2`/layer/tensor, Cool-48T Nodes 2+3, verified AR) before benchmarking |
| HIP graph disabled or unused, or a non-incremental host copy on unified KV | `rocprofv3` + `check_graph_reuse` | Fix graph capture or the config envelope before authoring kernels |

### B1 — Geometry-keyed family inheritance (`1.3×–3×`, 1 stacked wave)

- **Trigger:** `g0_classifier.py --gguf MODEL` + a `ggml-canonical-match` dump show an existing `v14` family
  whose shape/type guard misses the incoming `(D, K, H_k, H_v, E, quant, T)`, or a per-quant lag above 1.5×
  vs `Q8_0`.
- **Families:** `moe-norm-wsum`, `hc-mix-batched`, `gdn-sublayer`, `Q4_MF`, `Q4W40`, EXL3 wave64/MFMA,
  `HIP-TABLE16`, `iqk` ZMM/VNNI, `C5` QSA.
- **Action:**
  1. Run one worker per disjoint family file and generalize the guards behind `ggml-lever-registry.def`.
  2. Compile **once** and witness-screen all levers in one batch (§4 Stage 2).
  3. Stack all winners in one compound ABBA (§4 Stage 3).

### B2 — Execution-model and algorithmic step-functions (`1.5×–4.5×`, 1–2 parallel waves)

| Trigger (`m_step.py` + `gap_budget.py`) | Playbook |
|---|---|
| `agg_tp(np=4) / (4 × tp(np=1)) < 0.65`, or unbatched `T=2..8` ops above 10% share | Batched `T=2..8` blitz (`G4`) |
| More than 400 launches per token, or launch + sync + gap above 12% of step | Sublayer mega-fusion (`G1-mega`, `C3`, `G11`) |
| `M >= 3` reaches less than 35% of the 80 TF MFMA ceiling, or compressed quant runs below 50% of `Q8_0` | Transform folding and streaming MFMA (`G8`, `G12`, `C1`) |
| Trig, LUT or `lm_head` hotspot above 8% share | Precision path and two-stage blitz (`G10`, `flashhead`) |

### B3 — Residency, KV and lifecycle (`1.2×–60×` serving, `2×–16×` capacity)

| Trigger | Playbook |
|---|---|
| Host bubble plus dead copies above 10% of critical-path wall time | Zero-copy and host-stall blitz (`G5`, `C2`): `GRAPH_FAST_REUSE`, in-place cache reads, barrier elision |
| VRAM above 85% of 64 GiB, or PCIe paging above 0 | Residency and bank-budget blitz (`G13`, `H4`): `LLAMA_PLE_PINNED`, `-ub 256` envelope, `MCT2` |
| `returning_reuse == 0`, or KV BW below 30% at `d >= 64k` | KV-layout and lifecycle blitz (`G7`, `C5`, `H3`): head-major KV, `KPF-64`, `P15` |

### B4 — Novel-primitive 4-lane parallel blitz (only when `g0_classifier` flags unknown primitives)

Each lane owns its files exclusively. A manifest that assigns the same path to two lanes is rejected.

| Lane | Exclusive file ownership | Deliverable |
|---|---|---|
| **A** Attention / KV / sparse | `ggml-cuda/fattn*.cu`, `qsa-*.cu`, `ggml-cpu/ops.cpp` (FA block) | FA/QSA/MLA decode, gathered prefill, multi-seq isolation test |
| **B** MoE / GEMV / GEMM / quant | `ggml-cuda/mmq*.cu`, `mmvq*.cu`, `exl3*.cu`, `ggml-cpu/iqk/*.cpp` | Batched MoE, streaming MFMA / folded quant, tile-boundary test |
| **C** Recurrent / HC / norm / RoPE | `ggml-cuda/gdn-*.cu`, `*-hc-*.cu`, `norm.cu`, `rope.cu`, `ggml-cpu/hc-fuse-cpu.cpp` | Sublayer mega-fusion, `T=2..8` mix, FP32 state invariant |
| **D** Host / graph / collectives / lifecycle | `ggml-cuda.cu` (graph/dispatch), `llama-graph.cpp`, `llama-kv-cache*.cpp`, `server-context.cpp` | Graph reuse, zero-copy residency, AR transport, KPF/P15 |

## 4. Wave-33 bulk execution engine (every `B1`–`B4` wave)

### Stage 1 — Parallel disjoint authoring and the 7-gate offline pack (0 bench minutes)

Each lane works in its own worktree off the candidate base, and every toggle is registered in
`ggml/src/ggml-lever-registry.def`. All 7 gates must pass before the lane touches shared hardware.

| # | Gate | Pass |
|---|---|---|
| 1 | `phase_runner.py check-capabilities` + `lint_lever_sprawl.py` (`--diff` and `--whole-tree --baseline-json`) | `READY`, `rc=0` |
| 2 | `check_hip_kernel_resources.py`, fanned out over **every includer TU** of each edited `.cuh`/`.h` | 0 new spills, 0 scratch, 0 dynamic stack |
| 3 | EIR `scripts/analysis/gfx90a_hazard_gate.py` (`audit(disassembly)`) | 0 MFMA/SDWA/wait-counter hazards |
| 4 | Root `scripts/autokernel/reciprocal_source_preflight.py --wave64` (CUDA ports) | clean |
| 5 | Root `scripts/autokernel/megaverify_hip_contracts.py` (`verify(Kernel)`) + EIR `scripts/analysis/akx_lachesis_litmus_and_sentryward.py` (`verify_litmus` where applicable) | all fixtures pass |
| 6 | Root `scripts/autokernel/runbook_canary_abba_audit.py`: poisoned `M ∈ {bm-1, bm, bm+1, 2·bm-1}`, NaN/`0xa5` | `validate_poison` + `validate_canaries` pass |
| 7 | EIR `scripts/kernel_rnd/autokernel/evaluator/correctness.py` (`evaluate_t0`, NaN/Inf/scale-aware) | fail-closed on any mismatch |

### Stage 2 — Single-build batched witness and KLD screen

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

### Stage 3 — Compound stacked ABBA, noisy-incumbent check and ddmin/LOO

1. Turn on every lever that passed Stage 2 together, as one stack.
2. Run a thermally gated paired ABBA:
   - MI210: HBM `<= 72 °C` at start; void any cell at `>= 90 °C`.
   - EPYC: Cool-48T Nodes 2+3 with DIMMs below 80 °C.
   - MoE: real-text `C8` calibration.
3. Check the receipt with `scripts/kernel_rnd/autokernel/noisy_incumbent_receipt_check.py RECEIPT` (exit 0 pass,
   1 warn, 2 reject). It requires:
   - a same-window alternating A/A floor of at least 2 pairs
   - hash-pinned parameters
   - candidate delta and CI beyond the floor
4. Branch on the result:
   - **Pass** (`net_gain >= target_effect` and every G4 cell `>= 0.995×`): keep the whole stack. For stacks of
     4 or more levers, run `ddmin_bisect.loo_performance_screen` via `GGML_LEVER_OVERRIDE=disable=<k>` and prune
     free-riders at `<= 0%`.
   - **Fail, or any cell below `0.995×`:** run `ddmin_bisect.py` over `GGML_LEVER_OVERRIDE` (`O(log N)` trials,
     **0 rebuilds**). Apply a shape-guard fix within 45 min or drop the lever, then re-certify.

### Stage 4 — Closed-loop re-profile and re-rank

After any jump of `>= 15%`:
1. Capture a fresh 60 s `rocprofv3`/`pathrow` profile.
2. Recompute `m_step` and `gap_budget`, keeping clean graph-on wall time separate from instrumented attribution.
3. Re-rank `BPS` (§5.1).
4. Re-evaluate the exit gate (§5.2).

## 5. Priority, exit gate and breaker

### 5.1 Bulk Priority Score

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

### 5.2 Hard Macro-to-Micro Exit Gate (all 4 must hold)

| # | Criterion | Threshold |
|---|---|---|
| 1 | Zero silent fallbacks | `fallback_share <= 1.0%` in every target cell (`np=1, 4/8`; `d=1k, 32k, 128k/256k/1M`) |
| 2 | Roofline attainment | within `10%` of the tuned same-host peer, **or** `>= 75%` `B_sust` (BW-bound) / `>= 65%` of `80 TF` (compute-bound); **and** `np=4` scaling efficiency `>= 65%` |
| 3 | Low overhead | `t_host_bubble_us + t_copy_recomp_us <= 8%` of critical-path wall time **and** HIP graph reuse `>= 95%` |
| 4 | Diminishing returns | top unattempted `B0–B4` candidate `expected_e2e_gain < 5%`, **or** 2 consecutive bulk waves net `< 5%` combined |

Pass: `macro_exit_satisfied = true` and verdict `BULK_OPTIMAL`. Then fold, or run `M5` with operator opt-in.

### 5.3 `M5` circuit breaker (opt-in only)

- Budget: `<= 2 h` hardware wall time and `<= 20` evaluated candidates.
- Halt a lever family (`G1`, `G2`, `G3`, …) after **8 consecutive `< 3%` attempts with 0 KEEPs**.
- Every marginal keep needs `noisy_incumbent_receipt_check.py` `rc=0`.

## 6. Programmable CLI driver contract (Wave 2 LIVE `8a6645d54`, EIR `scripts/kernel_rnd/runbook/`)

```
bulk_planner.py      (g0_classifier + m_step + gap_budget[detect_fallback_kernels, check_graph_reuse]
                      + optional canonical-match JSON)
   -> epyc.runbook.bulk_wave_manifest.v1  {rung, bps_score, lane A/B/C/D, rung_lock, macro_exit_gate,
                                           macro_exit_satisfied}
bulk_wave_driver.py  (Stage 1 offline pack -> Stage 2 batched witness/KLD -> Stage 3 ABBA + noisy-incumbent
                      -> ddmin_bisect | loo_performance_screen)
   -> epyc.runbook.bulk_wave_receipt.v1   {tree/artifact/workload identities, per-gate receipts, kept/dropped
                                           levers}
phase_runner.py attest-fold  (fail-closed fold attestation)
```

Rules the driver enforces:
- Rung preemption (§3).
- Disjoint lanes: a manifest with overlapping lane file ownership is rejected.
- `M5` lock: `M5` is refused unless `macro_exit_satisfied == true` and `operator_opt_in == true`.
- `phase_runner` journaling on every attempt: `record-attempt` with mandatory `target_effect`, `record-phase`,
  and `check-stop`.
