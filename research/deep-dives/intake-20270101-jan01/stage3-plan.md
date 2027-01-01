# Stage 3 Research-Intake Plan — 2027-01-01 (`intake-20270101-jan01`)

> [!IMPORTANT]
> **Stage-3 Approval Gate (0 Stage-4 Writes):** No `research/intake_index/` shards, handoffs, briefs, or commits have been written yet. Approving this plan authorizes Stage 4 filing of all **`84` deeply dived entries** (`intake-5202`..`5285` across Waves `k=0..2`) + **`2` exact input KB duplicates & `5` expansion KB hits** (`K1`, zero duplicate IDs) and **`23` surgical, collision-free tasks** (**`10` pure-CPU `[non-inference]`** immediately dispatchable to `S3` during live AutoPilot soak + **`5` unblocked Colab S4 `[inference]` pilots** totaling `~15–26 G4-h` / `~185–320 CU` out of **`1,965.01 CU` available**, per `RULING-20261230-001` + **`8` local MI210/Cool-48T `[inference]`** staged cleanly post-soak) across **`16` immediate work packets (`P1`–`P16`)** plus `M1`–`M4`, `K1`–`K2`, and `D1`–`D4` — reconciling all **33/33** operator steering items.

## Executive Summary & Audit Receipts

| Metric | Value |
|---|---|
| **Run ID / Canonical Snapshots** | `intake-20270101-jan01` · `epyc-root@2d4f12322` · `epyc-orchestrator@2ec8d1b8b` · `epyc-inference-research@d891178a0` · `llama.cpp@v14.2.3` (`production/gpu`) · Colab S4 balance **`1,965.01 CU`** (`0.00/hr`, idle after `7/7` Dec-31 sprint CLOSED!) |
| **Corpus Scope (3 Sweeps -> Saturation)** | **`84` fresh deep-dived entries** (`intake-5202`..`5285` across `33` Stage-2 workers): **Wave `k=0`** (`49` entries: `46` live URLs + `3` quarantined inlines `5248`–`5250`), **Wave `k=1`** (`27` high-ROI companions), **Wave `k=2`** (`8` saturation companions, incl. `10` total `gh api` release/commit/issue/tree re-anchors) -> clean saturation at `k=2`! Plus **`2` exact input KB duplicates** (`srose69/optiq` = `5184`, `anomalyco/blood` = `4966`) and `5` Wave-0/1 KB hits logged in `K1` with zero duplicate IDs. |
| **Stage-2 Quality Gate (`stage2-quality/v1`)** | **`PASS` (`exit 0`)** — **`0` errors**, **`0` waivers**, `0` capability drift, `100%` anchors verified. `report_sha256`: `ca8d06d898e8a75d9a0845d7ab9078301a4f5f27705c972818d9863b094b8c83` · file SHA-256: `14b44c4938666319bf5facb3fd396a0ce4d36361ff7b59525285d2db5c069bcc` |
| **SC76 Second-Reader Entailment Audit** | **`PASS` (`exit 0`, Codex `gpt-6.2-sol medium`, `16` shards — 100% `MITNC-1.0` compliant!)** — **`833 / 833` anchored claim groups**: `652` entailed, `181` partial_ok, **`0` not_entailed**, `0` missing, `0` duplicates. `sc76_audit_sha256`: `36dfccfad3f7d7435307c248f61c25a0706e01ce2fb334c26965e59b901c9165` · `inputs_sha256`: `6c20fba4d4a2a873fde095d3763a6e38aaa618ba2ac629ae984553fa3c79b6a8` |
| **License Firewalls (`D1` & `RULING-20261230-001`)** | **`MITNC-1.0` ('MIT + No Claude', 100% Codex-isolated across Stage 2 & SC76, ZERO Claude exposure, ZERO verbatim code/ASM copy):** `alesha-pro/llm.asm` `#698`/`#697` (`5210`/`5211` -> clean-room Codex-only `P2`) & re-encounter `srose69/optiq` (`5184`). **`AGPL-3.0` (personal non-commercial lab oracle only in `P1`, zero redistribution; implementation uses clean-room MIT `FROST`):** `srose69/mf` (`5208`). Verified MIT/Apache-2.0/CC-BY-4.0: `Tundra`, `tinyasr-server`, `Interax`, `neural-swarms`, `hermes-agent-blood`, `llama.cpp`, `ROCm/aiter`, `sglang`, `LoFaR`, `a2a-inspector`, `derpk31duo`, `TheTom/llama-cpp-turboquant`, `mf-paper`. |
| **Compute & Colab Budget Split (`23` Tasks)** | **`10` Pure-CPU `[non-inference]`** (`0.00 CU`, **IMMEDIATELY dispatchable to `S3` during live AutoPilot soak!**) · **`5` Unblocked Colab S4 `[inference]` GPU Pilots** (`P12`–`P15`: **`~15–26 G4-h` / `~185–320 CU`** out of **`1,965.01 CU`** remaining; ZERO Gemma; `M1` holds Items #24 [already open], #30–#33 at `0.00 CU`) · **`8` Local MI210 / Cool-48T `[inference]`** (`0.00 CU` Colab, staged cleanly for `S1`/`S2` post-soak, sealed `v14.2.3` untouched!). |
| **Compression Ratio** | `110+` raw worker ledger items across `84` entries -> **`16` Immediate Work Packets (`P1`–`P16`, `23` paste-ready tasks)** + **`4` Durable Monitors (`M1`–`M4`)** + **`2` Knowledge-Only (`K1`–`K2`)** + **`4` Explicit Declines (`D1`–`D4`)**. |

### Top Grounded Findings from Live `origin/main` (`2d4f12322`) & 3 Stage-2 Sweeps
1. **Overnight Dec-31 S3 (`11/11`) & S4 (`7/7`) Closures Immediately Unlock Today's Pipeline:** `SWARM-LETTA-COLABFOLD-NANOCLIMB-BENCH-1` (`EO@d135e9179`), `HARNESS-CONJUGACY-BOUNDARY-AND-RECOVERY-1` (`EO@534388339`), `QUANT-COMPANION-TAIL-METRICS-AND-PANSOPHIA-1` (`EIR@27373f971`), `SPEECH-TINYASR-HOTWORDS-AND-SERVER-CMP-1` (`EO@264e624ca`), `RTG-STITCH-REALTRACE-DETECTOR-CPU-1` (`EO@ce718d7a9`), and `COLAB-SDPO-STACK-DECONTAM-AND-RETENTION-1` (`EIR@d94888f1e`) ALL landed overnight, while S4 proved **`SDPO (lam=1)` wins** (`EIR@447762f3b` + `EIR@eae78127e`) and **`BIFOCAL` (`EIR@06616b996`) + `Learner-1` (`EIR@7d085dcae`) went GO** (while `P12` guard caught forgetting on small-N SFT runs). That directly unblocks `P7` (Conjugacy closes Interax's missing reconnect recovery!), `P8` -> `P15` (swarm-native worker LoRA training behind `src/swarm_bench/` MCP referee!), `P10` (TinyASR WS streaming + `EouCache`), `P11` -> `P12` (StopHarm complementing landed STITCH), and `P14` (`Premise-Lift + SDPO (lam=1)` ablation)!
2. **FROST (`Tundra v0.3.0/v0.3.1`) + `TheTom#364` Pinned Host-RAM Expert Paging (`P1` & `P13`):** Wave-1/2 expansion paired `Tundra v0.3.0/v0.3.1` (`FROST3/3.5/4` 16x8 LDS codebook feeding K32 INT8 MFMA + `M=32` prompt reuse + 4-way verify + calibrated per-layer cache + mapped pinned host overflow) with `TheTom/llama-cpp-turboquant #364` (`intake-5283`, collision-free device-side per-expert address table reading misses in-place from pinned host RAM). `P1` splits cleanly into an immediate `0.00 CU` S3 prep task (cutting `tundra_frost_calibrate.py` from `165 GiB` -> `<=16 GiB` disk-streamed RAM + integer MF/FROST oracle) that immediately unlocks `P13` Colab FROST calibration (`2–4 G4-h`), plus the post-soak MI210/Zen 5 kernel port.
3. **Three Silent Correctness/Crash Safety Backports Surfaced by Wave 1 & Wave 2 (`P3` & `P6`):** Literature expansion turned `#36431` (MMVQ/MMQ int64 offsets) and `#36345` (DFly2) into a full safety sweep across our `v14.2.3` HIP fork: `#32965`/`#33044` (`MMVF`/`MMF` int64 offsets), `#27792` (`MMQ mul_mat_id` `src1_q8_1` tail-padding OOB), and `#36325`/`#35562` (**`fattn-tile` `half2` VKQ long-context output shrinkage**!) — all bundled cleanly into safety-first `KRN-HIP-INT64-OOB-AND-FA-F16-SAFETY-1` (`P3`). Wave-1 expansion of closed `#36415` also uncovered its **live successor PR `#36375`** (`intake-5258`) + deterministic reproducer `#36351` (`intake-5259`), routed into `P6`!
4. **Interax Voice/Work Decoupling (`P7`, HIGH PRIORITY) & `neural-swarms` MCP Referee (`P8`, MEDIUM-HIGH):** Both run **100% pure-CPU (`0.00 CU`) immediately on `S3` during live AutoPilot soak!** `P7` decouples interruptible voice turns from SQLite-idempotent `BackendInterface` work, integrates landed Harness Conjugacy recovery (`EO@534388339`) to fix Interax's stream-drop/restart failure mode, validates A2A 1.0 against `a2a-inspector`, swaps NVIDIA services for local `llama-server`/TinyASR/Kokoro, and enforces opt-in retention caps. `P8` upgrades `src/swarm_bench/` with YAML spawn budgets, `expect_reply=true`, sleep-until-mail slot release, external hidden-state MCP referee, fail-closed bubblewrap probe, and author-blinded must-cite review.
5. **Strict `MITNC-1.0` Firewall & `research-intake` Skill Hardening (`P2`, `P16`, `D1`):** Pre-scan caught `alesha-pro/llm.asm` (`MITNC-1.0`) before launching any worker; `5210`/`5211` ran 100% on Codex (`w0_llmasm_amd_moe_codex` + Codex SC76) and `P2` stays strictly Codex-only clean-room. `P16` fixes the GitHub `/releases/tag/`, `/commit/`, `/issues/`, `/tree/` README fallback in `fetch_sources.py` and adds `gpt-6.2-sol`/`gpt-6.3-astra` to `audit_stage2_quality.py` `ALLOWED_MODELS`.

## Work Packets (`P1`–`P16` Immediate · `M1`–`M4` Monitors · `K1`–`K2` Knowledge-Only)

| Packet | Lane | Posture | Owner | Summary |
|---|---|---|---|---|
| P1 | S1+S2+S3 | `adopt` | `handoffs/active/kernel-champion-and-promotion.md` | FROST Codebook Quantization, Partial-Residency Host Overflow & Streamed Calibration Prep (`Tundra v0.3.0/v0.3.1`, `srose69/mf`, `TheTom#364`) |
| P2 | S1+S2 (Codex-only) | `adopt` | `handoffs/active/kernel-champion-and-promotion.md` | Clean-Room AMD MoE Offload, Q8_0 SoA Split-K & FP16 Outlier Clamp (`llm.asm #698/#697` — STRICT CODEX-ONLY `MITNC-1.0`) |
| P3 | S1+S2 | `adopt` | `handoffs/active/kernel-champion-and-promotion.md` | `llama.cpp` Core GPU/CPU Safety Fixes, Wave64 Fused Radix Top-K & Zen 5 AVX-512 VNNI 4-Row Reuse (`#36431/#32965/#33044/#27792/#36325/#35562/#36394/#36437/#34600/#25048/#36471`) |
| P4 | S1 | `adopt` | `handoffs/active/autokernel-akx-program.md` | AutoKernel Grid-Order Tuning, LDS-Guarded GQA Prefetch & Skewed Spec-Verify MoE Tiles (`ROCm/aiter #8924/#6417`, `sglang #61058/#54307/#55606/#54394/#55587/#55607`) |
| P5 | S2+S1 (zero-CU S3 now) | `adopt` | `handoffs/active/quantization-and-low-bit.md` | Low-Bit Bit-Plane & Trellis Offline Feasibility Screen (`MXFP4-BP211`, `derpk31duo`, `Magnitude EQ1-8 #36448`) |
| P6 | S2+S3+S1 | `adopt` | `handoffs/active/speculative-decoding.md` | `llama.cpp` JSON Tool-Call N-Gram/Suffix Replay, QKV Rotation Audit & Live `#36375` Spaced Prompt Checkpoints |
| P7 | S3 (zero-CU now) | `adopt` | `handoffs/active/harness-program.md` | Interax Voice/Work Decoupling, Idempotent A2A 1.0 Adapter, Local Speech Swap & Harness Conjugacy Recovery (HIGH PRIORITY UFH/`INF-79`) |
| P8 | S3 (zero-CU now) | `adopt` | `handoffs/active/harness-program.md` | `neural-swarms` Declarative Policies, Sleep-Until-Mail, External MCP Referee & Blinded Review (`src/swarm_bench/` Upgrade -> Unblocks Colab `P15`) |
| P9 | S3 (zero-CU now) | `adopt` | `handoffs/active/engineering-hygiene-backlog.md` | Hermes-in-Blood Instant-Server Overhead Benchmark, Proof-Per-Behaviour Parity Maps & Pre-Model Secret Redaction (ZERO Blood Rewrite) |
| P10 | S3+S2 (zero-CU now) | `adopt` | `handoffs/active/speech-and-multimodal.md` | TinyASR WebSocket `/v1/audio/stream`, `EouCache` EOF Encoder Reuse & `TinyASR-RU-IT` Second Pin |
| P11 | S1+S2+S3 | `adopt` | `handoffs/active/kv-cache-program.md` | LoFaR Training-Free Long-Context RoPE Arm vs YaRN & StopHarm Pure-CPU Certifier + SSE Stopping Hook |
| P12 | S4-Colab-now | `adopt` | `handoffs/active/colab-training-program.md` | Unblocked Colab S4 Immediate Pilots: StopHarm Early-Stopping Predictor & OARS-KV Static Channel Calibration (`5–8 G4-h` / `~62–99 CU`) |
| P13 | S4-Colab-now (post-P1 prep) | `adopt` | `handoffs/active/colab-training-program.md` | Unblocked Colab S4 Pilot: FROST Codebook Calibration for `Qwen4-35B-A3B` (`2–4 G4-h` / `~25–50 CU`, Sequenced Behind `P1` Streamed Calibrator) |
| P14 | S4-Colab-now | `adopt` | `handoffs/active/colab-training-program.md` | Unblocked Colab S4 Pilot: Premise-Lift Sign-Symmetric RLVR + `SDPO (lam=1)` Ablation (`4–8 G4-h` / `~50–99 CU`) |
| P15 | S4-Colab-now (post-P8 referee) | `adopt` | `handoffs/active/colab-training-program.md` | Unblocked Colab S4 Pilot: Swarm-Native Worker Trace-Sharing LoRA via `P8` MCP Referee (`4–6 G4-h` / `~50–74 CU`, Sequenced Behind `P8`) |
| P16 | S5+S3 (zero-CU now) | `adopt` | `handoffs/active/engineering-hygiene-backlog.md` | `research-intake` Skill Hardening: Fix GitHub `/releases/tag/`, `/commit/`, `/issues/`, `/tree/` README Fallbacks & Update Codex Allowlist |
| M1 | S4 (0.00 CU) | `monitor` | `handoffs/active/colab-training-program.md` | Colab S4 Conditional, Low-Priority & Standing-Hold Queue (Items 24, 30, 31, 32, 33 — `0.00 CU`) |
| M2 | S1+S2 (0.00 CU) | `monitor` | `handoffs/active/quantization-and-low-bit.md` | Downstream HIP/AVX-512 Kernels & Runtime Polish Gated on `P5`/`P11`/`P12` Screens (`0.00 CU`) |
| M3 | S1+S2 (0.00 CU) | `monitor` | `handoffs/active/speculative-decoding.md` | Multi-Slot DFly2/Suffix C++ Runtime & `fattn-vec` F16 Follow-On (`0.00 CU`) |
| M4 | S3 (0.00 CU) | `monitor` | `handoffs/active/harness-program.md` | Swarm Worktree Arena & A2A Agent Card Host Selection (`0.00 CU`) |
| K1 | S5 | `knowledge-only` | `handoffs/active/stack-lifecycle-program.md` | KB Re-Encounter Custody Log (`2` Input Dups + `5` Expansion Dups — Zero Duplicate IDs) |
| K2 | S5 | `knowledge-only` | `handoffs/active/stack-lifecycle-program.md` | Run Custody, 3-Wave Saturation & Gate Audit Receipt (`intake-20270101-jan01`, `84` Fresh Entries `intake-5202`..`5285`) |

## Detailed Immediate Work Packets (`P1`–`P16`, `23` Tasks)

### P1 — FROST Codebook Quantization, Partial-Residency Host Overflow & Streamed Calibration Prep (`Tundra v0.3.0/v0.3.1`, `srose69/mf`, `TheTom#364`)
- **Primary owner:** `handoffs/active/kernel-champion-and-promotion.md` (`S1+S2+S3` · posture `adopt`)
- **Project decision:** Port clean-room MIT FROST3/3.5/4 INT8-MFMA/AVX-512-VNNI kernels + mapped pinned host-RAM expert overflow + disjoint core pinning, while streaming the 165 GiB calibrator to <=16 GiB RAM for Colab P13.
- **Pinned implementation gap:** `llama.cpp@v14.2.3 & epyc-inference-research@d891178a0 (EIR@27373f971 MIT companion tail metrics)` — MI210 gfx90a lacks FROST3/4 (160/161) readers/INT8-MFMA kernels and device-side pinned-host overflow paging; upstream tundra_frost_calibrate.py requires 165 GiB host RAM.
- **Operational opportunity & benefit:** Land zero-CU streamed calibrator + integer MF/FROST oracle immediately on S3 (unblocking Colab P13), then port FROST3/3.5/4 LDS-codebook K32 INT8 MFMA + AVX-512 VNNI + hipHostRegister mapped host overflow + per-request routed-expert LoRA scales post-soak. Sub-4.1 bpw Qwen4-35B-A3B INT8-MFMA decode with lower confident-flip error than IQ3_S/UD-IQ4_XS and lossless DFlash2 parity under partial expert residency.
- **Execution & rigor controls:** Experimental v14.2.3 worktree only (sealed production untouched); zero redistribution of AGPL-3.0 srose69/mf (clean-room MIT FROST implementation only).
- **Immediate deliverable (`L-P1-01`, owner `handoffs/active/kernel-champion-and-promotion.md`):**
  - [ ] **KRN-FROST-GFX90A-ZEN5-PORT-AND-OVERFLOW-1** [inference] Port clean-room MIT `Tundra v0.3.0/v0.3.1` (`intake-5202`..`5209`/`5267`..`5269`) and `TheTom/llama-cpp-turboquant #364` (`intake-5283`) onto experimental `llama.cpp v14.2.3`: (a) implement `FROST3`/`FROST4` (`160`/`161`, 16x8 non-linear int8 codebook + FP16 scale sign-bit bank selector) decoded into 64 KiB LDS feeding K32 INT8 MFMA (`<=64` VGPRs, zero spills, 16/32-row prompt tiles, grouped 4-way verify lookup) on MI210 `gfx90a` and Zen 5 AVX-512 VNNI on EPYC; (b) add calibrated per-layer expert cache + collision-free device-side address table reading overflow experts from `hipHostRegister` mapped pinned host memory on the nearest NPS4 node (certifying partial-residency `DFlash2` parity); and (c) validate disjoint CPU core pinning (`SERVING.md`) + continuous per-request `lora_scales` including routed experts against `Q4_K_M`/`IQ4_XS` using landed MIT companion tail metrics (`EIR@27373f971`) — done when: `gfx90a`/Zen 5 parity tests, partial-residency `DFlash2` greedy parity, KLD/confident-flip/CVaR-1% table, and ABBA tok/s receipt are filed in `epyc-inference-research` (sealed `production/gpu` untouched) [owner: S1+S2]
- **Immediate deliverable (`L-P1-02`, owner `handoffs/active/quantization-and-low-bit.md`):**
  - [ ] **QUANT-FROST-MF-ORACLE-AND-CALIB-STREAM-1** [non-inference] Zero-GPU CPU prep (`0.00 CU`; prereq unblocking Colab `P13`): (a) refactor MIT `tundra_frost_calibrate.py` (`intake-5206`, SwiGLU alpha migration `5205`, `prob^2` + logit-margin weighting) so the stated 165 GiB host n-gram table streams from disk with per-layer checkpointing in `<=16 GiB` host RAM suitable for single-GPU Colab; and (b) build an independent pure-Python integer oracle from `FROST` (`5205`) and `srose69/mf` (`intake-5208`/`5270`, `AGPL-3.0`/`CC-BY-4.0`, personal non-commercial lab evaluation only per `RULING-20261230-001`, zero redistribution) verifying exact integer accumulation, scale sign-bit bank selection, and 4.04/4.27 bpw fidelity — done when: streamed calibrator RAM-cap dry-run (`<=16 GiB`), integer oracle unit tests (`pytest` + `ruff`), and Colab prep manifest pass in `epyc-inference-research` (`0.00 CU`) [owner: S2+S3]

### P2 — Clean-Room AMD MoE Offload, Q8_0 SoA Split-K & FP16 Outlier Clamp (`llm.asm #698/#697` — STRICT CODEX-ONLY `MITNC-1.0`)
- **Primary owner:** `handoffs/active/kernel-champion-and-promotion.md` (`S1+S2 (Codex-only)` · posture `adopt`)
- **Project decision:** Implement clean-room CDNA2 gfx90a FP16 MFMA and Zen 5 AVX-512 equivalents of grouped resident-expert MoE offload, Q8_0 SoA dense Split-K, and +/-65504 FP16 saturation clamping.
- **Pinned implementation gap:** `llama.cpp@v14.2.3 experimental HIP/CPU kernels (Codex-only clean-room lane)` — RDNA3 WMMA kernels in MITNC-1.0 llm.asm do not run on CDNA2 gfx90a and cannot be touched by Claude or copied verbatim; Qwen4 outlier activations lack explicit +/-65504 FP16 clamp regression tests.
- **Operational opportunity & benefit:** Re-implement principles strictly clean-room via Codex: 64x64 8-wave pipelined FP16 MFMA Q8_0 SoA + deterministic Split-K, 16-token grouped IQ4_XS SwiGLU + Q4_K down with tunable >=4-hit GPU/CPU threshold, and +/-65504 clamp parity suite. Faster warm MoE prefill and dense GEMM on gfx90a with protected FP16 dynamic range on Qwen4-35B-A3B.
- **Execution & rigor controls:** STRICT MITNC-1.0 FIREWALL: Codex-only execution, ZERO Claude exposure, ZERO verbatim code/ASM copy; post-soak MI210/Cool-48T ABBA only.
- **Immediate deliverable (`L-P2-01`, owner `handoffs/active/kernel-champion-and-promotion.md`):**
  - [ ] **KRN-AMD-MOE-OFFLOAD-AND-FP16-CLAMP-1** [inference] **STRICT CODEX-ONLY CLEAN-ROOM FIREWALL (`MITNC-1.0` — ZERO Claude exposure, ZERO verbatim code/ASM copy from `llm.asm` `intake-5210`/`5211`!):** Re-implement the extracted principles from scratch for MI210 `gfx90a` (CDNA2 FP16 MFMA replacing RDNA3 WMMA, wave64, 64 KiB LDS) and Zen 5 EPYC AVX-512 on experimental `v14.2.3`: (a) Q8_0 SoA 64x64 8-wave pipelined dense FP16 MFMA with deterministic Split-K; (b) 16-token grouped `IQ4_XS` gate/up fused SwiGLU + `Q4_K` down MoE offload tuning the GPU-vs-CPU expert hit threshold (`>=4` hits) with two async dispatches per layer; and (c) mandatory `+/-65504` FP32->FP16 outlier-activation saturation clamp tests on Qwen4-35B-A3B — done when: Codex-only clean-room parity, +/-65504 clamp unit tests, and post-soak MI210/Cool-48T ABBA receipt are filed in `epyc-inference-research` [owner: S1+S2]

### P3 — `llama.cpp` Core GPU/CPU Safety Fixes, Wave64 Fused Radix Top-K & Zen 5 AVX-512 VNNI 4-Row Reuse (`#36431/#32965/#33044/#27792/#36325/#35562/#36394/#36437/#34600/#25048/#36471`)
- **Primary owner:** `handoffs/active/kernel-champion-and-promotion.md` (`S1+S2` · posture `adopt`)
- **Project decision:** Close 3 upstream silent-correctness/crash classes on MI210 (int64 expert offsets, MMQ tail-pad OOB, tile-FA F16 overflow), port wave64 fused radix TOP_K, and upgrade Zen 5 CPU MUL_MAT_ID + 4-row Q8_0 VNNI.
- **Pinned implementation gap:** `llama.cpp@v14.2.3 ggml-cuda/{mmq,mmvq,mmf,mmvf,fattn-tile,topk}* & ggml-cpu/ops.cpp` — 32-bit expert*stride offsets overflow >=2^31 blocks, MMQ src1_q8_1 tail padding risks <8-row OOB, tile-FA half2 VKQ shrinks on long context, TOP_K allocates ~64 MiB temps, and CPU MUL_MAT_ID uses 2.2x workspace.
- **Operational opportunity & benefit:** Backport int64 + OOB + tile-FA F16 fixes first, port 3-pass 11+11+10-bit wave64 LDS radix TOP_K, and benchmark compact CSR CPU row-map + atomic work-stealing + multithreaded AVX-512 VNNI 4-row Q8_0 reuse on Cool-48T. Eliminates silent long-context FA shrinkage & MoE bank crashes while cutting TOP_K latency/VRAM and CPU decode activation prep.
- **Execution & rigor controls:** Experimental v14.2.3 only; post-soak MI210/Cool-48T TBO + ABBA certification; sealed production untouched.
- **Immediate deliverable (`L-P3-01`, owner `handoffs/active/kernel-champion-and-promotion.md`):**
  - [ ] **KRN-HIP-INT64-OOB-AND-FA-F16-SAFETY-1** [inference] Safety-critical upstream MIT `llama.cpp` audit & backport onto experimental `v14.2.3` `gfx90a`: (a) widen expert/channel/row offsets to `int64_t` across `mmq.cu`, `mmvq.cu`, `mmf.cuh`, and `mmvf.cu` (`#36431`/`#32965`/`#33044`, `intake-5213`/`5260`/`5261`, adding the `>=2^31`-block large-expert-bank regression test from `#27861`/`5262`); (b) audit & fix `src1_q8_1` tail padding and `<8`-row `ids_dst` OOB reads in MMQ `mul_mat_id` (`#27792`, `intake-5282`); and (c) backport `fattn-tile` `half2` VKQ overflow fix + dynamic `log(2)` KQ-max raise (`#36325`/`#35562`, `intake-5255`/`5280`) preventing silent long-context attention shrinkage on `gfx90a` — done when: large-bank int64, MMQ sanitizer, and long-context F16 tile-FA parity tests pass 100% on MI210 with zero regression receipt in `epyc-inference-research` [owner: S1]
- **Immediate deliverable (`L-P3-02`, owner `handoffs/active/autokernel-akx-program.md`):**
  - [ ] **KRN-HIP-FUSED-RADIX-TOPK-WAVE64-1** [inference] Port MIT `llama.cpp #36394` (`intake-5212`) single-block-per-row fused 3-pass `11+11+10`-bit radix `TOP_K` kernel (aligned `float4` loads, 8 KiB LDS histograms, parallel wave64 suffix scan, early exit, deterministic lowest-column tie-breaking, eliminating up to `~64 MiB` temp workspace) onto experimental `v14.2.3` MI210 `gfx90a` — done when: ROCm `TOP_K` deterministic tie-breaking TBO passes `100%` and paired MI210 ABBA latency + VRAM receipt across sampling, `DFlash2` selection, and sparse-attention shapes is filed in `epyc-inference-research` [owner: S1]
- **Immediate deliverable (`L-P3-03`, owner `handoffs/active/cpu-decode-roofline-program.md`):**
  - [ ] **CPU-MMID-COMPACT-WORKSTEAL-AND-VNNI4-1** [inference] Benchmark two MIT `llama.cpp` CPU optimizations on `Cool-48T Nodes 2+3` (`HIP_VISIBLE_DEVICES=-1`, experimental `v14.2.3`): (a) backport `#36437` (`intake-5214`) compact CSR-style `MUL_MAT_ID` counting-sort row map (`14.581->6.612 MiB` workspace, aligned with `KRN-HIP-MOE-COUNTING-SORT-1`) + `#25048`/`#34600` (`intake-5281`/`5263`) atomic work-stealing chunk scheduling; and (b) generalize `#36471` (`intake-5215`) 4-row `Q8_0` activation magnitude/scale reuse (original non-repacked layout, `-128` & tail fallback) to multithreaded Zen 5 `AVX-512 VNNI` decode and MTP verification — done when: bit-exact parity and Cool-48T ABBA workspace/latency/tok/s receipt with GO/DROP verdicts are filed in `epyc-inference-research` [owner: S2]

### P4 — AutoKernel Grid-Order Tuning, LDS-Guarded GQA Prefetch & Skewed Spec-Verify MoE Tiles (`ROCm/aiter #8924/#6417`, `sglang #61058/#54307/#55606/#54394/#55587/#55607`)
- **Primary owner:** `handoffs/active/autokernel-akx-program.md` (`S1` · posture `adopt`)
- **Project decision:** Expand AutoKernel's gfx90a tuning space with launch grid-order, power-of-two pitch-alias coverage, LDS-guarded async KV prefetch stages, and skewed DFlash2/MTP verify MoE tiling.
- **Pinned implementation gap:** `epyc-inference-research@d891178a0 scripts/kernel_rnd/autokernel/` — AutoKernel currently omits launch-order sweeps (collapsing on N=8192 pitch aliases), multi-stage LDS budget guards, mean-rows/expert M-tile selection, and skewed DFlash2 verify batch replays.
- **Operational opportunity & benefit:** Add row-major flat grid-stride vs column-fastest grid-order + 16B vector alignment, deterministic LDS-budgeted KV prefetch depth sweeps, and skewed-routing M-tile + inactive-route skip (`M==0` early return) + shape-only graph-stable dispatch switches. Avoids silent power-of-two HBM channel collapse and skewed-batch verify regressions while keeping deterministic outputs.
- **Execution & rigor controls:** Post-soak MI210 gfx90a ABBA + deterministic exact-output check; zero FP8/SM90 WGMMA dependency.
- **Immediate deliverable (`L-P4-01`, owner `handoffs/active/autokernel-akx-program.md`):**
  - [ ] **AKX-GRIDORDER-GQA-STAGE-AND-SKEWED-MOE-1** [inference] Extend AutoKernel (`INF-06`/`INF-82`) on MI210 `gfx90a`: (a) add launch grid-order (column-fastest vs flat row-major grid-stride `#8924`/`#6417`, `intake-5217`/`5251`) + power-of-two pitch-alias widths (`N=8192`) + 16B vector alignment to fused-kernel tuning; (b) add 64 KiB LDS-budget-guarded async KV prefetch stage sweeps preserving exact tile/split/V-layout/reduction order (`#61058`, `intake-5218`); and (c) add `DFlash2`/MTP verification batch sizes & skewed-routing replays, mean-rows/expert M-tile selection, inactive-route skipping (`M==0` early return), and shape-only graph-stable dispatch switches (`#54307`/`#55606`/`#54394`/`#55587`/`#55607`, `intake-5219`/`5252`/`5253`/`5278`/`5279`) — done when: AutoKernel unit tests, exact-output determinism checks, and post-soak MI210 pitch-alias/GQA/skewed-verify ABBA receipts are filed in `epyc-inference-research` [owner: S1]

### P5 — Low-Bit Bit-Plane & Trellis Offline Feasibility Screen (`MXFP4-BP211`, `derpk31duo`, `Magnitude EQ1-8 #36448`)
- **Primary owner:** `handoffs/active/quantization-and-low-bit.md` (`S2+S1 (zero-CU S3 now)` · posture `adopt`)
- **Project decision:** Build zero-GPU CPU oracles and PCIe Gen4 roofline comparators for progressive MXFP4-BP211/derpk31duo bit-planes and Magnitude EQ1-8 trellis quant against EXL3 & FROST before investing in HIP kernels.
- **Pinned implementation gap:** `epyc-inference-research@d891178a0 INF-80 quantization & EIR@27373f971 companion tail metrics` — Neither progressive bit-plane PCIe Gen4 cold-expert streaming nor Magnitude EQ1-8 1024-entry LDS trellis decoding has a verified KLD/tail/roofline comparison against EXL3/FROST on MI210+EPYC.
- **Operational opportunity & benefit:** Implement exact 3-plane (hi2/mid1/fine1) + derpk31duo residency-aware CPU oracle scored with KLD/TV/CVaR-1%/confident-flips, model PCIe Gen4 cold-expert crossover vs C=1 launch overhead, and compare Magnitude EQ1-8 KLD frontier. Gives an immediate 0.00-CU GO/DROP gate preventing speculative HIP kernel churn while identifying exact cold-expert streaming wins.
- **Execution & rigor controls:** Zero-GPU offline Python/CPU work (`0.00 CU`); dispatches immediately on S3/spare cores during live soak.
- **Immediate deliverable (`L-P5-01`, owner `handoffs/active/quantization-and-low-bit.md`):**
  - [ ] **QUANT-BP211-DERPK-AND-EQ-OFFLINE-SCREEN-1** [non-inference] Zero-GPU offline CPU oracle, PCIe Gen4 roofline, and `INF-80` comparator screen gating any C++/HIP kernel work (`M2`): (a) implement `MXFP4-BP211` (`intake-5220`/`5266`) 3-plane (`hi2`/`mid1`/`fine1`, 64 KiB page / 128 B cache-line aligned) + MIT `derpk31duo` (`intake-5284`) residency-aware plane recovery CPU oracle, scoring KLD/TV/CVaR-1%/confident-flips (`EIR@27373f971`) across 2/3/4-bit modes and modeling PCIe Gen4 cold-expert streaming crossover vs C=1 launch overhead and warp-level max-precision mixed-batch safety; and (b) compare `Magnitude EQ1-EQ8` (`#36448`, `intake-5216`/`5264`, 14-bit sliding window + 4 KiB 1024-entry LDS codebook + Hadamard rotation) trellis KLD/decode frontier against our `INF-80` `EXL3` and `FROST` (`P1`) — done when: CPU oracle unit tests (`pytest` + `ruff`) and offline roofline + comparator receipt with explicit GO/DROP verdicts for `M2` are filed in `epyc-inference-research` (`0.00 CU`) [owner: S2+S1]

