# Research Intake Run — 2026-12-02 Morning Brief (25 URLs + 2 Inline + 4-Sweep Expansion)

**Date:** 2026-12-02
**Baseline Hardware Era:** `E22-cpu-membw-ddr5-5600-20261129` — AMD EPYC 9655 (96C/192T, Zen 5 AVX-512, NPS4, 1.13 TB DDR5-5600 `485.9–539.3 GB/s`, Ubuntu GLIBC `2.39`) + AMD Instinct MI210 (`gfx90a`, CDNA2, wave64, 64 KiB LDS, 8 MiB L2, 104 CUs, no FP8, 64 GiB HBM2e `1.6 TB/s`, PCIe Gen4 `~24 GB/s`, ROCm 6.2).
**Baseline Kernel & Repo HEADs:** Frozen `v10` (`ffc1bac82`), GPU Champion `C27-r9` (`273ee24c3`, preceded by `C27-r8` `d3c836d57`), CPU Champion `C27-r7-cpu` (`080508230`), `epyc-root@6218fc00b7f1` (`lane_head`), `epyc-orchestrator@43feb9607fc2`, `epyc-inference-research@4bff7efb22e9`, `llama.cpp-experimental@0db32c06e3e5`.
**Entries Staged:** **50 new sequential entries** (`intake-3285` .. `intake-3334`: `48` `dive-verified` + `2` honest `stage1-unverified` [`intake-3308` quarantined inline `vulkan_tf` X follow-ups, `intake-3309` quarantined inline RTX 4090 Looped-Flash-Next review]) + **4 existing-entry re-encounter updates** (`intake-1360` [`earendil-works/pi`, Wave 4 duplicate prevented per `SKILL.md` §2b], `intake-2116` [`DeepInfer` extended by commit `7008148`], `intake-3041` [`arXiv:2611.34147v1` unchanged], `intake-3144` [`arXiv:2611.33896v1` unchanged]) across **4 Stage-2 sweeps** (Wave Cap 4 closed cleanly; Wave 3 byte-identical redirect duplicate `agentic-coding-envs` → `intake-3315` also prevented).
**Verification:** **247 / 247** new raw anchors mechanically verified against retained source bytes (`EPYC_VIDYA_RAW_ANCHOR_ROOT=/mnt/raid0/llm/state/vidya/raw-anchors`, `validate_intake.sh --check-anchors --write-marks` & `--check-lane-anchors`); **247 / 247** per-claim second-reader entailment checks completed (**175 `yes`, 72 `partial`, 0 `no`** after fixing 37 1-based `claim_index` offsets in Sweeps 2B/3B caught by the second reader; compound multi-anchor partials disclosed in `stage3-plan.md`).
**Subagent Accounting (Tiered Model Routing):** `7` `haiku` (4 Stage-1 fetch/dedup/metadata workers + 3 per-claim second-reader entailment passes) + `7` `sonnet` (Stage-2 Sweeps 1C/1D/2A/2B/3A/3B/4A systems, quant, eval, harness, & expansion dives) + `3` `opus` (Stage-2 Sweeps 1A/1B/2C hard kernel ISA/math, MoE, spec-dec, & tool-speculation dives) = **17 total subagents** (plus Stage-3 plan drafted directly by the main integrator thread, Neon XHigh).

## Deep-Dive Files (10 Topic Reports + Stage-3 Plan)

