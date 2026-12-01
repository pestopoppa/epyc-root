# Research Intake Run — 2026-12-01 Morning Brief (19 URLs + 1 Inline + 4-Sweep Expansion)

**Date:** 2026-12-01
**Baseline Hardware Era:** `E22-cpu-membw-ddr5-5600-20261129` — AMD EPYC 9655 (96C/192T, Zen 5 AVX-512, NPS4, 1.13 TB DDR5-5600 `485.9–539.3 GB/s`) + AMD Instinct MI210 (`gfx90a`, CDNA2, wave64, 64 KiB LDS, 8 MiB L2, 104 CUs, no FP8, 64 GiB HBM2e `1.6 TB/s`, PCIe Gen4 `~24 GB/s`, ROCm 6.2).
**Baseline Kernel & Repo HEADs:** Frozen `v10` (`ffc1bac82`), Champion `C27-r3` (`dc7f6eb49`), `epyc-root@d5a7bb942`, `epyc-orchestrator@d451cadc9`, `epyc-inference-research@75edfa2f3`.
**Entries Staged:** **56 new sequential entries** (`intake-3229` .. `intake-3284`: `54` `dive-verified` + `2` honest `stage1-unverified` [`intake-3230` quarantined inline X thread, `intake-3240` PDF-only BridgeKV]) + **5 existing-entry updates** (`intake-1400`, `intake-2753`, `intake-3037`, `intake-3057`, `intake-352`) across **4 Stage-2 sweeps** (Wave Cap 4 closed cleanly).
**Verification:** **317 / 317** new + **11** updated = **328** raw anchors mechanically verified (`validate_intake.sh` exit 0, `3,280` total entries, `0` errors); **317 / 317** per-claim second-reader entailment checks passed (`yes`, `0` partial, `0` no).
**Subagent Accounting (Tiered Model Routing):** `6` `flash_lite` (4 Stage-1 fetchers + 2 second-reader entailment checkers) + `8` `flash` (Stage-2 Sweeps 1–4 systems/harness/KV/memory/safety) + `5` `inherit` (Stage-2 Sweeps 1–4 hard kernel math / ISA / spec-dec / MoE) = **19 total subagents**.

## Deep-Dive Files (13 Topic Reports + Stage-3 Plan)

| Sweep | File | Entries Covered |
|---|---|---|
| Sweep 1A | [`sweep1a-kernels-fa-shortrow-nanoattention-mxfp8.md`](sweep1a-kernels-fa-shortrow-nanoattention-mxfp8.md) | `intake-1400` (upd), `intake-2753` (upd), `intake-3037` (upd), `intake-3229`, `intake-3230`, `intake-3233` |
| Sweep 1B | [`sweep1b-keep-moe-loopres-rld.md`](sweep1b-keep-moe-loopres-rld.md) | `intake-3236`, `intake-3237`, `intake-3238`, `intake-3239` |
| Sweep 1C | [`sweep1c-harness-adapters-bridgekv-memt.md`](sweep1c-harness-adapters-bridgekv-memt.md) | `intake-3235`, `intake-3240`, `intake-3241`, `intake-3242` |
| Sweep 1D | [`sweep1d-rebasekv-trace-h3-zeroapp-coworktree.md`](sweep1d-rebasekv-trace-h3-zeroapp-coworktree.md) | `intake-3057` (upd), `intake-3231`, `intake-3232`, `intake-3234`, `intake-3243`, `intake-3244`, `intake-3245` |
| Sweep 2A | [`sweep2a-pr31802-qwegn-matx-keep-engine.md`](sweep2a-pr31802-qwegn-matx-keep-engine.md) | `intake-3246`, `intake-3247`, `intake-3248`, `intake-3249` |
| Sweep 2B | [`sweep2b-slimwise-dep-attnres-loopres-ckpt.md`](sweep2b-slimwise-dep-attnres-loopres-ckpt.md) | `intake-3250`, `intake-3251`, `intake-3252`, `intake-3253` |
| Sweep 2C | [`sweep2c-harness-artifacts-thinking-leak-memt-pt.md`](sweep2c-harness-artifacts-thinking-leak-memt-pt.md) | `intake-3254`, `intake-3255`, `intake-3256`, `intake-3257`, `intake-3258` |
| Sweep 2D | [`sweep2d-rebasekv-code-relaycaching-kvcomm-codegraff.md`](sweep2d-rebasekv-code-relaycaching-kvcomm-codegraff.md) | `intake-3259`, `intake-3260`, `intake-3261`, `intake-3262` |
| Sweep 3A | [`sweep3a-pr31234-expertbytes-vardec-exfold-eldr.md`](sweep3a-pr31234-expertbytes-vardec-exfold-eldr.md) | `intake-3263`, `intake-3264`, `intake-3265`, `intake-3266`, `intake-3267` |
| Sweep 3B | [`sweep3b-safeagents-atif-thinkleak-emeans-attnres.md`](sweep3b-safeagents-atif-thinkleak-emeans-attnres.md) | `intake-3268`, `intake-3269`, `intake-3270`, `intake-3271`, `intake-3272` |
| Sweep 3C | [`sweep3c-relaycaching-tokencake-kvcomm.md`](sweep3c-relaycaching-tokencake-kvcomm.md) | `intake-352` (upd), `intake-3273`, `intake-3274`, `intake-3275`, `intake-3276` |
| Sweep 4A | [`sweep4a-pr30792-monomoe-specfit-exfold-code.md`](sweep4a-pr30792-monomoe-specfit-exfold-code.md) | `intake-3277`, `intake-3278`, `intake-3279`, `intake-3280` |
| Sweep 4B | [`sweep4b-metro-oasiskv-safeagents-bench-droidspeak.md`](sweep4b-metro-oasiskv-safeagents-bench-droidspeak.md) | `intake-3281`, `intake-3282`, `intake-3283`, `intake-3284` |
| Stage 3 | [`stage3-plan.md`](stage3-plan.md) | Audited Stage-3 `format_version: 2` action plan (`P1`–`P15`, `M1`–`M5`, `K1`–`K5`, 18-row steering reconciliation) |