### P6 — `llama.cpp` JSON Tool-Call N-Gram/Suffix Replay, QKV Rotation Audit & Live `#36375` Spaced Prompt Checkpoints
- **Primary owner:** `handoffs/active/speculative-decoding.md` (`S2+S3+S1` · posture `adopt`)
- **Project decision:** Combine coding-agent JSON-escaped n-gram/suffix drafting with DFlash2/MTP, verify draft-vs-target QKV rotation parity, and port live `#36375` spaced prompt checkpoints for branching hybrid Qwen subagents.
- **Pinned implementation gap:** `epyc-inference-research@d891178a0 (EIR@00e453474 adaptive width GO) & llama.cpp@v14.2.3` — Coding-agent JSON tool calls miss literal prompt n-grams (`0/1018` -> `890/1018` with escaped shadow), drafter-vs-quantized-KV rotation parity is unaudited, and server checkpoint pruning erases shared prefixes during side branches.
- **Operational opportunity & benefit:** (1) Zero-CU S3 offline replay comparing `#36404` lazy `<=16 MiB` JSON shadow + `#33856` mixed-hash tag + `#33352` suffix drafting on real coding traces + QKV rotation audit (`#36345`/`#35929`); (2) Post-soak MI210/Cool-48T backport of live `#36375` spaced checkpoints verified on `#36351` reproducer over hybrid Qwen4. Boosts coding-agent verbatim file-edit draft acceptance and recovers up to ~80% prompt prefix reuse across branching subagents.
- **Execution & rigor controls:** Replay/audit runs immediately at `0.00 CU` on S3; `#36375` C++ benchmark runs post-soak on experimental v14.2.3.
- **Immediate deliverable (`L-P6-01`, owner `handoffs/active/speculative-decoding.md`):**
  - [ ] **SPEC-JSON-NGRAM-SUFFIX-AND-QKV-ROT-1** [non-inference] Zero-GPU offline coding-agent replay + rotation parity audit (`0.00 CU`): (a) replay MIT `llama.cpp #36404` (`intake-5240`, lazy `<=16 MiB` JSON-escaped shadow ngram-mod table) + `#33856` (`intake-5256`, mixed hash + per-slot foreign tag) + `#33352` (`intake-5257`, adaptive positional suffix drafting) + `#33299` (`intake-5277`, shadow-index A vs text-space B) over real project coding-agent tool-call traces (measuring multi-slot RAM cap & composition with `MTP`/`DFlash2` extending `EIR@00e453474` GO); and (b) audit draft-vs-target Hadamard/RoPE rotation consistency (`#36345`/`#35929`, `intake-5239`/`5254`) across `q8_0`/`q4_0` KV for our `DFlash2`/`DSpark` drafters — done when: offline replay unit tests, multi-slot RAM cap analysis, rotation-consistency audit receipt, and GO/DROP gate for `M3` are filed in `epyc-inference-research` (`0.00 CU`) [owner: S2+S3]
- **Immediate deliverable (`L-P6-02`, owner `handoffs/active/kv-cache-program.md`):**
  - [ ] **KV-SPACED-CHECKPOINTS-HYBRID-PRUNE-1** [inference] Backport live successor MIT `llama.cpp #36375` (`intake-5258`, superseding closed `#36415` `intake-5241`: forward-walk context-checkpoint thinning measuring spacing from the previous retained checkpoint while exempting oldest/current-task/recent) onto experimental `v14.2.3`, and execute the `#36351` (`intake-5259`) deterministic main-chat -> long-side-branch -> main-chat-return reproducer specifically on hybrid Qwen GDN models (`Qwen4-35B-A3B`) verifying prefix reuse and recurrent-state integrity alongside `HSF-5` — done when: `#36351` hybrid-Qwen reproducer passes with measured prompt-token savings and state-integrity receipt in `epyc-inference-research` [owner: S1+S2]

### P7 — Interax Voice/Work Decoupling, Idempotent A2A 1.0 Adapter, Local Speech Swap & Harness Conjugacy Recovery (HIGH PRIORITY UFH/`INF-79`)
- **Primary owner:** `handoffs/active/harness-program.md` (`S3 (zero-CU now)` · posture `adopt`)
- **Project decision:** Decouple interruptible voice turns from idempotent background work in epyc-orchestrator UFH, close Interax's restart-recovery gap with our landed Harness Conjugacy envelope, and swap NVIDIA services for local llama-server/TinyASR/Kokoro.
- **Pinned implementation gap:** `epyc-orchestrator@2ec8d1b8b src/cua/android_cua_duplex.py & EO@534388339 Harness Conjugacy recovery envelope` — Voice interruptions currently risk killing or duplicating background tasks; UFH lacks messageId SQLite idempotency, detached snapshot revisions, A2A 1.0 conformance tests, and explicit per-store retention opt-ins.
- **Operational opportunity & benefit:** (1) Build Voice/Work split + SQLite `messageId` receipt admission + detached snapshots + revision counter + zero-late-write redirect/cancel + Harness Conjugacy reconnect recovery + >=1,000-trial offline interruption stress suite; (2) Wire A2A 1.0 adapter checked against `a2a-inspector`, local llama-server/TinyASR/Kokoro swap, `--check-asr` preflight, SmartTurn/VoxTurn contract shadow, and opt-in retention caps. Sub-50 ms voice barge-in with exactly-once background completion, zero late writes, and full stream-drop recovery on local hardware.
- **Execution & rigor controls:** 100% pure-CPU zero-CU S3 implementation + offline stress suite; zero live :9000/:9002/:8000 disruption; NVIDIA SGLang-Omni/VoxTurn weights declined in D2.
- **Immediate deliverable (`L-P7-01`, owner `handoffs/active/harness-program.md`):**
  - [ ] **UFH-INTERAX-VOICEWORK-RECEIPT-AND-RECOVERY-1** [non-inference] Implement MIT `Interax` (`intake-5221`..`5225`/`5249`/`5272`) decoupled Voice/Work duplex architecture inside `epyc-orchestrator` (`src/cua/android_cua_duplex.py` + UFH work facade): (a) isolate interruptible voice turns from a session-scoped `BackendInterface` with detached snapshots, local revision counter, artifact-hash diff emission, and SQLite durable receipts keyed by inbound `messageId` (exact idempotency, mid-flight redirect & cancel with zero-late-write fencing); (b) close Interax's stated stream-drop/server-restart recovery gap by integrating our freshly closed `HARNESS-CONJUGACY-BOUNDARY-AND-RECOVERY-1` (`EO@534388339`) portable `(snapshot+datum)` checkpoint envelope; and (c) build an offline interruption fault-injection stress suite (`>=1,000` trials certifying voice-stop, single-completion, redirect, cancel zero-late-write, session-close, and reconnect recovery) — done when: targeted `pytest` + `ruff` and `>=1,000`-trial offline stress receipt pass in `epyc-orchestrator` (`0.00 CU`) [owner: S3]
- **Immediate deliverable (`L-P7-02`, owner `handoffs/active/speech-and-multimodal.md`):**
  - [ ] **SPEECH-INTERAX-A2A-LOCAL-SWAP-AND-RETENTION-1** [non-inference] Implement MIT `Interax` (`intake-5225`..`5228`/`5272`) A2A 1.0 work-session adapter & local-model swap contract in `epyc-orchestrator`: (a) wire `Context->Session->Task` A2A routing + SSE full-snapshot reconnect validated against Apache-2.0 `a2aproject/a2a-inspector` (`intake-5273`) conformance fixtures; (b) connect OpenAI-compatible `llama-server` + local `whisper.cpp`/TinyASR + `qwentts.cpp`/Kokoro adapters + `--check-asr` preflight + SmartTurn/VoxTurn `/v1/turn` schema shadow hook (declining NVIDIA `SGLang-Omni`/`VoxTurn` weights in `D2`); and (c) enforce explicit per-store retention caps disabling 31-day auto-recording by default — done when: A2A conformance fixtures, local swap adapter tests, and retention-default unit tests pass (`pytest` + `ruff`) in `epyc-orchestrator` (`0.00 CU`) [owner: S3]

### P8 — `neural-swarms` Declarative Policies, Sleep-Until-Mail, External MCP Referee & Blinded Review (`src/swarm_bench/` Upgrade -> Unblocks Colab `P15`)
- **Primary owner:** `handoffs/active/harness-program.md` (`S3 (zero-CU now)` · posture `adopt`)
- **Project decision:** Upgrade our freshly closed `src/swarm_bench/` (`EO@d135e9179`) with single-YAML spawn/budget policies, `expect_reply=true`, sleep-until-mail slot release, hidden-state MCP referee, fail-closed sandbox, and author-blinded must-cite review.
- **Pinned implementation gap:** `epyc-orchestrator@2ec8d1b8b src/swarm_bench/{bus,policy,ledger}.py` — `src/swarm_bench/` lacks declarative parent-funded spawn rights, `expect_reply=true` terminal guarantees, sleep-until-mail `llama-server` slot release, external hidden-state MCP referee with caller stamping, fail-closed bubblewrap probe, and blinded reviewer forensics.
- **Operational opportunity & benefit:** Implement YAML policy/spawn budgets, `expect_reply` guarantee, sleep-until-mail + supervising respawn, SQLite timeline/replay/live-steering, local ACP allowlist, external MCP referee (`environments/mcp.py` + `tiny-adder`/`gpt2-adder` pattern), fail-closed sandbox probe, and randomized-label must-cite reviewer. Frees GPU/CPU slots during idle waits, prevents reward hacking via referee-private hidden state, eliminates family bias in peer review, and unblocks Colab P15 swarm-native worker training.
- **Execution & rigor controls:** 100% pure-CPU zero-CU S3 implementation + offline mock-worker dry runs; zero live swarm launch without operator start.
- **Immediate deliverable (`L-P8-01`, owner `handoffs/active/harness-program.md`):**
  - [ ] **SWARM-DECLARATIVE-SLEEP-AND-REFEREE-1** [non-inference] Upgrade freshly closed `epyc-orchestrator/src/swarm_bench/` (`EO@d135e9179`; prereq unblocking Colab `P15`) with MIT `neural-swarms` (`intake-5229`..`5234`/`5250`/`5274`/`5275`): (a) single-YAML declarative spawn rights (sub-agents funded from parent budget, non-escalating permissions), `expect_reply=true` guaranteed terminal outcome (`reply`, `failure_notice`, or `no_answer_receipt`), sleep-until-mail turn release freeing `llama-server` slots, supervising-agent respawn hook, SQLite event timeline/replay/live-steering, and local-model ACP allowlist; and (b) external hidden-state MCP referee (`environments/mcp.py` + `tiny-adder`/`gpt2-adder` pattern) with harness-stamped caller identity, fail-closed OS sandbox probe (`NEURAL_SWARMS_SANDBOX=required` / bubblewrap), randomized-label author-blinded must-cite-rule-and-line reviewer, and per-message `sent_at`/`received_at` delivery forensics for AutoKernel Track B — done when: `src/swarm_bench/` unit tests, MCP referee dry-run, sandbox probe, and blinded reviewer tests pass (`pytest` + `ruff`) in `epyc-orchestrator` (`0.00 CU`) [owner: S3]

