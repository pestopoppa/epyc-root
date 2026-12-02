# Dec 2, 2026 Morning Brief — Stage-3 Audited Action Plan (Pre-Approval)

**Status:** PROPOSED (drafted directly by the main integrator thread — Neon XHigh — awaiting operator approval via Stage-3 review gate; **zero writes** to `handoffs/`, `*-index.md`, `progress/`, or `scripts/coordination/`).
**Repo HEADs Read (`lane_head`):** `epyc-root@6218fc00b7f1`, `epyc-orchestrator@43feb9607fc2`, `epyc-inference-research@4bff7efb22e9`, `llama.cpp-experimental@0db32c06e3e5`, GPU champion `C27-r9` (`273ee24c3`, preceded by `C27-r8` `d3c836d57`), CPU champion `C27-r7-cpu` (`080508230`), frozen production `v10` (`ffc1bac82`).
**Hardware Targets (Dual-HW Binding):** AMD Instinct MI210 (`gfx90a`, CDNA2, wave64, 64 KiB LDS, 8 MiB L2, 104 CUs, no FP8, 64 GiB HBM2e `1.6 TB/s`, PCIe Gen4 `~24 GB/s`, ROCm 6.2) **AND** AMD EPYC 9655 (`Zen 5`, Era `E22-cpu-membw-ddr5-5600-20261129`, 96C/192T, AVX-512, NPS4, 1.13 TB DDR5-5600 `485.9–539.3 GB/s`, Ubuntu GLIBC `2.39`).
**Reset Directive & Unverified-Contract Compliance:** `vidya-belief-quarantine` enforced (zero Vidya belief tags); `op-ak-hold` & `autopilot-loop-hold` respected (offline tooling/design only, zero autonomous loops started); **zero numbers, metrics, or mechanisms quoted from `stage1-unverified` entries (`intake-3308`, `intake-3309`)**.

## Subagent Fan-Out Accounting & Verification Audit

| Tier / Model | Count | Role |
|---|---:|---|
| `haiku` | **7** | 4 Stage-1 fetch/dedup/metadata workers (`S1-A..D`) + 3 Per-Claim Second-Reader entailment passes (`SR-1`, `SR-2`, and targeted `s2b`/`s3b` re-check after fixing 37 1-based `claim_index` offsets caught by `SR-2`) |
| `sonnet` | **7** | Stage-2 Sweeps 1–4 systems, quant, eval, harness, and expansion dives (`S2-1C`, `1D`, `2A`, `2B`, `3A`, `3B`, `4A`) |
| `opus` | **3** | Stage-2 Sweeps 1–2 hard kernel ISA/math, MoE bandwidth, speculative decoding, and speculative-tool dives (`S2-1A`, `1B`, `2C`) |
| Main Thread (`Neon XHigh`) | **1** | Integrator orchestration, independent codebase/consumer grounding, and this Stage-3 audited plan |
| **Total Subagents** | **17** | **4 Stage-2 sweeps completed (Wave Cap 4 closed cleanly); 50 new entries (`intake-3285`..`intake-3334`: 48 `dive-verified` + 2 `stage1-unverified`) + 4 existing re-encounter updates (`intake-1360`, `2116`, `3041`, `3144`); 247/247 raw anchors verified (`--check-anchors --write-marks` & `--check-lane-anchors`)** |

### Per-Claim Second-Reader Entailment Disclosure (Transparent Operator Review)

- **Tally across all 247 verified anchors:** **175 `yes`**, **72 `partial`**, **0 `no`**.
- **Defect caught & repaired before Stage 3:** Second-reader pass 2 (`SR-2`) flagged 30 `no` verdicts in Sweeps 2B (`intake-3315`..`3320`) and 3B (`intake-3330`, `3331`), exposing a systematic 1-based (`1..N`) `claim_index` offset. All 37 `s2b`/`s3b` anchors were corrected to 0-based indices and re-checked by an independent Haiku pass (`SR-3`), dropping `no` verdicts to **0**.
- **Nature of the 72 `partial` verdicts:** Primarily compound `key_claims` jointly supported across 2–3 separate anchors on the same entry (each individual quote supports one clause), plus programmatic prefix counts on the fetched `pi_adapted_tasks.txt` file (`intake-3318`: 549/351/522/9 verified directly on disk while quotes sample individual task IDs). No quote contradicts its claim (`0` `no`).
- **Duplicate prevention (`SKILL.md` §2b):** Wave 3 caught `harness-hub/agentic-coding-envs` as a byte-identical redirect (`raw_sha256 eafa96a9...cc0d`) of `intake-3315`; Wave 4 caught `earendil-works/pi` as an exact URL collision with existing `intake-1360` (removed before stamping, recorded as a `2026-12-02` re-encounter note on `intake-1360`).

## Work Packets, Monitors & Closures (Priority Order)