## Complete 56-Entry New Catalog (`intake-3229` .. `intake-3284`)

| ID | Sweep | Expanded From | Title | Verdict | Verification | Anchors |
|---|---|---|---|---|---|---:|
| `intake-3229` | 1 (Primary) | — | justrach/nanoattention: Native Zig + Metal Inference Engine with Single-Sync DFlash 2 Sp | `adopt_patterns` | `dive-verified` | 8 |
| `intake-3230` | 1 (Primary) | — | Operator-supplied X thread distillation: @rachpradhan nanoattention v0.3.4 release threa | `worth_investigating` | `stage1-unverified` | 0 |
| `intake-3231` | 1 (Primary) | — | alesha-pro/llm.asm (06-zero-app-os): 113 KB Pure x86-64 NASM Ephemeral OS with MiniCPM5- | `adopt_patterns` | `dive-verified` | 5 |
| `intake-3232` | 1 (Primary) | — | alesha-pro/I-Deleted-Linux-ZeroApp-2B: Fine-tuned MiniCPM5-2B Weights and Bare-Metal Art | `not_applicable` | `dive-verified` | 3 |
| `intake-3233` | 1 (Primary) | — | A Masked Future Is Not a Hidden Future: Keeping MXFP8 Attention Causal | `adopt_patterns` | `dive-verified` | 8 |
| `intake-3234` | 1 (Primary) | — | nihui/h3-ncnn-vulkan: MiniMax-H3 Video and Stereo Audio Generation on ncnn Vulkan | `adopt_patterns` | `dive-verified` | 6 |
| `intake-3235` | 1 (Primary) | — | Introducing harness adapters: adapt your favorite model to your harness to improve perfo | `adopt_patterns` | `dive-verified` | 8 |
| `intake-3236` | 1 (Primary) | — | KEEP: Dynamic Expert Sparsification for Mixture-of-Experts Models | `worth_investigating` | `dive-verified` | 6 |
| `intake-3237` | 1 (Primary) | — | Unlocking the Power of Loops in Pretrained LLMs with Loop Residuals (LoopRes) | `adopt_patterns` | `dive-verified` | 6 |
| `intake-3238` | 1 (Primary) | — | NUS-HPC-AI-Lab/LoopRes (@3e94a59d): Official LoopRes Training, Fused Triton Online-Softm | `adopt_patterns` | `dive-verified` | 6 |
| `intake-3239` | 1 (Primary) | — | Rectifying Latent Dynamics inside Looped Transformers (RLD) | `worth_investigating` | `dive-verified` | 6 |
| `intake-3240` | 1 (Primary) | — | BridgeKV: Large-Model Prefill and Small-Model Decoding for LLM Inference via KV Cache Tr | `worth_investigating` | `stage1-unverified` | 0 |
| `intake-3241` | 1 (Primary) | — | kabe0515/memt-Qwen3.8-27b-nf4-gguf (MemT v2 Qwen3.8-27B Sidecar & Base GGUF Bundle) | `worth_investigating` | `dive-verified` | 4 |
| `intake-3242` | 1 (Primary) | — | kabedayo/llama.cpp-memt (MemT v2 Runtime Fork for llama.cpp) | `adopt_patterns` | `dive-verified` | 7 |
| `intake-3243` | 1 (Primary) | — | RebaseKV: Hiding Prefill Latency in Multi-Agent LLMs via Optimistic Cache Alignment | `adopt_patterns` | `dive-verified` | 6 |
| `intake-3244` | 1 (Primary) | — | TRACE: Tool-Relevance-Aware Cache Eviction with Conformal Guarantees for Agentic Inferen | `adopt_patterns` | `dive-verified` | 6 |
| `intake-3245` | 1 (Primary) | — | dwisiswant0/git-coworktree: Copy-on-Write Git Worktrees via Reflink (APFS, btrfs, XFS) | `not_applicable` | `dive-verified` | 5 |
| `intake-3246` | 2 (Wave 2) | intake-2753 | llama.cpp PR #31802: ggml-cuda fused q8_0/q4_0/f8_e4m3 KV dequant in the MMA flash-atten | `adopt_patterns` | `dive-verified` | 6 |
| `intake-3247` | 2 (Wave 2) | intake-3229 | qwegnai/qwegn: Native Swift + Metal 4 Inference Engine & Six Inkling-2-Mini Megakernel O | `adopt_patterns` | `dive-verified` | 6 |
| `intake-3248` | 2 (Wave 2) | intake-3233 | MatX Research: Future leakage in block-quantized attention | `adopt_patterns` | `dive-verified` | 5 |
| `intake-3249` | 2 (Wave 2) | intake-3236 | IST-DASLab/keep-engine: Official KEEP MoE Serving Engine (VERIFIED EMPTY PLACEHOLDER as  | `worth_investigating` | `dive-verified` | 4 |
| `intake-3250` | 2 (Wave 2) | intake-3236 | SlimWise: Decoupling Expert Pruning Across Prefill and Decode for Efficient MoE Serving | `worth_investigating` | `dive-verified` | 6 |
| `intake-3251` | 2 (Wave 2) | intake-3236 | Dynamic Expert Pruning for Multi-Agent Systems | `worth_investigating` | `dive-verified` | 6 |
| `intake-3252` | 2 (Wave 2) | intake-3237 | Attention Residuals | `adopt_patterns` | `dive-verified` | 5 |
| `intake-3253` | 2 (Wave 2) | intake-3238 | oahzxl/LoopRes-Qwen3-1.7B (Official LoopRes BF16 Checkpoint) | `adopt_patterns` | `dive-verified` | 6 |
| `intake-3254` | 2 (Wave 2) | intake-3235 | harness-hub/Qwen3.8-27B-super-adapter (PEFT rank-96 rank-cat w=1/2 LoRA) | `adopt_patterns` | `dive-verified` | 5 |
| `intake-3255` | 2 (Wave 2) | intake-3235 | harness-hub/Qwen3.8-27B-opencode-adapted-GGUF (Standalone F16 LoRA GGUF) | `worth_investigating` | `dive-verified` | 4 |
| `intake-3256` | 2 (Wave 2) | intake-3235 | harness-hub/qwen-safeagents-plugin (atif-scan Harbor Allowance Task Pack) | `adopt_patterns` | `dive-verified` | 4 |
| `intake-3257` | 2 (Wave 2) | intake-3235 | The Thinking Leakage in Reinforcement Learning for LLMs | `adopt_patterns` | `dive-verified` | 5 |
| `intake-3258` | 2 (Wave 2) | intake-3241 | kabe0515/memt-Qwen3.8-27b-nf4 (MemT v2 PyTorch Reference & Plan A Centering Update) | `worth_investigating` | `dive-verified` | 6 |
| `intake-3259` | 2 (Wave 2) | intake-3243 | jiayujack/rebasekv: Official Code and Per-Question Outputs for RebaseKV | `adopt_patterns` | `dive-verified` | 5 |
| `intake-3260` | 2 (Wave 2) | intake-3243 | TokenDance: Scaling Multi-Agent LLM Serving via Collective KV Cache Sharing | `adopt_patterns` | `dive-verified` | 6 |
| `intake-3261` | 2 (Wave 2) | intake-3243 | TokenCake: A KV-Cache-centric Serving Framework for LLM-based Multi-Agent Applications | `adopt_patterns` | `dive-verified` | 6 |
| `intake-3262` | 2 (Wave 2) | intake-3229 | justrach/codegraff: Native Zig Coding Agent with Lean-4 Prefix Stability and DGM-H Learn | `adopt_patterns` | `dive-verified` | 6 |
| `intake-3263` | 3 (Wave 3) | intake-3246 | llama.cpp PR #31234: HIP: use q4_0 and q8_0 K/V in the tile kernel on RDNA4 | `adopt_patterns` | `dive-verified` | 6 |
| `intake-3264` | 3 (Wave 3) | intake-3247 | Speculative Decoding for Mixture-of-Experts Models: Expert Bytes, Kernel Bandwidth and t | `adopt_patterns` | `dive-verified` | 6 |
| `intake-3265` | 3 (Wave 3) | intake-3247 | Parallel Language Models via Variational Decoding | `superseded` | `dive-verified` | 6 |
| `intake-3266` | 3 (Wave 3) | intake-3250 | ExFold: Unified Expert Folding for Training-Free MoE Prefill-Decode Acceleration | `adopt_patterns` | `dive-verified` | 6 |
| `intake-3267` | 3 (Wave 3) | intake-3250 | ELDR: Expert-Locality-Aware Decode Routing for PD-Disaggregated MoE Serving | `adopt_patterns` | `dive-verified` | 6 |
| `intake-3268` | 3 (Wave 3) | intake-3256 | huggingface/safeagents — Local Reverse Proxy & Guard for Autonomous Agent Tool Calls | `adopt_patterns` | `dive-verified` | 6 |
| `intake-3269` | 3 (Wave 3) | intake-3256 | huggingface/atif-scan — Zero-LLM Deterministic Behavioral & Tamper Auditing for ATIF Tra | `adopt_patterns` | `dive-verified` | 6 |
| `intake-3270` | 3 (Wave 3) | intake-3257 | WenxuanZhu1103/think-leakage — Reference Scripts for Reflection Regexes, TWR, Stray </th | `adopt_patterns` | `dive-verified` | 6 |
| `intake-3271` | 3 (Wave 3) | intake-3247 | e-means: outperforming k-means (in one-tenth the epochs) | `not_applicable` | `dive-verified` | 5 |
| `intake-3272` | 3 (Wave 3) | intake-3252 | MoonshotAI/Attention-Residuals — Official Repo Audit (Pseudocode-Only, No Kernels / No L | `worth_investigating` | `dive-verified` | 4 |
| `intake-3273` | 3 (Wave 3) | intake-3243 | RelayCaching: Accelerating LLM Collaboration via Decoding KV Cache Reuse | `adopt_patterns` | `dive-verified` | 6 |
| `intake-3274` | 3 (Wave 3) | intake-3243 | YingshengGeng/RelayCaching: Official Codebase for RelayCaching (MIT) | `adopt_patterns` | `dive-verified` | 6 |
| `intake-3275` | 3 (Wave 3) | intake-3261 | pku-lemonade/TokenCake: Official vLLM v0.22.0 Migration for TokenCake (Apache-2.0) | `adopt_patterns` | `dive-verified` | 6 |
| `intake-3276` | 3 (Wave 3) | intake-3261 | FastMAS/KVCOMM: Official Codebase for KVCOMM (Unlicensed Reference) | `superseded` | `dive-verified` | 6 |
| `intake-3277` | 4 (Wave 4) | intake-3263 | ggml-org/llama.cpp PR #30792: CUDA/HIP native q8_0 KV (and asymmetric f16 K / q8_0 V) in | `adopt_patterns` | `dive-verified` | 6 |
| `intake-3278` | 4 (Wave 4) | intake-3264 | MonoMoE: An Efficient Fused Mega-kernel for Quantized MoE Decoding | `adopt_patterns` | `dive-verified` | 6 |
| `intake-3279` | 4 (Wave 4) | intake-3264 | SpecFit: Not All Draft Tokens Cost the Same in Offloaded MoE Inference | `adopt_patterns` | `dive-verified` | 6 |
| `intake-3280` | 4 (Wave 4) | intake-3266 | Time-Rune/ExFold-MoE: Official ExFold Triton/CUDA Kernels, Calibration Code & Runtime Ar | `adopt_patterns` | `dive-verified` | 6 |
| `intake-3281` | 4 (Wave 4) | intake-3267 | METRO: Efficient MoE Serving in the Memory-Bound Regime: Balance Activated Experts, Not  | `adopt_patterns` | `dive-verified` | 6 |
| `intake-3282` | 4 (Wave 4) | intake-3267 | OasisKV: Scaling In-Decode KV Cache Beyond HBM with Lookahead Sparse Prefetching | `adopt_patterns` | `dive-verified` | 6 |
| `intake-3283` | 4 (Wave 4) | intake-3268 | harness-hub/safeagents-judge-bench (v2): Real Agent Tool-Call Safety & Tamper Decision B | `adopt_patterns` | `dive-verified` | 6 |
| `intake-3284` | 4 (Wave 4) | intake-3273 | DroidSpeak: KV Cache Sharing for Cross-LLM Communication and Multi-LLM Serving | `superseded` | `dive-verified` | 6 |
