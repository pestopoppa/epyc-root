# 2026-12-16 — Daily Research Intake (`intake-20261216-dec16`)

## Summary
- **Scope:** Dec 16, 2026 Morning Brief — `38` submitted sources (`36` brand-new primary `intake-4125..4160` + `2` exact KB re-encounters `intake-728` Fugu Max v2 and `intake-3881` Healing) + `7` Stage-2b Wave-1 literature expansions (`intake-4161..4167`: `llama.cpp#34310`, LLVM `GCNHazardRecognizer.cpp`, `llm.asm#316`, `IBM/swe-kernel-bench-harness`, `verl-SpeCo#83`, `NVIDIA-NeMo/labs-molt`, `Quest 2406.10774v2`) = **`45` evaluated entries (`43` new)**.
- **Verification:** `41/43` new entries cryptographically anchored in `vidya/raw-anchors` (`162/162` `found: true`, `0` missing/mismatched); `2` honestly kept `stage1-unverified` (`intake-4135` inline bare-metal swarm showcase, `intake-4151` KV-Cheese `2612.22802v1` native HTML 404 PDF-only — zero unverified numbers quoted in Stage 3/4). Independent 4-batch Haiku SC76 entailment audit returned **`0` `not_entailed`, `0` `swapped_index`** (`8` mid-word quote truncations expanded to full sentence boundaries and re-verified).
- **Stage-4 Validation:** `validate_intake.sh --plan-file ... --session-file ...` **`EXIT=0`** (`OK: Taxonomy valid, 4163 index entries validated`), `index_state.py --check` **`0 problem(s)`**, **`12/12` fresh sidecar briefs (`0` DIFF-GATE failures)**.
- **Colab INF-89 Budget:** Committed ceiling updated `8–18 h` -> **`9–19 h`** (`+1 G4-h` capped matched DFusion/SlotMix arm in `COLAB-DF2-BLOCK16-SWEEP-1`, `0` burned of `~200 G4-h/mo`); standalone `COLAB-HEALING-KV-MAPS-PILOT-1` (`intake-3881`) **DECLINED** (`0` G4-h); Qwen4 own-harness RL (`FlashREINFORCE`/`TraceGym`) stays **BLOCKED** behind `HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO (-8.00 pp)`.

## Landed Work Packages (`12` Boxes — `7 [non-inference]`, `5 [inference]`) & Dispatch Triage
Live serving stack + AutoPilot Wave 20 (`T1632`) is active on MI210 GPU0/GPU1 and Nodes 2+3 48T CPU, so all `7 [non-inference]` boxes are dispatched for immediate spare-core execution (`16-31`) while the `5 [inference]` boxes are staged/queued cleanly for the next inter-wave/v14 window:

### Immediate Execution (`7 [non-inference]` -> `S3` / `S0`)
1. `DF2-QWEN4-VOCAB-EXPORT-FIX-1` (`handoffs/active/colab-training-program.md`, `epyc-llama`) — Port `llama.cpp#34791` shared BPE vocab writer fix before Qwen4 DFlash2 GGUF export.
2. `COLAB-DF2-DFUSION-AND-SPECO-HYGIENE-1` (`handoffs/active/colab-training-program.md`, `epyc-inference-research`) — Update `COLAB-DF2-BLOCK16-SWEEP-1` Phase-1 spec/manifest (`+1 G4-h` capped DFusion arm + `0 G4-h` SpeCo prefetch/telemetry + `verl-SpeCo` export diff).
3. `AKX-GFX90A-HAZARD-AND-RECEIPT-GATE-1` (`handoffs/active/autokernel-akx-program.md`, `epyc-inference-research`) — Advisory CDNA2 `gfx90a` CFG hazard audit grounded in LLVM `GCNHazardRecognizer.cpp` + negative ISA fixtures + `MEAKO` receipt schema (AutoKernel loop stays hard-held).
4. `SPEC-CACHE-IDENTITY-AND-PARITY-CORPUS-1` (`handoffs/active/benchmark-suites.md`, `epyc-inference-research`) — Joint `(source_identity, batch_length)` dim-1024/2048 regression fixtures (`llm.asm#316`) + PLE/MTP verify boundary corpus (`llm.asm#292`).
5. `AMD-UP-HIP-PR-BENCH-CORPUS-1` (`handoffs/active/amd-upstream-contribution.md`, `epyc-inference-research`) — Mine `>=5` merged `llama.cpp` HIP performance PRs into frozen MI210 task packages (`SWE-KERNEL-BENCH` packaging/anti-cache rules; NVIDIA runner declined).
6. `QSA-LEASE-AND-QUEST-OFFLINE-SCREEN-1` (`handoffs/active/long-context-program.md`, `epyc-inference-research`) — Zero-GPU offline replay on `QSA-GVR-TOPK-1` score dumps for Lease certified-step fraction (`32K/256K/704K`, DROP `<30%`) + matched-budget Quest channel-extrema baseline (`intake-4167`).
7. `HARNESS-FAILURE-CODE-TAGGER-1` (`handoffs/active/harness-program.md`, `epyc-orchestrator`) — Zero-GPU offline `TraceGym` failure-code trajectory tagger over saved orchestrator / `UFH-CLIENT-SPIKE-1` traces (zero overlap with live Wave 20 `epyc-orchestrator@54f8e9bb` hot paths).

### Staged / Queued Next Silicon Window (`5 [inference]` -> `S1` GPU / `S2` CPU)
- **S2 (`EPYC 9655 CPU`, 1 box):**
  8. `CPU-TINYBLAS-N67-TAIL-1` (`handoffs/active/cpu-decode-roofline-program.md`, `epyc-llama`) — Extend existing `n==5` `gemm4xN` (`0d270f99b`) to `n=6,7` (`#34844`) for bit-exact Zen 5 `48T` `Q8_0` verify.
- **S1 (`MI210 Pure-GPU`, 4 boxes):**
  9. `HIP-GATED-RMSNORM-SIGMOID-VIEW-1` (`handoffs/active/autokernel-loop.md`, `epyc-llama`) — Extend G5 gated RMSNorm to `SIGMOID` + `CONT(view)->SIGMOID->MUL` in-place read for `qwen4exp.cpp` under `GGML_USE_HIP` (`#34808`, after AK-TF2 witness parser clears).
  10. `DF2-SLOTMIX-CAPTURE-CONTRACT-1` (`handoffs/active/speculative-decoding.md`, `epyc-llama`) — Experimental target-graph sparse accumulators + SlotMix tensor/export contracts at `src/models/dflash.cpp` (parity + `>=+3%` LCB gate).
  11. `QWEN4-PLE-OFFLOAD-AND-Q8-AB-1` (`handoffs/active/quantization-and-low-bit.md`, `epyc-llama`) — One-slot A/B of `-ot per_layer_token_embd=CPU` and Unsloth `--ple Q8_0` table swap on `:8070` Qwen4-35B-A3B `Q4_K_M` (4.9 GB shard-3 PLE; KLD + decode tok/s gated).
  12. `HIP-VERIFY-DEDUP-AND-UNFUSED-GATE-1` (`handoffs/active/kernel-champion-and-promotion.md`, `epyc-llama`) — Audit live MI210 HIP paired/dense verify dispatch + add `KernelFuser` per-shape fastest-valid-unfused comparator to Qwen4 HC fusion screen.

## Durable Artifacts
- Deep dives & approved plan: `research/deep-dives/intake-20261216-dec16/{README.md,stage3-plan.md,d01.md..d08.md,w1a.md,w1b.md}`
- KB index: `research/intake_index.yaml` (`intake-4125..4167` + `intake-728`/`3881` re-encounters)
- Sidecar briefs: `handoffs/active/briefs/{12 new briefs}.md`