| Packet | Task or Posture | Owner | Class / Posture |
|---|---|---|---|
| P1 | **AKX-EVALRATE-LINEAGE-1** — Instrument AKX archive with evaluated-candidates/hour & lock-wait telemetry, parent lineage, one-direction child prompts, stepping-stone retention, and strict external oracles | `handoffs/active/autokernel-akx-program.md` | `[non-inference]` |
| P2 | **AKX-LOOM-GFX90A-WITNESS-1** — Probe ROCm/hrx-system Loom in an isolated venv (host glibc 2.39 verified) and emit gfx90a DPP/ds_swizzle + MFMA ISA witness oracle for AKX-WAVE64-REDUCE-CODEGEN | `handoffs/active/rocm-kernel-authoring.md` | `[non-inference]` |
| P3 | **MMVQ-GCN-NWARPS-NONQ8-1** — Paired MI210 ABBA sweep of MMVQ_PARAMETERS_GCN nwarps (2 vs 4) & rows-per-block for untuned non-Q8_0 M=1 types (Q4_K, Q6_K, IQ4_XS) | `handoffs/active/rocm-kernel-authoring.md` | `[inference]` |
| P4 | **GPU-BW-ROCM-CLOCKS-RECEIPT-1** — Add mandatory read-only rocm-smi mclk/sclk/power-cap/temp telemetry fields to every MI210 bandwidth and champion benchmark receipt | `handoffs/active/rocm-kernel-authoring.md` | `[non-inference]` |
| P5 | **MOE-CACHE-RANKSERVE-1** — Extend offline MCT1 trace replay (moe_cache_keep_eldr.py) with RankServe savings-per-byte residency, miss-path choice min(CPU, PCIe+GPU), and admission-free temp GPU execution | `handoffs/active/deepseek-v41-flash-evaluation.md` | `[non-inference]` |
| P6 | **DF2-HIPGRAPH-VERIFY-1** — Measure-first MI210 probe of DFlash2/DSpark verify+sample host gap; if >=3% of step time, capture verify+sample into HIP graph & coalesce <=64 KiB H2D copies | `handoffs/active/speculative-decoding.md` | `[inference]` |
| P7 | **LOOPED-FLASH-RESCORE-AND-PORT-NOTE-1** — Offline re-score 10 paired T1/T2 eval_flash_full JSONLs (~44.7 MB) on EPYC CPU and write llama.cpp looped-adapter virtual-slot port-cost design note | `handoffs/active/speculative-decoding.md` | `[non-inference]` |
| P8 | **QUANT-LOOPCHK-QWER-ACC-1** — Add QWER 3-bit reasoning-accuracy collapse flag to quant_loopchk.py, audit stock llama-quant shexp/nextn assignments via gguf-dump, and assess ROCm/Zen5 INT3 W3G128 GEMV feasibility | `handoffs/active/quantization-and-low-bit.md` | `[non-inference]` |
| P9 | **QUANT-SHEXP-MTP-AB-1** — Bounded P-KLD-1 + QUANT-LOOPCHK-1 A/B on Qwen3.6-35B-A3B forcing shexp & nextn/mtp tensors to F16/Q8_0 via --tensor-type vs stock quantize | `handoffs/active/quantization-and-low-bit.md` | `[inference]` |
| P10 | **EV-GREEDY-NOISE-RECEIPT-1** — Audit ABBA/KLD receipt schemas for device, concurrency/np, request-order seed, cache state, same-device A/A floor, cross-device rule, and local RNG hygiene | `handoffs/active/eval-tower-program.md` | `[non-inference]` |
| P11 | **MI210-BATCH-INVARIANCE-PROBE-1** — Measure VLLM_BATCH_INVARIANT=1 on MI210 gfx90a (officially supported) for A/A determinism floor and tok/s tax at np=1/4/8 vs default | `handoffs/active/autokernel-loop.md` | `[inference]` |
| P12 | **HARNESS-ULTRATERM-QUARANTINE-1** — Enforce fail-closed quarantine block on UltraTerminal coding_baseline/quarantine_only/unlicensed rows and audit the 9 tasksmith-* IDs in pi_adapted_tasks.txt | `handoffs/active/harness-program.md` | `[non-inference]` |
| P13 | **AP-LEARNABILITY-EFFICIENCY-GATE-1** — Add per-trained-model Wilson learnability screen and efficiency-shaped reward (with generous-budget non-regression guard) to AutoPilot offline selection config | `handoffs/active/autopilot-program.md` | `[non-inference]` |
| P14 | **INK2-NVFP4-PI-DSPARK-EVAL-1** — Dual-HW Inkling-2-Mini eval: NVFP4 (17.6 GB) vs Q8_0 (27.8 GB) on MI210 & Zen 5 with 48-layer looped KV budget, plus merged Q8_0 / F16-LoRA pi-adapter + DSpark alpha A/B | `handoffs/active/model-evaluation-queue.md` | `[inference]` |
| P15 | **ORCH-HOTPATH-PROFILE-GATE-1** — Run profile-only cProfile scan on pure Python orchestrator routing/classifier paths and codify fast-anything's replay+holdout+kill-switch native-port gate | `handoffs/active/routing-program.md` | `[non-inference]` |
| P16 | **HARNESS-TOOLWAIT-CONTAINMENT-STUDY-1** — Offline trace study over orchestrator/AutoPilot REPL & MCP logs measuring tool-wait share, SideEffect.READ_ONLY containment hit rate, and prefetch allowlist spec | `handoffs/active/harness-program.md` | `[non-inference]` |
| P17 | **SPEC-PARD-ALPHA-CPU-CHECK-1** — Measure-alpha-first offline CPU acceptance check of AMD-AGI/PARD Qwen3 draft models vs DFlash2/MTP + ROCm 6.2/gfx90a parallel_draft_model feasibility check | `handoffs/active/speculative-decoding.md` | `[inference]` |
| M1 | Monitor: Loom MI210 LLM Serving (gfx90a) & llama.cpp kv_rows FA Rebase (PR #33427) | `handoffs/active/rocm-kernel-authoring.md` | `monitor` (no checkbox) |
| M2 | Monitor: Multi-MI210 PCIe P2P + RCCL BusBW under NPS4 & IOMMU | `handoffs/active/numa-placement-and-contention.md` | `monitor` (no checkbox) |
| M3 | Monitor: Looped-Qwen3.8-Flash-Next Runtime Serving Eval (T=1 vs T=2, Thinking-On Gated) | `handoffs/active/speculative-decoding.md` | `monitor` (no checkbox) |
| M4 | Monitor: LAQuant W3G128 Code Release & QWER Branch-Sensitivity KV Allocation | `handoffs/active/quantization-and-low-bit.md` | `monitor` (no checkbox) |
| M5 | Monitor: Probe-Free READ_ONLY Containment Cache, SPORK Prefix Fork, Harness-Adapter RL Trend & Pi Tool Docs | `handoffs/active/harness-program.md` | `monitor` (no checkbox) |
| M6 | Monitor: Shared-Prefix-Exempt Agent KV Eviction & Suffix-KV Reuse Design Constraint | `handoffs/active/kv-cache-program.md` | `monitor` (no checkbox) |
| K1 | Knowledge-only: Speculative Loop (intake-3298) & Floodgates (intake-3144) Negative Close-Out + Quarantined Inline Threads (intake-3308, intake-3309) | `handoffs/active/speculative-decoding.md` | `knowledge-only` (no checkbox) |
| K2 | Knowledge-only: Tenet De-Refusal Layer Selection (22-29) & tenet-lab Install Rejection | `handoffs/active/quantization-and-low-bit.md` | `knowledge-only` (no checkbox) |
| K3 | Knowledge-only: Byte-Identical Redirect Deduplication (agentic-coding-envs -> intake-3315) & earendil-works/pi Re-Encounter (intake-1360) | `handoffs/active/harness-program.md` | `knowledge-only` (no checkbox) |

### Safe Concurrency & Dependency Ordering
- **Independent Non-Inference Lane (run immediately in parallel, zero GPU/CPU benchmark contention):** `P1`, `P2`, `P4`, `P5`, `P7`, `P8`, `P10`, `P12`, `P13`, `P15`, `P16` (11 zero-GPU packets; `P2`/`P15` pin to `nice -n 19 taskset -c 84-87`).
- **MI210 GPU Compute Lane (serialized through `region-lock` / `rowflow`, after active `C27` champion work):** `P3` (`MMVQ-GCN-NWARPS-NONQ8-1`) -> `P6` (`DF2-HIPGRAPH-VERIFY-1`, complements `DF2-SINGLE-SYNC-RING-1`) -> `P14` (`INK2-NVFP4-PI-DSPARK-EVAL-1`, MI210 arm) -> `P11` (`MI210-BATCH-INVARIANCE-PROBE-1`) -> `P9` (`QUANT-SHEXP-MTP-AB-1`, gated on `GGUF-RECIPE-REFTRACES` & `P8`).
- **Zen 5 E22 CPU Compute Lane (gated on `scripts/session/preflight_membw.sh`):** `P17` (`SPEC-PARD-ALPHA-CPU-CHECK-1`) and `P14` Zen 5 `NVFP4` vs `Q8_0` arm (independent of MI210 GPU lane).

## Detailed Immediate Work Packets (`P1`–`P17`) — Paste-Ready Boxes, Briefs, Six-Control Rigor & Sufficiency

### P1 — AKX-EVALRATE-LINEAGE-1 (`handoffs/active/autokernel-akx-program.md` · `## Track: autokernel-cross-workload-keep-gate`)

- **Project decision:** Prevent AKX scaling effort from chasing controller complexity when evaluation throughput and lock-wait are the actual bottleneck (CompoundingKernel 2611.19230v2 beat UCB on 35/38 problems via 2.4x more correct attempts and a 3.6x warm-restart eval-rate lift).
- **Pinned implementation gap:** epyc-root@6218fc00b7f1; epyc-inference-research@4bff7efb22e9 scripts/kernel_rnd/autokernel/qd_niche_archive.py (landed 506ed2fbc in AKX-QD-NICHE-ARCHIVE-1); intakes 3286 (2611.19230v2) & 3312 (CompoundingKernel-Explorer). — qd_niche_archive.py scores niche elites and NonWinnerHoldout over C26/C27 logs, but lacks evaluated-candidates/hour & lock-wait telemetry, explicit parent_id lineage edges, one-direction child prompt specs, and stepping-stone retention for correct-but-slower intermediates.
- **Operational change & benefit direction:** Add throughput/lock-wait telemetry, parent_id lineage schema, stepping-stone retention, and external-oracle admission checks to qd_niche_archive.py and replay over retained C26/C27 logs. (Improves kernel-search productivity on both MI210 gfx90a and Zen 5 EPYC once op-ak-hold lifts by exposing real eval-rate bottlenecks and preserving multi-step optimization paths without sacrificing external correctness oracles.)
- **Execution & activation conditions:** Non-inference Python tooling + unit tests + offline replay on retained C26/C27 logs; zero GPU/CPU benchmark usage; op-ak-hold respected (no autonomous search loop started).
- **Six-control rigor & measurement sufficiency:** Frozen manifest/commits pinned above; incumbent baseline is `C27-r9` (`273ee24c3`) / `C27-r7-cpu` (`080508230`) / `epyc-orchestrator@43feb9607fc2` / `epyc-inference-research@4bff7efb22e9`; complete denominator retained (invalids/timeouts counted). Deterministic software/replay task (not a statistical inference screen): conformance verified via unit tests covering eval-rate math, stepping-stone lineage preservation, and planted reward-hack rejection; complete denominator retained across all 153 C26/C27 submissions.

```text
- [ ] **AKX-EVALRATE-LINEAGE-1** [non-inference] Extend epyc-inference-research/scripts/kernel_rnd/autokernel/qd_niche_archive.py (506ed2fbc) with evaluated-candidates/hour and lock-wait throughput telemetry as the primary scaling metric before widening agent parallelism, plus explicit parent_id lineage links, one-direction-per-child mutation prompts, correct-but-slower stepping-stone retention, and strict external correctness oracles outside the proposing LLM.
      · done when: pytest tests/test_akx_qd_niche_archive.py passes with new eval-rate, lock-wait, parent_id lineage, stepping-stone retention, and external-oracle fixtures, and offline replay over retained data/c26-campaign-20261130 logs emits evaluated-candidates/hour and lineage-depth JSON with zero GPU usage.
      · gate: none
      · inputs: research/deep-dives/dec02-2026-morning-brief/sweep1a-kernels-hrx-compounding-llamacpp-nvdriver.md, research/deep-dives/dec02-2026-morning-brief/sweep2a-loom-compounding-qwer-laquant.md
```
- **Brief (`--brief-author intake`):** `--where epyc-inference-research:scripts/kernel_rnd/autokernel/qd_niche_archive.py, epyc-inference-research:tests/test_akx_qd_niche_archive.py` · `--approach` "Add throughput counters (evaluated-candidates/hour, build/lock wait share) and explicit parent_id / one-direction-prompt / stepping-stone fields to the clean-room MAP-Elites qualification archive landed in AKX-QD-NICHE-ARCHIVE-1, enforcing external-only correctness admission (zero autonomous loop launch; respects op-ak-hold)." · `--acceptance` "pytest tests/test_akx_qd_niche_archive.py passes with new eval-rate, lock-wait, parent_id lineage, stepping-stone retention, and external-oracle fixtures, and offline replay over retained data/c26-campaign-20261130 logs emits evaluated-candidates/hour and lineage-depth JSON with zero GPU usage."

### P2 — AKX-LOOM-GFX90A-WITNESS-1 (`handoffs/active/rocm-kernel-authoring.md` · `## Track: agentic-rocm-kernel-authoring`)

- **Project decision:** Determine whether ROCm/hrx-system provides a usable ROCm-6.2-independent ISA witness oracle for gfx90a wave64 reductions and x86:znver5 CPU profiles without committing to an unproven serving runtime.
- **Pinned implementation gap:** Host ldd verified Ubuntu GLIBC 2.39-0ubuntu8.9; epyc-root@6218fc00b7f1 handoffs/active/briefs/AKX-WAVE64-REDUCE-CODEGEN.md; ROCm/hrx-system@5fbb30ba (intakes 3285, 3310, 3311, 3329). — AKX-WAVE64-REDUCE-CODEGEN currently relies on HIP/TileLang ROCm 6.2 toolchains and lacks an independent ROCm-6.2-free gfx90a DPP/ds_swizzle and x86:znver5 witness compiler check; host amdgpu libamdf driver discovery has not been tested.
- **Operational change & benefit direction:** Run isolated-venv Loom driver discovery and emit reference gfx90a wave64 reduction / bf16 MFMA witness ISA for side-by-side comparison. (Cheaper than building a full serving port (which M1 defers until gfx90a decode artifacts exist): settles libamdf/gfx90a usability and x86:znver5 availability in <15 CPU minutes while supplying a clean-room ISA witness.)
- **Execution & activation conditions:** Isolated venv install + CPU-side driver/codegen probe under nice -n 19 taskset -c 84-87; zero GPU compute queue contention; no system-wide ROCm or driver changes.
- **Six-control rigor & measurement sufficiency:** Frozen manifest/commits pinned above; incumbent baseline is `C27-r9` (`273ee24c3`) / `C27-r7-cpu` (`080508230`) / `epyc-orchestrator@43feb9607fc2` / `epyc-inference-research@4bff7efb22e9`; complete denominator retained (invalids/timeouts counted). Deterministic driver/codegen feasibility check: stop-on-answer on driver enumeration pass/fail and witness HSACO/ISA disassembly receipt; if libamdf refuses ROCm 6.2 host kernel driver, record exact errno and close witness lane.

```text
- [ ] **AKX-LOOM-GFX90A-WITNESS-1** [non-inference] Install ROCm/hrx-system Loom (5fbb30ba) into an isolated Python 3.12+ venv on our verified glibc 2.39 host, run loom-run --list_drivers (checking amdgpu/gfx90a and x86:znver5 availability without touching the GPU benchmark queue), and compile a reference wave64 reduction + bf16 MFMA witness kernel to compare emitted gfx90a DPP/ds_swizzle ISA against AKX-WAVE64-REDUCE-CODEGEN.
      · done when: Isolated-venv probe JSON records exact host glibc/driver enumeration (loom-run --list_drivers), x86:znver5 target availability, and side-by-side gfx90a ISA disassembly (s_waitcnt, DPP/ds_swizzle, MFMA contracts) vs AKX-WAVE64-REDUCE-CODEGEN with zero GPU serving claims or queue impact.
      · gate: none
      · inputs: research/deep-dives/dec02-2026-morning-brief/sweep1a-kernels-hrx-compounding-llamacpp-nvdriver.md, research/deep-dives/dec02-2026-morning-brief/sweep2a-loom-compounding-qwer-laquant.md, research/deep-dives/dec02-2026-morning-brief/sweep3a-specactions-pard-loom-workflows.md
```
- **Brief (`--brief-author intake`):** `--where epyc-root:handoffs/active/briefs/AKX-WAVE64-REDUCE-CODEGEN.md, epyc-inference-research:scripts/utils/check_hip_kernel_resources.py` · `--approach` "Use verified host glibc 2.39 (Ubuntu GLIBC 2.39-0ubuntu8.9) to probe Loom driver discovery in an isolated venv and emit read-only gfx90a wave64 DPP/ds_swizzle + 8 CDNA2 bf16 MFMA witness HSACO/ISA for comparison against our HIP/TileLang reduction kernels (no serving deployment)." · `--acceptance` "Isolated-venv probe JSON records exact host glibc/driver enumeration (loom-run --list_drivers), x86:znver5 target availability, and side-by-side gfx90a ISA disassembly (s_waitcnt, DPP/ds_swizzle, MFMA contracts) vs AKX-WAVE64-REDUCE-CODEGEN with zero GPU serving claims or queue impact."

### P3 — MMVQ-GCN-NWARPS-NONQ8-1 (`handoffs/active/rocm-kernel-authoring.md` · `## Track: mi210-q8-dequant-gemv-roofline`)

- **Project decision:** Establish whether untuned non-Q8_0 M=1 MMVQ types on MI210 leave 2-5% HBM bandwidth on the table under the default GCN warp-count table.
- **Pinned implementation gap:** llama.cpp-experimental@273ee24c3 (C27-r9) ggml/src/ggml-cuda/mmvq.cu:488-530 (MMVQ_PARAMETERS_GCN); intake-3288 (llama.cpp 509468d / PR #25479). — Our MI210 fork tuned Q8_0 M=1 to nwarps=4 (+4.6%), but Q4_K, Q6_K, and IQ4_XS retain default GCN table nwarps despite differing dequant register/VGPR footprints on CDNA2 wave64.
- **Operational change & benefit direction:** Run paired ABBA nwarps=2 vs 4 microbenchmarks for Q4_K/Q6_K/IQ4_XS M=1 on MI210 and keep only per-type table entries clearing the spread gate. (Directly accelerates M=1 decode on 4-bit/6-bit GGUFs (Qwen3.6-35B-A3B, Q38FN) on MI210 with zero KLD drift and zero Zen 5 regression.)
- **Execution & activation conditions:** Experimental branch from C27-r9 (273ee24c3); serialized MI210 GPU compute slot via region-lock; production v10 (ffc1bac82) untouched.
- **Six-control rigor & measurement sufficiency:** Frozen manifest/commits pinned above; incumbent baseline is `C27-r9` (`273ee24c3`) / `C27-r7-cpu` (`080508230`) / `epyc-orchestrator@43feb9607fc2` / `epyc-inference-research@4bff7efb22e9`; complete denominator retained (invalids/timeouts counted). Question: does nwarps=4 beat nwarps=2 for Q4_K/Q6_K/IQ4_XS M=1 on gfx90a? Expected effect +1.5% to +5% vs <=0.5% ABBA A/A noise; pilot n=3 interleaved ABBA rounds across 3 quant types (~15 GPU-min); stop-on-answer when gain >=+1.5% and >2x spread; stop-on-futility if <+1.5%.

```text
- [ ] **MMVQ-GCN-NWARPS-NONQ8-1** [inference] Run a bounded paired ABBA microbenchmark on MI210 gfx90a (C27-r9 273ee24c3 ggml/src/ggml-cuda/mmvq.cu MMVQ_PARAMETERS_GCN) sweeping nwarps (2 vs 4) and rows-per-block for untuned non-Q8_0 M=1 decode quant types (Q4_K, Q6_K, IQ4_XS on Qwen3.6-35B-A3B and Q38FN shapes), verifying zero regression on Q8_0 and M>1.
      · done when: test-backend-ops MUL_MAT/MUL_MAT_ID passes bit-identically on MI210, and paired ABBA JSON (with rocm-smi mclk/sclk/power-cap echo, n>=3 interleaved rounds) records M=1 Q4_K/Q6_K/IQ4_XS tok/s & GB/s deltas vs C27-r9 incumbent with promote (>=+1.5% and >2x spread) or stop-on-futility verdict.
      · gate: none
      · inputs: research/deep-dives/dec02-2026-morning-brief/sweep1a-kernels-hrx-compounding-llamacpp-nvdriver.md
```
- **Brief (`--brief-author intake`):** `--where epyc-llama:ggml/src/ggml-cuda/mmvq.cu::MMVQ_PARAMETERS_GCN` · `--approach` "Sweep MMVQ_PARAMETERS_GCN nwarps in {2, 4} for Q4_K, Q6_K, and IQ4_XS at M=1 (ncols_dst=1) on C27-r9 (273ee24c3), mirroring our prior Q8_0 nwarps=4 (+4.6%) MI210 win while testing Pascal PR #25479's per-type bandwidth-bound principle (Zen 5 AVX-512 iqk paths unaffected)." · `--acceptance` "test-backend-ops MUL_MAT/MUL_MAT_ID passes bit-identically on MI210, and paired ABBA JSON (with rocm-smi mclk/sclk/power-cap echo, n>=3 interleaved rounds) records M=1 Q4_K/Q6_K/IQ4_XS tok/s & GB/s deltas vs C27-r9 incumbent with promote (>=+1.5% and >2x spread) or stop-on-futility verdict."

### P4 — GPU-BW-ROCM-CLOCKS-RECEIPT-1 (`handoffs/active/rocm-kernel-authoring.md` · `## Track: rocm-verify-profile-backend`)

- **Project decision:** Eliminate silent HBM2e clock throttling or power-cap drift as a hidden confounder when judging whether MI210 kernels approach the 1.6 TB/s ceiling.
- **Pinned implementation gap:** epyc-inference-research@4bff7efb22e9 scripts/preflight_canonical.py:257 (CPU freq/tripwire gate exists, zero rocm-smi mclk/power-cap capture in GPU receipt helpers); intake-3290 (QuixiAI/nvdriver@db720ba). — CPU receipts enforce preflight_membw.sh DDR5-5600 checks, but MI210 bandwidth receipts do not systematically record bracketing mclk/sclk/power-cap readings from rocm-smi.
- **Operational change & benefit direction:** Wire read-only pre/post rocm-smi clock/power/temp capture and throttling warnings into GPU benchmark receipt builders. (Prevents false negative/positive kernel promotions caused by thermal or power-cap clock dips on MI210 at near-zero runtime cost.)
- **Execution & activation conditions:** Non-inference Python helper + pytest fixtures + read-only rocm-smi query; zero GPU compute usage; no kernel/driver overclocking.
- **Six-control rigor & measurement sufficiency:** Frozen manifest/commits pinned above; incumbent baseline is `C27-r9` (`273ee24c3`) / `C27-r7-cpu` (`080508230`) / `epyc-orchestrator@43feb9607fc2` / `epyc-inference-research@4bff7efb22e9`; complete denominator retained (invalids/timeouts counted). Deterministic instrumentation check: unit-tested parser handles normal, throttled, and unavailable rocm-smi JSON outputs cleanly.

```text
- [ ] **GPU-BW-ROCM-CLOCKS-RECEIPT-1** [non-inference] Add mandatory read-only rocm-smi (--showclocks --showpower --showtemp --json) mclk_mhz, sclk_mhz, power_cap_w, power_draw_w, and edge/hbm temp capture (before and after each run) to MI210 bandwidth and champion receipt emitters in epyc-inference-research (with Zen 5 preflight_membw.sh echo parity) so hidden clock/power throttling cannot confound bandwidth ceilings.
      · done when: Unit tests in epyc-inference-research validate rocm-smi JSON parsing, missing-field fail-closed handling, and throttling-flag emission, and a dry-run receipt check passes on the MI210 host in <5 s with zero GPU inference load.
      · gate: none
      · inputs: research/deep-dives/dec02-2026-morning-brief/sweep1a-kernels-hrx-compounding-llamacpp-nvdriver.md
```
- **Brief (`--brief-author intake`):** `--where epyc-inference-research:scripts/preflight_canonical.py, epyc-inference-research:scripts/utils/` · `--approach` "Capture read-only rocm-smi clock/power/thermal snapshots bracketing every MI210 bandwidth/champion benchmark receipt and flag any mclk/power-cap drop below MI210 spec (zero overclocking or driver patching; strictly measurement hygiene inspired by nvdriver's +26.8% clock-driven BW finding)." · `--acceptance` "Unit tests in epyc-inference-research validate rocm-smi JSON parsing, missing-field fail-closed handling, and throttling-flag emission, and a dry-run receipt check passes on the MI210 host in <5 s with zero GPU inference load."

### P5 — MOE-CACHE-RANKSERVE-1 (`handoffs/active/deepseek-v41-flash-evaluation.md` · `## Track: Tasks`)

- **Project decision:** Determine whether savings-per-byte residency + dynamic miss-path selection + admission-free GPU execution unlocks hybrid MI210+EPYC gains where static --moe-cache-cpu-share 0.5 collapsed -86.6% (76.68 -> 10.30 t/s on Q38FN).
- **Pinned implementation gap:** epyc-root@6218fc00b7f1 handoffs/active/deepseek-v41-flash-evaluation.md:59,73; epyc-inference-research@4bff7efb22e9 scripts/benchmark/moe_cache_keep_eldr.py (506ed2fbc); llama.cpp-experimental@b04c41f30 src/llama-moe-cache.cpp; intake-3289 (2611.31869v1). — llama-moe-cache.cpp uses hit-rate-only ClassLRU with unconditional admission and a static --moe-cache-cpu-share scalar (which dropped Q38FN -86.6% at 0.5); moe_cache_keep_eldr.py models KEEP warm-seeding and ELDR block counts but not token-load-weighted savings-per-byte or admission-free temp GPU execution.
- **Operational change & benefit direction:** Implement and replay the RankServe residency/miss-path/temp-exec arm offline on retained MCT1 traces and write the INF-77 C++ integration spec (C++ port gated on replay >=+5% projected TPOT). (Directly exploits EPYC's fast 539 GB/s Zen 5 DDR5-5600 CPU path alongside MI210 64 GiB HBM at zero KLD loss and zero live GPU contention.)
- **Execution & activation conditions:** Non-inference offline trace replay + unit tests in epyc-inference-research; live C++ wiring into llama-moe-cache.cpp remains gated on C24-MOE-CACHE-CPUSHARE-SMOKE and >=+5% replay TPOT win.
- **Six-control rigor & measurement sufficiency:** Frozen manifest/commits pinned above; incumbent baseline is `C27-r9` (`273ee24c3`) / `C27-r7-cpu` (`080508230`) / `epyc-orchestrator@43feb9607fc2` / `epyc-inference-research@4bff7efb22e9`; complete denominator retained (invalids/timeouts counted). Question: does RankServe savings-per-byte + admission-free temp GPU exec beat ClassLRU and KEEP-warm on held-out Q38FN/DS41 MCT1 traces at 6144 MiB HBM? Reuse retained INF-72-RT1 shards first; stop-on-answer at >=+5% projected TPOT reduction; stop-on-futility if <+2% or PCIe bytes rise.

```text
- [ ] **MOE-CACHE-RANKSERVE-1** [non-inference] Extend epyc-inference-research/scripts/benchmark/moe_cache_keep_eldr.py (506ed2fbc) with RankServe's token-load-weighted savings-per-byte residency score (saved time vs min(Zen5_CPU_exec, PCIe_fetch+MI210_GPU_exec) divided by expert bytes), online routing-history miss-path selection, and admission-free temporary GPU execution on retained INF-72-RT1 Q38FN and calibrated DS41 MCT1 traces at equal 6144 MiB HBM budget, plus a design spec for C24-MOE-CACHE-CPUSHARE-SMOKE diagnosing the -86.6% static cpu-share=0.5 collapse.
      · done when: pytest tests/test_moe_cache_keep_eldr.py passes with new RankServe scorer/miss-path/temp-exec tests, and offline replay JSON on held-out INF-72-RT1 Q38FN & DS41 MCT1 traces compares ClassLRU vs KEEP-warm vs RankServe savings-per-byte projected TPOT & PCIe bytes at equal HBM budget (0.0000 KLD, complete denominator) with GO (>=+5% projected TPOT) or stop-on-futility verdict before any C++ port.
      · gate: none
      · inputs: research/deep-dives/dec02-2026-morning-brief/sweep1b-rankserve-deepinfer-looped-speculativeloop.md
```
- **Brief (`--brief-author intake`):** `--where epyc-inference-research:scripts/benchmark/moe_cache_keep_eldr.py, epyc-inference-research:tests/test_moe_cache_keep_eldr.py` · `--approach` "Add a RankServe policy arm to the existing offline MCT1 simulator (moe_cache_keep_eldr.py) parameterized by measured Zen 5 E22 DDR5-5600 CPU expert latency (~3x faster than RankServe's testbed) and MI210 24 GB/s PCIe Gen4 fetch latency, testing admission-free temporary GPU execution and token-load miss-path crossover without modifying live C++ until replay passes GO." · `--acceptance` "pytest tests/test_moe_cache_keep_eldr.py passes with new RankServe scorer/miss-path/temp-exec tests, and offline replay JSON on held-out INF-72-RT1 Q38FN & DS41 MCT1 traces compares ClassLRU vs KEEP-warm vs RankServe savings-per-byte projected TPOT & PCIe bytes at equal HBM budget (0.0000 KLD, complete denominator) with GO (>=+5% projected TPOT) or stop-on-futility verdict before any C++ port."

### P6 — DF2-HIPGRAPH-VERIFY-1 (`handoffs/active/speculative-decoding.md` · `## Track: dflash2-block-drafter-experimental-build`)

- **Project decision:** Determine whether HIP-graph capturing the speculative verify+sample tail recovers material decode latency on MI210 beyond single-sync pipelining.
- **Pinned implementation gap:** llama.cpp-experimental@273ee24c3 common/speculative.cpp, ggml/src/ggml-cuda/ggml-cuda.cu; epyc-root@6218fc00b7f1 handoffs/active/briefs/DF2-SINGLE-SYNC-RING-1.md; intake-3295 (DeepInfer/commit/7008148) & updated intake-2116. — DF2-SINGLE-SYNC-RING-1 collapses host syncs in speculative.cpp, but target sampling/bitmask verification and small H2D control-tensor uploads still execute outside HIP graph capture and uncoalesced.
- **Operational change & benefit direction:** Measure host gap % on MI210; if >=3%, capture verify+sample tail into per-bucket HIP graphs with coalesced <=64 KiB pinned H2D transfers. (Cuts speculative decode host-launch overhead on MI210 at 0% quality drift while avoiding wasted engineering via a hard <3% stop-on-futility gate.)
- **Execution & activation conditions:** Experimental branch from C27-r9; serialized MI210 GPU compute slot after DF2-SINGLE-SYNC-RING-1 (or profiling standalone); production v10 untouched.
- **Six-control rigor & measurement sufficiency:** Frozen manifest/commits pinned above; incumbent baseline is `C27-r9` (`273ee24c3`) / `C27-r7-cpu` (`080508230`) / `epyc-orchestrator@43feb9607fc2` / `epyc-inference-research@4bff7efb22e9`; complete denominator retained (invalids/timeouts counted). Question: is speculative verify+sample host gap >=3% of MI210 step time? Single 10-min rocprof/HIP-event trace settles futility immediately; if >=3%, paired greedy parity + >=2% end-to-end tok/s gain across n=3 rounds confirms promotion.

```text
- [ ] **DF2-HIPGRAPH-VERIFY-1** [inference] Measure per-step host-dispatch gap across DFlash2/DSpark verify, accept, and sampling on MI210 C27-r9 (273ee24c3, complementing DF2-SINGLE-SYNC-RING-1); if host gap >=3% of decode step time, capture verify+accept+sampling tail into a per-batch-bucket HIP graph (sharing the graph pool with main+draft graphs, pinned-host bitmask/outputs) and coalesce <=64 KiB per-step H2D metadata copies into one pinned DMA (stop-on-futility if host gap <3%).
      · done when: MI210 HIP-event / rocprof step-breakdown JSON reports exact verify+sample host gap % on Qwen3.8-27B DFlash2 and Inkling-2-Mini DSpark; either closes cleanly on futility (<3% gap) or lands HIP-graph verify+sample + coalesced pinned H2D passing 100% greedy token parity with measured step-ms delta.
      · gate: none
      · inputs: research/deep-dives/dec02-2026-morning-brief/sweep1b-rankserve-deepinfer-looped-speculativeloop.md
```
- **Brief (`--brief-author intake`):** `--where epyc-llama:common/speculative.cpp, epyc-llama:ggml/src/ggml-cuda/ggml-cuda.cu` · `--approach` "Profile the exact host-side gap between target verify, accept, and sampler on MI210 first; only if >=3% of step time, port DeepInfer 7008148's TargetSamplingCudaGraphRunner (shared graph pool + pinned bitmask) and copy_streams <=64 KiB H2D coalescing to HIP (Ascend 1 GiB hugepages and UDMA EPLB excluded; EPYC CPU retains GGML_NOHUGEPAGE=1 from P5a)." · `--acceptance` "MI210 HIP-event / rocprof step-breakdown JSON reports exact verify+sample host gap % on Qwen3.8-27B DFlash2 and Inkling-2-Mini DSpark; either closes cleanly on futility (<3% gap) or lands HIP-graph verify+sample + coalesced pinned H2D passing 100% greedy token parity with measured step-ms delta."

### P7 — LOOPED-FLASH-RESCORE-AND-PORT-NOTE-1 (`handoffs/active/speculative-decoding.md` · `## Track: dflash2-block-drafter-experimental-build`)

- **Project decision:** Settle whether Looped-Qwen3.8-Flash-Next's reported LiveCodeBench gain (+8 pp / -34% tokens) is statistically real on paired items and quantify exact llama.cpp port engineering cost before opening any Flash-Next runtime build.
- **Pinned implementation gap:** epyc-root@6218fc00b7f1 handoffs/active/briefs/LOOPED-QWEN38-K0-SMOKE.md; llama.cpp-experimental@0db32c06e3e5 src/models/qwen35.cpp (no looped virtual-layer slot allocator present); Strata@aebf1cf (intakes 3296, 3297, 3320, 3331). — Model card aggregate +0.96 pp (+29/-22) is noise-level while LiveCodeBench +8 pp/-34% tokens and Direct HumanEval -4.27 pp are not yet paired-CI audited; llama.cpp-experimental lacks a concrete port-cost estimate for per-pass GDN+QSA slot isolation.
- **Operational change & benefit direction:** Re-score the 10 published paired JSONLs offline on CPU and author the llama.cpp virtual-slot loop-adapter port-cost design note. (Zero-GPU evidence gate protecting S1/S2 compute from porting a noisy adapter while giving EPYC (where full Flash-Next fits in 1.13 TB RAM) a concrete blueprint if paired CIs confirm thinking-on token savings.)
- **Execution & activation conditions:** Non-inference CPU script + design note under nice -n 19 taskset -c 84-87; zero GPU usage; runtime serving eval stays dormant in M3.
- **Six-control rigor & measurement sufficiency:** Frozen manifest/commits pinned above; incumbent baseline is `C27-r9` (`273ee24c3`) / `C27-r7-cpu` (`080508230`) / `epyc-orchestrator@43feb9607fc2` / `epyc-inference-research@4bff7efb22e9`; complete denominator retained (invalids/timeouts counted). Question: are T=2 accuracy and token-reduction deltas significant on paired eval_flash_full traces? Reuses 100% of published paired outputs (~44.7 MB, complete denominator); stop-on-answer once paired McNemar p-values, token-ratio CIs, and LOC estimate are filed.

```text
- [ ] **LOOPED-FLASH-RESCORE-AND-PORT-NOTE-1** [non-inference] Download and offline re-score the 10 paired T1/T2 JSONL files (~44.7 MB, including LFS livecodebench_v6_T1.jsonl) from alesha-pro/Looped-Qwen3.8-Flash-Next eval_flash_full on EPYC CPU (computing exact paired bootstrap CIs, tokens/answer, thinking-on vs Direct deltas), and write a llama.cpp-experimental port-cost design note covering virtual layer IDs for core [16..31] with (T-1)*12 GDN + (T-1)*4 QSA isolated state slots, per-(pass,layer) LoRA dispatch, HCWorkspaceEntry/HCCrossPassMixer ops, spec-decode rollback across extra slots, mode-gated T (Direct forces T=1), and overlap with LOOPED-QWEN38-K0-SMOKE.
      · done when: Offline re-score JSON (complete denominator across all 5 suites, paired McNemar/bootstrap CIs and token-length deltas) and the bounded llama.cpp port-cost design note are archived under docs/ or research/deep-dives/ with zero GPU usage and explicit GO/PARK input to M3.
      · gate: none
      · inputs: research/deep-dives/dec02-2026-morning-brief/sweep1b-rankserve-deepinfer-looped-speculativeloop.md, research/deep-dives/dec02-2026-morning-brief/sweep2b-harness-quarantine-inkling-gguf-dspark-looped-eval.md, research/deep-dives/dec02-2026-morning-brief/sweep3b-coding-envs-inkling-ggufs.md
```
- **Brief (`--brief-author intake`):** `--where epyc-root:handoffs/active/briefs/LOOPED-QWEN38-K0-SMOKE.md, epyc-llama:src/models/qwen35.cpp` · `--approach` "Verify the Flash-Next adapter's actual paired per-suite effect sizes and token reductions directly from its published 10 JSONLs before spending any GPU or C++ port effort, and scope the exact virtual-slot GDN/QSA state isolation cost from Strata@aebf1cf (loop_adapter.cu:1017, verify.cpp:1054) and ggml-org/Inkling-2-Mini-GGUF's per-pass KV confirmation (zero unverified intake-3309 claims used)." · `--acceptance` "Offline re-score JSON (complete denominator across all 5 suites, paired McNemar/bootstrap CIs and token-length deltas) and the bounded llama.cpp port-cost design note are archived under docs/ or research/deep-dives/ with zero GPU usage and explicit GO/PARK input to M3."

### P8 — QUANT-LOOPCHK-QWER-ACC-1 (`handoffs/active/quantization-and-low-bit.md` · `## Track: tq3-quantization-evaluation`)

- **Project decision:** Close the 3-bit silent wrong-answer blind spot in QUANT-LOOPCHK-1, establish exact stock tensor precisions before queueing P9, and bound LAQuant INT3 serving feasibility on both MI210 and Zen 5.
- **Pinned implementation gap:** epyc-inference-research@4bff7efb22e9 scripts/benchmark/quant_loopchk.py (SCHEMA_VERSION epyc.quant_loopchk.v1, flags >2x cut_off/looped); llama.cpp-experimental@273ee24c3 src/llama-quant.cpp:307 (ffn_gate_inp excluded, shexp/nextn unconfirmed on local GGUFs); intakes 3302, 3307, 3314. — QUANT-LOOPCHK-1 records accuracy_when_terminated but its primary FLAG trigger targets >2x cut_off/looped counts, which misses 3-bit accuracy collapse at near-constant length; ROCm INT3 W3G128 GEMV port cost is unassessed; local shexp/nextn stock assignments are unverified via gguf-dump.
- **Operational change & benefit direction:** Patch quant_loopchk.py with 3-bit accuracy-drop flagging, run read-only gguf-dump on Qwen3.6-35B-A3B, and file the INT3 W3G128 feasibility note. (Free gate upgrade preventing broken 3-bit quants from promoting on MI210 or Zen 5, plus zero-GPU preconditions for P9 and M4.)
- **Execution & activation conditions:** Non-inference Python/CLI audit + unit tests; zero GPU compute usage.
- **Six-control rigor & measurement sufficiency:** Frozen manifest/commits pinned above; incumbent baseline is `C27-r9` (`273ee24c3`) / `C27-r7-cpu` (`080508230`) / `epyc-orchestrator@43feb9607fc2` / `epyc-inference-research@4bff7efb22e9`; complete denominator retained (invalids/timeouts counted). Deterministic software & audit task: verified by unit test catching synthetic +3% length / -20 pp accuracy fixture, exact gguf-dump table, and concrete gfx90a/Zen5 INT3 kernel inventory.

```text
- [ ] **QUANT-LOOPCHK-QWER-ACC-1** [non-inference] Upgrade epyc-inference-research/scripts/benchmark/quant_loopchk.py (QUANT-LOOPCHK-1) so <=3.5-bit arms require KLD plus a small reasoning-accuracy check and FLAG accuracy collapse even when generation length/cut-off stays flat (QWER 2612.01177: length +3.1% masked -22.5 pp AIME loss), inspect via gguf-dump what stock llama-quant.cpp (L307 already skips ffn_gate_inp.weight) assigns to shexp and nextn/mtp tensors on Qwen3.6-35B-A3B, and produce a ROCm gfx90a + Zen 5 AVX-512 INT3 W3G128 GEMV (GPTQ-HIP) feasibility note for LAQuant.
      · done when: pytest passes for new quant_loopchk.py 3-bit accuracy-collapse flagging (synthetic flat-length/wrong-answer fixture detected 100%), gguf-dump table documents exact stock Q4_K_M/IQ4_XS tensor types for ffn_gate_inp/shexp/nextn, and the INT3 W3G128 gfx90a/Zen5 feasibility memo is archived.
      · gate: none
      · inputs: research/deep-dives/dec02-2026-morning-brief/sweep1c-tenet-kveviction-greedynoise-qwer.md, research/deep-dives/dec02-2026-morning-brief/sweep2a-loom-compounding-qwer-laquant.md
```
- **Brief (`--brief-author intake`):** `--where epyc-inference-research:scripts/benchmark/quant_loopchk.py, epyc-llama:src/llama-quant.cpp::307` · `--approach` "Add an explicit accuracy-drop FLAG rule alongside cut_off/looped checks in quant_loopchk.py so 3-bit arms cannot slip past length-only counters; run read-only gguf-dump on our existing Qwen3.6-35B-A3B GGUFs to confirm stock shexp/nextn types before P9; audit GPTQ/ROCm INT3 W3G128 GEMV availability for MI210 and Zen 5 ahead of any LAQuant code release." · `--acceptance` "pytest passes for new quant_loopchk.py 3-bit accuracy-collapse flagging (synthetic flat-length/wrong-answer fixture detected 100%), gguf-dump table documents exact stock Q4_K_M/IQ4_XS tensor types for ffn_gate_inp/shexp/nextn, and the INT3 W3G128 gfx90a/Zen5 feasibility memo is archived."

### P9 — QUANT-SHEXP-MTP-AB-1 (`handoffs/active/quantization-and-low-bit.md` · `## Track: tq3-quantization-evaluation`)

- **Project decision:** Settle with our own KLD whether protecting tiny shared-expert and MTP tensors via --tensor-type improves Qwen3.6-35B-A3B 4-bit quality (Tenet published zero GGUF-level evals; its card numbers were FP8 parent only).
- **Pinned implementation gap:** llama.cpp-experimental@273ee24c3 src/llama-quant.cpp:307; epyc-root@6218fc00b7f1 handoffs/active/quantization-and-low-bit.md:279 (GGUF-RECIPE-REFTRACES); intakes 3301 & 3302 (tenet-lab@90650c8). — Stock llama-quant.cpp protects ffn_gate_inp.weight, but the KLD impact of protecting shexp and nextn/mtp tensors at F16/Q8_0 on Qwen3.6-35B-A3B IQ4_XS/Q4_K_M has never been measured on our held-out reference traces.
- **Operational change & benefit direction:** Execute a low-cost --tensor-type A/B for shexp and nextn/mtp inside GGUF-RECIPE-REFTRACES (skipping automatically if P8 gguf-dump shows stock already preserves them at >=Q8_0). (Potentially lowers 4-bit KLD on both MI210 and Zen 5 serving at negligible byte overhead (<1-2% model size) without adopting Tenet's ungrounded layer 22-29 surgery list.)
- **Execution & activation conditions:** Gated on GGUF-RECIPE-REFTRACES and QUANT-LOOPCHK-QWER-ACC-1; bounded low-priority quantization + KLD evaluation slot.
- **Six-control rigor & measurement sufficiency:** Frozen manifest/commits pinned above; incumbent baseline is `C27-r9` (`273ee24c3`) / `C27-r7-cpu` (`080508230`) / `epyc-orchestrator@43feb9607fc2` / `epyc-inference-research@4bff7efb22e9`; complete denominator retained (invalids/timeouts counted). Question: does F16/Q8_0 override on shexp/nextn reduce P-KLD-1 by >=10% over stock IQ4_XS/Q4_K_M? Reuses frozen GGUF-RECIPE-REFTRACES base files (n=2 arms vs stock); stop-on-futility immediately if P8 shows tensors are already >=Q8_0 or KLD delta <5%.

```text
- [ ] **QUANT-SHEXP-MTP-AB-1** [inference] Inside GGUF-RECIPE-REFTRACES, run a bounded P-KLD-1 (vs Q8_0 reference) + QUANT-LOOPCHK-1 A/B on Qwen3.6-35B-A3B IQ4_XS and Q4_K_M forcing shexp (ffn_*_shexp) and nextn/mtp tensors (plus verifying ffn_gate_inp already protected at llama-quant.cpp:307) to F16/Q8_0 via --tensor-type vs stock llama-quantize, explicitly excluding Tenet's de-refusal SCR layer list (22-29).
      · done when: Paired P-KLD-1 + QUANT-LOOPCHK-1 JSON compares stock vs shexp/nextn-protected IQ4_XS and Q4_K_M against Q8_0 reference (reporting size delta MiB, KLD delta, and accuracy/loop metrics) with clear adopt (KLD improvement >=10% at <=2% size tax) or stop-on-futility verdict.
      · gate: GGUF-RECIPE-REFTRACES, QUANT-LOOPCHK-QWER-ACC-1
      · inputs: research/deep-dives/dec02-2026-morning-brief/sweep1c-tenet-kveviction-greedynoise-qwer.md
```
- **Brief (`--brief-author intake`):** `--where epyc-llama:src/llama-quant.cpp::307, epyc-inference-research:scripts/benchmark/quant_loopchk.py` · `--approach` "Wait for GGUF-RECIPE-REFTRACES and P8's gguf-dump verification; if stock quantize down-quantizes shexp or nextn/mtp below Q8_0, quantize one targeted --tensor-type override variant and score P-KLD-1 + QUANT-LOOPCHK-1 against Q8_0 on frozen held-out traces." · `--acceptance` "Paired P-KLD-1 + QUANT-LOOPCHK-1 JSON compares stock vs shexp/nextn-protected IQ4_XS and Q4_K_M against Q8_0 reference (reporting size delta MiB, KLD delta, and accuracy/loop metrics) with clear adopt (KLD improvement >=10% at <=2% size tax) or stop-on-futility verdict."

### P10 — EV-GREEDY-NOISE-RECEIPT-1 (`handoffs/active/eval-tower-program.md` · `## Track: scoring-infra-standardization`)

- **Project decision:** Prevent false rejections or false attributions in dual-hardware (MI210 vs EPYC Zen 5) and multi-slot (np>1) greedy evaluation gates.
- **Pinned implementation gap:** epyc-inference-research@4bff7efb22e9 scripts/benchmark/autokernel_aa_noise_floor.py, scripts/benchmark/answer_scoring.py; intakes 3306 (arXiv:2612.01085v1) & 3325 (vLLM batch invariance). — Current ABBA/KLD receipts do not uniformly require request-order seed, concurrency/slot count, cache state, and same-device vs cross-device A/A floor separation, nor is local-RNG scorer hygiene mechanically audited.
- **Operational change & benefit direction:** Add schema lint + cross-device floor rule + local-RNG audit tests to ABBA/KLD receipt and eval-scorer infrastructure. (Tightens measurement rigor across every GPU, CPU, and cross-device benchmark with zero inference cost.)
- **Execution & activation conditions:** Non-inference Python audit + pytest checks; zero GPU/CPU benchmark usage.
- **Six-control rigor & measurement sufficiency:** Frozen manifest/commits pinned above; incumbent baseline is `C27-r9` (`273ee24c3`) / `C27-r7-cpu` (`080508230`) / `epyc-orchestrator@43feb9607fc2` / `epyc-inference-research@4bff7efb22e9`; complete denominator retained (invalids/timeouts counted). Deterministic code/schema audit: passes when validator checks cover 100% of active receipt generators and scorer modules with unit tests.

```text
- [ ] **EV-GREEDY-NOISE-RECEIPT-1** [non-inference] Audit ABBA and P-KLD-1 receipt generators and eval scorers across epyc-inference-research and epyc-orchestrator so every receipt explicitly records device, concurrency/np, request_order_seed, cache_state, and same-device A/A flip-rate floor with n, codify the rule forbidding judging MI210-vs-EPYC comparisons against a single-device A/A floor (2612.01085v1 Study B: 0-0.013% same-device vs 3.8-5.0% cross-GPU), and verify scorers use local seeded RNG instances rather than global RNG state.
      · done when: Audit report + schema validator pytest pass across active ABBA/KLD receipt emitters and eval scorers, confirming required provenance fields, cross-device floor guard, and zero global random.* state mutations in benchmark scorers.
      · gate: none
      · inputs: research/deep-dives/dec02-2026-morning-brief/sweep1c-tenet-kveviction-greedynoise-qwer.md, research/deep-dives/dec02-2026-morning-brief/sweep2c-spork-aospec-partool-kveviction-batchinv.md
```
- **Brief (`--brief-author intake`):** `--where epyc-inference-research:scripts/benchmark/autokernel_aa_noise_floor.py, epyc-inference-research:scripts/benchmark/answer_scoring.py` · `--approach` "Inspect ABBA, KLD, and eval-tower receipt/scorer modules to enforce explicit device/concurrency/cache-state/A-A-floor metadata, disallow single-device A/A thresholds on MI210-vs-EPYC cross-device comparisons, and replace any global RNG usage with explicit local random.Random(seed)." · `--acceptance` "Audit report + schema validator pytest pass across active ABBA/KLD receipt emitters and eval scorers, confirming required provenance fields, cross-device floor guard, and zero global random.* state mutations in benchmark scorers."

### P11 — MI210-BATCH-INVARIANCE-PROBE-1 (`handoffs/active/autokernel-loop.md` · `## Track: autokernel-research-loop`)

- **Project decision:** Establish the real gfx90a throughput cost of batch-invariant reductions at np=1/4/8 and whether vLLM's supported gfx90a deterministic mode can tighten our KLD/eval A/A floor.
- **Pinned implementation gap:** epyc-root@6218fc00b7f1 handoffs/active/autokernel-loop.md (GGML-DETERMINISTIC-KNOB open), handoffs/active/kv-cache-program.md (GPU-27B-SKINNY-SPLITK-DETERMINISM-1 open); intake-3325 (vLLM batch invariance officially lists gfx90a). — While vLLM batch invariance officially supports gfx90a, we have zero measured MI210 numbers for its np=1/4/8 tok/s tax or A/A flip floor to compare against llama.cpp GGML-DETERMINISTIC-KNOB.
- **Operational change & benefit direction:** Execute a bounded MI210 np=1/4/8 A/A probe comparing VLLM_BATCH_INVARIANT=1 vs default and log flip-rate and tok/s overhead. (Provides a calibrated gfx90a batch-invariance ceiling and decides whether deterministic serving is cheap enough for routine eval gates.)
- **Execution & activation conditions:** Serialized MI210 GPU slot queued after active champion work; op-ak-hold unaffected (bounded manual probe, no autonomous loop).
- **Six-control rigor & measurement sufficiency:** Frozen manifest/commits pinned above; incumbent baseline is `C27-r9` (`273ee24c3`) / `C27-r7-cpu` (`080508230`) / `epyc-orchestrator@43feb9607fc2` / `epyc-inference-research@4bff7efb22e9`; complete denominator retained (invalids/timeouts counted). Question: does VLLM_BATCH_INVARIANT=1 achieve 0% A/A flips on gfx90a at <=15% tok/s tax across np=1/4/8? Pilot n=3 order permutations per np cell (~20 GPU-min); stop-on-answer once flip rate and tok/s delta are measured; stop-on-futility if ROCm 6.2 vLLM build lacks the flag.

```text
- [ ] **MI210-BATCH-INVARIANCE-PROBE-1** [inference] Run a bounded A/A determinism and throughput-tax probe of VLLM_BATCH_INVARIANT=1 on MI210 gfx90a (officially supported upstream per intake-3325) with Qwen3-30B-A3B / served MoE target at np=1, 4, and 8 vs default serving, benchmarking the deterministic A/A flip floor and batch-invariance tok/s overhead as a reference for GGML-DETERMINISTIC-KNOB.
      · done when: Paired MI210 JSON (with rocm-smi clocks/power-cap, request-order permutations, n>=3 repeats per np in {1,4,8}) records byte/token flip rate and tok/s overhead % for VLLM_BATCH_INVARIANT=1 vs default, with clear recommendation on whether deterministic eval mode is viable for KLD/ABBA gates.
      · gate: none
      · inputs: research/deep-dives/dec02-2026-morning-brief/sweep2c-spork-aospec-partool-kveviction-batchinv.md
```
- **Brief (`--brief-author intake`):** `--where epyc-root:handoffs/active/autokernel-loop.md, epyc-inference-research:scripts/benchmark/autokernel_aa_noise_floor.py` · `--approach` "Queue after active GPU champion runs; execute paired np={1,4,8} request-order-permuted A/A runs on MI210 with VLLM_BATCH_INVARIANT=0 vs 1 to quantify the exact gfx90a determinism tax and calibrate our GGML-DETERMINISTIC-KNOB target." · `--acceptance` "Paired MI210 JSON (with rocm-smi clocks/power-cap, request-order permutations, n>=3 repeats per np in {1,4,8}) records byte/token flip rate and tok/s overhead % for VLLM_BATCH_INVARIANT=1 vs default, with clear recommendation on whether deterministic eval mode is viable for KLD/ABBA gates."

### P12 — HARNESS-ULTRATERM-QUARANTINE-1 (`handoffs/active/harness-program.md` · `## Track: agentic-serving-harness-fixes`)

- **Project decision:** Prevent quarantined or unverified-license UltraTerminal rows from contaminating EPYC RLVR/distillation pipelines while keeping inference-only adapter evaluation unblocked.
- **Pinned implementation gap:** epyc-orchestrator@43feb9607fc2 src/autopilot_core/artifact_admission_prefilter.py, src/autopilot_core/learning_exclusions.py; intakes 3299, 3300, 3315, 3318 (1,431 IDs incl. 522 SWE-style + 9 tasksmith-*), 3319 (LICENSES.md). — Sweep 2B confirmed pi_adapted_tasks.txt contains 9 tasksmith-* IDs and 522 SWE-style IDs overlapping quarantine_only configs while harness-adapters README omits UltraTerminal/coding_baseline and LICENSES.md requires per-row SPDX verification; EPYC lacks a fail-closed guard.
- **Operational change & benefit direction:** Implement fail-closed quarantine/SPDX admission filter and file the 9-ID tasksmith-* & UltraTerminal card reconciliation receipt. (Eliminates legal and contamination risk before any RLVR/distillation use of UltraTerminal with zero GPU usage.)
- **Execution & activation conditions:** Non-inference Python guard + pytest + read-only metadata audit; zero GPU/model-serving impact.
- **Six-control rigor & measurement sufficiency:** Frozen manifest/commits pinned above; incumbent baseline is `C27-r9` (`273ee24c3`) / `C27-r7-cpu` (`080508230`) / `epyc-orchestrator@43feb9607fc2` / `epyc-inference-research@4bff7efb22e9`; complete denominator retained (invalids/timeouts counted). Deterministic compliance/reconciliation task: complete denominator over all 1,431 pi_adapted_tasks.txt IDs and 100% rejection on negative test fixtures.

```text
- [ ] **HARNESS-ULTRATERM-QUARANTINE-1** [non-inference] Add a fail-closed data-admission guard blocking UltraTerminal coding_baseline, quarantine_only, training_admissible=false, and missing source_license_spdx rows from any EPYC RLVR/distillation ingestion (per LICENSES.md intake-3319), fetch/reconcile the UltraTerminal dataset card anomaly against harness-adapters (intake-3315), and cross-check the 9 tasksmith-* IDs in pi_adapted_tasks.txt (intake-3318) against tasksmith_gap_v1..v4 quarantine_only rows (inference-only use of Apache-2.0 adapters stays permitted).
      · done when: Data-admission guard unit tests pass (rejecting planted quarantine_only, training_admissible=false, and missing-SPDX rows 100%), and an archived JSON audit reconciles the exact overlap of the 9 tasksmith-* IDs and >=522 SWE-style IDs against UltraTerminal's dataset card.
      · gate: none
      · inputs: research/deep-dives/dec02-2026-morning-brief/sweep1d-ultraterminal-inklingpi-fastanything-swan.md, research/deep-dives/dec02-2026-morning-brief/sweep2b-harness-quarantine-inkling-gguf-dspark-looped-eval.md
```
- **Brief (`--brief-author intake`):** `--where epyc-orchestrator:src/autopilot_core/artifact_admission_prefilter.py, epyc-orchestrator:src/autopilot_core/learning_exclusions.py` · `--approach` "Enforce fail-closed admission filtering on dataset provenance/license flags (coding_baseline, quarantine_only, training_admissible=false, empty source_license_spdx) and run a read-only cross-check of the 9 tasksmith-* IDs in pi_adapted_tasks.txt against tasksmith_gap_v1..v4 and UltraTerminal's card metadata." · `--acceptance` "Data-admission guard unit tests pass (rejecting planted quarantine_only, training_admissible=false, and missing-SPDX rows 100%), and an archived JSON audit reconciles the exact overlap of the 9 tasksmith-* IDs and >=522 SWE-style IDs against UltraTerminal's dataset card."

### P13 — AP-LEARNABILITY-EFFICIENCY-GATE-1 (`handoffs/active/autopilot-program.md` · `## Track: autopilot-program`)

- **Project decision:** Stop wasting AutoPilot optimization trials on unlearnable (0% or 100% pass) tasks transferred from other models and prevent efficiency-shaped rewards from trading away long-horizon accuracy.
- **Pinned implementation gap:** epyc-orchestrator@43feb9607fc2 src/autopilot_core/rlvr_tiers.py, src/autopilot_core/measurement_guards.py; intakes 3299 (UltraTerminal: 116/466 cross-model overlap) & 3300 (Inkling-2-Mini-pi-adapted: +12.7 pp at 1h vs -1.1/-2.2 pp at 256k). — AutoPilot task-tier selection does not yet enforce per-model Wilson mixed-outcome learnability bounds, and efficiency reward shaping lacks an explicit generous-budget non-regression guard.
- **Operational change & benefit direction:** Wire per-model Wilson learnability screening and guarded efficiency-reward specification into AutoPilot's offline modules with unit tests. (Improves AutoPilot sample efficiency once autopilot-loop-hold lifts while protecting generous-budget capability from over-compression.)
- **Execution & activation conditions:** Non-inference Python code + pytest only; autopilot-loop-hold strictly respected (zero live AutoPilot loop execution).
- **Six-control rigor & measurement sufficiency:** Frozen manifest/commits pinned above; incumbent baseline is `C27-r9` (`273ee24c3`) / `C27-r7-cpu` (`080508230`) / `epyc-orchestrator@43feb9607fc2` / `epyc-inference-research@4bff7efb22e9`; complete denominator retained (invalids/timeouts counted). Deterministic offline module + unit tests covering Wilson interval edge cases, cross-model isolation, and synthetic generous-budget regression rejection.

```text
- [ ] **AP-LEARNABILITY-EFFICIENCY-GATE-1** [non-inference] Implement per-trained-model learnability screening (requiring mixed pass/fail over >=4-8 attempts with Wilson interval per target model, rather than a shared cross-model task list — UltraTerminal showed only 116/466 tasks were mixed across both Qwen3.8 models) and record the efficiency-shaped reward candidate (0.1*clip(1-calls/30,0,1) + 0.2*min(1,tokens/65536) on solved rollouts) paired with a mandatory generous-budget non-regression guard (forbidding accuracy drops at >=256k/4h budgets) in AutoPilot's offline task-selection and reward-spec modules (no autonomous loop launched; respects autopilot-loop-hold).
      · done when: Unit tests in epyc-orchestrator verify per-model Wilson learnability filtering (separating Qwen3.8-27B vs sibling models), efficiency reward calculation, and fail-closed rejection of synthetic arms that gain at 1h while regressing >=1 pp at generous budget.
      · gate: none
      · inputs: research/deep-dives/dec02-2026-morning-brief/sweep1d-ultraterminal-inklingpi-fastanything-swan.md
```
- **Brief (`--brief-author intake`):** `--where epyc-orchestrator:src/autopilot_core/rlvr_tiers.py, epyc-orchestrator:src/autopilot_core/measurement_guards.py` · `--approach` "Add model-keyed Wilson mixed-outcome filtering to rlvr_tiers.py (so Qwen3.8-27B selects from its own qwen_* attempt records, not another model's) and encode the budget-efficiency reward + generous-budget non-regression guard in measurement_guards.py behind offline config (default-False)." · `--acceptance` "Unit tests in epyc-orchestrator verify per-model Wilson learnability filtering (separating Qwen3.8-27B vs sibling models), efficiency reward calculation, and fail-closed rejection of synthetic arms that gain at 1h while regressing >=1 pp at generous budget."

### P14 — INK2-NVFP4-PI-DSPARK-EVAL-1 (`handoffs/active/model-evaluation-queue.md` · `## Track: model-evaluation-queue`)

- **Project decision:** Decide (1) whether NVFP4 replaces Q8_0 for Inkling-2-Mini on MI210/Zen 5 (-10.2 GB footprint at equal KLD) and (2) whether the Apache-2.0 merged Q8_0 pi-adapter + intuit DSpark drafter deliver net wall-clock/tool-call wins under our harness without breaking DSpark acceptance.
- **Pinned implementation gap:** llama.cpp-experimental@273ee24c3 ggml/src/ggml-cuda/mmvq.cu:443,471,548 (GGML_TYPE_NVFP4 wired), ggml/src/ggml-cpu/arch/x86/quants.c:1113-1242 (ggml_vec_dot_nvfp4_q8_0 present); epyc-root@6218fc00b7f1 handoffs/active/model-evaluation-queue.md (INK2-MEAS-2 open); intakes 3300, 3316, 3317, 3330, 3331. — Neither ggml-org NVFP4 vs Q8_0 throughput on gfx90a/Zen5, nor merged Q8_0 vs F16 LoRA pi-adapter parity through llama.cpp, nor intuit DSpark acceptance with the pi-adapter active has been measured; naive 24-layer KV math undercounts the 48 looped layer evaluations.
- **Operational change & benefit direction:** Run dual-HW NVFP4 vs Q8_0 smoke + 48-layer KV verification, measure merged-Q8_0/LoRA + DSpark alpha on MI210, and execute bounded efficiency-under-budget A/B on qualified terminal tasks. (Could save 10.2 GiB HBM/RAM on MI210 and Zen 5 at equal 0.0029 KLD (expanding concurrent np/ctx headroom) and cut agent tool calls 22-39% at zero LoRA fusion tax via the pre-merged Q8_0 GGUF.)
- **Execution & activation conditions:** Serialized MI210 GPU slot (region-lock) + E22 preflight_membw.sh CPU slot; inference-only use of Apache-2.0 adapter (UltraTerminal training quarantine stays enforced by P12); production v10 untouched.
- **Six-control rigor & measurement sufficiency:** Frozen manifest/commits pinned above; incumbent baseline is `C27-r9` (`273ee24c3`) / `C27-r7-cpu` (`080508230`) / `epyc-orchestrator@43feb9607fc2` / `epyc-inference-research@4bff7efb22e9`; complete denominator retained (invalids/timeouts counted). Question: (a) does NVFP4 beat/match Q8_0 tok/s on MI210 or Zen 5 at -10.2 GB? (b) does merged Q8_0 pi-adapter preserve >=85% DSpark alpha and cut tool calls >=15% on qualified tasks? Pilot n=1 throughput/alpha smoke (~25 GPU-min) gates the terminal-task A/B (n=20-30 qualified tasks); stop-on-futility if NVFP4 falls back to slow scalar dequant or DSpark alpha drops >15%.

```text
- [ ] **INK2-NVFP4-PI-DSPARK-EVAL-1** [inference] Run a bounded dual-HW Inkling-2-Mini evaluation on C27-r9 (273ee24c3) / C27-r7-cpu (080508230): (1) verify NVFP4 (17.6 GB, 0.0029 KLD) vs Q8_0 (27.8 GB, 0.0030 KLD) from ggml-org/Inkling-2-Mini-GGUF on MI210 (mmvq.cu:443 vec_dot_nvfp4_q8_1) and Zen 5 E22 (arch/x86/quants.c:1113 ggml_vec_dot_nvfp4_q8_0), sizing -c 131072 / np for 48 looped layer evaluations with per-pass KV+conv cache; (2) smoke base Q8_0 vs merged Q8_0 pi-adapter (~28 GB, zero runtime LoRA penalty) vs Q8_0+F16-LoRA (27 MB, --jinja, reasoning_effort none), measure DSpark acceptance alpha (intuit/Inkling-2-Mini-dspark vs bundled drafter) with adapter active, and run a bounded efficiency-under-budget terminal-task A/B reporting pass@wall-clock-budget, timeouts, tool calls, output tokens, and tok/s.
      · done when: Paired MI210 + Zen 5 E22 JSON records (a) NVFP4 vs Q8_0 tok/s, VRAM/RAM footprint with 48-layer looped KV budget verified, and KLD parity; (b) base vs merged-Q8_0 vs F16-LoRA decode/prefill tok/s and DSpark alpha; and (c) bounded terminal-task pass@budget, timeout, tool-call, and token deltas (complete denominator; stop-on-futility if DSpark alpha drops >15% or merged Q8_0 fails to cut tool calls >=15% on both-solved tasks).
      · gate: none
      · inputs: research/deep-dives/dec02-2026-morning-brief/sweep1d-ultraterminal-inklingpi-fastanything-swan.md, research/deep-dives/dec02-2026-morning-brief/sweep2b-harness-quarantine-inkling-gguf-dspark-looped-eval.md, research/deep-dives/dec02-2026-morning-brief/sweep3b-coding-envs-inkling-ggufs.md
```
- **Brief (`--brief-author intake`):** `--where epyc-llama:ggml/src/ggml-cuda/mmvq.cu::443, epyc-llama:ggml/src/ggml-cpu/arch/x86/quants.c::1113, epyc-root:handoffs/active/model-evaluation-queue.md` · `--approach` "Check actual gfx90a and Zen 5 AVX-512 throughput of existing ggml NVFP4 kernels (17.6 GB vs 27.8 GB at equal KLD!) with explicit 48-layer per-pass looped KV sizing, then test the pre-merged Q8_0 pi-adapter (~28 GB, avoiding ~20% runtime --lora overhead) vs F16 LoRA and measure intuit vs bundled DSpark alpha before running the bounded efficiency-under-budget A/B (never assuming vLLM's +12.7 pp 1h gain transfers)." · `--acceptance` "Paired MI210 + Zen 5 E22 JSON records (a) NVFP4 vs Q8_0 tok/s, VRAM/RAM footprint with 48-layer looped KV budget verified, and KLD parity; (b) base vs merged-Q8_0 vs F16-LoRA decode/prefill tok/s and DSpark alpha; and (c) bounded terminal-task pass@budget, timeout, tool-call, and token deltas (complete denominator; stop-on-futility if DSpark alpha drops >15% or merged Q8_0 fails to cut tool calls >=15% on both-solved tasks)."

### P15 — ORCH-HOTPATH-PROFILE-GATE-1 (`handoffs/active/routing-program.md` · `## Track: routing-program`)

- **Project decision:** Establish whether any Python routing/classifier/trace hot path actually exceeds 10% of orchestrator request wall time before investing in any native C++/Rust replacement.
- **Pinned implementation gap:** epyc-orchestrator@43feb9607fc2 src/repl_environment/classifier_helpers.py, src/trace/ingest_projector.py; epyc-root@6218fc00b7f1 (TOK-BPE-TIME-1 already closed in C++ 1.64x); intake-3303 (EL4CTEO/fast-anything@c0b520e). — No empirical cProfile share exists for pure Python routing/classifier/trace paths post-TOK-BPE-TIME-1, and native-replacement verification lacks a standardized 1/5 holdout + kill-switch contract.
- **Operational change & benefit direction:** Execute profile-only cProfile microbenchmarks on cores 84-87 and codify the replay+holdout+kill-switch native-port gate. (Zero-risk, zero-GPU profiling check that prevents premature Rust rewrites while capturing fast-anything's sound verification discipline.)
- **Execution & activation conditions:** Non-inference CPU-only profiling under nice -n 19 taskset -c 84-87; zero GPU usage; untrusted agent Rust compilation explicitly prohibited.
- **Six-control rigor & measurement sufficiency:** Frozen manifest/commits pinned above; incumbent baseline is `C27-r9` (`273ee24c3`) / `C27-r7-cpu` (`080508230`) / `epyc-orchestrator@43feb9607fc2` / `epyc-inference-research@4bff7efb22e9`; complete denominator retained (invalids/timeouts counted). Question: does any Python routing/classifier/trace function consume >=10% of request wall time? Deterministic cProfile over n>=100 replayed requests; stop-on-futility immediately if max pure-Python function <10%.

```text
- [ ] **ORCH-HOTPATH-PROFILE-GATE-1** [non-inference] Run a profile-only cProfile scan (under nice -n 19 taskset -c 84-87; zero Rust codegen) across 2-3 pure Python routing, classifier, and trace-ingestion microbenchmarks in epyc-orchestrator/src/ (excluding TOK-BPE-TIME-1, already C++) to measure whether any Python function exceeds >=10% of request wall time, and codify fast-anything's replay+holdout verification pattern (1/5 k%5==4 holdout, edge-case parity, per-call latency win, env kill-switch, and mandatory sandboxed no-network build + human review forbidding untrusted agent-generated in-process Rust) as our native hot-path gate.
      · done when: cProfile JSON summary ranks top orchestrator Python hot spots with exact % of request wall time (GO for human-reviewed native port only if >=10% share, else stop-on-futility), and the reusable replay+holdout+kill-switch verification contract + unit test is checked into docs/ or tests/.
      · gate: none
      · inputs: research/deep-dives/dec02-2026-morning-brief/sweep1d-ultraterminal-inklingpi-fastanything-swan.md
```
- **Brief (`--brief-author intake`):** `--where epyc-orchestrator:src/repl_environment/classifier_helpers.py, epyc-orchestrator:src/trace/ingest_projector.py` · `--approach` "Measure real Python CPU share first via cProfile on pinned non-serving cores (84-87) without invoking fast-anything's untrusted LLM-to-Rust codegen pipeline; extract only its verified replay+holdout (backend.rs k%5==4, state.rs slower(), DISABLE_ENV) gate pattern." · `--acceptance` "cProfile JSON summary ranks top orchestrator Python hot spots with exact % of request wall time (GO for human-reviewed native port only if >=10% share, else stop-on-futility), and the reusable replay+holdout+kill-switch verification contract + unit test is checked into docs/ or tests/."

### P16 — HARNESS-TOOLWAIT-CONTAINMENT-STUDY-1 (`handoffs/active/harness-program.md` · `## Track: repl-turn-efficiency`)

- **Project decision:** Determine whether tool-wait latency in EPYC agent episodes is large enough (>=10% for probe-free containment, >=15% for SPORK/prefetch) to justify speculative tool execution on our shared MI210/EPYC stack (Swan only achieved 1.01-1.06x when tool share was 4-10%).
- **Pinned implementation gap:** epyc-orchestrator@43feb9607fc2 src/registry/tool_registry.py:108,563 (SideEffect.READ_ONLY + ToolRegistry.invoke), src/trace/store.py, src/trace/replay/driver.py; intakes 3305 (Swan 2612.00940), 3321 (SPORK 2607.03333), 3322 (AOSpec), 3323 (ParTool), 3326 (Speculative Actions 2510.04371). — We have zero measured tool-wait fraction or cross-turn READ_ONLY containment hit rate on our own REPL/MCP traces, and no idempotent read-only allowlist or MI210 bandwidth-tax spec governing speculative tool prefetch.
- **Operational change & benefit direction:** Compute offline tool-wait share, READ_ONLY containment hit rate, and read-only prefetch allowlist/cost spec from retained traces. (Zero-GPU Amdahl gate that prevents wasting weeks on speculative-tool plumbing if tool-wait share is <10%, or unlocks a lossless read-only containment win if >=10%/30%.)
- **Execution & activation conditions:** Non-inference offline trace analysis in epyc-orchestrator; zero GPU usage; runtime containment/SPORK prototypes remain gated in M5.
- **Six-control rigor & measurement sufficiency:** Frozen manifest/commits pinned above; incumbent baseline is `C27-r9` (`273ee24c3`) / `C27-r7-cpu` (`080508230`) / `epyc-orchestrator@43feb9607fc2` / `epyc-inference-research@4bff7efb22e9`; complete denominator retained (invalids/timeouts counted). Question: is episode tool-wait share >=10% (containment) or >=15% (SPORK) with READ_ONLY containment hit >=30%? Reuses all retained trace store episodes (complete denominator); stop-on-futility closes M5 if tool_share <10%.

```text
- [ ] **HARNESS-TOOLWAIT-CONTAINMENT-STUDY-1** [non-inference] Run an offline replay study over retained epyc-orchestrator and AutoPilot REPL/MCP tool traces (src/trace/store.py, src/registry/tool_registry.py::SideEffect.READ_ONLY) measuring (a) tool-wait share of episode wall time, (b) fraction of SideEffect.READ_ONLY calls satisfied by an earlier wider read without intervening mutation (cross-turn containment hit rate), and (c) top-3 idempotent prefetch hit rate and MI210 decode-bandwidth cost accounting, producing the read-only allowlist & experiment spec gating M5 (containment cache requires tool_share >=10% & hit_rate >=30%; SPORK prefix fork requires tool_share >=15%).
      · done when: Offline replay JSON (complete denominator across retained orchestrator/AutoPilot episodes) reports exact tool-wait share %, READ_ONLY containment hit rate %, and projected shared-MI210 decode cost, with explicit GO/NO-GO gate verdicts for M5 containment cache and SPORK/Speculative-Actions.
      · gate: none
      · inputs: research/deep-dives/dec02-2026-morning-brief/sweep1d-ultraterminal-inklingpi-fastanything-swan.md, research/deep-dives/dec02-2026-morning-brief/sweep2c-spork-aospec-partool-kveviction-batchinv.md, research/deep-dives/dec02-2026-morning-brief/sweep3a-specactions-pard-loom-workflows.md
```
- **Brief (`--brief-author intake`):** `--where epyc-orchestrator:src/trace/store.py, epyc-orchestrator:src/registry/tool_registry.py::SideEffect, epyc-orchestrator:src/trace/replay/driver.py` · `--approach` "Query retained orchestrator/AutoPilot trace logs offline using the existing SideEffect.READ_ONLY registry metadata to measure real Amdahl tool-wait share and read-only containment/prefetch hit rates before writing a single line of runtime tool-speculation code." · `--acceptance` "Offline replay JSON (complete denominator across retained orchestrator/AutoPilot episodes) reports exact tool-wait share %, READ_ONLY containment hit rate %, and projected shared-MI210 decode cost, with explicit GO/NO-GO gate verdicts for M5 containment cache and SPORK/Speculative-Actions."

### P17 — SPEC-PARD-ALPHA-CPU-CHECK-1 (`handoffs/active/speculative-decoding.md` · `## Track: speculative-decoding-mtp-refresh`)

- **Project decision:** Determine whether PARD's parallel-drafting checkpoints (trained on 8x MI250X) achieve competitive acceptance against our existing DFlash2 block drafter on Qwen3 workloads and whether ROCm 6.2 supports the vLLM plugin.
- **Pinned implementation gap:** epyc-root@6218fc00b7f1 handoffs/active/speculative-decoding.md, handoffs/active/kernel-champion-and-promotion.md:110 (DF2-BLOCK16, DFlash2 alpha=0.80 at X=7); intakes 3327 (PARD 2504.18583) & 3332 (AMD-AGI/PARD). — AMD-AGI/PARD publishes vLLM numbers on A100/H20 and a rocm6.3.2 Docker image only; we have zero alpha measurements on our Qwen3 targets and zero verification of ROCm 6.2 / gfx90a compatibility.
- **Operational change & benefit direction:** Measure PARD-Qwen3 draft acceptance offline on EPYC CPU and run a ROCm 6.2 compatibility check on parallel_draft_model. (Cheapest possible alpha-first gate to discover if MI250X-trained PARD drafts can unlock K>8 parallel speculation on EPYC/MI210 without blindly porting an incompatible vLLM plugin.)
- **Execution & activation conditions:** Bounded EPYC CPU offline alpha evaluation (under E22 preflight_membw.sh) + static/isolated ROCm 6.2 plugin build check; zero MI210 GPU queue use.
- **Six-control rigor & measurement sufficiency:** Frozen manifest/commits pinned above; incumbent baseline is `C27-r9` (`273ee24c3`) / `C27-r7-cpu` (`080508230`) / `epyc-orchestrator@43feb9607fc2` / `epyc-inference-research@4bff7efb22e9`; complete denominator retained (invalids/timeouts counted). Question: does PARD-Qwen3-0.6B/8B match or beat DFlash2 acceptance within 10% at K>=8 on our frozen Qwen3 prompt slice? Pilot n=32 prompts on CPU (~15 min); stop-on-futility immediately if mean accepted tokens < DFlash2 baseline or plugin requires ROCm >=6.3 APIs.

```text
- [ ] **SPEC-PARD-ALPHA-CPU-CHECK-1** [inference] Measure token acceptance (alpha) of AMD-AGI/PARD checkpoints (PARD-Qwen3-0.6B / PARD2-Qwen3-8B, intake-3332) against our Qwen3 targets offline on EPYC CPU (comparing directly against incumbent DFlash2 alpha ~0.80 / MTP at our np/ctx) before any GPU or llama.cpp port work, and check whether AMD-AGI/PARD's vLLM parallel_draft_model plugin builds cleanly on ROCm 6.2 / gfx90a (upstream only lists a rocm6.3.2 Docker image).
      · done when: Offline CPU acceptance JSON reports exact PARD alpha across K in {4,8,12,16} vs DFlash2/MTP baseline on frozen prompts (complete denominator) plus ROCm 6.2 build-check log, with clear GO (alpha competitive within 10% of DFlash2 at K>=8 and ROCm 6.2 feasible) or stop-on-futility verdict.
      · gate: none
      · inputs: research/deep-dives/dec02-2026-morning-brief/sweep3a-specactions-pard-loom-workflows.md, research/deep-dives/dec02-2026-morning-brief/sweep4a-amd-pard-loom-qwen-inkling-preview-pi.md
```
- **Brief (`--brief-author intake`):** `--where epyc-root:handoffs/active/speculative-decoding.md, epyc-llama:common/speculative.cpp` · `--approach` "Enforce our measure-alpha-first rule on EPYC CPU (zero MI210 queue contention for alpha scoring) using published AMD-AGI/PARD Qwen3 weights and statically/sandbox-check parallel_draft_model compatibility with ROCm 6.2 before considering any MI210 or llama.cpp port." · `--acceptance` "Offline CPU acceptance JSON reports exact PARD alpha across K in {4,8,12,16} vs DFlash2/MTP baseline on frozen prompts (complete denominator) plus ROCm 6.2 build-check log, with clear GO (alpha competitive within 10% of DFlash2 at K>=8 and ROCm 6.2 feasible) or stop-on-futility verdict."

## Dormant Monitors (`M1`–`M6`) & Knowledge-Only Closures (`K1`–`K3`)

- **M1 (`monitor` · `handoffs/active/rocm-kernel-authoring.md`):** Monitor: Loom MI210 LLM Serving (gfx90a) & llama.cpp kv_rows FA Rebase (PR #33427). *Trigger / Conditions:* Reopen Loom serving ONLY when hrx-loom-library publishes gfx90a LLM decode benchmarks or P2 confirms usable amdgpu/gfx90a driver AND GPU queue is empty for tiny-text smoke; reopen PR #33427 (386e414) ONLY on upstream kv_rows rebase. *Basis:* Closed as dormant monitor: immediate driver/witness probe is active in P2, while full Loom MI210 serving and kv_rows conversion lack upstream gfx90a artifacts / fork plumbing today.
- **M2 (`monitor` · `handoffs/active/numa-placement-and-contention.md`):** Monitor: Multi-MI210 PCIe P2P + RCCL BusBW under NPS4 & IOMMU. *Trigger / Conditions:* Fires automatically on physical installation of the 2nd MI210 GPU; blocked by absent hardware today. *Basis:* Closed as hardware-gated monitor: single-MI210 host has no P2P peer today; NVIDIA P2P kernel patches are non-portable to amdgpu, leaving only the multi-GPU measurement checklist.
- **M3 (`monitor` · `handoffs/active/speculative-decoding.md`):** Monitor: Looped-Qwen3.8-Flash-Next Runtime Serving Eval (T=1 vs T=2, Thinking-On Gated). *Trigger / Conditions:* Reopen runtime T=1 vs T=2 eval ONLY after P7 confirms significant paired LCB gain AND Flash-Next serving + llama.cpp loop-slot port land. *Basis:* Closed as dormant monitor: immediate zero-GPU evidence and design work is active in P7; runtime evaluation is blocked on Flash-Next serving and loop-slot implementation.
- **M4 (`monitor` · `handoffs/active/quantization-and-low-bit.md`):** Monitor: LAQuant W3G128 Code Release & QWER Branch-Sensitivity KV Allocation. *Trigger / Conditions:* Reopen LAQuant ONLY on public code release + P8 confirming viable gfx90a/Zen5 INT3 GEMV; reopen QWER KV allocation ONLY after upstream kvq results publish. *Basis:* Closed as dormant monitor: immediate transferable kernel feasibility and accuracy-gate work are in P8; remaining LAQuant/QWER follow-ons await upstream code/kvq publication.
- **M5 (`monitor` · `handoffs/active/harness-program.md`):** Monitor: Probe-Free READ_ONLY Containment Cache, SPORK Prefix Fork, Harness-Adapter RL Trend & Pi Tool Docs. *Trigger / Conditions:* Materialize probe-free READ_ONLY containment cache ONLY if P16 clears tool_share >=10% and containment_hit >=30%; materialize SPORK D1/D2 slot-copy prefix fork ONLY if P16 clears tool_share >=15%; read Pi coding-agent/docs ONLY if a Pi-vs-OpenCode harness comparison reopens. *Basis:* Closed as dormant monitor: offline measurement is active in P16, Inkling-2-Mini GGUF evaluation is active in P14, and remaining runtime/doc steps wait on explicit measured gates.
- **M6 (`monitor` · `handoffs/active/kv-cache-program.md`):** Monitor: Shared-Prefix-Exempt Agent KV Eviction & Suffix-KV Reuse Design Constraint. *Trigger / Conditions:* Reopen runtime eviction experiments ONLY on pure-attention KV-saturated serving lanes with prefix caching enabled. *Basis:* Closed as dormant design-constraint monitor: hybrid GDN PFXC-A4 constraint prevents immediate runtime experiments on Qwen3.6, while the accounting and preregistration rules are preserved durably.
- **K1 (`knowledge-only` · `handoffs/active/speculative-decoding.md`):** Knowledge-only: Speculative Loop (intake-3298) & Floodgates (intake-3144) Negative Close-Out + Quarantined Inline Threads (intake-3308, intake-3309). *Trigger / Conditions:* Reopen ONLY if a deep-loop (T>=8) open model appears without a stronger trained block drafter, or if public primary source code publishes for vulkan_tf. *Basis:* Closed as knowledge-only: both primary math (cost ratio 0.75 vs trained DFlash2) and unverified inline quarantine leave zero immediate operational step.
- **K2 (`knowledge-only` · `handoffs/active/quantization-and-low-bit.md`):** Knowledge-only: Tenet De-Refusal Layer Selection (22-29) & tenet-lab Install Rejection. *Trigger / Conditions:* No operational trigger; any future per-layer precision recipe must be derived from our own GGUF-RECIPE-REFTRACES KLD profiles. *Basis:* Closed as knowledge-only rejection: zero GGUF evidence supports Tenet's layer list, and the reusable --tensor-type override pattern is preserved in P9.
- **K3 (`knowledge-only` · `handoffs/active/harness-program.md`):** Knowledge-only: Byte-Identical Redirect Deduplication (agentic-coding-envs -> intake-3315) & earendil-works/pi Re-Encounter (intake-1360). *Trigger / Conditions:* Complete; no further action. *Basis:* Closed as knowledge-only deduplication record: already discharged during Stage 2.

## Complete recommendation mapping

| Ledger row | Source or review | Retained recommendation | Terminal plan mapping |
|---|---|---|---|
| S1A-1 | intake-3286 | Instrument AKX with evaluated-candidates/hour and lock-wait telemetry; treat eval rate as the primary scaling metric before adding parallel agents | P1 / AKX-EVALRATE-LINEAGE-1 |
| S1A-2 | intake-3286 | Make AKX archive lineage-explicit (parent links, one-direction child prompts, keep correct-but-slower stepping stones) and keep correctness oracles outside the model | P1 / AKX-EVALRATE-LINEAGE-1 |
| S1A-3 | intake-3285 | Spike: use hrx-system Loom gfx90a DPP/ds_swizzle + MFMA contracts as independent witness codegen for AKX-WAVE64-REDUCE-CODEGEN (compare ISA, not serve) | P2 / AKX-LOOM-GFX90A-WITNESS-1 |
| S1A-4 | intake-3288 | Optional ABBA: GCN-table nwarps 2->4 for non-Q8_0 M=1 types (Q4_K/Q6_K) on MI210, mirroring the Q8_0 tune | P3 / MMVQ-GCN-NWARPS-NONQ8-1 |
| S1A-5 | intake-3290 | Add mclk/sclk/power-cap (rocm-smi) fields to every MI210 bandwidth receipt | P4 / GPU-BW-ROCM-CLOCKS-RECEIPT-1 |
| S1A-6 | intake-3292 | On 2nd MI210 install: measure PCIe P2P + RCCL busbw under NPS4 with IOMMU config recorded before any TP split | M2 — hardware-gated monitor (reopen when second Instinct GPU is installed) |
| S1A-7 | intake-3287 | No action; revisit when upstream kv_rows FA plumbing is rebased into fork | M1 — dormant monitor (reopen on upstream kv_rows flash attention rebase) |
| S1B-1 | intake-3289 | Add savings-per-byte residency score (token-load-weighted saved time vs min(CPU exec, PCIe fetch+GPU exec), divided by expert bytes) and admission-free temporary GPU execution to the INF-77 moe-cache design; evaluate as an arm in C24-MOE-CACHE-CPUSHARE-SMOKE against current policy at equal HBM budget | P5 / MOE-CACHE-RANKSERVE-1 |
| S1B-2 | intake-3295 | Scope capturing DFlash2 verify/accept + sampling tail into the HIP graph (one graph per batch bucket, pinned-host bitmask/outputs) and coalescing per-step small H2D metadata copies into one pinned DMA in llama.cpp-experimental; measure host-gap per decode step first | P6 / DF2-HIPGRAPH-VERIFY-1 |
| S1B-3 | intake-3296/3297 | Gate LOOPED-FLASH-NEXT eval only after Flash-Next lane exists: paired T=1 vs T=2 on our coder/reasoning slice with thinking-on only; record tokens/answer and wall-clock/answer, not tok/s; Direct/no-think must force T=1 | M3 — dormant monitor (reopen after offline rescore and looped slot port land) |
| S1B-4 | intake-3297 | Write llama.cpp port-cost estimate for loop adapter: virtual layer ids for passes p>=1 in core [16..31] with own recurrent (GDN) cells and own KV (QSA) cells, per-(pass,layer) LoRA dispatch, HCWorkspaceEntry/HCCrossPassMixer ops, spec-decode rollback covering extra slots; reuse 27B LOOPED-QWEN38-K0-SMOKE implementation if it already did this | P7 / LOOPED-FLASH-RESCORE-AND-PORT-NOTE-1 |
| S1B-5 | intake-3298 | Do not open a native self-speculation lane for Looped-Qwen3.8; record that DFlash2 remains the drafter | K1 — knowledge only (native shallow self-speculation dominated by block drafter) |
| S1C-1 | intake-3301/3302 | Add a router/shared-expert precision A/B to GGUF-RECIPE-REFTRACES: Qwen3.6-35B-A3B IQ4_XS/Q4_K_M with ffn_gate_inp and shexp tensors forced to F16/Q8_0 via --tensor-type vs stock quantize, scored by P-KLD-1 against Q8_0 reference + QUANT-LOOPCHK-1. First confirm via gguf-dump what stock quantize already assigns those tensors. | P9 / QUANT-SHEXP-MTP-AB-1 |
| S1C-2 | intake-3302 | Do not adopt Tenet layer selection (22-29) or install tenet-lab; if a layer-sensitivity recipe is wanted, derive layers from per-layer KLD on our reference traces and reuse only the --tensor-type override pattern. | K2 — knowledge only (reject surgery layer list; keep tensor override pattern) |
| S1C-3 | intake-3304 | Add 'pin system prompt/tool docs from eviction; account memory with shared prefix counted once' as a design constraint note in any KV-compaction handoff row; do not schedule experiments (PFXC-A4: no cache-reuse on hybrid). | M6 — dormant design constraint (shared prefix exempt rule for future pure attention compaction) |
| S1C-4 | intake-3306 | Audit ABBA/KLD receipts: each states device, concurrency/slot count, and an A/A same-device floor with n; add a rule that MI210-vs-EPYC comparisons are not judged against a single-device floor; verify scorers do not use global RNG. | P10 / EV-GREEDY-NOISE-RECEIPT-1 |
| S1C-5 | intake-3307 | Add a note under QUANT-LOOPCHK-1 that loop/cut-off counters can miss wrong-answer damage at 3-bit (length +3.1%, accuracy -22.5 pts); require KLD plus a small reasoning-accuracy check for 3-bit arms. | P8 / QUANT-LOOPCHK-QWER-ACC-1 |
| S1D-1 | intake-3299/3300 | Block coding_baseline (quarantine_only, training_admissible=false) rows from any OUR RL/distillation set until the label meaning is resolved; fetch pi_adapted_tasks.txt and harness-adapters provenance to quantify overlap (>=522 of the 531 adapter-training tasks are SWE-smith Py/Go = coding_baseline). | P12 / HARNESS-ULTRATERM-QUARANTINE-1 |
| S1D-2 | intake-3299 | Adopt the per-trained-model learnability screen (mixed pass/fail over >=4-8 attempts, Wilson interval) for AutoPilot task selection; score against Qwen3.8-27B using the card source_record_json qwen_* fields rather than a shared list. | P13 / AP-LEARNABILITY-EFFICIENCY-GATE-1 |
| S1D-3 | intake-3300 | Queue an efficiency-under-budget A/B on MI210 Ink2-Mini: base vs merged-Q8_0 vs base+F16-LoRA through OUR harness, reporting pass@wall-clock-budget curve, timeouts, tool calls and tokens on both-solved tasks with n, decode tok/s with threads/np/ctx shape. Do not use the +12.7-pt number as expectation. | P14 / INK2-NVFP4-PI-DSPARK-EVAL-1 |
| S1D-4 | intake-3300 | Record the efficiency-shaped reward (0.1*clip(1-calls/30,0,1) + 0.2*min(1,tokens/65536) on solved rollouts) as a candidate AutoPilot reward-shaping pattern, with a guard that accuracy at generous budget must not regress (the card shows -1.1/-2.2 at 256k). | P13 / AP-LEARNABILITY-EFFICIENCY-GATE-1 |
| S1D-5 | intake-3303 | Adopt the fast-anything verification PATTERN (record, hold out 1/5, replay with edge cases, enable only if all match and faster per call, env kill switch) as the gate for any native hot-path replacement; do NOT run the tool with an agent on orchestrator code without sandboxed, no-network build and review. | P15 / ORCH-HOTPATH-PROFILE-GATE-1 |
| S1D-6 | intake-3303 | Run profile-only (fast-anything scan --explain / scan with cProfile) on 2-3 pure classifier/routing microbenchmarks under nice -n 19 taskset -c 84-87 to learn whether any orchestrator Python function exceeds ~10% of a request path; no port step. | P15 / ORCH-HOTPATH-PROFILE-GATE-1 |
| S1D-7 | intake-3305 | Offline replay study: from existing orchestrator/AutoPilot tool traces compute (a) tool-time share of episode wall time, (b) fraction of READ_ONLY calls whose result is contained in an earlier wider result (cross-turn pool+containment hit rate). Gate any runtime work on share >=10% and containment hit >=30%. | P16 / HARNESS-TOOLWAIT-CONTAINMENT-STUDY-1 |
| S1D-8 | intake-3305 | If S1D-7 passes, prototype only the probe-free subset (containment cache between context.py:_invoke_tool and ToolRegistry.invoke, admitting only side_effects==read_only, epoch-invalidated on any other effect) with byte-for-byte transcript lockstep vs serial on replayed traces. | M5 — dormant monitor (reopen containment cache only if offline trace study clears thresholds) |
| S2A-1 | intake-3311 | Record that Loom gfx90a is Focused-correctness / Baseline-performance; do not plan an MI210 Loom port until a per-model overview shows LLM decode numbers on gfx90a | M1 — dormant monitor (defer Loom serving port until gfx90a decode numbers publish) |
| S2A-2 | intake-3314 | Check whether a ROCm INT3 W3G128 GEMV exists or is cheap to port from the GPTQ kernel before any MI210 LAQuant-style W3 serving test | P8 / QUANT-LOOPCHK-QWER-ACC-1 |
| S2A-3 | intake-3314 | Watch for code release of LAQuant (currently blind_review) and re-evaluate | M4 — dormant monitor (watch for public code release beyond blind review) |
| S2A-4 | intake-3313 | Treat the +16.7pt branch-sensitivity KV allocation as a hypothesis for low-bit KV work; revisit only when the kvq run reports | M4 — dormant monitor (revisit branch sensitivity allocation after upstream kvq report) |
| S2A-5 | intake-3312 | Read arXiv 2611.19230 for archive-only memory design before the next AKX loop revision | P1 / AKX-EVALRATE-LINEAGE-1 |
| S2B-1 | intake-3315/3319 | Fetch UltraTerminal dataset card (not the harness-adapters card) to settle the coding_baseline quarantine_only anomaly | P12 / HARNESS-ULTRATERM-QUARANTINE-1 |
| S2B-2 | intake-3318 | Cross-check 9 tasksmith-* IDs in pi_adapted_tasks.txt against tasksmith_gap_v1..v4 quarantine_only rows | P12 / HARNESS-ULTRATERM-QUARANTINE-1 |
| S2B-3 | intake-3316 | Smoke-test F16 LoRA GGUF + Q8_0 base on MI210 via ROCm llama.cpp, then measure alpha for DSpark with adapter active | P14 / INK2-NVFP4-PI-DSPARK-EVAL-1 |
| S2B-4 | intake-3320 | Download 10 eval_flash_full JSONL (~44.7 MB) and inspect schema for paired T1/T2 re-scoring on EPYC | P7 / LOOPED-FLASH-RESCORE-AND-PORT-NOTE-1 |
| S2C-1 | intake-3325 | A/A determinism probe: VLLM_BATCH_INVARIANT=1 on MI210 vLLM with Qwen3-30B-A3B; measure tok/s tax at np=1/4/8 vs default | P11 / MI210-BATCH-INVARIANCE-PROBE-1 |
| S2C-2 | intake-3321 | Measure tool-wait fraction on orchestrator REPL/MCP traces before any speculative-tool work | P16 / HARNESS-TOOLWAIT-CONTAINMENT-STUDY-1 |
| S2C-3 | intake-3321 | Design note: llama.cpp slot-copy prefix fork + confidence-gated tool-name probe (SPORK D1/D2) for EPYC orchestrator | M5 — dormant monitor (reopen prefix fork probe only if offline tool wait exceeds threshold) |
| S2C-4 | intake-3324 | Adopt shared-prefix-exempt rule in any KV eviction experiment; copy PREREGISTRATION.md + same-GPU pairing pattern | M6 — dormant design constraint (shared prefix exempt accounting and preregistration pairing) |
| S3A-1 | intake-3326 | Add a read-only-tool allowlist and prefetch-speculation experiment spec for orchestrator MCP/REPL calls (top-3 branches, commit-on-match) | P16 / HARNESS-TOOLWAIT-CONTAINMENT-STUDY-1 |
| S3A-2 | intake-3327 | Measure PARD-adapted draft vs current dflash/MTP acceptance (alpha) on MI210 at our np/ctx before any adoption | P17 / SPEC-PARD-ALPHA-CPU-CHECK-1 |
| S3A-3 | intake-3329 | Check host glibc >= 2.39 and run loom-run --list_drivers in an isolated venv to learn whether gfx90a/amdgpu driver is usable | P2 / AKX-LOOM-GFX90A-WITNESS-1 |
| S3A-4 | intake-3328 | Optional smoke: loom-fetch + loom-serve tiny-text on amdgpu, only after GPU queue is empty | M1 — dormant monitor (hold tiny text smoke behind driver probe and empty queue) |
| S3B-1 | intake-3330/3331 | MI210 smoke: llama.cpp (ROCm build, gfx90a) load ggml-org Inkling-2-Mini Q8_0 (27.8 GB) + F16 LoRA with --jinja, reasoning_effort none, -c 131072; record decode/prefill tok/s and KV size with n/threads/ctx stated | P14 / INK2-NVFP4-PI-DSPARK-EVAL-1 |
| S3B-2 | intake-3330 | Run pi-adapter A/B through llama.cpp (Q8_0+LoRA vs Q8_0 alone) on a small terminal-task subset to check the GGUF reproduces vLLM-reported gains | P14 / INK2-NVFP4-PI-DSPARK-EVAL-1 |
| S3B-3 | intake-3331 | Check whether our llama.cpp/ik builds execute NVFP4 tensors on gfx90a (no native FP4) and on Zen5 AVX-512; compare NVFP4 vs Q8_0 speed at equal KLD (0.0029 vs 0.0030) | P14 / INK2-NVFP4-PI-DSPARK-EVAL-1 |
| S3B-4 | intake-3331 | Budget KV for looped architecture (48 layer evaluations, per-pass KV+conv cache) when sizing ctx/np on MI210 | P14 / INK2-NVFP4-PI-DSPARK-EVAL-1 |
| S3B-5 | intake-3315 | No new entry: agentic-coding-envs is byte-identical to intake-3315 (harness-adapters); skip duplicate mint | K3 — knowledge only (byte identical redirect duplicate prevented during sweep) |
| S4A-1 | intake-3332 | Measure PARD-Qwen3-0.6B / PARD2-Qwen3-8B acceptance (alpha) against our Qwen3 targets offline on CPU before any GPU or llama.cpp port work | P17 / SPEC-PARD-ALPHA-CPU-CHECK-1 |
| S4A-2 | intake-3332 | Check vLLM ROCm 6.2/gfx90a feasibility of parallel_draft_model before relying on it | P17 / SPEC-PARD-ALPHA-CPU-CHECK-1 |
| S4A-3 | intake-3333 | Record Loom as not applicable to gfx90a; keep only the roofline-% and +-3% tie-margin reporting convention as methodology reference | M1 — dormant monitor (no gfx90a artifacts; keep roofline and tie margin convention) |
| S4A-4 | intake-3334 | Track harness-specific RL adapters as evidence for tool-call-count reduction; do not adopt | M5 — dormant monitor (track harness adapter tool reduction without adopting training stack) |
| S4A-5 | intake-1360 | Read packages/coding-agent/docs for the exact built-in tool list if agent-harness comparison is needed | M5 — dormant monitor (defer reading harness tool docs past wave cap until comparison reopens) |

## Stage-3 filing payload

```json
{
  "format_version": 2,
  "entry_updates": [
    {
      "id": "intake-1360",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3 M5/K3: Wave 4 re-encounter via intake-3334 prevented duplicate minting; Pi built-in tool docs deferred past Wave Cap 4 until harness comparison reopens."
      ]
    },
    {
      "id": "intake-2116",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md",
        "handoffs/active/deepseek-v41-flash-evaluation.md",
        "handoffs/active/kv-cache-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3: extended by DeepInfer commit 7008148 (intake-3295); verify+sample HIP-graph capture and <=64 KiB H2D coalescing routed to P6 DF2-HIPGRAPH-VERIFY-1."
      ]
    },
    {
      "id": "intake-3041",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/context-and-token-economy.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3 M6: arXiv:2611.34147v1 unchanged at v1; cross-referenced with intake-3304 shared-prefix-exempt eviction constraint under PFXC-A4 hybrid memory limits."
      ]
    },
    {
      "id": "intake-3144",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3 K1: Floodgates 2611.33896v1 unchanged at v1; reinforced by Speculative Loop (intake-3298) negative close-out at shallow T=1/T=2 cost ratio 0.75 vs DFlash2."
      ]
    },
    {
      "id": "intake-3285",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/rocm-kernel-authoring.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3: P2 AKX-LOOM-GFX90A-WITNESS-1 probes Loom on verified glibc 2.39 host as gfx90a DPP/ds_swizzle + MFMA ISA witness; full MI210 serving monitored in M1."
      ]
    },
    {
      "id": "intake-3286",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3: P1 AKX-EVALRATE-LINEAGE-1 adds evaluated-candidates/hour, lock-wait telemetry, parent_id lineage, stepping stones, and external-oracle admission to qd_niche_archive.py."
      ]
    },
    {
      "id": "intake-3287",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3 M1: llama.cpp 386e414 (PR #33427 kv_rows f16 conversion) monitored until upstream kv_rows FA plumbing is rebased into llama.cpp-experimental (MI210 currently uses F16 KV)."
      ]
    },
    {
      "id": "intake-3288",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/rocm-kernel-authoring.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3: P3 MMVQ-GCN-NWARPS-NONQ8-1 applies per-arch/per-type M=1 nwarps tuning to untuned non-Q8_0 types (Q4_K, Q6_K, IQ4_XS) on MI210 gfx90a."
      ]
    },
    {
      "id": "intake-3289",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/deepseek-v41-flash-evaluation.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3: P5 MOE-CACHE-RANKSERVE-1 adds savings-per-byte residency, min(CPU, PCIe+GPU) miss-path choice, and admission-free temp GPU exec to offline MCT1 replay."
      ]
    },
    {
      "id": "intake-3290",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/rocm-kernel-authoring.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3: P4 GPU-BW-ROCM-CLOCKS-RECEIPT-1 adds read-only rocm-smi mclk/sclk/power-cap capture to every MI210 bandwidth receipt (zero overclocking)."
      ]
    },
    {
      "id": "intake-3291",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3 M2: tinygrad open-gpu-kernel-modules P2P lesson deferred until 2nd MI210 arrives (host currently single-GPU; NVIDIA driver code non-portable to amdgpu)."
      ]
    },
    {
      "id": "intake-3292",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3 M2: QuixiAI open-gpu-kernel-modules EPYC host-staging collapse evidence logged as multi-MI210 PCIe P2P + RCCL busbw checklist gated on 2nd GPU install."
      ]
    },
    {
      "id": "intake-3293",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3 M2: NVIDIA P2P kernel-module AI patch non-portable to MI210/amdgpu; multi-GPU PCIe/IOMMU checklist tracked in M2."
      ]
    },
    {
      "id": "intake-3294",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3 M2: rtx-p2p NVIDIA consumer P2P utility non-portable to MI210; multi-GPU PCIe P2P measurement checklist tracked in M2."
      ]
    },
    {
      "id": "intake-3295",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3: P6 DF2-HIPGRAPH-VERIFY-1 measures verify+sample host gap on MI210 and captures HIP graph + <=64 KiB pinned H2D coalescing if gap >=3%."
      ]
    },
    {
      "id": "intake-3296",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3: P7 LOOPED-FLASH-RESCORE-AND-PORT-NOTE-1 re-scores paired eval_flash_full traces offline; runtime T=1 vs T=2 thinking-gated eval tracked in M3."
      ]
    },
    {
      "id": "intake-3297",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3: P7 scopes llama.cpp virtual-layer (T-1)*12 GDN + (T-1)*4 QSA isolated slot allocation from Strata@aebf1cf; runtime eval tracked in M3."
      ]
    },
    {
      "id": "intake-3298",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3 K1: Speculative Loop (2612.00989v1) confirms shallow T=1/T=2 cost ratio 0.75 cannot beat trained DFlash2 (and EAGLE-1 beats native drafting at depth 8); no native self-speculation lane opened."
      ]
    },
    {
      "id": "intake-3299",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md",
        "handoffs/active/autopilot-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3: P12 HARNESS-ULTRATERM-QUARANTINE-1 blocks coding_baseline/quarantine_only rows fail-closed; P13 AP-LEARNABILITY-EFFICIENCY-GATE-1 adopts per-model Wilson learnability screening."
      ]
    },
    {
      "id": "intake-3300",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md",
        "handoffs/active/autopilot-program.md",
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3: P14 evaluates Inkling-2-Mini pi-adapter GGUFs & efficiency-under-budget on MI210; P13 adopts guarded efficiency reward; P12 enforces training-pool quarantine."
      ]
    },
    {
      "id": "intake-3301",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3: P9 QUANT-SHEXP-MTP-AB-1 tests shexp/nextn F16/Q8_0 overrides on Qwen3.6-35B-A3B inside GGUF-RECIPE-REFTRACES; FP8-only card evals & surgery layers 22-29 rejected in K2."
      ]
    },
    {
      "id": "intake-3302",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3: P8/P9 verify stock llama-quant.cpp:307 ffn_gate_inp protection and test shexp/nextn --tensor-type overrides; tenet-lab install and layers 22-29 rejected in K2."
      ]
    },
    {
      "id": "intake-3303",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/routing-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3: P15 ORCH-HOTPATH-PROFILE-GATE-1 runs profile-only cProfile scan on orchestrator Python routing/classifier paths and adopts fast-anything's 1/5 holdout+kill-switch gate (no untrusted agent Rust codegen)."
      ]
    },
    {
      "id": "intake-3304",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3 M6: shared-prefix-exempt KV eviction accounting rule recorded as durable design constraint; no hybrid Qwen3.6 runtime eviction experiment scheduled while PFXC-A4 holds."
      ]
    },
    {
      "id": "intake-3305",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3: P16 HARNESS-TOOLWAIT-CONTAINMENT-STUDY-1 measures offline tool-wait share and SideEffect.READ_ONLY containment hit rate before gating M5 runtime cache."
      ]
    },
    {
      "id": "intake-3306",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3: P10 EV-GREEDY-NOISE-RECEIPT-1 enforces device/concurrency/order/cache-state/A-A-floor receipts, cross-device MI210-vs-EPYC floor rule, and local RNG hygiene."
      ]
    },
    {
      "id": "intake-3307",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3: P8 QUANT-LOOPCHK-QWER-ACC-1 adds mandatory 3-bit reasoning-accuracy collapse FLAG to quant_loopchk.py so flat-length accuracy loss cannot pass."
      ]
    },
    {
      "id": "intake-3308",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3 K1: quarantined stage1-unverified inline X thread (vulkan_tf follow-ups, extends intake-3095); zero public code found, zero claims quoted in plan, Vulkan on Instinct out of scope."
      ]
    },
    {
      "id": "intake-3309",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3 K1: quarantined stage1-unverified inline third-party RTX 4090 relay; zero claims quoted in plan, superseded by primary Strata/eval_flash_full audit in P7."
      ]
    },
    {
      "id": "intake-3310",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/rocm-kernel-authoring.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3: P2 probes Loom library tooling on verified glibc 2.39 host for witness ISA; full serving deferred in M1."
      ]
    },
    {
      "id": "intake-3311",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/rocm-kernel-authoring.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3: Loom targets matrix confirms gfx90a Focused/Baseline and x86:znver5 profiles, bounding P2 to witness ISA and holding MI210 serving in M1."
      ]
    },
    {
      "id": "intake-3312",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3: CompoundingKernel-Explorer archive-only lineage patterns incorporated into P1 AKX-EVALRATE-LINEAGE-1 alongside primary paper intake-3286."
      ]
    },
    {
      "id": "intake-3313",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3 M4: skytinstone/QWER branch-sensitivity KV allocation hypothesis monitored until upstream kvq experiment reports; 3-bit accuracy gate already in P8."
      ]
    },
    {
      "id": "intake-3314",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3: P8 audits ROCm gfx90a & Zen 5 INT3 W3G128 GEMV feasibility; LAQuant blind_review code release monitored in M4."
      ]
    },
    {
      "id": "intake-3315",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3: P12 reconciles harness-adapters quarantine_only rows vs UltraTerminal coding_baseline; Wave 3 byte-identical redirect alias agentic-coding-envs logged in K3."
      ]
    },
    {
      "id": "intake-3316",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3: P14 evaluates pre-merged Q8_0 (~28 GB, zero LoRA penalty) vs F16 LoRA (27 MB) Inkling-2-Mini GGUFs and DSpark alpha on MI210."
      ]
    },
    {
      "id": "intake-3317",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3: P14 benchmarks intuit/Inkling-2-Mini-dspark vs bundled DSpark acceptance with pi-adapter active on MI210."
      ]
    },
    {
      "id": "intake-3318",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3: P12 audits the 9 tasksmith-* and 522 SWE-style IDs verified in pi_adapted_tasks.txt against quarantine_only configs."
      ]
    },
    {
      "id": "intake-3319",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3: P12 enforces per-row source_license_spdx admission check required by UltraTerminal LICENSES.md."
      ]
    },
    {
      "id": "intake-3320",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3: P7 downloads and re-scores the 10 paired eval_flash_full JSONLs (~44.7 MB) offline on EPYC CPU."
      ]
    },
    {
      "id": "intake-3321",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3: P16 measures EPYC REPL/MCP tool-wait fraction before gating SPORK training-free D1/D2 prefix fork in M5 (>=15% tool-wait threshold)."
      ]
    },
    {
      "id": "intake-3322",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3: AOSpec tool-fraction bounds folded into P16 offline Amdahl gate and M5 monitor."
      ]
    },
    {
      "id": "intake-3323",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3: ParTool/PASTE speculative tool-execution bounds folded into P16 offline trace study and M5 monitor."
      ]
    },
    {
      "id": "intake-3324",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3 M6: agent-kv-eviction PREREGISTRATION.md and same-GPU pairing conventions preserved as durable design constraint alongside intake-3304."
      ]
    },
    {
      "id": "intake-3325",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-loop.md",
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3: P11 MI210-BATCH-INVARIANCE-PROBE-1 measures VLLM_BATCH_INVARIANT=1 on officially supported gfx90a at np=1/4/8; P10 aligns ABBA/KLD receipt hygiene."
      ]
    },
    {
      "id": "intake-3326",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3: P16 defines the SideEffect.READ_ONLY allowlist and offline top-3 prefetch hit/bandwidth accounting gating M5."
      ]
    },
    {
      "id": "intake-3327",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3: P17 SPEC-PARD-ALPHA-CPU-CHECK-1 evaluates PARD parallel drafting via measure-alpha-first on EPYC CPU against DFlash2/MTP."
      ]
    },
    {
      "id": "intake-3328",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3 M1: loom-fetch/loom-serve tiny-text smoke held behind P2 driver probe and empty GPU queue."
      ]
    },
    {
      "id": "intake-3329",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/rocm-kernel-authoring.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3: P2 uses acquiring-loom glibc>=2.39 & Python 3.12+ contract (host verified glibc 2.39) for isolated loom-run --list_drivers check."
      ]
    },
    {
      "id": "intake-3330",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3: P14 verifies Inkling-2-Mini pi-lora-F16.gguf serving flags (--jinja, reasoning_effort none, -c 131072) vs merged Q8_0 on MI210."
      ]
    },
    {
      "id": "intake-3331",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md",
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3: P14 evaluates ggml-org NVFP4 (17.6 GB, 0.0029 KLD) vs Q8_0 (27.8 GB, 0.0030 KLD) on MI210 & Zen 5 with 48-layer looped KV budget; P7 cites per-pass KV confirmation."
      ]
    },
    {
      "id": "intake-3332",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3: P17 measures AMD-AGI/PARD Qwen3-0.6B/8B alpha offline on CPU and checks ROCm 6.2/gfx90a feasibility of parallel_draft_model."
      ]
    },
    {
      "id": "intake-3333",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3 M1: loom-fun/unsloth-Qwen3-0.6B-loom ships gfx1151/gfx1201 artifacts only; MI210 serving deferred while roofline-% and +-3% tie-margin reporting convention is retained."
      ]
    },
    {
      "id": "intake-3334",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 2 Stage-3 M5: Inkling-2-Mini-pi-adapted-preview tracked as harness-RL tool-call-reduction evidence (accuracy within CI; nightly vLLM + B300 training not adopted)."
      ]
    }
  ],
  "opportunity_reviews": {
    "P1": {
      "project_objective": "Prevent AKX scaling effort from chasing controller complexity when evaluation throughput and lock-wait are the actual bottleneck (CompoundingKernel 2611.19230v2 beat UCB on 35/38 problems via 2.4x more correct attempts and a 3.6x warm-restart eval-rate lift).",
      "implementation_ref": "epyc-root@6218fc00b7f1; epyc-inference-research@4bff7efb22e9 scripts/kernel_rnd/autokernel/qd_niche_archive.py (landed 506ed2fbc in AKX-QD-NICHE-ARCHIVE-1); intakes 3286 (2611.19230v2) & 3312 (CompoundingKernel-Explorer).",
      "gap": "qd_niche_archive.py scores niche elites and NonWinnerHoldout over C26/C27 logs, but lacks evaluated-candidates/hour & lock-wait telemetry, explicit parent_id lineage edges, one-direction child prompt specs, and stepping-stone retention for correct-but-slower intermediates.",
      "operational_change": "Add throughput/lock-wait telemetry, parent_id lineage schema, stepping-stone retention, and external-oracle admission checks to qd_niche_archive.py and replay over retained C26/C27 logs.",
      "benefit_direction": "Improves kernel-search productivity on both MI210 gfx90a and Zen 5 EPYC once op-ak-hold lifts by exposing real eval-rate bottlenecks and preserving multi-step optimization paths without sacrificing external correctness oracles.",
      "owner": "handoffs/active/autokernel-akx-program.md",
      "execution_conditions": "Non-inference Python tooling + unit tests + offline replay on retained C26/C27 logs; zero GPU/CPU benchmark usage; op-ak-hold respected (no autonomous search loop started).",
      "closure_basis": "Immediate bounded work retained as P1 (AKX-EVALRATE-LINEAGE-1); broader serving activation remains gated on acceptance criteria."
    },
    "P2": {
      "project_objective": "Determine whether ROCm/hrx-system provides a usable ROCm-6.2-independent ISA witness oracle for gfx90a wave64 reductions and x86:znver5 CPU profiles without committing to an unproven serving runtime.",
      "implementation_ref": "Host ldd verified Ubuntu GLIBC 2.39-0ubuntu8.9; epyc-root@6218fc00b7f1 handoffs/active/briefs/AKX-WAVE64-REDUCE-CODEGEN.md; ROCm/hrx-system@5fbb30ba (intakes 3285, 3310, 3311, 3329).",
      "gap": "AKX-WAVE64-REDUCE-CODEGEN currently relies on HIP/TileLang ROCm 6.2 toolchains and lacks an independent ROCm-6.2-free gfx90a DPP/ds_swizzle and x86:znver5 witness compiler check; host amdgpu libamdf driver discovery has not been tested.",
      "operational_change": "Run isolated-venv Loom driver discovery and emit reference gfx90a wave64 reduction / bf16 MFMA witness ISA for side-by-side comparison.",
      "benefit_direction": "Cheaper than building a full serving port (which M1 defers until gfx90a decode artifacts exist): settles libamdf/gfx90a usability and x86:znver5 availability in <15 CPU minutes while supplying a clean-room ISA witness.",
      "owner": "handoffs/active/rocm-kernel-authoring.md",
      "execution_conditions": "Isolated venv install + CPU-side driver/codegen probe under nice -n 19 taskset -c 84-87; zero GPU compute queue contention; no system-wide ROCm or driver changes.",
      "closure_basis": "Immediate bounded work retained as P2 (AKX-LOOM-GFX90A-WITNESS-1); broader serving activation remains gated on acceptance criteria."
    },
    "P3": {
      "project_objective": "Establish whether untuned non-Q8_0 M=1 MMVQ types on MI210 leave 2-5% HBM bandwidth on the table under the default GCN warp-count table.",
      "implementation_ref": "llama.cpp-experimental@273ee24c3 (C27-r9) ggml/src/ggml-cuda/mmvq.cu:488-530 (MMVQ_PARAMETERS_GCN); intake-3288 (llama.cpp 509468d / PR #25479).",
      "gap": "Our MI210 fork tuned Q8_0 M=1 to nwarps=4 (+4.6%), but Q4_K, Q6_K, and IQ4_XS retain default GCN table nwarps despite differing dequant register/VGPR footprints on CDNA2 wave64.",
      "operational_change": "Run paired ABBA nwarps=2 vs 4 microbenchmarks for Q4_K/Q6_K/IQ4_XS M=1 on MI210 and keep only per-type table entries clearing the spread gate.",
      "benefit_direction": "Directly accelerates M=1 decode on 4-bit/6-bit GGUFs (Qwen3.6-35B-A3B, Q38FN) on MI210 with zero KLD drift and zero Zen 5 regression.",
      "owner": "handoffs/active/rocm-kernel-authoring.md",
      "execution_conditions": "Experimental branch from C27-r9 (273ee24c3); serialized MI210 GPU compute slot via region-lock; production v10 (ffc1bac82) untouched.",
      "closure_basis": "Immediate bounded work retained as P3 (MMVQ-GCN-NWARPS-NONQ8-1); broader serving activation remains gated on acceptance criteria."
    },
    "P4": {
      "project_objective": "Eliminate silent HBM2e clock throttling or power-cap drift as a hidden confounder when judging whether MI210 kernels approach the 1.6 TB/s ceiling.",
      "implementation_ref": "epyc-inference-research@4bff7efb22e9 scripts/preflight_canonical.py:257 (CPU freq/tripwire gate exists, zero rocm-smi mclk/power-cap capture in GPU receipt helpers); intake-3290 (QuixiAI/nvdriver@db720ba).",
      "gap": "CPU receipts enforce preflight_membw.sh DDR5-5600 checks, but MI210 bandwidth receipts do not systematically record bracketing mclk/sclk/power-cap readings from rocm-smi.",
      "operational_change": "Wire read-only pre/post rocm-smi clock/power/temp capture and throttling warnings into GPU benchmark receipt builders.",
      "benefit_direction": "Prevents false negative/positive kernel promotions caused by thermal or power-cap clock dips on MI210 at near-zero runtime cost.",
      "owner": "handoffs/active/rocm-kernel-authoring.md",
      "execution_conditions": "Non-inference Python helper + pytest fixtures + read-only rocm-smi query; zero GPU compute usage; no kernel/driver overclocking.",
      "closure_basis": "Immediate bounded work retained as P4 (GPU-BW-ROCM-CLOCKS-RECEIPT-1); broader serving activation remains gated on acceptance criteria."
    },
    "P5": {
      "project_objective": "Determine whether savings-per-byte residency + dynamic miss-path selection + admission-free GPU execution unlocks hybrid MI210+EPYC gains where static --moe-cache-cpu-share 0.5 collapsed -86.6% (76.68 -> 10.30 t/s on Q38FN).",
      "implementation_ref": "epyc-root@6218fc00b7f1 handoffs/active/deepseek-v41-flash-evaluation.md:59,73; epyc-inference-research@4bff7efb22e9 scripts/benchmark/moe_cache_keep_eldr.py (506ed2fbc); llama.cpp-experimental@b04c41f30 src/llama-moe-cache.cpp; intake-3289 (2611.31869v1).",
      "gap": "llama-moe-cache.cpp uses hit-rate-only ClassLRU with unconditional admission and a static --moe-cache-cpu-share scalar (which dropped Q38FN -86.6% at 0.5); moe_cache_keep_eldr.py models KEEP warm-seeding and ELDR block counts but not token-load-weighted savings-per-byte or admission-free temp GPU execution.",
      "operational_change": "Implement and replay the RankServe residency/miss-path/temp-exec arm offline on retained MCT1 traces and write the INF-77 C++ integration spec (C++ port gated on replay >=+5% projected TPOT).",
      "benefit_direction": "Directly exploits EPYC's fast 539 GB/s Zen 5 DDR5-5600 CPU path alongside MI210 64 GiB HBM at zero KLD loss and zero live GPU contention.",
      "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "execution_conditions": "Non-inference offline trace replay + unit tests in epyc-inference-research; live C++ wiring into llama-moe-cache.cpp remains gated on C24-MOE-CACHE-CPUSHARE-SMOKE and >=+5% replay TPOT win.",
      "closure_basis": "Immediate bounded work retained as P5 (MOE-CACHE-RANKSERVE-1); broader serving activation remains gated on acceptance criteria."
    },
    "P6": {
      "project_objective": "Determine whether HIP-graph capturing the speculative verify+sample tail recovers material decode latency on MI210 beyond single-sync pipelining.",
      "implementation_ref": "llama.cpp-experimental@273ee24c3 common/speculative.cpp, ggml/src/ggml-cuda/ggml-cuda.cu; epyc-root@6218fc00b7f1 handoffs/active/briefs/DF2-SINGLE-SYNC-RING-1.md; intake-3295 (DeepInfer/commit/7008148) & updated intake-2116.",
      "gap": "DF2-SINGLE-SYNC-RING-1 collapses host syncs in speculative.cpp, but target sampling/bitmask verification and small H2D control-tensor uploads still execute outside HIP graph capture and uncoalesced.",
      "operational_change": "Measure host gap % on MI210; if >=3%, capture verify+sample tail into per-bucket HIP graphs with coalesced <=64 KiB pinned H2D transfers.",
      "benefit_direction": "Cuts speculative decode host-launch overhead on MI210 at 0% quality drift while avoiding wasted engineering via a hard <3% stop-on-futility gate.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Experimental branch from C27-r9; serialized MI210 GPU compute slot after DF2-SINGLE-SYNC-RING-1 (or profiling standalone); production v10 untouched.",
      "closure_basis": "Immediate bounded work retained as P6 (DF2-HIPGRAPH-VERIFY-1); broader serving activation remains gated on acceptance criteria."
    },
    "P7": {
      "project_objective": "Settle whether Looped-Qwen3.8-Flash-Next's reported LiveCodeBench gain (+8 pp / -34% tokens) is statistically real on paired items and quantify exact llama.cpp port engineering cost before opening any Flash-Next runtime build.",
      "implementation_ref": "epyc-root@6218fc00b7f1 handoffs/active/briefs/LOOPED-QWEN38-K0-SMOKE.md; llama.cpp-experimental@0db32c06e3e5 src/models/qwen35.cpp (no looped virtual-layer slot allocator present); Strata@aebf1cf (intakes 3296, 3297, 3320, 3331).",
      "gap": "Model card aggregate +0.96 pp (+29/-22) is noise-level while LiveCodeBench +8 pp/-34% tokens and Direct HumanEval -4.27 pp are not yet paired-CI audited; llama.cpp-experimental lacks a concrete port-cost estimate for per-pass GDN+QSA slot isolation.",
      "operational_change": "Re-score the 10 published paired JSONLs offline on CPU and author the llama.cpp virtual-slot loop-adapter port-cost design note.",
      "benefit_direction": "Zero-GPU evidence gate protecting S1/S2 compute from porting a noisy adapter while giving EPYC (where full Flash-Next fits in 1.13 TB RAM) a concrete blueprint if paired CIs confirm thinking-on token savings.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Non-inference CPU script + design note under nice -n 19 taskset -c 84-87; zero GPU usage; runtime serving eval stays dormant in M3.",
      "closure_basis": "Immediate bounded work retained as P7 (LOOPED-FLASH-RESCORE-AND-PORT-NOTE-1); broader serving activation remains gated on acceptance criteria."
    },
    "P8": {
      "project_objective": "Close the 3-bit silent wrong-answer blind spot in QUANT-LOOPCHK-1, establish exact stock tensor precisions before queueing P9, and bound LAQuant INT3 serving feasibility on both MI210 and Zen 5.",
      "implementation_ref": "epyc-inference-research@4bff7efb22e9 scripts/benchmark/quant_loopchk.py (SCHEMA_VERSION epyc.quant_loopchk.v1, flags >2x cut_off/looped); llama.cpp-experimental@273ee24c3 src/llama-quant.cpp:307 (ffn_gate_inp excluded, shexp/nextn unconfirmed on local GGUFs); intakes 3302, 3307, 3314.",
      "gap": "QUANT-LOOPCHK-1 records accuracy_when_terminated but its primary FLAG trigger targets >2x cut_off/looped counts, which misses 3-bit accuracy collapse at near-constant length; ROCm INT3 W3G128 GEMV port cost is unassessed; local shexp/nextn stock assignments are unverified via gguf-dump.",
      "operational_change": "Patch quant_loopchk.py with 3-bit accuracy-drop flagging, run read-only gguf-dump on Qwen3.6-35B-A3B, and file the INT3 W3G128 feasibility note.",
      "benefit_direction": "Free gate upgrade preventing broken 3-bit quants from promoting on MI210 or Zen 5, plus zero-GPU preconditions for P9 and M4.",
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "execution_conditions": "Non-inference Python/CLI audit + unit tests; zero GPU compute usage.",
      "closure_basis": "Immediate bounded work retained as P8 (QUANT-LOOPCHK-QWER-ACC-1); broader serving activation remains gated on acceptance criteria."
    },
    "P9": {
      "project_objective": "Settle with our own KLD whether protecting tiny shared-expert and MTP tensors via --tensor-type improves Qwen3.6-35B-A3B 4-bit quality (Tenet published zero GGUF-level evals; its card numbers were FP8 parent only).",
      "implementation_ref": "llama.cpp-experimental@273ee24c3 src/llama-quant.cpp:307; epyc-root@6218fc00b7f1 handoffs/active/quantization-and-low-bit.md:279 (GGUF-RECIPE-REFTRACES); intakes 3301 & 3302 (tenet-lab@90650c8).",
      "gap": "Stock llama-quant.cpp protects ffn_gate_inp.weight, but the KLD impact of protecting shexp and nextn/mtp tensors at F16/Q8_0 on Qwen3.6-35B-A3B IQ4_XS/Q4_K_M has never been measured on our held-out reference traces.",
      "operational_change": "Execute a low-cost --tensor-type A/B for shexp and nextn/mtp inside GGUF-RECIPE-REFTRACES (skipping automatically if P8 gguf-dump shows stock already preserves them at >=Q8_0).",
      "benefit_direction": "Potentially lowers 4-bit KLD on both MI210 and Zen 5 serving at negligible byte overhead (<1-2% model size) without adopting Tenet's ungrounded layer 22-29 surgery list.",
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "execution_conditions": "Gated on GGUF-RECIPE-REFTRACES and QUANT-LOOPCHK-QWER-ACC-1; bounded low-priority quantization + KLD evaluation slot.",
      "closure_basis": "Immediate bounded work retained as P9 (QUANT-SHEXP-MTP-AB-1); broader serving activation remains gated on acceptance criteria."
    },
    "P10": {
      "project_objective": "Prevent false rejections or false attributions in dual-hardware (MI210 vs EPYC Zen 5) and multi-slot (np>1) greedy evaluation gates.",
      "implementation_ref": "epyc-inference-research@4bff7efb22e9 scripts/benchmark/autokernel_aa_noise_floor.py, scripts/benchmark/answer_scoring.py; intakes 3306 (arXiv:2612.01085v1) & 3325 (vLLM batch invariance).",
      "gap": "Current ABBA/KLD receipts do not uniformly require request-order seed, concurrency/slot count, cache state, and same-device vs cross-device A/A floor separation, nor is local-RNG scorer hygiene mechanically audited.",
      "operational_change": "Add schema lint + cross-device floor rule + local-RNG audit tests to ABBA/KLD receipt and eval-scorer infrastructure.",
      "benefit_direction": "Tightens measurement rigor across every GPU, CPU, and cross-device benchmark with zero inference cost.",
      "owner": "handoffs/active/eval-tower-program.md",
      "execution_conditions": "Non-inference Python audit + pytest checks; zero GPU/CPU benchmark usage.",
      "closure_basis": "Immediate bounded work retained as P10 (EV-GREEDY-NOISE-RECEIPT-1); broader serving activation remains gated on acceptance criteria."
    },
    "P11": {
      "project_objective": "Establish the real gfx90a throughput cost of batch-invariant reductions at np=1/4/8 and whether vLLM's supported gfx90a deterministic mode can tighten our KLD/eval A/A floor.",
      "implementation_ref": "epyc-root@6218fc00b7f1 handoffs/active/autokernel-loop.md (GGML-DETERMINISTIC-KNOB open), handoffs/active/kv-cache-program.md (GPU-27B-SKINNY-SPLITK-DETERMINISM-1 open); intake-3325 (vLLM batch invariance officially lists gfx90a).",
      "gap": "While vLLM batch invariance officially supports gfx90a, we have zero measured MI210 numbers for its np=1/4/8 tok/s tax or A/A flip floor to compare against llama.cpp GGML-DETERMINISTIC-KNOB.",
      "operational_change": "Execute a bounded MI210 np=1/4/8 A/A probe comparing VLLM_BATCH_INVARIANT=1 vs default and log flip-rate and tok/s overhead.",
      "benefit_direction": "Provides a calibrated gfx90a batch-invariance ceiling and decides whether deterministic serving is cheap enough for routine eval gates.",
      "owner": "handoffs/active/autokernel-loop.md",
      "execution_conditions": "Serialized MI210 GPU slot queued after active champion work; op-ak-hold unaffected (bounded manual probe, no autonomous loop).",
      "closure_basis": "Immediate bounded work retained as P11 (MI210-BATCH-INVARIANCE-PROBE-1); broader serving activation remains gated on acceptance criteria."
    },
    "P12": {
      "project_objective": "Prevent quarantined or unverified-license UltraTerminal rows from contaminating EPYC RLVR/distillation pipelines while keeping inference-only adapter evaluation unblocked.",
      "implementation_ref": "epyc-orchestrator@43feb9607fc2 src/autopilot_core/artifact_admission_prefilter.py, src/autopilot_core/learning_exclusions.py; intakes 3299, 3300, 3315, 3318 (1,431 IDs incl. 522 SWE-style + 9 tasksmith-*), 3319 (LICENSES.md).",
      "gap": "Sweep 2B confirmed pi_adapted_tasks.txt contains 9 tasksmith-* IDs and 522 SWE-style IDs overlapping quarantine_only configs while harness-adapters README omits UltraTerminal/coding_baseline and LICENSES.md requires per-row SPDX verification; EPYC lacks a fail-closed guard.",
      "operational_change": "Implement fail-closed quarantine/SPDX admission filter and file the 9-ID tasksmith-* & UltraTerminal card reconciliation receipt.",
      "benefit_direction": "Eliminates legal and contamination risk before any RLVR/distillation use of UltraTerminal with zero GPU usage.",
      "owner": "handoffs/active/harness-program.md",
      "execution_conditions": "Non-inference Python guard + pytest + read-only metadata audit; zero GPU/model-serving impact.",
      "closure_basis": "Immediate bounded work retained as P12 (HARNESS-ULTRATERM-QUARANTINE-1); broader serving activation remains gated on acceptance criteria."
    },
    "P13": {
      "project_objective": "Stop wasting AutoPilot optimization trials on unlearnable (0% or 100% pass) tasks transferred from other models and prevent efficiency-shaped rewards from trading away long-horizon accuracy.",
      "implementation_ref": "epyc-orchestrator@43feb9607fc2 src/autopilot_core/rlvr_tiers.py, src/autopilot_core/measurement_guards.py; intakes 3299 (UltraTerminal: 116/466 cross-model overlap) & 3300 (Inkling-2-Mini-pi-adapted: +12.7 pp at 1h vs -1.1/-2.2 pp at 256k).",
      "gap": "AutoPilot task-tier selection does not yet enforce per-model Wilson mixed-outcome learnability bounds, and efficiency reward shaping lacks an explicit generous-budget non-regression guard.",
      "operational_change": "Wire per-model Wilson learnability screening and guarded efficiency-reward specification into AutoPilot's offline modules with unit tests.",
      "benefit_direction": "Improves AutoPilot sample efficiency once autopilot-loop-hold lifts while protecting generous-budget capability from over-compression.",
      "owner": "handoffs/active/autopilot-program.md",
      "execution_conditions": "Non-inference Python code + pytest only; autopilot-loop-hold strictly respected (zero live AutoPilot loop execution).",
      "closure_basis": "Immediate bounded work retained as P13 (AP-LEARNABILITY-EFFICIENCY-GATE-1); broader serving activation remains gated on acceptance criteria."
    },
    "P14": {
      "project_objective": "Decide (1) whether NVFP4 replaces Q8_0 for Inkling-2-Mini on MI210/Zen 5 (-10.2 GB footprint at equal KLD) and (2) whether the Apache-2.0 merged Q8_0 pi-adapter + intuit DSpark drafter deliver net wall-clock/tool-call wins under our harness without breaking DSpark acceptance.",
      "implementation_ref": "llama.cpp-experimental@273ee24c3 ggml/src/ggml-cuda/mmvq.cu:443,471,548 (GGML_TYPE_NVFP4 wired), ggml/src/ggml-cpu/arch/x86/quants.c:1113-1242 (ggml_vec_dot_nvfp4_q8_0 present); epyc-root@6218fc00b7f1 handoffs/active/model-evaluation-queue.md (INK2-MEAS-2 open); intakes 3300, 3316, 3317, 3330, 3331.",
      "gap": "Neither ggml-org NVFP4 vs Q8_0 throughput on gfx90a/Zen5, nor merged Q8_0 vs F16 LoRA pi-adapter parity through llama.cpp, nor intuit DSpark acceptance with the pi-adapter active has been measured; naive 24-layer KV math undercounts the 48 looped layer evaluations.",
      "operational_change": "Run dual-HW NVFP4 vs Q8_0 smoke + 48-layer KV verification, measure merged-Q8_0/LoRA + DSpark alpha on MI210, and execute bounded efficiency-under-budget A/B on qualified terminal tasks.",
      "benefit_direction": "Could save 10.2 GiB HBM/RAM on MI210 and Zen 5 at equal 0.0029 KLD (expanding concurrent np/ctx headroom) and cut agent tool calls 22-39% at zero LoRA fusion tax via the pre-merged Q8_0 GGUF.",
      "owner": "handoffs/active/model-evaluation-queue.md",
      "execution_conditions": "Serialized MI210 GPU slot (region-lock) + E22 preflight_membw.sh CPU slot; inference-only use of Apache-2.0 adapter (UltraTerminal training quarantine stays enforced by P12); production v10 untouched.",
      "closure_basis": "Immediate bounded work retained as P14 (INK2-NVFP4-PI-DSPARK-EVAL-1); broader serving activation remains gated on acceptance criteria."
    },
    "P15": {
      "project_objective": "Establish whether any Python routing/classifier/trace hot path actually exceeds 10% of orchestrator request wall time before investing in any native C++/Rust replacement.",
      "implementation_ref": "epyc-orchestrator@43feb9607fc2 src/repl_environment/classifier_helpers.py, src/trace/ingest_projector.py; epyc-root@6218fc00b7f1 (TOK-BPE-TIME-1 already closed in C++ 1.64x); intake-3303 (EL4CTEO/fast-anything@c0b520e).",
      "gap": "No empirical cProfile share exists for pure Python routing/classifier/trace paths post-TOK-BPE-TIME-1, and native-replacement verification lacks a standardized 1/5 holdout + kill-switch contract.",
      "operational_change": "Execute profile-only cProfile microbenchmarks on cores 84-87 and codify the replay+holdout+kill-switch native-port gate.",
      "benefit_direction": "Zero-risk, zero-GPU profiling check that prevents premature Rust rewrites while capturing fast-anything's sound verification discipline.",
      "owner": "handoffs/active/routing-program.md",
      "execution_conditions": "Non-inference CPU-only profiling under nice -n 19 taskset -c 84-87; zero GPU usage; untrusted agent Rust compilation explicitly prohibited.",
      "closure_basis": "Immediate bounded work retained as P15 (ORCH-HOTPATH-PROFILE-GATE-1); broader serving activation remains gated on acceptance criteria."
    },
    "P16": {
      "project_objective": "Determine whether tool-wait latency in EPYC agent episodes is large enough (>=10% for probe-free containment, >=15% for SPORK/prefetch) to justify speculative tool execution on our shared MI210/EPYC stack (Swan only achieved 1.01-1.06x when tool share was 4-10%).",
      "implementation_ref": "epyc-orchestrator@43feb9607fc2 src/registry/tool_registry.py:108,563 (SideEffect.READ_ONLY + ToolRegistry.invoke), src/trace/store.py, src/trace/replay/driver.py; intakes 3305 (Swan 2612.00940), 3321 (SPORK 2607.03333), 3322 (AOSpec), 3323 (ParTool), 3326 (Speculative Actions 2510.04371).",
      "gap": "We have zero measured tool-wait fraction or cross-turn READ_ONLY containment hit rate on our own REPL/MCP traces, and no idempotent read-only allowlist or MI210 bandwidth-tax spec governing speculative tool prefetch.",
      "operational_change": "Compute offline tool-wait share, READ_ONLY containment hit rate, and read-only prefetch allowlist/cost spec from retained traces.",
      "benefit_direction": "Zero-GPU Amdahl gate that prevents wasting weeks on speculative-tool plumbing if tool-wait share is <10%, or unlocks a lossless read-only containment win if >=10%/30%.",
      "owner": "handoffs/active/harness-program.md",
      "execution_conditions": "Non-inference offline trace analysis in epyc-orchestrator; zero GPU usage; runtime containment/SPORK prototypes remain gated in M5.",
      "closure_basis": "Immediate bounded work retained as P16 (HARNESS-TOOLWAIT-CONTAINMENT-STUDY-1); broader serving activation remains gated on acceptance criteria."
    },
    "P17": {
      "project_objective": "Determine whether PARD's parallel-drafting checkpoints (trained on 8x MI250X) achieve competitive acceptance against our existing DFlash2 block drafter on Qwen3 workloads and whether ROCm 6.2 supports the vLLM plugin.",
      "implementation_ref": "epyc-root@6218fc00b7f1 handoffs/active/speculative-decoding.md, handoffs/active/kernel-champion-and-promotion.md:110 (DF2-BLOCK16, DFlash2 alpha=0.80 at X=7); intakes 3327 (PARD 2504.18583) & 3332 (AMD-AGI/PARD).",
      "gap": "AMD-AGI/PARD publishes vLLM numbers on A100/H20 and a rocm6.3.2 Docker image only; we have zero alpha measurements on our Qwen3 targets and zero verification of ROCm 6.2 / gfx90a compatibility.",
      "operational_change": "Measure PARD-Qwen3 draft acceptance offline on EPYC CPU and run a ROCm 6.2 compatibility check on parallel_draft_model.",
      "benefit_direction": "Cheapest possible alpha-first gate to discover if MI250X-trained PARD drafts can unlock K>8 parallel speculation on EPYC/MI210 without blindly porting an incompatible vLLM plugin.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Bounded EPYC CPU offline alpha evaluation (under E22 preflight_membw.sh) + static/isolated ROCm 6.2 plugin build check; zero MI210 GPU queue use.",
      "closure_basis": "Immediate bounded work retained as P17 (SPEC-PARD-ALPHA-CPU-CHECK-1); broader serving activation remains gated on acceptance criteria."
    },
    "M1": {
      "project_objective": "Track ROCm-independent Loom serving artifacts for gfx90a and upstream llama.cpp kv_rows FA conversion optimization without premature porting.",
      "implementation_ref": "ROCm/hrx-system@5fbb30ba, loom/targets/ (gfx90a Focused/Baseline), loom-fun/unsloth-Qwen3-0.6B-loom (gfx1151/gfx1201 only); llama.cpp-experimental@0db32c06e3e5 (lacks kv_rows in ggml-cuda); intakes 3285, 3287, 3311, 3328, 3333.",
      "gap": "hrx-loom-library publishes zero gfx90a LLM serving artifacts (only RDNA3.5/4), and our llama.cpp fork does not yet carry upstream kv_rows FA plumbing (and MI210 serves F16 KV).",
      "operational_change": "Dormant monitor prose only (zero active checkbox); immediate driver/ISA witness work is already captured separately in P2 (AKX-LOOM-GFX90A-WITNESS-1); retain Loom's roofline-% and +-3% tie-margin reporting convention.",
      "benefit_direction": "Avoids wasted serving-port churn while keeping clear reopen triggers for gfx90a Loom LLM decode benchmarks and future kv_rows rebase.",
      "owner": "handoffs/active/rocm-kernel-authoring.md",
      "execution_conditions": "Reopen Loom serving ONLY when hrx-loom-library publishes gfx90a LLM decode benchmarks or P2 confirms usable amdgpu/gfx90a driver AND GPU queue is empty for tiny-text smoke; reopen PR #33427 (386e414) ONLY on upstream kv_rows rebase.",
      "closure_basis": "Closed as dormant monitor: immediate driver/witness probe is active in P2, while full Loom MI210 serving and kv_rows conversion lack upstream gfx90a artifacts / fork plumbing today."
    },
    "M2": {
      "project_objective": "Prevent single-digit GB/s PCIe host-staging collapse when scaling to dual-MI210 tensor parallelism on the EPYC 9655 NPS4 host.",
      "implementation_ref": "Host currently has 1x AMD Instinct MI210 (PCIe Gen4 ~24 GB/s) on EPYC 9655 NPS4; intakes 3291, 3292, 3293, 3294 (NVIDIA P2P unlock repos).",
      "gap": "No second MI210 GPU is physically installed today, so inter-GPU PCIe P2P and RCCL busbw cannot be measured.",
      "operational_change": "Dormant hardware-gated monitor prose only (zero active checkbox); record IOMMU/ACS + NPS4 + RCCL busbw measurement checklist prior to any future TP split.",
      "benefit_direction": "Protects future dual-MI210 TP throughput from silent PCIe host-staging collapse.",
      "owner": "handoffs/active/numa-placement-and-contention.md",
      "execution_conditions": "Fires automatically on physical installation of the 2nd MI210 GPU; blocked by absent hardware today.",
      "closure_basis": "Closed as hardware-gated monitor: single-MI210 host has no P2P peer today; NVIDIA P2P kernel patches are non-portable to amdgpu, leaving only the multi-GPU measurement checklist."
    },
    "M3": {
      "project_objective": "Evaluate whether Looped-Qwen3.8-Flash-Next improves coder/reasoning accuracy and tokens/answer on EPYC/MI210 once serving prerequisites exist.",
      "implementation_ref": "llama.cpp-experimental@0db32c06e3e5 (lacks looped virtual-layer GDN/QSA state allocator); alesha-pro/Looped-Qwen3.8-Flash-Next & Strata@aebf1cf (intakes 3296, 3297).",
      "gap": "Neither Flash-Next looped serving nor llama.cpp virtual-layer GDN/QSA isolation exists yet, and model card aggregate +0.96 pp (+29/-22) requires paired-CI verification first.",
      "operational_change": "Dormant monitor prose only (zero active checkbox); immediate offline re-scoring of all 10 paired JSONLs and port-cost design note live in P7 (LOOPED-FLASH-RESCORE-AND-PORT-NOTE-1).",
      "benefit_direction": "Guards GPU/CPU build slots until paired JSONL CIs confirm the LiveCodeBench +8 pp / -34% token win and enforces Direct/no-think T=1 gating (preventing -4.27 pp HumanEval loss).",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Reopen runtime T=1 vs T=2 eval ONLY after P7 confirms significant paired LCB gain AND Flash-Next serving + llama.cpp loop-slot port land.",
      "closure_basis": "Closed as dormant monitor: immediate zero-GPU evidence and design work is active in P7; runtime evaluation is blocked on Flash-Next serving and loop-slot implementation."
    },
    "M4": {
      "project_objective": "Track high-accuracy 3-bit weight quantization (LAQuant +15.11 pp AIME25 over ParoQuant) and branch-sensitivity KV allocation once reproducible artifacts publish.",
      "implementation_ref": "LAQuant arXiv:2605.08755 (code blind_review, CC BY-NC-ND, intake-3314); skytinstone/QWER (main kvq experiment unrun, intake-3313).",
      "gap": "LAQuant's code is unreleased (blind_review) with CC BY-NC-ND constraints, and QWER's +16.7 pt branch-sensitivity KV allocation is exploratory on a single 4B model with its main kvq experiment still unrun.",
      "operational_change": "Dormant monitor prose only (zero active checkbox); immediate ROCm/Zen5 INT3 W3G128 GEMV feasibility and QWER accuracy-gate work are already active in P8 (QUANT-LOOPCHK-QWER-ACC-1).",
      "benefit_direction": "Prevents chasing irreproducible blind-review recipes while keeping our INT3 GEMV readiness and 3-bit accuracy gate in place.",
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "execution_conditions": "Reopen LAQuant ONLY on public code release + P8 confirming viable gfx90a/Zen5 INT3 GEMV; reopen QWER KV allocation ONLY after upstream kvq results publish.",
      "closure_basis": "Closed as dormant monitor: immediate transferable kernel feasibility and accuracy-gate work are in P8; remaining LAQuant/QWER follow-ons await upstream code/kvq publication."
    },
    "M5": {
      "project_objective": "Gate runtime speculative-tool execution on measured EPYC tool-wait share and track harness-specific RL adapter efficiency & Pi tool surface without premature wiring.",
      "implementation_ref": "epyc-orchestrator@43feb9607fc2 src/repl_environment/context.py, src/registry/tool_registry.py; intakes 3305 (Swan), 3321 (SPORK), 3322 (AOSpec), 3323 (ParTool), 3326 (Speculative Actions), 3334 (Inkling preview), 1360 (earendil-works/pi).",
      "gap": "Actual EPYC orchestrator tool-wait share and READ_ONLY containment hit rate are unmeasured (Swan only gained 1.01-1.06x at 4-10% tool share); Inkling preview accuracy CI crosses zero; Pi packages/coding-agent/docs deferred at Wave Cap 4.",
      "operational_change": "Dormant monitor prose only (zero active checkbox); immediate offline trace measurement and allowlist spec live in P16 (HARNESS-TOOLWAIT-CONTAINMENT-STUDY-1).",
      "benefit_direction": "Prevents adding speculative-execution complexity when tool latency is sub-10%, while preserving clear quantitative thresholds to materialize probe-free containment or SPORK prefix fork.",
      "owner": "handoffs/active/harness-program.md",
      "execution_conditions": "Materialize probe-free READ_ONLY containment cache ONLY if P16 clears tool_share >=10% and containment_hit >=30%; materialize SPORK D1/D2 slot-copy prefix fork ONLY if P16 clears tool_share >=15%; read Pi coding-agent/docs ONLY if a Pi-vs-OpenCode harness comparison reopens.",
      "closure_basis": "Closed as dormant monitor: offline measurement is active in P16, Inkling-2-Mini GGUF evaluation is active in P14, and remaining runtime/doc steps wait on explicit measured gates."
    },
    "M6": {
      "project_objective": "Preserve the verified shared-prefix-exempt memory-accounting rule and preregistration/same-GPU pairing discipline for any future pure-attention KV-compaction experiment.",
      "implementation_ref": "epyc-root@6218fc00b7f1 handoffs/active/kv-cache-program.md (PFXC-A4 disables llama.cpp cache-reuse on hybrid Qwen3.6 recurrent memory); intakes 3304 (2612.00909v1), 3324 (agent-kv-eviction), 3041 (2611.34147v1 unchanged).",
      "gap": "Hybrid Qwen3.6 recurrent GDN state cannot use naive prefix-shift eviction/cache-reuse (PFXC-A4), and arXiv:2612.00909v1's free-pinning claim holds ONLY under shared-prefix caching (without it, pinning drops -45% concurrent sessions).",
      "operational_change": "Record durable design constraint ('pin system prompt/tool docs from eviction; count shared prefix once across sessions; copy PREREGISTRATION.md + same-GPU pairing') with zero active runtime experiment.",
      "benefit_direction": "Prevents broken KV-eviction accounting and un-preregistered evaluations whenever pure-attention models (e.g., Gemma-4 / DS41 MLA) enter KV compaction.",
      "owner": "handoffs/active/kv-cache-program.md",
      "execution_conditions": "Reopen runtime eviction experiments ONLY on pure-attention KV-saturated serving lanes with prefix caching enabled.",
      "closure_basis": "Closed as dormant design-constraint monitor: hybrid GDN PFXC-A4 constraint prevents immediate runtime experiments on Qwen3.6, while the accounting and preregistration rules are preserved durably."
    },
    "K1": {
      "project_objective": "Record conclusive negative evidence against native shallow-depth self-speculation for T=2 looped models and maintain External Content Quarantine on unverified inline X threads.",
      "implementation_ref": "Speculative Loop arXiv:2612.00989v1 (intake-3298), Floodgates arXiv:2611.33896v1 unchanged (intake-3144); quarantined stage1-unverified inline threads intake-3308 (extends intake-3095, zero public code) & intake-3309 (unnamed relay).",
      "gap": "At T=2 looped depth (48/64 layers), shallow-depth draft/target cost ratio is 0.75 — far too expensive to beat trained DFlash2 (and Speculative Loop itself shows EAGLE-1 beats native drafting even at depth 8 on Huginn). Inline sources 3308/3309 lack primary code/verification and cannot ground plans.",
      "operational_change": "Knowledge-only record (zero active checkbox): keep DFlash2/DSpark as the sole drafter family for looped Qwen3.8; keep Vulkan on Instinct out of scope; exclude unverified inline claims from operational plans.",
      "benefit_direction": "Prevents dead-end native self-speculation engineering and enforces the unverified-source quarantine contract.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Reopen ONLY if a deep-loop (T>=8) open model appears without a stronger trained block drafter, or if public primary source code publishes for vulkan_tf.",
      "closure_basis": "Closed as knowledge-only: both primary math (cost ratio 0.75 vs trained DFlash2) and unverified inline quarantine leave zero immediate operational step."
    },
    "K2": {
      "project_objective": "Prevent importing arbitrary de-refusal surgery layer lists or weak random-token fake-quant proxies into EPYC quantization recipes.",
      "implementation_ref": "tenet-lab@90650c8 (intake-3302) & Tenet-Qwen3.6-35B-A3B-GGUF (intake-3301): layers 22-29 come from de-refusal SCR surgery, in-repo KL proxy uses 4 random-token prompts x 32 tokens, and card evals are FP8 parent only.",
      "gap": "Installing tenet-lab or hardcoding layers 22-29 has zero GGUF-level evidence on our workloads and contradicts our held-out P-KLD-1 discipline.",
      "operational_change": "Knowledge-only rejection (zero active checkbox); the only transferable pattern (--tensor-type precision override for shexp/nextn) is already routed to P9 (QUANT-SHEXP-MTP-AB-1).",
      "benefit_direction": "Keeps INF-80 quantization recipes grounded in measured per-layer KLD on EPYC reference traces.",
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "execution_conditions": "No operational trigger; any future per-layer precision recipe must be derived from our own GGUF-RECIPE-REFTRACES KLD profiles.",
      "closure_basis": "Closed as knowledge-only rejection: zero GGUF evidence supports Tenet's layer list, and the reusable --tensor-type override pattern is preserved in P9."
    },
    "K3": {
      "project_objective": "Record clean Wave 3/4 deduplication preventing duplicate index entries per SKILL.md §2b.",
      "implementation_ref": "Wave 3 fetch manifest (agentic-coding-envs raw_sha256 eafa96a9...cc0d identical to intake-3315 harness-adapters); Wave 4 dedup catch (earendil-works/pi == existing intake-1360).",
      "gap": "None — duplicate minting was prevented cleanly in Stage 2 before Stage 3.",
      "operational_change": "Knowledge-only audit record (zero active checkbox); substantive harness quarantine work from intake-3315 is active in P12.",
      "benefit_direction": "Preserves intake_index.yaml locator uniqueness and audit traceability.",
      "owner": "handoffs/active/harness-program.md",
      "execution_conditions": "Complete; no further action.",
      "closure_basis": "Closed as knowledge-only deduplication record: already discharged during Stage 2."
    }
  },
  "opportunity_scan": [
    {
      "scan_id": "S1",
      "source_ref": "intake-3286 (2611.19230v2 §3-4, warm-restart 3.6x eval rate & 2.4x attempts) + intake-3312",
      "implementation_ref": "epyc-inference-research@4bff7efb22e9 scripts/kernel_rnd/autokernel/qd_niche_archive.py (506ed2fbc)",
      "mechanism": "Lineage-explicit archive + one-direction child prompts + stepping-stone retention + evaluation-rate bottleneck tracking with external correctness oracles",
      "consumer": "AutoKernel/AKX qualification archive (INF-06/INF-82)",
      "application": "Add evaluated-candidates/hour & lock-wait telemetry, parent_id lineage, stepping stones, and external-oracle checks to qd_niche_archive.py",
      "disposition": "actionable",
      "ledger_ids": [
        "S1A-1",
        "S1A-2",
        "S2A-5"
      ],
      "basis": "Direct gap in newly landed qd_niche_archive.py; zero GPU cost and respects op-ak-hold."
    },
    {
      "scan_id": "S2",
      "source_ref": "intake-3285 (ROCm/hrx-system@5fbb30ba gfx90a DPP/ds_swizzle + 8 bf16 MFMA contracts), intake-3310, intake-3311, intake-3329",
      "implementation_ref": "Host verified Ubuntu GLIBC 2.39-0ubuntu8.9; epyc-root@6218fc00b7f1 handoffs/active/briefs/AKX-WAVE64-REDUCE-CODEGEN.md",
      "mechanism": "ROCm-SDK-independent Loom compiler emitting HSACO/ISA via libamdf with gfx90a wave64 and x86:znver5 profiles",
      "consumer": "AKX-WAVE64-REDUCE-CODEGEN & ROCm kernel authoring (INF-48)",
      "application": "Probe Loom driver discovery in isolated venv on verified glibc 2.39 host and emit read-only gfx90a witness ISA (deferring serving until gfx90a decode artifacts exist)",
      "disposition": "actionable",
      "ledger_ids": [
        "S1A-3",
        "S3A-3",
        "S2A-1",
        "S3A-4",
        "S4A-3"
      ],
      "basis": "Host already meets glibc >= 2.39; witness codegen is immediately testable on CPU while gfx90a LLM serving stays dormant in M1."
    },
    {
      "scan_id": "S3",
      "source_ref": "intake-3287 (llama.cpp 386e414 / PR #33427 kv_rows f16 conversion)",
      "implementation_ref": "llama.cpp-experimental@0db32c06e3e5 ggml/src/ggml-cuda/ (lacks kv_rows conversion plumbing; MI210 uses F16 KV)",
      "mechanism": "Convert only kv_rows-referenced K/V rows (plus row 0) to f16 in ggml-cuda convert.cu / fattn-common.cuh",
      "consumer": "MI210 Flash Attention quantized-KV path (INF-48)",
      "application": "Monitor for future upstream kv_rows FA rebase",
      "disposition": "context-only",
      "ledger_ids": [
        "S1A-7"
      ],
      "basis": "Fork lacks kv_rows in ggml-cuda and MI210 serves F16 KV; tracked in M1 until rebase."
    },
    {
      "scan_id": "S4",
      "source_ref": "intake-3288 (llama.cpp 509468d / PR #25479 per-arch M=1 MMVQ nwarps)",
      "implementation_ref": "llama.cpp-experimental@273ee24c3 ggml/src/ggml-cuda/mmvq.cu:488-530 (MMVQ_PARAMETERS_GCN tuned for Q8_0 only)",
      "mechanism": "Per-architecture and per-quant nwarps / rows-per-block selection for bandwidth-bound M=1 MMVQ decode",
      "consumer": "MI210 gfx90a MMVQ M=1 decode for Q4_K, Q6_K, IQ4_XS (INF-48/INF-65)",
      "application": "Paired ABBA sweep of nwarps 2 vs 4 on untuned non-Q8_0 M=1 types on MI210",
      "disposition": "actionable",
      "ledger_ids": [
        "S1A-4"
      ],
      "basis": "Fork only tuned Q8_0 (+4.6% at nwarps=4), leaving Q4_K/Q6_K/IQ4_XS untuned on gfx90a."
    },
    {
      "scan_id": "S5",
      "source_ref": "intake-3290 (QuixiAI/nvdriver@db720ba +26.8% BW from mclk alone) + intakes 3291-3294 (NVIDIA P2P unlock repos)",
      "implementation_ref": "epyc-inference-research@4bff7efb22e9 scripts/preflight_canonical.py (CPU freq gate only; missing rocm-smi mclk/power-cap in GPU receipts); single-MI210 host",
      "mechanism": "Memory-clock and power-cap headroom govern achieved HBM bandwidth; PCIe P2P vs host-staging determines multi-GPU TP busbw",
      "consumer": "MI210 bandwidth receipts (INF-48) & future dual-MI210 NUMA/TP placement",
      "application": "Record read-only rocm-smi mclk/sclk/power-cap in every MI210 BW receipt; defer PCIe P2P busbw checklist to 2nd MI210 arrival",
      "disposition": "actionable",
      "ledger_ids": [
        "S1A-5",
        "S1A-6"
      ],
      "basis": "Clock telemetry closes a live measurement confounder immediately (P4); P2P waits for physical 2nd MI210 (M2)."
    },
    {
      "scan_id": "S6",
      "source_ref": "intake-3289 (RankServe 2611.31869v1 online feedback 345.96->234.17 ms TPOT, savings-per-byte & admission-free GPU exec)",
      "implementation_ref": "epyc-inference-research@4bff7efb22e9 scripts/benchmark/moe_cache_keep_eldr.py (506ed2fbc); llama.cpp-experimental@b04c41f30 src/llama-moe-cache.cpp; deepseek-v41-flash-evaluation.md:59 (cpu-share 0.5 dropped Q38FN -86.6%)",
      "mechanism": "Token-load-weighted savings-per-byte expert residency score against min(CPU, PCIe+GPU) plus admission-free temporary GPU execution",
      "consumer": "INF-77 hybrid MI210+EPYC moe-cache (C24-MOE-CACHE-CPUSHARE-SMOKE)",
      "application": "Replay RankServe policy offline over retained INF-72-RT1 Q38FN & DS41 MCT1 traces parameterized by Zen 5 DDR5-5600 CPU speed",
      "disposition": "actionable",
      "ledger_ids": [
        "S1B-1"
      ],
      "basis": "Directly explains and targets the -86.6% static cpu-share=0.5 collapse on our ~3x faster Zen 5 CPU."
    },
    {
      "scan_id": "S7",
      "source_ref": "intake-3295 (DeepInfer/commit/7008148 TargetSamplingCudaGraphRunner & <=64 KiB copy_streams) + updated intake-2116",
      "implementation_ref": "llama.cpp-experimental@273ee24c3 common/speculative.cpp, ggml/src/ggml-cuda/ggml-cuda.cu; briefs/DF2-SINGLE-SYNC-RING-1.md",
      "mechanism": "HIP-graph capture of speculative verify+accept+sampling tail sharing graph pool + coalesced <=64 KiB pinned H2D metadata DMA",
      "consumer": "MI210 DFlash2 & DSpark speculative decoding (INF-50)",
      "application": "Measure per-step verify+sample host gap first; capture HIP graph and coalesce H2D metadata only if gap >=3%",
      "disposition": "actionable",
      "ledger_ids": [
        "S1B-2"
      ],
      "basis": "Extends DF2-SINGLE-SYNC-RING-1 into the verify+sample tail behind a strict 3% futility gate."
    },
    {
      "scan_id": "S8",
      "source_ref": "intake-3296 (Looped-Qwen3.8-Flash-Next), intake-3297 (Strata@aebf1cf loop_adapter.cu:1017, verify.cpp:1054), intake-3320 (eval_flash_full 10 JSONLs)",
      "implementation_ref": "llama.cpp-experimental@0db32c06e3e5 src/models/qwen35.cpp; briefs/LOOPED-QWEN38-K0-SMOKE.md",
      "mechanism": "Per-pass virtual layer IDs with isolated (T-1)*12 GDN + (T-1)*4 QSA state slots and thinking-mode-gated loop depth T",
      "consumer": "INF-50 looped Qwen3.8 / Flash-Next evaluation lane (CPU 1.13 TB & MI210)",
      "application": "Re-score the 10 paired eval_flash_full JSONLs offline on CPU and write the llama.cpp virtual-slot port-cost design note (keeping runtime eval in M3)",
      "disposition": "actionable",
      "ledger_ids": [
        "S1B-4",
        "S2B-4",
        "S1B-3"
      ],
      "basis": "Settles paired statistical significance of LCB +8 pp/-34% tokens and port cost at zero GPU expense before building runtime support."
    },
    {
      "scan_id": "S9",
      "source_ref": "intake-3298 (Speculative Loop 2612.00989v1) + intake-3144 (Floodgates unchanged) + quarantined intake-3308/3309",
      "implementation_ref": "epyc-root@6218fc00b7f1 handoffs/active/speculative-decoding.md (DFlash2/DSpark incumbent)",
      "mechanism": "Native shallow-depth self-speculation for looped models (and quarantined unverified inline threads)",
      "consumer": "INF-50 speculative decoding drafter selection",
      "application": "Reject native self-speculation for T=2 looped Qwen3.8 (0.75 draft/target cost ratio loses to trained DFlash2) and quarantine unverified inline claims",
      "disposition": "declined",
      "ledger_ids": [
        "S1B-5"
      ],
      "basis": "Verified primary math shows shallow T=1/T=2 drafting cannot beat DFlash2 (and EAGLE-1 beats native drafting even at depth 8); inline sources 3308/3309 remain stage1-unverified."
    },
    {
      "scan_id": "S10",
      "source_ref": "intake-3301 (Tenet GGUF), intake-3302 (tenet-lab@90650c8 quantization.py)",
      "implementation_ref": "llama.cpp-experimental@273ee24c3 src/llama-quant.cpp:307 (already excludes ffn_gate_inp.weight); quantization-and-low-bit.md:279 (GGUF-RECIPE-REFTRACES)",
      "mechanism": "Targeted --tensor-type precision overrides for tiny router/shared-expert/MTP tensors vs surgery-derived layer lists",
      "consumer": "INF-80 Qwen3.6-35B-A3B Q4_K_M / IQ4_XS quantization recipes",
      "application": "Run bounded shexp/nextn F16/Q8_0 --tensor-type A/B inside GGUF-RECIPE-REFTRACES while rejecting Tenet's de-refusal SCR layer list (22-29)",
      "disposition": "actionable",
      "ledger_ids": [
        "S1C-1",
        "S1C-2"
      ],
      "basis": "Stock llama-quant.cpp already protects ffn_gate_inp; shexp/nextn impact is cheap to verify on our KLD traces while layers 22-29 are rejected in K2."
    },
    {
      "scan_id": "S11",
      "source_ref": "intake-3307 (QWER 2612.01177: length +3.1% vs -22.5 pp AIME), intake-3313 (QWER repo), intake-3314 (LAQuant 2605.08755 +15.11 pp AIME25 at W3G128)",
      "implementation_ref": "epyc-inference-research@4bff7efb22e9 scripts/benchmark/quant_loopchk.py (QUANT-LOOPCHK-1 primary FLAG on cut_off/looped only)",
      "mechanism": "3-bit reasoning accuracy collapse without length inflation; CUDA INT3 W3G128 GEMV without online rotation",
      "consumer": "INF-80 low-bit quantization gates & MI210/Zen5 3-bit serving",
      "application": "Add 3-bit accuracy-collapse FLAG to quant_loopchk.py and audit ROCm/Zen5 INT3 W3G128 GEMV feasibility (monitoring LAQuant code release & QWER kvq in M4)",
      "disposition": "actionable",
      "ledger_ids": [
        "S1C-5",
        "S2A-2",
        "S2A-3",
        "S2A-4"
      ],
      "basis": "Closes a concrete silent-failure blind spot in QUANT-LOOPCHK-1 and prepares INT3 kernel feasibility before LAQuant leaves blind_review."
    },
    {
      "scan_id": "S12",
      "source_ref": "intake-3304 (2612.00909v1 KV eviction), intake-3324 (agent-kv-eviction PREREGISTRATION.md), updated intake-3041 (2611.34147v1 unchanged)",
      "implementation_ref": "epyc-root@6218fc00b7f1 handoffs/active/kv-cache-program.md (PFXC-A4 cache-reuse disabled on hybrid Qwen3.6)",
      "mechanism": "Shared-prefix-exempt eviction accounting (free only under prefix caching; -45% sessions otherwise) + preregistration & same-GPU pairing",
      "consumer": "KV compaction / prefix-reuse design constraints (kv-cache-program.md)",
      "application": "Record durable design constraint and preregistration pattern in M6 without scheduling hybrid-GDN runtime eviction experiments",
      "disposition": "context-only",
      "ledger_ids": [
        "S1C-3",
        "S2C-4"
      ],
      "basis": "PFXC-A4 disables cache-reuse on hybrid Qwen3.6; design constraint preserves the shared-prefix accounting and preregistration lessons for pure-attention lanes."
    },
    {
      "scan_id": "S13",
      "source_ref": "intake-3306 (2612.01085v1 Study B 0-0.013% same-device vs 3.8-5.0% cross-GPU), intake-3325 (vLLM batch invariance officially supports gfx90a)",
      "implementation_ref": "epyc-inference-research@4bff7efb22e9 scripts/benchmark/autokernel_aa_noise_floor.py; autokernel-loop.md (GGML-DETERMINISTIC-KNOB)",
      "mechanism": "Batch-invariant reductions & strict device/concurrency/order/RNG provenance separating same-device from cross-device noise floors",
      "consumer": "Eval-tower / ABBA / KLD measurement hygiene & MI210 deterministic eval mode",
      "application": "Enforce device/concurrency/A-A-floor receipt schema & local RNG (P10) and run bounded MI210 VLLM_BATCH_INVARIANT=1 np=1/4/8 tax probe (P11)",
      "disposition": "actionable",
      "ledger_ids": [
        "S1C-4",
        "S2C-1"
      ],
      "basis": "Prevents mis-calibrated MI210-vs-EPYC A/A gates and measures upstream's officially supported gfx90a batch-invariance overhead directly."
    },
    {
      "scan_id": "S14",
      "source_ref": "intake-3299 (UltraTerminal), intake-3315 (harness-adapters), intake-3318 (pi_adapted_tasks.txt: 9 tasksmith-* + 522 SWE-style), intake-3319 (LICENSES.md)",
      "implementation_ref": "epyc-orchestrator@43feb9607fc2 src/autopilot_core/{artifact_admission_prefilter.py,learning_exclusions.py}",
      "mechanism": "Fail-closed quarantine_only / training_admissible=false / per-row SPDX license gating plus byte-identical redirect dedup",
      "consumer": "Harness & AutoPilot RLVR/distillation data admission pipeline",
      "application": "Block quarantined/unlicensed rows fail-closed and audit the 9 tasksmith-* overlap IDs (P12); log redirect dedup in K3",
      "disposition": "actionable",
      "ledger_ids": [
        "S1D-1",
        "S2B-1",
        "S2B-2",
        "S3B-5"
      ],
      "basis": "Live provenance/quarantine conflict verified in Wave 2B; fail-closed gate prevents dataset contamination."
    },
    {
      "scan_id": "S15",
      "source_ref": "intake-3299 (UltraTerminal 116/466 cross-model learnability), intake-3300 (Inkling-2-Mini-pi-adapted efficiency reward & 256k dip)",
      "implementation_ref": "epyc-orchestrator@43feb9607fc2 src/autopilot_core/{rlvr_tiers.py,measurement_guards.py}",
      "mechanism": "Per-trained-model Wilson mixed-outcome learnability screen & budget-efficiency reward with generous-budget non-regression guard",
      "consumer": "AutoPilot offline task selection & reward specification (autopilot-program.md)",
      "application": "Wire model-keyed Wilson learnability filtering and guarded efficiency-reward spec into AutoPilot offline modules (respecting autopilot-loop-hold)",
      "disposition": "actionable",
      "ledger_ids": [
        "S1D-2",
        "S1D-4"
      ],
      "basis": "Directly targets sample-efficiency and over-compression hazards identified in UltraTerminal / Inkling-2-Mini cards."
    },
    {
      "scan_id": "S16",
      "source_ref": "intake-3300, intake-3316 (merged Q8_0 28 GB & F16 LoRA 27 MB), intake-3317 (intuit DSpark), intake-3330, intake-3331 (ggml-org NVFP4 17.6 GB 0.0029 KLD & 48-layer looped KV)",
      "implementation_ref": "llama.cpp-experimental@273ee24c3 ggml/src/ggml-cuda/mmvq.cu:443 (vec_dot_nvfp4_q8_1), ggml/src/ggml-cpu/arch/x86/quants.c:1113 (ggml_vec_dot_nvfp4_q8_0); model-evaluation-queue.md (INK2-MEAS-2)",
      "mechanism": "NVFP4 equal-KLD compact weights (-10.2 GB vs Q8_0), pre-merged Q8_0 harness adapter (0% LoRA penalty), DSpark draft compatibility, and 48-layer per-pass looped KV sizing",
      "consumer": "MI210 & Zen 5 Inkling-2-Mini serving & harness evaluation (model-evaluation-queue.md)",
      "application": "Run bounded dual-HW NVFP4 vs Q8_0 smoke with 48-layer KV sizing plus merged-Q8_0/LoRA pi-adapter + DSpark alpha & efficiency-under-budget A/B",
      "disposition": "actionable",
      "ledger_ids": [
        "S1D-3",
        "S2B-3",
        "S3B-1",
        "S3B-2",
        "S3B-3",
        "S3B-4"
      ],
      "basis": "Existing ggml NVFP4 kernels and pre-merged Q8_0 GGUF make a high-ROI dual-HW evaluation immediately testable while correcting 24->48 layer KV sizing."
    },
    {
      "scan_id": "S17",
      "source_ref": "intake-3303 (EL4CTEO/fast-anything@c0b520e cProfile scan + backend.rs k%5==4 holdout + DISABLE_ENV)",
      "implementation_ref": "epyc-orchestrator@43feb9607fc2 src/repl_environment/classifier_helpers.py, src/trace/ingest_projector.py (TOK-BPE-TIME-1 already C++)",
      "mechanism": "Profile-first hot-path discovery + deterministic replay/holdout/kill-switch verification gate for native replacements",
      "consumer": "Orchestrator Python routing/classifier/trace hot paths (routing-program.md)",
      "application": "Run profile-only cProfile scan on cores 84-87 and adopt the replay+holdout+kill-switch gate pattern (forbidding untrusted agent Rust codegen)",
      "disposition": "actionable",
      "ledger_ids": [
        "S1D-5",
        "S1D-6"
      ],
      "basis": "Cheap measurement check settles whether Python hot paths exceed 10% share while adopting only the safe verification gate."
    },
    {
      "scan_id": "S18",
      "source_ref": "intake-3305 (Swan 2612.00940), intake-3321 (SPORK 2607.03333), intake-3322 (AOSpec), intake-3323 (ParTool), intake-3326 (Speculative Actions 2510.04371), intake-3334, updated intake-1360",
      "implementation_ref": "epyc-orchestrator@43feb9607fc2 src/trace/store.py, src/registry/tool_registry.py:108,563 (SideEffect.READ_ONLY)",
      "mechanism": "Offline Amdahl tool-wait & READ_ONLY cross-turn containment measurement gating lossless speculative tool caching / prefix-fork prefetch",
      "consumer": "Orchestrator REPL & MCP tool-execution latency (harness-program.md)",
      "application": "Measure tool-wait share and READ_ONLY containment/prefetch hit rates offline first (P16); keep runtime containment cache, SPORK fork, harness-RL watch & Pi docs gated in M5",
      "disposition": "actionable",
      "ledger_ids": [
        "S1D-7",
        "S2C-2",
        "S3A-1",
        "S1D-8",
        "S2C-3",
        "S4A-4",
        "S4A-5"
      ],
      "basis": "Papers prove end-to-end gain is tightly Amdahl-capped by tool-wait share; offline trace study decides runtime investment cleanly."
    },
    {
      "scan_id": "S19",
      "source_ref": "intake-3327 (PARD 2504.18583) + intake-3332 (AMD-AGI/PARD MI250X-trained Qwen3-0.6B/8B drafts, rocm6.3.2 docker)",
      "implementation_ref": "epyc-root@6218fc00b7f1 handoffs/active/speculative-decoding.md, kernel-champion-and-promotion.md:110 (DFlash2 alpha ~0.80)",
      "mechanism": "Parallel-drafting small models (PARD/PARD2) tested via measure-alpha-first before any runtime port",
      "consumer": "Speculative decoding drafter bench on Qwen3 targets (INF-50)",
      "application": "Measure PARD-Qwen3-0.6B/8B alpha offline on EPYC CPU vs DFlash2/MTP and check ROCm 6.2/gfx90a build feasibility of parallel_draft_model",
      "disposition": "actionable",
      "ledger_ids": [
        "S3A-2",
        "S4A-1",
        "S4A-2"
      ],
      "basis": "Low-cost CPU alpha check + ROCm 6.2 compatibility audit settles viability before any MI210 or llama.cpp port work."
    }
  ],
  "actionable_additions": [],
  "steering_reconciliation": [
    {
      "seq": 1,
      "stage": 1,
      "verbatim": "KERNELS / LOW-LEVEL 1. ROCm/hrx-system (operator-requested). Value: a ROCm-6.2-independent toolchain for INF-48 and AutoKernel/AKX (INF-06, INF-82), a witness/oracle discipline that matches the ABBA receipts, and possibly AKX-WAVE64-REDUCE-CODEGEN. Check gfx90a MFMA coverage before any adoption.",
      "disposition": "planned",
      "plan_ref": "P2",
      "reason": "ROCm/hrx-system host glibc 2.39 verified; isolated driver/ISA witness probe planned in P2 (AKX-LOOM-GFX90A-WITNESS-1) while MI210 LLM serving stays dormant in M1 until gfx90a decode artifacts publish.",
      "ts": "2026-12-02T09:57:24.201499Z"
    },
    {
      "seq": 2,
      "stage": 1,
      "verbatim": "KERNELS / LOW-LEVEL 2. CompoundingKernel, arXiv 2611.19230v2 (operator-requested). Value: AutoKernel/AKX search-loop design (INF-06, INF-82): archive plus controller versus tree search, measurement-rate limits, and reward-hack checks. Extract the performance/search-orchestration principles (lineage archive, one direction per child, external correctness checks, measurement throughput as the bottleneck) and check against MI210 and Zen 5 EPYC.",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "CompoundingKernel search-orchestration principles (evaluated-candidates/hour, lock-wait telemetry, parent_id lineage, one-direction child prompts, stepping stones, external oracles) planned in P1 (AKX-EVALRATE-LINEAGE-1).",
      "ts": "2026-12-02T09:57:24.201499Z"
    },
    {
      "seq": 3,
      "stage": 1,
      "verbatim": "KERNELS / LOW-LEVEL 3. llama.cpp commit 386e414 (PR #33427, 'CUDA: optimize f16 conversion when using kv_rows'). Value: quantized-KV FA with sparse or compacted rows on the MI210; a rebase consideration for the fork (follows yesterday's kv_rows vec-FA change).",
      "disposition": "planned",
      "plan_ref": "M1",
      "reason": "llama.cpp 386e414 (PR #33427 kv_rows f16 conversion) logged in dormant monitor M1: our fork (0db32c0) lacks kv_rows in ggml-cuda and MI210 serves F16 KV; revisit on upstream rebase.",
      "ts": "2026-12-02T09:57:24.201499Z"
    },
    {
      "seq": 4,
      "stage": 1,
      "verbatim": "KERNELS / LOW-LEVEL 4. llama.cpp commit 509468d (PR #25479, 'optimize mmvq nwarps for Pascal DP4A'). Extract per-arch nwarps and rows-per-block selection for M=1 MMVQ; compare against the GCN table and the S1 q8mf6 direct M=1 and vdr4_compact work, INF-48 and INF-65.",
      "disposition": "planned",
      "plan_ref": "P3",
      "reason": "Per-arch/per-type M=1 MMVQ nwarps principle planned as bounded MI210 paired ABBA sweep on untuned non-Q8_0 types (Q4_K, Q6_K, IQ4_XS) in P3 (MMVQ-GCN-NWARPS-NONQ8-1).",
      "ts": "2026-12-02T09:57:24.201499Z"
    },
    {
      "seq": 5,
      "stage": 1,
      "verbatim": "KERNELS / LOW-LEVEL 5. RankServe, arXiv 2611.31869. Extract savings-per-byte residency, miss-path selection by current token load, and admission-free temporary GPU execution, for the INF-77 moe-cache and hybrid MI210+EPYC paths and C24-MOE-CACHE-CPUSHARE.",
      "disposition": "planned",
      "plan_ref": "P5",
      "reason": "RankServe savings-per-byte residency, dynamic miss-path choice min(CPU, PCIe+GPU), and admission-free temp GPU execution planned in P5 (MOE-CACHE-RANKSERVE-1) extending moe_cache_keep_eldr.py over retained MCT1 traces.",
      "ts": "2026-12-02T09:57:24.201499Z"
    },
    {
      "seq": 6,
      "stage": 1,
      "verbatim": "KERNELS / LOW-LEVEL 6. nvdriver plus NVIDIA P2P unlock repos (tinygrad, QuixiAI, EKI-INDRADI, rtx-p2p). Extract memory-clock cap as a hidden bandwidth ceiling; check whether S1 GPU-BW receipts sit near MI210 spec bandwidth and whether clocks or power caps bind; P2P matters only once the second MI210 is installed. Low priority.",
      "disposition": "planned",
      "plan_ref": "P4",
      "reason": "Clock/power-cap bandwidth hygiene planned in P4 (GPU-BW-ROCM-CLOCKS-RECEIPT-1) adding read-only rocm-smi mclk/sclk/power-cap to every MI210 BW receipt; PCIe P2P busbw checklist deferred until 2nd MI210 arrival in M2.",
      "ts": "2026-12-02T09:57:24.201499Z"
    },
    {
      "seq": 7,
      "stage": 1,
      "verbatim": "KERNELS / LOW-LEVEL 7. DeepInfer commit 7008148 (new version of intake-2116). Extract graph-captured spec-decode verification and sampling for INF-50 MTP/DFlash2 on HIP graphs, hugepage KV allocation on the EPYC, and DSpark confidence-scheduled verification as already noted at intake-2116.",
      "disposition": "planned",
      "plan_ref": "P6",
      "reason": "DeepInfer 7008148 verify+sample HIP-graph capture and <=64 KiB pinned H2D coalescing planned as measure-first probe (<3% futility gate) in P6 (DF2-HIPGRAPH-VERIFY-1); Ascend 1 GiB hugepage KV excluded (EPYC retains GGML_NOHUGEPAGE=1).",
      "ts": "2026-12-02T09:57:24.201499Z"
    },
    {
      "seq": 8,
      "stage": 1,
      "verbatim": "KERNELS / LOW-LEVEL 8. vulkan_tf follow-ups, inline source 1 (extends intake-3095). Vulkan on Instinct stays out. Keep intake-3095 claims marked unverified until code lands; the DSpark and expert-dispatch claims are the only parts that might inform INF-50.",
      "disposition": "planned",
      "plan_ref": "K1",
      "reason": "Quarantined inline source vulkan_tf follow-ups (intake-3308, extends intake-3095) closed under K1 as stage1-unverified with zero numbers quoted; Vulkan on Instinct stays out of scope until primary code lands.",
      "ts": "2026-12-02T09:57:24.201499Z"
    },
    {
      "seq": 9,
      "stage": 1,
      "verbatim": "INFERENCE SYSTEMS 9. Looped Qwen3.8-Flash-Next adapter plus Strata branch feat/looped-qwen4exp (and inline source 2 RTX 4090 review). Value: LOOPED-QWEN38-K0-SMOKE (P8) lane, thinking-budget and token-cost wins on EPYC (full model fits in 1.13 TB), INF-50 DFlash2 interplay, and per-pass GDN/QSA state isolation needed for a llama.cpp port.",
      "disposition": "planned",
      "plan_ref": "P7",
      "reason": "Looped-Qwen3.8-Flash-Next + Strata@aebf1cf offline paired re-score of 10 eval_flash_full JSONLs and llama.cpp virtual-slot GDN/QSA port-cost design note planned in P7 (LOOPED-FLASH-RESCORE-AND-PORT-NOTE-1); runtime eval gated in M3; inline 4090 review (intake-3309) quarantined in K1.",
      "ts": "2026-12-02T09:57:24.201499Z"
    },
    {
      "seq": 10,
      "stage": 1,
      "verbatim": "INFERENCE SYSTEMS 10. Floodgates, arXiv 2611.33896 (already intake-3144), with Speculative Loop, arXiv 2612.00989 (new). Value: INF-50 self-speculation for looped Qwen, especially if item 9 is ported.",
      "disposition": "planned",
      "plan_ref": "K1",
      "reason": "Floodgates (intake-3144 unchanged) and Speculative Loop (intake-3298) closed under K1: shallow T=1/T=2 cost ratio 0.75 cannot beat trained DFlash2; no native self-speculation lane opened.",
      "ts": "2026-12-02T09:57:24.201499Z"
    },
    {
      "seq": 11,
      "stage": 1,
      "verbatim": "INFERENCE SYSTEMS 11. Letting Models Manage Their Own Context, arXiv 2611.34147 (already intake-3041). Value: orchestrator context compaction and KV-edit support in the llama.cpp fork (KV compaction, prefix reuse, reusing KV of unchanged suffix).",
      "disposition": "planned",
      "plan_ref": "M6",
      "reason": "arXiv:2611.34147v1 (intake-3041 unchanged at v1) reconciled in M6 alongside arXiv:2612.00909v1 (intake-3304): suffix-KV reuse & shared-prefix-exempt eviction remain design constraints while PFXC-A4 disables cache-reuse on hybrid Qwen3.6.",
      "ts": "2026-12-02T09:57:24.201499Z"
    },
    {
      "seq": 12,
      "stage": 1,
      "verbatim": "INFERENCE SYSTEMS 12. UltraTerminal dataset and Inkling-2-Mini-pi-adapted (recipe blog already intake-3235). Value: RLVR/GRPO environments and harness adapters for local Qwen3.8-27B, and efficiency-under-budget evaluation for AutoPilot.",
      "disposition": "planned",
      "plan_ref": "P12",
      "reason": "UltraTerminal fail-closed quarantine/license guard planned in P12, per-model Wilson learnability + efficiency reward guard in P13, and dual-HW Inkling-2-Mini NVFP4 + merged Q8_0 pi-adapter + DSpark eval in P14.",
      "ts": "2026-12-02T09:57:24.201499Z"
    },
    {
      "seq": 13,
      "stage": 1,
      "verbatim": "INFERENCE SYSTEMS 13. Tenet-Qwen3.6-35B-A3B GGUF plus tenet-lab. Value: router-protection rule for Qwen3.6-35B-A3B Q4_K_M/IQ4_XS recipes, KLD-gate comparison, and MTP-head preservation in quantization (GGUF-RECIPE-REFTRACES, INF-80).",
      "disposition": "planned",
      "plan_ref": "P9",
      "reason": "Tenet shexp/nextn F16/Q8_0 --tensor-type A/B planned inside GGUF-RECIPE-REFTRACES in P9 (after P8 gguf-dump confirms stock llama-quant.cpp:307 already protects ffn_gate_inp); Tenet surgery layer list 22-29 rejected in K2.",
      "ts": "2026-12-02T09:57:24.201499Z"
    },
    {
      "seq": 14,
      "stage": 1,
      "verbatim": "INFERENCE SYSTEMS 14. fast-anything. Value: orchestrator's Python hot paths (routing, classifiers, trace ingestion, TOK-BPE-TIME-1); replay-plus-holdout gate matches the ABBA discipline.",
      "disposition": "planned",
      "plan_ref": "P15",
      "reason": "fast-anything profile-only cProfile scan on pure Python orchestrator routing/classifier/trace paths (excluding C++ TOK-BPE-TIME-1) plus replay+holdout+kill-switch gate planned in P15 (ORCH-HOTPATH-PROFILE-GATE-1).",
      "ts": "2026-12-02T09:57:24.201499Z"
    },
    {
      "seq": 15,
      "stage": 1,
      "verbatim": "INFERENCE SYSTEMS 15. Evaluating KV-Cache Eviction Policies for LLM Agents, arXiv 2612.00909. Value: KV compaction and eviction policy in the fork (pin the shared prefix), PFXC-A4 and prefix-reuse decisions.",
      "disposition": "planned",
      "plan_ref": "M6",
      "reason": "Evaluating KV-Cache Eviction Policies for LLM Agents (intake-3304/3324) preserved in M6 as shared-prefix-exempt accounting and preregistration/same-GPU pairing design constraint (no hybrid-GDN runtime experiment while PFXC-A4 holds).",
      "ts": "2026-12-02T09:57:24.201499Z"
    },
    {
      "seq": 16,
      "stage": 1,
      "verbatim": "INFERENCE SYSTEMS 16. Speculate Wide, Answer Narrow (Swan), arXiv 2612.00940. Value: orchestrator MCP tool-latency hiding for local Qwen agents.",
      "disposition": "planned",
      "plan_ref": "P16",
      "reason": "Swan (intake-3305), SPORK (3321), AOSpec (3322), ParTool (3323), and Speculative Actions (3326) distilled into offline tool-wait share & SideEffect.READ_ONLY containment study P16 gating M5 runtime caching/prefetch.",
      "ts": "2026-12-02T09:57:24.201499Z"
    },
    {
      "seq": 17,
      "stage": 1,
      "verbatim": "INFERENCE SYSTEMS 17. Where Greedy Evaluation Noise Comes From, arXiv 2612.01085. Value: eval rigor for ABBA receipts and KLD gates (control request order, cache state and device in MI210 vs EPYC comparisons).",
      "disposition": "planned",
      "plan_ref": "P10",
      "reason": "Where Greedy Evaluation Noise Comes From (intake-3306) and vLLM batch invariance (intake-3325, gfx90a supported) planned in P10 (ABBA/KLD receipt device/concurrency/A-A floor & cross-device rule) and P11 (MI210 batch-invariance tax probe).",
      "ts": "2026-12-02T09:57:24.201499Z"
    },
    {
      "seq": 18,
      "stage": 1,
      "verbatim": "INFERENCE SYSTEMS 18. QWER, arXiv 2612.01177. Value: INF-80 low-bit work and KLD gates (accuracy, not length, drives 3-bit damage), and QUANT-LOOPCHK-1 long-generation checks.",
      "disposition": "planned",
      "plan_ref": "P8",
      "reason": "QWER (intake-3307) 3-bit reasoning-accuracy collapse gate planned in P8 (QUANT-LOOPCHK-QWER-ACC-1) alongside LAQuant ROCm/Zen5 INT3 W3G128 GEMV feasibility; LAQuant code release and QWER kvq tracked in M4.",
      "ts": "2026-12-02T09:57:24.201499Z"
    },
    {
      "seq": 19,
      "stage": 1,
      "verbatim": "Automatically accept every recommended deep dive and literature expansion for up to four Stage 2 sweeps. Stage 3 plan should be drafted by the main thread (Neon xhigh)",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "Process directive fulfilled: auto-accepted every recommended deep dive and literature expansion through Wave Cap 4 (4 sweeps, 50 new entries + 4 existing updates, 247 verified anchors) and drafted this Stage-3 plan directly in the main thread (Neon XHigh).",
      "ts": "2026-12-02T09:57:24.201499Z"
    }
  ],
  "outcome_reviews": {
    "S1A-1": {
      "required_outcome": "Instrument AKX with evaluated-candidates/hour and lock-wait telemetry; treat eval rate as the primary scaling metric before adding parallel agents",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms AKX-EVALRATE-LINEAGE-1 in handoffs/active/autokernel-akx-program.md (autokernel-cross-workload-keep-gate) preserves the required operational outcome under bounded dual-HW execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "AKX-EVALRATE-LINEAGE-1",
          "task_text": "- [ ] **AKX-EVALRATE-LINEAGE-1** [non-inference] Extend epyc-inference-research/scripts/kernel_rnd/autokernel/qd_niche_archive.py (506ed2fbc) with evaluated-candidates/hour and lock-wait throughput telemetry as the primary scaling metric before widening agent parallelism, plus explicit parent_id lineage links, one-direction-per-child mutation prompts, correct-but-slower stepping-stone retention, and strict external correctness oracles outside the proposing LLM.",
          "acceptance": "pytest tests/test_akx_qd_niche_archive.py passes with new eval-rate, lock-wait, parent_id lineage, stepping-stone retention, and external-oracle fixtures, and offline replay over retained data/c26-campaign-20261130 logs emits evaluated-candidates/hour and lineage-depth JSON with zero GPU usage."
        }
      ]
    },
    "S1A-2": {
      "required_outcome": "Make AKX archive lineage-explicit (parent links, one-direction child prompts, keep correct-but-slower stepping stones) and keep correctness oracles outside the model",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms AKX-EVALRATE-LINEAGE-1 in handoffs/active/autokernel-akx-program.md (autokernel-cross-workload-keep-gate) preserves the required operational outcome under bounded dual-HW execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "AKX-EVALRATE-LINEAGE-1",
          "task_text": "- [ ] **AKX-EVALRATE-LINEAGE-1** [non-inference] Extend epyc-inference-research/scripts/kernel_rnd/autokernel/qd_niche_archive.py (506ed2fbc) with evaluated-candidates/hour and lock-wait throughput telemetry as the primary scaling metric before widening agent parallelism, plus explicit parent_id lineage links, one-direction-per-child mutation prompts, correct-but-slower stepping-stone retention, and strict external correctness oracles outside the proposing LLM.",
          "acceptance": "pytest tests/test_akx_qd_niche_archive.py passes with new eval-rate, lock-wait, parent_id lineage, stepping-stone retention, and external-oracle fixtures, and offline replay over retained data/c26-campaign-20261130 logs emits evaluated-candidates/hour and lineage-depth JSON with zero GPU usage."
        }
      ]
    },
    "S1A-3": {
      "required_outcome": "Spike: use hrx-system Loom gfx90a DPP/ds_swizzle + MFMA contracts as independent witness codegen for AKX-WAVE64-REDUCE-CODEGEN (compare ISA, not serve)",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms AKX-LOOM-GFX90A-WITNESS-1 in handoffs/active/rocm-kernel-authoring.md (agentic-rocm-kernel-authoring) preserves the required operational outcome under bounded dual-HW execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/rocm-kernel-authoring.md",
          "task_id": "AKX-LOOM-GFX90A-WITNESS-1",
          "task_text": "- [ ] **AKX-LOOM-GFX90A-WITNESS-1** [non-inference] Install ROCm/hrx-system Loom (5fbb30ba) into an isolated Python 3.12+ venv on our verified glibc 2.39 host, run loom-run --list_drivers (checking amdgpu/gfx90a and x86:znver5 availability without touching the GPU benchmark queue), and compile a reference wave64 reduction + bf16 MFMA witness kernel to compare emitted gfx90a DPP/ds_swizzle ISA against AKX-WAVE64-REDUCE-CODEGEN.",
          "acceptance": "Isolated-venv probe JSON records exact host glibc/driver enumeration (loom-run --list_drivers), x86:znver5 target availability, and side-by-side gfx90a ISA disassembly (s_waitcnt, DPP/ds_swizzle, MFMA contracts) vs AKX-WAVE64-REDUCE-CODEGEN with zero GPU serving claims or queue impact."
        }
      ]
    },
    "S1A-4": {
      "required_outcome": "Optional ABBA: GCN-table nwarps 2->4 for non-Q8_0 M=1 types (Q4_K/Q6_K) on MI210, mirroring the Q8_0 tune",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms MMVQ-GCN-NWARPS-NONQ8-1 in handoffs/active/rocm-kernel-authoring.md (mi210-q8-dequant-gemv-roofline) preserves the required operational outcome under bounded dual-HW execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/rocm-kernel-authoring.md",
          "task_id": "MMVQ-GCN-NWARPS-NONQ8-1",
          "task_text": "- [ ] **MMVQ-GCN-NWARPS-NONQ8-1** [inference] Run a bounded paired ABBA microbenchmark on MI210 gfx90a (C27-r9 273ee24c3 ggml/src/ggml-cuda/mmvq.cu MMVQ_PARAMETERS_GCN) sweeping nwarps (2 vs 4) and rows-per-block for untuned non-Q8_0 M=1 decode quant types (Q4_K, Q6_K, IQ4_XS on Qwen3.6-35B-A3B and Q38FN shapes), verifying zero regression on Q8_0 and M>1.",
          "acceptance": "test-backend-ops MUL_MAT/MUL_MAT_ID passes bit-identically on MI210, and paired ABBA JSON (with rocm-smi mclk/sclk/power-cap echo, n>=3 interleaved rounds) records M=1 Q4_K/Q6_K/IQ4_XS tok/s & GB/s deltas vs C27-r9 incumbent with promote (>=+1.5% and >2x spread) or stop-on-futility verdict."
        }
      ]
    },
    "S1A-5": {
      "required_outcome": "Add mclk/sclk/power-cap (rocm-smi) fields to every MI210 bandwidth receipt",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms GPU-BW-ROCM-CLOCKS-RECEIPT-1 in handoffs/active/rocm-kernel-authoring.md (rocm-verify-profile-backend) preserves the required operational outcome under bounded dual-HW execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/rocm-kernel-authoring.md",
          "task_id": "GPU-BW-ROCM-CLOCKS-RECEIPT-1",
          "task_text": "- [ ] **GPU-BW-ROCM-CLOCKS-RECEIPT-1** [non-inference] Add mandatory read-only rocm-smi (--showclocks --showpower --showtemp --json) mclk_mhz, sclk_mhz, power_cap_w, power_draw_w, and edge/hbm temp capture (before and after each run) to MI210 bandwidth and champion receipt emitters in epyc-inference-research (with Zen 5 preflight_membw.sh echo parity) so hidden clock/power throttling cannot confound bandwidth ceilings.",
          "acceptance": "Unit tests in epyc-inference-research validate rocm-smi JSON parsing, missing-field fail-closed handling, and throttling-flag emission, and a dry-run receipt check passes on the MI210 host in <5 s with zero GPU inference load."
        }
      ]
    },
    "S1A-6": {
      "required_outcome": "On 2nd MI210 install: measure PCIe P2P + RCCL busbw under NPS4 with IOMMU config recorded before any TP split",
      "review_status": "closed-with-basis",
      "review_basis": "Closed as hardware-gated monitor: single-MI210 host has no P2P peer today; NVIDIA P2P kernel patches are non-portable to amdgpu, leaving only the multi-GPU measurement checklist. (M2 in handoffs/active/numa-placement-and-contention.md; host staging collapses to few GB/s on EPYC per quixiai).",
      "task_refs": []
    },
    "S1A-7": {
      "required_outcome": "No action; revisit when upstream kv_rows FA plumbing is rebased into fork",
      "review_status": "closed-with-basis",
      "review_basis": "Closed as dormant monitor: immediate driver/witness probe is active in P2, while full Loom MI210 serving and kv_rows conversion lack upstream gfx90a artifacts / fork plumbing today. (M1 in handoffs/active/rocm-kernel-authoring.md; fork lacks kv_rows in ggml-cuda).",
      "task_refs": []
    },
    "S1B-1": {
      "required_outcome": "Add savings-per-byte residency score (token-load-weighted saved time vs min(CPU exec, PCIe fetch+GPU exec), divided by expert bytes) and admission-free temporary GPU execution to the INF-77 moe-cache design; evaluate as an arm in C24-MOE-CACHE-CPUSHARE-SMOKE against current policy at equal HBM budget",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms MOE-CACHE-RANKSERVE-1 in handoffs/active/deepseek-v41-flash-evaluation.md (Tasks) preserves the required operational outcome under bounded dual-HW execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
          "task_id": "MOE-CACHE-RANKSERVE-1",
          "task_text": "- [ ] **MOE-CACHE-RANKSERVE-1** [non-inference] Extend epyc-inference-research/scripts/benchmark/moe_cache_keep_eldr.py (506ed2fbc) with RankServe's token-load-weighted savings-per-byte residency score (saved time vs min(Zen5_CPU_exec, PCIe_fetch+MI210_GPU_exec) divided by expert bytes), online routing-history miss-path selection, and admission-free temporary GPU execution on retained INF-72-RT1 Q38FN and calibrated DS41 MCT1 traces at equal 6144 MiB HBM budget, plus a design spec for C24-MOE-CACHE-CPUSHARE-SMOKE diagnosing the -86.6% static cpu-share=0.5 collapse.",
          "acceptance": "pytest tests/test_moe_cache_keep_eldr.py passes with new RankServe scorer/miss-path/temp-exec tests, and offline replay JSON on held-out INF-72-RT1 Q38FN & DS41 MCT1 traces compares ClassLRU vs KEEP-warm vs RankServe savings-per-byte projected TPOT & PCIe bytes at equal HBM budget (0.0000 KLD, complete denominator) with GO (>=+5% projected TPOT) or stop-on-futility verdict before any C++ port."
        }
      ]
    },
    "S1B-2": {
      "required_outcome": "Scope capturing DFlash2 verify/accept + sampling tail into the HIP graph (one graph per batch bucket, pinned-host bitmask/outputs) and coalescing per-step small H2D metadata copies into one pinned DMA in llama.cpp-experimental; measure host-gap per decode step first",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms DF2-HIPGRAPH-VERIFY-1 in handoffs/active/speculative-decoding.md (dflash2-block-drafter-experimental-build) preserves the required operational outcome under bounded dual-HW execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "DF2-HIPGRAPH-VERIFY-1",
          "task_text": "- [ ] **DF2-HIPGRAPH-VERIFY-1** [inference] Measure per-step host-dispatch gap across DFlash2/DSpark verify, accept, and sampling on MI210 C27-r9 (273ee24c3, complementing DF2-SINGLE-SYNC-RING-1); if host gap >=3% of decode step time, capture verify+accept+sampling tail into a per-batch-bucket HIP graph (sharing the graph pool with main+draft graphs, pinned-host bitmask/outputs) and coalesce <=64 KiB per-step H2D metadata copies into one pinned DMA (stop-on-futility if host gap <3%).",
          "acceptance": "MI210 HIP-event / rocprof step-breakdown JSON reports exact verify+sample host gap % on Qwen3.8-27B DFlash2 and Inkling-2-Mini DSpark; either closes cleanly on futility (<3% gap) or lands HIP-graph verify+sample + coalesced pinned H2D passing 100% greedy token parity with measured step-ms delta."
        }
      ]
    },
    "S1B-3": {
      "required_outcome": "Gate LOOPED-FLASH-NEXT eval only after Flash-Next lane exists: paired T=1 vs T=2 on our coder/reasoning slice with thinking-on only; record tokens/answer and wall-clock/answer, not tok/s; Direct/no-think must force T=1",
      "review_status": "closed-with-basis",
      "review_basis": "Closed as dormant monitor: immediate zero-GPU evidence and design work is active in P7; runtime evaluation is blocked on Flash-Next serving and loop-slot implementation. (M3 in handoffs/active/speculative-decoding.md; Model card aggregate +0.96 pp is noise-level; LCB +8 pp and -34% tokens are the only claims worth testing; Direct -4.27 pp demands mode-gated T.).",
      "task_refs": []
    },
    "S1B-4": {
      "required_outcome": "Write llama.cpp port-cost estimate for loop adapter: virtual layer ids for passes p>=1 in core [16..31] with own recurrent (GDN) cells and own KV (QSA) cells, per-(pass,layer) LoRA dispatch, HCWorkspaceEntry/HCCrossPassMixer ops, spec-decode rollback covering extra slots; reuse 27B LOOPED-QWEN38-K0-SMOKE implementation if it already did this",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms LOOPED-FLASH-RESCORE-AND-PORT-NOTE-1 in handoffs/active/speculative-decoding.md (dflash2-block-drafter-experimental-build) preserves the required operational outcome under bounded dual-HW execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "LOOPED-FLASH-RESCORE-AND-PORT-NOTE-1",
          "task_text": "- [ ] **LOOPED-FLASH-RESCORE-AND-PORT-NOTE-1** [non-inference] Download and offline re-score the 10 paired T1/T2 JSONL files (~44.7 MB, including LFS livecodebench_v6_T1.jsonl) from alesha-pro/Looped-Qwen3.8-Flash-Next eval_flash_full on EPYC CPU (computing exact paired bootstrap CIs, tokens/answer, thinking-on vs Direct deltas), and write a llama.cpp-experimental port-cost design note covering virtual layer IDs for core [16..31] with (T-1)*12 GDN + (T-1)*4 QSA isolated state slots, per-(pass,layer) LoRA dispatch, HCWorkspaceEntry/HCCrossPassMixer ops, spec-decode rollback across extra slots, mode-gated T (Direct forces T=1), and overlap with LOOPED-QWEN38-K0-SMOKE.",
          "acceptance": "Offline re-score JSON (complete denominator across all 5 suites, paired McNemar/bootstrap CIs and token-length deltas) and the bounded llama.cpp port-cost design note are archived under docs/ or research/deep-dives/ with zero GPU usage and explicit GO/PARK input to M3."
        }
      ]
    },
    "S1B-5": {
      "required_outcome": "Do not open a native self-speculation lane for Looped-Qwen3.8; record that DFlash2 remains the drafter",
      "review_status": "closed-with-basis",
      "review_basis": "Closed as knowledge-only: both primary math (cost ratio 0.75 vs trained DFlash2) and unverified inline quarantine leave zero immediate operational step. (K1 in handoffs/active/speculative-decoding.md; Cost ratio T=1/T=2 is 0.75; paper shows benefit needs much deeper loops and still loses to trained EAGLE-1 at depth 8.).",
      "task_refs": []
    },
    "S1C-1": {
      "required_outcome": "Add a router/shared-expert precision A/B to GGUF-RECIPE-REFTRACES: Qwen3.6-35B-A3B IQ4_XS/Q4_K_M with ffn_gate_inp and shexp tensors forced to F16/Q8_0 via --tensor-type vs stock quantize, scored by P-KLD-1 against Q8_0 reference + QUANT-LOOPCHK-1. First confirm via gguf-dump what stock quantize already assigns those tensors.",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms QUANT-SHEXP-MTP-AB-1 in handoffs/active/quantization-and-low-bit.md (tq3-quantization-evaluation) preserves the required operational outcome under bounded dual-HW execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/quantization-and-low-bit.md",
          "task_id": "QUANT-SHEXP-MTP-AB-1",
          "task_text": "- [ ] **QUANT-SHEXP-MTP-AB-1** [inference] Inside GGUF-RECIPE-REFTRACES, run a bounded P-KLD-1 (vs Q8_0 reference) + QUANT-LOOPCHK-1 A/B on Qwen3.6-35B-A3B IQ4_XS and Q4_K_M forcing shexp (ffn_*_shexp) and nextn/mtp tensors (plus verifying ffn_gate_inp already protected at llama-quant.cpp:307) to F16/Q8_0 via --tensor-type vs stock llama-quantize, explicitly excluding Tenet's de-refusal SCR layer list (22-29).",
          "acceptance": "Paired P-KLD-1 + QUANT-LOOPCHK-1 JSON compares stock vs shexp/nextn-protected IQ4_XS and Q4_K_M against Q8_0 reference (reporting size delta MiB, KLD delta, and accuracy/loop metrics) with clear adopt (KLD improvement >=10% at <=2% size tax) or stop-on-futility verdict."
        }
      ]
    },
    "S1C-2": {
      "required_outcome": "Do not adopt Tenet layer selection (22-29) or install tenet-lab; if a layer-sensitivity recipe is wanted, derive layers from per-layer KLD on our reference traces and reuse only the --tensor-type override pattern.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed as knowledge-only rejection: zero GGUF evidence supports Tenet's layer list, and the reusable --tensor-type override pattern is preserved in P9. (K2 in handoffs/active/quantization-and-low-bit.md; Selection is tied to de-refusal surgery SCR; the in-repo KL proxy is random-token fake-quant (4 prompts x 32 tokens).).",
      "task_refs": []
    },
    "S1C-3": {
      "required_outcome": "Add 'pin system prompt/tool docs from eviction; account memory with shared prefix counted once' as a design constraint note in any KV-compaction handoff row; do not schedule experiments (PFXC-A4: no cache-reuse on hybrid).",
      "review_status": "closed-with-basis",
      "review_basis": "Closed as dormant design-constraint monitor: hybrid GDN PFXC-A4 constraint prevents immediate runtime experiments on Qwen3.6, while the accounting and preregistration rules are preserved durably. (M6 in handoffs/active/kv-cache-program.md; Results are on 1.5-14B dense models under vLLM prefix caching; transfer to llama.cpp hybrid Qwen3.6 is unproven.).",
      "task_refs": []
    },
    "S1C-4": {
      "required_outcome": "Audit ABBA/KLD receipts: each states device, concurrency/slot count, and an A/A same-device floor with n; add a rule that MI210-vs-EPYC comparisons are not judged against a single-device floor; verify scorers do not use global RNG.",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms EV-GREEDY-NOISE-RECEIPT-1 in handoffs/active/eval-tower-program.md (scoring-infra-standardization) preserves the required operational outcome under bounded dual-HW execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/eval-tower-program.md",
          "task_id": "EV-GREEDY-NOISE-RECEIPT-1",
          "task_text": "- [ ] **EV-GREEDY-NOISE-RECEIPT-1** [non-inference] Audit ABBA and P-KLD-1 receipt generators and eval scorers across epyc-inference-research and epyc-orchestrator so every receipt explicitly records device, concurrency/np, request_order_seed, cache_state, and same-device A/A flip-rate floor with n, codify the rule forbidding judging MI210-vs-EPYC comparisons against a single-device A/A floor (2612.01085v1 Study B: 0-0.013% same-device vs 3.8-5.0% cross-GPU), and verify scorers use local seeded RNG instances rather than global RNG state.",
          "acceptance": "Audit report + schema validator pytest pass across active ABBA/KLD receipt emitters and eval scorers, confirming required provenance fields, cross-device floor guard, and zero global random.* state mutations in benchmark scorers."
        }
      ]
    },
    "S1C-5": {
      "required_outcome": "Add a note under QUANT-LOOPCHK-1 that loop/cut-off counters can miss wrong-answer damage at 3-bit (length +3.1%, accuracy -22.5 pts); require KLD plus a small reasoning-accuracy check for 3-bit arms.",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms QUANT-LOOPCHK-QWER-ACC-1 in handoffs/active/quantization-and-low-bit.md (tq3-quantization-evaluation) preserves the required operational outcome under bounded dual-HW execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/quantization-and-low-bit.md",
          "task_id": "QUANT-LOOPCHK-QWER-ACC-1",
          "task_text": "- [ ] **QUANT-LOOPCHK-QWER-ACC-1** [non-inference] Upgrade epyc-inference-research/scripts/benchmark/quant_loopchk.py (QUANT-LOOPCHK-1) so <=3.5-bit arms require KLD plus a small reasoning-accuracy check and FLAG accuracy collapse even when generation length/cut-off stays flat (QWER 2612.01177: length +3.1% masked -22.5 pp AIME loss), inspect via gguf-dump what stock llama-quant.cpp (L307 already skips ffn_gate_inp.weight) assigns to shexp and nextn/mtp tensors on Qwen3.6-35B-A3B, and produce a ROCm gfx90a + Zen 5 AVX-512 INT3 W3G128 GEMV (GPTQ-HIP) feasibility note for LAQuant.",
          "acceptance": "pytest passes for new quant_loopchk.py 3-bit accuracy-collapse flagging (synthetic flat-length/wrong-answer fixture detected 100%), gguf-dump table documents exact stock Q4_K_M/IQ4_XS tensor types for ffn_gate_inp/shexp/nextn, and the INT3 W3G128 gfx90a/Zen5 feasibility memo is archived."
        }
      ]
    },
    "S1D-1": {
      "required_outcome": "Block coding_baseline (quarantine_only, training_admissible=false) rows from any OUR RL/distillation set until the label meaning is resolved; fetch pi_adapted_tasks.txt and harness-adapters provenance to quantify overlap (>=522 of the 531 adapter-training tasks are SWE-smith Py/Go = coding_baseline).",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms HARNESS-ULTRATERM-QUARANTINE-1 in handoffs/active/harness-program.md (agentic-serving-harness-fixes) preserves the required operational outcome under bounded dual-HW execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "HARNESS-ULTRATERM-QUARANTINE-1",
          "task_text": "- [ ] **HARNESS-ULTRATERM-QUARANTINE-1** [non-inference] Add a fail-closed data-admission guard blocking UltraTerminal coding_baseline, quarantine_only, training_admissible=false, and missing source_license_spdx rows from any EPYC RLVR/distillation ingestion (per LICENSES.md intake-3319), fetch/reconcile the UltraTerminal dataset card anomaly against harness-adapters (intake-3315), and cross-check the 9 tasksmith-* IDs in pi_adapted_tasks.txt (intake-3318) against tasksmith_gap_v1..v4 quarantine_only rows (inference-only use of Apache-2.0 adapters stays permitted).",
          "acceptance": "Data-admission guard unit tests pass (rejecting planted quarantine_only, training_admissible=false, and missing-SPDX rows 100%), and an archived JSON audit reconciles the exact overlap of the 9 tasksmith-* IDs and >=522 SWE-style IDs against UltraTerminal's dataset card."
        }
      ]
    },
    "S1D-2": {
      "required_outcome": "Adopt the per-trained-model learnability screen (mixed pass/fail over >=4-8 attempts, Wilson interval) for AutoPilot task selection; score against Qwen3.8-27B using the card source_record_json qwen_* fields rather than a shared list.",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms AP-LEARNABILITY-EFFICIENCY-GATE-1 in handoffs/active/autopilot-program.md (autopilot-program) preserves the required operational outcome under bounded dual-HW execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/autopilot-program.md",
          "task_id": "AP-LEARNABILITY-EFFICIENCY-GATE-1",
          "task_text": "- [ ] **AP-LEARNABILITY-EFFICIENCY-GATE-1** [non-inference] Implement per-trained-model learnability screening (requiring mixed pass/fail over >=4-8 attempts with Wilson interval per target model, rather than a shared cross-model task list — UltraTerminal showed only 116/466 tasks were mixed across both Qwen3.8 models) and record the efficiency-shaped reward candidate (0.1*clip(1-calls/30,0,1) + 0.2*min(1,tokens/65536) on solved rollouts) paired with a mandatory generous-budget non-regression guard (forbidding accuracy drops at >=256k/4h budgets) in AutoPilot's offline task-selection and reward-spec modules (no autonomous loop launched; respects autopilot-loop-hold).",
          "acceptance": "Unit tests in epyc-orchestrator verify per-model Wilson learnability filtering (separating Qwen3.8-27B vs sibling models), efficiency reward calculation, and fail-closed rejection of synthetic arms that gain at 1h while regressing >=1 pp at generous budget."
        }
      ]
    },
    "S1D-3": {
      "required_outcome": "Queue an efficiency-under-budget A/B on MI210 Ink2-Mini: base vs merged-Q8_0 vs base+F16-LoRA through OUR harness, reporting pass@wall-clock-budget curve, timeouts, tool calls and tokens on both-solved tasks with n, decode tok/s with threads/np/ctx shape. Do not use the +12.7-pt number as expectation.",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms INK2-NVFP4-PI-DSPARK-EVAL-1 in handoffs/active/model-evaluation-queue.md (model-evaluation-queue) preserves the required operational outcome under bounded dual-HW execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/model-evaluation-queue.md",
          "task_id": "INK2-NVFP4-PI-DSPARK-EVAL-1",
          "task_text": "- [ ] **INK2-NVFP4-PI-DSPARK-EVAL-1** [inference] Run a bounded dual-HW Inkling-2-Mini evaluation on C27-r9 (273ee24c3) / C27-r7-cpu (080508230): (1) verify NVFP4 (17.6 GB, 0.0029 KLD) vs Q8_0 (27.8 GB, 0.0030 KLD) from ggml-org/Inkling-2-Mini-GGUF on MI210 (mmvq.cu:443 vec_dot_nvfp4_q8_1) and Zen 5 E22 (arch/x86/quants.c:1113 ggml_vec_dot_nvfp4_q8_0), sizing -c 131072 / np for 48 looped layer evaluations with per-pass KV+conv cache; (2) smoke base Q8_0 vs merged Q8_0 pi-adapter (~28 GB, zero runtime LoRA penalty) vs Q8_0+F16-LoRA (27 MB, --jinja, reasoning_effort none), measure DSpark acceptance alpha (intuit/Inkling-2-Mini-dspark vs bundled drafter) with adapter active, and run a bounded efficiency-under-budget terminal-task A/B reporting pass@wall-clock-budget, timeouts, tool calls, output tokens, and tok/s.",
          "acceptance": "Paired MI210 + Zen 5 E22 JSON records (a) NVFP4 vs Q8_0 tok/s, VRAM/RAM footprint with 48-layer looped KV budget verified, and KLD parity; (b) base vs merged-Q8_0 vs F16-LoRA decode/prefill tok/s and DSpark alpha; and (c) bounded terminal-task pass@budget, timeout, tool-call, and token deltas (complete denominator; stop-on-futility if DSpark alpha drops >15% or merged Q8_0 fails to cut tool calls >=15% on both-solved tasks)."
        }
      ]
    },
    "S1D-4": {
      "required_outcome": "Record the efficiency-shaped reward (0.1*clip(1-calls/30,0,1) + 0.2*min(1,tokens/65536) on solved rollouts) as a candidate AutoPilot reward-shaping pattern, with a guard that accuracy at generous budget must not regress (the card shows -1.1/-2.2 at 256k).",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms AP-LEARNABILITY-EFFICIENCY-GATE-1 in handoffs/active/autopilot-program.md (autopilot-program) preserves the required operational outcome under bounded dual-HW execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/autopilot-program.md",
          "task_id": "AP-LEARNABILITY-EFFICIENCY-GATE-1",
          "task_text": "- [ ] **AP-LEARNABILITY-EFFICIENCY-GATE-1** [non-inference] Implement per-trained-model learnability screening (requiring mixed pass/fail over >=4-8 attempts with Wilson interval per target model, rather than a shared cross-model task list — UltraTerminal showed only 116/466 tasks were mixed across both Qwen3.8 models) and record the efficiency-shaped reward candidate (0.1*clip(1-calls/30,0,1) + 0.2*min(1,tokens/65536) on solved rollouts) paired with a mandatory generous-budget non-regression guard (forbidding accuracy drops at >=256k/4h budgets) in AutoPilot's offline task-selection and reward-spec modules (no autonomous loop launched; respects autopilot-loop-hold).",
          "acceptance": "Unit tests in epyc-orchestrator verify per-model Wilson learnability filtering (separating Qwen3.8-27B vs sibling models), efficiency reward calculation, and fail-closed rejection of synthetic arms that gain at 1h while regressing >=1 pp at generous budget."
        }
      ]
    },
    "S1D-5": {
      "required_outcome": "Adopt the fast-anything verification PATTERN (record, hold out 1/5, replay with edge cases, enable only if all match and faster per call, env kill switch) as the gate for any native hot-path replacement; do NOT run the tool with an agent on orchestrator code without sandboxed, no-network build and review.",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms ORCH-HOTPATH-PROFILE-GATE-1 in handoffs/active/routing-program.md (routing-program) preserves the required operational outcome under bounded dual-HW execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/routing-program.md",
          "task_id": "ORCH-HOTPATH-PROFILE-GATE-1",
          "task_text": "- [ ] **ORCH-HOTPATH-PROFILE-GATE-1** [non-inference] Run a profile-only cProfile scan (under nice -n 19 taskset -c 84-87; zero Rust codegen) across 2-3 pure Python routing, classifier, and trace-ingestion microbenchmarks in epyc-orchestrator/src/ (excluding TOK-BPE-TIME-1, already C++) to measure whether any Python function exceeds >=10% of request wall time, and codify fast-anything's replay+holdout verification pattern (1/5 k%5==4 holdout, edge-case parity, per-call latency win, env kill-switch, and mandatory sandboxed no-network build + human review forbidding untrusted agent-generated in-process Rust) as our native hot-path gate.",
          "acceptance": "cProfile JSON summary ranks top orchestrator Python hot spots with exact % of request wall time (GO for human-reviewed native port only if >=10% share, else stop-on-futility), and the reusable replay+holdout+kill-switch verification contract + unit test is checked into docs/ or tests/."
        }
      ]
    },
    "S1D-6": {
      "required_outcome": "Run profile-only (fast-anything scan --explain / scan with cProfile) on 2-3 pure classifier/routing microbenchmarks under nice -n 19 taskset -c 84-87 to learn whether any orchestrator Python function exceeds ~10% of a request path; no port step.",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms ORCH-HOTPATH-PROFILE-GATE-1 in handoffs/active/routing-program.md (routing-program) preserves the required operational outcome under bounded dual-HW execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/routing-program.md",
          "task_id": "ORCH-HOTPATH-PROFILE-GATE-1",
          "task_text": "- [ ] **ORCH-HOTPATH-PROFILE-GATE-1** [non-inference] Run a profile-only cProfile scan (under nice -n 19 taskset -c 84-87; zero Rust codegen) across 2-3 pure Python routing, classifier, and trace-ingestion microbenchmarks in epyc-orchestrator/src/ (excluding TOK-BPE-TIME-1, already C++) to measure whether any Python function exceeds >=10% of request wall time, and codify fast-anything's replay+holdout verification pattern (1/5 k%5==4 holdout, edge-case parity, per-call latency win, env kill-switch, and mandatory sandboxed no-network build + human review forbidding untrusted agent-generated in-process Rust) as our native hot-path gate.",
          "acceptance": "cProfile JSON summary ranks top orchestrator Python hot spots with exact % of request wall time (GO for human-reviewed native port only if >=10% share, else stop-on-futility), and the reusable replay+holdout+kill-switch verification contract + unit test is checked into docs/ or tests/."
        }
      ]
    },
    "S1D-7": {
      "required_outcome": "Offline replay study: from existing orchestrator/AutoPilot tool traces compute (a) tool-time share of episode wall time, (b) fraction of READ_ONLY calls whose result is contained in an earlier wider result (cross-turn pool+containment hit rate). Gate any runtime work on share >=10% and containment hit >=30%.",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms HARNESS-TOOLWAIT-CONTAINMENT-STUDY-1 in handoffs/active/harness-program.md (repl-turn-efficiency) preserves the required operational outcome under bounded dual-HW execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "HARNESS-TOOLWAIT-CONTAINMENT-STUDY-1",
          "task_text": "- [ ] **HARNESS-TOOLWAIT-CONTAINMENT-STUDY-1** [non-inference] Run an offline replay study over retained epyc-orchestrator and AutoPilot REPL/MCP tool traces (src/trace/store.py, src/registry/tool_registry.py::SideEffect.READ_ONLY) measuring (a) tool-wait share of episode wall time, (b) fraction of SideEffect.READ_ONLY calls satisfied by an earlier wider read without intervening mutation (cross-turn containment hit rate), and (c) top-3 idempotent prefetch hit rate and MI210 decode-bandwidth cost accounting, producing the read-only allowlist & experiment spec gating M5 (containment cache requires tool_share >=10% & hit_rate >=30%; SPORK prefix fork requires tool_share >=15%).",
          "acceptance": "Offline replay JSON (complete denominator across retained orchestrator/AutoPilot episodes) reports exact tool-wait share %, READ_ONLY containment hit rate %, and projected shared-MI210 decode cost, with explicit GO/NO-GO gate verdicts for M5 containment cache and SPORK/Speculative-Actions."
        }
      ]
    },
    "S1D-8": {
      "required_outcome": "If S1D-7 passes, prototype only the probe-free subset (containment cache between context.py:_invoke_tool and ToolRegistry.invoke, admitting only side_effects==read_only, epoch-invalidated on any other effect) with byte-for-byte transcript lockstep vs serial on replayed traces.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed as dormant monitor: offline measurement is active in P16, Inkling-2-Mini GGUF evaluation is active in P14, and remaining runtime/doc steps wait on explicit measured gates. (M5 in handoffs/active/harness-program.md; Containment losslessness depends on reproducible observations; our tools must be proven deterministic first.).",
      "task_refs": []
    },
    "S2A-1": {
      "required_outcome": "Record that Loom gfx90a is Focused-correctness / Baseline-performance; do not plan an MI210 Loom port until a per-model overview shows LLM decode numbers on gfx90a",
      "review_status": "closed-with-basis",
      "review_basis": "Closed as dormant monitor: immediate driver/witness probe is active in P2, while full Loom MI210 serving and kv_rows conversion lack upstream gfx90a artifacts / fork plumbing today. (M1 in handoffs/active/rocm-kernel-authoring.md; Targets page rates gfx90a below CDNA 3/4; README gives no LLM benchmarks).",
      "task_refs": []
    },
    "S2A-2": {
      "required_outcome": "Check whether a ROCm INT3 W3G128 GEMV exists or is cheap to port from the GPTQ kernel before any MI210 LAQuant-style W3 serving test",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms QUANT-LOOPCHK-QWER-ACC-1 in handoffs/active/quantization-and-low-bit.md (tq3-quantization-evaluation) preserves the required operational outcome under bounded dual-HW execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/quantization-and-low-bit.md",
          "task_id": "QUANT-LOOPCHK-QWER-ACC-1",
          "task_text": "- [ ] **QUANT-LOOPCHK-QWER-ACC-1** [non-inference] Upgrade epyc-inference-research/scripts/benchmark/quant_loopchk.py (QUANT-LOOPCHK-1) so <=3.5-bit arms require KLD plus a small reasoning-accuracy check and FLAG accuracy collapse even when generation length/cut-off stays flat (QWER 2612.01177: length +3.1% masked -22.5 pp AIME loss), inspect via gguf-dump what stock llama-quant.cpp (L307 already skips ffn_gate_inp.weight) assigns to shexp and nextn/mtp tensors on Qwen3.6-35B-A3B, and produce a ROCm gfx90a + Zen 5 AVX-512 INT3 W3G128 GEMV (GPTQ-HIP) feasibility note for LAQuant.",
          "acceptance": "pytest passes for new quant_loopchk.py 3-bit accuracy-collapse flagging (synthetic flat-length/wrong-answer fixture detected 100%), gguf-dump table documents exact stock Q4_K_M/IQ4_XS tensor types for ffn_gate_inp/shexp/nextn, and the INT3 W3G128 gfx90a/Zen5 feasibility memo is archived."
        }
      ]
    },
    "S2A-3": {
      "required_outcome": "Watch for code release of LAQuant (currently blind_review) and re-evaluate",
      "review_status": "closed-with-basis",
      "review_basis": "Closed as dormant monitor: immediate transferable kernel feasibility and accuracy-gate work are in P8; remaining LAQuant/QWER follow-ons await upstream code/kvq publication. (M4 in handoffs/active/quantization-and-low-bit.md; Not reproducible without code; CC BY-NC-ND license).",
      "task_refs": []
    },
    "S2A-4": {
      "required_outcome": "Treat the +16.7pt branch-sensitivity KV allocation as a hypothesis for low-bit KV work; revisit only when the kvq run reports",
      "review_status": "closed-with-basis",
      "review_basis": "Closed as dormant monitor: immediate transferable kernel feasibility and accuracy-gate work are in P8; remaining LAQuant/QWER follow-ons await upstream code/kvq publication. (M4 in handoffs/active/quantization-and-low-bit.md; Exploratory, single 4B model, wide CI; main kvq experiment unrun).",
      "task_refs": []
    },
    "S2A-5": {
      "required_outcome": "Read arXiv 2611.19230 for archive-only memory design before the next AKX loop revision",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms AKX-EVALRATE-LINEAGE-1 in handoffs/active/autokernel-akx-program.md (autokernel-cross-workload-keep-gate) preserves the required operational outcome under bounded dual-HW execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "AKX-EVALRATE-LINEAGE-1",
          "task_text": "- [ ] **AKX-EVALRATE-LINEAGE-1** [non-inference] Extend epyc-inference-research/scripts/kernel_rnd/autokernel/qd_niche_archive.py (506ed2fbc) with evaluated-candidates/hour and lock-wait throughput telemetry as the primary scaling metric before widening agent parallelism, plus explicit parent_id lineage links, one-direction-per-child mutation prompts, correct-but-slower stepping-stone retention, and strict external correctness oracles outside the proposing LLM.",
          "acceptance": "pytest tests/test_akx_qd_niche_archive.py passes with new eval-rate, lock-wait, parent_id lineage, stepping-stone retention, and external-oracle fixtures, and offline replay over retained data/c26-campaign-20261130 logs emits evaluated-candidates/hour and lineage-depth JSON with zero GPU usage."
        }
      ]
    },
    "S2B-1": {
      "required_outcome": "Fetch UltraTerminal dataset card (not the harness-adapters card) to settle the coding_baseline quarantine_only anomaly",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms HARNESS-ULTRATERM-QUARANTINE-1 in handoffs/active/harness-program.md (agentic-serving-harness-fixes) preserves the required operational outcome under bounded dual-HW execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "HARNESS-ULTRATERM-QUARANTINE-1",
          "task_text": "- [ ] **HARNESS-ULTRATERM-QUARANTINE-1** [non-inference] Add a fail-closed data-admission guard blocking UltraTerminal coding_baseline, quarantine_only, training_admissible=false, and missing source_license_spdx rows from any EPYC RLVR/distillation ingestion (per LICENSES.md intake-3319), fetch/reconcile the UltraTerminal dataset card anomaly against harness-adapters (intake-3315), and cross-check the 9 tasksmith-* IDs in pi_adapted_tasks.txt (intake-3318) against tasksmith_gap_v1..v4 quarantine_only rows (inference-only use of Apache-2.0 adapters stays permitted).",
          "acceptance": "Data-admission guard unit tests pass (rejecting planted quarantine_only, training_admissible=false, and missing-SPDX rows 100%), and an archived JSON audit reconciles the exact overlap of the 9 tasksmith-* IDs and >=522 SWE-style IDs against UltraTerminal's dataset card."
        }
      ]
    },
    "S2B-2": {
      "required_outcome": "Cross-check 9 tasksmith-* IDs in pi_adapted_tasks.txt against tasksmith_gap_v1..v4 quarantine_only rows",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms HARNESS-ULTRATERM-QUARANTINE-1 in handoffs/active/harness-program.md (agentic-serving-harness-fixes) preserves the required operational outcome under bounded dual-HW execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "HARNESS-ULTRATERM-QUARANTINE-1",
          "task_text": "- [ ] **HARNESS-ULTRATERM-QUARANTINE-1** [non-inference] Add a fail-closed data-admission guard blocking UltraTerminal coding_baseline, quarantine_only, training_admissible=false, and missing source_license_spdx rows from any EPYC RLVR/distillation ingestion (per LICENSES.md intake-3319), fetch/reconcile the UltraTerminal dataset card anomaly against harness-adapters (intake-3315), and cross-check the 9 tasksmith-* IDs in pi_adapted_tasks.txt (intake-3318) against tasksmith_gap_v1..v4 quarantine_only rows (inference-only use of Apache-2.0 adapters stays permitted).",
          "acceptance": "Data-admission guard unit tests pass (rejecting planted quarantine_only, training_admissible=false, and missing-SPDX rows 100%), and an archived JSON audit reconciles the exact overlap of the 9 tasksmith-* IDs and >=522 SWE-style IDs against UltraTerminal's dataset card."
        }
      ]
    },
    "S2B-3": {
      "required_outcome": "Smoke-test F16 LoRA GGUF + Q8_0 base on MI210 via ROCm llama.cpp, then measure alpha for DSpark with adapter active",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms INK2-NVFP4-PI-DSPARK-EVAL-1 in handoffs/active/model-evaluation-queue.md (model-evaluation-queue) preserves the required operational outcome under bounded dual-HW execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/model-evaluation-queue.md",
          "task_id": "INK2-NVFP4-PI-DSPARK-EVAL-1",
          "task_text": "- [ ] **INK2-NVFP4-PI-DSPARK-EVAL-1** [inference] Run a bounded dual-HW Inkling-2-Mini evaluation on C27-r9 (273ee24c3) / C27-r7-cpu (080508230): (1) verify NVFP4 (17.6 GB, 0.0029 KLD) vs Q8_0 (27.8 GB, 0.0030 KLD) from ggml-org/Inkling-2-Mini-GGUF on MI210 (mmvq.cu:443 vec_dot_nvfp4_q8_1) and Zen 5 E22 (arch/x86/quants.c:1113 ggml_vec_dot_nvfp4_q8_0), sizing -c 131072 / np for 48 looped layer evaluations with per-pass KV+conv cache; (2) smoke base Q8_0 vs merged Q8_0 pi-adapter (~28 GB, zero runtime LoRA penalty) vs Q8_0+F16-LoRA (27 MB, --jinja, reasoning_effort none), measure DSpark acceptance alpha (intuit/Inkling-2-Mini-dspark vs bundled drafter) with adapter active, and run a bounded efficiency-under-budget terminal-task A/B reporting pass@wall-clock-budget, timeouts, tool calls, output tokens, and tok/s.",
          "acceptance": "Paired MI210 + Zen 5 E22 JSON records (a) NVFP4 vs Q8_0 tok/s, VRAM/RAM footprint with 48-layer looped KV budget verified, and KLD parity; (b) base vs merged-Q8_0 vs F16-LoRA decode/prefill tok/s and DSpark alpha; and (c) bounded terminal-task pass@budget, timeout, tool-call, and token deltas (complete denominator; stop-on-futility if DSpark alpha drops >15% or merged Q8_0 fails to cut tool calls >=15% on both-solved tasks)."
        }
      ]
    },
    "S2B-4": {
      "required_outcome": "Download 10 eval_flash_full JSONL (~44.7 MB) and inspect schema for paired T1/T2 re-scoring on EPYC",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms LOOPED-FLASH-RESCORE-AND-PORT-NOTE-1 in handoffs/active/speculative-decoding.md (dflash2-block-drafter-experimental-build) preserves the required operational outcome under bounded dual-HW execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "LOOPED-FLASH-RESCORE-AND-PORT-NOTE-1",
          "task_text": "- [ ] **LOOPED-FLASH-RESCORE-AND-PORT-NOTE-1** [non-inference] Download and offline re-score the 10 paired T1/T2 JSONL files (~44.7 MB, including LFS livecodebench_v6_T1.jsonl) from alesha-pro/Looped-Qwen3.8-Flash-Next eval_flash_full on EPYC CPU (computing exact paired bootstrap CIs, tokens/answer, thinking-on vs Direct deltas), and write a llama.cpp-experimental port-cost design note covering virtual layer IDs for core [16..31] with (T-1)*12 GDN + (T-1)*4 QSA isolated state slots, per-(pass,layer) LoRA dispatch, HCWorkspaceEntry/HCCrossPassMixer ops, spec-decode rollback across extra slots, mode-gated T (Direct forces T=1), and overlap with LOOPED-QWEN38-K0-SMOKE.",
          "acceptance": "Offline re-score JSON (complete denominator across all 5 suites, paired McNemar/bootstrap CIs and token-length deltas) and the bounded llama.cpp port-cost design note are archived under docs/ or research/deep-dives/ with zero GPU usage and explicit GO/PARK input to M3."
        }
      ]
    },
    "S2C-1": {
      "required_outcome": "A/A determinism probe: VLLM_BATCH_INVARIANT=1 on MI210 vLLM with Qwen3-30B-A3B; measure tok/s tax at np=1/4/8 vs default",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms MI210-BATCH-INVARIANCE-PROBE-1 in handoffs/active/autokernel-loop.md (autokernel-research-loop) preserves the required operational outcome under bounded dual-HW execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-loop.md",
          "task_id": "MI210-BATCH-INVARIANCE-PROBE-1",
          "task_text": "- [ ] **MI210-BATCH-INVARIANCE-PROBE-1** [inference] Run a bounded A/A determinism and throughput-tax probe of VLLM_BATCH_INVARIANT=1 on MI210 gfx90a (officially supported upstream per intake-3325) with Qwen3-30B-A3B / served MoE target at np=1, 4, and 8 vs default serving, benchmarking the deterministic A/A flip floor and batch-invariance tok/s overhead as a reference for GGML-DETERMINISTIC-KNOB.",
          "acceptance": "Paired MI210 JSON (with rocm-smi clocks/power-cap, request-order permutations, n>=3 repeats per np in {1,4,8}) records byte/token flip rate and tok/s overhead % for VLLM_BATCH_INVARIANT=1 vs default, with clear recommendation on whether deterministic eval mode is viable for KLD/ABBA gates."
        }
      ]
    },
    "S2C-2": {
      "required_outcome": "Measure tool-wait fraction on orchestrator REPL/MCP traces before any speculative-tool work",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms HARNESS-TOOLWAIT-CONTAINMENT-STUDY-1 in handoffs/active/harness-program.md (repl-turn-efficiency) preserves the required operational outcome under bounded dual-HW execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "HARNESS-TOOLWAIT-CONTAINMENT-STUDY-1",
          "task_text": "- [ ] **HARNESS-TOOLWAIT-CONTAINMENT-STUDY-1** [non-inference] Run an offline replay study over retained epyc-orchestrator and AutoPilot REPL/MCP tool traces (src/trace/store.py, src/registry/tool_registry.py::SideEffect.READ_ONLY) measuring (a) tool-wait share of episode wall time, (b) fraction of SideEffect.READ_ONLY calls satisfied by an earlier wider read without intervening mutation (cross-turn containment hit rate), and (c) top-3 idempotent prefetch hit rate and MI210 decode-bandwidth cost accounting, producing the read-only allowlist & experiment spec gating M5 (containment cache requires tool_share >=10% & hit_rate >=30%; SPORK prefix fork requires tool_share >=15%).",
          "acceptance": "Offline replay JSON (complete denominator across retained orchestrator/AutoPilot episodes) reports exact tool-wait share %, READ_ONLY containment hit rate %, and projected shared-MI210 decode cost, with explicit GO/NO-GO gate verdicts for M5 containment cache and SPORK/Speculative-Actions."
        }
      ]
    },
    "S2C-3": {
      "required_outcome": "Design note: llama.cpp slot-copy prefix fork + confidence-gated tool-name probe (SPORK D1/D2) for EPYC orchestrator",
      "review_status": "closed-with-basis",
      "review_basis": "Closed as dormant monitor: offline measurement is active in P16, Inkling-2-Mini GGUF evaluation is active in P14, and remaining runtime/doc steps wait on explicit measured gates. (M5 in handoffs/active/harness-program.md; training-free; no draft model needed).",
      "task_refs": []
    },
    "S2C-4": {
      "required_outcome": "Adopt shared-prefix-exempt rule in any KV eviction experiment; copy PREREGISTRATION.md + same-GPU pairing pattern",
      "review_status": "closed-with-basis",
      "review_basis": "Closed as dormant design-constraint monitor: hybrid GDN PFXC-A4 constraint prevents immediate runtime experiments on Qwen3.6, while the accounting and preregistration rules are preserved durably. (M6 in handoffs/active/kv-cache-program.md; agent sessions share system+tool prefix).",
      "task_refs": []
    },
    "S3A-1": {
      "required_outcome": "Add a read-only-tool allowlist and prefetch-speculation experiment spec for orchestrator MCP/REPL calls (top-3 branches, commit-on-match)",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms HARNESS-TOOLWAIT-CONTAINMENT-STUDY-1 in handoffs/active/harness-program.md (repl-turn-efficiency) preserves the required operational outcome under bounded dual-HW execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "HARNESS-TOOLWAIT-CONTAINMENT-STUDY-1",
          "task_text": "- [ ] **HARNESS-TOOLWAIT-CONTAINMENT-STUDY-1** [non-inference] Run an offline replay study over retained epyc-orchestrator and AutoPilot REPL/MCP tool traces (src/trace/store.py, src/registry/tool_registry.py::SideEffect.READ_ONLY) measuring (a) tool-wait share of episode wall time, (b) fraction of SideEffect.READ_ONLY calls satisfied by an earlier wider read without intervening mutation (cross-turn containment hit rate), and (c) top-3 idempotent prefetch hit rate and MI210 decode-bandwidth cost accounting, producing the read-only allowlist & experiment spec gating M5 (containment cache requires tool_share >=10% & hit_rate >=30%; SPORK prefix fork requires tool_share >=15%).",
          "acceptance": "Offline replay JSON (complete denominator across retained orchestrator/AutoPilot episodes) reports exact tool-wait share %, READ_ONLY containment hit rate %, and projected shared-MI210 decode cost, with explicit GO/NO-GO gate verdicts for M5 containment cache and SPORK/Speculative-Actions."
        }
      ]
    },
    "S3A-2": {
      "required_outcome": "Measure PARD-adapted draft vs current dflash/MTP acceptance (alpha) on MI210 at our np/ctx before any adoption",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms SPEC-PARD-ALPHA-CPU-CHECK-1 in handoffs/active/speculative-decoding.md (speculative-decoding-mtp-refresh) preserves the required operational outcome under bounded dual-HW execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "SPEC-PARD-ALPHA-CPU-CHECK-1",
          "task_text": "- [ ] **SPEC-PARD-ALPHA-CPU-CHECK-1** [inference] Measure token acceptance (alpha) of AMD-AGI/PARD checkpoints (PARD-Qwen3-0.6B / PARD2-Qwen3-8B, intake-3332) against our Qwen3 targets offline on EPYC CPU (comparing directly against incumbent DFlash2 alpha ~0.80 / MTP at our np/ctx) before any GPU or llama.cpp port work, and check whether AMD-AGI/PARD's vLLM parallel_draft_model plugin builds cleanly on ROCm 6.2 / gfx90a (upstream only lists a rocm6.3.2 Docker image).",
          "acceptance": "Offline CPU acceptance JSON reports exact PARD alpha across K in {4,8,12,16} vs DFlash2/MTP baseline on frozen prompts (complete denominator) plus ROCm 6.2 build-check log, with clear GO (alpha competitive within 10% of DFlash2 at K>=8 and ROCm 6.2 feasible) or stop-on-futility verdict."
        }
      ]
    },
    "S3A-3": {
      "required_outcome": "Check host glibc >= 2.39 and run loom-run --list_drivers in an isolated venv to learn whether gfx90a/amdgpu driver is usable",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms AKX-LOOM-GFX90A-WITNESS-1 in handoffs/active/rocm-kernel-authoring.md (agentic-rocm-kernel-authoring) preserves the required operational outcome under bounded dual-HW execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/rocm-kernel-authoring.md",
          "task_id": "AKX-LOOM-GFX90A-WITNESS-1",
          "task_text": "- [ ] **AKX-LOOM-GFX90A-WITNESS-1** [non-inference] Install ROCm/hrx-system Loom (5fbb30ba) into an isolated Python 3.12+ venv on our verified glibc 2.39 host, run loom-run --list_drivers (checking amdgpu/gfx90a and x86:znver5 availability without touching the GPU benchmark queue), and compile a reference wave64 reduction + bf16 MFMA witness kernel to compare emitted gfx90a DPP/ds_swizzle ISA against AKX-WAVE64-REDUCE-CODEGEN.",
          "acceptance": "Isolated-venv probe JSON records exact host glibc/driver enumeration (loom-run --list_drivers), x86:znver5 target availability, and side-by-side gfx90a ISA disassembly (s_waitcnt, DPP/ds_swizzle, MFMA contracts) vs AKX-WAVE64-REDUCE-CODEGEN with zero GPU serving claims or queue impact."
        }
      ]
    },
    "S3A-4": {
      "required_outcome": "Optional smoke: loom-fetch + loom-serve tiny-text on amdgpu, only after GPU queue is empty",
      "review_status": "closed-with-basis",
      "review_basis": "Closed as dormant monitor: immediate driver/witness probe is active in P2, while full Loom MI210 serving and kv_rows conversion lack upstream gfx90a artifacts / fork plumbing today. (M1 in handoffs/active/rocm-kernel-authoring.md; Demo-scale models only; do not touch queue).",
      "task_refs": []
    },
    "S3B-1": {
      "required_outcome": "MI210 smoke: llama.cpp (ROCm build, gfx90a) load ggml-org Inkling-2-Mini Q8_0 (27.8 GB) + F16 LoRA with --jinja, reasoning_effort none, -c 131072; record decode/prefill tok/s and KV size with n/threads/ctx stated",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms INK2-NVFP4-PI-DSPARK-EVAL-1 in handoffs/active/model-evaluation-queue.md (model-evaluation-queue) preserves the required operational outcome under bounded dual-HW execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/model-evaluation-queue.md",
          "task_id": "INK2-NVFP4-PI-DSPARK-EVAL-1",
          "task_text": "- [ ] **INK2-NVFP4-PI-DSPARK-EVAL-1** [inference] Run a bounded dual-HW Inkling-2-Mini evaluation on C27-r9 (273ee24c3) / C27-r7-cpu (080508230): (1) verify NVFP4 (17.6 GB, 0.0029 KLD) vs Q8_0 (27.8 GB, 0.0030 KLD) from ggml-org/Inkling-2-Mini-GGUF on MI210 (mmvq.cu:443 vec_dot_nvfp4_q8_1) and Zen 5 E22 (arch/x86/quants.c:1113 ggml_vec_dot_nvfp4_q8_0), sizing -c 131072 / np for 48 looped layer evaluations with per-pass KV+conv cache; (2) smoke base Q8_0 vs merged Q8_0 pi-adapter (~28 GB, zero runtime LoRA penalty) vs Q8_0+F16-LoRA (27 MB, --jinja, reasoning_effort none), measure DSpark acceptance alpha (intuit/Inkling-2-Mini-dspark vs bundled drafter) with adapter active, and run a bounded efficiency-under-budget terminal-task A/B reporting pass@wall-clock-budget, timeouts, tool calls, output tokens, and tok/s.",
          "acceptance": "Paired MI210 + Zen 5 E22 JSON records (a) NVFP4 vs Q8_0 tok/s, VRAM/RAM footprint with 48-layer looped KV budget verified, and KLD parity; (b) base vs merged-Q8_0 vs F16-LoRA decode/prefill tok/s and DSpark alpha; and (c) bounded terminal-task pass@budget, timeout, tool-call, and token deltas (complete denominator; stop-on-futility if DSpark alpha drops >15% or merged Q8_0 fails to cut tool calls >=15% on both-solved tasks)."
        }
      ]
    },
    "S3B-2": {
      "required_outcome": "Run pi-adapter A/B through llama.cpp (Q8_0+LoRA vs Q8_0 alone) on a small terminal-task subset to check the GGUF reproduces vLLM-reported gains",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms INK2-NVFP4-PI-DSPARK-EVAL-1 in handoffs/active/model-evaluation-queue.md (model-evaluation-queue) preserves the required operational outcome under bounded dual-HW execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/model-evaluation-queue.md",
          "task_id": "INK2-NVFP4-PI-DSPARK-EVAL-1",
          "task_text": "- [ ] **INK2-NVFP4-PI-DSPARK-EVAL-1** [inference] Run a bounded dual-HW Inkling-2-Mini evaluation on C27-r9 (273ee24c3) / C27-r7-cpu (080508230): (1) verify NVFP4 (17.6 GB, 0.0029 KLD) vs Q8_0 (27.8 GB, 0.0030 KLD) from ggml-org/Inkling-2-Mini-GGUF on MI210 (mmvq.cu:443 vec_dot_nvfp4_q8_1) and Zen 5 E22 (arch/x86/quants.c:1113 ggml_vec_dot_nvfp4_q8_0), sizing -c 131072 / np for 48 looped layer evaluations with per-pass KV+conv cache; (2) smoke base Q8_0 vs merged Q8_0 pi-adapter (~28 GB, zero runtime LoRA penalty) vs Q8_0+F16-LoRA (27 MB, --jinja, reasoning_effort none), measure DSpark acceptance alpha (intuit/Inkling-2-Mini-dspark vs bundled drafter) with adapter active, and run a bounded efficiency-under-budget terminal-task A/B reporting pass@wall-clock-budget, timeouts, tool calls, output tokens, and tok/s.",
          "acceptance": "Paired MI210 + Zen 5 E22 JSON records (a) NVFP4 vs Q8_0 tok/s, VRAM/RAM footprint with 48-layer looped KV budget verified, and KLD parity; (b) base vs merged-Q8_0 vs F16-LoRA decode/prefill tok/s and DSpark alpha; and (c) bounded terminal-task pass@budget, timeout, tool-call, and token deltas (complete denominator; stop-on-futility if DSpark alpha drops >15% or merged Q8_0 fails to cut tool calls >=15% on both-solved tasks)."
        }
      ]
    },
    "S3B-3": {
      "required_outcome": "Check whether our llama.cpp/ik builds execute NVFP4 tensors on gfx90a (no native FP4) and on Zen5 AVX-512; compare NVFP4 vs Q8_0 speed at equal KLD (0.0029 vs 0.0030)",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms INK2-NVFP4-PI-DSPARK-EVAL-1 in handoffs/active/model-evaluation-queue.md (model-evaluation-queue) preserves the required operational outcome under bounded dual-HW execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/model-evaluation-queue.md",
          "task_id": "INK2-NVFP4-PI-DSPARK-EVAL-1",
          "task_text": "- [ ] **INK2-NVFP4-PI-DSPARK-EVAL-1** [inference] Run a bounded dual-HW Inkling-2-Mini evaluation on C27-r9 (273ee24c3) / C27-r7-cpu (080508230): (1) verify NVFP4 (17.6 GB, 0.0029 KLD) vs Q8_0 (27.8 GB, 0.0030 KLD) from ggml-org/Inkling-2-Mini-GGUF on MI210 (mmvq.cu:443 vec_dot_nvfp4_q8_1) and Zen 5 E22 (arch/x86/quants.c:1113 ggml_vec_dot_nvfp4_q8_0), sizing -c 131072 / np for 48 looped layer evaluations with per-pass KV+conv cache; (2) smoke base Q8_0 vs merged Q8_0 pi-adapter (~28 GB, zero runtime LoRA penalty) vs Q8_0+F16-LoRA (27 MB, --jinja, reasoning_effort none), measure DSpark acceptance alpha (intuit/Inkling-2-Mini-dspark vs bundled drafter) with adapter active, and run a bounded efficiency-under-budget terminal-task A/B reporting pass@wall-clock-budget, timeouts, tool calls, output tokens, and tok/s.",
          "acceptance": "Paired MI210 + Zen 5 E22 JSON records (a) NVFP4 vs Q8_0 tok/s, VRAM/RAM footprint with 48-layer looped KV budget verified, and KLD parity; (b) base vs merged-Q8_0 vs F16-LoRA decode/prefill tok/s and DSpark alpha; and (c) bounded terminal-task pass@budget, timeout, tool-call, and token deltas (complete denominator; stop-on-futility if DSpark alpha drops >15% or merged Q8_0 fails to cut tool calls >=15% on both-solved tasks)."
        }
      ]
    },
    "S3B-4": {
      "required_outcome": "Budget KV for looped architecture (48 layer evaluations, per-pass KV+conv cache) when sizing ctx/np on MI210",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms INK2-NVFP4-PI-DSPARK-EVAL-1 in handoffs/active/model-evaluation-queue.md (model-evaluation-queue) preserves the required operational outcome under bounded dual-HW execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/model-evaluation-queue.md",
          "task_id": "INK2-NVFP4-PI-DSPARK-EVAL-1",
          "task_text": "- [ ] **INK2-NVFP4-PI-DSPARK-EVAL-1** [inference] Run a bounded dual-HW Inkling-2-Mini evaluation on C27-r9 (273ee24c3) / C27-r7-cpu (080508230): (1) verify NVFP4 (17.6 GB, 0.0029 KLD) vs Q8_0 (27.8 GB, 0.0030 KLD) from ggml-org/Inkling-2-Mini-GGUF on MI210 (mmvq.cu:443 vec_dot_nvfp4_q8_1) and Zen 5 E22 (arch/x86/quants.c:1113 ggml_vec_dot_nvfp4_q8_0), sizing -c 131072 / np for 48 looped layer evaluations with per-pass KV+conv cache; (2) smoke base Q8_0 vs merged Q8_0 pi-adapter (~28 GB, zero runtime LoRA penalty) vs Q8_0+F16-LoRA (27 MB, --jinja, reasoning_effort none), measure DSpark acceptance alpha (intuit/Inkling-2-Mini-dspark vs bundled drafter) with adapter active, and run a bounded efficiency-under-budget terminal-task A/B reporting pass@wall-clock-budget, timeouts, tool calls, output tokens, and tok/s.",
          "acceptance": "Paired MI210 + Zen 5 E22 JSON records (a) NVFP4 vs Q8_0 tok/s, VRAM/RAM footprint with 48-layer looped KV budget verified, and KLD parity; (b) base vs merged-Q8_0 vs F16-LoRA decode/prefill tok/s and DSpark alpha; and (c) bounded terminal-task pass@budget, timeout, tool-call, and token deltas (complete denominator; stop-on-futility if DSpark alpha drops >15% or merged Q8_0 fails to cut tool calls >=15% on both-solved tasks)."
        }
      ]
    },
    "S3B-5": {
      "required_outcome": "No new entry: agentic-coding-envs is byte-identical to intake-3315 (harness-adapters); skip duplicate mint",
      "review_status": "closed-with-basis",
      "review_basis": "Closed as knowledge-only deduplication record: already discharged during Stage 2. (K3 in handoffs/active/harness-program.md; Same raw_sha256; submitted URL aliases to harness-adapters.).",
      "task_refs": []
    },
    "S4A-1": {
      "required_outcome": "Measure PARD-Qwen3-0.6B / PARD2-Qwen3-8B acceptance (alpha) against our Qwen3 targets offline on CPU before any GPU or llama.cpp port work",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms SPEC-PARD-ALPHA-CPU-CHECK-1 in handoffs/active/speculative-decoding.md (speculative-decoding-mtp-refresh) preserves the required operational outcome under bounded dual-HW execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "SPEC-PARD-ALPHA-CPU-CHECK-1",
          "task_text": "- [ ] **SPEC-PARD-ALPHA-CPU-CHECK-1** [inference] Measure token acceptance (alpha) of AMD-AGI/PARD checkpoints (PARD-Qwen3-0.6B / PARD2-Qwen3-8B, intake-3332) against our Qwen3 targets offline on EPYC CPU (comparing directly against incumbent DFlash2 alpha ~0.80 / MTP at our np/ctx) before any GPU or llama.cpp port work, and check whether AMD-AGI/PARD's vLLM parallel_draft_model plugin builds cleanly on ROCm 6.2 / gfx90a (upstream only lists a rocm6.3.2 Docker image).",
          "acceptance": "Offline CPU acceptance JSON reports exact PARD alpha across K in {4,8,12,16} vs DFlash2/MTP baseline on frozen prompts (complete denominator) plus ROCm 6.2 build-check log, with clear GO (alpha competitive within 10% of DFlash2 at K>=8 and ROCm 6.2 feasible) or stop-on-futility verdict."
        }
      ]
    },
    "S4A-2": {
      "required_outcome": "Check vLLM ROCm 6.2/gfx90a feasibility of parallel_draft_model before relying on it",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms SPEC-PARD-ALPHA-CPU-CHECK-1 in handoffs/active/speculative-decoding.md (speculative-decoding-mtp-refresh) preserves the required operational outcome under bounded dual-HW execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "SPEC-PARD-ALPHA-CPU-CHECK-1",
          "task_text": "- [ ] **SPEC-PARD-ALPHA-CPU-CHECK-1** [inference] Measure token acceptance (alpha) of AMD-AGI/PARD checkpoints (PARD-Qwen3-0.6B / PARD2-Qwen3-8B, intake-3332) against our Qwen3 targets offline on EPYC CPU (comparing directly against incumbent DFlash2 alpha ~0.80 / MTP at our np/ctx) before any GPU or llama.cpp port work, and check whether AMD-AGI/PARD's vLLM parallel_draft_model plugin builds cleanly on ROCm 6.2 / gfx90a (upstream only lists a rocm6.3.2 Docker image).",
          "acceptance": "Offline CPU acceptance JSON reports exact PARD alpha across K in {4,8,12,16} vs DFlash2/MTP baseline on frozen prompts (complete denominator) plus ROCm 6.2 build-check log, with clear GO (alpha competitive within 10% of DFlash2 at K>=8 and ROCm 6.2 feasible) or stop-on-futility verdict."
        }
      ]
    },
    "S4A-3": {
      "required_outcome": "Record Loom as not applicable to gfx90a; keep only the roofline-% and +-3% tie-margin reporting convention as methodology reference",
      "review_status": "closed-with-basis",
      "review_basis": "Closed as dormant monitor: immediate driver/witness probe is active in P2, while full Loom MI210 serving and kv_rows conversion lack upstream gfx90a artifacts / fork plumbing today. (M1 in handoffs/active/rocm-kernel-authoring.md; Artifacts only for gfx1151/gfx1201.).",
      "task_refs": []
    },
    "S4A-4": {
      "required_outcome": "Track harness-specific RL adapters as evidence for tool-call-count reduction; do not adopt",
      "review_status": "closed-with-basis",
      "review_basis": "Closed as dormant monitor: offline measurement is active in P16, Inkling-2-Mini GGUF evaluation is active in P14, and remaining runtime/doc steps wait on explicit measured gates. (M5 in handoffs/active/harness-program.md; Accuracy gains within CI; requires Inkling-2-Mini + nightly vLLM + B300-class training.).",
      "task_refs": []
    },
    "S4A-5": {
      "required_outcome": "Read packages/coding-agent/docs for the exact built-in tool list if agent-harness comparison is needed",
      "review_status": "closed-with-basis",
      "review_basis": "Closed as dormant monitor: offline measurement is active in P16, Inkling-2-Mini GGUF evaluation is active in P14, and remaining runtime/doc steps wait on explicit measured gates. (M5 in handoffs/active/harness-program.md; README lacks the tool surface.).",
      "task_refs": []
    }
  },
  "proposed_tasks": [
    {
      "owner": "handoffs/active/autokernel-akx-program.md",
      "task_text": "- [ ] **AKX-EVALRATE-LINEAGE-1** [non-inference] Extend epyc-inference-research/scripts/kernel_rnd/autokernel/qd_niche_archive.py (506ed2fbc) with evaluated-candidates/hour and lock-wait throughput telemetry as the primary scaling metric before widening agent parallelism, plus explicit parent_id lineage links, one-direction-per-child mutation prompts, correct-but-slower stepping-stone retention, and strict external correctness oracles outside the proposing LLM."
    },
    {
      "owner": "handoffs/active/rocm-kernel-authoring.md",
      "task_text": "- [ ] **AKX-LOOM-GFX90A-WITNESS-1** [non-inference] Install ROCm/hrx-system Loom (5fbb30ba) into an isolated Python 3.12+ venv on our verified glibc 2.39 host, run loom-run --list_drivers (checking amdgpu/gfx90a and x86:znver5 availability without touching the GPU benchmark queue), and compile a reference wave64 reduction + bf16 MFMA witness kernel to compare emitted gfx90a DPP/ds_swizzle ISA against AKX-WAVE64-REDUCE-CODEGEN."
    },
    {
      "owner": "handoffs/active/rocm-kernel-authoring.md",
      "task_text": "- [ ] **MMVQ-GCN-NWARPS-NONQ8-1** [inference] Run a bounded paired ABBA microbenchmark on MI210 gfx90a (C27-r9 273ee24c3 ggml/src/ggml-cuda/mmvq.cu MMVQ_PARAMETERS_GCN) sweeping nwarps (2 vs 4) and rows-per-block for untuned non-Q8_0 M=1 decode quant types (Q4_K, Q6_K, IQ4_XS on Qwen3.6-35B-A3B and Q38FN shapes), verifying zero regression on Q8_0 and M>1."
    },
    {
      "owner": "handoffs/active/rocm-kernel-authoring.md",
      "task_text": "- [ ] **GPU-BW-ROCM-CLOCKS-RECEIPT-1** [non-inference] Add mandatory read-only rocm-smi (--showclocks --showpower --showtemp --json) mclk_mhz, sclk_mhz, power_cap_w, power_draw_w, and edge/hbm temp capture (before and after each run) to MI210 bandwidth and champion receipt emitters in epyc-inference-research (with Zen 5 preflight_membw.sh echo parity) so hidden clock/power throttling cannot confound bandwidth ceilings."
    },
    {
      "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "task_text": "- [ ] **MOE-CACHE-RANKSERVE-1** [non-inference] Extend epyc-inference-research/scripts/benchmark/moe_cache_keep_eldr.py (506ed2fbc) with RankServe's token-load-weighted savings-per-byte residency score (saved time vs min(Zen5_CPU_exec, PCIe_fetch+MI210_GPU_exec) divided by expert bytes), online routing-history miss-path selection, and admission-free temporary GPU execution on retained INF-72-RT1 Q38FN and calibrated DS41 MCT1 traces at equal 6144 MiB HBM budget, plus a design spec for C24-MOE-CACHE-CPUSHARE-SMOKE diagnosing the -86.6% static cpu-share=0.5 collapse."
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **DF2-HIPGRAPH-VERIFY-1** [inference] Measure per-step host-dispatch gap across DFlash2/DSpark verify, accept, and sampling on MI210 C27-r9 (273ee24c3, complementing DF2-SINGLE-SYNC-RING-1); if host gap >=3% of decode step time, capture verify+accept+sampling tail into a per-batch-bucket HIP graph (sharing the graph pool with main+draft graphs, pinned-host bitmask/outputs) and coalesce <=64 KiB per-step H2D metadata copies into one pinned DMA (stop-on-futility if host gap <3%)."
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **LOOPED-FLASH-RESCORE-AND-PORT-NOTE-1** [non-inference] Download and offline re-score the 10 paired T1/T2 JSONL files (~44.7 MB, including LFS livecodebench_v6_T1.jsonl) from alesha-pro/Looped-Qwen3.8-Flash-Next eval_flash_full on EPYC CPU (computing exact paired bootstrap CIs, tokens/answer, thinking-on vs Direct deltas), and write a llama.cpp-experimental port-cost design note covering virtual layer IDs for core [16..31] with (T-1)*12 GDN + (T-1)*4 QSA isolated state slots, per-(pass,layer) LoRA dispatch, HCWorkspaceEntry/HCCrossPassMixer ops, spec-decode rollback across extra slots, mode-gated T (Direct forces T=1), and overlap with LOOPED-QWEN38-K0-SMOKE."
    },
    {
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "task_text": "- [ ] **QUANT-LOOPCHK-QWER-ACC-1** [non-inference] Upgrade epyc-inference-research/scripts/benchmark/quant_loopchk.py (QUANT-LOOPCHK-1) so <=3.5-bit arms require KLD plus a small reasoning-accuracy check and FLAG accuracy collapse even when generation length/cut-off stays flat (QWER 2612.01177: length +3.1% masked -22.5 pp AIME loss), inspect via gguf-dump what stock llama-quant.cpp (L307 already skips ffn_gate_inp.weight) assigns to shexp and nextn/mtp tensors on Qwen3.6-35B-A3B, and produce a ROCm gfx90a + Zen 5 AVX-512 INT3 W3G128 GEMV (GPTQ-HIP) feasibility note for LAQuant."
    },
    {
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "task_text": "- [ ] **QUANT-SHEXP-MTP-AB-1** [inference] Inside GGUF-RECIPE-REFTRACES, run a bounded P-KLD-1 (vs Q8_0 reference) + QUANT-LOOPCHK-1 A/B on Qwen3.6-35B-A3B IQ4_XS and Q4_K_M forcing shexp (ffn_*_shexp) and nextn/mtp tensors (plus verifying ffn_gate_inp already protected at llama-quant.cpp:307) to F16/Q8_0 via --tensor-type vs stock llama-quantize, explicitly excluding Tenet's de-refusal SCR layer list (22-29)."
    },
    {
      "owner": "handoffs/active/eval-tower-program.md",
      "task_text": "- [ ] **EV-GREEDY-NOISE-RECEIPT-1** [non-inference] Audit ABBA and P-KLD-1 receipt generators and eval scorers across epyc-inference-research and epyc-orchestrator so every receipt explicitly records device, concurrency/np, request_order_seed, cache_state, and same-device A/A flip-rate floor with n, codify the rule forbidding judging MI210-vs-EPYC comparisons against a single-device A/A floor (2612.01085v1 Study B: 0-0.013% same-device vs 3.8-5.0% cross-GPU), and verify scorers use local seeded RNG instances rather than global RNG state."
    },
    {
      "owner": "handoffs/active/autokernel-loop.md",
      "task_text": "- [ ] **MI210-BATCH-INVARIANCE-PROBE-1** [inference] Run a bounded A/A determinism and throughput-tax probe of VLLM_BATCH_INVARIANT=1 on MI210 gfx90a (officially supported upstream per intake-3325) with Qwen3-30B-A3B / served MoE target at np=1, 4, and 8 vs default serving, benchmarking the deterministic A/A flip floor and batch-invariance tok/s overhead as a reference for GGML-DETERMINISTIC-KNOB."
    },
    {
      "owner": "handoffs/active/harness-program.md",
      "task_text": "- [ ] **HARNESS-ULTRATERM-QUARANTINE-1** [non-inference] Add a fail-closed data-admission guard blocking UltraTerminal coding_baseline, quarantine_only, training_admissible=false, and missing source_license_spdx rows from any EPYC RLVR/distillation ingestion (per LICENSES.md intake-3319), fetch/reconcile the UltraTerminal dataset card anomaly against harness-adapters (intake-3315), and cross-check the 9 tasksmith-* IDs in pi_adapted_tasks.txt (intake-3318) against tasksmith_gap_v1..v4 quarantine_only rows (inference-only use of Apache-2.0 adapters stays permitted)."
    },
    {
      "owner": "handoffs/active/autopilot-program.md",
      "task_text": "- [ ] **AP-LEARNABILITY-EFFICIENCY-GATE-1** [non-inference] Implement per-trained-model learnability screening (requiring mixed pass/fail over >=4-8 attempts with Wilson interval per target model, rather than a shared cross-model task list — UltraTerminal showed only 116/466 tasks were mixed across both Qwen3.8 models) and record the efficiency-shaped reward candidate (0.1*clip(1-calls/30,0,1) + 0.2*min(1,tokens/65536) on solved rollouts) paired with a mandatory generous-budget non-regression guard (forbidding accuracy drops at >=256k/4h budgets) in AutoPilot's offline task-selection and reward-spec modules (no autonomous loop launched; respects autopilot-loop-hold)."
    },
    {
      "owner": "handoffs/active/model-evaluation-queue.md",
      "task_text": "- [ ] **INK2-NVFP4-PI-DSPARK-EVAL-1** [inference] Run a bounded dual-HW Inkling-2-Mini evaluation on C27-r9 (273ee24c3) / C27-r7-cpu (080508230): (1) verify NVFP4 (17.6 GB, 0.0029 KLD) vs Q8_0 (27.8 GB, 0.0030 KLD) from ggml-org/Inkling-2-Mini-GGUF on MI210 (mmvq.cu:443 vec_dot_nvfp4_q8_1) and Zen 5 E22 (arch/x86/quants.c:1113 ggml_vec_dot_nvfp4_q8_0), sizing -c 131072 / np for 48 looped layer evaluations with per-pass KV+conv cache; (2) smoke base Q8_0 vs merged Q8_0 pi-adapter (~28 GB, zero runtime LoRA penalty) vs Q8_0+F16-LoRA (27 MB, --jinja, reasoning_effort none), measure DSpark acceptance alpha (intuit/Inkling-2-Mini-dspark vs bundled drafter) with adapter active, and run a bounded efficiency-under-budget terminal-task A/B reporting pass@wall-clock-budget, timeouts, tool calls, output tokens, and tok/s."
    },
    {
      "owner": "handoffs/active/routing-program.md",
      "task_text": "- [ ] **ORCH-HOTPATH-PROFILE-GATE-1** [non-inference] Run a profile-only cProfile scan (under nice -n 19 taskset -c 84-87; zero Rust codegen) across 2-3 pure Python routing, classifier, and trace-ingestion microbenchmarks in epyc-orchestrator/src/ (excluding TOK-BPE-TIME-1, already C++) to measure whether any Python function exceeds >=10% of request wall time, and codify fast-anything's replay+holdout verification pattern (1/5 k%5==4 holdout, edge-case parity, per-call latency win, env kill-switch, and mandatory sandboxed no-network build + human review forbidding untrusted agent-generated in-process Rust) as our native hot-path gate."
    },
    {
      "owner": "handoffs/active/harness-program.md",
      "task_text": "- [ ] **HARNESS-TOOLWAIT-CONTAINMENT-STUDY-1** [non-inference] Run an offline replay study over retained epyc-orchestrator and AutoPilot REPL/MCP tool traces (src/trace/store.py, src/registry/tool_registry.py::SideEffect.READ_ONLY) measuring (a) tool-wait share of episode wall time, (b) fraction of SideEffect.READ_ONLY calls satisfied by an earlier wider read without intervening mutation (cross-turn containment hit rate), and (c) top-3 idempotent prefetch hit rate and MI210 decode-bandwidth cost accounting, producing the read-only allowlist & experiment spec gating M5 (containment cache requires tool_share >=10% & hit_rate >=30%; SPORK prefix fork requires tool_share >=15%)."
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **SPEC-PARD-ALPHA-CPU-CHECK-1** [inference] Measure token acceptance (alpha) of AMD-AGI/PARD checkpoints (PARD-Qwen3-0.6B / PARD2-Qwen3-8B, intake-3332) against our Qwen3 targets offline on EPYC CPU (comparing directly against incumbent DFlash2 alpha ~0.80 / MTP at our np/ctx) before any GPU or llama.cpp port work, and check whether AMD-AGI/PARD's vLLM parallel_draft_model plugin builds cleanly on ROCm 6.2 / gfx90a (upstream only lists a rocm6.3.2 Docker image)."
    }
  ]
}
```
