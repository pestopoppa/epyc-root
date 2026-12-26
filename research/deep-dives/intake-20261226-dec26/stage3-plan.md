# Stage 3 Research-Intake Plan — 2026-12-26 (`intake-20261226-dec26`)

> [!IMPORTANT]
> **Stage-3 Approval Gate:** No `research/intake_index.yaml` entries, handoffs, stubs, or commits have been written yet. Reviewing and approving this plan authorizes Stage 4 filing of all **131** audited entries (`intake-4708`..`4835` new + `intake-886`, `intake-2703`, `intake-3057` mandatory FULL re-encounters) and the **18** paste-ready tasks across **12** compressed immediate packets (`P1`–`P12`).

## Executive Summary & Audit Receipts

| Metric | Value |
|---|---|
| **Run ID / Lane Head** | `intake-20261226-dec26` / `epyc-root@5931ab026` (`epyc-orchestrator@64cabac49`, `epyc-inference-research@478a77892`) |
| **Corpus Scope (Waves `k=0..4`)** | **`131` total sources**: `67` Wave `k=0` (`60` URLs + `7` inline X texts; `3` re-encounters `intake-886`, `2703`, `3057`) + `32` Wave `k=1` + `16` Wave `k=2` + `14` Wave `k=3` + `2` Wave `k=4` (`intake-4708`..`4835` new) |
| **Stage-2 Quality Gate (`stage2-quality/v1`)** | **`WARN_WITH_WAIVER` (`exit 0`)** — `0` unwaived findings, `0` capability drift, `1` bound `approved_narrow_partial` waiver on TLS-refused `intake-4750` (`orion.slai.edu.cn`, self-signed cert). `report_sha256`: `81870e0d3fcbf820ffab733248d78dbb15cd5164ffafd11d614cd256817e90fc` · file SHA-256: `3866878f365eae8fa19218786c15e35fe935951fda096097e4eeffdd5483d7ac` |
| **SC76 Second-Reader Entailment Audit** | **`PASS` (`exit 0`, `sonnet --effort medium`, 48 shards)** — **`1,014 / 1,014` anchored claims**: `866` entailed, `148` partial_ok, **`0` not_entailed**, `0` missing, `0` duplicates, `0` rc_fail. `sc76_audit_sha256`: `c6423ffff8d44fc6349690d2f6f7ab3816bbecfb0dd7d0a4ada365bb427ebf07` · `inputs_sha256`: `31a9b7627031350aa8138c3610e5cf66528b0eadbba839d6534e4ee6fd114617` |
| **Subagent Dispatch Count by Model** | **Initial Stage-2/2b dives (`61` workers, 100% first-try pass):** `26` `claude opus` (`high`, `--max-turns 70`) · `9` `codex gpt-6.1-sol` (`high`) · `26` `codex gpt-6.1-sol` (`medium`). **SC76 literal-entailment polish passes:** `46` `claude opus` (`high`) · `143` `codex gpt-6.1-sol` (`medium`). **SC76 second-reader shards:** `haiku` (`low`) screening + `sonnet` (`medium`) final verification (`48` shards). **Main thread (`Gemini`):** coordination, grounding, Stage-3 synthesis only. |
| **Colab Budget Available** | **`~1,673.33 CU`** (`0.00 CU/hr` idle per S4 wrap-up `5931ab026`); proposed Colab packets (`P9`–`P12`) total **`~9.5–25.5 G4-h`** (`<2%` of balance) with hard per-pilot stop rules. |
| **Compression Ratio** | `284` raw worker candidates -> **`12` Immediate Work Packets (`P1`–`P12`, `18` paste-ready tasks)** + **`6` Observable Monitors (`M1`–`M6`)** + **`2` Knowledge-Only (`K1`–`K2`)** + **Explicit Declines (`D1`–`D5`)**. |

### Top Grounded Findings That Changed the Plan
1. **`monty_repl` is still default OFF (`epyc-orchestrator@64cabac49`):** Verified in `src/features.py:302,1119` (`monty_repl: bool = False`) and `src/repl_environment/monty_adapter.py:3,168`. Promoted into **`P6`** alongside GGUF Jinja scanning, hard `--chat-template-file` override, and Kerkoporta `preexec_gate` hardening.
2. **`Merc` (`intake-4722`/`4767`/`4791`/`4804`) O(1) KV claim debunked by its own technical report:** Wave `k=2` read of `docs/TECHNICAL_REPORT.md` confirmed standard 8 KB/4-token-block SSD K/V paging with a 10 GiB pool (not O(1) KV) alongside 0/24 independent 4M Wikipedia recall. Locked strictly to watchlist **`M4`** (zero Merc handoffs), borrowing only the generic token-id MD5 exactness test into **`P4`**.
3. **`KnowLine-4B-Gen5.5` (`:8198`) already uses folded temperature scaling (`T=1.50` in `decision_backend_pin.py:61`) and runs forward-only `llama.cpp`:** `Laplace-LoRA` (`intake-4760`) gains over temperature scaling are modest (and diagonal Fisher regresses ARC-E ECE `16.6` vs `13.4` -> declined!). **`P9`** (`<1 G4-h`) therefore benchmarks `bayesian_lora` K-FAC Laplace + EK-FAC 256-example pruning directly against folded `T=1.50` (`ECE 0.1050`) and distills a forward-only per-query temperature/variance head to stay `<=31.5 ms p50`.
4. **Wave `k=3..4` CUA breakthroughs (`computer-use-linux` `4821` + `agent-workspace-linux` `4834`):** Discovered a Rust AT-SPI2 accessibility-first Linux MCP server + private Wayland/D-Bus/overlay Linux desktop sandbox that unify Cluster 15 (T3/UFH CUA) and Cluster 13 (Layer-4 isolation) into **`P8`**.
5. **`Keel` (`intake-4776`) & `StrideKV` (`intake-4721`/`4774`) immediate wins:** Wave `k=1` discovered `Keel`'s `zlib <15%` thinking-loop detector (folded into **`P7`** vs `_detect_streaming_repetition`) and `iPPLab/StrideKV`'s CPU-executable `s=2` periodic selection schedule tests (folded into **`P4`** for Qwen4 QSA on MI210 & DS41F on CPU).
6. **`NPO` (`intake-4751`/`4752`) split cleanly around live RL block:** Verified 2 extra weight copies = `6 B/trained param` (`<1 GB` for Qwen4 LoRA), but Qwen4 own-harness RL stays blocked by `HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO`. Zero-RL-risk NPO forgetting metrics (`dPPL*`) + top-128+tail FP64 logprob logging land immediately in **`P12`**, while the NPO RL arm sits cleanly on monitor **`M3`**.

## Work Packets (`P1`–`P12` Immediate · `M1`–`M6` Monitors · `K1`–`K2` Knowledge-Only)

| Packet | Lane | Posture | Owner | Summary |
|---|---|---|---|---|
| P1 | S1/S2 | `primitive-now` | `handoffs/active/autokernel-akx-program.md` | AutoKernel KDA Isolated Judge, Perturbed Graph Replay, Hardware-Note Skills & Agent V Forum/Credits |
| P2 | S1 | `cheap-screen-now` | `handoffs/active/kernel-champion-and-promotion.md` | ROCm/FlyDSL gfx90a Lowering Probe + llama.cpp HIP Variable-Shape VRAM Retention Audit |
| P3 | S2/S1 | `cheap-screen-now` | `handoffs/active/cpu-decode-roofline-program.md` | lean-native Narrow-Accumulator AVX-512 Packing Screen + Bounded 1-Day Zen 5 / AMD-clang Compiler Audit (INF-88) |
| P4 | S1/S2 | `cheap-screen-now` | `handoffs/active/kv-cache-program.md` | StrideKV Batch-Shared Periodic Selection Reuse (s=2) on Qwen4 QSA (MI210) & DS41F Indexer (CPU) + MD5 Exactness Gate |
| P5 | S1/S2 | `cheap-screen-now` | `handoffs/active/model-evaluation-queue.md` | Revived Looped Transformers Controller Screen (Training-Free Readouts, Altum Edit, CDB Roofline & LoopedWSP Fixtures) |
| P6 | S3 | `primitive-now` | `handoffs/active/stack-lifecycle-program.md` | 4-Layer Open-Weight Model Backdoor Defense Plan & monty_repl Default-ON Confinement |
| P7 | S3 | `primitive-now` | `handoffs/active/autopilot-program.md` | Anti-Goodhart EvalTower Diagnostics (P/R/tau, PPI++, Keel Repetition) + AutoPilot RAS 1-SE & GEPA omni Engine |
| P8 | S3 | `primitive-now` | `handoffs/active/harness-program.md` | Unified User-Facing Linux Computer-Use & Sandboxed T3/UFH Harness |
| P9 | S4/S2 | `cheap-screen-now` | `handoffs/active/colab-training-program.md` | Colab <1 G4-h KnowLine-4B-Gen5.5 K-FAC/Laplace-LoRA Calibration, EK-FAC Pruning & Forward-Only Serving Bridge |
| P10 | S4 | `cheap-screen-now` | `handoffs/active/colab-training-program.md` | Colab JEPA Pilots A & B (MEM-SWM-LITE ~100M Encoder + 1-4B Auxiliary LLM-JEPA SFT with Fish-135M Controls) |
| P11 | S4/S1 | `cheap-screen-now` | `handoffs/active/colab-training-program.md` | Colab Loop-Adapter-on-Frozen-Incumbent Pilot (4-10 G4-h + Local MI210 GPU-LOOP-3 Gate) |
| P12 | S4 | `primitive-now` | `handoffs/active/colab-training-program.md` | Zero-Cost Colab RL Data Packing (THD + KK + GRPO Tree), NPO Forgetting/Top-128+Tail Metrics & SubCuber A100 Screen |
| M1 | S1 | `monitor` | `handoffs/active/kv-cache-program.md` | Monitor: MFlashKV Qwen4-35B-A3B Host-DDR5 Prefetch & 65 MiB Indexer-Q Delta |
| M2 | S2 | `monitor` | `handoffs/active/model-evaluation-queue.md` | Monitor: Ling-3.3-flash (MIT 560B/25B MoE) + DSpark Draft for EPYC 1.13 TB DDR5 |
| M3 | S4 | `monitor` | `handoffs/active/colab-training-program.md` | Monitor: NPO Ratio-Free PMD RL Arm (4-10 G4-h), Optional L2WM (1-2 G4-h) & modded-nanogpt/LayerRoPE Drafter Recipes |
| M4 | S1 | `monitor` | `handoffs/active/kv-cache-program.md` | Watchlist Monitor: Merc (ayaangazali/merc) under Strict External Content Quarantine |
| M5 | S2/S3 | `monitor` | `handoffs/active/quantization-and-low-bit.md` | Monitor: Microsoft Olive/Recipes, FITQ 2.0 Delta, Local OR-Tools/HiGHS MCP & RecurSearch |
| M6 | S2/S3 | `monitor` | `handoffs/active/speculative-decoding.md` | Monitor: Clean-Room Serving Invariants from llm.asm (MITNC-1.0 Firewall) |
| K1 | S3 | `knowledge-only` | `handoffs/active/memory-program.md` | Knowledge-Only: Weight-Space Programming, Graph-Looped Transformer & Orb/Scribe Architecture Notes |
| K2 | S3 | `knowledge-only` | `handoffs/active/harness-program.md` | Knowledge-Only Threat Model: Skypro Protected-Window Capture & Input Attribution Limits |

## Detailed Immediate Work Packets (`P1`–`P12`)

### P1 — AutoKernel KDA Isolated Judge, Perturbed Graph Replay, Hardware-Note Skills & Agent V Forum/Credits
- **Primary owner:** `handoffs/active/autokernel-akx-program.md` (`S1/S2` · posture `primitive-now`)
- **Project decision:** Harden AutoKernel keep gate against output-caching/shape-overfitting cheats and add multi-agent forum/credit lineage accounting for INF-65.
- **Pinned implementation gap:** `epyc-root@5931ab026 handoffs/active/autokernel-akx-program.md; epyc-orchestrator@64cabac49 scripts/autopilot/` — AutoKernel currently lacks secret-seeded hidden holdout shapes, Stage-4 perturbed HIP-graph replay, MI210 thermal-settle gaps, and credit-conserving forum accounting.
- **Operational opportunity & benefit:** Deploy KDA isolated judge contract + perturbed-input replay + gfx90a/znver5 hardware-note skills + Agent V forum/credit/Git-lineage accounting. Eliminates silent kernel reward-hacking/cache cheating and stabilizes MI210 timing variance while keeping zero false promotions.
- **Execution & rigor controls (6-control floor):** Implementation: non-inference unit/canary tests; Probe: synthetic cached-output/hardcoded-shape negatives on MI210/Zen 5; Activation: gate all INF-65 v14.1+ submissions. Frozen input manifests/digests, incumbent baseline comparison, retained per-item raw outputs, held-out splits/deterministic negative canaries, complete failure/invalid denominators, and predeclared stop/promotion gates are embedded directly in each task's `done when` contract.
- **Immediate deliverable (`RI-261226-01`, owner `handoffs/active/autokernel-akx-program.md`):**
  - [ ] **AK-KDA-ISOLATED-JUDGE-1** [non-inference] Implement KDA-style isolated pass/fail judge with hidden holdout shapes, secret-seeded inputs, Stage-4 perturbed-input HIP-graph replay (anti-output-caching), type-matched per-output tolerances, 5-10s MI210 thermal settle, and compact gfx90a/znver5 hardware-note skills (`intake-4712`, `intake-4772`, `intake-4773`, `intake-4796`..`4798`) — done when: isolated judge rejects planted cached-output/hardcoded-shape canaries on 100% of synthetic negatives and passes clean baseline kernels across MI210/Zen 5.
- **Immediate deliverable (`RI-261226-02`, owner `handoffs/active/autokernel-akx-program.md`):**
  - [ ] **AK-AGENTV-FORUM-LINEAGE-1** [non-inference] Add run-scoped shared investigation forum, demand-sensitive GPU-credit accounting (charging verification runs), and Git-ancestry verified-record rewards to standalone AutoKernel campaigns (`intake-4710`, `intake-4765`) — done when: unit/replay tests verify credit conservation, verification debiting, and monotonic lineage reward attribution.

### P2 — ROCm/FlyDSL gfx90a Lowering Probe + llama.cpp HIP Variable-Shape VRAM Retention Audit
- **Primary owner:** `handoffs/active/kernel-champion-and-promotion.md` (`S1` · posture `cheap-screen-now`)
- **Project decision:** Test whether ROCm/FlyDSL can emit competitive gfx90a FP16/BF16 MFMA kernels and eliminate per-shape HIP scratch/graph VRAM leaks across variable sequence lengths.
- **Pinned implementation gap:** `epyc-root@5931ab026 handoffs/active/kernel-champion-and-promotion.md (INF-65); llama.cpp v14 HIP backend` — FlyDSL examples pin CDNA3/4 copy atoms without verified gfx90a A16W16 lowering, and llama.cpp HIP lacks a 200-request variable-shape VRAM drift regression test.
- **Operational opportunity & benefit:** Run FlyDSL gfx90a A16W16 probe with layout-categories oracle and audit HIP per-ubatch/graph buffer retention with long-run variable-shape replay. Either unlocks Python-DSL gfx90a MFMA kernel authoring (>=2% speedup) or stops cleanly; guarantees zero variable-shape VRAM leaks in production MI210 serving.
- **Execution & rigor controls (6-control floor):** Implementation: non-inference code audit; Probe: isolated MI210 benchmark/replay slot; Activation: promotion via INF-65 champion checklist. Frozen input manifests/digests, incumbent baseline comparison, retained per-item raw outputs, held-out splits/deterministic negative canaries, complete failure/invalid denominators, and predeclared stop/promotion gates are embedded directly in each task's `done when` contract.
- **Immediate deliverable (`RI-261226-03`, owner `handoffs/active/kernel-champion-and-promotion.md`):**
  - [ ] **V141-FLYDSL-GFX90A-A16W16-PROBE-1** [inference] Probe `ROCm/FlyDSL` `convert-gpu-to-rocdl{chipset=gfx90a}` + wave64 FP16/BF16 MFMA lowering with `ColfaxResearch/layout-categories` layout oracle on MI210 dense prefill GEMM (`intake-2703`, `intake-4711`, `intake-4792`) — done when: either a bit/tolerance-verified gfx90a GEMM beats stock rocBLAS/HIP by >=2% on M,N,K>=2048 or stops under the <2% futility rule with compiler-gap receipt.
- **Immediate deliverable (`RI-261226-04`, owner `handoffs/active/kernel-champion-and-promotion.md`):**
  - [ ] **V141-HIP-VARSHAPE-VRAM-LEAK-AUDIT-1** [inference] Audit `llama.cpp` HIP backend for per-shape/per-ubatch buffer and HIP-graph cache retention across variable prompt/decode lengths (per `vLLM-Ascend PR #27801` pattern) and add long-run variable-shape MI210 VRAM growth regression test (`intake-4717`) — done when: 200-request variable-shape replay holds MI210 RSS/VRAM slope <=0 MiB drift after warmup with zero per-shape leaks.

### P3 — lean-native Narrow-Accumulator AVX-512 Packing Screen + Bounded 1-Day Zen 5 / AMD-clang Compiler Audit (INF-88)
- **Primary owner:** `handoffs/active/cpu-decode-roofline-program.md` (`S2/S1` · posture `cheap-screen-now`)
- **Project decision:** Extract free CPU quantized dot-product speedups via SMT-certified delayed integer widening and catch Zen 5 / AMD clang gfx90a codegen regressions for INF-88.
- **Pinned implementation gap:** `epyc-root@5931ab026 handoffs/active/cpu-decode-roofline-program.md & amd-upstream-contribution.md (INF-88)` — Current Q4_K/IQ4/Q8_0 x Q8_K AVX-512 paths widen early without range-certified accumulator packing, and no bounded znver5 / AMD clang cost-model regression audit exists.
- **Operational opportunity & benefit:** Screen delayed vpmaddwd widening with SMT mismatch checks + run a strict 1-day GCC/Clang/AOCC znver5 & AMD clang gfx90a codegen audit. Potential >=2% KLD-exact Zen 5 CPU decode/verify speedup plus upstreamable INF-88 compiler bug reproducers; zero risk of silent numerical error.
- **Execution & rigor controls (6-control floor):** Implementation: offline SMT & disassembly; Probe: isolated EPYC Node 2+3 / MI210 benchmark slot; Activation: INF-65/INF-88 promotion. Frozen input manifests/digests, incumbent baseline comparison, retained per-item raw outputs, held-out splits/deterministic negative canaries, complete failure/invalid denominators, and predeclared stop/promotion gates are embedded directly in each task's `done when` contract.
- **Immediate deliverable (`RI-261226-05`, owner `handoffs/active/cpu-decode-roofline-program.md`):**
  - [ ] **CPU-LEANNATIVE-NARROW-ACC-SCREEN-1** [inference] Screen range-certified delayed integer widening (`vpmaddwd` packing bounds on `Q4_K`/`IQ4`/`Q8_0` x `Q8_K`) on Zen 5 AVX-512 with SMT overflow/equivalence checks, rotating benchmark order, and packed int16 VALU vs int8 MFMA MI210 design note (`intake-4713`..`4715`, `intake-4799`..`4801`) — done when: bit/KLD-exact candidate achieves >=2% Zen 5 dot-kernel speedup over incumbent or cleanly stops at <2%.
- **Immediate deliverable (`RI-261226-06`, owner `handoffs/active/amd-upstream-contribution.md`):**
  - [ ] **INF88-ZNVER5-AMDCLANG-1DAY-AUDIT-1** [non-inference] Run bounded 1-day compiler codegen audit across GCC/Clang/AOCC `-march=znver5` (gather, reduction reassoc, 256-bit/masked stores) and ROCm 6.2 vs newer AMD clang `gfx90a` VGPR/AGPR/`launch_bounds`, filing minimized confirmed reproducers to INF-88 (`intake-4716`) — done when: time-boxed 1-day disassembly/microbench report lists confirmed >=2% codegen regressions as minimized INF-88 reproducers or closes cleanly below 2%.

### P4 — StrideKV Batch-Shared Periodic Selection Reuse (s=2) on Qwen4 QSA (MI210) & DS41F Indexer (CPU) + MD5 Exactness Gate
- **Primary owner:** `handoffs/active/kv-cache-program.md` (`S1/S2` · posture `cheap-screen-now`)
- **Project decision:** Reduce sparse-attention indexer and KV-selection overhead on Qwen4-35B-A3B (MI210) and DS41F (EPYC CPU) at both B=1 and multi-slot concurrency.
- **Pinned implementation gap:** `epyc-root@5931ab026 handoffs/active/kv-cache-program.md (KVU-20/22..24) & deepseek-v41-flash-evaluation.md` — Current QSA and DS41F lightning indexers recompute selection on every decode step rather than sharing a stride s=2 retrieval clock across batched slots.
- **Operational opportunity & benefit:** Implement stride s=2 periodic selection reuse with CPU-executable schedule tests and token-id MD5 exactness harness across B=1 and B=4..16. Expected reduction in long-context indexer/decode latency (paper reported +24% B=1 to +49% B=32 on ShadowKV) while bounding KLD/recall drift.
- **Execution & rigor controls (6-control floor):** Implementation: CPU unit tests first; Probe: isolated MI210 & EPYC 48T bench slots; Activation: kv-cache-program KLD+speed gate. Frozen input manifests/digests, incumbent baseline comparison, retained per-item raw outputs, held-out splits/deterministic negative canaries, complete failure/invalid denominators, and predeclared stop/promotion gates are embedded directly in each task's `done when` contract.
- **Immediate deliverable (`RI-261226-07`, owner `handoffs/active/kv-cache-program.md`):**
  - [ ] **KV-STRIDEKV-S2-QSA-DS41F-1** [inference] Prototype `StrideKV` batch-shared periodic selection reuse (`W_t = Retrieve(q_t) if t mod s == 0 else W_{t-1}`, `s=2`, recent set always appended) with CPU-executable stride schedule unit tests and stock-vs-modified token-id MD5 exactness harness on Qwen4-35B-A3B QSA (MI210) and DS41F lightning indexer (CPU) (`intake-4721`, `intake-4774`, `intake-4804`) — done when: B=1 and B=4..16 long-context screen reports speedup and KLD/recall delta against stock baseline under predeclared >=5% speedup / zero-KLD-regression gate.

### P5 — Revived Looped Transformers Controller Screen (Training-Free Readouts, Altum Edit, CDB Roofline & LoopedWSP Fixtures)
- **Primary owner:** `handoffs/active/model-evaluation-queue.md` (`S1/S2` · posture `cheap-screen-now`)
- **Project decision:** Execute operator revival of looped transformers by testing zero-training halting controllers and Altum weight edits against the GPU-LOOP-3 gate (>=97% acc at <=0.6x compute).
- **Pinned implementation gap:** `epyc-root@5931ab026 handoffs/active/model-evaluation-queue.md (GPU-LOOP-1/2/3, M4 LoopMax/Ouro lane)` — Looped track lacked training-free confidence/agreement controllers, Altum zero-training edits, CDB latency roofline modeling, and deterministic float64 LoopedWSP numerics canaries.
- **Operational opportunity & benefit:** Build and run the revived MI210/CPU looped-controller evaluation screen with RAS 1-SE gating and R/2R/4R answer-invariance checks. Establishes whether training-free adaptive depth already clears >=97% acc at <=0.6x compute on MI210 before investing in heavier serving scheduler changes.
- **Execution & rigor controls (6-control floor):** Implementation: CPU LoopedWSP numerics & logit-lens harness; Probe: MI210 Ouro/LoopGrow evaluation slot; Activation: GPU-LOOP-3 + RAS 1-SE. Frozen input manifests/digests, incumbent baseline comparison, retained per-item raw outputs, held-out splits/deterministic negative canaries, complete failure/invalid denominators, and predeclared stop/promotion gates are embedded directly in each task's `done when` contract.
- **Immediate deliverable (`RI-261226-08`, owner `handoffs/active/model-evaluation-queue.md`):**
  - [ ] **GPU-LOOP-REVIVAL-CONTROLLER-SCREEN-1** [inference] Revive looped-transformer evaluation harness on MI210/CPU: evaluate training-free confidence (entropy/top-1/margin) + consecutive-loop agreement (`p>=0.9`) controllers, `Altum` zero-training weight edit (`MLP gain x1.1` + `W_U x0.8` hesitation suppression), CDB latency roofline `t(B)=delta+(gamma+alpha*L)*B`, KL effective-depth logit-lens, and `LoopedWSP` float64 + `R/2R/4R` invariance fixtures (`intake-4724`..`4730`, `4775`, `4781`, `4782`, `4809`, `4820`) — done when: controller report settles GPU-LOOP-3 gate (>=97% max-depth acc at <=0.6x compute + RAS 1-SE) on frozen held-out math/code suites.

