---
name: kernel-optimize
description: Run the pre-budgeted, profile-driven kernel optimization runbook for a new or updated model on MI210 GPU, EPYC 9655 CPU, or hybrid placement on a llama.cpp-experimental branch. Use when a model enters the rotation or changes and needs kernel speed work; not for production promotion or freeze.
---

# Kernel Optimize

Measure first, build only what the profile supports, stop on a named verdict. Source of truth: [`kernel-performance-runbook.md`](../../../docs/guides/kernel-performance-runbook.md) (v1.2, 2026-12-24); Regime A Bulk Macro-Blitz is its [§3](../../../docs/guides/kernel-performance-runbook.md#3-regime-a-bulk-macro-blitz-playbook-mandatory-entry). Numbers and rules: [`runbook_gates.yaml`](runbook_gates.yaml). Landed commits: `epyc-root` Wave 1 (this tree); `epyc-inference-research` `origin/main` `8a6645d54` (Wave 2 LIVE: `bulk_planner.py`, `bulk_wave_driver.py`, on top of the v1.1 Stage 3 CLIs at `ccc60c5ba`); `llama.cpp-experimental` `experimental/s4a-v13p1-lever-registry-20261214` `f5fc9294f` off `b50185a54` (Wave 3 lever registry, static gates only).

## Bulk-First entry (v1.2, mandatory)

1. **Always start with the planner.** Run `python3 -m scripts.kernel_rnd.runbook.bulk_planner` (EIR) to produce the `epyc.runbook.bulk_wave_manifest.v1` manifest. This is Regime A, `B0 -> B4`.
2. **Hard Rung Preemption.** Never schedule rung `k+1` while rung `k` has an open candidate with `expected_e2e_gain` of at least 5% (`B0`/`B1`) or at least 10% (`B2`/`B3`). `B0` (fallbacks, flags, topology, graph reuse) blocks everything.
3. **Run every `B1`–`B4` wave through `bulk_wave_driver.py`** (Wave-33 protocol), which writes `epyc.runbook.bulk_wave_receipt.v1`. The stages are:
   - the 7-gate offline pack
   - a single-build batched `GGML_LEVER_OVERRIDE`/`GGML_LEVER_WITNESS` + `-ub 8` KLD screen
   - a compound stacked ABBA plus `noisy_incumbent_receipt_check.py`
   - `ddmin_bisect` on failure, or `loo_performance_screen` when 4 or more levers pass
   - a 60 s re-profile and re-rank
4. **`M5` stays locked** until `macro_exit_satisfied == true` (all 4 exit criteria in `runbook_gates.yaml` `bulk_regime.macro_exit_gate`) **and** the operator explicitly opts in. `M5` is capped at 2 h of hardware time and 20 candidates, and a family halts after 8 consecutive `< 3%` attempts with 0 KEEPs.
5. Both `bulk_planner.py` and `bulk_wave_driver.py` are live (Wave 2, `8a6645d54`). If one is missing from a checkout, run the same stages by hand with the existing CLIs listed in the runbook §3.2 (Wave-33 engine). A missing gate tool means `BLOCKED`.

The phases below are the per-candidate machinery inside each bulk wave.

## Role in the two iterations

- **Iteration 1 (this skill):** a Gemini 4 Neon (High) coordinator plans, reviews and decides. It routes subagents per [`antigravity-hybrid-fanout.md`](../../../.agents/rules/antigravity-hybrid-fanout.md):

  | Tier | Work |
  |---|---|
  | `haiku` / `flash` | mechanical glue, log extraction, receipts |
  | `sonnet` / `gpt-6.1-terra` | standard kernel authoring, regression triage |
  | `opus` / `gpt-6.1-sol` | ISA, spill and aliasing escalation |

- **Iteration 2:** a 0-token Python FSM takes over the decisions that telemetry shows are mechanical. So log **every** decision per candidate: lever class, profile evidence, `target_effect` and basis, gate reached, verdict, measured effect, wall time, model tier.

## Contract

Covered work (Phases 0-3 and 5) is capped at **5 h**; Phase 4 at **12 h** overnight.

```
0. classify   30m, 0 GPU   covered/uncovered layers, tuned peer, target tier
1. baseline   1h           preflight, correctness, full matrix, dual capture, M_step + gap budget
2. score      20m, 0 GPU   4 calibrated rules, target_effect logged
3. stack      1.5h         generic levers as 1 stack; G2 -> G3 -> G4a; bisect
4. author     <=12h        uncovered layers, largest gap first
5. qualify    1.5h         G4b, correctness, non-regression, fold package precheck
```

Stage 3 CLIs live in `epyc-inference-research/scripts/kernel_rnd/runbook/` (`m_step`, `gap_budget`, `g0_classifier`, `ddmin_bisect`, `phase_runner`, `lint_lever_sprawl`); the C++ registry (`ggml/src/ggml-lever-registry.def` + `ggml-canonical-match.cpp` + `GGML_LEVER_WITNESS`) is being forward-ported onto `llama.cpp-experimental` branch `experimental/s4a-v13p1-lever-registry-20261214` (off champion `production-consolidated-v13.1@b50185a54`; the Dec 7 branches were never folded). A missing tool is `BLOCKED`; never substitute a hand-made verdict.

**Branch capability preflight (G0, before Phase 3):** confirm `ggml-lever-registry.def`, `ggml-canonical-match.cpp` and `GGML_LEVER_WITNESS` exist and fire on the champion-derived branch; otherwise `BLOCKED`. Attest topology: `HIP 0 = 0000:43:00.0 / NUMA 1 / rocm-smi GPU[1]`, `HIP 1 = 0000:23:00.0 / NUMA 2 / rocm-smi GPU[0]`, plus split mode.

**Stage status:** Stage 3 Tier-1 (zero-GPU real-data validation) is DONE at `epyc-inference-research` `e985656c9`. Stage 4a is DONE on `llama.cpp-experimental` branch `experimental/s4a-generic-motifs-20261207` (`1c5e60a4d`, stacked on `experimental/s3-lever-registry-20261207`). Stage 3 Tier-2 + Stage 4b live-hardware validation is DONE at `epyc-inference-research` `origin/main` `25dbc41c9` (live MI210 + EPYC 48T). Stage 4a forward-port onto v13.1 is in progress. Stage 5 (prospective run) is next.

**Tier-1 CLI flags:**
- `--gguf <model.gguf>` (`g0_classifier`, `m_step`): pure-Python GGUF v2/v3 header reader, no extra dependencies.
- `--s1-audit-dir <dir>` (`gap_budget`): real `s1-q4-fuse` GPU audit adapter.
- `--q38p-receipt <json>` (`gap_budget`): real `Q38P-1` CPU receipt adapter.
- `--allow-missing-thermal` (`gap_budget`): offline replay only. Never pass it on a live run.

**Tier-2 CLI flags (live dual capture, `gap_budget`, `epyc-inference-research` `25dbc41c9`):**
- `--rocprofv3-csv <kernel_trace.csv>`: `rocprofv3` kernel trace for the steady decode steps.
- `--wall-bench-json <llama-bench.json>`: Graph-ON wall-clock bench JSON. Reconciles `t_host_bubble_us` against the trace (limit `<= 3%` reported; `<= 15%` gate).

**Lever override syntax (`GGML_LEVER_OVERRIDE`):** `GGML_LEVER_OVERRIDE=disable=<csv>` turns the listed levers off at runtime; `GGML_LEVER_OVERRIDE=enable=<csv>` turns them on. Confirm each toggle with `GGML_LEVER_WITNESS`. Use `ddmin_bisect` to find the culprit; do not rebuild.

GPU and CPU runs need the usual device/region grant and the fan-out core and port partitions.

## Phase 0 — Classify (30m, 0 GPU)

```bash
python3 -m scripts.kernel_rnd.runbook.g0_classifier --model <model.json> [--ops <ops.json>] [--peers <peers.json>] [--out g0.json]
```

Primary target: within 10% of a tuned same-device peer with the same layer families. With no peer, the CUDA prior times `alpha` sets expectations only and never overrides a skip rule.

## Phase 1 — Baseline (1h)

1. Thermal gates. **CPU:** `scripts/session/preflight_membw.sh` must pass with DIMMs below 80 C (fail-closed benchmark gate; host policy is < 85 C); 48T on cool Nodes 2+3 (`numactl --interleave=2,3 --physcpubind=48-95`), never compared with the Node-1 crown (`--interleave=1,2,3`). **MI210:** HBM `<= 72 C` before each cell, log `(hbm, junc, pwr, sclk)`, void any cell `>= 90 C`.
2. **Fallback inventory (`G9`):** `rocprofv3 --kernel-trace --stats` on the real serving path; flag `oracle` / `generic` / `dense-fallback` kernels above 1% share and verify the executed route before authoring anything. CPU: check `n_kv` vs L3 residency.
3. Baseline correctness, then the G4b np x ctx x prefill matrix with `np_ctx_depth_matrix.py` (`epyc-inference-research/scripts/benchmark/`): concurrent through 64k, single-stream through 128k.
4. Capture. **GPU:** two runs, Graph-ON for wall time and `rocprofv3` for attribution (`gap_budget --rocprofv3-csv <trace.csv> --wall-bench-json <bench.json>`, `<= 15%`); multi-GPU reconciles the critical path, never summed busy times. **CPU:** `pathrow`, reconciled to step time within 3%. Hybrid: both.
5. Budget (multi-device: `M_HBM[g]`, `M_host[n]`, `M_H2D/D2H/peer`; calibrate MoE bytes on real text, not `llama-bench`):

```bash
python3 -m scripts.kernel_rnd.runbook.m_step --spec <spec.json> --batch <T> --ctx <C> --lane <lane> --steps-per-s <X>
python3 -m scripts.kernel_rnd.runbook.gap_budget --lane <gpu|cpu> --timing <timing.json> [--attribution <rocprof.json>] [--resources <res.json>] [--read-sum-gbps <X> --peak-dimm-c <C>] [--candidates <cand.json>] --out gap_budget.json
```

State the byte basis and ceiling denominator with every efficiency, and threads, np, context, metric and workload with every number.

## Phase 2 — Score (20m, 0 GPU)

1. **Work elimination is exempt from HBM saturation** (fewer bytes or launches, elided copies, caching). Otherwise saturation is advisory.
2. **Share floor:** prune below 1.0% of wall time, counting the full removable chain plus its host bubble, in the target regime. No pre-build profile means no prune.
3. **Occupancy drop with zero spills** is advisory: measure it.
4. **Already elided, already hoisted pre-op, or zero target-path engagement:** hard prune.
5. **Static-shape graph reuse:** a lever making per-step `M` dynamic must report HIP-graph reuse; reject if it drops without compensating work saved.
6. Receipts record `path_engaged`, `vram_delta_gib`, `build_flags` (microbench gains alone carry zero weight), compare against the default arm, never treat an acceptance change as a kernel speedup, and use commit-stamped filenames. New families `G8`-`G13`, `H4` are `ADVISORY_ONLY` priors.

A spill or dynamic stack on a live path is a hard reject later, at G2. Record `target_effect` (predicted fraction of step time, with basis) via `python3 -m scripts.kernel_rnd.runbook.phase_runner record-attempt --run-dir <dir> --json <attempt.json>` **before** any build. **No `target_effect`, no build.**

## Phase 3 — Generic stack (1.5h)

Apply surviving generic levers as **one stack** on `ak-model/<model>-<date>` in `llama.cpp-experimental`, off the standing champion.

| Gate | Run |
|---|---|
| G2 | MFMA hazard gate `hazard.py` (hard; no SDWA+MFMA inline asm) + header-edit fan-out over every includer TU + `reciprocal_source_preflight.py --wave64` (CUDA ports) + VGPR/graph-node reserve + `check_hip_kernel_resources.py` (GPU) + `python3 -m scripts.kernel_rnd.runbook.lint_lever_sprawl --registry ggml/src/ggml-lever-registry.def --diff <patch>` + `verify_ggml_linkage.sh` |
| G3 | `test-backend-ops` (TBO) + `0xa5` poison and tamper check + op bench + `GGML_LEVER_WITNESS` `fired_count > 0` per lever + boundary sweep `bm-1, bm, bm+1, 2*bm-1` (poisoned outputs) + `-ub 8` KLD + untargeted-model zero-KLD canary (dispatch-ladder edits) + `HIPBLAS_ATOMICS_NOT_ALLOWED` triage + greedy-SHA/MTP-acceptance drift + asymmetric K/V grid + FP32 GDN state (`K5`) + FP64 RoPE oracle |
| G4a | fast d=32k corner screen; **G7 and C5 (FA/KV) levers MUST also run d=128k or max_fit**; thermal gates apply per cell |

Pre-register pairs with `AK-EVAL-NPLAN`; futility-only look with `AK-EVAL-FUT` (k=2), at or before N/2. Verify witness with `python3 -m scripts.kernel_rnd.runbook.ddmin_bisect --witness-check <witness.json> --levers <CSV>`; on a stacked failure bisect via `ddmin_bisect.py` + `GGML_LEVER_OVERRIDE` without rebuilding.

**Q4 regression ladder** (any cell below 0.995x baseline):
1. Target gain >=3%: triage for at most 45 minutes.
2. Add a narrow-dispatch guard and re-gate.
3. Otherwise drop. The >=0.995x floor is hard for default-ON kernels; opt-in availability/safety features carry their own overhead contracts. Never revert a correctness repair to restore a corrupt faster baseline.

## Phase 4 — Novel layers (<=12h overnight)

Author kernels for uncovered families, largest gap first. Each sits behind `ggml/src/ggml-lever-registry.def`, passes G0-G4a (including the depth rule) and the Q4 ladder. Select by geometry and quant format, never model name. When the cap expires, stop and record the residual gap and its owning layer family.

## Phase 5 — Qualify (1.5h)

1. G4b capability-based matrix: through `256k/512k/1M` native NIAH + `2M` filled decode (`-ub 256` and `-ub 2048` separate envelopes), `--kv-unified -np>=2` per-seq needle isolation, `k_sel < n_comp` for tensor/sharded MoE, KPF/P15/repool lifecycle for KV levers.
2. Correctness. **Tier A** (bit-exact claim): bit-identical, with poison and tamper proof. **Tier B** (lossy): 16-chunk KLD <= A/A floor.
3. Non-regression over the scope derived by `kernel_freeze_scope.py` (`epyc-orchestrator/scripts/validate/`).
4. Champion Fold Package precheck (`python3 -m scripts.kernel_rnd.runbook.phase_runner precheck-fold --build-dir <dir> --incumbent-dir <old>`): **P1** relocatable `$ORIGIN` RUNPATH, **P2** complete target set, **P3** binary-set parity, **P4** durable `/mnt/raid0/llm/kernels/builds/` store. Fail closed: non-empty versioned `manifest.json` with explicit target and omission lists; hash every executable and DSO; `RUNPATH` `$ORIGIN:/opt/rocm/lib` and zero worktree `ldd` refs on every ELF; recompute `SHA256SUMS` and re-smoke after any relink; minimal ABBA vs frozen predecessor with `LLGUIDANCE=ON`. A partial package is not folded. Public distribution stays downstream of operator cutover.

**Cross-refs (AutoKernel / build tools):** build recipe `scripts/build/build_store.sh` (canonical path-independent `$ORIGIN` RUNPATH + `-ffile/-fmacro/-fdebug-prefix-map` + pre-configure UI-dist pin; flags `--dry-run --src --build-dir --cpuset --jobs --prev-ui-dist`; `scripts/kernel_build/build_store.sh` is a thin shim); KDA isolated Landlock+seccomp judge with anti-output-caching perturbed replay `repos/epyc-inference-research/scripts/kernel_rnd/autokernel/kda_isolated_judge.py`; run-scoped forum, verification-debited GPU-credit ledger and monotonic git-lineage rewards `repos/epyc-inference-research/scripts/kernel_rnd/autokernel/agentv_forum_lineage.py`; MI210 gfx90a + EPYC Zen 5 hardware sheet `repos/epyc-inference-research/scripts/kernel_rnd/autokernel/hardware_notes_gfx90a_znver5.md`.

## Manual intervention

Check `phase_runner check-stop --run-dir <dir>` between phases; a `StopLatch` or `MANUAL_PATCH` (`phase_runner ingest-manual --run-dir <dir> --tree-sha <sha> --changed-paths <csv>`) halts cleanly and writes an `OPERATOR_INTERVENTION` receipt. On resume, `reprofile_gate` reuses Phase 0/1 results, re-profiles only changed hotspots, and re-runs **only the invalidated G2-G4a gates**. Use `scripts/kernel_rnd/autokernel/reprofile_gate.py`, not the held copy under `autokernel/loop/`.

## Stop verdicts

| Verdict | Condition |
|---|---|
| `TARGET_MET` | target reached with G4b and correctness passing |
| `LEVERS_EXHAUSTED` | every remaining candidate is pruned or measured |
| `BUDGET_EXHAUSTED` | a cap expired; record residual gap and owner |
| `BLOCKED` | correctness or instrument failure unresolvable in budget |
| `OPERATOR_INTERVENTION` | StopLatch or manual patch |

## Never

- Touch frozen production kernels or `kernels/production/`. Freeze and promotion belong to [`kernel-promotion`](../kernel-promotion/SKILL.md), on the operator's request.
- Lift `op-ak-hold` on legacy `autokernel/loop/`.
- Build a candidate with no `target_effect`, or quote wall time from the instrumented capture.