### P9 — Hermes-in-Blood Instant-Server Overhead Benchmark, Proof-Per-Behaviour Parity Maps & Pre-Model Secret Redaction (ZERO Blood Rewrite)
- **Primary owner:** `handoffs/active/engineering-hygiene-backlog.md` (`S3 (zero-CU now)` · posture `adopt`)
- **Project decision:** Adopt Hermes-in-Blood's 3 transferable engineering practices in epyc-orchestrator without touching Blood as an implementation language.
- **Pinned implementation gap:** `epyc-orchestrator@2ec8d1b8b telemetry, AutoPilot refactoring docs, tool-output/plugin boundaries` — Orchestrator overhead (startup, routing, tool dispatch, serialization) lacks an instant-local-server benchmark decoupling it from LLM latency; AutoPilot refactors lack proof-per-behaviour parity maps; secret redaction needs end-to-end pre-model/pre-log/pre-DB verification.
- **Operational opportunity & benefit:** Build an instant-mock-server overhead benchmark, add proof-per-behaviour parity-map schema & lint for AutoPilot refactors, and harden pre-model/pre-log/pre-DB secret redaction + credential-free subprocess env + versioned stdio plugin hook contracts (`5276`/`5285`). Quantifies pure Python orchestrator overhead, prevents silent feature regressions during refactors, and hardens credential hygiene.
- **Execution & rigor controls:** 100% pure-CPU zero-CU S3 implementation; Blood rewrite explicitly declined in D3.
- **Immediate deliverable (`L-P9-01`, owner `handoffs/active/engineering-hygiene-backlog.md`):**
  - [ ] **ORCH-HERMES-OVERHEAD-PARITY-AND-REDACT-1** [non-inference] Adopt the three transferable engineering practices from MIT `hermes-agent-blood` (`intake-5235`..`5238`/`5276`/`5285`) in `epyc-orchestrator` (**strictly ZERO Blood rewrite** per operator steering #15): (a) build an instant-local-mock-server latency benchmark isolating pure orchestrator startup, routing, tool dispatch, and serialization overhead independent of model inference speed; (b) add a proof-per-behaviour parity-map schema & lint rule (`docs/port`/`AGENTS.md` discipline: tick only with test or side-by-side proof + explicit `not ported yet` state) for AutoPilot refactoring; and (c) audit and harden pre-model, pre-log, and pre-database tool-output secret redaction + credential-free subprocess env + versioned stdio plugin hook schemas (`5276`/`5285`) — done when: instant-server overhead receipt, parity-map linter, and redaction/hook-schema tests pass (`pytest` + `ruff`) in `epyc-orchestrator` (`0.00 CU`) [owner: S3]

### P10 — TinyASR WebSocket `/v1/audio/stream`, `EouCache` EOF Encoder Reuse & `TinyASR-RU-IT` Second Pin
- **Primary owner:** `handoffs/active/speech-and-multimodal.md` (`S3+S2 (zero-CU now)` · posture `adopt`)
- **Project decision:** Extend our freshly closed TinyASR offline comparator (`EO@264e624ca`) with full-duplex WebSocket streaming, rejected-EOU encoder reuse at EOF, and pinned `TinyASR-RU-IT` INT4 evaluation.
- **Pinned implementation gap:** `epyc-orchestrator@2ec8d1b8b src/voice/tinyasr_adapter.py & scripts/benchmark/tinyasr_vs_whisper_offline_compare.py` — Current TinyASR adapter tests batch WAV + hotwords only; lacks RFC 6455 WebSocket/NDJSON streaming, `EouCache` EOF encoder reuse (-30% median latency), `--max-hotwords` 10k cap/503 backpressure tests, and `TinyASR-RU-IT` INT4 comparison.
- **Operational opportunity & benefit:** Add WS/NDJSON `/v1/audio/stream` client + backpressure assertions, `EouCache` EOF reuse parity check, and `TinyASR-RU-IT` INT4 comparator arm aligned with Interax voice turns (`P7`). Cuts offline/streaming STT latency ~30% and prepares drop-in local streaming ASR for UFH + Android voice.
- **Execution & rigor controls:** 100% pure-CPU zero-CU S3/S2 offline work; zero disturbance to live :9000/:9002 speech daemons.
- **Immediate deliverable (`L-P10-01`, owner `handoffs/active/speech-and-multimodal.md`):**
  - [ ] **SPEECH-TINYASR-STREAMING-EOF-AND-RUIT-1** [non-inference] Extend freshly closed `src/voice/tinyasr_adapter.py` and `scripts/benchmark/tinyasr_vs_whisper_offline_compare.py` (`EO@264e624ca`) with Apache-2.0 `alesha-pro/tinyasr-server` (`intake-5246`/`5247`) and `TinyASR-RU-IT` (`intake-5271`): (a) add RFC 6455 WebSocket + NDJSON `/v1/audio/stream` streaming comparator client, configurable `--max-hotwords` (`0..10,000`), and `1 active + 2 queued -> 503` backpressure tests; (b) add `EouCache` rejected-EOU encoder-output reuse at EOF verifying latency drop & transcript parity; and (c) benchmark `alesha-pro/TinyASR-RU-IT` INT4 QAT as a pinned second TinyASR comparator arm paired with Interax voice turns (`P7`, zero live `:9000` disturbance) — done when: streaming/EouCache/backpressure unit tests (`pytest` + `ruff`) and frozen-WAV comparator receipt pass in `epyc-orchestrator`/`epyc-inference-research` (`0.00 CU`) [owner: S3+S2]

### P11 — LoFaR Training-Free Long-Context RoPE Arm vs YaRN & StopHarm Pure-CPU Certifier + SSE Stopping Hook
- **Primary owner:** `handoffs/active/kv-cache-program.md` (`S1+S2+S3` · posture `adopt`)
- **Project decision:** Test LoFaR far-field RoPE band drop + sink calibration against YaRN on local Qwen long-context retrieval, and land StopHarm's pure-CPU exact-binomial risk certifier + SSE stream hook complementing STITCH.
- **Pinned implementation gap:** `llama.cpp@v14.2.3 & epyc-orchestrator@2ec8d1b8b (EO@ce718d7a9 STITCH)` — Local long-context Qwen retrieval relies on YaRN without a LoFaR far-band/sink-calibrated baseline; epyc-orchestrator lacks certified lost-correct early stopping for thinking budgets and STITCH needs causal-input leakage verification.
- **Operational opportunity & benefit:** (1) Immediate zero-CU S3 box: implement StopHarm cumulative-envelope exact-binomial certifier + default-off causal SSE stopping hook + STITCH causal-input audit (`RTG-STOPHARM-CERT-AND-STREAM-HOOK-1`); (2) Post-soak MI210/Cool-48T box: implement default-off LoFaR arm in HIP/AVX-512 attention vs YaRN (`KV-LOFAR-ROPE-BANDDROP-VS-YARN-1`). Enables certified 25–38% thinking-token reduction with bounded lost-correct risk and tests training-free long-context retrieval gains.
- **Execution & rigor controls:** StopHarm certifier/hook runs immediately at `0.00 CU` on S3 (unblocking Colab P12 scoring); LoFaR runs post-soak on experimental v14.2.3.
- **Immediate deliverable (`L-P11-01`, owner `handoffs/active/kv-cache-program.md`):**
  - [ ] **KV-LOFAR-ROPE-BANDDROP-VS-YARN-1** [inference] Implement Apache-2.0 `LoFaR` (`intake-5242`/`5265`) training-free far-field RoPE band drop (retaining low-frequency bands at fixed distant position) + sink-pivoted far-attention calibration (`b(m)`, `lambda(m)`) as a default-off experimental arm in `llama.cpp v14.2.3` HIP flash attention (`gfx90a`) and Zen 5 AVX-512 attention, comparing head-to-head against `YaRN` on local Qwen long-context retrieval (`INF-59` / `YARN-NATIVE-WINDOW-GATE`) — done when: paired long-context retrieval accuracy, KLD, and prefill/decode tok/s receipt vs YaRN (gating narrow far-key store in `M2`) is filed in `epyc-inference-research` [owner: S1+S2]
- **Immediate deliverable (`L-P11-02`, owner `handoffs/active/routing-program.md`):**
  - [ ] **RTG-STOPHARM-CERT-AND-STREAM-HOOK-1** [non-inference] Implement the pure-CPU certification & streaming-hook layer for `StopHarm` (`intake-5244`) in `epyc-orchestrator` complementing freshly closed `RTG-STITCH-REALTRACE-DETECTOR-CPU-1` (`EO@ce718d7a9`, prereq/companion for Colab `P12`): (a) independent cumulative-envelope exact-binomial request-level certifier bounding lost-correct stopping risk; (b) default-off causal token-stream early-stop hook over `llama-server` SSE thinking streams; and (c) causal-input audit on landed `STITCH` ensuring zero completed-trajectory leakage — done when: exact-binomial certification unit tests, SSE early-stop hook tests, and STITCH causal-input audit pass (`pytest` + `ruff`) in `epyc-orchestrator` (`0.00 CU`) [owner: S3]

### P12 — Unblocked Colab S4 Immediate Pilots: StopHarm Early-Stopping Predictor & OARS-KV Static Channel Calibration (`5–8 G4-h` / `~62–99 CU`)
- **Primary owner:** `handoffs/active/colab-training-program.md` (`S4-Colab-now` · posture `adopt`)
- **Project decision:** Dispatch two immediately unblocked single-GPU Colab S4 pilots (Items 25 & 26) out of `1,965.01 CU` available, producing portable weights/masks for post-soak MI210/EPYC validation.
- **Pinned implementation gap:** `epyc-inference-research@d891178a0 scripts/colab_prep/ & Colab S4 (`1,965.01 CU` idle)` — Frozen local Qwen models lack a certified early-stopping predictor (`StopHarm`) and a static mixed-precision 4-bit-among-2-bit KV channel mask (`OARS-KV`).
- **Operational opportunity & benefit:** (1) `COLAB-STOPHARM-PREDICTOR-QWEN-1` (`4-6 G4-h`): train lightweight paired stop-harm predictor over frozen Qwen3-4B-Thinking-2507 and certify risk thresholds via P11; (2) `COLAB-OARSKV-STATIC-MASK-QWEN4-1` (`1-2 G4-h`): run ERS output-aware + query-aware static KV calibration on frozen Qwen4-35B-A3B (pre- vs post-RoPE) exporting mask + packed format spec. Targets 25–38% thinking-token savings at <1 pp accuracy drop and ~72% recovery of 2-bit KV NLL loss at +0.19 bits/elem.
- **Execution & rigor controls:** 1 GPU each, 24h Drive checkpoint/resume + mandatory 20/10 smoke, ZERO Gemma, ZERO interference with live AutoPilot soak.
- **Immediate deliverable (`L-P12-01`, owner `handoffs/active/colab-training-program.md`):**
  - [ ] **COLAB-STOPHARM-PREDICTOR-QWEN-1** [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`4–6 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + mandatory 20/10 smoke, ZERO Gemma): train a lightweight `StopHarm` (`intake-5244`) early-stopping predictor over frozen `Qwen3-4B-Thinking-2507` (paired stop-harm labels, request-balanced BCE + trajectory loss), certifying risk-controlled thresholds via `P11` and exporting SHA-256-verified predictor weights + threshold manifest for post-soak MI210/EPYC validation — done when: Colab CU/training receipt, certified threshold + predictor SHA-256, and post-soak local token-savings, lost-correct rate, task accuracy, added latency, unchanged-output KLD, and tok/s receipt are filed in `epyc-inference-research` [owner: S4]
- **Immediate deliverable (`L-P12-02`, owner `handoffs/active/colab-training-program.md`):**
  - [ ] **COLAB-OARSKV-STATIC-MASK-QWEN4-1** [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`1–2 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, calibration pass only, ZERO Gemma): run `OARS-KV` (`intake-5243`) offline static calibration on frozen `Qwen4-35B-A3B` computing output-aware within-layer key-channel ranks (ERS) and query-aware per-layer 4-bit-among-2-bit channel budgets (comparing pre-RoPE vs post-RoPE key selection), exporting SHA-256-verified per-layer KV channel masks + packed 4-bit/2-bit format spec for post-soak MI210/EPYC validation (gating `M2` HIP/AVX-512 kernel) — done when: Colab calibration/CU receipt, mask SHA-256 + packed layout spec, and post-soak local full-vocab KLD, long-context retrieval, KV memory, and prefill/decode tok/s receipt vs `q8_0`/`q4_0` are filed in `epyc-inference-research` [owner: S4]

### P13 — Unblocked Colab S4 Pilot: FROST Codebook Calibration for `Qwen4-35B-A3B` (`2–4 G4-h` / `~25–50 CU`, Sequenced Behind `P1` Streamed Calibrator)
- **Primary owner:** `handoffs/active/colab-training-program.md` (`S4-Colab-now (post-P1 prep)` · posture `adopt`)
- **Project decision:** Calibrate FROST codebooks for frozen Qwen4-35B-A3B on a single Colab GPU after P1 reduces host RAM from 165 GiB to <=16 GiB.
- **Pinned implementation gap:** `epyc-inference-research@d891178a0 & P1 QUANT-FROST-MF-ORACLE-AND-CALIB-STREAM-1` — Upstream FROST calibration assumes 165 GiB host RAM; once P1 streams the n-gram table and checkpoints per layer, Colab can generate our own verifiable Qwen4-35B-A3B FROST codebooks & GGUF.
- **Operational opportunity & benefit:** Run `COLAB-FROST-CALIBRATE-QWEN4-PILOT-1` (`2-4 G4-h`, starting with a few layers then scaling with per-layer Drive checkpoints), exporting SHA-256 codebook metadata, calibration stats, and FROST GGUF for post-soak MI210/EPYC validation. Delivers reproducible, project-owned Qwen4-35B-A3B FROST weights for head-to-head KLD/confident-flip/DFlash2/tok/s benchmarking vs Q4_K_M & IQ4_XS.
- **Execution & rigor controls:** Strictly sequenced behind P1 zero-CU RAM-streaming prep; 1 GPU, 24h Drive resume + 20/10 smoke.
- **Immediate deliverable (`L-P13-01`, owner `handoffs/active/colab-training-program.md`):**
  - [ ] **COLAB-FROST-CALIBRATE-QWEN4-PILOT-1** [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`2–4 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, **sequenced behind `P1` `QUANT-FROST-MF-ORACLE-AND-CALIB-STREAM-1`** cutting host RAM `<=16 GiB`, ZERO Gemma): calibrate MIT `FROST` (`intake-5203`/`5205`–`5207`) per-model codebooks for frozen `Qwen4-35B-A3B` starting on a bounded layer slice then checkpointing per-layer statistics across the model, exporting SHA-256-verified FROST codebook metadata, calibration stats, and a FROST GGUF artifact for post-soak MI210/EPYC validation — done when: Colab calibration/CU receipt, FROST codebook/GGUF SHA-256, and post-soak local KLD, confident-flip, tail metrics (`EIR@27373f971`), `DFlash2` acceptance, greedy parity, and tok/s receipt vs `Q4_K_M`/`IQ4_XS` are filed in `epyc-inference-research` [owner: S4]

### P14 — Unblocked Colab S4 Pilot: Premise-Lift Sign-Symmetric RLVR + `SDPO (lam=1)` Ablation (`4–8 G4-h` / `~50–99 CU`)
- **Primary owner:** `handoffs/active/colab-training-program.md` (`S4-Colab-now` · posture `adopt`)
- **Project decision:** Test Premise-Lift sign-symmetric edited-prompt credit as an auxiliary term alongside our newly proven winning `SDPO (lam=1)` recipe (`EIR@447762f3b`, `EIR@eae78127e`) with P12 retention guard.
- **Pinned implementation gap:** `epyc-inference-research@d891178a0 (EIR@447762f3b SDPO winner, EIR@d94888f1e P12 guard)` — Premise-Lift reported +6.4..+13.4 pp vs Dr.GRPO on Qwen3-4B/8B on B200, but its additive lift on top of our winning SDPO (lam=1) uniform r=16 LoRA recipe on a single Colab GPU is unmeasured.
- **Operational opportunity & benefit:** Run reduced single-GPU `Qwen3-4B-Thinking-2507` uniform r=16 ablation comparing `SDPO (lam=1)` vs `SDPO (lam=1) + Premise-Lift` plus random-reward null & semantic/non-semantic controls under P12 decontamination + retention guards. Determines whether 1 extra edited-prompt forward pass further lifts reasoning & conflict-premise accuracy without prior-role forgetting.
- **Execution & rigor controls:** 1 GPU, 4-8 G4-h cap, 24h Drive resume + 20/10 smoke, ZERO Gemma; exports SHA-256 GGUF LoRAs for post-soak MI210/EPYC check.
- **Immediate deliverable (`L-P14-01`, owner `handoffs/active/colab-training-program.md`):**
  - [ ] **COLAB-PREMISELIFT-SDPO-QWEN3-4B-1** [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`4–8 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, ZERO Gemma; SDPO stability already verified in `EIR@447762f3b` + `EIR@eae78127e`): run a reduced single-GPU `Qwen3-4B-Thinking-2507` uniform `r=16` LoRA ablation pitting `SDPO (lam=1)` + `Premise-Lift` (`intake-5245`) sign-symmetric frozen-reference edited-prompt credit (with random-reward null & semantic/non-semantic controls and `P12` `EIR@d94888f1e` decontamination + retention guards) head-to-head against incumbent `SDPO (lam=1)`, exporting SHA-256-verified GGUF LoRAs for post-soak MI210/EPYC validation — done when: Colab CU/stability/Pass@1/Pass@8/perturbed-premise/retention receipt, GGUF LoRA SHA-256s, and post-soak local KLD + tok/s validation are filed in `epyc-inference-research` [owner: S4]

### P15 — Unblocked Colab S4 Pilot: Swarm-Native Worker Trace-Sharing LoRA via `P8` MCP Referee (`4–6 G4-h` / `~50–74 CU`, Sequenced Behind `P8`)
- **Primary owner:** `handoffs/active/colab-training-program.md` (`S4-Colab-now (post-P8 referee)` · posture `adopt`)
- **Project decision:** Capitalize on overnight closure of `SWARM-LETTA-COLABFOLD-NANOCLIMB-BENCH-1` (`EO@d135e9179`) by training a small open-weight Qwen LoRA worker to share profiling traces/failures scored by our P8 external MCP referee.
- **Pinned implementation gap:** `epyc-orchestrator@2ec8d1b8b src/swarm_bench/ & P8 SWARM-DECLARATIVE-SLEEP-AND-REFEREE-1` — Item 29 waited on `SWARM-LETTA-COLABFOLD-NANOCLIMB-BENCH-1`, which is now CLOSED; once P8 adds the external hidden-state MCP referee, we can immediately train a swarm-native trace-sharing LoRA worker on Colab S4.
- **Operational opportunity & benefit:** Run `COLAB-SWARM-REFEREE-WORKER-LORA-1` (`4-6 G4-h`, uniform r=16 Qwen LoRA, `SDPO lam=1` + P12 guard, scored by P8 MCP referee), exporting a SHA-256 GGUF LoRA validated locally at matched `WeightedTokenLedger` budgets. Tests whether swarm-trained workers cut coordination-token chatter and raise hard-task swarm solve rates over untrained local explorers.
- **Execution & rigor controls:** Strictly sequenced behind P8 zero-CU MCP referee wiring; 1 GPU, 24h Drive resume + 20/10 smoke, ZERO Gemma.
- **Immediate deliverable (`L-P15-01`, owner `handoffs/active/colab-training-program.md`):**
  - [ ] **COLAB-SWARM-REFEREE-WORKER-LORA-1** [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`4–6 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, **sequenced behind `P8` `SWARM-DECLARATIVE-SLEEP-AND-REFEREE-1`** now that `SWARM-LETTA-COLABFOLD-NANOCLIMB-BENCH-1` CLOSED `EO@d135e9179`, ZERO Gemma): train a small open-weight Qwen uniform `r=16` LoRA worker (`SDPO lam=1` + `P12` guard) to share profiling traces and failed-hypothesis summaries scored by our `P8` external hidden-state MCP referee, exporting a SHA-256-verified GGUF LoRA for local validation — done when: Colab CU/referee-training receipt, GGUF LoRA SHA-256, and local matched-`WeightedTokenLedger` task-success, coordination-token overhead, KLD, and tok/s receipt are filed in `epyc-inference-research` [owner: S4]

### P16 — `research-intake` Skill Hardening: Fix GitHub `/releases/tag/`, `/commit/`, `/issues/`, `/tree/` README Fallbacks & Update Codex Allowlist
- **Primary owner:** `handoffs/active/engineering-hygiene-backlog.md` (`S5+S3 (zero-CU now)` · posture `adopt`)
- **Project decision:** Eliminate manual `gh api` re-anchoring workarounds discovered on Dec 31 and Jan 1 by fixing `fetch_sources.py` and updating `audit_stage2_quality.py` active Codex model slugs.
- **Pinned implementation gap:** `epyc-root@2d4f12322 .claude/skills/research-intake/scripts/{fetch_sources,audit_stage2_quality}.py` — `fetch_sources.py` fell back to repo README on GitHub `/releases/tag/`, `/commit/`, `/issues/`, and `/tree/` URLs (10 entries across Dec 31 & Jan 1); `audit_stage2_quality.py` `ALLOWED_MODELS` still pins `gpt-6.1-sol` instead of current `gpt-6.2-sol`/`gpt-6.3-astra`.
- **Operational opportunity & benefit:** Patch `fetch_sources.py` to fetch full release bodies, commit diffs, issue threads, and tree manifests via `gh api` (mode 0600 raw anchors + canonical `html_sidecar`), add `gpt-6.2-sol`/`gpt-6.3-astra` to `ALLOWED_MODELS`, and add targeted pytest unit tests. Makes every future research-intake run faster, cleaner, and aligned with current Codex generations with zero manual re-anchoring.
- **Execution & rigor controls:** 100% pure-CPU zero-CU S5/S3 hygiene task; targeted pytest + ruff.
- **Immediate deliverable (`L-P16-01`, owner `handoffs/active/engineering-hygiene-backlog.md`):**
  - [ ] **GOV-INTAKE-FETCH-GH-API-AND-CODEX-SLUGS-1** [non-inference] Harden `.claude/skills/research-intake/scripts/` after Dec-31/Jan-01 intake audits (`0.00 CU`): (a) patch `fetch_sources.py` so GitHub `/releases/tag/`, `/commit/`, `/issues/`, and `/tree/` URLs fetch exact release bodies, commit diffs, full issue threads, and directory manifests via `gh api` (writing mode `0600` raw anchors + canonical `html_sidecar` schemas instead of falling back to repo READMEs); and (b) update `ALLOWED_MODELS` in `audit_stage2_quality.py` to accept active Codex roster slugs (`gpt-6.2-sol`, `gpt-6.3-astra`) alongside `gpt-6.1-sol` and `opus` — done when: patched scripts and targeted `pytest` + `ruff` regression tests pass in `epyc-root` (`0.00 CU`) [owner: S5+S3]

## Durable Monitors (`M1`–`M4`), Knowledge-Only (`K1`–`K2`) & Explicit Declines (`D1`–`D4`)

- **`M1` (`handoffs/active/colab-training-program.md`, `monitor`):** Colab S4 Conditional, Low-Priority & Standing-Hold Queue (Items 24, 30, 31, 32, 33 — `0.00 CU`) — Logged as durable monitor in `colab-training-program.md` (zero boxes). Trigger/condition: Zero CU spend until explicit trigger or operator un-hold.
- **`M2` (`handoffs/active/quantization-and-low-bit.md`, `monitor`):** Downstream HIP/AVX-512 Kernels & Runtime Polish Gated on `P5`/`P11`/`P12` Screens (`0.00 CU`) — Logged as durable monitor in `quantization-and-low-bit.md` (zero boxes). Trigger/condition: Zero compute until P5/P11/P12 GO receipts fire.
- **`M3` (`handoffs/active/speculative-decoding.md`, `monitor`):** Multi-Slot DFly2/Suffix C++ Runtime & `fattn-vec` F16 Follow-On (`0.00 CU`) — Logged as durable monitor in `speculative-decoding.md` (zero boxes). Trigger/condition: Zero compute until P3/P6 gates fire.
- **`M4` (`handoffs/active/harness-program.md`, `monitor`):** Swarm Worktree Arena & A2A Agent Card Host Selection (`0.00 CU`) — Logged as durable monitor in `harness-program.md` (zero boxes). Trigger/condition: Zero compute until P7/P8 live runs conclude.
- **`K1` (`handoffs/active/stack-lifecycle-program.md`, `knowledge-only`):** KB Re-Encounter Custody Log (`2` Input Dups + `5` Expansion Dups — Zero Duplicate IDs) — Closed on Stage-4 landing in `stack-lifecycle-program.md`. Trigger/condition: Documentation/custody note only; zero compute.
- **`K2` (`handoffs/active/stack-lifecycle-program.md`, `knowledge-only`):** Run Custody, 3-Wave Saturation & Gate Audit Receipt (`intake-20270101-jan01`, `84` Fresh Entries `intake-5202`..`5285`) — Closed on Stage-4 landing in `stack-lifecycle-program.md`. Trigger/condition: Documentation/custody note only; zero compute.
- **Explicit Declines (Zero Build-Cost-Only Declines):**
  - **`D1` (`5210`/`5211` `alesha-pro/llm.asm` `MITNC-1.0`; `5184` `srose69/optiq` `MITNC-1.0`/`OptiQ-RG-1.0`; `5208` `srose69/mf` `AGPL-3.0`):** Strictly declined all Claude exposure and verbatim code/ASM copy from `llm.asm` and `optiq` (`P2` is strictly Codex-only clean-room), and declined redistribution of `AGPL-3.0` `srose69/mf` (personal lab integer oracle only in `P1`; engine implementation uses clean-room MIT `FROST`).
  - **`D2` (Windows CUDA `Tundra` binaries; `SGLang-Omni` CUDA 13 wheels; Hopper `PDL`/WGMMA/NVFP4/MXFP8 instructions; patched NVIDIA PCIe P2P kernel modules; CUDA-only `FA3/4`; `TurboQuant TQ3` kernel; commercial NVIDIA-bound `VoxTurn` checkpoint weights; wholesale replacement of `epyc-orchestrator` with `Interax` runtime):** Declined on **foreign-ISA (`sm_86`/`sm_90`/`sm_100`) & local-sovereignty grounds** (every portable principle extracted cleanly into `P1`–`P11`).
  - **`D3` (`5235`–`5238` rewriting `epyc-orchestrator` in Blood; re-ingesting Letta study `5157`; repeating dropped Dec-30/31 pilots; `5225` Interax 31-day auto-recording default):** Declined on **operator steering (#15), settled empirical DROP receipts, and privacy-by-default grounds**.
  - **`D4` (`5281` Intel hybrid P-core/E-core barrier starvation motivation in `llama.cpp #25048`):** Declined on **non-transferable CPU microarchitecture grounds** (EPYC 9655 has homogeneous Zen 5 cores; atomic work-stealing itself is benchmarked cleanly on NPS4 in `P3`).

## Complete recommendation mapping

| Ledger row | Source or review | Retained recommendation | Terminal plan mapping |
|---|---|---|---|
| L-P1-01 | intake-5202..5209,5248,5267..5270,5283 | [inference] Port clean-room MIT `Tundra v0.3.0/v0.3.1` (`intake-5202`..`5209`/`5267`..`5269`) and `TheTom/llama-cpp-turboquant #364` (`intake-5283`) onto experimental `llama.cpp v14.2.3`: (a) implement `FROST3`/`FROST4` (`160`/`161`, 16x8 non-linear int8 codebook + FP16 scale sign-bit bank selector) decoded into 64 KiB LDS feeding K32 INT8 MFMA (`<=64` VGPRs, zero spills, 16/32-row prompt tiles, grouped 4-way verify lookup) on MI210 `gfx90a` and Zen 5 AVX-512 VNNI on EPYC; (b) add calibrated per-layer expert cache + collision-free device-side address table reading overflow experts from `hipHostRegister` mapped pinned host memory on the nearest NPS4 node (certifying partial-residency `DFlash2` parity); and (c) validate disjoint CPU core pinning (`SERVING.md`) + continuous per-request `lora_scales` including routed experts against `Q4_K_M`/`IQ4_XS` using landed MIT companion tail metrics (`EIR@27373f971`) | P1 / KRN-FROST-GFX90A-ZEN5-PORT-AND-OVERFLOW-1 |
| L-P1-02 | intake-5205,5206,5208,5270 | [non-inference] Zero-GPU CPU prep (`0.00 CU`; prereq unblocking Colab `P13`): (a) refactor MIT `tundra_frost_calibrate.py` (`intake-5206`, SwiGLU alpha migration `5205`, `prob^2` + logit-margin weighting) so the stated 165 GiB host n-gram table streams from disk with per-layer checkpointing in `<=16 GiB` host RAM suitable for single-GPU Colab; and (b) build an independent pure-Python integer oracle from `FROST` (`5205`) and `srose69/mf` (`intake-5208`/`5270`, `AGPL-3.0`/`CC-BY-4.0`, personal non-commercial lab evaluation only per `RULING-20261230-001`, zero redistribution) verifying exact integer accumulation, scale sign-bit bank selection, and 4.04/4.27 bpw fidelity | P1 / QUANT-FROST-MF-ORACLE-AND-CALIB-STREAM-1 |
| L-P2-01 | intake-5210,5211 | [inference] **STRICT CODEX-ONLY CLEAN-ROOM FIREWALL (`MITNC-1.0` — ZERO Claude exposure, ZERO verbatim code/ASM copy from `llm.asm` `intake-5210`/`5211`!):** Re-implement the extracted principles from scratch for MI210 `gfx90a` (CDNA2 FP16 MFMA replacing RDNA3 WMMA, wave64, 64 KiB LDS) and Zen 5 EPYC AVX-512 on experimental `v14.2.3`: (a) Q8_0 SoA 64x64 8-wave pipelined dense FP16 MFMA with deterministic Split-K; (b) 16-token grouped `IQ4_XS` gate/up fused SwiGLU + `Q4_K` down MoE offload tuning the GPU-vs-CPU expert hit threshold (`>=4` hits) with two async dispatches per layer; and (c) mandatory `+/-65504` FP32->FP16 outlier-activation saturation clamp tests on Qwen4-35B-A3B | P2 / KRN-AMD-MOE-OFFLOAD-AND-FP16-CLAMP-1 |
| L-P3-01 | intake-5213,5255,5260..5262,5280,5282 | [inference] Safety-critical upstream MIT `llama.cpp` audit & backport onto experimental `v14.2.3` `gfx90a`: (a) widen expert/channel/row offsets to `int64_t` across `mmq.cu`, `mmvq.cu`, `mmf.cuh`, and `mmvf.cu` (`#36431`/`#32965`/`#33044`, `intake-5213`/`5260`/`5261`, adding the `>=2^31`-block large-expert-bank regression test from `#27861`/`5262`); (b) audit & fix `src1_q8_1` tail padding and `<8`-row `ids_dst` OOB reads in MMQ `mul_mat_id` (`#27792`, `intake-5282`); and (c) backport `fattn-tile` `half2` VKQ overflow fix + dynamic `log(2)` KQ-max raise (`#36325`/`#35562`, `intake-5255`/`5280`) preventing silent long-context attention shrinkage on `gfx90a` | P3 / KRN-HIP-INT64-OOB-AND-FA-F16-SAFETY-1 |
| L-P3-02 | intake-5212 | [inference] Port MIT `llama.cpp #36394` (`intake-5212`) single-block-per-row fused 3-pass `11+11+10`-bit radix `TOP_K` kernel (aligned `float4` loads, 8 KiB LDS histograms, parallel wave64 suffix scan, early exit, deterministic lowest-column tie-breaking, eliminating up to `~64 MiB` temp workspace) onto experimental `v14.2.3` MI210 `gfx90a` | P3 / KRN-HIP-FUSED-RADIX-TOPK-WAVE64-1 |
| L-P3-03 | intake-5214,5215,5263,5281 | [inference] Benchmark two MIT `llama.cpp` CPU optimizations on `Cool-48T Nodes 2+3` (`HIP_VISIBLE_DEVICES=-1`, experimental `v14.2.3`): (a) backport `#36437` (`intake-5214`) compact CSR-style `MUL_MAT_ID` counting-sort row map (`14.581->6.612 MiB` workspace, aligned with `KRN-HIP-MOE-COUNTING-SORT-1`) + `#25048`/`#34600` (`intake-5281`/`5263`) atomic work-stealing chunk scheduling; and (b) generalize `#36471` (`intake-5215`) 4-row `Q8_0` activation magnitude/scale reuse (original non-repacked layout, `-128` & tail fallback) to multithreaded Zen 5 `AVX-512 VNNI` decode and MTP verification | P3 / CPU-MMID-COMPACT-WORKSTEAL-AND-VNNI4-1 |
| L-P4-01 | intake-5217..5219,5251..5253,5278,5279 | [inference] Extend AutoKernel (`INF-06`/`INF-82`) on MI210 `gfx90a`: (a) add launch grid-order (column-fastest vs flat row-major grid-stride `#8924`/`#6417`, `intake-5217`/`5251`) + power-of-two pitch-alias widths (`N=8192`) + 16B vector alignment to fused-kernel tuning; (b) add 64 KiB LDS-budget-guarded async KV prefetch stage sweeps preserving exact tile/split/V-layout/reduction order (`#61058`, `intake-5218`); and (c) add `DFlash2`/MTP verification batch sizes & skewed-routing replays, mean-rows/expert M-tile selection, inactive-route skipping (`M==0` early return), and shape-only graph-stable dispatch switches (`#54307`/`#55606`/`#54394`/`#55587`/`#55607`, `intake-5219`/`5252`/`5253`/`5278`/`5279`) | P4 / AKX-GRIDORDER-GQA-STAGE-AND-SKEWED-MOE-1 |
| L-P5-01 | intake-5216,5220,5264,5266,5284 | [non-inference] Zero-GPU offline CPU oracle, PCIe Gen4 roofline, and `INF-80` comparator screen gating any C++/HIP kernel work (`M2`): (a) implement `MXFP4-BP211` (`intake-5220`/`5266`) 3-plane (`hi2`/`mid1`/`fine1`, 64 KiB page / 128 B cache-line aligned) + MIT `derpk31duo` (`intake-5284`) residency-aware plane recovery CPU oracle, scoring KLD/TV/CVaR-1%/confident-flips (`EIR@27373f971`) across 2/3/4-bit modes and modeling PCIe Gen4 cold-expert streaming crossover vs C=1 launch overhead and warp-level max-precision mixed-batch safety; and (b) compare `Magnitude EQ1-EQ8` (`#36448`, `intake-5216`/`5264`, 14-bit sliding window + 4 KiB 1024-entry LDS codebook + Hadamard rotation) trellis KLD/decode frontier against our `INF-80` `EXL3` and `FROST` (`P1`) | P5 / QUANT-BP211-DERPK-AND-EQ-OFFLINE-SCREEN-1 |
| L-P6-01 | intake-5239,5240,5254,5256,5257,5277 | [non-inference] Zero-GPU offline coding-agent replay + rotation parity audit (`0.00 CU`): (a) replay MIT `llama.cpp #36404` (`intake-5240`, lazy `<=16 MiB` JSON-escaped shadow ngram-mod table) + `#33856` (`intake-5256`, mixed hash + per-slot foreign tag) + `#33352` (`intake-5257`, adaptive positional suffix drafting) + `#33299` (`intake-5277`, shadow-index A vs text-space B) over real project coding-agent tool-call traces (measuring multi-slot RAM cap & composition with `MTP`/`DFlash2` extending `EIR@00e453474` GO); and (b) audit draft-vs-target Hadamard/RoPE rotation consistency (`#36345`/`#35929`, `intake-5239`/`5254`) across `q8_0`/`q4_0` KV for our `DFlash2`/`DSpark` drafters | P6 / SPEC-JSON-NGRAM-SUFFIX-AND-QKV-ROT-1 |
| L-P6-02 | intake-5241,5258,5259 | [inference] Backport live successor MIT `llama.cpp #36375` (`intake-5258`, superseding closed `#36415` `intake-5241`: forward-walk context-checkpoint thinning measuring spacing from the previous retained checkpoint while exempting oldest/current-task/recent) onto experimental `v14.2.3`, and execute the `#36351` (`intake-5259`) deterministic main-chat -> long-side-branch -> main-chat-return reproducer specifically on hybrid Qwen GDN models (`Qwen4-35B-A3B`) verifying prefix reuse and recurrent-state integrity alongside `HSF-5` | P6 / KV-SPACED-CHECKPOINTS-HYBRID-PRUNE-1 |
| L-P7-01 | intake-5221..5225,5249,5272 | [non-inference] Implement MIT `Interax` (`intake-5221`..`5225`/`5249`/`5272`) decoupled Voice/Work duplex architecture inside `epyc-orchestrator` (`src/cua/android_cua_duplex.py` + UFH work facade): (a) isolate interruptible voice turns from a session-scoped `BackendInterface` with detached snapshots, local revision counter, artifact-hash diff emission, and SQLite durable receipts keyed by inbound `messageId` (exact idempotency, mid-flight redirect & cancel with zero-late-write fencing); (b) close Interax's stated stream-drop/server-restart recovery gap by integrating our freshly closed `HARNESS-CONJUGACY-BOUNDARY-AND-RECOVERY-1` (`EO@534388339`) portable `(snapshot+datum)` checkpoint envelope; and (c) build an offline interruption fault-injection stress suite (`>=1,000` trials certifying voice-stop, single-completion, redirect, cancel zero-late-write, session-close, and reconnect recovery) | P7 / UFH-INTERAX-VOICEWORK-RECEIPT-AND-RECOVERY-1 |
| L-P7-02 | intake-5225..5228,5272,5273 | [non-inference] Implement MIT `Interax` (`intake-5225`..`5228`/`5272`) A2A 1.0 work-session adapter & local-model swap contract in `epyc-orchestrator`: (a) wire `Context->Session->Task` A2A routing + SSE full-snapshot reconnect validated against Apache-2.0 `a2aproject/a2a-inspector` (`intake-5273`) conformance fixtures; (b) connect OpenAI-compatible `llama-server` + local `whisper.cpp`/TinyASR + `qwentts.cpp`/Kokoro adapters + `--check-asr` preflight + SmartTurn/VoxTurn `/v1/turn` schema shadow hook (declining NVIDIA `SGLang-Omni`/`VoxTurn` weights in `D2`); and (c) enforce explicit per-store retention caps disabling 31-day auto-recording by default | P7 / SPEECH-INTERAX-A2A-LOCAL-SWAP-AND-RETENTION-1 |
| L-P8-01 | intake-5229..5234,5250,5274,5275 | [non-inference] Upgrade freshly closed `epyc-orchestrator/src/swarm_bench/` (`EO@d135e9179`; prereq unblocking Colab `P15`) with MIT `neural-swarms` (`intake-5229`..`5234`/`5250`/`5274`/`5275`): (a) single-YAML declarative spawn rights (sub-agents funded from parent budget, non-escalating permissions), `expect_reply=true` guaranteed terminal outcome (`reply`, `failure_notice`, or `no_answer_receipt`), sleep-until-mail turn release freeing `llama-server` slots, supervising-agent respawn hook, SQLite event timeline/replay/live-steering, and local-model ACP allowlist; and (b) external hidden-state MCP referee (`environments/mcp.py` + `tiny-adder`/`gpt2-adder` pattern) with harness-stamped caller identity, fail-closed OS sandbox probe (`NEURAL_SWARMS_SANDBOX=required` / bubblewrap), randomized-label author-blinded must-cite-rule-and-line reviewer, and per-message `sent_at`/`received_at` delivery forensics for AutoKernel Track B | P8 / SWARM-DECLARATIVE-SLEEP-AND-REFEREE-1 |
| L-P9-01 | intake-5235..5238,5276,5285 | [non-inference] Adopt the three transferable engineering practices from MIT `hermes-agent-blood` (`intake-5235`..`5238`/`5276`/`5285`) in `epyc-orchestrator` (**strictly ZERO Blood rewrite** per operator steering #15): (a) build an instant-local-mock-server latency benchmark isolating pure orchestrator startup, routing, tool dispatch, and serialization overhead independent of model inference speed; (b) add a proof-per-behaviour parity-map schema & lint rule (`docs/port`/`AGENTS.md` discipline: tick only with test or side-by-side proof + explicit `not ported yet` state) for AutoPilot refactoring; and (c) audit and harden pre-model, pre-log, and pre-database tool-output secret redaction + credential-free subprocess env + versioned stdio plugin hook schemas (`5276`/`5285`) | P9 / ORCH-HERMES-OVERHEAD-PARITY-AND-REDACT-1 |
| L-P10-01 | intake-5246,5247,5271 | [non-inference] Extend freshly closed `src/voice/tinyasr_adapter.py` and `scripts/benchmark/tinyasr_vs_whisper_offline_compare.py` (`EO@264e624ca`) with Apache-2.0 `alesha-pro/tinyasr-server` (`intake-5246`/`5247`) and `TinyASR-RU-IT` (`intake-5271`): (a) add RFC 6455 WebSocket + NDJSON `/v1/audio/stream` streaming comparator client, configurable `--max-hotwords` (`0..10,000`), and `1 active + 2 queued -> 503` backpressure tests; (b) add `EouCache` rejected-EOU encoder-output reuse at EOF verifying latency drop & transcript parity; and (c) benchmark `alesha-pro/TinyASR-RU-IT` INT4 QAT as a pinned second TinyASR comparator arm paired with Interax voice turns (`P7`, zero live `:9000` disturbance) | P10 / SPEECH-TINYASR-STREAMING-EOF-AND-RUIT-1 |
| L-P11-01 | intake-5242,5265 | [inference] Implement Apache-2.0 `LoFaR` (`intake-5242`/`5265`) training-free far-field RoPE band drop (retaining low-frequency bands at fixed distant position) + sink-pivoted far-attention calibration (`b(m)`, `lambda(m)`) as a default-off experimental arm in `llama.cpp v14.2.3` HIP flash attention (`gfx90a`) and Zen 5 AVX-512 attention, comparing head-to-head against `YaRN` on local Qwen long-context retrieval (`INF-59` / `YARN-NATIVE-WINDOW-GATE`) | P11 / KV-LOFAR-ROPE-BANDDROP-VS-YARN-1 |
| L-P11-02 | intake-5244 | [non-inference] Implement the pure-CPU certification & streaming-hook layer for `StopHarm` (`intake-5244`) in `epyc-orchestrator` complementing freshly closed `RTG-STITCH-REALTRACE-DETECTOR-CPU-1` (`EO@ce718d7a9`, prereq/companion for Colab `P12`): (a) independent cumulative-envelope exact-binomial request-level certifier bounding lost-correct stopping risk; (b) default-off causal token-stream early-stop hook over `llama-server` SSE thinking streams; and (c) causal-input audit on landed `STITCH` ensuring zero completed-trajectory leakage | P11 / RTG-STOPHARM-CERT-AND-STREAM-HOOK-1 |
| L-P12-01 | intake-5244 | [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`4–6 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + mandatory 20/10 smoke, ZERO Gemma): train a lightweight `StopHarm` (`intake-5244`) early-stopping predictor over frozen `Qwen3-4B-Thinking-2507` (paired stop-harm labels, request-balanced BCE + trajectory loss), certifying risk-controlled thresholds via `P11` and exporting SHA-256-verified predictor weights + threshold manifest for post-soak MI210/EPYC validation | P12 / COLAB-STOPHARM-PREDICTOR-QWEN-1 |
| L-P12-02 | intake-5243 | [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`1–2 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, calibration pass only, ZERO Gemma): run `OARS-KV` (`intake-5243`) offline static calibration on frozen `Qwen4-35B-A3B` computing output-aware within-layer key-channel ranks (ERS) and query-aware per-layer 4-bit-among-2-bit channel budgets (comparing pre-RoPE vs post-RoPE key selection), exporting SHA-256-verified per-layer KV channel masks + packed 4-bit/2-bit format spec for post-soak MI210/EPYC validation (gating `M2` HIP/AVX-512 kernel) | P12 / COLAB-OARSKV-STATIC-MASK-QWEN4-1 |
| L-P13-01 | intake-5203,5205..5207 | [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`2–4 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, **sequenced behind `P1` `QUANT-FROST-MF-ORACLE-AND-CALIB-STREAM-1`** cutting host RAM `<=16 GiB`, ZERO Gemma): calibrate MIT `FROST` (`intake-5203`/`5205`–`5207`) per-model codebooks for frozen `Qwen4-35B-A3B` starting on a bounded layer slice then checkpointing per-layer statistics across the model, exporting SHA-256-verified FROST codebook metadata, calibration stats, and a FROST GGUF artifact for post-soak MI210/EPYC validation | P13 / COLAB-FROST-CALIBRATE-QWEN4-PILOT-1 |
| L-P14-01 | intake-5245 | [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`4–8 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, ZERO Gemma; SDPO stability already verified in `EIR@447762f3b` + `EIR@eae78127e`): run a reduced single-GPU `Qwen3-4B-Thinking-2507` uniform `r=16` LoRA ablation pitting `SDPO (lam=1)` + `Premise-Lift` (`intake-5245`) sign-symmetric frozen-reference edited-prompt credit (with random-reward null & semantic/non-semantic controls and `P12` `EIR@d94888f1e` decontamination + retention guards) head-to-head against incumbent `SDPO (lam=1)`, exporting SHA-256-verified GGUF LoRAs for post-soak MI210/EPYC validation | P14 / COLAB-PREMISELIFT-SDPO-QWEN3-4B-1 |
| L-P15-01 | intake-5229,5231,5232,5274,5275 | [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`4–6 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, **sequenced behind `P8` `SWARM-DECLARATIVE-SLEEP-AND-REFEREE-1`** now that `SWARM-LETTA-COLABFOLD-NANOCLIMB-BENCH-1` CLOSED `EO@d135e9179`, ZERO Gemma): train a small open-weight Qwen uniform `r=16` LoRA worker (`SDPO lam=1` + `P12` guard) to share profiling traces and failed-hypothesis summaries scored by our `P8` external hidden-state MCP referee, exporting a SHA-256-verified GGUF LoRA for local validation | P15 / COLAB-SWARM-REFEREE-WORKER-LORA-1 |
| L-P16-01 | intake-5202,5209,5246,5247,5259,5277,5280,5282 | [non-inference] Harden `.claude/skills/research-intake/scripts/` after Dec-31/Jan-01 intake audits (`0.00 CU`): (a) patch `fetch_sources.py` so GitHub `/releases/tag/`, `/commit/`, `/issues/`, and `/tree/` URLs fetch exact release bodies, commit diffs, full issue threads, and directory manifests via `gh api` (writing mode `0600` raw anchors + canonical `html_sidecar` schemas instead of falling back to repo READMEs); and (b) update `ALLOWED_MODELS` in `audit_stage2_quality.py` to accept active Codex roster slugs (`gpt-6.2-sol`, `gpt-6.3-astra`) alongside `gpt-6.1-sol` and `opus` | P16 / GOV-INTAKE-FETCH-GH-API-AND-CODEX-SLUGS-1 |
| L-M1-01 | items 24,30..33 | Track already-open COLAB-SDPO-LORA-STACK-PILOT-1, conditional Items 30-32, and standing holds/blocks (Item 33) at 0.00 CU. | M1 |
| L-M2-01 | intake-5202,5222,5242,5243,5268 | Gate full HIP/AVX-512 OARS-KV, MXFP4-BP211/EQ1-8, and LoFaR narrow far-key store kernels on P5/P11/P12 GO + monitor Tundra/Interax extras. | M2 |
| L-M3-01 | intake-5254,5255,5257,5283 | Monitor C++ multi-slot DFly2/suffix runtime, AMD fattn-vec F16 follow-on, and TheTom#364 slab destructor rules. | M3 |
| L-M4-01 | intake-5230,5273 | Monitor detached per-agent worktree arena orchestration and Gemini-backed A2A Agent Card host selection. | M4 |
| L-K1-01 | intake-5184,4966,3794,3075,2718,1979,5080 | Log 2 exact input KB duplicates (srose69/optiq=5184, anomalyco/blood=4966) and 5 Wave-0/1 KB expansion hits without duplicate IDs. | K1 |
| L-K2-01 | intake-5202..5285 | Archive full 3-wave saturation custody, 10 gh-api re-anchors, 3 quarantined inline texts, and quality/SC76 SHA-256 receipts. | K2 |
| L-D1-01 | intake-5210,5211,5184,5208 | Decline all Claude exposure / verbatim code copy from MITNC-1.0 llm.asm & optiq and decline redistribution of AGPL-3.0 srose69/mf. | decline:D1-license-firewall |
| L-D2-01 | intake-5202,5219,5221,5228,5242,5268,5278,5283 | Decline foreign-ISA/proprietary runtimes (Windows CUDA zips, SGLang-Omni CUDA 13, Hopper PDL/WGMMA/NVFP4/MXFP8, patched NVIDIA P2P modules, CUDA-only FA3/4, TQ3 kernel, commercial VoxTurn weights, wholesale Interax runtime). | decline:D2-foreign-isa-runtime |
| L-D3-01 | intake-5225,5235..5238 | Decline rewriting epyc-orchestrator in Blood, re-ingesting Letta study, repeating dropped Dec-30/31 pilots, and 31-day default recording retention. | decline:D3-scope-and-privacy |
| L-D4-01 | intake-5281 | Decline Intel hybrid P-core/E-core barrier starvation motivation from llama.cpp #25048 (while keeping atomic work-stealing benchmarked on NPS4 in P3). | decline:D4-non-transferable-cpu-assumption |

## Operator Decisions to Confirm Before Stage 4

1. **Stage-4 Filing Scope (`84` fresh entries `intake-5202`..`5285` + `K1` re-encounters + `23` collision-free tasks `P1`–`P16` + `M1`–`M4`/`K1`–`K2`/`D1`–`D4`):** Confirm filing all `84` entries into `research/intake_index/part-5001-5500.yaml`, archiving `33` Stage-2 dives + `stage3-plan.md`, regenerating wiki digests, compiling `23` fresh `epyc.brief.v1` sidecars (`--tier sol`, zero `--force-quality`), refreshing `:8100`, and handing off to `S0` for immediate parallel `S3`/`S4` dispatch (`10` pure-CPU boxes immediately during soak!).
2. **Unblocked Colab S4 Immediate Wave (`P12`–`P15`: `5` Pilots, `~15–26 G4-h` / `~185–320 CU` out of `1,965.01 CU` Remaining, ZERO Gemma):** Confirm queuing `COLAB-STOPHARM-PREDICTOR-QWEN-1` (`4–6 G4-h`, immediate), `COLAB-OARSKV-STATIC-MASK-QWEN4-1` (`1–2 G4-h`, immediate), `COLAB-PREMISELIFT-SDPO-QWEN3-4B-1` (`4–8 G4-h`, immediate), `COLAB-FROST-CALIBRATE-QWEN4-PILOT-1` (`2–4 G4-h`, sequenced behind `P1` zero-CU RAM-streaming prep), and `COLAB-SWARM-REFEREE-WORKER-LORA-1` (`4–6 G4-h`, sequenced behind `P8` zero-CU MCP referee wiring), while `M1` tracks already-open `COLAB-SDPO-LORA-STACK-PILOT-1` (`3–4 G4-h`, post-soak) and keeps Items #30–#33 at `0.00 CU`.
3. **Clean-Room Firewalls & Hygiene Bonus (`P2` Codex-Only `llm.asm`, `P1` `AGPL-3.0` Oracle-Only `mf`, `P16` `fetch_sources.py` + `audit_stage2_quality.py` Fix):** Confirm keeping `P2` strictly Codex-only clean-room (`MITNC-1.0`), `srose69/mf` personal lab oracle-only (`AGPL-3.0`), and filing `P16` to eliminate future GitHub README fallbacks and unlock `gpt-6.2-sol`/`gpt-6.3-astra` in Stage-2 workers.

## Stage-3 filing payload

```json
{
  "format_version": 2,
  "entry_updates": [],
  "opportunity_reviews": {
    "P1": {
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "project_objective": "Port clean-room MIT FROST3/3.5/4 INT8-MFMA/AVX-512-VNNI kernels + mapped pinned host-RAM expert overflow + disjoint core pinning, while streaming the 165 GiB calibrator to <=16 GiB RAM for Colab P13.",
      "implementation_ref": "llama.cpp@v14.2.3 & epyc-inference-research@d891178a0 (EIR@27373f971 MIT companion tail metrics)",
      "gap": "MI210 gfx90a lacks FROST3/4 (160/161) readers/INT8-MFMA kernels and device-side pinned-host overflow paging; upstream tundra_frost_calibrate.py requires 165 GiB host RAM.",
      "operational_change": "Land zero-CU streamed calibrator + integer MF/FROST oracle immediately on S3 (unblocking Colab P13), then port FROST3/3.5/4 LDS-codebook K32 INT8 MFMA + AVX-512 VNNI + hipHostRegister mapped host overflow + per-request routed-expert LoRA scales post-soak.",
      "benefit_direction": "Sub-4.1 bpw Qwen4-35B-A3B INT8-MFMA decode with lower confident-flip error than IQ3_S/UD-IQ4_XS and lossless DFlash2 parity under partial expert residency.",
      "execution_conditions": "Experimental v14.2.3 worktree only (sealed production untouched); zero redistribution of AGPL-3.0 srose69/mf (clean-room MIT FROST implementation only).",
      "closure_basis": "P1 closes when zero-CU oracle+streamed calibrator passes pytest and post-soak MI210/Cool-48T FROST3.5+DFlash2 KLD/tail/ABBA receipt lands."
    },
    "P2": {
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "project_objective": "Implement clean-room CDNA2 gfx90a FP16 MFMA and Zen 5 AVX-512 equivalents of grouped resident-expert MoE offload, Q8_0 SoA dense Split-K, and +/-65504 FP16 saturation clamping.",
      "implementation_ref": "llama.cpp@v14.2.3 experimental HIP/CPU kernels (Codex-only clean-room lane)",
      "gap": "RDNA3 WMMA kernels in MITNC-1.0 llm.asm do not run on CDNA2 gfx90a and cannot be touched by Claude or copied verbatim; Qwen4 outlier activations lack explicit +/-65504 FP16 clamp regression tests.",
      "operational_change": "Re-implement principles strictly clean-room via Codex: 64x64 8-wave pipelined FP16 MFMA Q8_0 SoA + deterministic Split-K, 16-token grouped IQ4_XS SwiGLU + Q4_K down with tunable >=4-hit GPU/CPU threshold, and +/-65504 clamp parity suite.",
      "benefit_direction": "Faster warm MoE prefill and dense GEMM on gfx90a with protected FP16 dynamic range on Qwen4-35B-A3B.",
      "execution_conditions": "STRICT MITNC-1.0 FIREWALL: Codex-only execution, ZERO Claude exposure, ZERO verbatim code/ASM copy; post-soak MI210/Cool-48T ABBA only.",
      "closure_basis": "P2 closes on clean-room Codex parity + ABBA receipt in epyc-inference-research."
    },
    "P3": {
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "project_objective": "Close 3 upstream silent-correctness/crash classes on MI210 (int64 expert offsets, MMQ tail-pad OOB, tile-FA F16 overflow), port wave64 fused radix TOP_K, and upgrade Zen 5 CPU MUL_MAT_ID + 4-row Q8_0 VNNI.",
      "implementation_ref": "llama.cpp@v14.2.3 ggml-cuda/{mmq,mmvq,mmf,mmvf,fattn-tile,topk}* & ggml-cpu/ops.cpp",
      "gap": "32-bit expert*stride offsets overflow >=2^31 blocks, MMQ src1_q8_1 tail padding risks <8-row OOB, tile-FA half2 VKQ shrinks on long context, TOP_K allocates ~64 MiB temps, and CPU MUL_MAT_ID uses 2.2x workspace.",
      "operational_change": "Backport int64 + OOB + tile-FA F16 fixes first, port 3-pass 11+11+10-bit wave64 LDS radix TOP_K, and benchmark compact CSR CPU row-map + atomic work-stealing + multithreaded AVX-512 VNNI 4-row Q8_0 reuse on Cool-48T.",
      "benefit_direction": "Eliminates silent long-context FA shrinkage & MoE bank crashes while cutting TOP_K latency/VRAM and CPU decode activation prep.",
      "execution_conditions": "Experimental v14.2.3 only; post-soak MI210/Cool-48T TBO + ABBA certification; sealed production untouched.",
      "closure_basis": "P3 closes when all 3 boxes pass 100% TBO/sanitizer parity + paired ABBA receipts."
    },
    "P4": {
      "owner": "handoffs/active/autokernel-akx-program.md",
      "project_objective": "Expand AutoKernel's gfx90a tuning space with launch grid-order, power-of-two pitch-alias coverage, LDS-guarded async KV prefetch stages, and skewed DFlash2/MTP verify MoE tiling.",
      "implementation_ref": "epyc-inference-research@d891178a0 scripts/kernel_rnd/autokernel/",
      "gap": "AutoKernel currently omits launch-order sweeps (collapsing on N=8192 pitch aliases), multi-stage LDS budget guards, mean-rows/expert M-tile selection, and skewed DFlash2 verify batch replays.",
      "operational_change": "Add row-major flat grid-stride vs column-fastest grid-order + 16B vector alignment, deterministic LDS-budgeted KV prefetch depth sweeps, and skewed-routing M-tile + inactive-route skip (`M==0` early return) + shape-only graph-stable dispatch switches.",
      "benefit_direction": "Avoids silent power-of-two HBM channel collapse and skewed-batch verify regressions while keeping deterministic outputs.",
      "execution_conditions": "Post-soak MI210 gfx90a ABBA + deterministic exact-output check; zero FP8/SM90 WGMMA dependency.",
      "closure_basis": "P4 closes when AutoKernel schema/unit tests and MI210 pitch-alias/GQA/skewed-verify receipts land."
    },
    "P5": {
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "project_objective": "Build zero-GPU CPU oracles and PCIe Gen4 roofline comparators for progressive MXFP4-BP211/derpk31duo bit-planes and Magnitude EQ1-8 trellis quant against EXL3 & FROST before investing in HIP kernels.",
      "implementation_ref": "epyc-inference-research@d891178a0 INF-80 quantization & EIR@27373f971 companion tail metrics",
      "gap": "Neither progressive bit-plane PCIe Gen4 cold-expert streaming nor Magnitude EQ1-8 1024-entry LDS trellis decoding has a verified KLD/tail/roofline comparison against EXL3/FROST on MI210+EPYC.",
      "operational_change": "Implement exact 3-plane (hi2/mid1/fine1) + derpk31duo residency-aware CPU oracle scored with KLD/TV/CVaR-1%/confident-flips, model PCIe Gen4 cold-expert crossover vs C=1 launch overhead, and compare Magnitude EQ1-8 KLD frontier.",
      "benefit_direction": "Gives an immediate 0.00-CU GO/DROP gate preventing speculative HIP kernel churn while identifying exact cold-expert streaming wins.",
      "execution_conditions": "Zero-GPU offline Python/CPU work (`0.00 CU`); dispatches immediately on S3/spare cores during live soak.",
      "closure_basis": "P5 closes when CPU oracle unit tests + PCIe Gen4 roofline + INF-80 comparator receipt with explicit GO/DROP gate for M2 land."
    },
    "P6": {
      "owner": "handoffs/active/speculative-decoding.md",
      "project_objective": "Combine coding-agent JSON-escaped n-gram/suffix drafting with DFlash2/MTP, verify draft-vs-target QKV rotation parity, and port live `#36375` spaced prompt checkpoints for branching hybrid Qwen subagents.",
      "implementation_ref": "epyc-inference-research@d891178a0 (EIR@00e453474 adaptive width GO) & llama.cpp@v14.2.3",
      "gap": "Coding-agent JSON tool calls miss literal prompt n-grams (`0/1018` -> `890/1018` with escaped shadow), drafter-vs-quantized-KV rotation parity is unaudited, and server checkpoint pruning erases shared prefixes during side branches.",
      "operational_change": "(1) Zero-CU S3 offline replay comparing `#36404` lazy `<=16 MiB` JSON shadow + `#33856` mixed-hash tag + `#33352` suffix drafting on real coding traces + QKV rotation audit (`#36345`/`#35929`); (2) Post-soak MI210/Cool-48T backport of live `#36375` spaced checkpoints verified on `#36351` reproducer over hybrid Qwen4.",
      "benefit_direction": "Boosts coding-agent verbatim file-edit draft acceptance and recovers up to ~80% prompt prefix reuse across branching subagents.",
      "execution_conditions": "Replay/audit runs immediately at `0.00 CU` on S3; `#36375` C++ benchmark runs post-soak on experimental v14.2.3.",
      "closure_basis": "P6 closes when offline coding-trace replay + rotation audit and post-soak `#36375` hybrid-Qwen reproducer receipt land."
    },
    "P7": {
      "owner": "handoffs/active/harness-program.md",
      "project_objective": "Decouple interruptible voice turns from idempotent background work in epyc-orchestrator UFH, close Interax's restart-recovery gap with our landed Harness Conjugacy envelope, and swap NVIDIA services for local llama-server/TinyASR/Kokoro.",
      "implementation_ref": "epyc-orchestrator@2ec8d1b8b src/cua/android_cua_duplex.py & EO@534388339 Harness Conjugacy recovery envelope",
      "gap": "Voice interruptions currently risk killing or duplicating background tasks; UFH lacks messageId SQLite idempotency, detached snapshot revisions, A2A 1.0 conformance tests, and explicit per-store retention opt-ins.",
      "operational_change": "(1) Build Voice/Work split + SQLite `messageId` receipt admission + detached snapshots + revision counter + zero-late-write redirect/cancel + Harness Conjugacy reconnect recovery + >=1,000-trial offline interruption stress suite; (2) Wire A2A 1.0 adapter checked against `a2a-inspector`, local llama-server/TinyASR/Kokoro swap, `--check-asr` preflight, SmartTurn/VoxTurn contract shadow, and opt-in retention caps.",
      "benefit_direction": "Sub-50 ms voice barge-in with exactly-once background completion, zero late writes, and full stream-drop recovery on local hardware.",
      "execution_conditions": "100% pure-CPU zero-CU S3 implementation + offline stress suite; zero live :9000/:9002/:8000 disruption; NVIDIA SGLang-Omni/VoxTurn weights declined in D2.",
      "closure_basis": "P7 closes when both UFH/speech boxes pass pytest, ruff, a2a-inspector fixtures, and >=1,000-trial interruption stress gate."
    },
    "P8": {
      "owner": "handoffs/active/harness-program.md",
      "project_objective": "Upgrade our freshly closed `src/swarm_bench/` (`EO@d135e9179`) with single-YAML spawn/budget policies, `expect_reply=true`, sleep-until-mail slot release, hidden-state MCP referee, fail-closed sandbox, and author-blinded must-cite review.",
      "implementation_ref": "epyc-orchestrator@2ec8d1b8b src/swarm_bench/{bus,policy,ledger}.py",
      "gap": "`src/swarm_bench/` lacks declarative parent-funded spawn rights, `expect_reply=true` terminal guarantees, sleep-until-mail `llama-server` slot release, external hidden-state MCP referee with caller stamping, fail-closed bubblewrap probe, and blinded reviewer forensics.",
      "operational_change": "Implement YAML policy/spawn budgets, `expect_reply` guarantee, sleep-until-mail + supervising respawn, SQLite timeline/replay/live-steering, local ACP allowlist, external MCP referee (`environments/mcp.py` + `tiny-adder`/`gpt2-adder` pattern), fail-closed sandbox probe, and randomized-label must-cite reviewer.",
      "benefit_direction": "Frees GPU/CPU slots during idle waits, prevents reward hacking via referee-private hidden state, eliminates family bias in peer review, and unblocks Colab P15 swarm-native worker training.",
      "execution_conditions": "100% pure-CPU zero-CU S3 implementation + offline mock-worker dry runs; zero live swarm launch without operator start.",
      "closure_basis": "P8 closes when `src/swarm_bench/` tests, MCP referee dry-run, sandbox probe, and blinded reviewer tests pass (`pytest` + `ruff`)."
    },
    "P9": {
      "owner": "handoffs/active/engineering-hygiene-backlog.md",
      "project_objective": "Adopt Hermes-in-Blood's 3 transferable engineering practices in epyc-orchestrator without touching Blood as an implementation language.",
      "implementation_ref": "epyc-orchestrator@2ec8d1b8b telemetry, AutoPilot refactoring docs, tool-output/plugin boundaries",
      "gap": "Orchestrator overhead (startup, routing, tool dispatch, serialization) lacks an instant-local-server benchmark decoupling it from LLM latency; AutoPilot refactors lack proof-per-behaviour parity maps; secret redaction needs end-to-end pre-model/pre-log/pre-DB verification.",
      "operational_change": "Build an instant-mock-server overhead benchmark, add proof-per-behaviour parity-map schema & lint for AutoPilot refactors, and harden pre-model/pre-log/pre-DB secret redaction + credential-free subprocess env + versioned stdio plugin hook contracts (`5276`/`5285`).",
      "benefit_direction": "Quantifies pure Python orchestrator overhead, prevents silent feature regressions during refactors, and hardens credential hygiene.",
      "execution_conditions": "100% pure-CPU zero-CU S3 implementation; Blood rewrite explicitly declined in D3.",
      "closure_basis": "P9 closes when instant-server benchmark receipt, parity-map lint, and secret-redaction + hook-schema tests pass (`pytest` + `ruff`)."
    },
    "P10": {
      "owner": "handoffs/active/speech-and-multimodal.md",
      "project_objective": "Extend our freshly closed TinyASR offline comparator (`EO@264e624ca`) with full-duplex WebSocket streaming, rejected-EOU encoder reuse at EOF, and pinned `TinyASR-RU-IT` INT4 evaluation.",
      "implementation_ref": "epyc-orchestrator@2ec8d1b8b src/voice/tinyasr_adapter.py & scripts/benchmark/tinyasr_vs_whisper_offline_compare.py",
      "gap": "Current TinyASR adapter tests batch WAV + hotwords only; lacks RFC 6455 WebSocket/NDJSON streaming, `EouCache` EOF encoder reuse (-30% median latency), `--max-hotwords` 10k cap/503 backpressure tests, and `TinyASR-RU-IT` INT4 comparison.",
      "operational_change": "Add WS/NDJSON `/v1/audio/stream` client + backpressure assertions, `EouCache` EOF reuse parity check, and `TinyASR-RU-IT` INT4 comparator arm aligned with Interax voice turns (`P7`).",
      "benefit_direction": "Cuts offline/streaming STT latency ~30% and prepares drop-in local streaming ASR for UFH + Android voice.",
      "execution_conditions": "100% pure-CPU zero-CU S3/S2 offline work; zero disturbance to live :9000/:9002 speech daemons.",
      "closure_basis": "P10 closes when streaming/EouCache/RU-IT unit tests + frozen-WAV comparator receipt pass (`pytest` + `ruff`)."
    },
    "P11": {
      "owner": "handoffs/active/kv-cache-program.md",
      "project_objective": "Test LoFaR far-field RoPE band drop + sink calibration against YaRN on local Qwen long-context retrieval, and land StopHarm's pure-CPU exact-binomial risk certifier + SSE stream hook complementing STITCH.",
      "implementation_ref": "llama.cpp@v14.2.3 & epyc-orchestrator@2ec8d1b8b (EO@ce718d7a9 STITCH)",
      "gap": "Local long-context Qwen retrieval relies on YaRN without a LoFaR far-band/sink-calibrated baseline; epyc-orchestrator lacks certified lost-correct early stopping for thinking budgets and STITCH needs causal-input leakage verification.",
      "operational_change": "(1) Immediate zero-CU S3 box: implement StopHarm cumulative-envelope exact-binomial certifier + default-off causal SSE stopping hook + STITCH causal-input audit (`RTG-STOPHARM-CERT-AND-STREAM-HOOK-1`); (2) Post-soak MI210/Cool-48T box: implement default-off LoFaR arm in HIP/AVX-512 attention vs YaRN (`KV-LOFAR-ROPE-BANDDROP-VS-YARN-1`).",
      "benefit_direction": "Enables certified 25–38% thinking-token reduction with bounded lost-correct risk and tests training-free long-context retrieval gains.",
      "execution_conditions": "StopHarm certifier/hook runs immediately at `0.00 CU` on S3 (unblocking Colab P12 scoring); LoFaR runs post-soak on experimental v14.2.3.",
      "closure_basis": "P11 closes when S3 certifier/hook tests pass and post-soak LoFaR vs YaRN retrieval/KLD/tok/s receipt lands."
    },
    "P12": {
      "owner": "handoffs/active/colab-training-program.md",
      "project_objective": "Dispatch two immediately unblocked single-GPU Colab S4 pilots (Items 25 & 26) out of `1,965.01 CU` available, producing portable weights/masks for post-soak MI210/EPYC validation.",
      "implementation_ref": "epyc-inference-research@d891178a0 scripts/colab_prep/ & Colab S4 (`1,965.01 CU` idle)",
      "gap": "Frozen local Qwen models lack a certified early-stopping predictor (`StopHarm`) and a static mixed-precision 4-bit-among-2-bit KV channel mask (`OARS-KV`).",
      "operational_change": "(1) `COLAB-STOPHARM-PREDICTOR-QWEN-1` (`4-6 G4-h`): train lightweight paired stop-harm predictor over frozen Qwen3-4B-Thinking-2507 and certify risk thresholds via P11; (2) `COLAB-OARSKV-STATIC-MASK-QWEN4-1` (`1-2 G4-h`): run ERS output-aware + query-aware static KV calibration on frozen Qwen4-35B-A3B (pre- vs post-RoPE) exporting mask + packed format spec.",
      "benefit_direction": "Targets 25–38% thinking-token savings at <1 pp accuracy drop and ~72% recovery of 2-bit KV NLL loss at +0.19 bits/elem.",
      "execution_conditions": "1 GPU each, 24h Drive checkpoint/resume + mandatory 20/10 smoke, ZERO Gemma, ZERO interference with live AutoPilot soak.",
      "closure_basis": "P12 closes when both Colab receipts, SHA-256 artifacts, and post-soak local MI210/EPYC validation metrics land."
    },
    "P13": {
      "owner": "handoffs/active/colab-training-program.md",
      "project_objective": "Calibrate FROST codebooks for frozen Qwen4-35B-A3B on a single Colab GPU after P1 reduces host RAM from 165 GiB to <=16 GiB.",
      "implementation_ref": "epyc-inference-research@d891178a0 & P1 QUANT-FROST-MF-ORACLE-AND-CALIB-STREAM-1",
      "gap": "Upstream FROST calibration assumes 165 GiB host RAM; once P1 streams the n-gram table and checkpoints per layer, Colab can generate our own verifiable Qwen4-35B-A3B FROST codebooks & GGUF.",
      "operational_change": "Run `COLAB-FROST-CALIBRATE-QWEN4-PILOT-1` (`2-4 G4-h`, starting with a few layers then scaling with per-layer Drive checkpoints), exporting SHA-256 codebook metadata, calibration stats, and FROST GGUF for post-soak MI210/EPYC validation.",
      "benefit_direction": "Delivers reproducible, project-owned Qwen4-35B-A3B FROST weights for head-to-head KLD/confident-flip/DFlash2/tok/s benchmarking vs Q4_K_M & IQ4_XS.",
      "execution_conditions": "Strictly sequenced behind P1 zero-CU RAM-streaming prep; 1 GPU, 24h Drive resume + 20/10 smoke.",
      "closure_basis": "P13 closes when Colab calibration receipt, FROST GGUF SHA-256, and post-soak MI210/EPYC KLD/tail/DFlash2 receipt land."
    },
    "P14": {
      "owner": "handoffs/active/colab-training-program.md",
      "project_objective": "Test Premise-Lift sign-symmetric edited-prompt credit as an auxiliary term alongside our newly proven winning `SDPO (lam=1)` recipe (`EIR@447762f3b`, `EIR@eae78127e`) with P12 retention guard.",
      "implementation_ref": "epyc-inference-research@d891178a0 (EIR@447762f3b SDPO winner, EIR@d94888f1e P12 guard)",
      "gap": "Premise-Lift reported +6.4..+13.4 pp vs Dr.GRPO on Qwen3-4B/8B on B200, but its additive lift on top of our winning SDPO (lam=1) uniform r=16 LoRA recipe on a single Colab GPU is unmeasured.",
      "operational_change": "Run reduced single-GPU `Qwen3-4B-Thinking-2507` uniform r=16 ablation comparing `SDPO (lam=1)` vs `SDPO (lam=1) + Premise-Lift` plus random-reward null & semantic/non-semantic controls under P12 decontamination + retention guards.",
      "benefit_direction": "Determines whether 1 extra edited-prompt forward pass further lifts reasoning & conflict-premise accuracy without prior-role forgetting.",
      "execution_conditions": "1 GPU, 4-8 G4-h cap, 24h Drive resume + 20/10 smoke, ZERO Gemma; exports SHA-256 GGUF LoRAs for post-soak MI210/EPYC check.",
      "closure_basis": "P14 closes when paired Colab stability/Pass@1/Pass@8/retention receipt and post-soak KLD/tok/s validation land."
    },
    "P15": {
      "owner": "handoffs/active/colab-training-program.md",
      "project_objective": "Capitalize on overnight closure of `SWARM-LETTA-COLABFOLD-NANOCLIMB-BENCH-1` (`EO@d135e9179`) by training a small open-weight Qwen LoRA worker to share profiling traces/failures scored by our P8 external MCP referee.",
      "implementation_ref": "epyc-orchestrator@2ec8d1b8b src/swarm_bench/ & P8 SWARM-DECLARATIVE-SLEEP-AND-REFEREE-1",
      "gap": "Item 29 waited on `SWARM-LETTA-COLABFOLD-NANOCLIMB-BENCH-1`, which is now CLOSED; once P8 adds the external hidden-state MCP referee, we can immediately train a swarm-native trace-sharing LoRA worker on Colab S4.",
      "operational_change": "Run `COLAB-SWARM-REFEREE-WORKER-LORA-1` (`4-6 G4-h`, uniform r=16 Qwen LoRA, `SDPO lam=1` + P12 guard, scored by P8 MCP referee), exporting a SHA-256 GGUF LoRA validated locally at matched `WeightedTokenLedger` budgets.",
      "benefit_direction": "Tests whether swarm-trained workers cut coordination-token chatter and raise hard-task swarm solve rates over untrained local explorers.",
      "execution_conditions": "Strictly sequenced behind P8 zero-CU MCP referee wiring; 1 GPU, 24h Drive resume + 20/10 smoke, ZERO Gemma.",
      "closure_basis": "P15 closes when Colab training receipt, GGUF LoRA SHA-256, and local matched-WeightedTokenLedger swarm comparison land."
    },
    "P16": {
      "owner": "handoffs/active/engineering-hygiene-backlog.md",
      "project_objective": "Eliminate manual `gh api` re-anchoring workarounds discovered on Dec 31 and Jan 1 by fixing `fetch_sources.py` and updating `audit_stage2_quality.py` active Codex model slugs.",
      "implementation_ref": "epyc-root@2d4f12322 .claude/skills/research-intake/scripts/{fetch_sources,audit_stage2_quality}.py",
      "gap": "`fetch_sources.py` fell back to repo README on GitHub `/releases/tag/`, `/commit/`, `/issues/`, and `/tree/` URLs (10 entries across Dec 31 & Jan 1); `audit_stage2_quality.py` `ALLOWED_MODELS` still pins `gpt-6.1-sol` instead of current `gpt-6.2-sol`/`gpt-6.3-astra`.",
      "operational_change": "Patch `fetch_sources.py` to fetch full release bodies, commit diffs, issue threads, and tree manifests via `gh api` (mode 0600 raw anchors + canonical `html_sidecar`), add `gpt-6.2-sol`/`gpt-6.3-astra` to `ALLOWED_MODELS`, and add targeted pytest unit tests.",
      "benefit_direction": "Makes every future research-intake run faster, cleaner, and aligned with current Codex generations with zero manual re-anchoring.",
      "execution_conditions": "100% pure-CPU zero-CU S5/S3 hygiene task; targeted pytest + ruff.",
      "closure_basis": "P16 closes when patched scripts and regression unit tests pass in epyc-root."
    },
    "M1": {
      "owner": "handoffs/active/colab-training-program.md",
      "project_objective": "Track already-open `COLAB-SDPO-LORA-STACK-PILOT-1` (Item 24, P12 prep ready post-soak, zero duplicate box), conditional Items 30–32, and standing holds/blocks (Item 33) at `0.00 CU`.",
      "implementation_ref": "handoffs/active/colab-training-program.md@2d4f12322",
      "gap": "Conditional pilots must not burn CU before their triggers fire; standing holds remain frozen until operator un-holds.",
      "operational_change": "Hold at 0.00 CU: (24) already-open `COLAB-SDPO-LORA-STACK-PILOT-1` runs post-soak; (30) 2-seed uniform vs concentrated LoRA ranks ONLY if SDPO pilot shows forgetting; (31) PreCogKV bridge ONLY if released NativeMapperV3 underperforms; (32) LoRA weight perturbation low priority; (33) PHOTON-27B & DS41F-1214 DFlash2 held, Qwen4 own-harness RL blocked (`-8.00 pp`).",
      "benefit_direction": "Protects `1,965.01 CU` balance for high-ROI P12–P15 pilots while keeping every trigger explicit.",
      "execution_conditions": "Zero CU spend until explicit trigger or operator un-hold.",
      "closure_basis": "Logged as durable monitor in `colab-training-program.md` (zero boxes)."
    },
    "M2": {
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "project_objective": "Gate full HIP/AVX-512 kernels for OARS-KV, MXFP4-BP211/derpk31duo, Magnitude EQ1-8, and LoFaR narrow far-key store on upstream offline/Colab screens, plus monitor Tundra Anthropic heartbeats & Interax eager scheduler.",
      "implementation_ref": "handoffs/active/quantization-and-low-bit.md@2d4f12322",
      "gap": "Porting custom HIP/AVX-512 quant/attention kernels ahead of P5/P11/P12 feasibility GO risks wasted engineering.",
      "operational_change": "Monitor at 0.00 CU: unlock HIP/AVX-512 packed OARS-KV after P12 GO, MXFP4-BP211/derpk31duo or EQ1-8 LDS trellis after P5 GO, LoFaR narrow far-key store after P11 GO, and Tundra Anthropic heartbeats / Interax eager scheduler / host n-gram defaults when needed.",
      "benefit_direction": "Prevents premature kernel churn while preserving exact unlock criteria.",
      "execution_conditions": "Zero compute until P5/P11/P12 GO receipts fire.",
      "closure_basis": "Logged as durable monitor in `quantization-and-low-bit.md` (zero boxes)."
    },
    "M3": {
      "owner": "handoffs/active/speculative-decoding.md",
      "project_objective": "Monitor C++ runtime integration of `#33352` suffix drafting, `#35929` multi-slot draft blocks, `#36325` AMD `fattn-vec` F16 accumulators, and `TheTom#364` slab destructor rules.",
      "implementation_ref": "handoffs/active/speculative-decoding.md@2d4f12322",
      "gap": "Suffix runtime integration depends on P6 offline coding-trace GO; `fattn-vec` F16 only needs patching if P3 tile-FA audit exposes residual vec drift.",
      "operational_change": "Monitor at 0.00 CU: promote `#33352`/`#36404` C++ port if P6 replay clears GO; inspect AMD `fattn-vec` F16 only if P3 flags vec-kernel drift; carry `TheTom#364` slab lifetime rules into P1.",
      "benefit_direction": "Keeps C++ fork surface minimal and evidence-gated.",
      "execution_conditions": "Zero compute until P3/P6 gates fire.",
      "closure_basis": "Logged as durable monitor in `speculative-decoding.md` (zero boxes)."
    },
    "M4": {
      "owner": "handoffs/active/harness-program.md",
      "project_objective": "Monitor detached per-agent git worktree apply-the-winner orchestration (`5230`) and Gemini-backed A2A Agent Card host selection (`5273`) until P7/P8 live runs establish demand.",
      "implementation_ref": "handoffs/active/harness-program.md@2d4f12322",
      "gap": "Core voice/work decoupling (P7) and declarative MCP-referee swarm bench (P8) must land before adding automated worktree-merge arenas or dynamic host discovery.",
      "operational_change": "Monitor at 0.00 CU: revisit detached worktree arenas & A2A host selection after P7/P8 live operator trials.",
      "benefit_direction": "Avoids scope creep while preserving clean follow-on hooks.",
      "execution_conditions": "Zero compute until P7/P8 live runs conclude.",
      "closure_basis": "Logged as durable monitor in `harness-program.md` (zero boxes)."
    },
    "K1": {
      "owner": "handoffs/active/stack-lifecycle-program.md",
      "project_objective": "Record exact KB duplicates without minting duplicate intake IDs: inputs `srose69/optiq` (`intake-5184`) and `anomalyco/blood` (`intake-4966`), plus expansion hits `llama.cpp #28302` (`3794`), `#30036` (`3075`), `#32613` (`2718`), `magnitudedev/magnitude` (`1979`), and `llm.asm #669` (`5080`).",
      "implementation_ref": "research/intake_index/part-*.yaml@2d4f12322",
      "gap": "Preventing duplicate intake IDs keeps KB provenance clean while routing all fresh delta links cleanly into Waves 0–2.",
      "operational_change": "Log all 7 KB re-encounters cleanly in K1 with zero duplicate intake IDs.",
      "benefit_direction": "Preserves 1:1 URL-to-intake-ID invariant across 5,277 total KB entries.",
      "execution_conditions": "Documentation/custody note only; zero compute.",
      "closure_basis": "Closed on Stage-4 landing in `stack-lifecycle-program.md`."
    },
    "K2": {
      "owner": "handoffs/active/stack-lifecycle-program.md",
      "project_objective": "Preserve exact Stage-2/SC76 SHA-256 audit receipts, 3-wave saturation accounting (`49` W0 + `27` W1 + `8` W2 across `33` workers), 10 `gh api` re-anchors, and 3 quarantined inline records (`5248`–`5250`).",
      "implementation_ref": "research/deep-dives/intake-20270101-jan01/",
      "gap": "Full audit traceability from raw anchors through SC76 second-reader entailment to Stage-4 handoff boxes.",
      "operational_change": "Record exact custody receipts in K2 confirming clean saturation at Wave k=2 (84 entries, 33 workers, quality PASS 0 waivers file_sha256=14b44c493866, SC76 833/833 exit 0 sha256=36dfccfad3f7).",
      "benefit_direction": "Reproducible audit trail for every claimed metric and disposition.",
      "execution_conditions": "Documentation/custody note only; zero compute.",
      "closure_basis": "Closed on Stage-4 landing in `stack-lifecycle-program.md`."
    }
  },
  "opportunity_scan": [
    {
      "scan_id": "SC-01",
      "source_ref": "intake-5202..5209,5248,5267..5270,5283",
      "implementation_ref": "llama.cpp@v14.2.3 & epyc-inference-research@d891178a0 (EIR@27373f971 MIT companion tail metrics)",
      "mechanism": "FROST Codebook Quantization, Partial-Residency Host Overflow & Streamed Calibration Prep (`Tundra v0.3.0/v0.3.1`, `srose69/mf`, `TheTom#364`)",
      "consumer": "handoffs/active/kernel-champion-and-promotion.md",
      "application": "[inference] Port clean-room MIT `Tundra v0.3.0/v0.3.1` (`intake-5202`..`5209`/`5267`..`5269`) and `TheTom/llama-cpp-turboquant #364` (`intake-5283`) onto experimental `llama.cpp v14.2.3`: (a) implement `FROST3`/`FROST4` (`160`/`161`, 16x8 non-linear int8 codebook + FP16 scale sign-bit bank selector) decoded into 64 KiB LDS feeding K32 INT8 MFMA (`<=64` VGPRs, zero spills, 16/32-row prompt tiles, grouped 4-way verify lookup) on MI210 `gfx90a` and Zen 5 AVX-512 VNNI on EPYC; (b) add calibrated per-layer expert cache + collision-free device-side address table reading overflow experts from `hipHostRegister` mapped pinned host memory on the nearest NPS4 node (certifying partial-residency `DFlash2` parity); and (c) validate disjoint CPU core pinning (`SERVING.md`) + continuous per-request `lora_scales` including routed experts against `Q4_K_M`/`IQ4_XS` using landed MIT companion tail metrics (`EIR@27373f971`)",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P1-01"
      ],
      "basis": "Grounded against live origin/main (epyc-root@2d4f12322, epyc-orchestrator@2ec8d1b8b, epyc-inference-research@d891178a0, llama.cpp@v14.2.3) and mapped to handoffs/active/kernel-champion-and-promotion.md."
    },
    {
      "scan_id": "SC-02",
      "source_ref": "intake-5205,5206,5208,5270",
      "implementation_ref": "llama.cpp@v14.2.3 & epyc-inference-research@d891178a0 (EIR@27373f971 MIT companion tail metrics)",
      "mechanism": "FROST Codebook Quantization, Partial-Residency Host Overflow & Streamed Calibration Prep (`Tundra v0.3.0/v0.3.1`, `srose69/mf`, `TheTom#364`)",
      "consumer": "handoffs/active/quantization-and-low-bit.md",
      "application": "[non-inference] Zero-GPU CPU prep (`0.00 CU`; prereq unblocking Colab `P13`): (a) refactor MIT `tundra_frost_calibrate.py` (`intake-5206`, SwiGLU alpha migration `5205`, `prob^2` + logit-margin weighting) so the stated 165 GiB host n-gram table streams from disk with per-layer checkpointing in `<=16 GiB` host RAM suitable for single-GPU Colab; and (b) build an independent pure-Python integer oracle from `FROST` (`5205`) and `srose69/mf` (`intake-5208`/`5270`, `AGPL-3.0`/`CC-BY-4.0`, personal non-commercial lab evaluation only per `RULING-20261230-001`, zero redistribution) verifying exact integer accumulation, scale sign-bit bank selection, and 4.04/4.27 bpw fidelity",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P1-02"
      ],
      "basis": "Grounded against live origin/main (epyc-root@2d4f12322, epyc-orchestrator@2ec8d1b8b, epyc-inference-research@d891178a0, llama.cpp@v14.2.3) and mapped to handoffs/active/quantization-and-low-bit.md."
    },
    {
      "scan_id": "SC-03",
      "source_ref": "intake-5210,5211",
      "implementation_ref": "llama.cpp@v14.2.3 experimental HIP/CPU kernels (Codex-only clean-room lane)",
      "mechanism": "Clean-Room AMD MoE Offload, Q8_0 SoA Split-K & FP16 Outlier Clamp (`llm.asm #698/#697` — STRICT CODEX-ONLY `MITNC-1.0`)",
      "consumer": "handoffs/active/kernel-champion-and-promotion.md",
      "application": "[inference] **STRICT CODEX-ONLY CLEAN-ROOM FIREWALL (`MITNC-1.0` — ZERO Claude exposure, ZERO verbatim code/ASM copy from `llm.asm` `intake-5210`/`5211`!):** Re-implement the extracted principles from scratch for MI210 `gfx90a` (CDNA2 FP16 MFMA replacing RDNA3 WMMA, wave64, 64 KiB LDS) and Zen 5 EPYC AVX-512 on experimental `v14.2.3`: (a) Q8_0 SoA 64x64 8-wave pipelined dense FP16 MFMA with deterministic Split-K; (b) 16-token grouped `IQ4_XS` gate/up fused SwiGLU + `Q4_K` down MoE offload tuning the GPU-vs-CPU expert hit threshold (`>=4` hits) with two async dispatches per layer; and (c) mandatory `+/-65504` FP32->FP16 outlier-activation saturation clamp tests on Qwen4-35B-A3B",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P2-01"
      ],
      "basis": "Grounded against live origin/main (epyc-root@2d4f12322, epyc-orchestrator@2ec8d1b8b, epyc-inference-research@d891178a0, llama.cpp@v14.2.3) and mapped to handoffs/active/kernel-champion-and-promotion.md."
    },
    {
      "scan_id": "SC-04",
      "source_ref": "intake-5213,5255,5260..5262,5280,5282",
      "implementation_ref": "llama.cpp@v14.2.3 ggml-cuda/{mmq,mmvq,mmf,mmvf,fattn-tile,topk}* & ggml-cpu/ops.cpp",
      "mechanism": "`llama.cpp` Core GPU/CPU Safety Fixes, Wave64 Fused Radix Top-K & Zen 5 AVX-512 VNNI 4-Row Reuse (`#36431/#32965/#33044/#27792/#36325/#35562/#36394/#36437/#34600/#25048/#36471`)",
      "consumer": "handoffs/active/kernel-champion-and-promotion.md",
      "application": "[inference] Safety-critical upstream MIT `llama.cpp` audit & backport onto experimental `v14.2.3` `gfx90a`: (a) widen expert/channel/row offsets to `int64_t` across `mmq.cu`, `mmvq.cu`, `mmf.cuh`, and `mmvf.cu` (`#36431`/`#32965`/`#33044`, `intake-5213`/`5260`/`5261`, adding the `>=2^31`-block large-expert-bank regression test from `#27861`/`5262`); (b) audit & fix `src1_q8_1` tail padding and `<8`-row `ids_dst` OOB reads in MMQ `mul_mat_id` (`#27792`, `intake-5282`); and (c) backport `fattn-tile` `half2` VKQ overflow fix + dynamic `log(2)` KQ-max raise (`#36325`/`#35562`, `intake-5255`/`5280`) preventing silent long-context attention shrinkage on `gfx90a`",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P3-01"
      ],
      "basis": "Grounded against live origin/main (epyc-root@2d4f12322, epyc-orchestrator@2ec8d1b8b, epyc-inference-research@d891178a0, llama.cpp@v14.2.3) and mapped to handoffs/active/kernel-champion-and-promotion.md."
    },
    {
      "scan_id": "SC-05",
      "source_ref": "intake-5212",
      "implementation_ref": "llama.cpp@v14.2.3 ggml-cuda/{mmq,mmvq,mmf,mmvf,fattn-tile,topk}* & ggml-cpu/ops.cpp",
      "mechanism": "`llama.cpp` Core GPU/CPU Safety Fixes, Wave64 Fused Radix Top-K & Zen 5 AVX-512 VNNI 4-Row Reuse (`#36431/#32965/#33044/#27792/#36325/#35562/#36394/#36437/#34600/#25048/#36471`)",
      "consumer": "handoffs/active/autokernel-akx-program.md",
      "application": "[inference] Port MIT `llama.cpp #36394` (`intake-5212`) single-block-per-row fused 3-pass `11+11+10`-bit radix `TOP_K` kernel (aligned `float4` loads, 8 KiB LDS histograms, parallel wave64 suffix scan, early exit, deterministic lowest-column tie-breaking, eliminating up to `~64 MiB` temp workspace) onto experimental `v14.2.3` MI210 `gfx90a`",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P3-02"
      ],
      "basis": "Grounded against live origin/main (epyc-root@2d4f12322, epyc-orchestrator@2ec8d1b8b, epyc-inference-research@d891178a0, llama.cpp@v14.2.3) and mapped to handoffs/active/autokernel-akx-program.md."
    },
    {
      "scan_id": "SC-06",
      "source_ref": "intake-5214,5215,5263,5281",
      "implementation_ref": "llama.cpp@v14.2.3 ggml-cuda/{mmq,mmvq,mmf,mmvf,fattn-tile,topk}* & ggml-cpu/ops.cpp",
      "mechanism": "`llama.cpp` Core GPU/CPU Safety Fixes, Wave64 Fused Radix Top-K & Zen 5 AVX-512 VNNI 4-Row Reuse (`#36431/#32965/#33044/#27792/#36325/#35562/#36394/#36437/#34600/#25048/#36471`)",
      "consumer": "handoffs/active/cpu-decode-roofline-program.md",
      "application": "[inference] Benchmark two MIT `llama.cpp` CPU optimizations on `Cool-48T Nodes 2+3` (`HIP_VISIBLE_DEVICES=-1`, experimental `v14.2.3`): (a) backport `#36437` (`intake-5214`) compact CSR-style `MUL_MAT_ID` counting-sort row map (`14.581->6.612 MiB` workspace, aligned with `KRN-HIP-MOE-COUNTING-SORT-1`) + `#25048`/`#34600` (`intake-5281`/`5263`) atomic work-stealing chunk scheduling; and (b) generalize `#36471` (`intake-5215`) 4-row `Q8_0` activation magnitude/scale reuse (original non-repacked layout, `-128` & tail fallback) to multithreaded Zen 5 `AVX-512 VNNI` decode and MTP verification",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P3-03"
      ],
      "basis": "Grounded against live origin/main (epyc-root@2d4f12322, epyc-orchestrator@2ec8d1b8b, epyc-inference-research@d891178a0, llama.cpp@v14.2.3) and mapped to handoffs/active/cpu-decode-roofline-program.md."
    },
    {
      "scan_id": "SC-07",
      "source_ref": "intake-5217..5219,5251..5253,5278,5279",
      "implementation_ref": "epyc-inference-research@d891178a0 scripts/kernel_rnd/autokernel/",
      "mechanism": "AutoKernel Grid-Order Tuning, LDS-Guarded GQA Prefetch & Skewed Spec-Verify MoE Tiles (`ROCm/aiter #8924/#6417`, `sglang #61058/#54307/#55606/#54394/#55587/#55607`)",
      "consumer": "handoffs/active/autokernel-akx-program.md",
      "application": "[inference] Extend AutoKernel (`INF-06`/`INF-82`) on MI210 `gfx90a`: (a) add launch grid-order (column-fastest vs flat row-major grid-stride `#8924`/`#6417`, `intake-5217`/`5251`) + power-of-two pitch-alias widths (`N=8192`) + 16B vector alignment to fused-kernel tuning; (b) add 64 KiB LDS-budget-guarded async KV prefetch stage sweeps preserving exact tile/split/V-layout/reduction order (`#61058`, `intake-5218`); and (c) add `DFlash2`/MTP verification batch sizes & skewed-routing replays, mean-rows/expert M-tile selection, inactive-route skipping (`M==0` early return), and shape-only graph-stable dispatch switches (`#54307`/`#55606`/`#54394`/`#55587`/`#55607`, `intake-5219`/`5252`/`5253`/`5278`/`5279`)",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P4-01"
      ],
      "basis": "Grounded against live origin/main (epyc-root@2d4f12322, epyc-orchestrator@2ec8d1b8b, epyc-inference-research@d891178a0, llama.cpp@v14.2.3) and mapped to handoffs/active/autokernel-akx-program.md."
    },
    {
      "scan_id": "SC-08",
      "source_ref": "intake-5216,5220,5264,5266,5284",
      "implementation_ref": "epyc-inference-research@d891178a0 INF-80 quantization & EIR@27373f971 companion tail metrics",
      "mechanism": "Low-Bit Bit-Plane & Trellis Offline Feasibility Screen (`MXFP4-BP211`, `derpk31duo`, `Magnitude EQ1-8 #36448`)",
      "consumer": "handoffs/active/quantization-and-low-bit.md",
      "application": "[non-inference] Zero-GPU offline CPU oracle, PCIe Gen4 roofline, and `INF-80` comparator screen gating any C++/HIP kernel work (`M2`): (a) implement `MXFP4-BP211` (`intake-5220`/`5266`) 3-plane (`hi2`/`mid1`/`fine1`, 64 KiB page / 128 B cache-line aligned) + MIT `derpk31duo` (`intake-5284`) residency-aware plane recovery CPU oracle, scoring KLD/TV/CVaR-1%/confident-flips (`EIR@27373f971`) across 2/3/4-bit modes and modeling PCIe Gen4 cold-expert streaming crossover vs C=1 launch overhead and warp-level max-precision mixed-batch safety; and (b) compare `Magnitude EQ1-EQ8` (`#36448`, `intake-5216`/`5264`, 14-bit sliding window + 4 KiB 1024-entry LDS codebook + Hadamard rotation) trellis KLD/decode frontier against our `INF-80` `EXL3` and `FROST` (`P1`)",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P5-01"
      ],
      "basis": "Grounded against live origin/main (epyc-root@2d4f12322, epyc-orchestrator@2ec8d1b8b, epyc-inference-research@d891178a0, llama.cpp@v14.2.3) and mapped to handoffs/active/quantization-and-low-bit.md."
    },
    {
      "scan_id": "SC-09",
      "source_ref": "intake-5239,5240,5254,5256,5257,5277",
      "implementation_ref": "epyc-inference-research@d891178a0 (EIR@00e453474 adaptive width GO) & llama.cpp@v14.2.3",
      "mechanism": "`llama.cpp` JSON Tool-Call N-Gram/Suffix Replay, QKV Rotation Audit & Live `#36375` Spaced Prompt Checkpoints",
      "consumer": "handoffs/active/speculative-decoding.md",
      "application": "[non-inference] Zero-GPU offline coding-agent replay + rotation parity audit (`0.00 CU`): (a) replay MIT `llama.cpp #36404` (`intake-5240`, lazy `<=16 MiB` JSON-escaped shadow ngram-mod table) + `#33856` (`intake-5256`, mixed hash + per-slot foreign tag) + `#33352` (`intake-5257`, adaptive positional suffix drafting) + `#33299` (`intake-5277`, shadow-index A vs text-space B) over real project coding-agent tool-call traces (measuring multi-slot RAM cap & composition with `MTP`/`DFlash2` extending `EIR@00e453474` GO); and (b) audit draft-vs-target Hadamard/RoPE rotation consistency (`#36345`/`#35929`, `intake-5239`/`5254`) across `q8_0`/`q4_0` KV for our `DFlash2`/`DSpark` drafters",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P6-01"
      ],
      "basis": "Grounded against live origin/main (epyc-root@2d4f12322, epyc-orchestrator@2ec8d1b8b, epyc-inference-research@d891178a0, llama.cpp@v14.2.3) and mapped to handoffs/active/speculative-decoding.md."
    },
    {
      "scan_id": "SC-10",
      "source_ref": "intake-5241,5258,5259",
      "implementation_ref": "epyc-inference-research@d891178a0 (EIR@00e453474 adaptive width GO) & llama.cpp@v14.2.3",
      "mechanism": "`llama.cpp` JSON Tool-Call N-Gram/Suffix Replay, QKV Rotation Audit & Live `#36375` Spaced Prompt Checkpoints",
      "consumer": "handoffs/active/kv-cache-program.md",
      "application": "[inference] Backport live successor MIT `llama.cpp #36375` (`intake-5258`, superseding closed `#36415` `intake-5241`: forward-walk context-checkpoint thinning measuring spacing from the previous retained checkpoint while exempting oldest/current-task/recent) onto experimental `v14.2.3`, and execute the `#36351` (`intake-5259`) deterministic main-chat -> long-side-branch -> main-chat-return reproducer specifically on hybrid Qwen GDN models (`Qwen4-35B-A3B`) verifying prefix reuse and recurrent-state integrity alongside `HSF-5`",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P6-02"
      ],
      "basis": "Grounded against live origin/main (epyc-root@2d4f12322, epyc-orchestrator@2ec8d1b8b, epyc-inference-research@d891178a0, llama.cpp@v14.2.3) and mapped to handoffs/active/kv-cache-program.md."
    },
    {
      "scan_id": "SC-11",
      "source_ref": "intake-5221..5225,5249,5272",
      "implementation_ref": "epyc-orchestrator@2ec8d1b8b src/cua/android_cua_duplex.py & EO@534388339 Harness Conjugacy recovery envelope",
      "mechanism": "Interax Voice/Work Decoupling, Idempotent A2A 1.0 Adapter, Local Speech Swap & Harness Conjugacy Recovery (HIGH PRIORITY UFH/`INF-79`)",
      "consumer": "handoffs/active/harness-program.md",
      "application": "[non-inference] Implement MIT `Interax` (`intake-5221`..`5225`/`5249`/`5272`) decoupled Voice/Work duplex architecture inside `epyc-orchestrator` (`src/cua/android_cua_duplex.py` + UFH work facade): (a) isolate interruptible voice turns from a session-scoped `BackendInterface` with detached snapshots, local revision counter, artifact-hash diff emission, and SQLite durable receipts keyed by inbound `messageId` (exact idempotency, mid-flight redirect & cancel with zero-late-write fencing); (b) close Interax's stated stream-drop/server-restart recovery gap by integrating our freshly closed `HARNESS-CONJUGACY-BOUNDARY-AND-RECOVERY-1` (`EO@534388339`) portable `(snapshot+datum)` checkpoint envelope; and (c) build an offline interruption fault-injection stress suite (`>=1,000` trials certifying voice-stop, single-completion, redirect, cancel zero-late-write, session-close, and reconnect recovery)",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P7-01"
      ],
      "basis": "Grounded against live origin/main (epyc-root@2d4f12322, epyc-orchestrator@2ec8d1b8b, epyc-inference-research@d891178a0, llama.cpp@v14.2.3) and mapped to handoffs/active/harness-program.md."
    },
    {
      "scan_id": "SC-12",
      "source_ref": "intake-5225..5228,5272,5273",
      "implementation_ref": "epyc-orchestrator@2ec8d1b8b src/cua/android_cua_duplex.py & EO@534388339 Harness Conjugacy recovery envelope",
      "mechanism": "Interax Voice/Work Decoupling, Idempotent A2A 1.0 Adapter, Local Speech Swap & Harness Conjugacy Recovery (HIGH PRIORITY UFH/`INF-79`)",
      "consumer": "handoffs/active/speech-and-multimodal.md",
      "application": "[non-inference] Implement MIT `Interax` (`intake-5225`..`5228`/`5272`) A2A 1.0 work-session adapter & local-model swap contract in `epyc-orchestrator`: (a) wire `Context->Session->Task` A2A routing + SSE full-snapshot reconnect validated against Apache-2.0 `a2aproject/a2a-inspector` (`intake-5273`) conformance fixtures; (b) connect OpenAI-compatible `llama-server` + local `whisper.cpp`/TinyASR + `qwentts.cpp`/Kokoro adapters + `--check-asr` preflight + SmartTurn/VoxTurn `/v1/turn` schema shadow hook (declining NVIDIA `SGLang-Omni`/`VoxTurn` weights in `D2`); and (c) enforce explicit per-store retention caps disabling 31-day auto-recording by default",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P7-02"
      ],
      "basis": "Grounded against live origin/main (epyc-root@2d4f12322, epyc-orchestrator@2ec8d1b8b, epyc-inference-research@d891178a0, llama.cpp@v14.2.3) and mapped to handoffs/active/speech-and-multimodal.md."
    },
    {
      "scan_id": "SC-13",
      "source_ref": "intake-5229..5234,5250,5274,5275",
      "implementation_ref": "epyc-orchestrator@2ec8d1b8b src/swarm_bench/{bus,policy,ledger}.py",
      "mechanism": "`neural-swarms` Declarative Policies, Sleep-Until-Mail, External MCP Referee & Blinded Review (`src/swarm_bench/` Upgrade -> Unblocks Colab `P15`)",
      "consumer": "handoffs/active/harness-program.md",
      "application": "[non-inference] Upgrade freshly closed `epyc-orchestrator/src/swarm_bench/` (`EO@d135e9179`; prereq unblocking Colab `P15`) with MIT `neural-swarms` (`intake-5229`..`5234`/`5250`/`5274`/`5275`): (a) single-YAML declarative spawn rights (sub-agents funded from parent budget, non-escalating permissions), `expect_reply=true` guaranteed terminal outcome (`reply`, `failure_notice`, or `no_answer_receipt`), sleep-until-mail turn release freeing `llama-server` slots, supervising-agent respawn hook, SQLite event timeline/replay/live-steering, and local-model ACP allowlist; and (b) external hidden-state MCP referee (`environments/mcp.py` + `tiny-adder`/`gpt2-adder` pattern) with harness-stamped caller identity, fail-closed OS sandbox probe (`NEURAL_SWARMS_SANDBOX=required` / bubblewrap), randomized-label author-blinded must-cite-rule-and-line reviewer, and per-message `sent_at`/`received_at` delivery forensics for AutoKernel Track B",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P8-01"
      ],
      "basis": "Grounded against live origin/main (epyc-root@2d4f12322, epyc-orchestrator@2ec8d1b8b, epyc-inference-research@d891178a0, llama.cpp@v14.2.3) and mapped to handoffs/active/harness-program.md."
    },
    {
      "scan_id": "SC-14",
      "source_ref": "intake-5235..5238,5276,5285",
      "implementation_ref": "epyc-orchestrator@2ec8d1b8b telemetry, AutoPilot refactoring docs, tool-output/plugin boundaries",
      "mechanism": "Hermes-in-Blood Instant-Server Overhead Benchmark, Proof-Per-Behaviour Parity Maps & Pre-Model Secret Redaction (ZERO Blood Rewrite)",
      "consumer": "handoffs/active/engineering-hygiene-backlog.md",
      "application": "[non-inference] Adopt the three transferable engineering practices from MIT `hermes-agent-blood` (`intake-5235`..`5238`/`5276`/`5285`) in `epyc-orchestrator` (**strictly ZERO Blood rewrite** per operator steering #15): (a) build an instant-local-mock-server latency benchmark isolating pure orchestrator startup, routing, tool dispatch, and serialization overhead independent of model inference speed; (b) add a proof-per-behaviour parity-map schema & lint rule (`docs/port`/`AGENTS.md` discipline: tick only with test or side-by-side proof + explicit `not ported yet` state) for AutoPilot refactoring; and (c) audit and harden pre-model, pre-log, and pre-database tool-output secret redaction + credential-free subprocess env + versioned stdio plugin hook schemas (`5276`/`5285`)",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P9-01"
      ],
      "basis": "Grounded against live origin/main (epyc-root@2d4f12322, epyc-orchestrator@2ec8d1b8b, epyc-inference-research@d891178a0, llama.cpp@v14.2.3) and mapped to handoffs/active/engineering-hygiene-backlog.md."
    },
    {
      "scan_id": "SC-15",
      "source_ref": "intake-5246,5247,5271",
      "implementation_ref": "epyc-orchestrator@2ec8d1b8b src/voice/tinyasr_adapter.py & scripts/benchmark/tinyasr_vs_whisper_offline_compare.py",
      "mechanism": "TinyASR WebSocket `/v1/audio/stream`, `EouCache` EOF Encoder Reuse & `TinyASR-RU-IT` Second Pin",
      "consumer": "handoffs/active/speech-and-multimodal.md",
      "application": "[non-inference] Extend freshly closed `src/voice/tinyasr_adapter.py` and `scripts/benchmark/tinyasr_vs_whisper_offline_compare.py` (`EO@264e624ca`) with Apache-2.0 `alesha-pro/tinyasr-server` (`intake-5246`/`5247`) and `TinyASR-RU-IT` (`intake-5271`): (a) add RFC 6455 WebSocket + NDJSON `/v1/audio/stream` streaming comparator client, configurable `--max-hotwords` (`0..10,000`), and `1 active + 2 queued -> 503` backpressure tests; (b) add `EouCache` rejected-EOU encoder-output reuse at EOF verifying latency drop & transcript parity; and (c) benchmark `alesha-pro/TinyASR-RU-IT` INT4 QAT as a pinned second TinyASR comparator arm paired with Interax voice turns (`P7`, zero live `:9000` disturbance)",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P10-01"
      ],
      "basis": "Grounded against live origin/main (epyc-root@2d4f12322, epyc-orchestrator@2ec8d1b8b, epyc-inference-research@d891178a0, llama.cpp@v14.2.3) and mapped to handoffs/active/speech-and-multimodal.md."
    },
    {
      "scan_id": "SC-16",
      "source_ref": "intake-5242,5265",
      "implementation_ref": "llama.cpp@v14.2.3 & epyc-orchestrator@2ec8d1b8b (EO@ce718d7a9 STITCH)",
      "mechanism": "LoFaR Training-Free Long-Context RoPE Arm vs YaRN & StopHarm Pure-CPU Certifier + SSE Stopping Hook",
      "consumer": "handoffs/active/kv-cache-program.md",
      "application": "[inference] Implement Apache-2.0 `LoFaR` (`intake-5242`/`5265`) training-free far-field RoPE band drop (retaining low-frequency bands at fixed distant position) + sink-pivoted far-attention calibration (`b(m)`, `lambda(m)`) as a default-off experimental arm in `llama.cpp v14.2.3` HIP flash attention (`gfx90a`) and Zen 5 AVX-512 attention, comparing head-to-head against `YaRN` on local Qwen long-context retrieval (`INF-59` / `YARN-NATIVE-WINDOW-GATE`)",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P11-01"
      ],
      "basis": "Grounded against live origin/main (epyc-root@2d4f12322, epyc-orchestrator@2ec8d1b8b, epyc-inference-research@d891178a0, llama.cpp@v14.2.3) and mapped to handoffs/active/kv-cache-program.md."
    },
    {
      "scan_id": "SC-17",
      "source_ref": "intake-5244",
      "implementation_ref": "llama.cpp@v14.2.3 & epyc-orchestrator@2ec8d1b8b (EO@ce718d7a9 STITCH)",
      "mechanism": "LoFaR Training-Free Long-Context RoPE Arm vs YaRN & StopHarm Pure-CPU Certifier + SSE Stopping Hook",
      "consumer": "handoffs/active/routing-program.md",
      "application": "[non-inference] Implement the pure-CPU certification & streaming-hook layer for `StopHarm` (`intake-5244`) in `epyc-orchestrator` complementing freshly closed `RTG-STITCH-REALTRACE-DETECTOR-CPU-1` (`EO@ce718d7a9`, prereq/companion for Colab `P12`): (a) independent cumulative-envelope exact-binomial request-level certifier bounding lost-correct stopping risk; (b) default-off causal token-stream early-stop hook over `llama-server` SSE thinking streams; and (c) causal-input audit on landed `STITCH` ensuring zero completed-trajectory leakage",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P11-02"
      ],
      "basis": "Grounded against live origin/main (epyc-root@2d4f12322, epyc-orchestrator@2ec8d1b8b, epyc-inference-research@d891178a0, llama.cpp@v14.2.3) and mapped to handoffs/active/routing-program.md."
    },
    {
      "scan_id": "SC-18",
      "source_ref": "intake-5244",
      "implementation_ref": "epyc-inference-research@d891178a0 scripts/colab_prep/ & Colab S4 (`1,965.01 CU` idle)",
      "mechanism": "Unblocked Colab S4 Immediate Pilots: StopHarm Early-Stopping Predictor & OARS-KV Static Channel Calibration (`5–8 G4-h` / `~62–99 CU`)",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "[inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`4–6 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + mandatory 20/10 smoke, ZERO Gemma): train a lightweight `StopHarm` (`intake-5244`) early-stopping predictor over frozen `Qwen3-4B-Thinking-2507` (paired stop-harm labels, request-balanced BCE + trajectory loss), certifying risk-controlled thresholds via `P11` and exporting SHA-256-verified predictor weights + threshold manifest for post-soak MI210/EPYC validation",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P12-01"
      ],
      "basis": "Grounded against live origin/main (epyc-root@2d4f12322, epyc-orchestrator@2ec8d1b8b, epyc-inference-research@d891178a0, llama.cpp@v14.2.3) and mapped to handoffs/active/colab-training-program.md."
    },
    {
      "scan_id": "SC-19",
      "source_ref": "intake-5243",
      "implementation_ref": "epyc-inference-research@d891178a0 scripts/colab_prep/ & Colab S4 (`1,965.01 CU` idle)",
      "mechanism": "Unblocked Colab S4 Immediate Pilots: StopHarm Early-Stopping Predictor & OARS-KV Static Channel Calibration (`5–8 G4-h` / `~62–99 CU`)",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "[inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`1–2 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, calibration pass only, ZERO Gemma): run `OARS-KV` (`intake-5243`) offline static calibration on frozen `Qwen4-35B-A3B` computing output-aware within-layer key-channel ranks (ERS) and query-aware per-layer 4-bit-among-2-bit channel budgets (comparing pre-RoPE vs post-RoPE key selection), exporting SHA-256-verified per-layer KV channel masks + packed 4-bit/2-bit format spec for post-soak MI210/EPYC validation (gating `M2` HIP/AVX-512 kernel)",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P12-02"
      ],
      "basis": "Grounded against live origin/main (epyc-root@2d4f12322, epyc-orchestrator@2ec8d1b8b, epyc-inference-research@d891178a0, llama.cpp@v14.2.3) and mapped to handoffs/active/colab-training-program.md."
    },
    {
      "scan_id": "SC-20",
      "source_ref": "intake-5203,5205..5207",
      "implementation_ref": "epyc-inference-research@d891178a0 & P1 QUANT-FROST-MF-ORACLE-AND-CALIB-STREAM-1",
      "mechanism": "Unblocked Colab S4 Pilot: FROST Codebook Calibration for `Qwen4-35B-A3B` (`2–4 G4-h` / `~25–50 CU`, Sequenced Behind `P1` Streamed Calibrator)",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "[inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`2–4 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, **sequenced behind `P1` `QUANT-FROST-MF-ORACLE-AND-CALIB-STREAM-1`** cutting host RAM `<=16 GiB`, ZERO Gemma): calibrate MIT `FROST` (`intake-5203`/`5205`–`5207`) per-model codebooks for frozen `Qwen4-35B-A3B` starting on a bounded layer slice then checkpointing per-layer statistics across the model, exporting SHA-256-verified FROST codebook metadata, calibration stats, and a FROST GGUF artifact for post-soak MI210/EPYC validation",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P13-01"
      ],
      "basis": "Grounded against live origin/main (epyc-root@2d4f12322, epyc-orchestrator@2ec8d1b8b, epyc-inference-research@d891178a0, llama.cpp@v14.2.3) and mapped to handoffs/active/colab-training-program.md."
    },
    {
      "scan_id": "SC-21",
      "source_ref": "intake-5245",
      "implementation_ref": "epyc-inference-research@d891178a0 (EIR@447762f3b SDPO winner, EIR@d94888f1e P12 guard)",
      "mechanism": "Unblocked Colab S4 Pilot: Premise-Lift Sign-Symmetric RLVR + `SDPO (lam=1)` Ablation (`4–8 G4-h` / `~50–99 CU`)",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "[inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`4–8 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, ZERO Gemma; SDPO stability already verified in `EIR@447762f3b` + `EIR@eae78127e`): run a reduced single-GPU `Qwen3-4B-Thinking-2507` uniform `r=16` LoRA ablation pitting `SDPO (lam=1)` + `Premise-Lift` (`intake-5245`) sign-symmetric frozen-reference edited-prompt credit (with random-reward null & semantic/non-semantic controls and `P12` `EIR@d94888f1e` decontamination + retention guards) head-to-head against incumbent `SDPO (lam=1)`, exporting SHA-256-verified GGUF LoRAs for post-soak MI210/EPYC validation",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P14-01"
      ],
      "basis": "Grounded against live origin/main (epyc-root@2d4f12322, epyc-orchestrator@2ec8d1b8b, epyc-inference-research@d891178a0, llama.cpp@v14.2.3) and mapped to handoffs/active/colab-training-program.md."
    },
    {
      "scan_id": "SC-22",
      "source_ref": "intake-5229,5231,5232,5274,5275",
      "implementation_ref": "epyc-orchestrator@2ec8d1b8b src/swarm_bench/ & P8 SWARM-DECLARATIVE-SLEEP-AND-REFEREE-1",
      "mechanism": "Unblocked Colab S4 Pilot: Swarm-Native Worker Trace-Sharing LoRA via `P8` MCP Referee (`4–6 G4-h` / `~50–74 CU`, Sequenced Behind `P8`)",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "[inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`4–6 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, **sequenced behind `P8` `SWARM-DECLARATIVE-SLEEP-AND-REFEREE-1`** now that `SWARM-LETTA-COLABFOLD-NANOCLIMB-BENCH-1` CLOSED `EO@d135e9179`, ZERO Gemma): train a small open-weight Qwen uniform `r=16` LoRA worker (`SDPO lam=1` + `P12` guard) to share profiling traces and failed-hypothesis summaries scored by our `P8` external hidden-state MCP referee, exporting a SHA-256-verified GGUF LoRA for local validation",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P15-01"
      ],
      "basis": "Grounded against live origin/main (epyc-root@2d4f12322, epyc-orchestrator@2ec8d1b8b, epyc-inference-research@d891178a0, llama.cpp@v14.2.3) and mapped to handoffs/active/colab-training-program.md."
    },
    {
      "scan_id": "SC-23",
      "source_ref": "intake-5202,5209,5246,5247,5259,5277,5280,5282",
      "implementation_ref": "epyc-root@2d4f12322 .claude/skills/research-intake/scripts/{fetch_sources,audit_stage2_quality}.py",
      "mechanism": "`research-intake` Skill Hardening: Fix GitHub `/releases/tag/`, `/commit/`, `/issues/`, `/tree/` README Fallbacks & Update Codex Allowlist",
      "consumer": "handoffs/active/engineering-hygiene-backlog.md",
      "application": "[non-inference] Harden `.claude/skills/research-intake/scripts/` after Dec-31/Jan-01 intake audits (`0.00 CU`): (a) patch `fetch_sources.py` so GitHub `/releases/tag/`, `/commit/`, `/issues/`, and `/tree/` URLs fetch exact release bodies, commit diffs, full issue threads, and directory manifests via `gh api` (writing mode `0600` raw anchors + canonical `html_sidecar` schemas instead of falling back to repo READMEs); and (b) update `ALLOWED_MODELS` in `audit_stage2_quality.py` to accept active Codex roster slugs (`gpt-6.2-sol`, `gpt-6.3-astra`) alongside `gpt-6.1-sol` and `opus`",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P16-01"
      ],
      "basis": "Grounded against live origin/main (epyc-root@2d4f12322, epyc-orchestrator@2ec8d1b8b, epyc-inference-research@d891178a0, llama.cpp@v14.2.3) and mapped to handoffs/active/engineering-hygiene-backlog.md."
    },
    {
      "scan_id": "SC-24",
      "source_ref": "items 24,30..33",
      "implementation_ref": "handoffs/active/colab-training-program.md@2d4f12322",
      "mechanism": "Track already-open COLAB-SDPO-LORA-STACK-PILOT-1, conditional Items 30-32, and standing holds/blocks (Item 33) at 0.00 C",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "M1",
      "disposition": "context-only",
      "ledger_ids": [
        "L-M1-01"
      ],
      "basis": "Zero duplicate GPU box for open COLAB-SDPO-LORA-STACK-PILOT-1; conditional pilots & standing holds preserved at 0.00 CU."
    },
    {
      "scan_id": "SC-25",
      "source_ref": "intake-5202,5222,5242,5243,5268",
      "implementation_ref": "handoffs/active/quantization-and-low-bit.md@2d4f12322",
      "mechanism": "Gate full HIP/AVX-512 OARS-KV, MXFP4-BP211/EQ1-8, and LoFaR narrow far-key store kernels on P5/P11/P12 GO + monitor Tund",
      "consumer": "handoffs/active/quantization-and-low-bit.md",
      "application": "M2",
      "disposition": "context-only",
      "ledger_ids": [
        "L-M2-01"
      ],
      "basis": "Prevents speculative HIP/AVX-512 kernel investment prior to offline/Colab feasibility GO."
    },
    {
      "scan_id": "SC-26",
      "source_ref": "intake-5254,5255,5257,5283",
      "implementation_ref": "handoffs/active/speculative-decoding.md@2d4f12322",
      "mechanism": "Monitor C++ multi-slot DFly2/suffix runtime, AMD fattn-vec F16 follow-on, and TheTom#364 slab destructor rules.",
      "consumer": "handoffs/active/speculative-decoding.md",
      "application": "M3",
      "disposition": "context-only",
      "ledger_ids": [
        "L-M3-01"
      ],
      "basis": "Evidence-gated behind P3 tile-FA audit and P6 offline coding-trace replay."
    },
    {
      "scan_id": "SC-27",
      "source_ref": "intake-5230,5273",
      "implementation_ref": "handoffs/active/harness-program.md@2d4f12322",
      "mechanism": "Monitor detached per-agent worktree arena orchestration and Gemini-backed A2A Agent Card host selection.",
      "consumer": "handoffs/active/harness-program.md",
      "application": "M4",
      "disposition": "context-only",
      "ledger_ids": [
        "L-M4-01"
      ],
      "basis": "Deferred at 0.00 CU until P7/P8 live operator trials establish need."
    },
    {
      "scan_id": "SC-28",
      "source_ref": "intake-5184,4966,3794,3075,2718,1979,5080",
      "implementation_ref": "research/intake_index/part-*.yaml@2d4f12322",
      "mechanism": "Log 2 exact input KB duplicates (srose69/optiq=5184, anomalyco/blood=4966) and 5 Wave-0/1 KB expansion hits without dupl",
      "consumer": "handoffs/active/stack-lifecycle-program.md",
      "application": "K1",
      "disposition": "context-only",
      "ledger_ids": [
        "L-K1-01"
      ],
      "basis": "Preserves 1:1 URL-to-ID KB uniqueness invariant across 5,277 total entries."
    },
    {
      "scan_id": "SC-29",
      "source_ref": "intake-5202..5285",
      "implementation_ref": "research/deep-dives/intake-20270101-jan01/",
      "mechanism": "Archive full 3-wave saturation custody, 10 gh-api re-anchors, 3 quarantined inline texts, and quality/SC76 SHA-256 recei",
      "consumer": "handoffs/active/stack-lifecycle-program.md",
      "application": "K2",
      "disposition": "context-only",
      "ledger_ids": [
        "L-K2-01"
      ],
      "basis": "Full end-to-end provenance record in research/deep-dives/intake-20270101-jan01/."
    },
    {
      "scan_id": "SC-30",
      "source_ref": "intake-5210,5211,5184,5208",
      "implementation_ref": "epyc-root@2d4f12322 & epyc-orchestrator@2ec8d1b8b",
      "mechanism": "Decline all Claude exposure / verbatim code copy from MITNC-1.0 llm.asm & optiq and decline redistribution of AGPL-3.0 s",
      "consumer": "handoffs/active/stack-lifecycle-program.md",
      "application": "decline:D1-license-firewall",
      "disposition": "declined",
      "ledger_ids": [
        "L-D1-01"
      ],
      "basis": "Hard MITNC-1.0 Codex-only firewall verified across Stage 2 & SC76; clean-room MIT FROST & Codex-only P2 enforce isolation."
    },
    {
      "scan_id": "SC-31",
      "source_ref": "intake-5202,5219,5221,5228,5242,5268,5278,5283",
      "implementation_ref": "epyc-root@2d4f12322 & epyc-orchestrator@2ec8d1b8b",
      "mechanism": "Decline foreign-ISA/proprietary runtimes (Windows CUDA zips, SGLang-Omni CUDA 13, Hopper PDL/WGMMA/NVFP4/MXFP8, patched ",
      "consumer": "handoffs/active/stack-lifecycle-program.md",
      "application": "decline:D2-foreign-isa-runtime",
      "disposition": "declined",
      "ledger_ids": [
        "L-D2-01"
      ],
      "basis": "Target hardware is Linux MI210 gfx90a (CDNA2) + EPYC 9655 Zen 5; every portable algorithm extracted into P1-P11."
    },
    {
      "scan_id": "SC-32",
      "source_ref": "intake-5225,5235..5238",
      "implementation_ref": "epyc-root@2d4f12322 & epyc-orchestrator@2ec8d1b8b",
      "mechanism": "Decline rewriting epyc-orchestrator in Blood, re-ingesting Letta study, repeating dropped Dec-30/31 pilots, and 31-day d",
      "consumer": "handoffs/active/stack-lifecycle-program.md",
      "application": "decline:D3-scope-and-privacy",
      "disposition": "declined",
      "ledger_ids": [
        "L-D3-01"
      ],
      "basis": "Follows operator steering #15 (zero Blood rewrite), settled Dec-30/31 DROP receipts, and opt-in privacy hygiene."
    },
    {
      "scan_id": "SC-33",
      "source_ref": "intake-5281",
      "implementation_ref": "epyc-root@2d4f12322 & epyc-orchestrator@2ec8d1b8b",
      "mechanism": "Decline Intel hybrid P-core/E-core barrier starvation motivation from llama.cpp #25048 (while keeping atomic work-steali",
      "consumer": "handoffs/active/stack-lifecycle-program.md",
      "application": "decline:D4-non-transferable-cpu-assumption",
      "disposition": "declined",
      "ledger_ids": [
        "L-D4-01"
      ],
      "basis": "EPYC 9655 has homogeneous Zen 5 cores; atomic work-stealing itself is benchmarked cleanly in P3."
    }
  ],
  "actionable_additions": [
    {
      "ledger_id": "L-P1-01",
      "source": "intake-5202..5209,5248,5267..5270,5283",
      "action": "[inference] Port clean-room MIT `Tundra v0.3.0/v0.3.1` (`intake-5202`..`5209`/`5267`..`5269`) and `TheTom/llama-cpp-turboquant #364` (`intake-5283`) onto experimental `llama.cpp v14.2.3`: (a) implement `FROST3`/`FROST4` (`160`/`161`, 16x8 non-linear int8 codebook + FP16 scale sign-bit bank selector) decoded into 64 KiB LDS feeding K32 INT8 MFMA (`<=64` VGPRs, zero spills, 16/32-row prompt tiles, grouped 4-way verify lookup) on MI210 `gfx90a` and Zen 5 AVX-512 VNNI on EPYC; (b) add calibrated per-layer expert cache + collision-free device-side address table reading overflow experts from `hipHostRegister` mapped pinned host memory on the nearest NPS4 node (certifying partial-residency `DFlash2` parity); and (c) validate disjoint CPU core pinning (`SERVING.md`) + continuous per-request `lora_scales` including routed experts against `Q4_K_M`/`IQ4_XS` using landed MIT companion tail metrics (`EIR@27373f971`)",
      "terminal_mapping": "P1 / KRN-FROST-GFX90A-ZEN5-PORT-AND-OVERFLOW-1"
    },
    {
      "ledger_id": "L-P1-02",
      "source": "intake-5205,5206,5208,5270",
      "action": "[non-inference] Zero-GPU CPU prep (`0.00 CU`; prereq unblocking Colab `P13`): (a) refactor MIT `tundra_frost_calibrate.py` (`intake-5206`, SwiGLU alpha migration `5205`, `prob^2` + logit-margin weighting) so the stated 165 GiB host n-gram table streams from disk with per-layer checkpointing in `<=16 GiB` host RAM suitable for single-GPU Colab; and (b) build an independent pure-Python integer oracle from `FROST` (`5205`) and `srose69/mf` (`intake-5208`/`5270`, `AGPL-3.0`/`CC-BY-4.0`, personal non-commercial lab evaluation only per `RULING-20261230-001`, zero redistribution) verifying exact integer accumulation, scale sign-bit bank selection, and 4.04/4.27 bpw fidelity",
      "terminal_mapping": "P1 / QUANT-FROST-MF-ORACLE-AND-CALIB-STREAM-1"
    },
    {
      "ledger_id": "L-P2-01",
      "source": "intake-5210,5211",
      "action": "[inference] **STRICT CODEX-ONLY CLEAN-ROOM FIREWALL (`MITNC-1.0` — ZERO Claude exposure, ZERO verbatim code/ASM copy from `llm.asm` `intake-5210`/`5211`!):** Re-implement the extracted principles from scratch for MI210 `gfx90a` (CDNA2 FP16 MFMA replacing RDNA3 WMMA, wave64, 64 KiB LDS) and Zen 5 EPYC AVX-512 on experimental `v14.2.3`: (a) Q8_0 SoA 64x64 8-wave pipelined dense FP16 MFMA with deterministic Split-K; (b) 16-token grouped `IQ4_XS` gate/up fused SwiGLU + `Q4_K` down MoE offload tuning the GPU-vs-CPU expert hit threshold (`>=4` hits) with two async dispatches per layer; and (c) mandatory `+/-65504` FP32->FP16 outlier-activation saturation clamp tests on Qwen4-35B-A3B",
      "terminal_mapping": "P2 / KRN-AMD-MOE-OFFLOAD-AND-FP16-CLAMP-1"
    },
    {
      "ledger_id": "L-P3-01",
      "source": "intake-5213,5255,5260..5262,5280,5282",
      "action": "[inference] Safety-critical upstream MIT `llama.cpp` audit & backport onto experimental `v14.2.3` `gfx90a`: (a) widen expert/channel/row offsets to `int64_t` across `mmq.cu`, `mmvq.cu`, `mmf.cuh`, and `mmvf.cu` (`#36431`/`#32965`/`#33044`, `intake-5213`/`5260`/`5261`, adding the `>=2^31`-block large-expert-bank regression test from `#27861`/`5262`); (b) audit & fix `src1_q8_1` tail padding and `<8`-row `ids_dst` OOB reads in MMQ `mul_mat_id` (`#27792`, `intake-5282`); and (c) backport `fattn-tile` `half2` VKQ overflow fix + dynamic `log(2)` KQ-max raise (`#36325`/`#35562`, `intake-5255`/`5280`) preventing silent long-context attention shrinkage on `gfx90a`",
      "terminal_mapping": "P3 / KRN-HIP-INT64-OOB-AND-FA-F16-SAFETY-1"
    },
    {
      "ledger_id": "L-P3-02",
      "source": "intake-5212",
      "action": "[inference] Port MIT `llama.cpp #36394` (`intake-5212`) single-block-per-row fused 3-pass `11+11+10`-bit radix `TOP_K` kernel (aligned `float4` loads, 8 KiB LDS histograms, parallel wave64 suffix scan, early exit, deterministic lowest-column tie-breaking, eliminating up to `~64 MiB` temp workspace) onto experimental `v14.2.3` MI210 `gfx90a`",
      "terminal_mapping": "P3 / KRN-HIP-FUSED-RADIX-TOPK-WAVE64-1"
    },
    {
      "ledger_id": "L-P3-03",
      "source": "intake-5214,5215,5263,5281",
      "action": "[inference] Benchmark two MIT `llama.cpp` CPU optimizations on `Cool-48T Nodes 2+3` (`HIP_VISIBLE_DEVICES=-1`, experimental `v14.2.3`): (a) backport `#36437` (`intake-5214`) compact CSR-style `MUL_MAT_ID` counting-sort row map (`14.581->6.612 MiB` workspace, aligned with `KRN-HIP-MOE-COUNTING-SORT-1`) + `#25048`/`#34600` (`intake-5281`/`5263`) atomic work-stealing chunk scheduling; and (b) generalize `#36471` (`intake-5215`) 4-row `Q8_0` activation magnitude/scale reuse (original non-repacked layout, `-128` & tail fallback) to multithreaded Zen 5 `AVX-512 VNNI` decode and MTP verification",
      "terminal_mapping": "P3 / CPU-MMID-COMPACT-WORKSTEAL-AND-VNNI4-1"
    },
    {
      "ledger_id": "L-P4-01",
      "source": "intake-5217..5219,5251..5253,5278,5279",
      "action": "[inference] Extend AutoKernel (`INF-06`/`INF-82`) on MI210 `gfx90a`: (a) add launch grid-order (column-fastest vs flat row-major grid-stride `#8924`/`#6417`, `intake-5217`/`5251`) + power-of-two pitch-alias widths (`N=8192`) + 16B vector alignment to fused-kernel tuning; (b) add 64 KiB LDS-budget-guarded async KV prefetch stage sweeps preserving exact tile/split/V-layout/reduction order (`#61058`, `intake-5218`); and (c) add `DFlash2`/MTP verification batch sizes & skewed-routing replays, mean-rows/expert M-tile selection, inactive-route skipping (`M==0` early return), and shape-only graph-stable dispatch switches (`#54307`/`#55606`/`#54394`/`#55587`/`#55607`, `intake-5219`/`5252`/`5253`/`5278`/`5279`)",
      "terminal_mapping": "P4 / AKX-GRIDORDER-GQA-STAGE-AND-SKEWED-MOE-1"
    },
    {
      "ledger_id": "L-P5-01",
      "source": "intake-5216,5220,5264,5266,5284",
      "action": "[non-inference] Zero-GPU offline CPU oracle, PCIe Gen4 roofline, and `INF-80` comparator screen gating any C++/HIP kernel work (`M2`): (a) implement `MXFP4-BP211` (`intake-5220`/`5266`) 3-plane (`hi2`/`mid1`/`fine1`, 64 KiB page / 128 B cache-line aligned) + MIT `derpk31duo` (`intake-5284`) residency-aware plane recovery CPU oracle, scoring KLD/TV/CVaR-1%/confident-flips (`EIR@27373f971`) across 2/3/4-bit modes and modeling PCIe Gen4 cold-expert streaming crossover vs C=1 launch overhead and warp-level max-precision mixed-batch safety; and (b) compare `Magnitude EQ1-EQ8` (`#36448`, `intake-5216`/`5264`, 14-bit sliding window + 4 KiB 1024-entry LDS codebook + Hadamard rotation) trellis KLD/decode frontier against our `INF-80` `EXL3` and `FROST` (`P1`)",
      "terminal_mapping": "P5 / QUANT-BP211-DERPK-AND-EQ-OFFLINE-SCREEN-1"
    },
    {
      "ledger_id": "L-P6-01",
      "source": "intake-5239,5240,5254,5256,5257,5277",
      "action": "[non-inference] Zero-GPU offline coding-agent replay + rotation parity audit (`0.00 CU`): (a) replay MIT `llama.cpp #36404` (`intake-5240`, lazy `<=16 MiB` JSON-escaped shadow ngram-mod table) + `#33856` (`intake-5256`, mixed hash + per-slot foreign tag) + `#33352` (`intake-5257`, adaptive positional suffix drafting) + `#33299` (`intake-5277`, shadow-index A vs text-space B) over real project coding-agent tool-call traces (measuring multi-slot RAM cap & composition with `MTP`/`DFlash2` extending `EIR@00e453474` GO); and (b) audit draft-vs-target Hadamard/RoPE rotation consistency (`#36345`/`#35929`, `intake-5239`/`5254`) across `q8_0`/`q4_0` KV for our `DFlash2`/`DSpark` drafters",
      "terminal_mapping": "P6 / SPEC-JSON-NGRAM-SUFFIX-AND-QKV-ROT-1"
    },
    {
      "ledger_id": "L-P6-02",
      "source": "intake-5241,5258,5259",
      "action": "[inference] Backport live successor MIT `llama.cpp #36375` (`intake-5258`, superseding closed `#36415` `intake-5241`: forward-walk context-checkpoint thinning measuring spacing from the previous retained checkpoint while exempting oldest/current-task/recent) onto experimental `v14.2.3`, and execute the `#36351` (`intake-5259`) deterministic main-chat -> long-side-branch -> main-chat-return reproducer specifically on hybrid Qwen GDN models (`Qwen4-35B-A3B`) verifying prefix reuse and recurrent-state integrity alongside `HSF-5`",
      "terminal_mapping": "P6 / KV-SPACED-CHECKPOINTS-HYBRID-PRUNE-1"
    },
    {
      "ledger_id": "L-P7-01",
      "source": "intake-5221..5225,5249,5272",
      "action": "[non-inference] Implement MIT `Interax` (`intake-5221`..`5225`/`5249`/`5272`) decoupled Voice/Work duplex architecture inside `epyc-orchestrator` (`src/cua/android_cua_duplex.py` + UFH work facade): (a) isolate interruptible voice turns from a session-scoped `BackendInterface` with detached snapshots, local revision counter, artifact-hash diff emission, and SQLite durable receipts keyed by inbound `messageId` (exact idempotency, mid-flight redirect & cancel with zero-late-write fencing); (b) close Interax's stated stream-drop/server-restart recovery gap by integrating our freshly closed `HARNESS-CONJUGACY-BOUNDARY-AND-RECOVERY-1` (`EO@534388339`) portable `(snapshot+datum)` checkpoint envelope; and (c) build an offline interruption fault-injection stress suite (`>=1,000` trials certifying voice-stop, single-completion, redirect, cancel zero-late-write, session-close, and reconnect recovery)",
      "terminal_mapping": "P7 / UFH-INTERAX-VOICEWORK-RECEIPT-AND-RECOVERY-1"
    },
    {
      "ledger_id": "L-P7-02",
      "source": "intake-5225..5228,5272,5273",
      "action": "[non-inference] Implement MIT `Interax` (`intake-5225`..`5228`/`5272`) A2A 1.0 work-session adapter & local-model swap contract in `epyc-orchestrator`: (a) wire `Context->Session->Task` A2A routing + SSE full-snapshot reconnect validated against Apache-2.0 `a2aproject/a2a-inspector` (`intake-5273`) conformance fixtures; (b) connect OpenAI-compatible `llama-server` + local `whisper.cpp`/TinyASR + `qwentts.cpp`/Kokoro adapters + `--check-asr` preflight + SmartTurn/VoxTurn `/v1/turn` schema shadow hook (declining NVIDIA `SGLang-Omni`/`VoxTurn` weights in `D2`); and (c) enforce explicit per-store retention caps disabling 31-day auto-recording by default",
      "terminal_mapping": "P7 / SPEECH-INTERAX-A2A-LOCAL-SWAP-AND-RETENTION-1"
    },
    {
      "ledger_id": "L-P8-01",
      "source": "intake-5229..5234,5250,5274,5275",
      "action": "[non-inference] Upgrade freshly closed `epyc-orchestrator/src/swarm_bench/` (`EO@d135e9179`; prereq unblocking Colab `P15`) with MIT `neural-swarms` (`intake-5229`..`5234`/`5250`/`5274`/`5275`): (a) single-YAML declarative spawn rights (sub-agents funded from parent budget, non-escalating permissions), `expect_reply=true` guaranteed terminal outcome (`reply`, `failure_notice`, or `no_answer_receipt`), sleep-until-mail turn release freeing `llama-server` slots, supervising-agent respawn hook, SQLite event timeline/replay/live-steering, and local-model ACP allowlist; and (b) external hidden-state MCP referee (`environments/mcp.py` + `tiny-adder`/`gpt2-adder` pattern) with harness-stamped caller identity, fail-closed OS sandbox probe (`NEURAL_SWARMS_SANDBOX=required` / bubblewrap), randomized-label author-blinded must-cite-rule-and-line reviewer, and per-message `sent_at`/`received_at` delivery forensics for AutoKernel Track B",
      "terminal_mapping": "P8 / SWARM-DECLARATIVE-SLEEP-AND-REFEREE-1"
    },
    {
      "ledger_id": "L-P9-01",
      "source": "intake-5235..5238,5276,5285",
      "action": "[non-inference] Adopt the three transferable engineering practices from MIT `hermes-agent-blood` (`intake-5235`..`5238`/`5276`/`5285`) in `epyc-orchestrator` (**strictly ZERO Blood rewrite** per operator steering #15): (a) build an instant-local-mock-server latency benchmark isolating pure orchestrator startup, routing, tool dispatch, and serialization overhead independent of model inference speed; (b) add a proof-per-behaviour parity-map schema & lint rule (`docs/port`/`AGENTS.md` discipline: tick only with test or side-by-side proof + explicit `not ported yet` state) for AutoPilot refactoring; and (c) audit and harden pre-model, pre-log, and pre-database tool-output secret redaction + credential-free subprocess env + versioned stdio plugin hook schemas (`5276`/`5285`)",
      "terminal_mapping": "P9 / ORCH-HERMES-OVERHEAD-PARITY-AND-REDACT-1"
    },
    {
      "ledger_id": "L-P10-01",
      "source": "intake-5246,5247,5271",
      "action": "[non-inference] Extend freshly closed `src/voice/tinyasr_adapter.py` and `scripts/benchmark/tinyasr_vs_whisper_offline_compare.py` (`EO@264e624ca`) with Apache-2.0 `alesha-pro/tinyasr-server` (`intake-5246`/`5247`) and `TinyASR-RU-IT` (`intake-5271`): (a) add RFC 6455 WebSocket + NDJSON `/v1/audio/stream` streaming comparator client, configurable `--max-hotwords` (`0..10,000`), and `1 active + 2 queued -> 503` backpressure tests; (b) add `EouCache` rejected-EOU encoder-output reuse at EOF verifying latency drop & transcript parity; and (c) benchmark `alesha-pro/TinyASR-RU-IT` INT4 QAT as a pinned second TinyASR comparator arm paired with Interax voice turns (`P7`, zero live `:9000` disturbance)",
      "terminal_mapping": "P10 / SPEECH-TINYASR-STREAMING-EOF-AND-RUIT-1"
    },
    {
      "ledger_id": "L-P11-01",
      "source": "intake-5242,5265",
      "action": "[inference] Implement Apache-2.0 `LoFaR` (`intake-5242`/`5265`) training-free far-field RoPE band drop (retaining low-frequency bands at fixed distant position) + sink-pivoted far-attention calibration (`b(m)`, `lambda(m)`) as a default-off experimental arm in `llama.cpp v14.2.3` HIP flash attention (`gfx90a`) and Zen 5 AVX-512 attention, comparing head-to-head against `YaRN` on local Qwen long-context retrieval (`INF-59` / `YARN-NATIVE-WINDOW-GATE`)",
      "terminal_mapping": "P11 / KV-LOFAR-ROPE-BANDDROP-VS-YARN-1"
    },
    {
      "ledger_id": "L-P11-02",
      "source": "intake-5244",
      "action": "[non-inference] Implement the pure-CPU certification & streaming-hook layer for `StopHarm` (`intake-5244`) in `epyc-orchestrator` complementing freshly closed `RTG-STITCH-REALTRACE-DETECTOR-CPU-1` (`EO@ce718d7a9`, prereq/companion for Colab `P12`): (a) independent cumulative-envelope exact-binomial request-level certifier bounding lost-correct stopping risk; (b) default-off causal token-stream early-stop hook over `llama-server` SSE thinking streams; and (c) causal-input audit on landed `STITCH` ensuring zero completed-trajectory leakage",
      "terminal_mapping": "P11 / RTG-STOPHARM-CERT-AND-STREAM-HOOK-1"
    },
    {
      "ledger_id": "L-P12-01",
      "source": "intake-5244",
      "action": "[inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`4–6 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + mandatory 20/10 smoke, ZERO Gemma): train a lightweight `StopHarm` (`intake-5244`) early-stopping predictor over frozen `Qwen3-4B-Thinking-2507` (paired stop-harm labels, request-balanced BCE + trajectory loss), certifying risk-controlled thresholds via `P11` and exporting SHA-256-verified predictor weights + threshold manifest for post-soak MI210/EPYC validation",
      "terminal_mapping": "P12 / COLAB-STOPHARM-PREDICTOR-QWEN-1"
    },
    {
      "ledger_id": "L-P12-02",
      "source": "intake-5243",
      "action": "[inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`1–2 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, calibration pass only, ZERO Gemma): run `OARS-KV` (`intake-5243`) offline static calibration on frozen `Qwen4-35B-A3B` computing output-aware within-layer key-channel ranks (ERS) and query-aware per-layer 4-bit-among-2-bit channel budgets (comparing pre-RoPE vs post-RoPE key selection), exporting SHA-256-verified per-layer KV channel masks + packed 4-bit/2-bit format spec for post-soak MI210/EPYC validation (gating `M2` HIP/AVX-512 kernel)",
      "terminal_mapping": "P12 / COLAB-OARSKV-STATIC-MASK-QWEN4-1"
    },
    {
      "ledger_id": "L-P13-01",
      "source": "intake-5203,5205..5207",
      "action": "[inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`2–4 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, **sequenced behind `P1` `QUANT-FROST-MF-ORACLE-AND-CALIB-STREAM-1`** cutting host RAM `<=16 GiB`, ZERO Gemma): calibrate MIT `FROST` (`intake-5203`/`5205`–`5207`) per-model codebooks for frozen `Qwen4-35B-A3B` starting on a bounded layer slice then checkpointing per-layer statistics across the model, exporting SHA-256-verified FROST codebook metadata, calibration stats, and a FROST GGUF artifact for post-soak MI210/EPYC validation",
      "terminal_mapping": "P13 / COLAB-FROST-CALIBRATE-QWEN4-PILOT-1"
    },
    {
      "ledger_id": "L-P14-01",
      "source": "intake-5245",
      "action": "[inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`4–8 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, ZERO Gemma; SDPO stability already verified in `EIR@447762f3b` + `EIR@eae78127e`): run a reduced single-GPU `Qwen3-4B-Thinking-2507` uniform `r=16` LoRA ablation pitting `SDPO (lam=1)` + `Premise-Lift` (`intake-5245`) sign-symmetric frozen-reference edited-prompt credit (with random-reward null & semantic/non-semantic controls and `P12` `EIR@d94888f1e` decontamination + retention guards) head-to-head against incumbent `SDPO (lam=1)`, exporting SHA-256-verified GGUF LoRAs for post-soak MI210/EPYC validation",
      "terminal_mapping": "P14 / COLAB-PREMISELIFT-SDPO-QWEN3-4B-1"
    },
    {
      "ledger_id": "L-P15-01",
      "source": "intake-5229,5231,5232,5274,5275",
      "action": "[inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`4–6 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, **sequenced behind `P8` `SWARM-DECLARATIVE-SLEEP-AND-REFEREE-1`** now that `SWARM-LETTA-COLABFOLD-NANOCLIMB-BENCH-1` CLOSED `EO@d135e9179`, ZERO Gemma): train a small open-weight Qwen uniform `r=16` LoRA worker (`SDPO lam=1` + `P12` guard) to share profiling traces and failed-hypothesis summaries scored by our `P8` external hidden-state MCP referee, exporting a SHA-256-verified GGUF LoRA for local validation",
      "terminal_mapping": "P15 / COLAB-SWARM-REFEREE-WORKER-LORA-1"
    },
    {
      "ledger_id": "L-P16-01",
      "source": "intake-5202,5209,5246,5247,5259,5277,5280,5282",
      "action": "[non-inference] Harden `.claude/skills/research-intake/scripts/` after Dec-31/Jan-01 intake audits (`0.00 CU`): (a) patch `fetch_sources.py` so GitHub `/releases/tag/`, `/commit/`, `/issues/`, and `/tree/` URLs fetch exact release bodies, commit diffs, full issue threads, and directory manifests via `gh api` (writing mode `0600` raw anchors + canonical `html_sidecar` schemas instead of falling back to repo READMEs); and (b) update `ALLOWED_MODELS` in `audit_stage2_quality.py` to accept active Codex roster slugs (`gpt-6.2-sol`, `gpt-6.3-astra`) alongside `gpt-6.1-sol` and `opus`",
      "terminal_mapping": "P16 / GOV-INTAKE-FETCH-GH-API-AND-CODEX-SLUGS-1"
    },
    {
      "ledger_id": "L-M1-01",
      "source": "items 24,30..33",
      "action": "Track already-open COLAB-SDPO-LORA-STACK-PILOT-1, conditional Items 30-32, and standing holds/blocks (Item 33) at 0.00 CU.",
      "terminal_mapping": "M1"
    },
    {
      "ledger_id": "L-M2-01",
      "source": "intake-5202,5222,5242,5243,5268",
      "action": "Gate full HIP/AVX-512 OARS-KV, MXFP4-BP211/EQ1-8, and LoFaR narrow far-key store kernels on P5/P11/P12 GO + monitor Tundra/Interax extras.",
      "terminal_mapping": "M2"
    },
    {
      "ledger_id": "L-M3-01",
      "source": "intake-5254,5255,5257,5283",
      "action": "Monitor C++ multi-slot DFly2/suffix runtime, AMD fattn-vec F16 follow-on, and TheTom#364 slab destructor rules.",
      "terminal_mapping": "M3"
    },
    {
      "ledger_id": "L-M4-01",
      "source": "intake-5230,5273",
      "action": "Monitor detached per-agent worktree arena orchestration and Gemini-backed A2A Agent Card host selection.",
      "terminal_mapping": "M4"
    },
    {
      "ledger_id": "L-K1-01",
      "source": "intake-5184,4966,3794,3075,2718,1979,5080",
      "action": "Log 2 exact input KB duplicates (srose69/optiq=5184, anomalyco/blood=4966) and 5 Wave-0/1 KB expansion hits without duplicate IDs.",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "L-K2-01",
      "source": "intake-5202..5285",
      "action": "Archive full 3-wave saturation custody, 10 gh-api re-anchors, 3 quarantined inline texts, and quality/SC76 SHA-256 receipts.",
      "terminal_mapping": "K2"
    },
    {
      "ledger_id": "L-D1-01",
      "source": "intake-5210,5211,5184,5208",
      "action": "Decline all Claude exposure / verbatim code copy from MITNC-1.0 llm.asm & optiq and decline redistribution of AGPL-3.0 srose69/mf.",
      "terminal_mapping": "decline:D1-license-firewall"
    },
    {
      "ledger_id": "L-D2-01",
      "source": "intake-5202,5219,5221,5228,5242,5268,5278,5283",
      "action": "Decline foreign-ISA/proprietary runtimes (Windows CUDA zips, SGLang-Omni CUDA 13, Hopper PDL/WGMMA/NVFP4/MXFP8, patched NVIDIA P2P modules, CUDA-only FA3/4, TQ3 kernel, commercial VoxTurn weights, wholesale Interax runtime).",
      "terminal_mapping": "decline:D2-foreign-isa-runtime"
    },
    {
      "ledger_id": "L-D3-01",
      "source": "intake-5225,5235..5238",
      "action": "Decline rewriting epyc-orchestrator in Blood, re-ingesting Letta study, repeating dropped Dec-30/31 pilots, and 31-day default recording retention.",
      "terminal_mapping": "decline:D3-scope-and-privacy"
    },
    {
      "ledger_id": "L-D4-01",
      "source": "intake-5281",
      "action": "Decline Intel hybrid P-core/E-core barrier starvation motivation from llama.cpp #25048 (while keeping atomic work-stealing benchmarked on NPS4 in P3).",
      "terminal_mapping": "decline:D4-non-transferable-cpu-assumption"
    }
  ],
  "steering_reconciliation": [
    {
      "seq": 1,
      "stage": 1,
      "verbatim": "Perform research-intake on 48 external URLs + 3 inline sources ([INLINE-1] superalesha FROST, [INLINE-2] superalesha Interax, [INLINE-3] neural_avb neural-swarms) with 33 operator steering items and directive: 'Automatically accept every recommended deep dive and literature expansion for up to four Stage 2 sweeps.'",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "Completed 3 Stage-2 sweeps to clean saturation (Waves 0+1+2): 84 deep-dived entries (intake-5202..5285 across 33 workers: 49 W0 + 27 W1 + 8 W2, incl. 10 GitHub release/commit/issue/tree gh-api re-anchors), 2 exact input KB duplicates + 5 expansion KB hits logged in K1 without duplicate IDs, strict MITNC-1.0 Codex-only firewall on llm.asm (5210/5211); audit_stage2_quality PASS exit 0 (0 errors, 0 waivers); SC76 833/833 exit 0 (0 not_entailed)."
    },
    {
      "seq": 2,
      "stage": 1,
      "verbatim": "1. Tundra v0.3.0 and FROST (Tundra v0.3.0 release, FROST.md, CHANGELOG.md, tundra_quantize_frost.py, tundra_frost_calibrate.py, Qwen4-35B-A3B-FROST-Uncensored-GGUF, srose69/mf, srose69/optiq, INLINE-1): HIGH priority; port codebook decode into LDS feeding K32 INT8 MFMA on MI210 gfx90a and Zen 5 AVX-512 VNNI, disjoint CPU cores, per-request routed-expert LoRA scales, and Colab calibration after cutting host RAM.",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "Logged srose69/optiq as exact KB re-encounter (intake-5184, K1/D1); expanded SERVING.md (5267) + mf-paper (5270); bound to P1 (KRN-FROST-GFX90A-ZEN5-PORT-AND-OVERFLOW-1 + zero-CU QUANT-FROST-MF-ORACLE-AND-CALIB-STREAM-1) and P13 (COLAB-FROST-CALIBRATE-QWEN4-PILOT-1, 2-4 G4-h)."
    },
    {
      "seq": 3,
      "stage": 1,
      "verbatim": "2. Tundra v0.3.1 (Tundra/releases/tag/v0.3.1): partial expert residency cache allocation by calibrated rank, GPU reads of overflow experts from mapped pinned host memory, 32-row prompt tiles, grouped 4-way codebook lookup during verify; use as parity reference for FROST + DFlash2.",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "Expanded v0.3.1 HARDWARE.md (5268), v0.3.1 FROST.md (5269), and Wave-2 TheTom/llama-cpp-turboquant #364 (5283, collision-free device-side expert paging from pinned host RAM); bound directly to KRN-FROST-GFX90A-ZEN5-PORT-AND-OVERFLOW-1 (P1)."
    },
    {
      "seq": 4,
      "stage": 1,
      "verbatim": "3. llm.asm AMD MoE offload (llm.asm #698 & #697): RDNA3 IQ4_XS fused SwiGLU + Q4_K down, 64x64 8-wave pipelined dense WMMA + deterministic Split-K, Q8_0 SoA, >=4 expert hits threshold, +/-65504 FP16 saturation clamp; rewrite as gfx90a FP16 MFMA & Zen 5 AVX-512.",
      "disposition": "planned",
      "plan_ref": "P2",
      "reason": "100% Codex-isolated under MITNC-1.0 firewall (zero Claude exposure, zero verbatim code/ASM copy — D1); clean-room CDNA2 FP16 MFMA + Zen 5 AVX-512 & +/-65504 clamp suite bound to KRN-AMD-MOE-OFFLOAD-AND-FP16-CLAMP-1 (P2)."
    },
    {
      "seq": 5,
      "stage": 1,
      "verbatim": "4. llama.cpp fused radix top-k (llama.cpp #36394): single-block-per-row 11+11+10-bit 3-pass fused radix top-k (8 KiB LDS, float4 loads, parallel suffix scan, deterministic lowest-column ties, saves ~64 MiB temps); port with wave64 + LDS histograms for MI210.",
      "disposition": "planned",
      "plan_ref": "P3",
      "reason": "Bound directly to KRN-HIP-FUSED-RADIX-TOPK-WAVE64-1 (P3) on MI210 gfx90a across sampling, DFlash2 candidate selection, and sparse-attention indexing."
    },
    {
      "seq": 6,
      "stage": 1,
      "verbatim": "5. llama.cpp 64-bit expert offsets (llama.cpp #36431): widening MMVQ/MMQ expert*stride offsets to int64 prevents >=2^31-block crash on large MoE caches; audit and apply int64 casts in HIP fork.",
      "disposition": "planned",
      "plan_ref": "P3",
      "reason": "Expanded companions #32965 MMVF (5260), #33044 MMF (5261), #27861 GPU expert cache (5262), and Wave-2 #27792 MMQ src1_q8_1 tail-pad OOB (5282); bound together with #36325/#35562 F16 tile-FA overflow into safety-critical KRN-HIP-INT64-OOB-AND-FA-F16-SAFETY-1 (P3)."
    },
    {
      "seq": 7,
      "stage": 1,
      "verbatim": "6. llama.cpp CPU MoE workspace (llama.cpp #36437): compact CSR-style MUL_MAT_ID counting-sort mapping table cutting workspace 14.581->6.612 MiB; align CPU routing with KRN-HIP-MOE-COUNTING-SORT-1.",
      "disposition": "planned",
      "plan_ref": "P3",
      "reason": "Expanded companions #34600 (5263) & #25048 atomic work-stealing (5281); bound to CPU-MMID-COMPACT-WORKSTEAL-AND-VNNI4-1 (P3) on Cool-48T Zen 5 EPYC (declining Intel P/E-core framing in D4)."
    },
    {
      "seq": 8,
      "stage": 1,
      "verbatim": "7. llama.cpp AVX-VNNI Q8_0 reuse (llama.cpp #36471): reuses Q8_0 activation magnitudes & scales across 4 contiguous weight rows in original layout; extend pattern to multithreaded Zen 5 AVX-512 VNNI path.",
      "disposition": "planned",
      "plan_ref": "P3",
      "reason": "Bound directly to CPU-MMID-COMPACT-WORKSTEAL-AND-VNNI4-1 (P3) generalizing 4-row activation reuse with -128/tail fallback to multithreaded Zen 5 AVX-512 VNNI."
    },
    {
      "seq": 9,
      "stage": 1,
      "verbatim": "8. llama.cpp Magnitude EQ formats (llama.cpp #36448): 256-weight trellis blocks, 14-bit sliding window (10-bit index into 1024-entry codebook + 4 sign bits), per-tensor/per-row scales, Hadamard rotation; compare against INF-80 EXL3.",
      "disposition": "planned",
      "plan_ref": "P5",
      "reason": "Expanded HF Muse-Glimmer-1.5-30B-Magnitude card (5264; magnitudedev/magnitude already KB intake-1979 in K1); bound to zero-CU offline comparator QUANT-BP211-DERPK-AND-EQ-OFFLINE-SCREEN-1 (P5), gating any HIP LDS codebook kernel in M2."
    },
    {
      "seq": 10,
      "stage": 1,
      "verbatim": "9. AITER grid-order tuning (ROCm/aiter #8924): column-fastest grid order on fused_indexed_gated_residual fixing power-of-two N=8192 collapse; add grid-order + power-of-two widths to AutoKernel tuning.",
      "disposition": "planned",
      "plan_ref": "P4",
      "reason": "Expanded Wave-1 ROCm/aiter #6417 (5251, native HIP flat grid-stride 1.3 ms vs Triton 5.8 ms at 16384x8192); bound to AKX-GRIDORDER-GQA-STAGE-AND-SKEWED-MOE-1 (P4)."
    },
    {
      "seq": 11,
      "stage": 1,
      "verbatim": "10. SGLang GQA decode pipelining (sglang #61058): 5-stage vs 2-stage Triton prefetch preserving tiles/splits/V-layout/reduction order (+10.48% B200, 47/48 exact); tune flash-attention prefetch depth without changing reduction order.",
      "disposition": "planned",
      "plan_ref": "P4",
      "reason": "Bound to AKX-GRIDORDER-GQA-STAGE-AND-SKEWED-MOE-1 (P4) adding 64 KiB LDS-budget-guarded async KV prefetch stage sweeps with deterministic-output verification on gfx90a."
    },
    {
      "seq": 12,
      "stage": 1,
      "verbatim": "11. SGLang speculative verification tiles (sglang #54307): 16x256x64 Marlin tile (3 stages, full-K vs split-K by type, narrow token window; skewed 64-tok regression); add DFlash2 verify batch sizes & skewed routing to AutoKernel MoE tuning.",
      "disposition": "planned",
      "plan_ref": "P4",
      "reason": "Expanded Wave-1 #55606 (5252), #54394 (5253), and Wave-2 #55587 (5278) & #55607 inactive-route skipping (5279); bound to AKX-GRIDORDER-GQA-STAGE-AND-SKEWED-MOE-1 (P4)."
    },
    {
      "seq": 13,
      "stage": 1,
      "verbatim": "12. MXFP4-BP211 progressive expert weights (arXiv:2612.50342): hi2/mid1/fine1 planes aligned to 64 KiB pages & 128 B cache lines for per-request precision cold-expert streaming; check MI210 INT8/FP16 & EPYC AVX-512.",
      "disposition": "planned",
      "plan_ref": "P5",
      "reason": "Expanded Wave-1 ebfio/mxfp4-bp211 (5266) & Wave-2 chronarion/derpk31duo (5284, MIT); bound to zero-CU CPU oracle + PCIe Gen4 roofline screen QUANT-BP211-DERPK-AND-EQ-OFFLINE-SCREEN-1 (P5), gating any HIP plane kernel in M2."
    },
    {
      "seq": 14,
      "stage": 1,
      "verbatim": "13. Interax (repo, blog, 6 docs, INLINE-2): HIGH priority for user-facing-harness-index.md & INF-79; interrupt only speech, keep delegated work idempotent, redirect/cancel with zero late writes, offline interruption stress suite, resumable recovery via Harness Conjugacy envelope, swap NVIDIA services for llama-server + whisper.cpp/TinyASR + qwentts.cpp.",
      "disposition": "planned",
      "plan_ref": "P7",
      "reason": "Expanded Wave-1 docs/extensions.md (5272) & a2aproject/a2a-inspector (5273); bound directly to two immediate zero-CU S3 tasks in P7 (UFH-INTERAX-VOICEWORK-RECEIPT-AND-RECOVERY-1 using freshly closed EO@534388339 Harness Conjugacy envelope + SPEECH-INTERAX-A2A-LOCAL-SWAP-AND-RETENTION-1); NVIDIA SGLang-Omni/VoxTurn weights & 31-day default recording declined in D2/D3."
    },
    {
      "seq": 15,
      "stage": 1,
      "verbatim": "14. neural-swarms (repo, site, environments/README, gpt2-adder, sandbox.md, opus-in-a-swarm blog, INLINE-3): MEDIUM-HIGH for SWARM-LETTA-COLABFOLD-NANOCLIMB-BENCH-1 & src/swarm_bench (declarative spawn rights/budgets, expect_reply=true, sleep-until-mail, MCP referee for AutoKernel Track B, SQLite receipts, fail-closed sandbox, local ACP wrapper).",
      "disposition": "planned",
      "plan_ref": "P8",
      "reason": "Expanded Wave-1 environments/mcp.py (5274) & environments/tiny-adder (5275); bound directly to immediate zero-CU S3 task SWARM-DECLARATIVE-SLEEP-AND-REFEREE-1 (P8) extending freshly closed EO@d135e9179 src/swarm_bench/ (including author-blinded must-cite reviewer & delivery forensics from 5234), unblocking P15 Colab swarm-native training."
    },
    {
      "seq": 16,
      "stage": 1,
      "verbatim": "15. Hermes Agent in Blood (repo, numbers.md, docs/port, AGENTS.md, anomalyco/blood): LOW-MEDIUM; do NOT rewrite epyc-orchestrator in Blood; extract behaviour-inventory & proof-per-behaviour for AutoPilot refactoring, instant-local-server overhead measurement, and pre-model/pre-log/pre-DB secret redaction.",
      "disposition": "planned",
      "plan_ref": "P9",
      "reason": "Logged anomalyco/blood as exact KB re-encounter (intake-4966, K1); expanded docs/plugins.md (5276) & docs/port/extensions.md (5285); bound to immediate zero-CU S3 task ORCH-HERMES-OVERHEAD-PARITY-AND-REDACT-1 (P9); Blood rewrite explicitly declined in D3."
    },
    {
      "seq": 17,
      "stage": 1,
      "verbatim": "16. llama.cpp quantized DFly2 drafting (llama.cpp #36345): rotated HY4 Flash MLA keys in q8_0/q4_0 KV & draft un-rotation; check rotation consistency between drafters and q8_0/q4_0 target KV.",
      "disposition": "planned",
      "plan_ref": "P6",
      "reason": "Expanded parent #35929 (5254) and critical safety companion #36325 fattn-tile F16 overflow (5255) + Wave-2 #35562 (5280); rotation parity audit bound to SPEC-JSON-NGRAM-SUFFIX-AND-QKV-ROT-1 (P6), while tile-FA F16 overflow safety fix is escalated to P3."
    },
    {
      "seq": 18,
      "stage": 1,
      "verbatim": "17. llama.cpp JSON tool-call drafting (llama.cpp #36404): lazy <=16 MiB per-sequence JSON-escaped prompt ngram-mod table; combine with MTP/DFlash2 for file-writing coding agents and cap multi-slot memory.",
      "disposition": "planned",
      "plan_ref": "P6",
      "reason": "Expanded #33856 mixed hash/slot-tag (5256), #33352 suffix drafting (5257), and #33299 option-A vs text-space-B discussion (5277); bound to immediate zero-CU replay & prep task SPEC-JSON-NGRAM-SUFFIX-AND-QKV-ROT-1 (P6)."
    },
    {
      "seq": 19,
      "stage": 1,
      "verbatim": "18. llama.cpp spaced prompt checkpoints (llama.cpp #36415): closed unmerged; forward-walk thinning measuring gap from last kept checkpoint (-80.7% prompt evals); preserve prefixes across branching subagents on hybrid Qwen models.",
      "disposition": "planned",
      "plan_ref": "P6",
      "reason": "Wave-1 expansion discovered live successor PR #36375 (5258, replacing closed #36415!) + deterministic reproducer #36351 (5259); bound to KV-SPACED-CHECKPOINTS-HYBRID-PRUNE-1 (P6) on experimental v14.2.3."
    },
    {
      "seq": 20,
      "stage": 1,
      "verbatim": "19. LoFaR long-context RoPE (arXiv:2612.50938): training-free far-field band drop + sink calibration; implement in HIP flash attention & AVX-512 and compare with YaRN on local Qwen long-context retrieval.",
      "disposition": "planned",
      "plan_ref": "P11",
      "reason": "Expanded official Apache-2.0 repo TYTTYTTYT/LoFaR (5265); bound to KV-LOFAR-ROPE-BANDDROP-VS-YARN-1 (P11) as a default-off experimental arm vs YaRN (narrow far-key store gated in M2)."
    },
    {
      "seq": 21,
      "stage": 1,
      "verbatim": "20. OARS-KV static mixed-precision KV (arXiv:2612.50003): static offline per-layer 4-bit-among-2-bit key-channel mask (no online scoring, pre-vs-post RoPE); Colab calibration + packed layout spec.",
      "disposition": "planned",
      "plan_ref": "P12",
      "reason": "Bound to unblocked Colab S4 calibration pilot COLAB-OARSKV-STATIC-MASK-QWEN4-1 (P12, 1-2 G4-h), gating any downstream HIP/AVX-512 packed KV decode kernel in M2."
    },
    {
      "seq": 22,
      "stage": 1,
      "verbatim": "21. StopHarm early stopping (arXiv:2612.50663): lightweight predictor + independent request-level certification bounding lost-correct probability (<10 GPU-h on 1 GPU); complement CPU STITCH detector in epyc-orchestrator.",
      "disposition": "planned",
      "plan_ref": "P11",
      "reason": "Split cleanly into immediate zero-CU S3 certifier + SSE stream hook + STITCH causal-input audit RTG-STOPHARM-CERT-AND-STREAM-HOOK-1 (P11) and unblocked Colab S4 predictor training COLAB-STOPHARM-PREDICTOR-QWEN-1 (P12, 4-6 G4-h)."
    },
    {
      "seq": 23,
      "stage": 1,
      "verbatim": "22. Premise-Lift RLVR (arXiv:2612.51113): sign-symmetric frozen-reference edited-prompt credit (1 extra pass); reduced single-GPU Colab LoRA ablation alongside SDPO (lambda=1) with P12 retention guard.",
      "disposition": "planned",
      "plan_ref": "P14",
      "reason": "Dec-31 S4 sprint already confirmed SDPO (lam=1) winner (EIR@447762f3b, EIR@eae78127e) and P12 guard landed (EIR@d94888f1e); bound to unblocked Colab S4 ablation COLAB-PREMISELIFT-SDPO-QWEN3-4B-1 (P14, 4-8 G4-h)."
    },
    {
      "seq": 24,
      "stage": 1,
      "verbatim": "23. TinyASR streaming (tinyasr-server commits 21f5a302 & e6d20a92): POST & WebSocket /v1/audio/stream, --max-hotwords 0-10000, EOF rejected-EOU encoder reuse (-30% median latency); extend local comparator & pair with Interax voice turns.",
      "disposition": "planned",
      "plan_ref": "P10",
      "reason": "Expanded default INT4 QAT weight card HF alesha-pro/TinyASR-RU-IT (5271); bound to immediate zero-CU S3 task SPEECH-TINYASR-STREAMING-EOF-AND-RUIT-1 (P10) extending freshly closed EO@264e624ca."
    },
    {
      "seq": 25,
      "stage": 1,
      "verbatim": "24. INF-89 Colab: SDPO LoRA for a production role — run COLAB-SDPO-LORA-STACK-PILOT-1 with SDPO (lambda=1), uniform rank-16 LoRA, prior-role replay on worker_fast LFM2.5-1.2B or coder_escalation post-soak (3-4 G4-h est.).",
      "disposition": "planned",
      "plan_ref": "M1",
      "reason": "COLAB-SDPO-LORA-STACK-PILOT-1 is ALREADY OPEN in handoffs/active/colab-training-program.md with P12 prep landed (EIR@d94888f1e) and SDPO (lam=1) confirmed winner (EIR@447762f3b) — tracked in M1 with zero duplicate GPU box so it runs immediately post-soak."
    },
    {
      "seq": 26,
      "stage": 1,
      "verbatim": "25. INF-89 Colab: StopHarm early-stopping predictor (new, source 21) — budget 4-6 G4-h est., 1 GPU, 24h checkpointed; artifact: stop predictor weights + certified threshold.",
      "disposition": "planned",
      "plan_ref": "P12",
      "reason": "Queued as unblocked immediate Colab S4 pilot COLAB-STOPHARM-PREDICTOR-QWEN-1 (P12, 4-6 G4-h) out of 1,965.01 CU remaining, paired with zero-CU P11 certifier/hook."
    },
    {
      "seq": 27,
      "stage": 1,
      "verbatim": "26. INF-89 Colab: OARS-KV static KV-channel calibration (new, source 20) — budget 1-2 G4-h est., 1 GPU, 24h checkpointed; artifact: per-layer KV channel mask + packed format spec.",
      "disposition": "planned",
      "plan_ref": "P12",
      "reason": "Queued as unblocked immediate Colab S4 pilot COLAB-OARSKV-STATIC-MASK-QWEN4-1 (P12, 1-2 G4-h) on frozen Qwen4-35B-A3B."
    },
    {
      "seq": 28,
      "stage": 1,
      "verbatim": "27. INF-89 Colab: FROST codebook calibration pilot (new, source 1) — budget 2-4 G4-h est., 1 GPU after streaming n-gram table / cutting 165 GiB host RAM requirement.",
      "disposition": "planned",
      "plan_ref": "P13",
      "reason": "Sequenced cleanly: zero-CU S3 prep QUANT-FROST-MF-ORACLE-AND-CALIB-STREAM-1 (P1) cuts host RAM <=16 GiB first, immediately unblocking Colab S4 pilot COLAB-FROST-CALIBRATE-QWEN4-PILOT-1 (P13, 2-4 G4-h)."
    },
    {
      "seq": 29,
      "stage": 1,
      "verbatim": "28. INF-89 Colab: Premise-Lift as an SDPO ablation (new, source 22) — budget 4-8 G4-h est., 1 GPU, only if SDPO pilot is stable.",
      "disposition": "planned",
      "plan_ref": "P14",
      "reason": "SDPO (lam=1) stability already proven across two Dec-31 S4 pilots (EIR@447762f3b max_grad=0.042, EIR@eae78127e 6/6 stability PASS); queued as unblocked Colab S4 pilot COLAB-PREMISELIFT-SDPO-QWEN3-4B-1 (P14, 4-8 G4-h)."
    },
    {
      "seq": 30,
      "stage": 1,
      "verbatim": "29. INF-89 Colab: Swarm-native training (later, source 14) — after SWARM-LETTA-COLABFOLD-NANOCLIMB-BENCH-1 completes, train small open-weight worker to share profiling traces/failures via environment-as-referee (4-6 G4-h est.).",
      "disposition": "planned",
      "plan_ref": "P15",
      "reason": "SWARM-LETTA-COLABFOLD-NANOCLIMB-BENCH-1 CLOSED overnight (EO@d135e9179)! Queued as Colab S4 pilot COLAB-SWARM-REFEREE-WORKER-LORA-1 (P15, 4-6 G4-h) sequenced cleanly right behind P8 MCP referee wiring."
    },
    {
      "seq": 31,
      "stage": 1,
      "verbatim": "30. INF-89 Colab: Uniform vs concentrated LoRA ranks (conditional, 3-6 G4-h) — repeat across two seeds only if the SDPO pilot shows forgetting.",
      "disposition": "planned",
      "plan_ref": "M1",
      "reason": "Held cleanly in M1 at 0.00 CU until COLAB-SDPO-LORA-STACK-PILOT-1 runs (noting Dec-31 small-N SFT runs already proved our P12 retention guard catches forgetting before deployment)."
    },
    {
      "seq": 32,
      "stage": 1,
      "verbatim": "31. INF-89 Colab: PreCogKV bridge (conditional, 3-6 G4-h) — train new KV bridge only if released NativeMapperV3 weights underperform.",
      "disposition": "planned",
      "plan_ref": "M1",
      "reason": "Held cleanly in M1 at 0.00 CU until post-soak KV-PRECOG-PREFILL-RATIO-AND-SWAT-SEAM-1 tests released NativeMapperV3."
    },
    {
      "seq": 33,
      "stage": 1,
      "verbatim": "32. INF-89 Colab: LoRA weight perturbation (low priority, 1-2 G4-h) — sensitivity of trained adapters to weight perturbations.",
      "disposition": "planned",
      "plan_ref": "M1",
      "reason": "Held cleanly in M1 at 0.00 CU behind higher-ROI P12-P15 pilots."
    },
    {
      "seq": 34,
      "stage": 1,
      "verbatim": "33. INF-89 Colab held and blocked jobs: 27B PHOTON-style KV compressor (12-32 G4-h) and DS41F-1214 DFlash2 drafter remain on operator hold (0 G4-h); Qwen4 own-harness RL remains blocked by HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO (-8.00 pp); DF2-FT-1, DF2-BLOCK16, FlashHead closed.",
      "disposition": "planned",
      "plan_ref": "M1",
      "reason": "All standing holds and blocks preserved identically in M1 at 0.00 CU; zero budget allocated until explicitly un-held or unblocked."
    }
  ],
  "outcome_reviews": {
    "L-P1-01": {
      "required_outcome": "gfx90a/Zen 5 FROST3/3.5/4 parity + partial-residency DFlash2 greedy parity + KLD/confident-flip/CVaR-1% + ABBA tok/s receipt filed in epyc-inference-research",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox KRN-FROST-GFX90A-ZEN5-PORT-AND-OVERFLOW-1 in handoffs/active/kernel-champion-and-promotion.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/kernel-champion-and-promotion.md",
          "task_id": "KRN-FROST-GFX90A-ZEN5-PORT-AND-OVERFLOW-1",
          "task_text": "- [ ] **KRN-FROST-GFX90A-ZEN5-PORT-AND-OVERFLOW-1** [inference] Port clean-room MIT `Tundra v0.3.0/v0.3.1` (`intake-5202`..`5209`/`5267`..`5269`) and `TheTom/llama-cpp-turboquant #364` (`intake-5283`) onto experimental `llama.cpp v14.2.3`: (a) implement `FROST3`/`FROST4` (`160`/`161`, 16x8 non-linear int8 codebook + FP16 scale sign-bit bank selector) decoded into 64 KiB LDS feeding K32 INT8 MFMA (`<=64` VGPRs, zero spills, 16/32-row prompt tiles, grouped 4-way verify lookup) on MI210 `gfx90a` and Zen 5 AVX-512 VNNI on EPYC; (b) add calibrated per-layer expert cache + collision-free device-side address table reading overflow experts from `hipHostRegister` mapped pinned host memory on the nearest NPS4 node (certifying partial-residency `DFlash2` parity); and (c) validate disjoint CPU core pinning (`SERVING.md`) + continuous per-request `lora_scales` including routed experts against `Q4_K_M`/`IQ4_XS` using landed MIT companion tail metrics (`EIR@27373f971`) — done when: `gfx90a`/Zen 5 parity tests, partial-residency `DFlash2` greedy parity, KLD/confident-flip/CVaR-1% table, and ABBA tok/s receipt are filed in `epyc-inference-research` (sealed `production/gpu` untouched) [owner: S1+S2]",
          "acceptance": "gfx90a/Zen 5 FROST3/3.5/4 parity + partial-residency DFlash2 greedy parity + KLD/confident-flip/CVaR-1% + ABBA tok/s receipt filed in epyc-inference-research"
        }
      ]
    },
    "L-P1-02": {
      "required_outcome": "Streamed FROST calibrator <=16 GiB RAM dry-run + integer MF/FROST oracle unit tests + Colab prep manifest pass in epyc-inference-research",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox QUANT-FROST-MF-ORACLE-AND-CALIB-STREAM-1 in handoffs/active/quantization-and-low-bit.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/quantization-and-low-bit.md",
          "task_id": "QUANT-FROST-MF-ORACLE-AND-CALIB-STREAM-1",
          "task_text": "- [ ] **QUANT-FROST-MF-ORACLE-AND-CALIB-STREAM-1** [non-inference] Zero-GPU CPU prep (`0.00 CU`; prereq unblocking Colab `P13`): (a) refactor MIT `tundra_frost_calibrate.py` (`intake-5206`, SwiGLU alpha migration `5205`, `prob^2` + logit-margin weighting) so the stated 165 GiB host n-gram table streams from disk with per-layer checkpointing in `<=16 GiB` host RAM suitable for single-GPU Colab; and (b) build an independent pure-Python integer oracle from `FROST` (`5205`) and `srose69/mf` (`intake-5208`/`5270`, `AGPL-3.0`/`CC-BY-4.0`, personal non-commercial lab evaluation only per `RULING-20261230-001`, zero redistribution) verifying exact integer accumulation, scale sign-bit bank selection, and 4.04/4.27 bpw fidelity — done when: streamed calibrator RAM-cap dry-run (`<=16 GiB`), integer oracle unit tests (`pytest` + `ruff`), and Colab prep manifest pass in `epyc-inference-research` (`0.00 CU`) [owner: S2+S3]",
          "acceptance": "Streamed FROST calibrator <=16 GiB RAM dry-run + integer MF/FROST oracle unit tests + Colab prep manifest pass in epyc-inference-research"
        }
      ]
    },
    "L-P2-01": {
      "required_outcome": "Codex-only clean-room gfx90a FP16 MFMA dense/MoE parity + +/-65504 clamp tests + post-soak ABBA receipt filed in epyc-inference-research",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox KRN-AMD-MOE-OFFLOAD-AND-FP16-CLAMP-1 in handoffs/active/kernel-champion-and-promotion.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/kernel-champion-and-promotion.md",
          "task_id": "KRN-AMD-MOE-OFFLOAD-AND-FP16-CLAMP-1",
          "task_text": "- [ ] **KRN-AMD-MOE-OFFLOAD-AND-FP16-CLAMP-1** [inference] **STRICT CODEX-ONLY CLEAN-ROOM FIREWALL (`MITNC-1.0` — ZERO Claude exposure, ZERO verbatim code/ASM copy from `llm.asm` `intake-5210`/`5211`!):** Re-implement the extracted principles from scratch for MI210 `gfx90a` (CDNA2 FP16 MFMA replacing RDNA3 WMMA, wave64, 64 KiB LDS) and Zen 5 EPYC AVX-512 on experimental `v14.2.3`: (a) Q8_0 SoA 64x64 8-wave pipelined dense FP16 MFMA with deterministic Split-K; (b) 16-token grouped `IQ4_XS` gate/up fused SwiGLU + `Q4_K` down MoE offload tuning the GPU-vs-CPU expert hit threshold (`>=4` hits) with two async dispatches per layer; and (c) mandatory `+/-65504` FP32->FP16 outlier-activation saturation clamp tests on Qwen4-35B-A3B — done when: Codex-only clean-room parity, +/-65504 clamp unit tests, and post-soak MI210/Cool-48T ABBA receipt are filed in `epyc-inference-research` [owner: S1+S2]",
          "acceptance": "Codex-only clean-room gfx90a FP16 MFMA dense/MoE parity + +/-65504 clamp tests + post-soak ABBA receipt filed in epyc-inference-research"
        }
      ]
    },
    "L-P3-01": {
      "required_outcome": "Large-bank int64 + MMQ OOB sanitizer + long-context F16 tile-FA parity tests pass 100% on MI210 in epyc-inference-research",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox KRN-HIP-INT64-OOB-AND-FA-F16-SAFETY-1 in handoffs/active/kernel-champion-and-promotion.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/kernel-champion-and-promotion.md",
          "task_id": "KRN-HIP-INT64-OOB-AND-FA-F16-SAFETY-1",
          "task_text": "- [ ] **KRN-HIP-INT64-OOB-AND-FA-F16-SAFETY-1** [inference] Safety-critical upstream MIT `llama.cpp` audit & backport onto experimental `v14.2.3` `gfx90a`: (a) widen expert/channel/row offsets to `int64_t` across `mmq.cu`, `mmvq.cu`, `mmf.cuh`, and `mmvf.cu` (`#36431`/`#32965`/`#33044`, `intake-5213`/`5260`/`5261`, adding the `>=2^31`-block large-expert-bank regression test from `#27861`/`5262`); (b) audit & fix `src1_q8_1` tail padding and `<8`-row `ids_dst` OOB reads in MMQ `mul_mat_id` (`#27792`, `intake-5282`); and (c) backport `fattn-tile` `half2` VKQ overflow fix + dynamic `log(2)` KQ-max raise (`#36325`/`#35562`, `intake-5255`/`5280`) preventing silent long-context attention shrinkage on `gfx90a` — done when: large-bank int64, MMQ sanitizer, and long-context F16 tile-FA parity tests pass 100% on MI210 with zero regression receipt in `epyc-inference-research` [owner: S1]",
          "acceptance": "Large-bank int64 + MMQ OOB sanitizer + long-context F16 tile-FA parity tests pass 100% on MI210 in epyc-inference-research"
        }
      ]
    },
    "L-P3-02": {
      "required_outcome": "ROCm TOP_K deterministic tie-breaking TBO 100% pass + MI210 ABBA latency/VRAM receipt filed in epyc-inference-research",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox KRN-HIP-FUSED-RADIX-TOPK-WAVE64-1 in handoffs/active/autokernel-akx-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "KRN-HIP-FUSED-RADIX-TOPK-WAVE64-1",
          "task_text": "- [ ] **KRN-HIP-FUSED-RADIX-TOPK-WAVE64-1** [inference] Port MIT `llama.cpp #36394` (`intake-5212`) single-block-per-row fused 3-pass `11+11+10`-bit radix `TOP_K` kernel (aligned `float4` loads, 8 KiB LDS histograms, parallel wave64 suffix scan, early exit, deterministic lowest-column tie-breaking, eliminating up to `~64 MiB` temp workspace) onto experimental `v14.2.3` MI210 `gfx90a` — done when: ROCm `TOP_K` deterministic tie-breaking TBO passes `100%` and paired MI210 ABBA latency + VRAM receipt across sampling, `DFlash2` selection, and sparse-attention shapes is filed in `epyc-inference-research` [owner: S1]",
          "acceptance": "ROCm TOP_K deterministic tie-breaking TBO 100% pass + MI210 ABBA latency/VRAM receipt filed in epyc-inference-research"
        }
      ]
    },
    "L-P3-03": {
      "required_outcome": "Bit-exact parity + Cool-48T ABBA workspace/latency/tok/s receipt with GO/DROP verdicts filed in epyc-inference-research",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox CPU-MMID-COMPACT-WORKSTEAL-AND-VNNI4-1 in handoffs/active/cpu-decode-roofline-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/cpu-decode-roofline-program.md",
          "task_id": "CPU-MMID-COMPACT-WORKSTEAL-AND-VNNI4-1",
          "task_text": "- [ ] **CPU-MMID-COMPACT-WORKSTEAL-AND-VNNI4-1** [inference] Benchmark two MIT `llama.cpp` CPU optimizations on `Cool-48T Nodes 2+3` (`HIP_VISIBLE_DEVICES=-1`, experimental `v14.2.3`): (a) backport `#36437` (`intake-5214`) compact CSR-style `MUL_MAT_ID` counting-sort row map (`14.581->6.612 MiB` workspace, aligned with `KRN-HIP-MOE-COUNTING-SORT-1`) + `#25048`/`#34600` (`intake-5281`/`5263`) atomic work-stealing chunk scheduling; and (b) generalize `#36471` (`intake-5215`) 4-row `Q8_0` activation magnitude/scale reuse (original non-repacked layout, `-128` & tail fallback) to multithreaded Zen 5 `AVX-512 VNNI` decode and MTP verification — done when: bit-exact parity and Cool-48T ABBA workspace/latency/tok/s receipt with GO/DROP verdicts are filed in `epyc-inference-research` [owner: S2]",
          "acceptance": "Bit-exact parity + Cool-48T ABBA workspace/latency/tok/s receipt with GO/DROP verdicts filed in epyc-inference-research"
        }
      ]
    },
    "L-P4-01": {
      "required_outcome": "AutoKernel schema/unit tests + exact-output determinism + MI210 pitch-alias/GQA/skewed-verify ABBA receipts filed in epyc-inference-research",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox AKX-GRIDORDER-GQA-STAGE-AND-SKEWED-MOE-1 in handoffs/active/autokernel-akx-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "AKX-GRIDORDER-GQA-STAGE-AND-SKEWED-MOE-1",
          "task_text": "- [ ] **AKX-GRIDORDER-GQA-STAGE-AND-SKEWED-MOE-1** [inference] Extend AutoKernel (`INF-06`/`INF-82`) on MI210 `gfx90a`: (a) add launch grid-order (column-fastest vs flat row-major grid-stride `#8924`/`#6417`, `intake-5217`/`5251`) + power-of-two pitch-alias widths (`N=8192`) + 16B vector alignment to fused-kernel tuning; (b) add 64 KiB LDS-budget-guarded async KV prefetch stage sweeps preserving exact tile/split/V-layout/reduction order (`#61058`, `intake-5218`); and (c) add `DFlash2`/MTP verification batch sizes & skewed-routing replays, mean-rows/expert M-tile selection, inactive-route skipping (`M==0` early return), and shape-only graph-stable dispatch switches (`#54307`/`#55606`/`#54394`/`#55587`/`#55607`, `intake-5219`/`5252`/`5253`/`5278`/`5279`) — done when: AutoKernel unit tests, exact-output determinism checks, and post-soak MI210 pitch-alias/GQA/skewed-verify ABBA receipts are filed in `epyc-inference-research` [owner: S1]",
          "acceptance": "AutoKernel schema/unit tests + exact-output determinism + MI210 pitch-alias/GQA/skewed-verify ABBA receipts filed in epyc-inference-research"
        }
      ]
    },
    "L-P5-01": {
      "required_outcome": "BP211/derpk31duo/EQ1-8 CPU oracle tests + PCIe Gen4 roofline + INF-80 comparator receipt with GO/DROP gate for M2 filed in epyc-inference-research",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox QUANT-BP211-DERPK-AND-EQ-OFFLINE-SCREEN-1 in handoffs/active/quantization-and-low-bit.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/quantization-and-low-bit.md",
          "task_id": "QUANT-BP211-DERPK-AND-EQ-OFFLINE-SCREEN-1",
          "task_text": "- [ ] **QUANT-BP211-DERPK-AND-EQ-OFFLINE-SCREEN-1** [non-inference] Zero-GPU offline CPU oracle, PCIe Gen4 roofline, and `INF-80` comparator screen gating any C++/HIP kernel work (`M2`): (a) implement `MXFP4-BP211` (`intake-5220`/`5266`) 3-plane (`hi2`/`mid1`/`fine1`, 64 KiB page / 128 B cache-line aligned) + MIT `derpk31duo` (`intake-5284`) residency-aware plane recovery CPU oracle, scoring KLD/TV/CVaR-1%/confident-flips (`EIR@27373f971`) across 2/3/4-bit modes and modeling PCIe Gen4 cold-expert streaming crossover vs C=1 launch overhead and warp-level max-precision mixed-batch safety; and (b) compare `Magnitude EQ1-EQ8` (`#36448`, `intake-5216`/`5264`, 14-bit sliding window + 4 KiB 1024-entry LDS codebook + Hadamard rotation) trellis KLD/decode frontier against our `INF-80` `EXL3` and `FROST` (`P1`) — done when: CPU oracle unit tests (`pytest` + `ruff`) and offline roofline + comparator receipt with explicit GO/DROP verdicts for `M2` are filed in `epyc-inference-research` (`0.00 CU`) [owner: S2+S1]",
          "acceptance": "BP211/derpk31duo/EQ1-8 CPU oracle tests + PCIe Gen4 roofline + INF-80 comparator receipt with GO/DROP gate for M2 filed in epyc-inference-research"
        }
      ]
    },
    "L-P6-01": {
      "required_outcome": "Offline JSON-ngram/suffix coding-trace replay + QKV rotation audit + unit tests + GO/DROP gate for M3 filed in epyc-inference-research",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox SPEC-JSON-NGRAM-SUFFIX-AND-QKV-ROT-1 in handoffs/active/speculative-decoding.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "SPEC-JSON-NGRAM-SUFFIX-AND-QKV-ROT-1",
          "task_text": "- [ ] **SPEC-JSON-NGRAM-SUFFIX-AND-QKV-ROT-1** [non-inference] Zero-GPU offline coding-agent replay + rotation parity audit (`0.00 CU`): (a) replay MIT `llama.cpp #36404` (`intake-5240`, lazy `<=16 MiB` JSON-escaped shadow ngram-mod table) + `#33856` (`intake-5256`, mixed hash + per-slot foreign tag) + `#33352` (`intake-5257`, adaptive positional suffix drafting) + `#33299` (`intake-5277`, shadow-index A vs text-space B) over real project coding-agent tool-call traces (measuring multi-slot RAM cap & composition with `MTP`/`DFlash2` extending `EIR@00e453474` GO); and (b) audit draft-vs-target Hadamard/RoPE rotation consistency (`#36345`/`#35929`, `intake-5239`/`5254`) across `q8_0`/`q4_0` KV for our `DFlash2`/`DSpark` drafters — done when: offline replay unit tests, multi-slot RAM cap analysis, rotation-consistency audit receipt, and GO/DROP gate for `M3` are filed in `epyc-inference-research` (`0.00 CU`) [owner: S2+S3]",
          "acceptance": "Offline JSON-ngram/suffix coding-trace replay + QKV rotation audit + unit tests + GO/DROP gate for M3 filed in epyc-inference-research"
        }
      ]
    },
    "L-P6-02": {
      "required_outcome": "Live #36375 spaced-checkpoint backport passes #36351 hybrid-Qwen4 reproducer with prompt-reuse & state-integrity receipt in epyc-inference-research",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox KV-SPACED-CHECKPOINTS-HYBRID-PRUNE-1 in handoffs/active/kv-cache-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/kv-cache-program.md",
          "task_id": "KV-SPACED-CHECKPOINTS-HYBRID-PRUNE-1",
          "task_text": "- [ ] **KV-SPACED-CHECKPOINTS-HYBRID-PRUNE-1** [inference] Backport live successor MIT `llama.cpp #36375` (`intake-5258`, superseding closed `#36415` `intake-5241`: forward-walk context-checkpoint thinning measuring spacing from the previous retained checkpoint while exempting oldest/current-task/recent) onto experimental `v14.2.3`, and execute the `#36351` (`intake-5259`) deterministic main-chat -> long-side-branch -> main-chat-return reproducer specifically on hybrid Qwen GDN models (`Qwen4-35B-A3B`) verifying prefix reuse and recurrent-state integrity alongside `HSF-5` — done when: `#36351` hybrid-Qwen reproducer passes with measured prompt-token savings and state-integrity receipt in `epyc-inference-research` [owner: S1+S2]",
          "acceptance": "Live #36375 spaced-checkpoint backport passes #36351 hybrid-Qwen4 reproducer with prompt-reuse & state-integrity receipt in epyc-inference-research"
        }
      ]
    },
    "L-P7-01": {
      "required_outcome": "Decoupled Voice/Work + messageId receipts + Conjugacy reconnect recovery + >=1,000-trial offline interruption stress suite pass in epyc-orchestrator",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox UFH-INTERAX-VOICEWORK-RECEIPT-AND-RECOVERY-1 in handoffs/active/harness-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "UFH-INTERAX-VOICEWORK-RECEIPT-AND-RECOVERY-1",
          "task_text": "- [ ] **UFH-INTERAX-VOICEWORK-RECEIPT-AND-RECOVERY-1** [non-inference] Implement MIT `Interax` (`intake-5221`..`5225`/`5249`/`5272`) decoupled Voice/Work duplex architecture inside `epyc-orchestrator` (`src/cua/android_cua_duplex.py` + UFH work facade): (a) isolate interruptible voice turns from a session-scoped `BackendInterface` with detached snapshots, local revision counter, artifact-hash diff emission, and SQLite durable receipts keyed by inbound `messageId` (exact idempotency, mid-flight redirect & cancel with zero-late-write fencing); (b) close Interax's stated stream-drop/server-restart recovery gap by integrating our freshly closed `HARNESS-CONJUGACY-BOUNDARY-AND-RECOVERY-1` (`EO@534388339`) portable `(snapshot+datum)` checkpoint envelope; and (c) build an offline interruption fault-injection stress suite (`>=1,000` trials certifying voice-stop, single-completion, redirect, cancel zero-late-write, session-close, and reconnect recovery) — done when: targeted `pytest` + `ruff` and `>=1,000`-trial offline stress receipt pass in `epyc-orchestrator` (`0.00 CU`) [owner: S3]",
          "acceptance": "Decoupled Voice/Work + messageId receipts + Conjugacy reconnect recovery + >=1,000-trial offline interruption stress suite pass in epyc-orchestrator"
        }
      ]
    },
    "L-P7-02": {
      "required_outcome": "A2A 1.0 adapter + a2a-inspector fixtures + local speech/LLM swap + opt-in retention defaults pass pytest & ruff in epyc-orchestrator",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox SPEECH-INTERAX-A2A-LOCAL-SWAP-AND-RETENTION-1 in handoffs/active/speech-and-multimodal.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/speech-and-multimodal.md",
          "task_id": "SPEECH-INTERAX-A2A-LOCAL-SWAP-AND-RETENTION-1",
          "task_text": "- [ ] **SPEECH-INTERAX-A2A-LOCAL-SWAP-AND-RETENTION-1** [non-inference] Implement MIT `Interax` (`intake-5225`..`5228`/`5272`) A2A 1.0 work-session adapter & local-model swap contract in `epyc-orchestrator`: (a) wire `Context->Session->Task` A2A routing + SSE full-snapshot reconnect validated against Apache-2.0 `a2aproject/a2a-inspector` (`intake-5273`) conformance fixtures; (b) connect OpenAI-compatible `llama-server` + local `whisper.cpp`/TinyASR + `qwentts.cpp`/Kokoro adapters + `--check-asr` preflight + SmartTurn/VoxTurn `/v1/turn` schema shadow hook (declining NVIDIA `SGLang-Omni`/`VoxTurn` weights in `D2`); and (c) enforce explicit per-store retention caps disabling 31-day auto-recording by default — done when: A2A conformance fixtures, local swap adapter tests, and retention-default unit tests pass (`pytest` + `ruff`) in `epyc-orchestrator` (`0.00 CU`) [owner: S3]",
          "acceptance": "A2A 1.0 adapter + a2a-inspector fixtures + local speech/LLM swap + opt-in retention defaults pass pytest & ruff in epyc-orchestrator"
        }
      ]
    },
    "L-P8-01": {
      "required_outcome": "Declarative YAML spawn/budgets + sleep-until-mail + expect_reply + hidden-state MCP referee + fail-closed sandbox + blinded reviewer pass in epyc-orchestrator",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox SWARM-DECLARATIVE-SLEEP-AND-REFEREE-1 in handoffs/active/harness-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "SWARM-DECLARATIVE-SLEEP-AND-REFEREE-1",
          "task_text": "- [ ] **SWARM-DECLARATIVE-SLEEP-AND-REFEREE-1** [non-inference] Upgrade freshly closed `epyc-orchestrator/src/swarm_bench/` (`EO@d135e9179`; prereq unblocking Colab `P15`) with MIT `neural-swarms` (`intake-5229`..`5234`/`5250`/`5274`/`5275`): (a) single-YAML declarative spawn rights (sub-agents funded from parent budget, non-escalating permissions), `expect_reply=true` guaranteed terminal outcome (`reply`, `failure_notice`, or `no_answer_receipt`), sleep-until-mail turn release freeing `llama-server` slots, supervising-agent respawn hook, SQLite event timeline/replay/live-steering, and local-model ACP allowlist; and (b) external hidden-state MCP referee (`environments/mcp.py` + `tiny-adder`/`gpt2-adder` pattern) with harness-stamped caller identity, fail-closed OS sandbox probe (`NEURAL_SWARMS_SANDBOX=required` / bubblewrap), randomized-label author-blinded must-cite-rule-and-line reviewer, and per-message `sent_at`/`received_at` delivery forensics for AutoKernel Track B — done when: `src/swarm_bench/` unit tests, MCP referee dry-run, sandbox probe, and blinded reviewer tests pass (`pytest` + `ruff`) in `epyc-orchestrator` (`0.00 CU`) [owner: S3]",
          "acceptance": "Declarative YAML spawn/budgets + sleep-until-mail + expect_reply + hidden-state MCP referee + fail-closed sandbox + blinded reviewer pass in epyc-orchestrator"
        }
      ]
    },
    "L-P9-01": {
      "required_outcome": "Instant-local-server overhead receipt + proof-per-behaviour parity-map lint + pre-model/log/DB secret redaction & stdio hook tests pass in epyc-orchestrator",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox ORCH-HERMES-OVERHEAD-PARITY-AND-REDACT-1 in handoffs/active/engineering-hygiene-backlog.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/engineering-hygiene-backlog.md",
          "task_id": "ORCH-HERMES-OVERHEAD-PARITY-AND-REDACT-1",
          "task_text": "- [ ] **ORCH-HERMES-OVERHEAD-PARITY-AND-REDACT-1** [non-inference] Adopt the three transferable engineering practices from MIT `hermes-agent-blood` (`intake-5235`..`5238`/`5276`/`5285`) in `epyc-orchestrator` (**strictly ZERO Blood rewrite** per operator steering #15): (a) build an instant-local-mock-server latency benchmark isolating pure orchestrator startup, routing, tool dispatch, and serialization overhead independent of model inference speed; (b) add a proof-per-behaviour parity-map schema & lint rule (`docs/port`/`AGENTS.md` discipline: tick only with test or side-by-side proof + explicit `not ported yet` state) for AutoPilot refactoring; and (c) audit and harden pre-model, pre-log, and pre-database tool-output secret redaction + credential-free subprocess env + versioned stdio plugin hook schemas (`5276`/`5285`) — done when: instant-server overhead receipt, parity-map linter, and redaction/hook-schema tests pass (`pytest` + `ruff`) in `epyc-orchestrator` (`0.00 CU`) [owner: S3]",
          "acceptance": "Instant-local-server overhead receipt + proof-per-behaviour parity-map lint + pre-model/log/DB secret redaction & stdio hook tests pass in epyc-orchestrator"
        }
      ]
    },
    "L-P10-01": {
      "required_outcome": "WebSocket/NDJSON streaming + EouCache EOF reuse + TinyASR-RU-IT comparator unit tests & frozen-WAV receipt pass offline",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox SPEECH-TINYASR-STREAMING-EOF-AND-RUIT-1 in handoffs/active/speech-and-multimodal.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/speech-and-multimodal.md",
          "task_id": "SPEECH-TINYASR-STREAMING-EOF-AND-RUIT-1",
          "task_text": "- [ ] **SPEECH-TINYASR-STREAMING-EOF-AND-RUIT-1** [non-inference] Extend freshly closed `src/voice/tinyasr_adapter.py` and `scripts/benchmark/tinyasr_vs_whisper_offline_compare.py` (`EO@264e624ca`) with Apache-2.0 `alesha-pro/tinyasr-server` (`intake-5246`/`5247`) and `TinyASR-RU-IT` (`intake-5271`): (a) add RFC 6455 WebSocket + NDJSON `/v1/audio/stream` streaming comparator client, configurable `--max-hotwords` (`0..10,000`), and `1 active + 2 queued -> 503` backpressure tests; (b) add `EouCache` rejected-EOU encoder-output reuse at EOF verifying latency drop & transcript parity; and (c) benchmark `alesha-pro/TinyASR-RU-IT` INT4 QAT as a pinned second TinyASR comparator arm paired with Interax voice turns (`P7`, zero live `:9000` disturbance) — done when: streaming/EouCache/backpressure unit tests (`pytest` + `ruff`) and frozen-WAV comparator receipt pass in `epyc-orchestrator`/`epyc-inference-research` (`0.00 CU`) [owner: S3+S2]",
          "acceptance": "WebSocket/NDJSON streaming + EouCache EOF reuse + TinyASR-RU-IT comparator unit tests & frozen-WAV receipt pass offline"
        }
      ]
    },
    "L-P11-01": {
      "required_outcome": "Default-off LoFaR HIP/AVX-512 arm passes paired retrieval accuracy, KLD, and tok/s comparison vs YaRN in epyc-inference-research",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox KV-LOFAR-ROPE-BANDDROP-VS-YARN-1 in handoffs/active/kv-cache-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/kv-cache-program.md",
          "task_id": "KV-LOFAR-ROPE-BANDDROP-VS-YARN-1",
          "task_text": "- [ ] **KV-LOFAR-ROPE-BANDDROP-VS-YARN-1** [inference] Implement Apache-2.0 `LoFaR` (`intake-5242`/`5265`) training-free far-field RoPE band drop (retaining low-frequency bands at fixed distant position) + sink-pivoted far-attention calibration (`b(m)`, `lambda(m)`) as a default-off experimental arm in `llama.cpp v14.2.3` HIP flash attention (`gfx90a`) and Zen 5 AVX-512 attention, comparing head-to-head against `YaRN` on local Qwen long-context retrieval (`INF-59` / `YARN-NATIVE-WINDOW-GATE`) — done when: paired long-context retrieval accuracy, KLD, and prefill/decode tok/s receipt vs YaRN (gating narrow far-key store in `M2`) is filed in `epyc-inference-research` [owner: S1+S2]",
          "acceptance": "Default-off LoFaR HIP/AVX-512 arm passes paired retrieval accuracy, KLD, and tok/s comparison vs YaRN in epyc-inference-research"
        }
      ]
    },
    "L-P11-02": {
      "required_outcome": "StopHarm exact-binomial certifier + default-off SSE stream early-stop hook + STITCH causal-input audit pass pytest & ruff in epyc-orchestrator",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox RTG-STOPHARM-CERT-AND-STREAM-HOOK-1 in handoffs/active/routing-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/routing-program.md",
          "task_id": "RTG-STOPHARM-CERT-AND-STREAM-HOOK-1",
          "task_text": "- [ ] **RTG-STOPHARM-CERT-AND-STREAM-HOOK-1** [non-inference] Implement the pure-CPU certification & streaming-hook layer for `StopHarm` (`intake-5244`) in `epyc-orchestrator` complementing freshly closed `RTG-STITCH-REALTRACE-DETECTOR-CPU-1` (`EO@ce718d7a9`, prereq/companion for Colab `P12`): (a) independent cumulative-envelope exact-binomial request-level certifier bounding lost-correct stopping risk; (b) default-off causal token-stream early-stop hook over `llama-server` SSE thinking streams; and (c) causal-input audit on landed `STITCH` ensuring zero completed-trajectory leakage — done when: exact-binomial certification unit tests, SSE early-stop hook tests, and STITCH causal-input audit pass (`pytest` + `ruff`) in `epyc-orchestrator` (`0.00 CU`) [owner: S3]",
          "acceptance": "StopHarm exact-binomial certifier + default-off SSE stream early-stop hook + STITCH causal-input audit pass pytest & ruff in epyc-orchestrator"
        }
      ]
    },
    "L-P12-01": {
      "required_outcome": "Colab StopHarm predictor receipt + certified threshold SHA-256 + local token-savings/lost-correct/accuracy/KLD/tok/s validation filed in epyc-inference-research",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox COLAB-STOPHARM-PREDICTOR-QWEN-1 in handoffs/active/colab-training-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-STOPHARM-PREDICTOR-QWEN-1",
          "task_text": "- [ ] **COLAB-STOPHARM-PREDICTOR-QWEN-1** [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`4–6 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + mandatory 20/10 smoke, ZERO Gemma): train a lightweight `StopHarm` (`intake-5244`) early-stopping predictor over frozen `Qwen3-4B-Thinking-2507` (paired stop-harm labels, request-balanced BCE + trajectory loss), certifying risk-controlled thresholds via `P11` and exporting SHA-256-verified predictor weights + threshold manifest for post-soak MI210/EPYC validation — done when: Colab CU/training receipt, certified threshold + predictor SHA-256, and post-soak local token-savings, lost-correct rate, task accuracy, added latency, unchanged-output KLD, and tok/s receipt are filed in `epyc-inference-research` [owner: S4]",
          "acceptance": "Colab StopHarm predictor receipt + certified threshold SHA-256 + local token-savings/lost-correct/accuracy/KLD/tok/s validation filed in epyc-inference-research"
        }
      ]
    },
    "L-P12-02": {
      "required_outcome": "Colab OARS-KV calibration receipt + per-layer mask SHA-256 + packed spec + local KLD/retrieval/KV-memory/tok/s receipt filed in epyc-inference-research",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox COLAB-OARSKV-STATIC-MASK-QWEN4-1 in handoffs/active/colab-training-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-OARSKV-STATIC-MASK-QWEN4-1",
          "task_text": "- [ ] **COLAB-OARSKV-STATIC-MASK-QWEN4-1** [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`1–2 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, calibration pass only, ZERO Gemma): run `OARS-KV` (`intake-5243`) offline static calibration on frozen `Qwen4-35B-A3B` computing output-aware within-layer key-channel ranks (ERS) and query-aware per-layer 4-bit-among-2-bit channel budgets (comparing pre-RoPE vs post-RoPE key selection), exporting SHA-256-verified per-layer KV channel masks + packed 4-bit/2-bit format spec for post-soak MI210/EPYC validation (gating `M2` HIP/AVX-512 kernel) — done when: Colab calibration/CU receipt, mask SHA-256 + packed layout spec, and post-soak local full-vocab KLD, long-context retrieval, KV memory, and prefill/decode tok/s receipt vs `q8_0`/`q4_0` are filed in `epyc-inference-research` [owner: S4]",
          "acceptance": "Colab OARS-KV calibration receipt + per-layer mask SHA-256 + packed spec + local KLD/retrieval/KV-memory/tok/s receipt filed in epyc-inference-research"
        }
      ]
    },
    "L-P13-01": {
      "required_outcome": "Colab FROST calibration receipt + codebook/GGUF SHA-256 + local KLD/confident-flip/tail/DFlash2/tok/s receipt filed in epyc-inference-research",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox COLAB-FROST-CALIBRATE-QWEN4-PILOT-1 in handoffs/active/colab-training-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-FROST-CALIBRATE-QWEN4-PILOT-1",
          "task_text": "- [ ] **COLAB-FROST-CALIBRATE-QWEN4-PILOT-1** [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`2–4 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, **sequenced behind `P1` `QUANT-FROST-MF-ORACLE-AND-CALIB-STREAM-1`** cutting host RAM `<=16 GiB`, ZERO Gemma): calibrate MIT `FROST` (`intake-5203`/`5205`–`5207`) per-model codebooks for frozen `Qwen4-35B-A3B` starting on a bounded layer slice then checkpointing per-layer statistics across the model, exporting SHA-256-verified FROST codebook metadata, calibration stats, and a FROST GGUF artifact for post-soak MI210/EPYC validation — done when: Colab calibration/CU receipt, FROST codebook/GGUF SHA-256, and post-soak local KLD, confident-flip, tail metrics (`EIR@27373f971`), `DFlash2` acceptance, greedy parity, and tok/s receipt vs `Q4_K_M`/`IQ4_XS` are filed in `epyc-inference-research` [owner: S4]",
          "acceptance": "Colab FROST calibration receipt + codebook/GGUF SHA-256 + local KLD/confident-flip/tail/DFlash2/tok/s receipt filed in epyc-inference-research"
        }
      ]
    },
    "L-P14-01": {
      "required_outcome": "Colab Premise-Lift+SDPO ablation receipt + GGUF LoRA SHA-256s + local KLD/tok/s validation filed in epyc-inference-research",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox COLAB-PREMISELIFT-SDPO-QWEN3-4B-1 in handoffs/active/colab-training-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-PREMISELIFT-SDPO-QWEN3-4B-1",
          "task_text": "- [ ] **COLAB-PREMISELIFT-SDPO-QWEN3-4B-1** [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`4–8 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, ZERO Gemma; SDPO stability already verified in `EIR@447762f3b` + `EIR@eae78127e`): run a reduced single-GPU `Qwen3-4B-Thinking-2507` uniform `r=16` LoRA ablation pitting `SDPO (lam=1)` + `Premise-Lift` (`intake-5245`) sign-symmetric frozen-reference edited-prompt credit (with random-reward null & semantic/non-semantic controls and `P12` `EIR@d94888f1e` decontamination + retention guards) head-to-head against incumbent `SDPO (lam=1)`, exporting SHA-256-verified GGUF LoRAs for post-soak MI210/EPYC validation — done when: Colab CU/stability/Pass@1/Pass@8/perturbed-premise/retention receipt, GGUF LoRA SHA-256s, and post-soak local KLD + tok/s validation are filed in `epyc-inference-research` [owner: S4]",
          "acceptance": "Colab Premise-Lift+SDPO ablation receipt + GGUF LoRA SHA-256s + local KLD/tok/s validation filed in epyc-inference-research"
        }
      ]
    },
    "L-P15-01": {
      "required_outcome": "Colab swarm-native worker LoRA receipt + GGUF SHA-256 + local matched-WeightedTokenLedger task-success/overhead/KLD/tok/s receipt filed in epyc-inference-research",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox COLAB-SWARM-REFEREE-WORKER-LORA-1 in handoffs/active/colab-training-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-SWARM-REFEREE-WORKER-LORA-1",
          "task_text": "- [ ] **COLAB-SWARM-REFEREE-WORKER-LORA-1** [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`4–6 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, **sequenced behind `P8` `SWARM-DECLARATIVE-SLEEP-AND-REFEREE-1`** now that `SWARM-LETTA-COLABFOLD-NANOCLIMB-BENCH-1` CLOSED `EO@d135e9179`, ZERO Gemma): train a small open-weight Qwen uniform `r=16` LoRA worker (`SDPO lam=1` + `P12` guard) to share profiling traces and failed-hypothesis summaries scored by our `P8` external hidden-state MCP referee, exporting a SHA-256-verified GGUF LoRA for local validation — done when: Colab CU/referee-training receipt, GGUF LoRA SHA-256, and local matched-`WeightedTokenLedger` task-success, coordination-token overhead, KLD, and tok/s receipt are filed in `epyc-inference-research` [owner: S4]",
          "acceptance": "Colab swarm-native worker LoRA receipt + GGUF SHA-256 + local matched-WeightedTokenLedger task-success/overhead/KLD/tok/s receipt filed in epyc-inference-research"
        }
      ]
    },
    "L-P16-01": {
      "required_outcome": "Patched fetch_sources.py + audit_stage2_quality.py and regression pytest/ruff pass in epyc-root",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox GOV-INTAKE-FETCH-GH-API-AND-CODEX-SLUGS-1 in handoffs/active/engineering-hygiene-backlog.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/engineering-hygiene-backlog.md",
          "task_id": "GOV-INTAKE-FETCH-GH-API-AND-CODEX-SLUGS-1",
          "task_text": "- [ ] **GOV-INTAKE-FETCH-GH-API-AND-CODEX-SLUGS-1** [non-inference] Harden `.claude/skills/research-intake/scripts/` after Dec-31/Jan-01 intake audits (`0.00 CU`): (a) patch `fetch_sources.py` so GitHub `/releases/tag/`, `/commit/`, `/issues/`, and `/tree/` URLs fetch exact release bodies, commit diffs, full issue threads, and directory manifests via `gh api` (writing mode `0600` raw anchors + canonical `html_sidecar` schemas instead of falling back to repo READMEs); and (b) update `ALLOWED_MODELS` in `audit_stage2_quality.py` to accept active Codex roster slugs (`gpt-6.2-sol`, `gpt-6.3-astra`) alongside `gpt-6.1-sol` and `opus` — done when: patched scripts and targeted `pytest` + `ruff` regression tests pass in `epyc-root` (`0.00 CU`) [owner: S5+S3]",
          "acceptance": "Patched fetch_sources.py + audit_stage2_quality.py and regression pytest/ruff pass in epyc-root"
        }
      ]
    },
    "L-M1-01": {
      "required_outcome": "Track already-open COLAB-SDPO-LORA-STACK-PILOT-1, conditional Items 30-32, and standing holds/blocks (Item 33) at 0.00 CU.",
      "review_status": "closed-with-basis",
      "review_basis": "Zero duplicate GPU box for open COLAB-SDPO-LORA-STACK-PILOT-1; conditional pilots & standing holds preserved at 0.00 CU.",
      "task_refs": []
    },
    "L-M2-01": {
      "required_outcome": "Gate full HIP/AVX-512 OARS-KV, MXFP4-BP211/EQ1-8, and LoFaR narrow far-key store kernels on P5/P11/P12 GO + monitor Tundra/Interax extras.",
      "review_status": "closed-with-basis",
      "review_basis": "Prevents speculative HIP/AVX-512 kernel investment prior to offline/Colab feasibility GO.",
      "task_refs": []
    },
    "L-M3-01": {
      "required_outcome": "Monitor C++ multi-slot DFly2/suffix runtime, AMD fattn-vec F16 follow-on, and TheTom#364 slab destructor rules.",
      "review_status": "closed-with-basis",
      "review_basis": "Evidence-gated behind P3 tile-FA audit and P6 offline coding-trace replay.",
      "task_refs": []
    },
    "L-M4-01": {
      "required_outcome": "Monitor detached per-agent worktree arena orchestration and Gemini-backed A2A Agent Card host selection.",
      "review_status": "closed-with-basis",
      "review_basis": "Deferred at 0.00 CU until P7/P8 live operator trials establish need.",
      "task_refs": []
    },
    "L-K1-01": {
      "required_outcome": "Log 2 exact input KB duplicates (srose69/optiq=5184, anomalyco/blood=4966) and 5 Wave-0/1 KB expansion hits without duplicate IDs.",
      "review_status": "closed-with-basis",
      "review_basis": "Preserves 1:1 URL-to-ID KB uniqueness invariant across 5,277 total entries.",
      "task_refs": []
    },
    "L-K2-01": {
      "required_outcome": "Archive full 3-wave saturation custody, 10 gh-api re-anchors, 3 quarantined inline texts, and quality/SC76 SHA-256 receipts.",
      "review_status": "closed-with-basis",
      "review_basis": "Full end-to-end provenance record in research/deep-dives/intake-20270101-jan01/.",
      "task_refs": []
    },
    "L-D1-01": {
      "required_outcome": "Decline all Claude exposure / verbatim code copy from MITNC-1.0 llm.asm & optiq and decline redistribution of AGPL-3.0 srose69/mf.",
      "review_status": "closed-with-basis",
      "review_basis": "Hard MITNC-1.0 Codex-only firewall verified across Stage 2 & SC76; clean-room MIT FROST & Codex-only P2 enforce isolation.",
      "task_refs": []
    },
    "L-D2-01": {
      "required_outcome": "Decline foreign-ISA/proprietary runtimes (Windows CUDA zips, SGLang-Omni CUDA 13, Hopper PDL/WGMMA/NVFP4/MXFP8, patched NVIDIA P2P modules, CUDA-only FA3/4, TQ3 kernel, commercial VoxTurn weights, wholesale Interax runtime).",
      "review_status": "closed-with-basis",
      "review_basis": "Target hardware is Linux MI210 gfx90a (CDNA2) + EPYC 9655 Zen 5; every portable algorithm extracted into P1-P11.",
      "task_refs": []
    },
    "L-D3-01": {
      "required_outcome": "Decline rewriting epyc-orchestrator in Blood, re-ingesting Letta study, repeating dropped Dec-30/31 pilots, and 31-day default recording retention.",
      "review_status": "closed-with-basis",
      "review_basis": "Follows operator steering #15 (zero Blood rewrite), settled Dec-30/31 DROP receipts, and opt-in privacy hygiene.",
      "task_refs": []
    },
    "L-D4-01": {
      "required_outcome": "Decline Intel hybrid P-core/E-core barrier starvation motivation from llama.cpp #25048 (while keeping atomic work-stealing benchmarked on NPS4 in P3).",
      "review_status": "closed-with-basis",
      "review_basis": "EPYC 9655 has homogeneous Zen 5 cores; atomic work-stealing itself is benchmarked cleanly in P3.",
      "task_refs": []
    }
  },
  "proposed_tasks": [
    {
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "task_text": "- [ ] **KRN-FROST-GFX90A-ZEN5-PORT-AND-OVERFLOW-1** [inference] Port clean-room MIT `Tundra v0.3.0/v0.3.1` (`intake-5202`..`5209`/`5267`..`5269`) and `TheTom/llama-cpp-turboquant #364` (`intake-5283`) onto experimental `llama.cpp v14.2.3`: (a) implement `FROST3`/`FROST4` (`160`/`161`, 16x8 non-linear int8 codebook + FP16 scale sign-bit bank selector) decoded into 64 KiB LDS feeding K32 INT8 MFMA (`<=64` VGPRs, zero spills, 16/32-row prompt tiles, grouped 4-way verify lookup) on MI210 `gfx90a` and Zen 5 AVX-512 VNNI on EPYC; (b) add calibrated per-layer expert cache + collision-free device-side address table reading overflow experts from `hipHostRegister` mapped pinned host memory on the nearest NPS4 node (certifying partial-residency `DFlash2` parity); and (c) validate disjoint CPU core pinning (`SERVING.md`) + continuous per-request `lora_scales` including routed experts against `Q4_K_M`/`IQ4_XS` using landed MIT companion tail metrics (`EIR@27373f971`) — done when: `gfx90a`/Zen 5 parity tests, partial-residency `DFlash2` greedy parity, KLD/confident-flip/CVaR-1% table, and ABBA tok/s receipt are filed in `epyc-inference-research` (sealed `production/gpu` untouched) [owner: S1+S2]"
    },
    {
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "task_text": "- [ ] **QUANT-FROST-MF-ORACLE-AND-CALIB-STREAM-1** [non-inference] Zero-GPU CPU prep (`0.00 CU`; prereq unblocking Colab `P13`): (a) refactor MIT `tundra_frost_calibrate.py` (`intake-5206`, SwiGLU alpha migration `5205`, `prob^2` + logit-margin weighting) so the stated 165 GiB host n-gram table streams from disk with per-layer checkpointing in `<=16 GiB` host RAM suitable for single-GPU Colab; and (b) build an independent pure-Python integer oracle from `FROST` (`5205`) and `srose69/mf` (`intake-5208`/`5270`, `AGPL-3.0`/`CC-BY-4.0`, personal non-commercial lab evaluation only per `RULING-20261230-001`, zero redistribution) verifying exact integer accumulation, scale sign-bit bank selection, and 4.04/4.27 bpw fidelity — done when: streamed calibrator RAM-cap dry-run (`<=16 GiB`), integer oracle unit tests (`pytest` + `ruff`), and Colab prep manifest pass in `epyc-inference-research` (`0.00 CU`) [owner: S2+S3]"
    },
    {
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "task_text": "- [ ] **KRN-AMD-MOE-OFFLOAD-AND-FP16-CLAMP-1** [inference] **STRICT CODEX-ONLY CLEAN-ROOM FIREWALL (`MITNC-1.0` — ZERO Claude exposure, ZERO verbatim code/ASM copy from `llm.asm` `intake-5210`/`5211`!):** Re-implement the extracted principles from scratch for MI210 `gfx90a` (CDNA2 FP16 MFMA replacing RDNA3 WMMA, wave64, 64 KiB LDS) and Zen 5 EPYC AVX-512 on experimental `v14.2.3`: (a) Q8_0 SoA 64x64 8-wave pipelined dense FP16 MFMA with deterministic Split-K; (b) 16-token grouped `IQ4_XS` gate/up fused SwiGLU + `Q4_K` down MoE offload tuning the GPU-vs-CPU expert hit threshold (`>=4` hits) with two async dispatches per layer; and (c) mandatory `+/-65504` FP32->FP16 outlier-activation saturation clamp tests on Qwen4-35B-A3B — done when: Codex-only clean-room parity, +/-65504 clamp unit tests, and post-soak MI210/Cool-48T ABBA receipt are filed in `epyc-inference-research` [owner: S1+S2]"
    },
    {
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "task_text": "- [ ] **KRN-HIP-INT64-OOB-AND-FA-F16-SAFETY-1** [inference] Safety-critical upstream MIT `llama.cpp` audit & backport onto experimental `v14.2.3` `gfx90a`: (a) widen expert/channel/row offsets to `int64_t` across `mmq.cu`, `mmvq.cu`, `mmf.cuh`, and `mmvf.cu` (`#36431`/`#32965`/`#33044`, `intake-5213`/`5260`/`5261`, adding the `>=2^31`-block large-expert-bank regression test from `#27861`/`5262`); (b) audit & fix `src1_q8_1` tail padding and `<8`-row `ids_dst` OOB reads in MMQ `mul_mat_id` (`#27792`, `intake-5282`); and (c) backport `fattn-tile` `half2` VKQ overflow fix + dynamic `log(2)` KQ-max raise (`#36325`/`#35562`, `intake-5255`/`5280`) preventing silent long-context attention shrinkage on `gfx90a` — done when: large-bank int64, MMQ sanitizer, and long-context F16 tile-FA parity tests pass 100% on MI210 with zero regression receipt in `epyc-inference-research` [owner: S1]"
    },
    {
      "owner": "handoffs/active/autokernel-akx-program.md",
      "task_text": "- [ ] **KRN-HIP-FUSED-RADIX-TOPK-WAVE64-1** [inference] Port MIT `llama.cpp #36394` (`intake-5212`) single-block-per-row fused 3-pass `11+11+10`-bit radix `TOP_K` kernel (aligned `float4` loads, 8 KiB LDS histograms, parallel wave64 suffix scan, early exit, deterministic lowest-column tie-breaking, eliminating up to `~64 MiB` temp workspace) onto experimental `v14.2.3` MI210 `gfx90a` — done when: ROCm `TOP_K` deterministic tie-breaking TBO passes `100%` and paired MI210 ABBA latency + VRAM receipt across sampling, `DFlash2` selection, and sparse-attention shapes is filed in `epyc-inference-research` [owner: S1]"
    },
    {
      "owner": "handoffs/active/cpu-decode-roofline-program.md",
      "task_text": "- [ ] **CPU-MMID-COMPACT-WORKSTEAL-AND-VNNI4-1** [inference] Benchmark two MIT `llama.cpp` CPU optimizations on `Cool-48T Nodes 2+3` (`HIP_VISIBLE_DEVICES=-1`, experimental `v14.2.3`): (a) backport `#36437` (`intake-5214`) compact CSR-style `MUL_MAT_ID` counting-sort row map (`14.581->6.612 MiB` workspace, aligned with `KRN-HIP-MOE-COUNTING-SORT-1`) + `#25048`/`#34600` (`intake-5281`/`5263`) atomic work-stealing chunk scheduling; and (b) generalize `#36471` (`intake-5215`) 4-row `Q8_0` activation magnitude/scale reuse (original non-repacked layout, `-128` & tail fallback) to multithreaded Zen 5 `AVX-512 VNNI` decode and MTP verification — done when: bit-exact parity and Cool-48T ABBA workspace/latency/tok/s receipt with GO/DROP verdicts are filed in `epyc-inference-research` [owner: S2]"
    },
    {
      "owner": "handoffs/active/autokernel-akx-program.md",
      "task_text": "- [ ] **AKX-GRIDORDER-GQA-STAGE-AND-SKEWED-MOE-1** [inference] Extend AutoKernel (`INF-06`/`INF-82`) on MI210 `gfx90a`: (a) add launch grid-order (column-fastest vs flat row-major grid-stride `#8924`/`#6417`, `intake-5217`/`5251`) + power-of-two pitch-alias widths (`N=8192`) + 16B vector alignment to fused-kernel tuning; (b) add 64 KiB LDS-budget-guarded async KV prefetch stage sweeps preserving exact tile/split/V-layout/reduction order (`#61058`, `intake-5218`); and (c) add `DFlash2`/MTP verification batch sizes & skewed-routing replays, mean-rows/expert M-tile selection, inactive-route skipping (`M==0` early return), and shape-only graph-stable dispatch switches (`#54307`/`#55606`/`#54394`/`#55587`/`#55607`, `intake-5219`/`5252`/`5253`/`5278`/`5279`) — done when: AutoKernel unit tests, exact-output determinism checks, and post-soak MI210 pitch-alias/GQA/skewed-verify ABBA receipts are filed in `epyc-inference-research` [owner: S1]"
    },
    {
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "task_text": "- [ ] **QUANT-BP211-DERPK-AND-EQ-OFFLINE-SCREEN-1** [non-inference] Zero-GPU offline CPU oracle, PCIe Gen4 roofline, and `INF-80` comparator screen gating any C++/HIP kernel work (`M2`): (a) implement `MXFP4-BP211` (`intake-5220`/`5266`) 3-plane (`hi2`/`mid1`/`fine1`, 64 KiB page / 128 B cache-line aligned) + MIT `derpk31duo` (`intake-5284`) residency-aware plane recovery CPU oracle, scoring KLD/TV/CVaR-1%/confident-flips (`EIR@27373f971`) across 2/3/4-bit modes and modeling PCIe Gen4 cold-expert streaming crossover vs C=1 launch overhead and warp-level max-precision mixed-batch safety; and (b) compare `Magnitude EQ1-EQ8` (`#36448`, `intake-5216`/`5264`, 14-bit sliding window + 4 KiB 1024-entry LDS codebook + Hadamard rotation) trellis KLD/decode frontier against our `INF-80` `EXL3` and `FROST` (`P1`) — done when: CPU oracle unit tests (`pytest` + `ruff`) and offline roofline + comparator receipt with explicit GO/DROP verdicts for `M2` are filed in `epyc-inference-research` (`0.00 CU`) [owner: S2+S1]"
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **SPEC-JSON-NGRAM-SUFFIX-AND-QKV-ROT-1** [non-inference] Zero-GPU offline coding-agent replay + rotation parity audit (`0.00 CU`): (a) replay MIT `llama.cpp #36404` (`intake-5240`, lazy `<=16 MiB` JSON-escaped shadow ngram-mod table) + `#33856` (`intake-5256`, mixed hash + per-slot foreign tag) + `#33352` (`intake-5257`, adaptive positional suffix drafting) + `#33299` (`intake-5277`, shadow-index A vs text-space B) over real project coding-agent tool-call traces (measuring multi-slot RAM cap & composition with `MTP`/`DFlash2` extending `EIR@00e453474` GO); and (b) audit draft-vs-target Hadamard/RoPE rotation consistency (`#36345`/`#35929`, `intake-5239`/`5254`) across `q8_0`/`q4_0` KV for our `DFlash2`/`DSpark` drafters — done when: offline replay unit tests, multi-slot RAM cap analysis, rotation-consistency audit receipt, and GO/DROP gate for `M3` are filed in `epyc-inference-research` (`0.00 CU`) [owner: S2+S3]"
    },
    {
      "owner": "handoffs/active/kv-cache-program.md",
      "task_text": "- [ ] **KV-SPACED-CHECKPOINTS-HYBRID-PRUNE-1** [inference] Backport live successor MIT `llama.cpp #36375` (`intake-5258`, superseding closed `#36415` `intake-5241`: forward-walk context-checkpoint thinning measuring spacing from the previous retained checkpoint while exempting oldest/current-task/recent) onto experimental `v14.2.3`, and execute the `#36351` (`intake-5259`) deterministic main-chat -> long-side-branch -> main-chat-return reproducer specifically on hybrid Qwen GDN models (`Qwen4-35B-A3B`) verifying prefix reuse and recurrent-state integrity alongside `HSF-5` — done when: `#36351` hybrid-Qwen reproducer passes with measured prompt-token savings and state-integrity receipt in `epyc-inference-research` [owner: S1+S2]"
    },
    {
      "owner": "handoffs/active/harness-program.md",
      "task_text": "- [ ] **UFH-INTERAX-VOICEWORK-RECEIPT-AND-RECOVERY-1** [non-inference] Implement MIT `Interax` (`intake-5221`..`5225`/`5249`/`5272`) decoupled Voice/Work duplex architecture inside `epyc-orchestrator` (`src/cua/android_cua_duplex.py` + UFH work facade): (a) isolate interruptible voice turns from a session-scoped `BackendInterface` with detached snapshots, local revision counter, artifact-hash diff emission, and SQLite durable receipts keyed by inbound `messageId` (exact idempotency, mid-flight redirect & cancel with zero-late-write fencing); (b) close Interax's stated stream-drop/server-restart recovery gap by integrating our freshly closed `HARNESS-CONJUGACY-BOUNDARY-AND-RECOVERY-1` (`EO@534388339`) portable `(snapshot+datum)` checkpoint envelope; and (c) build an offline interruption fault-injection stress suite (`>=1,000` trials certifying voice-stop, single-completion, redirect, cancel zero-late-write, session-close, and reconnect recovery) — done when: targeted `pytest` + `ruff` and `>=1,000`-trial offline stress receipt pass in `epyc-orchestrator` (`0.00 CU`) [owner: S3]"
    },
    {
      "owner": "handoffs/active/speech-and-multimodal.md",
      "task_text": "- [ ] **SPEECH-INTERAX-A2A-LOCAL-SWAP-AND-RETENTION-1** [non-inference] Implement MIT `Interax` (`intake-5225`..`5228`/`5272`) A2A 1.0 work-session adapter & local-model swap contract in `epyc-orchestrator`: (a) wire `Context->Session->Task` A2A routing + SSE full-snapshot reconnect validated against Apache-2.0 `a2aproject/a2a-inspector` (`intake-5273`) conformance fixtures; (b) connect OpenAI-compatible `llama-server` + local `whisper.cpp`/TinyASR + `qwentts.cpp`/Kokoro adapters + `--check-asr` preflight + SmartTurn/VoxTurn `/v1/turn` schema shadow hook (declining NVIDIA `SGLang-Omni`/`VoxTurn` weights in `D2`); and (c) enforce explicit per-store retention caps disabling 31-day auto-recording by default — done when: A2A conformance fixtures, local swap adapter tests, and retention-default unit tests pass (`pytest` + `ruff`) in `epyc-orchestrator` (`0.00 CU`) [owner: S3]"
    },
    {
      "owner": "handoffs/active/harness-program.md",
      "task_text": "- [ ] **SWARM-DECLARATIVE-SLEEP-AND-REFEREE-1** [non-inference] Upgrade freshly closed `epyc-orchestrator/src/swarm_bench/` (`EO@d135e9179`; prereq unblocking Colab `P15`) with MIT `neural-swarms` (`intake-5229`..`5234`/`5250`/`5274`/`5275`): (a) single-YAML declarative spawn rights (sub-agents funded from parent budget, non-escalating permissions), `expect_reply=true` guaranteed terminal outcome (`reply`, `failure_notice`, or `no_answer_receipt`), sleep-until-mail turn release freeing `llama-server` slots, supervising-agent respawn hook, SQLite event timeline/replay/live-steering, and local-model ACP allowlist; and (b) external hidden-state MCP referee (`environments/mcp.py` + `tiny-adder`/`gpt2-adder` pattern) with harness-stamped caller identity, fail-closed OS sandbox probe (`NEURAL_SWARMS_SANDBOX=required` / bubblewrap), randomized-label author-blinded must-cite-rule-and-line reviewer, and per-message `sent_at`/`received_at` delivery forensics for AutoKernel Track B — done when: `src/swarm_bench/` unit tests, MCP referee dry-run, sandbox probe, and blinded reviewer tests pass (`pytest` + `ruff`) in `epyc-orchestrator` (`0.00 CU`) [owner: S3]"
    },
    {
      "owner": "handoffs/active/engineering-hygiene-backlog.md",
      "task_text": "- [ ] **ORCH-HERMES-OVERHEAD-PARITY-AND-REDACT-1** [non-inference] Adopt the three transferable engineering practices from MIT `hermes-agent-blood` (`intake-5235`..`5238`/`5276`/`5285`) in `epyc-orchestrator` (**strictly ZERO Blood rewrite** per operator steering #15): (a) build an instant-local-mock-server latency benchmark isolating pure orchestrator startup, routing, tool dispatch, and serialization overhead independent of model inference speed; (b) add a proof-per-behaviour parity-map schema & lint rule (`docs/port`/`AGENTS.md` discipline: tick only with test or side-by-side proof + explicit `not ported yet` state) for AutoPilot refactoring; and (c) audit and harden pre-model, pre-log, and pre-database tool-output secret redaction + credential-free subprocess env + versioned stdio plugin hook schemas (`5276`/`5285`) — done when: instant-server overhead receipt, parity-map linter, and redaction/hook-schema tests pass (`pytest` + `ruff`) in `epyc-orchestrator` (`0.00 CU`) [owner: S3]"
    },
    {
      "owner": "handoffs/active/speech-and-multimodal.md",
      "task_text": "- [ ] **SPEECH-TINYASR-STREAMING-EOF-AND-RUIT-1** [non-inference] Extend freshly closed `src/voice/tinyasr_adapter.py` and `scripts/benchmark/tinyasr_vs_whisper_offline_compare.py` (`EO@264e624ca`) with Apache-2.0 `alesha-pro/tinyasr-server` (`intake-5246`/`5247`) and `TinyASR-RU-IT` (`intake-5271`): (a) add RFC 6455 WebSocket + NDJSON `/v1/audio/stream` streaming comparator client, configurable `--max-hotwords` (`0..10,000`), and `1 active + 2 queued -> 503` backpressure tests; (b) add `EouCache` rejected-EOU encoder-output reuse at EOF verifying latency drop & transcript parity; and (c) benchmark `alesha-pro/TinyASR-RU-IT` INT4 QAT as a pinned second TinyASR comparator arm paired with Interax voice turns (`P7`, zero live `:9000` disturbance) — done when: streaming/EouCache/backpressure unit tests (`pytest` + `ruff`) and frozen-WAV comparator receipt pass in `epyc-orchestrator`/`epyc-inference-research` (`0.00 CU`) [owner: S3+S2]"
    },
    {
      "owner": "handoffs/active/kv-cache-program.md",
      "task_text": "- [ ] **KV-LOFAR-ROPE-BANDDROP-VS-YARN-1** [inference] Implement Apache-2.0 `LoFaR` (`intake-5242`/`5265`) training-free far-field RoPE band drop (retaining low-frequency bands at fixed distant position) + sink-pivoted far-attention calibration (`b(m)`, `lambda(m)`) as a default-off experimental arm in `llama.cpp v14.2.3` HIP flash attention (`gfx90a`) and Zen 5 AVX-512 attention, comparing head-to-head against `YaRN` on local Qwen long-context retrieval (`INF-59` / `YARN-NATIVE-WINDOW-GATE`) — done when: paired long-context retrieval accuracy, KLD, and prefill/decode tok/s receipt vs YaRN (gating narrow far-key store in `M2`) is filed in `epyc-inference-research` [owner: S1+S2]"
    },
    {
      "owner": "handoffs/active/routing-program.md",
      "task_text": "- [ ] **RTG-STOPHARM-CERT-AND-STREAM-HOOK-1** [non-inference] Implement the pure-CPU certification & streaming-hook layer for `StopHarm` (`intake-5244`) in `epyc-orchestrator` complementing freshly closed `RTG-STITCH-REALTRACE-DETECTOR-CPU-1` (`EO@ce718d7a9`, prereq/companion for Colab `P12`): (a) independent cumulative-envelope exact-binomial request-level certifier bounding lost-correct stopping risk; (b) default-off causal token-stream early-stop hook over `llama-server` SSE thinking streams; and (c) causal-input audit on landed `STITCH` ensuring zero completed-trajectory leakage — done when: exact-binomial certification unit tests, SSE early-stop hook tests, and STITCH causal-input audit pass (`pytest` + `ruff`) in `epyc-orchestrator` (`0.00 CU`) [owner: S3]"
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-STOPHARM-PREDICTOR-QWEN-1** [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`4–6 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + mandatory 20/10 smoke, ZERO Gemma): train a lightweight `StopHarm` (`intake-5244`) early-stopping predictor over frozen `Qwen3-4B-Thinking-2507` (paired stop-harm labels, request-balanced BCE + trajectory loss), certifying risk-controlled thresholds via `P11` and exporting SHA-256-verified predictor weights + threshold manifest for post-soak MI210/EPYC validation — done when: Colab CU/training receipt, certified threshold + predictor SHA-256, and post-soak local token-savings, lost-correct rate, task accuracy, added latency, unchanged-output KLD, and tok/s receipt are filed in `epyc-inference-research` [owner: S4]"
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-OARSKV-STATIC-MASK-QWEN4-1** [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`1–2 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, calibration pass only, ZERO Gemma): run `OARS-KV` (`intake-5243`) offline static calibration on frozen `Qwen4-35B-A3B` computing output-aware within-layer key-channel ranks (ERS) and query-aware per-layer 4-bit-among-2-bit channel budgets (comparing pre-RoPE vs post-RoPE key selection), exporting SHA-256-verified per-layer KV channel masks + packed 4-bit/2-bit format spec for post-soak MI210/EPYC validation (gating `M2` HIP/AVX-512 kernel) — done when: Colab calibration/CU receipt, mask SHA-256 + packed layout spec, and post-soak local full-vocab KLD, long-context retrieval, KV memory, and prefill/decode tok/s receipt vs `q8_0`/`q4_0` are filed in `epyc-inference-research` [owner: S4]"
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-FROST-CALIBRATE-QWEN4-PILOT-1** [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`2–4 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, **sequenced behind `P1` `QUANT-FROST-MF-ORACLE-AND-CALIB-STREAM-1`** cutting host RAM `<=16 GiB`, ZERO Gemma): calibrate MIT `FROST` (`intake-5203`/`5205`–`5207`) per-model codebooks for frozen `Qwen4-35B-A3B` starting on a bounded layer slice then checkpointing per-layer statistics across the model, exporting SHA-256-verified FROST codebook metadata, calibration stats, and a FROST GGUF artifact for post-soak MI210/EPYC validation — done when: Colab calibration/CU receipt, FROST codebook/GGUF SHA-256, and post-soak local KLD, confident-flip, tail metrics (`EIR@27373f971`), `DFlash2` acceptance, greedy parity, and tok/s receipt vs `Q4_K_M`/`IQ4_XS` are filed in `epyc-inference-research` [owner: S4]"
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-PREMISELIFT-SDPO-QWEN3-4B-1** [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`4–8 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, ZERO Gemma; SDPO stability already verified in `EIR@447762f3b` + `EIR@eae78127e`): run a reduced single-GPU `Qwen3-4B-Thinking-2507` uniform `r=16` LoRA ablation pitting `SDPO (lam=1)` + `Premise-Lift` (`intake-5245`) sign-symmetric frozen-reference edited-prompt credit (with random-reward null & semantic/non-semantic controls and `P12` `EIR@d94888f1e` decontamination + retention guards) head-to-head against incumbent `SDPO (lam=1)`, exporting SHA-256-verified GGUF LoRAs for post-soak MI210/EPYC validation — done when: Colab CU/stability/Pass@1/Pass@8/perturbed-premise/retention receipt, GGUF LoRA SHA-256s, and post-soak local KLD + tok/s validation are filed in `epyc-inference-research` [owner: S4]"
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-SWARM-REFEREE-WORKER-LORA-1** [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`4–6 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, **sequenced behind `P8` `SWARM-DECLARATIVE-SLEEP-AND-REFEREE-1`** now that `SWARM-LETTA-COLABFOLD-NANOCLIMB-BENCH-1` CLOSED `EO@d135e9179`, ZERO Gemma): train a small open-weight Qwen uniform `r=16` LoRA worker (`SDPO lam=1` + `P12` guard) to share profiling traces and failed-hypothesis summaries scored by our `P8` external hidden-state MCP referee, exporting a SHA-256-verified GGUF LoRA for local validation — done when: Colab CU/referee-training receipt, GGUF LoRA SHA-256, and local matched-`WeightedTokenLedger` task-success, coordination-token overhead, KLD, and tok/s receipt are filed in `epyc-inference-research` [owner: S4]"
    },
    {
      "owner": "handoffs/active/engineering-hygiene-backlog.md",
      "task_text": "- [ ] **GOV-INTAKE-FETCH-GH-API-AND-CODEX-SLUGS-1** [non-inference] Harden `.claude/skills/research-intake/scripts/` after Dec-31/Jan-01 intake audits (`0.00 CU`): (a) patch `fetch_sources.py` so GitHub `/releases/tag/`, `/commit/`, `/issues/`, and `/tree/` URLs fetch exact release bodies, commit diffs, full issue threads, and directory manifests via `gh api` (writing mode `0600` raw anchors + canonical `html_sidecar` schemas instead of falling back to repo READMEs); and (b) update `ALLOWED_MODELS` in `audit_stage2_quality.py` to accept active Codex roster slugs (`gpt-6.2-sol`, `gpt-6.3-astra`) alongside `gpt-6.1-sol` and `opus` — done when: patched scripts and targeted `pytest` + `ruff` regression tests pass in `epyc-root` (`0.00 CU`) [owner: S5+S3]"
    }
  ]
}
```