### P6 — 4-Layer Open-Weight Model Backdoor Defense Plan & monty_repl Default-ON Confinement
- **Primary owner:** `handoffs/active/stack-lifecycle-program.md` (`S3` · posture `primitive-now`)
- **Project decision:** Close GGUF Jinja template hijacks, LoRA/GRPO structured-output backdoors (Kerkoporta), and agent-targeted RAT/miner payloads across epyc-root, epyc-orchestrator, and graphene-root.
- **Pinned implementation gap:** `epyc-orchestrator@64cabac49 src/features.py:302,1119 (monty_repl=False), src/repl_environment/monty_adapter.py:3,168, src/security/tool_output_envelope.py` — monty_repl remains default OFF (False), model launch lacks mandatory --chat-template-file override and GGUF Jinja static scan, and preexec_gate lacks Kerkoporta interpreter/rc/exfil blocks.
- **Operational opportunity & benefit:** Land Layer 1-2 artifact admission (SHA-256, GGUF scan, --chat-template-file, behavioral canary) and Layer 3-4 runtime containment (hardened preexec_gate, reasoning monitor, default-deny egress, monty_repl default-ON). Blocks real-world open-weight supply-chain and structured-output backdoors with zero throughput penalty on legitimate inference.
- **Execution & rigor controls (6-control floor):** Implementation: non-inference security PRs & adversarial unit suites; Probe: planted 4-line GGUF & Kerkoporta canary tests; Activation: immediate default-ON after regression green. Frozen input manifests/digests, incumbent baseline comparison, retained per-item raw outputs, held-out splits/deterministic negative canaries, complete failure/invalid denominators, and predeclared stop/promotion gates are embedded directly in each task's `done when` contract.
- **Immediate deliverable (`RI-261226-09`, owner `handoffs/active/stack-lifecycle-program.md`):**
  - [ ] **SEC-MODEL-4LAYER-L1L2-ADMISSION-1** [non-inference] Implement Layers 1-2 of the 4-layer open-weight backdoor defense across `epyc-root`, `epyc-orchestrator`, and `graphene-root`: trusted lineage + SHA-256 artifact pins, GGUF static metadata/Jinja template scanner + hard `--chat-template-file` launch override, LoRA weight-delta fingerprint, and Kerkoporta tool-result behavioral canary screen (`intake-4737`, `intake-4738`, `intake-4740`) — done when: CI/admission gate blocks planted 4-line GGUF Jinja backdoor and unpinned SHA artifacts, and behavioral canary harness runs cleanly against served base vs candidate checkpoints.
- **Immediate deliverable (`RI-261226-10`, owner `handoffs/active/harness-program.md`):**
  - [ ] **SEC-MODEL-4LAYER-L3L4-MONTY-1** [non-inference] Implement Layers 3-4 runtime containment in `epyc-orchestrator`: harden `src/security/tool_output_envelope.py:preexec_gate` (interpreter destructive calls, shell-rc persistence, cmd-sub GET exfil, reverse shells), add logging-only `reasoning_content` co-emitted tool-call monitor, enforce default-deny egress + `.env` exclusion + read-only shell rc, and audit/promote `monty_repl` from default `False` (`src/features.py:302,1119`) to default-ON with fail-closed fallback confinement (`intake-4739`, `intake-4740`) — done when: adversarial preexec/exfil/REPL-escape unit tests pass 100% and `monty_repl` default-ON passes full REPL regression suite.

### P7 — Anti-Goodhart EvalTower Diagnostics (P/R/tau, PPI++, Keel Repetition) + AutoPilot RAS 1-SE & GEPA omni Engine
- **Primary owner:** `handoffs/active/autopilot-program.md` (`S3` · posture `primitive-now`)
- **Project decision:** Prevent verifier-gaming / benchmark-distortion promotions across EvalTower, AutoPilot, and Colab RL, and unify AutoPilot species search under GEPA omni.
- **Pinned implementation gap:** `epyc-orchestrator@64cabac49 scripts/autopilot/lexicographic_selection.py, scripts/autopilot/species/gepa_optimizer.py, src/llm_primitives/inference.py` — EvalTower lacks per-candidate R_i/P_i distortion checks and PPI++ Oracle debiasing; AutoPilot selection lacks RAS 1-SE + min-over-gates + GEPA Task/Engine/Result & best_of_n control.
- **Operational opportunity & benefit:** Add P/R/tau + PPI++ + Keel zlib repetition screen to EvalTower and RAS 1-SE + GEPA Task/Engine/Result + preflight to AutoPilot. Eliminates silent Goodhart reward-hacking and noisy false promotions while enabling clean multi-engine prompt/kernel search.
- **Execution & rigor controls (6-control floor):** Implementation: non-inference unit & frozen-trace replay tests; Probe: offline replay on archived AutoPilot/T4 trajectories; Activation: promote after replay gate passes. Frozen input manifests/digests, incumbent baseline comparison, retained per-item raw outputs, held-out splits/deterministic negative canaries, complete failure/invalid denominators, and predeclared stop/promotion gates are embedded directly in each task's `done when` contract.
- **Immediate deliverable (`RI-261226-11`, owner `handoffs/active/eval-tower-program.md`):**
  - [ ] **EV-GOODHART-PR-TAU-PPI-1** [non-inference] Add anti-Goodhart verifier diagnostics to EvalTower: stratified Oracle-adjudicated `P/R/tau` + per-candidate `R_i/P_i` audit, Goodhart-mirage proxy-vs-Oracle halt monitor, per-item weighted rubric scoring (replacing unweighted All-Pass / AND-stacked dual judges), 5-20% Oracle PPI++ leaderboard debiasing, and offline comparison of `Keel` `zlib <15%` repetition detector against `_detect_streaming_repetition` (`intake-4741`, `intake-4776`) — done when: unit/replay suite verifies `R_i/P_i` distortion detection, PPI++ CI calibration, and repetition-loop F1 on frozen traces.
- **Immediate deliverable (`RI-261226-12`, owner `handoffs/active/autopilot-program.md`):**
  - [ ] **AP-RAS-1SE-AND-GEPA-OMNI-1** [non-inference] Upgrade `scripts/autopilot/lexicographic_selection.py` (`compare_lexicographic`) with RAS composite 1-SE keep rule + capped min-over-gates `S_c=min{c,D,L}` + shuffled-target memorization guard + preflight checklist, and refactor `scripts/autopilot/species/gepa_optimizer.py` to the GEPA `omni` `Task/Engine/Result` protocol with independent `best_of_n` control, atomic eval reservations, and saturation-aware outcomes (`intake-886`, `intake-4742`..`4744`, `intake-4769`, `intake-4786`..`4788`, `intake-4810`..`4812`, `intake-4823`..`4827`) — done when: offline replay tests confirm 1-SE gate blocks noisy promotions and GEPA engine adapter passes typed contract + preflight tests.

### P8 — Unified User-Facing Linux Computer-Use & Sandboxed T3/UFH Harness
- **Primary owner:** `handoffs/active/harness-program.md` (`S3` · posture `primitive-now`)
- **Project decision:** Assemble a secure, low-latency Linux desktop/browser/terminal CUA adapter for our T3/UFH harness without adopting Skypro or 2captcha.
- **Pinned implementation gap:** `epyc-orchestrator@64cabac49 src/reviewer/t3code_evidence_boundary.py, src/mcp_client.py; handoffs/active/harness-program.md` — T3/UFH lacks an accessibility-first Linux desktop MCP server inside a private Wayland/D-Bus sandbox with screen-generation approvals, reconnect replay, and anti-CAPTCHA scraping refusal.
- **Operational opportunity & benefit:** Integrate computer-use-linux (AT-SPI2) + agent-workspace-linux sandbox + TerpPilot/ZeroDive/dsh-Go/FlashCUA/DeepSeek-Intelligent-UI/magic-scraper(no-2captcha) contracts. Delivers deterministic sub-second desktop observation/action with strict isolation and zero CAPTCHA/security policy violations.
- **Execution & rigor controls (6-control floor):** Implementation: non-inference harness & MCP adapter code; Probe: isolated sandboxed Wayland/AT-SPI2 integration tests; Activation: opt-in T3 CUA profile after approval boundary tests. Frozen input manifests/digests, incumbent baseline comparison, retained per-item raw outputs, held-out splits/deterministic negative canaries, complete failure/invalid denominators, and predeclared stop/promotion gates are embedded directly in each task's `done when` contract.
- **Immediate deliverable (`RI-261226-13`, owner `handoffs/active/harness-program.md`):**
  - [ ] **UFH-LINUX-CUA-SANDBOX-HARNESS-1** [non-inference] Build unified Linux CUA & T3/UFH harness adapter combining accessibility-first AT-SPI2 handles (`computer-use-linux`, excluding `run_shell`/`js` & unencrypted HTTP) inside private Wayland/D-Bus/overlay sandboxes (`agent-workspace-linux`), screen-generation-scoped approvals (`TerpPilot`/`t3code_evidence_boundary.py`), stop-on-first-failure streamed action plans (`ZeroDive`), `dsh-Go`/`ds-harness-remote` reconnect/seat-approval envelopes, compact `FlashCUA` RIL timing, progressive sandboxed widgets (`DeepSeek Intelligent UI`), and local provenance scraping (`magic-scraper` with 2captcha permanently disabled & fail-closed CAPTCHA refusal) (`intake-4745`..`4747`, `4749`, `4771`, `4794`, `4795`, `4818`, `4819`, `4821`, `4822`, `4834`) — done when: isolated sandbox integration tests verify AT-SPI2 action verification, stale screen-generation rejection, reconnect replay, and fail-closed CAPTCHA/shell-tool refusal.

### P9 — Colab <1 G4-h KnowLine-4B-Gen5.5 K-FAC/Laplace-LoRA Calibration, EK-FAC Pruning & Forward-Only Serving Bridge
- **Primary owner:** `handoffs/active/colab-training-program.md` (`S4/S2` · posture `cheap-screen-now`)
- **Project decision:** Beat incumbent :8198 KnowLine-4B-Gen5.5 folded-temperature ECE (0.1050) at <=31.5 ms p50 using <1 G4-h from the ~1,673 CU Colab budget.
- **Pinned implementation gap:** `epyc-orchestrator@64cabac49 src/typed_decisions/decision_backend_pin.py:61 (KNOWLINE_FOLDED_NORM_TEMPERATURES=1.50), src/llm_primitives/stat_tests.py (expected_calibration_error)` — Incumbent KnowLine uses static scalar temperature folding without epistemic uncertainty or EK-FAC training-example pruning, and forward-only llama.cpp cannot compute per-query Jacobians.
- **Operational opportunity & benefit:** Fit bayesian_lora K-FAC Laplace + EK-FAC 256-example influence pruning on Colab (<1 G4-h) and distill a forward-only per-query variance/temperature head for :8198. Lower held-out route-family ECE/NLL and mislabel removal while preserving <=31.5 ms p50 serving latency on :8198.
- **Execution & rigor controls (6-control floor):** Implementation: Colab package preparation; Probe: <1 G4-h Colab G4/A100 run + local :8198 latency bench; Activation: promote only if ECE < 0.1050 & p50 <= 31.5 ms. Frozen input manifests/digests, incumbent baseline comparison, retained per-item raw outputs, held-out splits/deterministic negative canaries, complete failure/invalid denominators, and predeclared stop/promotion gates are embedded directly in each task's `done when` contract.
- **Immediate deliverable (`RI-261226-14`, owner `handoffs/active/colab-training-program.md`):**
  - [ ] **COLAB-KNOWLINE-LAPLACE-EKFAC-1** [non-inference] Run <1 G4-h Colab calibration & EK-FAC mislabel-pruning pilot on `:8198` `KnowLine-4B-Gen5.5` `r=8` LoRA using `bayesian_lora` low-rank K-FAC Laplace (`calculate_kronecker_factors` + `model_evidence` + `jacobian_mean/variance`, excluding diagonal Fisher) + 256-example EK-FAC influence scan, head-to-head against incumbent folded `T=1.50` (`ECE 0.1050` in `decision_backend_pin.py:61`), and distill a forward-only per-query variance/temperature head (or last-layer probit) for `:8198` (`intake-4759`..`4761`, `4783`, `4784`) — done when: held-out route-family ECE beats 0.1050 without accuracy loss AND forward-only `:8198` serving stays <=31.5 ms p50 (or stops cleanly under <1 G4-h cap).

### P10 — Colab JEPA Pilots A & B (MEM-SWM-LITE ~100M Encoder + 1-4B Auxiliary LLM-JEPA SFT with Fish-135M Controls)
- **Primary owner:** `handoffs/active/colab-training-program.md` (`S4` · posture `cheap-screen-now`)
- **Project decision:** Test whether JEPA latent world-model representations improve MEM-SWM-LITE / advisory escalation (Pilot A) and 1-4B SFT generalization (Pilot B) within 4-14 G4-h.
- **Pinned implementation gap:** `epyc-orchestrator@64cabac49 src/graph/decision_gates.py::_should_escalate; handoffs/active/memory-program.md & colab-training-program.md` — MEM-SWM-LITE and escalation gates lack a learned latent successor/energy ranker, and prior SFT lacks an auxiliary JEPA predictive loss verified against untouched-base erosion.
- **Operational opportunity & benefit:** Run bounded Pilot A (~2-6 G4-h ~100M LeJEPA/SIGReg+SALT+LR-JEPA) and Pilot B (+2-8 G4-h 1-4B LLM-JEPA SFT) with mandatory Fish-135M 3-arm controls & 13-token overlap filter. Provides rigorous go/no-go evidence on JEPA latent memory/escalation and SFT transfer within <1% of our ~1,673 CU Colab budget.
- **Execution & rigor controls (6-control floor):** Implementation: Colab prep scripts; Probe: bounded <=6 G4-h and <=8 G4-h Colab runs; Activation: promote encoder/adapter only on >+3 pp paired bootstrap gain. Frozen input manifests/digests, incumbent baseline comparison, retained per-item raw outputs, held-out splits/deterministic negative canaries, complete failure/invalid denominators, and predeclared stop/promotion gates are embedded directly in each task's `done when` contract.
- **Immediate deliverable (`RI-261226-15`, owner `handoffs/active/colab-training-program.md`):**
  - [ ] **COLAB-JEPA-PILOT-A-SWM-ENCODER-1** [non-inference] Run ~2-6 G4-h Colab JEPA Pilot A training a ~100M `LeJEPA/SIGReg` + `SALT` frozen-teacher + `Language-Reasoning JEPA` one-step energy ranker for `MEM-SWM-LITE` and advisory escalation (`src/graph/decision_gates.py::_should_escalate`), enforced with 13-token <2% overlap filter, paired bootstrap (~3 pp noise floor), and rank/collapse diagnostics (`intake-4753`..`4758`, `4785`, `4805`, `4806`) — done when: held-out skill/state retrieval or escalation AUC clears +3 pp paired bootstrap over frozen-embedding baseline without representation collapse (or stops at <=6 G4-h).
- **Immediate deliverable (`RI-261226-16`, owner `handoffs/active/colab-training-program.md`):**
  - [ ] **COLAB-JEPA-PILOT-B-AUX-SFT-1** [non-inference] Run +2-8 G4-h Colab JEPA Pilot B adding auxiliary cosine `LLM-JEPA` loss (`galilai-group/llm-jepa`, `DLLM-JEPA` asymmetric-view diagnostics) to 1-4B Colab SFT with mandatory `Fish-135M` three-arm controls (untouched base vs continued SFT without JEPA vs continued SFT + JEPA) and joint rank/LM-loss guardrails (`intake-4753`, `4754`, `4756`, `4758`, `4785`, `4805`, `4806`) — done when: JEPA SFT arm beats BOTH untouched base and matched non-JEPA SFT on held-out code/QA tasks beyond the 3 pp bootstrap floor without general-LM degradation (or stops at <=8 G4-h).

### P11 — Colab Loop-Adapter-on-Frozen-Incumbent Pilot (4-10 G4-h + Local MI210 GPU-LOOP-3 Gate)
- **Primary owner:** `handoffs/active/colab-training-program.md` (`S4/S1` · posture `cheap-screen-now`)
- **Project decision:** Train a compact ~250-300 MB loop adapter on a frozen served incumbent (Q38FN/Qwen4-35B-A3B after <=1.7B smoke) to unlock adaptive-depth serving without full pretraining.
- **Pinned implementation gap:** `epyc-root@5931ab026 handoffs/active/colab-training-program.md & model-evaluation-queue.md (GPU-LOOP-1/2/3)` — No frozen-incumbent loop adapter combining BO(h,e), late 2->4 depth growth, GDL/DDL delta residual, lookahead supervision, and VQ collapse probes exists yet.
- **Operational opportunity & benefit:** Run 4-10 G4-h Colab loop-adapter pilot, audit VQ continuity collapse & R/2R/4R invariance, and benchmark real wall-time vs quality on MI210 against GPU-LOOP-3. Could enable serve-time depth/compute scaling on our existing production incumbents while keeping VRAM overhead <=300 MB.
- **Execution & rigor controls (6-control floor):** Implementation: Colab recipe prep; Probe: <=10 G4-h Colab run + isolated MI210 benchmark; Activation: >=97% max-depth acc at <=0.6x compute + RAS 1-SE. Frozen input manifests/digests, incumbent baseline comparison, retained per-item raw outputs, held-out splits/deterministic negative canaries, complete failure/invalid denominators, and predeclared stop/promotion gates are embedded directly in each task's `done when` contract.
- **Immediate deliverable (`RI-261226-17`, owner `handoffs/active/colab-training-program.md`):**
  - [ ] **COLAB-LOOP-ADAPTER-INCUMBENT-1** [non-inference] Run ~4-10 G4-h Colab loop-adapter-on-frozen-incumbent pilot (`~250-300 MB` adapter; <=1.7B smoke then `Q38FN`/`Qwen4-35B-A3B`) combining `BO(h,e)=RMSNorm(h)+alpha*e`, late `2->4` depth growth (70-80% tokens, 40-step LR re-warm), GDL/DDL scalar delta write, lookahead depth supervision (`rho=0.99`), optional `<copy>`/`LayerRoPE` arm, and `Q-Latent` VQ continuity collapse probe (`intake-4723`, `4724`, `4728`, `4734`..`4736`, `4768`, `4775`, `4777`, `4780`, `4807`, `4808`, `4820`, `4835`) — done when: adapter avoids VQ collapse, passes `R/2R/4R` answer invariance, and clears local MI210 wall-time + `GPU-LOOP-3` gate (>=97% acc at <=0.6x compute) + RAS 1-SE (or stops cleanly at <=10 G4-h).

### P12 — Zero-Cost Colab RL Data Packing (THD + KK + GRPO Tree), NPO Forgetting/Top-128+Tail Metrics & SubCuber A100 Screen
- **Primary owner:** `handoffs/active/colab-training-program.md` (`S4` · posture `primitive-now`)
- **Project decision:** Accelerate every planned Colab SFT/RL run at 0 extra G4-h, attach NPO forgetting/logprob receipts to V141/OpenFrontier jobs, and screen SubCuber on A100 before any HIP porting.
- **Pinned implementation gap:** `epyc-inference-research@478a77892 scripts/colab_prep/colab_dm_transition_lora.py & distill_dwc_cdopd_trainer.py` — Colab trainers still use padded batches without THD cu_seqlens / Karmarkar-Karp / GRPO tree packing, lack dPPL* forgetting & top-128+tail receipts, and SubCuber lacks an A100 baseline check.
- **Operational opportunity & benefit:** Upgrade Colab collators/trainers with exact-gradient THD/KK/GRPO packing + NPO dPPL*/top-128+tail receipts, and run <0.5 G4-h A100 SubCuber FP16 prefill GEMM screen. Immediate >=1.5x Colab training throughput (saving CU across P9-P11 & OpenFrontier-10K), anti-forgetting observability, and cheap evidence gating gfx90a Strassen-Winograd.
- **Execution & rigor controls (6-control floor):** Implementation: non-inference packing & metric unit tests; Probe: <0.5 G4-h A100 SubCuber screen; Activation: immediate default for Colab prep. Frozen input manifests/digests, incumbent baseline comparison, retained per-item raw outputs, held-out splits/deterministic negative canaries, complete failure/invalid denominators, and predeclared stop/promotion gates are embedded directly in each task's `done when` contract.
- **Immediate deliverable (`RI-261226-18`, owner `handoffs/active/colab-training-program.md`):**
  - [ ] **COLAB-RL-PACKING-AND-NPO-METRICS-1** [non-inference] Land 0-extra-G4-h Colab data-plane & metric upgrades in `scripts/colab_prep/colab_dm_transition_lora.py` and `distill_dwc_cdopd_trainer.py`: flat/THD `cu_seqlens` sequence packing + Karmarkar-Karp dynamic batching + prefix-shared GRPO tree packing + explicit accumulation denominator (skipping multi-node Ray/RDMA), add `NPO` temperature-calibrated forgetting metrics (`dPPL`, `dPPL*`, sharpening gap) + top-128+tail FP64 logprob logging + `verify_tables.py` receipt verifier, and run a bounded <0.5 G4-h Colab A100 `microsoft/subcuber` FP16 prefill GEMM screen (`level=1`, `M,N,K>=2048`) (`intake-4708`, `4709`, `4751`, `4752`, `4762`, `4772`) — done when: packing unit tests prove exact gradient/mask parity with >=1.5x throughput gain, forgetting/logprob receipts attach to Colab jobs, and A100 SubCuber screen records real FP16 speedup vs cuBLAS (>=5% triggers gfx90a HIP follow-up).

## Durable Monitors (`M1`–`M6`), Knowledge-Only (`K1`–`K2`) & Explicit Declines (`D1`–`D5`)

- **`M1` (`handoffs/active/kv-cache-program.md`, `monitor`):** Monitor: MFlashKV Qwen4-35B-A3B Host-DDR5 Prefetch & 65 MiB Indexer-Q Delta — Closed as durable monitor M1; immediate StrideKV path prioritized in P4 and raw NVMe overwrite declined in D5. Trigger/condition: Monitor-only; trigger: Qwen4 DDR5 KV offload miss latency >25% of decode step after P4 lands.
- **`M2` (`handoffs/active/model-evaluation-queue.md`, `monitor`):** Monitor: Ling-3.3-flash (MIT 560B/25B MoE) + DSpark Draft for EPYC 1.13 TB DDR5 — Closed as durable monitor M2 with observable upstream llama.cpp trigger. Trigger/condition: Monitor-only; trigger: upstream llama.cpp PR merges Ling-3.3 KDA/CSA support.
- **`M3` (`handoffs/active/colab-training-program.md`, `monitor`):** Monitor: NPO Ratio-Free PMD RL Arm (4-10 G4-h), Optional L2WM (1-2 G4-h) & modded-nanogpt/LayerRoPE Drafter Recipes — Closed as durable monitor M3 with clear separation from immediately actionable P12 metrics/packing. Trigger/condition: Monitor-only; trigger: operator clears RL smoke or lifts HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO.
- **`M4` (`handoffs/active/kv-cache-program.md`, `monitor`):** Watchlist Monitor: Merc (ayaangazali/merc) under Strict External Content Quarantine — Closed as strict unverified watchlist M4 per operator steering #11. Trigger/condition: Monitor-only; trigger: independent third-party reproduction passes >=90% 1M+ needle recall with exact parity.
- **`M5` (`handoffs/active/quantization-and-low-bit.md`, `monitor`):** Monitor: Microsoft Olive/Recipes, FITQ 2.0 Delta, Local OR-Tools/HiGHS MCP & RecurSearch — Closed as durable monitor M5 covering Clusters 8, 14 (RecurSearch), and 15 (local alternative to Orion). Trigger/condition: Monitor-only; triggers: ONNX auxiliary latency bottleneck, FITQ 2.0 wave64 fix, local OR-solver need, or RecurSearch arXiv release.
- **`M6` (`handoffs/active/speculative-decoding.md`, `monitor`):** Monitor: Clean-Room Serving Invariants from llm.asm (MITNC-1.0 Firewall) — Closed as durable monitor M6 with hard MITNC-1.0 zero-code-reuse firewall. Trigger/condition: Monitor-only; trigger: measured multi-slot DF2 verifier KV OOM/overhead or HTTP head-of-line blocking.
- **`K1` (`handoffs/active/memory-program.md`, `knowledge-only`):** Knowledge-Only: Weight-Space Programming, Graph-Looped Transformer & Orb/Scribe Architecture Notes — Closed as knowledge-only K1 with clear cross-reference to P5/P11. Trigger/condition: Knowledge-only; no active checkbox or execution trigger.
- **`K2` (`handoffs/active/harness-program.md`, `knowledge-only`):** Knowledge-Only Threat Model: Skypro Protected-Window Capture & Input Attribution Limits — Closed as knowledge-only K2 per explicit operator steering #15. Trigger/condition: Knowledge-only; runtime installation/adoption permanently prohibited (D2).
- **Explicit Declines (Zero Build-Cost-Only Declines):**
  - **`D1` (`intake-3057`, `intake-4766` — `alesha-pro/llm.asm`):** Code/SASS/scripts/derived-weights reuse declined on **MITNC-1.0 license flow-down firewall** (clean-room invariants isolated in `M6`).
  - **`D2` (`intake-4748` — `tu95/Skypro`):** Runtime/driver adoption declined on **concealment/security policy** (defensive threat-model only in `K2`).
  - **`D3` (`intake-4749` — `Abomination81/magic-scraper`):** `2captcha` / CAPTCHA-solving integration declined on **anti-CAPTCHA policy** (fail-closed refusal on challenges in `P8`).
  - **`D4` (`intake-4750` — `orion.slai.edu.cn`):** Hosted endpoint declined on **strict TLS refusal (self-signed cert) + hosted data privacy boundary** (local HiGHS/SCIP/OR-Tools/Ipopt MCP tracked in `M5`).
  - **`D5` (`intake-4708`, `4719`, `4724`, `4726`, `4760`):** Post-hoc Ouro-style frozen-trajectory exit gates (empirically inferior in `4724`/`4726`), GPU raw-NVMe destructive partition overwrite (`4719` risks RAID0 data loss), diagonal-Fisher Laplace (`4760` regresses ARC-E ECE `16.6` vs `13.4`), and `SubCubic-LLM` on batch-1 quantized decode (`4708` `<128`-row cubic cutoff / memory-bound) — all declined on concrete empirical/technical grounds.

