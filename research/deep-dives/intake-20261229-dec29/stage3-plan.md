# Stage 3 Research-Intake Plan — 2026-12-29 (`intake-20261229-dec29`)

> [!IMPORTANT]
> **Stage-3 Approval Gate (0 Stage-4 Writes):** No `research/intake_index/` shards, handoffs, briefs, or commits have been written yet. Approving this plan authorizes Stage 4 filing of all **`90` deeply dived entries** (`intake-4961`..`5041`, `5043`..`5051` across Waves `k=0..2`) + **`13` exact KB re-encounters** (`K1`, zero duplicate IDs) and **`23` surgical, non-overlapping tasks** across **`15` immediate work packets (`P1`–`P15`)** plus `M1`–`M6`, `K1`–`K2`, and `D1`–`D5`.

## Executive Summary & Audit Receipts

| Metric | Value |
|---|---|
| **Run ID / Canonical Snapshots** | `intake-20261229-dec29` · `epyc-root@3f63ca3a5` · `epyc-orchestrator@ecc70ee5e` · `epyc-inference-research@520484fcb` |
| **Corpus Scope (3 Sweeps -> Saturation)** | **`90` fresh deep-dived entries** (`intake-4961`..`5041`, `5043`..`5051`) + **`13` exact KB re-encounters** (`K1`, zero duplicate entries): **Wave `k=0`** (`58` fresh sources across `20` workers, `100%` first-pass `PASS`) + **Wave `k=1`** (`29` high-ROI companions across `10` workers, `100%` first-pass `PASS`) + **Wave `k=2`** (`3` saturation docs/PRs across `2` workers, `100%` `PASS` -> `0` Wave-3 expands). |
| **Stage-2 Quality Gate (`stage2-quality/v1`)** | **`PASS` (`exit 0`)** — **`0` findings**, `0` capability drift, **`0` waivers**. `report_sha256`: `3eaf91369673ec3fb810812c3f272795d6bbc969e7ccdb381b6d71935d667777` · file SHA-256: `0ae2660d31912e35426abdddcc8c29690a6a1bd3f6a7b1154bd0e8908b0e4077` |
| **SC76 Second-Reader Entailment Audit** | **`PASS` (`exit 0`, Codex `gpt-6.2-sol medium`, `16` shards — 100% `MITNC-1.0` compliant!)** — **`690 / 690` anchored claim groups**: `564` entailed, `126` partial_ok, **`0` not_entailed**, `0` missing, `0` duplicates. `sc76_audit_sha256`: `cda23b4d51771d50ce622bfe82dd2950948381a53e4f471709e99ce504bdfaf8` · `inputs_sha256`: `dd37f1afc8a02c75af243c0dca4e09ded3745613b01ea072906c287190ab8abe` |
| **Subagent Dispatch Count by Model** | **Initial Stage-2/2b dives (`32` workers, `32/32` first-pass `PASS`):** `9` Claude `opus` (`high`, `--max-turns 70`, strictly clean MIT/Apache-2.0/BSD-3/arXiv only) · `23` Codex `gpt-6.1-sol` (`high`/`medium`, covering 100% of `MITNC-1.0`, `AGPL-3.0`, MOBIUS, Shelf, Tundra, Playbook, Basalt, HAPC/SLA-UCB/ProvGauge, OCC, TorchSpec, TILDA). **SC76 sanctioned polish passes (`3` rounds, `83 -> 5 -> 2 -> 0`):** `7` Claude `opus` (`high`) · `17` Codex `gpt-6.1-sol` (`high`/`medium`). **SC76 second-reader shards:** `16` Codex `gpt-6.2-sol` (`medium`) shards (zero Claude contact with any `MITNC-1.0` source!). **Main thread (`Gemini`):** coordination, license pre-scan, live-code grounding, Stage-3 synthesis. |
| **License Firewalls (`D1`)** | **`MITNC-1.0` (100% Codex-isolated, ZERO Claude exposure, ZERO code reuse):** `alesha-pro/llm.asm` (`4973`/`4974`/`5035`) AND **`inclusionAI/cyber-jev-bench` (`5005`, caught by Stage-1 license pre-scan!)**. **`AGPL-3.0` (ZERO code import):** `Aero-by-AI/live-weights` (`5007`, also caught by pre-scan). Verified clean: `Tundra` (MIT), `inference-optimization-playbook` (MIT), `shelf` (MIT), `llama.blood` (MIT), `cuda-xray` (MIT), `basalt` (MIT), `sleek` (BSD-3), `Polyphase` (MIT), `OneCompression` (MIT), `benchmark_reliability` (MIT), `The-Trinity` (MIT), `MOBIUS`/`OCC`/`2DSD`/`TALA`/`ProvGauge`/`SkillSpector`/`msgboard`/`Qwen4-dsh` (Apache-2.0). |
| **Compute & Colab Budget Split (`23` Tasks)** | **`13` Pure-CPU `[non-inference]`** (`0.00 CU` Colab, zero GPU / zero `48-95` — immediately fanout-eligible across `S3`/`S2`/`S1` offline!) · **`7` Local MI210 / Cool-48T `[inference]`** (`0.00 CU` Colab, queued cleanly around GPU/48T windows, sealed `v14.2.1` untouched!) · **`3` Dec-8-Approved Colab `S4` `[inference]` Pilots (`<=9.5 G4-h` / `<=118 CU` total):** `COLAB-MOBIUS-FLASH-DMLORA-V5-1` (`P1`, `<=1.5 G4-h` / `<=18 CU`, reusing existing `/mnt/raid0/llm/artifacts/dm_lora_v5_train/`) + `COLAB-TORCHSPEC-V2-DF2-REPLAY-PILOT-1` (`P15`, `<=3 G4-h` / `<=38 CU`) + `COLAB-TILDA-4B-SELF-DISTILL-PILOT-1` (`P15`, `<=5 G4-h` / `<=62 CU`). All other Colab candidates (`DSpine2-lite`, `H-Spec-lite`, `RSI-Galaxy SFT`, `s3`, `Skill2Env`, `27B PHOTON`, own-harness RL) remain strictly **held at `0.00 CU` in `M1`**. |
| **Compression Ratio** | `167` raw worker actionables -> **`15` Immediate Work Packets (`P1`–`P15`, `23` paste-ready tasks)** + **`6` Durable Monitors (`M1`–`M6`)** + **`2` Knowledge-Only (`K1`–`K2`)** + **`5` Explicit Declines (`D1`–`D5`)**. |

### Top Grounded Findings from 3 Stage-2 Sweeps & Live `origin/main` Inspection
1. **MOBIUS-1 Flash (`P1`, Daniele #1 priority + custom DM-LoRA v5 + BOTH live decision models `:8197` & `:8198`):** Live GPU[0] currently runs TWO looped Qwen3.5 decision servers totaling **`15.33 GiB` VRAM** (`launch_manifest.yaml`): **`:8197` `elephant-1-decision.Q8_0`** (`10.27 GiB`, `32.7 ms` warm, domain/`K<=4`/multi-step chain decider: `TD-16 95.8%`, `TD-17 100.0%`, `TD-19 known 81.85%`) AND **`:8198` `KnowLine-4B-Gen5.5` + `DM-LoRA v5`** (`5.06 GiB`, `30.8 ms` warm, priority/transition gates + abstention: `T4-60 82.74%`, `hardneg_val 80/80`, `PWU Abstain F1 0.8758`). `MOBIUS-1 Flash` (`15.7 GiB` BF16 / **`6.4 GiB` INT4**) is explicitly built for zero-interference frozen-core LoRA adapters (`#10366`). `P1` trains a custom `DM-LoRA` adapter (`COLAB-MOBIUS-FLASH-DMLORA-V5-1`, `<=1.5 G4-h` / `<=18 CU`) on our existing leak-free `/mnt/raid0/llm/artifacts/dm_lora_v5_train/` bundle and runs a **4-arm paired benchmark** (`:8197` `elephant-1` vs `:8198` `KnowLine-4B DM-LoRA v5` vs zero-shot `MOBIUS-1 Flash` vs adapted `MOBIUS-1 Flash`) across `TD-16`/`TD-17`/`TD-19`/`T4-60`/`TD-DM-SINGLE-FACT` — testing single-role replacement, **2-to-1 consolidation reclaiming `~8.9 GiB` VRAM in INT4**, AND **cross-model actor-critic pairing**!
2. **Live `v14.2.1@afb3717a1` ALREADY closed `KVC-GATESIGHT-HIPGRAPH-SAFE-CAPTURE-1` in the past hour (`epyc-root@3f63ca3a5`, `eo@ecc70ee5e`, `EIR@520484fcb`: `106.91 t/s` GS-ON, `512/512` parity, `60/60 @ keep=0.5`, `:8083` GateSight re-enabled default-ON):** Accordingly, `P2` drops the redundant `cb_eval` runtime task (moving runtime wiring onto `v14.2.1`'s already-landed prefill capture into trigger-gated `M2`) and focuses strictly on the two remaining open KV-compaction frontiers — **Qwen4-35B-A3B (`:8070`) at `keep=0.5`** (where `KVC-GATESIGHT-QWEN4-ESTIMATOR-1` was dropped at `44/60`) and **`Qwen3.8-27B` at `keep=0.3`** — via training-free 5-probe HAPC (`4993`/`5022`) + HLA exact recent window `W=128` (`5048`).
3. **Wave 1 caught a critical companion requirement on `llama.cpp` prompt-cache saving (`P3`):** Upstream `#35898` (`4991`, cutting 21K conversation switching `2.7-4.1s -> 1.2-1.7s`) MUST be backported **together with** Wave-1 companion `#34873` (`5027`), otherwise saving the outgoing slot under RAM pressure can evict the very incoming conversation state about to be restored!
4. **Pre-scan caught TWO extra license firewalls BEFORE any worker touched them (`D1`):** In addition to `alesha-pro/llm.asm` (`MITNC-1.0`), `inclusionAI/cyber-jev-bench` (`5005`) is ALSO **`MITNC-1.0`** (100% Codex-isolated, zero code/item reuse -> independently authored alert-only `Alderson` host-defense replay in `P13`), and `Aero-by-AI/live-weights` (`5007`) is **`AGPL-3.0`** + root cross-process memory mutation (declined in `D1`/`D5`).
5. **High-leverage zero-CU local & S3 wins (`P4`–`P14`):** `ProvGauge` (`P11`) closes hidden extraction-token confounding in MemRL/UTM-V6 evals; `benchrel` (`P12`) brings closed-form cohort reliability + $\lambda^\star_6$ subset selection to AutoPilot/AutoKernel; `SLA-UCB` (`P10`, `0.33 ms` CPU) adds constrained per-request routing; `SkillSpector` (`P13`, Apache-2.0) hardens SkillBank pre-install admission; `OCC-4B-GGUF` (`2.59 GB`) and `Qwen4-35B-A3B-dsh-adapted-GGUF` (`P14`) run at `0.00 CU` locally; and `MOBIUS-1 Flash DM-LoRA` (`P1`, `<=18 CU`) + `TorchSpec v2` + `TILDA` (`P15`, `<=100 CU` -> `<=118 CU` total) directly serve our paused DFlash2 drafter and 4B self-distillation lanes while holding `>200 CU` of secondary Colab pilots at `0.00 CU` in `M1`.

## Work Packets (`P1`–`P15` Immediate · `M1`–`M6` Monitors · `K1`–`K2` Knowledge-Only)

| Packet | Lane | Posture | Owner | Summary |
|---|---|---|---|---|
| P1 | S1/S4/S3 | `cheap-screen-now` | `handoffs/active/routing-program.md` | MOBIUS-1 Flash Priority Decision Model (ROCm 6.2 Parity, Custom DM-LoRA v5, 4-Arm Dual-Decider :8197/:8198 A/B & Loop Contract) |
| P2 | S2/S3 | `primitive-now` | `handoffs/active/long-context-program.md` | HAPC + HLA Training-Free KV Compaction for Remaining Open Frontiers (Qwen4 keep=0.5 & Qwen3.8 keep=0.3) |
| P3 | S1/S2 | `primitive-now` | `handoffs/active/kv-cache-program.md` | llama.cpp Prompt-Cache Outgoing-Save (#35898) + Restore-Target Preservation (#34873) Backport |
| P4 | S1/S2 | `primitive-now` | `handoffs/active/deepseek-v41-flash-evaluation.md` | H-OPT + Playbook/Maya + Basalt MoE Cache Replay & #35105 CPU Inactive-Row Skip / AIMD Prefetch |
| P5 | S3/S1 | `primitive-now` | `handoffs/active/autokernel-akx-program.md` | AutoKernel Acceptance Hardening (cuda-xray/ColabFold/Tundra) & Experimental gfx90a Sleek/Tundra Kernel A/B |
| P6 | S3/S2/S1 | `cheap-screen-now` | `handoffs/active/kv-cache-program.md` | Shared-Prefix Multi-Agent Attention (llama.blood) & Clean-Room Qwen4 Hybrid Checkpointing (MITNC-1.0 Firewall) |
| P7 | S2/S1 | `cheap-screen-now` | `handoffs/active/quantization-and-low-bit.md` | Shelf EXL3-INT8 Unpack Oracle & Fujitsu OneComp QEP Quantization Screen |
| P8 | S2 | `cheap-screen-now` | `handoffs/active/speech-and-multimodal.md` | Spatial PHOTON Training-Free VLM Hierarchical Patch Grouping on Cool-48T Zen 5 |
| P9 | S2/S1 | `cheap-screen-now` | `handoffs/active/speculative-decoding.md` | Speculative Decoding Diagnostics — DSpine2 SpecDiag, H-Spec KV Audit & 2DSD/TALA/Polyphase Oracles |
| P10 | S3 | `primitive-now` | `handoffs/active/routing-program.md` | SLA-UCB Default-OFF Shadow Router & VectraFlow-D Standing Decision-Stream Contract |
| P11 | S3 | `primitive-now` | `handoffs/active/memory-program.md` | ProvGauge Total-Token-Equalized Memory Evaluation & Multi-Provider Grader Audit |
| P12 | S3 | `primitive-now` | `handoffs/active/eval-tower-program.md` | benchrel Reliability Gates, RSI-Galaxy/Trinity Harness Evolution, msgboard Relay & s3/Cache Audits |
| P13 | S3 | `primitive-now` | `handoffs/active/stack-lifecycle-program.md` | SkillSpector Pre-Install SkillBank Admission Gate & Independently Authored Alert-Only Host Defense Replay |
| P14 | S1/S2 | `cheap-screen-now` | `handoffs/active/context-and-token-economy.md` | Zero-CU Local Released GGUF Screens — OCC-4B-GGUF & Qwen4-35B-A3B-dsh-adapted-GGUF |
| P15 | S4 | `cheap-screen-now` | `handoffs/active/colab-training-program.md` | Dec-8-Approved Colab S4 Pilots (<=8 G4-h / <=100 CU Total): TorchSpec v2 DFlash2 Replay & TILDA 4B Self-Distillation |
| M1 | S4 | `monitor` | `handoffs/active/colab-training-program.md` | Monitor: Trigger-Gated Colab Pilots Held at 0.00 CU (DSpine2-lite, H-Spec-lite, RSI-Galaxy SFT, s3 Swarm RL, Skill2Env, 27B PHOTON, Own-Harness RL) |
| M2 | S1 | `monitor` | `handoffs/active/kv-cache-program.md` | Monitor: HAPC Prefill Capture Wiring on v14.2.1, llama.cpp #34469 (--swa-full swa_keep_all) & #35007 (Single-Device Disk Read-Ahead) |
| M3 | S2/S3 | `monitor` | `handoffs/active/routing-program.md` | Monitor: MOBIUS-1 30B Selective Verifier & Multimodal/Extension Decision Heads |
| M4 | S1/S4 | `monitor` | `handoffs/active/speculative-decoding.md` | Monitor: Looped-Model MI210 Execution (2DSD Ouro/Dory, TALA 450M BW, Polyphase 140M) & Shelf Persistent Spec Loop |
| M5 | S2/S3 | `monitor` | `handoffs/active/deepseek-v41-flash-evaluation.md` | Monitor: NVIDIA US20260203103A1 Domain-Grouped MoE Batching, Nested-MoE Routing Tier & Shelf PLE Precision |
| M6 | S2 | `monitor` | `handoffs/active/speech-and-multimodal.md` | Monitor: Low-Priority Geometry & Molecular Literature (MIRAGE & Hessian Interatomic Potentials — 0.00 CU) |
| K1 | S3 | `knowledge-only` | `handoffs/active/routing-program.md` | Knowledge-Only: 13 Exact KB Re-encounters & Attached Operator Notes (Zero Duplicate Entries Created) |
| K2 | S3 | `knowledge-only` | `handoffs/active/stack-lifecycle-program.md` | Knowledge-Only: Custody Notes for Unanchored OCC PDF Fallback & Pre-Alpha Blood Language Patterns |

## Detailed Immediate Work Packets (`P1`–`P15`, `23` Tasks)

### P1 — MOBIUS-1 Flash Priority Decision Model (ROCm 6.2 Parity, Custom DM-LoRA v5, 4-Arm Dual-Decider :8197/:8198 A/B & Loop Contract)
- **Primary owner:** `handoffs/active/routing-program.md` (`S1/S4/S3` · posture `cheap-screen-now`)
- **Project decision:** Test Daniele's top-priority 9B looped decision model (MOBIUS-1 Flash, 64 Qs in 222 ms, 15.7 GiB BF16 / 6.4 GiB INT4, Apache-2.0) BOTH zero-shot AND with a custom DM-LoRA v5 adapter against BOTH live GPU[0] decision models (:8197 elephant-1-decision 10.27 GiB domain/chain decider AND :8198 KnowLine-4B DM-LoRA v5 5.06 GiB priority/transition decider) to evaluate replacement, 2-to-1 server consolidation (~8.9 GiB VRAM reclaimed in INT4), or dual-decider actor-critic pairing.
- **Pinned implementation gap:** `epyc-orchestrator@ecc70ee5e launch_manifest.yaml (:8197 elephant-1 10.27 GiB + :8198 KnowLine-4B DM-LoRA v5 5.06 GiB = 15.33 GiB); /mnt/raid0/llm/artifacts/dm_lora_v5_train/ (EIR@aa89d0527); vllm-sr/mobius-1-flash (4982, 5019-5021)` — MOBIUS-1 Flash documents ROCm 7.2 (not our ROCm 6.2), llama.cpp lacks 3-block half-step recurrence support, and MOBIUS has not been benchmarked (zero-shot or DM-LoRA-adapted) against EITHER :8197 elephant-1 (TD-16/TD-17/TD-19) OR :8198 KnowLine-4B DM-LoRA v5 (T4-60/TD-DM-SINGLE-FACT/TD-19).
- **Operational opportunity & benefit:** Train a <=1.5 G4-h (<=18 CU) custom DM-LoRA adapter on MOBIUS-1 Flash using existing dm_lora_v5_train with frozen-core non-interference check, verify ROCm 6.2 gfx90a parity, run the 4-arm paired benchmark (:8197 elephant-1 vs :8198 KnowLine v5 vs Zero-Shot MOBIUS vs Adapted MOBIUS) including actor-critic disagreement complementarity, and author the fail-closed GGUF/LoRA/graph contract. Tests single-role replacement, full 2-to-1 decision-plane consolidation (reclaiming ~8.9 GiB GPU[0] VRAM in INT4 via frozen-core LoRA toggle), and orthogonal actor-critic pairing in one experiment.
- **Execution & rigor controls:** Implementation: S4 Colab (<=18 CU, Dec-8 approved) + S1 MI210 + S3 CPU contract; Probe: 32 parity fixtures + TD-16/TD-17/TD-19 + 60-QID T4 + 400-pair sensitivity; Activation: llama.cpp loop kernel only after P1 GO.
- **Immediate deliverable (`RI-261229-01`, owner `handoffs/active/routing-program.md`):**
  - [ ] **MOBIUS-FLASH-ROCM62-AND-V5-PAIRED-1** [inference] Pin `vllm-sr/mobius-1-flash` BF16 (`15.7 GiB`) and `mobius-1-flash-INT4` (`6.4 GiB`, group-32 packing, `intake-4982`, `5019`, `5020`, Apache-2.0), verify PyTorch ROCm 6.2 `gfx90a` operator parity against CPU FP32 across `32` frozen text/question fixtures (single input read + `layers 5-16` looped twice with FP32 half-step readout), and run a **4-arm paired comparison against BOTH live GPU[0] decision models** (`launch_manifest.yaml` `15.33 GiB` combined): **(A1)** `:8198` `KnowLine-4B` DM-LoRA v5 (`5.06 GiB`, `30.8 ms` warm, `eo@69ca1fc30` `dm_fast_worker_gate=0.95`), **(A2)** `:8197` `elephant-1-decision.Q8_0` (`10.27 GiB`, `32.7 ms` warm, domain/`K<=4`/multi-step chain decider), **(B)** zero-shot `MOBIUS-1 Flash` (BF16 & INT4), and **(C)** custom DM-LoRA-adapted `MOBIUS-1 Flash` from `COLAB-MOBIUS-FLASH-DMLORA-V5-1`, evaluated across `TD-16`, `TD-17`, `TD-19` (`known`/abstention/ECE), `60-QID T4` holdout, and `td_dm_single_fact_sensitivity_v1.json` (`400` pairs + `400` inert controls) to decide across 4 topologies (replace `:8197`, replace `:8198`, consolidate BOTH into 1 `6.4 GiB` INT4 server via frozen-core LoRA non-interference reclaiming `~8.9 GiB` VRAM, or cross-model actor-critic pairing) — done when: ROCm 6.2 parity (`max abs(prob diff) <= 1e-3`) passes on MI210 (or halts cleanly on unsupported op), and all 4 arms report per-suite accuracy, AUROC/NLL/ECE, directional flip/inert invariance, pairwise actor-critic disagreement complementarity, p50/p95 latency, and VRAM with task-cluster CIs.
- **Immediate deliverable (`RI-261229-02`, owner `handoffs/active/colab-training-program.md`):**
  - [ ] **COLAB-MOBIUS-FLASH-DMLORA-V5-1** [inference] Execute a Dec-8-approved **`<=1.5 G4-h` (`<=18 CU`)** Colab S4 pilot training a custom `DM-LoRA` adapter (`r=16, alpha=32`, following MOBIUS's frozen-core LoRA extension architecture in `semantic-router #10366`, `intake-4982`, `5020`, Apache-2.0) on `vllm-sr/mobius-1-flash` (`15.7 GiB` BF16) using our existing leak-free `/mnt/raid0/llm/artifacts/dm_lora_v5_train/` dataset (`EIR@aa89d0527`, `4/4 SHA256SUMS OK`: `2,637` train / `437` val / `80` `post_specialist` hardneg_val rows across `pre_routing`, `fast_worker_gate`, `post_frontdoor`, `post_specialist`; `0/60` T4 holdout overlap, `0/1200` sensitivity overlap), mapping discrete edge labels directly to MOBIUS's `Choice`/`Yes-No` readout-head cross-entropy (preceded by a 2-min gradient/determinism smoke, plus per-edge temperature calibration on `val` only) AND verifying frozen-core non-interference on `TD-16`/`TD-17` when the adapter is toggled OFF (confirming one instance can serve both `:8197` domain/chain and `:8198` transition roles!) — done when: adapter trains cleanly within `<=18 CU`, clears `val` + `hardneg_val` AUROC/NLL/directional-flip improvement over zero-shot MOBIUS-1 Flash with zero frozen-core regression, and exports versioned safetensors + SHA-256 manifest for `MOBIUS-FLASH-ROCM62-AND-V5-PAIRED-1` Arm C.
- **Immediate deliverable (`RI-261229-03`, owner `handoffs/active/routing-program.md`):**
  - [ ] **MOBIUS-FLASH-LLAMACPP-LOOP-CONTRACT-1** [non-inference] Author a fail-closed GGUF metadata, converter, and graph-execution specification in `epyc-inference-research@520484fcb` (grounded in `semantic-router` `#10366`/`#10372`, `intake-5020`, `5021`, `4984`) covering explicit 3-block half-step recurrence, per-pass state isolation, bidirectional branch masks, optional LoRA adapter attachment, and zero-decode answer-code readout for both `gfx90a` and Zen 5 CPU (refusing silently unlooped loads) — done when: schema/converter contract and synthetic multi-pass unit fixtures pass CPU pytest with fail-closed rejection of unrecognized recurrence metadata, ready to implement on `llama.cpp` if `MOBIUS-FLASH-ROCM62-AND-V5-PAIRED-1` clears GO.

### P2 — HAPC + HLA Training-Free KV Compaction for Remaining Open Frontiers (Qwen4 keep=0.5 & Qwen3.8 keep=0.3)
- **Primary owner:** `handoffs/active/long-context-program.md` (`S2/S3` · posture `primitive-now`)
- **Project decision:** Test training-free HAPC probe-corrected compaction + HLA exact recent window on the two compaction frontiers still open AFTER v14.2.1@afb3717a1 closed KVC-GATESIGHT-HIPGRAPH-SAFE-CAPTURE-1 (106.91 t/s GS-ON, 512/512, 60/60 @ keep=0.5 on :8083 Qwen3.8-27B): namely Qwen4-35B-A3B (:8070) at keep=0.5 (where GateSight failed 44/60 DROP) and Qwen3.8-27B at keep=0.3.
- **Pinned implementation gap:** `epyc-root@3f63ca3a5 (KVC-GATESIGHT-HIPGRAPH-SAFE-CAPTURE-1 CLOSED, v14.2.1@afb3717a1); eo@ecc70ee5e (:8083 GateSight default-ON); EIR@520484fcb; lili1501/hapc-reserach@be32d1e2 (4993, 5022); HLA (5048)` — While :8083 Qwen3.8-27B GateSight keep=0.5 is now solved and HIP-graph-safe on v14.2.1, Qwen4-35B-A3B (:8070) still has no keep=0.5 compaction (KVC-GATESIGHT-QWEN4-ESTIMATOR-1 dropped at 44/60) and aggressive keep=0.3 compaction remains unverified.
- **Operational opportunity & benefit:** Replay training-free 5-probe HAPC + HLA distance-bucket/W=128 exact window offline against ea_pool_60items & ChunkKV/SnapKV on Qwen4 keep=0.5 and Qwen3.8 keep=0.3 (deferring v14.2.1 prefill-capture wiring to M2 until offline replay clears GO). Targets high-retention compaction on Qwen4-35B-A3B and keep=0.3 with zero training cost and zero duplicate cb_eval engineering.
- **Execution & rigor controls:** Implementation: S2/S3 pure-CPU offline replay [non-inference]; Probe: >=57/60 Qwen4 keep=0.5 or >=+3 items / >=30% lower KL at keep=0.3 + 16/16 NIAH; Activation: unlocks M2 wiring onto v14.2.1 prefill capture.
- **Immediate deliverable (`RI-261229-04`, owner `handoffs/active/long-context-program.md`):**
  - [ ] **KVC-HAPC-AND-HLA-WINDOW-REPLAY-1** [non-inference] Grounded on live `v14.2.1@afb3717a1` (where `KVC-GATESIGHT-HIPGRAPH-SAFE-CAPTURE-1` CLOSED at `106.91 t/s` GS-ON, `512/512` parity, `60/60 @ keep=0.5` on `:8083` `Qwen3.8-27B`, `EIR@520484fcb`, `eo@ecc70ee5e`, while `KVC-GATESIGHT-QWEN4-ESTIMATOR-1` was DROPPED at `keep=0.5` `44/60`): extend `epyc-inference-research@520484fcb` KV-compaction offline harnesses (`ea_pool_60items` & `NEW-16` ChunkKV/SnapKV CPU harness on Cool-48T Nodes 2+3) with training-free HAPC (`intake-4993`, `5022`, `lili1501/hapc-reserach@be32d1e2`: 5 Appendix-A generic probe questions, rank-normalized 50/50 probe-attention blend, rare-section protection, same-total per-head allocation) and HLA distance-bucket KLD attribution (`intake-5048`: `1-31`, `32-127`, `128-1023`, `>=1024` plus exact recent-window `W=32/128` arm) targeting the two remaining open compaction frontiers — **Qwen4-35B-A3B (`:8070`) at `keep=0.5`** and **`Qwen3.8-27B` at `keep=0.3`** — done when: HAPC blend lifts Qwen4-35B-A3B `keep=0.5` to `>=57/60` (vs dropped GateSight `44/60`) or adds `>=+3` items / cuts KL `>=30%` at `keep=0.3` (probe overhead `<=10%` of 32K prefill), and HLA distance buckets confirm whether `W=128` cuts continuation KLD `>=20%` at matched budget with `16/16` NIAH (triggering `M2` wiring onto `v14.2.1`'s already-landed prefill capture only on GO).

### P3 — llama.cpp Prompt-Cache Outgoing-Save (#35898) + Restore-Target Preservation (#34873) Backport
- **Primary owner:** `handoffs/active/kv-cache-program.md` (`S1/S2` · posture `primitive-now`)
- **Project decision:** Eliminate 2.7-4.1s multi-conversation slot-switch re-prefill stalls on both MI210 and Zen 5 without evicting the very state being restored.
- **Pinned implementation gap:** `experimental llama.cpp tools/server/server-context.cpp; upstream #35898 (25c79c8, 4991) & #34873 (5027)` — Without #35898, alternating >20K conversations sharing a system prompt skip RAM-cache saving when f_keep>=0.5; without Wave-1 companion #34873, saving can evict the restore target under RAM cap.
- **Operational opportunity & benefit:** Backport #35898 and #34873 together into experimental llama.cpp and verify 2- and 3-conversation alternation replays. Backend-independent >=80% reduction in re-evaluated tokens on multi-conversation switches across MI210 and EPYC.
- **Execution & rigor controls:** Implementation: S1/S2 experimental llama.cpp (MIT); Probe: 2-conv & 3-conv/2-slot replays + greedy parity; Activation: next v14.x fold-in.
- **Immediate deliverable (`RI-261229-05`, owner `handoffs/active/kv-cache-program.md`):**
  - [ ] **KV-PROMPTCACHE-SAVE-AND-KEEP-RESTORE-1** [inference] Backport upstream `llama.cpp` PR `#35898` (`25c79c8`, `is_other` outgoing-slot prompt-cache save `lcp < last_user_end && lost >= 256`, `intake-4991`, MIT) **together with** companion PR `#34873` (`intake-5027`, protect selected restore entry from eviction during save + strict RAM cap + disk-cache persistence hook) onto experimental `llama.cpp` (`tools/server/server-context.cpp`), adding `test_prompt_cache_save_keeps_the_state_to_restore` — done when: 2-conversation (`>=20K` shared `>=10K` system prompt) and 3-conversation/2-slot replays cut re-evaluated prompt tokens per switch `>=80%`, restore all 3 sessions with `<=64` eval tokens under RAM pressure, never breach cache cap, and hold greedy parity on MI210 and Zen 5.

### P4 — H-OPT + Playbook/Maya + Basalt MoE Cache Replay & #35105 CPU Inactive-Row Skip / AIMD Prefetch
- **Primary owner:** `handoffs/active/deepseek-v41-flash-evaluation.md` (`S1/S2` · posture `primitive-now`)
- **Project decision:** Combine Belady/H-OPT next-use eviction, rejected-draft expert prefetch, Maya/Playbook CPU-cold/GPU-hot miss-cost modeling, Basalt KLD-gated tail skip, and upstream #35105 CPU skip on MI210 + Cool-48T.
- **Pinned implementation gap:** `epyc-inference-research@520484fcb moe_cache replay; experimental llama.cpp ggml-cpu/moe-cache; H-OPT (4961), #33248/#35105/#33698 (4962, 4963, 5026), Playbook/Maya (4975, 5031, 5050), Basalt (4977, 5032, 5051)` — Existing moe_cache lacks Belady/H-OPT oracle upper bounds, rejected-draft overlap telemetry, NPS4 node-local <=512 MiB pinned chunks, AIMD prefetch overrun throttling, and upstream #35105 inactive-row skip.
- **Operational opportunity & benefit:** Run unified offline CPU trace replay (H-OPT + Maya miss-cost + Basalt default-OFF lossy routing) AND cherry-pick #35105 + port AIMD prefetch & NPS4 chunks to MI210/Cool-48T. Cuts host-to-device transfer stalls (>=3% TPOT on constrained MI210 cache, >=10% H2D BW) and CPU MUL_MAT_ID waste (>=2% masked regime) while quantifying lossy Basalt KLD bounds.
- **Execution & rigor controls:** Implementation: S2 offline replay + S1/S2 experimental llama.cpp; Probe: bitwise-identical greedy for exact paths, full-vocab KLD for Basalt; Activation: default-OFF for lossy arm.
- **Immediate deliverable (`RI-261229-06`, owner `handoffs/active/deepseek-v41-flash-evaluation.md`):**
  - [ ] **DS41F-HOPT-BELADY-AND-MAYA-REPLAY-1** [non-inference] Extend `epyc-inference-research@520484fcb` DS41F/Q38FN `moe_cache` trace replay (`taskset -c 20-23`, zero SSD tier since `1.13 TB` DDR5 holds `765.6 GiB` experts) with: (a) H-OPT Belady OPT & Perfect H-OPT (`H=1..3`) eviction + rejected-draft expert-set overlap on INF-50 spec traces (`intake-4961`), (b) Playbook/Maya PR `#1068` (`intake-4975`, `5031`, `5050`, MIT) under-load CPU-cold vs `<=512 MiB` NPS4 node-local pinned-GPU-hot miss-cost model & global exactly-once ownership checks (`intake-4962`, `5026`), and (c) Basalt PR `#5179` (`intake-4977`, `5032`, `5051`, MIT) default-OFF fixed-denominator share/gap tail suppression + separate original-demand vs accepted-row-only cache learning (and expert-union-per-verify-window telemetry from `intake-4978`) — done when: frozen code/prose traces report hit rates, rejected-draft overlap (`>=+5 pp` over last-token gate), miss-cost crossover, and KLD-bounded lossy operating points with unit tests passing.
- **Immediate deliverable (`RI-261229-07`, owner `handoffs/active/cpu-decode-roofline-program.md`):**
  - [ ] **CPU-MMID-INACTIVE-SKIP-AND-AIMD-PREFETCH-1** [inference] (a) Cherry-pick upstream `llama.cpp` PR `#35105` (`8fac5f1`, skip `src1` activation conversion for `-1` inactive `MUL_MAT_ID` rows, `intake-4963`, MIT) onto experimental `llama.cpp` and A/B on Cool-48T Nodes 2+3 hybrid `-ncmoe` / CPU-share serving, and (b) port H-OPT AIMD prefetch transfer budget `b=floor(s*W/c)` (`s0=0.95`, `x0.8` on overrun, `+0.01`, floor `0.2`, `intake-4961`) + `<=512 MiB` NPS4 node-local `hipHostMalloc` staging chunks (`intake-4962`, `5026`) into experimental MI210 `moe-cache` prefetch (GS-OFF) — done when: `#35105` holds bitwise-identical logits (`>=2%` CPU `MUL_MAT_ID` op-time savings in masked regime), node-local chunks raise H2D bandwidth `>=10%` vs interleaved, and AIMD prefetch delivers `>=3%` paired TPOT reduction at constrained device-cache budget over 3 paired runs with bitwise-identical greedy output.

### P5 — AutoKernel Acceptance Hardening (cuda-xray/ColabFold/Tundra) & Experimental gfx90a Sleek/Tundra Kernel A/B
- **Primary owner:** `handoffs/active/autokernel-akx-program.md` (`S3/S1` · posture `primitive-now`)
- **Project decision:** Harden AutoKernel/INF-82 verification gates against noisy baselines and hidden reduction drift, while probing Sleek GDN tile-occupancy & split-K wins plus Tundra KV/asymmetric layouts on gfx90a.
- **Pinned implementation gap:** `epyc-inference-research@520484fcb AutoKernel/INF-82 runner; experimental llama.cpp gfx90a GDN/MMQ/KV paths; cuda-xray@17c1d2f5 (4967, 5028), Tundra v0.2.0 (4970-4972, 5034), Sleek v0.2.3 (4979, 5033), ColabFold (4981)` — AutoKernel lacks distinct non-promoting SALVAGE_CANDIDATE retention, separate CONTROL_VARIANCE precedence, window-bound wall receipts, and batch-invariant hidden/residual/Q8-tail checks; gfx90a GDN tile occupancy & M=1..16 split-K crossover remain uncalibrated.
- **Operational opportunity & benefit:** Upgrade INF-82 runner contracts with typed KL/salvage/variance/invariance fixtures AND run bounded experimental gfx90a GDN bv_tile 32->16, M=1..16 split-K, and f16/q8_0/q4_0 KV byte calibration. Prevents discarding salvageable +40-70% kernel drafts, catches batch-order bugs early, and tests concrete >=5% GDN / >=1.10x small-M gfx90a wins.
- **Execution & rigor controls:** Implementation: S3 pure-CPU harness + S1 experimental MI210; Probe: synthetic canaries + 0-bit parity & VGPR<=64; Activation: opt-in kernel promotion only.
- **Immediate deliverable (`RI-261229-08`, owner `handoffs/active/autokernel-akx-program.md`):**
  - [ ] **AK-XRAY-SALVAGE-AND-INVARIANCE-GATES-1** [non-inference] Upgrade AutoKernel / INF-82 runner & acceptance contracts in `epyc-inference-research@520484fcb` using `cuda-xray@17c1d2f5` (`intake-4967`, `5028`, MIT; update to `intake-4048`), `ColabFold-CUDA` (`intake-4981`, BEER-WARE), and `Tundra` `167c53d1`/`707f71c9` (`intake-4972`, `5034`, MIT): add typed FP KL (`0.001`) vs exact-integer parity separation, non-promoting `SALVAGE_CANDIDATE` retention, separate `CONTROL_VARIANCE` precedence ahead of paired inference, window-bound telemetry + application-wall receipts, fixed scientific held-back oracles, distinct product/engine/binary provenance digests, and batch-invariant hidden/residual/Q8-tail contraction tests across `T=2,3,4,6,7,8,15,16` — done when: offline synthetic fixtures (finite/poison/tail/integer fails, drifting baseline, malformed JSON, planted contraction-order canary) pass `pytest` and prove fast-but-unverified salvage candidates never auto-promote.
- **Immediate deliverable (`RI-261229-09`, owner `handoffs/active/kernel-champion-and-promotion.md`):**
  - [ ] **V142-SLEEK-GDN-TILE-AND-TUNDRA-KV-AB-1** [inference] On experimental `llama.cpp` `gfx90a` branch (sealed `v14.2.1` untouched): (a) test Sleek `v0.2.3` (`intake-4979`, `5033`, BSD-3) GDN forward-recurrence value-tile halving (`bv_tile 32->16` pushing grid CTAs `>104` CUs at `VGPR<=64`) plus shape-gated `M=1..16` MMVQ vs split-K/stream-K MMQ crossover (`intake-4979`), and (b) calibrate Tundra `v0.2.0` (`intake-4970`, `4971`, MIT) measured `f16`/`q8_0`/`q4_0` KV admission bytes at `32K`/`64K` (`np=1/4`) plus asymmetric gate/up quant layout dispatch on `gfx90a` wave64 & Cool-48T Zen 5 — done when: GDN tile halving clears `>=5%` kernel speedup with 0-bit parity & `VGPR<=64`, `M=5..16` split-K crossover documents any `>=1.10x` win region, and measured KV bytes + dtype-bound snapshot contracts pass 5-repeat A/A & retrieval checks.

### P6 — Shared-Prefix Multi-Agent Attention (llama.blood) & Clean-Room Qwen4 Hybrid Checkpointing (MITNC-1.0 Firewall)
- **Primary owner:** `handoffs/active/kv-cache-program.md` (`S3/S2/S1` · posture `cheap-screen-now`)
- **Project decision:** Capture llama.blood's single-read grouped shared-prefix KV attention for concurrent agents on MI210 & Zen 5 and specify complete hybrid GDN/QSA/PLE prefix checkpointing cleanly under strict MITNC-1.0 isolation.
- **Pinned implementation gap:** `experimental llama.cpp attention/KV/server paths; llama.blood (4965, 5036, MIT); llm.asm behavioral principles ONLY (4973, 4974, 5035, MITNC-1.0 firewall D1)` — Concurrent agents sharing a long prompt currently re-read shared prefix KV and quantized weights per slot, and hybrid Qwen4 state checkpointing lacks a complete native-ggml recovery/invalidation contract.
- **Operational opportunity & benefit:** Build clean-room native-ggml hybrid checkpoint + restart-identity contract, prototype llama.blood grouped-query KV reads on Zen 5 AVX-512 & gfx90a wave64, and trace 2D independent utility dispatch overhead. Targets >=1.15x 8-agent shared-prefix decode speedup while establishing safe, clean-room hybrid prefix checkpointing.
- **Execution & rigor controls:** Implementation: S3/S2 CPU + S1 experimental MI210 (STRICT MITNC-1.0 zero-code-reuse firewall); Probe: HTTP vs engine attribution + trace gate >=3%; Activation: opt-in.
- **Immediate deliverable (`RI-261229-10`, owner `handoffs/active/kv-cache-program.md`):**
  - [ ] **KV-BLOOD-SHARED-PREFIX-AND-HYBRID-CKPT-SPEC-1** [non-inference] **STRICT `MITNC-1.0` CLEAN-ROOM FIREWALL (`D1`, ZERO `alesha-pro/llm.asm` code/assembly/test reuse!):** (a) independently specify a native-ggml complete hybrid recovery-unit checkpoint contract (GDN conv/recurrent + QSA indexer + PLE rings + rendered shared-head prompt identity + `llama.blood` PR `#14` atomic model/token/ABI-bound restart-cache identity, `intake-4973`, `5035`, `5036`), and (b) implement a Zen 5 AVX-512 Cool-48T prototype & HTTP attribution replay for `llama.blood` (`intake-4965`, MIT) grouping `<=8` concurrent agent query rows to read shared-prefix KV & dequantized weights once with private-tail online-softmax merge (using deterministic service-replay test fixtures from `intake-4966`) — done when: hybrid checkpoint schema & fail-closed truncation/invalidation tests pass pytest, and Zen 5 grouped-query prototype separates HTTP vs engine-only throughput cleanly with bit-exact greedy parity.
- **Immediate deliverable (`RI-261229-11`, owner `handoffs/active/kernel-champion-and-promotion.md`):**
  - [ ] **V142-BLOOD-SHARED-KV-AND-2D-UTILITY-HIP-1** [inference] On experimental `llama.cpp` `gfx90a` branch (sealed `v14.2.1` untouched; **STRICT `MITNC-1.0` CLEAN-ROOM FIREWALL `D1`** on `intake-4974`/`5035`): (a) prototype `llama.blood` (`intake-4965`, MIT) `gfx90a` wave64 grouped shared-prefix KV attention (`<=8` agent query rows per workgroup, single shared-KV & weight read + private-suffix online-softmax merge), and (b) trace independent multi-token utility kernel launch overhead on `gfx90a` and prototype clean-room native-ggml 2D affine-stride utility coalescing (with serial fallback for stateful ops) ONLY if trace shows `>=3%` launch overhead — done when: 8-agent shared-prefix decode beats baseline multi-slot attention `>=1.15x` with greedy parity (or reports exact memory-bandwidth ceiling), and 2D utility coalescing either clears `>=3%` step gain with 0-bit parity or halts cleanly on low trace overhead.

### P7 — Shelf EXL3-INT8 Unpack Oracle & Fujitsu OneComp QEP Quantization Screen
- **Primary owner:** `handoffs/active/quantization-and-low-bit.md` (`S2/S1` · posture `cheap-screen-now`)
- **Project decision:** Verify Shelf's MIT EXL3-INT8 mul24 integer-grid unpack & gfx90a MFMA feasibility and test OneComp's MIT QEP error-propagation PTQ on our exact P-KLD-1 and QUANT-LOOPCHK-1 gates at zero GPU cost.
- **Pinned implementation gap:** `handoffs/active/quantization-and-low-bit.md (INF-80); kusuriya-labs/shelf (4968, 4969, 5029, 5030, MIT); FujitsuResearch/OneCompression (5047, MIT)` — EXL3-INT8 mul24 signedness/MFMA fit on gfx90a wave64 is unverified, and QEP+GPTQ pre-conditioning prior to Q4_K_M GGUF quantization has not been measured on our KLD/loop-collapse gates.
- **Operational opportunity & benefit:** Build scalar + Zen 5 VNNI unpack oracle for Shelf EXL3-INT8 and run CPU-only OneComp QEP+GPTQ -> Q4_K_M vs baseline Q4_K_M on Qwen3-4B. Settles EXL3-INT8 gfx90a porting value and tests a zero-GPU <=0.90x KLD quantization uplift before any GPU sprint.
- **Execution & rigor controls:** Implementation: S2 Cool-48T CPU-only [non-inference]; Probe: bit-exact scalar oracle + P-KLD-1/QUANT-LOOPCHK-1; Activation: separate GPU box only on GO.
- **Immediate deliverable (`RI-261229-12`, owner `handoffs/active/quantization-and-low-bit.md`):**
  - [ ] **QUANT-SHELF-INT8-AND-ONECOMP-QEP-SCREEN-1** [non-inference] Offline CPU-only low-bit screens (`Cool-48T Nodes 2+3`, zero GPU): (a) derive an independent scalar + Zen 5 AVX-512 VNNI oracle for Shelf's MIT `EXL3-INT8` `mul24`/`0x00DCD12D` trellis-to-INT8 unpack (`intake-4968`, `5029`, `5030`), audit `kusuriya-labs/Qwen4-35B-A3B-EXL3-INT8` artifact/DFlash2 correspondence, and assess `gfx90a` wave64 INT8 MFMA tiling feasibility, and (b) run `FujitsuResearch/OneCompression` (`intake-5047`, MIT) QEP+GPTQ 4-bit g128 on `Qwen3-4B-Instruct-2507` CPU -> F16 GGUF -> `Q4_K_M` (matched imatrix) vs baseline `Q4_K_M` on `P-KLD-1` + `QUANT-LOOPCHK-1` — done when: Shelf unpack oracle matches scalar bit-for-bit across signedness/overflow fixtures with MFMA feasibility verdict, and OneComp QEP arm records mean KLD ratio vs baseline (`<=0.90x` GO threshold) with `0` loop-collapse flags.

### P8 — Spatial PHOTON Training-Free VLM Hierarchical Patch Grouping on Cool-48T Zen 5
- **Primary owner:** `handoffs/active/speech-and-multimodal.md` (`S2` · posture `cheap-screen-now`)
- **Project decision:** Validate Fujitsu's training-free 9.7x EPYC vision-encoder speedup on our live Qwen3.5-VL / LightOnOCR CPU encoder workload on Zen 5.
- **Pinned implementation gap:** `epyc-inference-research@520484fcb live Qwen3.5-VL / LightOnOCR vision path; Spatial PHOTON blog (4964)` — High-resolution OCR/UI screenshots remain slow on CPU vision encoders, and training-free 2D near/far/relevance patch grouping has not been benchmarked on Zen 5 AVX-512.
- **Operational opportunity & benefit:** Prototype frozen-weight 2D patch grouping on Cool-48T Zen 5 with dense attention as exact reference across 24 dev + held-out OCR/UI/chart images. Could cut CPU high-res VLM vision encoding latency dramatically with zero retraining and <=1 pp accuracy delta.
- **Execution & rigor controls:** Implementation: S2 Cool-48T CPU [non-inference]; Probe: 24-image dev+heldout OCR/VL parity; Activation: gfx90a port only if CPU parity holds.
- **Immediate deliverable (`RI-261229-13`, owner `handoffs/active/speech-and-multimodal.md`):**
  - [ ] **VLM-SPATIAL-PHOTON-PATCH-GROUPING-1** [non-inference] Prototype training-free Spatial PHOTON 2D near/far/relevance patch grouping (`intake-4964`, frozen weights, dense attention preserved as bit-reference oracle) on our live `Qwen3.5-VL` / `LightOnOCR` vision encoder running on Cool-48T Zen 5 AVX-512 (`epyc-inference-research@520484fcb`) — done when: frozen 24-image OCR/UI/chart dev + held-out manifest records encoder wall latency vs dense baseline (checking Fujitsu's 9.7x EPYC scaling on Zen 5), exact OCR/VL accuracy retention (`<=1 pp` delta, `0` silent regressions), and go/no-go decision for a follow-on `gfx90a` wave64 vision-encoder port.

### P9 — Speculative Decoding Diagnostics — DSpine2 SpecDiag, H-Spec KV Audit & 2DSD/TALA/Polyphase Oracles
- **Primary owner:** `handoffs/active/speculative-decoding.md` (`S2/S1` · posture `cheap-screen-now`)
- **Project decision:** Gate all new looped/hybrid drafter training spend (DSpine2, H-Spec, 2DSD, TALA, Polyphase) with fast zero-CU local diagnostics and MI210 retrieval-cliff/KV-share measurements.
- **Pinned implementation gap:** `epyc-inference-research@520484fcb INF-50 logs; experimental v14.2.1 MI210; DSpine2 (5014), H-Spec (5046), 2DSD (4988, 4989, 5038), TALA (4985-4987, 5037), Polyphase (4990, 5039)` — We do not yet know whether Qwen4-35B-A3B DFlash2 suffers an 8K-64K retrieval cliff, whether Qwen3.8 DFlash2 KV exceeds target KV, or whether Looped-Qwen3.8 hits 2DSD's >=90% early-loop agreement regime.
- **Operational opportunity & benefit:** Run CPU SpecDiag L3 + 2DSD CascadeVerify/readout-agreement + TALA/Polyphase parity oracles AND MI210 8K-64K Qwen4 retrieval-cliff + Qwen3.8 drafter KV-share audit. Directly determines which drafter architecture deserves Colab CU in M1/M4 with zero wasted training budget.
- **Execution & rigor controls:** Implementation: S2 CPU oracles + S1 MI210 audit; Probe: predeclared numeric thresholds (>=25% cliff, >=1.10x KV ratio, >=90% loop-1); Activation: unlocks M1/M4.
- **Immediate deliverable (`RI-261229-14`, owner `handoffs/active/speculative-decoding.md`):**
  - [ ] **SPEC-DSPINE2-SPECDIAG-AND-2DSD-ORACLE-1** [non-inference] Zero-GPU diagnostic & oracle gating suite on Zen 5 (`Cool-48T Nodes 2+3`): (a) implement DSpine2 SpecDiag L3 prefix-retrieval distance (`>=4`-gram / fallback `3`-gram) + 7-rule first-rejection classifier (`intake-5014`) over existing `Qwen4-35B-A3B` MTP-1207 & DFlash2 logs (`>=64` prompts `>=8K`), (b) run `SqueezeAILab/2DSD` CPU pytest lossless CascadeVerify oracle (`intake-4989`, Apache-2.0) + Looped-Qwen3.8 v3.1 (`T=3,4`) early-loop argmax agreement predictor (`intake-4988`, GO threshold loop-1 `>=90%` or loop-2 `>=96%`), and (c) run `ddshif/TALA` `absorbed` vs `generate_reference` parity (`intake-5037`, Apache-2.0, `8/8` greedy parity, `abs(diff)<=1e-3`) + `Polyphase-770M` `K`-state vs `K=1` Zen 5 decode latency check (`intake-5039`, MIT, `<=1.15x`) — done when: all 3 CPU receipts emit frozen-manifest metrics and clean go/no-go verdicts gating `M1`/`M4`.
- **Immediate deliverable (`RI-261229-15`, owner `handoffs/active/speculative-decoding.md`):**
  - [ ] **SPEC-QWEN4-RETRIEVAL-CLIFF-AND-HSPEC-AUDIT-1** [inference] On experimental `llama.cpp` `v14.2.1` MI210 (GS-OFF, sealed `:8083` untouched): (a) measure `Qwen4-35B-A3B` DFlash2 vs MTP-1207 acceptance across `8K–64K` repo/RAG prompts binned by SpecDiag L3 distance plus drafter HBM curve (`intake-5014`), and (b) measure `Qwen3.8-27B Q8_0` + `DFlash2-Q8_0` drafter-vs-target KV bytes/token and per-step drafter KV-write share at `-np 1/4/8` (`intake-5046`, H-Spec diagnostic) — done when: 3x paired ABBA reports retrieval-cliff ratio (`>=25%` drop at `d>2K` triggers `M1` DSpine2-lite) and drafter/target KV ratio (`>=1.10x` triggers `M1` H-Spec-lite).

### P10 — SLA-UCB Default-OFF Shadow Router & VectraFlow-D Standing Decision-Stream Contract
- **Primary owner:** `handoffs/active/routing-program.md` (`S3` · posture `primitive-now`)
- **Project decision:** Evaluate 0.33 ms CPU constrained request-level routing with safe fallback and standing semantic stream monitoring on logged orchestrator traffic.
- **Pinned implementation gap:** `epyc-orchestrator@ecc70ee5e src/routing/ & diagnostic streams; jicheng9617/sla-ucb@d68ff175 (4994, 5023); brown-db/vectraflow-d (5003, 5004, MIT)` — Current routing heuristics lack per-request LCB/UCB statistical floor guarantees with safe abstention/fallback and lack a fail-closed typed-decision standing-stream adapter.
- **Operational opportunity & benefit:** Wire SLA-UCB as a default-OFF shadow scorer in src/routing/ plus a fail-closed Jev typed-decision adapter & crash-replay shadow monitor contract. Targets sub-millisecond CPU routing with sharp reduction in unseen latency/quality floor violations and reusable stream anomaly monitoring.
- **Execution & rigor controls:** Implementation: S3 pure-CPU [non-inference]; Probe: <=1 ms P99 on 1 Zen 5 core + paired CI on logged routes; Activation: opt-in shadow only.
- **Immediate deliverable (`RI-261229-16`, owner `handoffs/active/routing-program.md`):**
  - [ ] **RTG-SLAUCB-SHADOW-AND-VECTRAFLOW-CONTRACT-1** [non-inference] In `epyc-orchestrator@ecc70ee5e` (`src/routing/`): (a) port `jicheng9617/sla-ucb@d68ff175` (`intake-4994`, `5023`: shared-$V^{-1}$ Sherman-Morrison ridge heads for quality, on-time, token cost, reliability; LCB floors / UCB ceilings; safe fallback) as a default-OFF shadow scorer replaying logged role routes, and (b) specify a fail-closed typed-decision Jev adapter & advisory standing-filter shadow monitor contract (`intake-5003`, `5004`, `brown-db/vectraflow-d`, MIT) over archived orchestrator diagnostic streams (preserving explicit-role/vision/long-context guards) — done when: SLA-UCB runs `<=1 ms` P99 on 1 Zen 5 core (`K<=12, D=5, p=36`), reduces certified-round on-time floor misses vs Mean-gate with paired CI, VectraFlow-D adapter/crash-replay fixtures pass, and `pytest` + `ruff` are green.

### P11 — ProvGauge Total-Token-Equalized Memory Evaluation & Multi-Provider Grader Audit
- **Primary owner:** `handoffs/active/memory-program.md` (`S3` · posture `primitive-now`)
- **Project decision:** Eliminate hidden extraction-token confounding and single-judge bias in MemRL / UTM-V6 memory evaluations.
- **Pinned implementation gap:** `epyc-orchestrator@ecc70ee5e memdelta_controlled_matrix.py; ProvSight/ProvGauge@5fb7ffa3 (4995, 5024, Apache-2.0)` — Equal-evidence-token comparisons hide memory-construction token overhead (ProvGauge showed Mem0 +14-16 pts at equal evidence flipped to -6-7 pts vs flat retrieval at equal total tokens).
- **Operational opportunity & benefit:** Add closed-book Wilson Regime, BM25/doc_order evidence-matched baselines, total-token-amortized ingest tier, exact McNemar+Holm 5-pt rule, and Grader Audit panel to memdelta_controlled_matrix.py. Guarantees honest total-token ROI decisions for every future memory promotion in epyc-orchestrator.
- **Execution & rigor controls:** Implementation: S3 pure-CPU [non-inference]; Probe: >=9/12 synthetic verdicts + 100-Q local-judge kappa table; Activation: immediate eval harness upgrade.
- **Immediate deliverable (`RI-261229-17`, owner `handoffs/active/memory-program.md`):**
  - [ ] **MEM-PROVGAUGE-LIFT-AND-GRADER-AUDIT-1** [non-inference] Upgrade `epyc-orchestrator@ecc70ee5e` `memdelta_controlled_matrix.py` with `ProvSight/ProvGauge@5fb7ffa3` (`intake-4995`, `5024`, Apache-2.0) audit tiers: `closed_book` Wilson regime label, `random`, `BM25` (`k1=1.2, b=0.75`) and `doc_order` baselines matched at exact per-question reader-tokenizer evidence-token budget, **total-token-amortized ingest tier** (charging extraction/summarization tokens!), exact McNemar + paired score interval + Holm 5-pt margin decision rule, and multi-provider Grader Audit panel (`kappa` + per-arm disagreement table) — done when: offline synthetic oracle/distractor/BM25-as-client fixtures reproduce ProvGauge's decision verdicts (`>=9/12`, zero wrong-direction flips) and a 100-question CPU local-judge smoke emits Markdown+JSON with input SHA-256s.

### P12 — benchrel Reliability Gates, RSI-Galaxy/Trinity Harness Evolution, msgboard Relay & s3/Cache Audits
- **Primary owner:** `handoffs/active/eval-tower-program.md` (`S3` · posture `primitive-now`)
- **Project decision:** Upgrade AutoPilot/AutoKernel statistical separation, modular skill/harness evolution, durable single-writer SQLite swarm messaging, and delegation/cache telemetry.
- **Pinned implementation gap:** `epyc-orchestrator@ecc70ee5e eval-tower, autopilot, SQLiteSessionStore, SWARM-RELAY-DOV; benchrel (4996, 5040, 5049, MIT), RSI-Galaxy (4997), Trinity (4998, 5041, MIT), msgboard (5002, Apache-2.0), s3 (5015), INLINE-1 (5018)` — Eval gates lack closed-form cohort reliability & lambda-star-6 selection; harness evolution lacks 5-module/capability-card interfaces; swarm relay lacks msgboard commit-before-ack/request_id dedup; delegation lacks (V-U)/V overlap & request-vs-token cache denominators.
- **Operational opportunity & benefit:** Land EV-BENCHREL-RELIABILITY-AND-LAMBDA-GATE-1 in eval-tower and consolidate RSI/Trinity/msgboard/s3-overlap/cache-denominator telemetry into AP-RSI-TRINITY-MSGBOARD-AND-OVERLAP-AUDIT-1. Sharpens keep/revert statistical power, hardens relay idempotency, and quantifies multi-agent duplication & cache reuse.
- **Execution & rigor controls:** Implementation: 2 disjoint S3 pure-CPU [non-inference] tasks; Probe: R-reference parity + crash-restart/overlap/denominator receipts; Activation: opt-in flags.
- **Immediate deliverable (`RI-261229-18`, owner `handoffs/active/eval-tower-program.md`):**
  - [ ] **EV-BENCHREL-RELIABILITY-AND-LAMBDA-GATE-1** [non-inference] Port `benchrel` exact closed-form reliability decomposition (`intake-4996`, `5040`, `5049`, `hardy-education/benchmark_reliability`, MIT: status-preserving balanced REML / incomplete-matrix dispatch, cohort-specific reliability curves, and coverage-constrained binary $\lambda^\star_6$ + signed item-rest subset selector with strict population separation between selection & holdout) into `epyc-orchestrator@ecc70ee5e` AutoPilot/AutoKernel keep-or-revert diagnostics — done when: Python adapter matches pinned R reference closed-form outputs across interior & boundary fixtures, equal-budget prefix replay compares $\lambda^\star_6$ vs random on AutoPilot/AutoKernel strata without touching live holdout locks, and `pytest` + `ruff` pass.
- **Immediate deliverable (`RI-261229-19`, owner `handoffs/active/autopilot-program.md`):**
  - [ ] **AP-RSI-TRINITY-MSGBOARD-AND-OVERLAP-AUDIT-1** [non-inference] Consolidate 4 bounded pure-CPU orchestrator primitives in `epyc-orchestrator@ecc70ee5e`: (a) RSI-Galaxy 5-module (`Prompt`/`Plan`/`Tool`/`Memory`/`Compact`) selective mutation interface (`intake-4997`) + Trinity capability-card compatible skill-bank routing & selective parent inheritance (`intake-4998`, `5041`, MIT), (b) `huggingface/msgboard` (`intake-5002`, Apache-2.0) single-writer SQLite commit-before-ack + idempotent `request_id` dedup + cursor resume wired into `SQLiteSessionStore` / `SWARM-RELAY-DOV`, (c) `s^3` (`intake-5015`) delegation overlap `(V-U)/V` vs budget-matched best-of-N audit over `>=50` logged delegation traces, and (d) hierarchical request-hit vs token-hit cache-denominator & failure-epoch telemetry (`intake-5018`, External Content Quarantine) — done when: crash-restart/idempotency/routing unit tests pass `pytest` + `ruff` and offline trace audit emits overlap + cache-denominator receipts.

### P13 — SkillSpector Pre-Install SkillBank Admission Gate & Independently Authored Alert-Only Host Defense Replay
- **Primary owner:** `handoffs/active/stack-lifecycle-program.md` (`S3` · posture `primitive-now`)
- **Project decision:** Harden SkillBank against malicious/injected third-party skills using Apache-2.0 SkillSpector and establish alert-only Alderson host-monitoring calibration under a strict MITNC-1.0 firewall.
- **Pinned implementation gap:** `epyc-orchestrator@ecc70ee5e SkillBank admission & host security; NVIDIA/SkillSpector (5006, Apache-2.0) & NVIDIA/skills (5045); Alderson (intake-4604, Apache-2.0); cyber-jev-bench MITNC-1.0 firewall (5005, D1)` — Third-party skills lack pre-install static vulnerability & content-digest admission gating, and defensive HTTP/log monitoring lacks calibrated alert-only local FPR baselines.
- **Operational opportunity & benefit:** Wire Apache-2.0 SkillSpector + signed/unsigned card metadata into SkillBank admission and build an independently authored 7-domain alert-only Alderson replay (zero MITNC-1.0 code/items). Blocks prompt-injection/exfiltration skills fail-closed before install and safely calibrates host defense prior to any blocking mode.
- **Execution & rigor controls:** Implementation: S3 pure-CPU [non-inference] (STRICT MITNC-1.0 firewall); Probe: synthetic benign/malicious skill & HTTP fixtures; Activation: alert-only defense.
- **Immediate deliverable (`RI-261229-20`, owner `handoffs/active/stack-lifecycle-program.md`):**
  - [ ] **SEC-SKILLSPECTOR-ADMISSION-AND-DEFENSE-REPLAY-1** [non-inference] (a) Integrate `NVIDIA/SkillSpector` (`intake-5006`, Apache-2.0, 71 vulnerability patterns / 17 categories) + `NVIDIA/skills` (`intake-5045`) content-digest, signed/unsigned inventory, and skill-card admission checks into `epyc-orchestrator@ecc70ee5e` SkillBank pre-install gate (fail-closed on malformed/stale artifacts), and (b) build an **independently authored** 7-domain alert-only defensive host-monitoring replay comparing `Alderson` (`intake-4604`, Apache-2.0) on held-out HTTP/log fixtures before any blocking (**STRICT `MITNC-1.0` FIREWALL `D1`**: ZERO code, rules, or dataset items copied from `inclusionAI/cyber-jev-bench` `intake-5005`!) — done when: synthetic benign/adversarial skill fixtures verify fail-closed admission, and alert-only host-defense replay reports per-domain FPR/TPR with `pytest` + `ruff` green.

### P14 — Zero-CU Local Released GGUF Screens — OCC-4B-GGUF & Qwen4-35B-A3B-dsh-adapted-GGUF
- **Primary owner:** `handoffs/active/context-and-token-economy.md` (`S1/S2` · posture `cheap-screen-now`)
- **Project decision:** Benchmark two immediately runnable Apache-2.0 released GGUFs locally on MI210 & Cool-48T at 0 CU before considering any custom training.
- **Pinned implementation gap:** `epyc-orchestrator@ecc70ee5e ms.search/ms.expand & E-2/E-4 harness; occ-ai/OCC-4B-GGUF (4999-5001, Apache-2.0); harness-hub/Qwen4-35B-A3B-dsh-adapted-GGUF (5012, 5013, 5044, Apache-2.0)` — OCC-4B's 2.59 GB IQ4_XS search/tool uplift and Qwen4-dsh-adapted's 33-41% output-token reduction (with -6.1 pt xhigh risk) have not been measured on our local ms.search and E-2/E-4 splits.
- **Operational opportunity & benefit:** Run paired local MI210/Cool-48T evaluations of OCC-4B IQ4_XS/Q8_0 vs Qwen3.5-4B and Qwen4-dsh Q8_0 vs base Q8_0 across low/high/xhigh x 3 fresh token caps. Could yield an ultra-cheap 2.59 GB search subagent and/or concrete thinking-budget savings at zero Colab spend.
- **Execution & rigor controls:** Implementation: S1/S2 local MI210 + Cool-48T (0.00 CU Colab); Probe: 24-dev/24-heldout + E-2/E-4 all-attempt metrics; Activation: role routing update only on pass.
- **Immediate deliverable (`RI-261229-21`, owner `handoffs/active/context-and-token-economy.md`):**
  - [ ] **EVAL-OCC4B-AND-QWEN4-DSH-GGUF-LOCAL-1** [inference] Zero-CU local GGUF screens on MI210 (`v14.2.1` GS-OFF) & Cool-48T Nodes 2+3 using released Apache-2.0 artifacts: (a) `occ-ai/OCC-4B-GGUF` (`2.59 GB` IQ4_XS vs Q8_0, `intake-4999`, `5000`, `5001`) on `ms.search`/`ms.expand` 24-dev + 24-heldout multi-hop trace navigation & Qwen tool-template conformance vs `Qwen3.5-4B`, and (b) offline-merged `harness-hub/Qwen4-35B-A3B-dsh-adapted-GGUF` Q8_0 (`intake-5012`, `5013`, `5044`) vs base `Qwen4-35B-A3B` Q8_0 across `low`/`high`/`xhigh` × 3 fresh token caps using `E-2`/`E-4` all-attempt & common-success denominators (keeping own-harness RL blocked per `HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO -8.00 pp`) — done when: paired local receipts report accuracy, tool-ID conformance, all-attempt token cost, and tok/s deciding promotion to `ms.search` or effort-budget roles.

### P15 — Dec-8-Approved Colab S4 Pilots (<=8 G4-h / <=100 CU Total): TorchSpec v2 DFlash2 Replay & TILDA 4B Self-Distillation
- **Primary owner:** `handoffs/active/colab-training-program.md` (`S4` · posture `cheap-screen-now`)
- **Project decision:** Unblock interrupted Colab sessions for our paused DS41F/Qwen4 DFlash2 drafter via TorchSpec v2 capture-once replay and test TILDA's anti-collapse self-distillation objective on Qwen3-4B-Thinking.
- **Pinned implementation gap:** `handoffs/active/colab-training-program.md (INF-89, COLAB-DS41F-1214-DFLASH2-DRAFTER-1); TorchSpec v2 (5010, 5043, MIT); TILDA (5011)` — Interrupting target+drafter Colab runs wastes capture compute on restarts, and naive on-policy SDPO self-distillation collapses on small thinking models.
- **Operational opportunity & benefit:** Run COLAB-TORCHSPEC-V2-DF2-REPLAY-PILOT-1 (<=3 G4-h / <=38 CU) validating hidden-state capture-once replay & anchor resampling, plus COLAB-TILDA-4B-SELF-DISTILL-PILOT-1 (<=5 G4-h / <=62 CU) two-seed TILDA vs SDPO vs GRPO. Slashes multi-epoch Colab drafter restart cost (~10x epoch-2 reduction claimed) and tests +~8 pp stable 4B self-distillation within <=100 CU total.
- **Execution & rigor controls:** Implementation: S4 Colab (Dec-8 approved, <=100 CU cap); Probe: bit-exact resume + >=+3 pp over SDPO with <=1 pp pass@4 loss; Activation: reuse in INF-50/INF-89.
- **Immediate deliverable (`RI-261229-22`, owner `handoffs/active/colab-training-program.md`):**
  - [ ] **COLAB-TORCHSPEC-V2-DF2-REPLAY-PILOT-1** [inference] Execute a Dec-8-approved **`<=3 G4-h` (`<=38 CU`)** Colab S4 pilot validating `TorchSpec v2` (`intake-5010`, `5043`, MIT; update to `intake-4856`) capture-once hidden-state replay + epoch-specific anchor resampling (`anchors.py` adjacent-supervision eligibility, wrapped-rank ordering fix, dense vs strided schedules over immutable target hidden states, and Drive interrupt-resume smoke) for our paused `DS41F-1214` / `Qwen4` DFlash2 drafter (`COLAB-DS41F-1214-DFLASH2-DRAFTER-1`), plus Zen 5 SMG token-ID/loss-mask parity check — done when: synthetic anchor/offset parity passes, interrupted Drive resume matches continuous replay bit-for-bit, capture-once epoch-2 speedup is measured, and dense vs strided anchor ablation reports held-out MAL within `<=38 CU`.
- **Immediate deliverable (`RI-261229-23`, owner `handoffs/active/colab-training-program.md`):**
  - [ ] **COLAB-TILDA-4B-SELF-DISTILL-PILOT-1** [inference] Execute a Dec-8-approved **`<=5 G4-h` (`<=62 CU`)** two-seed Colab S4 pilot comparing `TILDA` (`logaddexp` arithmetic mixture of reference & prompted-teacher probabilities, `intake-5011`) against `SDPO` ($\lambda=1$) and `GRPO` on `Qwen3-4B-Thinking-2507` with shared sampling/external verifier, disjoint train/selection/150-item held-out splits, and periodic Drive checkpoints (`INF-89`) — done when: `lambda` is tuned strictly on selection data, held-out results report paired accuracy, `pass@4` coverage, and reasoning-length distributions against the predeclared `>=+3 pp` over SDPO (paired 95% lower bound `>0`, `<=1 pp` `pass@4` loss) gate within `<=62 CU`.

## Durable Monitors (`M1`–`M6`), Knowledge-Only (`K1`–`K2`) & Explicit Declines (`D1`–`D5`)

- **`M1` (`handoffs/active/colab-training-program.md`, `monitor`):** Monitor: Trigger-Gated Colab Pilots Held at 0.00 CU (DSpine2-lite, H-Spec-lite, RSI-Galaxy SFT, s3 Swarm RL, Skill2Env, 27B PHOTON, Own-Harness RL) — Closed as durable monitor M1. Trigger/condition: Monitor-only (0.00 CU); triggers: P9 >=25% cliff / >=1.10x KV ratio, P12 trace pass, permissive s3 code release, explicit operator un-hold.
- **`M2` (`handoffs/active/kv-cache-program.md`, `monitor`):** Monitor: HAPC Prefill Capture Wiring on v14.2.1, llama.cpp #34469 (--swa-full swa_keep_all) & #35007 (Single-Device Disk Read-Ahead) — Closed as durable monitor M2. Trigger/condition: Monitor-only; triggers: P2 offline GO on Qwen4 keep=0.5 / Qwen3.8 keep=0.3, promoted --swa-full SWA role + #36076 closure, or measured single-device disk stall.
- **`M3` (`handoffs/active/routing-program.md`, `monitor`):** Monitor: MOBIUS-1 30B Selective Verifier & Multimodal/Extension Decision Heads — Closed as durable monitor M3. Trigger/condition: Monitor-only; trigger: P1 MOBIUS-FLASH-ROCM62-AND-V5-PAIRED-1 GO verdict.
- **`M4` (`handoffs/active/speculative-decoding.md`, `monitor`):** Monitor: Looped-Model MI210 Execution (2DSD Ouro/Dory, TALA 450M BW, Polyphase 140M) & Shelf Persistent Spec Loop — Closed as durable monitor M4. Trigger/condition: Monitor-only; triggers: P9 readout agreement >=90%/96% + CPU parity, P7 Shelf oracle GO.
- **`M5` (`handoffs/active/deepseek-v41-flash-evaluation.md`, `monitor`):** Monitor: NVIDIA US20260203103A1 Domain-Grouped MoE Batching, Nested-MoE Routing Tier & Shelf PLE Precision — Closed as durable monitor M5. Trigger/condition: Monitor-only; triggers: P4 expert-union drop >=20%, fast lossy routing-tier requirement, or measured PLE host bottleneck.
- **`M6` (`handoffs/active/speech-and-multimodal.md`, `monitor`):** Monitor: Low-Priority Geometry & Molecular Literature (MIRAGE & Hessian Interatomic Potentials — 0.00 CU) — Closed as durable monitor M6. Trigger/condition: Monitor-only (0.00 CU); triggers: explicit operator geometry or chemistry consumer request.
- **`K1` (`handoffs/active/routing-program.md`, `knowledge-only`):** Knowledge-Only: 13 Exact KB Re-encounters & Attached Operator Notes (Zero Duplicate Entries Created) — Closed as knowledge-only K1. Trigger/condition: Knowledge-only; no active checkbox.
- **`K2` (`handoffs/active/stack-lifecycle-program.md`, `knowledge-only`):** Knowledge-Only: Custody Notes for Unanchored OCC PDF Fallback & Pre-Alpha Blood Language Patterns — Closed as knowledge-only K2. Trigger/condition: Knowledge-only; no active checkbox.
- **Explicit Declines (Zero Build-Cost-Only Declines):**
  - **`D1` (`4973`/`4974`/`5035` `alesha-pro/llm.asm` `MITNC-1.0`; `5005` `inclusionAI/cyber-jev-bench` `MITNC-1.0`; `5007` `Aero-by-AI/live-weights` `AGPL-3.0`):** Strictly declined all code, assembly, kernel, test, and dataset reuse on **license firewall / copyleft incompatibility** (clean-room behavioral specs isolated in `P6` and `P13`).
  - **`D2` (`4980` Sleek CuTe/PTX; `4968`/`4969` Shelf RDNA4/ROCm 10.2 binaries; `4970` Tundra sm_86 CUDA binaries; `4984` Hexagon v81 HMX packs; `5014` SGLang FP8 CUDA graphs; `4966` Blood pre-alpha compiler):** Declined as direct runtime/compiler dependencies on **foreign ISA & toolchain maturity grounds** (all portable algorithms extracted cleanly into `P1`–`P9`).
  - **`D3` (`4962` llama.cpp disk O_DIRECT tier for DS41F; `4993` KVzip reconstruction scorer as HAPC base; `4985`/`4990` retrofitting TALA/Polyphase onto pretrained models):** Declined on **host capacity & architecture grounds** (`1.13 TB` DDR5 already holds `765.6 GiB` DS41F experts in RAM; KVzip reconstruction adds prefill latency; TALA/Polyphase require pretraining).
  - **`D4` (`5017` Hessian molecular potentials; `5018` `[INLINE-1]` unverified screenshot cache claims; `5012`/`5044` own-harness Qwen4 RL retraining):** Declined on **scope (`0 G4-h`), External Content Quarantine, and active `HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO (-8.00 pp)` gate**.
  - **`D5` (`4994` primal-dual time-average virtual-queue routing; `5007` root cross-process live memory weight mutation):** Declined on **per-request SLA failure & production process-isolation security grounds**.

## Complete recommendation mapping

| Ledger row | Source or review | Retained recommendation | Terminal plan mapping |
|---|---|---|---|
| RI-261229-01 | intake-4982 | [inference] Pin `vllm-sr/mobius-1-flash` BF16 (`15.7 GiB`) and `mobius-1-flash-INT4` (`6.4 GiB`, group-32 packing, `intake-4982`, `5019`, `5020`, Apache-2.0), verify PyTorch ROCm 6.2 `gfx90a` operator parity against CPU FP32 across `32` frozen text/question fixtures (single input read + `layers 5-16` looped twice with FP32 half-step readout), and run a **4-arm paired comparison against BOTH live GPU[0] decision models** (`launch_manifest.yaml` `15.33 GiB` combined): **(A1)** `:8198` `KnowLine-4B` DM-LoRA v5 (`5.06 GiB`, `30.8 ms` warm, `eo@69ca1fc30` `dm_fast_worker_gate=0.95`), **(A2)** `:8197` `elephant-1-decision.Q8_0` (`10.27 GiB`, `32.7 ms` warm, domain/`K<=4`/multi-step chain decider), **(B)** zero-shot `MOBIUS-1 Flash` (BF16 & INT4), and **(C)** custom DM-LoRA-adapted `MOBIUS-1 Flash` from `COLAB-MOBIUS-FLASH-DMLORA-V5-1`, evaluated across `TD-16`, `TD-17`, `TD-19` (`known`/abstention/ECE), `60-QID T4` holdout, and `td_dm_single_fact_sensitivity_v1.json` (`400` pairs + `400` inert controls) to decide across 4 topologies (replace `:8197`, replace `:8198`, consolidate BOTH into 1 `6.4 GiB` INT4 server via frozen-core LoRA non-interference reclaiming `~8.9 GiB` VRAM, or cross-model actor-critic pairing) | P1 / MOBIUS-FLASH-ROCM62-AND-V5-PAIRED-1 |
| RI-261229-02 | intake-5020 | [inference] Execute a Dec-8-approved **`<=1.5 G4-h` (`<=18 CU`)** Colab S4 pilot training a custom `DM-LoRA` adapter (`r=16, alpha=32`, following MOBIUS's frozen-core LoRA extension architecture in `semantic-router #10366`, `intake-4982`, `5020`, Apache-2.0) on `vllm-sr/mobius-1-flash` (`15.7 GiB` BF16) using our existing leak-free `/mnt/raid0/llm/artifacts/dm_lora_v5_train/` dataset (`EIR@aa89d0527`, `4/4 SHA256SUMS OK`: `2,637` train / `437` val / `80` `post_specialist` hardneg_val rows across `pre_routing`, `fast_worker_gate`, `post_frontdoor`, `post_specialist`; `0/60` T4 holdout overlap, `0/1200` sensitivity overlap), mapping discrete edge labels directly to MOBIUS's `Choice`/`Yes-No` readout-head cross-entropy (preceded by a 2-min gradient/determinism smoke, plus per-edge temperature calibration on `val` only) AND verifying frozen-core non-interference on `TD-16`/`TD-17` when the adapter is toggled OFF (confirming one instance can serve both `:8197` domain/chain and `:8198` transition roles!) | P1 / COLAB-MOBIUS-FLASH-DMLORA-V5-1 |
| RI-261229-03 | intake-5020 | [non-inference] Author a fail-closed GGUF metadata, converter, and graph-execution specification in `epyc-inference-research@520484fcb` (grounded in `semantic-router` `#10366`/`#10372`, `intake-5020`, `5021`, `4984`) covering explicit 3-block half-step recurrence, per-pass state isolation, bidirectional branch masks, optional LoRA adapter attachment, and zero-decode answer-code readout for both `gfx90a` and Zen 5 CPU (refusing silently unlooped loads) | P1 / MOBIUS-FLASH-LLAMACPP-LOOP-CONTRACT-1 |
| RI-261229-04 | intake-4993 | [non-inference] Grounded on live `v14.2.1@afb3717a1` (where `KVC-GATESIGHT-HIPGRAPH-SAFE-CAPTURE-1` CLOSED at `106.91 t/s` GS-ON, `512/512` parity, `60/60 @ keep=0.5` on `:8083` `Qwen3.8-27B`, `EIR@520484fcb`, `eo@ecc70ee5e`, while `KVC-GATESIGHT-QWEN4-ESTIMATOR-1` was DROPPED at `keep=0.5` `44/60`): extend `epyc-inference-research@520484fcb` KV-compaction offline harnesses (`ea_pool_60items` & `NEW-16` ChunkKV/SnapKV CPU harness on Cool-48T Nodes 2+3) with training-free HAPC (`intake-4993`, `5022`, `lili1501/hapc-reserach@be32d1e2`: 5 Appendix-A generic probe questions, rank-normalized 50/50 probe-attention blend, rare-section protection, same-total per-head allocation) and HLA distance-bucket KLD attribution (`intake-5048`: `1-31`, `32-127`, `128-1023`, `>=1024` plus exact recent-window `W=32/128` arm) targeting the two remaining open compaction frontiers — **Qwen4-35B-A3B (`:8070`) at `keep=0.5`** and **`Qwen3.8-27B` at `keep=0.3`** | P2 / KVC-HAPC-AND-HLA-WINDOW-REPLAY-1 |
| RI-261229-05 | intake-4991 | [inference] Backport upstream `llama.cpp` PR `#35898` (`25c79c8`, `is_other` outgoing-slot prompt-cache save `lcp < last_user_end && lost >= 256`, `intake-4991`, MIT) **together with** companion PR `#34873` (`intake-5027`, protect selected restore entry from eviction during save + strict RAM cap + disk-cache persistence hook) onto experimental `llama.cpp` (`tools/server/server-context.cpp`), adding `test_prompt_cache_save_keeps_the_state_to_restore` | P3 / KV-PROMPTCACHE-SAVE-AND-KEEP-RESTORE-1 |
| RI-261229-06 | intake-4961 | [non-inference] Extend `epyc-inference-research@520484fcb` DS41F/Q38FN `moe_cache` trace replay (`taskset -c 20-23`, zero SSD tier since `1.13 TB` DDR5 holds `765.6 GiB` experts) with: (a) H-OPT Belady OPT & Perfect H-OPT (`H=1..3`) eviction + rejected-draft expert-set overlap on INF-50 spec traces (`intake-4961`), (b) Playbook/Maya PR `#1068` (`intake-4975`, `5031`, `5050`, MIT) under-load CPU-cold vs `<=512 MiB` NPS4 node-local pinned-GPU-hot miss-cost model & global exactly-once ownership checks (`intake-4962`, `5026`), and (c) Basalt PR `#5179` (`intake-4977`, `5032`, `5051`, MIT) default-OFF fixed-denominator share/gap tail suppression + separate original-demand vs accepted-row-only cache learning (and expert-union-per-verify-window telemetry from `intake-4978`) | P4 / DS41F-HOPT-BELADY-AND-MAYA-REPLAY-1 |
| RI-261229-07 | intake-4963 | [inference] (a) Cherry-pick upstream `llama.cpp` PR `#35105` (`8fac5f1`, skip `src1` activation conversion for `-1` inactive `MUL_MAT_ID` rows, `intake-4963`, MIT) onto experimental `llama.cpp` and A/B on Cool-48T Nodes 2+3 hybrid `-ncmoe` / CPU-share serving, and (b) port H-OPT AIMD prefetch transfer budget `b=floor(s*W/c)` (`s0=0.95`, `x0.8` on overrun, `+0.01`, floor `0.2`, `intake-4961`) + `<=512 MiB` NPS4 node-local `hipHostMalloc` staging chunks (`intake-4962`, `5026`) into experimental MI210 `moe-cache` prefetch (GS-OFF) | P4 / CPU-MMID-INACTIVE-SKIP-AND-AIMD-PREFETCH-1 |
| RI-261229-08 | intake-4967 | [non-inference] Upgrade AutoKernel / INF-82 runner & acceptance contracts in `epyc-inference-research@520484fcb` using `cuda-xray@17c1d2f5` (`intake-4967`, `5028`, MIT; update to `intake-4048`), `ColabFold-CUDA` (`intake-4981`, BEER-WARE), and `Tundra` `167c53d1`/`707f71c9` (`intake-4972`, `5034`, MIT): add typed FP KL (`0.001`) vs exact-integer parity separation, non-promoting `SALVAGE_CANDIDATE` retention, separate `CONTROL_VARIANCE` precedence ahead of paired inference, window-bound telemetry + application-wall receipts, fixed scientific held-back oracles, distinct product/engine/binary provenance digests, and batch-invariant hidden/residual/Q8-tail contraction tests across `T=2,3,4,6,7,8,15,16` | P5 / AK-XRAY-SALVAGE-AND-INVARIANCE-GATES-1 |
| RI-261229-09 | intake-4979 | [inference] On experimental `llama.cpp` `gfx90a` branch (sealed `v14.2.1` untouched): (a) test Sleek `v0.2.3` (`intake-4979`, `5033`, BSD-3) GDN forward-recurrence value-tile halving (`bv_tile 32->16` pushing grid CTAs `>104` CUs at `VGPR<=64`) plus shape-gated `M=1..16` MMVQ vs split-K/stream-K MMQ crossover (`intake-4979`), and (b) calibrate Tundra `v0.2.0` (`intake-4970`, `4971`, MIT) measured `f16`/`q8_0`/`q4_0` KV admission bytes at `32K`/`64K` (`np=1/4`) plus asymmetric gate/up quant layout dispatch on `gfx90a` wave64 & Cool-48T Zen 5 | P5 / V142-SLEEK-GDN-TILE-AND-TUNDRA-KV-AB-1 |
| RI-261229-10 | intake-4965 | [non-inference] **STRICT `MITNC-1.0` CLEAN-ROOM FIREWALL (`D1`, ZERO `alesha-pro/llm.asm` code/assembly/test reuse!):** (a) independently specify a native-ggml complete hybrid recovery-unit checkpoint contract (GDN conv/recurrent + QSA indexer + PLE rings + rendered shared-head prompt identity + `llama.blood` PR `#14` atomic model/token/ABI-bound restart-cache identity, `intake-4973`, `5035`, `5036`), and (b) implement a Zen 5 AVX-512 Cool-48T prototype & HTTP attribution replay for `llama.blood` (`intake-4965`, MIT) grouping `<=8` concurrent agent query rows to read shared-prefix KV & dequantized weights once with private-tail online-softmax merge (using deterministic service-replay test fixtures from `intake-4966`) | P6 / KV-BLOOD-SHARED-PREFIX-AND-HYBRID-CKPT-SPEC-1 |
| RI-261229-11 | intake-4965 | [inference] On experimental `llama.cpp` `gfx90a` branch (sealed `v14.2.1` untouched; **STRICT `MITNC-1.0` CLEAN-ROOM FIREWALL `D1`** on `intake-4974`/`5035`): (a) prototype `llama.blood` (`intake-4965`, MIT) `gfx90a` wave64 grouped shared-prefix KV attention (`<=8` agent query rows per workgroup, single shared-KV & weight read + private-suffix online-softmax merge), and (b) trace independent multi-token utility kernel launch overhead on `gfx90a` and prototype clean-room native-ggml 2D affine-stride utility coalescing (with serial fallback for stateful ops) ONLY if trace shows `>=3%` launch overhead | P6 / V142-BLOOD-SHARED-KV-AND-2D-UTILITY-HIP-1 |
| RI-261229-12 | intake-4968 | [non-inference] Offline CPU-only low-bit screens (`Cool-48T Nodes 2+3`, zero GPU): (a) derive an independent scalar + Zen 5 AVX-512 VNNI oracle for Shelf's MIT `EXL3-INT8` `mul24`/`0x00DCD12D` trellis-to-INT8 unpack (`intake-4968`, `5029`, `5030`), audit `kusuriya-labs/Qwen4-35B-A3B-EXL3-INT8` artifact/DFlash2 correspondence, and assess `gfx90a` wave64 INT8 MFMA tiling feasibility, and (b) run `FujitsuResearch/OneCompression` (`intake-5047`, MIT) QEP+GPTQ 4-bit g128 on `Qwen3-4B-Instruct-2507` CPU -> F16 GGUF -> `Q4_K_M` (matched imatrix) vs baseline `Q4_K_M` on `P-KLD-1` + `QUANT-LOOPCHK-1` | P7 / QUANT-SHELF-INT8-AND-ONECOMP-QEP-SCREEN-1 |
| RI-261229-13 | intake-4964 | [non-inference] Prototype training-free Spatial PHOTON 2D near/far/relevance patch grouping (`intake-4964`, frozen weights, dense attention preserved as bit-reference oracle) on our live `Qwen3.5-VL` / `LightOnOCR` vision encoder running on Cool-48T Zen 5 AVX-512 (`epyc-inference-research@520484fcb`) | P8 / VLM-SPATIAL-PHOTON-PATCH-GROUPING-1 |
| RI-261229-14 | intake-5014 | [non-inference] Zero-GPU diagnostic & oracle gating suite on Zen 5 (`Cool-48T Nodes 2+3`): (a) implement DSpine2 SpecDiag L3 prefix-retrieval distance (`>=4`-gram / fallback `3`-gram) + 7-rule first-rejection classifier (`intake-5014`) over existing `Qwen4-35B-A3B` MTP-1207 & DFlash2 logs (`>=64` prompts `>=8K`), (b) run `SqueezeAILab/2DSD` CPU pytest lossless CascadeVerify oracle (`intake-4989`, Apache-2.0) + Looped-Qwen3.8 v3.1 (`T=3,4`) early-loop argmax agreement predictor (`intake-4988`, GO threshold loop-1 `>=90%` or loop-2 `>=96%`), and (c) run `ddshif/TALA` `absorbed` vs `generate_reference` parity (`intake-5037`, Apache-2.0, `8/8` greedy parity, `abs(diff)<=1e-3`) + `Polyphase-770M` `K`-state vs `K=1` Zen 5 decode latency check (`intake-5039`, MIT, `<=1.15x`) | P9 / SPEC-DSPINE2-SPECDIAG-AND-2DSD-ORACLE-1 |
| RI-261229-15 | intake-5014 | [inference] On experimental `llama.cpp` `v14.2.1` MI210 (GS-OFF, sealed `:8083` untouched): (a) measure `Qwen4-35B-A3B` DFlash2 vs MTP-1207 acceptance across `8K–64K` repo/RAG prompts binned by SpecDiag L3 distance plus drafter HBM curve (`intake-5014`), and (b) measure `Qwen3.8-27B Q8_0` + `DFlash2-Q8_0` drafter-vs-target KV bytes/token and per-step drafter KV-write share at `-np 1/4/8` (`intake-5046`, H-Spec diagnostic) | P9 / SPEC-QWEN4-RETRIEVAL-CLIFF-AND-HSPEC-AUDIT-1 |
| RI-261229-16 | intake-4994 | [non-inference] In `epyc-orchestrator@ecc70ee5e` (`src/routing/`): (a) port `jicheng9617/sla-ucb@d68ff175` (`intake-4994`, `5023`: shared-$V^{-1}$ Sherman-Morrison ridge heads for quality, on-time, token cost, reliability; LCB floors / UCB ceilings; safe fallback) as a default-OFF shadow scorer replaying logged role routes, and (b) specify a fail-closed typed-decision Jev adapter & advisory standing-filter shadow monitor contract (`intake-5003`, `5004`, `brown-db/vectraflow-d`, MIT) over archived orchestrator diagnostic streams (preserving explicit-role/vision/long-context guards) | P10 / RTG-SLAUCB-SHADOW-AND-VECTRAFLOW-CONTRACT-1 |
| RI-261229-17 | intake-4995 | [non-inference] Upgrade `epyc-orchestrator@ecc70ee5e` `memdelta_controlled_matrix.py` with `ProvSight/ProvGauge@5fb7ffa3` (`intake-4995`, `5024`, Apache-2.0) audit tiers: `closed_book` Wilson regime label, `random`, `BM25` (`k1=1.2, b=0.75`) and `doc_order` baselines matched at exact per-question reader-tokenizer evidence-token budget, **total-token-amortized ingest tier** (charging extraction/summarization tokens!), exact McNemar + paired score interval + Holm 5-pt margin decision rule, and multi-provider Grader Audit panel (`kappa` + per-arm disagreement table) | P11 / MEM-PROVGAUGE-LIFT-AND-GRADER-AUDIT-1 |
| RI-261229-18 | intake-4996 | [non-inference] Port `benchrel` exact closed-form reliability decomposition (`intake-4996`, `5040`, `5049`, `hardy-education/benchmark_reliability`, MIT: status-preserving balanced REML / incomplete-matrix dispatch, cohort-specific reliability curves, and coverage-constrained binary $\lambda^\star_6$ + signed item-rest subset selector with strict population separation between selection & holdout) into `epyc-orchestrator@ecc70ee5e` AutoPilot/AutoKernel keep-or-revert diagnostics | P12 / EV-BENCHREL-RELIABILITY-AND-LAMBDA-GATE-1 |
| RI-261229-19 | intake-4997 | [non-inference] Consolidate 4 bounded pure-CPU orchestrator primitives in `epyc-orchestrator@ecc70ee5e`: (a) RSI-Galaxy 5-module (`Prompt`/`Plan`/`Tool`/`Memory`/`Compact`) selective mutation interface (`intake-4997`) + Trinity capability-card compatible skill-bank routing & selective parent inheritance (`intake-4998`, `5041`, MIT), (b) `huggingface/msgboard` (`intake-5002`, Apache-2.0) single-writer SQLite commit-before-ack + idempotent `request_id` dedup + cursor resume wired into `SQLiteSessionStore` / `SWARM-RELAY-DOV`, (c) `s^3` (`intake-5015`) delegation overlap `(V-U)/V` vs budget-matched best-of-N audit over `>=50` logged delegation traces, and (d) hierarchical request-hit vs token-hit cache-denominator & failure-epoch telemetry (`intake-5018`, External Content Quarantine) | P12 / AP-RSI-TRINITY-MSGBOARD-AND-OVERLAP-AUDIT-1 |
| RI-261229-20 | intake-5006 | [non-inference] (a) Integrate `NVIDIA/SkillSpector` (`intake-5006`, Apache-2.0, 71 vulnerability patterns / 17 categories) + `NVIDIA/skills` (`intake-5045`) content-digest, signed/unsigned inventory, and skill-card admission checks into `epyc-orchestrator@ecc70ee5e` SkillBank pre-install gate (fail-closed on malformed/stale artifacts), and (b) build an **independently authored** 7-domain alert-only defensive host-monitoring replay comparing `Alderson` (`intake-4604`, Apache-2.0) on held-out HTTP/log fixtures before any blocking (**STRICT `MITNC-1.0` FIREWALL `D1`**: ZERO code, rules, or dataset items copied from `inclusionAI/cyber-jev-bench` `intake-5005`!) | P13 / SEC-SKILLSPECTOR-ADMISSION-AND-DEFENSE-REPLAY-1 |
| RI-261229-21 | intake-4999 | [inference] Zero-CU local GGUF screens on MI210 (`v14.2.1` GS-OFF) & Cool-48T Nodes 2+3 using released Apache-2.0 artifacts: (a) `occ-ai/OCC-4B-GGUF` (`2.59 GB` IQ4_XS vs Q8_0, `intake-4999`, `5000`, `5001`) on `ms.search`/`ms.expand` 24-dev + 24-heldout multi-hop trace navigation & Qwen tool-template conformance vs `Qwen3.5-4B`, and (b) offline-merged `harness-hub/Qwen4-35B-A3B-dsh-adapted-GGUF` Q8_0 (`intake-5012`, `5013`, `5044`) vs base `Qwen4-35B-A3B` Q8_0 across `low`/`high`/`xhigh` × 3 fresh token caps using `E-2`/`E-4` all-attempt & common-success denominators (keeping own-harness RL blocked per `HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO -8.00 pp`) | P14 / EVAL-OCC4B-AND-QWEN4-DSH-GGUF-LOCAL-1 |
| RI-261229-22 | intake-5010 | [inference] Execute a Dec-8-approved **`<=3 G4-h` (`<=38 CU`)** Colab S4 pilot validating `TorchSpec v2` (`intake-5010`, `5043`, MIT; update to `intake-4856`) capture-once hidden-state replay + epoch-specific anchor resampling (`anchors.py` adjacent-supervision eligibility, wrapped-rank ordering fix, dense vs strided schedules over immutable target hidden states, and Drive interrupt-resume smoke) for our paused `DS41F-1214` / `Qwen4` DFlash2 drafter (`COLAB-DS41F-1214-DFLASH2-DRAFTER-1`), plus Zen 5 SMG token-ID/loss-mask parity check | P15 / COLAB-TORCHSPEC-V2-DF2-REPLAY-PILOT-1 |
| RI-261229-23 | intake-5011 | [inference] Execute a Dec-8-approved **`<=5 G4-h` (`<=62 CU`)** two-seed Colab S4 pilot comparing `TILDA` (`logaddexp` arithmetic mixture of reference & prompted-teacher probabilities, `intake-5011`) against `SDPO` ($\lambda=1$) and `GRPO` on `Qwen3-4B-Thinking-2507` with shared sampling/external verifier, disjoint train/selection/150-item held-out splits, and periodic Drive checkpoints (`INF-89`) | P15 / COLAB-TILDA-4B-SELF-DISTILL-PILOT-1 |
| RI-261229-24 | intake-5014 | Monitor trigger-gated Colab pilots at 0.00 CU: DSpine2/H-Spec (<=4 G4-h), RSI-Galaxy SFT (<=3-4 G4-h), s3 swarm RL (<=2 G4-h), Skill2Env (76.667 CU), 27B PHOTON, PHOTON-v2, own-harness RL. | M1 |
| RI-261229-25 | intake-4992 | Monitor llama.cpp #34469 (--swa-full swa_keep_all) pending SWA role promotion & issue #36076, and #35007 single-device disk read-ahead pending measured storage stalls. | M2 |
| RI-261229-26 | intake-4983 | Monitor MOBIUS-1 30B selective verifier and multimodal/extension decision heads pending P1 Flash ROCm 6.2 parity and v5 comparison. | M3 |
| RI-261229-27 | intake-4988 | Monitor MI210 GPU execution of 2DSD Ouro/Dory, TALA 450M BW, Polyphase 140M, and Shelf persistent device loop pending P7/P9 zero-CU CPU oracles. | M4 |
| RI-261229-28 | intake-4978 | Monitor NVIDIA US20260203103A1 domain-grouped MoE batching, Nested-MoE released lossy routing-tier checkpoints (4584/4585), and Shelf PLE-ngram4/6/8. | M5 |
| RI-261229-29 | intake-5008 | Monitor low-priority geometry/molecular literature (MIRAGE 5008/5009 & Hessian interatomic potentials 5017) at 0.00 CU. | M6 |
| RI-261229-30 | intake-4982 | Record all 13 exact KB re-encounters and Daniele's attached notes on existing entries (4048, 1801, 4604, 4432..4434, 4728/4729, 4584/4585, 4856, 4903/4904, 4929) without creating duplicate entries. | K1 |
| RI-261229-31 | intake-4966 | Record unanchored OCC_Technical_Report.pdf fallback custody (covered by 108 KB anchored 4999-5001) and pre-alpha anomalyco/blood language boundaries. | K2 |
| RI-261229-32 | intake-4973 | Decline all code, assembly, kernel, test, or dataset reuse from non-claude licensed repos (alesha-pro/llm.asm 4973/4974/5035; inclusionAI/cyber-jev-bench 5005) and copyleft live-weights (Aero-by-AI/live-weights 5007). | decline: incompatible non-claude license firewall and viral copyleft terms; clean-room behavioral specs isolated in p6 and p13 |
| RI-261229-33 | intake-4980 | Decline direct dependency on Blackwell CuTe/PTX kernels (Sleek 4980), RDNA4 gfx1201/ROCm 10.2 binaries (Shelf 4968/4969), Ampere sm_86 CUDA binaries (Tundra 4970), Hexagon v81 HMX packs (4984), SGLang FP8 CUDA graphs (5014), and pre-alpha Blood compiler (4966). | decline: non-transferable foreign target isa or immature compiler dependency; all portable algorithms extracted into p1 through p9 |
| RI-261229-34 | intake-4962 | Decline llama.cpp disk-backed O_DIRECT MoE tier for DS41F (4962), KVzip reconstruction scorer as HAPC base (4993), and retrofitting TALA or Polyphase architectures onto pretrained production models (4985/4990). | decline: host 1.13 tb ddr5 holds 765.6 gib ds41f experts completely in ram, kvzip reconstruction adds prefill latency, and tala/polyphase require pretraining |
| RI-261229-35 | intake-5017 | Decline Colab GPU spend (0 G4-h) on molecular Hessian potentials (5017), decline treating unverified screenshot cache claims (5018) as empirical proof, and decline own-harness Qwen4 RL retraining while HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO (-8.00 pp) stands (5012/5044). | decline: out of llm serving scope, external content quarantine on unverified screenshot claims, and active local harness-adapter no-go gate |
| RI-261229-36 | intake-4994 | Decline time-average primal-dual virtual-queue routing (4994) and root-privileged cross-process live memory weight mutation on serving hosts (5007). | decline: fails per-request outcome constraints versus constrained bandit baseline and violates production process-isolation security boundary |

## Operator Decisions to Confirm Before Stage 4

1. **Stage-4 Filing Scope (`90` fresh deep-dived entries `intake-4961`..`5041` & `5043`..`5051` + `13` exact KB re-encounters + `23` tasks `P1`–`P15` + `M1`–`M6`/`K1`–`K2`/`D1`–`D5`):** Confirm filing all `90` entries into sharded `research/intake_index/` (rolling smoothly into `part-5001-5500.yaml`), archiving `32` Stage-2 dives + `stage3-plan.md`, generating wiki digests, writing `23` fresh `epyc.brief.v1` sidecars, refreshing `:8100`, and coordinating immediate `S0` fanout dispatch of the `13` pure-CPU `[non-inference]` boxes + Colab `S4` pilots.
2. **Colab S4 Budget (`<=9.5 G4-h` / `<=118 CU` total, Dec-8 approved):** Confirm **`P1` `COLAB-MOBIUS-FLASH-DMLORA-V5-1`** (`<=1.5 G4-h` / `<=18 CU`, reusing existing `/mnt/raid0/llm/artifacts/dm_lora_v5_train/`), **`P15` `COLAB-TORCHSPEC-V2-DF2-REPLAY-PILOT-1`** (`<=3 G4-h` / `<=38 CU`), and **`P15` `COLAB-TILDA-4B-SELF-DISTILL-PILOT-1`** (`<=5 G4-h` / `<=62 CU`), while holding all secondary Colab pilots (`DSpine2-lite`, `H-Spec-lite`, `RSI-Galaxy SFT`, `s3`, `Skill2Env`, `27B PHOTON`, own-harness RL) strictly at **`0.00 CU` in `M1`**.
3. **Strict Clean-Room License Firewalls (`D1`):** Confirm zero code/item reuse from `MITNC-1.0` (`alesha-pro/llm.asm` `4973`/`4974`/`5035` and `inclusionAI/cyber-jev-bench` `5005`) and `AGPL-3.0` (`Aero-by-AI/live-weights` `5007`), retaining only clean-room behavioral specs in `P6` and `P13`.

## Stage-3 filing payload

```json
{
  "format_version": 2,
  "entry_updates": [],
  "opportunity_reviews": {
    "P1": {
      "project_objective": "Test Daniele's top-priority 9B looped decision model (MOBIUS-1 Flash, 64 Qs in 222 ms, 15.7 GiB BF16 / 6.4 GiB INT4, Apache-2.0) BOTH zero-shot AND with a custom DM-LoRA v5 adapter against BOTH live GPU[0] decision models (:8197 elephant-1-decision 10.27 GiB domain/chain decider AND :8198 KnowLine-4B DM-LoRA v5 5.06 GiB priority/transition decider) to evaluate replacement, 2-to-1 server consolidation (~8.9 GiB VRAM reclaimed in INT4), or dual-decider actor-critic pairing.",
      "implementation_ref": "epyc-orchestrator@ecc70ee5e launch_manifest.yaml (:8197 elephant-1 10.27 GiB + :8198 KnowLine-4B DM-LoRA v5 5.06 GiB = 15.33 GiB); /mnt/raid0/llm/artifacts/dm_lora_v5_train/ (EIR@aa89d0527); vllm-sr/mobius-1-flash (4982, 5019-5021)",
      "gap": "MOBIUS-1 Flash documents ROCm 7.2 (not our ROCm 6.2), llama.cpp lacks 3-block half-step recurrence support, and MOBIUS has not been benchmarked (zero-shot or DM-LoRA-adapted) against EITHER :8197 elephant-1 (TD-16/TD-17/TD-19) OR :8198 KnowLine-4B DM-LoRA v5 (T4-60/TD-DM-SINGLE-FACT/TD-19).",
      "operational_change": "Train a <=1.5 G4-h (<=18 CU) custom DM-LoRA adapter on MOBIUS-1 Flash using existing dm_lora_v5_train with frozen-core non-interference check, verify ROCm 6.2 gfx90a parity, run the 4-arm paired benchmark (:8197 elephant-1 vs :8198 KnowLine v5 vs Zero-Shot MOBIUS vs Adapted MOBIUS) including actor-critic disagreement complementarity, and author the fail-closed GGUF/LoRA/graph contract.",
      "benefit_direction": "Tests single-role replacement, full 2-to-1 decision-plane consolidation (reclaiming ~8.9 GiB GPU[0] VRAM in INT4 via frozen-core LoRA toggle), and orthogonal actor-critic pairing in one experiment.",
      "owner": "handoffs/active/routing-program.md",
      "execution_conditions": "Implementation: S4 Colab (<=18 CU, Dec-8 approved) + S1 MI210 + S3 CPU contract; Probe: 32 parity fixtures + TD-16/TD-17/TD-19 + 60-QID T4 + 400-pair sensitivity; Activation: llama.cpp loop kernel only after P1 GO.",
      "closure_basis": "3 tasks covering Steering #15 + Stage-3 comments #48 & #50 (4982-4984, 5019-5021) with 30B Verify & multimodal extensions gated in M3."
    },
    "P2": {
      "project_objective": "Test training-free HAPC probe-corrected compaction + HLA exact recent window on the two compaction frontiers still open AFTER v14.2.1@afb3717a1 closed KVC-GATESIGHT-HIPGRAPH-SAFE-CAPTURE-1 (106.91 t/s GS-ON, 512/512, 60/60 @ keep=0.5 on :8083 Qwen3.8-27B): namely Qwen4-35B-A3B (:8070) at keep=0.5 (where GateSight failed 44/60 DROP) and Qwen3.8-27B at keep=0.3.",
      "implementation_ref": "epyc-root@3f63ca3a5 (KVC-GATESIGHT-HIPGRAPH-SAFE-CAPTURE-1 CLOSED, v14.2.1@afb3717a1); eo@ecc70ee5e (:8083 GateSight default-ON); EIR@520484fcb; lili1501/hapc-reserach@be32d1e2 (4993, 5022); HLA (5048)",
      "gap": "While :8083 Qwen3.8-27B GateSight keep=0.5 is now solved and HIP-graph-safe on v14.2.1, Qwen4-35B-A3B (:8070) still has no keep=0.5 compaction (KVC-GATESIGHT-QWEN4-ESTIMATOR-1 dropped at 44/60) and aggressive keep=0.3 compaction remains unverified.",
      "operational_change": "Replay training-free 5-probe HAPC + HLA distance-bucket/W=128 exact window offline against ea_pool_60items & ChunkKV/SnapKV on Qwen4 keep=0.5 and Qwen3.8 keep=0.3 (deferring v14.2.1 prefill-capture wiring to M2 until offline replay clears GO).",
      "benefit_direction": "Targets high-retention compaction on Qwen4-35B-A3B and keep=0.3 with zero training cost and zero duplicate cb_eval engineering.",
      "owner": "handoffs/active/long-context-program.md",
      "execution_conditions": "Implementation: S2/S3 pure-CPU offline replay [non-inference]; Probe: >=57/60 Qwen4 keep=0.5 or >=+3 items / >=30% lower KL at keep=0.3 + 16/16 NIAH; Activation: unlocks M2 wiring onto v14.2.1 prefill capture.",
      "closure_basis": "1 surgical task covering Steering #21 + Stage-3 comment #47 (4993, 5022, 5048); runtime wiring gated cleanly in M2."
    },
    "P3": {
      "project_objective": "Eliminate 2.7-4.1s multi-conversation slot-switch re-prefill stalls on both MI210 and Zen 5 without evicting the very state being restored.",
      "implementation_ref": "experimental llama.cpp tools/server/server-context.cpp; upstream #35898 (25c79c8, 4991) & #34873 (5027)",
      "gap": "Without #35898, alternating >20K conversations sharing a system prompt skip RAM-cache saving when f_keep>=0.5; without Wave-1 companion #34873, saving can evict the restore target under RAM cap.",
      "operational_change": "Backport #35898 and #34873 together into experimental llama.cpp and verify 2- and 3-conversation alternation replays.",
      "benefit_direction": "Backend-independent >=80% reduction in re-evaluated tokens on multi-conversation switches across MI210 and EPYC.",
      "owner": "handoffs/active/kv-cache-program.md",
      "execution_conditions": "Implementation: S1/S2 experimental llama.cpp (MIT); Probe: 2-conv & 3-conv/2-slot replays + greedy parity; Activation: next v14.x fold-in.",
      "closure_basis": "1 joint task covering Steering #19 (4991, 5027); #34469 --swa-full parked in M2."
    },
    "P4": {
      "project_objective": "Combine Belady/H-OPT next-use eviction, rejected-draft expert prefetch, Maya/Playbook CPU-cold/GPU-hot miss-cost modeling, Basalt KLD-gated tail skip, and upstream #35105 CPU skip on MI210 + Cool-48T.",
      "implementation_ref": "epyc-inference-research@520484fcb moe_cache replay; experimental llama.cpp ggml-cpu/moe-cache; H-OPT (4961), #33248/#35105/#33698 (4962, 4963, 5026), Playbook/Maya (4975, 5031, 5050), Basalt (4977, 5032, 5051)",
      "gap": "Existing moe_cache lacks Belady/H-OPT oracle upper bounds, rejected-draft overlap telemetry, NPS4 node-local <=512 MiB pinned chunks, AIMD prefetch overrun throttling, and upstream #35105 inactive-row skip.",
      "operational_change": "Run unified offline CPU trace replay (H-OPT + Maya miss-cost + Basalt default-OFF lossy routing) AND cherry-pick #35105 + port AIMD prefetch & NPS4 chunks to MI210/Cool-48T.",
      "benefit_direction": "Cuts host-to-device transfer stalls (>=3% TPOT on constrained MI210 cache, >=10% H2D BW) and CPU MUL_MAT_ID waste (>=2% masked regime) while quantifying lossy Basalt KLD bounds.",
      "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "execution_conditions": "Implementation: S2 offline replay + S1/S2 experimental llama.cpp; Probe: bitwise-identical greedy for exact paths, full-vocab KLD for Basalt; Activation: default-OFF for lossy arm.",
      "closure_basis": "2 tasks consolidating Steering #1-#3, #10-#11 (and #12 union telemetry) with disk tier declined in D3."
    },
    "P5": {
      "project_objective": "Harden AutoKernel/INF-82 verification gates against noisy baselines and hidden reduction drift, while probing Sleek GDN tile-occupancy & split-K wins plus Tundra KV/asymmetric layouts on gfx90a.",
      "implementation_ref": "epyc-inference-research@520484fcb AutoKernel/INF-82 runner; experimental llama.cpp gfx90a GDN/MMQ/KV paths; cuda-xray@17c1d2f5 (4967, 5028), Tundra v0.2.0 (4970-4972, 5034), Sleek v0.2.3 (4979, 5033), ColabFold (4981)",
      "gap": "AutoKernel lacks distinct non-promoting SALVAGE_CANDIDATE retention, separate CONTROL_VARIANCE precedence, window-bound wall receipts, and batch-invariant hidden/residual/Q8-tail checks; gfx90a GDN tile occupancy & M=1..16 split-K crossover remain uncalibrated.",
      "operational_change": "Upgrade INF-82 runner contracts with typed KL/salvage/variance/invariance fixtures AND run bounded experimental gfx90a GDN bv_tile 32->16, M=1..16 split-K, and f16/q8_0/q4_0 KV byte calibration.",
      "benefit_direction": "Prevents discarding salvageable +40-70% kernel drafts, catches batch-order bugs early, and tests concrete >=5% GDN / >=1.10x small-M gfx90a wins.",
      "owner": "handoffs/active/autokernel-akx-program.md",
      "execution_conditions": "Implementation: S3 pure-CPU harness + S1 experimental MI210; Probe: synthetic canaries + 0-bit parity & VGPR<=64; Activation: opt-in kernel promotion only.",
      "closure_basis": "2 tasks covering Steering #6, #8, #13, #14 (with Blackwell/sm_86 binaries declined in D2)."
    },
    "P6": {
      "project_objective": "Capture llama.blood's single-read grouped shared-prefix KV attention for concurrent agents on MI210 & Zen 5 and specify complete hybrid GDN/QSA/PLE prefix checkpointing cleanly under strict MITNC-1.0 isolation.",
      "implementation_ref": "experimental llama.cpp attention/KV/server paths; llama.blood (4965, 5036, MIT); llm.asm behavioral principles ONLY (4973, 4974, 5035, MITNC-1.0 firewall D1)",
      "gap": "Concurrent agents sharing a long prompt currently re-read shared prefix KV and quantized weights per slot, and hybrid Qwen4 state checkpointing lacks a complete native-ggml recovery/invalidation contract.",
      "operational_change": "Build clean-room native-ggml hybrid checkpoint + restart-identity contract, prototype llama.blood grouped-query KV reads on Zen 5 AVX-512 & gfx90a wave64, and trace 2D independent utility dispatch overhead.",
      "benefit_direction": "Targets >=1.15x 8-agent shared-prefix decode speedup while establishing safe, clean-room hybrid prefix checkpointing.",
      "owner": "handoffs/active/kv-cache-program.md",
      "execution_conditions": "Implementation: S3/S2 CPU + S1 experimental MI210 (STRICT MITNC-1.0 zero-code-reuse firewall); Probe: HTTP vs engine attribution + trace gate >=3%; Activation: opt-in.",
      "closure_basis": "2 tasks covering Steering #5 and #9 with Blood compiler declined in D2 and MITNC-1.0 code declined in D1."
    },
    "P7": {
      "project_objective": "Verify Shelf's MIT EXL3-INT8 mul24 integer-grid unpack & gfx90a MFMA feasibility and test OneComp's MIT QEP error-propagation PTQ on our exact P-KLD-1 and QUANT-LOOPCHK-1 gates at zero GPU cost.",
      "implementation_ref": "handoffs/active/quantization-and-low-bit.md (INF-80); kusuriya-labs/shelf (4968, 4969, 5029, 5030, MIT); FujitsuResearch/OneCompression (5047, MIT)",
      "gap": "EXL3-INT8 mul24 signedness/MFMA fit on gfx90a wave64 is unverified, and QEP+GPTQ pre-conditioning prior to Q4_K_M GGUF quantization has not been measured on our KLD/loop-collapse gates.",
      "operational_change": "Build scalar + Zen 5 VNNI unpack oracle for Shelf EXL3-INT8 and run CPU-only OneComp QEP+GPTQ -> Q4_K_M vs baseline Q4_K_M on Qwen3-4B.",
      "benefit_direction": "Settles EXL3-INT8 gfx90a porting value and tests a zero-GPU <=0.90x KLD quantization uplift before any GPU sprint.",
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "execution_conditions": "Implementation: S2 Cool-48T CPU-only [non-inference]; Probe: bit-exact scalar oracle + P-KLD-1/QUANT-LOOPCHK-1; Activation: separate GPU box only on GO.",
      "closure_basis": "1 CPU-only task covering Steering #7 & Wave-1 OneComp (5047), with RDNA4 binaries declined in D2 and persistent loop monitored in M4."
    },
    "P8": {
      "project_objective": "Validate Fujitsu's training-free 9.7x EPYC vision-encoder speedup on our live Qwen3.5-VL / LightOnOCR CPU encoder workload on Zen 5.",
      "implementation_ref": "epyc-inference-research@520484fcb live Qwen3.5-VL / LightOnOCR vision path; Spatial PHOTON blog (4964)",
      "gap": "High-resolution OCR/UI screenshots remain slow on CPU vision encoders, and training-free 2D near/far/relevance patch grouping has not been benchmarked on Zen 5 AVX-512.",
      "operational_change": "Prototype frozen-weight 2D patch grouping on Cool-48T Zen 5 with dense attention as exact reference across 24 dev + held-out OCR/UI/chart images.",
      "benefit_direction": "Could cut CPU high-res VLM vision encoding latency dramatically with zero retraining and <=1 pp accuracy delta.",
      "owner": "handoffs/active/speech-and-multimodal.md",
      "execution_conditions": "Implementation: S2 Cool-48T CPU [non-inference]; Probe: 24-image dev+heldout OCR/VL parity; Activation: gfx90a port only if CPU parity holds.",
      "closure_basis": "1 CPU task covering Steering #4 (4964) grounded against live vision/OCR stack."
    },
    "P9": {
      "project_objective": "Gate all new looped/hybrid drafter training spend (DSpine2, H-Spec, 2DSD, TALA, Polyphase) with fast zero-CU local diagnostics and MI210 retrieval-cliff/KV-share measurements.",
      "implementation_ref": "epyc-inference-research@520484fcb INF-50 logs; experimental v14.2.1 MI210; DSpine2 (5014), H-Spec (5046), 2DSD (4988, 4989, 5038), TALA (4985-4987, 5037), Polyphase (4990, 5039)",
      "gap": "We do not yet know whether Qwen4-35B-A3B DFlash2 suffers an 8K-64K retrieval cliff, whether Qwen3.8 DFlash2 KV exceeds target KV, or whether Looped-Qwen3.8 hits 2DSD's >=90% early-loop agreement regime.",
      "operational_change": "Run CPU SpecDiag L3 + 2DSD CascadeVerify/readout-agreement + TALA/Polyphase parity oracles AND MI210 8K-64K Qwen4 retrieval-cliff + Qwen3.8 drafter KV-share audit.",
      "benefit_direction": "Directly determines which drafter architecture deserves Colab CU in M1/M4 with zero wasted training budget.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Implementation: S2 CPU oracles + S1 MI210 audit; Probe: predeclared numeric thresholds (>=25% cliff, >=1.10x KV ratio, >=90% loop-1); Activation: unlocks M1/M4.",
      "closure_basis": "2 tasks covering Steering #16-#18 & #41 + Wave-1 H-Spec/TALA/2DSD/Polyphase companions."
    },
    "P10": {
      "project_objective": "Evaluate 0.33 ms CPU constrained request-level routing with safe fallback and standing semantic stream monitoring on logged orchestrator traffic.",
      "implementation_ref": "epyc-orchestrator@ecc70ee5e src/routing/ & diagnostic streams; jicheng9617/sla-ucb@d68ff175 (4994, 5023); brown-db/vectraflow-d (5003, 5004, MIT)",
      "gap": "Current routing heuristics lack per-request LCB/UCB statistical floor guarantees with safe abstention/fallback and lack a fail-closed typed-decision standing-stream adapter.",
      "operational_change": "Wire SLA-UCB as a default-OFF shadow scorer in src/routing/ plus a fail-closed Jev typed-decision adapter & crash-replay shadow monitor contract.",
      "benefit_direction": "Targets sub-millisecond CPU routing with sharp reduction in unseen latency/quality floor violations and reusable stream anomaly monitoring.",
      "owner": "handoffs/active/routing-program.md",
      "execution_conditions": "Implementation: S3 pure-CPU [non-inference]; Probe: <=1 ms P99 on 1 Zen 5 core + paired CI on logged routes; Activation: opt-in shadow only.",
      "closure_basis": "1 S3 task covering Steering #22 (4994, 5023) & #29 (5003, 5004); primal-dual baseline declined in D5."
    },
    "P11": {
      "project_objective": "Eliminate hidden extraction-token confounding and single-judge bias in MemRL / UTM-V6 memory evaluations.",
      "implementation_ref": "epyc-orchestrator@ecc70ee5e memdelta_controlled_matrix.py; ProvSight/ProvGauge@5fb7ffa3 (4995, 5024, Apache-2.0)",
      "gap": "Equal-evidence-token comparisons hide memory-construction token overhead (ProvGauge showed Mem0 +14-16 pts at equal evidence flipped to -6-7 pts vs flat retrieval at equal total tokens).",
      "operational_change": "Add closed-book Wilson Regime, BM25/doc_order evidence-matched baselines, total-token-amortized ingest tier, exact McNemar+Holm 5-pt rule, and Grader Audit panel to memdelta_controlled_matrix.py.",
      "benefit_direction": "Guarantees honest total-token ROI decisions for every future memory promotion in epyc-orchestrator.",
      "owner": "handoffs/active/memory-program.md",
      "execution_conditions": "Implementation: S3 pure-CPU [non-inference]; Probe: >=9/12 synthetic verdicts + 100-Q local-judge kappa table; Activation: immediate eval harness upgrade.",
      "closure_basis": "1 S3 task covering Steering #23 (4995, 5024)."
    },
    "P12": {
      "project_objective": "Upgrade AutoPilot/AutoKernel statistical separation, modular skill/harness evolution, durable single-writer SQLite swarm messaging, and delegation/cache telemetry.",
      "implementation_ref": "epyc-orchestrator@ecc70ee5e eval-tower, autopilot, SQLiteSessionStore, SWARM-RELAY-DOV; benchrel (4996, 5040, 5049, MIT), RSI-Galaxy (4997), Trinity (4998, 5041, MIT), msgboard (5002, Apache-2.0), s3 (5015), INLINE-1 (5018)",
      "gap": "Eval gates lack closed-form cohort reliability & lambda-star-6 selection; harness evolution lacks 5-module/capability-card interfaces; swarm relay lacks msgboard commit-before-ack/request_id dedup; delegation lacks (V-U)/V overlap & request-vs-token cache denominators.",
      "operational_change": "Land EV-BENCHREL-RELIABILITY-AND-LAMBDA-GATE-1 in eval-tower and consolidate RSI/Trinity/msgboard/s3-overlap/cache-denominator telemetry into AP-RSI-TRINITY-MSGBOARD-AND-OVERLAP-AUDIT-1.",
      "benefit_direction": "Sharpens keep/revert statistical power, hardens relay idempotency, and quantifies multi-agent duplication & cache reuse.",
      "owner": "handoffs/active/eval-tower-program.md",
      "execution_conditions": "Implementation: 2 disjoint S3 pure-CPU [non-inference] tasks; Probe: R-reference parity + crash-restart/overlap/denominator receipts; Activation: opt-in flags.",
      "closure_basis": "2 consolidated S3 tasks covering Steering #20, #24-#26, #28, #42 (Colab SFT/RL gated in M1; unverified INLINE-1 claims quarantined in D4)."
    },
    "P13": {
      "project_objective": "Harden SkillBank against malicious/injected third-party skills using Apache-2.0 SkillSpector and establish alert-only Alderson host-monitoring calibration under a strict MITNC-1.0 firewall.",
      "implementation_ref": "epyc-orchestrator@ecc70ee5e SkillBank admission & host security; NVIDIA/SkillSpector (5006, Apache-2.0) & NVIDIA/skills (5045); Alderson (intake-4604, Apache-2.0); cyber-jev-bench MITNC-1.0 firewall (5005, D1)",
      "gap": "Third-party skills lack pre-install static vulnerability & content-digest admission gating, and defensive HTTP/log monitoring lacks calibrated alert-only local FPR baselines.",
      "operational_change": "Wire Apache-2.0 SkillSpector + signed/unsigned card metadata into SkillBank admission and build an independently authored 7-domain alert-only Alderson replay (zero MITNC-1.0 code/items).",
      "benefit_direction": "Blocks prompt-injection/exfiltration skills fail-closed before install and safely calibrates host defense prior to any blocking mode.",
      "owner": "handoffs/active/stack-lifecycle-program.md",
      "execution_conditions": "Implementation: S3 pure-CPU [non-inference] (STRICT MITNC-1.0 firewall); Probe: synthetic benign/malicious skill & HTTP fixtures; Activation: alert-only defense.",
      "closure_basis": "1 S3 task covering Steering #30-#31 with MITNC-1.0 cyber-jev-bench code/item reuse strictly declined in D1."
    },
    "P14": {
      "project_objective": "Benchmark two immediately runnable Apache-2.0 released GGUFs locally on MI210 & Cool-48T at 0 CU before considering any custom training.",
      "implementation_ref": "epyc-orchestrator@ecc70ee5e ms.search/ms.expand & E-2/E-4 harness; occ-ai/OCC-4B-GGUF (4999-5001, Apache-2.0); harness-hub/Qwen4-35B-A3B-dsh-adapted-GGUF (5012, 5013, 5044, Apache-2.0)",
      "gap": "OCC-4B's 2.59 GB IQ4_XS search/tool uplift and Qwen4-dsh-adapted's 33-41% output-token reduction (with -6.1 pt xhigh risk) have not been measured on our local ms.search and E-2/E-4 splits.",
      "operational_change": "Run paired local MI210/Cool-48T evaluations of OCC-4B IQ4_XS/Q8_0 vs Qwen3.5-4B and Qwen4-dsh Q8_0 vs base Q8_0 across low/high/xhigh x 3 fresh token caps.",
      "benefit_direction": "Could yield an ultra-cheap 2.59 GB search subagent and/or concrete thinking-budget savings at zero Colab spend.",
      "owner": "handoffs/active/context-and-token-economy.md",
      "execution_conditions": "Implementation: S1/S2 local MI210 + Cool-48T (0.00 CU Colab); Probe: 24-dev/24-heldout + E-2/E-4 all-attempt metrics; Activation: role routing update only on pass.",
      "closure_basis": "1 local eval task covering Steering #27 & #40 (own-harness RL stays blocked in D4/M1)."
    },
    "P15": {
      "project_objective": "Unblock interrupted Colab sessions for our paused DS41F/Qwen4 DFlash2 drafter via TorchSpec v2 capture-once replay and test TILDA's anti-collapse self-distillation objective on Qwen3-4B-Thinking.",
      "implementation_ref": "handoffs/active/colab-training-program.md (INF-89, COLAB-DS41F-1214-DFLASH2-DRAFTER-1); TorchSpec v2 (5010, 5043, MIT); TILDA (5011)",
      "gap": "Interrupting target+drafter Colab runs wastes capture compute on restarts, and naive on-policy SDPO self-distillation collapses on small thinking models.",
      "operational_change": "Run COLAB-TORCHSPEC-V2-DF2-REPLAY-PILOT-1 (<=3 G4-h / <=38 CU) validating hidden-state capture-once replay & anchor resampling, plus COLAB-TILDA-4B-SELF-DISTILL-PILOT-1 (<=5 G4-h / <=62 CU) two-seed TILDA vs SDPO vs GRPO.",
      "benefit_direction": "Slashes multi-epoch Colab drafter restart cost (~10x epoch-2 reduction claimed) and tests +~8 pp stable 4B self-distillation within <=100 CU total.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "Implementation: S4 Colab (Dec-8 approved, <=100 CU cap); Probe: bit-exact resume + >=+3 pp over SDPO with <=1 pp pass@4 loss; Activation: reuse in INF-50/INF-89.",
      "closure_basis": "2 bounded Colab pilots covering Steering #38, #39, #45; all other Colab candidates held at 0 CU in M1."
    },
    "M1": {
      "project_objective": "Prevent premature Colab CU spend on secondary training pilots until local zero-CU prerequisites or upstream permissive code releases clear.",
      "implementation_ref": "handoffs/active/colab-training-program.md; DSpine2 (5014), H-Spec (5046), RSI-Galaxy (4997), s3 (5015, 5016), Skill2Env (4903, 4904), Qwen4-dsh (5012, 5044)",
      "gap": "None of these 7 candidates yet clear their local diagnostic/code/block preconditions (s3 code is 'Code soon!'; HARNESS-ADAPTER-LOCAL-PILOT-1 is NO_GO -8.00 pp; Skill2Env 76.667 CU stays on hold despite S2E-LITE 50/50 pass).",
      "operational_change": "Monitor only at 0.00 CU: unlock DSpine2/H-Spec (<=4 G4-h) only on P9 cliff/KV trigger, RSI-Galaxy SFT (<=3-4 G4-h) only after P12 local traces pass holdout, s3 (<=2 G4-h) only on permissive code release, and keep Skill2Env/27B PHOTON/own-harness RL on operator hold.",
      "benefit_direction": "Preserves >200 CU while keeping exact pre-scoped launch triggers ready.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "Monitor-only (0.00 CU); triggers: P9 >=25% cliff / >=1.10x KV ratio, P12 trace pass, permissive s3 code release, explicit operator un-hold.",
      "closure_basis": "Closed as durable monitor M1."
    },
    "M2": {
      "project_objective": "Gate HAPC prefill-capture wiring on v14.2.1@afb3717a1's already-landed HIP-graph-safe capture path behind P2 offline GO, and defer niche llama.cpp patches (#34469/#35007) until triggered.",
      "implementation_ref": "v14.2.1@afb3717a1 (EIR@520484fcb); llama.cpp PR #34469 (fb89eb9, 4992) + issue #36076; PR #35007 (5025)",
      "gap": "KVC-GATESIGHT-HIPGRAPH-SAFE-CAPTURE-1 already solved HIP-graph-safe prefill capture on v14.2.1 (106.91 t/s, 512/512); HAPC only needs runtime wiring if P2 wins on Qwen4 keep=0.5 or Qwen3.8 keep=0.3. No promoted role uses --swa-full yet (#36076 open) and 1.13 TB DDR5 avoids single-device disk stalls.",
      "operational_change": "Monitor only; wire HAPC prefill probes onto v14.2.1's landed prefill capture ONLY if P2 passes offline GO, backport #34469 only on promoted --swa-full SWA role (after #36076), and evaluate #35007 only on measured single-device storage stalls.",
      "benefit_direction": "Eliminates redundant runtime engineering on v14.2.1 while keeping clean promotion triggers.",
      "owner": "handoffs/active/kv-cache-program.md",
      "execution_conditions": "Monitor-only; triggers: P2 offline GO on Qwen4 keep=0.5 / Qwen3.8 keep=0.3, promoted --swa-full SWA role + #36076 closure, or measured single-device disk stall.",
      "closure_basis": "Closed as durable monitor M2."
    },
    "M3": {
      "project_objective": "Sequence MOBIUS-1 30B grounded-span verification and multimodal extensions strictly behind MOBIUS-1 Flash text parity and paired :8198 v5 results.",
      "implementation_ref": "vllm-sr/mobius-1 (4983); semantic-router #10366 (5020)",
      "gap": "Evaluating 30B Verify and multimodal extensions before text Flash clears ROCm 6.2 parity and v5 utility wastes GPU time.",
      "operational_change": "Monitor only; open MOBIUS-1 30B selective-verification and OCR/VL/CUA extension probes only if P1 clears ROCm 6.2 parity and shows competitive routing utility vs :8198 DM-LoRA v5.",
      "benefit_direction": "Preserves MI210 bandwidth until core MOBIUS-1 Flash viability is confirmed.",
      "owner": "handoffs/active/routing-program.md",
      "execution_conditions": "Monitor-only; trigger: P1 MOBIUS-FLASH-ROCM62-AND-V5-PAIRED-1 GO verdict.",
      "closure_basis": "Closed as durable monitor M3."
    },
    "M4": {
      "project_objective": "Gate GPU execution of looped-model speculative decoding / latent caches and RDNA4-inspired persistent loops strictly on passing zero-CU CPU oracles in P7 and P9.",
      "implementation_ref": "2DSD (4988, 4989, 5038); TALA (4985, 4986, 5037); Polyphase (4990, 5039); Shelf (4969, 5030)",
      "gap": "Looped-Qwen3.8 readout agreement and Shelf EXL3-INT8 mul24 MFMA feasibility must be confirmed before building GPU prototypes.",
      "operational_change": "Monitor only; unlock 2DSD MI210 Ouro/Dory replay if P9 readout agreement clears >=90% loop-1 (or >=96% loop-2), TALA/Polyphase GPU checks after P9 CPU parity, and Shelf persistent MTP/DFlash2 loop after P7 oracle GO.",
      "benefit_direction": "Avoids premature GPU porting across 4 research tracks while keeping exact activation criteria.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Monitor-only; triggers: P9 readout agreement >=90%/96% + CPU parity, P7 Shelf oracle GO.",
      "closure_basis": "Closed as durable monitor M4."
    },
    "M5": {
      "project_objective": "Track multi-slot domain expert-affinity batching, released Nested-MoE smaller-capacity routing tiers (per Daniele's quality-vs-speed note), and Shelf PLE-ngram4/6/8 precision options.",
      "implementation_ref": "US20260203103A1 (4978); Nested-MoE (re-encounter intake-4584/4585); Shelf PLE (5029)",
      "gap": "P4 replay first measures whether concurrent multi-slot traces actually exhibit >=20% same-domain expert-union reduction; Nested-MoE is a lossy smaller tier (97.1% teacher at half capacity) rather than a lossless speedup.",
      "operational_change": "Monitor only; open domain-grouped double-buffered prefetch if P4 union logs clear >=20% reduction, evaluate Nested-MoE released checkpoints when opening a fast lossy routing tier, and revisit PLE-ngram4/6/8 if PLE host traffic dominates.",
      "benefit_direction": "Captures Daniele's quality-vs-speed routing-tier insight and patent scheduling option without premature runtime churn.",
      "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "execution_conditions": "Monitor-only; triggers: P4 expert-union drop >=20%, fast lossy routing-tier requirement, or measured PLE host bottleneck.",
      "closure_basis": "Closed as durable monitor M5."
    },
    "M6": {
      "project_objective": "Retain low-priority literature provenance for MIRAGE (compact ViT geometric latents) and Hessian molecular potentials at strictly 0.00 CU.",
      "implementation_ref": "MIRAGE (5008, 5009); Hessian interatomic potentials (5017)",
      "gap": "Neither has an active consumer in current text/OCR/speech serving lanes, though MIRAGE sits adjacent to our live VisionPipeline.",
      "operational_change": "Monitor only at 0.00 CU; activate MIRAGE only if an explicit 3D/geometry generation consumer is requested alongside VisionPipeline, and Hessian only if an operator chemistry workload is introduced.",
      "benefit_direction": "Zero wasted compute while preserving complete deep-dive evidence.",
      "owner": "handoffs/active/speech-and-multimodal.md",
      "execution_conditions": "Monitor-only (0.00 CU); triggers: explicit operator geometry or chemistry consumer request.",
      "closure_basis": "Closed as durable monitor M6."
    },
    "K1": {
      "project_objective": "Preserve exact re-encounter provenance and Daniele's attached notes on existing KB entries without creating duplicate intake IDs.",
      "implementation_ref": "intake-4048 (cuda-xray), 1801 (semantic-router), 4604 (alderson), 4432..4434 (neuralsplice/v1.0.0), 4728/4729 (LoopedWSP — reliable agent skill loops), 4584/4585 (Nested-MoE — quality-vs-speed routing tier), 4856 (torchSpec), 4903/4904 (Skill2Env — keep paper 150-step/+9.0 pt figures & note S2E-LITE 50/50 pass), 4929 (INLINE-2 MiniMax Bunny)",
      "gap": "All 13 re-submitted URLs/inlines already exist in research/intake_index/ and must be linked without duplicate IDs.",
      "operational_change": "Knowledge-only re-encounter ledger updating cross-references/notes cleanly in Stage 4 with zero duplicate entries.",
      "benefit_direction": "Maintains clean, deduplicated KB index and preserves every operator annotation.",
      "owner": "handoffs/active/routing-program.md",
      "execution_conditions": "Knowledge-only; no active checkbox.",
      "closure_basis": "Closed as knowledge-only K1."
    },
    "K2": {
      "project_objective": "Document transparent custody for OCC_Technical_Report.pdf (unanchored PDF fallback) and anomalyco/blood pre-alpha toolchain scope.",
      "implementation_ref": "intake-4999..5001 (108 KB anchored OCC-4B model card/GGUF/repo); intake-4966 (anomalyco/blood, MIT)",
      "gap": "OCC_Technical_Report.pdf fetched as retained_pdf_unanchored while 108 KB anchored intake-4999..5001 already cover all OCC-4B specs/benchmarks; Blood is an early pre-alpha compiler with known ownership-checker gaps.",
      "operational_change": "Knowledge-only custody receipt keeping our anchored corpus 100% clean (90 entries) while capturing Blood's explicit-service/deterministic-replay testing pattern in P6.",
      "benefit_direction": "Prevents unanchored custody dilution and documents toolchain maturity clearly.",
      "owner": "handoffs/active/stack-lifecycle-program.md",
      "execution_conditions": "Knowledge-only; no active checkbox.",
      "closure_basis": "Closed as knowledge-only K2."
    }
  },
  "opportunity_scan": [
    {
      "scan_id": "SC-01",
      "source_ref": "intake-4982",
      "implementation_ref": "epyc-orchestrator@ecc70ee5e launch_manifest.yaml (:8197 elephant-1 10.27 GiB + :8198 KnowLine-4B DM-LoRA v5 5.06 GiB = 15.33 GiB); /mnt/raid0/llm/artifacts/dm_lora_v5_train/ (EIR@aa89d0527); vllm-sr/mobius-1-flash (4982, 5019-5021)",
      "mechanism": "MOBIUS-1 Flash Priority Decision Model (ROCm 6.2 Parity, Custom DM-LoRA v5, 4-Arm Dual-Decider :8197/:8198 A/B & Loop Contract)",
      "consumer": "handoffs/active/routing-program.md",
      "application": "[inference] Pin `vllm-sr/mobius-1-flash` BF16 (`15.7 GiB`) and `mobius-1-flash-INT4` (`6.4 GiB`, group-32 packing, `intake-4982`, `5019`, `5020`, Apache-2.0), verify PyTorch ROCm 6.2 `gfx90a` operator parity against CPU FP32 across `32` frozen text/question fixtures (single input read + `layers 5-16` looped twice with FP32 half-step readout), and run a **4-arm paired comparison against BOTH live GPU[0] decision models** (`launch_manifest.yaml` `15.33 GiB` combined): **(A1)** `:8198` `KnowLine-4B` DM-LoRA v5 (`5.06 GiB`, `30.8 ms` warm, `eo@69ca1fc30` `dm_fast_worker_gate=0.95`), **(A2)** `:8197` `elephant-1-decision.Q8_0` (`10.27 GiB`, `32.7 ms` warm, domain/`K<=4`/multi-step chain decider), **(B)** zero-shot `MOBIUS-1 Flash` (BF16 & INT4), and **(C)** custom DM-LoRA-adapted `MOBIUS-1 Flash` from `COLAB-MOBIUS-FLASH-DMLORA-V5-1`, evaluated across `TD-16`, `TD-17`, `TD-19` (`known`/abstention/ECE), `60-QID T4` holdout, and `td_dm_single_fact_sensitivity_v1.json` (`400` pairs + `400` inert controls) to decide across 4 topologies (replace `:8197`, replace `:8198`, consolidate BOTH into 1 `6.4 GiB` INT4 server via frozen-core LoRA non-interference reclaiming `~8.9 GiB` VRAM, or cross-model actor-critic pairing)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261229-01"
      ],
      "basis": "Grounded against live origin/main (epyc-root@3f63ca3a5, epyc-orchestrator@ecc70ee5e, epyc-inference-research@520484fcb) and mapped to handoffs/active/routing-program.md."
    },
    {
      "scan_id": "SC-02",
      "source_ref": "intake-5020",
      "implementation_ref": "epyc-orchestrator@ecc70ee5e launch_manifest.yaml (:8197 elephant-1 10.27 GiB + :8198 KnowLine-4B DM-LoRA v5 5.06 GiB = 15.33 GiB); /mnt/raid0/llm/artifacts/dm_lora_v5_train/ (EIR@aa89d0527); vllm-sr/mobius-1-flash (4982, 5019-5021)",
      "mechanism": "MOBIUS-1 Flash Priority Decision Model (ROCm 6.2 Parity, Custom DM-LoRA v5, 4-Arm Dual-Decider :8197/:8198 A/B & Loop Contract)",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "[inference] Execute a Dec-8-approved **`<=1.5 G4-h` (`<=18 CU`)** Colab S4 pilot training a custom `DM-LoRA` adapter (`r=16, alpha=32`, following MOBIUS's frozen-core LoRA extension architecture in `semantic-router #10366`, `intake-4982`, `5020`, Apache-2.0) on `vllm-sr/mobius-1-flash` (`15.7 GiB` BF16) using our existing leak-free `/mnt/raid0/llm/artifacts/dm_lora_v5_train/` dataset (`EIR@aa89d0527`, `4/4 SHA256SUMS OK`: `2,637` train / `437` val / `80` `post_specialist` hardneg_val rows across `pre_routing`, `fast_worker_gate`, `post_frontdoor`, `post_specialist`; `0/60` T4 holdout overlap, `0/1200` sensitivity overlap), mapping discrete edge labels directly to MOBIUS's `Choice`/`Yes-No` readout-head cross-entropy (preceded by a 2-min gradient/determinism smoke, plus per-edge temperature calibration on `val` only) AND verifying frozen-core non-interference on `TD-16`/`TD-17` when the adapter is toggled OFF (confirming one instance can serve both `:8197` domain/chain and `:8198` transition roles!)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261229-02"
      ],
      "basis": "Grounded against live origin/main (epyc-root@3f63ca3a5, epyc-orchestrator@ecc70ee5e, epyc-inference-research@520484fcb) and mapped to handoffs/active/colab-training-program.md."
    },
    {
      "scan_id": "SC-03",
      "source_ref": "intake-5020",
      "implementation_ref": "epyc-orchestrator@ecc70ee5e launch_manifest.yaml (:8197 elephant-1 10.27 GiB + :8198 KnowLine-4B DM-LoRA v5 5.06 GiB = 15.33 GiB); /mnt/raid0/llm/artifacts/dm_lora_v5_train/ (EIR@aa89d0527); vllm-sr/mobius-1-flash (4982, 5019-5021)",
      "mechanism": "MOBIUS-1 Flash Priority Decision Model (ROCm 6.2 Parity, Custom DM-LoRA v5, 4-Arm Dual-Decider :8197/:8198 A/B & Loop Contract)",
      "consumer": "handoffs/active/routing-program.md",
      "application": "[non-inference] Author a fail-closed GGUF metadata, converter, and graph-execution specification in `epyc-inference-research@520484fcb` (grounded in `semantic-router` `#10366`/`#10372`, `intake-5020`, `5021`, `4984`) covering explicit 3-block half-step recurrence, per-pass state isolation, bidirectional branch masks, optional LoRA adapter attachment, and zero-decode answer-code readout for both `gfx90a` and Zen 5 CPU (refusing silently unlooped loads)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261229-03"
      ],
      "basis": "Grounded against live origin/main (epyc-root@3f63ca3a5, epyc-orchestrator@ecc70ee5e, epyc-inference-research@520484fcb) and mapped to handoffs/active/routing-program.md."
    },
    {
      "scan_id": "SC-04",
      "source_ref": "intake-4993",
      "implementation_ref": "epyc-root@3f63ca3a5 (KVC-GATESIGHT-HIPGRAPH-SAFE-CAPTURE-1 CLOSED, v14.2.1@afb3717a1); eo@ecc70ee5e (:8083 GateSight default-ON); EIR@520484fcb; lili1501/hapc-reserach@be32d1e2 (4993, 5022); HLA (5048)",
      "mechanism": "HAPC + HLA Training-Free KV Compaction for Remaining Open Frontiers (Qwen4 keep=0.5 & Qwen3.8 keep=0.3)",
      "consumer": "handoffs/active/long-context-program.md",
      "application": "[non-inference] Grounded on live `v14.2.1@afb3717a1` (where `KVC-GATESIGHT-HIPGRAPH-SAFE-CAPTURE-1` CLOSED at `106.91 t/s` GS-ON, `512/512` parity, `60/60 @ keep=0.5` on `:8083` `Qwen3.8-27B`, `EIR@520484fcb`, `eo@ecc70ee5e`, while `KVC-GATESIGHT-QWEN4-ESTIMATOR-1` was DROPPED at `keep=0.5` `44/60`): extend `epyc-inference-research@520484fcb` KV-compaction offline harnesses (`ea_pool_60items` & `NEW-16` ChunkKV/SnapKV CPU harness on Cool-48T Nodes 2+3) with training-free HAPC (`intake-4993`, `5022`, `lili1501/hapc-reserach@be32d1e2`: 5 Appendix-A generic probe questions, rank-normalized 50/50 probe-attention blend, rare-section protection, same-total per-head allocation) and HLA distance-bucket KLD attribution (`intake-5048`: `1-31`, `32-127`, `128-1023`, `>=1024` plus exact recent-window `W=32/128` arm) targeting the two remaining open compaction frontiers — **Qwen4-35B-A3B (`:8070`) at `keep=0.5`** and **`Qwen3.8-27B` at `keep=0.3`**",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261229-04"
      ],
      "basis": "Grounded against live origin/main (epyc-root@3f63ca3a5, epyc-orchestrator@ecc70ee5e, epyc-inference-research@520484fcb) and mapped to handoffs/active/long-context-program.md."
    },
    {
      "scan_id": "SC-05",
      "source_ref": "intake-4991",
      "implementation_ref": "experimental llama.cpp tools/server/server-context.cpp; upstream #35898 (25c79c8, 4991) & #34873 (5027)",
      "mechanism": "llama.cpp Prompt-Cache Outgoing-Save (#35898) + Restore-Target Preservation (#34873) Backport",
      "consumer": "handoffs/active/kv-cache-program.md",
      "application": "[inference] Backport upstream `llama.cpp` PR `#35898` (`25c79c8`, `is_other` outgoing-slot prompt-cache save `lcp < last_user_end && lost >= 256`, `intake-4991`, MIT) **together with** companion PR `#34873` (`intake-5027`, protect selected restore entry from eviction during save + strict RAM cap + disk-cache persistence hook) onto experimental `llama.cpp` (`tools/server/server-context.cpp`), adding `test_prompt_cache_save_keeps_the_state_to_restore`",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261229-05"
      ],
      "basis": "Grounded against live origin/main (epyc-root@3f63ca3a5, epyc-orchestrator@ecc70ee5e, epyc-inference-research@520484fcb) and mapped to handoffs/active/kv-cache-program.md."
    },
    {
      "scan_id": "SC-06",
      "source_ref": "intake-4961",
      "implementation_ref": "epyc-inference-research@520484fcb moe_cache replay; experimental llama.cpp ggml-cpu/moe-cache; H-OPT (4961), #33248/#35105/#33698 (4962, 4963, 5026), Playbook/Maya (4975, 5031, 5050), Basalt (4977, 5032, 5051)",
      "mechanism": "H-OPT + Playbook/Maya + Basalt MoE Cache Replay & #35105 CPU Inactive-Row Skip / AIMD Prefetch",
      "consumer": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "application": "[non-inference] Extend `epyc-inference-research@520484fcb` DS41F/Q38FN `moe_cache` trace replay (`taskset -c 20-23`, zero SSD tier since `1.13 TB` DDR5 holds `765.6 GiB` experts) with: (a) H-OPT Belady OPT & Perfect H-OPT (`H=1..3`) eviction + rejected-draft expert-set overlap on INF-50 spec traces (`intake-4961`), (b) Playbook/Maya PR `#1068` (`intake-4975`, `5031`, `5050`, MIT) under-load CPU-cold vs `<=512 MiB` NPS4 node-local pinned-GPU-hot miss-cost model & global exactly-once ownership checks (`intake-4962`, `5026`), and (c) Basalt PR `#5179` (`intake-4977`, `5032`, `5051`, MIT) default-OFF fixed-denominator share/gap tail suppression + separate original-demand vs accepted-row-only cache learning (and expert-union-per-verify-window telemetry from `intake-4978`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261229-06"
      ],
      "basis": "Grounded against live origin/main (epyc-root@3f63ca3a5, epyc-orchestrator@ecc70ee5e, epyc-inference-research@520484fcb) and mapped to handoffs/active/deepseek-v41-flash-evaluation.md."
    },
    {
      "scan_id": "SC-07",
      "source_ref": "intake-4963",
      "implementation_ref": "epyc-inference-research@520484fcb moe_cache replay; experimental llama.cpp ggml-cpu/moe-cache; H-OPT (4961), #33248/#35105/#33698 (4962, 4963, 5026), Playbook/Maya (4975, 5031, 5050), Basalt (4977, 5032, 5051)",
      "mechanism": "H-OPT + Playbook/Maya + Basalt MoE Cache Replay & #35105 CPU Inactive-Row Skip / AIMD Prefetch",
      "consumer": "handoffs/active/cpu-decode-roofline-program.md",
      "application": "[inference] (a) Cherry-pick upstream `llama.cpp` PR `#35105` (`8fac5f1`, skip `src1` activation conversion for `-1` inactive `MUL_MAT_ID` rows, `intake-4963`, MIT) onto experimental `llama.cpp` and A/B on Cool-48T Nodes 2+3 hybrid `-ncmoe` / CPU-share serving, and (b) port H-OPT AIMD prefetch transfer budget `b=floor(s*W/c)` (`s0=0.95`, `x0.8` on overrun, `+0.01`, floor `0.2`, `intake-4961`) + `<=512 MiB` NPS4 node-local `hipHostMalloc` staging chunks (`intake-4962`, `5026`) into experimental MI210 `moe-cache` prefetch (GS-OFF)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261229-07"
      ],
      "basis": "Grounded against live origin/main (epyc-root@3f63ca3a5, epyc-orchestrator@ecc70ee5e, epyc-inference-research@520484fcb) and mapped to handoffs/active/cpu-decode-roofline-program.md."
    },
    {
      "scan_id": "SC-08",
      "source_ref": "intake-4967",
      "implementation_ref": "epyc-inference-research@520484fcb AutoKernel/INF-82 runner; experimental llama.cpp gfx90a GDN/MMQ/KV paths; cuda-xray@17c1d2f5 (4967, 5028), Tundra v0.2.0 (4970-4972, 5034), Sleek v0.2.3 (4979, 5033), ColabFold (4981)",
      "mechanism": "AutoKernel Acceptance Hardening (cuda-xray/ColabFold/Tundra) & Experimental gfx90a Sleek/Tundra Kernel A/B",
      "consumer": "handoffs/active/autokernel-akx-program.md",
      "application": "[non-inference] Upgrade AutoKernel / INF-82 runner & acceptance contracts in `epyc-inference-research@520484fcb` using `cuda-xray@17c1d2f5` (`intake-4967`, `5028`, MIT; update to `intake-4048`), `ColabFold-CUDA` (`intake-4981`, BEER-WARE), and `Tundra` `167c53d1`/`707f71c9` (`intake-4972`, `5034`, MIT): add typed FP KL (`0.001`) vs exact-integer parity separation, non-promoting `SALVAGE_CANDIDATE` retention, separate `CONTROL_VARIANCE` precedence ahead of paired inference, window-bound telemetry + application-wall receipts, fixed scientific held-back oracles, distinct product/engine/binary provenance digests, and batch-invariant hidden/residual/Q8-tail contraction tests across `T=2,3,4,6,7,8,15,16`",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261229-08"
      ],
      "basis": "Grounded against live origin/main (epyc-root@3f63ca3a5, epyc-orchestrator@ecc70ee5e, epyc-inference-research@520484fcb) and mapped to handoffs/active/autokernel-akx-program.md."
    },
    {
      "scan_id": "SC-09",
      "source_ref": "intake-4979",
      "implementation_ref": "epyc-inference-research@520484fcb AutoKernel/INF-82 runner; experimental llama.cpp gfx90a GDN/MMQ/KV paths; cuda-xray@17c1d2f5 (4967, 5028), Tundra v0.2.0 (4970-4972, 5034), Sleek v0.2.3 (4979, 5033), ColabFold (4981)",
      "mechanism": "AutoKernel Acceptance Hardening (cuda-xray/ColabFold/Tundra) & Experimental gfx90a Sleek/Tundra Kernel A/B",
      "consumer": "handoffs/active/kernel-champion-and-promotion.md",
      "application": "[inference] On experimental `llama.cpp` `gfx90a` branch (sealed `v14.2.1` untouched): (a) test Sleek `v0.2.3` (`intake-4979`, `5033`, BSD-3) GDN forward-recurrence value-tile halving (`bv_tile 32->16` pushing grid CTAs `>104` CUs at `VGPR<=64`) plus shape-gated `M=1..16` MMVQ vs split-K/stream-K MMQ crossover (`intake-4979`), and (b) calibrate Tundra `v0.2.0` (`intake-4970`, `4971`, MIT) measured `f16`/`q8_0`/`q4_0` KV admission bytes at `32K`/`64K` (`np=1/4`) plus asymmetric gate/up quant layout dispatch on `gfx90a` wave64 & Cool-48T Zen 5",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261229-09"
      ],
      "basis": "Grounded against live origin/main (epyc-root@3f63ca3a5, epyc-orchestrator@ecc70ee5e, epyc-inference-research@520484fcb) and mapped to handoffs/active/kernel-champion-and-promotion.md."
    },
    {
      "scan_id": "SC-10",
      "source_ref": "intake-4965",
      "implementation_ref": "experimental llama.cpp attention/KV/server paths; llama.blood (4965, 5036, MIT); llm.asm behavioral principles ONLY (4973, 4974, 5035, MITNC-1.0 firewall D1)",
      "mechanism": "Shared-Prefix Multi-Agent Attention (llama.blood) & Clean-Room Qwen4 Hybrid Checkpointing (MITNC-1.0 Firewall)",
      "consumer": "handoffs/active/kv-cache-program.md",
      "application": "[non-inference] **STRICT `MITNC-1.0` CLEAN-ROOM FIREWALL (`D1`, ZERO `alesha-pro/llm.asm` code/assembly/test reuse!):** (a) independently specify a native-ggml complete hybrid recovery-unit checkpoint contract (GDN conv/recurrent + QSA indexer + PLE rings + rendered shared-head prompt identity + `llama.blood` PR `#14` atomic model/token/ABI-bound restart-cache identity, `intake-4973`, `5035`, `5036`), and (b) implement a Zen 5 AVX-512 Cool-48T prototype & HTTP attribution replay for `llama.blood` (`intake-4965`, MIT) grouping `<=8` concurrent agent query rows to read shared-prefix KV & dequantized weights once with private-tail online-softmax merge (using deterministic service-replay test fixtures from `intake-4966`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261229-10"
      ],
      "basis": "Grounded against live origin/main (epyc-root@3f63ca3a5, epyc-orchestrator@ecc70ee5e, epyc-inference-research@520484fcb) and mapped to handoffs/active/kv-cache-program.md."
    },
    {
      "scan_id": "SC-11",
      "source_ref": "intake-4965",
      "implementation_ref": "experimental llama.cpp attention/KV/server paths; llama.blood (4965, 5036, MIT); llm.asm behavioral principles ONLY (4973, 4974, 5035, MITNC-1.0 firewall D1)",
      "mechanism": "Shared-Prefix Multi-Agent Attention (llama.blood) & Clean-Room Qwen4 Hybrid Checkpointing (MITNC-1.0 Firewall)",
      "consumer": "handoffs/active/kernel-champion-and-promotion.md",
      "application": "[inference] On experimental `llama.cpp` `gfx90a` branch (sealed `v14.2.1` untouched; **STRICT `MITNC-1.0` CLEAN-ROOM FIREWALL `D1`** on `intake-4974`/`5035`): (a) prototype `llama.blood` (`intake-4965`, MIT) `gfx90a` wave64 grouped shared-prefix KV attention (`<=8` agent query rows per workgroup, single shared-KV & weight read + private-suffix online-softmax merge), and (b) trace independent multi-token utility kernel launch overhead on `gfx90a` and prototype clean-room native-ggml 2D affine-stride utility coalescing (with serial fallback for stateful ops) ONLY if trace shows `>=3%` launch overhead",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261229-11"
      ],
      "basis": "Grounded against live origin/main (epyc-root@3f63ca3a5, epyc-orchestrator@ecc70ee5e, epyc-inference-research@520484fcb) and mapped to handoffs/active/kernel-champion-and-promotion.md."
    },
    {
      "scan_id": "SC-12",
      "source_ref": "intake-4968",
      "implementation_ref": "handoffs/active/quantization-and-low-bit.md (INF-80); kusuriya-labs/shelf (4968, 4969, 5029, 5030, MIT); FujitsuResearch/OneCompression (5047, MIT)",
      "mechanism": "Shelf EXL3-INT8 Unpack Oracle & Fujitsu OneComp QEP Quantization Screen",
      "consumer": "handoffs/active/quantization-and-low-bit.md",
      "application": "[non-inference] Offline CPU-only low-bit screens (`Cool-48T Nodes 2+3`, zero GPU): (a) derive an independent scalar + Zen 5 AVX-512 VNNI oracle for Shelf's MIT `EXL3-INT8` `mul24`/`0x00DCD12D` trellis-to-INT8 unpack (`intake-4968`, `5029`, `5030`), audit `kusuriya-labs/Qwen4-35B-A3B-EXL3-INT8` artifact/DFlash2 correspondence, and assess `gfx90a` wave64 INT8 MFMA tiling feasibility, and (b) run `FujitsuResearch/OneCompression` (`intake-5047`, MIT) QEP+GPTQ 4-bit g128 on `Qwen3-4B-Instruct-2507` CPU -> F16 GGUF -> `Q4_K_M` (matched imatrix) vs baseline `Q4_K_M` on `P-KLD-1` + `QUANT-LOOPCHK-1`",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261229-12"
      ],
      "basis": "Grounded against live origin/main (epyc-root@3f63ca3a5, epyc-orchestrator@ecc70ee5e, epyc-inference-research@520484fcb) and mapped to handoffs/active/quantization-and-low-bit.md."
    },
    {
      "scan_id": "SC-13",
      "source_ref": "intake-4964",
      "implementation_ref": "epyc-inference-research@520484fcb live Qwen3.5-VL / LightOnOCR vision path; Spatial PHOTON blog (4964)",
      "mechanism": "Spatial PHOTON Training-Free VLM Hierarchical Patch Grouping on Cool-48T Zen 5",
      "consumer": "handoffs/active/speech-and-multimodal.md",
      "application": "[non-inference] Prototype training-free Spatial PHOTON 2D near/far/relevance patch grouping (`intake-4964`, frozen weights, dense attention preserved as bit-reference oracle) on our live `Qwen3.5-VL` / `LightOnOCR` vision encoder running on Cool-48T Zen 5 AVX-512 (`epyc-inference-research@520484fcb`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261229-13"
      ],
      "basis": "Grounded against live origin/main (epyc-root@3f63ca3a5, epyc-orchestrator@ecc70ee5e, epyc-inference-research@520484fcb) and mapped to handoffs/active/speech-and-multimodal.md."
    },
    {
      "scan_id": "SC-14",
      "source_ref": "intake-5014",
      "implementation_ref": "epyc-inference-research@520484fcb INF-50 logs; experimental v14.2.1 MI210; DSpine2 (5014), H-Spec (5046), 2DSD (4988, 4989, 5038), TALA (4985-4987, 5037), Polyphase (4990, 5039)",
      "mechanism": "Speculative Decoding Diagnostics — DSpine2 SpecDiag, H-Spec KV Audit & 2DSD/TALA/Polyphase Oracles",
      "consumer": "handoffs/active/speculative-decoding.md",
      "application": "[non-inference] Zero-GPU diagnostic & oracle gating suite on Zen 5 (`Cool-48T Nodes 2+3`): (a) implement DSpine2 SpecDiag L3 prefix-retrieval distance (`>=4`-gram / fallback `3`-gram) + 7-rule first-rejection classifier (`intake-5014`) over existing `Qwen4-35B-A3B` MTP-1207 & DFlash2 logs (`>=64` prompts `>=8K`), (b) run `SqueezeAILab/2DSD` CPU pytest lossless CascadeVerify oracle (`intake-4989`, Apache-2.0) + Looped-Qwen3.8 v3.1 (`T=3,4`) early-loop argmax agreement predictor (`intake-4988`, GO threshold loop-1 `>=90%` or loop-2 `>=96%`), and (c) run `ddshif/TALA` `absorbed` vs `generate_reference` parity (`intake-5037`, Apache-2.0, `8/8` greedy parity, `abs(diff)<=1e-3`) + `Polyphase-770M` `K`-state vs `K=1` Zen 5 decode latency check (`intake-5039`, MIT, `<=1.15x`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261229-14"
      ],
      "basis": "Grounded against live origin/main (epyc-root@3f63ca3a5, epyc-orchestrator@ecc70ee5e, epyc-inference-research@520484fcb) and mapped to handoffs/active/speculative-decoding.md."
    },
    {
      "scan_id": "SC-15",
      "source_ref": "intake-5014",
      "implementation_ref": "epyc-inference-research@520484fcb INF-50 logs; experimental v14.2.1 MI210; DSpine2 (5014), H-Spec (5046), 2DSD (4988, 4989, 5038), TALA (4985-4987, 5037), Polyphase (4990, 5039)",
      "mechanism": "Speculative Decoding Diagnostics — DSpine2 SpecDiag, H-Spec KV Audit & 2DSD/TALA/Polyphase Oracles",
      "consumer": "handoffs/active/speculative-decoding.md",
      "application": "[inference] On experimental `llama.cpp` `v14.2.1` MI210 (GS-OFF, sealed `:8083` untouched): (a) measure `Qwen4-35B-A3B` DFlash2 vs MTP-1207 acceptance across `8K–64K` repo/RAG prompts binned by SpecDiag L3 distance plus drafter HBM curve (`intake-5014`), and (b) measure `Qwen3.8-27B Q8_0` + `DFlash2-Q8_0` drafter-vs-target KV bytes/token and per-step drafter KV-write share at `-np 1/4/8` (`intake-5046`, H-Spec diagnostic)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261229-15"
      ],
      "basis": "Grounded against live origin/main (epyc-root@3f63ca3a5, epyc-orchestrator@ecc70ee5e, epyc-inference-research@520484fcb) and mapped to handoffs/active/speculative-decoding.md."
    },
    {
      "scan_id": "SC-16",
      "source_ref": "intake-4994",
      "implementation_ref": "epyc-orchestrator@ecc70ee5e src/routing/ & diagnostic streams; jicheng9617/sla-ucb@d68ff175 (4994, 5023); brown-db/vectraflow-d (5003, 5004, MIT)",
      "mechanism": "SLA-UCB Default-OFF Shadow Router & VectraFlow-D Standing Decision-Stream Contract",
      "consumer": "handoffs/active/routing-program.md",
      "application": "[non-inference] In `epyc-orchestrator@ecc70ee5e` (`src/routing/`): (a) port `jicheng9617/sla-ucb@d68ff175` (`intake-4994`, `5023`: shared-$V^{-1}$ Sherman-Morrison ridge heads for quality, on-time, token cost, reliability; LCB floors / UCB ceilings; safe fallback) as a default-OFF shadow scorer replaying logged role routes, and (b) specify a fail-closed typed-decision Jev adapter & advisory standing-filter shadow monitor contract (`intake-5003`, `5004`, `brown-db/vectraflow-d`, MIT) over archived orchestrator diagnostic streams (preserving explicit-role/vision/long-context guards)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261229-16"
      ],
      "basis": "Grounded against live origin/main (epyc-root@3f63ca3a5, epyc-orchestrator@ecc70ee5e, epyc-inference-research@520484fcb) and mapped to handoffs/active/routing-program.md."
    },
    {
      "scan_id": "SC-17",
      "source_ref": "intake-4995",
      "implementation_ref": "epyc-orchestrator@ecc70ee5e memdelta_controlled_matrix.py; ProvSight/ProvGauge@5fb7ffa3 (4995, 5024, Apache-2.0)",
      "mechanism": "ProvGauge Total-Token-Equalized Memory Evaluation & Multi-Provider Grader Audit",
      "consumer": "handoffs/active/memory-program.md",
      "application": "[non-inference] Upgrade `epyc-orchestrator@ecc70ee5e` `memdelta_controlled_matrix.py` with `ProvSight/ProvGauge@5fb7ffa3` (`intake-4995`, `5024`, Apache-2.0) audit tiers: `closed_book` Wilson regime label, `random`, `BM25` (`k1=1.2, b=0.75`) and `doc_order` baselines matched at exact per-question reader-tokenizer evidence-token budget, **total-token-amortized ingest tier** (charging extraction/summarization tokens!), exact McNemar + paired score interval + Holm 5-pt margin decision rule, and multi-provider Grader Audit panel (`kappa` + per-arm disagreement table)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261229-17"
      ],
      "basis": "Grounded against live origin/main (epyc-root@3f63ca3a5, epyc-orchestrator@ecc70ee5e, epyc-inference-research@520484fcb) and mapped to handoffs/active/memory-program.md."
    },
    {
      "scan_id": "SC-18",
      "source_ref": "intake-4996",
      "implementation_ref": "epyc-orchestrator@ecc70ee5e eval-tower, autopilot, SQLiteSessionStore, SWARM-RELAY-DOV; benchrel (4996, 5040, 5049, MIT), RSI-Galaxy (4997), Trinity (4998, 5041, MIT), msgboard (5002, Apache-2.0), s3 (5015), INLINE-1 (5018)",
      "mechanism": "benchrel Reliability Gates, RSI-Galaxy/Trinity Harness Evolution, msgboard Relay & s3/Cache Audits",
      "consumer": "handoffs/active/eval-tower-program.md",
      "application": "[non-inference] Port `benchrel` exact closed-form reliability decomposition (`intake-4996`, `5040`, `5049`, `hardy-education/benchmark_reliability`, MIT: status-preserving balanced REML / incomplete-matrix dispatch, cohort-specific reliability curves, and coverage-constrained binary $\\lambda^\\star_6$ + signed item-rest subset selector with strict population separation between selection & holdout) into `epyc-orchestrator@ecc70ee5e` AutoPilot/AutoKernel keep-or-revert diagnostics",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261229-18"
      ],
      "basis": "Grounded against live origin/main (epyc-root@3f63ca3a5, epyc-orchestrator@ecc70ee5e, epyc-inference-research@520484fcb) and mapped to handoffs/active/eval-tower-program.md."
    },
    {
      "scan_id": "SC-19",
      "source_ref": "intake-4997",
      "implementation_ref": "epyc-orchestrator@ecc70ee5e eval-tower, autopilot, SQLiteSessionStore, SWARM-RELAY-DOV; benchrel (4996, 5040, 5049, MIT), RSI-Galaxy (4997), Trinity (4998, 5041, MIT), msgboard (5002, Apache-2.0), s3 (5015), INLINE-1 (5018)",
      "mechanism": "benchrel Reliability Gates, RSI-Galaxy/Trinity Harness Evolution, msgboard Relay & s3/Cache Audits",
      "consumer": "handoffs/active/autopilot-program.md",
      "application": "[non-inference] Consolidate 4 bounded pure-CPU orchestrator primitives in `epyc-orchestrator@ecc70ee5e`: (a) RSI-Galaxy 5-module (`Prompt`/`Plan`/`Tool`/`Memory`/`Compact`) selective mutation interface (`intake-4997`) + Trinity capability-card compatible skill-bank routing & selective parent inheritance (`intake-4998`, `5041`, MIT), (b) `huggingface/msgboard` (`intake-5002`, Apache-2.0) single-writer SQLite commit-before-ack + idempotent `request_id` dedup + cursor resume wired into `SQLiteSessionStore` / `SWARM-RELAY-DOV`, (c) `s^3` (`intake-5015`) delegation overlap `(V-U)/V` vs budget-matched best-of-N audit over `>=50` logged delegation traces, and (d) hierarchical request-hit vs token-hit cache-denominator & failure-epoch telemetry (`intake-5018`, External Content Quarantine)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261229-19"
      ],
      "basis": "Grounded against live origin/main (epyc-root@3f63ca3a5, epyc-orchestrator@ecc70ee5e, epyc-inference-research@520484fcb) and mapped to handoffs/active/autopilot-program.md."
    },
    {
      "scan_id": "SC-20",
      "source_ref": "intake-5006",
      "implementation_ref": "epyc-orchestrator@ecc70ee5e SkillBank admission & host security; NVIDIA/SkillSpector (5006, Apache-2.0) & NVIDIA/skills (5045); Alderson (intake-4604, Apache-2.0); cyber-jev-bench MITNC-1.0 firewall (5005, D1)",
      "mechanism": "SkillSpector Pre-Install SkillBank Admission Gate & Independently Authored Alert-Only Host Defense Replay",
      "consumer": "handoffs/active/stack-lifecycle-program.md",
      "application": "[non-inference] (a) Integrate `NVIDIA/SkillSpector` (`intake-5006`, Apache-2.0, 71 vulnerability patterns / 17 categories) + `NVIDIA/skills` (`intake-5045`) content-digest, signed/unsigned inventory, and skill-card admission checks into `epyc-orchestrator@ecc70ee5e` SkillBank pre-install gate (fail-closed on malformed/stale artifacts), and (b) build an **independently authored** 7-domain alert-only defensive host-monitoring replay comparing `Alderson` (`intake-4604`, Apache-2.0) on held-out HTTP/log fixtures before any blocking (**STRICT `MITNC-1.0` FIREWALL `D1`**: ZERO code, rules, or dataset items copied from `inclusionAI/cyber-jev-bench` `intake-5005`!)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261229-20"
      ],
      "basis": "Grounded against live origin/main (epyc-root@3f63ca3a5, epyc-orchestrator@ecc70ee5e, epyc-inference-research@520484fcb) and mapped to handoffs/active/stack-lifecycle-program.md."
    },
    {
      "scan_id": "SC-21",
      "source_ref": "intake-4999",
      "implementation_ref": "epyc-orchestrator@ecc70ee5e ms.search/ms.expand & E-2/E-4 harness; occ-ai/OCC-4B-GGUF (4999-5001, Apache-2.0); harness-hub/Qwen4-35B-A3B-dsh-adapted-GGUF (5012, 5013, 5044, Apache-2.0)",
      "mechanism": "Zero-CU Local Released GGUF Screens — OCC-4B-GGUF & Qwen4-35B-A3B-dsh-adapted-GGUF",
      "consumer": "handoffs/active/context-and-token-economy.md",
      "application": "[inference] Zero-CU local GGUF screens on MI210 (`v14.2.1` GS-OFF) & Cool-48T Nodes 2+3 using released Apache-2.0 artifacts: (a) `occ-ai/OCC-4B-GGUF` (`2.59 GB` IQ4_XS vs Q8_0, `intake-4999`, `5000`, `5001`) on `ms.search`/`ms.expand` 24-dev + 24-heldout multi-hop trace navigation & Qwen tool-template conformance vs `Qwen3.5-4B`, and (b) offline-merged `harness-hub/Qwen4-35B-A3B-dsh-adapted-GGUF` Q8_0 (`intake-5012`, `5013`, `5044`) vs base `Qwen4-35B-A3B` Q8_0 across `low`/`high`/`xhigh` × 3 fresh token caps using `E-2`/`E-4` all-attempt & common-success denominators (keeping own-harness RL blocked per `HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO -8.00 pp`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261229-21"
      ],
      "basis": "Grounded against live origin/main (epyc-root@3f63ca3a5, epyc-orchestrator@ecc70ee5e, epyc-inference-research@520484fcb) and mapped to handoffs/active/context-and-token-economy.md."
    },
    {
      "scan_id": "SC-22",
      "source_ref": "intake-5010",
      "implementation_ref": "handoffs/active/colab-training-program.md (INF-89, COLAB-DS41F-1214-DFLASH2-DRAFTER-1); TorchSpec v2 (5010, 5043, MIT); TILDA (5011)",
      "mechanism": "Dec-8-Approved Colab S4 Pilots (<=8 G4-h / <=100 CU Total): TorchSpec v2 DFlash2 Replay & TILDA 4B Self-Distillation",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "[inference] Execute a Dec-8-approved **`<=3 G4-h` (`<=38 CU`)** Colab S4 pilot validating `TorchSpec v2` (`intake-5010`, `5043`, MIT; update to `intake-4856`) capture-once hidden-state replay + epoch-specific anchor resampling (`anchors.py` adjacent-supervision eligibility, wrapped-rank ordering fix, dense vs strided schedules over immutable target hidden states, and Drive interrupt-resume smoke) for our paused `DS41F-1214` / `Qwen4` DFlash2 drafter (`COLAB-DS41F-1214-DFLASH2-DRAFTER-1`), plus Zen 5 SMG token-ID/loss-mask parity check",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261229-22"
      ],
      "basis": "Grounded against live origin/main (epyc-root@3f63ca3a5, epyc-orchestrator@ecc70ee5e, epyc-inference-research@520484fcb) and mapped to handoffs/active/colab-training-program.md."
    },
    {
      "scan_id": "SC-23",
      "source_ref": "intake-5011",
      "implementation_ref": "handoffs/active/colab-training-program.md (INF-89, COLAB-DS41F-1214-DFLASH2-DRAFTER-1); TorchSpec v2 (5010, 5043, MIT); TILDA (5011)",
      "mechanism": "Dec-8-Approved Colab S4 Pilots (<=8 G4-h / <=100 CU Total): TorchSpec v2 DFlash2 Replay & TILDA 4B Self-Distillation",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "[inference] Execute a Dec-8-approved **`<=5 G4-h` (`<=62 CU`)** two-seed Colab S4 pilot comparing `TILDA` (`logaddexp` arithmetic mixture of reference & prompted-teacher probabilities, `intake-5011`) against `SDPO` ($\\lambda=1$) and `GRPO` on `Qwen3-4B-Thinking-2507` with shared sampling/external verifier, disjoint train/selection/150-item held-out splits, and periodic Drive checkpoints (`INF-89`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261229-23"
      ],
      "basis": "Grounded against live origin/main (epyc-root@3f63ca3a5, epyc-orchestrator@ecc70ee5e, epyc-inference-research@520484fcb) and mapped to handoffs/active/colab-training-program.md."
    },
    {
      "scan_id": "SC-24",
      "source_ref": "intake-5014",
      "implementation_ref": "handoffs/active/colab-training-program.md; DSpine2 (5014), H-Spec (5046), RSI-Galaxy (4997), s3 (5015, 5016), Skill2Env (4903, 4904), Qwen4-dsh (5012, 5044)",
      "mechanism": "Monitor trigger-gated Colab pilots at 0.00 CU: DSpine2/H-Spec (<=4 G4-h), RSI-Galaxy SFT (<=3-4 G4-h), s3 swarm RL (<=2 ",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "M1",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-261229-24"
      ],
      "basis": "Held strictly at 0.00 CU in M1 until local P9/P12 gates or permissive code release clear."
    },
    {
      "scan_id": "SC-25",
      "source_ref": "intake-4992",
      "implementation_ref": "v14.2.1@afb3717a1 (EIR@520484fcb); llama.cpp PR #34469 (fb89eb9, 4992) + issue #36076; PR #35007 (5025)",
      "mechanism": "Monitor llama.cpp #34469 (--swa-full swa_keep_all) pending SWA role promotion & issue #36076, and #35007 single-device d",
      "consumer": "handoffs/active/kv-cache-program.md",
      "application": "M2",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-261229-25"
      ],
      "basis": "Monitored in M2; avoids unnecessary llama.cpp patch surface."
    },
    {
      "scan_id": "SC-26",
      "source_ref": "intake-4983",
      "implementation_ref": "vllm-sr/mobius-1 (4983); semantic-router #10366 (5020)",
      "mechanism": "Monitor MOBIUS-1 30B selective verifier and multimodal/extension decision heads pending P1 Flash ROCm 6.2 parity and v5 ",
      "consumer": "handoffs/active/routing-program.md",
      "application": "M3",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-261229-26"
      ],
      "basis": "Monitored in M3; sequenced behind P1 text parity."
    },
    {
      "scan_id": "SC-27",
      "source_ref": "intake-4988",
      "implementation_ref": "2DSD (4988, 4989, 5038); TALA (4985, 4986, 5037); Polyphase (4990, 5039); Shelf (4969, 5030)",
      "mechanism": "Monitor MI210 GPU execution of 2DSD Ouro/Dory, TALA 450M BW, Polyphase 140M, and Shelf persistent device loop pending P7",
      "consumer": "handoffs/active/speculative-decoding.md",
      "application": "M4",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-261229-27"
      ],
      "basis": "Monitored in M4; avoids premature GPU work before CPU oracles pass."
    },
    {
      "scan_id": "SC-28",
      "source_ref": "intake-4978",
      "implementation_ref": "US20260203103A1 (4978); Nested-MoE (re-encounter intake-4584/4585); Shelf PLE (5029)",
      "mechanism": "Monitor NVIDIA US20260203103A1 domain-grouped MoE batching, Nested-MoE released lossy routing-tier checkpoints (4584/458",
      "consumer": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "application": "M5",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-261229-28"
      ],
      "basis": "Monitored in M5; gated on P4 expert-union telemetry and routing-tier demand."
    },
    {
      "scan_id": "SC-29",
      "source_ref": "intake-5008",
      "implementation_ref": "MIRAGE (5008, 5009); Hessian interatomic potentials (5017)",
      "mechanism": "Monitor low-priority geometry/molecular literature (MIRAGE 5008/5009 & Hessian interatomic potentials 5017) at 0.00 CU.",
      "consumer": "handoffs/active/speech-and-multimodal.md",
      "application": "M6",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-261229-29"
      ],
      "basis": "Monitored at 0.00 CU in M6 pending explicit operator geometry or chemistry consumer."
    },
    {
      "scan_id": "SC-30",
      "source_ref": "intake-4982",
      "implementation_ref": "intake-4048 (cuda-xray), 1801 (semantic-router), 4604 (alderson), 4432..4434 (neuralsplice/v1.0.0), 4728/4729 (LoopedWSP — reliable agent skill loops), 4584/4585 (Nested-MoE — quality-vs-speed routing tier), 4856 (torchSpec), 4903/4904 (Skill2Env — keep paper 150-step/+9.0 pt figures & note S2E-LITE 50/50 pass), 4929 (INLINE-2 MiniMax Bunny)",
      "mechanism": "Record all 13 exact KB re-encounters and Daniele's attached notes on existing entries (4048, 1801, 4604, 4432..4434, 472",
      "consumer": "handoffs/active/routing-program.md",
      "application": "K1",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-261229-30"
      ],
      "basis": "Knowledge-only re-encounter ledger K1 preserving deduplicated KB and operator annotations."
    },
    {
      "scan_id": "SC-31",
      "source_ref": "intake-4966",
      "implementation_ref": "intake-4999..5001 (108 KB anchored OCC-4B model card/GGUF/repo); intake-4966 (anomalyco/blood, MIT)",
      "mechanism": "Record unanchored OCC_Technical_Report.pdf fallback custody (covered by 108 KB anchored 4999-5001) and pre-alpha anomaly",
      "consumer": "handoffs/active/stack-lifecycle-program.md",
      "application": "K2",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-261229-31"
      ],
      "basis": "Knowledge-only custody receipt K2."
    },
    {
      "scan_id": "SC-32",
      "source_ref": "intake-4973",
      "implementation_ref": "epyc-root@3f63ca3a5 & epyc-orchestrator@ecc70ee5e",
      "mechanism": "Decline all code, assembly, kernel, test, or dataset reuse from non-claude licensed repos (alesha-pro/llm.asm 4973/4974/",
      "consumer": "handoffs/active/stack-lifecycle-program.md",
      "application": "decline: incompatible non-claude license firewall and viral copyleft terms; clean-room behavioral specs isolated in p6 and p13",
      "disposition": "declined",
      "ledger_ids": [
        "RI-261229-32"
      ],
      "basis": "Explicit license-firewall decline D1; zero code or item reuse."
    },
    {
      "scan_id": "SC-33",
      "source_ref": "intake-4980",
      "implementation_ref": "epyc-root@3f63ca3a5 & epyc-orchestrator@ecc70ee5e",
      "mechanism": "Decline direct dependency on Blackwell CuTe/PTX kernels (Sleek 4980), RDNA4 gfx1201/ROCm 10.2 binaries (Shelf 4968/4969)",
      "consumer": "handoffs/active/stack-lifecycle-program.md",
      "application": "decline: non-transferable foreign target isa or immature compiler dependency; all portable algorithms extracted into p1 through p9",
      "disposition": "declined",
      "ledger_ids": [
        "RI-261229-33"
      ],
      "basis": "Explicit hardware/toolchain dependency decline D2."
    },
    {
      "scan_id": "SC-34",
      "source_ref": "intake-4962",
      "implementation_ref": "epyc-root@3f63ca3a5 & epyc-orchestrator@ecc70ee5e",
      "mechanism": "Decline llama.cpp disk-backed O_DIRECT MoE tier for DS41F (4962), KVzip reconstruction scorer as HAPC base (4993), and r",
      "consumer": "handoffs/active/stack-lifecycle-program.md",
      "application": "decline: host 1.13 tb ddr5 holds 765.6 gib ds41f experts completely in ram, kvzip reconstruction adds prefill latency, and tala/polyphase require pretraining",
      "disposition": "declined",
      "ledger_ids": [
        "RI-261229-34"
      ],
      "basis": "Explicit architecture & host-capacity decline D3."
    },
    {
      "scan_id": "SC-35",
      "source_ref": "intake-5017",
      "implementation_ref": "epyc-root@3f63ca3a5 & epyc-orchestrator@ecc70ee5e",
      "mechanism": "Decline Colab GPU spend (0 G4-h) on molecular Hessian potentials (5017), decline treating unverified screenshot cache cl",
      "consumer": "handoffs/active/stack-lifecycle-program.md",
      "application": "decline: out of llm serving scope, external content quarantine on unverified screenshot claims, and active local harness-adapter no-go gate",
      "disposition": "declined",
      "ledger_ids": [
        "RI-261229-35"
      ],
      "basis": "Explicit scope, quarantine, and empirical-gate decline D4."
    },
    {
      "scan_id": "SC-36",
      "source_ref": "intake-4994",
      "implementation_ref": "epyc-root@3f63ca3a5 & epyc-orchestrator@ecc70ee5e",
      "mechanism": "Decline time-average primal-dual virtual-queue routing (4994) and root-privileged cross-process live memory weight mutat",
      "consumer": "handoffs/active/stack-lifecycle-program.md",
      "application": "decline: fails per-request outcome constraints versus constrained bandit baseline and violates production process-isolation security boundary",
      "disposition": "declined",
      "ledger_ids": [
        "RI-261229-36"
      ],
      "basis": "Explicit algorithmic & security-boundary decline D5."
    }
  ],
  "actionable_additions": [
    {
      "ledger_id": "RI-261229-01",
      "source": "intake-4982",
      "action": "[inference] Pin `vllm-sr/mobius-1-flash` BF16 (`15.7 GiB`) and `mobius-1-flash-INT4` (`6.4 GiB`, group-32 packing, `intake-4982`, `5019`, `5020`, Apache-2.0), verify PyTorch ROCm 6.2 `gfx90a` operator parity against CPU FP32 across `32` frozen text/question fixtures (single input read + `layers 5-16` looped twice with FP32 half-step readout), and run a **4-arm paired comparison against BOTH live GPU[0] decision models** (`launch_manifest.yaml` `15.33 GiB` combined): **(A1)** `:8198` `KnowLine-4B` DM-LoRA v5 (`5.06 GiB`, `30.8 ms` warm, `eo@69ca1fc30` `dm_fast_worker_gate=0.95`), **(A2)** `:8197` `elephant-1-decision.Q8_0` (`10.27 GiB`, `32.7 ms` warm, domain/`K<=4`/multi-step chain decider), **(B)** zero-shot `MOBIUS-1 Flash` (BF16 & INT4), and **(C)** custom DM-LoRA-adapted `MOBIUS-1 Flash` from `COLAB-MOBIUS-FLASH-DMLORA-V5-1`, evaluated across `TD-16`, `TD-17`, `TD-19` (`known`/abstention/ECE), `60-QID T4` holdout, and `td_dm_single_fact_sensitivity_v1.json` (`400` pairs + `400` inert controls) to decide across 4 topologies (replace `:8197`, replace `:8198`, consolidate BOTH into 1 `6.4 GiB` INT4 server via frozen-core LoRA non-interference reclaiming `~8.9 GiB` VRAM, or cross-model actor-critic pairing)",
      "terminal_mapping": "P1 / MOBIUS-FLASH-ROCM62-AND-V5-PAIRED-1"
    },
    {
      "ledger_id": "RI-261229-02",
      "source": "intake-5020",
      "action": "[inference] Execute a Dec-8-approved **`<=1.5 G4-h` (`<=18 CU`)** Colab S4 pilot training a custom `DM-LoRA` adapter (`r=16, alpha=32`, following MOBIUS's frozen-core LoRA extension architecture in `semantic-router #10366`, `intake-4982`, `5020`, Apache-2.0) on `vllm-sr/mobius-1-flash` (`15.7 GiB` BF16) using our existing leak-free `/mnt/raid0/llm/artifacts/dm_lora_v5_train/` dataset (`EIR@aa89d0527`, `4/4 SHA256SUMS OK`: `2,637` train / `437` val / `80` `post_specialist` hardneg_val rows across `pre_routing`, `fast_worker_gate`, `post_frontdoor`, `post_specialist`; `0/60` T4 holdout overlap, `0/1200` sensitivity overlap), mapping discrete edge labels directly to MOBIUS's `Choice`/`Yes-No` readout-head cross-entropy (preceded by a 2-min gradient/determinism smoke, plus per-edge temperature calibration on `val` only) AND verifying frozen-core non-interference on `TD-16`/`TD-17` when the adapter is toggled OFF (confirming one instance can serve both `:8197` domain/chain and `:8198` transition roles!)",
      "terminal_mapping": "P1 / COLAB-MOBIUS-FLASH-DMLORA-V5-1"
    },
    {
      "ledger_id": "RI-261229-03",
      "source": "intake-5020",
      "action": "[non-inference] Author a fail-closed GGUF metadata, converter, and graph-execution specification in `epyc-inference-research@520484fcb` (grounded in `semantic-router` `#10366`/`#10372`, `intake-5020`, `5021`, `4984`) covering explicit 3-block half-step recurrence, per-pass state isolation, bidirectional branch masks, optional LoRA adapter attachment, and zero-decode answer-code readout for both `gfx90a` and Zen 5 CPU (refusing silently unlooped loads)",
      "terminal_mapping": "P1 / MOBIUS-FLASH-LLAMACPP-LOOP-CONTRACT-1"
    },
    {
      "ledger_id": "RI-261229-04",
      "source": "intake-4993",
      "action": "[non-inference] Grounded on live `v14.2.1@afb3717a1` (where `KVC-GATESIGHT-HIPGRAPH-SAFE-CAPTURE-1` CLOSED at `106.91 t/s` GS-ON, `512/512` parity, `60/60 @ keep=0.5` on `:8083` `Qwen3.8-27B`, `EIR@520484fcb`, `eo@ecc70ee5e`, while `KVC-GATESIGHT-QWEN4-ESTIMATOR-1` was DROPPED at `keep=0.5` `44/60`): extend `epyc-inference-research@520484fcb` KV-compaction offline harnesses (`ea_pool_60items` & `NEW-16` ChunkKV/SnapKV CPU harness on Cool-48T Nodes 2+3) with training-free HAPC (`intake-4993`, `5022`, `lili1501/hapc-reserach@be32d1e2`: 5 Appendix-A generic probe questions, rank-normalized 50/50 probe-attention blend, rare-section protection, same-total per-head allocation) and HLA distance-bucket KLD attribution (`intake-5048`: `1-31`, `32-127`, `128-1023`, `>=1024` plus exact recent-window `W=32/128` arm) targeting the two remaining open compaction frontiers — **Qwen4-35B-A3B (`:8070`) at `keep=0.5`** and **`Qwen3.8-27B` at `keep=0.3`**",
      "terminal_mapping": "P2 / KVC-HAPC-AND-HLA-WINDOW-REPLAY-1"
    },
    {
      "ledger_id": "RI-261229-05",
      "source": "intake-4991",
      "action": "[inference] Backport upstream `llama.cpp` PR `#35898` (`25c79c8`, `is_other` outgoing-slot prompt-cache save `lcp < last_user_end && lost >= 256`, `intake-4991`, MIT) **together with** companion PR `#34873` (`intake-5027`, protect selected restore entry from eviction during save + strict RAM cap + disk-cache persistence hook) onto experimental `llama.cpp` (`tools/server/server-context.cpp`), adding `test_prompt_cache_save_keeps_the_state_to_restore`",
      "terminal_mapping": "P3 / KV-PROMPTCACHE-SAVE-AND-KEEP-RESTORE-1"
    },
    {
      "ledger_id": "RI-261229-06",
      "source": "intake-4961",
      "action": "[non-inference] Extend `epyc-inference-research@520484fcb` DS41F/Q38FN `moe_cache` trace replay (`taskset -c 20-23`, zero SSD tier since `1.13 TB` DDR5 holds `765.6 GiB` experts) with: (a) H-OPT Belady OPT & Perfect H-OPT (`H=1..3`) eviction + rejected-draft expert-set overlap on INF-50 spec traces (`intake-4961`), (b) Playbook/Maya PR `#1068` (`intake-4975`, `5031`, `5050`, MIT) under-load CPU-cold vs `<=512 MiB` NPS4 node-local pinned-GPU-hot miss-cost model & global exactly-once ownership checks (`intake-4962`, `5026`), and (c) Basalt PR `#5179` (`intake-4977`, `5032`, `5051`, MIT) default-OFF fixed-denominator share/gap tail suppression + separate original-demand vs accepted-row-only cache learning (and expert-union-per-verify-window telemetry from `intake-4978`)",
      "terminal_mapping": "P4 / DS41F-HOPT-BELADY-AND-MAYA-REPLAY-1"
    },
    {
      "ledger_id": "RI-261229-07",
      "source": "intake-4963",
      "action": "[inference] (a) Cherry-pick upstream `llama.cpp` PR `#35105` (`8fac5f1`, skip `src1` activation conversion for `-1` inactive `MUL_MAT_ID` rows, `intake-4963`, MIT) onto experimental `llama.cpp` and A/B on Cool-48T Nodes 2+3 hybrid `-ncmoe` / CPU-share serving, and (b) port H-OPT AIMD prefetch transfer budget `b=floor(s*W/c)` (`s0=0.95`, `x0.8` on overrun, `+0.01`, floor `0.2`, `intake-4961`) + `<=512 MiB` NPS4 node-local `hipHostMalloc` staging chunks (`intake-4962`, `5026`) into experimental MI210 `moe-cache` prefetch (GS-OFF)",
      "terminal_mapping": "P4 / CPU-MMID-INACTIVE-SKIP-AND-AIMD-PREFETCH-1"
    },
    {
      "ledger_id": "RI-261229-08",
      "source": "intake-4967",
      "action": "[non-inference] Upgrade AutoKernel / INF-82 runner & acceptance contracts in `epyc-inference-research@520484fcb` using `cuda-xray@17c1d2f5` (`intake-4967`, `5028`, MIT; update to `intake-4048`), `ColabFold-CUDA` (`intake-4981`, BEER-WARE), and `Tundra` `167c53d1`/`707f71c9` (`intake-4972`, `5034`, MIT): add typed FP KL (`0.001`) vs exact-integer parity separation, non-promoting `SALVAGE_CANDIDATE` retention, separate `CONTROL_VARIANCE` precedence ahead of paired inference, window-bound telemetry + application-wall receipts, fixed scientific held-back oracles, distinct product/engine/binary provenance digests, and batch-invariant hidden/residual/Q8-tail contraction tests across `T=2,3,4,6,7,8,15,16`",
      "terminal_mapping": "P5 / AK-XRAY-SALVAGE-AND-INVARIANCE-GATES-1"
    },
    {
      "ledger_id": "RI-261229-09",
      "source": "intake-4979",
      "action": "[inference] On experimental `llama.cpp` `gfx90a` branch (sealed `v14.2.1` untouched): (a) test Sleek `v0.2.3` (`intake-4979`, `5033`, BSD-3) GDN forward-recurrence value-tile halving (`bv_tile 32->16` pushing grid CTAs `>104` CUs at `VGPR<=64`) plus shape-gated `M=1..16` MMVQ vs split-K/stream-K MMQ crossover (`intake-4979`), and (b) calibrate Tundra `v0.2.0` (`intake-4970`, `4971`, MIT) measured `f16`/`q8_0`/`q4_0` KV admission bytes at `32K`/`64K` (`np=1/4`) plus asymmetric gate/up quant layout dispatch on `gfx90a` wave64 & Cool-48T Zen 5",
      "terminal_mapping": "P5 / V142-SLEEK-GDN-TILE-AND-TUNDRA-KV-AB-1"
    },
    {
      "ledger_id": "RI-261229-10",
      "source": "intake-4965",
      "action": "[non-inference] **STRICT `MITNC-1.0` CLEAN-ROOM FIREWALL (`D1`, ZERO `alesha-pro/llm.asm` code/assembly/test reuse!):** (a) independently specify a native-ggml complete hybrid recovery-unit checkpoint contract (GDN conv/recurrent + QSA indexer + PLE rings + rendered shared-head prompt identity + `llama.blood` PR `#14` atomic model/token/ABI-bound restart-cache identity, `intake-4973`, `5035`, `5036`), and (b) implement a Zen 5 AVX-512 Cool-48T prototype & HTTP attribution replay for `llama.blood` (`intake-4965`, MIT) grouping `<=8` concurrent agent query rows to read shared-prefix KV & dequantized weights once with private-tail online-softmax merge (using deterministic service-replay test fixtures from `intake-4966`)",
      "terminal_mapping": "P6 / KV-BLOOD-SHARED-PREFIX-AND-HYBRID-CKPT-SPEC-1"
    },
    {
      "ledger_id": "RI-261229-11",
      "source": "intake-4965",
      "action": "[inference] On experimental `llama.cpp` `gfx90a` branch (sealed `v14.2.1` untouched; **STRICT `MITNC-1.0` CLEAN-ROOM FIREWALL `D1`** on `intake-4974`/`5035`): (a) prototype `llama.blood` (`intake-4965`, MIT) `gfx90a` wave64 grouped shared-prefix KV attention (`<=8` agent query rows per workgroup, single shared-KV & weight read + private-suffix online-softmax merge), and (b) trace independent multi-token utility kernel launch overhead on `gfx90a` and prototype clean-room native-ggml 2D affine-stride utility coalescing (with serial fallback for stateful ops) ONLY if trace shows `>=3%` launch overhead",
      "terminal_mapping": "P6 / V142-BLOOD-SHARED-KV-AND-2D-UTILITY-HIP-1"
    },
    {
      "ledger_id": "RI-261229-12",
      "source": "intake-4968",
      "action": "[non-inference] Offline CPU-only low-bit screens (`Cool-48T Nodes 2+3`, zero GPU): (a) derive an independent scalar + Zen 5 AVX-512 VNNI oracle for Shelf's MIT `EXL3-INT8` `mul24`/`0x00DCD12D` trellis-to-INT8 unpack (`intake-4968`, `5029`, `5030`), audit `kusuriya-labs/Qwen4-35B-A3B-EXL3-INT8` artifact/DFlash2 correspondence, and assess `gfx90a` wave64 INT8 MFMA tiling feasibility, and (b) run `FujitsuResearch/OneCompression` (`intake-5047`, MIT) QEP+GPTQ 4-bit g128 on `Qwen3-4B-Instruct-2507` CPU -> F16 GGUF -> `Q4_K_M` (matched imatrix) vs baseline `Q4_K_M` on `P-KLD-1` + `QUANT-LOOPCHK-1`",
      "terminal_mapping": "P7 / QUANT-SHELF-INT8-AND-ONECOMP-QEP-SCREEN-1"
    },
    {
      "ledger_id": "RI-261229-13",
      "source": "intake-4964",
      "action": "[non-inference] Prototype training-free Spatial PHOTON 2D near/far/relevance patch grouping (`intake-4964`, frozen weights, dense attention preserved as bit-reference oracle) on our live `Qwen3.5-VL` / `LightOnOCR` vision encoder running on Cool-48T Zen 5 AVX-512 (`epyc-inference-research@520484fcb`)",
      "terminal_mapping": "P8 / VLM-SPATIAL-PHOTON-PATCH-GROUPING-1"
    },
    {
      "ledger_id": "RI-261229-14",
      "source": "intake-5014",
      "action": "[non-inference] Zero-GPU diagnostic & oracle gating suite on Zen 5 (`Cool-48T Nodes 2+3`): (a) implement DSpine2 SpecDiag L3 prefix-retrieval distance (`>=4`-gram / fallback `3`-gram) + 7-rule first-rejection classifier (`intake-5014`) over existing `Qwen4-35B-A3B` MTP-1207 & DFlash2 logs (`>=64` prompts `>=8K`), (b) run `SqueezeAILab/2DSD` CPU pytest lossless CascadeVerify oracle (`intake-4989`, Apache-2.0) + Looped-Qwen3.8 v3.1 (`T=3,4`) early-loop argmax agreement predictor (`intake-4988`, GO threshold loop-1 `>=90%` or loop-2 `>=96%`), and (c) run `ddshif/TALA` `absorbed` vs `generate_reference` parity (`intake-5037`, Apache-2.0, `8/8` greedy parity, `abs(diff)<=1e-3`) + `Polyphase-770M` `K`-state vs `K=1` Zen 5 decode latency check (`intake-5039`, MIT, `<=1.15x`)",
      "terminal_mapping": "P9 / SPEC-DSPINE2-SPECDIAG-AND-2DSD-ORACLE-1"
    },
    {
      "ledger_id": "RI-261229-15",
      "source": "intake-5014",
      "action": "[inference] On experimental `llama.cpp` `v14.2.1` MI210 (GS-OFF, sealed `:8083` untouched): (a) measure `Qwen4-35B-A3B` DFlash2 vs MTP-1207 acceptance across `8K–64K` repo/RAG prompts binned by SpecDiag L3 distance plus drafter HBM curve (`intake-5014`), and (b) measure `Qwen3.8-27B Q8_0` + `DFlash2-Q8_0` drafter-vs-target KV bytes/token and per-step drafter KV-write share at `-np 1/4/8` (`intake-5046`, H-Spec diagnostic)",
      "terminal_mapping": "P9 / SPEC-QWEN4-RETRIEVAL-CLIFF-AND-HSPEC-AUDIT-1"
    },
    {
      "ledger_id": "RI-261229-16",
      "source": "intake-4994",
      "action": "[non-inference] In `epyc-orchestrator@ecc70ee5e` (`src/routing/`): (a) port `jicheng9617/sla-ucb@d68ff175` (`intake-4994`, `5023`: shared-$V^{-1}$ Sherman-Morrison ridge heads for quality, on-time, token cost, reliability; LCB floors / UCB ceilings; safe fallback) as a default-OFF shadow scorer replaying logged role routes, and (b) specify a fail-closed typed-decision Jev adapter & advisory standing-filter shadow monitor contract (`intake-5003`, `5004`, `brown-db/vectraflow-d`, MIT) over archived orchestrator diagnostic streams (preserving explicit-role/vision/long-context guards)",
      "terminal_mapping": "P10 / RTG-SLAUCB-SHADOW-AND-VECTRAFLOW-CONTRACT-1"
    },
    {
      "ledger_id": "RI-261229-17",
      "source": "intake-4995",
      "action": "[non-inference] Upgrade `epyc-orchestrator@ecc70ee5e` `memdelta_controlled_matrix.py` with `ProvSight/ProvGauge@5fb7ffa3` (`intake-4995`, `5024`, Apache-2.0) audit tiers: `closed_book` Wilson regime label, `random`, `BM25` (`k1=1.2, b=0.75`) and `doc_order` baselines matched at exact per-question reader-tokenizer evidence-token budget, **total-token-amortized ingest tier** (charging extraction/summarization tokens!), exact McNemar + paired score interval + Holm 5-pt margin decision rule, and multi-provider Grader Audit panel (`kappa` + per-arm disagreement table)",
      "terminal_mapping": "P11 / MEM-PROVGAUGE-LIFT-AND-GRADER-AUDIT-1"
    },
    {
      "ledger_id": "RI-261229-18",
      "source": "intake-4996",
      "action": "[non-inference] Port `benchrel` exact closed-form reliability decomposition (`intake-4996`, `5040`, `5049`, `hardy-education/benchmark_reliability`, MIT: status-preserving balanced REML / incomplete-matrix dispatch, cohort-specific reliability curves, and coverage-constrained binary $\\lambda^\\star_6$ + signed item-rest subset selector with strict population separation between selection & holdout) into `epyc-orchestrator@ecc70ee5e` AutoPilot/AutoKernel keep-or-revert diagnostics",
      "terminal_mapping": "P12 / EV-BENCHREL-RELIABILITY-AND-LAMBDA-GATE-1"
    },
    {
      "ledger_id": "RI-261229-19",
      "source": "intake-4997",
      "action": "[non-inference] Consolidate 4 bounded pure-CPU orchestrator primitives in `epyc-orchestrator@ecc70ee5e`: (a) RSI-Galaxy 5-module (`Prompt`/`Plan`/`Tool`/`Memory`/`Compact`) selective mutation interface (`intake-4997`) + Trinity capability-card compatible skill-bank routing & selective parent inheritance (`intake-4998`, `5041`, MIT), (b) `huggingface/msgboard` (`intake-5002`, Apache-2.0) single-writer SQLite commit-before-ack + idempotent `request_id` dedup + cursor resume wired into `SQLiteSessionStore` / `SWARM-RELAY-DOV`, (c) `s^3` (`intake-5015`) delegation overlap `(V-U)/V` vs budget-matched best-of-N audit over `>=50` logged delegation traces, and (d) hierarchical request-hit vs token-hit cache-denominator & failure-epoch telemetry (`intake-5018`, External Content Quarantine)",
      "terminal_mapping": "P12 / AP-RSI-TRINITY-MSGBOARD-AND-OVERLAP-AUDIT-1"
    },
    {
      "ledger_id": "RI-261229-20",
      "source": "intake-5006",
      "action": "[non-inference] (a) Integrate `NVIDIA/SkillSpector` (`intake-5006`, Apache-2.0, 71 vulnerability patterns / 17 categories) + `NVIDIA/skills` (`intake-5045`) content-digest, signed/unsigned inventory, and skill-card admission checks into `epyc-orchestrator@ecc70ee5e` SkillBank pre-install gate (fail-closed on malformed/stale artifacts), and (b) build an **independently authored** 7-domain alert-only defensive host-monitoring replay comparing `Alderson` (`intake-4604`, Apache-2.0) on held-out HTTP/log fixtures before any blocking (**STRICT `MITNC-1.0` FIREWALL `D1`**: ZERO code, rules, or dataset items copied from `inclusionAI/cyber-jev-bench` `intake-5005`!)",
      "terminal_mapping": "P13 / SEC-SKILLSPECTOR-ADMISSION-AND-DEFENSE-REPLAY-1"
    },
    {
      "ledger_id": "RI-261229-21",
      "source": "intake-4999",
      "action": "[inference] Zero-CU local GGUF screens on MI210 (`v14.2.1` GS-OFF) & Cool-48T Nodes 2+3 using released Apache-2.0 artifacts: (a) `occ-ai/OCC-4B-GGUF` (`2.59 GB` IQ4_XS vs Q8_0, `intake-4999`, `5000`, `5001`) on `ms.search`/`ms.expand` 24-dev + 24-heldout multi-hop trace navigation & Qwen tool-template conformance vs `Qwen3.5-4B`, and (b) offline-merged `harness-hub/Qwen4-35B-A3B-dsh-adapted-GGUF` Q8_0 (`intake-5012`, `5013`, `5044`) vs base `Qwen4-35B-A3B` Q8_0 across `low`/`high`/`xhigh` × 3 fresh token caps using `E-2`/`E-4` all-attempt & common-success denominators (keeping own-harness RL blocked per `HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO -8.00 pp`)",
      "terminal_mapping": "P14 / EVAL-OCC4B-AND-QWEN4-DSH-GGUF-LOCAL-1"
    },
    {
      "ledger_id": "RI-261229-22",
      "source": "intake-5010",
      "action": "[inference] Execute a Dec-8-approved **`<=3 G4-h` (`<=38 CU`)** Colab S4 pilot validating `TorchSpec v2` (`intake-5010`, `5043`, MIT; update to `intake-4856`) capture-once hidden-state replay + epoch-specific anchor resampling (`anchors.py` adjacent-supervision eligibility, wrapped-rank ordering fix, dense vs strided schedules over immutable target hidden states, and Drive interrupt-resume smoke) for our paused `DS41F-1214` / `Qwen4` DFlash2 drafter (`COLAB-DS41F-1214-DFLASH2-DRAFTER-1`), plus Zen 5 SMG token-ID/loss-mask parity check",
      "terminal_mapping": "P15 / COLAB-TORCHSPEC-V2-DF2-REPLAY-PILOT-1"
    },
    {
      "ledger_id": "RI-261229-23",
      "source": "intake-5011",
      "action": "[inference] Execute a Dec-8-approved **`<=5 G4-h` (`<=62 CU`)** two-seed Colab S4 pilot comparing `TILDA` (`logaddexp` arithmetic mixture of reference & prompted-teacher probabilities, `intake-5011`) against `SDPO` ($\\lambda=1$) and `GRPO` on `Qwen3-4B-Thinking-2507` with shared sampling/external verifier, disjoint train/selection/150-item held-out splits, and periodic Drive checkpoints (`INF-89`)",
      "terminal_mapping": "P15 / COLAB-TILDA-4B-SELF-DISTILL-PILOT-1"
    },
    {
      "ledger_id": "RI-261229-24",
      "source": "intake-5014",
      "action": "Monitor trigger-gated Colab pilots at 0.00 CU: DSpine2/H-Spec (<=4 G4-h), RSI-Galaxy SFT (<=3-4 G4-h), s3 swarm RL (<=2 G4-h), Skill2Env (76.667 CU), 27B PHOTON, PHOTON-v2, own-harness RL.",
      "terminal_mapping": "M1"
    },
    {
      "ledger_id": "RI-261229-25",
      "source": "intake-4992",
      "action": "Monitor llama.cpp #34469 (--swa-full swa_keep_all) pending SWA role promotion & issue #36076, and #35007 single-device disk read-ahead pending measured storage stalls.",
      "terminal_mapping": "M2"
    },
    {
      "ledger_id": "RI-261229-26",
      "source": "intake-4983",
      "action": "Monitor MOBIUS-1 30B selective verifier and multimodal/extension decision heads pending P1 Flash ROCm 6.2 parity and v5 comparison.",
      "terminal_mapping": "M3"
    },
    {
      "ledger_id": "RI-261229-27",
      "source": "intake-4988",
      "action": "Monitor MI210 GPU execution of 2DSD Ouro/Dory, TALA 450M BW, Polyphase 140M, and Shelf persistent device loop pending P7/P9 zero-CU CPU oracles.",
      "terminal_mapping": "M4"
    },
    {
      "ledger_id": "RI-261229-28",
      "source": "intake-4978",
      "action": "Monitor NVIDIA US20260203103A1 domain-grouped MoE batching, Nested-MoE released lossy routing-tier checkpoints (4584/4585), and Shelf PLE-ngram4/6/8.",
      "terminal_mapping": "M5"
    },
    {
      "ledger_id": "RI-261229-29",
      "source": "intake-5008",
      "action": "Monitor low-priority geometry/molecular literature (MIRAGE 5008/5009 & Hessian interatomic potentials 5017) at 0.00 CU.",
      "terminal_mapping": "M6"
    },
    {
      "ledger_id": "RI-261229-30",
      "source": "intake-4982",
      "action": "Record all 13 exact KB re-encounters and Daniele's attached notes on existing entries (4048, 1801, 4604, 4432..4434, 4728/4729, 4584/4585, 4856, 4903/4904, 4929) without creating duplicate entries.",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "RI-261229-31",
      "source": "intake-4966",
      "action": "Record unanchored OCC_Technical_Report.pdf fallback custody (covered by 108 KB anchored 4999-5001) and pre-alpha anomalyco/blood language boundaries.",
      "terminal_mapping": "K2"
    },
    {
      "ledger_id": "RI-261229-32",
      "source": "intake-4973",
      "action": "Decline all code, assembly, kernel, test, or dataset reuse from non-claude licensed repos (alesha-pro/llm.asm 4973/4974/5035; inclusionAI/cyber-jev-bench 5005) and copyleft live-weights (Aero-by-AI/live-weights 5007).",
      "terminal_mapping": "decline: incompatible non-claude license firewall and viral copyleft terms; clean-room behavioral specs isolated in p6 and p13"
    },
    {
      "ledger_id": "RI-261229-33",
      "source": "intake-4980",
      "action": "Decline direct dependency on Blackwell CuTe/PTX kernels (Sleek 4980), RDNA4 gfx1201/ROCm 10.2 binaries (Shelf 4968/4969), Ampere sm_86 CUDA binaries (Tundra 4970), Hexagon v81 HMX packs (4984), SGLang FP8 CUDA graphs (5014), and pre-alpha Blood compiler (4966).",
      "terminal_mapping": "decline: non-transferable foreign target isa or immature compiler dependency; all portable algorithms extracted into p1 through p9"
    },
    {
      "ledger_id": "RI-261229-34",
      "source": "intake-4962",
      "action": "Decline llama.cpp disk-backed O_DIRECT MoE tier for DS41F (4962), KVzip reconstruction scorer as HAPC base (4993), and retrofitting TALA or Polyphase architectures onto pretrained production models (4985/4990).",
      "terminal_mapping": "decline: host 1.13 tb ddr5 holds 765.6 gib ds41f experts completely in ram, kvzip reconstruction adds prefill latency, and tala/polyphase require pretraining"
    },
    {
      "ledger_id": "RI-261229-35",
      "source": "intake-5017",
      "action": "Decline Colab GPU spend (0 G4-h) on molecular Hessian potentials (5017), decline treating unverified screenshot cache claims (5018) as empirical proof, and decline own-harness Qwen4 RL retraining while HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO (-8.00 pp) stands (5012/5044).",
      "terminal_mapping": "decline: out of llm serving scope, external content quarantine on unverified screenshot claims, and active local harness-adapter no-go gate"
    },
    {
      "ledger_id": "RI-261229-36",
      "source": "intake-4994",
      "action": "Decline time-average primal-dual virtual-queue routing (4994) and root-privileged cross-process live memory weight mutation on serving hosts (5007).",
      "terminal_mapping": "decline: fails per-request outcome constraints versus constrained bandit baseline and violates production process-isolation security boundary"
    }
  ],
  "steering_reconciliation": [
    {
      "seq": 1,
      "stage": 1,
      "verbatim": "Automatically accept every recommended deep dive and literature expansion for up to four Stage 2 sweeps.",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "Executed 3 Stage-2 sweeps to clean saturation (Wave 0: 58 fresh sources across 20 workers; Wave 1: 29 companions across 10 workers; Wave 2: 3 saturation docs/PRs across 2 workers -> 90 deep-dived entries intake-4961..5041 & 5043..5051, plus 13 exact KB re-encounters logged without duplicate IDs; audit_stage2_quality PASS exit 0, 0 findings, 0 waivers; SC76 690/690 exit 0, 0 not_entailed)."
    },
    {
      "seq": 2,
      "stage": 1,
      "verbatim": "1. H-OPT (arXiv:2612.35846): drafts 6 tokens while verifying 2, uses rejected drafts for next-use MoE expert eviction + async double-buffered PCIe prefetch + bounded prefetch volume -> INF-77/INF-50.",
      "disposition": "planned",
      "plan_ref": "P4",
      "reason": "Adopted Belady OPT / Perfect H-OPT (H=1..3) + rejected-draft expert-overlap replay and AIMD prefetch budget b=floor(s*W/c) in P4 (DS41F-HOPT-BELADY-AND-MAYA-REPLAY-1 + CPU-MMID-INACTIVE-SKIP-AND-AIMD-PREFETCH-1)."
    },
    {
      "seq": 3,
      "stage": 1,
      "verbatim": "2. llama.cpp disk-backed MoE host cache (PR #33248): host-RAM tier between model files and GPU expert cache; 1.13 TB RAM makes disk tier less important -> INF-77/INF-45.",
      "disposition": "planned",
      "plan_ref": "P4",
      "reason": "Expanded #33698 (5026) & #35007 (5025). Adopted <=512 MiB NPS4 node-local pinned staging chunks + event-gated reuse in P4; declined disk O_DIRECT tier for DS41F in D3 (1.13 TB DDR5 holds 765.6 GiB experts); monitored single-device #35007 prefetch in M2."
    },
    {
      "seq": 4,
      "stage": 1,
      "verbatim": "3. llama.cpp CPU MoE conversion (PR #35105): skip CPU activation conversion for inactive MoE routes, bitwise-identical -> INF-70 low-cost CPU backport.",
      "disposition": "planned",
      "plan_ref": "P4",
      "reason": "Adopted direct cherry-pick of upstream 8fac5f1 + Cool-48T Nodes 2+3 MUL_MAT_ID A/B in P4 (CPU-MMID-INACTIVE-SKIP-AND-AIMD-PREFETCH-1)."
    },
    {
      "seq": 5,
      "stage": 1,
      "verbatim": "4. Spatial PHOTON (Fujitsu Kozuchi VLM blog): hierarchical attention to image patches without retraining (9.7x EPYC 9534 speedup) -> INF-79/INF-70 (related intake-3532).",
      "disposition": "planned",
      "plan_ref": "P8",
      "reason": "Expanded FujitsuResearch/OneCompression (5047, MIT). Adopted Spatial PHOTON 2D near/far/relevance patch grouping on live Qwen3.5-VL/LightOnOCR Cool-48T Zen 5 encoder in P8 (VLM-SPATIAL-PHOTON-PATCH-GROUPING-1) and QEP+GPTQ 4-bit KLD screen in P7."
    },
    {
      "seq": 6,
      "stage": 1,
      "verbatim": "5. llama.blood (Heman10x-NGU/llama.blood + anomalyco/blood): group <=8 concurrent agents' query rows per thread group reading shared prefix KV & quantized weights once -> answers Daniele's Blood question; INF-06/concurrent serving.",
      "disposition": "planned",
      "plan_ref": "P6",
      "reason": "Expanded llama.blood PR #14 (5036, MIT). Separated 3.92x HTTP vs 1.31x engine-only gain; adopted grouped shared-prefix KV attention + private-tail online-softmax merge on Zen 5 AVX-512 & experimental gfx90a HIP + atomic restart-cache identity in P6; declined pre-alpha Blood compiler in D2 (deterministic service-replay pattern noted in K2)."
    },
    {
      "seq": 7,
      "stage": 1,
      "verbatim": "6. cuda-xray update (aktor-lab/cuda-xray commit 17c1d2f5, dedup intake-4048): KL 0.001 tolerance, salvage retention without promoting, batched screening, pre-GPU Lean 4 / Lachesis checks -> INF-06/INF-82.",
      "disposition": "planned",
      "plan_ref": "P5",
      "reason": "Recorded root repo re-encounter on intake-4048 (K1); anchored commit 17c1d2f5 (4967, MIT) + expanded RUNNER_CONTRACT.md (5028). Adopted typed FP KL vs exact-int parity, non-promoting SALVAGE_CANDIDATE, CONTROL_VARIANCE precedence, and window-bound wall receipts in P5 (AK-XRAY-SALVAGE-AND-INVARIANCE-GATES-1)."
    },
    {
      "seq": 8,
      "stage": 1,
      "verbatim": "7. Shelf (kusuriya-labs/shelf + README.en.md): RDNA4 gfx1201 ROCm 10.2 EXL3-INT8 persistent megakernels, MTP/DFlash2, 3-tier prefix caching -> INF-80/INF-50.",
      "disposition": "planned",
      "plan_ref": "P7",
      "reason": "Expanded Qwen4-35B-A3B-EXL3-INT8 (5029) & developer README (5030, MIT). Adopted scalar + Zen 5 VNNI + gfx90a INT8 MFMA oracle for mul24/0x00DCD12D trellis-to-INT8 decode in P7 (QUANT-SHELF-INT8-AND-ONECOMP-QEP-SCREEN-1); monitored persistent device spec loop & PLE alternatives in M4/M5; declined gfx1201/ROCm 10.2 binaries in D2."
    },
    {
      "seq": 9,
      "stage": 1,
      "verbatim": "8. Tundra v0.2.0 (releases/tag/v0.2.0 + commits 1bfe9f14, 167c53d1; update to intake-4890/4891): selectable q8/q4 KV, mixed gate/up expert quant, direct DFlash2 GGUF, batch-invariant reduction -> INF-50/INF-80/INF-59.",
      "disposition": "planned",
      "plan_ref": "P5",
      "reason": "Verified MIT; expanded commit 707f71c9 (5034). Adopted batch-invariant hidden/residual/Q8-tail tests + release/engine identity separation in P5 (AK-XRAY-SALVAGE-AND-INVARIANCE-GATES-1) and measured f16/q8_0/q4_0 KV bytes + asymmetric gate/up layout in P5 (V142-SLEEK-GDN-TILE-AND-TUNDRA-KV-AB-1); declined sm_86 CUDA binaries in D2."
    },
    {
      "seq": 10,
      "stage": 1,
      "verbatim": "9. llm.asm system-prompt checkpointing (commits 84063e6f, ba423c2a; update to intake-3057): Qwen4 30 GDN + 10 QSA + PLE 64 MiB checkpoint + 2D utility kernel coalescing -> prefix reuse following TD-1d/TD-29.",
      "disposition": "planned",
      "plan_ref": "P6",
      "reason": "100% Codex-isolated (MITNC-1.0); expanded PR #666 (5035, Codex-only). Strictly declined any code/assembly/test reuse in D1; adopted clean-room native-ggml complete hybrid recovery-unit checkpoint contract and 2D independent utility dispatch trace/coalescing check in P6."
    },
    {
      "seq": 11,
      "stage": 1,
      "verbatim": "10. Inference optimization playbook refresh (commit f0e737a1 + repo; update to intake-3696): 226 hypotheses across 12 cases, CPU cold / GPU hot expert split, pinned RAM, long-context KV quant -> INF-77/INF-59.",
      "disposition": "planned",
      "plan_ref": "P4",
      "reason": "Verified MIT (note intake-3105 does not exist in KB; linked prior commit intake-3696); expanded 02-serving-a-miss.md (5031) & mw00/project-maya PR #1068 (5050). Adopted under-load CPU-cold vs pinned-GPU-hot miss-cost replay & global exactly-once ownership checks in P4."
    },
    {
      "seq": 12,
      "stage": 1,
      "verbatim": "11. Basalt lossy expert routing (xdanny/basalt-5090-setup): optional tail-skip/substitution avoiding 85.1% RAM misses (KLD-gated; related NemoChonk intake-4303) -> INF-77.",
      "disposition": "planned",
      "plan_ref": "P4",
      "reason": "Expanded xdanny/basalt (5032) & jesdga95/basalt PR #5179 (5051, MIT). Adopted default-OFF fixed-denominator share/gap routing + separate original-demand vs accepted-row cache learning with KLD noninferiority bounds in P4 (DS41F-HOPT-BELADY-AND-MAYA-REPLAY-1)."
    },
    {
      "seq": 13,
      "stage": 1,
      "verbatim": "12. NVIDIA restricted-experts patent (US20260203103A1): grouping MoE requests onto restricted expert subsets + double-buffered next-subset prefetch -> INF-77/INF-45.",
      "disposition": "planned",
      "plan_ref": "M5",
      "reason": "Audited full patent text (4978, 21 claims). Parked domain-grouped restricted-expert batching & double-buffered staging in durable monitor M5 pending multi-slot domain trace overlap >=20% (with expert-union logging folded into P4 replay)."
    },
    {
      "seq": 14,
      "stage": 1,
      "verbatim": "13. Sleek v0.2.2/v0.2.3 (ologan.com/changelog + ologan/sleek): smaller recurrence tile doubling CTAs 96->192 (+11-14.5%), non-caching weight loads, split-K small-M decode -> INF-06/INF-80.",
      "disposition": "planned",
      "plan_ref": "P5",
      "reason": "Verified BSD-3-Clause; expanded v0.2.3 release (5033). Adopted gfx90a GDN bv_tile 32->16 occupancy A/B (>104 CUs, VGPR<=64) + M=1..16 split-K crossover table in P5 (V142-SLEEK-GDN-TILE-AND-TUNDRA-KV-AB-1); declined Blackwell CuTe DSL/PTX dependency in D2."
    },
    {
      "seq": 15,
      "stage": 1,
      "verbatim": "14. ColabFold-CUDA agent swarm (sokrypton/colabfold-cuda): agent swarm authoring around fixed accuracy checks & public benchmarks (3.316x H100) -> INF-06 AutoKernel.",
      "disposition": "planned",
      "plan_ref": "P5",
      "reason": "Verified BEER-WARE license (4981). Adopted fixed scientific oracle + cold/batch/served equivalence and held-back check discipline directly into AutoKernel runner contracts in P5 (AK-XRAY-SALVAGE-AND-INVARIANCE-GATES-1)."
    },
    {
      "seq": 16,
      "stage": 1,
      "verbatim": "15. MOBIUS-1 Flash (vllm-sr/mobius-1-flash + mobius-1 + semantic-router dedup intake-1801 + snapdragon-x2-mobius-1-flash): PRIORITY per Daniele — 9B looped decision model (64 Qs in 222 ms, 15.7 GiB BF16 / 6.4 GiB INT4); compare against :8198 DM-LoRA v5 on MI210 ROCm 6.2 & EPYC.",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "Recorded semantic-router re-encounter on intake-1801 (K1); expanded mobius-1-flash-INT4 (5019) & issues #10366/#10372 (5020/5021). Prioritized as P1 (MOBIUS-FLASH-ROCM62-AND-V5-PAIRED-1 + MOBIUS-FLASH-LLAMACPP-LOOP-CONTRACT-1); gated 30B Verify & multimodal extensions in M3; declined Hexagon v81 HMX packs in D2."
    },
    {
      "seq": 17,
      "stage": 1,
      "verbatim": "16. TALA (arXiv:2611.39694 + ddshif/TALA + TALA-1.2B-100B): shared token base latent + compact stage deltas (12x KV compression, 46.7% fewer FLOPs vs looped MLA) -> INF-59 / looped lane.",
      "disposition": "planned",
      "plan_ref": "P9",
      "reason": "Verified Apache-2.0; expanded docs/inference.md (5037) & HLA arXiv:2610.07940 (5048). Adopted zero-GPU Zen 5 absorbed-cache parity check in P9 (SPEC-DSPINE2-SPECDIAG-AND-2DSD-ORACLE-1) + HLA exact W=128 window in P2; monitored MI210 BW probe in M4; declined retrofitting pretrained models in D3."
    },
    {
      "seq": 18,
      "stage": 1,
      "verbatim": "17. 2DSD (arXiv:2612.35772 + SqueezeAILab/2DSD): lossless 2D speculative decoding across tokens & loop depth (up to 9.0x greedy / 6.7x sampling) -> INF-50.",
      "disposition": "planned",
      "plan_ref": "P9",
      "reason": "Verified Apache-2.0; expanded 2dsd-dory1.0-4b-dflash2-drafter (5038). Adopted CPU lossless CascadeVerify pytest oracle + Looped-Qwen3.8 early-loop readout-agreement gate in P9 (SPEC-DSPINE2-SPECDIAG-AND-2DSD-ORACLE-1); gated MI210 Ouro/Dory 2DSD execution in M4."
    },
    {
      "seq": 19,
      "stage": 1,
      "verbatim": "18. Polyphase Looped Language Models (arXiv:2612.39608): parallel phase-shifted states in one batched pass -> looped/TTC track (low priority Colab repro).",
      "disposition": "planned",
      "plan_ref": "P9",
      "reason": "Expanded official MIT repo (5039). Adopted zero-CU Zen 5 770M K-state vs K=1 bandwidth microbenchmark in P9; parked Colab 140M repro in M4; declined production serving of polyphase GGUFs in D3."
    },
    {
      "seq": 20,
      "stage": 1,
      "verbatim": "19. llama.cpp prompt-cache save (PRs #35898, #34469): backend-independent slot-switch & restore fixes (21k switching 2.7-4.1s -> 1.2-1.7s) -> direct backport.",
      "disposition": "planned",
      "plan_ref": "P3",
      "reason": "Expanded critical companion PR #34873 (5027, keep restore target from eviction). Adopted #35898 + #34873 joint backport in P3 (KV-PROMPTCACHE-SAVE-AND-KEEP-RESTORE-1); parked #34469 --swa-full swa_keep_all in M2 pending SWA role promotion & issue #36076."
    },
    {
      "seq": 21,
      "stage": 1,
      "verbatim": "20. [INLINE-1] Hierarchical subagent cache report (@Brainicularp): 80%->~99% cache hit over 1.46B tokens, metacognitive repeated-failure reloader -> prefix-cache metrics & AP-DURABLE-SESSION (External Content Quarantine).",
      "disposition": "planned",
      "plan_ref": "P12",
      "reason": "Quarantined unverified screenshot claims in D4; adopted separate request-hit vs token-hit hierarchical cache-denominator telemetry & failure-epoch accounting in P12 (AP-RSI-TRINITY-MSGBOARD-AND-OVERLAP-AUDIT-1)."
    },
    {
      "seq": 22,
      "stage": 1,
      "verbatim": "21. HAPC (arXiv:2612.42997): training-free 5-generic-question probe lifting KVzip 80.4%->89.2% at 20% KV -> INF-59 post-GateSight DROP.",
      "disposition": "planned",
      "plan_ref": "P2",
      "reason": "Expanded official repo lili1501/hapc-reserach@be32d1e2 (5022). Adopted directly in P2 (KVC-HAPC-AND-HLA-WINDOW-REPLAY-1 + KVC-HAPC-PREFILL-HIPGRAPH-ALIGN-1 folding cleanly into open KVC-GATESIGHT-HIPGRAPH-SAFE-CAPTURE-1); declined KVzip reconstruction scorer as base in D3."
    },
    {
      "seq": 23,
      "stage": 1,
      "verbatim": "22. SLA-UCB (arXiv:2612.43348): 0.33 ms CPU constrained router with safe fallback (unseen-floor violations 31-34%->0.7%) -> epyc-orchestrator routing.",
      "disposition": "planned",
      "plan_ref": "P10",
      "reason": "Expanded official repo jicheng9617/sla-ucb@d68ff175 (5023). Adopted default-OFF shadow scorer in src/routing/ in P10 (RTG-SLAUCB-SHADOW-AND-VECTRAFLOW-CONTRACT-1); declined primal-dual virtual-queue baseline in D5."
    },
    {
      "seq": 24,
      "stage": 1,
      "verbatim": "23. ProvGauge memory eval audit (arXiv:2612.43880): Mem0 +14-16 pts at equal evidence vs flat retrieval +6-7 pts at equal total token budget -> MemRL / UTM-V6 eval.",
      "disposition": "planned",
      "plan_ref": "P11",
      "reason": "Expanded official Apache-2.0 repo ProvSight/ProvGauge@5fb7ffa3 (5024). Adopted total-token-amortized Lift tiers + Wilson Regime + multi-provider Grader Audit in memdelta_controlled_matrix.py in P11 (MEM-PROVGAUGE-LIFT-AND-GRADER-AUDIT-1)."
    },
    {
      "seq": 25,
      "stage": 1,
      "verbatim": "24. Benchmarks as Measurement Instruments (arXiv:2612.12308): only 44% separate top-10 at 0.9; weak-model 10% subset beats random in 46/51 settings -> AutoPilot/AutoKernel gates.",
      "disposition": "planned",
      "plan_ref": "P12",
      "reason": "Expanded MIT repo hardy-education/benchmark_reliability (5040) + Wave-2 docs/closed_forms.md (5049). Adopted closed-form variance decomposition + coverage-constrained binary lambda-star-6 selector in P12 (EV-BENCHREL-RELIABILITY-AND-LAMBDA-GATE-1)."
    },
    {
      "seq": 26,
      "stage": 1,
      "verbatim": "25. RSI-Galaxy (arXiv:2612.41368): evolve 5 harness modules + trace SFT into Qwen3.6-27B (64.93 vs 56.55; 3-4 G4-h Colab distillation candidate).",
      "disposition": "planned",
      "plan_ref": "P12",
      "reason": "Adopted 5-module selective mutation interface on guarded local harness in P12 (AP-RSI-TRINITY-MSGBOARD-AND-OVERLAP-AUDIT-1); gated 3-4 G4-h Colab trace SFT at 0 CU in M1 until local clean traces pass holdout."
    },
    {
      "seq": 27,
      "stage": 1,
      "verbatim": "26. The Trinity (arXiv:2610.36077): capability-tree harness evolution + router (71.27/60.96 vs oracle upper bound) -> skill banks & harness routing.",
      "disposition": "planned",
      "plan_ref": "P12",
      "reason": "Expanded official MIT repo InfRec-Cardinal/The-Trinity (5041). Adopted compatibility-constrained capability-card routing & selective parent inheritance over versioned SkillBank entries in P12."
    },
    {
      "seq": 28,
      "stage": 1,
      "verbatim": "27. OCC-4B (occ-ai/OCC-4B + OCC-4B-GGUF + OCC repo): 2.59 GB IQ4_XS search/tool subagent (BrowseComp-Plus 45.13 vs Qwen3.8-27B 40.00; IFBench 33.27 vs 42.00) -> ms.search/ms.expand.",
      "disposition": "planned",
      "plan_ref": "P14",
      "reason": "Verified Apache-2.0 across 108 KB anchored model card (4999) + GGUF (5000) + repo (5001) (PDF fallback noted in K2). Adopted zero-CU local MI210/Cool-48T ms.search/ms.expand screen vs Qwen3.5-4B in P14 (EVAL-OCC4B-AND-QWEN4-DSH-GGUF-LOCAL-1)."
    },
    {
      "seq": 29,
      "stage": 1,
      "verbatim": "28. Hugging Face msgboard (huggingface/msgboard): single-writer SQLite commit-before-ack + idempotent request-ID retry + cursor polling -> SWARM-RELAY-DOV.",
      "disposition": "planned",
      "plan_ref": "P12",
      "reason": "Verified Apache-2.0 (5002). Adopted transactional local event append, stable request_id dedup, and cursor-resume wired into SQLiteSessionStore / SWARM-RELAY-DOV in P12 (AP-RSI-TRINITY-MSGBOARD-AND-OVERLAP-AUDIT-1)."
    },
    {
      "seq": 30,
      "stage": 1,
      "verbatim": "29. VectraFlow-D (arXiv:2612.25349 + brown-db/vectraflow-d): continuous decision-model queries over streams -> monitoring & decision lane.",
      "disposition": "planned",
      "plan_ref": "P10",
      "reason": "Verified MIT (5003/5004). Adopted fail-closed Jev typed-decision adapter & advisory standing-filter shadow monitor contract over archived diagnostic streams in P10 (RTG-SLAUCB-SHADOW-AND-VECTRAFLOW-CONTRACT-1)."
    },
    {
      "seq": 31,
      "stage": 1,
      "verbatim": "30. Cyber-Jev-Bench (inclusionAI/cyber-jev-bench) vs Alderson (dedup intake-4604): small decision model as alert-only host defense layer before blocking.",
      "disposition": "planned",
      "plan_ref": "P13",
      "reason": "Caught MITNC-1.0 on inclusionAI/cyber-jev-bench (5005, 100% Codex-isolated, ZERO code/item reuse in D1); recorded Alderson re-encounter on intake-4604 (K1). Adopted independently authored 7-domain alert-only defensive host-monitoring replay in P13 (SEC-SKILLSPECTOR-ADMISSION-AND-DEFENSE-REPLAY-1)."
    },
    {
      "seq": 32,
      "stage": 1,
      "verbatim": "31. NVIDIA SkillSpector (NVIDIA/SkillSpector): scans agent skills pre-install across 71 vulnerability patterns / 17 categories -> skill-bank hygiene.",
      "disposition": "planned",
      "plan_ref": "P13",
      "reason": "Verified Apache-2.0; expanded NVIDIA/skills (5045). Adopted content-digest-bound SkillSpector admission gate + signed/unsigned inventory card checks in SkillBank in P13 (SEC-SKILLSPECTOR-ADMISSION-AND-DEFENSE-REPLAY-1)."
    },
    {
      "seq": 33,
      "stage": 1,
      "verbatim": "32. live-weights (Aero-by-AI/live-weights): live process-memory weight editing for llama-server (runs as root) -> isolated interpretability reference only.",
      "disposition": "declined",
      "plan_ref": null,
      "reason": "Caught AGPL-3.0 license + root-privileged cross-process memory mutation (5007). Strictly declined code import and production use in D1/D5; preserved solely as isolated interpretability note."
    },
    {
      "seq": 34,
      "stage": 1,
      "verbatim": "33. NeuralSplice 1.0 (joshuaswarren/neuralsplice + releases/tag/v1.0.0; dedup intake-4432..4434): record re-encounter only, do not create new entries.",
      "disposition": "planned",
      "plan_ref": "K1",
      "reason": "Zero duplicate entries created; recorded re-encounter on existing intake-4432..4434 in K1."
    },
    {
      "seq": 35,
      "stage": 1,
      "verbatim": "34. Looped Weight-Space Programming (arXiv:2612.41432 + LoopedWSP; dedup intake-4728/4729): attach Daniele's reliable agent skill loops note to existing entries.",
      "disposition": "planned",
      "plan_ref": "K1",
      "reason": "Zero duplicate entries created; recorded re-encounter and attached Daniele's reliable-agent-skill-loops note onto intake-4728/4729 in K1."
    },
    {
      "seq": 36,
      "stage": 1,
      "verbatim": "35. Nested-MoE (arXiv:2612.37744 + Nested-MoE; dedup intake-4584/4585): attach Daniele's quality-vs-speed routing-tier note to existing entries.",
      "disposition": "planned",
      "plan_ref": "M5",
      "reason": "Zero duplicate entries created; attached Daniele's quality-vs-speed smaller-tier routing note onto intake-4584/4585 (K1) and linked checkpoint evaluation watch in M5."
    },
    {
      "seq": 37,
      "stage": 1,
      "verbatim": "36. [INLINE-2] MiniMax Bunny compaction (dedup intake-4929): record only as re-encounter on intake-4929.",
      "disposition": "planned",
      "plan_ref": "K1",
      "reason": "Zero duplicate entries created; recorded re-encounter on intake-4929 in K1."
    },
    {
      "seq": 38,
      "stage": 1,
      "verbatim": "37. MIRAGE (arXiv:2612.37440 + project page): compact latents for frozen ViT geometric outputs -> low-priority literature.",
      "disposition": "planned",
      "plan_ref": "M6",
      "reason": "Deep-dived paper + project page (5008/5009) without contradicting live vision/OCR stack; parked at 0 CU in low-priority monitor M6 pending any explicit geometry-generation consumer."
    },
    {
      "seq": 39,
      "stage": 1,
      "verbatim": "38. TorchSpec v2 (lightseek.org/blog/torchspec-v2.html + torchSpec dedup intake-4856): capture-once hidden-state replay cutting epoch-2 cost 355.18->36.27 GB200-h; proposed 2-3 G4-h Colab pilot for paused DFlash2 drafter.",
      "disposition": "planned",
      "plan_ref": "P15",
      "reason": "Recorded torchSpec repo re-encounter on intake-4856 (K1); anchored TorchSpec v2 blog (5010) & expanded anchors.py (5043, MIT). Adopted <=3 G4-h (<=38 CU) Colab restart/replay + anchor-resampling pilot in P15 (COLAB-TORCHSPEC-V2-DF2-REPLAY-PILOT-1)."
    },
    {
      "seq": 40,
      "stage": 1,
      "verbatim": "39. TILDA (ryanxhr.github.io/tilda/): lower-bounded on-policy self-distillation (+~8 pts over SDPO on Qwen3-4B-Thinking); proposed 4-6 G4-h Colab pilot.",
      "disposition": "planned",
      "plan_ref": "P15",
      "reason": "Anchored full blog + result figures (5011). Adopted <=5 G4-h (<=62 CU) two-seed TILDA vs SDPO vs GRPO Qwen3-4B-Thinking pilot in P15 (COLAB-TILDA-4B-SELF-DISTILL-PILOT-1)."
    },
    {
      "seq": 41,
      "stage": 1,
      "verbatim": "40. Qwen4 harness adapter (Qwen4-35B-A3B-dsh-adapted + -GGUF): 33-41% fewer output tokens under dsh, -6.1 pts TB-2.1 xhigh; evaluate released Q8_0 GGUF locally at 0 G4-h (own-harness RL blocked by HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO -8.00 pp).",
      "disposition": "planned",
      "plan_ref": "P14",
      "reason": "Expanded HF qwen4-harness-adapters blog (5044, Apache-2.0). Adopted zero-CU local MI210/Cool-48T Q8_0 paired E-2/E-4 evaluation in P14 (EVAL-OCC4B-AND-QWEN4-DSH-GGUF-LOCAL-1); kept own-harness RL blocked in D4/M1."
    },
    {
      "seq": 42,
      "stage": 1,
      "verbatim": "41. DSpine2 (arXiv:2612.42290): parallel drafter for hybrid attention+linear models (up to 3.65x SGLang); proposed 4 G4-h reduced Qwen4 Colab pilot after fixing DS41F drafter.",
      "disposition": "planned",
      "plan_ref": "P9",
      "reason": "Expanded predecessor H-Spec arXiv:2609.24197 (5046). Adopted zero-CU SpecDiag L3 attribution + Qwen4 retrieval-cliff / H-Spec KV-ratio audit first in P9; trigger-gated <=4 G4-h DSpine2/H-Spec Colab pilot at 0 CU in M1 until P9 confirms retrieval cliff or KV bottleneck."
    },
    {
      "seq": 43,
      "stage": 1,
      "verbatim": "42. s3 swarm RL (arXiv:2611.08615 + scalingswarms.com): Qwen3-0.6B/1.7B cooperative MARL (>25x at 2x scale); proposed 2 G4-h Colab pilot only if training code releases.",
      "disposition": "planned",
      "plan_ref": "P12",
      "reason": "Confirmed scalingswarms.com lists 'Code soon!' (5016). Adopted zero-CU delegation overlap (V-U)/V vs best-of-N offline audit in P12; held 2 G4-h Colab smoke at 0 CU in M1 pending permissive code release."
    },
    {
      "seq": 44,
      "stage": 1,
      "verbatim": "43. Skill2Env (arXiv:2612.31936 + NVlabs/Skill2Env; dedup intake-4903/4904): keep paper's 150-step/+9.0 pt figures; S2E-LITE 50/50 oracle checks passed; 76.667 CU A100 spend stays on hold.",
      "disposition": "planned",
      "plan_ref": "M1",
      "reason": "Zero duplicate entries created; recorded re-encounter preserving paper figures & S2E-LITE 50/50 pass in K1, and kept 76.667 CU Colab RL spend strictly on hold in M1."
    },
    {
      "seq": 45,
      "stage": 1,
      "verbatim": "44. Hessian interatomic potentials (arXiv:2612.36853): frozen-backbone Hessian distillation (>1000x faster at 350 atoms); unrelated to LLM serving -> 0 G4-h Colab spend.",
      "disposition": "declined",
      "plan_ref": null,
      "reason": "Deep-dived paper + appendices (5017); declined Colab spend (0 G4-h) in D4 outside LLM lanes and parked in low-priority monitor M6."
    },
    {
      "seq": 46,
      "stage": 1,
      "verbatim": "45. Carried Colab jobs & new harness distillation: DS41F-1214 DFlash2 v3 (2 G4-h smoke), RSI-Galaxy SFT (3-4 G4-h), 27B PHOTON on hold, PHOTON-v2 0 G4-h, Qwen4 own-harness RL blocked.",
      "disposition": "planned",
      "plan_ref": "P15",
      "reason": "Aligned P15 (COLAB-TORCHSPEC-V2-DF2-REPLAY-PILOT-1 directly serves DS41F/Qwen4 DFlash2 restart + COLAB-TILDA-4B-SELF-DISTILL-PILOT-1) + P1 custom MOBIUS-1 Flash DM-LoRA v5 pilot (<=9.5 G4-h / <=118 CU total) and held RSI-Galaxy SFT, DSpine2, s3, Skill2Env, 27B PHOTON, PHOTON-v2, and own-harness RL cleanly at 0 CU in M1."
    },
    {
      "seq": 47,
      "stage": 3,
      "verbatim": "wasn't this fixed in the past hour? Please review logs/progress reports [re: :8083 GateSight default-OFF / KVC-GATESIGHT-HIPGRAPH-SAFE-CAPTURE-1]",
      "disposition": "planned",
      "plan_ref": "P2",
      "reason": "Verified live origin/main (epyc-root@3f63ca3a5, epyc-orchestrator@ecc70ee5e, epyc-inference-research@520484fcb): YES — KVC-GATESIGHT-HIPGRAPH-SAFE-CAPTURE-1 CLOSED at 09:20Z (v14.2.1@afb3717a1: 106.91 t/s GS-ON vs 106.17 t/s GS-OFF [+0.69%], 512/512 parity, 60/60 @ keep=0.5, 41.13 ms @ 32K, 0 ggml/ diff) and :8083 GateSight is re-enabled default-ON! Revised P2 to remove the redundant cb_eval alignment task (moved to M2 trigger-gated follow-on reusing v14.2.1's landed prefill capture) and focus P2 strictly on the remaining open frontier: Qwen4-35B-A3B keep=0.5 (where KVC-GATESIGHT-QWEN4-ESTIMATOR-1 failed 44/60 DROP) and Qwen3.8-27B keep=0.3 via training-free HAPC + HLA W=128."
    },
    {
      "seq": 48,
      "stage": 3,
      "verbatim": "SHouldn't we train a custom LoRA for MOBIUS also? So we can compare both with and without a custom MOBIUS LoRA adapter? We already have all the training data needed to train it if I'm not mistaken",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "Verified /mnt/raid0/llm/artifacts/dm_lora_v5_train/ (EIR@aa89d0527, 4/4 SHA256SUMS OK: 2,637 train / 437 val / 80 hardneg_val rows across all 4 transition edges, 0/60 T4 holdout overlap, 0/1200 sensitivity overlap) and semantic-router #10366 (MOBIUS frozen-core LoRA extension design). Added COLAB-MOBIUS-FLASH-DMLORA-V5-1 (<=1.5 G4-h / <=18 CU, Dec-8 approved) to P1 so MOBIUS-FLASH-ROCM62-AND-V5-PAIRED-1 executes an apples-to-apples 3-arm comparison (live :8198 KnowLine-4B DM-LoRA v5 vs Zero-Shot MOBIUS-1 Flash vs Custom DM-LoRA-Adapted MOBIUS-1 Flash) on both 60-QID T4 holdout and td_dm_single_fact_sensitivity_v1.json."
    },
    {
      "seq": 49,
      "stage": 3,
      "verbatim": "generally approved, but please review my previous comments so I can review the final plan again before agreeing to proceed to stage 4",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "Held Stage 4 at 0 writes; refreshed canonical snapshots to epyc-root@3f63ca3a5 / epyc-orchestrator@ecc70ee5e / epyc-inference-research@520484fcb, revised P1, P2, P15, and M2 per comments 47-48, re-validated format_version: 2 plan (0 errors), and re-presented stage3_plan_20261229.md for final approval."
    },
    {
      "seq": 50,
      "stage": 3,
      "verbatim": "One last refinement. We use two decision models in production in actor-critic format if I'm not mistaken. Should we also consider mobius in relation to the other decision model also?",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "Verified live GPU[0] dual-decider stack in epyc-orchestrator@ecc70ee5e launch_manifest.yaml: :8197 routing_decider_domain (elephant-1-decision.Q8_0, 10.27 GiB, 32.7 ms warm, Euler loop 14:18:2; TD-16 95.8% / TD-17 100.0% / TD-19 known 81.85%) AND :8198 routing_decider_priority (KnowLine-4B-Gen5.5 Q8_0 + DM-LoRA v5, 5.06 GiB, 30.8 ms warm, Euler loop 12:16:2; T4-60 82.74% / AUROC 0.8868 / hardneg_val 80/80 / PWU Abstain F1 0.8758) — 15.33 GiB combined across 2 processes. Expanded P1 (MOBIUS-FLASH-ROCM62-AND-V5-PAIRED-1 + COLAB-MOBIUS-FLASH-DMLORA-V5-1) to benchmark BOTH zero-shot and custom DM-LoRA-adapted MOBIUS-1 Flash against BOTH :8197 elephant-1 AND :8198 KnowLine-4B DM-LoRA v5 across TD-16/TD-17/TD-19/T4-60/TD-DM-SINGLE-FACT, testing all 4 topologies: replace :8197, replace :8198, consolidate both into 1 server (6.4 GiB INT4 -> ~8.9 GiB VRAM reclaimed via MOBIUS frozen-core LoRA non-interference), or dual-decider actor-critic pairing."
    }
  ],
  "outcome_reviews": {
    "RI-261229-01": {
      "required_outcome": "ROCm 6.2 gfx90a parity receipt plus 4-arm paired benchmark across BOTH live decision models (:8197 elephant-1 & :8198 KnowLine-4B DM-LoRA v5) vs zero-shot and custom DM-LoRA-adapted MOBIUS-1 Flash.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox MOBIUS-FLASH-ROCM62-AND-V5-PAIRED-1 in handoffs/active/routing-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/routing-program.md",
          "task_id": "MOBIUS-FLASH-ROCM62-AND-V5-PAIRED-1",
          "task_text": "- [ ] **MOBIUS-FLASH-ROCM62-AND-V5-PAIRED-1** [inference] Pin `vllm-sr/mobius-1-flash` BF16 (`15.7 GiB`) and `mobius-1-flash-INT4` (`6.4 GiB`, group-32 packing, `intake-4982`, `5019`, `5020`, Apache-2.0), verify PyTorch ROCm 6.2 `gfx90a` operator parity against CPU FP32 across `32` frozen text/question fixtures (single input read + `layers 5-16` looped twice with FP32 half-step readout), and run a **4-arm paired comparison against BOTH live GPU[0] decision models** (`launch_manifest.yaml` `15.33 GiB` combined): **(A1)** `:8198` `KnowLine-4B` DM-LoRA v5 (`5.06 GiB`, `30.8 ms` warm, `eo@69ca1fc30` `dm_fast_worker_gate=0.95`), **(A2)** `:8197` `elephant-1-decision.Q8_0` (`10.27 GiB`, `32.7 ms` warm, domain/`K<=4`/multi-step chain decider), **(B)** zero-shot `MOBIUS-1 Flash` (BF16 & INT4), and **(C)** custom DM-LoRA-adapted `MOBIUS-1 Flash` from `COLAB-MOBIUS-FLASH-DMLORA-V5-1`, evaluated across `TD-16`, `TD-17`, `TD-19` (`known`/abstention/ECE), `60-QID T4` holdout, and `td_dm_single_fact_sensitivity_v1.json` (`400` pairs + `400` inert controls) to decide across 4 topologies (replace `:8197`, replace `:8198`, consolidate BOTH into 1 `6.4 GiB` INT4 server via frozen-core LoRA non-interference reclaiming `~8.9 GiB` VRAM, or cross-model actor-critic pairing) — done when: ROCm 6.2 parity (`max abs(prob diff) <= 1e-3`) passes on MI210 (or halts cleanly on unsupported op), and all 4 arms report per-suite accuracy, AUROC/NLL/ECE, directional flip/inert invariance, pairwise actor-critic disagreement complementarity, p50/p95 latency, and VRAM with task-cluster CIs.",
          "acceptance": "ROCm 6.2 gfx90a parity receipt plus 4-arm paired benchmark across BOTH live decision models (:8197 elephant-1 & :8198 KnowLine-4B DM-LoRA v5) vs zero-shot and custom DM-LoRA-adapted MOBIUS-1 Flash."
        }
      ]
    },
    "RI-261229-02": {
      "required_outcome": "<=1.5 G4-h (<=18 CU) custom DM-LoRA v5 adapter trained on MOBIUS-1 Flash with frozen-core non-interference verification for dual :8197/:8198 evaluation.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox COLAB-MOBIUS-FLASH-DMLORA-V5-1 in handoffs/active/colab-training-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-MOBIUS-FLASH-DMLORA-V5-1",
          "task_text": "- [ ] **COLAB-MOBIUS-FLASH-DMLORA-V5-1** [inference] Execute a Dec-8-approved **`<=1.5 G4-h` (`<=18 CU`)** Colab S4 pilot training a custom `DM-LoRA` adapter (`r=16, alpha=32`, following MOBIUS's frozen-core LoRA extension architecture in `semantic-router #10366`, `intake-4982`, `5020`, Apache-2.0) on `vllm-sr/mobius-1-flash` (`15.7 GiB` BF16) using our existing leak-free `/mnt/raid0/llm/artifacts/dm_lora_v5_train/` dataset (`EIR@aa89d0527`, `4/4 SHA256SUMS OK`: `2,637` train / `437` val / `80` `post_specialist` hardneg_val rows across `pre_routing`, `fast_worker_gate`, `post_frontdoor`, `post_specialist`; `0/60` T4 holdout overlap, `0/1200` sensitivity overlap), mapping discrete edge labels directly to MOBIUS's `Choice`/`Yes-No` readout-head cross-entropy (preceded by a 2-min gradient/determinism smoke, plus per-edge temperature calibration on `val` only) AND verifying frozen-core non-interference on `TD-16`/`TD-17` when the adapter is toggled OFF (confirming one instance can serve both `:8197` domain/chain and `:8198` transition roles!) — done when: adapter trains cleanly within `<=18 CU`, clears `val` + `hardneg_val` AUROC/NLL/directional-flip improvement over zero-shot MOBIUS-1 Flash with zero frozen-core regression, and exports versioned safetensors + SHA-256 manifest for `MOBIUS-FLASH-ROCM62-AND-V5-PAIRED-1` Arm C.",
          "acceptance": "<=1.5 G4-h (<=18 CU) custom DM-LoRA v5 adapter trained on MOBIUS-1 Flash with frozen-core non-interference verification for dual :8197/:8198 evaluation."
        }
      ]
    },
    "RI-261229-03": {
      "required_outcome": "Fail-closed GGUF/graph/LoRA contract and CPU unit fixtures for MOBIUS-1 Flash 3-block looped inference.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox MOBIUS-FLASH-LLAMACPP-LOOP-CONTRACT-1 in handoffs/active/routing-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/routing-program.md",
          "task_id": "MOBIUS-FLASH-LLAMACPP-LOOP-CONTRACT-1",
          "task_text": "- [ ] **MOBIUS-FLASH-LLAMACPP-LOOP-CONTRACT-1** [non-inference] Author a fail-closed GGUF metadata, converter, and graph-execution specification in `epyc-inference-research@520484fcb` (grounded in `semantic-router` `#10366`/`#10372`, `intake-5020`, `5021`, `4984`) covering explicit 3-block half-step recurrence, per-pass state isolation, bidirectional branch masks, optional LoRA adapter attachment, and zero-decode answer-code readout for both `gfx90a` and Zen 5 CPU (refusing silently unlooped loads) — done when: schema/converter contract and synthetic multi-pass unit fixtures pass CPU pytest with fail-closed rejection of unrecognized recurrence metadata, ready to implement on `llama.cpp` if `MOBIUS-FLASH-ROCM62-AND-V5-PAIRED-1` clears GO.",
          "acceptance": "Fail-closed GGUF/graph/LoRA contract and CPU unit fixtures for MOBIUS-1 Flash 3-block looped inference."
        }
      ]
    },
    "RI-261229-04": {
      "required_outcome": "Training-free HAPC + HLA exact-window offline replay targeting Qwen4 keep=0.5 (dropped GateSight frontier) and Qwen3.8 keep=0.3.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox KVC-HAPC-AND-HLA-WINDOW-REPLAY-1 in handoffs/active/long-context-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/long-context-program.md",
          "task_id": "KVC-HAPC-AND-HLA-WINDOW-REPLAY-1",
          "task_text": "- [ ] **KVC-HAPC-AND-HLA-WINDOW-REPLAY-1** [non-inference] Grounded on live `v14.2.1@afb3717a1` (where `KVC-GATESIGHT-HIPGRAPH-SAFE-CAPTURE-1` CLOSED at `106.91 t/s` GS-ON, `512/512` parity, `60/60 @ keep=0.5` on `:8083` `Qwen3.8-27B`, `EIR@520484fcb`, `eo@ecc70ee5e`, while `KVC-GATESIGHT-QWEN4-ESTIMATOR-1` was DROPPED at `keep=0.5` `44/60`): extend `epyc-inference-research@520484fcb` KV-compaction offline harnesses (`ea_pool_60items` & `NEW-16` ChunkKV/SnapKV CPU harness on Cool-48T Nodes 2+3) with training-free HAPC (`intake-4993`, `5022`, `lili1501/hapc-reserach@be32d1e2`: 5 Appendix-A generic probe questions, rank-normalized 50/50 probe-attention blend, rare-section protection, same-total per-head allocation) and HLA distance-bucket KLD attribution (`intake-5048`: `1-31`, `32-127`, `128-1023`, `>=1024` plus exact recent-window `W=32/128` arm) targeting the two remaining open compaction frontiers — **Qwen4-35B-A3B (`:8070`) at `keep=0.5`** and **`Qwen3.8-27B` at `keep=0.3`** — done when: HAPC blend lifts Qwen4-35B-A3B `keep=0.5` to `>=57/60` (vs dropped GateSight `44/60`) or adds `>=+3` items / cuts KL `>=30%` at `keep=0.3` (probe overhead `<=10%` of 32K prefill), and HLA distance buckets confirm whether `W=128` cuts continuation KLD `>=20%` at matched budget with `16/16` NIAH (triggering `M2` wiring onto `v14.2.1`'s already-landed prefill capture only on GO).",
          "acceptance": "Training-free HAPC + HLA exact-window offline replay targeting Qwen4 keep=0.5 (dropped GateSight frontier) and Qwen3.8 keep=0.3."
        }
      ]
    },
    "RI-261229-05": {
      "required_outcome": "Joint #35898 + #34873 multi-conversation prompt-cache save/restore backport verified on MI210 and Zen 5.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox KV-PROMPTCACHE-SAVE-AND-KEEP-RESTORE-1 in handoffs/active/kv-cache-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/kv-cache-program.md",
          "task_id": "KV-PROMPTCACHE-SAVE-AND-KEEP-RESTORE-1",
          "task_text": "- [ ] **KV-PROMPTCACHE-SAVE-AND-KEEP-RESTORE-1** [inference] Backport upstream `llama.cpp` PR `#35898` (`25c79c8`, `is_other` outgoing-slot prompt-cache save `lcp < last_user_end && lost >= 256`, `intake-4991`, MIT) **together with** companion PR `#34873` (`intake-5027`, protect selected restore entry from eviction during save + strict RAM cap + disk-cache persistence hook) onto experimental `llama.cpp` (`tools/server/server-context.cpp`), adding `test_prompt_cache_save_keeps_the_state_to_restore` — done when: 2-conversation (`>=20K` shared `>=10K` system prompt) and 3-conversation/2-slot replays cut re-evaluated prompt tokens per switch `>=80%`, restore all 3 sessions with `<=64` eval tokens under RAM pressure, never breach cache cap, and hold greedy parity on MI210 and Zen 5.",
          "acceptance": "Joint #35898 + #34873 multi-conversation prompt-cache save/restore backport verified on MI210 and Zen 5."
        }
      ]
    },
    "RI-261229-06": {
      "required_outcome": "Unified H-OPT + Playbook/Maya + Basalt offline MoE cache/offload/lossy-routing replay receipt.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox DS41F-HOPT-BELADY-AND-MAYA-REPLAY-1 in handoffs/active/deepseek-v41-flash-evaluation.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
          "task_id": "DS41F-HOPT-BELADY-AND-MAYA-REPLAY-1",
          "task_text": "- [ ] **DS41F-HOPT-BELADY-AND-MAYA-REPLAY-1** [non-inference] Extend `epyc-inference-research@520484fcb` DS41F/Q38FN `moe_cache` trace replay (`taskset -c 20-23`, zero SSD tier since `1.13 TB` DDR5 holds `765.6 GiB` experts) with: (a) H-OPT Belady OPT & Perfect H-OPT (`H=1..3`) eviction + rejected-draft expert-set overlap on INF-50 spec traces (`intake-4961`), (b) Playbook/Maya PR `#1068` (`intake-4975`, `5031`, `5050`, MIT) under-load CPU-cold vs `<=512 MiB` NPS4 node-local pinned-GPU-hot miss-cost model & global exactly-once ownership checks (`intake-4962`, `5026`), and (c) Basalt PR `#5179` (`intake-4977`, `5032`, `5051`, MIT) default-OFF fixed-denominator share/gap tail suppression + separate original-demand vs accepted-row-only cache learning (and expert-union-per-verify-window telemetry from `intake-4978`) — done when: frozen code/prose traces report hit rates, rejected-draft overlap (`>=+5 pp` over last-token gate), miss-cost crossover, and KLD-bounded lossy operating points with unit tests passing.",
          "acceptance": "Unified H-OPT + Playbook/Maya + Basalt offline MoE cache/offload/lossy-routing replay receipt."
        }
      ]
    },
    "RI-261229-07": {
      "required_outcome": "Cherry-picked #35105 CPU skip + NPS4 chunked AIMD moe-cache prefetch verified on Cool-48T and MI210.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox CPU-MMID-INACTIVE-SKIP-AND-AIMD-PREFETCH-1 in handoffs/active/cpu-decode-roofline-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/cpu-decode-roofline-program.md",
          "task_id": "CPU-MMID-INACTIVE-SKIP-AND-AIMD-PREFETCH-1",
          "task_text": "- [ ] **CPU-MMID-INACTIVE-SKIP-AND-AIMD-PREFETCH-1** [inference] (a) Cherry-pick upstream `llama.cpp` PR `#35105` (`8fac5f1`, skip `src1` activation conversion for `-1` inactive `MUL_MAT_ID` rows, `intake-4963`, MIT) onto experimental `llama.cpp` and A/B on Cool-48T Nodes 2+3 hybrid `-ncmoe` / CPU-share serving, and (b) port H-OPT AIMD prefetch transfer budget `b=floor(s*W/c)` (`s0=0.95`, `x0.8` on overrun, `+0.01`, floor `0.2`, `intake-4961`) + `<=512 MiB` NPS4 node-local `hipHostMalloc` staging chunks (`intake-4962`, `5026`) into experimental MI210 `moe-cache` prefetch (GS-OFF) — done when: `#35105` holds bitwise-identical logits (`>=2%` CPU `MUL_MAT_ID` op-time savings in masked regime), node-local chunks raise H2D bandwidth `>=10%` vs interleaved, and AIMD prefetch delivers `>=3%` paired TPOT reduction at constrained device-cache budget over 3 paired runs with bitwise-identical greedy output.",
          "acceptance": "Cherry-picked #35105 CPU skip + NPS4 chunked AIMD moe-cache prefetch verified on Cool-48T and MI210."
        }
      ]
    },
    "RI-261229-08": {
      "required_outcome": "Typed KL/salvage/variance/wall-receipt + batch-invariance AutoKernel acceptance harness.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox AK-XRAY-SALVAGE-AND-INVARIANCE-GATES-1 in handoffs/active/autokernel-akx-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "AK-XRAY-SALVAGE-AND-INVARIANCE-GATES-1",
          "task_text": "- [ ] **AK-XRAY-SALVAGE-AND-INVARIANCE-GATES-1** [non-inference] Upgrade AutoKernel / INF-82 runner & acceptance contracts in `epyc-inference-research@520484fcb` using `cuda-xray@17c1d2f5` (`intake-4967`, `5028`, MIT; update to `intake-4048`), `ColabFold-CUDA` (`intake-4981`, BEER-WARE), and `Tundra` `167c53d1`/`707f71c9` (`intake-4972`, `5034`, MIT): add typed FP KL (`0.001`) vs exact-integer parity separation, non-promoting `SALVAGE_CANDIDATE` retention, separate `CONTROL_VARIANCE` precedence ahead of paired inference, window-bound telemetry + application-wall receipts, fixed scientific held-back oracles, distinct product/engine/binary provenance digests, and batch-invariant hidden/residual/Q8-tail contraction tests across `T=2,3,4,6,7,8,15,16` — done when: offline synthetic fixtures (finite/poison/tail/integer fails, drifting baseline, malformed JSON, planted contraction-order canary) pass `pytest` and prove fast-but-unverified salvage candidates never auto-promote.",
          "acceptance": "Typed KL/salvage/variance/wall-receipt + batch-invariance AutoKernel acceptance harness."
        }
      ]
    },
    "RI-261229-09": {
      "required_outcome": "Experimental gfx90a GDN occupancy/split-K A/B plus calibrated Tundra KV byte & asymmetric layout receipt.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox V142-SLEEK-GDN-TILE-AND-TUNDRA-KV-AB-1 in handoffs/active/kernel-champion-and-promotion.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/kernel-champion-and-promotion.md",
          "task_id": "V142-SLEEK-GDN-TILE-AND-TUNDRA-KV-AB-1",
          "task_text": "- [ ] **V142-SLEEK-GDN-TILE-AND-TUNDRA-KV-AB-1** [inference] On experimental `llama.cpp` `gfx90a` branch (sealed `v14.2.1` untouched): (a) test Sleek `v0.2.3` (`intake-4979`, `5033`, BSD-3) GDN forward-recurrence value-tile halving (`bv_tile 32->16` pushing grid CTAs `>104` CUs at `VGPR<=64`) plus shape-gated `M=1..16` MMVQ vs split-K/stream-K MMQ crossover (`intake-4979`), and (b) calibrate Tundra `v0.2.0` (`intake-4970`, `4971`, MIT) measured `f16`/`q8_0`/`q4_0` KV admission bytes at `32K`/`64K` (`np=1/4`) plus asymmetric gate/up quant layout dispatch on `gfx90a` wave64 & Cool-48T Zen 5 — done when: GDN tile halving clears `>=5%` kernel speedup with 0-bit parity & `VGPR<=64`, `M=5..16` split-K crossover documents any `>=1.10x` win region, and measured KV bytes + dtype-bound snapshot contracts pass 5-repeat A/A & retrieval checks.",
          "acceptance": "Experimental gfx90a GDN occupancy/split-K A/B plus calibrated Tundra KV byte & asymmetric layout receipt."
        }
      ]
    },
    "RI-261229-10": {
      "required_outcome": "Clean-room hybrid Qwen4 checkpoint spec plus MIT llama.blood AVX-512 grouped shared-prefix KV prototype.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox KV-BLOOD-SHARED-PREFIX-AND-HYBRID-CKPT-SPEC-1 in handoffs/active/kv-cache-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/kv-cache-program.md",
          "task_id": "KV-BLOOD-SHARED-PREFIX-AND-HYBRID-CKPT-SPEC-1",
          "task_text": "- [ ] **KV-BLOOD-SHARED-PREFIX-AND-HYBRID-CKPT-SPEC-1** [non-inference] **STRICT `MITNC-1.0` CLEAN-ROOM FIREWALL (`D1`, ZERO `alesha-pro/llm.asm` code/assembly/test reuse!):** (a) independently specify a native-ggml complete hybrid recovery-unit checkpoint contract (GDN conv/recurrent + QSA indexer + PLE rings + rendered shared-head prompt identity + `llama.blood` PR `#14` atomic model/token/ABI-bound restart-cache identity, `intake-4973`, `5035`, `5036`), and (b) implement a Zen 5 AVX-512 Cool-48T prototype & HTTP attribution replay for `llama.blood` (`intake-4965`, MIT) grouping `<=8` concurrent agent query rows to read shared-prefix KV & dequantized weights once with private-tail online-softmax merge (using deterministic service-replay test fixtures from `intake-4966`) — done when: hybrid checkpoint schema & fail-closed truncation/invalidation tests pass pytest, and Zen 5 grouped-query prototype separates HTTP vs engine-only throughput cleanly with bit-exact greedy parity.",
          "acceptance": "Clean-room hybrid Qwen4 checkpoint spec plus MIT llama.blood AVX-512 grouped shared-prefix KV prototype."
        }
      ]
    },
    "RI-261229-11": {
      "required_outcome": "Experimental gfx90a wave64 shared-prefix multi-agent KV kernel plus clean-room 2D utility dispatch trace/probe.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox V142-BLOOD-SHARED-KV-AND-2D-UTILITY-HIP-1 in handoffs/active/kernel-champion-and-promotion.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/kernel-champion-and-promotion.md",
          "task_id": "V142-BLOOD-SHARED-KV-AND-2D-UTILITY-HIP-1",
          "task_text": "- [ ] **V142-BLOOD-SHARED-KV-AND-2D-UTILITY-HIP-1** [inference] On experimental `llama.cpp` `gfx90a` branch (sealed `v14.2.1` untouched; **STRICT `MITNC-1.0` CLEAN-ROOM FIREWALL `D1`** on `intake-4974`/`5035`): (a) prototype `llama.blood` (`intake-4965`, MIT) `gfx90a` wave64 grouped shared-prefix KV attention (`<=8` agent query rows per workgroup, single shared-KV & weight read + private-suffix online-softmax merge), and (b) trace independent multi-token utility kernel launch overhead on `gfx90a` and prototype clean-room native-ggml 2D affine-stride utility coalescing (with serial fallback for stateful ops) ONLY if trace shows `>=3%` launch overhead — done when: 8-agent shared-prefix decode beats baseline multi-slot attention `>=1.15x` with greedy parity (or reports exact memory-bandwidth ceiling), and 2D utility coalescing either clears `>=3%` step gain with 0-bit parity or halts cleanly on low trace overhead.",
          "acceptance": "Experimental gfx90a wave64 shared-prefix multi-agent KV kernel plus clean-room 2D utility dispatch trace/probe."
        }
      ]
    },
    "RI-261229-12": {
      "required_outcome": "Shelf EXL3-INT8 unpack oracle & gfx90a feasibility plus OneComp QEP KLD/loop-collapse screen.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox QUANT-SHELF-INT8-AND-ONECOMP-QEP-SCREEN-1 in handoffs/active/quantization-and-low-bit.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/quantization-and-low-bit.md",
          "task_id": "QUANT-SHELF-INT8-AND-ONECOMP-QEP-SCREEN-1",
          "task_text": "- [ ] **QUANT-SHELF-INT8-AND-ONECOMP-QEP-SCREEN-1** [non-inference] Offline CPU-only low-bit screens (`Cool-48T Nodes 2+3`, zero GPU): (a) derive an independent scalar + Zen 5 AVX-512 VNNI oracle for Shelf's MIT `EXL3-INT8` `mul24`/`0x00DCD12D` trellis-to-INT8 unpack (`intake-4968`, `5029`, `5030`), audit `kusuriya-labs/Qwen4-35B-A3B-EXL3-INT8` artifact/DFlash2 correspondence, and assess `gfx90a` wave64 INT8 MFMA tiling feasibility, and (b) run `FujitsuResearch/OneCompression` (`intake-5047`, MIT) QEP+GPTQ 4-bit g128 on `Qwen3-4B-Instruct-2507` CPU -> F16 GGUF -> `Q4_K_M` (matched imatrix) vs baseline `Q4_K_M` on `P-KLD-1` + `QUANT-LOOPCHK-1` — done when: Shelf unpack oracle matches scalar bit-for-bit across signedness/overflow fixtures with MFMA feasibility verdict, and OneComp QEP arm records mean KLD ratio vs baseline (`<=0.90x` GO threshold) with `0` loop-collapse flags.",
          "acceptance": "Shelf EXL3-INT8 unpack oracle & gfx90a feasibility plus OneComp QEP KLD/loop-collapse screen."
        }
      ]
    },
    "RI-261229-13": {
      "required_outcome": "Cool-48T Zen 5 Spatial PHOTON training-free VLM patch-grouping speedup and OCR/VL parity receipt.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox VLM-SPATIAL-PHOTON-PATCH-GROUPING-1 in handoffs/active/speech-and-multimodal.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/speech-and-multimodal.md",
          "task_id": "VLM-SPATIAL-PHOTON-PATCH-GROUPING-1",
          "task_text": "- [ ] **VLM-SPATIAL-PHOTON-PATCH-GROUPING-1** [non-inference] Prototype training-free Spatial PHOTON 2D near/far/relevance patch grouping (`intake-4964`, frozen weights, dense attention preserved as bit-reference oracle) on our live `Qwen3.5-VL` / `LightOnOCR` vision encoder running on Cool-48T Zen 5 AVX-512 (`epyc-inference-research@520484fcb`) — done when: frozen 24-image OCR/UI/chart dev + held-out manifest records encoder wall latency vs dense baseline (checking Fujitsu's 9.7x EPYC scaling on Zen 5), exact OCR/VL accuracy retention (`<=1 pp` delta, `0` silent regressions), and go/no-go decision for a follow-on `gfx90a` wave64 vision-encoder port.",
          "acceptance": "Cool-48T Zen 5 Spatial PHOTON training-free VLM patch-grouping speedup and OCR/VL parity receipt."
        }
      ]
    },
    "RI-261229-14": {
      "required_outcome": "Zero-CU SpecDiag L3 classifier + 2DSD lossless oracle/readout-agreement gate + TALA/Polyphase CPU parity receipts.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox SPEC-DSPINE2-SPECDIAG-AND-2DSD-ORACLE-1 in handoffs/active/speculative-decoding.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "SPEC-DSPINE2-SPECDIAG-AND-2DSD-ORACLE-1",
          "task_text": "- [ ] **SPEC-DSPINE2-SPECDIAG-AND-2DSD-ORACLE-1** [non-inference] Zero-GPU diagnostic & oracle gating suite on Zen 5 (`Cool-48T Nodes 2+3`): (a) implement DSpine2 SpecDiag L3 prefix-retrieval distance (`>=4`-gram / fallback `3`-gram) + 7-rule first-rejection classifier (`intake-5014`) over existing `Qwen4-35B-A3B` MTP-1207 & DFlash2 logs (`>=64` prompts `>=8K`), (b) run `SqueezeAILab/2DSD` CPU pytest lossless CascadeVerify oracle (`intake-4989`, Apache-2.0) + Looped-Qwen3.8 v3.1 (`T=3,4`) early-loop argmax agreement predictor (`intake-4988`, GO threshold loop-1 `>=90%` or loop-2 `>=96%`), and (c) run `ddshif/TALA` `absorbed` vs `generate_reference` parity (`intake-5037`, Apache-2.0, `8/8` greedy parity, `abs(diff)<=1e-3`) + `Polyphase-770M` `K`-state vs `K=1` Zen 5 decode latency check (`intake-5039`, MIT, `<=1.15x`) — done when: all 3 CPU receipts emit frozen-manifest metrics and clean go/no-go verdicts gating `M1`/`M4`.",
          "acceptance": "Zero-CU SpecDiag L3 classifier + 2DSD lossless oracle/readout-agreement gate + TALA/Polyphase CPU parity receipts."
        }
      ]
    },
    "RI-261229-15": {
      "required_outcome": "MI210 Qwen4 8K-64K retrieval-cliff and Qwen3.8 DFlash2 KV-share measurements gating M1 drafter pilots.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox SPEC-QWEN4-RETRIEVAL-CLIFF-AND-HSPEC-AUDIT-1 in handoffs/active/speculative-decoding.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "SPEC-QWEN4-RETRIEVAL-CLIFF-AND-HSPEC-AUDIT-1",
          "task_text": "- [ ] **SPEC-QWEN4-RETRIEVAL-CLIFF-AND-HSPEC-AUDIT-1** [inference] On experimental `llama.cpp` `v14.2.1` MI210 (GS-OFF, sealed `:8083` untouched): (a) measure `Qwen4-35B-A3B` DFlash2 vs MTP-1207 acceptance across `8K–64K` repo/RAG prompts binned by SpecDiag L3 distance plus drafter HBM curve (`intake-5014`), and (b) measure `Qwen3.8-27B Q8_0` + `DFlash2-Q8_0` drafter-vs-target KV bytes/token and per-step drafter KV-write share at `-np 1/4/8` (`intake-5046`, H-Spec diagnostic) — done when: 3x paired ABBA reports retrieval-cliff ratio (`>=25%` drop at `d>2K` triggers `M1` DSpine2-lite) and drafter/target KV ratio (`>=1.10x` triggers `M1` H-Spec-lite).",
          "acceptance": "MI210 Qwen4 8K-64K retrieval-cliff and Qwen3.8 DFlash2 KV-share measurements gating M1 drafter pilots."
        }
      ]
    },
    "RI-261229-16": {
      "required_outcome": "Default-OFF <=1 ms CPU SLA-UCB shadow router plus fail-closed VectraFlow-D standing-monitor contract.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox RTG-SLAUCB-SHADOW-AND-VECTRAFLOW-CONTRACT-1 in handoffs/active/routing-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/routing-program.md",
          "task_id": "RTG-SLAUCB-SHADOW-AND-VECTRAFLOW-CONTRACT-1",
          "task_text": "- [ ] **RTG-SLAUCB-SHADOW-AND-VECTRAFLOW-CONTRACT-1** [non-inference] In `epyc-orchestrator@ecc70ee5e` (`src/routing/`): (a) port `jicheng9617/sla-ucb@d68ff175` (`intake-4994`, `5023`: shared-$V^{-1}$ Sherman-Morrison ridge heads for quality, on-time, token cost, reliability; LCB floors / UCB ceilings; safe fallback) as a default-OFF shadow scorer replaying logged role routes, and (b) specify a fail-closed typed-decision Jev adapter & advisory standing-filter shadow monitor contract (`intake-5003`, `5004`, `brown-db/vectraflow-d`, MIT) over archived orchestrator diagnostic streams (preserving explicit-role/vision/long-context guards) — done when: SLA-UCB runs `<=1 ms` P99 on 1 Zen 5 core (`K<=12, D=5, p=36`), reduces certified-round on-time floor misses vs Mean-gate with paired CI, VectraFlow-D adapter/crash-replay fixtures pass, and `pytest` + `ruff` are green.",
          "acceptance": "Default-OFF <=1 ms CPU SLA-UCB shadow router plus fail-closed VectraFlow-D standing-monitor contract."
        }
      ]
    },
    "RI-261229-17": {
      "required_outcome": "Total-token-equalized ProvGauge Lift/Regime/Grader-Audit harness wired into MemRL/UTM-V6 evaluation.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox MEM-PROVGAUGE-LIFT-AND-GRADER-AUDIT-1 in handoffs/active/memory-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/memory-program.md",
          "task_id": "MEM-PROVGAUGE-LIFT-AND-GRADER-AUDIT-1",
          "task_text": "- [ ] **MEM-PROVGAUGE-LIFT-AND-GRADER-AUDIT-1** [non-inference] Upgrade `epyc-orchestrator@ecc70ee5e` `memdelta_controlled_matrix.py` with `ProvSight/ProvGauge@5fb7ffa3` (`intake-4995`, `5024`, Apache-2.0) audit tiers: `closed_book` Wilson regime label, `random`, `BM25` (`k1=1.2, b=0.75`) and `doc_order` baselines matched at exact per-question reader-tokenizer evidence-token budget, **total-token-amortized ingest tier** (charging extraction/summarization tokens!), exact McNemar + paired score interval + Holm 5-pt margin decision rule, and multi-provider Grader Audit panel (`kappa` + per-arm disagreement table) — done when: offline synthetic oracle/distractor/BM25-as-client fixtures reproduce ProvGauge's decision verdicts (`>=9/12`, zero wrong-direction flips) and a 100-question CPU local-judge smoke emits Markdown+JSON with input SHA-256s.",
          "acceptance": "Total-token-equalized ProvGauge Lift/Regime/Grader-Audit harness wired into MemRL/UTM-V6 evaluation."
        }
      ]
    },
    "RI-261229-18": {
      "required_outcome": "Closed-form benchrel reliability diagnostics and coverage-constrained lambda-star-6 subset selector.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox EV-BENCHREL-RELIABILITY-AND-LAMBDA-GATE-1 in handoffs/active/eval-tower-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/eval-tower-program.md",
          "task_id": "EV-BENCHREL-RELIABILITY-AND-LAMBDA-GATE-1",
          "task_text": "- [ ] **EV-BENCHREL-RELIABILITY-AND-LAMBDA-GATE-1** [non-inference] Port `benchrel` exact closed-form reliability decomposition (`intake-4996`, `5040`, `5049`, `hardy-education/benchmark_reliability`, MIT: status-preserving balanced REML / incomplete-matrix dispatch, cohort-specific reliability curves, and coverage-constrained binary $\\lambda^\\star_6$ + signed item-rest subset selector with strict population separation between selection & holdout) into `epyc-orchestrator@ecc70ee5e` AutoPilot/AutoKernel keep-or-revert diagnostics — done when: Python adapter matches pinned R reference closed-form outputs across interior & boundary fixtures, equal-budget prefix replay compares $\\lambda^\\star_6$ vs random on AutoPilot/AutoKernel strata without touching live holdout locks, and `pytest` + `ruff` pass.",
          "acceptance": "Closed-form benchrel reliability diagnostics and coverage-constrained lambda-star-6 subset selector."
        }
      ]
    },
    "RI-261229-19": {
      "required_outcome": "5-module RSI/Trinity skill routing, msgboard SQLite idempotent relay, s3 overlap audit, and cache-denominator telemetry.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox AP-RSI-TRINITY-MSGBOARD-AND-OVERLAP-AUDIT-1 in handoffs/active/autopilot-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/autopilot-program.md",
          "task_id": "AP-RSI-TRINITY-MSGBOARD-AND-OVERLAP-AUDIT-1",
          "task_text": "- [ ] **AP-RSI-TRINITY-MSGBOARD-AND-OVERLAP-AUDIT-1** [non-inference] Consolidate 4 bounded pure-CPU orchestrator primitives in `epyc-orchestrator@ecc70ee5e`: (a) RSI-Galaxy 5-module (`Prompt`/`Plan`/`Tool`/`Memory`/`Compact`) selective mutation interface (`intake-4997`) + Trinity capability-card compatible skill-bank routing & selective parent inheritance (`intake-4998`, `5041`, MIT), (b) `huggingface/msgboard` (`intake-5002`, Apache-2.0) single-writer SQLite commit-before-ack + idempotent `request_id` dedup + cursor resume wired into `SQLiteSessionStore` / `SWARM-RELAY-DOV`, (c) `s^3` (`intake-5015`) delegation overlap `(V-U)/V` vs budget-matched best-of-N audit over `>=50` logged delegation traces, and (d) hierarchical request-hit vs token-hit cache-denominator & failure-epoch telemetry (`intake-5018`, External Content Quarantine) — done when: crash-restart/idempotency/routing unit tests pass `pytest` + `ruff` and offline trace audit emits overlap + cache-denominator receipts.",
          "acceptance": "5-module RSI/Trinity skill routing, msgboard SQLite idempotent relay, s3 overlap audit, and cache-denominator telemetry."
        }
      ]
    },
    "RI-261229-20": {
      "required_outcome": "Apache-2.0 SkillSpector SkillBank admission gate plus independently authored alert-only Alderson host-defense replay.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox SEC-SKILLSPECTOR-ADMISSION-AND-DEFENSE-REPLAY-1 in handoffs/active/stack-lifecycle-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/stack-lifecycle-program.md",
          "task_id": "SEC-SKILLSPECTOR-ADMISSION-AND-DEFENSE-REPLAY-1",
          "task_text": "- [ ] **SEC-SKILLSPECTOR-ADMISSION-AND-DEFENSE-REPLAY-1** [non-inference] (a) Integrate `NVIDIA/SkillSpector` (`intake-5006`, Apache-2.0, 71 vulnerability patterns / 17 categories) + `NVIDIA/skills` (`intake-5045`) content-digest, signed/unsigned inventory, and skill-card admission checks into `epyc-orchestrator@ecc70ee5e` SkillBank pre-install gate (fail-closed on malformed/stale artifacts), and (b) build an **independently authored** 7-domain alert-only defensive host-monitoring replay comparing `Alderson` (`intake-4604`, Apache-2.0) on held-out HTTP/log fixtures before any blocking (**STRICT `MITNC-1.0` FIREWALL `D1`**: ZERO code, rules, or dataset items copied from `inclusionAI/cyber-jev-bench` `intake-5005`!) — done when: synthetic benign/adversarial skill fixtures verify fail-closed admission, and alert-only host-defense replay reports per-domain FPR/TPR with `pytest` + `ruff` green.",
          "acceptance": "Apache-2.0 SkillSpector SkillBank admission gate plus independently authored alert-only Alderson host-defense replay."
        }
      ]
    },
    "RI-261229-21": {
      "required_outcome": "Zero-CU local MI210/Cool-48T screens of released Apache-2.0 OCC-4B-GGUF and Qwen4-35B-A3B-dsh-adapted-GGUF.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox EVAL-OCC4B-AND-QWEN4-DSH-GGUF-LOCAL-1 in handoffs/active/context-and-token-economy.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/context-and-token-economy.md",
          "task_id": "EVAL-OCC4B-AND-QWEN4-DSH-GGUF-LOCAL-1",
          "task_text": "- [ ] **EVAL-OCC4B-AND-QWEN4-DSH-GGUF-LOCAL-1** [inference] Zero-CU local GGUF screens on MI210 (`v14.2.1` GS-OFF) & Cool-48T Nodes 2+3 using released Apache-2.0 artifacts: (a) `occ-ai/OCC-4B-GGUF` (`2.59 GB` IQ4_XS vs Q8_0, `intake-4999`, `5000`, `5001`) on `ms.search`/`ms.expand` 24-dev + 24-heldout multi-hop trace navigation & Qwen tool-template conformance vs `Qwen3.5-4B`, and (b) offline-merged `harness-hub/Qwen4-35B-A3B-dsh-adapted-GGUF` Q8_0 (`intake-5012`, `5013`, `5044`) vs base `Qwen4-35B-A3B` Q8_0 across `low`/`high`/`xhigh` × 3 fresh token caps using `E-2`/`E-4` all-attempt & common-success denominators (keeping own-harness RL blocked per `HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO -8.00 pp`) — done when: paired local receipts report accuracy, tool-ID conformance, all-attempt token cost, and tok/s deciding promotion to `ms.search` or effort-budget roles.",
          "acceptance": "Zero-CU local MI210/Cool-48T screens of released Apache-2.0 OCC-4B-GGUF and Qwen4-35B-A3B-dsh-adapted-GGUF."
        }
      ]
    },
    "RI-261229-22": {
      "required_outcome": "<=3 G4-h (<=38 CU) TorchSpec v2 capture-once hidden-state replay and anchor-resampling pilot for paused DFlash2 drafter.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox COLAB-TORCHSPEC-V2-DF2-REPLAY-PILOT-1 in handoffs/active/colab-training-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-TORCHSPEC-V2-DF2-REPLAY-PILOT-1",
          "task_text": "- [ ] **COLAB-TORCHSPEC-V2-DF2-REPLAY-PILOT-1** [inference] Execute a Dec-8-approved **`<=3 G4-h` (`<=38 CU`)** Colab S4 pilot validating `TorchSpec v2` (`intake-5010`, `5043`, MIT; update to `intake-4856`) capture-once hidden-state replay + epoch-specific anchor resampling (`anchors.py` adjacent-supervision eligibility, wrapped-rank ordering fix, dense vs strided schedules over immutable target hidden states, and Drive interrupt-resume smoke) for our paused `DS41F-1214` / `Qwen4` DFlash2 drafter (`COLAB-DS41F-1214-DFLASH2-DRAFTER-1`), plus Zen 5 SMG token-ID/loss-mask parity check — done when: synthetic anchor/offset parity passes, interrupted Drive resume matches continuous replay bit-for-bit, capture-once epoch-2 speedup is measured, and dense vs strided anchor ablation reports held-out MAL within `<=38 CU`.",
          "acceptance": "<=3 G4-h (<=38 CU) TorchSpec v2 capture-once hidden-state replay and anchor-resampling pilot for paused DFlash2 drafter."
        }
      ]
    },
    "RI-261229-23": {
      "required_outcome": "<=5 G4-h (<=62 CU) two-seed TILDA vs SDPO vs GRPO Qwen3-4B-Thinking self-distillation pilot on Colab S4.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox COLAB-TILDA-4B-SELF-DISTILL-PILOT-1 in handoffs/active/colab-training-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-TILDA-4B-SELF-DISTILL-PILOT-1",
          "task_text": "- [ ] **COLAB-TILDA-4B-SELF-DISTILL-PILOT-1** [inference] Execute a Dec-8-approved **`<=5 G4-h` (`<=62 CU`)** two-seed Colab S4 pilot comparing `TILDA` (`logaddexp` arithmetic mixture of reference & prompted-teacher probabilities, `intake-5011`) against `SDPO` ($\\lambda=1$) and `GRPO` on `Qwen3-4B-Thinking-2507` with shared sampling/external verifier, disjoint train/selection/150-item held-out splits, and periodic Drive checkpoints (`INF-89`) — done when: `lambda` is tuned strictly on selection data, held-out results report paired accuracy, `pass@4` coverage, and reasoning-length distributions against the predeclared `>=+3 pp` over SDPO (paired 95% lower bound `>0`, `<=1 pp` `pass@4` loss) gate within `<=62 CU`.",
          "acceptance": "<=5 G4-h (<=62 CU) two-seed TILDA vs SDPO vs GRPO Qwen3-4B-Thinking self-distillation pilot on Colab S4."
        }
      ]
    },
    "RI-261229-24": {
      "required_outcome": "Monitor trigger-gated Colab pilots at 0.00 CU: DSpine2/H-Spec (<=4 G4-h), RSI-Galaxy SFT (<=3-4 G4-h), s3 swarm RL (<=2 G4-h), Skill2Env (76.667 CU), 27B PHOTON, PHOTON-v2, own-harness RL.",
      "review_status": "closed-with-basis",
      "review_basis": "Held strictly at 0.00 CU in M1 until local P9/P12 gates or permissive code release clear.",
      "task_refs": []
    },
    "RI-261229-25": {
      "required_outcome": "Monitor llama.cpp #34469 (--swa-full swa_keep_all) pending SWA role promotion & issue #36076, and #35007 single-device disk read-ahead pending measured storage stalls.",
      "review_status": "closed-with-basis",
      "review_basis": "Monitored in M2; avoids unnecessary llama.cpp patch surface.",
      "task_refs": []
    },
    "RI-261229-26": {
      "required_outcome": "Monitor MOBIUS-1 30B selective verifier and multimodal/extension decision heads pending P1 Flash ROCm 6.2 parity and v5 comparison.",
      "review_status": "closed-with-basis",
      "review_basis": "Monitored in M3; sequenced behind P1 text parity.",
      "task_refs": []
    },
    "RI-261229-27": {
      "required_outcome": "Monitor MI210 GPU execution of 2DSD Ouro/Dory, TALA 450M BW, Polyphase 140M, and Shelf persistent device loop pending P7/P9 zero-CU CPU oracles.",
      "review_status": "closed-with-basis",
      "review_basis": "Monitored in M4; avoids premature GPU work before CPU oracles pass.",
      "task_refs": []
    },
    "RI-261229-28": {
      "required_outcome": "Monitor NVIDIA US20260203103A1 domain-grouped MoE batching, Nested-MoE released lossy routing-tier checkpoints (4584/4585), and Shelf PLE-ngram4/6/8.",
      "review_status": "closed-with-basis",
      "review_basis": "Monitored in M5; gated on P4 expert-union telemetry and routing-tier demand.",
      "task_refs": []
    },
    "RI-261229-29": {
      "required_outcome": "Monitor low-priority geometry/molecular literature (MIRAGE 5008/5009 & Hessian interatomic potentials 5017) at 0.00 CU.",
      "review_status": "closed-with-basis",
      "review_basis": "Monitored at 0.00 CU in M6 pending explicit operator geometry or chemistry consumer.",
      "task_refs": []
    },
    "RI-261229-30": {
      "required_outcome": "Record all 13 exact KB re-encounters and Daniele's attached notes on existing entries (4048, 1801, 4604, 4432..4434, 4728/4729, 4584/4585, 4856, 4903/4904, 4929) without creating duplicate entries.",
      "review_status": "closed-with-basis",
      "review_basis": "Knowledge-only re-encounter ledger K1 preserving deduplicated KB and operator annotations.",
      "task_refs": []
    },
    "RI-261229-31": {
      "required_outcome": "Record unanchored OCC_Technical_Report.pdf fallback custody (covered by 108 KB anchored 4999-5001) and pre-alpha anomalyco/blood language boundaries.",
      "review_status": "closed-with-basis",
      "review_basis": "Knowledge-only custody receipt K2.",
      "task_refs": []
    },
    "RI-261229-32": {
      "required_outcome": "Decline all code, assembly, kernel, test, or dataset reuse from non-claude licensed repos (alesha-pro/llm.asm 4973/4974/5035; inclusionAI/cyber-jev-bench 5005) and copyleft live-weights (Aero-by-AI/live-weights 5007).",
      "review_status": "closed-with-basis",
      "review_basis": "Explicit license-firewall decline D1; zero code or item reuse.",
      "task_refs": []
    },
    "RI-261229-33": {
      "required_outcome": "Decline direct dependency on Blackwell CuTe/PTX kernels (Sleek 4980), RDNA4 gfx1201/ROCm 10.2 binaries (Shelf 4968/4969), Ampere sm_86 CUDA binaries (Tundra 4970), Hexagon v81 HMX packs (4984), SGLang FP8 CUDA graphs (5014), and pre-alpha Blood compiler (4966).",
      "review_status": "closed-with-basis",
      "review_basis": "Explicit hardware/toolchain dependency decline D2.",
      "task_refs": []
    },
    "RI-261229-34": {
      "required_outcome": "Decline llama.cpp disk-backed O_DIRECT MoE tier for DS41F (4962), KVzip reconstruction scorer as HAPC base (4993), and retrofitting TALA or Polyphase architectures onto pretrained production models (4985/4990).",
      "review_status": "closed-with-basis",
      "review_basis": "Explicit architecture & host-capacity decline D3.",
      "task_refs": []
    },
    "RI-261229-35": {
      "required_outcome": "Decline Colab GPU spend (0 G4-h) on molecular Hessian potentials (5017), decline treating unverified screenshot cache claims (5018) as empirical proof, and decline own-harness Qwen4 RL retraining while HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO (-8.00 pp) stands (5012/5044).",
      "review_status": "closed-with-basis",
      "review_basis": "Explicit scope, quarantine, and empirical-gate decline D4.",
      "task_refs": []
    },
    "RI-261229-36": {
      "required_outcome": "Decline time-average primal-dual virtual-queue routing (4994) and root-privileged cross-process live memory weight mutation on serving hosts (5007).",
      "review_status": "closed-with-basis",
      "review_basis": "Explicit algorithmic & security-boundary decline D5.",
      "task_refs": []
    }
  },
  "proposed_tasks": [
    {
      "owner": "handoffs/active/routing-program.md",
      "task_text": "- [ ] **MOBIUS-FLASH-ROCM62-AND-V5-PAIRED-1** [inference] Pin `vllm-sr/mobius-1-flash` BF16 (`15.7 GiB`) and `mobius-1-flash-INT4` (`6.4 GiB`, group-32 packing, `intake-4982`, `5019`, `5020`, Apache-2.0), verify PyTorch ROCm 6.2 `gfx90a` operator parity against CPU FP32 across `32` frozen text/question fixtures (single input read + `layers 5-16` looped twice with FP32 half-step readout), and run a **4-arm paired comparison against BOTH live GPU[0] decision models** (`launch_manifest.yaml` `15.33 GiB` combined): **(A1)** `:8198` `KnowLine-4B` DM-LoRA v5 (`5.06 GiB`, `30.8 ms` warm, `eo@69ca1fc30` `dm_fast_worker_gate=0.95`), **(A2)** `:8197` `elephant-1-decision.Q8_0` (`10.27 GiB`, `32.7 ms` warm, domain/`K<=4`/multi-step chain decider), **(B)** zero-shot `MOBIUS-1 Flash` (BF16 & INT4), and **(C)** custom DM-LoRA-adapted `MOBIUS-1 Flash` from `COLAB-MOBIUS-FLASH-DMLORA-V5-1`, evaluated across `TD-16`, `TD-17`, `TD-19` (`known`/abstention/ECE), `60-QID T4` holdout, and `td_dm_single_fact_sensitivity_v1.json` (`400` pairs + `400` inert controls) to decide across 4 topologies (replace `:8197`, replace `:8198`, consolidate BOTH into 1 `6.4 GiB` INT4 server via frozen-core LoRA non-interference reclaiming `~8.9 GiB` VRAM, or cross-model actor-critic pairing) — done when: ROCm 6.2 parity (`max abs(prob diff) <= 1e-3`) passes on MI210 (or halts cleanly on unsupported op), and all 4 arms report per-suite accuracy, AUROC/NLL/ECE, directional flip/inert invariance, pairwise actor-critic disagreement complementarity, p50/p95 latency, and VRAM with task-cluster CIs."
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-MOBIUS-FLASH-DMLORA-V5-1** [inference] Execute a Dec-8-approved **`<=1.5 G4-h` (`<=18 CU`)** Colab S4 pilot training a custom `DM-LoRA` adapter (`r=16, alpha=32`, following MOBIUS's frozen-core LoRA extension architecture in `semantic-router #10366`, `intake-4982`, `5020`, Apache-2.0) on `vllm-sr/mobius-1-flash` (`15.7 GiB` BF16) using our existing leak-free `/mnt/raid0/llm/artifacts/dm_lora_v5_train/` dataset (`EIR@aa89d0527`, `4/4 SHA256SUMS OK`: `2,637` train / `437` val / `80` `post_specialist` hardneg_val rows across `pre_routing`, `fast_worker_gate`, `post_frontdoor`, `post_specialist`; `0/60` T4 holdout overlap, `0/1200` sensitivity overlap), mapping discrete edge labels directly to MOBIUS's `Choice`/`Yes-No` readout-head cross-entropy (preceded by a 2-min gradient/determinism smoke, plus per-edge temperature calibration on `val` only) AND verifying frozen-core non-interference on `TD-16`/`TD-17` when the adapter is toggled OFF (confirming one instance can serve both `:8197` domain/chain and `:8198` transition roles!) — done when: adapter trains cleanly within `<=18 CU`, clears `val` + `hardneg_val` AUROC/NLL/directional-flip improvement over zero-shot MOBIUS-1 Flash with zero frozen-core regression, and exports versioned safetensors + SHA-256 manifest for `MOBIUS-FLASH-ROCM62-AND-V5-PAIRED-1` Arm C."
    },
    {
      "owner": "handoffs/active/routing-program.md",
      "task_text": "- [ ] **MOBIUS-FLASH-LLAMACPP-LOOP-CONTRACT-1** [non-inference] Author a fail-closed GGUF metadata, converter, and graph-execution specification in `epyc-inference-research@520484fcb` (grounded in `semantic-router` `#10366`/`#10372`, `intake-5020`, `5021`, `4984`) covering explicit 3-block half-step recurrence, per-pass state isolation, bidirectional branch masks, optional LoRA adapter attachment, and zero-decode answer-code readout for both `gfx90a` and Zen 5 CPU (refusing silently unlooped loads) — done when: schema/converter contract and synthetic multi-pass unit fixtures pass CPU pytest with fail-closed rejection of unrecognized recurrence metadata, ready to implement on `llama.cpp` if `MOBIUS-FLASH-ROCM62-AND-V5-PAIRED-1` clears GO."
    },
    {
      "owner": "handoffs/active/long-context-program.md",
      "task_text": "- [ ] **KVC-HAPC-AND-HLA-WINDOW-REPLAY-1** [non-inference] Grounded on live `v14.2.1@afb3717a1` (where `KVC-GATESIGHT-HIPGRAPH-SAFE-CAPTURE-1` CLOSED at `106.91 t/s` GS-ON, `512/512` parity, `60/60 @ keep=0.5` on `:8083` `Qwen3.8-27B`, `EIR@520484fcb`, `eo@ecc70ee5e`, while `KVC-GATESIGHT-QWEN4-ESTIMATOR-1` was DROPPED at `keep=0.5` `44/60`): extend `epyc-inference-research@520484fcb` KV-compaction offline harnesses (`ea_pool_60items` & `NEW-16` ChunkKV/SnapKV CPU harness on Cool-48T Nodes 2+3) with training-free HAPC (`intake-4993`, `5022`, `lili1501/hapc-reserach@be32d1e2`: 5 Appendix-A generic probe questions, rank-normalized 50/50 probe-attention blend, rare-section protection, same-total per-head allocation) and HLA distance-bucket KLD attribution (`intake-5048`: `1-31`, `32-127`, `128-1023`, `>=1024` plus exact recent-window `W=32/128` arm) targeting the two remaining open compaction frontiers — **Qwen4-35B-A3B (`:8070`) at `keep=0.5`** and **`Qwen3.8-27B` at `keep=0.3`** — done when: HAPC blend lifts Qwen4-35B-A3B `keep=0.5` to `>=57/60` (vs dropped GateSight `44/60`) or adds `>=+3` items / cuts KL `>=30%` at `keep=0.3` (probe overhead `<=10%` of 32K prefill), and HLA distance buckets confirm whether `W=128` cuts continuation KLD `>=20%` at matched budget with `16/16` NIAH (triggering `M2` wiring onto `v14.2.1`'s already-landed prefill capture only on GO)."
    },
    {
      "owner": "handoffs/active/kv-cache-program.md",
      "task_text": "- [ ] **KV-PROMPTCACHE-SAVE-AND-KEEP-RESTORE-1** [inference] Backport upstream `llama.cpp` PR `#35898` (`25c79c8`, `is_other` outgoing-slot prompt-cache save `lcp < last_user_end && lost >= 256`, `intake-4991`, MIT) **together with** companion PR `#34873` (`intake-5027`, protect selected restore entry from eviction during save + strict RAM cap + disk-cache persistence hook) onto experimental `llama.cpp` (`tools/server/server-context.cpp`), adding `test_prompt_cache_save_keeps_the_state_to_restore` — done when: 2-conversation (`>=20K` shared `>=10K` system prompt) and 3-conversation/2-slot replays cut re-evaluated prompt tokens per switch `>=80%`, restore all 3 sessions with `<=64` eval tokens under RAM pressure, never breach cache cap, and hold greedy parity on MI210 and Zen 5."
    },
    {
      "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "task_text": "- [ ] **DS41F-HOPT-BELADY-AND-MAYA-REPLAY-1** [non-inference] Extend `epyc-inference-research@520484fcb` DS41F/Q38FN `moe_cache` trace replay (`taskset -c 20-23`, zero SSD tier since `1.13 TB` DDR5 holds `765.6 GiB` experts) with: (a) H-OPT Belady OPT & Perfect H-OPT (`H=1..3`) eviction + rejected-draft expert-set overlap on INF-50 spec traces (`intake-4961`), (b) Playbook/Maya PR `#1068` (`intake-4975`, `5031`, `5050`, MIT) under-load CPU-cold vs `<=512 MiB` NPS4 node-local pinned-GPU-hot miss-cost model & global exactly-once ownership checks (`intake-4962`, `5026`), and (c) Basalt PR `#5179` (`intake-4977`, `5032`, `5051`, MIT) default-OFF fixed-denominator share/gap tail suppression + separate original-demand vs accepted-row-only cache learning (and expert-union-per-verify-window telemetry from `intake-4978`) — done when: frozen code/prose traces report hit rates, rejected-draft overlap (`>=+5 pp` over last-token gate), miss-cost crossover, and KLD-bounded lossy operating points with unit tests passing."
    },
    {
      "owner": "handoffs/active/cpu-decode-roofline-program.md",
      "task_text": "- [ ] **CPU-MMID-INACTIVE-SKIP-AND-AIMD-PREFETCH-1** [inference] (a) Cherry-pick upstream `llama.cpp` PR `#35105` (`8fac5f1`, skip `src1` activation conversion for `-1` inactive `MUL_MAT_ID` rows, `intake-4963`, MIT) onto experimental `llama.cpp` and A/B on Cool-48T Nodes 2+3 hybrid `-ncmoe` / CPU-share serving, and (b) port H-OPT AIMD prefetch transfer budget `b=floor(s*W/c)` (`s0=0.95`, `x0.8` on overrun, `+0.01`, floor `0.2`, `intake-4961`) + `<=512 MiB` NPS4 node-local `hipHostMalloc` staging chunks (`intake-4962`, `5026`) into experimental MI210 `moe-cache` prefetch (GS-OFF) — done when: `#35105` holds bitwise-identical logits (`>=2%` CPU `MUL_MAT_ID` op-time savings in masked regime), node-local chunks raise H2D bandwidth `>=10%` vs interleaved, and AIMD prefetch delivers `>=3%` paired TPOT reduction at constrained device-cache budget over 3 paired runs with bitwise-identical greedy output."
    },
    {
      "owner": "handoffs/active/autokernel-akx-program.md",
      "task_text": "- [ ] **AK-XRAY-SALVAGE-AND-INVARIANCE-GATES-1** [non-inference] Upgrade AutoKernel / INF-82 runner & acceptance contracts in `epyc-inference-research@520484fcb` using `cuda-xray@17c1d2f5` (`intake-4967`, `5028`, MIT; update to `intake-4048`), `ColabFold-CUDA` (`intake-4981`, BEER-WARE), and `Tundra` `167c53d1`/`707f71c9` (`intake-4972`, `5034`, MIT): add typed FP KL (`0.001`) vs exact-integer parity separation, non-promoting `SALVAGE_CANDIDATE` retention, separate `CONTROL_VARIANCE` precedence ahead of paired inference, window-bound telemetry + application-wall receipts, fixed scientific held-back oracles, distinct product/engine/binary provenance digests, and batch-invariant hidden/residual/Q8-tail contraction tests across `T=2,3,4,6,7,8,15,16` — done when: offline synthetic fixtures (finite/poison/tail/integer fails, drifting baseline, malformed JSON, planted contraction-order canary) pass `pytest` and prove fast-but-unverified salvage candidates never auto-promote."
    },
    {
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "task_text": "- [ ] **V142-SLEEK-GDN-TILE-AND-TUNDRA-KV-AB-1** [inference] On experimental `llama.cpp` `gfx90a` branch (sealed `v14.2.1` untouched): (a) test Sleek `v0.2.3` (`intake-4979`, `5033`, BSD-3) GDN forward-recurrence value-tile halving (`bv_tile 32->16` pushing grid CTAs `>104` CUs at `VGPR<=64`) plus shape-gated `M=1..16` MMVQ vs split-K/stream-K MMQ crossover (`intake-4979`), and (b) calibrate Tundra `v0.2.0` (`intake-4970`, `4971`, MIT) measured `f16`/`q8_0`/`q4_0` KV admission bytes at `32K`/`64K` (`np=1/4`) plus asymmetric gate/up quant layout dispatch on `gfx90a` wave64 & Cool-48T Zen 5 — done when: GDN tile halving clears `>=5%` kernel speedup with 0-bit parity & `VGPR<=64`, `M=5..16` split-K crossover documents any `>=1.10x` win region, and measured KV bytes + dtype-bound snapshot contracts pass 5-repeat A/A & retrieval checks."
    },
    {
      "owner": "handoffs/active/kv-cache-program.md",
      "task_text": "- [ ] **KV-BLOOD-SHARED-PREFIX-AND-HYBRID-CKPT-SPEC-1** [non-inference] **STRICT `MITNC-1.0` CLEAN-ROOM FIREWALL (`D1`, ZERO `alesha-pro/llm.asm` code/assembly/test reuse!):** (a) independently specify a native-ggml complete hybrid recovery-unit checkpoint contract (GDN conv/recurrent + QSA indexer + PLE rings + rendered shared-head prompt identity + `llama.blood` PR `#14` atomic model/token/ABI-bound restart-cache identity, `intake-4973`, `5035`, `5036`), and (b) implement a Zen 5 AVX-512 Cool-48T prototype & HTTP attribution replay for `llama.blood` (`intake-4965`, MIT) grouping `<=8` concurrent agent query rows to read shared-prefix KV & dequantized weights once with private-tail online-softmax merge (using deterministic service-replay test fixtures from `intake-4966`) — done when: hybrid checkpoint schema & fail-closed truncation/invalidation tests pass pytest, and Zen 5 grouped-query prototype separates HTTP vs engine-only throughput cleanly with bit-exact greedy parity."
    },
    {
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "task_text": "- [ ] **V142-BLOOD-SHARED-KV-AND-2D-UTILITY-HIP-1** [inference] On experimental `llama.cpp` `gfx90a` branch (sealed `v14.2.1` untouched; **STRICT `MITNC-1.0` CLEAN-ROOM FIREWALL `D1`** on `intake-4974`/`5035`): (a) prototype `llama.blood` (`intake-4965`, MIT) `gfx90a` wave64 grouped shared-prefix KV attention (`<=8` agent query rows per workgroup, single shared-KV & weight read + private-suffix online-softmax merge), and (b) trace independent multi-token utility kernel launch overhead on `gfx90a` and prototype clean-room native-ggml 2D affine-stride utility coalescing (with serial fallback for stateful ops) ONLY if trace shows `>=3%` launch overhead — done when: 8-agent shared-prefix decode beats baseline multi-slot attention `>=1.15x` with greedy parity (or reports exact memory-bandwidth ceiling), and 2D utility coalescing either clears `>=3%` step gain with 0-bit parity or halts cleanly on low trace overhead."
    },
    {
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "task_text": "- [ ] **QUANT-SHELF-INT8-AND-ONECOMP-QEP-SCREEN-1** [non-inference] Offline CPU-only low-bit screens (`Cool-48T Nodes 2+3`, zero GPU): (a) derive an independent scalar + Zen 5 AVX-512 VNNI oracle for Shelf's MIT `EXL3-INT8` `mul24`/`0x00DCD12D` trellis-to-INT8 unpack (`intake-4968`, `5029`, `5030`), audit `kusuriya-labs/Qwen4-35B-A3B-EXL3-INT8` artifact/DFlash2 correspondence, and assess `gfx90a` wave64 INT8 MFMA tiling feasibility, and (b) run `FujitsuResearch/OneCompression` (`intake-5047`, MIT) QEP+GPTQ 4-bit g128 on `Qwen3-4B-Instruct-2507` CPU -> F16 GGUF -> `Q4_K_M` (matched imatrix) vs baseline `Q4_K_M` on `P-KLD-1` + `QUANT-LOOPCHK-1` — done when: Shelf unpack oracle matches scalar bit-for-bit across signedness/overflow fixtures with MFMA feasibility verdict, and OneComp QEP arm records mean KLD ratio vs baseline (`<=0.90x` GO threshold) with `0` loop-collapse flags."
    },
    {
      "owner": "handoffs/active/speech-and-multimodal.md",
      "task_text": "- [ ] **VLM-SPATIAL-PHOTON-PATCH-GROUPING-1** [non-inference] Prototype training-free Spatial PHOTON 2D near/far/relevance patch grouping (`intake-4964`, frozen weights, dense attention preserved as bit-reference oracle) on our live `Qwen3.5-VL` / `LightOnOCR` vision encoder running on Cool-48T Zen 5 AVX-512 (`epyc-inference-research@520484fcb`) — done when: frozen 24-image OCR/UI/chart dev + held-out manifest records encoder wall latency vs dense baseline (checking Fujitsu's 9.7x EPYC scaling on Zen 5), exact OCR/VL accuracy retention (`<=1 pp` delta, `0` silent regressions), and go/no-go decision for a follow-on `gfx90a` wave64 vision-encoder port."
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **SPEC-DSPINE2-SPECDIAG-AND-2DSD-ORACLE-1** [non-inference] Zero-GPU diagnostic & oracle gating suite on Zen 5 (`Cool-48T Nodes 2+3`): (a) implement DSpine2 SpecDiag L3 prefix-retrieval distance (`>=4`-gram / fallback `3`-gram) + 7-rule first-rejection classifier (`intake-5014`) over existing `Qwen4-35B-A3B` MTP-1207 & DFlash2 logs (`>=64` prompts `>=8K`), (b) run `SqueezeAILab/2DSD` CPU pytest lossless CascadeVerify oracle (`intake-4989`, Apache-2.0) + Looped-Qwen3.8 v3.1 (`T=3,4`) early-loop argmax agreement predictor (`intake-4988`, GO threshold loop-1 `>=90%` or loop-2 `>=96%`), and (c) run `ddshif/TALA` `absorbed` vs `generate_reference` parity (`intake-5037`, Apache-2.0, `8/8` greedy parity, `abs(diff)<=1e-3`) + `Polyphase-770M` `K`-state vs `K=1` Zen 5 decode latency check (`intake-5039`, MIT, `<=1.15x`) — done when: all 3 CPU receipts emit frozen-manifest metrics and clean go/no-go verdicts gating `M1`/`M4`."
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **SPEC-QWEN4-RETRIEVAL-CLIFF-AND-HSPEC-AUDIT-1** [inference] On experimental `llama.cpp` `v14.2.1` MI210 (GS-OFF, sealed `:8083` untouched): (a) measure `Qwen4-35B-A3B` DFlash2 vs MTP-1207 acceptance across `8K–64K` repo/RAG prompts binned by SpecDiag L3 distance plus drafter HBM curve (`intake-5014`), and (b) measure `Qwen3.8-27B Q8_0` + `DFlash2-Q8_0` drafter-vs-target KV bytes/token and per-step drafter KV-write share at `-np 1/4/8` (`intake-5046`, H-Spec diagnostic) — done when: 3x paired ABBA reports retrieval-cliff ratio (`>=25%` drop at `d>2K` triggers `M1` DSpine2-lite) and drafter/target KV ratio (`>=1.10x` triggers `M1` H-Spec-lite)."
    },
    {
      "owner": "handoffs/active/routing-program.md",
      "task_text": "- [ ] **RTG-SLAUCB-SHADOW-AND-VECTRAFLOW-CONTRACT-1** [non-inference] In `epyc-orchestrator@ecc70ee5e` (`src/routing/`): (a) port `jicheng9617/sla-ucb@d68ff175` (`intake-4994`, `5023`: shared-$V^{-1}$ Sherman-Morrison ridge heads for quality, on-time, token cost, reliability; LCB floors / UCB ceilings; safe fallback) as a default-OFF shadow scorer replaying logged role routes, and (b) specify a fail-closed typed-decision Jev adapter & advisory standing-filter shadow monitor contract (`intake-5003`, `5004`, `brown-db/vectraflow-d`, MIT) over archived orchestrator diagnostic streams (preserving explicit-role/vision/long-context guards) — done when: SLA-UCB runs `<=1 ms` P99 on 1 Zen 5 core (`K<=12, D=5, p=36`), reduces certified-round on-time floor misses vs Mean-gate with paired CI, VectraFlow-D adapter/crash-replay fixtures pass, and `pytest` + `ruff` are green."
    },
    {
      "owner": "handoffs/active/memory-program.md",
      "task_text": "- [ ] **MEM-PROVGAUGE-LIFT-AND-GRADER-AUDIT-1** [non-inference] Upgrade `epyc-orchestrator@ecc70ee5e` `memdelta_controlled_matrix.py` with `ProvSight/ProvGauge@5fb7ffa3` (`intake-4995`, `5024`, Apache-2.0) audit tiers: `closed_book` Wilson regime label, `random`, `BM25` (`k1=1.2, b=0.75`) and `doc_order` baselines matched at exact per-question reader-tokenizer evidence-token budget, **total-token-amortized ingest tier** (charging extraction/summarization tokens!), exact McNemar + paired score interval + Holm 5-pt margin decision rule, and multi-provider Grader Audit panel (`kappa` + per-arm disagreement table) — done when: offline synthetic oracle/distractor/BM25-as-client fixtures reproduce ProvGauge's decision verdicts (`>=9/12`, zero wrong-direction flips) and a 100-question CPU local-judge smoke emits Markdown+JSON with input SHA-256s."
    },
    {
      "owner": "handoffs/active/eval-tower-program.md",
      "task_text": "- [ ] **EV-BENCHREL-RELIABILITY-AND-LAMBDA-GATE-1** [non-inference] Port `benchrel` exact closed-form reliability decomposition (`intake-4996`, `5040`, `5049`, `hardy-education/benchmark_reliability`, MIT: status-preserving balanced REML / incomplete-matrix dispatch, cohort-specific reliability curves, and coverage-constrained binary $\\lambda^\\star_6$ + signed item-rest subset selector with strict population separation between selection & holdout) into `epyc-orchestrator@ecc70ee5e` AutoPilot/AutoKernel keep-or-revert diagnostics — done when: Python adapter matches pinned R reference closed-form outputs across interior & boundary fixtures, equal-budget prefix replay compares $\\lambda^\\star_6$ vs random on AutoPilot/AutoKernel strata without touching live holdout locks, and `pytest` + `ruff` pass."
    },
    {
      "owner": "handoffs/active/autopilot-program.md",
      "task_text": "- [ ] **AP-RSI-TRINITY-MSGBOARD-AND-OVERLAP-AUDIT-1** [non-inference] Consolidate 4 bounded pure-CPU orchestrator primitives in `epyc-orchestrator@ecc70ee5e`: (a) RSI-Galaxy 5-module (`Prompt`/`Plan`/`Tool`/`Memory`/`Compact`) selective mutation interface (`intake-4997`) + Trinity capability-card compatible skill-bank routing & selective parent inheritance (`intake-4998`, `5041`, MIT), (b) `huggingface/msgboard` (`intake-5002`, Apache-2.0) single-writer SQLite commit-before-ack + idempotent `request_id` dedup + cursor resume wired into `SQLiteSessionStore` / `SWARM-RELAY-DOV`, (c) `s^3` (`intake-5015`) delegation overlap `(V-U)/V` vs budget-matched best-of-N audit over `>=50` logged delegation traces, and (d) hierarchical request-hit vs token-hit cache-denominator & failure-epoch telemetry (`intake-5018`, External Content Quarantine) — done when: crash-restart/idempotency/routing unit tests pass `pytest` + `ruff` and offline trace audit emits overlap + cache-denominator receipts."
    },
    {
      "owner": "handoffs/active/stack-lifecycle-program.md",
      "task_text": "- [ ] **SEC-SKILLSPECTOR-ADMISSION-AND-DEFENSE-REPLAY-1** [non-inference] (a) Integrate `NVIDIA/SkillSpector` (`intake-5006`, Apache-2.0, 71 vulnerability patterns / 17 categories) + `NVIDIA/skills` (`intake-5045`) content-digest, signed/unsigned inventory, and skill-card admission checks into `epyc-orchestrator@ecc70ee5e` SkillBank pre-install gate (fail-closed on malformed/stale artifacts), and (b) build an **independently authored** 7-domain alert-only defensive host-monitoring replay comparing `Alderson` (`intake-4604`, Apache-2.0) on held-out HTTP/log fixtures before any blocking (**STRICT `MITNC-1.0` FIREWALL `D1`**: ZERO code, rules, or dataset items copied from `inclusionAI/cyber-jev-bench` `intake-5005`!) — done when: synthetic benign/adversarial skill fixtures verify fail-closed admission, and alert-only host-defense replay reports per-domain FPR/TPR with `pytest` + `ruff` green."
    },
    {
      "owner": "handoffs/active/context-and-token-economy.md",
      "task_text": "- [ ] **EVAL-OCC4B-AND-QWEN4-DSH-GGUF-LOCAL-1** [inference] Zero-CU local GGUF screens on MI210 (`v14.2.1` GS-OFF) & Cool-48T Nodes 2+3 using released Apache-2.0 artifacts: (a) `occ-ai/OCC-4B-GGUF` (`2.59 GB` IQ4_XS vs Q8_0, `intake-4999`, `5000`, `5001`) on `ms.search`/`ms.expand` 24-dev + 24-heldout multi-hop trace navigation & Qwen tool-template conformance vs `Qwen3.5-4B`, and (b) offline-merged `harness-hub/Qwen4-35B-A3B-dsh-adapted-GGUF` Q8_0 (`intake-5012`, `5013`, `5044`) vs base `Qwen4-35B-A3B` Q8_0 across `low`/`high`/`xhigh` × 3 fresh token caps using `E-2`/`E-4` all-attempt & common-success denominators (keeping own-harness RL blocked per `HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO -8.00 pp`) — done when: paired local receipts report accuracy, tool-ID conformance, all-attempt token cost, and tok/s deciding promotion to `ms.search` or effort-budget roles."
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-TORCHSPEC-V2-DF2-REPLAY-PILOT-1** [inference] Execute a Dec-8-approved **`<=3 G4-h` (`<=38 CU`)** Colab S4 pilot validating `TorchSpec v2` (`intake-5010`, `5043`, MIT; update to `intake-4856`) capture-once hidden-state replay + epoch-specific anchor resampling (`anchors.py` adjacent-supervision eligibility, wrapped-rank ordering fix, dense vs strided schedules over immutable target hidden states, and Drive interrupt-resume smoke) for our paused `DS41F-1214` / `Qwen4` DFlash2 drafter (`COLAB-DS41F-1214-DFLASH2-DRAFTER-1`), plus Zen 5 SMG token-ID/loss-mask parity check — done when: synthetic anchor/offset parity passes, interrupted Drive resume matches continuous replay bit-for-bit, capture-once epoch-2 speedup is measured, and dense vs strided anchor ablation reports held-out MAL within `<=38 CU`."
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-TILDA-4B-SELF-DISTILL-PILOT-1** [inference] Execute a Dec-8-approved **`<=5 G4-h` (`<=62 CU`)** two-seed Colab S4 pilot comparing `TILDA` (`logaddexp` arithmetic mixture of reference & prompted-teacher probabilities, `intake-5011`) against `SDPO` ($\\lambda=1$) and `GRPO` on `Qwen3-4B-Thinking-2507` with shared sampling/external verifier, disjoint train/selection/150-item held-out splits, and periodic Drive checkpoints (`INF-89`) — done when: `lambda` is tuned strictly on selection data, held-out results report paired accuracy, `pass@4` coverage, and reasoning-length distributions against the predeclared `>=+3 pp` over SDPO (paired 95% lower bound `>0`, `<=1 pp` `pass@4` loss) gate within `<=62 CU`."
    }
  ]
}
```
