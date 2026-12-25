# Stage-3 Synthesis & Action Plan — Dec 25, 2026 (`intake-20261225-dec25`)

**format_version:** `2`
**Run ID:** `intake-20261225-dec25` | **Entries:** `153` new (`intake-4555`..`intake-4707`) + `2` FULL re-encounters (`intake-3057` `alesha-pro/llm.asm`, `intake-4154` `arXiv:2610.39302` Platonic JEPAs) = **`155` total entries** (`72` Wave 0 + `48` Wave 1 + `26` Wave 2 + `9` Wave 3; `4` full sweeps).
**Canonical Views Grounded Against:** `epyc-root-main@9efa23bd8` (lane HEAD), `epyc-orchestrator-main@64cabac49`, `epyc-inference-research-main@478a77892`, `llama.cpp@b50185a54`
**Verification Receipts:** `audit_stage2_quality.py --verify-capabilities` `WARN_WITH_WAIVER exit=0` (`0` unwaived findings, `3` cryptographically bound waivers strictly for WAF/403-blocked `4570`/`4624`, `report_sha256=2c97a278d03d8cfcb49a0a53d00f274210edd832b13d84515ccd37e3a87f2cdd`, file SHA-256 `5c90714317d31e1c...`, `52/52` frontier workers); `run_sc76_audit.py` (`40` shards `sonnet --effort medium`) `PASS exit=0` (`1,501/1,501`: `1,389 entailed`, `112 partial_ok`, `0 not_entailed`, `missing=0`, `duplicates=0`, file SHA-256 `affa4a08ef00a3ad...`); `validate_intake.py --check-anchors --write-marks` `1,775/1,775` verified anchors across `147` `dive-verified` entries + `8` properly held `stage1-unverified` entries (`4559`/`4560`/`4591` PDFs, `4586`/`4598`/`4609` inlines, `4570`/`4624` WAF/403).

## Proposed Action Packets (`P1`–`P15`, `27` bounded boxes: `12` `[inference]` + `15` `[non-inference]`, incl. `3` approved Colab `INF-89` pilots)

| Packet | Owner Handoff | Proposed Box ID(s) | Objective |
|---|---|---|---|
| P1 | `handoffs/active/autokernel-akx-program.md` | KERNEL-HYPERHADAMARD-GFX90A-MFMA-1, KERNEL-MMID-ADAPTIVE-WAVES-LDS-1, KERNEL-GFX90A-KV-ROW-PAD-128B-1 | Capture immediate MI210 gfx90a kernel sprint wins across FWHT output epilogues, adaptive MoE MMID dispatch, and long-context F16 KV row de-aliasing. |
| P2 | `handoffs/active/quantization-and-low-bit.md` | QUANT-FITQ2-ZEN5-DECODE-BENCH-1, KERNEL-DS41F-PINNED-EXPERT-AB-1, CPU-DS41F-REPLICA-VS-BATCH-AND-NOHZ-1 | Capture immediate EPYC 9655 Zen 5 CPU and DS41F hybrid kernel sprint wins via FITQ 2.0 trellis decode, pinned host MoE experts, and NUMA-local replica scaling. |
| P3 | `handoffs/active/autokernel-akx-program.md` | AK-NOCOMPILER-CERT-AND-FP64-ORACLE-1 | Upgrade AutoKernel keep-gate verification with contract-first equivalence, exhaustive BF16/FP16 checks, FP64-oracle eager ceilings, and accumulator-precision diagnostics. |
| P4 | `handoffs/active/model-evaluation-queue.md` | MODEL-QWEN4-THINKINGLESS-AND-THINKINGCAP-1, MODEL-NESTED-MOE-QWEN4-DS41F-PREFIX-1, EVAL-MISTRAL5-NANO-FRONTDOOR-3WAY-1 | Evaluate immediate token-saving and VRAM-fitting model levers (Thinkingless 72 KB LoRA, Nested-MoE prefixes, and Mistral-5-Nano 3-way frontdoor). |
| P5 | `handoffs/active/model-evaluation-queue.md` | MODEL-DORY2-4B-LOOPED-EVAL-1 | Evaluate NVIDIA Dory 2.0-4B looped dense hybrid SLM and k=1 self-speculation on MI210 and Zen 5 via upstream llama.cpp PRs #32765/#32766. |
| P6 | `handoffs/active/speculative-decoding.md` | SPEC-FUSESPEC-EMA-DRAFT-BUDGET-1, SPEC-DFLY21-SHARED-KV-INDEX-DESIGN-1 | Improve speculative decoding efficiency via zero-training online EMA draft-budget control and a zero-extra-KV shared sparse-KV drafter specification. |
| P7 | `handoffs/active/quantization-and-low-bit.md` | QUANT-MERGE-GGUF-SR-STAY-AND-Q4K-CODEC-1 | Enable master-weight-free Colab LoRA -> Q8_0/Q4_K_M GGUF merging on EPYC CPU with bit-exact Q4_K codecs and refusal-ablation safety gating. |
| P8 | `handoffs/active/memory-program.md` | MEM-HATCHERY-REPL-SQL-AND-MEMORAX-SCHEMA-1, MEM-DECKER-CONFLICT-AND-CIRRUS-RRF-1 | Upgrade epyc-orchestrator memory and retrieval with read-only REPL SQL/FTS5 queries, 5-field provenance, DecKER conflict detection, and Cirrus 3-index BM25 RRF. |
| P9 | `handoffs/active/harness-program.md` | HARNESS-CODE-MODE-BM25-AND-RLM-RECOVERY-1, EVAL-TRACEBENCH-MORAINE-AND-WORKSTREAM-GRAPH-1 | Strengthen RLM tool selection/recovery and standardize closed-loop serving replay, cross-harness trace lineage, and structural graph indexing. |
| P10 | `handoffs/active/harness-program.md` | HARNESS-SWARMS4SCI-DISCRIMINATING-GATE-1, HARNESS-A2UI-AND-PREFERENCE-CAPTURE-1, HARNESS-TML-PRE-EXEC-MONITOR-AND-ALDERSON-1 | Harden multi-agent verification, structured UI/human preference capture, and deterministic pre-execution sandbox containment. |
| P11 | `handoffs/active/speech-and-multimodal.md` | HARNESS-FLASHCUA-RIL-AND-XVFB-1, SPEECH-POKKA-10-CPU-TTS-COMPARATOR-1 | Accelerate desktop computer-use action encoding via FlashCUA RIL/Xvfb and benchmark Pokka 1.0 Q8 Rust CPU TTS against qwentts.cpp. |
| P12 | `handoffs/active/eval-tower-program.md` | EVAL-IRT-2PL-LADDER-AND-DECOUPLING-1 | Upgrade eval-tower methodology with 2PL IRT latent capability ladders, local-judge Decoupling transitions, and offline JEPA/visual-prefilter diagnostics. |
| P13 | `handoffs/active/colab-training-program.md` | COLAB-OPENFRONTIER-10K-SFT-PILOT-1 | Execute operator-approved <=5 G4-h OpenFrontier-10K reasoning SFT pilot on Colab G4 with ReiShI sealed holdout, merge-gguf export, and local KLD/Honeypot gating. |
| P14 | `handoffs/active/colab-training-program.md` | COLAB-FITQ2-QWEN4-CALIB-PILOT-1 | Execute gated <=4 G4-h FITQ 2.0 CUDA quantization calibration pilot on Qwen4-35B-A3B (~3 bpw) once P2 Zen 5 decode bench clears GO. |
| P15 | `handoffs/active/colab-training-program.md` | COLAB-CATALYZED-FT-4B-PILOT-1 | Execute operator-approved 1.7B-first Catalyzed Finetuning continual-learning specialist pilot on Colab G4 testing FP32 delta transplant + lambda grid. |

### P1 — Capture immediate MI210 gfx90a kernel sprint wins across FWHT output epilogues, adaptive MoE MMID dispatch, and long-context F16 KV row de-aliasing.
- **Owner:** `handoffs/active/autokernel-akx-program.md` | **Execution:** S1 MI210 isolated worktree during open Kernel Sprint prior to v14 promotion.
- **Gap & Change:** EXL3-6 output Hadamard hits 64 KiB LDS limits; mul_mat_id uses static wave/LDS configs across expert densities; MI210 F16 KV pitch bank conflicts are unscreened. -> Prototype MFMA-fragment-reordered HyperHadamard, device-side distinct-expert adaptive MMID branching without HIP graph recapture, and a bounded 128 B F16 KV row pitch + VRAM-slope screen.

#### `KERNEL-HYPERHADAMARD-GFX90A-MFMA-1` -> `handoffs/active/autokernel-akx-program.md` (`## Track: autokernel-all-devices-all-dimensions`)
- [ ] **KERNEL-HYPERHADAMARD-GFX90A-MFMA-1** [inference] Prototype HyperHadamard compile-time commutative FWHT butterfly reordering (intake-4556) matched to gfx90a wave64 v_mfma_f32_16x16x16f16/bf16 fragments to eliminate the 64 KiB LDS output-Hadamard epilogue bottleneck identified in EXL3-6, and compare against a 7-step __shfl_xor fwht128 baseline with FP64 H128 parity and rocprofv3 VGPR/LDS/cycle counters.
      · done when: FP64 H128 parity passes on MI210 gfx90a and rocprofv3 ABBA receipt compares MFMA-reordered FWHT vs __shfl_xor fwht128 and baseline EXL3-6 LDS epilogue on VGPRs, LDS bank conflicts, and cycles.
      · gate: none        · inputs: `research/deep-dives/intake-20261225-dec25/w0a.md`

#### `KERNEL-MMID-ADAPTIVE-WAVES-LDS-1` -> `handoffs/active/autokernel-akx-program.md` (`## Track: autokernel-all-devices-all-dimensions`)
- [ ] **KERNEL-MMID-ADAPTIVE-WAVES-LDS-1** [inference] Prototype BitsEvolve/Harmony post-routing device-side distinct-expert-count branching (intake-4562) inside ggml-cuda mul_mat_id on MI210 gfx90a to dynamically adapt active wavefronts and LDS prefetch depth per routing batch without HIP graph recapture, verified with TBO exactness and paired DS41F/Q38FN/Qwen4 decode and verify ABBA.
      · done when: TBO parity passes with zero HIP graph recaptures, and paired MI210 ABBA records decode/verify latency and rocprofv3 occupancy/LDS diffs across Qwen4, Q38FN, and DS41F routing regimes.
      · gate: none        · inputs: `research/deep-dives/intake-20261225-dec25/w0c.md`

#### `KERNEL-GFX90A-KV-ROW-PAD-128B-1` -> `handoffs/active/kv-cache-program.md` (`## Track: kv-prefix-fork-and-paged-attention`)
- [ ] **KERNEL-GFX90A-KV-ROW-PAD-128B-1** [inference] Run a bounded rocprofv3 HBM2e/L2 bank-conflict screen evaluating llama.cpp PR #35769 128 B F16 KV row pitch de-aliasing (intake-4568) on MI210 gfx90a long-context decode (gated on measured attention share), and add a multi-turn HIP VRAM-slope regression guard alongside our already-integrated PR #35807 graph-exec re-instantiation (intake-4567).
      · done when: rocprofv3 HBM2e/L2 bank-conflict and attention-share ABBA receipt emits GO/NO_GO for 128 B F16 KV row padding on gfx90a, and multi-turn VRAM-slope test passes cleanly.
      · gate: none        · inputs: `research/deep-dives/intake-20261225-dec25/w0e.md`

### P2 — Capture immediate EPYC 9655 Zen 5 CPU and DS41F hybrid kernel sprint wins via FITQ 2.0 trellis decode, pinned host MoE experts, and NUMA-local replica scaling.
- **Owner:** `handoffs/active/quantization-and-low-bit.md` | **Execution:** S2 (48T Nodes 2+3 cooling-safe) and S1+S2 hybrid during open Kernel Sprint.
- **Gap & Change:** FITQ 2.0 ~3 bpw LUT-free decode is unmeasured on Zen 5 AVX-512 VNNI; KEEP DS41F runs GGML_CUDA_NO_PINNED=1; independent NPS4 replicas vs batching and IRQ/C6 Turbo behavior are unmeasured. -> Benchmark AVX-512 VNNI FITQ 2.0 vs Q4_K/IQ3_XS/EXL3 (gating P14), run paired pinned-expert DS41F hybrid ABBA honoring >=4 MiB SDMA, and measure 2x24T replicas vs batching + IRQ/C6 + --cache-ram.

#### `QUANT-FITQ2-ZEN5-DECODE-BENCH-1` -> `handoffs/active/quantization-and-low-bit.md` (`## Track: iqk-iquant-enablement`)
- [ ] **QUANT-FITQ2-ZEN5-DECODE-BENCH-1** [inference] Port FITQ 2.0's ~150-line Apache-2.0 C99 LUT-free 32-bit integer trellis decoder plus normative FORMAT.md §2.2 factored-centre epilogue (intake-4555/4625/4626) into a Zen 5 AVX-512 VNNI microbenchmark at ~3 bpw on 48T Nodes 2+3, verifying bit-exact parity against check_spec_20.py and comparing ops/weight and effective GB/s against Q4_K, IQ3_XS, and EXL3 (gating P14 Colab calibration).
      · done when: Zen 5 AVX-512 VNNI FITQ 2.0 decoder passes bit-exact check_spec_20.py parity and records paired ~3 bpw throughput/bandwidth receipt vs Q4_K/IQ3_XS/EXL3 with GO/NO_GO verdict for P14.
      · gate: none        · inputs: `research/deep-dives/intake-20261225-dec25/w0a.md research/deep-dives/intake-20261225-dec25/w1a.md`

#### `KERNEL-DS41F-PINNED-EXPERT-AB-1` -> `handoffs/active/deepseek-v41-flash-evaluation.md` (`## Track: Tasks`)
- [ ] **KERNEL-DS41F-PINNED-EXPERT-AB-1** [inference] Run a paired DeepSeek-V4.1-Flash hybrid ABBA (48T Nodes 2+3 + 2x MI210) testing Strata PR #11236's pinned host-resident MoE expert hypothesis (intake-4557) by removing GGML_CUDA_NO_PINNED=1 on our KEEP recipe while honoring ROCm's >=4 MiB SDMA transfer threshold vs CU-blit stalls, measuring prefill, decode, and NPS4 page locality.
      · done when: Paired ABBA JSON receipt compares pinned vs unpinned host-resident DS41F experts on pp512/pp4096/tg128, SDMA vs CU-blit transfer stalls, and NPS4 memory locality with 0 logit drift.
      · gate: none        · inputs: `research/deep-dives/intake-20261225-dec25/w0a.md`

#### `CPU-DS41F-REPLICA-VS-BATCH-AND-NOHZ-1` -> `handoffs/active/cpu-decode-roofline-program.md` (`## Track: moe-routing-tap-and-locality-measurement`)
- [ ] **CPU-DS41F-REPLICA-VS-BATCH-AND-NOHZ-1** [inference] Run a bounded EPYC 9655 NPS4 measurement (strictly within 48T Nodes 2+3 cooling envelope) testing quarantined @njess sparse-MoE hypotheses (intake-4586): independent 2x24T DS41F replicas (and Node-2/3 NUMA-pinned scaling) vs single-instance multi-slot batching, timer-IRQ / C6-Turbo sensitivity audit (evaluating nohz_full safely without disabling C6), and --cache-ram warm prompt hydration latency.
      · done when: NPS4 measurement receipt compares independent NUMA-local replicas vs single-instance batching throughput/expert-union bandwidth, records IRQ/C6 Turbo telemetry, and measures --cache-ram hydration latency.
      · gate: none        · inputs: `research/deep-dives/intake-20261225-dec25/w0k.md`

### P3 — Upgrade AutoKernel keep-gate verification with contract-first equivalence, exhaustive BF16/FP16 checks, FP64-oracle eager ceilings, and accumulator-precision diagnostics.
- **Owner:** `handoffs/active/autokernel-akx-program.md` | **Execution:** S2/S3 non-inference CPU execution in parallel with Kernel Sprint.
- **Gap & Change:** AutoKernel currently relies on sampled numeric checks rather than exhaustive 65,536-input BF16/FP16 verification, contract-first integer loop preconditions, and FP64-oracle eager ceilings. -> Add exhaustive BF16/FP16 bit-level checker, contract-first rewrite lemma checks, FP64-oracle eager-baseline error ceiling, and explicit accumulator-precision diagnostic receipts.

#### `AK-NOCOMPILER-CERT-AND-FP64-ORACLE-1` -> `handoffs/active/autokernel-akx-program.md` (`## Track: autokernel-cross-workload-keep-gate`)
- [ ] **AK-NOCOMPILER-CERT-AND-FP64-ORACLE-1** [non-inference] Harden the AutoKernel correctness and keep-gate harness using NoCompiler's contract-first equivalence preconditions, bit-vector rewrite lemma checks, and exhaustive 65,536-input bit-level BF16/FP16 verification (intake-4558/4559/4560/4627) replacing random sampling on autokernel-asm-retarget R7 bf16 CAS rounding and EPYC integer loops, plus BFL's FP64-oracle eager-baseline error ceiling (intake-4561) and ANE PR #26's explicit accumulator-precision diagnostic receipt (intake-4566/4628).
      · done when: Exhaustive 65,536-input BF16/FP16 verifier, contract-first integer loop precondition checker, FP64-oracle eager-ceiling gate, and accumulator-precision receipt pass targeted pytest and ruff on CPU.
      · gate: none        · inputs: `research/deep-dives/intake-20261225-dec25/w0b.md research/deep-dives/intake-20261225-dec25/w0c.md research/deep-dives/intake-20261225-dec25/w0d.md research/deep-dives/intake-20261225-dec25/w1a.md`

### P4 — Evaluate immediate token-saving and VRAM-fitting model levers (Thinkingless 72 KB LoRA, Nested-MoE prefixes, and Mistral-5-Nano 3-way frontdoor).
- **Owner:** `handoffs/active/model-evaluation-queue.md` | **Execution:** Thinkingless fast screen in S1 Kernel Sprint; Nested-MoE & Mistral-5-Nano deferred to post-v14 S1/S2.
- **Gap & Change:** Zero-training 72 KB Thinkingless LoRA vs ThinkingCap vs clamp is unmeasured locally; Nested-MoE intact-expert prefixes for 64 GB MI210 fit and Mistral-5-Nano low-effort frontdoor parity lack local receipts. -> Fast-screen Thinkingless + ThinkingCap inside the open Kernel Sprint; evaluate Nested-MoE 50%-75% prefixes and Mistral-5-Nano 3-way frontdoor + DeepSWE/CyberGym denominator splits post-v14.

#### `MODEL-QWEN4-THINKINGLESS-AND-THINKINGCAP-1` -> `handoffs/active/model-evaluation-queue.md` (`## Track: model-evaluation-queue`)
- [ ] **MODEL-QWEN4-THINKINGLESS-AND-THINKINGCAP-1** [inference] Evaluate the 72 KB Apache-2.0 Qwen4-35B-A3B Thinkingless rank-1 GGUF LoRA (--lora-scaled :2.0 via build_lora_mm on MI210 :8070, with GGML_FUSED_DECODE_ON=0 on any CPU arm, intake-4581) side-by-side against ThinkingCap-Qwen4-35B-A3B-GGUF Q4_K_M (intake-4640/4680) and our existing thinking-budget clamp on T2/T3/T4 holdout prompts measuring thinking-token reduction, accuracy delta, and decode overhead.
      · done when: Paired T2/T3/T4 holdout receipt compares Thinkingless LoRA (:2.0), ThinkingCap Q4_K_M, and baseline thinking-budget clamp on accuracy, thinking tokens, and decode tok/s.
      · gate: none        · inputs: `research/deep-dives/intake-20261225-dec25/w0j.md research/deep-dives/intake-20261225-dec25/w1f.md research/deep-dives/intake-20261225-dec25/w2c.md`