| Sweep | File | Entries Covered |
|---|---|---|
| Sweep 1A | [`sweep1a-kernels-hrx-compounding-llamacpp-nvdriver.md`](sweep1a-kernels-hrx-compounding-llamacpp-nvdriver.md) | `intake-3285`, `3286`, `3287`, `3288`, `3290`, `3291`, `3292`, `3293`, `3294`, `3308` |
| Sweep 1B | [`sweep1b-rankserve-deepinfer-looped-speculativeloop.md`](sweep1b-rankserve-deepinfer-looped-speculativeloop.md) | `intake-2116` (upd), `intake-3144` (upd), `intake-3289`, `3295`, `3296`, `3297`, `3298`, `3309` |
| Sweep 1C | [`sweep1c-tenet-kveviction-greedynoise-qwer.md`](sweep1c-tenet-kveviction-greedynoise-qwer.md) | `intake-3041` (upd), `intake-3301`, `3302`, `3304`, `3306`, `3307` |
| Sweep 1D | [`sweep1d-ultraterminal-inklingpi-fastanything-swan.md`](sweep1d-ultraterminal-inklingpi-fastanything-swan.md) | `intake-3299`, `3300`, `3303`, `3305` |
| Sweep 2A | [`sweep2a-loom-compounding-qwer-laquant.md`](sweep2a-loom-compounding-qwer-laquant.md) | `intake-3310`, `3311`, `3312`, `3313`, `3314` |
| Sweep 2B | [`sweep2b-harness-quarantine-inkling-gguf-dspark-looped-eval.md`](sweep2b-harness-quarantine-inkling-gguf-dspark-looped-eval.md) | `intake-3315`, `3316`, `3317`, `3318`, `3319`, `3320` |
| Sweep 2C | [`sweep2c-spork-aospec-partool-kveviction-batchinv.md`](sweep2c-spork-aospec-partool-kveviction-batchinv.md) | `intake-3321`, `3322`, `3323`, `3324`, `3325` |
| Sweep 3A | [`sweep3a-specactions-pard-loom-workflows.md`](sweep3a-specactions-pard-loom-workflows.md) | `intake-3326`, `3327`, `3328`, `3329` |
| Sweep 3B | [`sweep3b-coding-envs-inkling-ggufs.md`](sweep3b-coding-envs-inkling-ggufs.md) | `intake-3315` (redirect dup caught), `intake-3330`, `3331` |
| Sweep 4A | [`sweep4a-amd-pard-loom-qwen-inkling-preview-pi.md`](sweep4a-amd-pard-loom-qwen-inkling-preview-pi.md) | `intake-1360` (dup caught & upd), `intake-3332`, `3333`, `3334` |
| Stage 3 | [`stage3-plan.md`](stage3-plan.md) | Audited Stage-3 `format_version: 2` action plan (`P1`–`P17`, `M1`–`M6`, `K1`–`K3`, 19-row steering reconciliation) |

## Complete 50-Entry New Catalog (`intake-3285` .. `intake-3334`)

