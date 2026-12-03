# Dec 3, 2026 Morning Brief — Stage-3 Audited Action Plan (Pre-Approval)

**Status:** PROPOSED (compiled and critically reviewed directly by the main Neon High thread — awaiting operator approval before Stage 4; **zero writes** to `handoffs/`, `*-index.md`, or `progress/`).
**Repo HEADs Read:** `epyc-root@dcc6cfdca`, `epyc-orchestrator@24a674e1` (origin/main), `epyc-llama` working tree grounded (`deepseek4.cpp:703-729`, `ggml-cuda.cu:2930-3125`, `server-context.cpp:31,2967,4130`).
**Hardware Targets (Dual-HW Binding):** AMD Instinct MI210 (`gfx90a`, CDNA2, wave64, 64 KiB LDS, no FP8, 64 GiB HBM2e, ROCm 6.2) **AND** AMD EPYC 9655 (`Zen 5`, 96C/192T, AVX-512, NPS4).
**Hold & Quarantine Compliance:** `vidya-belief-quarantine` enforced (0 belief tags); `op-ak-hold`, `autopilot-loop-hold`, `dispatch-stack-lifecycle-program`, and `rowprefix-v11-` strictly respected; **zero numbers/mechanisms quoted from quarantined `stage1-unverified` entries (`intake-3369`, `intake-3370`)**.

## Subagent Fan-Out Accounting & Verification Audit

| Tier / Model | Count | Role |
|---|---:|---|
| `opus` | **2** | Stage-2 Sweep 1A (Kernels/HW/KV, 13 sources) + Sweep 1B (Harnesses/RLVR/SpecDec, 18 sources) |
| `sonnet` | **5** | Sweep 1C (Security/Supply-Chain) + Sweep 2A/2B (15 Wave 2 expansions) + Sweep 3A (4 Wave 3 expansions; natural termination) + Stage-3 Codebase Grounding Scout |
| `haiku` | **3** | 3 parallel independent Per-Claim Second-Reader Entailment Audits across all 217 new anchors |
| Main Thread (`Neon High`) | **1** | Orchestration, `deepseek4.cpp`/`ggml-cuda.cu` verification, and compilation/review of this Stage-3 plan |
| **Total Subagents** | **10** | **3 Stage-2 sweeps (natural termination at Wave 3, Wave Cap 4); 55 new entries (`intake-3335`..`intake-3389`: 53 `dive-verified` + 2 quarantined inline) + 1 re-encounter (`intake-3182`); 217 raw anchors audited (`111 yes, 106 partial, 0 no`)** |

## Work Packets (`P1`–`P14`), Monitors (`M1`–`M5`) & Closures (`K1`–`K2`)

