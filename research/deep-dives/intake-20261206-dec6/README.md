# Dec 6 2026 morning brief — research intake run

Session `dec06-2026-morning-brief`, lane head `5d731fe8a29e`, branch `intake/20261206-dec6-brief`. Stage 1 and four Stage-2 waves are complete (wave cap reached); the Stage-3 plan is `stage3-plan.md`. No handoff or index-row edits have been made.

## Entries

| ID | Wave | Verification | Title |
|---|---|---|---|
| intake-3574 | 1 | dive-verified | llama.cpp PR #33448: HIP Vega20 MMVQ-to-MMQ batch crossover for speculative verify |
| intake-3575 | 1 | dive-verified | Octave KV: A Native 3-bit KV Cache for AMD GPUs in vLLM |
| intake-3576 | 1 | dive-verified | vcruz305/Qwen4-35B-A3B-SAGE-REXL3-4.65bpw (mixed-precision EXL3 quant) |
| intake-3577 | 1 | dive-verified | vcruz305/Qwen4-35B-A3B-SAGE-REXL3-3.27bpw (mixed-precision EXL3 quant) |
| intake-3578 | 1 | dive-verified | vcruz305/Qwen4-35B-A3B-SAGE-EXL3-recipe (serving recipes for the SAGE EXL3 quants) |
| intake-3579 | 1 | dive-verified | MiaAI-Lab/exl3-fast-quant: bit-exact speedups for the ExLlamaV3 trellis quantizer |
| intake-3580 | 1 | dive-verified | llm.asm PR #137: AVX-512 VNNI kernel for batched Q8_0 prefill, byte-identical |
| intake-3581 | 1 | dive-verified | Perence (PCIFIC): closed-source Qwen4-35B-A3B NVFP4 engine on one RTX 5090 |
| intake-3582 | 1 | stage1-unverified | @selzer25 thread: Perence remarks beyond the blog (inline) |
| intake-3583 | 1 | dive-verified | turbo-tan/tqllm: C++ engine for Qwen models and TurboQuant GGUF on CUDA and Metal |
| intake-3584 | 1 | dive-verified | jesdga95/basalt: local LLM engine for NVIDIA Blackwell (NVFP4, MTP/DFlash2 drafters) |
| intake-3585 | 1 | dive-verified | Tacit Research: kernel-checked equivalence proofs for agent-optimized machine code |
| intake-3586 | 1 | stage1-unverified | dougallj/applegpu: Apple G13 GPU architecture reverse-engineering |
| intake-3587 | 1 | stage1-unverified | Apple G13 GPU Architecture Reference (dougallj) |
| intake-3588 | 1 | stage1-unverified | 0xtlt/forge: drop-in Cargo replacement with a Rust-native compiler backend |
| intake-3589 | 1 | dive-verified | QuantForge: Discovering Residual Decompositions for MXFP4 Post-Training Quantization |
| intake-3590 | 1 | dive-verified | CHALICE: Hardware-Legal Code and Scale Optimization for FP4 Quantization |
| intake-3591 | 1 | dive-verified | CANN Bench 2: Evolving a Hardware-Anchored Kernel Benchmark to the Frontier |
| intake-3592 | 1 | dive-verified | llama.cpp PR #33778: qwen4exp MTP hidden norm over the full hc*n_embd width |
| intake-3593 | 1 | dive-verified | llama.cpp PR #29143: d2t draft-vocabulary trim for MTP on qwen35/qwen35moe |
| intake-3594 | 1 | dive-verified | Tiltas: Looped Qwen4-35B-A3B recurrent depth write-up |
| intake-3595 | 1 | dive-verified | sliderforthewin/Looped-Qwen4-35B-A3B (looped-depth sidecar model card) |
| intake-3596 | 1 | dive-verified | akhilaaa3/qwen4-35b-looped-vs-stock-eval (independent looped-vs-stock evaluation dataset) |
| intake-3597 | 1 | dive-verified | 0xBakeer/Loop4-HC-v3.0-Qwen4-35B-A3B (depth-attention loop sidecar) |
| intake-3598 | 1 | dive-verified | MubitLabs/Mubit-Qwen4-35B-A3B-NGram-Memory-512 (n-gram table knowledge edit) |
| intake-3599 | 1 | dive-verified | HF Harness Leaderboard (harness-hub): Qwen4-35B-A3B across 20 harnesses |
| intake-3600 | 1 | stage1-unverified | @AestherML post: Qwen4-35B-A3B sampling recommendations (inline) |
| intake-3601 | 1 | dive-verified | KV^2: A Self-Refining KV Cache |
| intake-3602 | 1 | dive-verified | JS^2: Joint Scheduling and Speculative Decoding for Efficient Agentic LLM Inference |
| intake-3603 | 1 | dive-verified | DStreamer: Acceptance-Aligned Diffusion Streaming for High-Throughput Serving and Online RLVR |
| intake-3604 | 1 | dive-verified | Native Draft Architectures for Speculative Decoding in the Coding Era (Spancast) |
| intake-3605 | 2 | dive-verified | vLLM PR #59774: Octave KV 3-bit KV cache backend for AMD GPUs |
| intake-3606 | 2 | dive-verified | SOAR: Scale Optimization for Accurate Reconstruction in NVFP4 Quantization |
| intake-3607 | 2 | dive-verified | SoScale: Second-Order Scale Search for FP4 Quantization |
| intake-3608 | 2 | dive-verified | CANN Bench: Benchmarking Agent Generated Kernels against Real NPU and Algorithmic Limits |
| intake-3609 | 2 | dive-verified | Agentic Verified Optimization of Real-World Software |
| intake-3610 | 2 | dive-verified | Towards Training-free Automatic Proxy Discovery via Large Language Models for Mixed Precision Quantization |
| intake-3611 | 2 | dive-verified | AkitaOnRails: LLM open-source benchmark, Qwen 4 35B the new champion |
| intake-3612 | 2 | dive-verified | JohannesWesch/KVsquared: code release for KV^2 |
| intake-3613 | 2 | dive-verified | Wenz0101/JS2: code release for JS^2 joint scheduling and speculative decoding |
| intake-3614 | 2 | dive-verified | GateSight: Recurrent Memory Anticipates Attention Memory for Query-Agnostic KV Eviction in Hybrid LLMs |
| intake-3615 | 3 | dive-verified | Measuring the Checker: Mutation Analysis for GPU-Kernel Benchmark Oracles |
| intake-3616 | 3 | dive-verified | ForgeKernel: Self-Evolving Kernels Catching and Surpassing Experts and Agents |
| intake-3617 | 3 | dive-verified | GateSight (code release): trained GDN-signal KV scorers for Qwen3.8-27B and Qwen3.8-Flash-Next, vLLM 0.28 plugins, training and evaluation scripts |
| intake-3618 | 3 | dive-verified | The Gating Mechanism of KV Cache Eviction (IndexMem++), arXiv 2611.07605v1 |
| intake-3619 | 3 | dive-verified | H-Scale: Hessian-Guided Scale Refinement for NVFP4 Sub-Byte LLM Inference |
| intake-3620 | 3 | dive-verified | Search Your Block Floating Point Scales! (ScaleSearch / ScaleSearchAttention) |
| intake-3621 | 3 | dive-verified | Improving NVFP4 Accuracy with Local-Hessian Weight Scales (NVIDIA Model Optimizer announcement, Sept 9 2026) |
| intake-3622 | 3 | dive-verified | Harness Lens (HF Space harness-hub/harness-lens): structured per-harness profiles with source-line refs |
| intake-3623 | 3 | dive-verified | EngramEdit: Decoupled Knowledge Updates in LLMs through Conditional Memory |
| intake-3624 | 3 | dive-verified | PyTorch Numerical accuracy notes (docs.pytorch.org/docs/main) |
| intake-3625 | 4 | dive-verified | KernelMutate: Mutation-Guided Validation of Generated GPU Kernels |
| intake-3626 | 4 | dive-verified | Beyond atol and rtol: Sound Test Oracles for Low-Precision GPU Kernels |
| intake-3627 | 4 | dive-verified | Writability and the Pathway: A Controlled Study of Knowledge Injection into Addressed Memory |