#### `MODEL-NESTED-MOE-QWEN4-DS41F-PREFIX-1` -> `handoffs/active/model-evaluation-queue.md` (`## Track: model-evaluation-queue`)
- [ ] **MODEL-NESTED-MOE-QWEN4-DS41F-PREFIX-1** [inference] Evaluate released Nested-MoE intact-expert prefix checkpoints for Qwen4-35B-A3B, Qwen3.8-Flash-Next, and DeepSeek-V4.1-Flash (intake-4584/4585/4646/4648/4650/4681-4684) across 50%-75% expert budgets for single-64 GB MI210 fit, throughput gain, zero-diff mapped-vs-standard loader parity, and T2/T3/T4 quality retention (preserving each base model's separate license).
      · done when: Zero-diff mapped-vs-standard loader verification passes and paired 50%/62.5%/75% prefix receipts record VRAM fit, tok/s, KLD, and T2/T3/T4 deltas against full-expert baselines.
      · gate: none        · inputs: `research/deep-dives/intake-20261225-dec25/w0k.md research/deep-dives/intake-20261225-dec25/w1h.md research/deep-dives/intake-20261225-dec25/w1i.md research/deep-dives/intake-20261225-dec25/w2d.md`

#### `EVAL-MISTRAL5-NANO-FRONTDOOR-3WAY-1` -> `handoffs/active/model-evaluation-queue.md` (`## Track: model-evaluation-queue`)
- [ ] **EVAL-MISTRAL5-NANO-FRONTDOOR-3WAY-1** [inference] Execute a scoped 3-way low-effort frontdoor benchmark comparing Mistral-5-Nano MXFP4 (low effort) vs Muse Glimmer 1.5 vs Qwen4-35B-A3B (intake-4580) with matched effort and sampler controls, and adopt Fireworks DeepSWE v1.1 / CyberGym prompt/tool-call parity checks plus explicit pass@1-vs-pass@3 and refusal/invalid/failed denominator accounting (intake-4578/4579) for DS41F and frontdoor scorecards.
      · done when: 3-way low-effort frontdoor receipt (latency, VRAM, quality under matched sampler/effort controls) and pass@1/pass@3 + refusal/invalid/failed denominator schema pass verification.
      · gate: none        · inputs: `research/deep-dives/intake-20261225-dec25/w0i.md`

### P5 — Evaluate NVIDIA Dory 2.0-4B looped dense hybrid SLM and k=1 self-speculation on MI210 and Zen 5 via upstream llama.cpp PRs #32765/#32766.
- **Owner:** `handoffs/active/model-evaluation-queue.md` | **Execution:** Deferred to post-v14 promotion on S1/S2 per operator decision #3.
- **Gap & Change:** Our llama.cpp fork lacks rectangular GDN states (#32765) and dory2.cpp (#32766), leaving looped-depth k=1..4 accuracy/latency Pareto and loop_draft self-speculation unmeasured. -> Build PR #32765+#32766 in an isolated worktree, enforce Kestrel's bit-exact per-loop KV cached-vs-prefill test, and benchmark Dory 2.0-4B k=1..4 + SandRunes #322 loop_draft.

#### `MODEL-DORY2-4B-LOOPED-EVAL-1` -> `handoffs/active/model-evaluation-queue.md` (`## Track: model-evaluation-queue`)
- [ ] **MODEL-DORY2-4B-LOOPED-EVAL-1** [inference] Port and build upstream llama.cpp PR #32765 (rectangular GDN states [S_k, S_v, H_v, n_seq], intake-4676) and PR #32766 (dory2.cpp, intake-4632) in an isolated worktree on MI210 + Zen 5, evaluate NVIDIA-Nemotron-Labs-Dory2.0-4B-GGUF (8.24 GB BF16 + local Q8/Q4, intake-4572/4573/4630/4675) across k=1..4 accuracy/latency Pareto, test k=1 self-speculation with SandRunes #322 loop_draft GDP/conv checkpointing (intake-4677), and enforce Kestrel's bit-exact per-loop KV cached-vs-prefill parity test (intake-4571/4574).
      · done when: Isolated llama.cpp build passes rectangular GDN & per-loop KV bit-exact cached-vs-prefill parity, and records MI210+Zen 5 k=1..4 accuracy/latency Pareto and k=1 self-spec speedup.
      · gate: none        · inputs: `research/deep-dives/intake-20261225-dec25/w0f.md research/deep-dives/intake-20261225-dec25/w0g.md research/deep-dives/intake-20261225-dec25/w1b.md research/deep-dives/intake-20261225-dec25/w1c.md research/deep-dives/intake-20261225-dec25/w2b.md`

### P6 — Improve speculative decoding efficiency via zero-training online EMA draft-budget control and a zero-extra-KV shared sparse-KV drafter specification.
- **Owner:** `handoffs/active/speculative-decoding.md` | **Execution:** EMA controller post-v14 S1; DFly2.1 shared-KV spec immediately executable on S3.
- **Gap & Change:** DFlash2/MTP uses static n_max/p_min across context bands; INF-50 lacks a formal shared sparse-KV + selected-index ownership/rollback spec and FMA parity lint. -> Implement FuseSpec's online latency-calibrated EMA draft-budget controller on MI210 (S1) and codify/test DFly2.1 shared-KV ownership/rollback + RoleProfile accounting + Strata #7120 FMA guard (S3).

#### `SPEC-FUSESPEC-EMA-DRAFT-BUDGET-1` -> `handoffs/active/speculative-decoding.md` (`## Track: dflash2-block-drafter-experimental-build`)
- [ ] **SPEC-FUSESPEC-EMA-DRAFT-BUDGET-1** [inference] Implement FuseSpec's zero-training online latency-calibrated EMA draft-budget controller (intake-4582, tracking ms/emitted-token EMA to dynamically choose draft width k across context bands) in llama.cpp DFlash2/MTP speculative decoding and benchmark against static n_max/p_min on MI210 across short and long contexts.
      · done when: Online EMA draft-budget controller passes unit parity and paired MI210 ABBA across 2K/16K/64K contexts comparing net tok/s and acceptance stability vs static n_max/p_min.
      · gate: none        · inputs: `research/deep-dives/intake-20261225-dec25/w0j.md`

#### `SPEC-DFLY21-SHARED-KV-INDEX-DESIGN-1` -> `handoffs/active/speculative-decoding.md` (`## Track: dflash2-block-drafter-experimental-build`)
- [ ] **SPEC-DFLY21-SHARED-KV-INDEX-DESIGN-1** [non-inference] Author and unit-test a zero-extra-KV shared sparse-KV + selected-index drafter ownership/rollback specification and RoleProfile incremental-KV/scratch memory accounting for INF-50 distilled from Tencent Hy4.1 DFly2.1 (intake-4576/4577/4636/4638/4678/4679) and Strata PR #7120's FMA-vs-separate-mul+add parity guard (1263/1263 vs 1150/1263, intake-4637).
      · done when: Shared sparse-KV ownership/rollback state-machine tests, RoleProfile scratch-budget calculator, and FMA contraction parity lint pass targeted pytest and ruff on CPU.
      · gate: none        · inputs: `research/deep-dives/intake-20261225-dec25/w0h.md research/deep-dives/intake-20261225-dec25/w1d.md research/deep-dives/intake-20261225-dec25/w1e.md research/deep-dives/intake-20261225-dec25/w2b.md research/deep-dives/intake-20261225-dec25/w2c.md`

### P7 — Enable master-weight-free Colab LoRA -> Q8_0/Q4_K_M GGUF merging on EPYC CPU with bit-exact Q4_K codecs and refusal-ablation safety gating.
- **Owner:** `handoffs/active/quantization-and-low-bit.md` | **Execution:** Immediately executable on S3/S2 CPU with 0 GPU impact.
- **Gap & Change:** Merging Colab LoRAs into quantized GGUFs currently requires 16-bit masters, lacks a verified pure-NumPy Q4_K codec, and lacks automated detection of unflagged refusal-ablation packs. -> Adopt copy-preserving binary GGUF merge (SR vs SR-Stay paired oracle), port Ablagent PR #5 Q4_K codec fixing 2 CodeRabbit bugs, and add refusal-ablation pack detector enforcing eval-tower rule 4.

#### `QUANT-MERGE-GGUF-SR-STAY-AND-Q4K-CODEC-1` -> `handoffs/active/quantization-and-low-bit.md` (`## Track: iqk-iquant-enablement`)
- [ ] **QUANT-MERGE-GGUF-SR-STAY-AND-Q4K-CODEC-1** [non-inference] Adopt copy-preserving binary GGUF LoRA merging (merge-gguf frozen-scale SR vs SR-Stay paired oracle, intake-4564/4565) and Ablagent PR #5's Apache-2.0 bit-exact NumPy Q4_K super-block codec (intake-4606, fixing its 2 CodeRabbit bugs noted in K5) for master-weight-free Colab LoRA -> Q8_0/Q4_K_M export on EPYC CPU, plus add an Ablagent/DWMIP refusal-ablation pack detector enforcing eval-tower rule 4 (intake-4607).
      · done when: Bit-exact Q4_K super-block round-trip tests (fixing both PR #5 bugs), paired SR vs SR-Stay GGUF merge oracle, and refusal-ablation detector pass targeted pytest and ruff on CPU.
      · gate: none        · inputs: `research/deep-dives/intake-20261225-dec25/w0d.md research/deep-dives/intake-20261225-dec25/w0r.md`

### P8 — Upgrade epyc-orchestrator memory and retrieval with read-only REPL SQL/FTS5 queries, 5-field provenance, DecKER conflict detection, and Cirrus 3-index BM25 RRF.
- **Owner:** `handoffs/active/memory-program.md` | **Execution:** Immediately executable on S3 with 0 GPU impact.
- **Gap & Change:** Persistent REPL lacks direct read-only SQL/FTS5 over raw event logs; memory records lack source_ids provenance & empty-memory leakage tests; kb_rag.query lacks 3-index weighted BM25 RRF and conflict detection. -> Wire Hatchery threads.query + MemoraX 5-field provenance + Memory^3 placement + Frontier Memory A/B, plus DecKER conflict detection, Cirrus 3-index BM25 RRF, and research-only DDR5 product-key microbench.

#### `MEM-HATCHERY-REPL-SQL-AND-MEMORAX-SCHEMA-1` -> `handoffs/active/memory-program.md` (`## Track: memory-program`)
- [ ] **MEM-HATCHERY-REPL-SQL-AND-MEMORAX-SCHEMA-1** [non-inference] Expose a read-only SQL/FTS5 threads.query handle over raw event logs inside epyc-orchestrator's persistent REPL (reusing event_fts and json_schema llm_batch per Hatchery intake-4590/4652), add MemoraX W1's 5-field subject_key/predicate_key/source_ids provenance schema and empty-memory leakage filter (intake-4591, respecting PDF custody K4), incorporate Memory^3's explicit-vs-parametric write/read placement rule (intake-4616), and A/B on Frontier Memory + MEME offline evals.
      · done when: Read-only REPL SQL/FTS5 threads.query handle, 5-field provenance schema + empty-memory leakage tests, Memory^3 placement policy, and Frontier Memory offline A/B pass pytest and ruff.
      · gate: none        · inputs: `research/deep-dives/intake-20261225-dec25/w0m.md research/deep-dives/intake-20261225-dec25/w0u.md research/deep-dives/intake-20261225-dec25/w1j.md`

#### `MEM-DECKER-CONFLICT-AND-CIRRUS-RRF-1` -> `handoffs/active/knowledge-pipelines.md` (`## Track: colbert-reranker-web-research`)
- [ ] **MEM-DECKER-CONFLICT-AND-CIRRUS-RRF-1** [non-inference] Prototype DecKER's masked-relation planning plus calibrated top-score/margin hybrid conflict detector (intake-4617/4667) and Cirrus-Search's 3-index weighted BM25 RRF (title/passage/full-page) over kb_rag.query with an offline multi-hop Wikipedia QA harness for MindDR (intake-4614), plus run an isolated offline EPYC DDR5 product-key top-k bandwidth microbench (intake-4619/4668, strictly research-only per CC-BY-NC-4.0 K3).
      · done when: DecKER conflict detector, 3-index weighted BM25 RRF over kb_rag.query, offline multi-hop QA eval, and isolated research-only DDR5 product-key bandwidth microbench pass pytest and ruff.
      · gate: none        · inputs: `research/deep-dives/intake-20261225-dec25/w0u.md research/deep-dives/intake-20261225-dec25/w0v.md research/deep-dives/intake-20261225-dec25/w1o.md`

### P9 — Strengthen RLM tool selection/recovery and standardize closed-loop serving replay, cross-harness trace lineage, and structural graph indexing.
- **Owner:** `handoffs/active/harness-program.md` | **Execution:** Immediately executable on S3 with 0 GPU impact.
- **Gap & Change:** Tool discovery lacks field-weighted BM25 and durable REPL resume; RLM compaction lacks router-replay tracing; trace replay lacks closed-loop fork/arrival SLO goodput and cross-harness workstream graphs. -> Implement Code Mode/Psychoscript BM25 selector + durable REPL recovery + INTELLECT-4 RLM compaction/PTC tests, and TraceBench replay + Moraine/Omega/Factory workstream graph + 4,096-D hypervector probe.

#### `HARNESS-CODE-MODE-BM25-AND-RLM-RECOVERY-1` -> `handoffs/active/harness-program.md` (`## Track: repl-turn-efficiency`)
- [ ] **HARNESS-CODE-MODE-BM25-AND-RLM-RECOVERY-1** [non-inference] Add a field-weighted BM25 tool selector and durable in-flight REPL program suspension/recovery checkpointing (Code Mode / Psychoscript, intake-4593/4653), implement INTELLECT-4 capacity-budgeted recoverable RLM compaction plus a KV-slot router-replay trace spec (intake-4575/4634/4635), and add fast-agent programmatic tool calling (PTC) wiring regression tests over OpenAI-compatible llama-server endpoints (intake-4594/4654).
      · done when: Field-weighted BM25 tool selector, suspend/resume REPL recovery tests, recoverable RLM compaction + router-replay trace schema, and PTC llama-server wiring tests pass pytest and ruff.
      · gate: none        · inputs: `research/deep-dives/intake-20261225-dec25/w0h.md research/deep-dives/intake-20261225-dec25/w0n.md research/deep-dives/intake-20261225-dec25/w1d.md research/deep-dives/intake-20261225-dec25/w1j.md`

#### `EVAL-TRACEBENCH-MORAINE-AND-WORKSTREAM-GRAPH-1` -> `handoffs/active/memory-program.md` (`## Track: unified-trace-memory-service`)
- [ ] **EVAL-TRACEBENCH-MORAINE-AND-WORKSTREAM-GRAPH-1** [non-inference] Add TraceBench closed-loop fork/arrival serving replay and SLO goodput accounting (intake-4595), Moraine cross-harness nested-worker ingestion adapters (intake-4597), TrajectDB/Omega structural lineage and contamination/attribution controls (intake-4596/4655/4687/4688), Factory outcome-owned workstream identity with shared PR/issue graph edges (intake-4598, quarantined inline K4), and a bounded offline EPYC CPU 4,096-D directed-graph hypervector structural similarity probe alongside exact CSR adjacency (intake-4602/4656-4658/4685).
      · done when: TraceBench fork/arrival replay + SLO goodput harness, Moraine/Omega ingestion & contamination tests, workstream PR-edge schema, and 4,096-D hypervector vs exact-CSR probe pass pytest and ruff.
      · gate: none        · inputs: `research/deep-dives/intake-20261225-dec25/w0n.md research/deep-dives/intake-20261225-dec25/w0o.md research/deep-dives/intake-20261225-dec25/w0q.md research/deep-dives/intake-20261225-dec25/w1k.md research/deep-dives/intake-20261225-dec25/w1l.md research/deep-dives/intake-20261225-dec25/w2e.md research/deep-dives/intake-20261225-dec25/w2f.md`

### P10 — Harden multi-agent verification, structured UI/human preference capture, and deterministic pre-execution sandbox containment.
- **Owner:** `handoffs/active/harness-program.md` | **Execution:** Immediately executable on S3 with 0 GPU impact.
- **Gap & Change:** Proactive delegation lacks discriminating-test adoption gates; front-end lacks allowlisted A2UI SSE + human-vs-system preference logs; HARNESS-NOCA lacks deterministic pre-exec monitor & TML-Honeypot suite. -> Add Swarms4Sci discriminating-test gate, A2UI allowlisted SSE + replay-nonce + Open Workspace preference capture, and TML synchronous pre-exec monitor + TML-Honeypot/DestructiveActions + Alderson shadow observer.

#### `HARNESS-SWARMS4SCI-DISCRIMINATING-GATE-1` -> `handoffs/active/routing-program.md` (`## Track: tri-role-coordinator-architecture`)
- [ ] **HARNESS-SWARMS4SCI-DISCRIMINATING-GATE-1** [non-inference] Enforce Swarms4Sci's discriminating-test verification gate (intake-4599) on proactive multi-agent delegation in epyc-orchestrator so peer claims cannot be adopted without an attached discriminating-test receipt and candidate/artifact SHA-256 digest, explicitly separating schema validity from substantive verification.
      · done when: Delegation adoption gate rejects unverified/schema-only peer claims, accepts digest-bound discriminating-test receipts, and passes targeted unit and cascade-replay pytest/ruff.
      · gate: none        · inputs: `research/deep-dives/intake-20261225-dec25/w0p.md`

#### `HARNESS-A2UI-AND-PREFERENCE-CAPTURE-1` -> `handoffs/active/harness-program.md` (`## Track: harness-selection-and-integration`)
- [ ] **HARNESS-A2UI-AND-PREFERENCE-CAPTURE-1** [non-inference] Specify and unit-test an allowlisted declarative A2UI SSE event contract with host-authorized replay-nonce action callbacks (intake-4601) paired with Univer Open Workspace's immutable human accept/reject/revise preference capture schema cleanly separated from actor=system escalations (intake-4600).
      · done when: Allowlisted A2UI SSE validator, replay-nonce callback verifier, and immutable human-vs-system preference log schema pass targeted pytest and ruff.
      · gate: none        · inputs: `research/deep-dives/intake-20261225-dec25/w0p.md`

#### `HARNESS-TML-PRE-EXEC-MONITOR-AND-ALDERSON-1` -> `handoffs/active/harness-program.md` (`## Track: agentic-serving-harness-fixes`)
- [ ] **HARNESS-TML-PRE-EXEC-MONITOR-AND-ALDERSON-1** [non-inference] Wire Taming Reward Seeking's deterministic synchronous pre-execution tool-call monitor with task-paired authorization controls plus TML-Honeypot/DestructiveActions suites (Harbor/Terminal-Bench 2.0, intake-4610/4664/4665/4691/4701) and Alderson's bounded async CPU shadow security-event observer alongside kernel enforcement (intake-4604/4662) into HARNESS-NOCA.
      · done when: Deterministic synchronous pre-exec monitor, TML-Honeypot/DestructiveActions regression suite, and async CPU shadow observer contract pass targeted pytest and ruff with zero false blocks on clean tasks.
      · gate: none        · inputs: `research/deep-dives/intake-20261225-dec25/w0q.md research/deep-dives/intake-20261225-dec25/w0s.md research/deep-dives/intake-20261225-dec25/w1m.md research/deep-dives/intake-20261225-dec25/w1n.md research/deep-dives/intake-20261225-dec25/w2g.md research/deep-dives/intake-20261225-dec25/w3a.md`

### P11 — Accelerate desktop computer-use action encoding via FlashCUA RIL/Xvfb and benchmark Pokka 1.0 Q8 Rust CPU TTS against qwentts.cpp.
- **Owner:** `handoffs/active/speech-and-multimodal.md` | **Execution:** RIL+Xvfb immediately executable on S3; Pokka CPU TTS scheduled on S2 after P2 sprint.
- **Gap & Change:** Desktop agent actions waste ~50 JSON tokens/turn without a headless Xvfb test harness; local CPU TTS lacks an isolated Pokka 1.0 Q8 comparator on CS-4 EN/IT with proper CPU-vs-Metal clock separation. -> Adopt Apache-2.0 RIL <10-tok grammar + streaming parser + elapsed-time + Linux Xvfb harness (S3) and run isolated backend='cpu' Pokka 1.0 vs qwentts.cpp benchmark (S2 post-sprint).

#### `HARNESS-FLASHCUA-RIL-AND-XVFB-1` -> `handoffs/active/speech-and-multimodal.md` (`## Track: multimodal-pipeline`)
- [ ] **HARNESS-FLASHCUA-RIL-AND-XVFB-1** [non-inference] Adopt FlashCUA's Apache-2.0 Real-time Interaction Language (RIL) compact <10-token desktop action grammar and streaming parser (intake-4587/4588/4651), elapsed-time-since-last-action prompt metadata, and a Linux Xvfb scripted-reply dry-run harness measuring token savings versus ~50-token JSON action schemas.
      · done when: RIL grammar streaming parser, elapsed-time metadata injector, and Linux Xvfb scripted-reply dry-run suite pass targeted pytest and ruff confirming <10-tok action encoding.
      · gate: none        · inputs: `research/deep-dives/intake-20261225-dec25/w0l.md research/deep-dives/intake-20261225-dec25/w1i.md`

#### `SPEECH-POKKA-10-CPU-TTS-COMPARATOR-1` -> `handoffs/active/speech-and-multimodal.md` (`## Track: multimodal-pipeline`)
- [ ] **SPEECH-POKKA-10-CPU-TTS-COMPARATOR-1** [inference] Run an isolated EPYC 9655 CPU benchmark of Pokka 1.0 (421M Q8 Rust CPU-SIMD multilingual TTS, explicitly pinned to backend='cpu', intake-4603/4659-4661/4663/4689/4690) against qwentts.cpp on CS-4 EN and IT exact-value strata while strictly separating SSE-text and first-PCM audio latency clocks (per K5 scope correction).
      · done when: Isolated EPYC CPU JSON receipt compares Pokka 1.0 Q8 vs qwentts.cpp on CS-4 EN/IT RTF, first-PCM TTFA, WER/exact-value accuracy, and RAM footprint with separate SSE-text/PCM clocks.
      · gate: none        · inputs: `research/deep-dives/intake-20261225-dec25/w0q.md research/deep-dives/intake-20261225-dec25/w1l.md research/deep-dives/intake-20261225-dec25/w1m.md research/deep-dives/intake-20261225-dec25/w2f.md`

### P12 — Upgrade eval-tower methodology with 2PL IRT latent capability ladders, local-judge Decoupling transitions, and offline JEPA/visual-prefilter diagnostics.
- **Owner:** `handoffs/active/eval-tower-program.md` | **Execution:** Immediately executable on S3 with 0 GPU impact.
- **Gap & Change:** Eval tower aggregates raw benchmark averages without 2PL IRT item-level difficulty/audit, fast-vs-slow discordant tracking, or offline cross-modal Procrustes/visual-prefilter probes. -> Implement 2PL IRT latent index + item audit, Decoupling paired discordant scorer (local judge), A^2-JEPA q(v), PRH-JEPA rho + EmbeddingGemma-2/DINOv2 Procrustes, and frozen LeT/Looped-ConvNeXt probes.

#### `EVAL-IRT-2PL-LADDER-AND-DECOUPLING-1` -> `handoffs/active/eval-tower-program.md` (`## Track: eval-tower-architecture-audit-2026-07-20`)
- [ ] **EVAL-IRT-2PL-LADDER-AND-DECOUPLING-1** [non-inference] Add an item-level 2PL IRT latent capability index with non-monotone and leave-one-benchmark item audits (intake-4613), Decoupling paired fast/slow discordant transition accounting using a local judge (replacing external ZhipuAI API judge per K3, intake-4615/4618), A^2-JEPA conditional action variance q(v) continuation-bias diagnostic (intake-4621), PRH-JEPA scene-explained rho plus offline CPU EmbeddingGemma-2 vs frozen DINOv2 orthogonal Procrustes probe (intake-4154/4669/4693-4694/4702-4704), and frozen-feature LeT / Looped-ConvNeXt compact visual prefilter diagnostics (intake-4622/4623/4670-4672/4695-4698/4705/4707).
      · done when: 2PL IRT fitter + item audit, Decoupling local-judge discordant transition scorer, A^2-JEPA q(v), PRH-JEPA Procrustes/rho probe, and frozen-feature visual prefilter diagnostics pass pytest and ruff on CPU.
      · gate: none        · inputs: `research/deep-dives/intake-20261225-dec25/w0t.md research/deep-dives/intake-20261225-dec25/w0u.md research/deep-dives/intake-20261225-dec25/w0v.md research/deep-dives/intake-20261225-dec25/w0w.md research/deep-dives/intake-20261225-dec25/w0x.md research/deep-dives/intake-20261225-dec25/w1o.md research/deep-dives/intake-20261225-dec25/w1p.md research/deep-dives/intake-20261225-dec25/w2g.md research/deep-dives/intake-20261225-dec25/w2h.md research/deep-dives/intake-20261225-dec25/w2i.md research/deep-dives/intake-20261225-dec25/w3b.md research/deep-dives/intake-20261225-dec25/w3c.md`

### P13 — Execute operator-approved <=5 G4-h OpenFrontier-10K reasoning SFT pilot on Colab G4 with ReiShI sealed holdout, merge-gguf export, and local KLD/Honeypot gating.
- **Owner:** `handoffs/active/colab-training-program.md` | **Execution:** S4 Colab Blackwell G4 immediately after active M-12b Wave 4B finishes.
- **Gap & Change:** Small local specialist models lack a verified <think>-preserving distillation pipeline coupled to binary GGUF merge and TML-Honeypot safety gates. -> Run bounded <=5 G4-h (~50-75 CU) Colab Blackwell G4 OpenFrontier-10K LoRA pilot with ReiShI nll_sum/byte_count holdout receipt, merge via P7, and gate locally.

#### `COLAB-OPENFRONTIER-10K-SFT-PILOT-1` -> `handoffs/active/colab-training-program.md` (`## Track: colab-immediate-month1`)
- [ ] **COLAB-OPENFRONTIER-10K-SFT-PILOT-1** [non-inference] Build a reasoning-preserving OpenFrontier-10K LoRA SFT/RL pilot (<=5 G4-h / ~50-75 CU est, operator-approved 2026-12-25, intake-4608/4609) on a small local target model preserving full <think> traces, excluding sandbox infra failures from preference pairs, adopting ReiShI's sealed holdout nll_sum/byte_count receipt (intake-4612), merging locally via merge-gguf (P7), and gating on local EPYC/MI210 KLD + TML-Honeypot (intake-4610/4664) + IRT-2PL.
      · done when: Colab G4 pilot finishes within <=5 G4-h (<=75 CU) with sealed holdout nll_sum/byte_count receipt, merges via merge-gguf on EPYC, and clears local KLD + TML-Honeypot + IRT-2PL gates.
      · gate: none        · inputs: `research/deep-dives/intake-20261225-dec25/w0s.md research/deep-dives/intake-20261225-dec25/w0t.md`

### P14 — Execute gated <=4 G4-h FITQ 2.0 CUDA quantization calibration pilot on Qwen4-35B-A3B (~3 bpw) once P2 Zen 5 decode bench clears GO.
- **Owner:** `handoffs/active/colab-training-program.md` | **Execution:** S4 Colab Blackwell G4 gated behind P2 QUANT-FITQ2-ZEN5-DECODE-BENCH-1 GO.
- **Gap & Change:** FITQ 2.0 ~3 bpw trellis quality on Qwen4-35B-A3B is unmeasured against Q4_K_M/EXL3/AD-v2 on our local KLD gate. -> Strictly gated on P2 QUANT-FITQ2-ZEN5-DECODE-BENCH-1 GO: run <=4 G4-h (~15-60 CU) Colab G4 fitq CUDA calibration and score full-vocab KLD locally on EPYC.

#### `COLAB-FITQ2-QWEN4-CALIB-PILOT-1` -> `handoffs/active/colab-training-program.md` (`## Track: colab-immediate-month1`)
- [ ] **COLAB-FITQ2-QWEN4-CALIB-PILOT-1** [non-inference] After QUANT-FITQ2-ZEN5-DECODE-BENCH-1 clears its Zen 5 decode speed gate, execute a bounded <=4 G4-h (~15-60 CU est, operator-approved 2026-12-25) Colab Blackwell G4 FITQ 2.0 CUDA quantization pilot on Qwen4-35B-A3B at ~3 bpw (intake-4555/4625/4626) and return the quantized checkpoint to EPYC for full-vocab KLD comparison against Q4_K_M, EXL3, and AtomicChat AD-v2.
      · done when: Gated Colab G4 FITQ 2.0 calibration finishes within <=4 G4-h (<=60 CU), exports verified ~3 bpw Qwen4 checkpoint, and local EPYC full-vocab KLD receipt compares vs Q4_K_M/EXL3/AD-v2.
      · gate: QUANT-FITQ2-ZEN5-DECODE-BENCH-1        · inputs: `research/deep-dives/intake-20261225-dec25/w0a.md research/deep-dives/intake-20261225-dec25/w1a.md`

### P15 — Execute operator-approved 1.7B-first Catalyzed Finetuning continual-learning specialist pilot on Colab G4 testing FP32 delta transplant + lambda grid.
- **Owner:** `handoffs/active/colab-training-program.md` | **Execution:** S4 Colab Blackwell G4 after P13 (1.7B-first checkpoint gate before any 4B run).
- **Gap & Change:** Continual specialist finetuning suffers forgetting on retained general benchmarks; Catalyzed Finetuning + FP32 delta transplant has not been validated on our local 1.7B/4B targets. -> Run bounded 1.7B-first (<=12 G4-h total / ~50-180 CU) 300M-tok catalysis + task SFT + FP32 delta transplant + lambda merge-scale Pareto evaluation (declining raw-base grafting).

#### `COLAB-CATALYZED-FT-4B-PILOT-1` -> `handoffs/active/colab-training-program.md` (`## Track: colab-immediate-month1`)
- [ ] **COLAB-CATALYZED-FT-4B-PILOT-1** [non-inference] Execute a bounded 1.7B-first (then 4B if GO) Colab Blackwell G4 Catalyzed Finetuning continual-learning specialist pilot (<=12 G4-h / ~50-180 CU est, operator-approved 2026-12-25, intake-4611/4666/4692): run 300M-token catalysis donor preparation, task SFT, FP32 task-delta transplant onto the target checkpoint, and a lambda merge-scale grid scored on new-task gain vs retained-capability Pareto (explicitly declining raw-base grafting per K2).
      · done when: 1.7B-first catalysis + FP32 delta-transplant + lambda-grid Colab pilot finishes within budget, terminates cleanly to 0 CU/hr, and emits a local new-vs-old Pareto receipt deciding 4B scale-up.
      · gate: none        · inputs: `research/deep-dives/intake-20261225-dec25/w0t.md research/deep-dives/intake-20261225-dec25/w1n.md research/deep-dives/intake-20261225-dec25/w2g.md`

## Monitors (`M1`–`M8`) and Knowledge-Only Closures (`K1`–`K5`, zero checkboxes)

| ID | Owner Handoff | Objective & Trigger / Closure Basis |
|---|---|---|
| M1 | `handoffs/active/autokernel-akx-program.md` | Track conditional MI210 gfx90a kernel follow-ons gated on P1/P2/P14 outcomes. (Monitor only; zero checkboxes.) |
| M2 | `handoffs/active/model-evaluation-queue.md` | Track GLM-5.4 Loop Transformer, TokenSpeed-AMD CDNA3->gfx90a support, and upstream Hy4.1 PRs (#32960 & transformers #50903). (Monitor only; zero checkboxes.) |
| M3 | `handoffs/active/speculative-decoding.md` | Gate FuseSpec row-gated LoRA training on llama.cpp per-row adapter gating and monitor Dory 2.0 mobile/distillation releases. (Monitor only; zero checkboxes.) |
| M4 | `handoffs/active/harness-program.md` | Track deferred harness compression, MIT browser MCP, and ClickHouse analytical storage backends. (Monitor only; zero checkboxes.) |
| M5 | `handoffs/active/colab-training-program.md` | Track deferred training infrastructure (ReiShI full RSI control plane, prime-rl FSDP2, MemoraX GRPO writer). (Monitor only; zero checkboxes.) |
| M6 | `handoffs/active/colab-training-program.md` | Track low-priority research monitors and unavailable/non-target-ISA items (Sphere-WM, Kestrel-145M, NoCompiler ISA expansion, PATCHBELL). (Monitor only; zero checkboxes.) |
| M7 | `handoffs/active/kv-cache-program.md` | Retain full-attention-only AttuneKV monitor strictly for Qwen3.8-27B after declining it for GDN-heavy Qwen4-35B-A3B. (Monitor only; accompanies K2 technical decline on Qwen4.) |
| M8 | `handoffs/active/quantization-and-low-bit.md` | Monitor research-only quantization/ablation variants gated behind P7 SR vs SR-Stay baseline. (Monitor only; zero checkboxes.) |
| K1 | `handoffs/active/kernel-champion-and-promotion.md` | Record already-integrated and natively covered capabilities verified against HEAD during Stage 2/3. (Knowledge-only already-integrated closure.) |
| K2 | `handoffs/active/kv-cache-program.md` | Codify concrete technical non-transfer declines caught by full-text and hardware-architecture audits. (Knowledge-only technical non-transfer closure.) |
| K3 | `handoffs/active/harness-program.md` | Enforce license, safety, and governance declines caught during full-source inspection. (Knowledge-only governance decline closure.) |
| K4 | `handoffs/active/eval-tower-program.md` | Preserve strict anchor-custody quarantine on retained PDFs, inline pastes, cryptographically waived WAF/403 URLs, and Wave-1 skips. (Knowledge-only custody closure.) |
| K5 | `handoffs/active/speech-and-multimodal.md` | Record factual premise corrections and upstream port bugs uncovered by full-source verification. (Knowledge-only premise-correction closure.) |

## Complete recommendation mapping
| Ledger row | Source or review | Retained recommendation | Terminal plan mapping |
|---|---|---|---|
| L1 | intake-4556 | FP64 H128 parity passes on MI210 gfx90a and rocprofv3 ABBA receipt compares MFMA-reordered FWHT vs __shfl_xor fwht128 and baseline EXL3-6 LDS epilogue on VGPRs, LDS bank conflicts, and cycles. | P1 / KERNEL-HYPERHADAMARD-GFX90A-MFMA-1 |
| L2 | intake-4562 | TBO parity passes with zero HIP graph recaptures, and paired MI210 ABBA records decode/verify latency and rocprofv3 occupancy/LDS diffs across Qwen4, Q38FN, and DS41F routing regimes. | P1 / KERNEL-MMID-ADAPTIVE-WAVES-LDS-1 |
| L3 | intake-4568, intake-4567 | rocprofv3 HBM2e/L2 bank-conflict and attention-share ABBA receipt emits GO/NO_GO for 128 B F16 KV row padding on gfx90a, and multi-turn VRAM-slope test passes cleanly. | P1 / KERNEL-GFX90A-KV-ROW-PAD-128B-1 |
| L4 | intake-4555 | Zen 5 AVX-512 VNNI FITQ 2.0 decoder passes bit-exact check_spec_20.py parity and records paired ~3 bpw throughput/bandwidth receipt vs Q4_K/IQ3_XS/EXL3 with GO/NO_GO verdict for P14. | P2 / QUANT-FITQ2-ZEN5-DECODE-BENCH-1 |
| L5 | intake-4557 | Paired ABBA JSON receipt compares pinned vs unpinned host-resident DS41F experts on pp512/pp4096/tg128, SDMA vs CU-blit transfer stalls, and NPS4 memory locality with 0 logit drift. | P2 / KERNEL-DS41F-PINNED-EXPERT-AB-1 |
| L6 | intake-4586 | NPS4 measurement receipt compares independent NUMA-local replicas vs single-instance batching throughput/expert-union bandwidth, records IRQ/C6 Turbo telemetry, and measures --cache-ram hydration latency. | P2 / CPU-DS41F-REPLICA-VS-BATCH-AND-NOHZ-1 |
| L7 | intake-4558, intake-4561, intake-4566 | Exhaustive 65,536-input BF16/FP16 verifier, contract-first integer loop precondition checker, FP64-oracle eager-ceiling gate, and accumulator-precision receipt pass targeted pytest and ruff on CPU. | P3 / AK-NOCOMPILER-CERT-AND-FP64-ORACLE-1 |
| L8 | intake-4581, intake-4640 | Paired T2/T3/T4 holdout receipt compares Thinkingless LoRA (:2.0), ThinkingCap Q4_K_M, and baseline thinking-budget clamp on accuracy, thinking tokens, and decode tok/s. | P4 / MODEL-QWEN4-THINKINGLESS-AND-THINKINGCAP-1 |
| L9 | intake-4584 | Zero-diff mapped-vs-standard loader verification passes and paired 50%/62.5%/75% prefix receipts record VRAM fit, tok/s, KLD, and T2/T3/T4 deltas against full-expert baselines. | P4 / MODEL-NESTED-MOE-QWEN4-DS41F-PREFIX-1 |
| L10 | intake-4580, intake-4578 | 3-way low-effort frontdoor receipt (latency, VRAM, quality under matched sampler/effort controls) and pass@1/pass@3 + refusal/invalid/failed denominator schema pass verification. | P4 / EVAL-MISTRAL5-NANO-FRONTDOOR-3WAY-1 |
| L11 | intake-4676, intake-4632, intake-4572, intake-4677, intake-4571 | Isolated llama.cpp build passes rectangular GDN & per-loop KV bit-exact cached-vs-prefill parity, and records MI210+Zen 5 k=1..4 accuracy/latency Pareto and k=1 self-spec speedup. | P5 / MODEL-DORY2-4B-LOOPED-EVAL-1 |
| L12 | intake-4582 | Online EMA draft-budget controller passes unit parity and paired MI210 ABBA across 2K/16K/64K contexts comparing net tok/s and acceptance stability vs static n_max/p_min. | P6 / SPEC-FUSESPEC-EMA-DRAFT-BUDGET-1 |
| L13 | intake-4576, intake-4637 | Shared sparse-KV ownership/rollback state-machine tests, RoleProfile scratch-budget calculator, and FMA contraction parity lint pass targeted pytest and ruff on CPU. | P6 / SPEC-DFLY21-SHARED-KV-INDEX-DESIGN-1 |
| L14 | intake-4564, intake-4606, intake-4607 | Bit-exact Q4_K super-block round-trip tests (fixing both PR #5 bugs), paired SR vs SR-Stay GGUF merge oracle, and refusal-ablation detector pass targeted pytest and ruff on CPU. | P7 / QUANT-MERGE-GGUF-SR-STAY-AND-Q4K-CODEC-1 |
| L15 | intake-4590, intake-4591, intake-4616 | Read-only REPL SQL/FTS5 threads.query handle, 5-field provenance schema + empty-memory leakage tests, Memory^3 placement policy, and Frontier Memory offline A/B pass pytest and ruff. | P8 / MEM-HATCHERY-REPL-SQL-AND-MEMORAX-SCHEMA-1 |
| L16 | intake-4617, intake-4614, intake-4619 | DecKER conflict detector, 3-index weighted BM25 RRF over kb_rag.query, offline multi-hop QA eval, and isolated research-only DDR5 product-key bandwidth microbench pass pytest and ruff. | P8 / MEM-DECKER-CONFLICT-AND-CIRRUS-RRF-1 |
| L17 | intake-4593, intake-4575, intake-4594 | Field-weighted BM25 tool selector, suspend/resume REPL recovery tests, recoverable RLM compaction + router-replay trace schema, and PTC llama-server wiring tests pass pytest and ruff. | P9 / HARNESS-CODE-MODE-BM25-AND-RLM-RECOVERY-1 |
| L18 | intake-4595, intake-4597, intake-4596, intake-4598, intake-4602 | TraceBench fork/arrival replay + SLO goodput harness, Moraine/Omega ingestion & contamination tests, workstream PR-edge schema, and 4,096-D hypervector vs exact-CSR probe pass pytest and ruff. | P9 / EVAL-TRACEBENCH-MORAINE-AND-WORKSTREAM-GRAPH-1 |
| L19 | intake-4599 | Delegation adoption gate rejects unverified/schema-only peer claims, accepts digest-bound discriminating-test receipts, and passes targeted unit and cascade-replay pytest/ruff. | P10 / HARNESS-SWARMS4SCI-DISCRIMINATING-GATE-1 |
| L20 | intake-4601, intake-4600 | Allowlisted A2UI SSE validator, replay-nonce callback verifier, and immutable human-vs-system preference log schema pass targeted pytest and ruff. | P10 / HARNESS-A2UI-AND-PREFERENCE-CAPTURE-1 |
| L21 | intake-4610, intake-4604 | Deterministic synchronous pre-exec monitor, TML-Honeypot/DestructiveActions regression suite, and async CPU shadow observer contract pass targeted pytest and ruff with zero false blocks on clean tasks. | P10 / HARNESS-TML-PRE-EXEC-MONITOR-AND-ALDERSON-1 |
| L22 | intake-4587 | RIL grammar streaming parser, elapsed-time metadata injector, and Linux Xvfb scripted-reply dry-run suite pass targeted pytest and ruff confirming <10-tok action encoding. | P11 / HARNESS-FLASHCUA-RIL-AND-XVFB-1 |
| L23 | intake-4603 | Isolated EPYC CPU JSON receipt compares Pokka 1.0 Q8 vs qwentts.cpp on CS-4 EN/IT RTF, first-PCM TTFA, WER/exact-value accuracy, and RAM footprint with separate SSE-text/PCM clocks. | P11 / SPEECH-POKKA-10-CPU-TTS-COMPARATOR-1 |
| L24 | intake-4613, intake-4615, intake-4621, intake-4154, intake-4622 | 2PL IRT fitter + item audit, Decoupling local-judge discordant transition scorer, A^2-JEPA q(v), PRH-JEPA Procrustes/rho probe, and frozen-feature visual prefilter diagnostics pass pytest and ruff on CPU. | P12 / EVAL-IRT-2PL-LADDER-AND-DECOUPLING-1 |
| L25 | intake-4608, intake-4612, intake-4610 | Colab G4 pilot finishes within <=5 G4-h (<=75 CU) with sealed holdout nll_sum/byte_count receipt, merges via merge-gguf on EPYC, and clears local KLD + TML-Honeypot + IRT-2PL gates. | P13 / COLAB-OPENFRONTIER-10K-SFT-PILOT-1 |
| L26 | intake-4555 | Gated Colab G4 FITQ 2.0 calibration finishes within <=4 G4-h (<=60 CU), exports verified ~3 bpw Qwen4 checkpoint, and local EPYC full-vocab KLD receipt compares vs Q4_K_M/EXL3/AD-v2. | P14 / COLAB-FITQ2-QWEN4-CALIB-PILOT-1 |
| L27 | intake-4611 | 1.7B-first catalysis + FP32 delta-transplant + lambda-grid Colab pilot finishes within budget, terminates cleanly to 0 CU/hr, and emits a local new-vs-old Pareto receipt deciding 4B scale-up. | P15 / COLAB-CATALYZED-FT-4B-PILOT-1 |
| L28 | M1 | Track conditional MI210 gfx90a kernel follow-ons gated on P1/P2/P14 outcomes. | M1 |
| L29 | M2 | Track GLM-5.4 Loop Transformer, TokenSpeed-AMD CDNA3->gfx90a support, and upstream Hy4.1 PRs (#32960 & transformers #50903). | M2 |
| L30 | M3 | Gate FuseSpec row-gated LoRA training on llama.cpp per-row adapter gating and monitor Dory 2.0 mobile/distillation releases. | M3 |
| L31 | M4 | Track deferred harness compression, MIT browser MCP, and ClickHouse analytical storage backends. | M4 |
| L32 | M5 | Track deferred training infrastructure (ReiShI full RSI control plane, prime-rl FSDP2, MemoraX GRPO writer). | M5 |
| L33 | M6 | Track low-priority research monitors and unavailable/non-target-ISA items (Sphere-WM, Kestrel-145M, NoCompiler ISA expansion, PATCHBELL). | M6 |
| L34 | M7 | Retain full-attention-only AttuneKV monitor strictly for Qwen3.8-27B after declining it for GDN-heavy Qwen4-35B-A3B. | M7 |
| L35 | M8 | Monitor research-only quantization/ablation variants gated behind P7 SR vs SR-Stay baseline. | M8 |
| L36 | K1 | Record already-integrated and natively covered capabilities verified against HEAD during Stage 2/3. | K1 |
| L37 | K2 | Codify concrete technical non-transfer declines caught by full-text and hardware-architecture audits. | K2 |
| L38 | K3 | Enforce license, safety, and governance declines caught during full-source inspection. | K3 |
| L39 | K4 | Preserve strict anchor-custody quarantine on retained PDFs, inline pastes, cryptographically waived WAF/403 URLs, and Wave-1 skips. | K4 |
| L40 | K5 | Record factual premise corrections and upstream port bugs uncovered by full-source verification. | K5 |

## Stage-3 filing payload
```json
{
  "format_version": 2,
  "entry_updates": [
    {
      "id": "intake-3057",
      "integration_disposition": "declined",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "K3 governance decline: re-encountered 2026-12-25 and found switched to MITNC-1.0 ('MIT + NO CLAUDE') forbidding Claude-operated pipelines with derivative flow-down -> strict zero code/derivative reuse; CoW KV slot fork already covered (K1)."
      ]
    },
    {
      "id": "intake-4154",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md",
        "handoffs/active/speech-and-multimodal.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P12 EVAL-IRT-2PL-LADDER-AND-DECOUPLING-1 (2026-12-25 FULL re-encounter adds PRH-JEPA scene-explained rho & offline CPU EmbeddingGemma-2 vs DINOv2 orthogonal Procrustes probe)."
      ]
    },
    {
      "id": "intake-4555",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md",
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 QUANT-FITQ2-ZEN5-DECODE-BENCH-1 (LUT-free 32-bit int trellis decoder on Zen 5 AVX-512 VNNI) + gated P14 COLAB-FITQ2-QWEN4-CALIB-PILOT-1; gfx90a INT8 MFMA held in M1."
      ]
    },
    {
      "id": "intake-4556",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 KERNEL-HYPERHADAMARD-GFX90A-MFMA-1 (compile-time commutative FWHT butterfly reordering matched to gfx90a wave64 MFMA fragments replacing EXL3-6 64 KiB LDS epilogue)."
      ]
    },
    {
      "id": "intake-4557",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/deepseek-v41-flash-evaluation.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 KERNEL-DS41F-PINNED-EXPERT-AB-1 (paired DS41F hybrid ABBA pinning host-resident MoE experts vs GGML_CUDA_NO_PINNED=1 respecting >=4 MiB ROCm SDMA threshold); split-K/0-spill already in EXL3 (K1)."
      ]
    },
    {
      "id": "intake-4558",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 AK-NOCOMPILER-CERT-AND-FP64-ORACLE-1 (contract-first preconditions, bit-vector rewrite lemmas & exhaustive 65,536-input BF16/FP16 check); RV64/AArch64/Thumb-2 Lean 4 compiler monitored in M6."
      ]
    },
    {
      "id": "intake-4559",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "K4 custody-held stage1-unverified PDF (retained_pdf_unanchored, zero unanchored numbers promoted); qualitative typed-asm memory-safety concepts inform P3 & M6."
      ]
    },
    {
      "id": "intake-4560",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "K4 custody-held stage1-unverified PDF (retained_pdf_unanchored, zero unanchored numbers promoted); qualitative contract-first equivalence concepts inform P3."
      ]
    },
    {
      "id": "intake-4561",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 AK-NOCOMPILER-CERT-AND-FP64-ORACLE-1 (FP64-oracle eager-baseline error ceiling); NaN/canary checks already covered (K1); 32 KB LDS QKV epilogue & K-concat LoRA monitored in M1."
      ]
    },
    {
      "id": "intake-4562",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 KERNEL-MMID-ADAPTIVE-WAVES-LDS-1 (post-routing device-side distinct-expert adaptive wavefront/LDS prefetch branch in mul_mat_id without HIP graph recapture); tree coupling/PDL in M1."
      ]
    },
    {
      "id": "intake-4563",
      "integration_disposition": "declined",
      "handoffs_updated": [
        "handoffs/active/kv-cache-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "K2 technical decline: dynamic SLRU GPU expert slab empirically 1.29x-5.08x slower than utility-greedy static pool on PCIe Gen4; route-only prefill dedup & --ctx-checkpoints already covered (K1)."
      ]
    },
    {
      "id": "intake-4564",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P7 QUANT-MERGE-GGUF-SR-STAY-AND-Q4K-CODEC-1 (frozen-scale SR vs SR-Stay paired oracle on EPYC CPU); bilateral/CubeSR variants monitored in M8."
      ]
    },
    {
      "id": "intake-4565",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P7 QUANT-MERGE-GGUF-SR-STAY-AND-Q4K-CODEC-1 (copy-preserving binary GGUF LoRA merge without 16-bit masters on EPYC CPU)."
      ]
    },
    {
      "id": "intake-4566",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 AK-NOCOMPILER-CERT-AND-FP64-ORACLE-1 (explicit accumulator precision controls & ISA-doc-to-numeric probe diagnostic receipts)."
      ]
    },
    {
      "id": "intake-4567",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "K1 already_integrated closure: fork audit confirmed our llama.cpp already destroys+re-instantiates HIP graph executables instead of calling hipGraphExecUpdate; companion VRAM-slope guard wired into P1."
      ]
    },
    {
      "id": "intake-4568",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kv-cache-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 KERNEL-GFX90A-KV-ROW-PAD-128B-1 (bounded rocprofv3 HBM2e/L2 bank-conflict screen of 128 B F16 KV row pitch de-aliasing on MI210 long-context decode)."
      ]
    },
    {
      "id": "intake-4569",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M2 watches GLM-5.4 Loop Transformer KV/index snapshot & offload placement pending upstream llama.cpp PR #35707 and gfx90a TokenSpeed support."
      ]
    },
    {
      "id": "intake-4570",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "K4/M2 unavailable source (Alibaba WAF block, cryptographically waived in stage2-quality/v1); tracked alongside verified HF card intake-4569 in M2."
      ]
    },
    {
      "id": "intake-4571",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 MODEL-DORY2-4B-LOOPED-EVAL-1 (looped-transformer KV/stabilizer taxonomy grounding Dory 2.0 per-loop KV evaluation)."
      ]
    },
    {
      "id": "intake-4572",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 MODEL-DORY2-4B-LOOPED-EVAL-1 (NVIDIA Dory 2.0-4B looped dense hybrid k=1..4 Pareto & k=1 self-spec evaluation); Pixel 9 Pro NVFP4 build monitored in M3."
      ]
    },
    {
      "id": "intake-4573",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 MODEL-DORY2-4B-LOOPED-EVAL-1 (Dory 2.0-4B BF16 8.24 GB GGUF + local Q8/Q4 evaluation on MI210 + Zen 5)."
      ]
    },
    {
      "id": "intake-4574",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 MODEL-DORY2-4B-LOOPED-EVAL-1 (bit-exact per-loop KV cached-vs-prefill parity test); 145M scratch pretraining parked in M6."
      ]
    },
    {
      "id": "intake-4575",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P9 HARNESS-CODE-MODE-BM25-AND-RLM-RECOVERY-1 (capacity-budgeted recoverable RLM compaction & KV-slot router-replay trace spec); PrefixFreezeAuditor already covered (K1)."
      ]
    },
    {
      "id": "intake-4576",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P6 SPEC-DFLY21-SHARED-KV-INDEX-DESIGN-1 (zero-extra-KV shared sparse-KV + selected-index drafter ownership/rollback contract & RoleProfile accounting); config Engram discrepancy logged in K5."
      ]
    },
    {
      "id": "intake-4577",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P6 SPEC-DFLY21-SHARED-KV-INDEX-DESIGN-1 (AngelSlim Hy4.1-flash GGUF deployment & drafter scratch accounting); upstream llama.cpp PR #32960 monitored in M2."
      ]
    },
    {
      "id": "intake-4578",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 EVAL-MISTRAL5-NANO-FRONTDOOR-3WAY-1 (validates DS41F #1 priority & folds prompt/tool-call parity + pass@1-vs-pass@3 denominator splits)."
      ]
    },
    {
      "id": "intake-4579",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 EVAL-MISTRAL5-NANO-FRONTDOOR-3WAY-1 (validates DS41F #1 CyberGym priority & folds refusal/invalid/failed denominator accounting)."
      ]
    },
    {
      "id": "intake-4580",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 EVAL-MISTRAL5-NANO-FRONTDOOR-3WAY-1 (scoped 3-way low-effort frontdoor screen: Mistral-5-Nano MXFP4/low vs Muse Glimmer 1.5 vs Qwen4-35B-A3B preserving effort/sampler controls)."
      ]
    },
    {
      "id": "intake-4581",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 MODEL-QWEN4-THINKINGLESS-AND-THINKINGCAP-1 (zero-training 72 KB rank-1 GGUF LoRA on 7 shared_expert.down_proj layers, --lora-scaled :2.0, GGML_FUSED_DECODE_ON=0 on CPU)."
      ]
    },
    {
      "id": "intake-4582",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P6 SPEC-FUSESPEC-EMA-DRAFT-BUDGET-1 (online latency-calibrated EMA draft-budget controller on DFlash2/MTP); row-gated LoRA training deferred to M3; FP8 GB200 numbers declined in K2."
      ]
    },
    {
      "id": "intake-4583",
      "integration_disposition": "declined",
      "handoffs_updated": [
        "handoffs/active/kv-cache-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "K2 technical decline on Qwen4-35B-A3B (30/40 layers are GDN linear attention with recurrent state, no per-token KV to RoPE-remap); full-attention 27B-only monitor kept in M7."
      ]
    },
    {
      "id": "intake-4584",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 MODEL-NESTED-MOE-QWEN4-DS41F-PREFIX-1 (intact-expert prefix evaluation on released Nested-MoE checkpoints at 50%-75% budgets for 64 GB MI210 fit & DS41F throughput)."
      ]
    },
    {
      "id": "intake-4585",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 MODEL-NESTED-MOE-QWEN4-DS41F-PREFIX-1 (Nested-MoE repo checkpoint family loader & zero-diff mapped/standard parity checks)."
      ]
    },
    {
      "id": "intake-4586",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/cpu-decode-roofline-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 CPU-DS41F-REPLICA-VS-BATCH-AND-NOHZ-1 (quarantined inline hypotheses K4: 2x48T/4x24T DS41F replicas vs batching, nohz_full keeping C6 for Zen 5 Turbo, --cache-ram prompt hydration)."
      ]
    },
    {
      "id": "intake-4587",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speech-and-multimodal.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P11 HARNESS-FLASHCUA-RIL-AND-XVFB-1 (Apache-2.0 RIL <10-tok desktop action grammar, elapsed-time metadata & Linux Xvfb harness); persistent megakernel HIP study in M1."
      ]
    },
    {
      "id": "intake-4588",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speech-and-multimodal.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P11 HARNESS-FLASHCUA-RIL-AND-XVFB-1 (Pranjal2041/FlashCUA Apache-2.0 streaming parser & Xvfb scripted dry-run harness); persistent megakernel HIP study in M1."
      ]
    },
    {
      "id": "intake-4589",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M4 monitors MIT cua-driver 0.85.0 read-only MCP comparator; K3 declines AGPL-3.0-only cua-perception OmniParser."
      ]
    },
    {
      "id": "intake-4590",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P8 MEM-HATCHERY-REPL-SQL-AND-MEMORAX-SCHEMA-1 (read-only threads.query SQL/FTS5 handle inside persistent REPL); parallel json_schema llm_batch already covered (K1)."
      ]
    },
    {
      "id": "intake-4591",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P8 MEM-HATCHERY-REPL-SQL-AND-MEMORAX-SCHEMA-1 (qualitative 5-field subject_key/predicate_key/source_ids provenance schema & empty-memory leakage filter; PDF custody held stage1-unverified K4; GRPO writer in M5)."
      ]
    },
    {
      "id": "intake-4592",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M4 monitors lean-ctx AST-skeleton map mode & cached re-read short reference; shell/FastMCP compression already covered natively (K1)."
      ]
    },
    {
      "id": "intake-4593",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P9 HARNESS-CODE-MODE-BM25-AND-RLM-RECOVERY-1 (field-weighted BM25 tool selector & durable in-flight REPL program recovery); lazy tool discovery already covered (K1)."
      ]
    },
    {
      "id": "intake-4594",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P9 HARNESS-CODE-MODE-BM25-AND-RLM-RECOVERY-1 (fast-agent PTC-to-llama-server OpenAI-compatible wiring tests)."
      ]
    },
    {
      "id": "intake-4595",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P9 EVAL-TRACEBENCH-MORAINE-AND-WORKSTREAM-GRAPH-1 (TraceBench closed-loop fork/arrival serving replay & SLO goodput accounting)."
      ]
    },
    {
      "id": "intake-4596",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P9 EVAL-TRACEBENCH-MORAINE-AND-WORKSTREAM-GRAPH-1 (TrajectDB structural trace matching & prefix lineage); ClickHouse analytical backend monitored in M4."
      ]
    },
    {
      "id": "intake-4597",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P9 EVAL-TRACEBENCH-MORAINE-AND-WORKSTREAM-GRAPH-1 (Moraine cross-harness ingestion adapters & nested worker lineage); ClickHouse storage monitored in M4."
      ]
    },
    {
      "id": "intake-4598",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P9 EVAL-TRACEBENCH-MORAINE-AND-WORKSTREAM-GRAPH-1 (quarantined inline K4 design patterns: outcome-owned workstream identity & shared PR/issue graph edges)."
      ]
    },
    {
      "id": "intake-4599",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/routing-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P10 HARNESS-SWARMS4SCI-DISCRIMINATING-GATE-1 (require discriminating-test evidence & candidate/artifact digest before proactive-delegation peer claim adoption)."
      ]
    },
    {
      "id": "intake-4600",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P10 HARNESS-A2UI-AND-PREFERENCE-CAPTURE-1 (immutable human accept/reject/revise preference capture distinct from actor=system escalations); 22-app README check logged in K5."
      ]
    },
    {
      "id": "intake-4601",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P10 HARNESS-A2UI-AND-PREFERENCE-CAPTURE-1 (allowlisted declarative SSE UI events with host-authorized replay-nonce action callbacks)."
      ]
    },
    {
      "id": "intake-4602",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P9 EVAL-TRACEBENCH-MORAINE-AND-WORKSTREAM-GRAPH-1 (bounded offline EPYC CPU 4,096-D directed-graph hypervector structural similarity probe alongside exact adjacency)."
      ]
    },
    {
      "id": "intake-4603",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speech-and-multimodal.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P11 SPEECH-POKKA-10-CPU-TTS-COMPARATOR-1 (isolated backend='cpu' Q8 comparator vs qwentts.cpp on CS-4 EN/IT strata); Metal-vs-CPU TTFA scope corrected in K5."
      ]
    },
    {
      "id": "intake-4604",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P10 HARNESS-TML-PRE-EXEC-MONITOR-AND-ALDERSON-1 (bounded async CPU shadow security-event observer alongside kernel enforcement); '70 MB' shorthand logged in K5."
      ]
    },
    {
      "id": "intake-4605",
      "integration_disposition": "declined",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "K2/M8: declines synthetic 1.5B 4-bit continual weight editing; related frozen-scale merge & curvature weighting tracked in P7/M8."
      ]
    },
    {
      "id": "intake-4606",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P7 QUANT-MERGE-GGUF-SR-STAY-AND-Q4K-CODEC-1 (adopts Apache-2.0 bit-exact NumPy Q4_K super-block codec fixing 2 CodeRabbit bugs noted in K5)."
      ]
    },
    {
      "id": "intake-4607",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md",
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P7 QUANT-MERGE-GGUF-SR-STAY-AND-Q4K-CODEC-1 (adopts refusal-ablation pack detector enforcing eval-tower rule 4); K3 declines production refusal removal; Tikhonov H_b research variant in M8."
      ]
    },
    {
      "id": "intake-4608",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P13 COLAB-OPENFRONTIER-10K-SFT-PILOT-1 (reasoning-preserving OpenFrontier-10K SFT/RL pilot <=5 G4-h preserving full <think> traces, merge-gguf export, TML-Honeypot & KLD gate)."
      ]
    },
    {
      "id": "intake-4609",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P13 COLAB-OPENFRONTIER-10K-SFT-PILOT-1 (quarantined inline K4 training recipe context for OpenFrontier-10K pilot; zero unanchored metrics promoted)."
      ]
    },
    {
      "id": "intake-4610",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md",
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P10 HARNESS-TML-PRE-EXEC-MONITOR-AND-ALDERSON-1 (deterministic synchronous pre-execution tool-call monitor + TML-Honeypot/DestructiveActions) & P13 Colab safety gate; hash-bound completion covered (K1)."
      ]
    },
    {
      "id": "intake-4611",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P15 COLAB-CATALYZED-FT-4B-PILOT-1 (gated 1.7B-first 300M-tok catalysis + task SFT + FP32 delta transplant + lambda grid); raw-base grafting declined in K2."
      ]
    },
    {
      "id": "intake-4612",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P13 COLAB-OPENFRONTIER-10K-SFT-PILOT-1 (adopts ReiShI sealed holdout & nll_sum/byte_count receipt); Colab OAuth/SSH covered (K1); full install in M5; 60 MCP tools corrected in K5."
      ]
    },
    {
      "id": "intake-4613",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P12 EVAL-IRT-2PL-LADDER-AND-DECOUPLING-1 (2PL IRT latent capability index + non-monotone/leave-one-benchmark item audit); 16-model pretraining ladder declined in K2."
      ]
    },
    {
      "id": "intake-4614",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/knowledge-pipelines.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P8 MEM-DECKER-CONFLICT-AND-CIRRUS-RRF-1 (3-index weighted BM25 RRF title/passage/full-page over kb_rag.query + offline Wikipedia multi-hop QA eval for MindDR); goal-conditioned visit covered (K1)."
      ]
    },
    {
      "id": "intake-4615",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P12 EVAL-IRT-2PL-LADDER-AND-DECOUPLING-1 (paired fast/slow discordant transition accounting using local judge, replacing external ZhipuAI API judge per K3)."
      ]
    },
    {
      "id": "intake-4616",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P8 MEM-HATCHERY-REPL-SQL-AND-MEMORAX-SCHEMA-1 (Memory^3 explicit-vs-parametric write/read cost placement rule)."
      ]
    },
    {
      "id": "intake-4617",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/knowledge-pipelines.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P8 MEM-DECKER-CONFLICT-AND-CIRRUS-RRF-1 (DecKER masked-relation planning + calibrated top-score/margin hybrid conflict detector)."
      ]
    },
    {
      "id": "intake-4618",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P12 EVAL-IRT-2PL-LADDER-AND-DECOUPLING-1 (Decoupling dual-system fast/slow discordant transition evaluation framework with local judge)."
      ]
    },
    {
      "id": "intake-4619",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/knowledge-pipelines.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P8 MEM-DECKER-CONFLICT-AND-CIRRUS-RRF-1 (isolated offline EPYC DDR5 product-key top-k bandwidth microbench strictly research-only per CC-BY-NC-4.0 K3)."
      ]
    },
    {
      "id": "intake-4620",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M6 low-priority monitor: Sphere-WM curved Action-JEPA is a toy control domain with no active stack consumer (0.0 G4-h)."
      ]
    },
    {
      "id": "intake-4621",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P12 EVAL-IRT-2PL-LADDER-AND-DECOUPLING-1 (A^2-JEPA conditional action variance q(v) continuation-bias diagnostic); IDM-on-frozen-encoder declined in K2."
      ]
    },
    {
      "id": "intake-4622",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P12 EVAL-IRT-2PL-LADDER-AND-DECOUPLING-1 (frozen-feature LeT compact visual prefilter offline diagnostic)."
      ]
    },
    {
      "id": "intake-4623",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P12 EVAL-IRT-2PL-LADDER-AND-DECOUPLING-1 (frozen-feature Looped-ConvNeXt compact visual prefilter offline diagnostic)."
      ]
    },
    {
      "id": "intake-4624",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "K4/M6 unavailable source (OpenReview HTTP 403 ChallengeRequiredError, cryptographically waived in stage2-quality/v1); monitored in M6."
      ]
    },
    {
      "id": "intake-4625",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md",
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 QUANT-FITQ2-ZEN5-DECODE-BENCH-1 & P14 COLAB-FITQ2-QWEN4-CALIB-PILOT-1 (normative FITQ 2.0 FORMAT.md §2.2 factored-centre epilogue & bit-packing spec)."
      ]
    },
    {
      "id": "intake-4626",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md",
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 QUANT-FITQ2-ZEN5-DECODE-BENCH-1 & P14 COLAB-FITQ2-QWEN4-CALIB-PILOT-1 (FITQ 2.0 check_spec_20.py ~150-line C99 oracle for bit-exact AVX-512 VNNI verification)."
      ]
    },
    {
      "id": "intake-4627",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md",
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3/M6: confirmed NoCompiler ISA support-matrix targets RV64/AArch64/Thumb-2 only (no x86/gfx90a backend), scoping P3 to methodology & M6 to upstream ISA monitoring."
      ]
    },
    {
      "id": "intake-4628",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 context companion (paoloanzn/ane-native repo framing PR #26 intake-4566 accumulator precision diagnostics); Apple ANE SDK not directly runnable on EPYC/MI210."
      ]
    },
    {
      "id": "intake-4629",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M2 monitors lightseekorg/TokenSpeed engine alongside GLM-5.4 loop-cache pattern (currently targets CDNA3/gfx942+ via intake-4674)."
      ]
    },
    {
      "id": "intake-4630",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 MODEL-DORY2-4B-LOOPED-EVAL-1 (NVIDIA-Nemotron-Labs-Dory2.0-4B-BF16 model card & config.json architectural parameters)."
      ]
    },
    {
      "id": "intake-4631",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 MODEL-DORY2-4B-LOOPED-EVAL-1 (vLLM PR #69214 Dory 2.0 reference implementation cross-check for llama.cpp port)."
      ]
    },
    {
      "id": "intake-4632",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 MODEL-DORY2-4B-LOOPED-EVAL-1 (upstream llama.cpp PR #32766 dory2.cpp implementation for MI210 + Zen 5 build/eval)."
      ]
    },
    {
      "id": "intake-4633",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md",
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M6 parks Kestrel 145M scratch training (20B tokens > 24h cap); per-loop KV bit-exact test reference feeds P5."
      ]
    },
    {
      "id": "intake-4634",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P9 HARNESS-CODE-MODE-BM25-AND-RLM-RECOVERY-1 (PrimeIntellect nano-rlm minimal RLM compaction & loop patterns)."
      ]
    },
    {
      "id": "intake-4635",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P9 HARNESS-CODE-MODE-BM25-AND-RLM-RECOVERY-1 (PrimeIntellect renderers deterministic message-to-token round-trip & router-replay tracing)."
      ]
    },
    {
      "id": "intake-4636",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P6 SPEC-DFLY21-SHARED-KV-INDEX-DESIGN-1 (Tencent-Hunyuan/Hy4.1-flash GitHub repo DFly2.1 shared sparse-KV + selected-index contract)."
      ]
    },
    {
      "id": "intake-4637",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P6 SPEC-DFLY21-SHARED-KV-INDEX-DESIGN-1 (Strata PR #7120 FMA vs separate mul+add parity guard 1263/1263 vs 1150/1263)."
      ]
    },
    {
      "id": "intake-4638",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P6 SPEC-DFLY21-SHARED-KV-INDEX-DESIGN-1 (closed llama.cpp PR #32517 design provenance superseded by #32960 intake-4679 per K5/M2)."
      ]
    },
    {
      "id": "intake-4639",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M5 monitors PrimeIntellect-ai/prime-rl FSDP2 cluster async RL infra (multi-node scope outside single-GPU Colab INF-89)."
      ]
    },
    {
      "id": "intake-4640",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 MODEL-QWEN4-THINKINGLESS-AND-THINKINGCAP-1 (ThinkingCap-Qwen4-35B-A3B full-finetune reasoning-compression comparator alongside 72 KB Thinkingless LoRA)."
      ]
    },
    {
      "id": "intake-4641",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/kv-cache-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M7 monitors hungchun0201/attunekv-release strictly for full-attention Qwen3.8-27B (declined for GDN-heavy Qwen4-35B-A3B in K2)."
      ]
    },
    {
      "id": "intake-4642",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 MODEL-NESTED-MOE-QWEN4-DS41F-PREFIX-1 (Transl Nested-MoE HF collection index across 8 nested-expert checkpoint families)."
      ]
    },
    {
      "id": "intake-4643",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 MODEL-NESTED-MOE-QWEN4-DS41F-PREFIX-1 (Nested-MoE Qwen3-VL-30B-A3B-Thinking family checkpoint reference)."
      ]
    },
    {
      "id": "intake-4644",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 family context (Nested-MoE Qwen3.5-35B-A3B older generation; P4 prioritizes Qwen4-35B-A3B, Q38FN & DS41F)."
      ]
    },
    {
      "id": "intake-4645",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 MODEL-NESTED-MOE-QWEN4-DS41F-PREFIX-1 (Nested-MoE Qwen3.6-35B-A3B checkpoint parity & prefix-export reference)."
      ]
    },
    {
      "id": "intake-4646",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 MODEL-NESTED-MOE-QWEN4-DS41F-PREFIX-1 (Nested-MoE Qwen4-35B-A3B primary 64 GB MI210 prefix evaluation target)."
      ]
    },
    {
      "id": "intake-4647",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 family context (Nested-MoE Qwen3.5-122B-A10B older generation; superseded by Qwen4/Q38FN/DS41F priority in P4)."
      ]
    },
    {
      "id": "intake-4648",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 MODEL-NESTED-MOE-QWEN4-DS41F-PREFIX-1 (Nested-MoE Qwen3.8-Flash-Next 32-512 expert prefix checkpoint target)."
      ]
    },
    {
      "id": "intake-4649",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 MODEL-NESTED-MOE-QWEN4-DS41F-PREFIX-1 (Nested-MoE GLM-5.3-Flash checkpoint prefix reference)."
      ]
    },
    {
      "id": "intake-4650",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 MODEL-NESTED-MOE-QWEN4-DS41F-PREFIX-1 (Nested-MoE DeepSeek-V4.1-Flash prefix checkpoint target for hybrid throughput)."
      ]
    },
    {
      "id": "intake-4651",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speech-and-multimodal.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P11 HARNESS-FLASHCUA-RIL-AND-XVFB-1 (Pranjal2041/ril Apache-2.0 Real-time Interaction Language <10-tok grammar & parser)."
      ]
    },
    {
      "id": "intake-4652",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P8 MEM-HATCHERY-REPL-SQL-AND-MEMORAX-SCHEMA-1 (Frontier Memory matched RLM vs direct-tool evaluation benchmark)."
      ]
    },
    {
      "id": "intake-4653",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P9 HARNESS-CODE-MODE-BM25-AND-RLM-RECOVERY-1 (Psychoscript resumable host-mediated JS VM & durable in-flight REPL recovery)."
      ]
    },
    {
      "id": "intake-4654",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P9 HARNESS-CODE-MODE-BM25-AND-RLM-RECOVERY-1 (evalstate/fast-agent deferred tools & programmatic calling over OpenAI-compatible llama-server)."
      ]
    },
    {
      "id": "intake-4655",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P9 EVAL-TRACEBENCH-MORAINE-AND-WORKSTREAM-GRAPH-1 (future-agi/omega reconstructive retrieval, durable context assembly & structural lineage)."
      ]
    },
    {
      "id": "intake-4656",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P9 EVAL-TRACEBENCH-MORAINE-AND-WORKSTREAM-GRAPH-1 (lance-csr typed CSR graph traversal over pinned snapshots alongside exact adjacency)."
      ]
    },
    {
      "id": "intake-4657",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P9 EVAL-TRACEBENCH-MORAINE-AND-WORKSTREAM-GRAPH-1 (DataProbe bounded graph/vector inspection with explicit source validation)."
      ]
    },
    {
      "id": "intake-4658",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P9 EVAL-TRACEBENCH-MORAINE-AND-WORKSTREAM-GRAPH-1 (Multi-Lens Hypervector + GraphRAG offline EPYC CPU structural similarity probe)."
      ]
    },
    {
      "id": "intake-4659",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speech-and-multimodal.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P11 SPEECH-POKKA-10-CPU-TTS-COMPARATOR-1 (Pokka 1.0 benchmarks clarifying 35.5 ms Metal vs 9.7-39.7x RT CPU scope per K5)."
      ]
    },
    {
      "id": "intake-4660",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speech-and-multimodal.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P11 SPEECH-POKKA-10-CPU-TTS-COMPARATOR-1 (Pokka 1.0 voice-preset license & attribution hygiene for EN/IT eval strata)."
      ]
    },
    {
      "id": "intake-4661",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speech-and-multimodal.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P11 SPEECH-POKKA-10-CPU-TTS-COMPARATOR-1 (Pokka architecture: latent clocks, Prefix-LM, Vocos & Q8 quantization spec)."
      ]
    },
    {
      "id": "intake-4662",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P10 HARNESS-TML-PRE-EXEC-MONITOR-AND-ALDERSON-1 (Alderson v1 CPU encoder/state decomposition & evaluation model card)."
      ]
    },
    {
      "id": "intake-4663",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speech-and-multimodal.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P11 SPEECH-POKKA-10-CPU-TTS-COMPARATOR-1 (bgub/pokka repository backend='cpu' runtime selection & separate SSE-text/first-PCM timing scope)."
      ]
    },
    {
      "id": "intake-4664",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md",
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P10 HARNESS-TML-PRE-EXEC-MONITOR-AND-ALDERSON-1 & P13 (TML alignment-evals TML-Honeypot & DestructiveActions suites)."
      ]
    },
    {
      "id": "intake-4665",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P10 HARNESS-TML-PRE-EXEC-MONITOR-AND-ALDERSON-1 (TML-d24-reward-seeker-research model card & behavioral failure taxonomy)."
      ]
    },
    {
      "id": "intake-4666",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P15 COLAB-CATALYZED-FT-4B-PILOT-1 (ChenWu98/catalyzed-finetuning reference implementation for 1.7B-first catalysis + FP32 delta transplant)."
      ]
    },
    {
      "id": "intake-4667",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/knowledge-pipelines.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P8 MEM-DECKER-CONFLICT-AND-CIRRUS-RRF-1 (bebr2/DecKER masked-relation planning & conflict-detection reference code)."
      ]
    },
    {
      "id": "intake-4668",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/knowledge-pipelines.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P8 MEM-DECKER-CONFLICT-AND-CIRRUS-RRF-1 (facebookresearch/memory isolated offline DDR5 product-key top-k microbench; CC-BY-NC-4.0 research-only per K3)."
      ]
    },
    {
      "id": "intake-4669",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P12 EVAL-IRT-2PL-LADDER-AND-DECOUPLING-1 (galilai-group/prh-proof code for scene-explained rho & orthogonal Procrustes probe)."
      ]
    },
    {
      "id": "intake-4670",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P12 EVAL-IRT-2PL-LADDER-AND-DECOUPLING-1 (SihanXU/let reference implementation for frozen-feature compact visual prefilter diagnostics)."
      ]
    },
    {
      "id": "intake-4671",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P12 EVAL-IRT-2PL-LADDER-AND-DECOUPLING-1 (SixAILab Large Embedding Transformers HF collection checkpoints for offline visual prefilter probe)."
      ]
    },
    {
      "id": "intake-4672",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P12 EVAL-IRT-2PL-LADDER-AND-DECOUPLING-1 (Looped ConvNeXt project page architecture & frozen-feature exit diagnostics)."
      ]
    },
    {
      "id": "intake-4673",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M2 monitors TokenSpeed scheduler subtree alongside GLM-5.4 loop-cache tracking."
      ]
    },
    {
      "id": "intake-4674",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M2 watches tokenspeed-kernel-amd (currently CDNA3/gfx942+ Gluon kernels) for future gfx90a MI210 enablement."
      ]
    },
    {
      "id": "intake-4675",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 MODEL-DORY2-4B-LOOPED-EVAL-1 (Elastic Latent Recurrence paper grounding Dory 2.0-4B k=1..4 looped execution & self-speculation)."
      ]
    },
    {
      "id": "intake-4676",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 MODEL-DORY2-4B-LOOPED-EVAL-1 (upstream llama.cpp PR #32765 rectangular GDN states [S_k, S_v, H_v, n_seq] prerequisite for dory2.cpp)."
      ]
    },
    {
      "id": "intake-4677",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 MODEL-DORY2-4B-LOOPED-EVAL-1 (SandRunes PR #322 loop_draft GDP/conv checkpointing & shared input-block KV self-speculation reference)."
      ]
    },
    {
      "id": "intake-4678",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P6 SPEC-DFLY21-SHARED-KV-INDEX-DESIGN-1 (Hy4.1-flash-INT4 config & constant-cost ~2K sparse-KV drafter footprint verification)."
      ]
    },
    {
      "id": "intake-4679",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md",
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P6 SPEC-DFLY21-SHARED-KV-INDEX-DESIGN-1 & M2 (active llama.cpp PR #32960 hy_v4_flash on DSA iSWA cache superseding closed #32517 per K5)."
      ]
    },
    {
      "id": "intake-4680",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 MODEL-QWEN4-THINKINGLESS-AND-THINKINGCAP-1 (ThinkingCap-Qwen4-35B-A3B-GGUF Q4_K_M direct MI210 benchmark comparator vs 72 KB Thinkingless LoRA)."
      ]
    },
    {
      "id": "intake-4681",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 MODEL-NESTED-MOE-QWEN4-DS41F-PREFIX-1 (Nested-MoE INFERENCE.md mapped/standard deployment & zero-diff loader guide)."
      ]
    },
    {
      "id": "intake-4682",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 MODEL-NESTED-MOE-QWEN4-DS41F-PREFIX-1 (Nested-MoE MEMORY.md per-GPU expert-budget fit planning for 64 GB MI210)."
      ]
    },
    {
      "id": "intake-4683",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 MODEL-NESTED-MOE-QWEN4-DS41F-PREFIX-1 (Nested-MoE METHODS.md single-order-per-layer prefix methodology & license preservation)."
      ]
    },
    {
      "id": "intake-4684",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 MODEL-NESTED-MOE-QWEN4-DS41F-PREFIX-1 (Nested-MoE VALIDATION.md zero-diff mapped/standard export verification checks)."
      ]
    },
    {
      "id": "intake-4685",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P9 EVAL-TRACEBENCH-MORAINE-AND-WORKSTREAM-GRAPH-1 (composable-hdc-vs-graphrag offline CPU benchmark harness vs exact adjacency)."
      ]
    },
    {
      "id": "intake-4686",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P9 companion context (lance-csr PR #151 schema note for relationship edges without record IDs)."
      ]
    },
    {
      "id": "intake-4687",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P9 EVAL-TRACEBENCH-MORAINE-AND-WORKSTREAM-GRAPH-1 (future-agi/omega contexts.ts deterministic context-pack assembly reference)."
      ]
    },
    {
      "id": "intake-4688",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P9 EVAL-TRACEBENCH-MORAINE-AND-WORKSTREAM-GRAPH-1 (Omega 05-evaluation.md contamination, attribution & historical-scope controls)."
      ]
    },
    {
      "id": "intake-4689",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speech-and-multimodal.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P11 SPEECH-POKKA-10-CPU-TTS-COMPARATOR-1 (Pokka Python API explicit backend='cpu', dtype, language & stream lifecycle contract)."
      ]
    },
    {
      "id": "intake-4690",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speech-and-multimodal.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P11 SPEECH-POKKA-10-CPU-TTS-COMPARATOR-1 (Pokka voice preset caching & attribution contract for CS-4 EN/IT strata)."
      ]
    },
    {
      "id": "intake-4691",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P10 HARNESS-TML-PRE-EXEC-MONITOR-AND-ALDERSON-1 (Harbor evaluation runner framework powering TML-Honeypot & Terminal-Bench 2.0)."
      ]
    },
    {
      "id": "intake-4692",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P15 COLAB-CATALYZED-FT-4B-PILOT-1 (ChenWu98/catalyzed-finetuning HF dataset for 300M-tok catalysis + task SFT pilot)."
      ]
    },
    {
      "id": "intake-4693",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P12 EVAL-IRT-2PL-LADDER-AND-DECOUPLING-1 (galilai-group/stable-pretraining offline SSL probe scaffold for PRH-JEPA & DINOv2)."
      ]
    },
    {
      "id": "intake-4694",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P12 EVAL-IRT-2PL-LADDER-AND-DECOUPLING-1 (PRH-JEPA Captions Without Pairs demo reference for Procrustes cross-modal probe)."
      ]
    },
    {
      "id": "intake-4695",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P12 EVAL-IRT-2PL-LADDER-AND-DECOUPLING-1 (sihanxu/let-0.16b frozen checkpoint for offline compact visual prefilter probe)."
      ]
    },
    {
      "id": "intake-4696",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P12 EVAL-IRT-2PL-LADDER-AND-DECOUPLING-1 (sihanxu/let-0.16b-t2i readout checkpoint reference for offline visual probe)."
      ]
    },
    {
      "id": "intake-4697",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P12 EVAL-IRT-2PL-LADDER-AND-DECOUPLING-1 (LouisCroix/looped-convnext code & recurrent-state exit evaluation for offline visual prefilter)."
      ]
    },
    {
      "id": "intake-4698",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P12 EVAL-IRT-2PL-LADDER-AND-DECOUPLING-1 (Looped-ConvNeXt HF organization task namespaces for offline visual prefilter probe)."
      ]
    },
    {
      "id": "intake-4699",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M2 tracks upstream huggingface/transformers PR #50903 (hy_v4_flash) alongside llama.cpp PR #32960."
      ]
    },
    {
      "id": "intake-4700",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P10 companion reference (harbor-cookbook examples accompanying Harbor intake-4691)."
      ]
    },
    {
      "id": "intake-4701",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P10 HARNESS-TML-PRE-EXEC-MONITOR-AND-ALDERSON-1 (Terminal-Bench 2.0 benchmark reference paired with Harbor & TML-Honeypot)."
      ]
    },
    {
      "id": "intake-4702",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P12 EVAL-IRT-2PL-LADDER-AND-DECOUPLING-1 (stable-pretraining quickstart.py executable SSL scaffold for offline representation probes)."
      ]
    },
    {
      "id": "intake-4703",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P12 EVAL-IRT-2PL-LADDER-AND-DECOUPLING-1 (stable-pretraining methods/lejepa module reference for JEPA representation diagnostics)."
      ]
    },
    {
      "id": "intake-4704",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P12 EVAL-IRT-2PL-LADDER-AND-DECOUPLING-1 (stable-pretraining test_resume_interactions.py deterministic checkpoint-resume test pattern)."
      ]
    },
    {
      "id": "intake-4705",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P12 EVAL-IRT-2PL-LADDER-AND-DECOUPLING-1 (Looped-ConvNeXt/DINO frozen checkpoint for offline visual prefilter diagnostics)."
      ]
    },
    {
      "id": "intake-4706",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P12 companion checkpoint family (Looped-ConvNeXt/Generation; P12 focuses on DINO & Recognition visual prefilters)."
      ]
    },
    {
      "id": "intake-4707",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P12 EVAL-IRT-2PL-LADDER-AND-DECOUPLING-1 (Looped-ConvNeXt/Recognition frozen checkpoint for offline visual prefilter diagnostics)."
      ]
    }
  ],
  "opportunity_reviews": {
    "P1": {
      "project_objective": "Capture immediate MI210 gfx90a kernel sprint wins across FWHT output epilogues, adaptive MoE MMID dispatch, and long-context F16 KV row de-aliasing.",
      "implementation_ref": "llama.cpp@b50185a54 {exl3.cu,mmq.cu,mmvq.cu,llama-kv-cache.cpp}; research/deep-dives/intake-20261225-dec25/{w0a,w0c,w0e}.md; intake-4556,4562,4567,4568.",
      "gap": "EXL3-6 output Hadamard hits 64 KiB LDS limits; mul_mat_id uses static wave/LDS configs across expert densities; MI210 F16 KV pitch bank conflicts are unscreened.",
      "operational_change": "Prototype MFMA-fragment-reordered HyperHadamard, device-side distinct-expert adaptive MMID branching without HIP graph recapture, and a bounded 128 B F16 KV row pitch + VRAM-slope screen.",
      "benefit_direction": "Directly improves MI210 prefill/decode throughput and long-context memory efficiency inside the open S0 v14 Kernel Sprint.",
      "owner": "handoffs/active/autokernel-akx-program.md",
      "execution_conditions": "S1 MI210 isolated worktree during open Kernel Sprint prior to v14 promotion.",
      "closure_basis": "Immediate action packet with 3 bounded inference boxes."
    },
    "P2": {
      "project_objective": "Capture immediate EPYC 9655 Zen 5 CPU and DS41F hybrid kernel sprint wins via FITQ 2.0 trellis decode, pinned host MoE experts, and NUMA-local replica scaling.",
      "implementation_ref": "llama.cpp@b50185a54 {quants.c,ggml-cuda.cu,deepseek41.cpp}; research/deep-dives/intake-20261225-dec25/{w0a,w0k,w1a}.md; intake-4555,4557,4586,4625,4626.",
      "gap": "FITQ 2.0 ~3 bpw LUT-free decode is unmeasured on Zen 5 AVX-512 VNNI; KEEP DS41F runs GGML_CUDA_NO_PINNED=1; independent NPS4 replicas vs batching and IRQ/C6 Turbo behavior are unmeasured.",
      "operational_change": "Benchmark AVX-512 VNNI FITQ 2.0 vs Q4_K/IQ3_XS/EXL3 (gating P14), run paired pinned-expert DS41F hybrid ABBA honoring >=4 MiB SDMA, and measure 2x24T replicas vs batching + IRQ/C6 + --cache-ram.",
      "benefit_direction": "Directly accelerates CPU and hybrid DS41F decode/prefill on idle 48T Nodes 2+3 without exceeding cooling limits.",
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "execution_conditions": "S2 (48T Nodes 2+3 cooling-safe) and S1+S2 hybrid during open Kernel Sprint.",
      "closure_basis": "Immediate action packet with 3 bounded inference boxes."
    },
    "P3": {
      "project_objective": "Upgrade AutoKernel keep-gate verification with contract-first equivalence, exhaustive BF16/FP16 checks, FP64-oracle eager ceilings, and accumulator-precision diagnostics.",
      "implementation_ref": "epyc-inference-research@478a77892 scripts/autokernel/; research/deep-dives/intake-20261225-dec25/{w0b,w0c,w0d,w1a}.md; intake-4558-4561,4566,4627,4628.",
      "gap": "AutoKernel currently relies on sampled numeric checks rather than exhaustive 65,536-input BF16/FP16 verification, contract-first integer loop preconditions, and FP64-oracle eager ceilings.",
      "operational_change": "Add exhaustive BF16/FP16 bit-level checker, contract-first rewrite lemma checks, FP64-oracle eager-baseline error ceiling, and explicit accumulator-precision diagnostic receipts.",
      "benefit_direction": "Eliminates silent rounding/precision regressions in generated HIP and AVX-512 kernels at 0 GPU cost.",
      "owner": "handoffs/active/autokernel-akx-program.md",
      "execution_conditions": "S2/S3 non-inference CPU execution in parallel with Kernel Sprint.",
      "closure_basis": "Immediate action packet with 1 bounded non-inference box."
    },
    "P4": {
      "project_objective": "Evaluate immediate token-saving and VRAM-fitting model levers (Thinkingless 72 KB LoRA, Nested-MoE prefixes, and Mistral-5-Nano 3-way frontdoor).",
      "implementation_ref": "llama.cpp@b50185a54 src/models/qwen4exp.cpp; research/deep-dives/intake-20261225-dec25/{w0i,w0j,w0k,w1f,w1h,w1i,w2c,w2d}.md; intake-4578-4581,4584-4585,4640,4642-4650,4680-4684.",
      "gap": "Zero-training 72 KB Thinkingless LoRA vs ThinkingCap vs clamp is unmeasured locally; Nested-MoE intact-expert prefixes for 64 GB MI210 fit and Mistral-5-Nano low-effort frontdoor parity lack local receipts.",
      "operational_change": "Fast-screen Thinkingless + ThinkingCap inside the open Kernel Sprint; evaluate Nested-MoE 50%-75% prefixes and Mistral-5-Nano 3-way frontdoor + DeepSWE/CyberGym denominator splits post-v14.",
      "benefit_direction": "Cuts reasoning-token latency with 72 KB overhead and expands 64 GB MI210 model-residency headroom.",
      "owner": "handoffs/active/model-evaluation-queue.md",
      "execution_conditions": "Thinkingless fast screen in S1 Kernel Sprint; Nested-MoE & Mistral-5-Nano deferred to post-v14 S1/S2.",
      "closure_basis": "Immediate action packet with 3 bounded inference boxes."
    },
    "P5": {
      "project_objective": "Evaluate NVIDIA Dory 2.0-4B looped dense hybrid SLM and k=1 self-speculation on MI210 and Zen 5 via upstream llama.cpp PRs #32765/#32766.",
      "implementation_ref": "llama.cpp@b50185a54 {gated_delta_net.cu,llama-kv-cache.cpp}; research/deep-dives/intake-20261225-dec25/{w0f,w0g,w1b,w1c,w2a,w2b}.md; intake-4571-4574,4630-4633,4675-4677.",
      "gap": "Our llama.cpp fork lacks rectangular GDN states (#32765) and dory2.cpp (#32766), leaving looped-depth k=1..4 accuracy/latency Pareto and loop_draft self-speculation unmeasured.",
      "operational_change": "Build PR #32765+#32766 in an isolated worktree, enforce Kestrel's bit-exact per-loop KV cached-vs-prefill test, and benchmark Dory 2.0-4B k=1..4 + SandRunes #322 loop_draft.",
      "benefit_direction": "Tests a high-leverage 4B looped specialist/drafter architecture with 8.24 GB BF16 footprint.",
      "owner": "handoffs/active/model-evaluation-queue.md",
      "execution_conditions": "Deferred to post-v14 promotion on S1/S2 per operator decision #3.",
      "closure_basis": "Immediate action packet with 1 bounded inference box."
    },
    "P6": {
      "project_objective": "Improve speculative decoding efficiency via zero-training online EMA draft-budget control and a zero-extra-KV shared sparse-KV drafter specification.",
      "implementation_ref": "llama.cpp@b50185a54 common/speculative.cpp; epyc-orchestrator@64cabac49; research/deep-dives/intake-20261225-dec25/{w0h,w0j,w1d,w1e,w2b,w2c}.md; intake-4576-4577,4582,4636-4638,4678-4679.",
      "gap": "DFlash2/MTP uses static n_max/p_min across context bands; INF-50 lacks a formal shared sparse-KV + selected-index ownership/rollback spec and FMA parity lint.",
      "operational_change": "Implement FuseSpec's online latency-calibrated EMA draft-budget controller on MI210 (S1) and codify/test DFly2.1 shared-KV ownership/rollback + RoleProfile accounting + Strata #7120 FMA guard (S3).",
      "benefit_direction": "Adapts draft width automatically across context lengths and prepares INF-50 for zero-extra-KV sparse drafters.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "EMA controller post-v14 S1; DFly2.1 shared-KV spec immediately executable on S3.",
      "closure_basis": "Immediate action packet with 1 inference + 1 non-inference box."
    },
    "P7": {
      "project_objective": "Enable master-weight-free Colab LoRA -> Q8_0/Q4_K_M GGUF merging on EPYC CPU with bit-exact Q4_K codecs and refusal-ablation safety gating.",
      "implementation_ref": "epyc-inference-research@478a77892 scripts/quantization/; research/deep-dives/intake-20261225-dec25/{w0d,w0r}.md; intake-4564-4565,4606-4607.",
      "gap": "Merging Colab LoRAs into quantized GGUFs currently requires 16-bit masters, lacks a verified pure-NumPy Q4_K codec, and lacks automated detection of unflagged refusal-ablation packs.",
      "operational_change": "Adopt copy-preserving binary GGUF merge (SR vs SR-Stay paired oracle), port Ablagent PR #5 Q4_K codec fixing 2 CodeRabbit bugs, and add refusal-ablation pack detector enforcing eval-tower rule 4.",
      "benefit_direction": "Removes 16-bit master weight bottlenecks from Colab adapter delivery while enforcing safety governance.",
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "execution_conditions": "Immediately executable on S3/S2 CPU with 0 GPU impact.",
      "closure_basis": "Immediate action packet with 1 bounded non-inference box."
    },
    "P8": {
      "project_objective": "Upgrade epyc-orchestrator memory and retrieval with read-only REPL SQL/FTS5 queries, 5-field provenance, DecKER conflict detection, and Cirrus 3-index BM25 RRF.",
      "implementation_ref": "epyc-orchestrator@64cabac49 orchestration/repl_memory/ & src/tools/knowledge/; research/deep-dives/intake-20261225-dec25/{w0m,w0u,w0v,w1j,w1o}.md; intake-4590-4591,4614,4616-4617,4619,4652,4667-4668.",
      "gap": "Persistent REPL lacks direct read-only SQL/FTS5 over raw event logs; memory records lack source_ids provenance & empty-memory leakage tests; kb_rag.query lacks 3-index weighted BM25 RRF and conflict detection.",
      "operational_change": "Wire Hatchery threads.query + MemoraX 5-field provenance + Memory^3 placement + Frontier Memory A/B, plus DecKER conflict detection, Cirrus 3-index BM25 RRF, and research-only DDR5 product-key microbench.",
      "benefit_direction": "Cuts root context overhead while raising multi-hop retrieval accuracy and provenance auditability.",
      "owner": "handoffs/active/memory-program.md",
      "execution_conditions": "Immediately executable on S3 with 0 GPU impact.",
      "closure_basis": "Immediate action packet with 2 bounded non-inference boxes."
    },
    "P9": {
      "project_objective": "Strengthen RLM tool selection/recovery and standardize closed-loop serving replay, cross-harness trace lineage, and structural graph indexing.",
      "implementation_ref": "epyc-orchestrator@64cabac49 src/repl_environment/ & src/graph/compaction.py & orchestration/repl_memory/; research/deep-dives/intake-20261225-dec25/{w0h,w0n,w0o,w0q,w1d,w1j,w1k,w1l,w2e,w2f}.md.",
      "gap": "Tool discovery lacks field-weighted BM25 and durable REPL resume; RLM compaction lacks router-replay tracing; trace replay lacks closed-loop fork/arrival SLO goodput and cross-harness workstream graphs.",
      "operational_change": "Implement Code Mode/Psychoscript BM25 selector + durable REPL recovery + INTELLECT-4 RLM compaction/PTC tests, and TraceBench replay + Moraine/Omega/Factory workstream graph + 4,096-D hypervector probe.",
      "benefit_direction": "Improves REPL turn efficiency, crash resilience, and cross-harness trace observability on S3.",
      "owner": "handoffs/active/harness-program.md",
      "execution_conditions": "Immediately executable on S3 with 0 GPU impact.",
      "closure_basis": "Immediate action packet with 2 bounded non-inference boxes."
    },
    "P10": {
      "project_objective": "Harden multi-agent verification, structured UI/human preference capture, and deterministic pre-execution sandbox containment.",
      "implementation_ref": "epyc-orchestrator@64cabac49 {src/proactive_delegation/,src/api/,src/runtime/bwrap_isolation.py}; research/deep-dives/intake-20261225-dec25/{w0p,w0q,w0s,w1m,w1n,w2g,w3a}.md.",
      "gap": "Proactive delegation lacks discriminating-test adoption gates; front-end lacks allowlisted A2UI SSE + human-vs-system preference logs; HARNESS-NOCA lacks deterministic pre-exec monitor & TML-Honeypot suite.",
      "operational_change": "Add Swarms4Sci discriminating-test gate, A2UI allowlisted SSE + replay-nonce + Open Workspace preference capture, and TML synchronous pre-exec monitor + TML-Honeypot/DestructiveActions + Alderson shadow observer.",
      "benefit_direction": "Prevents swarm error cascades, reward-hacking tool misuse, and unsafe UI callbacks at 0 GPU cost.",
      "owner": "handoffs/active/harness-program.md",
      "execution_conditions": "Immediately executable on S3 with 0 GPU impact.",
      "closure_basis": "Immediate action packet with 3 bounded non-inference boxes."
    },
    "P11": {
      "project_objective": "Accelerate desktop computer-use action encoding via FlashCUA RIL/Xvfb and benchmark Pokka 1.0 Q8 Rust CPU TTS against qwentts.cpp.",
      "implementation_ref": "epyc-orchestrator@64cabac49 src/tools/; epyc-inference-research@478a77892; research/deep-dives/intake-20261225-dec25/{w0l,w0q,w1i,w1l,w1m,w2f}.md; intake-4587-4588,4603,4651,4659-4661,4663,4689-4690.",
      "gap": "Desktop agent actions waste ~50 JSON tokens/turn without a headless Xvfb test harness; local CPU TTS lacks an isolated Pokka 1.0 Q8 comparator on CS-4 EN/IT with proper CPU-vs-Metal clock separation.",
      "operational_change": "Adopt Apache-2.0 RIL <10-tok grammar + streaming parser + elapsed-time + Linux Xvfb harness (S3) and run isolated backend='cpu' Pokka 1.0 vs qwentts.cpp benchmark (S2 post-sprint).",
      "benefit_direction": "Cuts desktop action decode tokens ~5x and clarifies true EPYC CPU streaming TTS latency.",
      "owner": "handoffs/active/speech-and-multimodal.md",
      "execution_conditions": "RIL+Xvfb immediately executable on S3; Pokka CPU TTS scheduled on S2 after P2 sprint.",
      "closure_basis": "Immediate action packet with 1 non-inference + 1 inference box."
    },
    "P12": {
      "project_objective": "Upgrade eval-tower methodology with 2PL IRT latent capability ladders, local-judge Decoupling transitions, and offline JEPA/visual-prefilter diagnostics.",
      "implementation_ref": "epyc-inference-research@478a77892 scripts/analysis/; research/deep-dives/intake-20261225-dec25/{w0t,w0u,w0v,w0w,w0x,w1o,w1p,w2g,w2h,w2i,w3b,w3c}.md; intake-4154,4613,4615,4618,4621-4623,4669-4672,4693-4698,4702-4707.",
      "gap": "Eval tower aggregates raw benchmark averages without 2PL IRT item-level difficulty/audit, fast-vs-slow discordant tracking, or offline cross-modal Procrustes/visual-prefilter probes.",
      "operational_change": "Implement 2PL IRT latent index + item audit, Decoupling paired discordant scorer (local judge), A^2-JEPA q(v), PRH-JEPA rho + EmbeddingGemma-2/DINOv2 Procrustes, and frozen LeT/Looped-ConvNeXt probes.",
      "benefit_direction": "Sharpens post-training and quantization signal-to-noise ratio purely on spare host CPU.",
      "owner": "handoffs/active/eval-tower-program.md",
      "execution_conditions": "Immediately executable on S3 with 0 GPU impact.",
      "closure_basis": "Immediate action packet with 1 bounded non-inference box."
    },
    "P13": {
      "project_objective": "Execute operator-approved <=5 G4-h OpenFrontier-10K reasoning SFT pilot on Colab G4 with ReiShI sealed holdout, merge-gguf export, and local KLD/Honeypot gating.",
      "implementation_ref": "epyc-inference-research@478a77892 scripts/colab_prep/; research/deep-dives/intake-20261225-dec25/{w0s,w0t}.md; intake-4608,4609,4610,4612,4664.",
      "gap": "Small local specialist models lack a verified <think>-preserving distillation pipeline coupled to binary GGUF merge and TML-Honeypot safety gates.",
      "operational_change": "Run bounded <=5 G4-h (~50-75 CU) Colab Blackwell G4 OpenFrontier-10K LoRA pilot with ReiShI nll_sum/byte_count holdout receipt, merge via P7, and gate locally.",
      "benefit_direction": "High-leverage reasoning lift within <4% of remaining ~1,834-1,930 CU Colab balance.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "S4 Colab Blackwell G4 immediately after active M-12b Wave 4B finishes.",
      "closure_basis": "Operator-approved Track C Colab pilot (1 bounded box)."
    },
    "P14": {
      "project_objective": "Execute gated <=4 G4-h FITQ 2.0 CUDA quantization calibration pilot on Qwen4-35B-A3B (~3 bpw) once P2 Zen 5 decode bench clears GO.",
      "implementation_ref": "epyc-inference-research@478a77892 scripts/colab_prep/; research/deep-dives/intake-20261225-dec25/{w0a,w1a}.md; intake-4555,4625,4626.",
      "gap": "FITQ 2.0 ~3 bpw trellis quality on Qwen4-35B-A3B is unmeasured against Q4_K_M/EXL3/AD-v2 on our local KLD gate.",
      "operational_change": "Strictly gated on P2 QUANT-FITQ2-ZEN5-DECODE-BENCH-1 GO: run <=4 G4-h (~15-60 CU) Colab G4 fitq CUDA calibration and score full-vocab KLD locally on EPYC.",
      "benefit_direction": "Tests ~3 bpw memory/quality frontier for Qwen4-35B-A3B without risking wasted CU if CPU decode is uncompetitive.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "S4 Colab Blackwell G4 gated behind P2 QUANT-FITQ2-ZEN5-DECODE-BENCH-1 GO.",
      "closure_basis": "Operator-approved gated Track C Colab pilot (1 bounded box)."
    },
    "P15": {
      "project_objective": "Execute operator-approved 1.7B-first Catalyzed Finetuning continual-learning specialist pilot on Colab G4 testing FP32 delta transplant + lambda grid.",
      "implementation_ref": "epyc-inference-research@478a77892 scripts/colab_prep/; research/deep-dives/intake-20261225-dec25/{w0t,w1n,w2g}.md; intake-4611,4666,4692.",
      "gap": "Continual specialist finetuning suffers forgetting on retained general benchmarks; Catalyzed Finetuning + FP32 delta transplant has not been validated on our local 1.7B/4B targets.",
      "operational_change": "Run bounded 1.7B-first (<=12 G4-h total / ~50-180 CU) 300M-tok catalysis + task SFT + FP32 delta transplant + lambda merge-scale Pareto evaluation (declining raw-base grafting).",
      "benefit_direction": "Establishes a principled continual-learning recipe for local small specialist models.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "S4 Colab Blackwell G4 after P13 (1.7B-first checkpoint gate before any 4B run).",
      "closure_basis": "Operator-approved Track C Colab pilot (1 bounded box)."
    },
    "M1": {
      "project_objective": "Track conditional MI210 gfx90a kernel follow-ons gated on P1/P2/P14 outcomes.",
      "implementation_ref": "epyc-root:handoffs/active/autokernel-akx-program.md; research/deep-dives/intake-20261225-dec25/{w0a,w0c,w0l}.md; intake-4555,4561,4562,4587,4588.",
      "gap": "CDNA2 INT8 MFMA has no 2x throughput bump over FP16/BF16; BFL QKV epilogue, BitsEvolve tree/PDL, and FlashCUA megakernel require prior P1/P2/P11 validation.",
      "operational_change": "Monitor FITQ 2.0 INT8 MFMA (trigger on P2+P14 win), BFL 32 KB LDS QKV+RMSNorm+RoPE & K-concat LoRA, BitsEvolve exponential-race tree/PDL, and FlashCUA persistent HIP megakernel.",
      "benefit_direction": "Preserves high-value gfx90a follow-on hooks without cluttering the open v14 Kernel Sprint.",
      "owner": "handoffs/active/autokernel-akx-program.md",
      "execution_conditions": "Triggers fire upon P1/P2/P14 GO receipts.",
      "closure_basis": "Monitor only; zero checkboxes."
    },
    "M2": {
      "project_objective": "Track GLM-5.4 Loop Transformer, TokenSpeed-AMD CDNA3->gfx90a support, and upstream Hy4.1 PRs (#32960 & transformers #50903).",
      "implementation_ref": "epyc-root:handoffs/active/model-evaluation-queue.md; research/deep-dives/intake-20261225-dec25/{w0f,w1b,w2a,w2c,w3a}.md; intake-4569,4570,4629,4673,4674,4679,4699.",
      "gap": "tokenspeed-kernel-amd targets CDNA3/gfx942+; llama.cpp PR #32960 (hy_v4_flash) and transformers PR #50903 are still upstream open.",
      "operational_change": "Watch tokenspeed-kernel-amd for gfx90a support, GLM-5.4 loop KV/index snapshot, and upstream llama.cpp #32960 + transformers #50903 merges.",
      "benefit_direction": "Avoids premature bespoke porting while upstream PRs converge.",
      "owner": "handoffs/active/model-evaluation-queue.md",
      "execution_conditions": "Triggers fire when upstream PRs merge or gfx90a support lands.",
      "closure_basis": "Monitor only; zero checkboxes."
    },
    "M3": {
      "project_objective": "Gate FuseSpec row-gated LoRA training on llama.cpp per-row adapter gating and monitor Dory 2.0 mobile/distillation releases.",
      "implementation_ref": "epyc-root:handoffs/active/speculative-decoding.md; research/deep-dives/intake-20261225-dec25/{w0g,w0j}.md; intake-4582,4572,4573.",
      "gap": "llama.cpp lacks per-row adapter gating required for FuseSpec LoRA drafting and nvidia/FuseSpec-* HF repos are private/401.",
      "operational_change": "Keep FuseSpec Colab training (10-25 G4-h) dormant until llama.cpp supports per-row adapter gating and public checkpoints land; monitor Dory 2.0 Pixel 9 Pro NVFP4 build.",
      "benefit_direction": "Saves 10-25 G4-h Colab CU while capturing FuseSpec's zero-training EMA controller immediately in P6.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Trigger fires when llama.cpp merges per-row LoRA gating.",
      "closure_basis": "Monitor only; zero checkboxes."
    },
    "M4": {
      "project_objective": "Track deferred harness compression, MIT browser MCP, and ClickHouse analytical storage backends.",
      "implementation_ref": "epyc-root:handoffs/active/harness-program.md; research/deep-dives/intake-20261225-dec25/{w0l,w0m,w0o}.md; intake-4589,4592,4596,4597.",
      "gap": "Native shell/FastMCP compression already covers lean-ctx basics; ClickHouse adds daemon overhead unneeded for current SQLite trace volume; MIT cua-driver 0.85.0 Online-Mind2Web claims need verification.",
      "operational_change": "Monitor lean-ctx AST-skeleton map mode & cached re-read reference, MIT cua-driver 0.85.0 read-only MCP comparator, and TrajectDB/Moraine ClickHouse backend.",
      "benefit_direction": "Keeps S3 focused on lightweight SQLite/FTS5 and RIL wins without infrastructure bloat.",
      "owner": "handoffs/active/harness-program.md",
      "execution_conditions": "Trigger fires if trace volume exceeds SQLite/FTS5 capacity or browser MCP evaluation opens.",
      "closure_basis": "Monitor only; zero checkboxes."
    },
    "M5": {
      "project_objective": "Track deferred training infrastructure (ReiShI full RSI control plane, prime-rl FSDP2, MemoraX GRPO writer).",
      "implementation_ref": "epyc-root:handoffs/active/colab-training-program.md; research/deep-dives/intake-20261225-dec25/{w0m,w0t,w1e}.md; intake-4591,4612,4639.",
      "gap": "prime-rl targets multi-node FSDP2 clusters; MemoraX GRPO 0.8B writer weights are withheld; ReiShI full install exceeds immediate sealed-holdout utility.",
      "operational_change": "Monitor ReiShI full RSI control plane (sealed holdout adopted in P13), prime-rl FSDP2, and MemoraX writer release (trigger after P8 baseline).",
      "benefit_direction": "Captures immediate low-cost patterns in P8/P13 without adopting heavy cluster control planes.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "Trigger fires if MemoraX weights open or multi-GPU RL cluster capacity is added.",
      "closure_basis": "Monitor only; zero checkboxes."
    },
    "M6": {
      "project_objective": "Track low-priority research monitors and unavailable/non-target-ISA items (Sphere-WM, Kestrel-145M, NoCompiler ISA expansion, PATCHBELL).",
      "implementation_ref": "epyc-root:handoffs/active/colab-training-program.md; research/deep-dives/intake-20261225-dec25/{w0b,w0g,w0w,w0x,w1a,w1c}.md; intake-4558,4559,4574,4620,4624,4627,4633.",
      "gap": "Sphere-WM targets toy control domains; Kestrel-145M 20B-token scratch pretraining exceeds 24h Colab cap; NoCompiler targets RV64/AArch64/Thumb-2 only; PATCHBELL OpenReview returned HTTP 403.",
      "operational_change": "Maintain zero-CU monitor pointers for Sphere-WM, Kestrel-145M pretraining, NoCompiler x86-64/AMDGPU backend support, and PATCHBELL public arXiv release.",
      "benefit_direction": "Prevents wasted Colab CU on non-applicable or out-of-budget training while keeping tracking continuity.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "Trigger fires only on public arXiv release, x86/AMDGPU backend landing, or new stack consumer.",
      "closure_basis": "Monitor only; zero checkboxes."
    },
    "M7": {
      "project_objective": "Retain full-attention-only AttuneKV monitor strictly for Qwen3.8-27B after declining it for GDN-heavy Qwen4-35B-A3B.",
      "implementation_ref": "epyc-root:handoffs/active/kv-cache-program.md; research/deep-dives/intake-20261225-dec25/{w0j,w1f}.md; intake-4583,4641.",
      "gap": "AttuneKV fails technically on Qwen4-35B-A3B (30/40 GDN linear-attention layers), and cross-prefix message handoff is not yet hot on full-attention 27B.",
      "operational_change": "Reopen one-token receiver probe + CAOTE retention ONLY if cross-prefix message handoff becomes a measured bottleneck on full-attention Qwen3.8-27B.",
      "benefit_direction": "Preserves valid full-attention applicability without misapplying KV RoPE remapping to GDN models.",
      "owner": "handoffs/active/kv-cache-program.md",
      "execution_conditions": "Trigger fires if full-attention 27B multi-agent prefix handoff enters profiling hotspots.",
      "closure_basis": "Monitor only; accompanies K2 technical decline on Qwen4."
    },
    "M8": {
      "project_objective": "Monitor research-only quantization/ablation variants gated behind P7 SR vs SR-Stay baseline.",
      "implementation_ref": "epyc-root:handoffs/active/quantization-and-low-bit.md; research/deep-dives/intake-20261225-dec25/{w0d,w0r}.md; intake-4564,4605,4607.",
      "gap": "Anisotropic Lattice bilateral/CubeSR and Ablagent Tikhonov H_b runtime direction ablation lack baseline comparison against simpler frozen-scale SR/SR-Stay.",
      "operational_change": "Keep bilateral/CubeSR and Tikhonov H_b research variants parked until P7 establishes the frozen-scale SR vs SR-Stay baseline on EPYC CPU.",
      "benefit_direction": "Sequences quantization experiments cleanly without premature complexity.",
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "execution_conditions": "Trigger fires after P7 SR vs SR-Stay receipt completes.",
      "closure_basis": "Monitor only; zero checkboxes."
    },
    "K1": {
      "project_objective": "Record already-integrated and natively covered capabilities verified against HEAD during Stage 2/3.",
      "implementation_ref": "llama.cpp@b50185a54 ggml-cuda.cu; epyc-orchestrator@64cabac49; research/deep-dives/intake-20261225-dec25/{w0c,w0e,w0h,w0m,w0n,w0s,w0t,w0u}.md; intake-4561,4563,4567,4575,4590,4592,4610,4612,4614.",
      "gap": "Several operator-steered features (notably llama.cpp PR #35807 HIP graph exec re-instantiation, BFL NaN/red-zone canaries, Inferrax route-only dedup/--ctx-checkpoints, lean-ctx shell/FastMCP, Hatchery llm_batch json_schema/FTS5+RRF, PrefixFreezeAuditor, TML hash-bound completion, ReiShI Colab OAuth/SSH, Cirrus goal-conditioned visit) are already present in our stack.",
      "operational_change": "Document verified already_integrated / covered status so downstream sessions do not duplicate work (confirming PR #35807 to S0 immediately).",
      "benefit_direction": "Eliminates duplicate implementation effort across S1, S2, S3, and S4.",
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "execution_conditions": "Permanent technical closure; no task required.",
      "closure_basis": "Knowledge-only already-integrated closure."
    },
    "K2": {
      "project_objective": "Codify concrete technical non-transfer declines caught by full-text and hardware-architecture audits.",
      "implementation_ref": "epyc-root:handoffs/active/kv-cache-program.md; research/deep-dives/intake-20261225-dec25/{w0c,w0j,w0r,w0t,w0w}.md; intake-4563,4582,4583,4605,4611,4613,4621.",
      "gap": "AttuneKV cannot RoPE-remap Qwen4's 30/40 GDN recurrent layers; Inferrax SLRU GPU slab was empirically 1.29x-5.08x slower on PCIe Gen4; FuseSpec FP8/NVFP4 GB200 lacks gfx90a hardware; Catalyzed raw-base grafting, IRT 16-model pretraining ladder, A^2-JEPA frozen-encoder IDM, and Unified 4-Bit synthetic continual editing fail architectural/budget constraints.",
      "operational_change": "Record concrete hardware and algorithmic decline rationales in owner handoffs so future intakes do not re-propose falsified paths.",
      "benefit_direction": "Protects S1/S2/S4 budgets from empirically falsified or architecturally incompatible ports.",
      "owner": "handoffs/active/kv-cache-program.md",
      "execution_conditions": "Permanent architectural decline record; no task required.",
      "closure_basis": "Knowledge-only technical non-transfer closure."
    },
    "K3": {
      "project_objective": "Enforce license, safety, and governance declines caught during full-source inspection.",
      "implementation_ref": "epyc-root:handoffs/active/harness-program.md; research/deep-dives/intake-20261225-dec25/{w0e,w0l,w0r,w0u,w0v,w1o}.md; intake-3057,4589,4607,4615,4619,4668.",
      "gap": "alesha-pro/llm.asm switched to MITNC-1.0 ('MIT + NO CLAUDE') forbidding Claude-operated pipelines with derivative flow-down; cua-perception OmniParser is AGPL-3.0-only; Ablagent production refusal removal violates eval-tower rule 4; Memory Layers is CC-BY-NC-4.0; Decoupling uses external ZhipuAI judge.",
      "operational_change": "Enforce strict zero code/derivative reuse for llm.asm (intake-3057) and cua-perception, block production refusal removal, isolate Memory Layers to research-only clean-room DDR5 microbench, and replace ZhipuAI with a local judge.",
      "benefit_direction": "Guarantees strict license compliance, safety-rule integrity, and zero external-API dependency leakage.",
      "owner": "handoffs/active/harness-program.md",
      "execution_conditions": "Permanent governance boundary; enforced across all sessions.",
      "closure_basis": "Knowledge-only governance decline closure."
    },
    "K4": {
      "project_objective": "Preserve strict anchor-custody quarantine on retained PDFs, inline pastes, cryptographically waived WAF/403 URLs, and Wave-1 skips.",
      "implementation_ref": "epyc-root:research/intake_index.yaml; research/deep-dives/intake-20261225-dec25/{w0b,w0f,w0k,w0m,w0o,w0s,w0x}.md; intake-4559,4560,4570,4586,4591,4598,4609,4624.",
      "gap": "3 FULL-read PDFs (4559/4560/4591), 3 inline pastes (4586/4598/4609), and 2 WAF/403-blocked URLs (4570/4624) cannot carry raw_anchor_store HTML/text byte custody.",
      "operational_change": "Keep all 8 entries at verification='stage1-unverified' with zero unanchored numeric claims promoted into plans, preserve 3 cryptographically bound stage2-quality waivers for 4570/4624, and log 3 HTTP 404/401 Wave-1 skips + 4 KB-duplicate skips.",
      "benefit_direction": "Maintains 100% verifiable anchor provenance across all 147 dive-verified entries without bypassing anti-bot gates.",
      "owner": "handoffs/active/eval-tower-program.md",
      "execution_conditions": "Permanent custody record; enforced by validate_intake.py.",
      "closure_basis": "Knowledge-only custody closure."
    },
    "K5": {
      "project_objective": "Record factual premise corrections and upstream port bugs uncovered by full-source verification.",
      "implementation_ref": "epyc-root:handoffs/active/speech-and-multimodal.md; research/deep-dives/intake-20261225-dec25/{w0h,w0p,w0q,w0r,w0t,w1l,w2c}.md; intake-4576,4600,4603,4604,4606,4612,4659,4679.",
      "gap": "Initial summaries conflated Pokka Metal 35.5 ms TTFA with CPU RTF, miscounted ReiShI MCP tools (60 not 105), left Open Workspace 22-app count unconfirmed in README, used '70 MB' Alderson shorthand, missed Hy4.1 Engram config vs prose mismatch and #32960 superseding #32517, and missed 2 CodeRabbit bugs in Ablagent PR #5 Q4_K codec.",
      "operational_change": "Codify all six factual corrections across owner handoffs so P7, P10, P11, P13, and M2 benchmark and port against verified ground truth.",
      "benefit_direction": "Prevents flawed baseline comparisons and silently buggy quantization ports.",
      "owner": "handoffs/active/speech-and-multimodal.md",
      "execution_conditions": "Permanent factual errata closure; applied in P6/P7/P10/P11/P13.",
      "closure_basis": "Knowledge-only premise-correction closure."
    }
  },
  "opportunity_scan": [
    {
      "scan_id": "S1",
      "source_ref": "intake-4556, intake-4562, intake-4567, intake-4568",
      "implementation_ref": "llama.cpp@b50185a54 {exl3.cu,mmq.cu,mmvq.cu,llama-kv-cache.cpp}",
      "mechanism": "HyperHadamard MFMA butterfly reordering + BitsEvolve adaptive MMID waves/LDS + PR #35769 128 B F16 KV row pad",
      "consumer": "MI210 gfx90a S1 Kernel Sprint",
      "application": "Prototype HyperHadamard MFMA, device-side expert-count adaptive MMID, and bounded KV row-pad screen",
      "disposition": "actionable",
      "ledger_ids": [
        "L1",
        "L2",
        "L3",
        "L28",
        "L36"
      ],
      "basis": "Highest-leverage immediate MI210 kernel wins; PR #35807 verified already integrated."
    },
    {
      "scan_id": "S2",
      "source_ref": "intake-4555, intake-4625, intake-4626, intake-4557, intake-4586",
      "implementation_ref": "llama.cpp@b50185a54 {quants.c,ggml-cuda.cu,deepseek41.cpp}",
      "mechanism": "FITQ 2.0 LUT-free INT8 trellis decode + pinned host MoE experts + NPS4 independent replicas / nohz_full C6 / --cache-ram",
      "consumer": "EPYC 9655 Zen 5 S2 & S1+S2 Hybrid Kernel Sprint",
      "application": "AVX-512 VNNI FITQ 2.0 bench gating P14, paired pinned-expert DS41F ABBA, and 48T NPS4 replica-vs-batch screen",
      "disposition": "actionable",
      "ledger_ids": [
        "L4",
        "L5",
        "L6",
        "L26"
      ],
      "basis": "Directly populates idle 48T Nodes 2+3 CPU lane in the open Kernel Sprint."
    },
    {
      "scan_id": "S3",
      "source_ref": "intake-4558, intake-4559, intake-4560, intake-4627, intake-4561, intake-4566, intake-4628",
      "implementation_ref": "epyc-inference-research@478a77892 scripts/autokernel/",
      "mechanism": "Contract-first equivalence preconditions, exhaustive 65,536-input BF16/FP16 verifier, FP64-oracle eager ceiling, accumulator precision receipts",
      "consumer": "AutoKernel keep-gate (S2/S3)",
      "application": "Harden autokernel-asm-retarget & HIP/AVX-512 verification gates on CPU",
      "disposition": "actionable",
      "ledger_ids": [
        "L7",
        "L33",
        "L39"
      ],
      "basis": "NoCompiler ISA is RV64/AArch64/Thumb-2 only, so verification methodology transfers cleanly while full Lean 4 compiler stays in M6."
    },
    {
      "scan_id": "S4",
      "source_ref": "intake-4581, intake-4640, intake-4680, intake-4584, intake-4585, intake-4642-4650, intake-4681-4684, intake-4578-4580",
      "implementation_ref": "llama.cpp@b50185a54 src/models/qwen4exp.cpp; model-evaluation-queue.md",
      "mechanism": "72 KB Thinkingless rank-1 LoRA + ThinkingCap Q4_K_M + Nested-MoE intact-expert prefixes + Mistral-5-Nano 3-way frontdoor",
      "consumer": "MI210/EPYC model-evaluation-queue (S1/S2)",
      "application": "Fast-screen Thinkingless in Kernel Sprint; run Nested-MoE 50%-75% & Mistral-5-Nano 3-way post-v14",
      "disposition": "actionable",
      "ledger_ids": [
        "L8",
        "L9",
        "L10"
      ],
      "basis": "Direct token-reduction and 64 GB MI210 residency levers."
    },
    {
      "scan_id": "S5",
      "source_ref": "intake-4571-4574, intake-4630-4633, intake-4675-4677, intake-4569-4570, intake-4629, intake-4673-4674",
      "implementation_ref": "llama.cpp@b50185a54 {gated_delta_net.cu,llama-kv-cache.cpp}",
      "mechanism": "Rectangular GDN states (#32765) + dory2.cpp (#32766) + loop_draft self-spec (#322) + Kestrel per-loop KV parity",
      "consumer": "Post-v14 model-evaluation-queue (S1/S2)",
      "application": "Build/eval Dory 2.0-4B looped hybrid post-v14; monitor GLM-5.4 & TokenSpeed-AMD in M2",
      "disposition": "actionable",
      "ledger_ids": [
        "L11",
        "L29"
      ],
      "basis": "Waves 1-2 unlocked exact upstream PR chain (#32765 -> #32766 + #322)."
    },
    {
      "scan_id": "S6",
      "source_ref": "intake-4582, intake-4576-4577, intake-4636-4638, intake-4678-4679, intake-4699",
      "implementation_ref": "llama.cpp@b50185a54 common/speculative.cpp; speculative-decoding.md",
      "mechanism": "FuseSpec zero-training online EMA draft-budget controller + DFly2.1 zero-extra-KV shared sparse-KV/index ownership & FMA parity",
      "consumer": "Speculative decoding INF-50 (S1 & S3)",
      "application": "Implement EMA budget controller on MI210 and shared-KV rollback/RoleProfile spec on S3; defer FuseSpec LoRA training to M3",
      "disposition": "actionable",
      "ledger_ids": [
        "L12",
        "L13",
        "L30"
      ],
      "basis": "Immediate zero-training draft-width win plus clean sparse-drafter spec."
    },
    {
      "scan_id": "S7",
      "source_ref": "intake-4564-4565, intake-4605-4607",
      "implementation_ref": "epyc-inference-research@478a77892 scripts/quantization/",
      "mechanism": "Copy-preserving binary GGUF LoRA merge (SR vs SR-Stay) + bit-exact Q4_K NumPy codec + refusal-ablation pack detector",
      "consumer": "Quantization & Colab adapter delivery (S3/S2)",
      "application": "Enable master-weight-free CPU LoRA -> GGUF export while blocking unflagged refusal ablation",
      "disposition": "actionable",
      "ledger_ids": [
        "L14",
        "L35",
        "L37",
        "L38",
        "L40"
      ],
      "basis": "Unlocks direct CPU merging for P13/P15 Colab adapters and fixes 2 PR #5 codec bugs."
    },
    {
      "scan_id": "S8",
      "source_ref": "intake-4590-4591, intake-4614, intake-4616-4617, intake-4619, intake-4652, intake-4667-4668",
      "implementation_ref": "epyc-orchestrator@64cabac49 orchestration/repl_memory/ & src/tools/knowledge/",
      "mechanism": "Hatchery REPL read-only SQL/FTS5 + MemoraX 5-field provenance + Memory^3 placement + DecKER conflict detector + Cirrus 3-index BM25 RRF",
      "consumer": "Agent memory & MindDR knowledge pipelines (S3)",
      "application": "Land test-time REPL SQL retrieval, provenance/leakage checks, hybrid conflict detection, and 3-index RRF",
      "disposition": "actionable",
      "ledger_ids": [
        "L15",
        "L16",
        "L32"
      ],
      "basis": "Directly leverages existing event_fts, llm_batch json_schema, and kb_rag.query."
    },
    {
      "scan_id": "S9",
      "source_ref": "intake-4575, intake-4592-4598, intake-4602, intake-4634-4635, intake-4653-4658, intake-4685-4688",
      "implementation_ref": "epyc-orchestrator@64cabac49 src/repl_environment/ & src/graph/compaction.py",
      "mechanism": "Code Mode BM25 tool selector + durable REPL resume + INTELLECT-4 RLM compaction/PTC + TraceBench/Moraine/Omega/Factory workstream graph + 4,096-D hypervector probe",
      "consumer": "Harness & trace memory service (S3)",
      "application": "Land BM25/REPL-recovery/compaction upgrades and closed-loop trace replay + structural workstream lineage",
      "disposition": "actionable",
      "ledger_ids": [
        "L17",
        "L18",
        "L31"
      ],
      "basis": "Pure-software S3 upgrades with zero hardware contention."
    },
    {
      "scan_id": "S10",
      "source_ref": "intake-4599-4601, intake-4604, intake-4610, intake-4662, intake-4664-4665, intake-4691, intake-4700-4701",
      "implementation_ref": "epyc-orchestrator@64cabac49 {src/proactive_delegation/,src/api/,src/runtime/bwrap_isolation.py}",
      "mechanism": "Swarms4Sci discriminating-test peer gate + A2UI allowlisted SSE/replay-nonce + Open Workspace human preferences + TML pre-exec monitor/Honeypot + Alderson shadow observer",
      "consumer": "Multi-agent routing, UI harness, and HARNESS-NOCA containment (S3)",
      "application": "Land verification, UI safety, preference capture, and deterministic pre-exec containment suites",
      "disposition": "actionable",
      "ledger_ids": [
        "L19",
        "L20",
        "L21"
      ],
      "basis": "High-leverage governance and safety hardening at 0 GPU cost."
    },
    {
      "scan_id": "S11",
      "source_ref": "intake-4587-4589, intake-4603, intake-4651, intake-4659-4661, intake-4663, intake-4689-4690",
      "implementation_ref": "epyc-orchestrator@64cabac49 src/tools/; speech-and-multimodal.md",
      "mechanism": "FlashCUA Apache-2.0 RIL <10-tok grammar + Linux Xvfb harness + Pokka 1.0 backend='cpu' Q8 TTS comparator",
      "consumer": "Speech & multimodal pipeline (S3 & S2)",
      "application": "Adopt RIL + Xvfb on S3 and benchmark Pokka 1.0 CPU vs qwentts.cpp on CS-4 EN/IT with separated clocks",
      "disposition": "actionable",
      "ledger_ids": [
        "L22",
        "L23"
      ],
      "basis": "Declines AGPL OmniParser (K3) and corrects Metal-vs-CPU TTFA scope (K5)."
    },
    {
      "scan_id": "S12",
      "source_ref": "intake-4154, intake-4613, intake-4615, intake-4618, intake-4621-4624, intake-4669-4672, intake-4693-4698, intake-4702-4707",
      "implementation_ref": "epyc-inference-research@478a77892 scripts/analysis/; eval-tower-program.md",
      "mechanism": "2PL IRT latent capability ladders + Decoupling local-judge discordant transitions + A^2-JEPA q(v) + PRH-JEPA rho/Procrustes + frozen LeT/Looped-ConvNeXt visual prefilters",
      "consumer": "Eval-tower architecture (S3)",
      "application": "Land unified offline CPU evaluation and representation-diagnostic suite",
      "disposition": "actionable",
      "ledger_ids": [
        "L24"
      ],
      "basis": "Upgrades eval-tower signal fidelity across all local and Colab experiments."
    },
    {
      "scan_id": "S13",
      "source_ref": "intake-4608-4609, intake-4611-4612, intake-4666, intake-4692, intake-4555, intake-4625-4626",
      "implementation_ref": "epyc-inference-research@478a77892 scripts/colab_prep/; colab-training-program.md",
      "mechanism": "OpenFrontier-10K <think> SFT + ReiShI sealed holdout + gated FITQ 2.0 CUDA calibration + Catalyzed Finetuning 1.7B-first FP32 delta transplant",
      "consumer": "Colab INF-89 training lane (S4)",
      "application": "Dispatch 3 operator-approved bounded Colab pilots (~115-315 CU total est of ~1,834 CU left)",
      "disposition": "actionable",
      "ledger_ids": [
        "L25",
        "L27"
      ],
      "basis": "Explicitly approved by operator on 2026-12-25 with P14 gated behind P2."
    },
    {
      "scan_id": "S14",
      "source_ref": "intake-3057, intake-4563, intake-4583, intake-4641",
      "implementation_ref": "epyc-root:handoffs/active/{kv-cache-program.md,harness-program.md}",
      "mechanism": "Governance and technical non-transfer filters (MITNC-1.0 llm.asm, Inferrax SLRU PCIe Gen4 slowdown, AttuneKV GDN incompatibility)",
      "consumer": "KV cache & harness governance",
      "application": "Record M7 full-attention-only AttuneKV monitor and K2/K3 closures",
      "disposition": "actionable",
      "ledger_ids": [
        "L34"
      ],
      "basis": "Prevents license contamination and wasted effort on GDN-incompatible or empirically falsified mechanisms."
    }
  ],
  "actionable_additions": [
    {
      "ledger_id": "L1",
      "source": "intake-4556",
      "action": "FP64 H128 parity passes on MI210 gfx90a and rocprofv3 ABBA receipt compares MFMA-reordered FWHT vs __shfl_xor fwht128 and baseline EXL3-6 LDS epilogue on VGPRs, LDS bank conflicts, and cycles.",
      "terminal_mapping": "P1 / KERNEL-HYPERHADAMARD-GFX90A-MFMA-1"
    },
    {
      "ledger_id": "L2",
      "source": "intake-4562",
      "action": "TBO parity passes with zero HIP graph recaptures, and paired MI210 ABBA records decode/verify latency and rocprofv3 occupancy/LDS diffs across Qwen4, Q38FN, and DS41F routing regimes.",
      "terminal_mapping": "P1 / KERNEL-MMID-ADAPTIVE-WAVES-LDS-1"
    },
    {
      "ledger_id": "L3",
      "source": "intake-4568, intake-4567",
      "action": "rocprofv3 HBM2e/L2 bank-conflict and attention-share ABBA receipt emits GO/NO_GO for 128 B F16 KV row padding on gfx90a, and multi-turn VRAM-slope test passes cleanly.",
      "terminal_mapping": "P1 / KERNEL-GFX90A-KV-ROW-PAD-128B-1"
    },
    {
      "ledger_id": "L4",
      "source": "intake-4555",
      "action": "Zen 5 AVX-512 VNNI FITQ 2.0 decoder passes bit-exact check_spec_20.py parity and records paired ~3 bpw throughput/bandwidth receipt vs Q4_K/IQ3_XS/EXL3 with GO/NO_GO verdict for P14.",
      "terminal_mapping": "P2 / QUANT-FITQ2-ZEN5-DECODE-BENCH-1"
    },
    {
      "ledger_id": "L5",
      "source": "intake-4557",
      "action": "Paired ABBA JSON receipt compares pinned vs unpinned host-resident DS41F experts on pp512/pp4096/tg128, SDMA vs CU-blit transfer stalls, and NPS4 memory locality with 0 logit drift.",
      "terminal_mapping": "P2 / KERNEL-DS41F-PINNED-EXPERT-AB-1"
    },
    {
      "ledger_id": "L6",
      "source": "intake-4586",
      "action": "NPS4 measurement receipt compares independent NUMA-local replicas vs single-instance batching throughput/expert-union bandwidth, records IRQ/C6 Turbo telemetry, and measures --cache-ram hydration latency.",
      "terminal_mapping": "P2 / CPU-DS41F-REPLICA-VS-BATCH-AND-NOHZ-1"
    },
    {
      "ledger_id": "L7",
      "source": "intake-4558, intake-4561, intake-4566",
      "action": "Exhaustive 65,536-input BF16/FP16 verifier, contract-first integer loop precondition checker, FP64-oracle eager-ceiling gate, and accumulator-precision receipt pass targeted pytest and ruff on CPU.",
      "terminal_mapping": "P3 / AK-NOCOMPILER-CERT-AND-FP64-ORACLE-1"
    },
    {
      "ledger_id": "L8",
      "source": "intake-4581, intake-4640",
      "action": "Paired T2/T3/T4 holdout receipt compares Thinkingless LoRA (:2.0), ThinkingCap Q4_K_M, and baseline thinking-budget clamp on accuracy, thinking tokens, and decode tok/s.",
      "terminal_mapping": "P4 / MODEL-QWEN4-THINKINGLESS-AND-THINKINGCAP-1"
    },
    {
      "ledger_id": "L9",
      "source": "intake-4584",
      "action": "Zero-diff mapped-vs-standard loader verification passes and paired 50%/62.5%/75% prefix receipts record VRAM fit, tok/s, KLD, and T2/T3/T4 deltas against full-expert baselines.",
      "terminal_mapping": "P4 / MODEL-NESTED-MOE-QWEN4-DS41F-PREFIX-1"
    },
    {
      "ledger_id": "L10",
      "source": "intake-4580, intake-4578",
      "action": "3-way low-effort frontdoor receipt (latency, VRAM, quality under matched sampler/effort controls) and pass@1/pass@3 + refusal/invalid/failed denominator schema pass verification.",
      "terminal_mapping": "P4 / EVAL-MISTRAL5-NANO-FRONTDOOR-3WAY-1"
    },
    {
      "ledger_id": "L11",
      "source": "intake-4676, intake-4632, intake-4572, intake-4677, intake-4571",
      "action": "Isolated llama.cpp build passes rectangular GDN & per-loop KV bit-exact cached-vs-prefill parity, and records MI210+Zen 5 k=1..4 accuracy/latency Pareto and k=1 self-spec speedup.",
      "terminal_mapping": "P5 / MODEL-DORY2-4B-LOOPED-EVAL-1"
    },
    {
      "ledger_id": "L12",
      "source": "intake-4582",
      "action": "Online EMA draft-budget controller passes unit parity and paired MI210 ABBA across 2K/16K/64K contexts comparing net tok/s and acceptance stability vs static n_max/p_min.",
      "terminal_mapping": "P6 / SPEC-FUSESPEC-EMA-DRAFT-BUDGET-1"
    },
    {
      "ledger_id": "L13",
      "source": "intake-4576, intake-4637",
      "action": "Shared sparse-KV ownership/rollback state-machine tests, RoleProfile scratch-budget calculator, and FMA contraction parity lint pass targeted pytest and ruff on CPU.",
      "terminal_mapping": "P6 / SPEC-DFLY21-SHARED-KV-INDEX-DESIGN-1"
    },
    {
      "ledger_id": "L14",
      "source": "intake-4564, intake-4606, intake-4607",
      "action": "Bit-exact Q4_K super-block round-trip tests (fixing both PR #5 bugs), paired SR vs SR-Stay GGUF merge oracle, and refusal-ablation detector pass targeted pytest and ruff on CPU.",
      "terminal_mapping": "P7 / QUANT-MERGE-GGUF-SR-STAY-AND-Q4K-CODEC-1"
    },
    {
      "ledger_id": "L15",
      "source": "intake-4590, intake-4591, intake-4616",
      "action": "Read-only REPL SQL/FTS5 threads.query handle, 5-field provenance schema + empty-memory leakage tests, Memory^3 placement policy, and Frontier Memory offline A/B pass pytest and ruff.",
      "terminal_mapping": "P8 / MEM-HATCHERY-REPL-SQL-AND-MEMORAX-SCHEMA-1"
    },
    {
      "ledger_id": "L16",
      "source": "intake-4617, intake-4614, intake-4619",
      "action": "DecKER conflict detector, 3-index weighted BM25 RRF over kb_rag.query, offline multi-hop QA eval, and isolated research-only DDR5 product-key bandwidth microbench pass pytest and ruff.",
      "terminal_mapping": "P8 / MEM-DECKER-CONFLICT-AND-CIRRUS-RRF-1"
    },
    {
      "ledger_id": "L17",
      "source": "intake-4593, intake-4575, intake-4594",
      "action": "Field-weighted BM25 tool selector, suspend/resume REPL recovery tests, recoverable RLM compaction + router-replay trace schema, and PTC llama-server wiring tests pass pytest and ruff.",
      "terminal_mapping": "P9 / HARNESS-CODE-MODE-BM25-AND-RLM-RECOVERY-1"
    },
    {
      "ledger_id": "L18",
      "source": "intake-4595, intake-4597, intake-4596, intake-4598, intake-4602",
      "action": "TraceBench fork/arrival replay + SLO goodput harness, Moraine/Omega ingestion & contamination tests, workstream PR-edge schema, and 4,096-D hypervector vs exact-CSR probe pass pytest and ruff.",
      "terminal_mapping": "P9 / EVAL-TRACEBENCH-MORAINE-AND-WORKSTREAM-GRAPH-1"
    },
    {
      "ledger_id": "L19",
      "source": "intake-4599",
      "action": "Delegation adoption gate rejects unverified/schema-only peer claims, accepts digest-bound discriminating-test receipts, and passes targeted unit and cascade-replay pytest/ruff.",
      "terminal_mapping": "P10 / HARNESS-SWARMS4SCI-DISCRIMINATING-GATE-1"
    },
    {
      "ledger_id": "L20",
      "source": "intake-4601, intake-4600",
      "action": "Allowlisted A2UI SSE validator, replay-nonce callback verifier, and immutable human-vs-system preference log schema pass targeted pytest and ruff.",
      "terminal_mapping": "P10 / HARNESS-A2UI-AND-PREFERENCE-CAPTURE-1"
    },
    {
      "ledger_id": "L21",
      "source": "intake-4610, intake-4604",
      "action": "Deterministic synchronous pre-exec monitor, TML-Honeypot/DestructiveActions regression suite, and async CPU shadow observer contract pass targeted pytest and ruff with zero false blocks on clean tasks.",
      "terminal_mapping": "P10 / HARNESS-TML-PRE-EXEC-MONITOR-AND-ALDERSON-1"
    },
    {
      "ledger_id": "L22",
      "source": "intake-4587",
      "action": "RIL grammar streaming parser, elapsed-time metadata injector, and Linux Xvfb scripted-reply dry-run suite pass targeted pytest and ruff confirming <10-tok action encoding.",
      "terminal_mapping": "P11 / HARNESS-FLASHCUA-RIL-AND-XVFB-1"
    },
    {
      "ledger_id": "L23",
      "source": "intake-4603",
      "action": "Isolated EPYC CPU JSON receipt compares Pokka 1.0 Q8 vs qwentts.cpp on CS-4 EN/IT RTF, first-PCM TTFA, WER/exact-value accuracy, and RAM footprint with separate SSE-text/PCM clocks.",
      "terminal_mapping": "P11 / SPEECH-POKKA-10-CPU-TTS-COMPARATOR-1"
    },
    {
      "ledger_id": "L24",
      "source": "intake-4613, intake-4615, intake-4621, intake-4154, intake-4622",
      "action": "2PL IRT fitter + item audit, Decoupling local-judge discordant transition scorer, A^2-JEPA q(v), PRH-JEPA Procrustes/rho probe, and frozen-feature visual prefilter diagnostics pass pytest and ruff on CPU.",
      "terminal_mapping": "P12 / EVAL-IRT-2PL-LADDER-AND-DECOUPLING-1"
    },
    {
      "ledger_id": "L25",
      "source": "intake-4608, intake-4612, intake-4610",
      "action": "Colab G4 pilot finishes within <=5 G4-h (<=75 CU) with sealed holdout nll_sum/byte_count receipt, merges via merge-gguf on EPYC, and clears local KLD + TML-Honeypot + IRT-2PL gates.",
      "terminal_mapping": "P13 / COLAB-OPENFRONTIER-10K-SFT-PILOT-1"
    },
    {
      "ledger_id": "L26",
      "source": "intake-4555",
      "action": "Gated Colab G4 FITQ 2.0 calibration finishes within <=4 G4-h (<=60 CU), exports verified ~3 bpw Qwen4 checkpoint, and local EPYC full-vocab KLD receipt compares vs Q4_K_M/EXL3/AD-v2.",
      "terminal_mapping": "P14 / COLAB-FITQ2-QWEN4-CALIB-PILOT-1"
    },
    {
      "ledger_id": "L27",
      "source": "intake-4611",
      "action": "1.7B-first catalysis + FP32 delta-transplant + lambda-grid Colab pilot finishes within budget, terminates cleanly to 0 CU/hr, and emits a local new-vs-old Pareto receipt deciding 4B scale-up.",
      "terminal_mapping": "P15 / COLAB-CATALYZED-FT-4B-PILOT-1"
    },
    {
      "ledger_id": "L28",
      "source": "M1",
      "action": "Track conditional MI210 gfx90a kernel follow-ons gated on P1/P2/P14 outcomes.",
      "terminal_mapping": "M1"
    },
    {
      "ledger_id": "L29",
      "source": "M2",
      "action": "Track GLM-5.4 Loop Transformer, TokenSpeed-AMD CDNA3->gfx90a support, and upstream Hy4.1 PRs (#32960 & transformers #50903).",
      "terminal_mapping": "M2"
    },
    {
      "ledger_id": "L30",
      "source": "M3",
      "action": "Gate FuseSpec row-gated LoRA training on llama.cpp per-row adapter gating and monitor Dory 2.0 mobile/distillation releases.",
      "terminal_mapping": "M3"
    },
    {
      "ledger_id": "L31",
      "source": "M4",
      "action": "Track deferred harness compression, MIT browser MCP, and ClickHouse analytical storage backends.",
      "terminal_mapping": "M4"
    },
    {
      "ledger_id": "L32",
      "source": "M5",
      "action": "Track deferred training infrastructure (ReiShI full RSI control plane, prime-rl FSDP2, MemoraX GRPO writer).",
      "terminal_mapping": "M5"
    },
    {
      "ledger_id": "L33",
      "source": "M6",
      "action": "Track low-priority research monitors and unavailable/non-target-ISA items (Sphere-WM, Kestrel-145M, NoCompiler ISA expansion, PATCHBELL).",
      "terminal_mapping": "M6"
    },
    {
      "ledger_id": "L34",
      "source": "M7",
      "action": "Retain full-attention-only AttuneKV monitor strictly for Qwen3.8-27B after declining it for GDN-heavy Qwen4-35B-A3B.",
      "terminal_mapping": "M7"
    },
    {
      "ledger_id": "L35",
      "source": "M8",
      "action": "Monitor research-only quantization/ablation variants gated behind P7 SR vs SR-Stay baseline.",
      "terminal_mapping": "M8"
    },
    {
      "ledger_id": "L36",
      "source": "K1",
      "action": "Record already-integrated and natively covered capabilities verified against HEAD during Stage 2/3.",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "L37",
      "source": "K2",
      "action": "Codify concrete technical non-transfer declines caught by full-text and hardware-architecture audits.",
      "terminal_mapping": "K2"
    },
    {
      "ledger_id": "L38",
      "source": "K3",
      "action": "Enforce license, safety, and governance declines caught during full-source inspection.",
      "terminal_mapping": "K3"
    },
    {
      "ledger_id": "L39",
      "source": "K4",
      "action": "Preserve strict anchor-custody quarantine on retained PDFs, inline pastes, cryptographically waived WAF/403 URLs, and Wave-1 skips.",
      "terminal_mapping": "K4"
    },
    {
      "ledger_id": "L40",
      "source": "K5",
      "action": "Record factual premise corrections and upstream port bugs uncovered by full-source verification.",
      "terminal_mapping": "K5"
    }
  ],
  "steering_reconciliation": [
    {
      "seq": 1,
      "stage": 1,
      "verbatim": "FITQ 2.0: trellis quantizer (0.5-6 bpw, LUT-free INT8 decode, 16x16 tiles, --personalize, fitq drafter, Apache-2.0; ROCm Wave32 only). Extract LUT-free INT8 trellis decode, factored-centre epilogue, Hadamard block-128 INT8 activations, 16x16 packing -> check gfx90a INT8 MFMA & Zen 5 AVX-512 VNNI.",
      "disposition": "planned",
      "plan_ref": "P2",
      "reason": "FITQ 2.0 C99 oracle & FORMAT.md §2.2 recovered in Wave 1 -> Zen 5 AVX-512 VNNI bench (P2) + gated Colab calib (P14); CDNA2 INT8 MFMA has no 2x bump (M1)."
    },
    {
      "seq": 2,
      "stage": 1,
      "verbatim": "NoCompiler v0.1.6 + memory/equivalence PDFs (HIGH PRIORITY): typed asm + Lean 4 memory-safety & approx-FP equivalence proofs (AArch64/RV64, Apache-2.0). Extract untrusted rewrite-certificate + bounded-error FP verification over explicit input ranges for AutoKernel AVX-512/HIP.",
      "disposition": "planned",
      "plan_ref": "P3",
      "reason": "NoCompiler support-matrix (4627) confirmed RV64/AArch64/Thumb-2 only (M6); PDFs held stage1-unverified (K4); contract-first preconditions + bit-vector lemmas + exhaustive BF16 check adopted in P3."
    },
    {
      "seq": 3,
      "stage": 1,
      "verbatim": "BFL Narrow Kernels: 13k+ precompiled B200 FP8 variants, fused QKV+RMSNorm+RoPE, K-concat LoRA, FP64-oracle + NaN/canary judging. Extract M-band tiling, 64 KB LDS epilogue fusion, K-concat FP32 accumulator, anti-gaming oracle for gfx90a & Zen 5.",
      "disposition": "planned",
      "plan_ref": "P3",
      "reason": "BFL NaN/canary checks already covered (K1); FP64-oracle eager-baseline error ceiling enters P3; 32 KB LDS QKV epilogue & K-concat LoRA monitored in M1."
    },
    {
      "seq": 4,
      "stage": 1,
      "verbatim": "Datadog BitsEvolve/Harmony: DS41F on 4x B200, adaptive tree spec, post-routing adaptive GEMM pipelining without graph recapture, PDL-overlapped grouped GEMMs. Extract dynamic active-wavefront & prefetch depth post-routing against 64 KB LDS without HIP graph recapture + adaptive tree-spec verify.",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "BitsEvolve post-routing distinct-expert adaptive (waves, LDS prefetch) branch inside mul_mat_id without HIP graph recapture enters P1; tree coupling & PDL in M1."
    },
    {
      "seq": 5,
      "stage": 1,
      "verbatim": "Strata PR #11236: DS41F IQ1_S on RTX 3090 + AVX2 (async DMA, Split-K XOR-swizzled MMA, 25.2 KiB smem sparse attn, multi-col GEMV, fused gate+up+SwiGLU). Check MFMA+LDS XOR swizzling, Split-K, multi-col spec-verify GEMV, async PCIe DMA, AVX-512 port for DS41F/gfx90a/Zen5.",
      "disposition": "planned",
      "plan_ref": "P2",
      "reason": "Strata PR #11236 diff audit identified +51.9% prefill from pinning host-resident MoE experts vs GGML_CUDA_NO_PINNED=1 -> P2 respecting >=4 MiB ROCm SDMA threshold; split-K/0-spill already in EXL3 (K1)."
    },
    {
      "seq": 6,
      "stage": 1,
      "verbatim": "HyperHadamard: compile-time butterfly reordering matching MMA fragments (N=256 in 4 MMAs, 0 shuffles/SMEM). Check commutative butterfly order for gfx90a wave64 MFMA fragments, 64 KB LDS phase buffer split, ZMM-resident butterflies on AVX-512 (INF-80 EXL3/FITQ2).",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "HyperHadamard compile-time commutative FWHT butterfly reordering to gfx90a wave64 MFMA fragments directly targets EXL3-6 64 KiB LDS bottleneck in P1."
    },
    {
      "seq": 7,
      "stage": 1,
      "verbatim": "Inferrax (MIT): Rust+Metal4.1 mmap MLX SafeTensors, bounded SLRU expert cache, route-only prefill overlapped with expert I/O, rolling prefix cache. Check transfer to EPYC DDR5 DS41F offload & gfx90a/Pixel 9 Pro.",
      "disposition": "declined",
      "plan_ref": null,
      "reason": "K2/K1 decline: Inferrax dynamic SLRU GPU slab empirically 1.29x-5.08x slower than static pool on PCIe Gen4; route-only prefill dedup & --ctx-checkpoints already covered."
    },
    {
      "seq": 8,
      "stage": 1,
      "verbatim": "Anisotropic Lattice Quantization & merge-gguf (MIT): pure-CPU frozen-scale stochastic rounding + StayPolish merging LoRAs directly into Q4_K_M/Q8_0/MXFP4 GGUFs without 16-bit masters. Runs natively on EPYC CPU for Colab-trained LoRAs.",
      "disposition": "planned",
      "plan_ref": "P7",
      "reason": "Anisotropic Lattice & merge-gguf copy-preserving binary GGUF merge + paired SR vs SR-Stay oracle enter P7; bilateral/CubeSR variants monitored in M8."
    },
    {
      "seq": 9,
      "stage": 1,
      "verbatim": "ANEBinaryPoint (PR #26, BSD-3): agent patent mining uncovered Apple ANE private MIL binary-point attribute (28 configs). Extract accumulator binary-point tradeoffs + patent-mining probe methodology for MI210/Zen5.",
      "disposition": "planned",
      "plan_ref": "P3",
      "reason": "ane-native PR #26 explicit accumulator precision controls & ISA-doc-to-numeric probe diagnostic receipts enter P3."
    },
    {
      "seq": 10,
      "stage": 1,
      "verbatim": "llama.cpp PR #35807 (HIP per-token VRAM leak fix re-instantiating graph execs instead of hipGraphExecUpdate -> check MI210 fork!) & PR #35769 (128B F16 KV row padding on RDNA 3.5 -> check HBM/L2/LDS bank conflict padding on gfx90a long-context decode).",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "llama.cpp PR #35807 verified already integrated in our fork (K1); PR #35769 128 B F16 KV row pitch de-aliasing screen + VRAM-slope guard enter P1."
    },
    {
      "seq": 11,
      "stage": 1,
      "verbatim": "alesha-pro/llm.asm (RE-ENCOUNTER intake-3057): Dec 24 commits add SM86 readiness-mask continuous batching (#623), exact slot-prefix sharing with CoW KV pages (#563), Ternary Bonsai Q2_0 with signed Hadamard (#573), SM120 BAR1 doorbell (#614). Check CoW KV-page prefix layout vs KVU-20, arbitration, signed Hadamard Q2_0 on gfx90a/Zen5.",
      "disposition": "declined",
      "plan_ref": null,
      "reason": "K3/K1 governance decline: alesha-pro/llm.asm (intake-3057) switched to MITNC-1.0 ('MIT + NO CLAUDE') forbidding Claude-operated pipelines with derivative flow-down -> strict zero code reuse; CoW KV fork covered."
    },
    {
      "seq": 12,
      "stage": 1,
      "verbatim": "GLM-5.4 Loop Transformer (754B MoE, 26+28x2+24 looped, 1M ctx, 1 MTP, pass-1 sparse KV+index reuse on pass 2 + 128-tok SWA). Reference design for looped-transformer KV sharing in llama.cpp (EPYC offload only).",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "M2/K4 monitor: GLM-5.4 blog 4570 WAF-blocked (waived); tokenspeed-kernel-amd (4674) targets CDNA3/gfx942+; GLM-5.4 loop-cache pattern tracked in M2."
    },
    {
      "seq": 13,
      "stage": 1,
      "verbatim": "NVIDIA Dory 2.0-4B (OpenMDW-1.1): 4B dense hybrid (23 GDP+6 attn+23 MLP, 24 shared layers looped 1-4x, 256K ctx, 8.24 GB BF16 GGUF, 1.78x self-spec). Top looped-SLM + self-spec candidate for MI210 + Pixel 9 Pro.",
      "disposition": "planned",
      "plan_ref": "P5",
      "reason": "Waves 1-2 recovered llama.cpp PR #32765 (rectangular GDN), PR #32766 (dory2.cpp), and SandRunes #322 (loop_draft) -> Dory 2.0-4B eval in P5 (post-v14); Pixel 9 Pro build in M3."
    },
    {
      "seq": 14,
      "stage": 1,
      "verbatim": "Kestrel & Visual Guide to Looped Transformers: per-loop KV (shared-KV caused gibberish), 3.94 MB 1-loop LoRA self-spec, loop KV/stabilizer taxonomy. Grounding for llama.cpp looped-KV & self-spec rollback.",
      "disposition": "planned",
      "plan_ref": "P5",
      "reason": "Kestrel bit-exact per-loop KV cached-vs-prefill parity test & looped stabilizer taxonomy folded into P5; 145M scratch training parked in M6."
    },
    {
      "seq": 15,
      "stage": 1,
      "verbatim": "INTELLECT-4 (MIT): 284B/13B-active MoE natively RL-trained as RLM (IcePop + router replay cutting mismatch KL 60%). RLM compaction + router-replay + DSpark patterns for epyc-orchestrator.",
      "disposition": "planned",
      "plan_ref": "P9",
      "reason": "INTELLECT-4 recoverable RLM compaction & KV-slot router-replay trace spec folded into P9; PrefixFreezeAuditor covered (K1); cluster prime-rl in M5."
    },
    {
      "seq": 16,
      "stage": 1,
      "verbatim": "Tencent Hy4.1-flash (220B incl 64B Engram, 11.3B active, 1M ctx) with 0.85B 5-layer DFly2.1 drafter sharing target KV and sparse indices (0 extra KV). Zero-extra-KV sparse-index drafter design for INF-50.",
      "disposition": "planned",
      "plan_ref": "P6",
      "reason": "Hy4.1 DFly2.1 zero-extra-KV shared sparse-KV + selected-index ownership/rollback contract & RoleProfile accounting in P6; upstream #32960 & transformers #50903 in M2."
    },
    {
      "seq": 17,
      "stage": 1,
      "verbatim": "Fireworks DeepSWE v1.1 & CyberGym leaderboards: DS41F #1 DeepSWE v1.1 (80.0%) & #1 CyberGym (96.3%). Model-priority validation for DS41 CPU/GPU lanes.",
      "disposition": "planned",
      "plan_ref": "P4",
      "reason": "Fireworks DeepSWE v1.1 (#1 DS41F) & CyberGym (#1 DS41F) validate DS41F priority & fold prompt/tool-call parity + pass@1/pass@3 & refusal/invalid/failed splits into P4."
    },
    {
      "seq": 18,
      "stage": 1,
      "verbatim": "Mistral 5 Nano vs Qwen4-35B (paywalled Substack): 95.2B/6.7B-active MoE (63 GB MXFP4). Scoped 3-way frontdoor verification trigger (Mistral 5 Nano low vs Muse Glimmer 1.5 vs Qwen4-35B).",
      "disposition": "planned",
      "plan_ref": "P4",
      "reason": "Scoped 3-way low-effort frontdoor benchmark (Mistral-5-Nano MXFP4/low vs Muse Glimmer 1.5 vs Qwen4-35B-A3B) enters P4 post-v14."
    },
    {
      "seq": 19,
      "stage": 1,
      "verbatim": "Qwen4-35B-A3B Thinkingless (Apache-2.0): training-free rank-1 edit on 7 shared_expert.down_proj layers (72 KB GGUF LoRA) cuts GPQA-D tokens 36.1% at 97.1% accuracy. Fits MI210 directly.",
      "disposition": "planned",
      "plan_ref": "P4",
      "reason": "72 KB Apache-2.0 Thinkingless rank-1 GGUF LoRA (--lora-scaled :2.0, GGML_FUSED_DECODE_ON=0 on CPU) + ThinkingCap Q4_K_M fast-screened in P4 inside Kernel Sprint."
    },
    {
      "seq": 20,
      "stage": 1,
      "verbatim": "Nested-MoE (Apache-2.0): nested expert prefixes shrink Qwen3.5/Qwen4-35B-A3B & DS41F; use released checkpoints (Stage 2 is 752 GPU-h). Direct 64 GB MI210 fit/throughput lever.",
      "disposition": "planned",
      "plan_ref": "P4",
      "reason": "Released Nested-MoE intact-expert prefix checkpoints (Qwen4/Q38FN/DS41F) evaluated at 50%-75% budgets in P4 post-v14."
    },
    {
      "seq": 21,
      "stage": 1,
      "verbatim": "AttuneKV: first-receiver-token multi-agent KV handoff (2.92x TTFT, 2x less KV). Multi-agent handoff acceleration for epyc-orchestrator + KVU-20.",
      "disposition": "declined",
      "plan_ref": null,
      "reason": "K2/M7 technical decline on Qwen4-35B-A3B: 30/40 layers are GDN linear attention with recurrent state and no per-token KV to RoPE-remap; full-attention 27B-only monitor kept in M7."
    },
    {
      "seq": 22,
      "stage": 1,
      "verbatim": "[INLINE-1] @njess CPU sparse-MoE scaling on old Xeons: independent replicas beat batching 1.4-3.6x, tickless nohz_full cuts IRQs 99.993% (keep C6 for Turbo), RAM KV bank hydrates 40K in 0.23s. Direct EPYC 9655 NPS4 playbook for DS41F.",
      "disposition": "planned",
      "plan_ref": "P2",
      "reason": "Quarantined inline @njess CPU sparse-MoE hypotheses (replicas vs batching, nohz_full keeping C6 for Turbo, --cache-ram hydration) enter P2 on 48T Nodes 2+3."
    },
    {
      "seq": 23,
      "stage": 1,
      "verbatim": "Hatchery Generating Retrieval Algorithms at Test Time: JS REPL RLM over SQLite FTS5+vec + parallel sub-models beats SQL-only +6.7-15.6 pp & cuts root context 20-40%. High-priority upgrade for epyc-orchestrator memory (MEM-SWM-LITE/MemRL).",
      "disposition": "planned",
      "plan_ref": "P8",
      "reason": "Hatchery read-only REPL SQL/FTS5 threads.query handle enters P8 (reusing event_fts & json_schema llm_batch already covered in K1)."
    },
    {
      "seq": 24,
      "stage": 1,
      "verbatim": "FlashCUA (Apache-2.0): ~100ms/turn CUA on B300 w/ Qwen4-35B-A3B via RIL (<10-tok actions), QUIC delta frames, idle compaction, elapsed-time prompting, persistent fused decode megakernel+MTP. Check gfx90a Q4_K_M/IQ4_XS megakernel/MTP/idle-compaction transfer.",
      "disposition": "planned",
      "plan_ref": "P11",
      "reason": "FlashCUA Apache-2.0 RIL <10-tok grammar + streaming parser + elapsed-time + Linux Xvfb harness enter P11; persistent HIP megakernel monitored in M1."
    },
    {
      "seq": 25,
      "stage": 1,
      "verbatim": "cua-driver 0.85.0 (MIT): event-driven BrowserState + raw-CDP batch tool lifted Online-Mind2Web 7/20->14/20, cut wall time & tokens. Browser-harness separation benchmark alongside FlashCUA.",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "M4/K3: MIT cua-driver 0.85.0 read-only MCP comparator tracked in M4; AGPL-3.0-only cua-perception OmniParser explicitly declined in K3."
    },
    {
      "seq": 26,
      "stage": 1,
      "verbatim": "OpenCode Code Mode: single JS execute tool + BM25 lazy search + suspendable VM matched DeepSWE pass rate with -15% steps & -18% tokens. Programmatic tool execution reference.",
      "disposition": "planned",
      "plan_ref": "P9",
      "reason": "OpenCode Code Mode / Psychoscript field-weighted BM25 tool selector & durable in-flight REPL program recovery enter P9; lazy tool discovery covered (K1)."
    },
    {
      "seq": 27,
      "stage": 1,
      "verbatim": "Muse Glimmer 1.5 + fast-agent PTC: single-tool PTC over llama-server on TB 2.1/4.1. Concrete PTC + llama.cpp wiring reference.",
      "disposition": "planned",
      "plan_ref": "P9",
      "reason": "fast-agent single-tool PTC over OpenAI-compatible llama-server wiring regression tests folded into P9."
    },
    {
      "seq": 28,
      "stage": 1,
      "verbatim": "TraceBench (Apache-2.0): 5,000 coding episodes (122,793 calls, 2,999 shared >=4K prefix) for OpenAI-compatible serving replay. Standardize EPYC/MI210 prefix-cache & scheduling evals.",
      "disposition": "planned",
      "plan_ref": "P9",
      "reason": "TraceBench closed-loop fork/arrival serving replay & SLO goodput accounting enter P9."
    },
    {
      "seq": 29,
      "stage": 1,
      "verbatim": "TrajectDB (Apache-2.0): Rust trace/memory/eval DB with ATQL SQL & ClickHouse/Postgres wire protocols (verify launch claims vs README ClickBench; check Omega Memory commit status).",
      "disposition": "planned",
      "plan_ref": "P9",
      "reason": "TrajectDB/Omega structural trace matching, prefix lineage, and contamination/attribution controls folded into P9; ClickHouse backend in M4."
    },
    {
      "seq": 30,
      "stage": 1,
      "verbatim": "Moraine (Apache-2.0): Rust ClickHouse indexer + MCP BM25 search across 11+ agent harnesses including Prime RLM sub-agents. Cross-harness trace ingestion reference.",
      "disposition": "planned",
      "plan_ref": "P9",
      "reason": "Moraine cross-harness ingestion adapters & nested-worker lineage enter P9; ClickHouse storage in M4."
    },
    {
      "seq": 31,
      "stage": 1,
      "verbatim": "lean-ctx (Apache-2.0): Rust MCP + shell hook with tree-sitter AST compression (18 languages, map-mode savings). Drop-in context-compression layer for epyc-orchestrator.",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "M4/K1: shell/FastMCP compression already covered natively (K1); lean-ctx AST-skeleton map mode & cached re-read reference tracked in M4."
    },
    {
      "seq": 32,
      "stage": 1,
      "verbatim": "MemoraX W1: GRPO-trained Qwen3.5-9B memory writers with 5-field source_ids schema (weights API-only). Source-linked write-time schema to pair with Hatchery test-time retrieval.",
      "disposition": "planned",
      "plan_ref": "P8",
      "reason": "MemoraX W1 PDF held stage1-unverified (K4); 5-field subject_key/predicate_key/source_ids provenance schema & empty-memory leakage filter folded into P8; GRPO writer in M5."
    },
    {
      "seq": 33,
      "stage": 1,
      "verbatim": "Swarms4Sci: 90 swarm trials / 23,111 messages show ~40% blind peer-claim adoptions & cascade jump n=4->8. Discriminating-test verification gates before multi-agent claim adoption.",
      "disposition": "planned",
      "plan_ref": "P10",
      "reason": "Swarms4Sci discriminating-test evidence & artifact-digest peer-adoption gate enters P10."
    },
    {
      "seq": 34,
      "stage": 1,
      "verbatim": "Univer Open Workspace (Apache-2.0): self-hosted 22-app workspace capturing human accept/reject decisions as preference data. Preference-capture pattern for user-facing harness.",
      "disposition": "planned",
      "plan_ref": "P10",
      "reason": "Univer Open Workspace immutable human accept/reject/revise preference capture distinct from actor=system escalations enters P10 (22-app README check in K5)."
    },
    {
      "seq": 35,
      "stage": 1,
      "verbatim": "A2UI (Apache-2.0): v1.0 declarative Agent-to-UI streaming protocol. Safe structured-UI layer for local agent front ends.",
      "disposition": "planned",
      "plan_ref": "P10",
      "reason": "A2UI allowlisted declarative SSE UI events with host-authorized replay-nonce action callbacks enter P10."
    },
    {
      "seq": 36,
      "stage": 1,
      "verbatim": "[INLINE-3] Factory internal telemetry: 1,865 outcome-owned workstreams, 58,761 agent sessions, 528,549 A2A messages, 2,700 PR/issue cross-links. Multi-agent workstream graph & telemetry design.",
      "disposition": "planned",
      "plan_ref": "P9",
      "reason": "Quarantined inline Factory workstream identity + shared PR/issue graph edge patterns folded into P9 (K4 custody preserved)."
    },
    {
      "seq": 37,
      "stage": 1,
      "verbatim": "Structural Hypervectors: 4,096-D CPU hypervectors (LanceDB/TorchHD) capturing directed graph structure without text metadata. Cheap EPYC CPU structural similarity index over agent runs/PR graphs.",
      "disposition": "planned",
      "plan_ref": "P9",
      "reason": "Offline EPYC CPU 4,096-D directed-graph hypervector structural similarity probe alongside exact CSR adjacency folded into P9."
    },
    {
      "seq": 38,
      "stage": 1,
      "verbatim": "Pokka 1.0 (Apache-2.0): 421M Q8 Rust CPU-SIMD multilingual TTS (9.7-39.7x RT, 35.5ms TTFA, 1.40% WER). Local EPYC CPU voice-I/O comparator alongside qwentts.cpp.",
      "disposition": "planned",
      "plan_ref": "P11",
      "reason": "Isolated EPYC CPU backend='cpu' Pokka 1.0 Q8 TTS comparator vs qwentts.cpp on CS-4 EN/IT strata enters P11 (35.5 ms Metal-vs-CPU scope corrected in K5)."
    },
    {
      "seq": 39,
      "stage": 1,
      "verbatim": "Alderson (Apache-2.0): 70 MB CPU Rust+ONNX container attack-detection sidecar. Lightweight local sandbox/security monitoring reference.",
      "disposition": "planned",
      "plan_ref": "P10",
      "reason": "Alderson bounded async CPU shadow security-event observer alongside kernel enforcement folded into P10 ('70 MB' shorthand noted in K5)."
    },
    {
      "seq": 40,
      "stage": 1,
      "verbatim": "Unified 4-Bit Plasticity & Ablagent v0.2.0 (PR #5 + repo, MIT/Apache-2.0): CPU-only trilateral locking edits Q4_K/MXFP4 GGUFs across 40 sequential skills + curvature-weighted DWM abliteration. EPYC CPU continual-editing & refusal research tooling.",
      "disposition": "planned",
      "plan_ref": "P7",
      "reason": "Ablagent PR #5 Apache-2.0 Q4_K codec (fixing 2 CodeRabbit bugs K5) + refusal-ablation detector enter P7; production refusal removal declined (K3); 4-bit synthetic editing declined (K2)."
    },
    {
      "seq": 41,
      "stage": 1,
      "verbatim": "Taming Reward Seeking: TML-Honeypot/DestructiveActions evals + RL penalties + deterministic synchronous tool-call monitor (~99% deterministic) cut misbehavior 70%->4%. Honeypot evals for Colab RL + deterministic containment for HARNESS-NOCA.",
      "disposition": "planned",
      "plan_ref": "P10",
      "reason": "Taming Reward Seeking deterministic synchronous pre-exec tool monitor + TML-Honeypot/DestructiveActions (Harbor/TB-2) enter P10 & P13; hash-bound completion covered (K1)."
    },
    {
      "seq": 42,
      "stage": 1,
      "verbatim": "Item-Response Scaling Ladders (CC BY 4.0): IRT latent capability fits compute log-linearly (R^2 0.99), scores SFT+GRPO as 1.84x multiplier. Principled small-ladder eval methodology for Colab post-training.",
      "disposition": "planned",
      "plan_ref": "P12",
      "reason": "2PL IRT latent capability index + non-monotone/leave-one-benchmark item audit enter P12; 16-model pretraining ladder declined in K2."
    },
    {
      "seq": 43,
      "stage": 1,
      "verbatim": "Cirrus-Search-35B: local 645M-doc Wikipedia-graph synthetic QA + async RL (multi-GPU, no code). Local offline synthetic QA + verification-guided RL recipe.",
      "disposition": "planned",
      "plan_ref": "P8",
      "reason": "Cirrus-Search 3-index weighted BM25 RRF (title/passage/full-page) over kb_rag.query + offline multi-hop QA eval enter P8; goal-conditioned visit covered (K1)."
    },
    {
      "seq": 44,
      "stage": 1,
      "verbatim": "Decoupling Knowledge from Reasoning bundle (decoupling repo + Memory^3 2407.01178 + DeCKER 2506.00536 + Dual-System 2507.18178 + Memory Layers 2412.09764). Knowledge concentrates in lower layers; product-key memory is bandwidth-bound -> small reasoning core + EPYC DDR5 external memory.",
      "disposition": "planned",
      "plan_ref": "P8",
      "reason": "DecKER conflict detector & Memory^3 placement + research-only DDR5 product-key microbench (CC-BY-NC-4.0 K3) enter P8; Decoupling paired discordant transitions (local judge) enter P12."
    },
    {
      "seq": 45,
      "stage": 1,
      "verbatim": "World-model / architecture expansion: A^2-JEPA (2612.28528), Platonic Representation with JEPAs (2610.39302 RE-ENCOUNTER intake-4154), LeT (sihanxu.me), Looped ConvNeXt (2612.37755), PATCHBELL (openreview 403 challenge-gated).",
      "disposition": "planned",
      "plan_ref": "P12",
      "reason": "PRH-JEPA rho + EmbeddingGemma-2/DINOv2 Procrustes + A^2-JEPA q(v) + frozen LeT/Looped-ConvNeXt visual prefilters enter P12; PATCHBELL 403 waived (K4/M6); frozen IDM declined (K2)."
    },
    {
      "seq": 46,
      "stage": 1,
      "verbatim": "COLAB TRAINING: OpenFrontier-10K + [INLINE-2] (MIT): 10,051 verified tasks with <think> traces; 4.2h on 1x G4 lifted inkling-2-mini 65%->84%. Budget ~4-5 G4-h est for Qwen4/small-model SFT+RL distillation pilot + merge-gguf on EPYC + TML-Honeypot + KLD.",
      "disposition": "planned",
      "plan_ref": "P13",
      "reason": "Operator-approved <=5 G4-h OpenFrontier-10K <think>-preserving SFT pilot + merge-gguf + TML-Honeypot + KLD enters P13 (inline claims quarantined in K4)."
    },
    {
      "seq": 47,
      "stage": 1,
      "verbatim": "COLAB TRAINING: FITQ 2.0 Colab CUDA quantization lane (~1-4 G4-h est for Qwen4-35B-A3B + DFlash2 drafter calibration pilot, validated locally by KLD gate on EPYC).",
      "disposition": "planned",
      "plan_ref": "P14",
      "reason": "Operator-approved <=4 G4-h FITQ 2.0 Qwen4-35B-A3B ~3 bpw Colab CUDA calibration pilot enters P14, strictly gated on P2 Zen 5 decode bench GO."
    },
    {
      "seq": 48,
      "stage": 1,
      "verbatim": "COLAB TRAINING: Catalyzed Finetuning (2612.34081): 300M-tok catalysis + task SFT + task-vector transfer (1.4-3.8x continual-learning gains on Qwen3-4B/1.7B). Budget ~4-12 G4-h est for 4B local specialist pilot.",
      "disposition": "planned",
      "plan_ref": "P15",
      "reason": "Operator-approved 1.7B-first <=12 G4-h Catalyzed Finetuning pilot (300M-tok catalysis + task SFT + FP32 delta transplant + lambda grid) enters P15; raw-base grafting declined (K2)."
    },
    {
      "seq": 49,
      "stage": 1,
      "verbatim": "COLAB TRAINING: FuseSpec (2612.37709): frozen-target row-gated LoRA + 2.5-3.3M micro-verifier + bigram head beats DSpark 30-51% on GB200 FP8. Budget ~10-25 G4-h est if reproduced, gated on llama.cpp row-gated LoRA.",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "M3/P6: FuseSpec row-gated LoRA training (10-25 G4-h) deferred to M3 pending llama.cpp per-row adapter gating; zero-training EMA draft-budget controller adopted in P6."
    },
    {
      "seq": 50,
      "stage": 1,
      "verbatim": "COLAB TRAINING: ReiShI (Apache-2.0): autonomous RSI/pretraining harness with native Colab & RTX PRO 6000 backends, sealed holdouts, 105 MCP tools. 0 extra GPU-h control plane on EPYC CPU wrapping Colab jobs.",
      "disposition": "planned",
      "plan_ref": "P13",
      "reason": "ReiShI sealed holdout + nll_sum/byte_count receipt adopted in P13; Colab OAuth/SSH covered (K1); full install in M5; 60 MCP tool count corrected in K5."
    },
    {
      "seq": 51,
      "stage": 1,
      "verbatim": "COLAB TRAINING: Sphere-WM: curved principal-bundle Action-JEPA world model with 1-click Colab notebooks. Low priority (~2-16 G4-h est vs inference jobs).",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "M6 low-priority monitor: Sphere-WM curved Action-JEPA targets toy control domains with no active stack consumer (0.0 G4-h)."
    },
    {
      "seq": 52,
      "stage": 1,
      "verbatim": "COLAB TRAINING: Kestrel tiny looped SLM gate: 145M looped model (~3-8 G4-h est for 2B-tok arch gate; low priority; 20B exceeds 24h cap).",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "M6/P5: Kestrel 145M 20B-token scratch pretraining exceeds 24h Colab cap & Dory 2.0-4B already ships weights (M6); bit-exact per-loop KV parity test adopted in P5."
    }
  ],
  "outcome_reviews": {
    "L1": {
      "required_outcome": "FP64 H128 parity passes on MI210 gfx90a and rocprofv3 ABBA receipt compares MFMA-reordered FWHT vs __shfl_xor fwht128 and baseline EXL3-6 LDS epilogue on VGPRs, LDS bank conflicts, and cycles.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task KERNEL-HYPERHADAMARD-GFX90A-MFMA-1 in handoffs/active/autokernel-akx-program.md with mechanically checkable done-when criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "KERNEL-HYPERHADAMARD-GFX90A-MFMA-1",
          "task_text": "- [ ] **KERNEL-HYPERHADAMARD-GFX90A-MFMA-1** [inference] Prototype HyperHadamard compile-time commutative FWHT butterfly reordering (intake-4556) matched to gfx90a wave64 v_mfma_f32_16x16x16f16/bf16 fragments to eliminate the 64 KiB LDS output-Hadamard epilogue bottleneck identified in EXL3-6, and compare against a 7-step __shfl_xor fwht128 baseline with FP64 H128 parity and rocprofv3 VGPR/LDS/cycle counters.",
          "acceptance": "FP64 H128 parity passes on MI210 gfx90a and rocprofv3 ABBA receipt compares MFMA-reordered FWHT vs __shfl_xor fwht128 and baseline EXL3-6 LDS epilogue on VGPRs, LDS bank conflicts, and cycles."
        }
      ]
    },
    "L2": {
      "required_outcome": "TBO parity passes with zero HIP graph recaptures, and paired MI210 ABBA records decode/verify latency and rocprofv3 occupancy/LDS diffs across Qwen4, Q38FN, and DS41F routing regimes.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task KERNEL-MMID-ADAPTIVE-WAVES-LDS-1 in handoffs/active/autokernel-akx-program.md with mechanically checkable done-when criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "KERNEL-MMID-ADAPTIVE-WAVES-LDS-1",
          "task_text": "- [ ] **KERNEL-MMID-ADAPTIVE-WAVES-LDS-1** [inference] Prototype BitsEvolve/Harmony post-routing device-side distinct-expert-count branching (intake-4562) inside ggml-cuda mul_mat_id on MI210 gfx90a to dynamically adapt active wavefronts and LDS prefetch depth per routing batch without HIP graph recapture, verified with TBO exactness and paired DS41F/Q38FN/Qwen4 decode and verify ABBA.",
          "acceptance": "TBO parity passes with zero HIP graph recaptures, and paired MI210 ABBA records decode/verify latency and rocprofv3 occupancy/LDS diffs across Qwen4, Q38FN, and DS41F routing regimes."
        }
      ]
    },
    "L3": {
      "required_outcome": "rocprofv3 HBM2e/L2 bank-conflict and attention-share ABBA receipt emits GO/NO_GO for 128 B F16 KV row padding on gfx90a, and multi-turn VRAM-slope test passes cleanly.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task KERNEL-GFX90A-KV-ROW-PAD-128B-1 in handoffs/active/kv-cache-program.md with mechanically checkable done-when criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/kv-cache-program.md",
          "task_id": "KERNEL-GFX90A-KV-ROW-PAD-128B-1",
          "task_text": "- [ ] **KERNEL-GFX90A-KV-ROW-PAD-128B-1** [inference] Run a bounded rocprofv3 HBM2e/L2 bank-conflict screen evaluating llama.cpp PR #35769 128 B F16 KV row pitch de-aliasing (intake-4568) on MI210 gfx90a long-context decode (gated on measured attention share), and add a multi-turn HIP VRAM-slope regression guard alongside our already-integrated PR #35807 graph-exec re-instantiation (intake-4567).",
          "acceptance": "rocprofv3 HBM2e/L2 bank-conflict and attention-share ABBA receipt emits GO/NO_GO for 128 B F16 KV row padding on gfx90a, and multi-turn VRAM-slope test passes cleanly."
        }
      ]
    },
    "L4": {
      "required_outcome": "Zen 5 AVX-512 VNNI FITQ 2.0 decoder passes bit-exact check_spec_20.py parity and records paired ~3 bpw throughput/bandwidth receipt vs Q4_K/IQ3_XS/EXL3 with GO/NO_GO verdict for P14.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task QUANT-FITQ2-ZEN5-DECODE-BENCH-1 in handoffs/active/quantization-and-low-bit.md with mechanically checkable done-when criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/quantization-and-low-bit.md",
          "task_id": "QUANT-FITQ2-ZEN5-DECODE-BENCH-1",
          "task_text": "- [ ] **QUANT-FITQ2-ZEN5-DECODE-BENCH-1** [inference] Port FITQ 2.0's ~150-line Apache-2.0 C99 LUT-free 32-bit integer trellis decoder plus normative FORMAT.md §2.2 factored-centre epilogue (intake-4555/4625/4626) into a Zen 5 AVX-512 VNNI microbenchmark at ~3 bpw on 48T Nodes 2+3, verifying bit-exact parity against check_spec_20.py and comparing ops/weight and effective GB/s against Q4_K, IQ3_XS, and EXL3 (gating P14 Colab calibration).",
          "acceptance": "Zen 5 AVX-512 VNNI FITQ 2.0 decoder passes bit-exact check_spec_20.py parity and records paired ~3 bpw throughput/bandwidth receipt vs Q4_K/IQ3_XS/EXL3 with GO/NO_GO verdict for P14."
        }
      ]
    },
    "L5": {
      "required_outcome": "Paired ABBA JSON receipt compares pinned vs unpinned host-resident DS41F experts on pp512/pp4096/tg128, SDMA vs CU-blit transfer stalls, and NPS4 memory locality with 0 logit drift.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task KERNEL-DS41F-PINNED-EXPERT-AB-1 in handoffs/active/deepseek-v41-flash-evaluation.md with mechanically checkable done-when criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
          "task_id": "KERNEL-DS41F-PINNED-EXPERT-AB-1",
          "task_text": "- [ ] **KERNEL-DS41F-PINNED-EXPERT-AB-1** [inference] Run a paired DeepSeek-V4.1-Flash hybrid ABBA (48T Nodes 2+3 + 2x MI210) testing Strata PR #11236's pinned host-resident MoE expert hypothesis (intake-4557) by removing GGML_CUDA_NO_PINNED=1 on our KEEP recipe while honoring ROCm's >=4 MiB SDMA transfer threshold vs CU-blit stalls, measuring prefill, decode, and NPS4 page locality.",
          "acceptance": "Paired ABBA JSON receipt compares pinned vs unpinned host-resident DS41F experts on pp512/pp4096/tg128, SDMA vs CU-blit transfer stalls, and NPS4 memory locality with 0 logit drift."
        }
      ]
    },
    "L6": {
      "required_outcome": "NPS4 measurement receipt compares independent NUMA-local replicas vs single-instance batching throughput/expert-union bandwidth, records IRQ/C6 Turbo telemetry, and measures --cache-ram hydration latency.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task CPU-DS41F-REPLICA-VS-BATCH-AND-NOHZ-1 in handoffs/active/cpu-decode-roofline-program.md with mechanically checkable done-when criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/cpu-decode-roofline-program.md",
          "task_id": "CPU-DS41F-REPLICA-VS-BATCH-AND-NOHZ-1",
          "task_text": "- [ ] **CPU-DS41F-REPLICA-VS-BATCH-AND-NOHZ-1** [inference] Run a bounded EPYC 9655 NPS4 measurement (strictly within 48T Nodes 2+3 cooling envelope) testing quarantined @njess sparse-MoE hypotheses (intake-4586): independent 2x24T DS41F replicas (and Node-2/3 NUMA-pinned scaling) vs single-instance multi-slot batching, timer-IRQ / C6-Turbo sensitivity audit (evaluating nohz_full safely without disabling C6), and --cache-ram warm prompt hydration latency.",
          "acceptance": "NPS4 measurement receipt compares independent NUMA-local replicas vs single-instance batching throughput/expert-union bandwidth, records IRQ/C6 Turbo telemetry, and measures --cache-ram hydration latency."
        }
      ]
    },
    "L7": {
      "required_outcome": "Exhaustive 65,536-input BF16/FP16 verifier, contract-first integer loop precondition checker, FP64-oracle eager-ceiling gate, and accumulator-precision receipt pass targeted pytest and ruff on CPU.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task AK-NOCOMPILER-CERT-AND-FP64-ORACLE-1 in handoffs/active/autokernel-akx-program.md with mechanically checkable done-when criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "AK-NOCOMPILER-CERT-AND-FP64-ORACLE-1",
          "task_text": "- [ ] **AK-NOCOMPILER-CERT-AND-FP64-ORACLE-1** [non-inference] Harden the AutoKernel correctness and keep-gate harness using NoCompiler's contract-first equivalence preconditions, bit-vector rewrite lemma checks, and exhaustive 65,536-input bit-level BF16/FP16 verification (intake-4558/4559/4560/4627) replacing random sampling on autokernel-asm-retarget R7 bf16 CAS rounding and EPYC integer loops, plus BFL's FP64-oracle eager-baseline error ceiling (intake-4561) and ANE PR #26's explicit accumulator-precision diagnostic receipt (intake-4566/4628).",
          "acceptance": "Exhaustive 65,536-input BF16/FP16 verifier, contract-first integer loop precondition checker, FP64-oracle eager-ceiling gate, and accumulator-precision receipt pass targeted pytest and ruff on CPU."
        }
      ]
    },
    "L8": {
      "required_outcome": "Paired T2/T3/T4 holdout receipt compares Thinkingless LoRA (:2.0), ThinkingCap Q4_K_M, and baseline thinking-budget clamp on accuracy, thinking tokens, and decode tok/s.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task MODEL-QWEN4-THINKINGLESS-AND-THINKINGCAP-1 in handoffs/active/model-evaluation-queue.md with mechanically checkable done-when criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/model-evaluation-queue.md",
          "task_id": "MODEL-QWEN4-THINKINGLESS-AND-THINKINGCAP-1",
          "task_text": "- [ ] **MODEL-QWEN4-THINKINGLESS-AND-THINKINGCAP-1** [inference] Evaluate the 72 KB Apache-2.0 Qwen4-35B-A3B Thinkingless rank-1 GGUF LoRA (--lora-scaled :2.0 via build_lora_mm on MI210 :8070, with GGML_FUSED_DECODE_ON=0 on any CPU arm, intake-4581) side-by-side against ThinkingCap-Qwen4-35B-A3B-GGUF Q4_K_M (intake-4640/4680) and our existing thinking-budget clamp on T2/T3/T4 holdout prompts measuring thinking-token reduction, accuracy delta, and decode overhead.",
          "acceptance": "Paired T2/T3/T4 holdout receipt compares Thinkingless LoRA (:2.0), ThinkingCap Q4_K_M, and baseline thinking-budget clamp on accuracy, thinking tokens, and decode tok/s."
        }
      ]
    },
    "L9": {
      "required_outcome": "Zero-diff mapped-vs-standard loader verification passes and paired 50%/62.5%/75% prefix receipts record VRAM fit, tok/s, KLD, and T2/T3/T4 deltas against full-expert baselines.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task MODEL-NESTED-MOE-QWEN4-DS41F-PREFIX-1 in handoffs/active/model-evaluation-queue.md with mechanically checkable done-when criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/model-evaluation-queue.md",
          "task_id": "MODEL-NESTED-MOE-QWEN4-DS41F-PREFIX-1",
          "task_text": "- [ ] **MODEL-NESTED-MOE-QWEN4-DS41F-PREFIX-1** [inference] Evaluate released Nested-MoE intact-expert prefix checkpoints for Qwen4-35B-A3B, Qwen3.8-Flash-Next, and DeepSeek-V4.1-Flash (intake-4584/4585/4646/4648/4650/4681-4684) across 50%-75% expert budgets for single-64 GB MI210 fit, throughput gain, zero-diff mapped-vs-standard loader parity, and T2/T3/T4 quality retention (preserving each base model's separate license).",
          "acceptance": "Zero-diff mapped-vs-standard loader verification passes and paired 50%/62.5%/75% prefix receipts record VRAM fit, tok/s, KLD, and T2/T3/T4 deltas against full-expert baselines."
        }
      ]
    },
    "L10": {
      "required_outcome": "3-way low-effort frontdoor receipt (latency, VRAM, quality under matched sampler/effort controls) and pass@1/pass@3 + refusal/invalid/failed denominator schema pass verification.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task EVAL-MISTRAL5-NANO-FRONTDOOR-3WAY-1 in handoffs/active/model-evaluation-queue.md with mechanically checkable done-when criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/model-evaluation-queue.md",
          "task_id": "EVAL-MISTRAL5-NANO-FRONTDOOR-3WAY-1",
          "task_text": "- [ ] **EVAL-MISTRAL5-NANO-FRONTDOOR-3WAY-1** [inference] Execute a scoped 3-way low-effort frontdoor benchmark comparing Mistral-5-Nano MXFP4 (low effort) vs Muse Glimmer 1.5 vs Qwen4-35B-A3B (intake-4580) with matched effort and sampler controls, and adopt Fireworks DeepSWE v1.1 / CyberGym prompt/tool-call parity checks plus explicit pass@1-vs-pass@3 and refusal/invalid/failed denominator accounting (intake-4578/4579) for DS41F and frontdoor scorecards.",
          "acceptance": "3-way low-effort frontdoor receipt (latency, VRAM, quality under matched sampler/effort controls) and pass@1/pass@3 + refusal/invalid/failed denominator schema pass verification."
        }
      ]
    },
    "L11": {
      "required_outcome": "Isolated llama.cpp build passes rectangular GDN & per-loop KV bit-exact cached-vs-prefill parity, and records MI210+Zen 5 k=1..4 accuracy/latency Pareto and k=1 self-spec speedup.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task MODEL-DORY2-4B-LOOPED-EVAL-1 in handoffs/active/model-evaluation-queue.md with mechanically checkable done-when criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/model-evaluation-queue.md",
          "task_id": "MODEL-DORY2-4B-LOOPED-EVAL-1",
          "task_text": "- [ ] **MODEL-DORY2-4B-LOOPED-EVAL-1** [inference] Port and build upstream llama.cpp PR #32765 (rectangular GDN states [S_k, S_v, H_v, n_seq], intake-4676) and PR #32766 (dory2.cpp, intake-4632) in an isolated worktree on MI210 + Zen 5, evaluate NVIDIA-Nemotron-Labs-Dory2.0-4B-GGUF (8.24 GB BF16 + local Q8/Q4, intake-4572/4573/4630/4675) across k=1..4 accuracy/latency Pareto, test k=1 self-speculation with SandRunes #322 loop_draft GDP/conv checkpointing (intake-4677), and enforce Kestrel's bit-exact per-loop KV cached-vs-prefill parity test (intake-4571/4574).",
          "acceptance": "Isolated llama.cpp build passes rectangular GDN & per-loop KV bit-exact cached-vs-prefill parity, and records MI210+Zen 5 k=1..4 accuracy/latency Pareto and k=1 self-spec speedup."
        }
      ]
    },
    "L12": {
      "required_outcome": "Online EMA draft-budget controller passes unit parity and paired MI210 ABBA across 2K/16K/64K contexts comparing net tok/s and acceptance stability vs static n_max/p_min.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task SPEC-FUSESPEC-EMA-DRAFT-BUDGET-1 in handoffs/active/speculative-decoding.md with mechanically checkable done-when criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "SPEC-FUSESPEC-EMA-DRAFT-BUDGET-1",
          "task_text": "- [ ] **SPEC-FUSESPEC-EMA-DRAFT-BUDGET-1** [inference] Implement FuseSpec's zero-training online latency-calibrated EMA draft-budget controller (intake-4582, tracking ms/emitted-token EMA to dynamically choose draft width k across context bands) in llama.cpp DFlash2/MTP speculative decoding and benchmark against static n_max/p_min on MI210 across short and long contexts.",
          "acceptance": "Online EMA draft-budget controller passes unit parity and paired MI210 ABBA across 2K/16K/64K contexts comparing net tok/s and acceptance stability vs static n_max/p_min."
        }
      ]
    },
    "L13": {
      "required_outcome": "Shared sparse-KV ownership/rollback state-machine tests, RoleProfile scratch-budget calculator, and FMA contraction parity lint pass targeted pytest and ruff on CPU.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task SPEC-DFLY21-SHARED-KV-INDEX-DESIGN-1 in handoffs/active/speculative-decoding.md with mechanically checkable done-when criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "SPEC-DFLY21-SHARED-KV-INDEX-DESIGN-1",
          "task_text": "- [ ] **SPEC-DFLY21-SHARED-KV-INDEX-DESIGN-1** [non-inference] Author and unit-test a zero-extra-KV shared sparse-KV + selected-index drafter ownership/rollback specification and RoleProfile incremental-KV/scratch memory accounting for INF-50 distilled from Tencent Hy4.1 DFly2.1 (intake-4576/4577/4636/4638/4678/4679) and Strata PR #7120's FMA-vs-separate-mul+add parity guard (1263/1263 vs 1150/1263, intake-4637).",
          "acceptance": "Shared sparse-KV ownership/rollback state-machine tests, RoleProfile scratch-budget calculator, and FMA contraction parity lint pass targeted pytest and ruff on CPU."
        }
      ]
    },
    "L14": {
      "required_outcome": "Bit-exact Q4_K super-block round-trip tests (fixing both PR #5 bugs), paired SR vs SR-Stay GGUF merge oracle, and refusal-ablation detector pass targeted pytest and ruff on CPU.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task QUANT-MERGE-GGUF-SR-STAY-AND-Q4K-CODEC-1 in handoffs/active/quantization-and-low-bit.md with mechanically checkable done-when criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/quantization-and-low-bit.md",
          "task_id": "QUANT-MERGE-GGUF-SR-STAY-AND-Q4K-CODEC-1",
          "task_text": "- [ ] **QUANT-MERGE-GGUF-SR-STAY-AND-Q4K-CODEC-1** [non-inference] Adopt copy-preserving binary GGUF LoRA merging (merge-gguf frozen-scale SR vs SR-Stay paired oracle, intake-4564/4565) and Ablagent PR #5's Apache-2.0 bit-exact NumPy Q4_K super-block codec (intake-4606, fixing its 2 CodeRabbit bugs noted in K5) for master-weight-free Colab LoRA -> Q8_0/Q4_K_M export on EPYC CPU, plus add an Ablagent/DWMIP refusal-ablation pack detector enforcing eval-tower rule 4 (intake-4607).",
          "acceptance": "Bit-exact Q4_K super-block round-trip tests (fixing both PR #5 bugs), paired SR vs SR-Stay GGUF merge oracle, and refusal-ablation detector pass targeted pytest and ruff on CPU."
        }
      ]
    },
    "L15": {
      "required_outcome": "Read-only REPL SQL/FTS5 threads.query handle, 5-field provenance schema + empty-memory leakage tests, Memory^3 placement policy, and Frontier Memory offline A/B pass pytest and ruff.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task MEM-HATCHERY-REPL-SQL-AND-MEMORAX-SCHEMA-1 in handoffs/active/memory-program.md with mechanically checkable done-when criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/memory-program.md",
          "task_id": "MEM-HATCHERY-REPL-SQL-AND-MEMORAX-SCHEMA-1",
          "task_text": "- [ ] **MEM-HATCHERY-REPL-SQL-AND-MEMORAX-SCHEMA-1** [non-inference] Expose a read-only SQL/FTS5 threads.query handle over raw event logs inside epyc-orchestrator's persistent REPL (reusing event_fts and json_schema llm_batch per Hatchery intake-4590/4652), add MemoraX W1's 5-field subject_key/predicate_key/source_ids provenance schema and empty-memory leakage filter (intake-4591, respecting PDF custody K4), incorporate Memory^3's explicit-vs-parametric write/read placement rule (intake-4616), and A/B on Frontier Memory + MEME offline evals.",
          "acceptance": "Read-only REPL SQL/FTS5 threads.query handle, 5-field provenance schema + empty-memory leakage tests, Memory^3 placement policy, and Frontier Memory offline A/B pass pytest and ruff."
        }
      ]
    },
    "L16": {
      "required_outcome": "DecKER conflict detector, 3-index weighted BM25 RRF over kb_rag.query, offline multi-hop QA eval, and isolated research-only DDR5 product-key bandwidth microbench pass pytest and ruff.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task MEM-DECKER-CONFLICT-AND-CIRRUS-RRF-1 in handoffs/active/knowledge-pipelines.md with mechanically checkable done-when criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/knowledge-pipelines.md",
          "task_id": "MEM-DECKER-CONFLICT-AND-CIRRUS-RRF-1",
          "task_text": "- [ ] **MEM-DECKER-CONFLICT-AND-CIRRUS-RRF-1** [non-inference] Prototype DecKER's masked-relation planning plus calibrated top-score/margin hybrid conflict detector (intake-4617/4667) and Cirrus-Search's 3-index weighted BM25 RRF (title/passage/full-page) over kb_rag.query with an offline multi-hop Wikipedia QA harness for MindDR (intake-4614), plus run an isolated offline EPYC DDR5 product-key top-k bandwidth microbench (intake-4619/4668, strictly research-only per CC-BY-NC-4.0 K3).",
          "acceptance": "DecKER conflict detector, 3-index weighted BM25 RRF over kb_rag.query, offline multi-hop QA eval, and isolated research-only DDR5 product-key bandwidth microbench pass pytest and ruff."
        }
      ]
    },
    "L17": {
      "required_outcome": "Field-weighted BM25 tool selector, suspend/resume REPL recovery tests, recoverable RLM compaction + router-replay trace schema, and PTC llama-server wiring tests pass pytest and ruff.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task HARNESS-CODE-MODE-BM25-AND-RLM-RECOVERY-1 in handoffs/active/harness-program.md with mechanically checkable done-when criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "HARNESS-CODE-MODE-BM25-AND-RLM-RECOVERY-1",
          "task_text": "- [ ] **HARNESS-CODE-MODE-BM25-AND-RLM-RECOVERY-1** [non-inference] Add a field-weighted BM25 tool selector and durable in-flight REPL program suspension/recovery checkpointing (Code Mode / Psychoscript, intake-4593/4653), implement INTELLECT-4 capacity-budgeted recoverable RLM compaction plus a KV-slot router-replay trace spec (intake-4575/4634/4635), and add fast-agent programmatic tool calling (PTC) wiring regression tests over OpenAI-compatible llama-server endpoints (intake-4594/4654).",
          "acceptance": "Field-weighted BM25 tool selector, suspend/resume REPL recovery tests, recoverable RLM compaction + router-replay trace schema, and PTC llama-server wiring tests pass pytest and ruff."
        }
      ]
    },
    "L18": {
      "required_outcome": "TraceBench fork/arrival replay + SLO goodput harness, Moraine/Omega ingestion & contamination tests, workstream PR-edge schema, and 4,096-D hypervector vs exact-CSR probe pass pytest and ruff.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task EVAL-TRACEBENCH-MORAINE-AND-WORKSTREAM-GRAPH-1 in handoffs/active/memory-program.md with mechanically checkable done-when criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/memory-program.md",
          "task_id": "EVAL-TRACEBENCH-MORAINE-AND-WORKSTREAM-GRAPH-1",
          "task_text": "- [ ] **EVAL-TRACEBENCH-MORAINE-AND-WORKSTREAM-GRAPH-1** [non-inference] Add TraceBench closed-loop fork/arrival serving replay and SLO goodput accounting (intake-4595), Moraine cross-harness nested-worker ingestion adapters (intake-4597), TrajectDB/Omega structural lineage and contamination/attribution controls (intake-4596/4655/4687/4688), Factory outcome-owned workstream identity with shared PR/issue graph edges (intake-4598, quarantined inline K4), and a bounded offline EPYC CPU 4,096-D directed-graph hypervector structural similarity probe alongside exact CSR adjacency (intake-4602/4656-4658/4685).",
          "acceptance": "TraceBench fork/arrival replay + SLO goodput harness, Moraine/Omega ingestion & contamination tests, workstream PR-edge schema, and 4,096-D hypervector vs exact-CSR probe pass pytest and ruff."
        }
      ]
    },
    "L19": {
      "required_outcome": "Delegation adoption gate rejects unverified/schema-only peer claims, accepts digest-bound discriminating-test receipts, and passes targeted unit and cascade-replay pytest/ruff.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task HARNESS-SWARMS4SCI-DISCRIMINATING-GATE-1 in handoffs/active/routing-program.md with mechanically checkable done-when criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/routing-program.md",
          "task_id": "HARNESS-SWARMS4SCI-DISCRIMINATING-GATE-1",
          "task_text": "- [ ] **HARNESS-SWARMS4SCI-DISCRIMINATING-GATE-1** [non-inference] Enforce Swarms4Sci's discriminating-test verification gate (intake-4599) on proactive multi-agent delegation in epyc-orchestrator so peer claims cannot be adopted without an attached discriminating-test receipt and candidate/artifact SHA-256 digest, explicitly separating schema validity from substantive verification.",
          "acceptance": "Delegation adoption gate rejects unverified/schema-only peer claims, accepts digest-bound discriminating-test receipts, and passes targeted unit and cascade-replay pytest/ruff."
        }
      ]
    },
    "L20": {
      "required_outcome": "Allowlisted A2UI SSE validator, replay-nonce callback verifier, and immutable human-vs-system preference log schema pass targeted pytest and ruff.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task HARNESS-A2UI-AND-PREFERENCE-CAPTURE-1 in handoffs/active/harness-program.md with mechanically checkable done-when criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "HARNESS-A2UI-AND-PREFERENCE-CAPTURE-1",
          "task_text": "- [ ] **HARNESS-A2UI-AND-PREFERENCE-CAPTURE-1** [non-inference] Specify and unit-test an allowlisted declarative A2UI SSE event contract with host-authorized replay-nonce action callbacks (intake-4601) paired with Univer Open Workspace's immutable human accept/reject/revise preference capture schema cleanly separated from actor=system escalations (intake-4600).",
          "acceptance": "Allowlisted A2UI SSE validator, replay-nonce callback verifier, and immutable human-vs-system preference log schema pass targeted pytest and ruff."
        }
      ]
    },
    "L21": {
      "required_outcome": "Deterministic synchronous pre-exec monitor, TML-Honeypot/DestructiveActions regression suite, and async CPU shadow observer contract pass targeted pytest and ruff with zero false blocks on clean tasks.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task HARNESS-TML-PRE-EXEC-MONITOR-AND-ALDERSON-1 in handoffs/active/harness-program.md with mechanically checkable done-when criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "HARNESS-TML-PRE-EXEC-MONITOR-AND-ALDERSON-1",
          "task_text": "- [ ] **HARNESS-TML-PRE-EXEC-MONITOR-AND-ALDERSON-1** [non-inference] Wire Taming Reward Seeking's deterministic synchronous pre-execution tool-call monitor with task-paired authorization controls plus TML-Honeypot/DestructiveActions suites (Harbor/Terminal-Bench 2.0, intake-4610/4664/4665/4691/4701) and Alderson's bounded async CPU shadow security-event observer alongside kernel enforcement (intake-4604/4662) into HARNESS-NOCA.",
          "acceptance": "Deterministic synchronous pre-exec monitor, TML-Honeypot/DestructiveActions regression suite, and async CPU shadow observer contract pass targeted pytest and ruff with zero false blocks on clean tasks."
        }
      ]
    },
    "L22": {
      "required_outcome": "RIL grammar streaming parser, elapsed-time metadata injector, and Linux Xvfb scripted-reply dry-run suite pass targeted pytest and ruff confirming <10-tok action encoding.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task HARNESS-FLASHCUA-RIL-AND-XVFB-1 in handoffs/active/speech-and-multimodal.md with mechanically checkable done-when criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/speech-and-multimodal.md",
          "task_id": "HARNESS-FLASHCUA-RIL-AND-XVFB-1",
          "task_text": "- [ ] **HARNESS-FLASHCUA-RIL-AND-XVFB-1** [non-inference] Adopt FlashCUA's Apache-2.0 Real-time Interaction Language (RIL) compact <10-token desktop action grammar and streaming parser (intake-4587/4588/4651), elapsed-time-since-last-action prompt metadata, and a Linux Xvfb scripted-reply dry-run harness measuring token savings versus ~50-token JSON action schemas.",
          "acceptance": "RIL grammar streaming parser, elapsed-time metadata injector, and Linux Xvfb scripted-reply dry-run suite pass targeted pytest and ruff confirming <10-tok action encoding."
        }
      ]
    },
    "L23": {
      "required_outcome": "Isolated EPYC CPU JSON receipt compares Pokka 1.0 Q8 vs qwentts.cpp on CS-4 EN/IT RTF, first-PCM TTFA, WER/exact-value accuracy, and RAM footprint with separate SSE-text/PCM clocks.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task SPEECH-POKKA-10-CPU-TTS-COMPARATOR-1 in handoffs/active/speech-and-multimodal.md with mechanically checkable done-when criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/speech-and-multimodal.md",
          "task_id": "SPEECH-POKKA-10-CPU-TTS-COMPARATOR-1",
          "task_text": "- [ ] **SPEECH-POKKA-10-CPU-TTS-COMPARATOR-1** [inference] Run an isolated EPYC 9655 CPU benchmark of Pokka 1.0 (421M Q8 Rust CPU-SIMD multilingual TTS, explicitly pinned to backend='cpu', intake-4603/4659-4661/4663/4689/4690) against qwentts.cpp on CS-4 EN and IT exact-value strata while strictly separating SSE-text and first-PCM audio latency clocks (per K5 scope correction).",
          "acceptance": "Isolated EPYC CPU JSON receipt compares Pokka 1.0 Q8 vs qwentts.cpp on CS-4 EN/IT RTF, first-PCM TTFA, WER/exact-value accuracy, and RAM footprint with separate SSE-text/PCM clocks."
        }
      ]
    },
    "L24": {
      "required_outcome": "2PL IRT fitter + item audit, Decoupling local-judge discordant transition scorer, A^2-JEPA q(v), PRH-JEPA Procrustes/rho probe, and frozen-feature visual prefilter diagnostics pass pytest and ruff on CPU.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task EVAL-IRT-2PL-LADDER-AND-DECOUPLING-1 in handoffs/active/eval-tower-program.md with mechanically checkable done-when criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/eval-tower-program.md",
          "task_id": "EVAL-IRT-2PL-LADDER-AND-DECOUPLING-1",
          "task_text": "- [ ] **EVAL-IRT-2PL-LADDER-AND-DECOUPLING-1** [non-inference] Add an item-level 2PL IRT latent capability index with non-monotone and leave-one-benchmark item audits (intake-4613), Decoupling paired fast/slow discordant transition accounting using a local judge (replacing external ZhipuAI API judge per K3, intake-4615/4618), A^2-JEPA conditional action variance q(v) continuation-bias diagnostic (intake-4621), PRH-JEPA scene-explained rho plus offline CPU EmbeddingGemma-2 vs frozen DINOv2 orthogonal Procrustes probe (intake-4154/4669/4693-4694/4702-4704), and frozen-feature LeT / Looped-ConvNeXt compact visual prefilter diagnostics (intake-4622/4623/4670-4672/4695-4698/4705/4707).",
          "acceptance": "2PL IRT fitter + item audit, Decoupling local-judge discordant transition scorer, A^2-JEPA q(v), PRH-JEPA Procrustes/rho probe, and frozen-feature visual prefilter diagnostics pass pytest and ruff on CPU."
        }
      ]
    },
    "L25": {
      "required_outcome": "Colab G4 pilot finishes within <=5 G4-h (<=75 CU) with sealed holdout nll_sum/byte_count receipt, merges via merge-gguf on EPYC, and clears local KLD + TML-Honeypot + IRT-2PL gates.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task COLAB-OPENFRONTIER-10K-SFT-PILOT-1 in handoffs/active/colab-training-program.md with mechanically checkable done-when criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-OPENFRONTIER-10K-SFT-PILOT-1",
          "task_text": "- [ ] **COLAB-OPENFRONTIER-10K-SFT-PILOT-1** [non-inference] Build a reasoning-preserving OpenFrontier-10K LoRA SFT/RL pilot (<=5 G4-h / ~50-75 CU est, operator-approved 2026-12-25, intake-4608/4609) on a small local target model preserving full <think> traces, excluding sandbox infra failures from preference pairs, adopting ReiShI's sealed holdout nll_sum/byte_count receipt (intake-4612), merging locally via merge-gguf (P7), and gating on local EPYC/MI210 KLD + TML-Honeypot (intake-4610/4664) + IRT-2PL.",
          "acceptance": "Colab G4 pilot finishes within <=5 G4-h (<=75 CU) with sealed holdout nll_sum/byte_count receipt, merges via merge-gguf on EPYC, and clears local KLD + TML-Honeypot + IRT-2PL gates."
        }
      ]
    },
    "L26": {
      "required_outcome": "Gated Colab G4 FITQ 2.0 calibration finishes within <=4 G4-h (<=60 CU), exports verified ~3 bpw Qwen4 checkpoint, and local EPYC full-vocab KLD receipt compares vs Q4_K_M/EXL3/AD-v2.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task COLAB-FITQ2-QWEN4-CALIB-PILOT-1 in handoffs/active/colab-training-program.md with mechanically checkable done-when criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-FITQ2-QWEN4-CALIB-PILOT-1",
          "task_text": "- [ ] **COLAB-FITQ2-QWEN4-CALIB-PILOT-1** [non-inference] After QUANT-FITQ2-ZEN5-DECODE-BENCH-1 clears its Zen 5 decode speed gate, execute a bounded <=4 G4-h (~15-60 CU est, operator-approved 2026-12-25) Colab Blackwell G4 FITQ 2.0 CUDA quantization pilot on Qwen4-35B-A3B at ~3 bpw (intake-4555/4625/4626) and return the quantized checkpoint to EPYC for full-vocab KLD comparison against Q4_K_M, EXL3, and AtomicChat AD-v2.",
          "acceptance": "Gated Colab G4 FITQ 2.0 calibration finishes within <=4 G4-h (<=60 CU), exports verified ~3 bpw Qwen4 checkpoint, and local EPYC full-vocab KLD receipt compares vs Q4_K_M/EXL3/AD-v2."
        }
      ]
    },
    "L27": {
      "required_outcome": "1.7B-first catalysis + FP32 delta-transplant + lambda-grid Colab pilot finishes within budget, terminates cleanly to 0 CU/hr, and emits a local new-vs-old Pareto receipt deciding 4B scale-up.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task COLAB-CATALYZED-FT-4B-PILOT-1 in handoffs/active/colab-training-program.md with mechanically checkable done-when criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-CATALYZED-FT-4B-PILOT-1",
          "task_text": "- [ ] **COLAB-CATALYZED-FT-4B-PILOT-1** [non-inference] Execute a bounded 1.7B-first (then 4B if GO) Colab Blackwell G4 Catalyzed Finetuning continual-learning specialist pilot (<=12 G4-h / ~50-180 CU est, operator-approved 2026-12-25, intake-4611/4666/4692): run 300M-token catalysis donor preparation, task SFT, FP32 task-delta transplant onto the target checkpoint, and a lambda merge-scale grid scored on new-task gain vs retained-capability Pareto (explicitly declining raw-base grafting per K2).",
          "acceptance": "1.7B-first catalysis + FP32 delta-transplant + lambda-grid Colab pilot finishes within budget, terminates cleanly to 0 CU/hr, and emits a local new-vs-old Pareto receipt deciding 4B scale-up."
        }
      ]
    },
    "L28": {
      "required_outcome": "Track conditional MI210 gfx90a kernel follow-ons gated on P1/P2/P14 outcomes.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M1 with explicit trigger/closure basis in opportunity_reviews.",
      "task_refs": []
    },
    "L29": {
      "required_outcome": "Track GLM-5.4 Loop Transformer, TokenSpeed-AMD CDNA3->gfx90a support, and upstream Hy4.1 PRs (#32960 & transformers #50903).",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M2 with explicit trigger/closure basis in opportunity_reviews.",
      "task_refs": []
    },
    "L30": {
      "required_outcome": "Gate FuseSpec row-gated LoRA training on llama.cpp per-row adapter gating and monitor Dory 2.0 mobile/distillation releases.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M3 with explicit trigger/closure basis in opportunity_reviews.",
      "task_refs": []
    },
    "L31": {
      "required_outcome": "Track deferred harness compression, MIT browser MCP, and ClickHouse analytical storage backends.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M4 with explicit trigger/closure basis in opportunity_reviews.",
      "task_refs": []
    },
    "L32": {
      "required_outcome": "Track deferred training infrastructure (ReiShI full RSI control plane, prime-rl FSDP2, MemoraX GRPO writer).",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M5 with explicit trigger/closure basis in opportunity_reviews.",
      "task_refs": []
    },
    "L33": {
      "required_outcome": "Track low-priority research monitors and unavailable/non-target-ISA items (Sphere-WM, Kestrel-145M, NoCompiler ISA expansion, PATCHBELL).",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M6 with explicit trigger/closure basis in opportunity_reviews.",
      "task_refs": []
    },
    "L34": {
      "required_outcome": "Retain full-attention-only AttuneKV monitor strictly for Qwen3.8-27B after declining it for GDN-heavy Qwen4-35B-A3B.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M7 with explicit trigger/closure basis in opportunity_reviews.",
      "task_refs": []
    },
    "L35": {
      "required_outcome": "Monitor research-only quantization/ablation variants gated behind P7 SR vs SR-Stay baseline.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M8 with explicit trigger/closure basis in opportunity_reviews.",
      "task_refs": []
    },
    "L36": {
      "required_outcome": "Record already-integrated and natively covered capabilities verified against HEAD during Stage 2/3.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under K1 with explicit trigger/closure basis in opportunity_reviews.",
      "task_refs": []
    },
    "L37": {
      "required_outcome": "Codify concrete technical non-transfer declines caught by full-text and hardware-architecture audits.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under K2 with explicit trigger/closure basis in opportunity_reviews.",
      "task_refs": []
    },
    "L38": {
      "required_outcome": "Enforce license, safety, and governance declines caught during full-source inspection.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under K3 with explicit trigger/closure basis in opportunity_reviews.",
      "task_refs": []
    },
    "L39": {
      "required_outcome": "Preserve strict anchor-custody quarantine on retained PDFs, inline pastes, cryptographically waived WAF/403 URLs, and Wave-1 skips.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under K4 with explicit trigger/closure basis in opportunity_reviews.",
      "task_refs": []
    },
    "L40": {
      "required_outcome": "Record factual premise corrections and upstream port bugs uncovered by full-source verification.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under K5 with explicit trigger/closure basis in opportunity_reviews.",
      "task_refs": []
    }
  },
  "proposed_tasks": [
    {
      "owner": "handoffs/active/autokernel-akx-program.md",
      "task_text": "- [ ] **KERNEL-HYPERHADAMARD-GFX90A-MFMA-1** [inference] Prototype HyperHadamard compile-time commutative FWHT butterfly reordering (intake-4556) matched to gfx90a wave64 v_mfma_f32_16x16x16f16/bf16 fragments to eliminate the 64 KiB LDS output-Hadamard epilogue bottleneck identified in EXL3-6, and compare against a 7-step __shfl_xor fwht128 baseline with FP64 H128 parity and rocprofv3 VGPR/LDS/cycle counters."
    },
    {
      "owner": "handoffs/active/autokernel-akx-program.md",
      "task_text": "- [ ] **KERNEL-MMID-ADAPTIVE-WAVES-LDS-1** [inference] Prototype BitsEvolve/Harmony post-routing device-side distinct-expert-count branching (intake-4562) inside ggml-cuda mul_mat_id on MI210 gfx90a to dynamically adapt active wavefronts and LDS prefetch depth per routing batch without HIP graph recapture, verified with TBO exactness and paired DS41F/Q38FN/Qwen4 decode and verify ABBA."
    },
    {
      "owner": "handoffs/active/kv-cache-program.md",
      "task_text": "- [ ] **KERNEL-GFX90A-KV-ROW-PAD-128B-1** [inference] Run a bounded rocprofv3 HBM2e/L2 bank-conflict screen evaluating llama.cpp PR #35769 128 B F16 KV row pitch de-aliasing (intake-4568) on MI210 gfx90a long-context decode (gated on measured attention share), and add a multi-turn HIP VRAM-slope regression guard alongside our already-integrated PR #35807 graph-exec re-instantiation (intake-4567)."
    },
    {
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "task_text": "- [ ] **QUANT-FITQ2-ZEN5-DECODE-BENCH-1** [inference] Port FITQ 2.0's ~150-line Apache-2.0 C99 LUT-free 32-bit integer trellis decoder plus normative FORMAT.md §2.2 factored-centre epilogue (intake-4555/4625/4626) into a Zen 5 AVX-512 VNNI microbenchmark at ~3 bpw on 48T Nodes 2+3, verifying bit-exact parity against check_spec_20.py and comparing ops/weight and effective GB/s against Q4_K, IQ3_XS, and EXL3 (gating P14 Colab calibration)."
    },
    {
      "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "task_text": "- [ ] **KERNEL-DS41F-PINNED-EXPERT-AB-1** [inference] Run a paired DeepSeek-V4.1-Flash hybrid ABBA (48T Nodes 2+3 + 2x MI210) testing Strata PR #11236's pinned host-resident MoE expert hypothesis (intake-4557) by removing GGML_CUDA_NO_PINNED=1 on our KEEP recipe while honoring ROCm's >=4 MiB SDMA transfer threshold vs CU-blit stalls, measuring prefill, decode, and NPS4 page locality."
    },
    {
      "owner": "handoffs/active/cpu-decode-roofline-program.md",
      "task_text": "- [ ] **CPU-DS41F-REPLICA-VS-BATCH-AND-NOHZ-1** [inference] Run a bounded EPYC 9655 NPS4 measurement (strictly within 48T Nodes 2+3 cooling envelope) testing quarantined @njess sparse-MoE hypotheses (intake-4586): independent 2x24T DS41F replicas (and Node-2/3 NUMA-pinned scaling) vs single-instance multi-slot batching, timer-IRQ / C6-Turbo sensitivity audit (evaluating nohz_full safely without disabling C6), and --cache-ram warm prompt hydration latency."
    },
    {
      "owner": "handoffs/active/autokernel-akx-program.md",
      "task_text": "- [ ] **AK-NOCOMPILER-CERT-AND-FP64-ORACLE-1** [non-inference] Harden the AutoKernel correctness and keep-gate harness using NoCompiler's contract-first equivalence preconditions, bit-vector rewrite lemma checks, and exhaustive 65,536-input bit-level BF16/FP16 verification (intake-4558/4559/4560/4627) replacing random sampling on autokernel-asm-retarget R7 bf16 CAS rounding and EPYC integer loops, plus BFL's FP64-oracle eager-baseline error ceiling (intake-4561) and ANE PR #26's explicit accumulator-precision diagnostic receipt (intake-4566/4628)."
    },
    {
      "owner": "handoffs/active/model-evaluation-queue.md",
      "task_text": "- [ ] **MODEL-QWEN4-THINKINGLESS-AND-THINKINGCAP-1** [inference] Evaluate the 72 KB Apache-2.0 Qwen4-35B-A3B Thinkingless rank-1 GGUF LoRA (--lora-scaled :2.0 via build_lora_mm on MI210 :8070, with GGML_FUSED_DECODE_ON=0 on any CPU arm, intake-4581) side-by-side against ThinkingCap-Qwen4-35B-A3B-GGUF Q4_K_M (intake-4640/4680) and our existing thinking-budget clamp on T2/T3/T4 holdout prompts measuring thinking-token reduction, accuracy delta, and decode overhead."
    },
    {
      "owner": "handoffs/active/model-evaluation-queue.md",
      "task_text": "- [ ] **MODEL-NESTED-MOE-QWEN4-DS41F-PREFIX-1** [inference] Evaluate released Nested-MoE intact-expert prefix checkpoints for Qwen4-35B-A3B, Qwen3.8-Flash-Next, and DeepSeek-V4.1-Flash (intake-4584/4585/4646/4648/4650/4681-4684) across 50%-75% expert budgets for single-64 GB MI210 fit, throughput gain, zero-diff mapped-vs-standard loader parity, and T2/T3/T4 quality retention (preserving each base model's separate license)."
    },
    {
      "owner": "handoffs/active/model-evaluation-queue.md",
      "task_text": "- [ ] **EVAL-MISTRAL5-NANO-FRONTDOOR-3WAY-1** [inference] Execute a scoped 3-way low-effort frontdoor benchmark comparing Mistral-5-Nano MXFP4 (low effort) vs Muse Glimmer 1.5 vs Qwen4-35B-A3B (intake-4580) with matched effort and sampler controls, and adopt Fireworks DeepSWE v1.1 / CyberGym prompt/tool-call parity checks plus explicit pass@1-vs-pass@3 and refusal/invalid/failed denominator accounting (intake-4578/4579) for DS41F and frontdoor scorecards."
    },
    {
      "owner": "handoffs/active/model-evaluation-queue.md",
      "task_text": "- [ ] **MODEL-DORY2-4B-LOOPED-EVAL-1** [inference] Port and build upstream llama.cpp PR #32765 (rectangular GDN states [S_k, S_v, H_v, n_seq], intake-4676) and PR #32766 (dory2.cpp, intake-4632) in an isolated worktree on MI210 + Zen 5, evaluate NVIDIA-Nemotron-Labs-Dory2.0-4B-GGUF (8.24 GB BF16 + local Q8/Q4, intake-4572/4573/4630/4675) across k=1..4 accuracy/latency Pareto, test k=1 self-speculation with SandRunes #322 loop_draft GDP/conv checkpointing (intake-4677), and enforce Kestrel's bit-exact per-loop KV cached-vs-prefill parity test (intake-4571/4574)."
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **SPEC-FUSESPEC-EMA-DRAFT-BUDGET-1** [inference] Implement FuseSpec's zero-training online latency-calibrated EMA draft-budget controller (intake-4582, tracking ms/emitted-token EMA to dynamically choose draft width k across context bands) in llama.cpp DFlash2/MTP speculative decoding and benchmark against static n_max/p_min on MI210 across short and long contexts."
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **SPEC-DFLY21-SHARED-KV-INDEX-DESIGN-1** [non-inference] Author and unit-test a zero-extra-KV shared sparse-KV + selected-index drafter ownership/rollback specification and RoleProfile incremental-KV/scratch memory accounting for INF-50 distilled from Tencent Hy4.1 DFly2.1 (intake-4576/4577/4636/4638/4678/4679) and Strata PR #7120's FMA-vs-separate-mul+add parity guard (1263/1263 vs 1150/1263, intake-4637)."
    },
    {
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "task_text": "- [ ] **QUANT-MERGE-GGUF-SR-STAY-AND-Q4K-CODEC-1** [non-inference] Adopt copy-preserving binary GGUF LoRA merging (merge-gguf frozen-scale SR vs SR-Stay paired oracle, intake-4564/4565) and Ablagent PR #5's Apache-2.0 bit-exact NumPy Q4_K super-block codec (intake-4606, fixing its 2 CodeRabbit bugs noted in K5) for master-weight-free Colab LoRA -> Q8_0/Q4_K_M export on EPYC CPU, plus add an Ablagent/DWMIP refusal-ablation pack detector enforcing eval-tower rule 4 (intake-4607)."
    },
    {
      "owner": "handoffs/active/memory-program.md",
      "task_text": "- [ ] **MEM-HATCHERY-REPL-SQL-AND-MEMORAX-SCHEMA-1** [non-inference] Expose a read-only SQL/FTS5 threads.query handle over raw event logs inside epyc-orchestrator's persistent REPL (reusing event_fts and json_schema llm_batch per Hatchery intake-4590/4652), add MemoraX W1's 5-field subject_key/predicate_key/source_ids provenance schema and empty-memory leakage filter (intake-4591, respecting PDF custody K4), incorporate Memory^3's explicit-vs-parametric write/read placement rule (intake-4616), and A/B on Frontier Memory + MEME offline evals."
    },
    {
      "owner": "handoffs/active/knowledge-pipelines.md",
      "task_text": "- [ ] **MEM-DECKER-CONFLICT-AND-CIRRUS-RRF-1** [non-inference] Prototype DecKER's masked-relation planning plus calibrated top-score/margin hybrid conflict detector (intake-4617/4667) and Cirrus-Search's 3-index weighted BM25 RRF (title/passage/full-page) over kb_rag.query with an offline multi-hop Wikipedia QA harness for MindDR (intake-4614), plus run an isolated offline EPYC DDR5 product-key top-k bandwidth microbench (intake-4619/4668, strictly research-only per CC-BY-NC-4.0 K3)."
    },
    {
      "owner": "handoffs/active/harness-program.md",
      "task_text": "- [ ] **HARNESS-CODE-MODE-BM25-AND-RLM-RECOVERY-1** [non-inference] Add a field-weighted BM25 tool selector and durable in-flight REPL program suspension/recovery checkpointing (Code Mode / Psychoscript, intake-4593/4653), implement INTELLECT-4 capacity-budgeted recoverable RLM compaction plus a KV-slot router-replay trace spec (intake-4575/4634/4635), and add fast-agent programmatic tool calling (PTC) wiring regression tests over OpenAI-compatible llama-server endpoints (intake-4594/4654)."
    },
    {
      "owner": "handoffs/active/memory-program.md",
      "task_text": "- [ ] **EVAL-TRACEBENCH-MORAINE-AND-WORKSTREAM-GRAPH-1** [non-inference] Add TraceBench closed-loop fork/arrival serving replay and SLO goodput accounting (intake-4595), Moraine cross-harness nested-worker ingestion adapters (intake-4597), TrajectDB/Omega structural lineage and contamination/attribution controls (intake-4596/4655/4687/4688), Factory outcome-owned workstream identity with shared PR/issue graph edges (intake-4598, quarantined inline K4), and a bounded offline EPYC CPU 4,096-D directed-graph hypervector structural similarity probe alongside exact CSR adjacency (intake-4602/4656-4658/4685)."
    },
    {
      "owner": "handoffs/active/routing-program.md",
      "task_text": "- [ ] **HARNESS-SWARMS4SCI-DISCRIMINATING-GATE-1** [non-inference] Enforce Swarms4Sci's discriminating-test verification gate (intake-4599) on proactive multi-agent delegation in epyc-orchestrator so peer claims cannot be adopted without an attached discriminating-test receipt and candidate/artifact SHA-256 digest, explicitly separating schema validity from substantive verification."
    },
    {
      "owner": "handoffs/active/harness-program.md",
      "task_text": "- [ ] **HARNESS-A2UI-AND-PREFERENCE-CAPTURE-1** [non-inference] Specify and unit-test an allowlisted declarative A2UI SSE event contract with host-authorized replay-nonce action callbacks (intake-4601) paired with Univer Open Workspace's immutable human accept/reject/revise preference capture schema cleanly separated from actor=system escalations (intake-4600)."
    },
    {
      "owner": "handoffs/active/harness-program.md",
      "task_text": "- [ ] **HARNESS-TML-PRE-EXEC-MONITOR-AND-ALDERSON-1** [non-inference] Wire Taming Reward Seeking's deterministic synchronous pre-execution tool-call monitor with task-paired authorization controls plus TML-Honeypot/DestructiveActions suites (Harbor/Terminal-Bench 2.0, intake-4610/4664/4665/4691/4701) and Alderson's bounded async CPU shadow security-event observer alongside kernel enforcement (intake-4604/4662) into HARNESS-NOCA."
    },
    {
      "owner": "handoffs/active/speech-and-multimodal.md",
      "task_text": "- [ ] **HARNESS-FLASHCUA-RIL-AND-XVFB-1** [non-inference] Adopt FlashCUA's Apache-2.0 Real-time Interaction Language (RIL) compact <10-token desktop action grammar and streaming parser (intake-4587/4588/4651), elapsed-time-since-last-action prompt metadata, and a Linux Xvfb scripted-reply dry-run harness measuring token savings versus ~50-token JSON action schemas."
    },
    {
      "owner": "handoffs/active/speech-and-multimodal.md",
      "task_text": "- [ ] **SPEECH-POKKA-10-CPU-TTS-COMPARATOR-1** [inference] Run an isolated EPYC 9655 CPU benchmark of Pokka 1.0 (421M Q8 Rust CPU-SIMD multilingual TTS, explicitly pinned to backend='cpu', intake-4603/4659-4661/4663/4689/4690) against qwentts.cpp on CS-4 EN and IT exact-value strata while strictly separating SSE-text and first-PCM audio latency clocks (per K5 scope correction)."
    },
    {
      "owner": "handoffs/active/eval-tower-program.md",
      "task_text": "- [ ] **EVAL-IRT-2PL-LADDER-AND-DECOUPLING-1** [non-inference] Add an item-level 2PL IRT latent capability index with non-monotone and leave-one-benchmark item audits (intake-4613), Decoupling paired fast/slow discordant transition accounting using a local judge (replacing external ZhipuAI API judge per K3, intake-4615/4618), A^2-JEPA conditional action variance q(v) continuation-bias diagnostic (intake-4621), PRH-JEPA scene-explained rho plus offline CPU EmbeddingGemma-2 vs frozen DINOv2 orthogonal Procrustes probe (intake-4154/4669/4693-4694/4702-4704), and frozen-feature LeT / Looped-ConvNeXt compact visual prefilter diagnostics (intake-4622/4623/4670-4672/4695-4698/4705/4707)."
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-OPENFRONTIER-10K-SFT-PILOT-1** [non-inference] Build a reasoning-preserving OpenFrontier-10K LoRA SFT/RL pilot (<=5 G4-h / ~50-75 CU est, operator-approved 2026-12-25, intake-4608/4609) on a small local target model preserving full <think> traces, excluding sandbox infra failures from preference pairs, adopting ReiShI's sealed holdout nll_sum/byte_count receipt (intake-4612), merging locally via merge-gguf (P7), and gating on local EPYC/MI210 KLD + TML-Honeypot (intake-4610/4664) + IRT-2PL."
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-FITQ2-QWEN4-CALIB-PILOT-1** [non-inference] After QUANT-FITQ2-ZEN5-DECODE-BENCH-1 clears its Zen 5 decode speed gate, execute a bounded <=4 G4-h (~15-60 CU est, operator-approved 2026-12-25) Colab Blackwell G4 FITQ 2.0 CUDA quantization pilot on Qwen4-35B-A3B at ~3 bpw (intake-4555/4625/4626) and return the quantized checkpoint to EPYC for full-vocab KLD comparison against Q4_K_M, EXL3, and AtomicChat AD-v2."
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-CATALYZED-FT-4B-PILOT-1** [non-inference] Execute a bounded 1.7B-first (then 4B if GO) Colab Blackwell G4 Catalyzed Finetuning continual-learning specialist pilot (<=12 G4-h / ~50-180 CU est, operator-approved 2026-12-25, intake-4611/4666/4692): run 300M-token catalysis donor preparation, task SFT, FP32 task-delta transplant onto the target checkpoint, and a lambda merge-scale grid scored on new-task gain vs retained-capability Pareto (explicitly declining raw-base grafting per K2)."
    }
  ]
}
```