| ID | Sweep | Expanded From | Title | Verdict | Verification | Anchors |
|---|---|---|---|---|---|---:|
| `intake-3285` | 1 (Primary) | — | HRX System (Loom compiler, shared runtime, libamdf, libhrx) | `worth_investigating` | `dive-verified` | 5 |
| `intake-3286` | 1 (Primary) | — | CompoundingKernel: Self-Improving from Zero to First | `adopt_patterns` | `dive-verified` | 6 |
| `intake-3287` | 1 (Primary) | — | CUDA: optimize f16 conversion when using kv_rows (#33427) | `worth_investigating` | `dive-verified` | 5 |
| `intake-3288` | 1 (Primary) | — | ggml-cuda : optimize mmvq nwarps for Pascal DP4A (#25479) | `worth_investigating` | `dive-verified` | 4 |
| `intake-3289` | 1 (Primary) | — | RankServe: Rank-Aware CPU-GPU Scheduling for Memory-Constrained MoE Serving | `worth_investigating` | `dive-verified` | 5 |
| `intake-3290` | 1 (Primary) | — | nvdriver: clean-room #![no_std] Rust NVIDIA Linux kernel driver | `worth_investigating` | `dive-verified` | 6 |
| `intake-3291` | 1 (Primary) | — | open-gpu-kernel-modules (tinygrad fork, 565.57.01-p2p branch) | `worth_investigating` | `dive-verified` | 3 |
| `intake-3292` | 1 (Primary) | — | open-gpu-kernel-modules: P2P for GeForce (QuixiAI fork) | `worth_investigating` | `dive-verified` | 4 |
| `intake-3293` | 1 (Primary) | — | NVIDIA driver 615.71.09 with P2P for RTX 30/40/50 (EKI patch) | `worth_investigating` | `dive-verified` | 3 |
| `intake-3294` | 1 (Primary) | — | rtx-p2p: PCIe P2P on RTX 5090 via GSP firmware registry key | `worth_investigating` | `dive-verified` | 4 |
| `intake-3295` | 1 (Primary) | — | DeepInfer commit 7008148 — graph-captured target sampling/verification, hugepage KV, over… | `worth_investigating` | `dive-verified` | 6 |
| `intake-3296` | 1 (Primary) | — | alesha-pro/Looped-Qwen3.8-Flash-Next (HF model card) | `worth_investigating` | `dive-verified` | 6 |
| `intake-3297` | 1 (Primary) | — | alesha-pro/Strata feat/looped-qwen4exp (engine + vLLM plugin) | `worth_investigating` | `dive-verified` | 5 |
| `intake-3298` | 1 (Primary) | — | Speculative Loop: An Empirical Analysis of Draft Depth for Loop Transformers | `worth_investigating` | `dive-verified` | 5 |
| `intake-3299` | 1 (Primary) | — | UltraTerminal (harness-hub dataset card): 2,597 runnable agent tasks for RL | `worth_investigating` | `dive-verified` | 6 |
| `intake-3300` | 1 (Primary) | — | Inkling-2-Mini-pi-adapted: LoRA adapter trained with AsyncGRPO for the pi coding agent | `adopt_patterns` | `dive-verified` | 6 |
| `intake-3301` | 1 (Primary) | — | Tenet-Qwen3.6-35B-A3B-Abliterated-Unslop-v3-GGUF | `worth_investigating` | `dive-verified` | 6 |
| `intake-3302` | 1 (Primary) | — | Tenet Lab (tenet-lab) | `worth_investigating` | `dive-verified` | 4 |
| `intake-3303` | 1 (Primary) | — | fast-anything: profile an app, port its hot functions to Rust with a coding agent, verify… | `adopt_patterns` | `dive-verified` | 6 |
| `intake-3304` | 1 (Primary) | — | Evaluating KV-Cache Eviction Policies for LLM Agents: The Effect on the Shared System Pro… | `worth_investigating` | `dive-verified` | 7 |
| `intake-3305` | 1 (Primary) | — | Speculate Wide, Answer Narrow: Lossless Speculative Tool Execution for Reasoning Agents | `adopt_patterns` | `dive-verified` | 6 |
| `intake-3306` | 1 (Primary) | — | Where Greedy Evaluation Noise Comes From: Request Order, Compile Cache, Device, and Serve… | `worth_investigating` | `dive-verified` | 6 |
| `intake-3307` | 1 (Primary) | — | QWER: Quantized Weights and Errors in Reasoning at Three Bits | `worth_investigating` | `dive-verified` | 5 |
| `intake-3308` | 1 (Primary) | — | vulkan_tf follow-ups (@ashxhart thread replies, 2026-11-29 to 2026-12-01) | `worth_investigating` | `stage1-unverified` | 0 |
| `intake-3309` | 1 (Primary) | — | Third-party review: Looped Qwen3.8-Flash-Next on one RTX 4090 (IQ3_S, T=1/2/3) | `worth_investigating` | `stage1-unverified` | 0 |
| `intake-3310` | 2 (Wave 2) | intake-3285 | HRX Loom Library (ROCm official Loom model implementations) | `worth_investigating` | `dive-verified` | 5 |
| `intake-3311` | 2 (Wave 2) | intake-3285 | Loom Target support (ratings by hardware target) | `worth_investigating` | `dive-verified` | 6 |
| `intake-3312` | 2 (Wave 2) | intake-3286 | CompoundingKernel Explorer (HF Space for CompoundingKernel, SOL-ExecBench on B200) | `worth_investigating` | `dive-verified` | 5 |
| `intake-3313` | 2 (Wave 2) | intake-3307 | QWER: quantization experiment code and manuscript (Quantized Weights and Errors in Reason… | `worth_investigating` | `dive-verified` | 5 |
| `intake-3314` | 2 (Wave 2) | intake-3307 | LAQuant: A Simple Overhead-free Large Reasoning Model Quantization by Layer-wise Lookahea… | `worth_investigating` | `dive-verified` | 5 |
| `intake-3315` | 2 (Wave 2) | intake-3299 | harness-hub/harness-adapters dataset card (Harbor/OpenEnv coding envs, quarantine_only co… | `worth_investigating` | `dive-verified` | 5 |
| `intake-3316` | 2 (Wave 2) | intake-3300 | Inkling-2-Mini pi-adapted GGUF (merged Q8_0 + F16 LoRA) | `adopt_patterns` | `dive-verified` | 6 |
| `intake-3317` | 2 (Wave 2) | intake-3300 | Intuit Inkling-2-Mini DSpark draft (3-layer, block 8) | `worth_investigating` | `dive-verified` | 5 |
| `intake-3318` | 2 (Wave 2) | intake-3299 | pi_adapted_tasks.txt: task ID list for pi adapter training | `worth_investigating` | `dive-verified` | 4 |
| `intake-3319` | 2 (Wave 2) | intake-3299 | UltraTerminal LICENSES.md | `worth_investigating` | `dive-verified` | 4 |
| `intake-3320` | 2 (Wave 2) | intake-3296 | Looped-Qwen3.8-Flash-Next eval_flash_full file tree (10 JSONL) | `adopt_patterns` | `dive-verified` | 4 |
| `intake-3321` | 2 (Wave 2) | intake-3305 | SPORK: Self-Speculative Forking to Accelerate Agentic LLM Inference | `worth_investigating` | `dive-verified` | 5 |
| `intake-3322` | 2 (Wave 2) | intake-3305 | AOSpec: Action and Observation Co-Speculation for Low-Latency Agent Serving | `worth_investigating` | `dive-verified` | 5 |
| `intake-3323` | 2 (Wave 2) | intake-3305 | Parallelizing Tool Execution and LLM Generation for Low-Latency Agent Serving (PASTE) | `worth_investigating` | `dive-verified` | 4 |
| `intake-3324` | 2 (Wave 2) | intake-3304 | agent-kv-eviction: KV-cache eviction for LLM agents with shared prefix counted once | `worth_investigating` | `dive-verified` | 4 |
| `intake-3325` | 2 (Wave 2) | intake-3306 | vLLM Batch Invariance (docs) | `worth_investigating` | `dive-verified` | 6 |
| `intake-3326` | 3 (Wave 3) | intake-3321 | Speculative Actions: A Lossless Framework for Faster Agentic Systems | `worth_investigating` | `dive-verified` | 5 |
| `intake-3327` | 3 (Wave 3) | intake-3321 | PARD: Accelerating LLM Inference with Low-Cost PARallel Draft Model Adaptation | `worth_investigating` | `dive-verified` | 5 |
| `intake-3328` | 3 (Wave 3) | intake-3311 | Loom: Fetch and serve a model | `worth_investigating` | `dive-verified` | 5 |
| `intake-3329` | 3 (Wave 3) | intake-3311 | Loom: Acquiring Loom | `worth_investigating` | `dive-verified` | 5 |
| `intake-3330` | 3 (Wave 3) | intake-3316 | Inkling-2-Mini pi adapter (preview, step 200) — F16 LoRA GGUF for llama.cpp | `adopt_patterns` | `dive-verified` | 4 |
| `intake-3331` | 3 (Wave 3) | intake-3316 | ggml-org/Inkling-2-Mini-GGUF — BF16/Q8_0/NVFP4/IQ4_NL quants of looped MoE with KLD table | `adopt_patterns` | `dive-verified` | 5 |
| `intake-3332` | 4 (Wave 4) | intake-3327 | PARD / PARD-2: parallel draft models for target-independent speculative decoding (AMD) | `worth_investigating` | `dive-verified` | 6 |
| `intake-3333` | 4 (Wave 4) | intake-3328 | Loom package for Qwen3-0.6B Q4_K_M (AMD hrx-loom, Strix Halo / R9700) | `not_applicable` | `dive-verified` | 8 |
| `intake-3334` | 4 (Wave 4) | intake-3330 | Inkling-2-Mini pi-adapted preview: RL LoRA adapter for the pi agent at reasoning effort n… | `worth_investigating` | `dive-verified` | 7 |
