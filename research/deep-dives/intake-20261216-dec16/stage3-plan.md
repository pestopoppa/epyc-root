# Stage-3 Integration Plan — Dec 16, 2026 Morning Brief (`intake-20261216-dec16`)

> [!IMPORTANT]
> **Pre-approval Stage-3 proposal (`format_version: 2`).** Zero edits have been made to `handoffs/`. Approve this plan to proceed to Stage 4.

## 1. Executive Summary & Verification Receipt

- **Coverage:** `38` submitted sources (`36` brand-new primary `intake-4125..4160` + `2` exact KB re-encounters `intake-728` Fugu Max v2 and `intake-3881` Healing) + `7` Stage-2b Wave-1 literature expansion entries (`intake-4161..4167`) = **`45` evaluated sources (`43` new KB entries)**.
- **Cryptographic Anchors & SC76 Audit:** `41/43` new entries cryptographically anchored in `vidya/raw-anchors` (`162/162` `found: true`, `0` missing/mismatched); `2` entries remain honestly `stage1-unverified` (`intake-4135` inline `@superalesha` swarm showcase, `intake-4151` KV-Cheese `2612.22802v1` native HTML 404 PDF-only — **zero unverified numbers quoted in this plan**). Independent 4-batch Haiku SC76 entailment audit returned **`0` `not_entailed` and `0` `swapped_index`**; all `8` mid-word quote truncations were expanded to full sentence boundaries and re-verified (`EXIT=0`).
- **Actionable Output:** **`12` proposed tasks** across `8` packets (`P1..P8`) — **`7` `[non-inference]`** (zero GPU contention, ready for immediate S3/S0 dispatch on approval) and **`5` `[inference]`** (`1` S2 Zen 5 CPU verify kernel + `4` S1 MI210 experimental/audit tasks), plus `3` structured monitor queues (`M1..M3`), `1` knowledge-only bucket (`K1`), and `5` clean codebase-grounded declines.
- **Colab INF-89 Budget Accounting (`~200 G4-h/mo`, `0` burned):** Currently `7-16 G4-h` committed. This plan proposes **`+1 G4-h`** (capped DFusion/SlotMix feasibility arm in `COLAB-DF2-BLOCK16-SWEEP-1`, bringing committed total to **`8-17 G4-h`** pending explicit operator approval), **`0 G4-h`** for `SpeCo` hygiene (`P2`), **`0 G4-h` DECLINED** for standalone `COLAB-HEALING-KV-MAPS-PILOT-1` (`intake-3881` unchanged `v1`, already riding inside `COLAB-PHOTON-KV-COMPRESSOR-27B-1`), and **`0 G4-h` BLOCKED** for `FlashREINFORCE`/`TraceGym` RL behind `HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO (-8.00 pp)`.

## 2. Key Codebase Overturns & Hardware Portability (`MI210 gfx90a` vs `Zen 5 EPYC`)

| Source | Claimed / Steered Opportunity | Codebase Reality & Hardware Portability (`gfx90a` / `Zen 5`) | Stage-3 Disposition |
|---|---|---|---|
| `llama.cpp#34844` (`4126`) | `tinyBLAS_Q0_AVX` single-read A for `n=5..7` | Fork ALREADY has `n==5` single-pass `gemm4xN` (`0d270f99b` in `sgemm.cpp`); extending to `n=6,7` is bit-exact on Zen 5 AVX-512 48T verify. | **P1** (`CPU-TINYBLAS-N67-TAIL-1`) |
| `llama.cpp#34808` (`4127`) | Fused gated RMSNorm + in-place attention-gate view read | `qwen4exp.cpp:1443/1476` hits this exact pattern under `GGML_USE_HIP`; extend G5 to `SIGMOID` + alias guard once AK-TF2 parser clears. | **P1** (`HIP-GATED-RMSNORM-SIGMOID-VIEW-1`) |
| `llama.cpp#34787` (`4128`) | BF16 inputs for CUDA GDN decode fusions | **Overturned:** fork already runs BF16 GDN state natively and lacks upstream `fusion.cu` GDN prologue/conv-state fusions. | **DECLINE** |
| `llama.cpp#34805` + `#34310` (`4129`, `4161`) | Expert-ordered `MUL_MAT_ID` tiles for 8 MB L2 reuse | **Overturned:** Wave-1 expansion of `#34310` confirmed CUDA `cp.async` two-stage pipeline (unavailable on `gfx90a`) and fork lacks `tile_spec`; retain only tile-ordering concept. | **M1** |
| `llama.cpp#34861` (`4125`) | AVX-512 VNNI+VBMI `q4_K_q8_K` (`--repack 0`) | Fork runs `--repack` ON by default and PR Zen 5 measurements were from an un-retested older revision (flat to negative at `b<=4`). | **M1** |
| `llama.cpp#34791` (`4130`) | Qwen4 DFlash draft vocab export fix | Immediate non-inference blocker before `COLAB-DF2-BLOCK16-SWEEP-1` exports a Qwen4-35B-A3B DFlash2 GGUF (`conversion/qwen.py` + `qwen4exp.py`). | **P2** (`DF2-QWEN4-VOCAB-EXPORT-FIX-1`) |
| `llm.asm#436/#440/#292/#427/#316` + `GCNHazardRecognizer.cpp` (`4131..4134`, `4162`, `4163`) | SASS/RDNA4 scoreboard hazards & verify bugs | SASS/RDNA4 kernels do not run on `gfx90a`, but LLVM `GCNHazardRecognizer.cpp` gives exact `hasGFX90AInsts` MFMA/DGEMM wait-state tables + `gfx90a` DGEMM->VMEM 2-wait-state bug; `#316` exposes joint `(source_id, batch_len)` cache hazard. | **P4** + **P5** (advisory gate + corpus) |
| `MEAKO` + `KernelFuser` + `SWE-KERNEL-BENCH` (`4136..4139`, `4164`) | Agent kernel orchestration & PR benchmark | AutoKernel autonomous loop stays **HARD-HELD**; lift `MEAKO` receipt fields (`P4`), `KernelFuser` fastest-valid-unfused gate (`P5`), and MI210 HIP PR corpus (`P6`); decline NVIDIA-only `swe-kernel-bench-harness` runner. | **P4** + **P5** + **P6** |
| `DFusion` + `SpeCo` + `verl-SpeCo` (`4145..4147`, `4165`) | Richer draft features + unified drafter training | Add `+1 G4-h` capped DFusion arm + `0 G4-h` SpeCo prefetch/telemetry in `COLAB-DF2-BLOCK16-SWEEP-1`, plus experimental `dflash.cpp` SlotMix contracts; keep `verl-SpeCo#83` ROCm PR monitored. | **P2** + **M2** |
| `Lease` + `Rebase` + `Quest` (`4149`, `4150`, `4167`) | Certified sparse route reuse + extrema page bounds | Zero-GPU offline replay inside `QSA-GVR-TOPK-1` dumps tests both Lease certified-step fraction (`<30%` -> DROP) and Quest channel-extrema baseline (`4167`); `KV-Cheese` (`4151`) stays `stage1-unverified` / `M2` (hybrid `seq_rm` fails at `llama-memory-hybrid.cpp:218-224`). | **P7** + **M2** |
| `Unsloth Qwen4` PLE/engram (`4152`, `4153`) | Shard-3 4.9 GB PLE CPU offload / `Q8_0` swap | Live `:8070` Qwen4 `Q4_K_M` keeps 4.9 GB shard-3 PLE in HBM (`--no-mmap -ngl 99`, no `-ot`); one-slot A/B tests `-ot per_layer_token_embd=CPU` and `--ple Q8_0` swap under KLD + tok/s gates. | **P3** (`QWEN4-PLE-OFFLOAD-AND-Q8-AB-1`) |
| `Sakana Code` + `Fugu Max v2` + `TraceGym` + `Dexter-1` (`4140..4144`, `728`) | Coding harness, failure contracts, GUI VLA | Decline `SakanaCode` shell (`OpenCode` GO primary) and `Dexter-1` GUI VLA; lift `TraceGym` failure-code tagger offline (`0` GPU) in `P8`; hold RL (`FlashREINFORCE`/`TraceGym`) behind `-8.00 pp NO_GO`; keep `Fugu Max v2` (`\$1.0/\$4.5/\$0.1` per 1M) as external `M3` reference. | **P8** + **M2/M3** + **DECLINE** |
| 7-Paper JEPA Batch (`4154..4160`) | World models & representation geometry | Zero local serving or visual-control workload today; `4` conditional monitors (`M3`: `4154/4156/4158/4160`) and `3` pure background (`K1`: `4155/4157/4159`). | **M3** / **K1** |

## Work packets