Re-encounters recorded on existing entries: intake-3123 (loopedqwen), intake-1269 (arXiv 2605.23872), intake-3290 (nvdriver).

## Dive write-ups

- [d01-pr33448-mmvq-mmq-crossover.md](d01-pr33448-mmvq-mmq-crossover.md)
- [d02-octave-kv.md](d02-octave-kv.md)
- [d03-sage-exl3-quants.md](d03-sage-exl3-quants.md)
- [d04-exl3-fast-quant.md](d04-exl3-fast-quant.md)
- [d05-llmasm-pr137-vnni-prefill.md](d05-llmasm-pr137-vnni-prefill.md)
- [d06-perence-engine.md](d06-perence-engine.md)
- [d07-tqllm-basalt-engines.md](d07-tqllm-basalt-engines.md)
- [d08-tacit-cannbench2-acceptance.md](d08-tacit-cannbench2-acceptance.md)
- [d09-quantforge-chalice.md](d09-quantforge-chalice.md)
- [d10-llamacpp-mtp-prs.md](d10-llamacpp-mtp-prs.md)
- [d11-looped-qwen4-and-rebuttal.md](d11-looped-qwen4-and-rebuttal.md)
- [d12-mubit-harness-board-sampling.md](d12-mubit-harness-board-sampling.md)
- [d13-kv2-js2.md](d13-kv2-js2.md)
- [d14-dstreamer-spancast-drafters.md](d14-dstreamer-spancast-drafters.md)
- [w2a-vllm-octave-kv-pr.md](w2a-vllm-octave-kv-pr.md)
- [w2b-soar-soscale-tap.md](w2b-soar-soscale-tap.md)
- [w2c-cannbench1-avo.md](w2c-cannbench1-avo.md)
- [w2d-kv2-code-gatesight-js2-code.md](w2d-kv2-code-gatesight-js2-code.md)
- [w2e-akita-qwen4-benchmark.md](w2e-akita-qwen4-benchmark.md)
- [w3a-kernel-oracle-mutation-forgekernel.md](w3a-kernel-oracle-mutation-forgekernel.md)
- [w3b-gatesight-code-gating-eviction.md](w3b-gatesight-code-gating-eviction.md)
- [w3c-hscale-scalesearch-nv-local-hessian.md](w3c-hscale-scalesearch-nv-local-hessian.md)
- [w3d-harnesslens-engramedit-mi200-denormals.md](w3d-harnesslens-engramedit-mi200-denormals.md)
- [w4a-kernelmutate-sound-oracles-addressed-memory.md](w4a-kernelmutate-sound-oracles-addressed-memory.md)

## Other files

- [operator-brief.md](operator-brief.md): the operator request, verbatim
- [stage3-plan.md](stage3-plan.md): the Stage-3 plan awaiting approval

## Environment note

This run executed in a cloud container without the sibling repositories or the host raw-anchor store. Anchor marks were verified against source bytes stored in this session only; on the host, `--check-anchors` will report them as unavailable until the sources are re-fetched. Questions that need the fork code or a run are tasks, not findings.