## Complete recommendation mapping

| Ledger row | Source or review | Retained recommendation | Terminal plan mapping |
|---|---|---|---|
| RI-261226-01 | intake-4712 | [non-inference] Implement KDA-style isolated pass/fail judge with hidden holdout shapes, secret-seeded inputs, Stage-4 perturbed-input HIP-graph replay (anti-output-caching), type-matched per-output tolerances, 5-10s MI210 thermal settle, and compact gfx90a/znver5 hardware-note skills (`intake-4712`, `intake-4772`, `intake-4773`, `intake-4796`..`4798`) | P1 / AK-KDA-ISOLATED-JUDGE-1 |
| RI-261226-02 | intake-4710 | [non-inference] Add run-scoped shared investigation forum, demand-sensitive GPU-credit accounting (charging verification runs), and Git-ancestry verified-record rewards to standalone AutoKernel campaigns (`intake-4710`, `intake-4765`) | P1 / AK-AGENTV-FORUM-LINEAGE-1 |
| RI-261226-03 | intake-2703 | [inference] Probe `ROCm/FlyDSL` `convert-gpu-to-rocdl{chipset=gfx90a}` + wave64 FP16/BF16 MFMA lowering with `ColfaxResearch/layout-categories` layout oracle on MI210 dense prefill GEMM (`intake-2703`, `intake-4711`, `intake-4792`) | P2 / V141-FLYDSL-GFX90A-A16W16-PROBE-1 |
| RI-261226-04 | intake-4717 | [inference] Audit `llama.cpp` HIP backend for per-shape/per-ubatch buffer and HIP-graph cache retention across variable prompt/decode lengths (per `vLLM-Ascend PR #27801` pattern) and add long-run variable-shape MI210 VRAM growth regression test (`intake-4717`) | P2 / V141-HIP-VARSHAPE-VRAM-LEAK-AUDIT-1 |
| RI-261226-05 | intake-4713 | [inference] Screen range-certified delayed integer widening (`vpmaddwd` packing bounds on `Q4_K`/`IQ4`/`Q8_0` x `Q8_K`) on Zen 5 AVX-512 with SMT overflow/equivalence checks, rotating benchmark order, and packed int16 VALU vs int8 MFMA MI210 design note (`intake-4713`..`4715`, `intake-4799`..`4801`) | P3 / CPU-LEANNATIVE-NARROW-ACC-SCREEN-1 |
| RI-261226-06 | intake-4716 | [non-inference] Run bounded 1-day compiler codegen audit across GCC/Clang/AOCC `-march=znver5` (gather, reduction reassoc, 256-bit/masked stores) and ROCm 6.2 vs newer AMD clang `gfx90a` VGPR/AGPR/`launch_bounds`, filing minimized confirmed reproducers to INF-88 (`intake-4716`) | P3 / INF88-ZNVER5-AMDCLANG-1DAY-AUDIT-1 |
| RI-261226-07 | intake-4721 | [inference] Prototype `StrideKV` batch-shared periodic selection reuse (`W_t = Retrieve(q_t) if t mod s == 0 else W_{t-1}`, `s=2`, recent set always appended) with CPU-executable stride schedule unit tests and stock-vs-modified token-id MD5 exactness harness on Qwen4-35B-A3B QSA (MI210) and DS41F lightning indexer (CPU) (`intake-4721`, `intake-4774`, `intake-4804`) | P4 / KV-STRIDEKV-S2-QSA-DS41F-1 |
| RI-261226-08 | intake-4726 | [inference] Revive looped-transformer evaluation harness on MI210/CPU: evaluate training-free confidence (entropy/top-1/margin) + consecutive-loop agreement (`p>=0.9`) controllers, `Altum` zero-training weight edit (`MLP gain x1.1` + `W_U x0.8` hesitation suppression), CDB latency roofline `t(B)=delta+(gamma+alpha*L)*B`, KL effective-depth logit-lens, and `LoopedWSP` float64 + `R/2R/4R` invariance fixtures (`intake-4724`..`4730`, `4775`, `4781`, `4782`, `4809`, `4820`) | P5 / GPU-LOOP-REVIVAL-CONTROLLER-SCREEN-1 |
| RI-261226-09 | intake-4737 | [non-inference] Implement Layers 1-2 of the 4-layer open-weight backdoor defense across `epyc-root`, `epyc-orchestrator`, and `graphene-root`: trusted lineage + SHA-256 artifact pins, GGUF static metadata/Jinja template scanner + hard `--chat-template-file` launch override, LoRA weight-delta fingerprint, and Kerkoporta tool-result behavioral canary screen (`intake-4737`, `intake-4738`, `intake-4740`) | P6 / SEC-MODEL-4LAYER-L1L2-ADMISSION-1 |
| RI-261226-10 | intake-4739 | [non-inference] Implement Layers 3-4 runtime containment in `epyc-orchestrator`: harden `src/security/tool_output_envelope.py:preexec_gate` (interpreter destructive calls, shell-rc persistence, cmd-sub GET exfil, reverse shells), add logging-only `reasoning_content` co-emitted tool-call monitor, enforce default-deny egress + `.env` exclusion + read-only shell rc, and audit/promote `monty_repl` from default `False` (`src/features.py:302,1119`) to default-ON with fail-closed fallback confinement (`intake-4739`, `intake-4740`) | P6 / SEC-MODEL-4LAYER-L3L4-MONTY-1 |
| RI-261226-11 | intake-4741 | [non-inference] Add anti-Goodhart verifier diagnostics to EvalTower: stratified Oracle-adjudicated `P/R/tau` + per-candidate `R_i/P_i` audit, Goodhart-mirage proxy-vs-Oracle halt monitor, per-item weighted rubric scoring (replacing unweighted All-Pass / AND-stacked dual judges), 5-20% Oracle PPI++ leaderboard debiasing, and offline comparison of `Keel` `zlib <15%` repetition detector against `_detect_streaming_repetition` (`intake-4741`, `intake-4776`) | P7 / EV-GOODHART-PR-TAU-PPI-1 |
| RI-261226-12 | intake-4742 | [non-inference] Upgrade `scripts/autopilot/lexicographic_selection.py` (`compare_lexicographic`) with RAS composite 1-SE keep rule + capped min-over-gates `S_c=min{c,D,L}` + shuffled-target memorization guard + preflight checklist, and refactor `scripts/autopilot/species/gepa_optimizer.py` to the GEPA `omni` `Task/Engine/Result` protocol with independent `best_of_n` control, atomic eval reservations, and saturation-aware outcomes (`intake-886`, `intake-4742`..`4744`, `intake-4769`, `intake-4786`..`4788`, `intake-4810`..`4812`, `intake-4823`..`4827`) | P7 / AP-RAS-1SE-AND-GEPA-OMNI-1 |
| RI-261226-13 | intake-4745 | [non-inference] Build unified Linux CUA & T3/UFH harness adapter combining accessibility-first AT-SPI2 handles (`computer-use-linux`, excluding `run_shell`/`js` & unencrypted HTTP) inside private Wayland/D-Bus/overlay sandboxes (`agent-workspace-linux`), screen-generation-scoped approvals (`TerpPilot`/`t3code_evidence_boundary.py`), stop-on-first-failure streamed action plans (`ZeroDive`), `dsh-Go`/`ds-harness-remote` reconnect/seat-approval envelopes, compact `FlashCUA` RIL timing, progressive sandboxed widgets (`DeepSeek Intelligent UI`), and local provenance scraping (`magic-scraper` with 2captcha permanently disabled & fail-closed CAPTCHA refusal) (`intake-4745`..`4747`, `4749`, `4771`, `4794`, `4795`, `4818`, `4819`, `4821`, `4822`, `4834`) | P8 / UFH-LINUX-CUA-SANDBOX-HARNESS-1 |
| RI-261226-14 | intake-4760 | [non-inference] Run <1 G4-h Colab calibration & EK-FAC mislabel-pruning pilot on `:8198` `KnowLine-4B-Gen5.5` `r=8` LoRA using `bayesian_lora` low-rank K-FAC Laplace (`calculate_kronecker_factors` + `model_evidence` + `jacobian_mean/variance`, excluding diagonal Fisher) + 256-example EK-FAC influence scan, head-to-head against incumbent folded `T=1.50` (`ECE 0.1050` in `decision_backend_pin.py:61`), and distill a forward-only per-query variance/temperature head (or last-layer probit) for `:8198` (`intake-4759`..`4761`, `4783`, `4784`) | P9 / COLAB-KNOWLINE-LAPLACE-EKFAC-1 |
| RI-261226-15 | intake-4755 | [non-inference] Run ~2-6 G4-h Colab JEPA Pilot A training a ~100M `LeJEPA/SIGReg` + `SALT` frozen-teacher + `Language-Reasoning JEPA` one-step energy ranker for `MEM-SWM-LITE` and advisory escalation (`src/graph/decision_gates.py::_should_escalate`), enforced with 13-token <2% overlap filter, paired bootstrap (~3 pp noise floor), and rank/collapse diagnostics (`intake-4753`..`4758`, `4785`, `4805`, `4806`) | P10 / COLAB-JEPA-PILOT-A-SWM-ENCODER-1 |
| RI-261226-16 | intake-4753 | [non-inference] Run +2-8 G4-h Colab JEPA Pilot B adding auxiliary cosine `LLM-JEPA` loss (`galilai-group/llm-jepa`, `DLLM-JEPA` asymmetric-view diagnostics) to 1-4B Colab SFT with mandatory `Fish-135M` three-arm controls (untouched base vs continued SFT without JEPA vs continued SFT + JEPA) and joint rank/LM-loss guardrails (`intake-4753`, `4754`, `4756`, `4758`, `4785`, `4805`, `4806`) | P10 / COLAB-JEPA-PILOT-B-AUX-SFT-1 |
| RI-261226-17 | intake-4775 | [non-inference] Run ~4-10 G4-h Colab loop-adapter-on-frozen-incumbent pilot (`~250-300 MB` adapter; <=1.7B smoke then `Q38FN`/`Qwen4-35B-A3B`) combining `BO(h,e)=RMSNorm(h)+alpha*e`, late `2->4` depth growth (70-80% tokens, 40-step LR re-warm), GDL/DDL scalar delta write, lookahead depth supervision (`rho=0.99`), optional `<copy>`/`LayerRoPE` arm, and `Q-Latent` VQ continuity collapse probe (`intake-4723`, `4724`, `4728`, `4734`..`4736`, `4768`, `4775`, `4777`, `4780`, `4807`, `4808`, `4820`, `4835`) | P11 / COLAB-LOOP-ADAPTER-INCUMBENT-1 |
| RI-261226-18 | intake-4762 | [non-inference] Land 0-extra-G4-h Colab data-plane & metric upgrades in `scripts/colab_prep/colab_dm_transition_lora.py` and `distill_dwc_cdopd_trainer.py`: flat/THD `cu_seqlens` sequence packing + Karmarkar-Karp dynamic batching + prefix-shared GRPO tree packing + explicit accumulation denominator (skipping multi-node Ray/RDMA), add `NPO` temperature-calibrated forgetting metrics (`dPPL`, `dPPL*`, sharpening gap) + top-128+tail FP64 logprob logging + `verify_tables.py` receipt verifier, and run a bounded <0.5 G4-h Colab A100 `microsoft/subcuber` FP16 prefill GEMM screen (`level=1`, `M,N,K>=2048`) (`intake-4708`, `4709`, `4751`, `4752`, `4762`, `4772`) | P12 / COLAB-RL-PACKING-AND-NPO-METRICS-1 |
| RI-261226-19 | intake-4719 | Monitor MFlashKV Qwen4-35B-A3B L-3 prefetch, per-layer adaptive cache bonus, and 65 MiB Apache-2.0 indexer-Q delta for host DDR5 KV tier (declining raw NVMe partition overwrite and NVFP4 base). | M1 |
| RI-261226-20 | intake-4764 | Monitor Ling-3.3-flash (MIT 560B/25B 1M MoE) and Ling-3.3-flash-dspark as large CPU-offload comparator on EPYC 1.13 TB DDR5 once llama.cpp v3 converter and KDA/CSA support lands. | M2 |
| RI-261226-21 | intake-4751 | Monitor NPO ratio-free PMD RL objective (4-10 G4-h, 6 B/trained param LoRA overhead), optional L2WM visual action-geometry study (1-2 G4-h), and modded-nanogpt/LayerRoPE drafter recipes pending HARNESS-ADAPTER-LOCAL-PILOT-1 block lift or explicit operator RL clearance. | M3 |
| RI-261226-22 | intake-4722 | Keep Merc (ayaangazali/merc, TECHNICAL_REPORT.md, [INLINE-3]) on strict unverified watchlist under External Content Quarantine with zero Merc handoff work (token-id MD5 check extracted clean-room into P4). | M4 |
| RI-261226-23 | intake-4718 | Monitor Microsoft Olive/olive-recipes for ONNX/MIGraphX/Zen 5 auxiliary passes, FITQ 2.0 commit 147b7d2 delta, local HiGHS/SCIP/OR-Tools/Ipopt MCP solver alternative to Orion, and RecurSearch canonical paper/code release. | M5 |
| RI-261226-24 | intake-3057 | Monitor clean-room serving invariants (demand-backed verifier KV for INF-50/DF2, coalesced slot batching, HTTP per-slot admission backpressure) without reusing any MITNC-1.0 llm.asm code or artifacts. | M6 |
| RI-261226-25 | intake-4731 | Retain Weight-Space Programming line-removal locality & hash-folding notes, Graph-Looped Transformer scaled AttnRes & hash-locked 30M recipe notes, and Orb/Scribe architectural boundaries as knowledge-only design references. | K1 |
| RI-261226-26 | intake-4748 | Retain Skypro (tu95/Skypro) strictly as a defensive threat-model reference on protected-window capture and virtual-input attribution limits; prohibit any runtime adoption. | K2 |
| RI-261226-27 | intake-3057 | Decline any reuse of alesha-pro/llm.asm source, SASS, scripts, prose, or derived weights due to MITNC-1.0 license firewall. | decline: mitnc license flow-down firewall prohibits code or derivative reuse |
| RI-261226-28 | intake-4748 | Decline Skypro concealment/driver runtime adoption, magic-scraper 2captcha/CAPTCHA-solving integration, and hosted Orion endpoint (TLS self-signed refusal + hosted data privacy boundary). | decline: security threat-model, anti-captcha, tls-refusal, and hosted-privacy boundaries |
| RI-261226-29 | intake-4724 | Decline post-hoc Ouro-style frozen-trajectory exit gates, GPU raw-NVMe destructive partition overwrite, diagonal-Fisher Laplace, and SubCubic-LLM on batch-1 quantized decode. | decline: concrete empirical regression or data-loss grounds (frozen-trajectory gate loss, raw-nvme overwrite, diagonal-fisher ece regression, sub-128-row cubic cutoff) |

## Stage-4 Corpus Disposition Summary (All 131 Audited Sources)

Upon approval of this Stage 3 plan, Stage 4 will append all **128** new audited entries (`intake-4708`..`4835`, Waves `k=0..4`) and update the **3** mandatory FULL re-encounters (`intake-886`, `intake-2703`, `intake-3057`) in `research/intake_index.yaml` with complete `claim_anchors`, `stage2_quality_sha256`, `sc76_audit_sha256`, and `integration_disposition` mappings:
- **`integrated` (mapped to `P1`–`P12`):** `109` entries across Clusters 1–5, 7, 10, 12–15, 17–21 and their Wave `k=1..4` companions (`intake-886`, `2703`, `4708`..`4717`, `4721`, `4723`..`4730`, `4734`..`4747`, `4749`, `4751`..`4762`, `4765`, `4768`, `4769`, `4771`..`4788`, `4792`, `4794`..`4801`, `4805`..`4835`).
- **`monitor` (mapped to `M1`–`M6`):** `15` entries (`intake-3057`, `4718`..`4720`, `4722`, `4763`, `4764`, `4766`, `4767`, `4770`, `4789`..`4791`, `4793`, `4804`).
- **`knowledge_only` (mapped to `K1`–`K2`):** `6` entries (`intake-4731`..`4733`, `4748`, `4802`, `4803`).
- **`declined` (mapped to `D4`):** `1` unavailable hosted source (`intake-4750` `orion.slai.edu.cn`, strict TLS refusal + hosted privacy boundary).

## Operator Decisions to Confirm Before Stage 4

1. **Immediate Packet Scope (`P1`–`P12`, `18` tasks, `~9.5–25.5 G4-h` Colab):** Approve filing all `12` compressed packets (`P1`–`P12`), `6` observable monitors (`M1`–`M6`), `2` knowledge-only notes (`K1`–`K2`), and `5` explicit declines (`D1`–`D5`) into `research/intake_index.yaml` and their owner handoffs? *(Recommended: **Yes** — captures all 21 steering clusters + Wave `k=1..4` discoveries in `<2%` of the `~1,673 CU` Colab balance with hard stop rules.)*
2. **`monty_repl` Default-ON Promotion (`P6` / `SEC-MODEL-4LAYER-L3L4-MONTY-1`):** Confirm promoting `monty_repl` from its current verified default `False` (`epyc-orchestrator@64cabac49` `src/features.py:302,1119`) to default-ON with fail-closed fallback confinement after the full REPL regression suite passes? *(Recommended: **Yes** — closes Layer-4 execution escape for Kerkoporta/GGUF-backdoor defense.)*
3. **`NPO` RL Arm Placement (`M3` vs immediate smoke):** Keep the `NPO` ratio-free PMD RL arm (`4–10 G4-h`) on durable monitor `M3` pending `HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO` lift while landing zero-RL-risk `dPPL*` forgetting + top-128+tail FP64 logprob metrics immediately in `P12` — or clear a bounded 2B Countdown RL smoke now? *(Recommended: **Keep on `M3`, ship `P12` metrics now** — avoids blocked Qwen4 own-harness RL while immediately instrumenting every active Colab job.)*

## Stage-3 filing payload