| Packet | Action | Owner |
|---|---|---|
| P1 | Accelerate Zen 5 EPYC Q8_0 verify widths (n=6,7) bit-exactly and fuse qwen4exp attention-gate RMSNorm+SIGMOID under GGML_USE_HIP on MI210. | handoffs/active/cpu-decode-roofline-program.md |
| P2 | Unblock Qwen4-35B-A3B DFlash2 GGUF export, test DFusion/SlotMix richness inside COLAB-DF2-BLOCK16-SWEEP-1 (+1 G4-h capped), and lift SpeCo training/logging hygiene. | handoffs/active/colab-training-program.md |
| P3 | Verify whether offloading Qwen4-35B-A3B shard-3 PLE (4.9 GB) to CPU or swapping in Unsloth's Q8_0 PLE table improves VRAM headroom or KLD on live :8070. | handoffs/active/quantization-and-low-bit.md |
| P4 | Harden CDNA2 gfx90a static ISA hazard checking and structured manual kernel experiment receipts while keeping the retired AutoKernel loop hard-held. | handoffs/active/autokernel-akx-program.md |
| P5 | Eliminate cached quantized-activation identity/batch-length hazards, PLE/MTP verify boundary drift, and weak fusion comparators on MI210. | handoffs/active/benchmark-suites.md |
| P6 | Create a frozen, reproducible MI210 HIP PR-derived benchmark corpus for kernel evaluation and upstream contribution verification. | handoffs/active/amd-upstream-contribution.md |
| P7 | Screen Lease certified route-reuse and Quest channel-extrema page selection offline on existing QSA score dumps at zero GPU cost. | handoffs/active/long-context-program.md |
| P8 | Diagnose recurring agent harness failure modes offline on saved orchestrator and UFH traces to guide prescriptive scaffold fixes at zero GPU/Colab cost. | handoffs/active/harness-program.md |
| M1 | Track low-level upstream kernel PRs (#34861, #34805, #34310) and direct-KFD gfx90a viability without premature porting. | handoffs/active/kernel-champion-and-promotion.md |
| M2 | Hold blocked RL/online-drafter recipes (FlashREINFORCE, labs-molt, TraceGym RL, verl-SpeCo#83 ROCm), LSA-CPU Lease replay, Rebase, KV-Cheese, and Unsloth MTP priors until prerequisite gates clear. | handoffs/active/colab-training-program.md |
| M3 | Retain external routing/harness evaluation cues (Sakana Code A/B protocol, Fugu Max v2), unverified bare-metal hot-swap lead, and conditional JEPA retrieval/rank monitors. | handoffs/active/routing-program.md |
| K1 | Retain theoretical/pixel-control JEPA world-model papers (LeWM, H-JEPA, Counterfactual World Models) as clean KB background only. | handoffs/active/routing-program.md |

### P1 — Accelerate Zen 5 EPYC Q8_0 verify widths (n=6,7) bit-exactly and fuse qwen4exp attention-gate RMSNorm+SIGMOID under GGML_USE_HIP on MI210.
- **Owner:** `handoffs/active/cpu-decode-roofline-program.md` | **Implementation ref:** `llama.cpp@b50185a54 ggml/src/ggml-cpu/llamafile/sgemm.cpp (0d270f99b), ggml/src/ggml-cuda/norm.cu, src/models/qwen4exp.cpp:1443/1476`
- **Operational change:** Extend gemm4xN tail folding to n=6,7 (CPU-TINYBLAS-N67-TAIL-1) and extend G5 gated RMSNorm + view-read fusion under GGML_USE_HIP (HIP-GATED-RMSNORM-SIGMOID-VIEW-1).
- **Closure / gate basis:** Two high-signal llama.cpp PRs retained (#34844, #34808); #34787 declined (BF16 GDN already native), #34861/#34805/#34310 monitored.

### P2 — Unblock Qwen4-35B-A3B DFlash2 GGUF export, test DFusion/SlotMix richness inside COLAB-DF2-BLOCK16-SWEEP-1 (+1 G4-h capped), and lift SpeCo training/logging hygiene.
- **Owner:** `handoffs/active/colab-training-program.md` | **Implementation ref:** `llama.cpp conversion/qwen.py, conversion/qwen4exp.py, src/models/dflash.cpp:711/1250/1413/1439, handoffs/active/colab-training-program.md`
- **Operational change:** Port #34791 vocab fix (DF2-QWEN4-VOCAB-EXPORT-FIX-1), add +1 G4-h capped DFusion arm + 0 G4-h SpeCo hygiene (COLAB-DF2-DFUSION-AND-SPECO-HYGIENE-1), and prepare experimental SlotMix capture contracts (DF2-SLOTMIX-CAPTURE-CONTRACT-1).
- **Closure / gate basis:** Directly covers operator Colab INF-89 steering (8-17 G4-h total committed; Healing pilot declined at 0 G4-h).

### P3 — Verify whether offloading Qwen4-35B-A3B shard-3 PLE (4.9 GB) to CPU or swapping in Unsloth's Q8_0 PLE table improves VRAM headroom or KLD on live :8070.
- **Owner:** `handoffs/active/quantization-and-low-bit.md` | **Implementation ref:** `epyc-orchestrator live :8070 Qwen4-35B-A3B Q4_K_M launch config (--no-mmap -ngl 99, no -ot); llama.cpp --ple / -ot per_layer_token_embd`
- **Operational change:** Run controlled one-slot A/B of -ot per_layer_token_embd=CPU and --ple Q8_0 table swap gated on full-vocab KLD vs A/A floor and decode tok/s (QWEN4-PLE-OFFLOAD-AND-Q8-AB-1).
- **Closure / gate basis:** Scoped strictly to measured :8070 gap without modifying production flags until KLD + tok/s gate passes.

### P4 — Harden CDNA2 gfx90a static ISA hazard checking and structured manual kernel experiment receipts while keeping the retired AutoKernel loop hard-held.
- **Owner:** `handoffs/active/autokernel-akx-program.md` | **Implementation ref:** `handoffs/active/autokernel-akx-program.md read-only disassembly gate, MegaVerify-HIP contracts, manual kernel receipt schema`
- **Operational change:** Add advisory gfx90a CFG hazard audit grounded in LLVM GCNHazardRecognizer.cpp, offline ISA negative fixtures, and MEAKO manual receipt fields (AKX-GFX90A-HAZARD-AND-RECEIPT-GATE-1).
- **Closure / gate basis:** Consolidates llm.asm #436/#440/#427, LLVM GCNHazardRecognizer.cpp, and MEAKO into one cohesive non-inference gate upgrade.

### P5 — Eliminate cached quantized-activation identity/batch-length hazards, PLE/MTP verify boundary drift, and weak fusion comparators on MI210.
- **Owner:** `handoffs/active/benchmark-suites.md` | **Implementation ref:** `handoffs/active/benchmark-suites.md, handoffs/active/kernel-champion-and-promotion.md Qwen4 HC fusion screen, llama.cpp HIP verify dispatch`
- **Operational change:** Add offline identity/batch-length + PLE/MTP boundary regression corpus (SPEC-CACHE-IDENTITY-AND-PARITY-CORPUS-1) and audit HIP verify weight-decode reuse + fastest-unfused comparator gate (HIP-VERIFY-DEDUP-AND-UNFUSED-GATE-1).
- **Closure / gate basis:** Captures concrete engineering lessons from llm.asm #292/#316 and KernelFuser without porting NVIDIA SASS kernels.

### P6 — Create a frozen, reproducible MI210 HIP PR-derived benchmark corpus for kernel evaluation and upstream contribution verification.
- **Owner:** `handoffs/active/amd-upstream-contribution.md` | **Implementation ref:** `handoffs/active/amd-upstream-contribution.md, merged llama.cpp HIP performance PRs`
- **Operational change:** Mine >=5 merged llama.cpp HIP performance PRs into reproducible MI210 task packages lifting SWE-KERNEL-BENCH packaging and anti-cache rules (AMD-UP-HIP-PR-BENCH-CORPUS-1).
- **Closure / gate basis:** Directly converts SWE-KERNEL-BENCH methodology into AMD/MI210 value without taking NVIDIA runner debt.

### P7 — Screen Lease certified route-reuse and Quest channel-extrema page selection offline on existing QSA score dumps at zero GPU cost.
- **Owner:** `handoffs/active/long-context-program.md` | **Implementation ref:** `src/models/deepseek32.cpp:332-340, QSA-GVR-TOPK-1 LLAMA_QSA_TOPK_SCORE_DUMP captures, handoffs/active/long-context-program.md`
- **Operational change:** Run zero-GPU offline replays for both Lease certified-step fraction (32K/256K/704K; DROP if <30%) and matched-budget Quest page selection (QSA-LEASE-AND-QUEST-OFFLINE-SCREEN-1).
- **Closure / gate basis:** Cleanly pairs Lease (intake-4149) with Stage-2b Quest baseline (intake-4167); Rebase/KV-Cheese stay monitored.

### P8 — Diagnose recurring agent harness failure modes offline on saved orchestrator and UFH traces to guide prescriptive scaffold fixes at zero GPU/Colab cost.
- **Owner:** `handoffs/active/harness-program.md` | **Implementation ref:** `epyc-orchestrator saved trajectory logs, UFH-CLIENT-SPIKE-1 traces, handoffs/active/harness-program.md`
- **Operational change:** Build a zero-GPU offline failure-code trajectory tagger over saved traces (HARNESS-FAILURE-CODE-TAGGER-1) while keeping Qwen4 RL blocked behind HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO.
- **Closure / gate basis:** Captures the immediately usable zero-cost layer of TraceGym while respecting the Qwen4 own-harness RL block.

### M1 — Track low-level upstream kernel PRs (#34861, #34805, #34310) and direct-KFD gfx90a viability without premature porting.
- **Owner:** `handoffs/active/kernel-champion-and-promotion.md` | **Implementation ref:** `llama.cpp ggml-cpu quants.c, ggml-cuda mmq.cu, handoffs/active/kernel-champion-and-promotion.md`
- **Operational change:** No immediate code change; monitor upstream forward-port prerequisites and Zen 5 retests.
- **Closure / gate basis:** Explicitly monitors intake-4125, intake-4129, intake-4134 (direct-KFD leg), and intake-4161 with verified codebase basis.

### M2 — Hold blocked RL/online-drafter recipes (FlashREINFORCE, labs-molt, TraceGym RL, verl-SpeCo#83 ROCm), LSA-CPU Lease replay, Rebase, KV-Cheese, and Unsloth MTP priors until prerequisite gates clear.
- **Owner:** `handoffs/active/colab-training-program.md` | **Implementation ref:** `handoffs/active/colab-training-program.md, handoffs/active/long-context-program.md, src/llama-lsa-cpu.cpp:441-468, src/llama-memory-hybrid.cpp:218-224`
- **Operational change:** No training spend or GPU work; retain verified audit checklists and revisit triggers.
- **Closure / gate basis:** Covers intake-4142 (RL leg), 4148, 4149 (LSA-CPU leg), 4150, 4151, 4153, 4165, 4166 cleanly with 0 G4-h spend.

### M3 — Retain external routing/harness evaluation cues (Sakana Code A/B protocol, Fugu Max v2), unverified bare-metal hot-swap lead, and conditional JEPA retrieval/rank monitors.
- **Owner:** `handoffs/active/routing-program.md` | **Implementation ref:** `handoffs/active/routing-program.md, handoffs/active/harness-program.md, handoffs/active/speech-and-multimodal.md`
- **Operational change:** Record structured monitor triggers; mirror Sakana Code's 3-trial model-fixed A/B discipline in UFH-CLIENT-SPIKE-1 without adopting SakanaCode.
- **Closure / gate basis:** Covers intake-728, 4135, 4140, 4154, 4156, 4158, 4160 cleanly.

### K1 — Retain theoretical/pixel-control JEPA world-model papers (LeWM, H-JEPA, Counterfactual World Models) as clean KB background only.
- **Owner:** `handoffs/active/routing-program.md` | **Implementation ref:** `research/intake_index.yaml (intake-4155, intake-4157, intake-4159)`
- **Operational change:** None (knowledge-only KB entries).
- **Closure / gate basis:** All three entries verified and cleanly archived under knowledge_only.

## Proposed Handoff Boxes (`12` boxes — `7 [non-inference]`, `5 [inference]`)

| # | Packet | Box ID | Lane Tag | Target Handoff |
|---|---|---|---|---|
| 1 | `P1` | **CPU-TINYBLAS-N67-TAIL-1** | `[inference]` | `handoffs/active/cpu-decode-roofline-program.md` |
| 2 | `P1` | **HIP-GATED-RMSNORM-SIGMOID-VIEW-1** | `[inference]` | `handoffs/active/autokernel-loop.md` |
| 3 | `P2` | **DF2-QWEN4-VOCAB-EXPORT-FIX-1** | `[non-inference]` | `handoffs/active/colab-training-program.md` |
| 4 | `P2` | **COLAB-DF2-DFUSION-AND-SPECO-HYGIENE-1** | `[non-inference]` | `handoffs/active/colab-training-program.md` |
| 5 | `P2` | **DF2-SLOTMIX-CAPTURE-CONTRACT-1** | `[inference]` | `handoffs/active/speculative-decoding.md` |
| 6 | `P3` | **QWEN4-PLE-OFFLOAD-AND-Q8-AB-1** | `[inference]` | `handoffs/active/quantization-and-low-bit.md` |
| 7 | `P4` | **AKX-GFX90A-HAZARD-AND-RECEIPT-GATE-1** | `[non-inference]` | `handoffs/active/autokernel-akx-program.md` |
| 8 | `P5` | **SPEC-CACHE-IDENTITY-AND-PARITY-CORPUS-1** | `[non-inference]` | `handoffs/active/benchmark-suites.md` |
| 9 | `P5` | **HIP-VERIFY-DEDUP-AND-UNFUSED-GATE-1** | `[inference]` | `handoffs/active/kernel-champion-and-promotion.md` |
| 10 | `P6` | **AMD-UP-HIP-PR-BENCH-CORPUS-1** | `[non-inference]` | `handoffs/active/amd-upstream-contribution.md` |
| 11 | `P7` | **QSA-LEASE-AND-QUEST-OFFLINE-SCREEN-1** | `[non-inference]` | `handoffs/active/long-context-program.md` |
| 12 | `P8` | **HARNESS-FAILURE-CODE-TAGGER-1** | `[non-inference]` | `handoffs/active/harness-program.md` |

- **handoffs/active/cpu-decode-roofline-program.md**: - [ ] **CPU-TINYBLAS-N67-TAIL-1** [inference] Generalize the fork's `n==5` single-pass `gemm4xN` (`0d270f99b` in `ggml/src/ggml-cpu/llamafile/sgemm.cpp`) to `n=6,7` by folding narrow tail tiles into the same job loop (PR #34844 pattern: tail-free exact-multiple instance, `ALWAYS_INLINE` block); certify bit-exact parity across `Q8_0`/`Q4_0`/`Q5_0`/`IQ4_NL` and paired Zen 5 48T MTP/DFlash verify throughput (GO >=3% verify gain at 0 diff, else DROP).
- **handoffs/active/autokernel-loop.md**: - [ ] **HIP-GATED-RMSNORM-SIGMOID-VIEW-1** [inference] On an experimental branch off v13.1 once the AK-TF2 witness parser clears, extend G5 fused gated RMSNorm (`ggml/src/ggml-cuda/norm.cu`) to `SIGMOID` and add `CONT(view)->SIGMOID->MUL` in-place read for the `qwen4exp`/`qwen3next` attention gate (`src/models/qwen4exp.cpp:1443/1476`) reusing PR #34808's overlap/alias guard under `GGML_USE_HIP`; certify bit-identical logits and paired MI210 prefill speedup.
- **handoffs/active/colab-training-program.md**: - [ ] **DF2-QWEN4-VOCAB-EXPORT-FIX-1** [non-inference] Port llama.cpp PR #34791's shared BPE vocab writer fix (eliminating cross-class `target_cls.set_vocab(self)` zero-arg `super()` `TypeError`) into `llama.cpp` `conversion/qwen.py` (`DFlashModel`) and `conversion/qwen4exp.py`, and smoke-verify Qwen4-35B-A3B draft tokenizer GGUF export before `COLAB-DF2-BLOCK16-SWEEP-1` exports a drafter.
- **handoffs/active/colab-training-program.md**: - [ ] **COLAB-DF2-DFUSION-AND-SPECO-HYGIENE-1** [non-inference] Update the `COLAB-DF2-BLOCK16-SWEEP-1` Phase-1 spec to add one capped `+1 G4-h` matched DFusion/SlotMix feasibility arm for Qwen4-35B-A3B (preserving the vanilla arm and gated on export/load/parity checks before spend; brings total committed Colab INF-89 budget to `8-17 G4-h` pending approval), fold `SpeCo` bounded feature-prefetch and separate `(accepted_tokens, verify_rounds, drafter_version)` logging at `+0 G4-h`, and diff `verl-SpeCo`'s standalone DFlash2 export fixture against our primary Qwen4 trainer (`COLAB-HEALING-KV-MAPS-PILOT-1` explicitly declined at `0 G4-h`).
- **handoffs/active/speculative-decoding.md**: - [ ] **DF2-SLOTMIX-CAPTURE-CONTRACT-1** [inference] Prepare experimental target-graph sparse feature accumulators and distinct post-residual SlotMix tensor/export contracts at `src/models/dflash.cpp:711/1250/1413/1439` preserving Qwen4 `attn_mix` taps and sequence isolation; gate any fused HIP/CPU implementation on reference parity, measured full-cycle capture/injection overhead, and >=+3% paired decode LCB (no production edits).
- **handoffs/active/quantization-and-low-bit.md**: - [ ] **QWEN4-PLE-OFFLOAD-AND-Q8-AB-1** [inference] Audit live `:8070` Qwen4-35B-A3B `Q4_K_M` launch (shard-3 `per_layer_token_embd` 4.9 GB currently GPU-resident via `--no-mmap -ngl 99` with no `-ot`) and run a controlled one-slot paired A/B testing `-ot per_layer_token_embd=CPU` and Unsloth `--ple` `Q8_0` table swap, gated on full-vocab KLD vs A/A floor and paired decode tok/s with `n` (treating Unsloth MTP 0.89/0.68/0.49 as prior only).
- **handoffs/active/autokernel-akx-program.md**: - [ ] **AKX-GFX90A-HAZARD-AND-RECEIPT-GATE-1** [non-inference] Extend the read-only disassembly gate with an advisory CDNA2 `gfx90a` CFG hazard audit (reusing CFG dataflow across fallthrough/branches/backedges, distinguishing `vmcnt`/`lgkmcnt` completion from fixed issue spacing, grounded in LLVM `GCNHazardRecognizer.cpp` `hasGFX90AInsts` MFMA/DGEMM wait-state tables, 5-wait-state VALU->SGPR->VMEM rule, and `gfx90a` DGEMM->VMEM 2-wait-state bug), add offline ISA fixtures (outstanding `s_load` destination overwrite, unsupported-ISA rejection, descriptor byte comparison, NaN failures), and add `MEAKO` structured fields (`direction`, `parent_rev`, `measured_bottleneck`, `counter_availability`, `falsifier`) to bounded manual kernel receipts while preserving `MegaVerify-HIP` separately and keeping the retired AutoKernel loop HARD-HELD.
- **handoffs/active/benchmark-suites.md**: - [ ] **SPEC-CACHE-IDENTITY-AND-PARITY-CORPUS-1** [non-inference] Extend offline speculative/PLE regression fixtures to validate cached quantized-activation source identity AND batch length jointly (adding dim-1024 vs dim-2048 coverage from `llm.asm#316`) plus PLE/MTP boundary checks comparing batch-1 vs verify logits/state, large vs small prefill chunks, and fresh-process long-context repeats before timing.
- **handoffs/active/kernel-champion-and-promotion.md**: - [ ] **HIP-VERIFY-DEDUP-AND-UNFUSED-GATE-1** [inference] Audit live HIP paired/dense verify dispatch on MI210 for any remaining duplicated weight decode or batch-dependent arithmetic order (only extending a proven uncovered quant/shape in a future experimental build after ISA and parity gates), and extend the Qwen4 HC fusion screen with `KernelFuser`'s per-shape fastest-valid-unfused comparator and predeclared headroom/ABBA decision rule.
- **handoffs/active/amd-upstream-contribution.md**: - [ ] **AMD-UP-HIP-PR-BENCH-CORPUS-1** [non-inference] Mine a frozen sample of merged `llama.cpp` HIP performance PRs into reproducible source/gold task packages with infrastructure fingerprints, paired gold-vs-solution validation, and anti-cache/input-isolation checks lifted from `SWE-KERNEL-BENCH` (declining NVIDIA-only `swe-kernel-bench-harness` as a runner; recording all extraction/execution failures and measured regressions honestly).
- **handoffs/active/long-context-program.md**: - [ ] **QSA-LEASE-AND-QUEST-OFFLINE-SCREEN-1** [non-inference] Inside `QSA-GVR-TOPK-1`'s existing `LLAMA_QSA_TOPK_SCORE_DUMP` replay (zero extra GPU), compute BOTH: (a) a Lease certifiable-step metric testing whether the ReLU-weighted Lipschitz envelope over omitted DSA indexer keys (`src/models/deepseek32.cpp:332-340`) stays below the exact k-th score at 32K/256K/704K (file DROP for certified reuse if <30%), and (b) an offline Quest channel-extrema page-selection screen against dense attention and QSA/LSA at matched token/byte budgets with boundary, tail, mask, recall, and output-error controls.
- **handoffs/active/harness-program.md**: - [ ] **HARNESS-FAILURE-CODE-TAGGER-1** [non-inference] Build a zero-GPU offline trajectory tagger reusing `TraceGym`'s failure-code taxonomy (e.g. declaring success without independent check, stale edit, loop stall) over saved `epyc-orchestrator` and `UFH-CLIENT-SPIKE-1` traces to identify prescriptive-scaffold fixes (Qwen4 own-harness RL remains BLOCKED by `HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO -8.00 pp`; 0 Colab G4-h).

## Complete recommendation mapping

| Ledger row | Source or review | Retained recommendation | Terminal plan mapping |
|---|---|---|---|
| D01-A1 | intake-4130 | Port the #34791 converter fix (shared BPE vocab writer; no cross-class target_cls.set_vocab(self) with zero-arg super) into conversion/qwen.py DFlashModel + conversion/qwen4exp.py before COLAB-DF2-BLOCK16-SWEEP-1 needs to export a Qwen4-35B-A3B DFlash2 GGUF; smoke the convert on the target tokenizer only. | P2 / DF2-QWEN4-VOCAB-EXPORT-FIX-1 |
| D01-A2 | intake-4126 | Generalize the fork's n==5 single-pass gemm4xN (0d270f99b) to n=6,7 by folding the narrow tail tile into the same job loop (tail-free instance for exact multiples, ALWAYS_INLINE bloc). Gate as a bit-exact CPU verify-width lever on Q8_0 MTP/DFlash verify at n=6,7 (Zen 5, 48T). | P1 / CPU-TINYBLAS-N67-TAIL-1 |
| D01-A3 | intake-4127 | When AK-TF2 is un-paused (witness parser fixed), extend G5 to the SIGMOID gate and add CONT(view)->SIGMOID->MUL in-place read for the qwen4exp/qwen3next attention gate (qwen4exp.cpp:1443/1476), reusing the PR's overlap/alias guard. | P1 / HIP-GATED-RMSNORM-SIGMOID-VIEW-1 |
| D01-A4 | intake-4129 | Track #34310 + #34805 (expert-contiguous MUL_MAT_ID tiles) as a single upstream forward-port candidate for MI210 MMQ MoE prefill (8 MB L2); do not cherry-pick alone, because the fork has no tile_spec layout. | M1 |
| D01-A5 | intake-4125 | No action unless a CPU role runs Q4_K with --repack 0 or CPU-MoE offload at b2-7; Zen 5 evidence is stale and flat to negative at b<=4. | M1 |
| D01-A6 | intake-4128 | Decline for now: the fork lacks the upstream GDN prologue/conv-state fusions and already runs BF16 GDN state natively; revisit only if a forward-port brings fusion.cu. | decline: fork already runs BF16 GDN state natively and lacks upstream fusion.cu GDN prologue/conv-state fusions |
| D02-A1 | intake-4131 | Add an advisory gfx90a outstanding-memory register-use/overwrite audit to the existing read-only disassembly gate; distinguish vmcnt and lgkmcnt completion from fixed issue spacing. Preserve MegaVerify-HIP as the separate synchronization proof layer. | P4 / AKX-GFX90A-HAZARD-AND-RECEIPT-GATE-1 |
| D02-A2 | intake-4132 | Reuse the existing CFG hazard dataflow and report producer PC, successor PC, register range and rule on fallthrough/branches/backedges; calibrate positive, clean and unsupported fixtures before any blocking promotion. | P4 / AKX-GFX90A-HAZARD-AND-RECEIPT-GATE-1 |
| D02-A3 | intake-4133 | Audit current HIP paired/dense verify dispatch for remaining duplicated weight decode and batch-dependent arithmetic order; extend only a proven uncovered quant/shape in a future experimental version after an ISA and parity gate. | P5 / HIP-VERIFY-DEDUP-AND-UNFUSED-GATE-1 |
| D02-A4 | intake-4133 | Extend PLE/MTP boundary regression inputs to compare batch-one versus verify logits and state, large versus small prefill chunks, and fresh-process long-context repeats; report any unexplained divergence before timing. | P5 / SPEC-CACHE-IDENTITY-AND-PARITY-CORPUS-1 |
| D02-A5 | intake-4134 | Extend offline ISA fixtures with an outstanding s_load destination overwritten by a temporary, unsupported-ISA rejection, descriptor byte comparison and NaN failures, using existing retargeter/resource-audit tooling. | P4 / AKX-GFX90A-HAZARD-AND-RECEIPT-GATE-1 |
| D02-A6 | intake-4134 | Monitor direct-KFD integration: if a concrete runtime-free gfx90a consumer is selected, first estimate wave64 ABI/encoding, VM fence compatibility, multi-GPU ordinal mapping and bounded failure handling; then run a CPU encoding gate before GPU queue smoke. | M1 |
| D02-A7 | intake-4135 | Retain the signed diagnostics, independent candidate bank and local test-before-activation pattern as an unverified lead; obtain the primary recording plus commit and full failing/passing vectors before an orchestrator repair replay. | M3 |
| D03-A1 | intake-4136 | Add a direction, parent revision, measured bottleneck, counter availability and falsifier to bounded manual kernel experiment receipts; do not launch the held loop. | P4 / AKX-GFX90A-HAZARD-AND-RECEIPT-GATE-1 |
| D03-A2 | intake-4137 | Extend the existing Qwen4 HC fusion screen proposal with a per-shape fastest valid unfused comparator and a predeclared headroom/ABBA decision; preserve the default-arm and correctness gates. | P5 / HIP-VERIFY-DEDUP-AND-UNFUSED-GATE-1 |
| D03-A3 | intake-4138 | Mine a frozen sample of merged llama.cpp HIP performance PRs into source/gold tasks with source revisions, tests and reproducible MI210 measurements; count extraction and execution failures. | P6 / AMD-UP-HIP-PR-BENCH-CORPUS-1 |
| D03-A4 | intake-4139 | Reuse task packaging and infrastructure fingerprints for the HIP corpus; independently validate source and gold per shape and retain all failures and measured regressions. | P6 / AMD-UP-HIP-PR-BENCH-CORPUS-1 |
| D04-A1 | intake-4142 | Record failure-contract synthesis as a candidate for Qwen4 own-harness RL once HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO is resolved; reuse the verifier-only reward and minimal informational-mutation idea, but do not spend Colab G4-h (paper used 1,455 H200-h). | M2 |
| D04-A2 | intake-4142 | Cheaply reuse the failure-code taxonomy (e.g. declaring success without independent check) offline: tag existing orchestrator/UFH-CLIENT-SPIKE trajectories with failure codes to find prescriptive-scaffold fixes; zero GPU. | P8 / HARNESS-FAILURE-CODE-TAGGER-1 |
| D04-A3 | intake-4140 | Mirror the model-fixed harness A/B protocol (same model, three trials/task, cost from recorded tokens) in the OpenCode-vs-Pi UFH-CLIENT-SPIKE-1 decision; treat vendor margins of 0.1-3 pts as noise. | M3 |
| D04-A4 | intake-4140 | Mid-response provider re-routing and cost-progressive reward staging are design cues for the routing controller; no cloud-model dependency fits the local-only stack, so only log as a pattern under routing. | M3 |
| D04-A5 | intake-4141 | Do not adopt SakanaCode as an outer shell (OpenCode GO primary, Pi fallback; its OpenAI-compatible endpoint support is unconfirmed in anchored text). Lift only the typed ModelBeforeCall/AfterResponse/ShortCircuit middleware vocabulary and Landlock doctor check as design references. | decline: OpenCode is GO primary and Pi fallback; SakanaCode OpenAI-compatible endpoint is unconfirmed in anchored text; middleware vocabulary retained as reference only |
| D04-A6 | intake-4143 | No action: GUI computer-use VLA is outside the coding/orchestration roles; any speech/multimodal interlocutor work should only note the planner-plus-0.8B-actuator split. | decline: Dexter-1 0.8B desktop GUI computer-use VLA is outside local coding/orchestration roles |
| D04-A7 | intake-4144 | No action: MCP plugin and platform adapters target desktop GUI control; no Wayland/X11 computer-use lane exists in the stack. Re-check only if a GUI-agent role is scoped. | decline: Steelman-Labs/dexter desktop GUI MCP adapters have no Wayland/X11 computer-use lane in stack |
| D04-A8 | intake-728 | Re-encounter: Fugu now lists Fugu, Ultra, Max, Cyber behind one OpenAI-compatible API on TRINITY/Conductor; Max v2 (intake-4140) adds multi-stage cost-progressive RL and mid-response re-routing. Update the KB entry with v2 pricing ($1.0/$4.5/$0.1 per 1M) and keep as external routing reference; no local adoption since it needs cloud worker pools. | M3 |
| D05-A1 | intake-4145 | Propose one additional capped 1 G4-h matched DFusion/SlotMix feasibility arm within COLAB-DF2-BLOCK16-SWEEP-1, targeting Qwen4-35B-A3B only after explicit budget approval. Preserve the vanilla arm; require export/load/parity gates before spend and local full-vocab KLD plus paired MI210/Zen 5 throughput before any adoption. | P2 / COLAB-DF2-DFUSION-AND-SPECO-HYGIENE-1 |
| D05-A2 | intake-4145 | Prepare experimental target-graph sparse accumulators and distinct post-residual SlotMix tensor/export contracts at dflash.cpp:711/1250/1413/1439, preserving Qwen4 attn_mix taps and sequence isolation. Gate any fused HIP/CPU implementation on reference parity, measured full-cycle capture/injection cost and +3% paired decode lower confidence bound; do not patch production. | P2 / DF2-SLOTMIX-CAPTURE-CONTRACT-1 |
| D05-A3 | intake-4146 | Reuse bounded feature references/prefetch and record accepted tokens, verification rounds and drafter version separately in the fixed-target Colab training evaluation; acceptance fraction alone is not SpeCo acceptance length. Keep online freeze/Bubble Time integration behind an authorized RL run with measured idle windows, complete quota/publication accounting and a static-drafter control. | P2 / COLAB-DF2-DFUSION-AND-SPECO-HYGIENE-1 |
| D05-A4 | intake-4147 | Use the supplied standalone DFlash2 example/tree as a component shortlist, then inspect pinned trainer/export/compatibility implementation and MI355X PR 83 before integration. Keep the existing Qwen4 trainer primary; compare saved-feature loading and export on frozen fixtures before proposing any engine replacement or local training. | P2 / COLAB-DF2-DFUSION-AND-SPECO-HYGIENE-1 |
| D05-A5 | intake-4148 | Preserve the complete FlashREINFORCE recipe as a future controlled comparator, with stored actual behavior probabilities, trajectory masks, sample-mean reduction and failure/truncation/tool-call denominators. Qwen4 own-harness RL remains BLOCKED by HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO (-8.00 pp); no training/spend/active task is authorized by this source. | M2 |
| D06-A1 | intake-4149 | Inside QSA-GVR-TOPK-1's existing score-dump replay (LLAMA_QSA_TOPK_SCORE_DUMP, zero extra GPU), add a Lease-style certifiable-step metric: per step, test whether envelope max_j(s_τ(j)+r_t·\|\|k_j\|\|) over omitted keys stays below the exact k-th score, using a ReLU-weighted Lipschitz bound for the DSA indexer (deepseek32.cpp:332-340). Report certified-step fraction at 32K/256K/704K; if <30% (expected given 0.55-0.60 overlap), file DROP for certified reuse. | P7 / QSA-LEASE-AND-QUEST-OFFLINE-SCREEN-1 |
| D06-A2 | intake-4149 | LSA-CPU decode_score_op (src/llama-lsa-cpu.cpp:441-468) rescans every bf16 index key with a linear score each step; run the same certified-fraction replay on LSA-CPU dumps when LSA-COVERAGE-PROXY-SCREEN-1 recaptures head-level dumps; no separate box. Lease is orthogonal to the coverage proxy (it certifies top-k, not attention mass), so keep it out of LSA-COVERAGE-PROXY-SCREEN-1's GO criteria. | M2 |
| D06-A3 | intake-4150 | No independent action; Rebase's multi-reference rebasing only matters if D06-A1 shows a material certified fraction. Its prefill-score bootstrap for batch joins is the relevant pattern for multi-row MTP/DFlash2 verify rows. | M2 |
| D06-A4 | intake-4151 | Monitor for code release and a verified HTML version; do not open a box. Any port needs attention-only mid-range seq_rm on hybrid memory (llama-memory-hybrid.cpp:218-224 currently fails these) plus a trained controller. | M2 |
| D06-A5 | intake-3881 | Do not create COLAB-HEALING-KV-MAPS-PILOT-1: intake-3881 is still 2612.15818v1, with no new data, a 1.6-2.3x decode slowdown, and 268 MB of maps; its healing objective already rides inside the COLAB-PHOTON-KV-COMPRESSOR-27B-1 smoke via COLAB-PHOTON-DISTILL-OBJECTIVE-PREP-1 [x]. Keep it behind PHOTON (0 new G4-h). | decline: intake-3881 remains 2612.15818v1 with 1.6-2.3x decode slowdown and 268 MB maps; healing distillation already rides inside the queued Photon 27B KV compressor smoke at 0 new G4-h |
| D07-A1 | intake-4152 | Audit the live :8070 Qwen4 launch: Q4_K_M ships its own table (shard 3, 4.9 GB) with --no-mmap -ngl 99 and no -ot; test -ot per_layer_token_embd=CPU and --ple Q8_0 table in a one-slot A/B, gated on KLD vs A/A floor and decode tok/s with n. | P3 / QWEN4-PLE-OFFLOAD-AND-Q8-AB-1 |
| D07-A2 | intake-4153 | Treat Unsloth MTP acceptance (0.89/0.68/0.49) as a prior only; measure alpha on our fork before sizing n-max, per alpha-before-specdec rule. | M2 |
| D08-A1 | intake-4154 | Monitor cross-modal retrieval: revisit if paired scene views and a reproducible pretrained checkpoint become available; compare against existing CLIP retrieval on held-out image-text queries. | M3 |
| D08-A2 | intake-4155 | Keep the pixel/action world-model training recipe as background; revisit if a visual control workload and action trajectories become available. | K1 |
| D08-A3 | intake-4156 | Monitor for a supported video encoder and an actual video retrieval workload; token dropping is a training method, not a serving speed claim. | M3 |
| D08-A4 | intake-4157 | Retain as background for a future action-conditioned visual planner; simulated control gains do not establish an LLM routing improvement. | K1 |
| D08-A5 | intake-4158 | Monitor if JEPA representation training is commissioned: measure encoder variation and effective rank as well as projector output before considering SADL. | M3 |
| D08-A6 | intake-4159 | Keep the identifiability warning as background for routing evaluations; shared-disturbance assumptions are unverified for request traffic. | K1 |
| D08-A7 | intake-4160 | Monitor for an action-conditioned planner with recorded transitions; graph connectivity and edge costs need domain-specific validation before transfer. | M3 |
| W1A-A1 | intake-4161 | Do not port cp.async pipeline (gfx90a lacks it). Borrow only expert-ordered tile scheduling + mean-tokens/expert width dispatch as an A/B against W32W gfx90a MUL_MAT_ID prefill; gate on futility look. | M1 |
| W1A-A2 | intake-4162 | Use hasGFX90AInsts MFMA/DGEMM wait-state tables and the gfx90a DGEMM->VMEM 2-wait-state bug as ground truth for any hand-written gfx90a asm; add as an advisory rule candidate to the wave64 static gate. | P4 / AKX-GFX90A-HAZARD-AND-RECEIPT-GATE-1 |
| W1A-A3 | intake-4163 | Add a regression check: any cached quantized activation copy must be validated by source identity AND batch length; add a dim-dependent (1024 vs 2048) case to the corpus. | P5 / SPEC-CACHE-IDENTITY-AND-PARITY-CORPUS-1 |
| W1A-A4 | intake-4164 | Decline as a runner (NVIDIA-only); lift only the paired gold-vs-solution design and anti-cache/input-isolation tests into the MI210 kernel gate. | decline: NVIDIA-only CUDA 13 runner is non-portable to gfx90a; paired gold-vs-solution and anti-cache/input-isolation patterns are lifted separately into the MI210 HIP PR benchmark corpus |
| W1B-A1 | intake-4165 | Add sampled-versus-greedy distribution checks to a future ROCm drafter co-training port; record visibility, IPC memory and collect/train/publish revisions. Compare trained and frozen with matched seeds and end-to-end cost. | M2 |
| W1B-A2 | intake-4166 | When the local RL pilot gate clears, audit actual behavior logprobs, assistant-token masks and MoE route replay on fixed trajectories before any training; repository landing page alone does not establish those contracts. | M2 |
| W1B-A3 | intake-4167 | Screen Quest extrema page selection offline on frozen full-key/query captures against dense attention and existing QSA/LSA selections at matched token and byte budgets; include boundary, tail, mask, recall and output-error controls and held-out traces. | P7 / QSA-LEASE-AND-QUEST-OFFLINE-SCREEN-1 |

## Stage-3 filing payload

```json
{
  "format_version": 2,
  "entry_updates": [
    {
      "id": "intake-728",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/routing-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M3 records 2026-12-16 re-encounter on sakana.ai/fugu/ (Fugu Max v2 multi-stage cost-progressive RL & mid-response provider re-routing; external cloud reference only)."
      ]
    },
    {
      "id": "intake-3881",
      "integration_disposition": "declined",
      "handoffs_updated": [
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "2026-12-16 re-encounter (arXiv:2612.15818v1 unchanged): declined standalone COLAB-HEALING-KV-MAPS-PILOT-1 (0 new G4-h); healing distillation already rides inside COLAB-PHOTON-KV-COMPRESSOR-27B-1."
      ]
    },
    {
      "id": "intake-4125",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/cpu-decode-roofline-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M1 monitors llama.cpp #34861 AVX-512 VNNI+VBMI q4_K_q8_K; fork runs --repack ON by default and Zen 5 PR numbers are stale/flat at b<=4."
      ]
    },
    {
      "id": "intake-4126",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/cpu-decode-roofline-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 / CPU-TINYBLAS-N67-TAIL-1 extends our existing n==5 single-pass gemm4xN (0d270f99b) to n=6,7 for bit-exact Zen 5 Q8_0 verify."
      ]
    },
    {
      "id": "intake-4127",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-loop.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 / HIP-GATED-RMSNORM-SIGMOID-VIEW-1 extends G5 gated RMSNorm to SIGMOID + in-place CONT(view)->SIGMOID->MUL for qwen4exp under GGML_USE_HIP."
      ]
    },
    {
      "id": "intake-4128",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Declined: fork already runs BF16 GDN state natively and lacks upstream fusion.cu GDN prologue/conv-state fusions."
      ]
    },
    {
      "id": "intake-4129",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M1 tracks #34805 expert-ordered MUL_MAT_ID tiles alongside prerequisite #34310 (intake-4161); fork has no tile_spec layout."
      ]
    },
    {
      "id": "intake-4130",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 / DF2-QWEN4-VOCAB-EXPORT-FIX-1 ports PR #34791 shared BPE vocab writer fix before COLAB-DF2-BLOCK16-SWEEP-1 exports a Qwen4 DFlash2 GGUF."
      ]
    },
    {
      "id": "intake-4131",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / AKX-GFX90A-HAZARD-AND-RECEIPT-GATE-1 translates SM86 scoreboard-early-wait hazards into advisory CDNA2 gfx90a vmcnt/lgkmcnt wait-state checks."
      ]
    },
    {
      "id": "intake-4132",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / AKX-GFX90A-HAZARD-AND-RECEIPT-GATE-1 reuses CFG hazard dataflow reporting producer/successor PC, register range, and rule across branches/backedges."
      ]
    },
    {
      "id": "intake-4133",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/benchmark-suites.md",
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 / SPEC-CACHE-IDENTITY-AND-PARITY-CORPUS-1 and HIP-VERIFY-DEDUP-AND-UNFUSED-GATE-1 cover PLE/MTP parity boundaries and HIP verify weight-decode audit."
      ]
    },
    {
      "id": "intake-4134",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md",
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / AKX-GFX90A-HAZARD-AND-RECEIPT-GATE-1 adds offline ISA negative fixtures; M1 monitors direct-KFD integration for gfx90a."
      ]
    },
    {
      "id": "intake-4135",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/thesis-experiment-orchestrator-vs-strongest-model.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M3 retains unverified inline bare-metal UEFI swarm showcase (stage1-unverified, no quantitative transfer) as a signed-diagnostics/hot-swap pattern lead."
      ]
    },
    {
      "id": "intake-4136",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / AKX-GFX90A-HAZARD-AND-RECEIPT-GATE-1 lifts MEAKO structured decision fields into bounded manual kernel receipts while keeping AutoKernel loop held."
      ]
    },
    {
      "id": "intake-4137",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 / HIP-VERIFY-DEDUP-AND-UNFUSED-GATE-1 adds KernelFuser's per-shape fastest-valid-unfused comparator and predeclared headroom/ABBA gate to Qwen4 HC screen."
      ]
    },
    {
      "id": "intake-4138",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/amd-upstream-contribution.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P6 / AMD-UP-HIP-PR-BENCH-CORPUS-1 mines merged llama.cpp HIP performance PRs into reproducible MI210 source/gold benchmark tasks."
      ]
    },
    {
      "id": "intake-4139",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/amd-upstream-contribution.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P6 / AMD-UP-HIP-PR-BENCH-CORPUS-1 adapts IBM/swe-kernel-bench task packaging and infrastructure fingerprints for MI210 HIP PRs."
      ]
    },
    {
      "id": "intake-4140",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/harness-program.md",
        "handoffs/active/routing-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M3 retains Sakana Code's model-fixed 3-trial/task harness A/B protocol and Fugu Max v2 cost-progressive routing cues as design references."
      ]
    },
    {
      "id": "intake-4141",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Declined as outer shell (OpenCode primary, Pi fallback; OpenAI endpoint unconfirmed in anchored text); typed middleware vocabulary noted only as reference."
      ]
    },
    {
      "id": "intake-4142",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md",
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P8 / HARNESS-FAILURE-CODE-TAGGER-1 lifts TraceGym's failure-code taxonomy offline at 0 GPU; M2 holds failure-contract RL behind Qwen4 RL NO_GO."
      ]
    },
    {
      "id": "intake-4143",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Declined: Dexter-1 0.8B desktop GUI computer-use VLA is outside local coding/orchestration stack roles."
      ]
    },
    {
      "id": "intake-4144",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Declined: Steelman-Labs/dexter desktop GUI MCP adapters have no Wayland/X11 computer-use lane in the stack."
      ]
    },
    {
      "id": "intake-4145",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/colab-training-program.md",
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 / COLAB-DF2-DFUSION-AND-SPECO-HYGIENE-1 (+1 G4-h capped arm pending approval) and DF2-SLOTMIX-CAPTURE-CONTRACT-1 evaluate DFusion/SlotMix for Qwen4 DFlash2."
      ]
    },
    {
      "id": "intake-4146",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 / COLAB-DF2-DFUSION-AND-SPECO-HYGIENE-1 adopts SpeCo bounded feature-prefetch and separate (accepted_tokens, verify_rounds, drafter_version) logging at 0 added G4-h."
      ]
    },
    {
      "id": "intake-4147",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 / COLAB-DF2-DFUSION-AND-SPECO-HYGIENE-1 diffs verl-SpeCo's standalone DFlash2 export fixture against our primary Qwen4 trainer."
      ]
    },
    {
      "id": "intake-4148",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M2 preserves FlashREINFORCE recipe (stored actual behavior logprobs, trajectory masks, sample-mean reduction) behind HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO (-8.00 pp)."
      ]
    },
    {
      "id": "intake-4149",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P7 / QSA-LEASE-AND-QUEST-OFFLINE-SCREEN-1 adds zero-GPU Lease certified-step fraction replay on QSA-GVR-TOPK-1 score dumps (M2 queues LSA-CPU dump check)."
      ]
    },
    {
      "id": "intake-4150",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M2 monitors Rebase multi-reference rebasing and prefill-score batch-join bootstrap pending D06-A1 Lease certified-fraction results."
      ]
    },
    {
      "id": "intake-4151",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M2 monitors KV-Cheese (stage1-unverified, HTML 404, no code) until code release and hybrid attention-only mid-range seq_rm support."
      ]
    },
    {
      "id": "intake-4152",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 / QWEN4-PLE-OFFLOAD-AND-Q8-AB-1 runs a controlled one-slot A/B of -ot per_layer_token_embd=CPU and --ple Q8_0 table swap on live :8070 Qwen4-35B-A3B."
      ]
    },
    {
      "id": "intake-4153",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M2 treats Unsloth Qwen4 guide MTP acceptance rates as a prior only per alpha-before-specdec rule; engram offload tested under P3."
      ]
    },
    {
      "id": "intake-4154",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/speech-and-multimodal.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M3 monitors Platonic Representation Hypothesis cross-modal retrieval if paired scene views and reproducible checkpoints arrive."
      ]
    },
    {
      "id": "intake-4155",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K1 retains LeWorldModel pixel/action world-model training recipe as background (no visual control workload)."
      ]
    },
    {
      "id": "intake-4156",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/speech-and-multimodal.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M3 monitors LeVJEPA video pretraining token dropping if a supported video encoder and retrieval workload are scoped."
      ]
    },
    {
      "id": "intake-4157",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K1 retains H-JEPA hierarchical visual world model as background (simulated control does not transfer to LLM routing)."
      ]
    },
    {
      "id": "intake-4158",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/routing-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M3 retains SADL encoder-rank/variance diagnostic as a monitor if JEPA representation training is ever commissioned."
      ]
    },
    {
      "id": "intake-4159",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K1 retains Counterfactual World Models identifiability warning as background for routing evaluation design."
      ]
    },
    {
      "id": "intake-4160",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/routing-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M3 monitors Graph-JEPA action-conditioned planning if a recorded-transition planner workload is scoped."
      ]
    },
    {
      "id": "intake-4161",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M1 records llama.cpp #34310 (Stage-2b expansion): CUDA cp.async pipeline does not port to gfx90a; only expert-ordered tile scheduling concept retained alongside #34805."
      ]
    },
    {
      "id": "intake-4162",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / AKX-GFX90A-HAZARD-AND-RECEIPT-GATE-1 uses LLVM GCNHazardRecognizer.cpp hasGFX90AInsts MFMA/DGEMM wait-state tables and DGEMM->VMEM 2-wait-state bug as ground truth."
      ]
    },
    {
      "id": "intake-4163",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/benchmark-suites.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 / SPEC-CACHE-IDENTITY-AND-PARITY-CORPUS-1 adds llm.asm#316 joint cached-activation source-identity + batch-length regression tests (dim-1024 vs dim-2048)."
      ]
    },
    {
      "id": "intake-4164",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Declined as runner (NVIDIA-only CUDA-13 harness); paired gold-vs-solution and anti-cache/input-isolation patterns lifted via P6 / AMD-UP-HIP-PR-BENCH-CORPUS-1."
      ]
    },
    {
      "id": "intake-4165",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M2 records verl-SpeCo#83 ROCm/MI355X co-training assumptions (sampled-vs-greedy verification check) for any future ROCm drafter co-training port."
      ]
    },
    {
      "id": "intake-4166",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M2 records NVIDIA-NeMo/labs-molt audit checklist (behavior logprobs, assistant masks, MoE route replay) behind the blocked local RL pilot gate."
      ]
    },
    {
      "id": "intake-4167",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P7 / QSA-LEASE-AND-QUEST-OFFLINE-SCREEN-1 adds Quest channel-extrema page selection as a matched-budget offline baseline alongside Lease and QSA/LSA."
      ]
    }
  ],
  "opportunity_reviews": {
    "P1": {
      "project_objective": "Accelerate Zen 5 EPYC Q8_0 verify widths (n=6,7) bit-exactly and fuse qwen4exp attention-gate RMSNorm+SIGMOID under GGML_USE_HIP on MI210.",
      "implementation_ref": "llama.cpp@b50185a54 ggml/src/ggml-cpu/llamafile/sgemm.cpp (0d270f99b), ggml/src/ggml-cuda/norm.cu, src/models/qwen4exp.cpp:1443/1476",
      "gap": "Fork's single-pass gemm4xN covers n==5 only (missing n=6,7 verify widths) and G5 gated RMSNorm does not cover SIGMOID or CONT(view)->SIGMOID->MUL in-place reads.",
      "operational_change": "Extend gemm4xN tail folding to n=6,7 (CPU-TINYBLAS-N67-TAIL-1) and extend G5 gated RMSNorm + view-read fusion under GGML_USE_HIP (HIP-GATED-RMSNORM-SIGMOID-VIEW-1).",
      "benefit_direction": "Bit-exact Zen 5 Q8_0 verify speedup at n=6,7 and reduced MI210 qwen4exp prefill launch/memory traffic.",
      "owner": "handoffs/active/cpu-decode-roofline-program.md",
      "execution_conditions": "S2 Zen 5 48T parity+timing gate for tinyBLAS; S1 MI210 experimental branch after AK-TF2 witness parser clears for G5 SIGMOID.",
      "closure_basis": "Two high-signal llama.cpp PRs retained (#34844, #34808); #34787 declined (BF16 GDN already native), #34861/#34805/#34310 monitored."
    },
    "P2": {
      "project_objective": "Unblock Qwen4-35B-A3B DFlash2 GGUF export, test DFusion/SlotMix richness inside COLAB-DF2-BLOCK16-SWEEP-1 (+1 G4-h capped), and lift SpeCo training/logging hygiene.",
      "implementation_ref": "llama.cpp conversion/qwen.py, conversion/qwen4exp.py, src/models/dflash.cpp:711/1250/1413/1439, handoffs/active/colab-training-program.md",
      "gap": "DFlashModel draft vocab export hits cross-class super() TypeError (#34791); COLAB-DF2-BLOCK16-SWEEP-1 tests only vanilla features without a matched DFusion/SlotMix arm or SpeCo separate round/version telemetry.",
      "operational_change": "Port #34791 vocab fix (DF2-QWEN4-VOCAB-EXPORT-FIX-1), add +1 G4-h capped DFusion arm + 0 G4-h SpeCo hygiene (COLAB-DF2-DFUSION-AND-SPECO-HYGIENE-1), and prepare experimental SlotMix capture contracts (DF2-SLOTMIX-CAPTURE-CONTRACT-1).",
      "benefit_direction": "Reliable Qwen4 DFlash2 GGUF export and higher draft acceptance length without touching production until KLD + >=+3% LCB gates pass.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "Non-inference converter/spec prep runs immediately; +1 G4-h Colab arm executes only after operator budget approval.",
      "closure_basis": "Directly covers operator Colab INF-89 steering (8-17 G4-h total committed; Healing pilot declined at 0 G4-h)."
    },
    "P3": {
      "project_objective": "Verify whether offloading Qwen4-35B-A3B shard-3 PLE (4.9 GB) to CPU or swapping in Unsloth's Q8_0 PLE table improves VRAM headroom or KLD on live :8070.",
      "implementation_ref": "epyc-orchestrator live :8070 Qwen4-35B-A3B Q4_K_M launch config (--no-mmap -ngl 99, no -ot); llama.cpp --ple / -ot per_layer_token_embd",
      "gap": "Live :8070 keeps the 4.9 GB shard-3 PLE table resident on MI210 HBM with no measured A/B of CPU offload or Q8_0 PLE precision swap.",
      "operational_change": "Run controlled one-slot A/B of -ot per_layer_token_embd=CPU and --ple Q8_0 table swap gated on full-vocab KLD vs A/A floor and decode tok/s (QWEN4-PLE-OFFLOAD-AND-Q8-AB-1).",
      "benefit_direction": "Potential ~4.9 GiB MI210 VRAM recovery or measurable PLE KLD improvement with zero guesswork.",
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "execution_conditions": "Single-slot MI210 measurement on S1; Unsloth MTP acceptance priors stay subject to local alpha measurement.",
      "closure_basis": "Scoped strictly to measured :8070 gap without modifying production flags until KLD + tok/s gate passes."
    },
    "P4": {
      "project_objective": "Harden CDNA2 gfx90a static ISA hazard checking and structured manual kernel experiment receipts while keeping the retired AutoKernel loop hard-held.",
      "implementation_ref": "handoffs/active/autokernel-akx-program.md read-only disassembly gate, MegaVerify-HIP contracts, manual kernel receipt schema",
      "gap": "Existing disassembly gate lacks LLVM-verified gfx90a MFMA/DGEMM wait-state and VALU->SGPR->VMEM/DGEMM->VMEM hazard rules, negative s_load/NaN ISA fixtures, and MEAKO direction/bottleneck/falsifier receipt fields.",
      "operational_change": "Add advisory gfx90a CFG hazard audit grounded in LLVM GCNHazardRecognizer.cpp, offline ISA negative fixtures, and MEAKO manual receipt fields (AKX-GFX90A-HAZARD-AND-RECEIPT-GATE-1).",
      "benefit_direction": "Earlier detection of CDNA2 wait-state/nondeterminism bugs and cleaner manual kernel forensics at zero GPU cost.",
      "owner": "handoffs/active/autokernel-akx-program.md",
      "execution_conditions": "Non-inference offline Python/pytest work on S3; MegaVerify-HIP remains separate and AutoKernel loop stays retired.",
      "closure_basis": "Consolidates llm.asm #436/#440/#427, LLVM GCNHazardRecognizer.cpp, and MEAKO into one cohesive non-inference gate upgrade."
    },
    "P5": {
      "project_objective": "Eliminate cached quantized-activation identity/batch-length hazards, PLE/MTP verify boundary drift, and weak fusion comparators on MI210.",
      "implementation_ref": "handoffs/active/benchmark-suites.md, handoffs/active/kernel-champion-and-promotion.md Qwen4 HC fusion screen, llama.cpp HIP verify dispatch",
      "gap": "Offline corpus lacks joint (source_identity, batch_length) dim-1024/2048 checks and PLE/MTP chunk-invariance tests; Qwen4 HC fusion screen lacks KernelFuser's per-shape fastest-valid-unfused comparator.",
      "operational_change": "Add offline identity/batch-length + PLE/MTP boundary regression corpus (SPEC-CACHE-IDENTITY-AND-PARITY-CORPUS-1) and audit HIP verify weight-decode reuse + fastest-unfused comparator gate (HIP-VERIFY-DEDUP-AND-UNFUSED-GATE-1).",
      "benefit_direction": "Prevents silent verify nondeterminism and false fusion promotions against suboptimal unfused baselines.",
      "owner": "handoffs/active/benchmark-suites.md",
      "execution_conditions": "Corpus work is non-inference; HIP verify dispatch audit + HC screen runs on S1 MI210 experimental lane.",
      "closure_basis": "Captures concrete engineering lessons from llm.asm #292/#316 and KernelFuser without porting NVIDIA SASS kernels."
    },
    "P6": {
      "project_objective": "Create a frozen, reproducible MI210 HIP PR-derived benchmark corpus for kernel evaluation and upstream contribution verification.",
      "implementation_ref": "handoffs/active/amd-upstream-contribution.md, merged llama.cpp HIP performance PRs",
      "gap": "No frozen source/gold task corpus mined from merged llama.cpp HIP PRs with infrastructure fingerprints and anti-cache/input-isolation checks.",
      "operational_change": "Mine >=5 merged llama.cpp HIP performance PRs into reproducible MI210 task packages lifting SWE-KERNEL-BENCH packaging and anti-cache rules (AMD-UP-HIP-PR-BENCH-CORPUS-1).",
      "benefit_direction": "Objective, contamination-resistant MI210 HIP regression and contribution corpus with honest failure accounting.",
      "owner": "handoffs/active/amd-upstream-contribution.md",
      "execution_conditions": "Non-inference corpus mining + validator packaging; NVIDIA-only swe-kernel-bench-harness declined as a runner.",
      "closure_basis": "Directly converts SWE-KERNEL-BENCH methodology into AMD/MI210 value without taking NVIDIA runner debt."
    },
    "P7": {
      "project_objective": "Screen Lease certified route-reuse and Quest channel-extrema page selection offline on existing QSA score dumps at zero GPU cost.",
      "implementation_ref": "src/models/deepseek32.cpp:332-340, QSA-GVR-TOPK-1 LLAMA_QSA_TOPK_SCORE_DUMP captures, handoffs/active/long-context-program.md",
      "gap": "Unknown whether QSA/DSA indexer routes satisfy Lease's Lipschitz certification (>=30% certified steps) or how Quest channel-extrema bounds compare to QSA/LSA at matched budgets.",
      "operational_change": "Run zero-GPU offline replays for both Lease certified-step fraction (32K/256K/704K; DROP if <30%) and matched-budget Quest page selection (QSA-LEASE-AND-QUEST-OFFLINE-SCREEN-1).",
      "benefit_direction": "Cheaply gates certified route-reuse and training-free extrema bounds before investing any GPU kernel engineering.",
      "owner": "handoffs/active/long-context-program.md",
      "execution_conditions": "Zero-GPU offline Python replay on S3 using existing QSA-GVR-TOPK-1 score dumps.",
      "closure_basis": "Cleanly pairs Lease (intake-4149) with Stage-2b Quest baseline (intake-4167); Rebase/KV-Cheese stay monitored."
    },
    "P8": {
      "project_objective": "Diagnose recurring agent harness failure modes offline on saved orchestrator and UFH traces to guide prescriptive scaffold fixes at zero GPU/Colab cost.",
      "implementation_ref": "epyc-orchestrator saved trajectory logs, UFH-CLIENT-SPIKE-1 traces, handoffs/active/harness-program.md",
      "gap": "Saved orchestrator/UFH traces are not systematically tagged with TraceGym-style semantic failure codes (e.g. premature success declaration without verification).",
      "operational_change": "Build a zero-GPU offline failure-code trajectory tagger over saved traces (HARNESS-FAILURE-CODE-TAGGER-1) while keeping Qwen4 RL blocked behind HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO.",
      "benefit_direction": "High-leverage scaffold hardening with zero GPU or Colab budget spend.",
      "owner": "handoffs/active/harness-program.md",
      "execution_conditions": "Non-inference offline Python + pytest on S3.",
      "closure_basis": "Captures the immediately usable zero-cost layer of TraceGym while respecting the Qwen4 own-harness RL block."
    },
    "M1": {
      "project_objective": "Track low-level upstream kernel PRs (#34861, #34805, #34310) and direct-KFD gfx90a viability without premature porting.",
      "implementation_ref": "llama.cpp ggml-cpu quants.c, ggml-cuda mmq.cu, handoffs/active/kernel-champion-and-promotion.md",
      "gap": "Fork runs --repack ON (bypassing #34861), lacks #34310 tile_spec (and gfx90a lacks cp.async), and has no runtime-free KFD consumer.",
      "operational_change": "No immediate code change; monitor upstream forward-port prerequisites and Zen 5 retests.",
      "benefit_direction": "Avoids wasted port effort on mismatched layouts while preserving clear revisit triggers.",
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "execution_conditions": "Revisit only if a CPU lane uses --repack 0 / -cmoe, an upstream rebase brings tile_spec, or a direct-KFD gfx90a consumer is scoped.",
      "closure_basis": "Explicitly monitors intake-4125, intake-4129, intake-4134 (direct-KFD leg), and intake-4161 with verified codebase basis."
    },
    "M2": {
      "project_objective": "Hold blocked RL/online-drafter recipes (FlashREINFORCE, labs-molt, TraceGym RL, verl-SpeCo#83 ROCm), LSA-CPU Lease replay, Rebase, KV-Cheese, and Unsloth MTP priors until prerequisite gates clear.",
      "implementation_ref": "handoffs/active/colab-training-program.md, handoffs/active/long-context-program.md, src/llama-lsa-cpu.cpp:441-468, src/llama-memory-hybrid.cpp:218-224",
      "gap": "Qwen4 own-harness RL is blocked (-8.00 pp NO_GO); KV-Cheese lacks code and verified HTML; Rebase/LSA-CPU wait on D06-A1 / LSA recapture.",
      "operational_change": "No training spend or GPU work; retain verified audit checklists and revisit triggers.",
      "benefit_direction": "Protects Colab INF-89 quota and avoids speculative RL or sparse-KV ports prior to gate clearance.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "Unblock only after HARNESS-ADAPTER-LOCAL-PILOT-1 clears, D06-A1 shows >=30% certified steps, or KV-Cheese releases verified code.",
      "closure_basis": "Covers intake-4142 (RL leg), 4148, 4149 (LSA-CPU leg), 4150, 4151, 4153, 4165, 4166 cleanly with 0 G4-h spend."
    },
    "M3": {
      "project_objective": "Retain external routing/harness evaluation cues (Sakana Code A/B protocol, Fugu Max v2), unverified bare-metal hot-swap lead, and conditional JEPA retrieval/rank monitors.",
      "implementation_ref": "handoffs/active/routing-program.md, handoffs/active/harness-program.md, handoffs/active/speech-and-multimodal.md",
      "gap": "Cloud multi-provider routing, video/JEPA workloads, and unverified bare-metal demos have no active local deployment target today.",
      "operational_change": "Record structured monitor triggers; mirror Sakana Code's 3-trial model-fixed A/B discipline in UFH-CLIENT-SPIKE-1 without adopting SakanaCode.",
      "benefit_direction": "Preserves external calibration and evaluation hygiene without spawning speculative boxes.",
      "owner": "handoffs/active/routing-program.md",
      "execution_conditions": "Trigger only when a matching video/JEPA/multi-provider workload or primary verified artifact arrives.",
      "closure_basis": "Covers intake-728, 4135, 4140, 4154, 4156, 4158, 4160 cleanly."
    },
    "K1": {
      "project_objective": "Retain theoretical/pixel-control JEPA world-model papers (LeWM, H-JEPA, Counterfactual World Models) as clean KB background only.",
      "implementation_ref": "research/intake_index.yaml (intake-4155, intake-4157, intake-4159)",
      "gap": "No pixel/action visual control environment or shared-disturbance routing causal model exists in the EPYC local inference stack.",
      "operational_change": "None (knowledge-only KB entries).",
      "benefit_direction": "Keeps research backlog lean and focused on local serving, verification, and harness ROI.",
      "owner": "handoffs/active/routing-program.md",
      "execution_conditions": "Background reference only.",
      "closure_basis": "All three entries verified and cleanly archived under knowledge_only."
    }
  },
  "opportunity_scan": [
    {
      "scan_id": "OS-01",
      "source_ref": "intake-4126, intake-4127",
      "implementation_ref": "llama.cpp ggml-cpu/llamafile/sgemm.cpp (0d270f99b), ggml-cuda/norm.cu, src/models/qwen4exp.cpp:1443/1476",
      "mechanism": "Single-read A tail folding for n=6,7 tinyBLAS_Q0_AVX and GGML_USE_HIP fused SIGMOID gated RMSNorm + in-place attention-gate view read.",
      "consumer": "Zen 5 48T Q8_0 verify and MI210 qwen4exp prefill",
      "application": "Extend existing n==5 gemm4xN to n=6,7 bit-exactly and fuse qwen4exp attention-gate RMSNorm+SIGMOID under GGML_USE_HIP.",
      "disposition": "actionable",
      "ledger_ids": [
        "D01-A2",
        "D01-A3"
      ],
      "basis": "Directly bridges verified gaps in our fork with bit-exact parity gates."
    },
    {
      "scan_id": "OS-02",
      "source_ref": "intake-4130, intake-4145, intake-4146, intake-4147",
      "implementation_ref": "llama.cpp conversion/qwen.py, conversion/qwen4exp.py, src/models/dflash.cpp:711/1250/1413/1439, handoffs/active/colab-training-program.md",
      "mechanism": "Shared BPE vocab export fix (#34791), DFusion/SlotMix target-feature capture, and SpeCo bounded feature-prefetch & round/version accounting.",
      "consumer": "COLAB-DF2-BLOCK16-SWEEP-1 and local Qwen4 DFlash2 speculative decoding",
      "application": "Fix Qwen4 draft vocab GGUF conversion, add +1 G4-h capped DFusion arm + 0 G4-h SpeCo hygiene, and prepare experimental SlotMix contracts.",
      "disposition": "actionable",
      "ledger_ids": [
        "D01-A1",
        "D05-A1",
        "D05-A2",
        "D05-A3",
        "D05-A4"
      ],
      "basis": "Unblocks Qwen4 DFlash2 export and evaluates DFusion within a strict +1 G4-h Colab cap."
    },
    {
      "scan_id": "OS-03",
      "source_ref": "intake-4152, intake-4153",
      "implementation_ref": "epyc-orchestrator :8070 Qwen4-35B-A3B Q4_K_M launch config; llama.cpp --ple / -ot per_layer_token_embd",
      "mechanism": "CPU offload (-ot per_layer_token_embd=CPU) and Q8_0 PLE table precision swap on shard-3 4.9 GB engram table.",
      "consumer": "MI210 :8070 Qwen4-35B-A3B production serving lane",
      "application": "Run one-slot KLD + decode tok/s A/B for PLE CPU offload and Q8_0 swap; keep Unsloth MTP rates as prior only.",
      "disposition": "actionable",
      "ledger_ids": [
        "D07-A1",
        "D07-A2"
      ],
      "basis": "Live :8070 currently holds 4.9 GB shard-3 PLE on MI210 with no -ot override."
    },
    {
      "scan_id": "OS-04",
      "source_ref": "intake-4131, intake-4132, intake-4134, intake-4136, intake-4162",
      "implementation_ref": "handoffs/active/autokernel-akx-program.md disassembly gate and manual kernel receipts",
      "mechanism": "CDNA2 gfx90a CFG hazard audit (LLVM GCNHazardRecognizer.cpp MFMA/DGEMM & DGEMM->VMEM wait-state rules), negative ISA fixtures, and MEAKO manual receipt fields.",
      "consumer": "AutoKernel/AKX offline verification and bounded manual kernel experiments",
      "application": "Upgrade read-only disassembly gate and manual kernel receipt schema while keeping MegaVerify-HIP separate and AutoKernel loop hard-held.",
      "disposition": "actionable",
      "ledger_ids": [
        "D02-A1",
        "D02-A2",
        "D02-A5",
        "D03-A1",
        "W1A-A2"
      ],
      "basis": "Turns NVIDIA SASS/RDNA4 hazard lessons and LLVM CDNA2 tables into zero-GPU gfx90a guardrails."
    },
    {
      "scan_id": "OS-05",
      "source_ref": "intake-4133, intake-4137, intake-4163",
      "implementation_ref": "handoffs/active/benchmark-suites.md, handoffs/active/kernel-champion-and-promotion.md Qwen4 HC screen",
      "mechanism": "Joint (source_identity, batch_length) quantized-cache validation, PLE/MTP boundary invariance checks, HIP verify decode audit, and KernelFuser fastest-valid-unfused comparator.",
      "consumer": "MI210 speculative verify and Qwen4 HC fusion promotion gates",
      "application": "Add offline identity/boundary regression corpus and audit HIP verify dispatch + per-shape fastest-unfused HC gate.",
      "disposition": "actionable",
      "ledger_ids": [
        "D02-A3",
        "D02-A4",
        "D03-A2",
        "W1A-A3"
      ],
      "basis": "Closes concrete cache-identity and unfused-baseline evaluation blind spots."
    },
    {
      "scan_id": "OS-06",
      "source_ref": "intake-4138, intake-4139, intake-4164",
      "implementation_ref": "handoffs/active/amd-upstream-contribution.md, merged llama.cpp HIP PRs",
      "mechanism": "PR-to-task mining with source/gold infrastructure fingerprints and anti-cache/input-isolation validation.",
      "consumer": "MI210 HIP regression benchmarking and upstream AMD contributions",
      "application": "Build a frozen MI210 HIP PR benchmark corpus while declining NVIDIA-only swe-kernel-bench-harness as a runner.",
      "disposition": "actionable",
      "ledger_ids": [
        "D03-A3",
        "D03-A4",
        "W1A-A4"
      ],
      "basis": "Adapts benchmark methodology cleanly to ROCm/MI210 without NVIDIA runner dependencies."
    },
    {
      "scan_id": "OS-07",
      "source_ref": "intake-4149, intake-4167",
      "implementation_ref": "src/models/deepseek32.cpp:332-340, QSA-GVR-TOPK-1 LLAMA_QSA_TOPK_SCORE_DUMP captures",
      "mechanism": "Lease ReLU-weighted Lipschitz certified route-reuse envelope and Quest channel-extrema page-bound selection.",
      "consumer": "Long-context QSA/DSA sparse attention evaluation (32K-704K)",
      "application": "Run zero-GPU offline replay measuring Lease certified-step fraction (<30% -> DROP) and matched-budget Quest baseline.",
      "disposition": "actionable",
      "ledger_ids": [
        "D06-A1",
        "W1B-A3"
      ],
      "basis": "Zero-GPU offline replay settles both Lease certification and Quest extrema bounds before any kernel work."
    },
    {
      "scan_id": "OS-08",
      "source_ref": "intake-4142",
      "implementation_ref": "epyc-orchestrator saved traces, UFH-CLIENT-SPIKE-1 trajectories",
      "mechanism": "TraceGym semantic failure-code taxonomy applied offline to saved agent trajectories.",
      "consumer": "epyc-orchestrator harness scaffold and UFH client evaluation",
      "application": "Tag saved trajectories offline with failure codes to drive prescriptive scaffold fixes at 0 GPU / 0 Colab G4-h.",
      "disposition": "actionable",
      "ledger_ids": [
        "D04-A2"
      ],
      "basis": "Immediate zero-GPU harness quality lever orthogonal to blocked Qwen4 RL."
    },
    {
      "scan_id": "OS-09",
      "source_ref": "intake-4125, intake-4129, intake-4134, intake-4161",
      "implementation_ref": "llama.cpp ggml-cpu quants.c, ggml-cuda mmq.cu, handoffs/active/kernel-champion-and-promotion.md",
      "mechanism": "AVX-512 VNNI+VBMI q4_K_q8_K (--repack 0), MUL_MAT_ID expert-ordered tile_spec (#34310/#34805), and direct /dev/kfd submission.",
      "consumer": "Future CPU --repack 0 / -cmoe lanes and MI210 MMQ MoE prefill",
      "application": "Monitor prerequisites (Zen 5 retest, upstream tile_spec forward-port, gfx90a KFD consumer) without premature porting.",
      "disposition": "covered",
      "ledger_ids": [
        "D01-A4",
        "D01-A5",
        "D02-A6",
        "W1A-A1"
      ],
      "basis": "Monitored under M1 because fork defaults (--repack ON, no tile_spec, no cp.async on gfx90a, no KFD consumer) block direct adoption today."
    },
    {
      "scan_id": "OS-10",
      "source_ref": "intake-4142, intake-4148, intake-4149, intake-4150, intake-4151, intake-4165, intake-4166",
      "implementation_ref": "handoffs/active/colab-training-program.md, handoffs/active/long-context-program.md, src/llama-lsa-cpu.cpp, src/llama-memory-hybrid.cpp",
      "mechanism": "Async/off-policy RL (FlashREINFORCE, labs-molt, TraceGym RL), ROCm SpeCo#83 co-training, LSA-CPU Lease replay, Rebase, and KV-Cheese learned eviction.",
      "consumer": "Future post-NO_GO RL and long-context sparse KV lanes",
      "application": "Hold strictly in monitor queue (M2) behind active blocking gates with 0 Colab G4-h and 0 GPU spend.",
      "disposition": "covered",
      "ledger_ids": [
        "D04-A1",
        "D05-A5",
        "D06-A2",
        "D06-A3",
        "D06-A4",
        "W1B-A1",
        "W1B-A2"
      ],
      "basis": "Blocked by HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO (-8.00 pp), pending D06-A1/LSA recapture, or unverified/unreleased KV-Cheese code."
    },
    {
      "scan_id": "OS-11",
      "source_ref": "intake-728, intake-4135, intake-4140, intake-4154, intake-4155, intake-4156, intake-4157, intake-4158, intake-4159, intake-4160",
      "implementation_ref": "handoffs/active/routing-program.md, handoffs/active/harness-program.md, handoffs/active/speech-and-multimodal.md",
      "mechanism": "External cloud routing/harness references (Sakana Code A/B, Fugu Max v2), unverified bare-metal swarm showcase, and 7-paper JEPA world-model batch.",
      "consumer": "External evaluation calibration and background KB coverage",
      "application": "Retain as monitor triggers (M3) or background knowledge (K1) with zero speculative tasks.",
      "disposition": "context-only",
      "ledger_ids": [
        "D02-A7",
        "D04-A3",
        "D04-A4",
        "D04-A8",
        "D08-A1",
        "D08-A2",
        "D08-A3",
        "D08-A4",
        "D08-A5",
        "D08-A6",
        "D08-A7"
      ],
      "basis": "Cloud-only routing, unverified showcase, or pixel/control JEPA domains have no active local serving workload today."
    },
    {
      "scan_id": "OS-12",
      "source_ref": "intake-4128, intake-4141, intake-4143, intake-4144, intake-3881",
      "implementation_ref": "llama.cpp gated_delta_net.cu, handoffs/active/harness-program.md, handoffs/active/speech-and-multimodal.md, handoffs/active/colab-training-program.md",
      "mechanism": "BF16 GDN fusion.cu patch (#34787), SakanaCode outer shell, Dexter-1 desktop GUI VLA/MCP, and standalone Healing KV maps pilot (intake-3881).",
      "consumer": "None (explicitly declined)",
      "application": "Declined with verified codebase/Colab basis.",
      "disposition": "declined",
      "ledger_ids": [
        "D01-A6",
        "D04-A5",
        "D04-A6",
        "D04-A7",
        "D06-A5"
      ],
      "basis": "BF16 GDN already native; OpenCode GO primary over SakanaCode; no GUI computer-use lane; Healing already rides inside PHOTON with 0 added G4-h."
    }
  ],
  "actionable_additions": [
    {
      "ledger_id": "D01-A1",
      "source": "intake-4130",
      "action": "Port the #34791 converter fix (shared BPE vocab writer; no cross-class target_cls.set_vocab(self) with zero-arg super) into conversion/qwen.py DFlashModel + conversion/qwen4exp.py before COLAB-DF2-BLOCK16-SWEEP-1 needs to export a Qwen4-35B-A3B DFlash2 GGUF; smoke the convert on the target tokenizer only.",
      "terminal_mapping": "P2 / DF2-QWEN4-VOCAB-EXPORT-FIX-1"
    },
    {
      "ledger_id": "D01-A2",
      "source": "intake-4126",
      "action": "Generalize the fork's n==5 single-pass gemm4xN (0d270f99b) to n=6,7 by folding the narrow tail tile into the same job loop (tail-free instance for exact multiples, ALWAYS_INLINE bloc). Gate as a bit-exact CPU verify-width lever on Q8_0 MTP/DFlash verify at n=6,7 (Zen 5, 48T).",
      "terminal_mapping": "P1 / CPU-TINYBLAS-N67-TAIL-1"
    },
    {
      "ledger_id": "D01-A3",
      "source": "intake-4127",
      "action": "When AK-TF2 is un-paused (witness parser fixed), extend G5 to the SIGMOID gate and add CONT(view)->SIGMOID->MUL in-place read for the qwen4exp/qwen3next attention gate (qwen4exp.cpp:1443/1476), reusing the PR's overlap/alias guard.",
      "terminal_mapping": "P1 / HIP-GATED-RMSNORM-SIGMOID-VIEW-1"
    },
    {
      "ledger_id": "D01-A4",
      "source": "intake-4129",
      "action": "Track #34310 + #34805 (expert-contiguous MUL_MAT_ID tiles) as a single upstream forward-port candidate for MI210 MMQ MoE prefill (8 MB L2); do not cherry-pick alone, because the fork has no tile_spec layout.",
      "terminal_mapping": "M1"
    },
    {
      "ledger_id": "D01-A5",
      "source": "intake-4125",
      "action": "No action unless a CPU role runs Q4_K with --repack 0 or CPU-MoE offload at b2-7; Zen 5 evidence is stale and flat to negative at b<=4.",
      "terminal_mapping": "M1"
    },
    {
      "ledger_id": "D01-A6",
      "source": "intake-4128",
      "action": "Decline for now: the fork lacks the upstream GDN prologue/conv-state fusions and already runs BF16 GDN state natively; revisit only if a forward-port brings fusion.cu.",
      "terminal_mapping": "decline: fork already runs BF16 GDN state natively and lacks upstream fusion.cu GDN prologue/conv-state fusions"
    },
    {
      "ledger_id": "D02-A1",
      "source": "intake-4131",
      "action": "Add an advisory gfx90a outstanding-memory register-use/overwrite audit to the existing read-only disassembly gate; distinguish vmcnt and lgkmcnt completion from fixed issue spacing. Preserve MegaVerify-HIP as the separate synchronization proof layer.",
      "terminal_mapping": "P4 / AKX-GFX90A-HAZARD-AND-RECEIPT-GATE-1"
    },
    {
      "ledger_id": "D02-A2",
      "source": "intake-4132",
      "action": "Reuse the existing CFG hazard dataflow and report producer PC, successor PC, register range and rule on fallthrough/branches/backedges; calibrate positive, clean and unsupported fixtures before any blocking promotion.",
      "terminal_mapping": "P4 / AKX-GFX90A-HAZARD-AND-RECEIPT-GATE-1"
    },
    {
      "ledger_id": "D02-A3",
      "source": "intake-4133",
      "action": "Audit current HIP paired/dense verify dispatch for remaining duplicated weight decode and batch-dependent arithmetic order; extend only a proven uncovered quant/shape in a future experimental version after an ISA and parity gate.",
      "terminal_mapping": "P5 / HIP-VERIFY-DEDUP-AND-UNFUSED-GATE-1"
    },
    {
      "ledger_id": "D02-A4",
      "source": "intake-4133",
      "action": "Extend PLE/MTP boundary regression inputs to compare batch-one versus verify logits and state, large versus small prefill chunks, and fresh-process long-context repeats; report any unexplained divergence before timing.",
      "terminal_mapping": "P5 / SPEC-CACHE-IDENTITY-AND-PARITY-CORPUS-1"
    },
    {
      "ledger_id": "D02-A5",
      "source": "intake-4134",
      "action": "Extend offline ISA fixtures with an outstanding s_load destination overwritten by a temporary, unsupported-ISA rejection, descriptor byte comparison and NaN failures, using existing retargeter/resource-audit tooling.",
      "terminal_mapping": "P4 / AKX-GFX90A-HAZARD-AND-RECEIPT-GATE-1"
    },
    {
      "ledger_id": "D02-A6",
      "source": "intake-4134",
      "action": "Monitor direct-KFD integration: if a concrete runtime-free gfx90a consumer is selected, first estimate wave64 ABI/encoding, VM fence compatibility, multi-GPU ordinal mapping and bounded failure handling; then run a CPU encoding gate before GPU queue smoke.",
      "terminal_mapping": "M1"
    },
    {
      "ledger_id": "D02-A7",
      "source": "intake-4135",
      "action": "Retain the signed diagnostics, independent candidate bank and local test-before-activation pattern as an unverified lead; obtain the primary recording plus commit and full failing/passing vectors before an orchestrator repair replay.",
      "terminal_mapping": "M3"
    },
    {
      "ledger_id": "D03-A1",
      "source": "intake-4136",
      "action": "Add a direction, parent revision, measured bottleneck, counter availability and falsifier to bounded manual kernel experiment receipts; do not launch the held loop.",
      "terminal_mapping": "P4 / AKX-GFX90A-HAZARD-AND-RECEIPT-GATE-1"
    },
    {
      "ledger_id": "D03-A2",
      "source": "intake-4137",
      "action": "Extend the existing Qwen4 HC fusion screen proposal with a per-shape fastest valid unfused comparator and a predeclared headroom/ABBA decision; preserve the default-arm and correctness gates.",
      "terminal_mapping": "P5 / HIP-VERIFY-DEDUP-AND-UNFUSED-GATE-1"
    },
    {
      "ledger_id": "D03-A3",
      "source": "intake-4138",
      "action": "Mine a frozen sample of merged llama.cpp HIP performance PRs into source/gold tasks with source revisions, tests and reproducible MI210 measurements; count extraction and execution failures.",
      "terminal_mapping": "P6 / AMD-UP-HIP-PR-BENCH-CORPUS-1"
    },
    {
      "ledger_id": "D03-A4",
      "source": "intake-4139",
      "action": "Reuse task packaging and infrastructure fingerprints for the HIP corpus; independently validate source and gold per shape and retain all failures and measured regressions.",
      "terminal_mapping": "P6 / AMD-UP-HIP-PR-BENCH-CORPUS-1"
    },
    {
      "ledger_id": "D04-A1",
      "source": "intake-4142",
      "action": "Record failure-contract synthesis as a candidate for Qwen4 own-harness RL once HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO is resolved; reuse the verifier-only reward and minimal informational-mutation idea, but do not spend Colab G4-h (paper used 1,455 H200-h).",
      "terminal_mapping": "M2"
    },
    {
      "ledger_id": "D04-A2",
      "source": "intake-4142",
      "action": "Cheaply reuse the failure-code taxonomy (e.g. declaring success without independent check) offline: tag existing orchestrator/UFH-CLIENT-SPIKE trajectories with failure codes to find prescriptive-scaffold fixes; zero GPU.",
      "terminal_mapping": "P8 / HARNESS-FAILURE-CODE-TAGGER-1"
    },
    {
      "ledger_id": "D04-A3",
      "source": "intake-4140",
      "action": "Mirror the model-fixed harness A/B protocol (same model, three trials/task, cost from recorded tokens) in the OpenCode-vs-Pi UFH-CLIENT-SPIKE-1 decision; treat vendor margins of 0.1-3 pts as noise.",
      "terminal_mapping": "M3"
    },
    {
      "ledger_id": "D04-A4",
      "source": "intake-4140",
      "action": "Mid-response provider re-routing and cost-progressive reward staging are design cues for the routing controller; no cloud-model dependency fits the local-only stack, so only log as a pattern under routing.",
      "terminal_mapping": "M3"
    },
    {
      "ledger_id": "D04-A5",
      "source": "intake-4141",
      "action": "Do not adopt SakanaCode as an outer shell (OpenCode GO primary, Pi fallback; its OpenAI-compatible endpoint support is unconfirmed in anchored text). Lift only the typed ModelBeforeCall/AfterResponse/ShortCircuit middleware vocabulary and Landlock doctor check as design references.",
      "terminal_mapping": "decline: OpenCode is GO primary and Pi fallback; SakanaCode OpenAI-compatible endpoint is unconfirmed in anchored text; middleware vocabulary retained as reference only"
    },
    {
      "ledger_id": "D04-A6",
      "source": "intake-4143",
      "action": "No action: GUI computer-use VLA is outside the coding/orchestration roles; any speech/multimodal interlocutor work should only note the planner-plus-0.8B-actuator split.",
      "terminal_mapping": "decline: Dexter-1 0.8B desktop GUI computer-use VLA is outside local coding/orchestration roles"
    },
    {
      "ledger_id": "D04-A7",
      "source": "intake-4144",
      "action": "No action: MCP plugin and platform adapters target desktop GUI control; no Wayland/X11 computer-use lane exists in the stack. Re-check only if a GUI-agent role is scoped.",
      "terminal_mapping": "decline: Steelman-Labs/dexter desktop GUI MCP adapters have no Wayland/X11 computer-use lane in stack"
    },
    {
      "ledger_id": "D04-A8",
      "source": "intake-728",
      "action": "Re-encounter: Fugu now lists Fugu, Ultra, Max, Cyber behind one OpenAI-compatible API on TRINITY/Conductor; Max v2 (intake-4140) adds multi-stage cost-progressive RL and mid-response re-routing. Update the KB entry with v2 pricing ($1.0/$4.5/$0.1 per 1M) and keep as external routing reference; no local adoption since it needs cloud worker pools.",
      "terminal_mapping": "M3"
    },
    {
      "ledger_id": "D05-A1",
      "source": "intake-4145",
      "action": "Propose one additional capped 1 G4-h matched DFusion/SlotMix feasibility arm within COLAB-DF2-BLOCK16-SWEEP-1, targeting Qwen4-35B-A3B only after explicit budget approval. Preserve the vanilla arm; require export/load/parity gates before spend and local full-vocab KLD plus paired MI210/Zen 5 throughput before any adoption.",
      "terminal_mapping": "P2 / COLAB-DF2-DFUSION-AND-SPECO-HYGIENE-1"
    },
    {
      "ledger_id": "D05-A2",
      "source": "intake-4145",
      "action": "Prepare experimental target-graph sparse accumulators and distinct post-residual SlotMix tensor/export contracts at dflash.cpp:711/1250/1413/1439, preserving Qwen4 attn_mix taps and sequence isolation. Gate any fused HIP/CPU implementation on reference parity, measured full-cycle capture/injection cost and +3% paired decode lower confidence bound; do not patch production.",
      "terminal_mapping": "P2 / DF2-SLOTMIX-CAPTURE-CONTRACT-1"
    },
    {
      "ledger_id": "D05-A3",
      "source": "intake-4146",
      "action": "Reuse bounded feature references/prefetch and record accepted tokens, verification rounds and drafter version separately in the fixed-target Colab training evaluation; acceptance fraction alone is not SpeCo acceptance length. Keep online freeze/Bubble Time integration behind an authorized RL run with measured idle windows, complete quota/publication accounting and a static-drafter control.",
      "terminal_mapping": "P2 / COLAB-DF2-DFUSION-AND-SPECO-HYGIENE-1"
    },
    {
      "ledger_id": "D05-A4",
      "source": "intake-4147",
      "action": "Use the supplied standalone DFlash2 example/tree as a component shortlist, then inspect pinned trainer/export/compatibility implementation and MI355X PR 83 before integration. Keep the existing Qwen4 trainer primary; compare saved-feature loading and export on frozen fixtures before proposing any engine replacement or local training.",
      "terminal_mapping": "P2 / COLAB-DF2-DFUSION-AND-SPECO-HYGIENE-1"
    },
    {
      "ledger_id": "D05-A5",
      "source": "intake-4148",
      "action": "Preserve the complete FlashREINFORCE recipe as a future controlled comparator, with stored actual behavior probabilities, trajectory masks, sample-mean reduction and failure/truncation/tool-call denominators. Qwen4 own-harness RL remains BLOCKED by HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO (-8.00 pp); no training/spend/active task is authorized by this source.",
      "terminal_mapping": "M2"
    },
    {
      "ledger_id": "D06-A1",
      "source": "intake-4149",
      "action": "Inside QSA-GVR-TOPK-1's existing score-dump replay (LLAMA_QSA_TOPK_SCORE_DUMP, zero extra GPU), add a Lease-style certifiable-step metric: per step, test whether envelope max_j(s_\u03c4(j)+r_t\u00b7||k_j||) over omitted keys stays below the exact k-th score, using a ReLU-weighted Lipschitz bound for the DSA indexer (deepseek32.cpp:332-340). Report certified-step fraction at 32K/256K/704K; if <30% (expected given 0.55-0.60 overlap), file DROP for certified reuse.",
      "terminal_mapping": "P7 / QSA-LEASE-AND-QUEST-OFFLINE-SCREEN-1"
    },
    {
      "ledger_id": "D06-A2",
      "source": "intake-4149",
      "action": "LSA-CPU decode_score_op (src/llama-lsa-cpu.cpp:441-468) rescans every bf16 index key with a linear score each step; run the same certified-fraction replay on LSA-CPU dumps when LSA-COVERAGE-PROXY-SCREEN-1 recaptures head-level dumps; no separate box. Lease is orthogonal to the coverage proxy (it certifies top-k, not attention mass), so keep it out of LSA-COVERAGE-PROXY-SCREEN-1's GO criteria.",
      "terminal_mapping": "M2"
    },
    {
      "ledger_id": "D06-A3",
      "source": "intake-4150",
      "action": "No independent action; Rebase's multi-reference rebasing only matters if D06-A1 shows a material certified fraction. Its prefill-score bootstrap for batch joins is the relevant pattern for multi-row MTP/DFlash2 verify rows.",
      "terminal_mapping": "M2"
    },
    {
      "ledger_id": "D06-A4",
      "source": "intake-4151",
      "action": "Monitor for code release and a verified HTML version; do not open a box. Any port needs attention-only mid-range seq_rm on hybrid memory (llama-memory-hybrid.cpp:218-224 currently fails these) plus a trained controller.",
      "terminal_mapping": "M2"
    },
    {
      "ledger_id": "D06-A5",
      "source": "intake-3881",
      "action": "Do not create COLAB-HEALING-KV-MAPS-PILOT-1: intake-3881 is still 2612.15818v1, with no new data, a 1.6-2.3x decode slowdown, and 268 MB of maps; its healing objective already rides inside the COLAB-PHOTON-KV-COMPRESSOR-27B-1 smoke via COLAB-PHOTON-DISTILL-OBJECTIVE-PREP-1 [x]. Keep it behind PHOTON (0 new G4-h).",
      "terminal_mapping": "decline: intake-3881 remains 2612.15818v1 with 1.6-2.3x decode slowdown and 268 MB maps; healing distillation already rides inside the queued Photon 27B KV compressor smoke at 0 new G4-h"
    },
    {
      "ledger_id": "D07-A1",
      "source": "intake-4152",
      "action": "Audit the live :8070 Qwen4 launch: Q4_K_M ships its own table (shard 3, 4.9 GB) with --no-mmap -ngl 99 and no -ot; test -ot per_layer_token_embd=CPU and --ple Q8_0 table in a one-slot A/B, gated on KLD vs A/A floor and decode tok/s with n.",
      "terminal_mapping": "P3 / QWEN4-PLE-OFFLOAD-AND-Q8-AB-1"
    },
    {
      "ledger_id": "D07-A2",
      "source": "intake-4153",
      "action": "Treat Unsloth MTP acceptance (0.89/0.68/0.49) as a prior only; measure alpha on our fork before sizing n-max, per alpha-before-specdec rule.",
      "terminal_mapping": "M2"
    },
    {
      "ledger_id": "D08-A1",
      "source": "intake-4154",
      "action": "Monitor cross-modal retrieval: revisit if paired scene views and a reproducible pretrained checkpoint become available; compare against existing CLIP retrieval on held-out image-text queries.",
      "terminal_mapping": "M3"
    },
    {
      "ledger_id": "D08-A2",
      "source": "intake-4155",
      "action": "Keep the pixel/action world-model training recipe as background; revisit if a visual control workload and action trajectories become available.",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "D08-A3",
      "source": "intake-4156",
      "action": "Monitor for a supported video encoder and an actual video retrieval workload; token dropping is a training method, not a serving speed claim.",
      "terminal_mapping": "M3"
    },
    {
      "ledger_id": "D08-A4",
      "source": "intake-4157",
      "action": "Retain as background for a future action-conditioned visual planner; simulated control gains do not establish an LLM routing improvement.",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "D08-A5",
      "source": "intake-4158",
      "action": "Monitor if JEPA representation training is commissioned: measure encoder variation and effective rank as well as projector output before considering SADL.",
      "terminal_mapping": "M3"
    },
    {
      "ledger_id": "D08-A6",
      "source": "intake-4159",
      "action": "Keep the identifiability warning as background for routing evaluations; shared-disturbance assumptions are unverified for request traffic.",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "D08-A7",
      "source": "intake-4160",
      "action": "Monitor for an action-conditioned planner with recorded transitions; graph connectivity and edge costs need domain-specific validation before transfer.",
      "terminal_mapping": "M3"
    },
    {
      "ledger_id": "W1A-A1",
      "source": "intake-4161",
      "action": "Do not port cp.async pipeline (gfx90a lacks it). Borrow only expert-ordered tile scheduling + mean-tokens/expert width dispatch as an A/B against W32W gfx90a MUL_MAT_ID prefill; gate on futility look.",
      "terminal_mapping": "M1"
    },
    {
      "ledger_id": "W1A-A2",
      "source": "intake-4162",
      "action": "Use hasGFX90AInsts MFMA/DGEMM wait-state tables and the gfx90a DGEMM->VMEM 2-wait-state bug as ground truth for any hand-written gfx90a asm; add as an advisory rule candidate to the wave64 static gate.",
      "terminal_mapping": "P4 / AKX-GFX90A-HAZARD-AND-RECEIPT-GATE-1"
    },
    {
      "ledger_id": "W1A-A3",
      "source": "intake-4163",
      "action": "Add a regression check: any cached quantized activation copy must be validated by source identity AND batch length; add a dim-dependent (1024 vs 2048) case to the corpus.",
      "terminal_mapping": "P5 / SPEC-CACHE-IDENTITY-AND-PARITY-CORPUS-1"
    },
    {
      "ledger_id": "W1A-A4",
      "source": "intake-4164",
      "action": "Decline as a runner (NVIDIA-only); lift only the paired gold-vs-solution design and anti-cache/input-isolation tests into the MI210 kernel gate.",
      "terminal_mapping": "decline: NVIDIA-only CUDA 13 runner is non-portable to gfx90a; paired gold-vs-solution and anti-cache/input-isolation patterns are lifted separately into the MI210 HIP PR benchmark corpus"
    },
    {
      "ledger_id": "W1B-A1",
      "source": "intake-4165",
      "action": "Add sampled-versus-greedy distribution checks to a future ROCm drafter co-training port; record visibility, IPC memory and collect/train/publish revisions. Compare trained and frozen with matched seeds and end-to-end cost.",
      "terminal_mapping": "M2"
    },
    {
      "ledger_id": "W1B-A2",
      "source": "intake-4166",
      "action": "When the local RL pilot gate clears, audit actual behavior logprobs, assistant-token masks and MoE route replay on fixed trajectories before any training; repository landing page alone does not establish those contracts.",
      "terminal_mapping": "M2"
    },
    {
      "ledger_id": "W1B-A3",
      "source": "intake-4167",
      "action": "Screen Quest extrema page selection offline on frozen full-key/query captures against dense attention and existing QSA/LSA selections at matched token and byte budgets; include boundary, tail, mask, recall and output-error controls and held-out traces.",
      "terminal_mapping": "P7 / QSA-LEASE-AND-QUEST-OFFLINE-SCREEN-1"
    }
  ],
  "steering_reconciliation": [
    {
      "seq": 1,
      "stage": 1,
      "verbatim": "Automatically accept every recommended deep dive and literature expansion for up to four Stage 2 sweeps.",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "Executed all 8 primary Stage-2 deep dives (d01..d08) plus Stage-2b Wave-1 literature expansion (w1a/w1b, 7 net-new entries intake-4161..4167), anchoring 41/43 new sources (162/162 verified anchors, 0 SC76 contradictions) and synthesizing P1..P8 / M1..M3 / K1."
    },
    {
      "seq": 2,
      "stage": 1,
      "verbatim": "Operator steering context (Notes 1-24): extract performance principles and MI210 gfx90a / Zen 5 EPYC portability across all kernels/PRs, check Colab INF-89 DFusion (+1 G4-h) and Healing (<=4 G4-h behind PHOTON) while preserving Qwen4 own-harness RL NO_GO block.",
      "disposition": "planned",
      "plan_ref": "P2",
      "reason": "Evaluated all 24 steering notes against live code: proposed +1 G4-h DFusion arm + #34791 vocab fix in P2 (8-17 G4-h total), declined standalone Healing pilot (intake-3881 unchanged, 0 G4-h), preserved Qwen4 RL NO_GO block (M2), and extracted MI210/Zen 5 portability across P1..P8."
    }
  ],
  "outcome_reviews": {
    "D01-A1": {
      "required_outcome": "Port the #34791 converter fix (shared BPE vocab writer; no cross-class target_cls.set_vocab(self) with zero-arg super) into conversion/qwen.py DFlashModel + conversion/qwen4exp.py before COLAB-DF2-BLOCK16-SWEEP-1 needs to export a Qwen4-35B-A3B DFlash2 GGUF; smoke the convert on the target tokenizer only.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['DF2-QWEN4-VOCAB-EXPORT-FIX-1'] with mechanically checkable acceptance criteria and hardware/KLD/Colab gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "DF2-QWEN4-VOCAB-EXPORT-FIX-1",
          "task_text": "- [ ] **DF2-QWEN4-VOCAB-EXPORT-FIX-1** [non-inference] Port llama.cpp PR #34791's shared BPE vocab writer fix (eliminating cross-class `target_cls.set_vocab(self)` zero-arg `super()` `TypeError`) into `llama.cpp` `conversion/qwen.py` (`DFlashModel`) and `conversion/qwen4exp.py`, and smoke-verify Qwen4-35B-A3B draft tokenizer GGUF export before `COLAB-DF2-BLOCK16-SWEEP-1` exports a drafter.",
          "acceptance": "Draft vocab GGUF conversion smoke test passes cleanly on the Qwen4-35B-A3B target tokenizer with unit tests green."
        }
      ]
    },
    "D01-A2": {
      "required_outcome": "Generalize the fork's n==5 single-pass gemm4xN (0d270f99b) to n=6,7 by folding the narrow tail tile into the same job loop (tail-free instance for exact multiples, ALWAYS_INLINE bloc). Gate as a bit-exact CPU verify-width lever on Q8_0 MTP/DFlash verify at n=6,7 (Zen 5, 48T).",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['CPU-TINYBLAS-N67-TAIL-1'] with mechanically checkable acceptance criteria and hardware/KLD/Colab gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/cpu-decode-roofline-program.md",
          "task_id": "CPU-TINYBLAS-N67-TAIL-1",
          "task_text": "- [ ] **CPU-TINYBLAS-N67-TAIL-1** [inference] Generalize the fork's `n==5` single-pass `gemm4xN` (`0d270f99b` in `ggml/src/ggml-cpu/llamafile/sgemm.cpp`) to `n=6,7` by folding narrow tail tiles into the same job loop (PR #34844 pattern: tail-free exact-multiple instance, `ALWAYS_INLINE` block); certify bit-exact parity across `Q8_0`/`Q4_0`/`Q5_0`/`IQ4_NL` and paired Zen 5 48T MTP/DFlash verify throughput (GO >=3% verify gain at 0 diff, else DROP).",
          "acceptance": "Bit-exact test passes across n=5..7 on Q8_0/Q4_0/Q5_0/IQ4_NL and paired Zen 5 48T verify receipt records delta vs v13.1."
        }
      ]
    },
    "D01-A3": {
      "required_outcome": "When AK-TF2 is un-paused (witness parser fixed), extend G5 to the SIGMOID gate and add CONT(view)->SIGMOID->MUL in-place read for the qwen4exp/qwen3next attention gate (qwen4exp.cpp:1443/1476), reusing the PR's overlap/alias guard.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['HIP-GATED-RMSNORM-SIGMOID-VIEW-1'] with mechanically checkable acceptance criteria and hardware/KLD/Colab gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-loop.md",
          "task_id": "HIP-GATED-RMSNORM-SIGMOID-VIEW-1",
          "task_text": "- [ ] **HIP-GATED-RMSNORM-SIGMOID-VIEW-1** [inference] On an experimental branch off v13.1 once the AK-TF2 witness parser clears, extend G5 fused gated RMSNorm (`ggml/src/ggml-cuda/norm.cu`) to `SIGMOID` and add `CONT(view)->SIGMOID->MUL` in-place read for the `qwen4exp`/`qwen3next` attention gate (`src/models/qwen4exp.cpp:1443/1476`) reusing PR #34808's overlap/alias guard under `GGML_USE_HIP`; certify bit-identical logits and paired MI210 prefill speedup.",
          "acceptance": "Compiled under GGML_USE_HIP on gfx90a with bit-identical logits and paired MI210 prefill ABBA receipt."
        }
      ]
    },
    "D01-A4": {
      "required_outcome": "Track #34310 + #34805 (expert-contiguous MUL_MAT_ID tiles) as a single upstream forward-port candidate for MI210 MMQ MoE prefill (8 MB L2); do not cherry-pick alone, because the fork has no tile_spec layout.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M1: grounded against llama.cpp v13.1@b50185a54, epyc-orchestrator live state, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D01-A5": {
      "required_outcome": "No action unless a CPU role runs Q4_K with --repack 0 or CPU-MoE offload at b2-7; Zen 5 evidence is stale and flat to negative at b<=4.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M1: grounded against llama.cpp v13.1@b50185a54, epyc-orchestrator live state, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D01-A6": {
      "required_outcome": "Decline for now: the fork lacks the upstream GDN prologue/conv-state fusions and already runs BF16 GDN state natively; revisit only if a forward-port brings fusion.cu.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under decline: fork already runs BF16 GDN state natively and lacks upstream fusion.cu GDN prologue/conv-state fusions: grounded against llama.cpp v13.1@b50185a54, epyc-orchestrator live state, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D02-A1": {
      "required_outcome": "Add an advisory gfx90a outstanding-memory register-use/overwrite audit to the existing read-only disassembly gate; distinguish vmcnt and lgkmcnt completion from fixed issue spacing. Preserve MegaVerify-HIP as the separate synchronization proof layer.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['AKX-GFX90A-HAZARD-AND-RECEIPT-GATE-1'] with mechanically checkable acceptance criteria and hardware/KLD/Colab gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "AKX-GFX90A-HAZARD-AND-RECEIPT-GATE-1",
          "task_text": "- [ ] **AKX-GFX90A-HAZARD-AND-RECEIPT-GATE-1** [non-inference] Extend the read-only disassembly gate with an advisory CDNA2 `gfx90a` CFG hazard audit (reusing CFG dataflow across fallthrough/branches/backedges, distinguishing `vmcnt`/`lgkmcnt` completion from fixed issue spacing, grounded in LLVM `GCNHazardRecognizer.cpp` `hasGFX90AInsts` MFMA/DGEMM wait-state tables, 5-wait-state VALU->SGPR->VMEM rule, and `gfx90a` DGEMM->VMEM 2-wait-state bug), add offline ISA fixtures (outstanding `s_load` destination overwrite, unsupported-ISA rejection, descriptor byte comparison, NaN failures), and add `MEAKO` structured fields (`direction`, `parent_rev`, `measured_bottleneck`, `counter_availability`, `falsifier`) to bounded manual kernel receipts while preserving `MegaVerify-HIP` separately and keeping the retired AutoKernel loop HARD-HELD.",
          "acceptance": "Advisory gfx90a hazard audit + offline ISA negative fixtures + receipt schema pass targeted pytest with zero AutoKernel loop activation."
        }
      ]
    },
    "D02-A2": {
      "required_outcome": "Reuse the existing CFG hazard dataflow and report producer PC, successor PC, register range and rule on fallthrough/branches/backedges; calibrate positive, clean and unsupported fixtures before any blocking promotion.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['AKX-GFX90A-HAZARD-AND-RECEIPT-GATE-1'] with mechanically checkable acceptance criteria and hardware/KLD/Colab gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "AKX-GFX90A-HAZARD-AND-RECEIPT-GATE-1",
          "task_text": "- [ ] **AKX-GFX90A-HAZARD-AND-RECEIPT-GATE-1** [non-inference] Extend the read-only disassembly gate with an advisory CDNA2 `gfx90a` CFG hazard audit (reusing CFG dataflow across fallthrough/branches/backedges, distinguishing `vmcnt`/`lgkmcnt` completion from fixed issue spacing, grounded in LLVM `GCNHazardRecognizer.cpp` `hasGFX90AInsts` MFMA/DGEMM wait-state tables, 5-wait-state VALU->SGPR->VMEM rule, and `gfx90a` DGEMM->VMEM 2-wait-state bug), add offline ISA fixtures (outstanding `s_load` destination overwrite, unsupported-ISA rejection, descriptor byte comparison, NaN failures), and add `MEAKO` structured fields (`direction`, `parent_rev`, `measured_bottleneck`, `counter_availability`, `falsifier`) to bounded manual kernel receipts while preserving `MegaVerify-HIP` separately and keeping the retired AutoKernel loop HARD-HELD.",
          "acceptance": "Advisory gfx90a hazard audit + offline ISA negative fixtures + receipt schema pass targeted pytest with zero AutoKernel loop activation."
        }
      ]
    },
    "D02-A3": {
      "required_outcome": "Audit current HIP paired/dense verify dispatch for remaining duplicated weight decode and batch-dependent arithmetic order; extend only a proven uncovered quant/shape in a future experimental version after an ISA and parity gate.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['HIP-VERIFY-DEDUP-AND-UNFUSED-GATE-1'] with mechanically checkable acceptance criteria and hardware/KLD/Colab gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/kernel-champion-and-promotion.md",
          "task_id": "HIP-VERIFY-DEDUP-AND-UNFUSED-GATE-1",
          "task_text": "- [ ] **HIP-VERIFY-DEDUP-AND-UNFUSED-GATE-1** [inference] Audit live HIP paired/dense verify dispatch on MI210 for any remaining duplicated weight decode or batch-dependent arithmetic order (only extending a proven uncovered quant/shape in a future experimental build after ISA and parity gates), and extend the Qwen4 HC fusion screen with `KernelFuser`'s per-shape fastest-valid-unfused comparator and predeclared headroom/ABBA decision rule.",
          "acceptance": "Audit receipt lists covered vs uncovered HIP verify shapes and Qwen4 HC screen enforces per-shape fastest-unfused comparator + ABBA gate."
        }
      ]
    },
    "D02-A4": {
      "required_outcome": "Extend PLE/MTP boundary regression inputs to compare batch-one versus verify logits and state, large versus small prefill chunks, and fresh-process long-context repeats; report any unexplained divergence before timing.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['SPEC-CACHE-IDENTITY-AND-PARITY-CORPUS-1'] with mechanically checkable acceptance criteria and hardware/KLD/Colab gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/benchmark-suites.md",
          "task_id": "SPEC-CACHE-IDENTITY-AND-PARITY-CORPUS-1",
          "task_text": "- [ ] **SPEC-CACHE-IDENTITY-AND-PARITY-CORPUS-1** [non-inference] Extend offline speculative/PLE regression fixtures to validate cached quantized-activation source identity AND batch length jointly (adding dim-1024 vs dim-2048 coverage from `llm.asm#316`) plus PLE/MTP boundary checks comparing batch-1 vs verify logits/state, large vs small prefill chunks, and fresh-process long-context repeats before timing.",
          "acceptance": "New identity/batch-length and PLE/MTP boundary regression tests pass deterministically on synthetic and frozen fixtures."
        }
      ]
    },
    "D02-A5": {
      "required_outcome": "Extend offline ISA fixtures with an outstanding s_load destination overwritten by a temporary, unsupported-ISA rejection, descriptor byte comparison and NaN failures, using existing retargeter/resource-audit tooling.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['AKX-GFX90A-HAZARD-AND-RECEIPT-GATE-1'] with mechanically checkable acceptance criteria and hardware/KLD/Colab gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "AKX-GFX90A-HAZARD-AND-RECEIPT-GATE-1",
          "task_text": "- [ ] **AKX-GFX90A-HAZARD-AND-RECEIPT-GATE-1** [non-inference] Extend the read-only disassembly gate with an advisory CDNA2 `gfx90a` CFG hazard audit (reusing CFG dataflow across fallthrough/branches/backedges, distinguishing `vmcnt`/`lgkmcnt` completion from fixed issue spacing, grounded in LLVM `GCNHazardRecognizer.cpp` `hasGFX90AInsts` MFMA/DGEMM wait-state tables, 5-wait-state VALU->SGPR->VMEM rule, and `gfx90a` DGEMM->VMEM 2-wait-state bug), add offline ISA fixtures (outstanding `s_load` destination overwrite, unsupported-ISA rejection, descriptor byte comparison, NaN failures), and add `MEAKO` structured fields (`direction`, `parent_rev`, `measured_bottleneck`, `counter_availability`, `falsifier`) to bounded manual kernel receipts while preserving `MegaVerify-HIP` separately and keeping the retired AutoKernel loop HARD-HELD.",
          "acceptance": "Advisory gfx90a hazard audit + offline ISA negative fixtures + receipt schema pass targeted pytest with zero AutoKernel loop activation."
        }
      ]
    },
    "D02-A6": {
      "required_outcome": "Monitor direct-KFD integration: if a concrete runtime-free gfx90a consumer is selected, first estimate wave64 ABI/encoding, VM fence compatibility, multi-GPU ordinal mapping and bounded failure handling; then run a CPU encoding gate before GPU queue smoke.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M1: grounded against llama.cpp v13.1@b50185a54, epyc-orchestrator live state, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D02-A7": {
      "required_outcome": "Retain the signed diagnostics, independent candidate bank and local test-before-activation pattern as an unverified lead; obtain the primary recording plus commit and full failing/passing vectors before an orchestrator repair replay.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M3: grounded against llama.cpp v13.1@b50185a54, epyc-orchestrator live state, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D03-A1": {
      "required_outcome": "Add a direction, parent revision, measured bottleneck, counter availability and falsifier to bounded manual kernel experiment receipts; do not launch the held loop.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['AKX-GFX90A-HAZARD-AND-RECEIPT-GATE-1'] with mechanically checkable acceptance criteria and hardware/KLD/Colab gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "AKX-GFX90A-HAZARD-AND-RECEIPT-GATE-1",
          "task_text": "- [ ] **AKX-GFX90A-HAZARD-AND-RECEIPT-GATE-1** [non-inference] Extend the read-only disassembly gate with an advisory CDNA2 `gfx90a` CFG hazard audit (reusing CFG dataflow across fallthrough/branches/backedges, distinguishing `vmcnt`/`lgkmcnt` completion from fixed issue spacing, grounded in LLVM `GCNHazardRecognizer.cpp` `hasGFX90AInsts` MFMA/DGEMM wait-state tables, 5-wait-state VALU->SGPR->VMEM rule, and `gfx90a` DGEMM->VMEM 2-wait-state bug), add offline ISA fixtures (outstanding `s_load` destination overwrite, unsupported-ISA rejection, descriptor byte comparison, NaN failures), and add `MEAKO` structured fields (`direction`, `parent_rev`, `measured_bottleneck`, `counter_availability`, `falsifier`) to bounded manual kernel receipts while preserving `MegaVerify-HIP` separately and keeping the retired AutoKernel loop HARD-HELD.",
          "acceptance": "Advisory gfx90a hazard audit + offline ISA negative fixtures + receipt schema pass targeted pytest with zero AutoKernel loop activation."
        }
      ]
    },
    "D03-A2": {
      "required_outcome": "Extend the existing Qwen4 HC fusion screen proposal with a per-shape fastest valid unfused comparator and a predeclared headroom/ABBA decision; preserve the default-arm and correctness gates.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['HIP-VERIFY-DEDUP-AND-UNFUSED-GATE-1'] with mechanically checkable acceptance criteria and hardware/KLD/Colab gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/kernel-champion-and-promotion.md",
          "task_id": "HIP-VERIFY-DEDUP-AND-UNFUSED-GATE-1",
          "task_text": "- [ ] **HIP-VERIFY-DEDUP-AND-UNFUSED-GATE-1** [inference] Audit live HIP paired/dense verify dispatch on MI210 for any remaining duplicated weight decode or batch-dependent arithmetic order (only extending a proven uncovered quant/shape in a future experimental build after ISA and parity gates), and extend the Qwen4 HC fusion screen with `KernelFuser`'s per-shape fastest-valid-unfused comparator and predeclared headroom/ABBA decision rule.",
          "acceptance": "Audit receipt lists covered vs uncovered HIP verify shapes and Qwen4 HC screen enforces per-shape fastest-unfused comparator + ABBA gate."
        }
      ]
    },
    "D03-A3": {
      "required_outcome": "Mine a frozen sample of merged llama.cpp HIP performance PRs into source/gold tasks with source revisions, tests and reproducible MI210 measurements; count extraction and execution failures.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['AMD-UP-HIP-PR-BENCH-CORPUS-1'] with mechanically checkable acceptance criteria and hardware/KLD/Colab gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/amd-upstream-contribution.md",
          "task_id": "AMD-UP-HIP-PR-BENCH-CORPUS-1",
          "task_text": "- [ ] **AMD-UP-HIP-PR-BENCH-CORPUS-1** [non-inference] Mine a frozen sample of merged `llama.cpp` HIP performance PRs into reproducible source/gold task packages with infrastructure fingerprints, paired gold-vs-solution validation, and anti-cache/input-isolation checks lifted from `SWE-KERNEL-BENCH` (declining NVIDIA-only `swe-kernel-bench-harness` as a runner; recording all extraction/execution failures and measured regressions honestly).",
          "acceptance": "Frozen MI210 HIP PR task manifest + validator script pass on >=5 merged HIP PRs with full failure/regression accounting."
        }
      ]
    },
    "D03-A4": {
      "required_outcome": "Reuse task packaging and infrastructure fingerprints for the HIP corpus; independently validate source and gold per shape and retain all failures and measured regressions.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['AMD-UP-HIP-PR-BENCH-CORPUS-1'] with mechanically checkable acceptance criteria and hardware/KLD/Colab gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/amd-upstream-contribution.md",
          "task_id": "AMD-UP-HIP-PR-BENCH-CORPUS-1",
          "task_text": "- [ ] **AMD-UP-HIP-PR-BENCH-CORPUS-1** [non-inference] Mine a frozen sample of merged `llama.cpp` HIP performance PRs into reproducible source/gold task packages with infrastructure fingerprints, paired gold-vs-solution validation, and anti-cache/input-isolation checks lifted from `SWE-KERNEL-BENCH` (declining NVIDIA-only `swe-kernel-bench-harness` as a runner; recording all extraction/execution failures and measured regressions honestly).",
          "acceptance": "Frozen MI210 HIP PR task manifest + validator script pass on >=5 merged HIP PRs with full failure/regression accounting."
        }
      ]
    },
    "D04-A1": {
      "required_outcome": "Record failure-contract synthesis as a candidate for Qwen4 own-harness RL once HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO is resolved; reuse the verifier-only reward and minimal informational-mutation idea, but do not spend Colab G4-h (paper used 1,455 H200-h).",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M2: grounded against llama.cpp v13.1@b50185a54, epyc-orchestrator live state, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D04-A2": {
      "required_outcome": "Cheaply reuse the failure-code taxonomy (e.g. declaring success without independent check) offline: tag existing orchestrator/UFH-CLIENT-SPIKE trajectories with failure codes to find prescriptive-scaffold fixes; zero GPU.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['HARNESS-FAILURE-CODE-TAGGER-1'] with mechanically checkable acceptance criteria and hardware/KLD/Colab gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "HARNESS-FAILURE-CODE-TAGGER-1",
          "task_text": "- [ ] **HARNESS-FAILURE-CODE-TAGGER-1** [non-inference] Build a zero-GPU offline trajectory tagger reusing `TraceGym`'s failure-code taxonomy (e.g. declaring success without independent check, stale edit, loop stall) over saved `epyc-orchestrator` and `UFH-CLIENT-SPIKE-1` traces to identify prescriptive-scaffold fixes (Qwen4 own-harness RL remains BLOCKED by `HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO -8.00 pp`; 0 Colab G4-h).",
          "acceptance": "Offline tagger script + targeted pytest pass on saved orchestrator/UFH traces and emit ranked scaffold-fix failure counts."
        }
      ]
    },
    "D04-A3": {
      "required_outcome": "Mirror the model-fixed harness A/B protocol (same model, three trials/task, cost from recorded tokens) in the OpenCode-vs-Pi UFH-CLIENT-SPIKE-1 decision; treat vendor margins of 0.1-3 pts as noise.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M3: grounded against llama.cpp v13.1@b50185a54, epyc-orchestrator live state, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D04-A4": {
      "required_outcome": "Mid-response provider re-routing and cost-progressive reward staging are design cues for the routing controller; no cloud-model dependency fits the local-only stack, so only log as a pattern under routing.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M3: grounded against llama.cpp v13.1@b50185a54, epyc-orchestrator live state, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D04-A5": {
      "required_outcome": "Do not adopt SakanaCode as an outer shell (OpenCode GO primary, Pi fallback; its OpenAI-compatible endpoint support is unconfirmed in anchored text). Lift only the typed ModelBeforeCall/AfterResponse/ShortCircuit middleware vocabulary and Landlock doctor check as design references.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under decline: OpenCode is GO primary and Pi fallback; SakanaCode OpenAI-compatible endpoint is unconfirmed in anchored text; middleware vocabulary retained as reference only: grounded against llama.cpp v13.1@b50185a54, epyc-orchestrator live state, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D04-A6": {
      "required_outcome": "No action: GUI computer-use VLA is outside the coding/orchestration roles; any speech/multimodal interlocutor work should only note the planner-plus-0.8B-actuator split.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under decline: Dexter-1 0.8B desktop GUI computer-use VLA is outside local coding/orchestration roles: grounded against llama.cpp v13.1@b50185a54, epyc-orchestrator live state, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D04-A7": {
      "required_outcome": "No action: MCP plugin and platform adapters target desktop GUI control; no Wayland/X11 computer-use lane exists in the stack. Re-check only if a GUI-agent role is scoped.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under decline: Steelman-Labs/dexter desktop GUI MCP adapters have no Wayland/X11 computer-use lane in stack: grounded against llama.cpp v13.1@b50185a54, epyc-orchestrator live state, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D04-A8": {
      "required_outcome": "Re-encounter: Fugu now lists Fugu, Ultra, Max, Cyber behind one OpenAI-compatible API on TRINITY/Conductor; Max v2 (intake-4140) adds multi-stage cost-progressive RL and mid-response re-routing. Update the KB entry with v2 pricing ($1.0/$4.5/$0.1 per 1M) and keep as external routing reference; no local adoption since it needs cloud worker pools.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M3: grounded against llama.cpp v13.1@b50185a54, epyc-orchestrator live state, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D05-A1": {
      "required_outcome": "Propose one additional capped 1 G4-h matched DFusion/SlotMix feasibility arm within COLAB-DF2-BLOCK16-SWEEP-1, targeting Qwen4-35B-A3B only after explicit budget approval. Preserve the vanilla arm; require export/load/parity gates before spend and local full-vocab KLD plus paired MI210/Zen 5 throughput before any adoption.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['COLAB-DF2-DFUSION-AND-SPECO-HYGIENE-1'] with mechanically checkable acceptance criteria and hardware/KLD/Colab gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-DF2-DFUSION-AND-SPECO-HYGIENE-1",
          "task_text": "- [ ] **COLAB-DF2-DFUSION-AND-SPECO-HYGIENE-1** [non-inference] Update the `COLAB-DF2-BLOCK16-SWEEP-1` Phase-1 spec to add one capped `+1 G4-h` matched DFusion/SlotMix feasibility arm for Qwen4-35B-A3B (preserving the vanilla arm and gated on export/load/parity checks before spend; brings total committed Colab INF-89 budget to `8-17 G4-h` pending approval), fold `SpeCo` bounded feature-prefetch and separate `(accepted_tokens, verify_rounds, drafter_version)` logging at `+0 G4-h`, and diff `verl-SpeCo`'s standalone DFlash2 export fixture against our primary Qwen4 trainer (`COLAB-HEALING-KV-MAPS-PILOT-1` explicitly declined at `0 G4-h`).",
          "acceptance": "Updated COLAB-DF2-BLOCK16-SWEEP-1 spec + dry-run fixture check pass with explicit +1 G4-h cap and 0 spend on Healing/RL."
        }
      ]
    },
    "D05-A2": {
      "required_outcome": "Prepare experimental target-graph sparse accumulators and distinct post-residual SlotMix tensor/export contracts at dflash.cpp:711/1250/1413/1439, preserving Qwen4 attn_mix taps and sequence isolation. Gate any fused HIP/CPU implementation on reference parity, measured full-cycle capture/injection cost and +3% paired decode lower confidence bound; do not patch production.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['DF2-SLOTMIX-CAPTURE-CONTRACT-1'] with mechanically checkable acceptance criteria and hardware/KLD/Colab gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "DF2-SLOTMIX-CAPTURE-CONTRACT-1",
          "task_text": "- [ ] **DF2-SLOTMIX-CAPTURE-CONTRACT-1** [inference] Prepare experimental target-graph sparse feature accumulators and distinct post-residual SlotMix tensor/export contracts at `src/models/dflash.cpp:711/1250/1413/1439` preserving Qwen4 `attn_mix` taps and sequence isolation; gate any fused HIP/CPU implementation on reference parity, measured full-cycle capture/injection overhead, and >=+3% paired decode LCB (no production edits).",
          "acceptance": "Experimental contract + reference parity test pass with zero sequence leakage and measured capture/injection overhead receipt."
        }
      ]
    },
    "D05-A3": {
      "required_outcome": "Reuse bounded feature references/prefetch and record accepted tokens, verification rounds and drafter version separately in the fixed-target Colab training evaluation; acceptance fraction alone is not SpeCo acceptance length. Keep online freeze/Bubble Time integration behind an authorized RL run with measured idle windows, complete quota/publication accounting and a static-drafter control.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['COLAB-DF2-DFUSION-AND-SPECO-HYGIENE-1'] with mechanically checkable acceptance criteria and hardware/KLD/Colab gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-DF2-DFUSION-AND-SPECO-HYGIENE-1",
          "task_text": "- [ ] **COLAB-DF2-DFUSION-AND-SPECO-HYGIENE-1** [non-inference] Update the `COLAB-DF2-BLOCK16-SWEEP-1` Phase-1 spec to add one capped `+1 G4-h` matched DFusion/SlotMix feasibility arm for Qwen4-35B-A3B (preserving the vanilla arm and gated on export/load/parity checks before spend; brings total committed Colab INF-89 budget to `8-17 G4-h` pending approval), fold `SpeCo` bounded feature-prefetch and separate `(accepted_tokens, verify_rounds, drafter_version)` logging at `+0 G4-h`, and diff `verl-SpeCo`'s standalone DFlash2 export fixture against our primary Qwen4 trainer (`COLAB-HEALING-KV-MAPS-PILOT-1` explicitly declined at `0 G4-h`).",
          "acceptance": "Updated COLAB-DF2-BLOCK16-SWEEP-1 spec + dry-run fixture check pass with explicit +1 G4-h cap and 0 spend on Healing/RL."
        }
      ]
    },
    "D05-A4": {
      "required_outcome": "Use the supplied standalone DFlash2 example/tree as a component shortlist, then inspect pinned trainer/export/compatibility implementation and MI355X PR 83 before integration. Keep the existing Qwen4 trainer primary; compare saved-feature loading and export on frozen fixtures before proposing any engine replacement or local training.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['COLAB-DF2-DFUSION-AND-SPECO-HYGIENE-1'] with mechanically checkable acceptance criteria and hardware/KLD/Colab gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-DF2-DFUSION-AND-SPECO-HYGIENE-1",
          "task_text": "- [ ] **COLAB-DF2-DFUSION-AND-SPECO-HYGIENE-1** [non-inference] Update the `COLAB-DF2-BLOCK16-SWEEP-1` Phase-1 spec to add one capped `+1 G4-h` matched DFusion/SlotMix feasibility arm for Qwen4-35B-A3B (preserving the vanilla arm and gated on export/load/parity checks before spend; brings total committed Colab INF-89 budget to `8-17 G4-h` pending approval), fold `SpeCo` bounded feature-prefetch and separate `(accepted_tokens, verify_rounds, drafter_version)` logging at `+0 G4-h`, and diff `verl-SpeCo`'s standalone DFlash2 export fixture against our primary Qwen4 trainer (`COLAB-HEALING-KV-MAPS-PILOT-1` explicitly declined at `0 G4-h`).",
          "acceptance": "Updated COLAB-DF2-BLOCK16-SWEEP-1 spec + dry-run fixture check pass with explicit +1 G4-h cap and 0 spend on Healing/RL."
        }
      ]
    },
    "D05-A5": {
      "required_outcome": "Preserve the complete FlashREINFORCE recipe as a future controlled comparator, with stored actual behavior probabilities, trajectory masks, sample-mean reduction and failure/truncation/tool-call denominators. Qwen4 own-harness RL remains BLOCKED by HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO (-8.00 pp); no training/spend/active task is authorized by this source.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M2: grounded against llama.cpp v13.1@b50185a54, epyc-orchestrator live state, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D06-A1": {
      "required_outcome": "Inside QSA-GVR-TOPK-1's existing score-dump replay (LLAMA_QSA_TOPK_SCORE_DUMP, zero extra GPU), add a Lease-style certifiable-step metric: per step, test whether envelope max_j(s_\u03c4(j)+r_t\u00b7||k_j||) over omitted keys stays below the exact k-th score, using a ReLU-weighted Lipschitz bound for the DSA indexer (deepseek32.cpp:332-340). Report certified-step fraction at 32K/256K/704K; if <30% (expected given 0.55-0.60 overlap), file DROP for certified reuse.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['QSA-LEASE-AND-QUEST-OFFLINE-SCREEN-1'] with mechanically checkable acceptance criteria and hardware/KLD/Colab gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/long-context-program.md",
          "task_id": "QSA-LEASE-AND-QUEST-OFFLINE-SCREEN-1",
          "task_text": "- [ ] **QSA-LEASE-AND-QUEST-OFFLINE-SCREEN-1** [non-inference] Inside `QSA-GVR-TOPK-1`'s existing `LLAMA_QSA_TOPK_SCORE_DUMP` replay (zero extra GPU), compute BOTH: (a) a Lease certifiable-step metric testing whether the ReLU-weighted Lipschitz envelope over omitted DSA indexer keys (`src/models/deepseek32.cpp:332-340`) stays below the exact k-th score at 32K/256K/704K (file DROP for certified reuse if <30%), and (b) an offline Quest channel-extrema page-selection screen against dense attention and QSA/LSA at matched token/byte budgets with boundary, tail, mask, recall, and output-error controls.",
          "acceptance": "Zero-GPU offline replay receipt reports certified-step fraction at 32K/256K/704K and matched-budget Quest vs QSA/LSA recall/error tables with GO/DROP verdict."
        }
      ]
    },
    "D06-A2": {
      "required_outcome": "LSA-CPU decode_score_op (src/llama-lsa-cpu.cpp:441-468) rescans every bf16 index key with a linear score each step; run the same certified-fraction replay on LSA-CPU dumps when LSA-COVERAGE-PROXY-SCREEN-1 recaptures head-level dumps; no separate box. Lease is orthogonal to the coverage proxy (it certifies top-k, not attention mass), so keep it out of LSA-COVERAGE-PROXY-SCREEN-1's GO criteria.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M2: grounded against llama.cpp v13.1@b50185a54, epyc-orchestrator live state, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D06-A3": {
      "required_outcome": "No independent action; Rebase's multi-reference rebasing only matters if D06-A1 shows a material certified fraction. Its prefill-score bootstrap for batch joins is the relevant pattern for multi-row MTP/DFlash2 verify rows.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M2: grounded against llama.cpp v13.1@b50185a54, epyc-orchestrator live state, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D06-A4": {
      "required_outcome": "Monitor for code release and a verified HTML version; do not open a box. Any port needs attention-only mid-range seq_rm on hybrid memory (llama-memory-hybrid.cpp:218-224 currently fails these) plus a trained controller.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M2: grounded against llama.cpp v13.1@b50185a54, epyc-orchestrator live state, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D06-A5": {
      "required_outcome": "Do not create COLAB-HEALING-KV-MAPS-PILOT-1: intake-3881 is still 2612.15818v1, with no new data, a 1.6-2.3x decode slowdown, and 268 MB of maps; its healing objective already rides inside the COLAB-PHOTON-KV-COMPRESSOR-27B-1 smoke via COLAB-PHOTON-DISTILL-OBJECTIVE-PREP-1 [x]. Keep it behind PHOTON (0 new G4-h).",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under decline: intake-3881 remains 2612.15818v1 with 1.6-2.3x decode slowdown and 268 MB maps; healing distillation already rides inside the queued Photon 27B KV compressor smoke at 0 new G4-h: grounded against llama.cpp v13.1@b50185a54, epyc-orchestrator live state, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D07-A1": {
      "required_outcome": "Audit the live :8070 Qwen4 launch: Q4_K_M ships its own table (shard 3, 4.9 GB) with --no-mmap -ngl 99 and no -ot; test -ot per_layer_token_embd=CPU and --ple Q8_0 table in a one-slot A/B, gated on KLD vs A/A floor and decode tok/s with n.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['QWEN4-PLE-OFFLOAD-AND-Q8-AB-1'] with mechanically checkable acceptance criteria and hardware/KLD/Colab gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/quantization-and-low-bit.md",
          "task_id": "QWEN4-PLE-OFFLOAD-AND-Q8-AB-1",
          "task_text": "- [ ] **QWEN4-PLE-OFFLOAD-AND-Q8-AB-1** [inference] Audit live `:8070` Qwen4-35B-A3B `Q4_K_M` launch (shard-3 `per_layer_token_embd` 4.9 GB currently GPU-resident via `--no-mmap -ngl 99` with no `-ot`) and run a controlled one-slot paired A/B testing `-ot per_layer_token_embd=CPU` and Unsloth `--ple` `Q8_0` table swap, gated on full-vocab KLD vs A/A floor and paired decode tok/s with `n` (treating Unsloth MTP 0.89/0.68/0.49 as prior only).",
          "acceptance": "One-slot A/B receipt reports VRAM saved, full-vocab KLD vs A/A floor, and paired decode tok/s with clear GO/DROP decision."
        }
      ]
    },
    "D07-A2": {
      "required_outcome": "Treat Unsloth MTP acceptance (0.89/0.68/0.49) as a prior only; measure alpha on our fork before sizing n-max, per alpha-before-specdec rule.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M2: grounded against llama.cpp v13.1@b50185a54, epyc-orchestrator live state, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D08-A1": {
      "required_outcome": "Monitor cross-modal retrieval: revisit if paired scene views and a reproducible pretrained checkpoint become available; compare against existing CLIP retrieval on held-out image-text queries.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M3: grounded against llama.cpp v13.1@b50185a54, epyc-orchestrator live state, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D08-A2": {
      "required_outcome": "Keep the pixel/action world-model training recipe as background; revisit if a visual control workload and action trajectories become available.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under K1: grounded against llama.cpp v13.1@b50185a54, epyc-orchestrator live state, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D08-A3": {
      "required_outcome": "Monitor for a supported video encoder and an actual video retrieval workload; token dropping is a training method, not a serving speed claim.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M3: grounded against llama.cpp v13.1@b50185a54, epyc-orchestrator live state, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D08-A4": {
      "required_outcome": "Retain as background for a future action-conditioned visual planner; simulated control gains do not establish an LLM routing improvement.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under K1: grounded against llama.cpp v13.1@b50185a54, epyc-orchestrator live state, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D08-A5": {
      "required_outcome": "Monitor if JEPA representation training is commissioned: measure encoder variation and effective rank as well as projector output before considering SADL.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M3: grounded against llama.cpp v13.1@b50185a54, epyc-orchestrator live state, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D08-A6": {
      "required_outcome": "Keep the identifiability warning as background for routing evaluations; shared-disturbance assumptions are unverified for request traffic.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under K1: grounded against llama.cpp v13.1@b50185a54, epyc-orchestrator live state, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "D08-A7": {
      "required_outcome": "Monitor for an action-conditioned planner with recorded transitions; graph connectivity and edge costs need domain-specific validation before transfer.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M3: grounded against llama.cpp v13.1@b50185a54, epyc-orchestrator live state, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "W1A-A1": {
      "required_outcome": "Do not port cp.async pipeline (gfx90a lacks it). Borrow only expert-ordered tile scheduling + mean-tokens/expert width dispatch as an A/B against W32W gfx90a MUL_MAT_ID prefill; gate on futility look.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M1: grounded against llama.cpp v13.1@b50185a54, epyc-orchestrator live state, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "W1A-A2": {
      "required_outcome": "Use hasGFX90AInsts MFMA/DGEMM wait-state tables and the gfx90a DGEMM->VMEM 2-wait-state bug as ground truth for any hand-written gfx90a asm; add as an advisory rule candidate to the wave64 static gate.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['AKX-GFX90A-HAZARD-AND-RECEIPT-GATE-1'] with mechanically checkable acceptance criteria and hardware/KLD/Colab gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "AKX-GFX90A-HAZARD-AND-RECEIPT-GATE-1",
          "task_text": "- [ ] **AKX-GFX90A-HAZARD-AND-RECEIPT-GATE-1** [non-inference] Extend the read-only disassembly gate with an advisory CDNA2 `gfx90a` CFG hazard audit (reusing CFG dataflow across fallthrough/branches/backedges, distinguishing `vmcnt`/`lgkmcnt` completion from fixed issue spacing, grounded in LLVM `GCNHazardRecognizer.cpp` `hasGFX90AInsts` MFMA/DGEMM wait-state tables, 5-wait-state VALU->SGPR->VMEM rule, and `gfx90a` DGEMM->VMEM 2-wait-state bug), add offline ISA fixtures (outstanding `s_load` destination overwrite, unsupported-ISA rejection, descriptor byte comparison, NaN failures), and add `MEAKO` structured fields (`direction`, `parent_rev`, `measured_bottleneck`, `counter_availability`, `falsifier`) to bounded manual kernel receipts while preserving `MegaVerify-HIP` separately and keeping the retired AutoKernel loop HARD-HELD.",
          "acceptance": "Advisory gfx90a hazard audit + offline ISA negative fixtures + receipt schema pass targeted pytest with zero AutoKernel loop activation."
        }
      ]
    },
    "W1A-A3": {
      "required_outcome": "Add a regression check: any cached quantized activation copy must be validated by source identity AND batch length; add a dim-dependent (1024 vs 2048) case to the corpus.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['SPEC-CACHE-IDENTITY-AND-PARITY-CORPUS-1'] with mechanically checkable acceptance criteria and hardware/KLD/Colab gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/benchmark-suites.md",
          "task_id": "SPEC-CACHE-IDENTITY-AND-PARITY-CORPUS-1",
          "task_text": "- [ ] **SPEC-CACHE-IDENTITY-AND-PARITY-CORPUS-1** [non-inference] Extend offline speculative/PLE regression fixtures to validate cached quantized-activation source identity AND batch length jointly (adding dim-1024 vs dim-2048 coverage from `llm.asm#316`) plus PLE/MTP boundary checks comparing batch-1 vs verify logits/state, large vs small prefill chunks, and fresh-process long-context repeats before timing.",
          "acceptance": "New identity/batch-length and PLE/MTP boundary regression tests pass deterministically on synthetic and frozen fixtures."
        }
      ]
    },
    "W1A-A4": {
      "required_outcome": "Decline as a runner (NVIDIA-only); lift only the paired gold-vs-solution design and anti-cache/input-isolation tests into the MI210 kernel gate.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under decline: NVIDIA-only CUDA 13 runner is non-portable to gfx90a; paired gold-vs-solution and anti-cache/input-isolation patterns are lifted separately into the MI210 HIP PR benchmark corpus: grounded against llama.cpp v13.1@b50185a54, epyc-orchestrator live state, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "W1B-A1": {
      "required_outcome": "Add sampled-versus-greedy distribution checks to a future ROCm drafter co-training port; record visibility, IPC memory and collect/train/publish revisions. Compare trained and frozen with matched seeds and end-to-end cost.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M2: grounded against llama.cpp v13.1@b50185a54, epyc-orchestrator live state, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "W1B-A2": {
      "required_outcome": "When the local RL pilot gate clears, audit actual behavior logprobs, assistant-token masks and MoE route replay on fixed trajectories before any training; repository landing page alone does not establish those contracts.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed cleanly under M2: grounded against llama.cpp v13.1@b50185a54, epyc-orchestrator live state, and active handoffs with zero silent drop.",
      "task_refs": []
    },
    "W1B-A3": {
      "required_outcome": "Screen Quest extrema page selection offline on frozen full-key/query captures against dense attention and existing QSA/LSA selections at matched token and byte budgets; include boundary, tail, mask, recall and output-error controls and held-out traces.",
      "review_status": "preserved",
      "review_basis": "Bound directly to Stage-3 proposed task(s) ['QSA-LEASE-AND-QUEST-OFFLINE-SCREEN-1'] with mechanically checkable acceptance criteria and hardware/KLD/Colab gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/long-context-program.md",
          "task_id": "QSA-LEASE-AND-QUEST-OFFLINE-SCREEN-1",
          "task_text": "- [ ] **QSA-LEASE-AND-QUEST-OFFLINE-SCREEN-1** [non-inference] Inside `QSA-GVR-TOPK-1`'s existing `LLAMA_QSA_TOPK_SCORE_DUMP` replay (zero extra GPU), compute BOTH: (a) a Lease certifiable-step metric testing whether the ReLU-weighted Lipschitz envelope over omitted DSA indexer keys (`src/models/deepseek32.cpp:332-340`) stays below the exact k-th score at 32K/256K/704K (file DROP for certified reuse if <30%), and (b) an offline Quest channel-extrema page-selection screen against dense attention and QSA/LSA at matched token/byte budgets with boundary, tail, mask, recall, and output-error controls.",
          "acceptance": "Zero-GPU offline replay receipt reports certified-step fraction at 32K/256K/704K and matched-budget Quest vs QSA/LSA recall/error tables with GO/DROP verdict."
        }
      ]
    }
  },
  "proposed_tasks": [
    {
      "owner": "handoffs/active/cpu-decode-roofline-program.md",
      "task_text": "- [ ] **CPU-TINYBLAS-N67-TAIL-1** [inference] Generalize the fork's `n==5` single-pass `gemm4xN` (`0d270f99b` in `ggml/src/ggml-cpu/llamafile/sgemm.cpp`) to `n=6,7` by folding narrow tail tiles into the same job loop (PR #34844 pattern: tail-free exact-multiple instance, `ALWAYS_INLINE` block); certify bit-exact parity across `Q8_0`/`Q4_0`/`Q5_0`/`IQ4_NL` and paired Zen 5 48T MTP/DFlash verify throughput (GO >=3% verify gain at 0 diff, else DROP)."
    },
    {
      "owner": "handoffs/active/autokernel-loop.md",
      "task_text": "- [ ] **HIP-GATED-RMSNORM-SIGMOID-VIEW-1** [inference] On an experimental branch off v13.1 once the AK-TF2 witness parser clears, extend G5 fused gated RMSNorm (`ggml/src/ggml-cuda/norm.cu`) to `SIGMOID` and add `CONT(view)->SIGMOID->MUL` in-place read for the `qwen4exp`/`qwen3next` attention gate (`src/models/qwen4exp.cpp:1443/1476`) reusing PR #34808's overlap/alias guard under `GGML_USE_HIP`; certify bit-identical logits and paired MI210 prefill speedup."
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **DF2-QWEN4-VOCAB-EXPORT-FIX-1** [non-inference] Port llama.cpp PR #34791's shared BPE vocab writer fix (eliminating cross-class `target_cls.set_vocab(self)` zero-arg `super()` `TypeError`) into `llama.cpp` `conversion/qwen.py` (`DFlashModel`) and `conversion/qwen4exp.py`, and smoke-verify Qwen4-35B-A3B draft tokenizer GGUF export before `COLAB-DF2-BLOCK16-SWEEP-1` exports a drafter."
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-DF2-DFUSION-AND-SPECO-HYGIENE-1** [non-inference] Update the `COLAB-DF2-BLOCK16-SWEEP-1` Phase-1 spec to add one capped `+1 G4-h` matched DFusion/SlotMix feasibility arm for Qwen4-35B-A3B (preserving the vanilla arm and gated on export/load/parity checks before spend; brings total committed Colab INF-89 budget to `8-17 G4-h` pending approval), fold `SpeCo` bounded feature-prefetch and separate `(accepted_tokens, verify_rounds, drafter_version)` logging at `+0 G4-h`, and diff `verl-SpeCo`'s standalone DFlash2 export fixture against our primary Qwen4 trainer (`COLAB-HEALING-KV-MAPS-PILOT-1` explicitly declined at `0 G4-h`)."
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **DF2-SLOTMIX-CAPTURE-CONTRACT-1** [inference] Prepare experimental target-graph sparse feature accumulators and distinct post-residual SlotMix tensor/export contracts at `src/models/dflash.cpp:711/1250/1413/1439` preserving Qwen4 `attn_mix` taps and sequence isolation; gate any fused HIP/CPU implementation on reference parity, measured full-cycle capture/injection overhead, and >=+3% paired decode LCB (no production edits)."
    },
    {
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "task_text": "- [ ] **QWEN4-PLE-OFFLOAD-AND-Q8-AB-1** [inference] Audit live `:8070` Qwen4-35B-A3B `Q4_K_M` launch (shard-3 `per_layer_token_embd` 4.9 GB currently GPU-resident via `--no-mmap -ngl 99` with no `-ot`) and run a controlled one-slot paired A/B testing `-ot per_layer_token_embd=CPU` and Unsloth `--ple` `Q8_0` table swap, gated on full-vocab KLD vs A/A floor and paired decode tok/s with `n` (treating Unsloth MTP 0.89/0.68/0.49 as prior only)."
    },
    {
      "owner": "handoffs/active/autokernel-akx-program.md",
      "task_text": "- [ ] **AKX-GFX90A-HAZARD-AND-RECEIPT-GATE-1** [non-inference] Extend the read-only disassembly gate with an advisory CDNA2 `gfx90a` CFG hazard audit (reusing CFG dataflow across fallthrough/branches/backedges, distinguishing `vmcnt`/`lgkmcnt` completion from fixed issue spacing, grounded in LLVM `GCNHazardRecognizer.cpp` `hasGFX90AInsts` MFMA/DGEMM wait-state tables, 5-wait-state VALU->SGPR->VMEM rule, and `gfx90a` DGEMM->VMEM 2-wait-state bug), add offline ISA fixtures (outstanding `s_load` destination overwrite, unsupported-ISA rejection, descriptor byte comparison, NaN failures), and add `MEAKO` structured fields (`direction`, `parent_rev`, `measured_bottleneck`, `counter_availability`, `falsifier`) to bounded manual kernel receipts while preserving `MegaVerify-HIP` separately and keeping the retired AutoKernel loop HARD-HELD."
    },
    {
      "owner": "handoffs/active/benchmark-suites.md",
      "task_text": "- [ ] **SPEC-CACHE-IDENTITY-AND-PARITY-CORPUS-1** [non-inference] Extend offline speculative/PLE regression fixtures to validate cached quantized-activation source identity AND batch length jointly (adding dim-1024 vs dim-2048 coverage from `llm.asm#316`) plus PLE/MTP boundary checks comparing batch-1 vs verify logits/state, large vs small prefill chunks, and fresh-process long-context repeats before timing."
    },
    {
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "task_text": "- [ ] **HIP-VERIFY-DEDUP-AND-UNFUSED-GATE-1** [inference] Audit live HIP paired/dense verify dispatch on MI210 for any remaining duplicated weight decode or batch-dependent arithmetic order (only extending a proven uncovered quant/shape in a future experimental build after ISA and parity gates), and extend the Qwen4 HC fusion screen with `KernelFuser`'s per-shape fastest-valid-unfused comparator and predeclared headroom/ABBA decision rule."
    },
    {
      "owner": "handoffs/active/amd-upstream-contribution.md",
      "task_text": "- [ ] **AMD-UP-HIP-PR-BENCH-CORPUS-1** [non-inference] Mine a frozen sample of merged `llama.cpp` HIP performance PRs into reproducible source/gold task packages with infrastructure fingerprints, paired gold-vs-solution validation, and anti-cache/input-isolation checks lifted from `SWE-KERNEL-BENCH` (declining NVIDIA-only `swe-kernel-bench-harness` as a runner; recording all extraction/execution failures and measured regressions honestly)."
    },
    {
      "owner": "handoffs/active/long-context-program.md",
      "task_text": "- [ ] **QSA-LEASE-AND-QUEST-OFFLINE-SCREEN-1** [non-inference] Inside `QSA-GVR-TOPK-1`'s existing `LLAMA_QSA_TOPK_SCORE_DUMP` replay (zero extra GPU), compute BOTH: (a) a Lease certifiable-step metric testing whether the ReLU-weighted Lipschitz envelope over omitted DSA indexer keys (`src/models/deepseek32.cpp:332-340`) stays below the exact k-th score at 32K/256K/704K (file DROP for certified reuse if <30%), and (b) an offline Quest channel-extrema page-selection screen against dense attention and QSA/LSA at matched token/byte budgets with boundary, tail, mask, recall, and output-error controls."
    },
    {
      "owner": "handoffs/active/harness-program.md",
      "task_text": "- [ ] **HARNESS-FAILURE-CODE-TAGGER-1** [non-inference] Build a zero-GPU offline trajectory tagger reusing `TraceGym`'s failure-code taxonomy (e.g. declaring success without independent check, stale edit, loop stall) over saved `epyc-orchestrator` and `UFH-CLIENT-SPIKE-1` traces to identify prescriptive-scaffold fixes (Qwen4 own-harness RL remains BLOCKED by `HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO -8.00 pp`; 0 Colab G4-h)."
    }
  ]
}
```