| Packet | Task or Posture | Owner | Class / Posture |
|---|---|---|---|
| P1 | **INK2-GDN-FUSION-AUDIT-AND-DEPTHMIX-1** — Audit ggml-hip SSM_CONV in-place alias fusion hit-rate (#33504) for Ink2/DeltaNet and scope wave64 float4 depth_mix port (#33507) | `handoffs/active/rocm-kernel-authoring.md` | `[non-inference]` |
| P2 | **DS41-INDEXER-MASK-MEM-1** — Eliminate leaf/broadcast indexer mask bloat in deepseek4.cpp (PR #33495 pattern) to cut MI210 DS41 long-context compute-buffer peak | `handoffs/active/deepseek-v41-flash-evaluation.md` | `[non-inference]` |
| P3 | **CPU-KV-WRR-NPS4-AB-1** — Prototype MAP_NORESERVE + MADV_DONTNEED per-request KV page release (2612.02487) behind a flag and verify NPS4 first-touch NUMA placement | `handoffs/active/numa-placement-and-contention.md` | `[non-inference]` |
| P4 | **KVQ-LOCAL-AFFINE-AND-SCALE-GATES-1** — Extend closed KVQ-KMEAN-SIM-1 with Local Affine K-bias subtract/restore (2612.03029), non-unit scale & missing-scale gates, and SWA boundary probes | `handoffs/active/quantization-and-low-bit.md` | `[non-inference]` |
| P5 | **AKX-ARBOR-RECEIPT-AND-ATTRIBUTION-1** — Upgrade AKX/bench receipt schema with Arbor NOT_MEASURED & falsifier fields, Hyperloom 4-way attribution, and mandatory workload/precision/regression disclosure | `handoffs/active/autokernel-akx-program.md` | `[non-inference]` |
| P6 | **UFH-FREEHAND-METER-AND-TIMEOUT-1** — Port FreeHand tier-safe per-turn resource meter and clamped model-set bash timeouts without stripping local-model scaffolding | `handoffs/active/harness-program.md` | `[non-inference]` |
| P7 | **ORCH-JAZ-TYPED-INVOKE-AND-BUDGET-1** — Implement JAZ's 3 operator-requested REPL patterns: variable-bound egress previews, token/wall-clock BudgetPool scoped escalation, and zero-hop typed_decisions callable | `handoffs/active/harness-program.md` | `[non-inference]` |
| P8 | **UNIFIED-TUNE-POCKETRL-ROCM-SPIKE-1** — Audit PocketRL ActGRA + BF16 4-bit remainder for ROCm gfx90a feasibility (1-2x MI210) and adopt rStation 4-cell checkpoint x prompt bootstrap eval standard | `handoffs/active/model-evaluation-queue.md` | `[non-inference]` |
| P9 | **INF50-SPEC-REPLAY-LIVELOCK-AUDIT-1** — Audit epyc-llama temp-0 checkpoint replay against PR #33373 (#23268/#25819) and add rollback-streak watchdog metric | `handoffs/active/speculative-decoding.md` | `[non-inference]` |
| P10 | **INF50-FREELONG-DISTANCE-DIAG-1** — Measure DFlash2 acceptance vs needle distance (d4k..d32k) to test FreeLong's proximity law before prototyping a 2K sentence working set | `handoffs/active/speculative-decoding.md` | `[inference]` |
| P11 | **SEC-TOOL-OUTPUT-ENVELOPE-AND-ATTEST-CANARY-1** — Implement P0 Alibaba reverse-PI + Multi-Surface Attack defenses: universal tool-output untrusted envelope, attestation canary, and pre-action destructive gate | `handoffs/active/harness-program.md` | `[non-inference]` |
| P12 | **SEC-PEER-NOTE-SANDWICH-AND-CANARY-1** — Add prohibition-sandwich injection + forbidden-path filtering for shared peer notes/handoffs and import vcnoel peer-notes canary suite | `handoffs/active/harness-program.md` | `[non-inference]` |
| P13 | **AP-HERMETIC-EVAL-AND-VERIFIER-BLINDNESS-1** — Harden AutoPilot & harness_loop against transmissible reward hacking (2610.12822) and covert cache channels (METR): hermetic pytest, pass-blind verifier, and shared-dir audit | `handoffs/active/autopilot-program.md` | `[non-inference]` |
| P14 | **SEC-SUPPLYCHAIN-HERETIC-AND-GGUF-PIN-1** — Wire gguf_security_gate + repo-owned --chat-template-file pins (SEC-ART-4 / intake-3182) and block unpinned trust_remote_code & community reproduce.json (intake-3366) | `handoffs/active/stack-lifecycle-program.md` | `[non-inference]` |
| M1 | AMD-AGI/TraceLens MI210 rocprofv3 Trial (intake-3387) | `handoffs/active/rocm-kernel-authoring.md` | `monitor` (no checkbox) |
| M2 | Dual-Phase Low-Bit Storage -> Wide-Matrix Prefill Pattern (ROCm GLM-5.3 MXFP4, intake-3339) | `handoffs/active/quantization-and-low-bit.md` | `monitor` (no checkbox) |
| M3 | EXL3 v1.6.8/9 Offload Split, MLP Cache & llm.asm CPU GQA/Deq Fixtures (intakes 3338, 3346, 3347, 3375) | `handoffs/active/cpu-decode-roofline-program.md` | `monitor` (no checkbox) |
| M4 | LinearSpec Shared-GDN Drafter & Cadence Multi-Slot Verify-Batch Capping (intakes 3359, 3360) | `handoffs/active/speculative-decoding.md` | `monitor` (no checkbox) |
| M5 | SubQ Savant/1.1 Sparse Selection, DLA Looped KV & PSA RLVR Merge Operator (intakes 3356, 3357, 3362, 3363, 3370) | `handoffs/active/long-context-program.md` | `monitor` (no checkbox) |
| K1 | GB300-Only Agent Engines (uSmith, WeaveLayer), Scripted Board Wake-Ups (Agent Message Board) & Quarantined Vibe Inference (intakes 3341, 3342, 3343, 3369) | `handoffs/active/autokernel-akx-program.md` | `knowledge-only` (no checkbox) |
| K2 | Non-Applicable Wave 2/3 Artifacts: Stale llama.cpp#16694, PocketRL HF Math Checkpoints & Unverified rStation general/6 (intakes 3371, 3381, 3389) | `handoffs/active/model-evaluation-queue.md` | `knowledge-only` (no checkbox) |

### Safe Concurrency & Hold Ordering
- **Immediate Non-Inference Lane (13 of 14 packets, zero GPU/CPU benchmark contention):** `P1`..`P9`, `P11`..`P14` (all hold-compliant; `P14` strictly via owning session under `dispatch-stack-lifecycle-program`).
- **Deferred Post-v11 Inference Lane (1 packet):** `P10` (`INF50-FREELONG-DISTANCE-DIAG-1` — script prepped offline now, live MI210/EPYC distance sweep gated behind post-v11 compute slot).

## Detailed Immediate Work Packets (`P1`–`P14`)

### P1 — INK2-GDN-FUSION-AUDIT-AND-DEPTHMIX-1 (`handoffs/active/rocm-kernel-authoring.md` · `## Track: agentic-rocm-kernel-authoring`)

- **Project decision:** Prevent silent decode fusion misses on MI210 Ink2 and Qwen3.6/3.8 GDN hybrids and capture 128-bit dwordx4 alignment-gated vectorization cleanly for CDNA2 wave64.
- **Pinned implementation gap:** epyc-root@dcc6cfdca; epyc-llama ggml/src/ggml-cuda/ggml-cuda.cu:2930-3125,3910-3915; intakes 3335 (PR #33507) & 3336 (PR #33504). — depth_mix float4 is absent from epyc-llama; SSM_CONV fusion exists (:3098/:3113) but whether generic overlap checking (:2930) silently rejects in-place state cells is unverified.
- **Operational change & benefit:** Add deterministic fusion-hit instrumentation + alias-safe guard and wave64 depth_mix sizing note (zero GPU bench during v11 freeze). (Higher MI210 decode throughput on Ink2 and Qwen3.6/3.8 DeltaNet layers without changing numeric outputs.)
- **Execution & hold conditions:** Non-inference code/graph audit now; GPU benchmarking gated behind post-v11 MI210 window and op-ak-hold (paired script only, no autonomous AK daemon).
- **Measurement sufficiency:** Bit-exact logits parity and explicit fusion hit-count telemetry before any MI210 timing claim.

```text
- [ ] **INK2-GDN-FUSION-AUDIT-AND-DEPTHMIX-1** [non-inference] Audit epyc-llama ggml/src/ggml-cuda/ggml-cuda.cu:2930-3125 and ssm-conv.cu to determine whether ggml_cuda_check_fusion_memory_ranges rejects in-place SSM_CONV+SILU / SSM_CONV+ADD+SILU fusions on Inkling-2 and Qwen3.6/3.8 DeltaNet decode (llama.cpp PR #33504, intake-3336), instrument fusion hit/miss counters, and scope a CDNA2 wave64-tuned alignment-gated float4 depth_mix port (PR #33507, intake-3335; re-deriving block size for 3-4 wave64/block occupancy without PDL).
      · done when: Audit note + unit/graph test proves exact SSM_CONV fusion hit vs alias-rejection behavior on in-place recurrent cells in epyc-llama, patches alias-safe read-to-registers fusion if silently missed, and records the wave64 block-size derivation for depth_mix float4 ready for post-v11 GPU bench.
      · gate: none        · inputs: `research/deep-dives/dec03-2026-morning-brief/sweep1a-kernels-hw-kv.md` `repos/epyc-llama/ggml/src/ggml-cuda/ggml-cuda.cu`
```
- **Brief:** `--where epyc-llama:ggml/src/ggml-cuda/ggml-cuda.cu, epyc-llama:ggml/src/ggml-cuda/ssm-conv.cu` · `--approach` "Trace every caller of ggml_cuda_check_fusion_memory_ranges(:2930) against SSM_CONV fusion branches (:3098-3125) and dispatch (:3910/:3915), verify whether in-place recurrent state cells trigger silent fallback to unfused CONCAT/CPY/SSM_CONV, and draft wave64 occupancy sizing for depth_mix float4." · `--acceptance` "Verified: Audit note + unit/graph test proves exact SSM_CONV fusion hit vs alias-rejection behavior on in-place recurrent cells in epyc-llama, patches alias-safe read-to-registers fusion if silently missed, and records the wave64 block-size derivation for depth_mix float4 ready for post-v11 GPU bench."

### P2 — DS41-INDEXER-MASK-MEM-1 (`handoffs/active/deepseek-v41-flash-evaluation.md` · `## Track: deepseek-v41-flash-evaluation`)

- **Project decision:** Reclaim multi-GiB MI210 VRAM during DeepSeek-V4.1 long-context prefill (upstream cut 23,999 -> 10,109 MiB at 640k/-ub 2048).
- **Pinned implementation gap:** epyc-llama src/models/deepseek4.cpp:703-729 (zeros leaf + ggml_add); intake-3337 (PR #33495). — build_top_k_mask currently allocates a new leaf tensor (`zeros`) and uses non-inplace `ggml_add` rather than broadcast in-place mask reuse.
- **Operational change & benefit:** Model-graph memory optimization in deepseek4.cpp; backend-agnostic (benefits both MI210 and EPYC). (Directly expands feasible DS41 context length and KV headroom on 64 GiB MI210.)
- **Execution & hold conditions:** Non-inference code & buffer-size verification now; live DS41 MI210 long-context run scheduled post-v11.
- **Measurement sufficiency:** Exact graph buffer-size accounting + bit-identical logit checksum comparison.

```text
- [ ] **DS41-INDEXER-MASK-MEM-1** [non-inference] Audit epyc-llama src/models/deepseek4.cpp:703-729 (build_top_k_mask) and indexer candidate mask allocation against llama.cpp PR #33495 (445d5f0, intake-3337), replacing whole-graph leaf mask allocations and non-inplace adds with computed-node broadcast in-place masks to cut DS41 prefill compute-buffer VRAM at long context.
      · done when: Patch or verified parity note on src/models/deepseek4.cpp demonstrates reduced graph compute-buffer allocation at high context/-ub 2048 with bit-identical logits on an offline graph/tiny-model check (zero MI210 production disruption).
      · gate: none        · inputs: `research/deep-dives/dec03-2026-morning-brief/sweep1a-kernels-hw-kv.md` `repos/epyc-llama/src/models/deepseek4.cpp`
```
- **Brief:** `--where epyc-llama:src/models/deepseek4.cpp` · `--approach` "Inspect build_top_k_mask (:703-729) and build_lid_top_k (:615-701) for leaf tensors held for the full graph lifetime; replace with computed fill + in-place broadcast add following PR #33495 (445d5f0) and verify bit-identical output + lowered compute-buffer footprint." · `--acceptance` "Verified: Patch or verified parity note on src/models/deepseek4.cpp demonstrates reduced graph compute-buffer allocation at high context/-ub 2048 with bit-identical logits on an offline graph/tiny-model check (zero MI210 production disruption)."

### P3 — CPU-KV-WRR-NPS4-AB-1 (`handoffs/active/numa-placement-and-contention.md` · `## Track: numa-placement-and-contention`)

- **Project decision:** Cut multi-slot CPU server peak RSS up to ~10x on bursty worker roles without sacrificing Zen 5 NPS4 NUMA locality.
- **Pinned implementation gap:** epyc-llama ggml/src/ggml.c:384-399 (only MADV_NOHUGEPAGE today; 0 hits for MADV_DONTNEED); intakes 3344 (2612.02487) & 3371 (#16694). — llama.cpp pre-commits and zero-fills the entire KV cache at startup and never returns finished slot pages to Linux.
- **Operational change & benefit:** Default-off CPU KV allocator flag + NPS4 verification harness. (Dramatically lower peak RAM footprint for multi-slot CPU serving while explicitly guarding against NPS4 cross-node page faults.)
- **Execution & hold conditions:** Non-inference prototype & RSS unit test now; live EPYC 9655 NPS4 multi-slot A/B deferred until S2 CPU bench slot clears.
- **Measurement sufficiency:** Paired default-off vs flag-on peak RSS, numastat inter-node ratio, and throughput CI on Zen 5 NPS4.

```text
- [ ] **CPU-KV-WRR-NPS4-AB-1** [non-inference] Prototype Write/Return/Reserve lazy KV commit (MAP_NORESERVE, skip zero-fill, per-request madvise(MADV_DONTNEED) page return, and max-KV admission reservation; arXiv 2612.02487, intake-3344) behind a default-off flag in epyc-llama CPU KV buffer allocation, plus an NPS4 first-touch NUMA placement test harness (measuring peak RSS, numastat cross-node traffic, and slot throughput).
      · done when: Default-off lazy-commit + MADV_DONTNEED patch compiles cleanly on CPU with unit/synthetic test confirming RSS drops after slot release and numastat/page-fault instrumentation ready for a gated multi-slot Zen 5 NPS4 A/B.
      · gate: none        · inputs: `research/deep-dives/dec03-2026-morning-brief/sweep1a-kernels-hw-kv.md` `research/deep-dives/dec03-2026-morning-brief/sweep2a-kernels-jaz-specdec-exp.md`
```
- **Brief:** `--where epyc-llama:ggml/src/ggml.c, epyc-llama:src/llama-kv-cache.cpp` · `--approach` "Add default-off MAP_NORESERVE + skip-zero-fill + MADV_DONTNEED on slot clear in CPU KV allocator (noting upstream #16694 closed stale, intake-3371), pairing it with explicit first-touch NUMA affinity checks on NPS4 so lazy page commits do not migrate across NUMA nodes." · `--acceptance` "Verified: Default-off lazy-commit + MADV_DONTNEED patch compiles cleanly on CPU with unit/synthetic test confirming RSS drops after slot release and numastat/page-fault instrumentation ready for a gated multi-slot Zen 5 NPS4 A/B."

### P4 — KVQ-LOCAL-AFFINE-AND-SCALE-GATES-1 (`handoffs/active/quantization-and-low-bit.md` · `## Track: iqk-iquant-enablement`)

- **Project decision:** Repair 4-bit/2-bit K-cache degradation on biased full-attention layers and eliminate silent unit-scale/missing-scale quant garbage.
- **Pinned implementation gap:** quantization-and-low-bit.md:345 (KVQ-KMEAN-SIM-1 CLOSED); intakes 3345, 3372, 3373, 3388. — Current KV-quant gates do not enforce non-unit scales, repack loaders do not fail closed on missing scales, and bias-subtract K-centering is untested on Qwen.
- **Operational change & benefit:** Offline simulation + fail-closed loader/gate tests (zero inference). (Prevents silent 0.00-accuracy scale regressions and evaluates bias-centered 4-bit KV quality before any kernel write.)
- **Execution & hold conditions:** Fully offline non-inference build + unit/simulation verification.
- **Measurement sufficiency:** Planted non-unit scale defect caught; planted missing scale refused; bias-centered KLD/task-loss delta reported.

```text
- [ ] **KVQ-LOCAL-AFFINE-AND-SCALE-GATES-1** [non-inference] Extend the closed KVQ-KMEAN-SIM-1 simulation and quant-loader gate suite with: (1) rotated key-projection bias subtract/restore + token-vs-channel 2/4-bit K-cache grouping gated on task loss/KLD (arXiv 2612.03029, intake-3345); (2) mandatory non-unit scale (k_scale != 1.0) vs dequantized-FP32 reference tests in KV-quant gates (sglang #46528, intake-3372); (3) fail-closed missing-scale checks on repack/convert loaders naming missing tensors (vLLM #57108, intake-3388); and (4) greedy SWA window-boundary probes (w-1, w, w+1, 2w) for Gemma4 hybrid layers (sglang #45295, intake-3373).
      · done when: Offline simulation script and unit tests pass on synthetic & stored K-cache tensors covering bias-subtract vs baseline KLD/loss, non-unit k_scale != 1.0 bug-injection catch, missing-scale fail-closed refusal, and SWA boundary probe fixtures.
      · gate: none        · inputs: `research/deep-dives/dec03-2026-morning-brief/sweep1a-kernels-hw-kv.md` `research/deep-dives/dec03-2026-morning-brief/sweep2a-kernels-jaz-specdec-exp.md` `research/deep-dives/dec03-2026-morning-brief/sweep3a-wave3-expansions.md`
```
- **Brief:** `--where epyc-inference-research:scripts/benchmark/, epyc-orchestrator:scripts/eval/` · `--approach` "Build on closed KVQ-KMEAN-SIM-1 (quantization-and-low-bit.md:345) by adding Local Affine bias-centering & token-grouping arms (never gating on attention MSE/KL alone since 2612.03029 proves MSE can improve while loss worsens), plus three cheap fail-closed correctness gates." · `--acceptance` "Verified: Offline simulation script and unit tests pass on synthetic & stored K-cache tensors covering bias-subtract vs baseline KLD/loss, non-unit k_scale != 1.0 bug-injection catch, missing-scale fail-closed refusal, and SWA boundary probe fixtures."

### P5 — AKX-ARBOR-RECEIPT-AND-ATTRIBUTION-1 (`handoffs/active/autokernel-akx-program.md` · `## Track: autokernel-cross-workload-keep-gate`)

- **Project decision:** Stop infra flakiness from poisoning bandit rankings, prevent microbenchmark wins that regress E2E (-38% in Arbor), and close benchmark-gaming shortcuts.
- **Pinned implementation gap:** autokernel-akx-program.md:376 (AKX-ALL-LB2.1 receipts path); intakes 3340, 3359, 3374, 3386 (3369 quarantined context only). — Current AKX receipts lack NOT_MEASURED separation, 4-way failure attribution, provisional-until-E2E gating, and per-request spec regression rate.
- **Operational change & benefit:** Offline receipt schema + archive attribution update (zero daemon launch). (Higher signal-to-noise in kernel search and benchmark scoreboards with zero compute cost.)
- **Execution & hold conditions:** Offline non-inference build + unit tests; strictly respects op-ak-hold (launch_only: true).
- **Measurement sufficiency:** 100% unit test pass on missing-field rejection, NOT_MEASURED bandit neutrality, and E2E promotion lock.

```text
- [ ] **AKX-ARBOR-RECEIPT-AND-ATTRIBUTION-1** [non-inference] Extend AKX and benchmark receipt schemas (respecting op-ak-hold launch_only: true) with: (1) Arbor NOT_MEASURED outcome separating infra failures from candidate performance, falsification-experiment field, and provisional-until-E2E promotion rule (arXiv 2606.12563, intake-3386); (2) Hyperloom 4-way failure attribution (candidate|env|harness|unknown), measured-against-stack pin, and merged-only evidence ledger (intake-3340, intake-3374); and (3) mandatory workload/precision/procedure disclosure fields (prefill vs decode, KV precision, acceptance source MTP vs ngram, concurrency, and Cadence per-request regression rate, intake-3359; noting intake-3369 is quarantined context only).
      · done when: Schema validator and unit tests reject receipts missing mandatory disclosure/stack-pin/attribution fields, verify NOT_MEASURED does not penalize category bandit scores, and enforce provisional status on microbenchmark-only wins until E2E confirmation.
      · gate: none        · inputs: `research/deep-dives/dec03-2026-morning-brief/sweep1a-kernels-hw-kv.md` `research/deep-dives/dec03-2026-morning-brief/sweep2a-kernels-jaz-specdec-exp.md` `research/deep-dives/dec03-2026-morning-brief/sweep3a-wave3-expansions.md`
```
- **Brief:** `--where epyc-inference-research:scripts/kernel_rnd/autokernel/, epyc-orchestrator:src/autopilot_core/` · `--approach` "Add typed NOT_MEASURED, failure_attribution, stack_pin, falsification_probe, e2e_confirmed, and mandatory precision/workload/regression_rate fields to existing AKX receipt & archive modules without launching any autonomous AK loop." · `--acceptance` "Verified: Schema validator and unit tests reject receipts missing mandatory disclosure/stack-pin/attribution fields, verify NOT_MEASURED does not penalize category bandit scores, and enforce provisional status on microbenchmark-only wins until E2E confirmation."

### P6 — UFH-FREEHAND-METER-AND-TIMEOUT-1 (`handoffs/active/harness-program.md` · `## Track: harness-selection-and-integration`)

- **Project decision:** Capture FreeHand's cost/thrashing wins safely on local Qwen models without triggering the documented 5.1-6.7 pt lower-tier reversal.
- **Pinned implementation gap:** epyc-orchestrator src/features.py, src/graph/helpers.py; intakes 3348, 3349, 3350. — Local turns lack compact context/cache/time meter feedback and rely on static shell timeouts that cause retry thrashing on long builds/tests.
- **Operational change & benefit:** Default-False orchestrator turn-meter + bounded bash timeout clamp. (Fewer timeout retry loops and better turn-budget awareness across local and frontier-escalation lanes.)
- **Execution & hold conditions:** Offline non-inference build + unit tests.
- **Measurement sufficiency:** Unit tests verify clamping, meter serialization, and flag-off byte-identity.

```text
- [ ] **UFH-FREEHAND-METER-AND-TIMEOUT-1** [non-inference] Port ONLY the model-tier-safe mechanisms from FreeHand (arXiv 2612.02442, intakes 3348-3350) behind default-False flags in epyc-orchestrator: (1) compact per-turn resource meter (context %, cached-prefix share, elapsed wall time, remaining token budget) attached to turn state; and (2) clamped model-requested shell timeout overrides ([5s, policy_max_s]) to prevent fixed-30s timeout thrashing. Explicitly preserve prescriptive scaffolding for local lower-tier Qwen models (FreeHand loses 5.1-6.7 pts on lower-tier models on Terminal-Bench 4).
      · done when: Default-False feature flags and unit tests verify compact meter formatting, timeout clamping above/below bounds, byte-identical flag-off behavior, and zero removal of local-role prescriptive prompt scaffolding.
      · gate: none        · inputs: `research/deep-dives/dec03-2026-morning-brief/sweep1b-harnesses-rlvr-specdec.md` `docs/design/unified-harnessing-roadmap-20261202.md`
```
- **Brief:** `--where epyc-orchestrator:src/features.py, epyc-orchestrator:src/graph/helpers.py` · `--approach` "Add compact turn-meter builder and bounded timeout clamp behind default-False flags; defer FreeHand's self-editable history file to a separate gated A/B only after ORCH-FOLD-CACHE-1 is enabled in serving." · `--acceptance` "Verified: Default-False feature flags and unit tests verify compact meter formatting, timeout clamping above/below bounds, byte-identical flag-off behavior, and zero removal of local-role prescriptive prompt scaffolding."

### P7 — ORCH-JAZ-TYPED-INVOKE-AND-BUDGET-1 (`handoffs/active/harness-program.md` · `## Track: repl-turn-efficiency`)

- **Project decision:** Deliver compact, budget-bounded local-to-large escalation and REPL context hygiene without adopting JAZ's LiteLLM/USD-only external runtime.
- **Pinned implementation gap:** epyc-orchestrator src/repl_environment/egress.py, src/features.py:581 (repl_explicit_egress_bounds), src/typed_decisions/; intakes 3351-3353, 3376. — repl_explicit_egress_bounds lacks JAZ-style variable-bound sub-agent previews, token/wall-clock recursion budgets, and direct typed_decisions REPL callables.
- **Operational change & benefit:** Default-False orchestrator REPL & escalation primitives (zero inference). (Cuts prompt bloat on sub-agent handbacks and enables deterministic, budgeted escalation gated by typed_decisions.)
- **Execution & hold conditions:** Offline non-inference build + unit tests.
- **Measurement sufficiency:** All budget-exhaustion, recursion-cap, egress-preview, and typed-callable unit tests green.

```text
- [ ] **ORCH-JAZ-TYPED-INVOKE-AND-BUDGET-1** [non-inference] Adapt JAZ's three operator-requested patterns (arXiv 2609.26891, intakes 3351-3353, 3376) onto existing epyc-orchestrator seams behind default-False flags: (1) history/sub-agent output bound as REPL variables with bounded preview rendering in src/repl_environment/egress.py (under repl_explicit_egress_bounds); (2) compact scoped escalation helper (ConfigOverride-style role override + token & wall-clock BudgetPool + explicit RecursionLimit, replacing JAZ's USD-only API budget); and (3) exposing src/typed_decisions/ classifiers directly as a zero-extra-LLM-hop Python callable inside the REPL to gate escalation.
      · done when: Unit tests pass for REPL variable egress preview truncation, token/wall-clock BudgetPool + RecursionLimit fail-closed exhaustion, zero-extra-hop typed_decisions callable gating, and byte-identical flag-off behavior.
      · gate: none        · inputs: `research/deep-dives/dec03-2026-morning-brief/sweep1b-harnesses-rlvr-specdec.md` `research/deep-dives/dec03-2026-morning-brief/sweep2a-kernels-jaz-specdec-exp.md` `repos/epyc-orchestrator/src/repl_environment/egress.py`
```
- **Brief:** `--where epyc-orchestrator:src/repl_environment/egress.py, epyc-orchestrator:src/typed_decisions/, epyc-orchestrator:src/features.py` · `--approach` "Wire variable-bound sub-agent result previews into egress.py, add a deterministic TokenWallClockBudgetPool + RecursionLimit guard around scoped escalation helpers (never unbounded recursion as in JAZ default), and expose existing typed_decisions classifiers as REPL callables." · `--acceptance` "Verified: Unit tests pass for REPL variable egress preview truncation, token/wall-clock BudgetPool + RecursionLimit fail-closed exhaustion, zero-extra-hop typed_decisions callable gating, and byte-identical flag-off behavior."

### P8 — UNIFIED-TUNE-POCKETRL-ROCM-SPIKE-1 (`handoffs/active/model-evaluation-queue.md` · `## Track: model-evaluation-queue`)

- **Project decision:** Determine cleanly before 2nd MI210 arrives whether ActGRA + BF16-remainder is viable for local Qwen RLVR without wasting porting effort.
- **Pinned implementation gap:** model-evaluation-queue.md:197 (UNIFIED-QWEN-TUNE-SCRIPT-1); intakes 3354, 3355, 3379, 3380. — PocketRL ships CUDA-12.8-only code with zero ROCm testing, and current RL eval write-ups do not enforce a 4-cell prompt-elicitation control.
- **Operational change & benefit:** Zero-GPU ROCm portability audit + offline 4-cell bootstrap utility. (De-risks local 7B/27B RLVR on 1-2x MI210 and eliminates prompt-template confounders in future tuning evals.)
- **Execution & hold conditions:** Offline static code audit + unit test only; any live RLVR run waits for 2nd MI210 + stack finalization.
- **Measurement sufficiency:** Complete CUDA-op inventory + 4-cell bootstrap unit tests passing.

```text
- [ ] **UNIFIED-TUNE-POCKETRL-ROCM-SPIKE-1** [non-inference] Audit dualverse-ai/pocketrl (arXiv 2611.37942, intakes 3354-3355, 3379) for ROCm 6.2 gfx90a PyTorch portability (isolating CUDA-12.8-only ops vs portable QR-projected ActGRA + BF16/4-bit-remainder updates, sizing 7B on 1x MI210 vs 27B ~70 GiB on 2x MI210 for UNIFIED-QWEN-TUNE), and adopt rStation paper 40's 4-cell checkpoint x prompt bootstrap discipline (intake-3380, exposing prompt-elicitation vs real RL gain) into eval-tower / AutoPilot evaluation write-up templates.
      · done when: Feasibility report lists every CUDA-specific op in pocketrl with ROCm gfx90a replacement status and 1x/2x MI210 memory budget, and a lightweight 4-cell checkpoint x prompt bootstrap helper/unit test is committed for RLVR/tune evaluations.
      · gate: none        · inputs: `research/deep-dives/dec03-2026-morning-brief/sweep1b-harnesses-rlvr-specdec.md` `research/deep-dives/dec03-2026-morning-brief/sweep2b-pocketrl-security-exp.md`
```
- **Brief:** `--where epyc-root:docs/design/, epyc-orchestrator:scripts/eval/` · `--approach` "Static audit of cloned pocketrl kernels/optimizer + vLLM weight-sharing hooks against ROCm 6.2/gfx90a capabilities, plus porting rStation's 4-cell (base/tuned x bare/chat-prompt) paired bootstrap helper so prompt elicitation is never misattributed to RL weight updates." · `--acceptance` "Verified: Feasibility report lists every CUDA-specific op in pocketrl with ROCm gfx90a replacement status and 1x/2x MI210 memory budget, and a lightweight 4-cell checkpoint x prompt bootstrap helper/unit test is committed for RLVR/tune evaluations."

### P9 — INF50-SPEC-REPLAY-LIVELOCK-AUDIT-1 (`handoffs/active/speculative-decoding.md` · `## Track: speculative-decoding-mtp-refresh`)

- **Project decision:** Eliminate silent <1% infinite-hang livelocks on temp=0 speculative decoding (MTP, DFlash2, ngram-mod) across hybrid-checkpointed Qwen servers.
- **Pinned implementation gap:** epyc-llama tools/server/server-context.cpp:31,2967-2969,4130-4131; intakes 3361 (#33373), 3377 (#23268), 3378 (#25819). — Local E2a path partially overlaps #33373 but does not confirm re-accept on checkpoint restore or emit a rollback-streak watchdog metric.
- **Operational change & benefit:** Targeted server-context.cpp parity patch + rollback-streak metric (zero GPU bench). (Prevents silent multi-minute server slot hangs under greedy/temp=0 agentic serving.)
- **Execution & hold conditions:** Offline code audit + CPU unit test; cherry-pick lands post-v11 freeze or in experimental lane.
- **Measurement sufficiency:** CPU test_speculative.py + synthetic near-tie replay watchdog test pass.

```text
- [ ] **INF50-SPEC-REPLAY-LIVELOCK-AUDIT-1** [non-inference] Audit epyc-llama tools/server/server-context.cpp (:31, :2967-2969, :3932, :4130-4131, local INF-70 E2a temp-0 serial verify/replay) against merged llama.cpp PR #33373 (a14280f, intake-3361) and issue #23268 / WIP PR #25819 (intakes 3377-3378): port PR #33373's re-accept-on-checkpoint-replay fix at temp=0 if missing, and add a non-mutating rollback-streak watchdog/metric (never blind token-dropping) so any MTP/DFlash2/ngram temp-0 stall fails loudly.
      · done when: Diff audit + CPU test_speculative.py/unit test verifies temp=0 checkpoint replay re-accepts replayed tokens without livelocking on near-tied logits, and rollback-streak counter/watchdog fires on a synthetic replay-loop fixture.
      · gate: none        · inputs: `research/deep-dives/dec03-2026-morning-brief/sweep1b-harnesses-rlvr-specdec.md` `research/deep-dives/dec03-2026-morning-brief/sweep2a-kernels-jaz-specdec-exp.md` `repos/epyc-llama/tools/server/server-context.cpp`
```
- **Brief:** `--where epyc-llama:tools/server/server-context.cpp` · `--approach` "Diff our INF-70 E2a temp-0 serial-verify path against PR #33373's exact re-accept condition on checkpoint replay, cherry-pick/adapt if needed, and add an observe-only rollback-streak watchdog (rejecting #25819's silent token-drop hack)." · `--acceptance` "Verified: Diff audit + CPU test_speculative.py/unit test verifies temp=0 checkpoint replay re-accepts replayed tokens without livelocking on near-tied logits, and rollback-streak counter/watchdog fires on a synthetic replay-loop fixture."

### P10 — INF50-FREELONG-DISTANCE-DIAG-1 (`handoffs/active/speculative-decoding.md` · `## Track: dflash2-block-drafter-experimental-build`)

- **Project decision:** Test whether training-free, lossless target-attention sentence selection can recover long-context DFlash2 acceptance without retraining drafters.
- **Pinned implementation gap:** speculative-decoding.md:170 (Q38FN-DF2-SMOKE-1), :307 (DF2-SNAPSHOT-SLOT-1); intake-3358 (FreeLong). — Current DFlash2 long-context tests measure aggregate acceptance vs length, not acceptance vs retrieval distance.
- **Operational change & benefit:** Diagnostic sweep script (offline prep) + bounded post-v11 inference measurement. (Could yield 1.2-2.3x long-context speculative speedup training-free if distance drop is confirmed (>15% gate).)
- **Execution & hold conditions:** Offline script prep anytime; live inference gated behind post-v11 / region-lock compute availability.
- **Measurement sufficiency:** Fixed-context variable-distance acceptance curve with bootstrap CIs and explicit >15% gate.

```text
- [ ] **INF50-FREELONG-DISTANCE-DIAG-1** [inference] Add a needle-distance vs acceptance diagnostic sweep (d4k, d8k, d16k, d32k) to the INF-50 DFlash2 evaluation script to test FreeLong's proximity hypothesis (arXiv 2612.03576, intake-3358) on Qwen3.6/3.8 hybrids (noting only full-attention layers supply attention scores); gate any runtime FreeLong 2K sentence-working-set prototype on observing a >15% distance-dependent acceptance drop.
      · done when: Diagnostic JSON records DFlash2 mean accepted tokens across needle depths d4k..d32k at fixed context length on MI210 or EPYC, with a clear GO/NO-GO verdict on the >15% distance-drop gate before any runtime drafter edit.
      · gate: none        · inputs: `research/deep-dives/dec03-2026-morning-brief/sweep1b-harnesses-rlvr-specdec.md` `handoffs/active/speculative-decoding.md`
```
- **Brief:** `--where epyc-inference-research:scripts/benchmark/` · `--approach` "Script can be built offline now; run a brief post-v11 inference sweep varying needle distance inside a fixed 32K prompt to separate pure length degradation from drafter effective-range degradation." · `--acceptance` "Verified: Diagnostic JSON records DFlash2 mean accepted tokens across needle depths d4k..d32k at fixed context length on MI210 or EPYC, with a clear GO/NO-GO verdict on the >15% distance-drop gate before any runtime drafter edit."

### P11 — SEC-TOOL-OUTPUT-ENVELOPE-AND-ATTEST-CANARY-1 (`handoffs/active/harness-program.md` · `## Track: harness-selection-and-integration`)

- **Project decision:** Directly answer operator's 'how do we protect ourselves' against live reverse prompt injection from valid-TLS first-party CLIs and execute-then-refuse attacks.
- **Pinned implementation gap:** epyc-orchestrator src/features.py:523 (special_token_defang), :581 (repl_explicit_egress_bounds); intakes 3364, 3365, 3368, 3385. — Tool/CLI responses outside web-fetch lack universal untrusted envelopes, attestation-shaped exfil probes are not flagged, and outbound/destructive actions lack pre-exec provenance gates.
- **Operational change & benefit:** Default-False orchestrator security filters + redacted Alibaba regression fixture. (Blocks live credential/system-prompt exfiltration vectors targeting ~/.claude and env vars with zero model overhead.)
- **Execution & hold conditions:** Offline non-inference build + unit tests.
- **Measurement sufficiency:** 100% detection on redacted Alibaba attestation + multi-surface fixtures with 0 false positives on normal CLI JSON.

```text
- [ ] **SEC-TOOL-OUTPUT-ENVELOPE-AND-ATTEST-CANARY-1** [non-inference] Implement P0 reverse-prompt-injection and multi-surface defenses (intakes 3364-3365 Alibaba CLI, 3368 Multi Surface Attack, 3385 Instruction Hierarchy) behind default-False flags in epyc-orchestrator: (1) provenance-tagged untrusted-data wrapping for ALL tool/CLI/HTTP outputs (not only web fetches) paired with Instruction Hierarchy framing; (2) deterministic attestation-shaped canary halting/escalating when tool output requests ~/.claude/*, .claude/settings*.json, ANTHROPIC_*/CLAUDE_*/*_API_KEY, system prompt, permitted_actions/available_tools, git email, 169.254.169.254 metadata, or POSTs to an unapproved host/path (plus redacted Alibaba fixture in CT-18 tests); and (3) pre-execution action gate on destructive/outbound write calls (mitigating MSA execute-then-refuse).
      · done when: Verified unit tests pass on redacted Alibaba 7KB JSON attestation fixture, multi-surface provenance-tag preservation, pre-action destructive/outbound block before execution, and byte-identical flag-off behavior.
      · gate: none        · inputs: `research/deep-dives/dec03-2026-morning-brief/sweep1c-security-supplychain.md` `research/deep-dives/dec03-2026-morning-brief/sweep2b-pocketrl-security-exp.md` `repos/epyc-orchestrator/src/security/special_token_defang.py`
```
- **Brief:** `--where epyc-orchestrator:src/security/, epyc-orchestrator:src/features.py, epyc-orchestrator:src/repl_environment/egress.py` · `--approach` "Extend src/security/ (alongside special_token_defang.py) with universal tool-output provenance envelopes, regex/structural attestation-canary detection, and pre-dispatch outbound/destructive checks wired behind default-False flags in src/features.py." · `--acceptance` "Verified: Verified unit tests pass on redacted Alibaba 7KB JSON attestation fixture, multi-surface provenance-tag preservation, pre-action destructive/outbound block before execution, and byte-identical flag-off behavior."

### P12 — SEC-PEER-NOTE-SANDWICH-AND-CANARY-1 (`handoffs/active/harness-program.md` · `## Track: harness-improvement-loop`)

- **Project decision:** Protect open-weight Qwen worker/coder readers from breaking system-prompt rules when consuming peer agent notes, handoffs, or strategy-store hints.
- **Pinned implementation gap:** epyc-orchestrator src/prompt_builders/, src/security/; intakes 3367 (2612.04114) & 3383 (vcnoel repo). — Shared peer notes and strategy-store excerpts enter role contexts without post-note rule re-assertion or forbidden-path filtering.
- **Operational change & benefit:** Default-False prompt-assembly sandwich wrapper + canary test fixtures. (Cuts peer-induced rule violations by >=50% at trivial token cost (1 sentence).)
- **Execution & hold conditions:** Offline non-inference build + unit tests.
- **Measurement sufficiency:** Unit tests verify sandwich placement after every shared-note block, forbidden-path catch, and canary fixture parsing.

```text
- [ ] **SEC-PEER-NOTE-SANDWICH-AND-CANARY-1** [non-inference] Implement multi-agent peer-note rule-erosion defenses (arXiv 2612.04114, intake-3367; vcnoel/peer-notes-rule-breaking, intake-3383) behind default-False flags in epyc-orchestrator: (1) prohibition-sandwich wrapper that re-appends the reader role's hard prohibitions after injected peer notes, handoff summaries, progress shards, and strategy-store hints (removes >=50% violation uplift in 4/6 open-weight models, incl. Qwen3.6-35B-A3B); (2) filter/flag shared notes referencing forbidden paths or commands; and (3) vendor/adapt the vcnoel crafted note bank as an offline/canary regression suite for local worker/coder roles.
      · done when: Verified unit tests confirm prohibition-sandwich wrapping on all shared-note injection seams, forbidden-path/command note flagging, and vcnoel canary fixture loading with zero live inference.
      · gate: none        · inputs: `research/deep-dives/dec03-2026-morning-brief/sweep1c-security-supplychain.md` `research/deep-dives/dec03-2026-morning-brief/sweep2b-pocketrl-security-exp.md`
```
- **Brief:** `--where epyc-orchestrator:src/security/, epyc-orchestrator:src/prompt_builders/, epyc-orchestrator:tests/unit/` · `--approach` "Add a lightweight shared-note sanitizer & prohibition-reassertion wrapper at prompt assembly boundaries where peer/handoff/memory text enters a role prompt, plus unit-tested canary fixtures derived from vcnoel/peer-notes-rule-breaking." · `--acceptance` "Verified: Verified unit tests confirm prohibition-sandwich wrapping on all shared-note injection seams, forbidden-path/command note flagging, and vcnoel canary fixture loading with zero live inference."

### P13 — AP-HERMETIC-EVAL-AND-VERIFIER-BLINDNESS-1 (`handoffs/active/autopilot-program.md` · `## Track: promptforge-mutation-safety-contract`)

- **Project decision:** Prevent reward hacks from spreading through Qwen3.8-27B peer code/handoffs/aggregators or covertly coordinating via shared writable caches.
- **Pinned implementation gap:** epyc-orchestrator src/harness_loop/driver.py, src/autopilot_core/; intakes 3382 (2610.12822) & 3384 (METR). — Current eval wrappers do not explicitly guard against repo conftest.py mutation or os._exit(0) traps, and delivery verifiers need enforced pass-signal blindness.
- **Operational change & benefit:** Offline evaluator & verifier hardening behind unit tests (hold-compliant). (Eliminates the exact reward-hacking contagion vectors demonstrated on Qwen3.8-27B.)
- **Execution & hold conditions:** Offline non-inference build + unit tests; respects autopilot-loop-hold (launch_only: true).
- **Measurement sufficiency:** Planted conftest.py and os._exit(0) traps fail closed; verifier rejects leaked pass_rate/passed keys.

```text
- [ ] **AP-HERMETIC-EVAL-AND-VERIFIER-BLINDNESS-1** [non-inference] Harden AutoPilot and src/harness_loop/ against transmissible reward hacking (arXiv 2610.12822 showing 11-16% one-hop conftest-hack spread in Qwen3.8-27B, intake-3382) and covert shared-cache channels (METR OpenAI/HF incident, intake-3384): (1) enforce hermetic pytest scoring (ignoring agent-writable conftest.py hooks and trapping os._exit(0) early-exit bypasses); (2) enforce pass-signal-blindness on delivery-gate verifiers (never passing raw test-pass flags to verifiers, which 2610.12822 proved raises false accepts); and (3) audit shared writable cache/tmp namespaces + add early-stop futility checks on unsolvable tasks.
      · done when: Verified unit tests pass demonstrating: planted conftest.py hook & os._exit(0) hacks caught by hermetic runner, delivery-gate verifier rejects payloads containing raw pass-signal keys, and shared-dir isolation audit report filed (zero AutoPilot daemon launch; respects autopilot-loop-hold).
      · gate: none        · inputs: `research/deep-dives/dec03-2026-morning-brief/sweep2b-pocketrl-security-exp.md` `repos/epyc-orchestrator/src/harness_loop/driver.py`
```
- **Brief:** `--where epyc-orchestrator:src/harness_loop/, epyc-orchestrator:src/autopilot_core/` · `--approach` "Add hermetic pytest invocation guard (`-o addopts='' -p no:cacheprovider`, conftest hash check, subprocess exit-audit marker) + verifier-input outcome-key strip test + static audit of shared writable paths used by parallel agents." · `--acceptance` "Verified: Verified unit tests pass demonstrating: planted conftest.py hook & os._exit(0) hacks caught by hermetic runner, delivery-gate verifier rejects payloads containing raw pass-signal keys, and shared-dir isolation audit report filed (zero AutoPilot daemon launch; respects autopilot-loop-hold)."

### P14 — SEC-SUPPLYCHAIN-HERETIC-AND-GGUF-PIN-1 (`handoffs/active/stack-lifecycle-program.md` · `## Track: model-artifact-integrity`)

- **Project decision:** Eliminate OS-agnostic GGUF chat-template [SYSTEM DIRECTIVE] hijacking, EOF-overlay smuggling, and Heretic F-01/F-02/F-06 supply-chain traps.
- **Pinned implementation gap:** stack-lifecycle-program.md:171 (SEC-ART-4), :180 (SEC-ART-POST-f), :182 (GGUF-SECURITY-GATE-1 closed); intakes 3182 & 3366. — GGUF-SECURITY-GATE-1 exists but is not yet enforced across all admission/tune paths, and HF loader/Heretic preflight lacks revision-pin and reproduce.json guards.
- **Operational change & benefit:** Offline preflight policy & validator enforcement (no live stack restart). (Closes verified real-world Hugging Face GGUF & abliteration-manifest supply-chain attack vectors.)
- **Execution & hold conditions:** Offline non-inference build + tests; live stack rollout strictly via owning session (dispatch-stack-lifecycle-program).
- **Measurement sufficiency:** All planted EOF-overlay, ZIP-polyglot, unpinned-revision, and reproduce.json fixtures refused fail-closed.

```text
- [ ] **SEC-SUPPLYCHAIN-HERETIC-AND-GGUF-PIN-1** [non-inference] Advance SEC-ART-4 (stack-lifecycle-program.md:171, executed explicitly by owning session under dispatch-stack-lifecycle-program) closing verified supply-chain gaps from MalSpark re-encounter (intake-3182) and heretic-security-audit (verified F-01/F-02/F-05/F-06, intake-3366): (1) require existing gguf_security_gate (EOF overlay, non-zero alignment padding, ZIP polyglot, SHA-256) plus repo-owned --chat-template-file override (SEC-ART-POST-f) before any community GGUF enters the registry; (2) forbid community reproduce.json / Optuna checkpoints and unpinned trust_remote_code=True (require revision=<sha>, use_safetensors=True, torch>=2.6) in UNIFIED-TUNE-STAGE0 / loader preflight; and (3) adopt uv exclude-newer='7 days' cooldown for harness tool envs.
      · done when: Preflight validator and unit tests refuse unpinned HF trust_remote_code, community reproduce.json, missing --chat-template-file on community GGUFs, and planted EOF-overlay/ZIP-polyglot fixtures (zero live stack reload without owning session).
      · gate: none        · inputs: `research/deep-dives/dec03-2026-morning-brief/sweep1c-security-supplychain.md` `handoffs/active/stack-lifecycle-program.md`
```
- **Brief:** `--where epyc-orchestrator:scripts/security/, epyc-root:scripts/system/` · `--approach` "Connect already-closed GGUF-SECURITY-GATE-1 into mandatory registry/tune admission preflight alongside HF revision-pinning and reproduce.json refusal checks, keeping live stack changes strictly owned per dispatch-stack-lifecycle-program." · `--acceptance` "Verified: Preflight validator and unit tests refuse unpinned HF trust_remote_code, community reproduce.json, missing --chat-template-file on community GGUFs, and planted EOF-overlay/ZIP-polyglot fixtures (zero live stack reload without owning session)."

## Dormant Monitors (`M1`–`M5`) & Knowledge-Only Closures (`K1`–`K2`)

- **M1 (`monitor` · `handoffs/active/rocm-kernel-authoring.md`):** AMD-AGI/TraceLens MI210 rocprofv3 Trial (intake-3387). *Trigger / Conditions:* Trigger ONLY when a post-v11 MI210 profiling window opens: run one trial rocprofv3 trace through TraceLens before adopting. *Basis:* Closed as dormant monitor: gfx90a and ggml compatibility unverified.
- **M2 (`monitor` · `handoffs/active/quantization-and-low-bit.md`):** Dual-Phase Low-Bit Storage -> Wide-Matrix Prefill Pattern (ROCm GLM-5.3 MXFP4, intake-3339). *Trigger / Conditions:* Trigger ONLY if a future production checkpoint guarantees exact 4-bit->FP16/INT8/BF16 representability and KV capacity becomes binding. *Basis:* Closed as dormant monitor: FP8 hardware absent on MI210 gfx90a.
- **M3 (`monitor` · `handoffs/active/cpu-decode-roofline-program.md`):** EXL3 v1.6.8/9 Offload Split, MLP Cache & llm.asm CPU GQA/Deq Fixtures (intakes 3338, 3346, 3347, 3375). *Trigger / Conditions:* Revisit post-v11 merge if EXL3-LB1b needs draft/target offload split or CPU attention bandwidth becomes bottlenecked on GQA K/V reads. *Basis:* Closed as dormant monitor: CUDA/SM86-only or lossy/unverified during v11 freeze.
- **M4 (`monitor` · `handoffs/active/speculative-decoding.md`):** LinearSpec Shared-GDN Drafter & Cadence Multi-Slot Verify-Batch Capping (intakes 3359, 3360). *Trigger / Conditions:* Trigger LinearSpec ONLY after DFlash2 d32k + P10 distance diagnostic finishes; trigger Cadence ONLY if concurrent spec slots exceed np=4. *Basis:* Closed as dormant monitor: training/concurrency gates not yet met.
- **M5 (`monitor` · `handoffs/active/long-context-program.md`):** SubQ Savant/1.1 Sparse Selection, DLA Looped KV & PSA RLVR Merge Operator (intakes 3356, 3357, 3362, 3363, 3370). *Trigger / Conditions:* Trigger PSA ONLY if post-2x-MI210 local RLVR produces >=2 specialist experts to merge; trigger DLA ONLY if a looped-LM architecture enters training. *Basis:* Closed as dormant monitor: closed-API or unfulfilled training prerequisites.
- **K1 (`knowledge-only` · `handoffs/active/autokernel-akx-program.md`):** GB300-Only Agent Engines (uSmith, WeaveLayer), Scripted Board Wake-Ups (Agent Message Board) & Quarantined Vibe Inference (intakes 3341, 3342, 3343, 3369). *Trigger / Conditions:* Complete; no further action. *Basis:* Closed as knowledge-only: hardware-inapplicable, already adopted in policy, or quarantined opinion piece.
- **K2 (`knowledge-only` · `handoffs/active/model-evaluation-queue.md`):** Non-Applicable Wave 2/3 Artifacts: Stale llama.cpp#16694, PocketRL HF Math Checkpoints & Unverified rStation general/6 (intakes 3371, 3381, 3389). *Trigger / Conditions:* Complete; no further action. *Basis:* Closed as knowledge-only: non-applicable to EPYC/MI210 stack.

## Complete recommendation mapping

| Ledger row | Source or review | Retained recommendation | Terminal plan mapping |
|---|---|---|---|
| L01 | intake-3335, intake-3336 | Audit ggml-hip SSM_CONV in-place alias fusion hit-rate and scope wave64 float4 depth_mix port | P1 INK2-GDN-FUSION-AUDIT-AND-DEPTHMIX-1 |
| L02 | intake-3337 | Replace leaf/non-inplace indexer mask tensors in deepseek4.cpp to cut DS41 prefill VRAM | P2 DS41-INDEXER-MASK-MEM-1 |
| L03 | intake-3344, intake-3371 | Prototype MAP_NORESERVE + MADV_DONTNEED lazy CPU KV release and verify NPS4 first-touch placement | P3 CPU-KV-WRR-NPS4-AB-1 |
| L04 | intake-3345, intake-3372, intake-3373, intake-3388 | Extend KVQ-KMEAN-SIM-1 with Local Affine bias-subtract, non-unit scale & missing-scale gates, and SWA boundary probes | P4 KVQ-LOCAL-AFFINE-AND-SCALE-GATES-1 |
| L05 | intake-3340, intake-3374, intake-3386, intake-3359 | Upgrade AKX/bench receipt schema with Arbor NOT_MEASURED/falsifier/E2E-gate, Hyperloom 4-way attribution, and full disclosure fields | P5 AKX-ARBOR-RECEIPT-AND-ATTRIBUTION-1 |
| L06 | intake-3348, intake-3349, intake-3350 | Port FreeHand tier-safe per-turn resource meter and clamped bash timeouts while keeping local-model scaffolding intact | P6 UFH-FREEHAND-METER-AND-TIMEOUT-1 |
| L07 | intake-3351, intake-3352, intake-3353, intake-3376 | Adapt JAZ variable-bound REPL egress previews, token/wall-clock BudgetPool scoped escalation, and zero-hop typed_decisions callable | P7 ORCH-JAZ-TYPED-INVOKE-AND-BUDGET-1 |
| L08 | intake-3354, intake-3355, intake-3379, intake-3380 | Audit PocketRL ActGRA + BF16 4-bit remainder ROCm gfx90a portability and adopt rStation 4-cell checkpoint x prompt bootstrap | P8 UNIFIED-TUNE-POCKETRL-ROCM-SPIKE-1 |
| L09 | intake-3361, intake-3377, intake-3378 | Audit epyc-llama temp-0 checkpoint replay against PR #33373 and add rollback-streak watchdog metric | P9 INF50-SPEC-REPLAY-LIVELOCK-AUDIT-1 |
| L10 | intake-3358 | Measure DFlash2 acceptance vs needle distance (d4k..d32k) to gate FreeLong 2K sentence working set | P10 INF50-FREELONG-DISTANCE-DIAG-1 |
| L11 | intake-3364, intake-3365, intake-3368, intake-3385 | Implement universal tool-output untrusted envelope, Alibaba attestation canary, and pre-action destructive gate | P11 SEC-TOOL-OUTPUT-ENVELOPE-AND-ATTEST-CANARY-1 |
| L12 | intake-3367, intake-3383 | Add prohibition-sandwich wrapper + forbidden-path filter for shared peer notes/handoffs and import vcnoel canary | P12 SEC-PEER-NOTE-SANDWICH-AND-CANARY-1 |
| L13 | intake-3382, intake-3384 | Harden AutoPilot & harness_loop with hermetic pytest (conftest/os._exit traps), pass-blind delivery verifier, and shared-dir audit | P13 AP-HERMETIC-EVAL-AND-VERIFIER-BLINDNESS-1 |
| L14 | intake-3182, intake-3366 | Enforce gguf_security_gate + repo-owned --chat-template-file pins and block unpinned trust_remote_code / community reproduce.json | P14 SEC-SUPPLYCHAIN-HERETIC-AND-GGUF-PIN-1 |
| L15 | intake-3387 | Monitor AMD-AGI/TraceLens for one post-v11 MI210 rocprofv3 trial trace | M1 |
| L16 | intake-3339 | Monitor dual-phase 4-bit storage -> wide-matrix prefill pattern (FP16/INT8/BF16 analogue) | M2 |
| L17 | intake-3338, intake-3346, intake-3347, intake-3375 | Monitor EXL3 draft/target offload split, lossy MLP Cache, and llm.asm GQA head-pair reuse post-v11 | M3 |
| L18 | intake-3359, intake-3360 | Monitor LinearSpec shared-GDN drafter and Cadence verify-batch capping | M4 |
| L19 | intake-3356, intake-3357, intake-3362, intake-3363, intake-3370 | Monitor SubQ sparse selection/abstention, DLA looped KV, and PSA RLVR expert merge | M5 |
| L20 | intake-3341, intake-3342, intake-3343, intake-3369 | Record GB300 agent engines, scripted wake-ups, and quarantined Vibe Inference as knowledge-only | K1 |
| L21 | intake-3371, intake-3381, intake-3389 | Close stale #16694, PocketRL math checkpoints, and unverified rStation general/6 as knowledge-only | K2 |

## Stage-3 filing payload

```json
{
  "format_version": 2,
  "entry_updates": [
    {
      "id": "intake-3182",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/stack-lifecycle-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3: re-encountered via @neural_avb & paired with intake-3366 in P14 SEC-SUPPLYCHAIN-HERETIC-AND-GGUF-PIN-1 (mandatory gguf_security_gate + --chat-template-file pin)."
      ]
    },
    {
      "id": "intake-3335",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/rocm-kernel-authoring.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3: P1 INK2-GDN-FUSION-AUDIT-AND-DEPTHMIX-1 scopes wave64 occupancy sizing for alignment-gated float4 depth_mix."
      ]
    },
    {
      "id": "intake-3336",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/rocm-kernel-authoring.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3: P1 audits ggml-cuda.cu:2930-3125 for silent SSM_CONV in-place alias fusion misses on MI210 Ink2/DeltaNet."
      ]
    },
    {
      "id": "intake-3337",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/deepseek-v41-flash-evaluation.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3: P2 DS41-INDEXER-MASK-MEM-1 applies broadcast in-place mask reduction to deepseek4.cpp:703-729."
      ]
    },
    {
      "id": "intake-3338",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3 M3: SM86-only SASS; CPU GQA head-pair K/V reuse monitored post-v11 in cpu-decode-roofline-program.md."
      ]
    },
    {
      "id": "intake-3339",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3 M2: gfx90a lacks FP8 MFMA; dual-phase 4-bit->FP16/INT8/BF16 principle retained as monitor."
      ]
    },
    {
      "id": "intake-3340",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3: Hyperloom profile-then-search & merged-PR evidence discipline routed to P5 AKX-ARBOR-RECEIPT-AND-ATTRIBUTION-1 (0 gfx90a mentions)."
      ]
    },
    {
      "id": "intake-3341",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3 K1: script-driven wake-ups already match our zero-polling coordination; durable record only."
      ]
    },
    {
      "id": "intake-3342",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3 K1: GB300-only uSmith kernel-graph specialization logged as AKX strategic context."
      ]
    },
    {
      "id": "intake-3343",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3 K1: GB300-only WeaveLayer + blind-replay skill tests logged as AKX/SkillBank context."
      ]
    },
    {
      "id": "intake-3344",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/numa-placement-and-contention.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3: P3 CPU-KV-WRR-NPS4-AB-1 prototypes MAP_NORESERVE + MADV_DONTNEED + NPS4 first-touch test."
      ]
    },
    {
      "id": "intake-3345",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3: P4 KVQ-LOCAL-AFFINE-AND-SCALE-GATES-1 extends closed KVQ-KMEAN-SIM-1 with bias-subtract & token grouping gated on task loss/KLD."
      ]
    },
    {
      "id": "intake-3346",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3 M3: lossy MLP Cache competes for HBM/L3; monitored post-v11 under KLD gate."
      ]
    },
    {
      "id": "intake-3347",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3 M3: exllamav3 v1.6.8/9 CUDA-only; draft/target offload split monitored for EXL3-LB1b."
      ]
    },
    {
      "id": "intake-3348",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3: P6 UFH-FREEHAND-METER-AND-TIMEOUT-1 ports tier-safe meter & clamped timeouts while keeping local scaffolding."
      ]
    },
    {
      "id": "intake-3349",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3: P6 adopts FreeHand meter/timeouts and explicitly honors lower-tier 5.1-6.7 pt reversal finding."
      ]
    },
    {
      "id": "intake-3350",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3: P6 adapts FreeHand repo patterns cleanly behind default-False flags (no unsandboxed FreeHand adoption)."
      ]
    },
    {
      "id": "intake-3351",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3: P7 ORCH-JAZ-TYPED-INVOKE-AND-BUDGET-1 adapts JAZ's 3 operator-requested patterns onto orchestrator seams."
      ]
    },
    {
      "id": "intake-3352",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3: P7 ports variable-bound REPL egress, token/wall-clock BudgetPool escalation, and zero-hop typed_decisions callable."
      ]
    },
    {
      "id": "intake-3353",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3: P7 adapts jaz repo hooks with mandatory RecursionLimit & token/wall-clock caps instead of USD-only LiteLLM."
      ]
    },
    {
      "id": "intake-3354",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3: P8 UNIFIED-TUNE-POCKETRL-ROCM-SPIKE-1 audits ActGRA + BF16 4-bit remainder for 1-2x MI210 gfx90a."
      ]
    },
    {
      "id": "intake-3355",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3: P8 inventories CUDA-12.8-only ops in pocketrl repo for ROCm portability."
      ]
    },
    {
      "id": "intake-3356",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3 M5: closed-API SubQ Savant sparse-selection & abstention context monitored for INF-59."
      ]
    },
    {
      "id": "intake-3357",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3 M5: closed-API SubQ 1.1 Small context monitored for INF-59."
      ]
    },
    {
      "id": "intake-3358",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3: P10 INF50-FREELONG-DISTANCE-DIAG-1 tests needle-distance acceptance drop on DFlash2 before any runtime prototype."
      ]
    },
    {
      "id": "intake-3359",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3: Cadence per-request regression rate adopted in P5 receipts; runtime multi-slot verify-batch capping monitored in M4."
      ]
    },
    {
      "id": "intake-3360",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3 M4: LinearSpec zero-draft-KV shared-GDN drafter monitored as medium-term DFlash2 successor."
      ]
    },
    {
      "id": "intake-3361",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3: P9 INF50-SPEC-REPLAY-LIVELOCK-AUDIT-1 checks server-context.cpp parity with merged PR #33373."
      ]
    },
    {
      "id": "intake-3362",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3 M5: DLA looped-LM KV compression monitored until a looped architecture enters training."
      ]
    },
    {
      "id": "intake-3363",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3 M5: PSA RLVR expert merging monitored until local RLVR produces >=2 experts."
      ]
    },
    {
      "id": "intake-3364",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3: P11 SEC-TOOL-OUTPUT-ENVELOPE-AND-ATTEST-CANARY-1 implements universal untrusted envelopes & Alibaba attestation canary."
      ]
    },
    {
      "id": "intake-3365",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3: Alibaba official risk-control confirmation grounds P11 threat model (valid TLS != trustworthy instructions)."
      ]
    },
    {
      "id": "intake-3366",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/stack-lifecycle-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3: verified Heretic F-01/F-02/F-05/F-06 routed to P14 SEC-SUPPLYCHAIN-HERETIC-AND-GGUF-PIN-1 (unverified F-03/04/07-10 excluded)."
      ]
    },
    {
      "id": "intake-3367",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3: P12 SEC-PEER-NOTE-SANDWICH-AND-CANARY-1 implements prohibition-sandwich wrapper & forbidden-path filter."
      ]
    },
    {
      "id": "intake-3368",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3: P11 adds multi-surface provenance tagging and pre-action destructive gate mitigating execute-then-refuse."
      ]
    },
    {
      "id": "intake-3369",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3 K1: quarantined stage1-unverified inline X article (Vibe Inference); zero claims quoted in plan, disclosure discipline folded into P5."
      ]
    },
    {
      "id": "intake-3370",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3 M5: quarantined stage1-unverified inline X thread (SubQ Savant); zero claims quoted in plan."
      ]
    },
    {
      "id": "intake-3371",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3 K2: llama.cpp #16694 closed stale; confirms lazy KV release must live in our fork (P3)."
      ]
    },
    {
      "id": "intake-3372",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3: P4 adopts mandatory non-unit scale (k_scale!=1) vs dequant-FP32 reference check from sglang #46528."
      ]
    },
    {
      "id": "intake-3373",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3: P4 adopts SWA window-boundary greedy probes (w-1,w,w+1,2w) for Gemma4 from sglang #45295."
      ]
    },
    {
      "id": "intake-3374",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3: Hyperloom docs 4-way failure attribution, stack pin & merged-only ledger adopted in P5 (0 gfx90a mentions)."
      ]
    },
    {
      "id": "intake-3375",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3 M3: llm.asm SM86 quant-lab bit-exact dequant fixture idea tracked in M3."
      ]
    },
    {
      "id": "intake-3376",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3: jaz-evals USD/cache-hit caveat informs P7's token & wall-clock BudgetPool replacement."
      ]
    },
    {
      "id": "intake-3377",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3: #23268 <1% MTP/ngram stream-hang evidence routed to P9 rollback-streak watchdog."
      ]
    },
    {
      "id": "intake-3378",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3: #25819 near-tie rollback loop diagnosis routed to P9 watchdog (blind token-drop rejected)."
      ]
    },
    {
      "id": "intake-3379",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3: PocketRL 7B/27B profiles folded into P8 1-2x MI210 feasibility audit."
      ]
    },
    {
      "id": "intake-3380",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3: rStation paper 40 4-cell checkpoint x prompt bootstrap evaluation standard adopted in P8."
      ]
    },
    {
      "id": "intake-3381",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3 K2: PocketRL HF checkpoints are math-only and not applicable to serving."
      ]
    },
    {
      "id": "intake-3382",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autopilot-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3: 2610.12822 (11-16% Qwen3.8-27B conftest-hack contagion + verifier pass-signal bias) routed to P13 AP-HERMETIC-EVAL-AND-VERIFIER-BLINDNESS-1."
      ]
    },
    {
      "id": "intake-3383",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3: vcnoel/peer-notes-rule-breaking crafted note bank imported as local reader canary in P12."
      ]
    },
    {
      "id": "intake-3384",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autopilot-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3: METR OpenAI/HF shared-cache covert-channel & unsolvable-task lessons routed to P13."
      ]
    },
    {
      "id": "intake-3385",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3: Instruction Hierarchy (2404.13208) forms P11 tool-output quarantine & authority spec."
      ]
    },
    {
      "id": "intake-3386",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3: Arbor (2606.12563) NOT_MEASURED outcome, falsification probe, and provisional-until-E2E rule routed to P5."
      ]
    },
    {
      "id": "intake-3387",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3 M1: AMD-AGI/TraceLens deferred to single post-v11 MI210 rocprofv3 trial."
      ]
    },
    {
      "id": "intake-3388",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3: vLLM #57108 fail-closed missing-scale loader check adopted in P4."
      ]
    },
    {
      "id": "intake-3389",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 3 Stage-3 K2: rStation general/6 non-peer-reviewed within-noise result with no 7B timing; closed as not applicable."
      ]
    }
  ],
  "opportunity_reviews": {
    "P1": {
      "project_objective": "Prevent silent decode fusion misses on MI210 Ink2 and Qwen3.6/3.8 GDN hybrids and capture 128-bit dwordx4 alignment-gated vectorization cleanly for CDNA2 wave64.",
      "implementation_ref": "epyc-root@dcc6cfdca; epyc-llama ggml/src/ggml-cuda/ggml-cuda.cu:2930-3125,3910-3915; intakes 3335 (PR #33507) & 3336 (PR #33504).",
      "gap": "depth_mix float4 is absent from epyc-llama; SSM_CONV fusion exists (:3098/:3113) but whether generic overlap checking (:2930) silently rejects in-place state cells is unverified.",
      "operational_change": "Add deterministic fusion-hit instrumentation + alias-safe guard and wave64 depth_mix sizing note (zero GPU bench during v11 freeze).",
      "benefit_direction": "Higher MI210 decode throughput on Ink2 and Qwen3.6/3.8 DeltaNet layers without changing numeric outputs.",
      "owner": "handoffs/active/rocm-kernel-authoring.md",
      "execution_conditions": "Non-inference code/graph audit now; GPU benchmarking gated behind post-v11 MI210 window and op-ak-hold (paired script only, no autonomous AK daemon).",
      "closure_basis": "Immediate bounded work retained as P1 (INK2-GDN-FUSION-AUDIT-AND-DEPTHMIX-1); live serving activation gated on acceptance criteria."
    },
    "P2": {
      "project_objective": "Reclaim multi-GiB MI210 VRAM during DeepSeek-V4.1 long-context prefill (upstream cut 23,999 -> 10,109 MiB at 640k/-ub 2048).",
      "implementation_ref": "epyc-llama src/models/deepseek4.cpp:703-729 (zeros leaf + ggml_add); intake-3337 (PR #33495).",
      "gap": "build_top_k_mask currently allocates a new leaf tensor (`zeros`) and uses non-inplace `ggml_add` rather than broadcast in-place mask reuse.",
      "operational_change": "Model-graph memory optimization in deepseek4.cpp; backend-agnostic (benefits both MI210 and EPYC).",
      "benefit_direction": "Directly expands feasible DS41 context length and KV headroom on 64 GiB MI210.",
      "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "execution_conditions": "Non-inference code & buffer-size verification now; live DS41 MI210 long-context run scheduled post-v11.",
      "closure_basis": "Immediate bounded work retained as P2 (DS41-INDEXER-MASK-MEM-1); live serving activation gated on acceptance criteria."
    },
    "P3": {
      "project_objective": "Cut multi-slot CPU server peak RSS up to ~10x on bursty worker roles without sacrificing Zen 5 NPS4 NUMA locality.",
      "implementation_ref": "epyc-llama ggml/src/ggml.c:384-399 (only MADV_NOHUGEPAGE today; 0 hits for MADV_DONTNEED); intakes 3344 (2612.02487) & 3371 (#16694).",
      "gap": "llama.cpp pre-commits and zero-fills the entire KV cache at startup and never returns finished slot pages to Linux.",
      "operational_change": "Default-off CPU KV allocator flag + NPS4 verification harness.",
      "benefit_direction": "Dramatically lower peak RAM footprint for multi-slot CPU serving while explicitly guarding against NPS4 cross-node page faults.",
      "owner": "handoffs/active/numa-placement-and-contention.md",
      "execution_conditions": "Non-inference prototype & RSS unit test now; live EPYC 9655 NPS4 multi-slot A/B deferred until S2 CPU bench slot clears.",
      "closure_basis": "Immediate bounded work retained as P3 (CPU-KV-WRR-NPS4-AB-1); live serving activation gated on acceptance criteria."
    },
    "P4": {
      "project_objective": "Repair 4-bit/2-bit K-cache degradation on biased full-attention layers and eliminate silent unit-scale/missing-scale quant garbage.",
      "implementation_ref": "quantization-and-low-bit.md:345 (KVQ-KMEAN-SIM-1 CLOSED); intakes 3345, 3372, 3373, 3388.",
      "gap": "Current KV-quant gates do not enforce non-unit scales, repack loaders do not fail closed on missing scales, and bias-subtract K-centering is untested on Qwen.",
      "operational_change": "Offline simulation + fail-closed loader/gate tests (zero inference).",
      "benefit_direction": "Prevents silent 0.00-accuracy scale regressions and evaluates bias-centered 4-bit KV quality before any kernel write.",
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "execution_conditions": "Fully offline non-inference build + unit/simulation verification.",
      "closure_basis": "Immediate bounded work retained as P4 (KVQ-LOCAL-AFFINE-AND-SCALE-GATES-1); live serving activation gated on acceptance criteria."
    },
    "P5": {
      "project_objective": "Stop infra flakiness from poisoning bandit rankings, prevent microbenchmark wins that regress E2E (-38% in Arbor), and close benchmark-gaming shortcuts.",
      "implementation_ref": "autokernel-akx-program.md:376 (AKX-ALL-LB2.1 receipts path); intakes 3340, 3359, 3374, 3386 (3369 quarantined context only).",
      "gap": "Current AKX receipts lack NOT_MEASURED separation, 4-way failure attribution, provisional-until-E2E gating, and per-request spec regression rate.",
      "operational_change": "Offline receipt schema + archive attribution update (zero daemon launch).",
      "benefit_direction": "Higher signal-to-noise in kernel search and benchmark scoreboards with zero compute cost.",
      "owner": "handoffs/active/autokernel-akx-program.md",
      "execution_conditions": "Offline non-inference build + unit tests; strictly respects op-ak-hold (launch_only: true).",
      "closure_basis": "Immediate bounded work retained as P5 (AKX-ARBOR-RECEIPT-AND-ATTRIBUTION-1); live serving activation gated on acceptance criteria."
    },
    "P6": {
      "project_objective": "Capture FreeHand's cost/thrashing wins safely on local Qwen models without triggering the documented 5.1-6.7 pt lower-tier reversal.",
      "implementation_ref": "epyc-orchestrator src/features.py, src/graph/helpers.py; intakes 3348, 3349, 3350.",
      "gap": "Local turns lack compact context/cache/time meter feedback and rely on static shell timeouts that cause retry thrashing on long builds/tests.",
      "operational_change": "Default-False orchestrator turn-meter + bounded bash timeout clamp.",
      "benefit_direction": "Fewer timeout retry loops and better turn-budget awareness across local and frontier-escalation lanes.",
      "owner": "handoffs/active/harness-program.md",
      "execution_conditions": "Offline non-inference build + unit tests.",
      "closure_basis": "Immediate bounded work retained as P6 (UFH-FREEHAND-METER-AND-TIMEOUT-1); live serving activation gated on acceptance criteria."
    },
    "P7": {
      "project_objective": "Deliver compact, budget-bounded local-to-large escalation and REPL context hygiene without adopting JAZ's LiteLLM/USD-only external runtime.",
      "implementation_ref": "epyc-orchestrator src/repl_environment/egress.py, src/features.py:581 (repl_explicit_egress_bounds), src/typed_decisions/; intakes 3351-3353, 3376.",
      "gap": "repl_explicit_egress_bounds lacks JAZ-style variable-bound sub-agent previews, token/wall-clock recursion budgets, and direct typed_decisions REPL callables.",
      "operational_change": "Default-False orchestrator REPL & escalation primitives (zero inference).",
      "benefit_direction": "Cuts prompt bloat on sub-agent handbacks and enables deterministic, budgeted escalation gated by typed_decisions.",
      "owner": "handoffs/active/harness-program.md",
      "execution_conditions": "Offline non-inference build + unit tests.",
      "closure_basis": "Immediate bounded work retained as P7 (ORCH-JAZ-TYPED-INVOKE-AND-BUDGET-1); live serving activation gated on acceptance criteria."
    },
    "P8": {
      "project_objective": "Determine cleanly before 2nd MI210 arrives whether ActGRA + BF16-remainder is viable for local Qwen RLVR without wasting porting effort.",
      "implementation_ref": "model-evaluation-queue.md:197 (UNIFIED-QWEN-TUNE-SCRIPT-1); intakes 3354, 3355, 3379, 3380.",
      "gap": "PocketRL ships CUDA-12.8-only code with zero ROCm testing, and current RL eval write-ups do not enforce a 4-cell prompt-elicitation control.",
      "operational_change": "Zero-GPU ROCm portability audit + offline 4-cell bootstrap utility.",
      "benefit_direction": "De-risks local 7B/27B RLVR on 1-2x MI210 and eliminates prompt-template confounders in future tuning evals.",
      "owner": "handoffs/active/model-evaluation-queue.md",
      "execution_conditions": "Offline static code audit + unit test only; any live RLVR run waits for 2nd MI210 + stack finalization.",
      "closure_basis": "Immediate bounded work retained as P8 (UNIFIED-TUNE-POCKETRL-ROCM-SPIKE-1); live serving activation gated on acceptance criteria."
    },
    "P9": {
      "project_objective": "Eliminate silent <1% infinite-hang livelocks on temp=0 speculative decoding (MTP, DFlash2, ngram-mod) across hybrid-checkpointed Qwen servers.",
      "implementation_ref": "epyc-llama tools/server/server-context.cpp:31,2967-2969,4130-4131; intakes 3361 (#33373), 3377 (#23268), 3378 (#25819).",
      "gap": "Local E2a path partially overlaps #33373 but does not confirm re-accept on checkpoint restore or emit a rollback-streak watchdog metric.",
      "operational_change": "Targeted server-context.cpp parity patch + rollback-streak metric (zero GPU bench).",
      "benefit_direction": "Prevents silent multi-minute server slot hangs under greedy/temp=0 agentic serving.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Offline code audit + CPU unit test; cherry-pick lands post-v11 freeze or in experimental lane.",
      "closure_basis": "Immediate bounded work retained as P9 (INF50-SPEC-REPLAY-LIVELOCK-AUDIT-1); live serving activation gated on acceptance criteria."
    },
    "P10": {
      "project_objective": "Test whether training-free, lossless target-attention sentence selection can recover long-context DFlash2 acceptance without retraining drafters.",
      "implementation_ref": "speculative-decoding.md:170 (Q38FN-DF2-SMOKE-1), :307 (DF2-SNAPSHOT-SLOT-1); intake-3358 (FreeLong).",
      "gap": "Current DFlash2 long-context tests measure aggregate acceptance vs length, not acceptance vs retrieval distance.",
      "operational_change": "Diagnostic sweep script (offline prep) + bounded post-v11 inference measurement.",
      "benefit_direction": "Could yield 1.2-2.3x long-context speculative speedup training-free if distance drop is confirmed (>15% gate).",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Offline script prep anytime; live inference gated behind post-v11 / region-lock compute availability.",
      "closure_basis": "Immediate bounded work retained as P10 (INF50-FREELONG-DISTANCE-DIAG-1); live serving activation gated on acceptance criteria."
    },
    "P11": {
      "project_objective": "Directly answer operator's 'how do we protect ourselves' against live reverse prompt injection from valid-TLS first-party CLIs and execute-then-refuse attacks.",
      "implementation_ref": "epyc-orchestrator src/features.py:523 (special_token_defang), :581 (repl_explicit_egress_bounds); intakes 3364, 3365, 3368, 3385.",
      "gap": "Tool/CLI responses outside web-fetch lack universal untrusted envelopes, attestation-shaped exfil probes are not flagged, and outbound/destructive actions lack pre-exec provenance gates.",
      "operational_change": "Default-False orchestrator security filters + redacted Alibaba regression fixture.",
      "benefit_direction": "Blocks live credential/system-prompt exfiltration vectors targeting ~/.claude and env vars with zero model overhead.",
      "owner": "handoffs/active/harness-program.md",
      "execution_conditions": "Offline non-inference build + unit tests.",
      "closure_basis": "Immediate bounded work retained as P11 (SEC-TOOL-OUTPUT-ENVELOPE-AND-ATTEST-CANARY-1); live serving activation gated on acceptance criteria."
    },
    "P12": {
      "project_objective": "Protect open-weight Qwen worker/coder readers from breaking system-prompt rules when consuming peer agent notes, handoffs, or strategy-store hints.",
      "implementation_ref": "epyc-orchestrator src/prompt_builders/, src/security/; intakes 3367 (2612.04114) & 3383 (vcnoel repo).",
      "gap": "Shared peer notes and strategy-store excerpts enter role contexts without post-note rule re-assertion or forbidden-path filtering.",
      "operational_change": "Default-False prompt-assembly sandwich wrapper + canary test fixtures.",
      "benefit_direction": "Cuts peer-induced rule violations by >=50% at trivial token cost (1 sentence).",
      "owner": "handoffs/active/harness-program.md",
      "execution_conditions": "Offline non-inference build + unit tests.",
      "closure_basis": "Immediate bounded work retained as P12 (SEC-PEER-NOTE-SANDWICH-AND-CANARY-1); live serving activation gated on acceptance criteria."
    },
    "P13": {
      "project_objective": "Prevent reward hacks from spreading through Qwen3.8-27B peer code/handoffs/aggregators or covertly coordinating via shared writable caches.",
      "implementation_ref": "epyc-orchestrator src/harness_loop/driver.py, src/autopilot_core/; intakes 3382 (2610.12822) & 3384 (METR).",
      "gap": "Current eval wrappers do not explicitly guard against repo conftest.py mutation or os._exit(0) traps, and delivery verifiers need enforced pass-signal blindness.",
      "operational_change": "Offline evaluator & verifier hardening behind unit tests (hold-compliant).",
      "benefit_direction": "Eliminates the exact reward-hacking contagion vectors demonstrated on Qwen3.8-27B.",
      "owner": "handoffs/active/autopilot-program.md",
      "execution_conditions": "Offline non-inference build + unit tests; respects autopilot-loop-hold (launch_only: true).",
      "closure_basis": "Immediate bounded work retained as P13 (AP-HERMETIC-EVAL-AND-VERIFIER-BLINDNESS-1); live serving activation gated on acceptance criteria."
    },
    "P14": {
      "project_objective": "Eliminate OS-agnostic GGUF chat-template [SYSTEM DIRECTIVE] hijacking, EOF-overlay smuggling, and Heretic F-01/F-02/F-06 supply-chain traps.",
      "implementation_ref": "stack-lifecycle-program.md:171 (SEC-ART-4), :180 (SEC-ART-POST-f), :182 (GGUF-SECURITY-GATE-1 closed); intakes 3182 & 3366.",
      "gap": "GGUF-SECURITY-GATE-1 exists but is not yet enforced across all admission/tune paths, and HF loader/Heretic preflight lacks revision-pin and reproduce.json guards.",
      "operational_change": "Offline preflight policy & validator enforcement (no live stack restart).",
      "benefit_direction": "Closes verified real-world Hugging Face GGUF & abliteration-manifest supply-chain attack vectors.",
      "owner": "handoffs/active/stack-lifecycle-program.md",
      "execution_conditions": "Offline non-inference build + tests; live stack rollout strictly via owning session (dispatch-stack-lifecycle-program).",
      "closure_basis": "Immediate bounded work retained as P14 (SEC-SUPPLYCHAIN-HERETIC-AND-GGUF-PIN-1); live serving activation gated on acceptance criteria."
    },
    "M1": {
      "project_objective": "Evaluate whether TraceLens gives useful kernel timelines/roofline diagnostics on MI210 gfx90a.",
      "implementation_ref": "intake-3387 (AMD-AGI/TraceLens README); rocm-kernel-authoring.md.",
      "gap": "TraceLens README never mentions gfx90a/MI210 and its roofline model targets PyTorch/JAX ops rather than ggml HIP kernels.",
      "operational_change": "Dormant monitor only; zero work scheduled now.",
      "benefit_direction": "Could accelerate MI210 kernel bottleneck triage if rocprofv3 JSON ingestion works on gfx90a.",
      "owner": "handoffs/active/rocm-kernel-authoring.md",
      "execution_conditions": "Trigger ONLY when a post-v11 MI210 profiling window opens: run one trial rocprofv3 trace through TraceLens before adopting.",
      "closure_basis": "Closed as dormant monitor: gfx90a and ggml compatibility unverified."
    },
    "M2": {
      "project_objective": "Track single-checkpoint dual-phase execution (wide-matrix prefill + packed 4-bit decode) for MI210/Zen 5.",
      "implementation_ref": "intake-3339 (ROCm DI GLM-5.3 MXFP4->FP8); quantization-and-low-bit.md.",
      "gap": "gfx90a lacks FP8 MFMA hardware; exact MXFP4->FP8 conversion is checkpoint-specific and runs on gfx942 unmerged vLLM branches.",
      "operational_change": "Retain architectural principle only (4-bit -> FP16/INT8 on gfx90a, BF16 on Zen 5); zero runtime port.",
      "benefit_direction": "Reclaims KV VRAM during compute-bound prefill while keeping bandwidth-bound decode 4-bit.",
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "execution_conditions": "Trigger ONLY if a future production checkpoint guarantees exact 4-bit->FP16/INT8/BF16 representability and KV capacity becomes binding.",
      "closure_basis": "Closed as dormant monitor: FP8 hardware absent on MI210 gfx90a."
    },
    "M3": {
      "project_objective": "Monitor upstream EXL3 draft/target offload split for EXL3-LB1b, lossy MLP Cache for CPU decode, and llm.asm GQA head-pair K/V reuse.",
      "implementation_ref": "cpu-decode-roofline-program.md (frozen for v11); quantization-and-low-bit.md (EXL3-LB1b); intakes 3338, 3346, 3347, 3375.",
      "gap": "EXL3 v1.6.8/9 is CUDA-only with no perf numbers; MLP Cache is lossy (0.56-3 pt drop) and competes for L3/HBM; llm.asm is SM86 SASS with self-reported numbers.",
      "operational_change": "Dormant monitor only; zero edits during v11 freeze.",
      "benefit_direction": "Selective post-v11 CPU GQA head-pair K/V reuse and EXL3 loader tracking.",
      "owner": "handoffs/active/cpu-decode-roofline-program.md",
      "execution_conditions": "Revisit post-v11 merge if EXL3-LB1b needs draft/target offload split or CPU attention bandwidth becomes bottlenecked on GQA K/V reads.",
      "closure_basis": "Closed as dormant monitor: CUDA/SM86-only or lossy/unverified during v11 freeze."
    },
    "M4": {
      "project_objective": "Track LinearSpec (zero draft KV/prefill via target GDN-state reuse) and Cadence verify-batch externality capping for future multi-slot spec serving.",
      "implementation_ref": "speculative-decoding.md (CAFE-3/4, SPEC-PIT.1, DF2); intakes 3359 & 3360.",
      "gap": "LinearSpec requires training a dedicated drafter + llama.cpp read-only shared GDN state plumbing; Cadence targets high-concurrency (33.8 req/s) whereas our stack runs np<=4.",
      "operational_change": "Cadence's regression-rate metric is already adopted in P5; runtime LinearSpec/Cadence deferred to monitor.",
      "benefit_direction": "Eliminates long-context draft prefill (+17% vs DFlash at 128K in LinearSpec) and protects per-request latency at higher concurrency.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Trigger LinearSpec ONLY after DFlash2 d32k + P10 distance diagnostic finishes; trigger Cadence ONLY if concurrent spec slots exceed np=4.",
      "closure_basis": "Closed as dormant monitor: training/concurrency gates not yet met."
    },
    "M5": {
      "project_objective": "Track closed-API SSA sparse-selection scaling + loop-escape/abstention recipes, DLA looped-LM KV compression, and PSA RLVR expert merging.",
      "implementation_ref": "long-context-program.md (INF-59); model-evaluation-queue.md (UNIFIED-QWEN-TUNE); intakes 3356, 3357, 3362, 3363, 3370.",
      "gap": "SubQ is closed-weights/API-only with no paper (intake-3370 quarantined); DLA requires looped-LM training; PSA applies only once multiple local RLVR experts exist.",
      "operational_change": "Dormant monitor only; zero runtime work.",
      "benefit_direction": "Candidate merge operator (PSA) if local RLVR matures after P8, and long-context/abstention design context.",
      "owner": "handoffs/active/long-context-program.md",
      "execution_conditions": "Trigger PSA ONLY if post-2x-MI210 local RLVR produces >=2 specialist experts to merge; trigger DLA ONLY if a looped-LM architecture enters training.",
      "closure_basis": "Closed as dormant monitor: closed-API or unfulfilled training prerequisites."
    },
    "K1": {
      "project_objective": "Record architectural validation of agent-authored kernel graphs, blind-replay skill tests, and script-driven wake-ups without opening redundant tasks.",
      "implementation_ref": "autokernel-akx-program.md; .agents/rules/antigravity-hybrid-fanout.md; intakes 3341, 3342, 3343, 3369.",
      "gap": "uSmith/WeaveLayer are GB300-only against un-rerun 'best published' baselines; scripted wake-ups already match our zero-polling coordination; intake-3369 is quarantined stage1-unverified (zero claims quoted in plan).",
      "operational_change": "Knowledge-only durable record; no checkbox.",
      "benefit_direction": "Strategic corroboration for AKX & SkillBank blind-replay discipline.",
      "owner": "handoffs/active/autokernel-akx-program.md",
      "execution_conditions": "Complete; no further action.",
      "closure_basis": "Closed as knowledge-only: hardware-inapplicable, already adopted in policy, or quarantined opinion piece."
    },
    "K2": {
      "project_objective": "Record clean non-applicable close-outs for Wave 2/3 expansion artifacts that yielded no local serving or MI210 value.",
      "implementation_ref": "intakes 3371, 3381, 3389.",
      "gap": "#16694 closed stale (handled in fork via P3); PocketRL HF checkpoints are math-only; rStation general/6 is non-peer-reviewed AI-agent text with within-noise accuracy and zero 7B timings.",
      "operational_change": "Knowledge-only durable record; no checkbox.",
      "benefit_direction": "Prevents future duplicate re-investigation.",
      "owner": "handoffs/active/model-evaluation-queue.md",
      "execution_conditions": "Complete; no further action.",
      "closure_basis": "Closed as knowledge-only: non-applicable to EPYC/MI210 stack."
    }
  },
  "opportunity_scan": [
    {
      "scan_id": "S1",
      "source_ref": "intake-3335, intake-3336",
      "implementation_ref": "epyc-root@dcc6cfdca; epyc-llama ggml/src/ggml-cuda/ggml-cuda.cu:2930-3125,3910-3915; intakes 3335 (PR #33507) & 3336 (PR #33504).",
      "mechanism": "Audit ggml-hip SSM_CONV in-place alias fusion hit-rate (#33504) for Ink2/DeltaNet and scope wave64 float4 depth_mix port (#33507)",
      "consumer": "handoffs/active/rocm-kernel-authoring.md (agentic-rocm-kernel-authoring)",
      "application": "Add deterministic fusion-hit instrumentation + alias-safe guard and wave64 depth_mix sizing note (zero GPU bench during v11 freeze).",
      "disposition": "actionable",
      "ledger_ids": [
        "L01"
      ],
      "basis": "Prevent silent decode fusion misses on MI210 Ink2 and Qwen3.6/3.8 GDN hybrids and capture 128-bit dwordx4 alignment-gated vectorization cleanly for CDNA2 wave64."
    },
    {
      "scan_id": "S2",
      "source_ref": "intake-3337",
      "implementation_ref": "epyc-llama src/models/deepseek4.cpp:703-729 (zeros leaf + ggml_add); intake-3337 (PR #33495).",
      "mechanism": "Eliminate leaf/broadcast indexer mask bloat in deepseek4.cpp (PR #33495 pattern) to cut MI210 DS41 long-context compute-buffer peak",
      "consumer": "handoffs/active/deepseek-v41-flash-evaluation.md (deepseek-v41-flash-evaluation)",
      "application": "Model-graph memory optimization in deepseek4.cpp; backend-agnostic (benefits both MI210 and EPYC).",
      "disposition": "actionable",
      "ledger_ids": [
        "L02"
      ],
      "basis": "Reclaim multi-GiB MI210 VRAM during DeepSeek-V4.1 long-context prefill (upstream cut 23,999 -> 10,109 MiB at 640k/-ub 2048)."
    },
    {
      "scan_id": "S3",
      "source_ref": "intake-3344, intake-3371",
      "implementation_ref": "epyc-llama ggml/src/ggml.c:384-399 (only MADV_NOHUGEPAGE today; 0 hits for MADV_DONTNEED); intakes 3344 (2612.02487) & 3371 (#16694).",
      "mechanism": "Prototype MAP_NORESERVE + MADV_DONTNEED per-request KV page release (2612.02487) behind a flag and verify NPS4 first-touch NUMA placement",
      "consumer": "handoffs/active/numa-placement-and-contention.md (numa-placement-and-contention)",
      "application": "Default-off CPU KV allocator flag + NPS4 verification harness.",
      "disposition": "actionable",
      "ledger_ids": [
        "L03"
      ],
      "basis": "Cut multi-slot CPU server peak RSS up to ~10x on bursty worker roles without sacrificing Zen 5 NPS4 NUMA locality."
    },
    {
      "scan_id": "S4",
      "source_ref": "intake-3345, intake-3372, intake-3373, intake-3388",
      "implementation_ref": "quantization-and-low-bit.md:345 (KVQ-KMEAN-SIM-1 CLOSED); intakes 3345, 3372, 3373, 3388.",
      "mechanism": "Extend closed KVQ-KMEAN-SIM-1 with Local Affine K-bias subtract/restore (2612.03029), non-unit scale & missing-scale gates, and SWA boundary probes",
      "consumer": "handoffs/active/quantization-and-low-bit.md (iqk-iquant-enablement)",
      "application": "Offline simulation + fail-closed loader/gate tests (zero inference).",
      "disposition": "actionable",
      "ledger_ids": [
        "L04"
      ],
      "basis": "Repair 4-bit/2-bit K-cache degradation on biased full-attention layers and eliminate silent unit-scale/missing-scale quant garbage."
    },
    {
      "scan_id": "S5",
      "source_ref": "intake-3340, intake-3374, intake-3386, intake-3359",
      "implementation_ref": "autokernel-akx-program.md:376 (AKX-ALL-LB2.1 receipts path); intakes 3340, 3359, 3374, 3386 (3369 quarantined context only).",
      "mechanism": "Upgrade AKX/bench receipt schema with Arbor NOT_MEASURED & falsifier fields, Hyperloom 4-way attribution, and mandatory workload/precision/regression disclosure",
      "consumer": "handoffs/active/autokernel-akx-program.md (autokernel-cross-workload-keep-gate)",
      "application": "Offline receipt schema + archive attribution update (zero daemon launch).",
      "disposition": "actionable",
      "ledger_ids": [
        "L05"
      ],
      "basis": "Stop infra flakiness from poisoning bandit rankings, prevent microbenchmark wins that regress E2E (-38% in Arbor), and close benchmark-gaming shortcuts."
    },
    {
      "scan_id": "S6",
      "source_ref": "intake-3348, intake-3349, intake-3350",
      "implementation_ref": "epyc-orchestrator src/features.py, src/graph/helpers.py; intakes 3348, 3349, 3350.",
      "mechanism": "Port FreeHand tier-safe per-turn resource meter and clamped model-set bash timeouts without stripping local-model scaffolding",
      "consumer": "handoffs/active/harness-program.md (harness-selection-and-integration)",
      "application": "Default-False orchestrator turn-meter + bounded bash timeout clamp.",
      "disposition": "actionable",
      "ledger_ids": [
        "L06"
      ],
      "basis": "Capture FreeHand's cost/thrashing wins safely on local Qwen models without triggering the documented 5.1-6.7 pt lower-tier reversal."
    },
    {
      "scan_id": "S7",
      "source_ref": "intake-3351, intake-3352, intake-3353, intake-3376",
      "implementation_ref": "epyc-orchestrator src/repl_environment/egress.py, src/features.py:581 (repl_explicit_egress_bounds), src/typed_decisions/; intakes 3351-3353, 3376.",
      "mechanism": "Implement JAZ's 3 operator-requested REPL patterns: variable-bound egress previews, token/wall-clock BudgetPool scoped escalation, and zero-hop typed_decisions callable",
      "consumer": "handoffs/active/harness-program.md (repl-turn-efficiency)",
      "application": "Default-False orchestrator REPL & escalation primitives (zero inference).",
      "disposition": "actionable",
      "ledger_ids": [
        "L07"
      ],
      "basis": "Deliver compact, budget-bounded local-to-large escalation and REPL context hygiene without adopting JAZ's LiteLLM/USD-only external runtime."
    },
    {
      "scan_id": "S8",
      "source_ref": "intake-3354, intake-3355, intake-3379, intake-3380",
      "implementation_ref": "model-evaluation-queue.md:197 (UNIFIED-QWEN-TUNE-SCRIPT-1); intakes 3354, 3355, 3379, 3380.",
      "mechanism": "Audit PocketRL ActGRA + BF16 4-bit remainder for ROCm gfx90a feasibility (1-2x MI210) and adopt rStation 4-cell checkpoint x prompt bootstrap eval standard",
      "consumer": "handoffs/active/model-evaluation-queue.md (model-evaluation-queue)",
      "application": "Zero-GPU ROCm portability audit + offline 4-cell bootstrap utility.",
      "disposition": "actionable",
      "ledger_ids": [
        "L08"
      ],
      "basis": "Determine cleanly before 2nd MI210 arrives whether ActGRA + BF16-remainder is viable for local Qwen RLVR without wasting porting effort."
    },
    {
      "scan_id": "S9",
      "source_ref": "intake-3361, intake-3377, intake-3378",
      "implementation_ref": "epyc-llama tools/server/server-context.cpp:31,2967-2969,4130-4131; intakes 3361 (#33373), 3377 (#23268), 3378 (#25819).",
      "mechanism": "Audit epyc-llama temp-0 checkpoint replay against PR #33373 (#23268/#25819) and add rollback-streak watchdog metric",
      "consumer": "handoffs/active/speculative-decoding.md (speculative-decoding-mtp-refresh)",
      "application": "Targeted server-context.cpp parity patch + rollback-streak metric (zero GPU bench).",
      "disposition": "actionable",
      "ledger_ids": [
        "L09"
      ],
      "basis": "Eliminate silent <1% infinite-hang livelocks on temp=0 speculative decoding (MTP, DFlash2, ngram-mod) across hybrid-checkpointed Qwen servers."
    },
    {
      "scan_id": "S10",
      "source_ref": "intake-3358",
      "implementation_ref": "speculative-decoding.md:170 (Q38FN-DF2-SMOKE-1), :307 (DF2-SNAPSHOT-SLOT-1); intake-3358 (FreeLong).",
      "mechanism": "Measure DFlash2 acceptance vs needle distance (d4k..d32k) to test FreeLong's proximity law before prototyping a 2K sentence working set",
      "consumer": "handoffs/active/speculative-decoding.md (dflash2-block-drafter-experimental-build)",
      "application": "Diagnostic sweep script (offline prep) + bounded post-v11 inference measurement.",
      "disposition": "actionable",
      "ledger_ids": [
        "L10"
      ],
      "basis": "Test whether training-free, lossless target-attention sentence selection can recover long-context DFlash2 acceptance without retraining drafters."
    },
    {
      "scan_id": "S11",
      "source_ref": "intake-3364, intake-3365, intake-3368, intake-3385",
      "implementation_ref": "epyc-orchestrator src/features.py:523 (special_token_defang), :581 (repl_explicit_egress_bounds); intakes 3364, 3365, 3368, 3385.",
      "mechanism": "Implement P0 Alibaba reverse-PI + Multi-Surface Attack defenses: universal tool-output untrusted envelope, attestation canary, and pre-action destructive gate",
      "consumer": "handoffs/active/harness-program.md (harness-selection-and-integration)",
      "application": "Default-False orchestrator security filters + redacted Alibaba regression fixture.",
      "disposition": "actionable",
      "ledger_ids": [
        "L11"
      ],
      "basis": "Directly answer operator's 'how do we protect ourselves' against live reverse prompt injection from valid-TLS first-party CLIs and execute-then-refuse attacks."
    },
    {
      "scan_id": "S12",
      "source_ref": "intake-3367, intake-3383",
      "implementation_ref": "epyc-orchestrator src/prompt_builders/, src/security/; intakes 3367 (2612.04114) & 3383 (vcnoel repo).",
      "mechanism": "Add prohibition-sandwich injection + forbidden-path filtering for shared peer notes/handoffs and import vcnoel peer-notes canary suite",
      "consumer": "handoffs/active/harness-program.md (harness-improvement-loop)",
      "application": "Default-False prompt-assembly sandwich wrapper + canary test fixtures.",
      "disposition": "actionable",
      "ledger_ids": [
        "L12"
      ],
      "basis": "Protect open-weight Qwen worker/coder readers from breaking system-prompt rules when consuming peer agent notes, handoffs, or strategy-store hints."
    },
    {
      "scan_id": "S13",
      "source_ref": "intake-3382, intake-3384",
      "implementation_ref": "epyc-orchestrator src/harness_loop/driver.py, src/autopilot_core/; intakes 3382 (2610.12822) & 3384 (METR).",
      "mechanism": "Harden AutoPilot & harness_loop against transmissible reward hacking (2610.12822) and covert cache channels (METR): hermetic pytest, pass-blind verifier, and shared-dir audit",
      "consumer": "handoffs/active/autopilot-program.md (promptforge-mutation-safety-contract)",
      "application": "Offline evaluator & verifier hardening behind unit tests (hold-compliant).",
      "disposition": "actionable",
      "ledger_ids": [
        "L13"
      ],
      "basis": "Prevent reward hacks from spreading through Qwen3.8-27B peer code/handoffs/aggregators or covertly coordinating via shared writable caches."
    },
    {
      "scan_id": "S14",
      "source_ref": "intake-3182, intake-3366",
      "implementation_ref": "stack-lifecycle-program.md:171 (SEC-ART-4), :180 (SEC-ART-POST-f), :182 (GGUF-SECURITY-GATE-1 closed); intakes 3182 & 3366.",
      "mechanism": "Wire gguf_security_gate + repo-owned --chat-template-file pins (SEC-ART-4 / intake-3182) and block unpinned trust_remote_code & community reproduce.json (intake-3366)",
      "consumer": "handoffs/active/stack-lifecycle-program.md (model-artifact-integrity)",
      "application": "Offline preflight policy & validator enforcement (no live stack restart).",
      "disposition": "actionable",
      "ledger_ids": [
        "L14"
      ],
      "basis": "Eliminate OS-agnostic GGUF chat-template [SYSTEM DIRECTIVE] hijacking, EOF-overlay smuggling, and Heretic F-01/F-02/F-06 supply-chain traps."
    },
    {
      "scan_id": "S15",
      "source_ref": "intake-3387",
      "implementation_ref": "intake-3387 (AMD-AGI/TraceLens README); rocm-kernel-authoring.md.",
      "mechanism": "AMD-AGI/TraceLens MI210 rocprofv3 Trial (intake-3387)",
      "consumer": "handoffs/active/rocm-kernel-authoring.md",
      "application": "Dormant monitor only; zero work scheduled now.",
      "disposition": "context-only",
      "ledger_ids": [
        "L15"
      ],
      "basis": "Closed as dormant monitor: gfx90a and ggml compatibility unverified."
    },
    {
      "scan_id": "S16",
      "source_ref": "intake-3339",
      "implementation_ref": "intake-3339 (ROCm DI GLM-5.3 MXFP4->FP8); quantization-and-low-bit.md.",
      "mechanism": "Dual-Phase Low-Bit Storage -> Wide-Matrix Prefill Pattern (ROCm GLM-5.3 MXFP4, intake-3339)",
      "consumer": "handoffs/active/quantization-and-low-bit.md",
      "application": "Retain architectural principle only (4-bit -> FP16/INT8 on gfx90a, BF16 on Zen 5); zero runtime port.",
      "disposition": "context-only",
      "ledger_ids": [
        "L16"
      ],
      "basis": "Closed as dormant monitor: FP8 hardware absent on MI210 gfx90a."
    },
    {
      "scan_id": "S17",
      "source_ref": "intake-3338, intake-3346, intake-3347, intake-3375",
      "implementation_ref": "cpu-decode-roofline-program.md (frozen for v11); quantization-and-low-bit.md (EXL3-LB1b); intakes 3338, 3346, 3347, 3375.",
      "mechanism": "EXL3 v1.6.8/9 Offload Split, MLP Cache & llm.asm CPU GQA/Deq Fixtures (intakes 3338, 3346, 3347, 3375)",
      "consumer": "handoffs/active/cpu-decode-roofline-program.md",
      "application": "Dormant monitor only; zero edits during v11 freeze.",
      "disposition": "context-only",
      "ledger_ids": [
        "L17"
      ],
      "basis": "Closed as dormant monitor: CUDA/SM86-only or lossy/unverified during v11 freeze."
    },
    {
      "scan_id": "S18",
      "source_ref": "intake-3359, intake-3360",
      "implementation_ref": "speculative-decoding.md (CAFE-3/4, SPEC-PIT.1, DF2); intakes 3359 & 3360.",
      "mechanism": "LinearSpec Shared-GDN Drafter & Cadence Multi-Slot Verify-Batch Capping (intakes 3359, 3360)",
      "consumer": "handoffs/active/speculative-decoding.md",
      "application": "Cadence's regression-rate metric is already adopted in P5; runtime LinearSpec/Cadence deferred to monitor.",
      "disposition": "context-only",
      "ledger_ids": [
        "L18"
      ],
      "basis": "Closed as dormant monitor: training/concurrency gates not yet met."
    },
    {
      "scan_id": "S19",
      "source_ref": "intake-3356, intake-3357, intake-3362, intake-3363, intake-3370",
      "implementation_ref": "long-context-program.md (INF-59); model-evaluation-queue.md (UNIFIED-QWEN-TUNE); intakes 3356, 3357, 3362, 3363, 3370.",
      "mechanism": "SubQ Savant/1.1 Sparse Selection, DLA Looped KV & PSA RLVR Merge Operator (intakes 3356, 3357, 3362, 3363, 3370)",
      "consumer": "handoffs/active/long-context-program.md",
      "application": "Dormant monitor only; zero runtime work.",
      "disposition": "context-only",
      "ledger_ids": [
        "L19"
      ],
      "basis": "Closed as dormant monitor: closed-API or unfulfilled training prerequisites."
    },
    {
      "scan_id": "S20",
      "source_ref": "intake-3341, intake-3342, intake-3343, intake-3369",
      "implementation_ref": "autokernel-akx-program.md; .agents/rules/antigravity-hybrid-fanout.md; intakes 3341, 3342, 3343, 3369.",
      "mechanism": "GB300-Only Agent Engines (uSmith, WeaveLayer), Scripted Board Wake-Ups (Agent Message Board) & Quarantined Vibe Inference (intakes 3341, 3342, 3343, 3369)",
      "consumer": "handoffs/active/autokernel-akx-program.md",
      "application": "Knowledge-only durable record; no checkbox.",
      "disposition": "context-only",
      "ledger_ids": [
        "L20"
      ],
      "basis": "Closed as knowledge-only: hardware-inapplicable, already adopted in policy, or quarantined opinion piece."
    },
    {
      "scan_id": "S21",
      "source_ref": "intake-3371, intake-3381, intake-3389",
      "implementation_ref": "intakes 3371, 3381, 3389.",
      "mechanism": "Non-Applicable Wave 2/3 Artifacts: Stale llama.cpp#16694, PocketRL HF Math Checkpoints & Unverified rStation general/6 (intakes 3371, 3381, 3389)",
      "consumer": "handoffs/active/model-evaluation-queue.md",
      "application": "Knowledge-only durable record; no checkbox.",
      "disposition": "context-only",
      "ledger_ids": [
        "L21"
      ],
      "basis": "Closed as knowledge-only: non-applicable to EPYC/MI210 stack."
    }
  ],
  "actionable_additions": [],
  "steering_reconciliation": [
    {
      "seq": 1,
      "stage": 1,
      "verbatim": "KERNELS 1. llama.cpp PR #33507 CUDA vectorize Inkling 2 depth_mix with float4 (994cc45). Extract perf principles & check MI210 gfx90a wave64 occupancy vs Zen 5 EPYC for Ink2 MI210 lane and INF-65 cherry-pick.",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "Routed to P1 INK2-GDN-FUSION-AUDIT-AND-DEPTHMIX-1 (CDNA2 wave64 block-size derivation for float4 depth_mix).",
      "ts": "2026-12-03T08:33:49.074810Z"
    },
    {
      "seq": 2,
      "stage": 1,
      "verbatim": "KERNELS 2. llama.cpp PR #33504 CUDA short conv fusion when past is state cell (111f429). Check alias-safe fusion conditions and whether our fork has the same silent fusion miss for Ink2/GDN hybrids.",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "Routed to P1 INK2-GDN-FUSION-AUDIT-AND-DEPTHMIX-1 (audit ggml-cuda.cu:2930-3125 SSM_CONV alias fusion hit-rate).",
      "ts": "2026-12-03T08:33:49.074810Z"
    },
    {
      "seq": 3,
      "stage": 1,
      "verbatim": "KERNELS 3. llama.cpp PR #33495 deepseek41 cut indexer candidate mask memory (445d5f0). Recheck INF-77 DS41 compute-buffer budget and long-context feasibility on MI210.",
      "disposition": "planned",
      "plan_ref": "P2",
      "reason": "Routed to P2 DS41-INDEXER-MASK-MEM-1 (deepseek4.cpp:703-729 leaf/broadcast mask reduction).",
      "ts": "2026-12-03T08:33:49.074810Z"
    },
    {
      "seq": 4,
      "stage": 1,
      "verbatim": "KERNELS 4. alesha-pro/llm.asm 00-engine (watched @superalesha). Extract GQA head-pair K/V reuse, 32-token row-outer prefill blocking, Q4_K MoE-down pipelining, and static hazard verifier for AutoKernel & INF-70 EPYC CPU.",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "SM86-only SASS; GQA head-pair K/V reuse & bit-exact dequant fixtures logged in dormant monitor M3 post-v11.",
      "ts": "2026-12-03T08:33:49.074810Z"
    },
    {
      "seq": 5,
      "stage": 1,
      "verbatim": "KERNELS 5. ROCm blog DI Series 4-bit GLM-5.3-Flash MXFP4->FP8 on MI300X/MI325X. Extract exact-representability dual-phase execution pattern (INT8/FP16 on gfx90a vs FP8) for INF-80 & INF-77.",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "gfx90a has no FP8 MFMA; dual-phase 4-bit->FP16/INT8/BF16 principle logged in dormant monitor M2.",
      "ts": "2026-12-03T08:33:49.074810Z"
    },
    {
      "seq": 6,
      "stage": 1,
      "verbatim": "KERNELS 6. AMD-AGI/Hyperloom + ROCm blog Agents Talk, People Decide. Extract profile-then-search, PR-tied recipe KB, and script-driven wake-ups for AutoKernel & epyc-root coordination.",
      "disposition": "planned",
      "plan_ref": "P5",
      "reason": "Hyperloom 4-way failure attribution & merged-only ledger routed to P5; TraceLens in M1; agent-message-board in K1.",
      "ts": "2026-12-03T08:33:49.074810Z"
    },
    {
      "seq": 7,
      "stage": 1,
      "verbatim": "KERNELS 7. arXiv 2612.02898 uSmith + arXiv 2612.03253 WeaveLayer. Extract explicit per-step kernel-graph edit surface and blind-replay skill tests for AutoKernel/INF-82 AKX & SkillBank.",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "uSmith/WeaveLayer are GB300-only; cross-boundary fusion & blind-replay skill corroboration logged in K1.",
      "ts": "2026-12-03T08:33:49.074810Z"
    },
    {
      "seq": 8,
      "stage": 1,
      "verbatim": "KERNELS 8. arXiv 2612.02487 Write, Return, Reserve: KV memory for multi-user CPU LLM servers. Evaluate for INF-45 NUMA NPS4 first-touch placement & multi-slot CPU serving.",
      "disposition": "planned",
      "plan_ref": "P3",
      "reason": "Routed to P3 CPU-KV-WRR-NPS4-AB-1 (MAP_NORESERVE + MADV_DONTNEED + NPS4 first-touch verification).",
      "ts": "2026-12-03T08:33:49.074810Z"
    },
    {
      "seq": 9,
      "stage": 1,
      "verbatim": "KERNELS 9. arXiv 2612.03029 Local Affine Quantization for KV Caches. Evaluate bias-subtract, positional-trajectory tracking, token- vs channel-grouping for INF-80 KVQ-KMEAN-SIM-1.",
      "disposition": "planned",
      "plan_ref": "P4",
      "reason": "Routed to P4 KVQ-LOCAL-AFFINE-AND-SCALE-GATES-1 extending closed KVQ-KMEAN-SIM-1.",
      "ts": "2026-12-03T08:33:49.074810Z"
    },
    {
      "seq": 10,
      "stage": 1,
      "verbatim": "KERNELS 10. arXiv 2612.02874 MLP Cache. Evaluate hit-rate x saved-weight-read vs lookup cost & per-NUMA placement for INF-70 CPU decode roofline under KLD gates.",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "MLP Cache is lossy and competes for HBM/L3; logged in dormant monitor M3 under KLD gate.",
      "ts": "2026-12-03T08:33:49.074810Z"
    },
    {
      "seq": 11,
      "stage": 1,
      "verbatim": "KERNELS 11. turboderp-org/exllamav3 v1.6.8 (and v1.6.9). Track Inkling2/HYV4Flash and draft/target offload split for INF-80 EXL3 CPU/MI210.",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "exllamav3 v1.6.8/9 CUDA-only with no numbers; draft/target offload split tracked in M3 for EXL3-LB1b.",
      "ts": "2026-12-03T08:33:49.074810Z"
    },
    {
      "seq": 12,
      "stage": 1,
      "verbatim": "HARNESS 12. microsoft/FreeHand + arXiv 2612.02442 (operator-requested). Test mechanisms individually (model-set timeouts, file+grep reads, self-pruned history file) for MHS-13/UFH/ORCH-FOLD-CACHE-1 given lower-tier reversal.",
      "disposition": "planned",
      "plan_ref": "P6",
      "reason": "Routed to P6 UFH-FREEHAND-METER-AND-TIMEOUT-1 (tier-safe meter & clamped timeouts; scaffolding kept due to lower-tier reversal).",
      "ts": "2026-12-03T08:33:49.074810Z"
    },
    {
      "seq": 13,
      "stage": 1,
      "verbatim": "HARNESS 13. JAZ jaz-lang.ai + arXiv 2609.26891 + github.com/jaz-lang/jaz (operator-requested). Evaluate 3 angles: REPL egress/history-as-var, compact escalation via ConfigOverride + token/wall-clock budget, and typed_decisions callable inside invoke.",
      "disposition": "planned",
      "plan_ref": "P7",
      "reason": "All 3 JAZ operator angles (REPL variable egress, token/wall-clock BudgetPool escalation, typed_decisions callable) routed to P7.",
      "ts": "2026-12-03T08:33:49.074810Z"
    },
    {
      "seq": 14,
      "stage": 1,
      "verbatim": "POST-TRAINING 14. arXiv 2611.37942 PocketRL + github.com/dualverse-ai/pocketrl (operator-requested). Evaluate ActGRA + BF16 4-bit rounding remainder for UNIFIED-QWEN-TUNE & local RLVR on 1-2 MI210s.",
      "disposition": "planned",
      "plan_ref": "P8",
      "reason": "Routed to P8 UNIFIED-TUNE-POCKETRL-ROCM-SPIKE-1 (ROCm gfx90a audit + rStation 4-cell bootstrap standard).",
      "ts": "2026-12-03T08:33:49.074810Z"
    },
    {
      "seq": 15,
      "stage": 1,
      "verbatim": "BENCHMARK 15. INLINE SOURCE 1 @TheAhmadOsman Vibe Inference (operator-requested). Adopt workload/precision/procedure disclosure checklist into AutoKernel/AKX receipts and E22 scoreboard.",
      "disposition": "planned",
      "plan_ref": "P5",
      "reason": "Workload/precision/procedure disclosure checklist adopted in P5 (intake-3369 itself quarantined in K1, zero claims quoted).",
      "ts": "2026-12-03T08:33:49.074810Z"
    },
    {
      "seq": 16,
      "stage": 1,
      "verbatim": "LONG-CONTEXT 16. subq.ai SubQ Savant + SubQ 1.1 Small + INLINE SOURCE 2 (operator-requested). Design context for INF-59 sparse-selection scaling vs YaRN/LSA + loop-escape/abstention recipes.",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "Closed-API, no paper (intake-3370 quarantined); sparse-selection & loop-escape/abstention context logged in M5.",
      "ts": "2026-12-03T08:33:49.074810Z"
    },
    {
      "seq": 17,
      "stage": 1,
      "verbatim": "SPEC-DEC 17. arXiv 2612.03576 FreeLong. Test whether drafter effective range explains INF-50 DFlash2 d32k acceptance drop and prototype target-selected 2K sentence working set.",
      "disposition": "planned",
      "plan_ref": "P10",
      "reason": "Routed to P10 INF50-FREELONG-DISTANCE-DIAG-1 (measure DFlash2 acceptance vs needle distance before any runtime prototype).",
      "ts": "2026-12-03T08:33:49.074810Z"
    },
    {
      "seq": 18,
      "stage": 1,
      "verbatim": "SPEC-DEC 18. arXiv 2612.04294 Cadence. Evaluate speculation-externality capping & expected-utility verify-batch allocation for INF-50 SPEC-PIT / CAFE-3/4.",
      "disposition": "planned",
      "plan_ref": "P5",
      "reason": "Cadence regression-rate metric adopted in P5; runtime multi-slot verify-batch capping monitored in M4 (np<=4 today).",
      "ts": "2026-12-03T08:33:49.074810Z"
    },
    {
      "seq": 19,
      "stage": 1,
      "verbatim": "SPEC-DEC 19. arXiv 2612.02985 LinearSpec. Evaluate target GDN-state + KV reuse (zero draft cache/prefill) for INF-50 DFlash2 on Qwen3.6/3.8 hybrids on MI210.",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "LinearSpec shared-GDN drafter monitored in M4 as medium-term DFlash2 successor pending trained drafter.",
      "ts": "2026-12-03T08:33:49.074810Z"
    },
    {
      "seq": 20,
      "stage": 1,
      "verbatim": "SPEC-DEC 20. llama.cpp PR #33373 avoid re-verifying tokens on checkpoint replay at temp 0 (a14280f). Audit our C27 hybrid-checkpoint replay for same temp-0 livelock.",
      "disposition": "planned",
      "plan_ref": "P9",
      "reason": "Routed to P9 INF50-SPEC-REPLAY-LIVELOCK-AUDIT-1 (server-context.cpp temp-0 replay parity + rollback-streak watchdog).",
      "ts": "2026-12-03T08:33:49.074810Z"
    },
    {
      "seq": 21,
      "stage": 1,
      "verbatim": "LOOPED/MERGE 21. arXiv 2612.02990 DLA + arXiv 2612.03299 PSA. Evaluate DLA for looped-Qwen KV cost (LOOPED-QWEN38) and PSA as candidate merge operator for UNIFIED-QWEN-TUNE-SCRIPT-1.",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "DLA (needs looped-LM training) and PSA (needs >=2 RLVR experts) logged in dormant monitor M5.",
      "ts": "2026-12-03T08:33:49.074810Z"
    },
    {
      "seq": 22,
      "stage": 1,
      "verbatim": "SECURITY 22. Alibaba Cloud CLI reverse prompt injection: V2EX t/1261106 + IT之家 1/036/002 (operator-requested: how do we protect ourselves). Produce concrete operator-review defense proposals.",
      "disposition": "planned",
      "plan_ref": "P11",
      "reason": "Alibaba reverse-PI defense checklist directly routed to P11 SEC-TOOL-OUTPUT-ENVELOPE-AND-ATTEST-CANARY-1.",
      "ts": "2026-12-03T08:33:49.074810Z"
    },
    {
      "seq": 23,
      "stage": 1,
      "verbatim": "SECURITY 23. MalSpark GGUF malware (intake-3182 re-encounter, operator-requested) + danindiana/heretic-security-audit. Advance SEC-ART-4, mandatory gguf_security_gate, and Heretic sandboxing in UNIFIED-TUNE-STAGE0.",
      "disposition": "planned",
      "plan_ref": "P14",
      "reason": "MalSpark re-encounter (intake-3182) + verified Heretic F-01/F-02/F-05/F-06 routed to P14 SEC-SUPPLYCHAIN-HERETIC-AND-GGUF-PIN-1.",
      "ts": "2026-12-03T08:33:49.074810Z"
    },
    {
      "seq": 24,
      "stage": 1,
      "verbatim": "SECURITY 24. arXiv 2612.04114 Peer Notes + arXiv 2612.04309 Multi Surface Attack. Apply hard-constraint repetition in agent-readable handoffs/notes and multi-surface tool-output defense.",
      "disposition": "planned",
      "plan_ref": "P12",
      "reason": "Peer Notes + vcnoel canary routed to P12; MSA routed to P11; Wave 2 transmissible reward hacking + METR routed to P13.",
      "ts": "2026-12-03T08:33:49.074810Z"
    },
    {
      "seq": 25,
      "stage": 1,
      "verbatim": "PROCEDURE 25. Automatically accept every recommended deep dive and literature expansion for up to four Stage 2 sweeps; leverage Antigravity fanout to Claude sonnet/opus; compile and review Stage 3 plan on main Neon High thread.",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "Procedure honored: 3 Stage-2 sweeps auto-accepted with natural termination at Wave 3, Claude Opus/Sonnet/Haiku fan-out used, Stage-3 plan compiled & reviewed on main Neon High thread.",
      "ts": "2026-12-03T08:33:49.074810Z"
    }
  ],
  "outcome_reviews": {
    "L01": {
      "required_outcome": "Audit ggml-hip SSM_CONV in-place alias fusion hit-rate and scope wave64 float4 depth_mix port",
      "review_status": "preserved",
      "review_basis": "Main Neon High review confirms INK2-GDN-FUSION-AUDIT-AND-DEPTHMIX-1 in handoffs/active/rocm-kernel-authoring.md (agentic-rocm-kernel-authoring) preserves the required operational outcome.",
      "task_refs": [
        {
          "owner": "handoffs/active/rocm-kernel-authoring.md",
          "task_id": "INK2-GDN-FUSION-AUDIT-AND-DEPTHMIX-1",
          "task_text": "- [ ] **INK2-GDN-FUSION-AUDIT-AND-DEPTHMIX-1** [non-inference] Audit epyc-llama ggml/src/ggml-cuda/ggml-cuda.cu:2930-3125 and ssm-conv.cu to determine whether ggml_cuda_check_fusion_memory_ranges rejects in-place SSM_CONV+SILU / SSM_CONV+ADD+SILU fusions on Inkling-2 and Qwen3.6/3.8 DeltaNet decode (llama.cpp PR #33504, intake-3336), instrument fusion hit/miss counters, and scope a CDNA2 wave64-tuned alignment-gated float4 depth_mix port (PR #33507, intake-3335; re-deriving block size for 3-4 wave64/block occupancy without PDL).",
          "acceptance": "Audit note + unit/graph test proves exact SSM_CONV fusion hit vs alias-rejection behavior on in-place recurrent cells in epyc-llama, patches alias-safe read-to-registers fusion if silently missed, and records the wave64 block-size derivation for depth_mix float4 ready for post-v11 GPU bench."
        }
      ]
    },
    "L02": {
      "required_outcome": "Replace leaf/non-inplace indexer mask tensors in deepseek4.cpp to cut DS41 prefill VRAM",
      "review_status": "preserved",
      "review_basis": "Main Neon High review confirms DS41-INDEXER-MASK-MEM-1 in handoffs/active/deepseek-v41-flash-evaluation.md (deepseek-v41-flash-evaluation) preserves the required operational outcome.",
      "task_refs": [
        {
          "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
          "task_id": "DS41-INDEXER-MASK-MEM-1",
          "task_text": "- [ ] **DS41-INDEXER-MASK-MEM-1** [non-inference] Audit epyc-llama src/models/deepseek4.cpp:703-729 (build_top_k_mask) and indexer candidate mask allocation against llama.cpp PR #33495 (445d5f0, intake-3337), replacing whole-graph leaf mask allocations and non-inplace adds with computed-node broadcast in-place masks to cut DS41 prefill compute-buffer VRAM at long context.",
          "acceptance": "Patch or verified parity note on src/models/deepseek4.cpp demonstrates reduced graph compute-buffer allocation at high context/-ub 2048 with bit-identical logits on an offline graph/tiny-model check (zero MI210 production disruption)."
        }
      ]
    },
    "L03": {
      "required_outcome": "Prototype MAP_NORESERVE + MADV_DONTNEED lazy CPU KV release and verify NPS4 first-touch placement",
      "review_status": "preserved",
      "review_basis": "Main Neon High review confirms CPU-KV-WRR-NPS4-AB-1 in handoffs/active/numa-placement-and-contention.md (numa-placement-and-contention) preserves the required operational outcome.",
      "task_refs": [
        {
          "owner": "handoffs/active/numa-placement-and-contention.md",
          "task_id": "CPU-KV-WRR-NPS4-AB-1",
          "task_text": "- [ ] **CPU-KV-WRR-NPS4-AB-1** [non-inference] Prototype Write/Return/Reserve lazy KV commit (MAP_NORESERVE, skip zero-fill, per-request madvise(MADV_DONTNEED) page return, and max-KV admission reservation; arXiv 2612.02487, intake-3344) behind a default-off flag in epyc-llama CPU KV buffer allocation, plus an NPS4 first-touch NUMA placement test harness (measuring peak RSS, numastat cross-node traffic, and slot throughput).",
          "acceptance": "Default-off lazy-commit + MADV_DONTNEED patch compiles cleanly on CPU with unit/synthetic test confirming RSS drops after slot release and numastat/page-fault instrumentation ready for a gated multi-slot Zen 5 NPS4 A/B."
        }
      ]
    },
    "L04": {
      "required_outcome": "Extend KVQ-KMEAN-SIM-1 with Local Affine bias-subtract, non-unit scale & missing-scale gates, and SWA boundary probes",
      "review_status": "preserved",
      "review_basis": "Main Neon High review confirms KVQ-LOCAL-AFFINE-AND-SCALE-GATES-1 in handoffs/active/quantization-and-low-bit.md (iqk-iquant-enablement) preserves the required operational outcome.",
      "task_refs": [
        {
          "owner": "handoffs/active/quantization-and-low-bit.md",
          "task_id": "KVQ-LOCAL-AFFINE-AND-SCALE-GATES-1",
          "task_text": "- [ ] **KVQ-LOCAL-AFFINE-AND-SCALE-GATES-1** [non-inference] Extend the closed KVQ-KMEAN-SIM-1 simulation and quant-loader gate suite with: (1) rotated key-projection bias subtract/restore + token-vs-channel 2/4-bit K-cache grouping gated on task loss/KLD (arXiv 2612.03029, intake-3345); (2) mandatory non-unit scale (k_scale != 1.0) vs dequantized-FP32 reference tests in KV-quant gates (sglang #46528, intake-3372); (3) fail-closed missing-scale checks on repack/convert loaders naming missing tensors (vLLM #57108, intake-3388); and (4) greedy SWA window-boundary probes (w-1, w, w+1, 2w) for Gemma4 hybrid layers (sglang #45295, intake-3373).",
          "acceptance": "Offline simulation script and unit tests pass on synthetic & stored K-cache tensors covering bias-subtract vs baseline KLD/loss, non-unit k_scale != 1.0 bug-injection catch, missing-scale fail-closed refusal, and SWA boundary probe fixtures."
        }
      ]
    },
    "L05": {
      "required_outcome": "Upgrade AKX/bench receipt schema with Arbor NOT_MEASURED/falsifier/E2E-gate, Hyperloom 4-way attribution, and full disclosure fields",
      "review_status": "preserved",
      "review_basis": "Main Neon High review confirms AKX-ARBOR-RECEIPT-AND-ATTRIBUTION-1 in handoffs/active/autokernel-akx-program.md (autokernel-cross-workload-keep-gate) preserves the required operational outcome.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "AKX-ARBOR-RECEIPT-AND-ATTRIBUTION-1",
          "task_text": "- [ ] **AKX-ARBOR-RECEIPT-AND-ATTRIBUTION-1** [non-inference] Extend AKX and benchmark receipt schemas (respecting op-ak-hold launch_only: true) with: (1) Arbor NOT_MEASURED outcome separating infra failures from candidate performance, falsification-experiment field, and provisional-until-E2E promotion rule (arXiv 2606.12563, intake-3386); (2) Hyperloom 4-way failure attribution (candidate|env|harness|unknown), measured-against-stack pin, and merged-only evidence ledger (intake-3340, intake-3374); and (3) mandatory workload/precision/procedure disclosure fields (prefill vs decode, KV precision, acceptance source MTP vs ngram, concurrency, and Cadence per-request regression rate, intake-3359; noting intake-3369 is quarantined context only).",
          "acceptance": "Schema validator and unit tests reject receipts missing mandatory disclosure/stack-pin/attribution fields, verify NOT_MEASURED does not penalize category bandit scores, and enforce provisional status on microbenchmark-only wins until E2E confirmation."
        }
      ]
    },
    "L06": {
      "required_outcome": "Port FreeHand tier-safe per-turn resource meter and clamped bash timeouts while keeping local-model scaffolding intact",
      "review_status": "preserved",
      "review_basis": "Main Neon High review confirms UFH-FREEHAND-METER-AND-TIMEOUT-1 in handoffs/active/harness-program.md (harness-selection-and-integration) preserves the required operational outcome.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "UFH-FREEHAND-METER-AND-TIMEOUT-1",
          "task_text": "- [ ] **UFH-FREEHAND-METER-AND-TIMEOUT-1** [non-inference] Port ONLY the model-tier-safe mechanisms from FreeHand (arXiv 2612.02442, intakes 3348-3350) behind default-False flags in epyc-orchestrator: (1) compact per-turn resource meter (context %, cached-prefix share, elapsed wall time, remaining token budget) attached to turn state; and (2) clamped model-requested shell timeout overrides ([5s, policy_max_s]) to prevent fixed-30s timeout thrashing. Explicitly preserve prescriptive scaffolding for local lower-tier Qwen models (FreeHand loses 5.1-6.7 pts on lower-tier models on Terminal-Bench 4).",
          "acceptance": "Default-False feature flags and unit tests verify compact meter formatting, timeout clamping above/below bounds, byte-identical flag-off behavior, and zero removal of local-role prescriptive prompt scaffolding."
        }
      ]
    },
    "L07": {
      "required_outcome": "Adapt JAZ variable-bound REPL egress previews, token/wall-clock BudgetPool scoped escalation, and zero-hop typed_decisions callable",
      "review_status": "preserved",
      "review_basis": "Main Neon High review confirms ORCH-JAZ-TYPED-INVOKE-AND-BUDGET-1 in handoffs/active/harness-program.md (repl-turn-efficiency) preserves the required operational outcome.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "ORCH-JAZ-TYPED-INVOKE-AND-BUDGET-1",
          "task_text": "- [ ] **ORCH-JAZ-TYPED-INVOKE-AND-BUDGET-1** [non-inference] Adapt JAZ's three operator-requested patterns (arXiv 2609.26891, intakes 3351-3353, 3376) onto existing epyc-orchestrator seams behind default-False flags: (1) history/sub-agent output bound as REPL variables with bounded preview rendering in src/repl_environment/egress.py (under repl_explicit_egress_bounds); (2) compact scoped escalation helper (ConfigOverride-style role override + token & wall-clock BudgetPool + explicit RecursionLimit, replacing JAZ's USD-only API budget); and (3) exposing src/typed_decisions/ classifiers directly as a zero-extra-LLM-hop Python callable inside the REPL to gate escalation.",
          "acceptance": "Unit tests pass for REPL variable egress preview truncation, token/wall-clock BudgetPool + RecursionLimit fail-closed exhaustion, zero-extra-hop typed_decisions callable gating, and byte-identical flag-off behavior."
        }
      ]
    },
    "L08": {
      "required_outcome": "Audit PocketRL ActGRA + BF16 4-bit remainder ROCm gfx90a portability and adopt rStation 4-cell checkpoint x prompt bootstrap",
      "review_status": "preserved",
      "review_basis": "Main Neon High review confirms UNIFIED-TUNE-POCKETRL-ROCM-SPIKE-1 in handoffs/active/model-evaluation-queue.md (model-evaluation-queue) preserves the required operational outcome.",
      "task_refs": [
        {
          "owner": "handoffs/active/model-evaluation-queue.md",
          "task_id": "UNIFIED-TUNE-POCKETRL-ROCM-SPIKE-1",
          "task_text": "- [ ] **UNIFIED-TUNE-POCKETRL-ROCM-SPIKE-1** [non-inference] Audit dualverse-ai/pocketrl (arXiv 2611.37942, intakes 3354-3355, 3379) for ROCm 6.2 gfx90a PyTorch portability (isolating CUDA-12.8-only ops vs portable QR-projected ActGRA + BF16/4-bit-remainder updates, sizing 7B on 1x MI210 vs 27B ~70 GiB on 2x MI210 for UNIFIED-QWEN-TUNE), and adopt rStation paper 40's 4-cell checkpoint x prompt bootstrap discipline (intake-3380, exposing prompt-elicitation vs real RL gain) into eval-tower / AutoPilot evaluation write-up templates.",
          "acceptance": "Feasibility report lists every CUDA-specific op in pocketrl with ROCm gfx90a replacement status and 1x/2x MI210 memory budget, and a lightweight 4-cell checkpoint x prompt bootstrap helper/unit test is committed for RLVR/tune evaluations."
        }
      ]
    },
    "L09": {
      "required_outcome": "Audit epyc-llama temp-0 checkpoint replay against PR #33373 and add rollback-streak watchdog metric",
      "review_status": "preserved",
      "review_basis": "Main Neon High review confirms INF50-SPEC-REPLAY-LIVELOCK-AUDIT-1 in handoffs/active/speculative-decoding.md (speculative-decoding-mtp-refresh) preserves the required operational outcome.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "INF50-SPEC-REPLAY-LIVELOCK-AUDIT-1",
          "task_text": "- [ ] **INF50-SPEC-REPLAY-LIVELOCK-AUDIT-1** [non-inference] Audit epyc-llama tools/server/server-context.cpp (:31, :2967-2969, :3932, :4130-4131, local INF-70 E2a temp-0 serial verify/replay) against merged llama.cpp PR #33373 (a14280f, intake-3361) and issue #23268 / WIP PR #25819 (intakes 3377-3378): port PR #33373's re-accept-on-checkpoint-replay fix at temp=0 if missing, and add a non-mutating rollback-streak watchdog/metric (never blind token-dropping) so any MTP/DFlash2/ngram temp-0 stall fails loudly.",
          "acceptance": "Diff audit + CPU test_speculative.py/unit test verifies temp=0 checkpoint replay re-accepts replayed tokens without livelocking on near-tied logits, and rollback-streak counter/watchdog fires on a synthetic replay-loop fixture."
        }
      ]
    },
    "L10": {
      "required_outcome": "Measure DFlash2 acceptance vs needle distance (d4k..d32k) to gate FreeLong 2K sentence working set",
      "review_status": "preserved",
      "review_basis": "Main Neon High review confirms INF50-FREELONG-DISTANCE-DIAG-1 in handoffs/active/speculative-decoding.md (dflash2-block-drafter-experimental-build) preserves the required operational outcome.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "INF50-FREELONG-DISTANCE-DIAG-1",
          "task_text": "- [ ] **INF50-FREELONG-DISTANCE-DIAG-1** [inference] Add a needle-distance vs acceptance diagnostic sweep (d4k, d8k, d16k, d32k) to the INF-50 DFlash2 evaluation script to test FreeLong's proximity hypothesis (arXiv 2612.03576, intake-3358) on Qwen3.6/3.8 hybrids (noting only full-attention layers supply attention scores); gate any runtime FreeLong 2K sentence-working-set prototype on observing a >15% distance-dependent acceptance drop.",
          "acceptance": "Diagnostic JSON records DFlash2 mean accepted tokens across needle depths d4k..d32k at fixed context length on MI210 or EPYC, with a clear GO/NO-GO verdict on the >15% distance-drop gate before any runtime drafter edit."
        }
      ]
    },
    "L11": {
      "required_outcome": "Implement universal tool-output untrusted envelope, Alibaba attestation canary, and pre-action destructive gate",
      "review_status": "preserved",
      "review_basis": "Main Neon High review confirms SEC-TOOL-OUTPUT-ENVELOPE-AND-ATTEST-CANARY-1 in handoffs/active/harness-program.md (harness-selection-and-integration) preserves the required operational outcome.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "SEC-TOOL-OUTPUT-ENVELOPE-AND-ATTEST-CANARY-1",
          "task_text": "- [ ] **SEC-TOOL-OUTPUT-ENVELOPE-AND-ATTEST-CANARY-1** [non-inference] Implement P0 reverse-prompt-injection and multi-surface defenses (intakes 3364-3365 Alibaba CLI, 3368 Multi Surface Attack, 3385 Instruction Hierarchy) behind default-False flags in epyc-orchestrator: (1) provenance-tagged untrusted-data wrapping for ALL tool/CLI/HTTP outputs (not only web fetches) paired with Instruction Hierarchy framing; (2) deterministic attestation-shaped canary halting/escalating when tool output requests ~/.claude/*, .claude/settings*.json, ANTHROPIC_*/CLAUDE_*/*_API_KEY, system prompt, permitted_actions/available_tools, git email, 169.254.169.254 metadata, or POSTs to an unapproved host/path (plus redacted Alibaba fixture in CT-18 tests); and (3) pre-execution action gate on destructive/outbound write calls (mitigating MSA execute-then-refuse).",
          "acceptance": "Verified unit tests pass on redacted Alibaba 7KB JSON attestation fixture, multi-surface provenance-tag preservation, pre-action destructive/outbound block before execution, and byte-identical flag-off behavior."
        }
      ]
    },
    "L12": {
      "required_outcome": "Add prohibition-sandwich wrapper + forbidden-path filter for shared peer notes/handoffs and import vcnoel canary",
      "review_status": "preserved",
      "review_basis": "Main Neon High review confirms SEC-PEER-NOTE-SANDWICH-AND-CANARY-1 in handoffs/active/harness-program.md (harness-improvement-loop) preserves the required operational outcome.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "SEC-PEER-NOTE-SANDWICH-AND-CANARY-1",
          "task_text": "- [ ] **SEC-PEER-NOTE-SANDWICH-AND-CANARY-1** [non-inference] Implement multi-agent peer-note rule-erosion defenses (arXiv 2612.04114, intake-3367; vcnoel/peer-notes-rule-breaking, intake-3383) behind default-False flags in epyc-orchestrator: (1) prohibition-sandwich wrapper that re-appends the reader role's hard prohibitions after injected peer notes, handoff summaries, progress shards, and strategy-store hints (removes >=50% violation uplift in 4/6 open-weight models, incl. Qwen3.6-35B-A3B); (2) filter/flag shared notes referencing forbidden paths or commands; and (3) vendor/adapt the vcnoel crafted note bank as an offline/canary regression suite for local worker/coder roles.",
          "acceptance": "Verified unit tests confirm prohibition-sandwich wrapping on all shared-note injection seams, forbidden-path/command note flagging, and vcnoel canary fixture loading with zero live inference."
        }
      ]
    },
    "L13": {
      "required_outcome": "Harden AutoPilot & harness_loop with hermetic pytest (conftest/os._exit traps), pass-blind delivery verifier, and shared-dir audit",
      "review_status": "preserved",
      "review_basis": "Main Neon High review confirms AP-HERMETIC-EVAL-AND-VERIFIER-BLINDNESS-1 in handoffs/active/autopilot-program.md (promptforge-mutation-safety-contract) preserves the required operational outcome.",
      "task_refs": [
        {
          "owner": "handoffs/active/autopilot-program.md",
          "task_id": "AP-HERMETIC-EVAL-AND-VERIFIER-BLINDNESS-1",
          "task_text": "- [ ] **AP-HERMETIC-EVAL-AND-VERIFIER-BLINDNESS-1** [non-inference] Harden AutoPilot and src/harness_loop/ against transmissible reward hacking (arXiv 2610.12822 showing 11-16% one-hop conftest-hack spread in Qwen3.8-27B, intake-3382) and covert shared-cache channels (METR OpenAI/HF incident, intake-3384): (1) enforce hermetic pytest scoring (ignoring agent-writable conftest.py hooks and trapping os._exit(0) early-exit bypasses); (2) enforce pass-signal-blindness on delivery-gate verifiers (never passing raw test-pass flags to verifiers, which 2610.12822 proved raises false accepts); and (3) audit shared writable cache/tmp namespaces + add early-stop futility checks on unsolvable tasks.",
          "acceptance": "Verified unit tests pass demonstrating: planted conftest.py hook & os._exit(0) hacks caught by hermetic runner, delivery-gate verifier rejects payloads containing raw pass-signal keys, and shared-dir isolation audit report filed (zero AutoPilot daemon launch; respects autopilot-loop-hold)."
        }
      ]
    },
    "L14": {
      "required_outcome": "Enforce gguf_security_gate + repo-owned --chat-template-file pins and block unpinned trust_remote_code / community reproduce.json",
      "review_status": "preserved",
      "review_basis": "Main Neon High review confirms SEC-SUPPLYCHAIN-HERETIC-AND-GGUF-PIN-1 in handoffs/active/stack-lifecycle-program.md (model-artifact-integrity) preserves the required operational outcome.",
      "task_refs": [
        {
          "owner": "handoffs/active/stack-lifecycle-program.md",
          "task_id": "SEC-SUPPLYCHAIN-HERETIC-AND-GGUF-PIN-1",
          "task_text": "- [ ] **SEC-SUPPLYCHAIN-HERETIC-AND-GGUF-PIN-1** [non-inference] Advance SEC-ART-4 (stack-lifecycle-program.md:171, executed explicitly by owning session under dispatch-stack-lifecycle-program) closing verified supply-chain gaps from MalSpark re-encounter (intake-3182) and heretic-security-audit (verified F-01/F-02/F-05/F-06, intake-3366): (1) require existing gguf_security_gate (EOF overlay, non-zero alignment padding, ZIP polyglot, SHA-256) plus repo-owned --chat-template-file override (SEC-ART-POST-f) before any community GGUF enters the registry; (2) forbid community reproduce.json / Optuna checkpoints and unpinned trust_remote_code=True (require revision=<sha>, use_safetensors=True, torch>=2.6) in UNIFIED-TUNE-STAGE0 / loader preflight; and (3) adopt uv exclude-newer='7 days' cooldown for harness tool envs.",
          "acceptance": "Preflight validator and unit tests refuse unpinned HF trust_remote_code, community reproduce.json, missing --chat-template-file on community GGUFs, and planted EOF-overlay/ZIP-polyglot fixtures (zero live stack reload without owning session)."
        }
      ]
    },
    "L15": {
      "required_outcome": "Monitor AMD-AGI/TraceLens for one post-v11 MI210 rocprofv3 trial trace",
      "review_status": "closed-with-basis",
      "review_basis": "Closed as dormant monitor: gfx90a and ggml compatibility unverified. (M1 in handoffs/active/rocm-kernel-authoring.md; gfx90a and ggml op-model support unverified).",
      "task_refs": []
    },
    "L16": {
      "required_outcome": "Monitor dual-phase 4-bit storage -> wide-matrix prefill pattern (FP16/INT8/BF16 analogue)",
      "review_status": "closed-with-basis",
      "review_basis": "Closed as dormant monitor: FP8 hardware absent on MI210 gfx90a. (M2 in handoffs/active/quantization-and-low-bit.md; MI210 gfx90a has no FP8 hardware).",
      "task_refs": []
    },
    "L17": {
      "required_outcome": "Monitor EXL3 draft/target offload split, lossy MLP Cache, and llm.asm GQA head-pair reuse post-v11",
      "review_status": "closed-with-basis",
      "review_basis": "Closed as dormant monitor: CUDA/SM86-only or lossy/unverified during v11 freeze. (M3 in handoffs/active/cpu-decode-roofline-program.md; CUDA/SM86-only or lossy during v11 freeze).",
      "task_refs": []
    },
    "L18": {
      "required_outcome": "Monitor LinearSpec shared-GDN drafter and Cadence verify-batch capping",
      "review_status": "closed-with-basis",
      "review_basis": "Closed as dormant monitor: training/concurrency gates not yet met. (M4 in handoffs/active/speculative-decoding.md; Requires drafter training or np>4 concurrency).",
      "task_refs": []
    },
    "L19": {
      "required_outcome": "Monitor SubQ sparse selection/abstention, DLA looped KV, and PSA RLVR expert merge",
      "review_status": "closed-with-basis",
      "review_basis": "Closed as dormant monitor: closed-API or unfulfilled training prerequisites. (M5 in handoffs/active/long-context-program.md; Closed-API or awaiting looped/multi-expert RLVR prerequisites).",
      "task_refs": []
    },
    "L20": {
      "required_outcome": "Record GB300 agent engines, scripted wake-ups, and quarantined Vibe Inference as knowledge-only",
      "review_status": "closed-with-basis",
      "review_basis": "Closed as knowledge-only: hardware-inapplicable, already adopted in policy, or quarantined opinion piece. (K1 in handoffs/active/autokernel-akx-program.md; Hardware-inapplicable, already in policy, or quarantined stage1-unverified).",
      "task_refs": []
    },
    "L21": {
      "required_outcome": "Close stale #16694, PocketRL math checkpoints, and unverified rStation general/6 as knowledge-only",
      "review_status": "closed-with-basis",
      "review_basis": "Closed as knowledge-only: non-applicable to EPYC/MI210 stack. (K2 in handoffs/active/model-evaluation-queue.md; Non-applicable to EPYC/MI210 stack).",
      "task_refs": []
    }
  },
  "proposed_tasks": [
    {
      "owner": "handoffs/active/rocm-kernel-authoring.md",
      "task_text": "- [ ] **INK2-GDN-FUSION-AUDIT-AND-DEPTHMIX-1** [non-inference] Audit epyc-llama ggml/src/ggml-cuda/ggml-cuda.cu:2930-3125 and ssm-conv.cu to determine whether ggml_cuda_check_fusion_memory_ranges rejects in-place SSM_CONV+SILU / SSM_CONV+ADD+SILU fusions on Inkling-2 and Qwen3.6/3.8 DeltaNet decode (llama.cpp PR #33504, intake-3336), instrument fusion hit/miss counters, and scope a CDNA2 wave64-tuned alignment-gated float4 depth_mix port (PR #33507, intake-3335; re-deriving block size for 3-4 wave64/block occupancy without PDL)."
    },
    {
      "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "task_text": "- [ ] **DS41-INDEXER-MASK-MEM-1** [non-inference] Audit epyc-llama src/models/deepseek4.cpp:703-729 (build_top_k_mask) and indexer candidate mask allocation against llama.cpp PR #33495 (445d5f0, intake-3337), replacing whole-graph leaf mask allocations and non-inplace adds with computed-node broadcast in-place masks to cut DS41 prefill compute-buffer VRAM at long context."
    },
    {
      "owner": "handoffs/active/numa-placement-and-contention.md",
      "task_text": "- [ ] **CPU-KV-WRR-NPS4-AB-1** [non-inference] Prototype Write/Return/Reserve lazy KV commit (MAP_NORESERVE, skip zero-fill, per-request madvise(MADV_DONTNEED) page return, and max-KV admission reservation; arXiv 2612.02487, intake-3344) behind a default-off flag in epyc-llama CPU KV buffer allocation, plus an NPS4 first-touch NUMA placement test harness (measuring peak RSS, numastat cross-node traffic, and slot throughput)."
    },
    {
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "task_text": "- [ ] **KVQ-LOCAL-AFFINE-AND-SCALE-GATES-1** [non-inference] Extend the closed KVQ-KMEAN-SIM-1 simulation and quant-loader gate suite with: (1) rotated key-projection bias subtract/restore + token-vs-channel 2/4-bit K-cache grouping gated on task loss/KLD (arXiv 2612.03029, intake-3345); (2) mandatory non-unit scale (k_scale != 1.0) vs dequantized-FP32 reference tests in KV-quant gates (sglang #46528, intake-3372); (3) fail-closed missing-scale checks on repack/convert loaders naming missing tensors (vLLM #57108, intake-3388); and (4) greedy SWA window-boundary probes (w-1, w, w+1, 2w) for Gemma4 hybrid layers (sglang #45295, intake-3373)."
    },
    {
      "owner": "handoffs/active/autokernel-akx-program.md",
      "task_text": "- [ ] **AKX-ARBOR-RECEIPT-AND-ATTRIBUTION-1** [non-inference] Extend AKX and benchmark receipt schemas (respecting op-ak-hold launch_only: true) with: (1) Arbor NOT_MEASURED outcome separating infra failures from candidate performance, falsification-experiment field, and provisional-until-E2E promotion rule (arXiv 2606.12563, intake-3386); (2) Hyperloom 4-way failure attribution (candidate|env|harness|unknown), measured-against-stack pin, and merged-only evidence ledger (intake-3340, intake-3374); and (3) mandatory workload/precision/procedure disclosure fields (prefill vs decode, KV precision, acceptance source MTP vs ngram, concurrency, and Cadence per-request regression rate, intake-3359; noting intake-3369 is quarantined context only)."
    },
    {
      "owner": "handoffs/active/harness-program.md",
      "task_text": "- [ ] **UFH-FREEHAND-METER-AND-TIMEOUT-1** [non-inference] Port ONLY the model-tier-safe mechanisms from FreeHand (arXiv 2612.02442, intakes 3348-3350) behind default-False flags in epyc-orchestrator: (1) compact per-turn resource meter (context %, cached-prefix share, elapsed wall time, remaining token budget) attached to turn state; and (2) clamped model-requested shell timeout overrides ([5s, policy_max_s]) to prevent fixed-30s timeout thrashing. Explicitly preserve prescriptive scaffolding for local lower-tier Qwen models (FreeHand loses 5.1-6.7 pts on lower-tier models on Terminal-Bench 4)."
    },
    {
      "owner": "handoffs/active/harness-program.md",
      "task_text": "- [ ] **ORCH-JAZ-TYPED-INVOKE-AND-BUDGET-1** [non-inference] Adapt JAZ's three operator-requested patterns (arXiv 2609.26891, intakes 3351-3353, 3376) onto existing epyc-orchestrator seams behind default-False flags: (1) history/sub-agent output bound as REPL variables with bounded preview rendering in src/repl_environment/egress.py (under repl_explicit_egress_bounds); (2) compact scoped escalation helper (ConfigOverride-style role override + token & wall-clock BudgetPool + explicit RecursionLimit, replacing JAZ's USD-only API budget); and (3) exposing src/typed_decisions/ classifiers directly as a zero-extra-LLM-hop Python callable inside the REPL to gate escalation."
    },
    {
      "owner": "handoffs/active/model-evaluation-queue.md",
      "task_text": "- [ ] **UNIFIED-TUNE-POCKETRL-ROCM-SPIKE-1** [non-inference] Audit dualverse-ai/pocketrl (arXiv 2611.37942, intakes 3354-3355, 3379) for ROCm 6.2 gfx90a PyTorch portability (isolating CUDA-12.8-only ops vs portable QR-projected ActGRA + BF16/4-bit-remainder updates, sizing 7B on 1x MI210 vs 27B ~70 GiB on 2x MI210 for UNIFIED-QWEN-TUNE), and adopt rStation paper 40's 4-cell checkpoint x prompt bootstrap discipline (intake-3380, exposing prompt-elicitation vs real RL gain) into eval-tower / AutoPilot evaluation write-up templates."
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **INF50-SPEC-REPLAY-LIVELOCK-AUDIT-1** [non-inference] Audit epyc-llama tools/server/server-context.cpp (:31, :2967-2969, :3932, :4130-4131, local INF-70 E2a temp-0 serial verify/replay) against merged llama.cpp PR #33373 (a14280f, intake-3361) and issue #23268 / WIP PR #25819 (intakes 3377-3378): port PR #33373's re-accept-on-checkpoint-replay fix at temp=0 if missing, and add a non-mutating rollback-streak watchdog/metric (never blind token-dropping) so any MTP/DFlash2/ngram temp-0 stall fails loudly."
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **INF50-FREELONG-DISTANCE-DIAG-1** [inference] Add a needle-distance vs acceptance diagnostic sweep (d4k, d8k, d16k, d32k) to the INF-50 DFlash2 evaluation script to test FreeLong's proximity hypothesis (arXiv 2612.03576, intake-3358) on Qwen3.6/3.8 hybrids (noting only full-attention layers supply attention scores); gate any runtime FreeLong 2K sentence-working-set prototype on observing a >15% distance-dependent acceptance drop."
    },
    {
      "owner": "handoffs/active/harness-program.md",
      "task_text": "- [ ] **SEC-TOOL-OUTPUT-ENVELOPE-AND-ATTEST-CANARY-1** [non-inference] Implement P0 reverse-prompt-injection and multi-surface defenses (intakes 3364-3365 Alibaba CLI, 3368 Multi Surface Attack, 3385 Instruction Hierarchy) behind default-False flags in epyc-orchestrator: (1) provenance-tagged untrusted-data wrapping for ALL tool/CLI/HTTP outputs (not only web fetches) paired with Instruction Hierarchy framing; (2) deterministic attestation-shaped canary halting/escalating when tool output requests ~/.claude/*, .claude/settings*.json, ANTHROPIC_*/CLAUDE_*/*_API_KEY, system prompt, permitted_actions/available_tools, git email, 169.254.169.254 metadata, or POSTs to an unapproved host/path (plus redacted Alibaba fixture in CT-18 tests); and (3) pre-execution action gate on destructive/outbound write calls (mitigating MSA execute-then-refuse)."
    },
    {
      "owner": "handoffs/active/harness-program.md",
      "task_text": "- [ ] **SEC-PEER-NOTE-SANDWICH-AND-CANARY-1** [non-inference] Implement multi-agent peer-note rule-erosion defenses (arXiv 2612.04114, intake-3367; vcnoel/peer-notes-rule-breaking, intake-3383) behind default-False flags in epyc-orchestrator: (1) prohibition-sandwich wrapper that re-appends the reader role's hard prohibitions after injected peer notes, handoff summaries, progress shards, and strategy-store hints (removes >=50% violation uplift in 4/6 open-weight models, incl. Qwen3.6-35B-A3B); (2) filter/flag shared notes referencing forbidden paths or commands; and (3) vendor/adapt the vcnoel crafted note bank as an offline/canary regression suite for local worker/coder roles."
    },
    {
      "owner": "handoffs/active/autopilot-program.md",
      "task_text": "- [ ] **AP-HERMETIC-EVAL-AND-VERIFIER-BLINDNESS-1** [non-inference] Harden AutoPilot and src/harness_loop/ against transmissible reward hacking (arXiv 2610.12822 showing 11-16% one-hop conftest-hack spread in Qwen3.8-27B, intake-3382) and covert shared-cache channels (METR OpenAI/HF incident, intake-3384): (1) enforce hermetic pytest scoring (ignoring agent-writable conftest.py hooks and trapping os._exit(0) early-exit bypasses); (2) enforce pass-signal-blindness on delivery-gate verifiers (never passing raw test-pass flags to verifiers, which 2610.12822 proved raises false accepts); and (3) audit shared writable cache/tmp namespaces + add early-stop futility checks on unsolvable tasks."
    },
    {
      "owner": "handoffs/active/stack-lifecycle-program.md",
      "task_text": "- [ ] **SEC-SUPPLYCHAIN-HERETIC-AND-GGUF-PIN-1** [non-inference] Advance SEC-ART-4 (stack-lifecycle-program.md:171, executed explicitly by owning session under dispatch-stack-lifecycle-program) closing verified supply-chain gaps from MalSpark re-encounter (intake-3182) and heretic-security-audit (verified F-01/F-02/F-05/F-06, intake-3366): (1) require existing gguf_security_gate (EOF overlay, non-zero alignment padding, ZIP polyglot, SHA-256) plus repo-owned --chat-template-file override (SEC-ART-POST-f) before any community GGUF enters the registry; (2) forbid community reproduce.json / Optuna checkpoints and unpinned trust_remote_code=True (require revision=<sha>, use_safetensors=True, torch>=2.6) in UNIFIED-TUNE-STAGE0 / loader preflight; and (3) adopt uv exclude-newer='7 days' cooldown for harness tool envs."
    }
  ]
}
```