```json
{
  "format_version": 2,
  "entry_updates": [
    {
      "id": "intake-886",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autopilot-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "2026-12-26 mandatory FULL re-encounter of gepa.dev/blog/2026/07/22/optimize-anything-omni/ + PR #346 (intake-4744) + skill/refs (intake-4786..4827) distilled into P7 (AP-RAS-1SE-AND-GEPA-OMNI-1)."
      ]
    },
    {
      "id": "intake-2703",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "2026-12-26 mandatory FULL re-encounter of ROCm/FlyDSL README + Apache-2.0 license + flydsl-examples (intake-4711) + layout-categories (intake-4792) distilled into P2 (V141-FLYDSL-GFX90A-A16W16-PROBE-1)."
      ]
    },
    {
      "id": "intake-3057",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "2026-12-26 mandatory FULL re-encounter of alesha-pro/llm.asm README + MITNC-1.0 LICENSE: strict zero code/derivative reuse firewall (D1); clean-room serving invariants retained only as monitor M6."
      ]
    }
  ],
  "opportunity_reviews": {
    "P1": {
      "project_objective": "Harden AutoKernel keep gate against output-caching/shape-overfitting cheats and add multi-agent forum/credit lineage accounting for INF-65.",
      "implementation_ref": "epyc-root@5931ab026 handoffs/active/autokernel-akx-program.md; epyc-orchestrator@64cabac49 scripts/autopilot/",
      "gap": "AutoKernel currently lacks secret-seeded hidden holdout shapes, Stage-4 perturbed HIP-graph replay, MI210 thermal-settle gaps, and credit-conserving forum accounting.",
      "operational_change": "Deploy KDA isolated judge contract + perturbed-input replay + gfx90a/znver5 hardware-note skills + Agent V forum/credit/Git-lineage accounting.",
      "benefit_direction": "Eliminates silent kernel reward-hacking/cache cheating and stabilizes MI210 timing variance while keeping zero false promotions.",
      "owner": "handoffs/active/autokernel-akx-program.md",
      "execution_conditions": "Implementation: non-inference unit/canary tests; Probe: synthetic cached-output/hardcoded-shape negatives on MI210/Zen 5; Activation: gate all INF-65 v14.1+ submissions.",
      "closure_basis": "Immediate enabling primitive retained with two bounded tasks AK-KDA-ISOLATED-JUDGE-1 and AK-AGENTV-FORUM-LINEAGE-1."
    },
    "P2": {
      "project_objective": "Test whether ROCm/FlyDSL can emit competitive gfx90a FP16/BF16 MFMA kernels and eliminate per-shape HIP scratch/graph VRAM leaks across variable sequence lengths.",
      "implementation_ref": "epyc-root@5931ab026 handoffs/active/kernel-champion-and-promotion.md (INF-65); llama.cpp v14 HIP backend",
      "gap": "FlyDSL examples pin CDNA3/4 copy atoms without verified gfx90a A16W16 lowering, and llama.cpp HIP lacks a 200-request variable-shape VRAM drift regression test.",
      "operational_change": "Run FlyDSL gfx90a A16W16 probe with layout-categories oracle and audit HIP per-ubatch/graph buffer retention with long-run variable-shape replay.",
      "benefit_direction": "Either unlocks Python-DSL gfx90a MFMA kernel authoring (>=2% speedup) or stops cleanly; guarantees zero variable-shape VRAM leaks in production MI210 serving.",
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "execution_conditions": "Implementation: non-inference code audit; Probe: isolated MI210 benchmark/replay slot; Activation: promotion via INF-65 champion checklist.",
      "closure_basis": "Two bounded S1 tasks retained (V141-FLYDSL-GFX90A-A16W16-PROBE-1, V141-HIP-VARSHAPE-VRAM-LEAK-AUDIT-1) with explicit <2% and 0-MiB-drift gates."
    },
    "P3": {
      "project_objective": "Extract free CPU quantized dot-product speedups via SMT-certified delayed integer widening and catch Zen 5 / AMD clang gfx90a codegen regressions for INF-88.",
      "implementation_ref": "epyc-root@5931ab026 handoffs/active/cpu-decode-roofline-program.md & amd-upstream-contribution.md (INF-88)",
      "gap": "Current Q4_K/IQ4/Q8_0 x Q8_K AVX-512 paths widen early without range-certified accumulator packing, and no bounded znver5 / AMD clang cost-model regression audit exists.",
      "operational_change": "Screen delayed vpmaddwd widening with SMT mismatch checks + run a strict 1-day GCC/Clang/AOCC znver5 & AMD clang gfx90a codegen audit.",
      "benefit_direction": "Potential >=2% KLD-exact Zen 5 CPU decode/verify speedup plus upstreamable INF-88 compiler bug reproducers; zero risk of silent numerical error.",
      "owner": "handoffs/active/cpu-decode-roofline-program.md",
      "execution_conditions": "Implementation: offline SMT & disassembly; Probe: isolated EPYC Node 2+3 / MI210 benchmark slot; Activation: INF-65/INF-88 promotion.",
      "closure_basis": "Two tightly time-boxed tasks retained (CPU-LEANNATIVE-NARROW-ACC-SCREEN-1, INF88-ZNVER5-AMDCLANG-1DAY-AUDIT-1) with hard <2% futility stop rules."
    },
    "P4": {
      "project_objective": "Reduce sparse-attention indexer and KV-selection overhead on Qwen4-35B-A3B (MI210) and DS41F (EPYC CPU) at both B=1 and multi-slot concurrency.",
      "implementation_ref": "epyc-root@5931ab026 handoffs/active/kv-cache-program.md (KVU-20/22..24) & deepseek-v41-flash-evaluation.md",
      "gap": "Current QSA and DS41F lightning indexers recompute selection on every decode step rather than sharing a stride s=2 retrieval clock across batched slots.",
      "operational_change": "Implement stride s=2 periodic selection reuse with CPU-executable schedule tests and token-id MD5 exactness harness across B=1 and B=4..16.",
      "benefit_direction": "Expected reduction in long-context indexer/decode latency (paper reported +24% B=1 to +49% B=32 on ShadowKV) while bounding KLD/recall drift.",
      "owner": "handoffs/active/kv-cache-program.md",
      "execution_conditions": "Implementation: CPU unit tests first; Probe: isolated MI210 & EPYC 48T bench slots; Activation: kv-cache-program KLD+speed gate.",
      "closure_basis": "Single bounded task KV-STRIDEKV-S2-QSA-DS41F-1 retained with predeclared >=5% speedup and zero-KLD-regression promotion gate."
    },
    "P5": {
      "project_objective": "Execute operator revival of looped transformers by testing zero-training halting controllers and Altum weight edits against the GPU-LOOP-3 gate (>=97% acc at <=0.6x compute).",
      "implementation_ref": "epyc-root@5931ab026 handoffs/active/model-evaluation-queue.md (GPU-LOOP-1/2/3, M4 LoopMax/Ouro lane)",
      "gap": "Looped track lacked training-free confidence/agreement controllers, Altum zero-training edits, CDB latency roofline modeling, and deterministic float64 LoopedWSP numerics canaries.",
      "operational_change": "Build and run the revived MI210/CPU looped-controller evaluation screen with RAS 1-SE gating and R/2R/4R answer-invariance checks.",
      "benefit_direction": "Establishes whether training-free adaptive depth already clears >=97% acc at <=0.6x compute on MI210 before investing in heavier serving scheduler changes.",
      "owner": "handoffs/active/model-evaluation-queue.md",
      "execution_conditions": "Implementation: CPU LoopedWSP numerics & logit-lens harness; Probe: MI210 Ouro/LoopGrow evaluation slot; Activation: GPU-LOOP-3 + RAS 1-SE.",
      "closure_basis": "Single compressed revival screen GPU-LOOP-REVIVAL-CONTROLLER-SCREEN-1 covering all inference-side Cluster 12 methods; post-hoc Ouro gates explicitly declined."
    },
    "P6": {
      "project_objective": "Close GGUF Jinja template hijacks, LoRA/GRPO structured-output backdoors (Kerkoporta), and agent-targeted RAT/miner payloads across epyc-root, epyc-orchestrator, and graphene-root.",
      "implementation_ref": "epyc-orchestrator@64cabac49 src/features.py:302,1119 (monty_repl=False), src/repl_environment/monty_adapter.py:3,168, src/security/tool_output_envelope.py",
      "gap": "monty_repl remains default OFF (False), model launch lacks mandatory --chat-template-file override and GGUF Jinja static scan, and preexec_gate lacks Kerkoporta interpreter/rc/exfil blocks.",
      "operational_change": "Land Layer 1-2 artifact admission (SHA-256, GGUF scan, --chat-template-file, behavioral canary) and Layer 3-4 runtime containment (hardened preexec_gate, reasoning monitor, default-deny egress, monty_repl default-ON).",
      "benefit_direction": "Blocks real-world open-weight supply-chain and structured-output backdoors with zero throughput penalty on legitimate inference.",
      "owner": "handoffs/active/stack-lifecycle-program.md",
      "execution_conditions": "Implementation: non-inference security PRs & adversarial unit suites; Probe: planted 4-line GGUF & Kerkoporta canary tests; Activation: immediate default-ON after regression green.",
      "closure_basis": "Two complementary security primitives retained (SEC-MODEL-4LAYER-L1L2-ADMISSION-1 in stack-lifecycle-program, SEC-MODEL-4LAYER-L3L4-MONTY-1 in harness-program)."
    },
    "P7": {
      "project_objective": "Prevent verifier-gaming / benchmark-distortion promotions across EvalTower, AutoPilot, and Colab RL, and unify AutoPilot species search under GEPA omni.",
      "implementation_ref": "epyc-orchestrator@64cabac49 scripts/autopilot/lexicographic_selection.py, scripts/autopilot/species/gepa_optimizer.py, src/llm_primitives/inference.py",
      "gap": "EvalTower lacks per-candidate R_i/P_i distortion checks and PPI++ Oracle debiasing; AutoPilot selection lacks RAS 1-SE + min-over-gates + GEPA Task/Engine/Result & best_of_n control.",
      "operational_change": "Add P/R/tau + PPI++ + Keel zlib repetition screen to EvalTower and RAS 1-SE + GEPA Task/Engine/Result + preflight to AutoPilot.",
      "benefit_direction": "Eliminates silent Goodhart reward-hacking and noisy false promotions while enabling clean multi-engine prompt/kernel search.",
      "owner": "handoffs/active/autopilot-program.md",
      "execution_conditions": "Implementation: non-inference unit & frozen-trace replay tests; Probe: offline replay on archived AutoPilot/T4 trajectories; Activation: promote after replay gate passes.",
      "closure_basis": "Two clean S3 tasks retained (EV-GOODHART-PR-TAU-PPI-1 in eval-tower-program, AP-RAS-1SE-AND-GEPA-OMNI-1 in autopilot-program)."
    },
    "P8": {
      "project_objective": "Assemble a secure, low-latency Linux desktop/browser/terminal CUA adapter for our T3/UFH harness without adopting Skypro or 2captcha.",
      "implementation_ref": "epyc-orchestrator@64cabac49 src/reviewer/t3code_evidence_boundary.py, src/mcp_client.py; handoffs/active/harness-program.md",
      "gap": "T3/UFH lacks an accessibility-first Linux desktop MCP server inside a private Wayland/D-Bus sandbox with screen-generation approvals, reconnect replay, and anti-CAPTCHA scraping refusal.",
      "operational_change": "Integrate computer-use-linux (AT-SPI2) + agent-workspace-linux sandbox + TerpPilot/ZeroDive/dsh-Go/FlashCUA/DeepSeek-Intelligent-UI/magic-scraper(no-2captcha) contracts.",
      "benefit_direction": "Delivers deterministic sub-second desktop observation/action with strict isolation and zero CAPTCHA/security policy violations.",
      "owner": "handoffs/active/harness-program.md",
      "execution_conditions": "Implementation: non-inference harness & MCP adapter code; Probe: isolated sandboxed Wayland/AT-SPI2 integration tests; Activation: opt-in T3 CUA profile after approval boundary tests.",
      "closure_basis": "Single unified harness task UFH-LINUX-CUA-SANDBOX-HARNESS-1 retained; Skypro, 2captcha, and Orion explicitly excluded."
    },
    "P9": {
      "project_objective": "Beat incumbent :8198 KnowLine-4B-Gen5.5 folded-temperature ECE (0.1050) at <=31.5 ms p50 using <1 G4-h from the ~1,673 CU Colab budget.",
      "implementation_ref": "epyc-orchestrator@64cabac49 src/typed_decisions/decision_backend_pin.py:61 (KNOWLINE_FOLDED_NORM_TEMPERATURES=1.50), src/llm_primitives/stat_tests.py (expected_calibration_error)",
      "gap": "Incumbent KnowLine uses static scalar temperature folding without epistemic uncertainty or EK-FAC training-example pruning, and forward-only llama.cpp cannot compute per-query Jacobians.",
      "operational_change": "Fit bayesian_lora K-FAC Laplace + EK-FAC 256-example influence pruning on Colab (<1 G4-h) and distill a forward-only per-query variance/temperature head for :8198.",
      "benefit_direction": "Lower held-out route-family ECE/NLL and mislabel removal while preserving <=31.5 ms p50 serving latency on :8198.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "Implementation: Colab package preparation; Probe: <1 G4-h Colab G4/A100 run + local :8198 latency bench; Activation: promote only if ECE < 0.1050 & p50 <= 31.5 ms.",
      "closure_basis": "Single tightly budgeted Colab+serving task COLAB-KNOWLINE-LAPLACE-EKFAC-1 retained; diagonal-Fisher variant explicitly declined."
    },
    "P10": {
      "project_objective": "Test whether JEPA latent world-model representations improve MEM-SWM-LITE / advisory escalation (Pilot A) and 1-4B SFT generalization (Pilot B) within 4-14 G4-h.",
      "implementation_ref": "epyc-orchestrator@64cabac49 src/graph/decision_gates.py::_should_escalate; handoffs/active/memory-program.md & colab-training-program.md",
      "gap": "MEM-SWM-LITE and escalation gates lack a learned latent successor/energy ranker, and prior SFT lacks an auxiliary JEPA predictive loss verified against untouched-base erosion.",
      "operational_change": "Run bounded Pilot A (~2-6 G4-h ~100M LeJEPA/SIGReg+SALT+LR-JEPA) and Pilot B (+2-8 G4-h 1-4B LLM-JEPA SFT) with mandatory Fish-135M 3-arm controls & 13-token overlap filter.",
      "benefit_direction": "Provides rigorous go/no-go evidence on JEPA latent memory/escalation and SFT transfer within <1% of our ~1,673 CU Colab budget.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "Implementation: Colab prep scripts; Probe: bounded <=6 G4-h and <=8 G4-h Colab runs; Activation: promote encoder/adapter only on >+3 pp paired bootstrap gain.",
      "closure_basis": "Two cleanly separated Colab pilot tasks retained (COLAB-JEPA-PILOT-A-SWM-ENCODER-1, COLAB-JEPA-PILOT-B-AUX-SFT-1) with Fish-135M guardrails."
    },
    "P11": {
      "project_objective": "Train a compact ~250-300 MB loop adapter on a frozen served incumbent (Q38FN/Qwen4-35B-A3B after <=1.7B smoke) to unlock adaptive-depth serving without full pretraining.",
      "implementation_ref": "epyc-root@5931ab026 handoffs/active/colab-training-program.md & model-evaluation-queue.md (GPU-LOOP-1/2/3)",
      "gap": "No frozen-incumbent loop adapter combining BO(h,e), late 2->4 depth growth, GDL/DDL delta residual, lookahead supervision, and VQ collapse probes exists yet.",
      "operational_change": "Run 4-10 G4-h Colab loop-adapter pilot, audit VQ continuity collapse & R/2R/4R invariance, and benchmark real wall-time vs quality on MI210 against GPU-LOOP-3.",
      "benefit_direction": "Could enable serve-time depth/compute scaling on our existing production incumbents while keeping VRAM overhead <=300 MB.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "Implementation: Colab recipe prep; Probe: <=10 G4-h Colab run + isolated MI210 benchmark; Activation: >=97% max-depth acc at <=0.6x compute + RAS 1-SE.",
      "closure_basis": "Single compressed Colab+MI210 task COLAB-LOOP-ADAPTER-INCUMBENT-1 integrating all training-side Cluster 12 & 20 mechanisms."
    },
    "P12": {
      "project_objective": "Accelerate every planned Colab SFT/RL run at 0 extra G4-h, attach NPO forgetting/logprob receipts to V141/OpenFrontier jobs, and screen SubCuber on A100 before any HIP porting.",
      "implementation_ref": "epyc-inference-research@478a77892 scripts/colab_prep/colab_dm_transition_lora.py & distill_dwc_cdopd_trainer.py",
      "gap": "Colab trainers still use padded batches without THD cu_seqlens / Karmarkar-Karp / GRPO tree packing, lack dPPL* forgetting & top-128+tail receipts, and SubCuber lacks an A100 baseline check.",
      "operational_change": "Upgrade Colab collators/trainers with exact-gradient THD/KK/GRPO packing + NPO dPPL*/top-128+tail receipts, and run <0.5 G4-h A100 SubCuber FP16 prefill GEMM screen.",
      "benefit_direction": "Immediate >=1.5x Colab training throughput (saving CU across P9-P11 & OpenFrontier-10K), anti-forgetting observability, and cheap evidence gating gfx90a Strassen-Winograd.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "Implementation: non-inference packing & metric unit tests; Probe: <0.5 G4-h A100 SubCuber screen; Activation: immediate default for Colab prep.",
      "closure_basis": "Single high-leverage enabling task COLAB-RL-PACKING-AND-NPO-METRICS-1 retained; multi-node Ray/RDMA explicitly excluded."
    },
    "M1": {
      "project_objective": "Track MFlashKV Qwen4 L-3 prefetch, adaptive cache bonus, and Apache-2.0 65 MiB indexer-Q delta for future host-DDR5 KV offload.",
      "implementation_ref": "epyc-root@5931ab026 handoffs/active/kv-cache-program.md; intake-3694 / intake-4719 / intake-4720",
      "gap": "Immediate win is StrideKV (P4); MFlashKV raw NVMe partition write is destructive and NVFP4 base does not apply to gfx90a.",
      "operational_change": "Monitor only; materialize DDR5-host-tier prefetch task if long-context host-KV miss latency dominates after P4.",
      "benefit_direction": "Avoids destructive NVMe work while preserving clean trigger for DDR5-tiered Qwen4 serving.",
      "owner": "handoffs/active/kv-cache-program.md",
      "execution_conditions": "Monitor-only; trigger: Qwen4 DDR5 KV offload miss latency >25% of decode step after P4 lands.",
      "closure_basis": "Closed as durable monitor M1; immediate StrideKV path prioritized in P4 and raw NVMe overwrite declined in D5."
    },
    "M2": {
      "project_objective": "Track Ling-3.3-flash + DSpark as an MIT large CPU-offload MoE comparator on EPYC 1.13 TB DDR5.",
      "implementation_ref": "epyc-root@5931ab026 handoffs/active/model-evaluation-queue.md & deepseek-v41-flash-evaluation.md",
      "gap": "Upstream llama.cpp lacks Ling-3.3 v3 converter and KDA/CSA hybrid architecture support.",
      "operational_change": "Monitor only until llama.cpp merges Ling-3.3 GGUF architecture support, then schedule EPYC DDR5 comparison vs DS41F.",
      "benefit_direction": "Prevents premature custom-architecture porting while tracking a strong MIT 560B MoE comparator.",
      "owner": "handoffs/active/model-evaluation-queue.md",
      "execution_conditions": "Monitor-only; trigger: upstream llama.cpp PR merges Ling-3.3 KDA/CSA support.",
      "closure_basis": "Closed as durable monitor M2 with observable upstream llama.cpp trigger."
    },
    "M3": {
      "project_objective": "Retain NPO RL objective, optional L2WM study, and modded-nanogpt PR #375..#407 / LayerRoPE recipes cleanly gated behind current RL blocks and higher-priority Colab pilots.",
      "implementation_ref": "epyc-root@5931ab026 handoffs/active/colab-training-program.md (HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO)",
      "gap": "Qwen4 own-harness RL remains blocked by HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO; zero-RL NPO forgetting metrics and RL packing already landed in P12.",
      "operational_change": "Monitor only; materialize 4-10 G4-h NPO LoRA RL smoke once HARNESS-ADAPTER-LOCAL-PILOT-1 block lifts or operator clears toy-task RL smoke.",
      "benefit_direction": "Preserves CU for unblocked P9-P12 while keeping verified NPO/L2WM/LayerRoPE recipes ready to fire.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "Monitor-only; trigger: operator clears RL smoke or lifts HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO.",
      "closure_basis": "Closed as durable monitor M3 with clear separation from immediately actionable P12 metrics/packing."
    },
    "M4": {
      "project_objective": "Maintain passive quarantine watchlist on Merc until independent reproducible multi-seed long-range recall evidence exists.",
      "implementation_ref": "epyc-root@5931ab026 handoffs/active/kv-cache-program.md; intake-4722, intake-4767, intake-4791, intake-4804",
      "gap": "Wave k=2 TECHNICAL_REPORT.md confirmed 8 KB/4-tok-block SSD paging (not O(1) KV) and independent 4M Wikipedia recall scored 0/24.",
      "operational_change": "Monitor only; zero Merc handoff work authorized (only generic token-id MD5 check borrowed into P4).",
      "benefit_direction": "Protects engineering cycles from unverified social-media claims while retaining falsifiable verification criteria.",
      "owner": "handoffs/active/kv-cache-program.md",
      "execution_conditions": "Monitor-only; trigger: independent third-party reproduction passes >=90% 1M+ needle recall with exact parity.",
      "closure_basis": "Closed as strict unverified watchlist M4 per operator steering #11."
    },
    "M5": {
      "project_objective": "Track low-priority auxiliary tools (Olive ONNX/MIGraphX pass search, FITQ 2.0 commit 147b7d2 ROCm wave64 status, local OR solver MCP, RecurSearch canonical release).",
      "implementation_ref": "epyc-root@5931ab026 handoffs/active/quantization-and-low-bit.md & harness-program.md",
      "gap": "None of these currently block an active EPYC bottleneck, and RecurSearch has 0 arXiv/code hits yet.",
      "operational_change": "Monitor only; materialize bounded task when an ONNX auxiliary bottleneck, FITQ 2.0 gfx90a release, OR-scheduling demand, or RecurSearch paper lands.",
      "benefit_direction": "Avoids low-ROI distraction while preserving crisp observable triggers.",
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "execution_conditions": "Monitor-only; triggers: ONNX auxiliary latency bottleneck, FITQ 2.0 wave64 fix, local OR-solver need, or RecurSearch arXiv release.",
      "closure_basis": "Closed as durable monitor M5 covering Clusters 8, 14 (RecurSearch), and 15 (local alternative to Orion)."
    },
    "M6": {
      "project_objective": "Track clean-room demand-backed verifier KV (INF-50/DF2), coalesced slot batching, and HTTP per-slot backpressure without any code/artifact reuse.",
      "implementation_ref": "epyc-root@5931ab026 handoffs/active/speculative-decoding.md (INF-50) & kv-cache-program.md (KVU-20)",
      "gap": "Radix prefix sharing is already covered; remaining clean-room invariants are unmeasured bottlenecks under current single/low-concurrency v14 serving.",
      "operational_change": "Monitor only; write clean-room spec if multi-slot DF2 verifier KV VRAM or HTTP queue backpressure measures >10% overhead.",
      "benefit_direction": "Respects strict MITNC-1.0 license firewall while retaining clean-room architectural lessons.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Monitor-only; trigger: measured multi-slot DF2 verifier KV OOM/overhead or HTTP head-of-line blocking.",
      "closure_basis": "Closed as durable monitor M6 with hard MITNC-1.0 zero-code-reuse firewall."
    },
    "K1": {
      "project_objective": "Retain WSP line-removal locality / hash-folding diagnostics, GLT scaled AttnRes / hash-locked 30M recipe, and Orb/Scribe architectural boundary notes.",
      "implementation_ref": "epyc-root@5931ab026 handoffs/active/memory-program.md & colab-training-program.md",
      "gap": "No standalone immediate consumer gap beyond what P5, P8, P10, and P11 already capture.",
      "operational_change": "Knowledge-only archival in intake_index.yaml and design reference notes.",
      "benefit_direction": "Informs future compiled-knowledge locality evals and small-scale pretraining ablations at zero backlog cost.",
      "owner": "handoffs/active/memory-program.md",
      "execution_conditions": "Knowledge-only; no active checkbox or execution trigger.",
      "closure_basis": "Closed as knowledge-only K1 with clear cross-reference to P5/P11."
    },
    "K2": {
      "project_objective": "Retain Skypro (tu95/Skypro) strictly as a defensive threat model documenting desktop observation and virtual-input attribution risks for P8/CUA security review.",
      "implementation_ref": "epyc-root@5931ab026 handoffs/active/harness-program.md & stack-lifecycle-program.md",
      "gap": "Skypro itself is prohibited from adoption; only its defensive threat model informs P8 sandbox boundaries.",
      "operational_change": "Knowledge-only threat-model citation referenced by P8 (UFH-LINUX-CUA-SANDBOX-HARNESS-1).",
      "benefit_direction": "Hardens CUA audit and permission boundaries without importing concealment tooling.",
      "owner": "handoffs/active/harness-program.md",
      "execution_conditions": "Knowledge-only; runtime installation/adoption permanently prohibited (D2).",
      "closure_basis": "Closed as knowledge-only K2 per explicit operator steering #15."
    }
  },
  "opportunity_scan": [
    {
      "scan_id": "SC-01",
      "source_ref": "intake-4712",
      "implementation_ref": "epyc-root@5931ab026 handoffs/active/autokernel-akx-program.md; epyc-orchestrator@64cabac49 scripts/autopilot/",
      "mechanism": "AutoKernel KDA Isolated Judge, Perturbed Graph Replay, Hardware-Note Skills & Agent V Forum/Credits",
      "consumer": "handoffs/active/autokernel-akx-program.md",
      "application": "[non-inference] Implement KDA-style isolated pass/fail judge with hidden holdout shapes, secret-seeded inputs, Stage-4 perturbed-input HIP-graph replay (anti-output-caching), type-matched per-output tolerances, 5-10s MI210 thermal settle, and compact gfx90a/znver5 hardware-note skills (`intake-4712`, `intake-4772`, `intake-4773`, `intake-4796`..`4798`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261226-01"
      ],
      "basis": "Verified Stage-2/2b evidence mapped to pinned consumer gap in handoffs/active/autokernel-akx-program.md; zero overlap with open checkboxes."
    },
    {
      "scan_id": "SC-02",
      "source_ref": "intake-4710",
      "implementation_ref": "epyc-root@5931ab026 handoffs/active/autokernel-akx-program.md; epyc-orchestrator@64cabac49 scripts/autopilot/",
      "mechanism": "AutoKernel KDA Isolated Judge, Perturbed Graph Replay, Hardware-Note Skills & Agent V Forum/Credits",
      "consumer": "handoffs/active/autokernel-akx-program.md",
      "application": "[non-inference] Add run-scoped shared investigation forum, demand-sensitive GPU-credit accounting (charging verification runs), and Git-ancestry verified-record rewards to standalone AutoKernel campaigns (`intake-4710`, `intake-4765`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261226-02"
      ],
      "basis": "Verified Stage-2/2b evidence mapped to pinned consumer gap in handoffs/active/autokernel-akx-program.md; zero overlap with open checkboxes."
    },
    {
      "scan_id": "SC-03",
      "source_ref": "intake-2703",
      "implementation_ref": "epyc-root@5931ab026 handoffs/active/kernel-champion-and-promotion.md (INF-65); llama.cpp v14 HIP backend",
      "mechanism": "ROCm/FlyDSL gfx90a Lowering Probe + llama.cpp HIP Variable-Shape VRAM Retention Audit",
      "consumer": "handoffs/active/kernel-champion-and-promotion.md",
      "application": "[inference] Probe `ROCm/FlyDSL` `convert-gpu-to-rocdl{chipset=gfx90a}` + wave64 FP16/BF16 MFMA lowering with `ColfaxResearch/layout-categories` layout oracle on MI210 dense prefill GEMM (`intake-2703`, `intake-4711`, `intake-4792`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261226-03"
      ],
      "basis": "Verified Stage-2/2b evidence mapped to pinned consumer gap in handoffs/active/kernel-champion-and-promotion.md; zero overlap with open checkboxes."
    },
    {
      "scan_id": "SC-04",
      "source_ref": "intake-4717",
      "implementation_ref": "epyc-root@5931ab026 handoffs/active/kernel-champion-and-promotion.md (INF-65); llama.cpp v14 HIP backend",
      "mechanism": "ROCm/FlyDSL gfx90a Lowering Probe + llama.cpp HIP Variable-Shape VRAM Retention Audit",
      "consumer": "handoffs/active/kernel-champion-and-promotion.md",
      "application": "[inference] Audit `llama.cpp` HIP backend for per-shape/per-ubatch buffer and HIP-graph cache retention across variable prompt/decode lengths (per `vLLM-Ascend PR #27801` pattern) and add long-run variable-shape MI210 VRAM growth regression test (`intake-4717`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261226-04"
      ],
      "basis": "Verified Stage-2/2b evidence mapped to pinned consumer gap in handoffs/active/kernel-champion-and-promotion.md; zero overlap with open checkboxes."
    },
    {
      "scan_id": "SC-05",
      "source_ref": "intake-4713",
      "implementation_ref": "epyc-root@5931ab026 handoffs/active/cpu-decode-roofline-program.md & amd-upstream-contribution.md (INF-88)",
      "mechanism": "lean-native Narrow-Accumulator AVX-512 Packing Screen + Bounded 1-Day Zen 5 / AMD-clang Compiler Audit (INF-88)",
      "consumer": "handoffs/active/cpu-decode-roofline-program.md",
      "application": "[inference] Screen range-certified delayed integer widening (`vpmaddwd` packing bounds on `Q4_K`/`IQ4`/`Q8_0` x `Q8_K`) on Zen 5 AVX-512 with SMT overflow/equivalence checks, rotating benchmark order, and packed int16 VALU vs int8 MFMA MI210 design note (`intake-4713`..`4715`, `intake-4799`..`4801`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261226-05"
      ],
      "basis": "Verified Stage-2/2b evidence mapped to pinned consumer gap in handoffs/active/cpu-decode-roofline-program.md; zero overlap with open checkboxes."
    },
    {
      "scan_id": "SC-06",
      "source_ref": "intake-4716",
      "implementation_ref": "epyc-root@5931ab026 handoffs/active/cpu-decode-roofline-program.md & amd-upstream-contribution.md (INF-88)",
      "mechanism": "lean-native Narrow-Accumulator AVX-512 Packing Screen + Bounded 1-Day Zen 5 / AMD-clang Compiler Audit (INF-88)",
      "consumer": "handoffs/active/amd-upstream-contribution.md",
      "application": "[non-inference] Run bounded 1-day compiler codegen audit across GCC/Clang/AOCC `-march=znver5` (gather, reduction reassoc, 256-bit/masked stores) and ROCm 6.2 vs newer AMD clang `gfx90a` VGPR/AGPR/`launch_bounds`, filing minimized confirmed reproducers to INF-88 (`intake-4716`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261226-06"
      ],
      "basis": "Verified Stage-2/2b evidence mapped to pinned consumer gap in handoffs/active/amd-upstream-contribution.md; zero overlap with open checkboxes."
    },
    {
      "scan_id": "SC-07",
      "source_ref": "intake-4721",
      "implementation_ref": "epyc-root@5931ab026 handoffs/active/kv-cache-program.md (KVU-20/22..24) & deepseek-v41-flash-evaluation.md",
      "mechanism": "StrideKV Batch-Shared Periodic Selection Reuse (s=2) on Qwen4 QSA (MI210) & DS41F Indexer (CPU) + MD5 Exactness Gate",
      "consumer": "handoffs/active/kv-cache-program.md",
      "application": "[inference] Prototype `StrideKV` batch-shared periodic selection reuse (`W_t = Retrieve(q_t) if t mod s == 0 else W_{t-1}`, `s=2`, recent set always appended) with CPU-executable stride schedule unit tests and stock-vs-modified token-id MD5 exactness harness on Qwen4-35B-A3B QSA (MI210) and DS41F lightning indexer (CPU) (`intake-4721`, `intake-4774`, `intake-4804`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261226-07"
      ],
      "basis": "Verified Stage-2/2b evidence mapped to pinned consumer gap in handoffs/active/kv-cache-program.md; zero overlap with open checkboxes."
    },
    {
      "scan_id": "SC-08",
      "source_ref": "intake-4726",
      "implementation_ref": "epyc-root@5931ab026 handoffs/active/model-evaluation-queue.md (GPU-LOOP-1/2/3, M4 LoopMax/Ouro lane)",
      "mechanism": "Revived Looped Transformers Controller Screen (Training-Free Readouts, Altum Edit, CDB Roofline & LoopedWSP Fixtures)",
      "consumer": "handoffs/active/model-evaluation-queue.md",
      "application": "[inference] Revive looped-transformer evaluation harness on MI210/CPU: evaluate training-free confidence (entropy/top-1/margin) + consecutive-loop agreement (`p>=0.9`) controllers, `Altum` zero-training weight edit (`MLP gain x1.1` + `W_U x0.8` hesitation suppression), CDB latency roofline `t(B)=delta+(gamma+alpha*L)*B`, KL effective-depth logit-lens, and `LoopedWSP` float64 + `R/2R/4R` invariance fixtures (`intake-4724`..`4730`, `4775`, `4781`, `4782`, `4809`, `4820`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261226-08"
      ],
      "basis": "Verified Stage-2/2b evidence mapped to pinned consumer gap in handoffs/active/model-evaluation-queue.md; zero overlap with open checkboxes."
    },
    {
      "scan_id": "SC-09",
      "source_ref": "intake-4737",
      "implementation_ref": "epyc-orchestrator@64cabac49 src/features.py:302,1119 (monty_repl=False), src/repl_environment/monty_adapter.py:3,168, src/security/tool_output_envelope.py",
      "mechanism": "4-Layer Open-Weight Model Backdoor Defense Plan & monty_repl Default-ON Confinement",
      "consumer": "handoffs/active/stack-lifecycle-program.md",
      "application": "[non-inference] Implement Layers 1-2 of the 4-layer open-weight backdoor defense across `epyc-root`, `epyc-orchestrator`, and `graphene-root`: trusted lineage + SHA-256 artifact pins, GGUF static metadata/Jinja template scanner + hard `--chat-template-file` launch override, LoRA weight-delta fingerprint, and Kerkoporta tool-result behavioral canary screen (`intake-4737`, `intake-4738`, `intake-4740`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261226-09"
      ],
      "basis": "Verified Stage-2/2b evidence mapped to pinned consumer gap in handoffs/active/stack-lifecycle-program.md; zero overlap with open checkboxes."
    },
    {
      "scan_id": "SC-10",
      "source_ref": "intake-4739",
      "implementation_ref": "epyc-orchestrator@64cabac49 src/features.py:302,1119 (monty_repl=False), src/repl_environment/monty_adapter.py:3,168, src/security/tool_output_envelope.py",
      "mechanism": "4-Layer Open-Weight Model Backdoor Defense Plan & monty_repl Default-ON Confinement",
      "consumer": "handoffs/active/harness-program.md",
      "application": "[non-inference] Implement Layers 3-4 runtime containment in `epyc-orchestrator`: harden `src/security/tool_output_envelope.py:preexec_gate` (interpreter destructive calls, shell-rc persistence, cmd-sub GET exfil, reverse shells), add logging-only `reasoning_content` co-emitted tool-call monitor, enforce default-deny egress + `.env` exclusion + read-only shell rc, and audit/promote `monty_repl` from default `False` (`src/features.py:302,1119`) to default-ON with fail-closed fallback confinement (`intake-4739`, `intake-4740`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261226-10"
      ],
      "basis": "Verified Stage-2/2b evidence mapped to pinned consumer gap in handoffs/active/harness-program.md; zero overlap with open checkboxes."
    },
    {
      "scan_id": "SC-11",
      "source_ref": "intake-4741",
      "implementation_ref": "epyc-orchestrator@64cabac49 scripts/autopilot/lexicographic_selection.py, scripts/autopilot/species/gepa_optimizer.py, src/llm_primitives/inference.py",
      "mechanism": "Anti-Goodhart EvalTower Diagnostics (P/R/tau, PPI++, Keel Repetition) + AutoPilot RAS 1-SE & GEPA omni Engine",
      "consumer": "handoffs/active/eval-tower-program.md",
      "application": "[non-inference] Add anti-Goodhart verifier diagnostics to EvalTower: stratified Oracle-adjudicated `P/R/tau` + per-candidate `R_i/P_i` audit, Goodhart-mirage proxy-vs-Oracle halt monitor, per-item weighted rubric scoring (replacing unweighted All-Pass / AND-stacked dual judges), 5-20% Oracle PPI++ leaderboard debiasing, and offline comparison of `Keel` `zlib <15%` repetition detector against `_detect_streaming_repetition` (`intake-4741`, `intake-4776`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261226-11"
      ],
      "basis": "Verified Stage-2/2b evidence mapped to pinned consumer gap in handoffs/active/eval-tower-program.md; zero overlap with open checkboxes."
    },
    {
      "scan_id": "SC-12",
      "source_ref": "intake-4742",
      "implementation_ref": "epyc-orchestrator@64cabac49 scripts/autopilot/lexicographic_selection.py, scripts/autopilot/species/gepa_optimizer.py, src/llm_primitives/inference.py",
      "mechanism": "Anti-Goodhart EvalTower Diagnostics (P/R/tau, PPI++, Keel Repetition) + AutoPilot RAS 1-SE & GEPA omni Engine",
      "consumer": "handoffs/active/autopilot-program.md",
      "application": "[non-inference] Upgrade `scripts/autopilot/lexicographic_selection.py` (`compare_lexicographic`) with RAS composite 1-SE keep rule + capped min-over-gates `S_c=min{c,D,L}` + shuffled-target memorization guard + preflight checklist, and refactor `scripts/autopilot/species/gepa_optimizer.py` to the GEPA `omni` `Task/Engine/Result` protocol with independent `best_of_n` control, atomic eval reservations, and saturation-aware outcomes (`intake-886`, `intake-4742`..`4744`, `intake-4769`, `intake-4786`..`4788`, `intake-4810`..`4812`, `intake-4823`..`4827`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261226-12"
      ],
      "basis": "Verified Stage-2/2b evidence mapped to pinned consumer gap in handoffs/active/autopilot-program.md; zero overlap with open checkboxes."
    },
    {
      "scan_id": "SC-13",
      "source_ref": "intake-4745",
      "implementation_ref": "epyc-orchestrator@64cabac49 src/reviewer/t3code_evidence_boundary.py, src/mcp_client.py; handoffs/active/harness-program.md",
      "mechanism": "Unified User-Facing Linux Computer-Use & Sandboxed T3/UFH Harness",
      "consumer": "handoffs/active/harness-program.md",
      "application": "[non-inference] Build unified Linux CUA & T3/UFH harness adapter combining accessibility-first AT-SPI2 handles (`computer-use-linux`, excluding `run_shell`/`js` & unencrypted HTTP) inside private Wayland/D-Bus/overlay sandboxes (`agent-workspace-linux`), screen-generation-scoped approvals (`TerpPilot`/`t3code_evidence_boundary.py`), stop-on-first-failure streamed action plans (`ZeroDive`), `dsh-Go`/`ds-harness-remote` reconnect/seat-approval envelopes, compact `FlashCUA` RIL timing, progressive sandboxed widgets (`DeepSeek Intelligent UI`), and local provenance scraping (`magic-scraper` with 2captcha permanently disabled & fail-closed CAPTCHA refusal) (`intake-4745`..`4747`, `4749`, `4771`, `4794`, `4795`, `4818`, `4819`, `4821`, `4822`, `4834`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261226-13"
      ],
      "basis": "Verified Stage-2/2b evidence mapped to pinned consumer gap in handoffs/active/harness-program.md; zero overlap with open checkboxes."
    },
    {
      "scan_id": "SC-14",
      "source_ref": "intake-4760",
      "implementation_ref": "epyc-orchestrator@64cabac49 src/typed_decisions/decision_backend_pin.py:61 (KNOWLINE_FOLDED_NORM_TEMPERATURES=1.50), src/llm_primitives/stat_tests.py (expected_calibration_error)",
      "mechanism": "Colab <1 G4-h KnowLine-4B-Gen5.5 K-FAC/Laplace-LoRA Calibration, EK-FAC Pruning & Forward-Only Serving Bridge",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "[non-inference] Run <1 G4-h Colab calibration & EK-FAC mislabel-pruning pilot on `:8198` `KnowLine-4B-Gen5.5` `r=8` LoRA using `bayesian_lora` low-rank K-FAC Laplace (`calculate_kronecker_factors` + `model_evidence` + `jacobian_mean/variance`, excluding diagonal Fisher) + 256-example EK-FAC influence scan, head-to-head against incumbent folded `T=1.50` (`ECE 0.1050` in `decision_backend_pin.py:61`), and distill a forward-only per-query variance/temperature head (or last-layer probit) for `:8198` (`intake-4759`..`4761`, `4783`, `4784`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261226-14"
      ],
      "basis": "Verified Stage-2/2b evidence mapped to pinned consumer gap in handoffs/active/colab-training-program.md; zero overlap with open checkboxes."
    },
    {
      "scan_id": "SC-15",
      "source_ref": "intake-4755",
      "implementation_ref": "epyc-orchestrator@64cabac49 src/graph/decision_gates.py::_should_escalate; handoffs/active/memory-program.md & colab-training-program.md",
      "mechanism": "Colab JEPA Pilots A & B (MEM-SWM-LITE ~100M Encoder + 1-4B Auxiliary LLM-JEPA SFT with Fish-135M Controls)",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "[non-inference] Run ~2-6 G4-h Colab JEPA Pilot A training a ~100M `LeJEPA/SIGReg` + `SALT` frozen-teacher + `Language-Reasoning JEPA` one-step energy ranker for `MEM-SWM-LITE` and advisory escalation (`src/graph/decision_gates.py::_should_escalate`), enforced with 13-token <2% overlap filter, paired bootstrap (~3 pp noise floor), and rank/collapse diagnostics (`intake-4753`..`4758`, `4785`, `4805`, `4806`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261226-15"
      ],
      "basis": "Verified Stage-2/2b evidence mapped to pinned consumer gap in handoffs/active/colab-training-program.md; zero overlap with open checkboxes."
    },
    {
      "scan_id": "SC-16",
      "source_ref": "intake-4753",
      "implementation_ref": "epyc-orchestrator@64cabac49 src/graph/decision_gates.py::_should_escalate; handoffs/active/memory-program.md & colab-training-program.md",
      "mechanism": "Colab JEPA Pilots A & B (MEM-SWM-LITE ~100M Encoder + 1-4B Auxiliary LLM-JEPA SFT with Fish-135M Controls)",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "[non-inference] Run +2-8 G4-h Colab JEPA Pilot B adding auxiliary cosine `LLM-JEPA` loss (`galilai-group/llm-jepa`, `DLLM-JEPA` asymmetric-view diagnostics) to 1-4B Colab SFT with mandatory `Fish-135M` three-arm controls (untouched base vs continued SFT without JEPA vs continued SFT + JEPA) and joint rank/LM-loss guardrails (`intake-4753`, `4754`, `4756`, `4758`, `4785`, `4805`, `4806`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261226-16"
      ],
      "basis": "Verified Stage-2/2b evidence mapped to pinned consumer gap in handoffs/active/colab-training-program.md; zero overlap with open checkboxes."
    },
    {
      "scan_id": "SC-17",
      "source_ref": "intake-4775",
      "implementation_ref": "epyc-root@5931ab026 handoffs/active/colab-training-program.md & model-evaluation-queue.md (GPU-LOOP-1/2/3)",
      "mechanism": "Colab Loop-Adapter-on-Frozen-Incumbent Pilot (4-10 G4-h + Local MI210 GPU-LOOP-3 Gate)",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "[non-inference] Run ~4-10 G4-h Colab loop-adapter-on-frozen-incumbent pilot (`~250-300 MB` adapter; <=1.7B smoke then `Q38FN`/`Qwen4-35B-A3B`) combining `BO(h,e)=RMSNorm(h)+alpha*e`, late `2->4` depth growth (70-80% tokens, 40-step LR re-warm), GDL/DDL scalar delta write, lookahead depth supervision (`rho=0.99`), optional `<copy>`/`LayerRoPE` arm, and `Q-Latent` VQ continuity collapse probe (`intake-4723`, `4724`, `4728`, `4734`..`4736`, `4768`, `4775`, `4777`, `4780`, `4807`, `4808`, `4820`, `4835`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261226-17"
      ],
      "basis": "Verified Stage-2/2b evidence mapped to pinned consumer gap in handoffs/active/colab-training-program.md; zero overlap with open checkboxes."
    },
    {
      "scan_id": "SC-18",
      "source_ref": "intake-4762",
      "implementation_ref": "epyc-inference-research@478a77892 scripts/colab_prep/colab_dm_transition_lora.py & distill_dwc_cdopd_trainer.py",
      "mechanism": "Zero-Cost Colab RL Data Packing (THD + KK + GRPO Tree), NPO Forgetting/Top-128+Tail Metrics & SubCuber A100 Screen",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "[non-inference] Land 0-extra-G4-h Colab data-plane & metric upgrades in `scripts/colab_prep/colab_dm_transition_lora.py` and `distill_dwc_cdopd_trainer.py`: flat/THD `cu_seqlens` sequence packing + Karmarkar-Karp dynamic batching + prefix-shared GRPO tree packing + explicit accumulation denominator (skipping multi-node Ray/RDMA), add `NPO` temperature-calibrated forgetting metrics (`dPPL`, `dPPL*`, sharpening gap) + top-128+tail FP64 logprob logging + `verify_tables.py` receipt verifier, and run a bounded <0.5 G4-h Colab A100 `microsoft/subcuber` FP16 prefill GEMM screen (`level=1`, `M,N,K>=2048`) (`intake-4708`, `4709`, `4751`, `4752`, `4762`, `4772`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261226-18"
      ],
      "basis": "Verified Stage-2/2b evidence mapped to pinned consumer gap in handoffs/active/colab-training-program.md; zero overlap with open checkboxes."
    },
    {
      "scan_id": "SC-19",
      "source_ref": "intake-4719",
      "implementation_ref": "epyc-root@5931ab026 handoffs/active/kv-cache-program.md; intake-3694 / intake-4719 / intake-4720",
      "mechanism": "Monitor MFlashKV Qwen4-35B-A3B L-3 prefetch, per-layer adaptive cache bonus, and 65 MiB Apache-2.0 indexer-Q delta for h",
      "consumer": "handoffs/active/kv-cache-program.md",
      "application": "M1",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-261226-19"
      ],
      "basis": "Monitor M1 owned by handoffs/active/kv-cache-program.md; trigger: long-context Qwen4 DDR5-host-KV miss latency becomes serving bottleneck."
    },
    {
      "scan_id": "SC-20",
      "source_ref": "intake-4764",
      "implementation_ref": "epyc-root@5931ab026 handoffs/active/model-evaluation-queue.md & deepseek-v41-flash-evaluation.md",
      "mechanism": "Monitor Ling-3.3-flash (MIT 560B/25B 1M MoE) and Ling-3.3-flash-dspark as large CPU-offload comparator on EPYC 1.13 TB D",
      "consumer": "handoffs/active/model-evaluation-queue.md",
      "application": "M2",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-261226-20"
      ],
      "basis": "Monitor M2 owned by handoffs/active/model-evaluation-queue.md; trigger: upstream llama.cpp merges Ling-3.3 KDA/CSA GGUF architecture support."
    },
    {
      "scan_id": "SC-21",
      "source_ref": "intake-4751",
      "implementation_ref": "epyc-root@5931ab026 handoffs/active/colab-training-program.md (HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO)",
      "mechanism": "Monitor NPO ratio-free PMD RL objective (4-10 G4-h, 6 B/trained param LoRA overhead), optional L2WM visual action-geomet",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "M3",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-261226-21"
      ],
      "basis": "Monitor M3 owned by handoffs/active/colab-training-program.md; immediate zero-RL metrics landed in P12, RL arm stays gated until HARNESS-ADAPTER-LOCAL-PILOT-1 block lifts."
    },
    {
      "scan_id": "SC-22",
      "source_ref": "intake-4722",
      "implementation_ref": "epyc-root@5931ab026 handoffs/active/kv-cache-program.md; intake-4722, intake-4767, intake-4791, intake-4804",
      "mechanism": "Keep Merc (ayaangazali/merc, TECHNICAL_REPORT.md, [INLINE-3]) on strict unverified watchlist under External Content Quar",
      "consumer": "handoffs/active/kv-cache-program.md",
      "application": "M4",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-261226-22"
      ],
      "basis": "Monitor M4 owned by handoffs/active/kv-cache-program.md; TECHNICAL_REPORT.md (intake-4804) proved 8 KB/4-tok-block SSD paging rather than O(1) KV and independent 4M recall was 0/24."
    },
    {
      "scan_id": "SC-23",
      "source_ref": "intake-4718",
      "implementation_ref": "epyc-root@5931ab026 handoffs/active/quantization-and-low-bit.md & harness-program.md",
      "mechanism": "Monitor Microsoft Olive/olive-recipes for ONNX/MIGraphX/Zen 5 auxiliary passes, FITQ 2.0 commit 147b7d2 delta, local HiG",
      "consumer": "handoffs/active/quantization-and-low-bit.md",
      "application": "M5",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-261226-23"
      ],
      "basis": "Monitor M5 owned by handoffs/active/quantization-and-low-bit.md; triggers: ONNX auxiliary model bottleneck, FITQ 2.0 ROCm wave64 release, OR solver demand, or RecurSearch paper release."
    },
    {
      "scan_id": "SC-24",
      "source_ref": "intake-3057",
      "implementation_ref": "epyc-root@5931ab026 handoffs/active/speculative-decoding.md (INF-50) & kv-cache-program.md (KVU-20)",
      "mechanism": "Monitor clean-room serving invariants (demand-backed verifier KV for INF-50/DF2, coalesced slot batching, HTTP per-slot ",
      "consumer": "handoffs/active/speculative-decoding.md",
      "application": "M6",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-261226-24"
      ],
      "basis": "Monitor M6 owned by handoffs/active/speculative-decoding.md; clean-room invariants only if multi-slot DF2 verifier KV or backpressure emerges as a measured bottleneck."
    },
    {
      "scan_id": "SC-25",
      "source_ref": "intake-4731",
      "implementation_ref": "epyc-root@5931ab026 handoffs/active/memory-program.md & colab-training-program.md",
      "mechanism": "Retain Weight-Space Programming line-removal locality & hash-folding notes, Graph-Looped Transformer scaled AttnRes & ha",
      "consumer": "handoffs/active/memory-program.md",
      "application": "K1",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-261226-25"
      ],
      "basis": "Knowledge-only closure K1 owned by handoffs/active/memory-program.md; informs compiled-knowledge locality evals and future Colab pretraining recipes without standalone tasks."
    },
    {
      "scan_id": "SC-26",
      "source_ref": "intake-4748",
      "implementation_ref": "epyc-root@5931ab026 handoffs/active/harness-program.md & stack-lifecycle-program.md",
      "mechanism": "Retain Skypro (tu95/Skypro) strictly as a defensive threat-model reference on protected-window capture and virtual-input",
      "consumer": "handoffs/active/harness-program.md",
      "application": "K2",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-261226-26"
      ],
      "basis": "Knowledge-only threat-model closure K2 owned by handoffs/active/harness-program.md; runtime installation/adoption explicitly declined."
    },
    {
      "scan_id": "SC-27",
      "source_ref": "intake-3057",
      "implementation_ref": "epyc-root@5931ab026 & epyc-orchestrator@64cabac49",
      "mechanism": "Decline any reuse of alesha-pro/llm.asm source, SASS, scripts, prose, or derived weights due to MITNC-1.0 license firewa",
      "consumer": "handoffs/active/stack-lifecycle-program.md",
      "application": "decline: mitnc license flow-down firewall prohibits code or derivative reuse",
      "disposition": "declined",
      "ledger_ids": [
        "RI-261226-27"
      ],
      "basis": "Explicit license-firewall decline; clean-room invariants separated into M6."
    },
    {
      "scan_id": "SC-28",
      "source_ref": "intake-4748",
      "implementation_ref": "epyc-root@5931ab026 & epyc-orchestrator@64cabac49",
      "mechanism": "Decline Skypro concealment/driver runtime adoption, magic-scraper 2captcha/CAPTCHA-solving integration, and hosted Orion",
      "consumer": "handoffs/active/stack-lifecycle-program.md",
      "application": "decline: security threat-model, anti-captcha, tls-refusal, and hosted-privacy boundaries",
      "disposition": "declined",
      "ledger_ids": [
        "RI-261226-28"
      ],
      "basis": "Explicit policy/security decline backed by hard TLS refusal (intake-4750), anti-CAPTCHA policy (intake-4749), and threat-model-only steering (intake-4748)."
    },
    {
      "scan_id": "SC-29",
      "source_ref": "intake-4724",
      "implementation_ref": "epyc-root@5931ab026 & epyc-orchestrator@64cabac49",
      "mechanism": "Decline post-hoc Ouro-style frozen-trajectory exit gates, GPU raw-NVMe destructive partition overwrite, diagonal-Fisher ",
      "consumer": "handoffs/active/stack-lifecycle-program.md",
      "application": "decline: concrete empirical regression or data-loss grounds (frozen-trajectory gate loss, raw-nvme overwrite, diagonal-fisher ece regression, sub-128-row cubic cutoff)",
      "disposition": "declined",
      "ledger_ids": [
        "RI-261226-29"
      ],
      "basis": "Explicit technical/empirical declines — zero build-cost-only excuses; every superior alternative is adopted in P5, P9, P12, and M1."
    }
  ],
  "actionable_additions": [
    {
      "ledger_id": "RI-261226-01",
      "source": "intake-4712",
      "action": "[non-inference] Implement KDA-style isolated pass/fail judge with hidden holdout shapes, secret-seeded inputs, Stage-4 perturbed-input HIP-graph replay (anti-output-caching), type-matched per-output tolerances, 5-10s MI210 thermal settle, and compact gfx90a/znver5 hardware-note skills (`intake-4712`, `intake-4772`, `intake-4773`, `intake-4796`..`4798`)",
      "terminal_mapping": "P1 / AK-KDA-ISOLATED-JUDGE-1"
    },
    {
      "ledger_id": "RI-261226-02",
      "source": "intake-4710",
      "action": "[non-inference] Add run-scoped shared investigation forum, demand-sensitive GPU-credit accounting (charging verification runs), and Git-ancestry verified-record rewards to standalone AutoKernel campaigns (`intake-4710`, `intake-4765`)",
      "terminal_mapping": "P1 / AK-AGENTV-FORUM-LINEAGE-1"
    },
    {
      "ledger_id": "RI-261226-03",
      "source": "intake-2703",
      "action": "[inference] Probe `ROCm/FlyDSL` `convert-gpu-to-rocdl{chipset=gfx90a}` + wave64 FP16/BF16 MFMA lowering with `ColfaxResearch/layout-categories` layout oracle on MI210 dense prefill GEMM (`intake-2703`, `intake-4711`, `intake-4792`)",
      "terminal_mapping": "P2 / V141-FLYDSL-GFX90A-A16W16-PROBE-1"
    },
    {
      "ledger_id": "RI-261226-04",
      "source": "intake-4717",
      "action": "[inference] Audit `llama.cpp` HIP backend for per-shape/per-ubatch buffer and HIP-graph cache retention across variable prompt/decode lengths (per `vLLM-Ascend PR #27801` pattern) and add long-run variable-shape MI210 VRAM growth regression test (`intake-4717`)",
      "terminal_mapping": "P2 / V141-HIP-VARSHAPE-VRAM-LEAK-AUDIT-1"
    },
    {
      "ledger_id": "RI-261226-05",
      "source": "intake-4713",
      "action": "[inference] Screen range-certified delayed integer widening (`vpmaddwd` packing bounds on `Q4_K`/`IQ4`/`Q8_0` x `Q8_K`) on Zen 5 AVX-512 with SMT overflow/equivalence checks, rotating benchmark order, and packed int16 VALU vs int8 MFMA MI210 design note (`intake-4713`..`4715`, `intake-4799`..`4801`)",
      "terminal_mapping": "P3 / CPU-LEANNATIVE-NARROW-ACC-SCREEN-1"
    },
    {
      "ledger_id": "RI-261226-06",
      "source": "intake-4716",
      "action": "[non-inference] Run bounded 1-day compiler codegen audit across GCC/Clang/AOCC `-march=znver5` (gather, reduction reassoc, 256-bit/masked stores) and ROCm 6.2 vs newer AMD clang `gfx90a` VGPR/AGPR/`launch_bounds`, filing minimized confirmed reproducers to INF-88 (`intake-4716`)",
      "terminal_mapping": "P3 / INF88-ZNVER5-AMDCLANG-1DAY-AUDIT-1"
    },
    {
      "ledger_id": "RI-261226-07",
      "source": "intake-4721",
      "action": "[inference] Prototype `StrideKV` batch-shared periodic selection reuse (`W_t = Retrieve(q_t) if t mod s == 0 else W_{t-1}`, `s=2`, recent set always appended) with CPU-executable stride schedule unit tests and stock-vs-modified token-id MD5 exactness harness on Qwen4-35B-A3B QSA (MI210) and DS41F lightning indexer (CPU) (`intake-4721`, `intake-4774`, `intake-4804`)",
      "terminal_mapping": "P4 / KV-STRIDEKV-S2-QSA-DS41F-1"
    },
    {
      "ledger_id": "RI-261226-08",
      "source": "intake-4726",
      "action": "[inference] Revive looped-transformer evaluation harness on MI210/CPU: evaluate training-free confidence (entropy/top-1/margin) + consecutive-loop agreement (`p>=0.9`) controllers, `Altum` zero-training weight edit (`MLP gain x1.1` + `W_U x0.8` hesitation suppression), CDB latency roofline `t(B)=delta+(gamma+alpha*L)*B`, KL effective-depth logit-lens, and `LoopedWSP` float64 + `R/2R/4R` invariance fixtures (`intake-4724`..`4730`, `4775`, `4781`, `4782`, `4809`, `4820`)",
      "terminal_mapping": "P5 / GPU-LOOP-REVIVAL-CONTROLLER-SCREEN-1"
    },
    {
      "ledger_id": "RI-261226-09",
      "source": "intake-4737",
      "action": "[non-inference] Implement Layers 1-2 of the 4-layer open-weight backdoor defense across `epyc-root`, `epyc-orchestrator`, and `graphene-root`: trusted lineage + SHA-256 artifact pins, GGUF static metadata/Jinja template scanner + hard `--chat-template-file` launch override, LoRA weight-delta fingerprint, and Kerkoporta tool-result behavioral canary screen (`intake-4737`, `intake-4738`, `intake-4740`)",
      "terminal_mapping": "P6 / SEC-MODEL-4LAYER-L1L2-ADMISSION-1"
    },
    {
      "ledger_id": "RI-261226-10",
      "source": "intake-4739",
      "action": "[non-inference] Implement Layers 3-4 runtime containment in `epyc-orchestrator`: harden `src/security/tool_output_envelope.py:preexec_gate` (interpreter destructive calls, shell-rc persistence, cmd-sub GET exfil, reverse shells), add logging-only `reasoning_content` co-emitted tool-call monitor, enforce default-deny egress + `.env` exclusion + read-only shell rc, and audit/promote `monty_repl` from default `False` (`src/features.py:302,1119`) to default-ON with fail-closed fallback confinement (`intake-4739`, `intake-4740`)",
      "terminal_mapping": "P6 / SEC-MODEL-4LAYER-L3L4-MONTY-1"
    },
    {
      "ledger_id": "RI-261226-11",
      "source": "intake-4741",
      "action": "[non-inference] Add anti-Goodhart verifier diagnostics to EvalTower: stratified Oracle-adjudicated `P/R/tau` + per-candidate `R_i/P_i` audit, Goodhart-mirage proxy-vs-Oracle halt monitor, per-item weighted rubric scoring (replacing unweighted All-Pass / AND-stacked dual judges), 5-20% Oracle PPI++ leaderboard debiasing, and offline comparison of `Keel` `zlib <15%` repetition detector against `_detect_streaming_repetition` (`intake-4741`, `intake-4776`)",
      "terminal_mapping": "P7 / EV-GOODHART-PR-TAU-PPI-1"
    },
    {
      "ledger_id": "RI-261226-12",
      "source": "intake-4742",
      "action": "[non-inference] Upgrade `scripts/autopilot/lexicographic_selection.py` (`compare_lexicographic`) with RAS composite 1-SE keep rule + capped min-over-gates `S_c=min{c,D,L}` + shuffled-target memorization guard + preflight checklist, and refactor `scripts/autopilot/species/gepa_optimizer.py` to the GEPA `omni` `Task/Engine/Result` protocol with independent `best_of_n` control, atomic eval reservations, and saturation-aware outcomes (`intake-886`, `intake-4742`..`4744`, `intake-4769`, `intake-4786`..`4788`, `intake-4810`..`4812`, `intake-4823`..`4827`)",
      "terminal_mapping": "P7 / AP-RAS-1SE-AND-GEPA-OMNI-1"
    },
    {
      "ledger_id": "RI-261226-13",
      "source": "intake-4745",
      "action": "[non-inference] Build unified Linux CUA & T3/UFH harness adapter combining accessibility-first AT-SPI2 handles (`computer-use-linux`, excluding `run_shell`/`js` & unencrypted HTTP) inside private Wayland/D-Bus/overlay sandboxes (`agent-workspace-linux`), screen-generation-scoped approvals (`TerpPilot`/`t3code_evidence_boundary.py`), stop-on-first-failure streamed action plans (`ZeroDive`), `dsh-Go`/`ds-harness-remote` reconnect/seat-approval envelopes, compact `FlashCUA` RIL timing, progressive sandboxed widgets (`DeepSeek Intelligent UI`), and local provenance scraping (`magic-scraper` with 2captcha permanently disabled & fail-closed CAPTCHA refusal) (`intake-4745`..`4747`, `4749`, `4771`, `4794`, `4795`, `4818`, `4819`, `4821`, `4822`, `4834`)",
      "terminal_mapping": "P8 / UFH-LINUX-CUA-SANDBOX-HARNESS-1"
    },
    {
      "ledger_id": "RI-261226-14",
      "source": "intake-4760",
      "action": "[non-inference] Run <1 G4-h Colab calibration & EK-FAC mislabel-pruning pilot on `:8198` `KnowLine-4B-Gen5.5` `r=8` LoRA using `bayesian_lora` low-rank K-FAC Laplace (`calculate_kronecker_factors` + `model_evidence` + `jacobian_mean/variance`, excluding diagonal Fisher) + 256-example EK-FAC influence scan, head-to-head against incumbent folded `T=1.50` (`ECE 0.1050` in `decision_backend_pin.py:61`), and distill a forward-only per-query variance/temperature head (or last-layer probit) for `:8198` (`intake-4759`..`4761`, `4783`, `4784`)",
      "terminal_mapping": "P9 / COLAB-KNOWLINE-LAPLACE-EKFAC-1"
    },
    {
      "ledger_id": "RI-261226-15",
      "source": "intake-4755",
      "action": "[non-inference] Run ~2-6 G4-h Colab JEPA Pilot A training a ~100M `LeJEPA/SIGReg` + `SALT` frozen-teacher + `Language-Reasoning JEPA` one-step energy ranker for `MEM-SWM-LITE` and advisory escalation (`src/graph/decision_gates.py::_should_escalate`), enforced with 13-token <2% overlap filter, paired bootstrap (~3 pp noise floor), and rank/collapse diagnostics (`intake-4753`..`4758`, `4785`, `4805`, `4806`)",
      "terminal_mapping": "P10 / COLAB-JEPA-PILOT-A-SWM-ENCODER-1"
    },
    {
      "ledger_id": "RI-261226-16",
      "source": "intake-4753",
      "action": "[non-inference] Run +2-8 G4-h Colab JEPA Pilot B adding auxiliary cosine `LLM-JEPA` loss (`galilai-group/llm-jepa`, `DLLM-JEPA` asymmetric-view diagnostics) to 1-4B Colab SFT with mandatory `Fish-135M` three-arm controls (untouched base vs continued SFT without JEPA vs continued SFT + JEPA) and joint rank/LM-loss guardrails (`intake-4753`, `4754`, `4756`, `4758`, `4785`, `4805`, `4806`)",
      "terminal_mapping": "P10 / COLAB-JEPA-PILOT-B-AUX-SFT-1"
    },
    {
      "ledger_id": "RI-261226-17",
      "source": "intake-4775",
      "action": "[non-inference] Run ~4-10 G4-h Colab loop-adapter-on-frozen-incumbent pilot (`~250-300 MB` adapter; <=1.7B smoke then `Q38FN`/`Qwen4-35B-A3B`) combining `BO(h,e)=RMSNorm(h)+alpha*e`, late `2->4` depth growth (70-80% tokens, 40-step LR re-warm), GDL/DDL scalar delta write, lookahead depth supervision (`rho=0.99`), optional `<copy>`/`LayerRoPE` arm, and `Q-Latent` VQ continuity collapse probe (`intake-4723`, `4724`, `4728`, `4734`..`4736`, `4768`, `4775`, `4777`, `4780`, `4807`, `4808`, `4820`, `4835`)",
      "terminal_mapping": "P11 / COLAB-LOOP-ADAPTER-INCUMBENT-1"
    },
    {
      "ledger_id": "RI-261226-18",
      "source": "intake-4762",
      "action": "[non-inference] Land 0-extra-G4-h Colab data-plane & metric upgrades in `scripts/colab_prep/colab_dm_transition_lora.py` and `distill_dwc_cdopd_trainer.py`: flat/THD `cu_seqlens` sequence packing + Karmarkar-Karp dynamic batching + prefix-shared GRPO tree packing + explicit accumulation denominator (skipping multi-node Ray/RDMA), add `NPO` temperature-calibrated forgetting metrics (`dPPL`, `dPPL*`, sharpening gap) + top-128+tail FP64 logprob logging + `verify_tables.py` receipt verifier, and run a bounded <0.5 G4-h Colab A100 `microsoft/subcuber` FP16 prefill GEMM screen (`level=1`, `M,N,K>=2048`) (`intake-4708`, `4709`, `4751`, `4752`, `4762`, `4772`)",
      "terminal_mapping": "P12 / COLAB-RL-PACKING-AND-NPO-METRICS-1"
    },
    {
      "ledger_id": "RI-261226-19",
      "source": "intake-4719",
      "action": "Monitor MFlashKV Qwen4-35B-A3B L-3 prefetch, per-layer adaptive cache bonus, and 65 MiB Apache-2.0 indexer-Q delta for host DDR5 KV tier (declining raw NVMe partition overwrite and NVFP4 base).",
      "terminal_mapping": "M1"
    },
    {
      "ledger_id": "RI-261226-20",
      "source": "intake-4764",
      "action": "Monitor Ling-3.3-flash (MIT 560B/25B 1M MoE) and Ling-3.3-flash-dspark as large CPU-offload comparator on EPYC 1.13 TB DDR5 once llama.cpp v3 converter and KDA/CSA support lands.",
      "terminal_mapping": "M2"
    },
    {
      "ledger_id": "RI-261226-21",
      "source": "intake-4751",
      "action": "Monitor NPO ratio-free PMD RL objective (4-10 G4-h, 6 B/trained param LoRA overhead), optional L2WM visual action-geometry study (1-2 G4-h), and modded-nanogpt/LayerRoPE drafter recipes pending HARNESS-ADAPTER-LOCAL-PILOT-1 block lift or explicit operator RL clearance.",
      "terminal_mapping": "M3"
    },
    {
      "ledger_id": "RI-261226-22",
      "source": "intake-4722",
      "action": "Keep Merc (ayaangazali/merc, TECHNICAL_REPORT.md, [INLINE-3]) on strict unverified watchlist under External Content Quarantine with zero Merc handoff work (token-id MD5 check extracted clean-room into P4).",
      "terminal_mapping": "M4"
    },
    {
      "ledger_id": "RI-261226-23",
      "source": "intake-4718",
      "action": "Monitor Microsoft Olive/olive-recipes for ONNX/MIGraphX/Zen 5 auxiliary passes, FITQ 2.0 commit 147b7d2 delta, local HiGHS/SCIP/OR-Tools/Ipopt MCP solver alternative to Orion, and RecurSearch canonical paper/code release.",
      "terminal_mapping": "M5"
    },
    {
      "ledger_id": "RI-261226-24",
      "source": "intake-3057",
      "action": "Monitor clean-room serving invariants (demand-backed verifier KV for INF-50/DF2, coalesced slot batching, HTTP per-slot admission backpressure) without reusing any MITNC-1.0 llm.asm code or artifacts.",
      "terminal_mapping": "M6"
    },
    {
      "ledger_id": "RI-261226-25",
      "source": "intake-4731",
      "action": "Retain Weight-Space Programming line-removal locality & hash-folding notes, Graph-Looped Transformer scaled AttnRes & hash-locked 30M recipe notes, and Orb/Scribe architectural boundaries as knowledge-only design references.",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "RI-261226-26",
      "source": "intake-4748",
      "action": "Retain Skypro (tu95/Skypro) strictly as a defensive threat-model reference on protected-window capture and virtual-input attribution limits; prohibit any runtime adoption.",
      "terminal_mapping": "K2"
    },
    {
      "ledger_id": "RI-261226-27",
      "source": "intake-3057",
      "action": "Decline any reuse of alesha-pro/llm.asm source, SASS, scripts, prose, or derived weights due to MITNC-1.0 license firewall.",
      "terminal_mapping": "decline: mitnc license flow-down firewall prohibits code or derivative reuse"
    },
    {
      "ledger_id": "RI-261226-28",
      "source": "intake-4748",
      "action": "Decline Skypro concealment/driver runtime adoption, magic-scraper 2captcha/CAPTCHA-solving integration, and hosted Orion endpoint (TLS self-signed refusal + hosted data privacy boundary).",
      "terminal_mapping": "decline: security threat-model, anti-captcha, tls-refusal, and hosted-privacy boundaries"
    },
    {
      "ledger_id": "RI-261226-29",
      "source": "intake-4724",
      "action": "Decline post-hoc Ouro-style frozen-trajectory exit gates, GPU raw-NVMe destructive partition overwrite, diagonal-Fisher Laplace, and SubCubic-LLM on batch-1 quantized decode.",
      "terminal_mapping": "decline: concrete empirical regression or data-loss grounds (frozen-trajectory gate loss, raw-nvme overwrite, diagonal-fisher ece regression, sub-128-row cubic cutoff)"
    }
  ],
  "steering_reconciliation": [
    {
      "seq": 1,
      "stage": 1,
      "verbatim": "Automatically accept every recommended deep dive and literature expansion for up to four Stage 2 sweeps.",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "Executed in full across Waves k=0..4 (67 + 32 + 16 + 14 + 2 = 131 sources, 61 Stage-2/2b workers, 0 retries, audit_stage2_quality exit 0, SC76 1014/1014 exit 0)."
    },
    {
      "seq": 2,
      "stage": 1,
      "verbatim": "Cluster 1: SubCubic-LLM (arXiv:2612.40290) + SubCuber PLDI 2026 — evaluate 1-level Strassen-Winograd fusion/LDS/threshold rules on gfx90a FP16/BF16 prefill GEMM (M,N,K >= 2K-4K), skipping memory-bound quantized decode.",
      "disposition": "planned",
      "plan_ref": "P12",
      "reason": "Gate HIP porting behind bounded <0.5 G4-h Colab A100 SubCuber (intake-4772) FP16 prefill screen (M,N,K>=2048); explicitly decline batch-1 quantized decode on technical <128-row cubic cutoff."
    },
    {
      "seq": 3,
      "stage": 1,
      "verbatim": "Cluster 2: Inferact Agent V + ROCm/FlyDSL (re-encounter intake-2703) + flydsl-examples + [INLINE-1] — test convert-gpu-to-rocdl{chipset=gfx90a} + Agent V shared-forum/GPU-bidding hillclimb.",
      "disposition": "planned",
      "plan_ref": "P2",
      "reason": "P2 owns the FlyDSL gfx90a A16W16 compatibility probe (with ColfaxResearch/layout-categories oracle); P1 owns Agent V shared-forum, GPU-credit bidding, and Git-lineage verified rewards for INF-65."
    },
    {
      "seq": 4,
      "stage": 1,
      "verbatim": "Cluster 3: Kernel Design Agents / KDA (arXiv:2612.38337) — judge-isolation, hidden randomized shape/seed tests, anti-hardcoding/canary checks, compact hardware-note schema for gfx90a/Zen 5.",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "Adopted into P1 (AK-KDA-ISOLATED-JUDGE-1) covering hidden holdout shapes, secret seeds, Stage-4 perturbed HIP-graph replay, type-matched tolerances, and gfx90a/znver5 hardware-note skills."
    },
    {
      "seq": 5,
      "stage": 1,
      "verbatim": "Cluster 4: lean-native + native-benchmarks + veritylabs — narrow-accumulator SIMD packing bounds (Q4_K/IQ4/Q8_0 x Q8_K) delaying vpmaddwd widening on Zen 5 AVX-512 & packed int16 VALU / int8 MFMA on MI210 (KLD-exact, SMT-certified; stop rule <2%).",
      "disposition": "planned",
      "plan_ref": "P3",
      "reason": "Adopted into P3 (CPU-LEANNATIVE-NARROW-ACC-SCREEN-1) with SMT equivalence checks, rotating benchmark order, and <2% futility stop rule."
    },
    {
      "seq": 6,
      "stage": 1,
      "verbatim": "Cluster 5: AI-found GCC AMD family 15h tuning bugs (Tom's Hardware) — bounded 1-day GCC/Clang/AOCC -march=znver5 + ROCm 6.2 vs newer AMD clang VGPR/AGPR/iglp/launch_bounds audit (feed upstreamable bugs to INF-88; stop rule <2%).",
      "disposition": "planned",
      "plan_ref": "P3",
      "reason": "Adopted into P3 (INF88-ZNVER5-AMDCLANG-1DAY-AUDIT-1) targeting handoffs/active/amd-upstream-contribution.md (INF-88) with strict 1-day cap and <2% stop rule."
    },
    {
      "seq": 7,
      "stage": 1,
      "verbatim": "Cluster 6: alesha-pro/llm.asm (re-encounter intake-3057, MITNC-1.0 ZERO CODE/DERIVATIVE REUSE) + [INLINE-2] — clean-room principles ONLY (fused per-layer dispatch, demand-backed verifier KV for INF-50/DF2, radix prefix cache vs KVU-20, HTTP per-slot backpressure).",
      "disposition": "planned",
      "plan_ref": "M6",
      "reason": "MITNC-1.0 code/SASS/weights reuse explicitly declined (D1); clean-room demand-backed verifier KV & per-slot backpressure retained as monitor M6 (radix prefix sharing already covered)."
    },
    {
      "seq": 8,
      "stage": 1,
      "verbatim": "Cluster 7: vLLM-Ascend PR #27801 — audit llama.cpp HIP backend for per-shape/per-ubatch buffer allocations/graph caches leaking across varying seq lengths + long-run VRAM growth test.",
      "disposition": "planned",
      "plan_ref": "P2",
      "reason": "Adopted into P2 (V141-HIP-VARSHAPE-VRAM-LEAK-AUDIT-1) grounded in PR #27801 517-line diff (retained gathered tensors keyed by step shape -> HIP per-ubatch & graph cache retention test)."
    },
    {
      "seq": 9,
      "stage": 1,
      "verbatim": "Cluster 8: Microsoft Olive — low-priority pass-search & ROCm/MIGraphX/Zen 5 EP check (+ FITQ 2.0 delta note on commit 147b7d2 without re-ingesting Dec-25 base).",
      "disposition": "planned",
      "plan_ref": "M5",
      "reason": "Retained as low-priority monitor M5 alongside olive-recipes (intake-4793) and FITQ 2.0 commit 147b7d2 delta check."
    },
    {
      "seq": 10,
      "stage": 1,
      "verbatim": "Cluster 9: MFlashKV for Qwen4-35B-A3B (blog + HF weights, incremental over intake-3694) — MI210 64 GB + EPYC DDR5 page-cache vs NVMe + gfx90a HIP path (flag raw partition overwrite).",
      "disposition": "planned",
      "plan_ref": "M1",
      "reason": "Destructive raw-NVMe partition write declined (D5); L-3 prefetch, per-layer adaptive bonus, and 65 MiB Apache-2.0 indexer-Q delta retained as monitor M1 for host DDR5 tier."
    },
    {
      "seq": 11,
      "stage": 1,
      "verbatim": "Cluster 10: StrideKV (arXiv:2612.35527) — batch-shared retrieval stride s=2 over CPU-offloaded KV + MI210 working set (DS41F, KVU-20), checking batch-1 behavior.",
      "disposition": "planned",
      "plan_ref": "P4",
      "reason": "Adopted into P4 (KV-STRIDEKV-S2-QSA-DS41F-1) covering Qwen4 QSA (MI210) and DS41F lightning indexer (CPU) at B=1 and B=4..16, reusing iPPLab/StrideKV schedule tests."
    },
    {
      "seq": 12,
      "stage": 1,
      "verbatim": "Cluster 11: ayaangazali/merc + [INLINE-3] Merc O(1) KV claim — STRICT UNVERIFIED WATCHLIST under External Content Quarantine (0/24 independent 4M Wikipedia recall; NO handoffs until code/evidence lands).",
      "disposition": "planned",
      "plan_ref": "M4",
      "reason": "Wave k=2 TECHNICAL_REPORT.md (intake-4804) proved Merc is 8 KB/4-tok-block SSD paging rather than O(1) KV; retained strictly as watchlist M4 with zero Merc handoffs (only borrowing stock-vs-modified token-id MD5 exactness check into P4)."
    },
    {
      "seq": 13,
      "stage": 1,
      "verbatim": "Cluster 12: Revived Looped Transformers & Latent Reasoning Track ([INLINE-4], Q-Latent, TaH2, CDB, Fixed-Prior Halting, Shared-KV Energy, LoopedWSP, Altum, WSP-No-Transformers, GLT, GDL/DDL-2, CPLM) — methodical depth-vs-speed controller + GPU-LOOP-3 gate (>=97% max-depth acc at <=0.6x compute) + RAS 1-SE.",
      "disposition": "planned",
      "plan_ref": "P5",
      "reason": "Revived via P5 (GPU-LOOP-REVIVAL-CONTROLLER-SCREEN-1) on MI210/CPU + P11 (Colab loop-adapter pilot), explicitly declining post-hoc frozen-trajectory Ouro gates (D5) in favor of confidence/agreement readouts + Altum + LoopedWSP fixtures."
    },
    {
      "seq": 14,
      "stage": 1,
      "verbatim": "Cluster 13: Backdoored Open-Weight Models (Quesma LoRA, Quesma GGUF, JFrog Agent-Akeout, Kerkoporta) — 4-layer defense plan across epyc-root/epyc-orchestrator/graphene-root including monty_repl default-ON check.",
      "disposition": "planned",
      "plan_ref": "P6",
      "reason": "Grounded finding: monty_repl is still default False in orch/src/features.py:302,1119! Adopted into P6 (SEC-MODEL-4LAYER-L1L2-ADMISSION-1 + SEC-MODEL-4LAYER-L3L4-MONTY-1) covering all 4 layers."
    },
    {
      "seq": 15,
      "stage": 1,
      "verbatim": "Cluster 14: Goodhart Mirage + [INLINE-5] Agent Field Guide + RAS + [INLINE-6] RecurSearch + GEPA optimize_anything omni (re-encounter intake-886 + PR #346) + Hatchery delta.",
      "disposition": "planned",
      "plan_ref": "P7",
      "reason": "Adopted into P7 (EV-GOODHART-PR-TAU-PPI-1 + AP-RAS-1SE-AND-GEPA-OMNI-1) covering P/R/tau + PPI++, RAS composite 1-SE keep rule, GEPA Task/Engine/Result + best_of_n + preflight; RecurSearch monitored in M5 pending canonical paper/code."
    },
    {
      "seq": 16,
      "stage": 1,
      "verbatim": "Cluster 15: Unified User-Facing Computer-Use Harness & Tools (TerpPilot, ZeroDive, dsh-Go, [INLINE-7] FlashCUA addendum; Skypro THREAT MODEL ONLY DO NOT ADOPT; magic-scraper disable 2captcha; Orion hosted demo privacy risk keep OFF -> local HiGHS/SCIP/OR-Tools/Ipopt MCP).",
      "disposition": "planned",
      "plan_ref": "P8",
      "reason": "Adopted into P8 (UFH-LINUX-CUA-SANDBOX-HARNESS-1) enriched with Wave k=3..4 discoveries computer-use-linux (4821) + agent-workspace-linux (4834); Skypro adoption declined (D2/K2), 2captcha declined (D3), Orion declined (D4/M5)."
    },
    {
      "seq": 17,
      "stage": 1,
      "verbatim": "Cluster 16: Ling-3.3-flash (MIT, 560B/25B active 1M MoE) — large CPU-offload MoE comparator on EPYC 1.13 TB DDR5 once llama.cpp support lands.",
      "disposition": "planned",
      "plan_ref": "M2",
      "reason": "Retained as monitor M2 (including Wave k=1 Ling-3.3-flash-dspark intake-4789 & TDS summary intake-4790) triggered by llama.cpp v3 converter & KDA/CSA support."
    },
    {
      "seq": 18,
      "stage": 1,
      "verbatim": "Cluster 17 (Colab ~1,673 CU): K-FAC + Laplace-LoRA + EK-FAC — <1 G4-h targeting :8198 KnowLine-4B-Gen5.5 r=8 LoRA (beat ECE 0.1050 at <=31.5 ms p50) + EK-FAC mislabel pruning.",
      "disposition": "planned",
      "plan_ref": "P9",
      "reason": "Adopted into P9 (COLAB-KNOWLINE-LAPLACE-EKFAC-1, <1 G4-h) using bayesian_lora (4784), compared strictly against incumbent folded T=1.50 (decision_backend_pin.py:61) with forward-only variance/temperature head distillation; diagonal Fisher declined (D5)."
    },
    {
      "seq": 19,
      "stage": 1,
      "verbatim": "Cluster 18 (Colab): JEPA Pilots A & B (LLM-JEPA, SALT, DLLM-JEPA, Language-Reasoning JEPA, Fish-135M caveat) — Pilot A ~2-6 G4-h ~100M LeJEPA/SIGReg+SALT encoder for MEM-SWM-LITE; Pilot B +2-8 G4-h LLM-JEPA aux loss on 1-4B SFT.",
      "disposition": "planned",
      "plan_ref": "P10",
      "reason": "Adopted into P10 (COLAB-JEPA-PILOT-A-SWM-ENCODER-1 ~2-6 G4-h + COLAB-JEPA-PILOT-B-AUX-SFT-1 +2-8 G4-h) with mandatory Fish-135M 3-arm controls, 13-token overlap filter, and paired bootstrap."
    },
    {
      "seq": 20,
      "stage": 1,
      "verbatim": "Cluster 19 (Colab): NPO (arXiv:2612.41057 + callsys/NPO) — ~4-10 G4-h low-forgetting ratio-free Policy Mirror Descent for OpenFrontier-10K / V141-COLAB-CATALYZED-FT-RECIPE / Qwen4 RL (check 2 extra weight copies VRAM).",
      "disposition": "planned",
      "plan_ref": "P12",
      "reason": "VRAM verified: 2 extra copies = 6 B/trained param (<1 GB on Qwen4 LoRA). Immediate zero-RL-risk metrics (dPPL* forgetting + top-128+tail FP64 logprob logging) adopted in P12; NPO RL arm itself monitored in M3 pending HARNESS-ADAPTER-LOCAL-PILOT-1 block lift."
    },
    {
      "seq": 21,
      "stage": 1,
      "verbatim": "Cluster 20 (Colab): Loop-Adapter-on-Frozen-Incumbent (~4-10 G4-h) — train ~250-300 MB loop adapter on served incumbent (Q38FN/Qwen4-35B-A3B), validate locally on MI210 wall time + GPU-LOOP-3.",
      "disposition": "planned",
      "plan_ref": "P11",
      "reason": "Adopted into P11 (COLAB-LOOP-ADAPTER-INCUMBENT-1, 4-10 G4-h) integrating BO(h,e), 2->4 depth growth, GDL/DDL scalar delta, lookahead supervision, VQ collapse check, and MI210 GPU-LOOP-3 + RAS 1-SE validation."
    },
    {
      "seq": 22,
      "stage": 1,
      "verbatim": "Cluster 21 (Colab): RL Data Packing (syscrafts.dev) + L2WM — 0 extra G4-h for flat/THD cu_seqlens + shared-prefix GRPO tree packing + Karmarkar-Karp dynamic batching across planned RL jobs (skip multi-node Ray/RDMA); L2WM low-priority ~1-2 G4-h optional study.",
      "disposition": "planned",
      "plan_ref": "P12",
      "reason": "Zero-cost RL data packing adopted immediately into P12 (COLAB-RL-PACKING-AND-NPO-METRICS-1, 0 extra G4-h, skipping multi-node Ray/RDMA); L2WM low-priority optional study monitored in M3."
    }
  ],
  "outcome_reviews": {
    "RI-261226-01": {
      "required_outcome": "Isolated judge contract + perturbed-input replay rejects 100% of planted output-caching/shape-overfit canaries while passing live MI210/Zen 5 baselines.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox AK-KDA-ISOLATED-JUDGE-1 in handoffs/active/autokernel-akx-program.md with predeclared stop/promotion rule and verified consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "AK-KDA-ISOLATED-JUDGE-1",
          "task_text": "- [ ] **AK-KDA-ISOLATED-JUDGE-1** [non-inference] Implement KDA-style isolated pass/fail judge with hidden holdout shapes, secret-seeded inputs, Stage-4 perturbed-input HIP-graph replay (anti-output-caching), type-matched per-output tolerances, 5-10s MI210 thermal settle, and compact gfx90a/znver5 hardware-note skills (`intake-4712`, `intake-4772`, `intake-4773`, `intake-4796`..`4798`) — done when: isolated judge rejects planted cached-output/hardcoded-shape canaries on 100% of synthetic negatives and passes clean baseline kernels across MI210/Zen 5.",
          "acceptance": "Isolated judge contract + perturbed-input replay rejects 100% of planted output-caching/shape-overfit canaries while passing live MI210/Zen 5 baselines."
        }
      ]
    },
    "RI-261226-02": {
      "required_outcome": "Standalone AutoKernel forum/credit/lineage controller verified by deterministic replay tests for credit conservation and Git-lineage attribution.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox AK-AGENTV-FORUM-LINEAGE-1 in handoffs/active/autokernel-akx-program.md with predeclared stop/promotion rule and verified consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "AK-AGENTV-FORUM-LINEAGE-1",
          "task_text": "- [ ] **AK-AGENTV-FORUM-LINEAGE-1** [non-inference] Add run-scoped shared investigation forum, demand-sensitive GPU-credit accounting (charging verification runs), and Git-ancestry verified-record rewards to standalone AutoKernel campaigns (`intake-4710`, `intake-4765`) — done when: unit/replay tests verify credit conservation, verification debiting, and monotonic lineage reward attribution.",
          "acceptance": "Standalone AutoKernel forum/credit/lineage controller verified by deterministic replay tests for credit conservation and Git-lineage attribution."
        }
      ]
    },
    "RI-261226-03": {
      "required_outcome": "MI210 gfx90a FlyDSL lowering feasibility + >=2% speedup screen against stock HIP/rocBLAS on frozen M,N,K>=2048 shapes (or clean <2% stop receipt).",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox V141-FLYDSL-GFX90A-A16W16-PROBE-1 in handoffs/active/kernel-champion-and-promotion.md with predeclared stop/promotion rule and verified consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/kernel-champion-and-promotion.md",
          "task_id": "V141-FLYDSL-GFX90A-A16W16-PROBE-1",
          "task_text": "- [ ] **V141-FLYDSL-GFX90A-A16W16-PROBE-1** [inference] Probe `ROCm/FlyDSL` `convert-gpu-to-rocdl{chipset=gfx90a}` + wave64 FP16/BF16 MFMA lowering with `ColfaxResearch/layout-categories` layout oracle on MI210 dense prefill GEMM (`intake-2703`, `intake-4711`, `intake-4792`) — done when: either a bit/tolerance-verified gfx90a GEMM beats stock rocBLAS/HIP by >=2% on M,N,K>=2048 or stops under the <2% futility rule with compiler-gap receipt.",
          "acceptance": "MI210 gfx90a FlyDSL lowering feasibility + >=2% speedup screen against stock HIP/rocBLAS on frozen M,N,K>=2048 shapes (or clean <2% stop receipt)."
        }
      ]
    },
    "RI-261226-04": {
      "required_outcome": "Zero-drift variable-shape MI210 VRAM retention test (200 mixed-length requests) and code audit of HIP scratch/graph caches.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox V141-HIP-VARSHAPE-VRAM-LEAK-AUDIT-1 in handoffs/active/kernel-champion-and-promotion.md with predeclared stop/promotion rule and verified consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/kernel-champion-and-promotion.md",
          "task_id": "V141-HIP-VARSHAPE-VRAM-LEAK-AUDIT-1",
          "task_text": "- [ ] **V141-HIP-VARSHAPE-VRAM-LEAK-AUDIT-1** [inference] Audit `llama.cpp` HIP backend for per-shape/per-ubatch buffer and HIP-graph cache retention across variable prompt/decode lengths (per `vLLM-Ascend PR #27801` pattern) and add long-run variable-shape MI210 VRAM growth regression test (`intake-4717`) — done when: 200-request variable-shape replay holds MI210 RSS/VRAM slope <=0 MiB drift after warmup with zero per-shape leaks.",
          "acceptance": "Zero-drift variable-shape MI210 VRAM retention test (200 mixed-length requests) and code audit of HIP scratch/graph caches."
        }
      ]
    },
    "RI-261226-05": {
      "required_outcome": "SMT-checked narrow-accumulator AVX-512 kernel screen with KLD-exact parity and predeclared >=2% speedup / <2% futility stop rule.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox CPU-LEANNATIVE-NARROW-ACC-SCREEN-1 in handoffs/active/cpu-decode-roofline-program.md with predeclared stop/promotion rule and verified consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/cpu-decode-roofline-program.md",
          "task_id": "CPU-LEANNATIVE-NARROW-ACC-SCREEN-1",
          "task_text": "- [ ] **CPU-LEANNATIVE-NARROW-ACC-SCREEN-1** [inference] Screen range-certified delayed integer widening (`vpmaddwd` packing bounds on `Q4_K`/`IQ4`/`Q8_0` x `Q8_K`) on Zen 5 AVX-512 with SMT overflow/equivalence checks, rotating benchmark order, and packed int16 VALU vs int8 MFMA MI210 design note (`intake-4713`..`4715`, `intake-4799`..`4801`) — done when: bit/KLD-exact candidate achieves >=2% Zen 5 dot-kernel speedup over incumbent or cleanly stops at <2%.",
          "acceptance": "SMT-checked narrow-accumulator AVX-512 kernel screen with KLD-exact parity and predeclared >=2% speedup / <2% futility stop rule."
        }
      ]
    },
    "RI-261226-06": {
      "required_outcome": "Time-boxed 1-day Zen 5 + AMD clang gfx90a codegen audit feeding minimized >=2% regressions to INF-88 (or clean <2% closure).",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox INF88-ZNVER5-AMDCLANG-1DAY-AUDIT-1 in handoffs/active/amd-upstream-contribution.md with predeclared stop/promotion rule and verified consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/amd-upstream-contribution.md",
          "task_id": "INF88-ZNVER5-AMDCLANG-1DAY-AUDIT-1",
          "task_text": "- [ ] **INF88-ZNVER5-AMDCLANG-1DAY-AUDIT-1** [non-inference] Run bounded 1-day compiler codegen audit across GCC/Clang/AOCC `-march=znver5` (gather, reduction reassoc, 256-bit/masked stores) and ROCm 6.2 vs newer AMD clang `gfx90a` VGPR/AGPR/`launch_bounds`, filing minimized confirmed reproducers to INF-88 (`intake-4716`) — done when: time-boxed 1-day disassembly/microbench report lists confirmed >=2% codegen regressions as minimized INF-88 reproducers or closes cleanly below 2%.",
          "acceptance": "Time-boxed 1-day Zen 5 + AMD clang gfx90a codegen audit feeding minimized >=2% regressions to INF-88 (or clean <2% closure)."
        }
      ]
    },
    "RI-261226-07": {
      "required_outcome": "CPU schedule unit tests + B=1 and batched B=4..16 MI210/CPU benchmark + KLD/recall parity report against stock QSA/DS41F indexer.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox KV-STRIDEKV-S2-QSA-DS41F-1 in handoffs/active/kv-cache-program.md with predeclared stop/promotion rule and verified consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/kv-cache-program.md",
          "task_id": "KV-STRIDEKV-S2-QSA-DS41F-1",
          "task_text": "- [ ] **KV-STRIDEKV-S2-QSA-DS41F-1** [inference] Prototype `StrideKV` batch-shared periodic selection reuse (`W_t = Retrieve(q_t) if t mod s == 0 else W_{t-1}`, `s=2`, recent set always appended) with CPU-executable stride schedule unit tests and stock-vs-modified token-id MD5 exactness harness on Qwen4-35B-A3B QSA (MI210) and DS41F lightning indexer (CPU) (`intake-4721`, `intake-4774`, `intake-4804`) — done when: B=1 and B=4..16 long-context screen reports speedup and KLD/recall delta against stock baseline under predeclared >=5% speedup / zero-KLD-regression gate.",
          "acceptance": "CPU schedule unit tests + B=1 and batched B=4..16 MI210/CPU benchmark + KLD/recall parity report against stock QSA/DS41F indexer."
        }
      ]
    },
    "RI-261226-08": {
      "required_outcome": "MI210/CPU evaluation of training-free halting controllers + Altum edit + CDB roofline + LoopedWSP numerics against the >=97% acc / <=0.6x compute GPU-LOOP-3 gate.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox GPU-LOOP-REVIVAL-CONTROLLER-SCREEN-1 in handoffs/active/model-evaluation-queue.md with predeclared stop/promotion rule and verified consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/model-evaluation-queue.md",
          "task_id": "GPU-LOOP-REVIVAL-CONTROLLER-SCREEN-1",
          "task_text": "- [ ] **GPU-LOOP-REVIVAL-CONTROLLER-SCREEN-1** [inference] Revive looped-transformer evaluation harness on MI210/CPU: evaluate training-free confidence (entropy/top-1/margin) + consecutive-loop agreement (`p>=0.9`) controllers, `Altum` zero-training weight edit (`MLP gain x1.1` + `W_U x0.8` hesitation suppression), CDB latency roofline `t(B)=delta+(gamma+alpha*L)*B`, KL effective-depth logit-lens, and `LoopedWSP` float64 + `R/2R/4R` invariance fixtures (`intake-4724`..`4730`, `4775`, `4781`, `4782`, `4809`, `4820`) — done when: controller report settles GPU-LOOP-3 gate (>=97% max-depth acc at <=0.6x compute + RAS 1-SE) on frozen held-out math/code suites.",
          "acceptance": "MI210/CPU evaluation of training-free halting controllers + Altum edit + CDB roofline + LoopedWSP numerics against the >=97% acc / <=0.6x compute GPU-LOOP-3 gate."
        }
      ]
    },
    "RI-261226-09": {
      "required_outcome": "Automated GGUF Jinja scanner, hard --chat-template-file enforcement, SHA-256/lineage pinning, and Kerkoporta behavioral canary test suite passing on planted negative fixtures.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox SEC-MODEL-4LAYER-L1L2-ADMISSION-1 in handoffs/active/stack-lifecycle-program.md with predeclared stop/promotion rule and verified consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/stack-lifecycle-program.md",
          "task_id": "SEC-MODEL-4LAYER-L1L2-ADMISSION-1",
          "task_text": "- [ ] **SEC-MODEL-4LAYER-L1L2-ADMISSION-1** [non-inference] Implement Layers 1-2 of the 4-layer open-weight backdoor defense across `epyc-root`, `epyc-orchestrator`, and `graphene-root`: trusted lineage + SHA-256 artifact pins, GGUF static metadata/Jinja template scanner + hard `--chat-template-file` launch override, LoRA weight-delta fingerprint, and Kerkoporta tool-result behavioral canary screen (`intake-4737`, `intake-4738`, `intake-4740`) — done when: CI/admission gate blocks planted 4-line GGUF Jinja backdoor and unpinned SHA artifacts, and behavioral canary harness runs cleanly against served base vs candidate checkpoints.",
          "acceptance": "Automated GGUF Jinja scanner, hard --chat-template-file enforcement, SHA-256/lineage pinning, and Kerkoporta behavioral canary test suite passing on planted negative fixtures."
        }
      ]
    },
    "RI-261226-10": {
      "required_outcome": "Hardened preexec_gate + reasoning-trace monitor + default-deny egress + monty_repl default-ON passing adversarial escape & REPL regression suites.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox SEC-MODEL-4LAYER-L3L4-MONTY-1 in handoffs/active/harness-program.md with predeclared stop/promotion rule and verified consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "SEC-MODEL-4LAYER-L3L4-MONTY-1",
          "task_text": "- [ ] **SEC-MODEL-4LAYER-L3L4-MONTY-1** [non-inference] Implement Layers 3-4 runtime containment in `epyc-orchestrator`: harden `src/security/tool_output_envelope.py:preexec_gate` (interpreter destructive calls, shell-rc persistence, cmd-sub GET exfil, reverse shells), add logging-only `reasoning_content` co-emitted tool-call monitor, enforce default-deny egress + `.env` exclusion + read-only shell rc, and audit/promote `monty_repl` from default `False` (`src/features.py:302,1119`) to default-ON with fail-closed fallback confinement (`intake-4739`, `intake-4740`) — done when: adversarial preexec/exfil/REPL-escape unit tests pass 100% and `monty_repl` default-ON passes full REPL regression suite.",
          "acceptance": "Hardened preexec_gate + reasoning-trace monitor + default-deny egress + monty_repl default-ON passing adversarial escape & REPL regression suites."
        }
      ]
    },
    "RI-261226-11": {
      "required_outcome": "EvalTower verifier P/R/tau + per-candidate R_i/P_i + PPI++ debiasing + Keel zlib repetition comparison verified on frozen adjudicated traces.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox EV-GOODHART-PR-TAU-PPI-1 in handoffs/active/eval-tower-program.md with predeclared stop/promotion rule and verified consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/eval-tower-program.md",
          "task_id": "EV-GOODHART-PR-TAU-PPI-1",
          "task_text": "- [ ] **EV-GOODHART-PR-TAU-PPI-1** [non-inference] Add anti-Goodhart verifier diagnostics to EvalTower: stratified Oracle-adjudicated `P/R/tau` + per-candidate `R_i/P_i` audit, Goodhart-mirage proxy-vs-Oracle halt monitor, per-item weighted rubric scoring (replacing unweighted All-Pass / AND-stacked dual judges), 5-20% Oracle PPI++ leaderboard debiasing, and offline comparison of `Keel` `zlib <15%` repetition detector against `_detect_streaming_repetition` (`intake-4741`, `intake-4776`) — done when: unit/replay suite verifies `R_i/P_i` distortion detection, PPI++ CI calibration, and repetition-loop F1 on frozen traces.",
          "acceptance": "EvalTower verifier P/R/tau + per-candidate R_i/P_i + PPI++ debiasing + Keel zlib repetition comparison verified on frozen adjudicated traces."
        }
      ]
    },
    "RI-261226-12": {
      "required_outcome": "RAS composite 1-SE selector + GEPA Task/Engine/Result + best_of_n control + preflight verified by deterministic AutoPilot replay and unit tests.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox AP-RAS-1SE-AND-GEPA-OMNI-1 in handoffs/active/autopilot-program.md with predeclared stop/promotion rule and verified consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/autopilot-program.md",
          "task_id": "AP-RAS-1SE-AND-GEPA-OMNI-1",
          "task_text": "- [ ] **AP-RAS-1SE-AND-GEPA-OMNI-1** [non-inference] Upgrade `scripts/autopilot/lexicographic_selection.py` (`compare_lexicographic`) with RAS composite 1-SE keep rule + capped min-over-gates `S_c=min{c,D,L}` + shuffled-target memorization guard + preflight checklist, and refactor `scripts/autopilot/species/gepa_optimizer.py` to the GEPA `omni` `Task/Engine/Result` protocol with independent `best_of_n` control, atomic eval reservations, and saturation-aware outcomes (`intake-886`, `intake-4742`..`4744`, `intake-4769`, `intake-4786`..`4788`, `intake-4810`..`4812`, `intake-4823`..`4827`) — done when: offline replay tests confirm 1-SE gate blocks noisy promotions and GEPA engine adapter passes typed contract + preflight tests.",
          "acceptance": "RAS composite 1-SE selector + GEPA Task/Engine/Result + best_of_n control + preflight verified by deterministic AutoPilot replay and unit tests."
        }
      ]
    },
    "RI-261226-13": {
      "required_outcome": "Sandboxed Linux CUA + T3/UFH harness adapter passing AT-SPI2 snapshot-versioned action verification, approval-boundary, reconnect, and anti-CAPTCHA refusal tests.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox UFH-LINUX-CUA-SANDBOX-HARNESS-1 in handoffs/active/harness-program.md with predeclared stop/promotion rule and verified consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "UFH-LINUX-CUA-SANDBOX-HARNESS-1",
          "task_text": "- [ ] **UFH-LINUX-CUA-SANDBOX-HARNESS-1** [non-inference] Build unified Linux CUA & T3/UFH harness adapter combining accessibility-first AT-SPI2 handles (`computer-use-linux`, excluding `run_shell`/`js` & unencrypted HTTP) inside private Wayland/D-Bus/overlay sandboxes (`agent-workspace-linux`), screen-generation-scoped approvals (`TerpPilot`/`t3code_evidence_boundary.py`), stop-on-first-failure streamed action plans (`ZeroDive`), `dsh-Go`/`ds-harness-remote` reconnect/seat-approval envelopes, compact `FlashCUA` RIL timing, progressive sandboxed widgets (`DeepSeek Intelligent UI`), and local provenance scraping (`magic-scraper` with 2captcha permanently disabled & fail-closed CAPTCHA refusal) (`intake-4745`..`4747`, `4749`, `4771`, `4794`, `4795`, `4818`, `4819`, `4821`, `4822`, `4834`) — done when: isolated sandbox integration tests verify AT-SPI2 action verification, stale screen-generation rejection, reconnect replay, and fail-closed CAPTCHA/shell-tool refusal.",
          "acceptance": "Sandboxed Linux CUA + T3/UFH harness adapter passing AT-SPI2 snapshot-versioned action verification, approval-boundary, reconnect, and anti-CAPTCHA refusal tests."
        }
      ]
    },
    "RI-261226-14": {
      "required_outcome": "Held-out KnowLine calibration report (<1 G4-h) beating folded-T=1.50 ECE 0.1050 with forward-only serving <=31.5 ms p50 (or clean stop receipt).",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox COLAB-KNOWLINE-LAPLACE-EKFAC-1 in handoffs/active/colab-training-program.md with predeclared stop/promotion rule and verified consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-KNOWLINE-LAPLACE-EKFAC-1",
          "task_text": "- [ ] **COLAB-KNOWLINE-LAPLACE-EKFAC-1** [non-inference] Run <1 G4-h Colab calibration & EK-FAC mislabel-pruning pilot on `:8198` `KnowLine-4B-Gen5.5` `r=8` LoRA using `bayesian_lora` low-rank K-FAC Laplace (`calculate_kronecker_factors` + `model_evidence` + `jacobian_mean/variance`, excluding diagonal Fisher) + 256-example EK-FAC influence scan, head-to-head against incumbent folded `T=1.50` (`ECE 0.1050` in `decision_backend_pin.py:61`), and distill a forward-only per-query variance/temperature head (or last-layer probit) for `:8198` (`intake-4759`..`4761`, `4783`, `4784`) — done when: held-out route-family ECE beats 0.1050 without accuracy loss AND forward-only `:8198` serving stays <=31.5 ms p50 (or stops cleanly under <1 G4-h cap).",
          "acceptance": "Held-out KnowLine calibration report (<1 G4-h) beating folded-T=1.50 ECE 0.1050 with forward-only serving <=31.5 ms p50 (or clean stop receipt)."
        }
      ]
    },
    "RI-261226-15": {
      "required_outcome": "<=6 G4-h Pilot A encoder & energy-ranker receipt on contamination-filtered holdout clearing +3 pp paired bootstrap over baseline (or clean stop).",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox COLAB-JEPA-PILOT-A-SWM-ENCODER-1 in handoffs/active/colab-training-program.md with predeclared stop/promotion rule and verified consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-JEPA-PILOT-A-SWM-ENCODER-1",
          "task_text": "- [ ] **COLAB-JEPA-PILOT-A-SWM-ENCODER-1** [non-inference] Run ~2-6 G4-h Colab JEPA Pilot A training a ~100M `LeJEPA/SIGReg` + `SALT` frozen-teacher + `Language-Reasoning JEPA` one-step energy ranker for `MEM-SWM-LITE` and advisory escalation (`src/graph/decision_gates.py::_should_escalate`), enforced with 13-token <2% overlap filter, paired bootstrap (~3 pp noise floor), and rank/collapse diagnostics (`intake-4753`..`4758`, `4785`, `4805`, `4806`) — done when: held-out skill/state retrieval or escalation AUC clears +3 pp paired bootstrap over frozen-embedding baseline without representation collapse (or stops at <=6 G4-h).",
          "acceptance": "<=6 G4-h Pilot A encoder & energy-ranker receipt on contamination-filtered holdout clearing +3 pp paired bootstrap over baseline (or clean stop)."
        }
      ]
    },
    "RI-261226-16": {
      "required_outcome": "<=8 G4-h 3-arm Pilot B receipt proving auxiliary LLM-JEPA beats both untouched and matched non-JEPA SFT beyond bootstrap noise (or clean stop).",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox COLAB-JEPA-PILOT-B-AUX-SFT-1 in handoffs/active/colab-training-program.md with predeclared stop/promotion rule and verified consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-JEPA-PILOT-B-AUX-SFT-1",
          "task_text": "- [ ] **COLAB-JEPA-PILOT-B-AUX-SFT-1** [non-inference] Run +2-8 G4-h Colab JEPA Pilot B adding auxiliary cosine `LLM-JEPA` loss (`galilai-group/llm-jepa`, `DLLM-JEPA` asymmetric-view diagnostics) to 1-4B Colab SFT with mandatory `Fish-135M` three-arm controls (untouched base vs continued SFT without JEPA vs continued SFT + JEPA) and joint rank/LM-loss guardrails (`intake-4753`, `4754`, `4756`, `4758`, `4785`, `4805`, `4806`) — done when: JEPA SFT arm beats BOTH untouched base and matched non-JEPA SFT on held-out code/QA tasks beyond the 3 pp bootstrap floor without general-LM degradation (or stops at <=8 G4-h).",
          "acceptance": "<=8 G4-h 3-arm Pilot B receipt proving auxiliary LLM-JEPA beats both untouched and matched non-JEPA SFT beyond bootstrap noise (or clean stop)."
        }
      ]
    },
    "RI-261226-17": {
      "required_outcome": "<=10 G4-h loop-adapter checkpoint + VQ collapse audit + MI210 wall-time & GPU-LOOP-3 (>=97% acc at <=0.6x compute) verification.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox COLAB-LOOP-ADAPTER-INCUMBENT-1 in handoffs/active/colab-training-program.md with predeclared stop/promotion rule and verified consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-LOOP-ADAPTER-INCUMBENT-1",
          "task_text": "- [ ] **COLAB-LOOP-ADAPTER-INCUMBENT-1** [non-inference] Run ~4-10 G4-h Colab loop-adapter-on-frozen-incumbent pilot (`~250-300 MB` adapter; <=1.7B smoke then `Q38FN`/`Qwen4-35B-A3B`) combining `BO(h,e)=RMSNorm(h)+alpha*e`, late `2->4` depth growth (70-80% tokens, 40-step LR re-warm), GDL/DDL scalar delta write, lookahead depth supervision (`rho=0.99`), optional `<copy>`/`LayerRoPE` arm, and `Q-Latent` VQ continuity collapse probe (`intake-4723`, `4724`, `4728`, `4734`..`4736`, `4768`, `4775`, `4777`, `4780`, `4807`, `4808`, `4820`, `4835`) — done when: adapter avoids VQ collapse, passes `R/2R/4R` answer invariance, and clears local MI210 wall-time + `GPU-LOOP-3` gate (>=97% acc at <=0.6x compute) + RAS 1-SE (or stops cleanly at <=10 G4-h).",
          "acceptance": "<=10 G4-h loop-adapter checkpoint + VQ collapse audit + MI210 wall-time & GPU-LOOP-3 (>=97% acc at <=0.6x compute) verification."
        }
      ]
    },
    "RI-261226-18": {
      "required_outcome": "Exact-gradient THD/KK/GRPO packing + NPO dPPL*/top-128+tail receipts + <0.5 G4-h A100 SubCuber FP16 prefill screen receipt.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox COLAB-RL-PACKING-AND-NPO-METRICS-1 in handoffs/active/colab-training-program.md with predeclared stop/promotion rule and verified consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-RL-PACKING-AND-NPO-METRICS-1",
          "task_text": "- [ ] **COLAB-RL-PACKING-AND-NPO-METRICS-1** [non-inference] Land 0-extra-G4-h Colab data-plane & metric upgrades in `scripts/colab_prep/colab_dm_transition_lora.py` and `distill_dwc_cdopd_trainer.py`: flat/THD `cu_seqlens` sequence packing + Karmarkar-Karp dynamic batching + prefix-shared GRPO tree packing + explicit accumulation denominator (skipping multi-node Ray/RDMA), add `NPO` temperature-calibrated forgetting metrics (`dPPL`, `dPPL*`, sharpening gap) + top-128+tail FP64 logprob logging + `verify_tables.py` receipt verifier, and run a bounded <0.5 G4-h Colab A100 `microsoft/subcuber` FP16 prefill GEMM screen (`level=1`, `M,N,K>=2048`) (`intake-4708`, `4709`, `4751`, `4752`, `4762`, `4772`) — done when: packing unit tests prove exact gradient/mask parity with >=1.5x throughput gain, forgetting/logprob receipts attach to Colab jobs, and A100 SubCuber screen records real FP16 speedup vs cuBLAS (>=5% triggers gfx90a HIP follow-up).",
          "acceptance": "Exact-gradient THD/KK/GRPO packing + NPO dPPL*/top-128+tail receipts + <0.5 G4-h A100 SubCuber FP16 prefill screen receipt."
        }
      ]
    },
    "RI-261226-19": {
      "required_outcome": "Monitor MFlashKV Qwen4-35B-A3B L-3 prefetch, per-layer adaptive cache bonus, and 65 MiB Apache-2.0 indexer-Q delta for host DDR5 KV tier (declining raw NVMe partition overwrite and NVFP4 base).",
      "review_status": "closed-with-basis",
      "review_basis": "Monitor M1 owned by handoffs/active/kv-cache-program.md; trigger: long-context Qwen4 DDR5-host-KV miss latency becomes serving bottleneck.",
      "task_refs": []
    },
    "RI-261226-20": {
      "required_outcome": "Monitor Ling-3.3-flash (MIT 560B/25B 1M MoE) and Ling-3.3-flash-dspark as large CPU-offload comparator on EPYC 1.13 TB DDR5 once llama.cpp v3 converter and KDA/CSA support lands.",
      "review_status": "closed-with-basis",
      "review_basis": "Monitor M2 owned by handoffs/active/model-evaluation-queue.md; trigger: upstream llama.cpp merges Ling-3.3 KDA/CSA GGUF architecture support.",
      "task_refs": []
    },
    "RI-261226-21": {
      "required_outcome": "Monitor NPO ratio-free PMD RL objective (4-10 G4-h, 6 B/trained param LoRA overhead), optional L2WM visual action-geometry study (1-2 G4-h), and modded-nanogpt/LayerRoPE drafter recipes pending HARNESS-ADAPTER-LOCAL-PILOT-1 block lift or explicit operator RL clearance.",
      "review_status": "closed-with-basis",
      "review_basis": "Monitor M3 owned by handoffs/active/colab-training-program.md; immediate zero-RL metrics landed in P12, RL arm stays gated until HARNESS-ADAPTER-LOCAL-PILOT-1 block lifts.",
      "task_refs": []
    },
    "RI-261226-22": {
      "required_outcome": "Keep Merc (ayaangazali/merc, TECHNICAL_REPORT.md, [INLINE-3]) on strict unverified watchlist under External Content Quarantine with zero Merc handoff work (token-id MD5 check extracted clean-room into P4).",
      "review_status": "closed-with-basis",
      "review_basis": "Monitor M4 owned by handoffs/active/kv-cache-program.md; TECHNICAL_REPORT.md (intake-4804) proved 8 KB/4-tok-block SSD paging rather than O(1) KV and independent 4M recall was 0/24.",
      "task_refs": []
    },
    "RI-261226-23": {
      "required_outcome": "Monitor Microsoft Olive/olive-recipes for ONNX/MIGraphX/Zen 5 auxiliary passes, FITQ 2.0 commit 147b7d2 delta, local HiGHS/SCIP/OR-Tools/Ipopt MCP solver alternative to Orion, and RecurSearch canonical paper/code release.",
      "review_status": "closed-with-basis",
      "review_basis": "Monitor M5 owned by handoffs/active/quantization-and-low-bit.md; triggers: ONNX auxiliary model bottleneck, FITQ 2.0 ROCm wave64 release, OR solver demand, or RecurSearch paper release.",
      "task_refs": []
    },
    "RI-261226-24": {
      "required_outcome": "Monitor clean-room serving invariants (demand-backed verifier KV for INF-50/DF2, coalesced slot batching, HTTP per-slot admission backpressure) without reusing any MITNC-1.0 llm.asm code or artifacts.",
      "review_status": "closed-with-basis",
      "review_basis": "Monitor M6 owned by handoffs/active/speculative-decoding.md; clean-room invariants only if multi-slot DF2 verifier KV or backpressure emerges as a measured bottleneck.",
      "task_refs": []
    },
    "RI-261226-25": {
      "required_outcome": "Retain Weight-Space Programming line-removal locality & hash-folding notes, Graph-Looped Transformer scaled AttnRes & hash-locked 30M recipe notes, and Orb/Scribe architectural boundaries as knowledge-only design references.",
      "review_status": "closed-with-basis",
      "review_basis": "Knowledge-only closure K1 owned by handoffs/active/memory-program.md; informs compiled-knowledge locality evals and future Colab pretraining recipes without standalone tasks.",
      "task_refs": []
    },
    "RI-261226-26": {
      "required_outcome": "Retain Skypro (tu95/Skypro) strictly as a defensive threat-model reference on protected-window capture and virtual-input attribution limits; prohibit any runtime adoption.",
      "review_status": "closed-with-basis",
      "review_basis": "Knowledge-only threat-model closure K2 owned by handoffs/active/harness-program.md; runtime installation/adoption explicitly declined.",
      "task_refs": []
    },
    "RI-261226-27": {
      "required_outcome": "Decline any reuse of alesha-pro/llm.asm source, SASS, scripts, prose, or derived weights due to MITNC-1.0 license firewall.",
      "review_status": "closed-with-basis",
      "review_basis": "Explicit license-firewall decline; clean-room invariants separated into M6.",
      "task_refs": []
    },
    "RI-261226-28": {
      "required_outcome": "Decline Skypro concealment/driver runtime adoption, magic-scraper 2captcha/CAPTCHA-solving integration, and hosted Orion endpoint (TLS self-signed refusal + hosted data privacy boundary).",
      "review_status": "closed-with-basis",
      "review_basis": "Explicit policy/security decline backed by hard TLS refusal (intake-4750), anti-CAPTCHA policy (intake-4749), and threat-model-only steering (intake-4748).",
      "task_refs": []
    },
    "RI-261226-29": {
      "required_outcome": "Decline post-hoc Ouro-style frozen-trajectory exit gates, GPU raw-NVMe destructive partition overwrite, diagonal-Fisher Laplace, and SubCubic-LLM on batch-1 quantized decode.",
      "review_status": "closed-with-basis",
      "review_basis": "Explicit technical/empirical declines — zero build-cost-only excuses; every superior alternative is adopted in P5, P9, P12, and M1.",
      "task_refs": []
    }
  },
  "proposed_tasks": [
    {
      "owner": "handoffs/active/autokernel-akx-program.md",
      "task_text": "- [ ] **AK-KDA-ISOLATED-JUDGE-1** [non-inference] Implement KDA-style isolated pass/fail judge with hidden holdout shapes, secret-seeded inputs, Stage-4 perturbed-input HIP-graph replay (anti-output-caching), type-matched per-output tolerances, 5-10s MI210 thermal settle, and compact gfx90a/znver5 hardware-note skills (`intake-4712`, `intake-4772`, `intake-4773`, `intake-4796`..`4798`) — done when: isolated judge rejects planted cached-output/hardcoded-shape canaries on 100% of synthetic negatives and passes clean baseline kernels across MI210/Zen 5."
    },
    {
      "owner": "handoffs/active/autokernel-akx-program.md",
      "task_text": "- [ ] **AK-AGENTV-FORUM-LINEAGE-1** [non-inference] Add run-scoped shared investigation forum, demand-sensitive GPU-credit accounting (charging verification runs), and Git-ancestry verified-record rewards to standalone AutoKernel campaigns (`intake-4710`, `intake-4765`) — done when: unit/replay tests verify credit conservation, verification debiting, and monotonic lineage reward attribution."
    },
    {
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "task_text": "- [ ] **V141-FLYDSL-GFX90A-A16W16-PROBE-1** [inference] Probe `ROCm/FlyDSL` `convert-gpu-to-rocdl{chipset=gfx90a}` + wave64 FP16/BF16 MFMA lowering with `ColfaxResearch/layout-categories` layout oracle on MI210 dense prefill GEMM (`intake-2703`, `intake-4711`, `intake-4792`) — done when: either a bit/tolerance-verified gfx90a GEMM beats stock rocBLAS/HIP by >=2% on M,N,K>=2048 or stops under the <2% futility rule with compiler-gap receipt."
    },
    {
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "task_text": "- [ ] **V141-HIP-VARSHAPE-VRAM-LEAK-AUDIT-1** [inference] Audit `llama.cpp` HIP backend for per-shape/per-ubatch buffer and HIP-graph cache retention across variable prompt/decode lengths (per `vLLM-Ascend PR #27801` pattern) and add long-run variable-shape MI210 VRAM growth regression test (`intake-4717`) — done when: 200-request variable-shape replay holds MI210 RSS/VRAM slope <=0 MiB drift after warmup with zero per-shape leaks."
    },
    {
      "owner": "handoffs/active/cpu-decode-roofline-program.md",
      "task_text": "- [ ] **CPU-LEANNATIVE-NARROW-ACC-SCREEN-1** [inference] Screen range-certified delayed integer widening (`vpmaddwd` packing bounds on `Q4_K`/`IQ4`/`Q8_0` x `Q8_K`) on Zen 5 AVX-512 with SMT overflow/equivalence checks, rotating benchmark order, and packed int16 VALU vs int8 MFMA MI210 design note (`intake-4713`..`4715`, `intake-4799`..`4801`) — done when: bit/KLD-exact candidate achieves >=2% Zen 5 dot-kernel speedup over incumbent or cleanly stops at <2%."
    },
    {
      "owner": "handoffs/active/amd-upstream-contribution.md",
      "task_text": "- [ ] **INF88-ZNVER5-AMDCLANG-1DAY-AUDIT-1** [non-inference] Run bounded 1-day compiler codegen audit across GCC/Clang/AOCC `-march=znver5` (gather, reduction reassoc, 256-bit/masked stores) and ROCm 6.2 vs newer AMD clang `gfx90a` VGPR/AGPR/`launch_bounds`, filing minimized confirmed reproducers to INF-88 (`intake-4716`) — done when: time-boxed 1-day disassembly/microbench report lists confirmed >=2% codegen regressions as minimized INF-88 reproducers or closes cleanly below 2%."
    },
    {
      "owner": "handoffs/active/kv-cache-program.md",
      "task_text": "- [ ] **KV-STRIDEKV-S2-QSA-DS41F-1** [inference] Prototype `StrideKV` batch-shared periodic selection reuse (`W_t = Retrieve(q_t) if t mod s == 0 else W_{t-1}`, `s=2`, recent set always appended) with CPU-executable stride schedule unit tests and stock-vs-modified token-id MD5 exactness harness on Qwen4-35B-A3B QSA (MI210) and DS41F lightning indexer (CPU) (`intake-4721`, `intake-4774`, `intake-4804`) — done when: B=1 and B=4..16 long-context screen reports speedup and KLD/recall delta against stock baseline under predeclared >=5% speedup / zero-KLD-regression gate."
    },
    {
      "owner": "handoffs/active/model-evaluation-queue.md",
      "task_text": "- [ ] **GPU-LOOP-REVIVAL-CONTROLLER-SCREEN-1** [inference] Revive looped-transformer evaluation harness on MI210/CPU: evaluate training-free confidence (entropy/top-1/margin) + consecutive-loop agreement (`p>=0.9`) controllers, `Altum` zero-training weight edit (`MLP gain x1.1` + `W_U x0.8` hesitation suppression), CDB latency roofline `t(B)=delta+(gamma+alpha*L)*B`, KL effective-depth logit-lens, and `LoopedWSP` float64 + `R/2R/4R` invariance fixtures (`intake-4724`..`4730`, `4775`, `4781`, `4782`, `4809`, `4820`) — done when: controller report settles GPU-LOOP-3 gate (>=97% max-depth acc at <=0.6x compute + RAS 1-SE) on frozen held-out math/code suites."
    },
    {
      "owner": "handoffs/active/stack-lifecycle-program.md",
      "task_text": "- [ ] **SEC-MODEL-4LAYER-L1L2-ADMISSION-1** [non-inference] Implement Layers 1-2 of the 4-layer open-weight backdoor defense across `epyc-root`, `epyc-orchestrator`, and `graphene-root`: trusted lineage + SHA-256 artifact pins, GGUF static metadata/Jinja template scanner + hard `--chat-template-file` launch override, LoRA weight-delta fingerprint, and Kerkoporta tool-result behavioral canary screen (`intake-4737`, `intake-4738`, `intake-4740`) — done when: CI/admission gate blocks planted 4-line GGUF Jinja backdoor and unpinned SHA artifacts, and behavioral canary harness runs cleanly against served base vs candidate checkpoints."
    },
    {
      "owner": "handoffs/active/harness-program.md",
      "task_text": "- [ ] **SEC-MODEL-4LAYER-L3L4-MONTY-1** [non-inference] Implement Layers 3-4 runtime containment in `epyc-orchestrator`: harden `src/security/tool_output_envelope.py:preexec_gate` (interpreter destructive calls, shell-rc persistence, cmd-sub GET exfil, reverse shells), add logging-only `reasoning_content` co-emitted tool-call monitor, enforce default-deny egress + `.env` exclusion + read-only shell rc, and audit/promote `monty_repl` from default `False` (`src/features.py:302,1119`) to default-ON with fail-closed fallback confinement (`intake-4739`, `intake-4740`) — done when: adversarial preexec/exfil/REPL-escape unit tests pass 100% and `monty_repl` default-ON passes full REPL regression suite."
    },
    {
      "owner": "handoffs/active/eval-tower-program.md",
      "task_text": "- [ ] **EV-GOODHART-PR-TAU-PPI-1** [non-inference] Add anti-Goodhart verifier diagnostics to EvalTower: stratified Oracle-adjudicated `P/R/tau` + per-candidate `R_i/P_i` audit, Goodhart-mirage proxy-vs-Oracle halt monitor, per-item weighted rubric scoring (replacing unweighted All-Pass / AND-stacked dual judges), 5-20% Oracle PPI++ leaderboard debiasing, and offline comparison of `Keel` `zlib <15%` repetition detector against `_detect_streaming_repetition` (`intake-4741`, `intake-4776`) — done when: unit/replay suite verifies `R_i/P_i` distortion detection, PPI++ CI calibration, and repetition-loop F1 on frozen traces."
    },
    {
      "owner": "handoffs/active/autopilot-program.md",
      "task_text": "- [ ] **AP-RAS-1SE-AND-GEPA-OMNI-1** [non-inference] Upgrade `scripts/autopilot/lexicographic_selection.py` (`compare_lexicographic`) with RAS composite 1-SE keep rule + capped min-over-gates `S_c=min{c,D,L}` + shuffled-target memorization guard + preflight checklist, and refactor `scripts/autopilot/species/gepa_optimizer.py` to the GEPA `omni` `Task/Engine/Result` protocol with independent `best_of_n` control, atomic eval reservations, and saturation-aware outcomes (`intake-886`, `intake-4742`..`4744`, `intake-4769`, `intake-4786`..`4788`, `intake-4810`..`4812`, `intake-4823`..`4827`) — done when: offline replay tests confirm 1-SE gate blocks noisy promotions and GEPA engine adapter passes typed contract + preflight tests."
    },
    {
      "owner": "handoffs/active/harness-program.md",
      "task_text": "- [ ] **UFH-LINUX-CUA-SANDBOX-HARNESS-1** [non-inference] Build unified Linux CUA & T3/UFH harness adapter combining accessibility-first AT-SPI2 handles (`computer-use-linux`, excluding `run_shell`/`js` & unencrypted HTTP) inside private Wayland/D-Bus/overlay sandboxes (`agent-workspace-linux`), screen-generation-scoped approvals (`TerpPilot`/`t3code_evidence_boundary.py`), stop-on-first-failure streamed action plans (`ZeroDive`), `dsh-Go`/`ds-harness-remote` reconnect/seat-approval envelopes, compact `FlashCUA` RIL timing, progressive sandboxed widgets (`DeepSeek Intelligent UI`), and local provenance scraping (`magic-scraper` with 2captcha permanently disabled & fail-closed CAPTCHA refusal) (`intake-4745`..`4747`, `4749`, `4771`, `4794`, `4795`, `4818`, `4819`, `4821`, `4822`, `4834`) — done when: isolated sandbox integration tests verify AT-SPI2 action verification, stale screen-generation rejection, reconnect replay, and fail-closed CAPTCHA/shell-tool refusal."
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-KNOWLINE-LAPLACE-EKFAC-1** [non-inference] Run <1 G4-h Colab calibration & EK-FAC mislabel-pruning pilot on `:8198` `KnowLine-4B-Gen5.5` `r=8` LoRA using `bayesian_lora` low-rank K-FAC Laplace (`calculate_kronecker_factors` + `model_evidence` + `jacobian_mean/variance`, excluding diagonal Fisher) + 256-example EK-FAC influence scan, head-to-head against incumbent folded `T=1.50` (`ECE 0.1050` in `decision_backend_pin.py:61`), and distill a forward-only per-query variance/temperature head (or last-layer probit) for `:8198` (`intake-4759`..`4761`, `4783`, `4784`) — done when: held-out route-family ECE beats 0.1050 without accuracy loss AND forward-only `:8198` serving stays <=31.5 ms p50 (or stops cleanly under <1 G4-h cap)."
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-JEPA-PILOT-A-SWM-ENCODER-1** [non-inference] Run ~2-6 G4-h Colab JEPA Pilot A training a ~100M `LeJEPA/SIGReg` + `SALT` frozen-teacher + `Language-Reasoning JEPA` one-step energy ranker for `MEM-SWM-LITE` and advisory escalation (`src/graph/decision_gates.py::_should_escalate`), enforced with 13-token <2% overlap filter, paired bootstrap (~3 pp noise floor), and rank/collapse diagnostics (`intake-4753`..`4758`, `4785`, `4805`, `4806`) — done when: held-out skill/state retrieval or escalation AUC clears +3 pp paired bootstrap over frozen-embedding baseline without representation collapse (or stops at <=6 G4-h)."
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-JEPA-PILOT-B-AUX-SFT-1** [non-inference] Run +2-8 G4-h Colab JEPA Pilot B adding auxiliary cosine `LLM-JEPA` loss (`galilai-group/llm-jepa`, `DLLM-JEPA` asymmetric-view diagnostics) to 1-4B Colab SFT with mandatory `Fish-135M` three-arm controls (untouched base vs continued SFT without JEPA vs continued SFT + JEPA) and joint rank/LM-loss guardrails (`intake-4753`, `4754`, `4756`, `4758`, `4785`, `4805`, `4806`) — done when: JEPA SFT arm beats BOTH untouched base and matched non-JEPA SFT on held-out code/QA tasks beyond the 3 pp bootstrap floor without general-LM degradation (or stops at <=8 G4-h)."
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-LOOP-ADAPTER-INCUMBENT-1** [non-inference] Run ~4-10 G4-h Colab loop-adapter-on-frozen-incumbent pilot (`~250-300 MB` adapter; <=1.7B smoke then `Q38FN`/`Qwen4-35B-A3B`) combining `BO(h,e)=RMSNorm(h)+alpha*e`, late `2->4` depth growth (70-80% tokens, 40-step LR re-warm), GDL/DDL scalar delta write, lookahead depth supervision (`rho=0.99`), optional `<copy>`/`LayerRoPE` arm, and `Q-Latent` VQ continuity collapse probe (`intake-4723`, `4724`, `4728`, `4734`..`4736`, `4768`, `4775`, `4777`, `4780`, `4807`, `4808`, `4820`, `4835`) — done when: adapter avoids VQ collapse, passes `R/2R/4R` answer invariance, and clears local MI210 wall-time + `GPU-LOOP-3` gate (>=97% acc at <=0.6x compute) + RAS 1-SE (or stops cleanly at <=10 G4-h)."
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-RL-PACKING-AND-NPO-METRICS-1** [non-inference] Land 0-extra-G4-h Colab data-plane & metric upgrades in `scripts/colab_prep/colab_dm_transition_lora.py` and `distill_dwc_cdopd_trainer.py`: flat/THD `cu_seqlens` sequence packing + Karmarkar-Karp dynamic batching + prefix-shared GRPO tree packing + explicit accumulation denominator (skipping multi-node Ray/RDMA), add `NPO` temperature-calibrated forgetting metrics (`dPPL`, `dPPL*`, sharpening gap) + top-128+tail FP64 logprob logging + `verify_tables.py` receipt verifier, and run a bounded <0.5 G4-h Colab A100 `microsoft/subcuber` FP16 prefill GEMM screen (`level=1`, `M,N,K>=2048`) (`intake-4708`, `4709`, `4751`, `4752`, `4762`, `4772`) — done when: packing unit tests prove exact gradient/mask parity with >=1.5x throughput gain, forgetting/logprob receipts attach to Colab jobs, and A100 SubCuber screen records real FP16 speedup vs cuBLAS (>=5% triggers gfx90a HIP follow-up)."
    }
  ]
}
```
