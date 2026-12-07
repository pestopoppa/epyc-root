# Dec 7 2026 (Monday) morning brief — research intake run

Session `dec07-2026-morning-brief`, lane head `5f735f71884b`, detached worktree off `origin/main` (`5f735f718`). Stage 1 and four Stage-2 waves are complete (wave cap 4 reached); the Stage-3 plan is [stage3-plan.md](stage3-plan.md). No handoff or index-row edits have been made.

- **New entries:** 54 (`intake-3628`..`intake-3681`), of which **52** are `dive-verified`/`dive-overturned` and **2** (`intake-3641`, `intake-3642`) are inline operator distillations retained as `stage1-unverified`.
- **Re-encounters re-dived:** 3 (`intake-2962` merged llama.cpp PR #32867, `intake-3436` Strata HEAD `6328e2f`, `intake-3453` TensorLean 66-vs-72 reconciliation).
- **Raw anchors:** 198 `claim_anchors` on new entries retained in `/mnt/raid0/llm/state/vidya/raw-anchors` and stamped with `anchor_mark: {found: true}` by `validate_intake.py --check-anchors --write-marks` (0 errors).
- **Per-claim second-reader audit:** 4 Haiku shards + 1 fill-in shard over all claim-anchor pairs (`yes: 87`, `partial: 101`, `no: 22` — every substantive `no` corresponds to an intentionally overturned claim or empty fill-in reconciled in Stage 3).

## Entries

| ID | Wave | Verification | Title |
|---|---|---|---|
| intake-3628 | 1 | dive-verified | cuda : fuse 3-op SIGMOID -> SCALE -> DSV4_HC_POST for qwen4exp |
| intake-3629 | 1 | dive-verified | Qwen4-35B-A3B GSQ-RCO GGUFs (ISTA-DASLab): non-uniform GGUF quantization via GSQ + RCO |
| intake-3630 | 1 | dive-verified | Qwen4-35B-A3B GSQ-RCO Uncensored GGUF turnkey pack (alesha-pro), targeting the Strata sm_86 CUDA fork |
| intake-3631 | 1 | dive-verified | SKS: Speculative Kernel Search with Budget-Aware Backup Valuation |
| intake-3632 | 1 | dive-verified | WeaveProfiler: Automated Intra-Kernel GPU Profiling for Modern AI Workloads |
| intake-3633 | 1 | dive-verified | Repo2Reproduce: An Agentic System Guided by Skills and Tools for Reproducing ML Research on AMD ROCm |
| intake-3634 | 1 | dive-verified | SmallTide |
| intake-3635 | 1 | dive-verified | Apprentice 19B A3B |
| intake-3636 | 1 | dive-verified | How do models lose weight without crying? |
| intake-3637 | 1 | dive-verified | Chantless |
| intake-3638 | 1 | dive-verified | History Replays Itself: Unleashing Long-Context Capability in Linear Attention (NoteBank) |
| intake-3639 | 1 | dive-verified | NoteBank: History Replays Itself (project page) |
| intake-3640 | 1 | dive-verified | NoteBank repository (README only; code pending) |
| intake-3641 | 1 | stage1-unverified | Blind context ablation of agent instruction files (AGENTS.md / skills) |
| intake-3642 | 1 | stage1-unverified | NoteBank, read by a Gated DeltaNet co-author (X thread commentary) |
| intake-3643 | 1 | dive-verified | Run Exact, Rest Compressed: Slot-Efficient Recurrent State Caching for Hybrid LLM Serving |
| intake-3644 | 1 | dive-verified | CORE-DRAFT: Cost-Reward Modeling for Draft Length Routing in Batched Speculative Decoding |
| intake-3645 | 1 | dive-verified | Distillation Without Completion: Decoupling On-Policy Distillation from Full Vocabularies and Full Rollouts |
| intake-3646 | 1 | dive-verified | Shall I Uncensor Thee Now or Later? A Tale of Abliteration and Quantization |
| intake-3647 | 1 | dive-verified | LeapQuant: Efficient Linear Attention with Accurate Recurrent State Quantization |
| intake-3648 | 1 | dive-verified | Does On-Policy Distillation Need to Complete Every Rollout? |
| intake-3649 | 1 | dive-verified | Is 4-Bit Quantization More Than Noise to a Chat Model's Safety Behaviour? Attributing Behavioural Shifts with Matched Perturbations |
| intake-3650 | 1 | dive-verified | HiState: Hierarchical Prefix Cache Management for Hybrid LLM Serving in Agentic Workloads |
| intake-3651 | 1 | dive-verified | GitHub - dwe-lab/DWC: Distillation Without Completion: Decoupling On-Policy Distillation from Full Vocabularies and Full Rollouts |
| intake-3652 | 1 | dive-verified | hip : vectorize BF16 mmvf with uint4 loads and enable multi-token MUL_MAT_ID fusion |
| intake-3653 | 1 | dive-verified | quant : protect qwen4exp control tensors and floor hc_* to Q8_0 |
| intake-3654 | 1 | dive-verified | Misc. bug: Qwen4-35B-A3B: greedy output depends on prompt batch split (-ub / chat checkpoint split), so /v1/chat/completions differs from /completion; identical with --skip-chat-parsing [update: not the chat parser] |
| intake-3655 | 1 | dive-verified | CUDA: fuse the GDN conv state and prologue chains |
| intake-3656 | 1 | dive-verified | vulkan : fuse qwen4exp's SIGMOID -> SCALE -> hc_post chain again |
| intake-3657 | 2 | dive-verified | llama-cpp-p100-patches: llama.cpp performance patches for Tesla P100 (incl. IQ3_XXS grid and sign-mask shared-memory staging) |
| intake-3658 | 2 | dive-verified | speculative-kernel-search: SKS reference code (Main/Backup reconstruction and budget-aware action scorer) |
| intake-3659 | 2 | dive-verified | Repo2Reproduce: AMD skill-guided, stage-gated reproduction agent for ROCm (code) |
| intake-3660 | 2 | dive-verified | Intra-Kernel Profiler (IKP): region-level CUDA kernel profiling (trace, NVBit, CUPTI, NSys) |
| intake-3661 | 2 | dive-verified | KernelBrain: Coarse-to-Fine, Budget-Aware Search for Agentic GPU Kernel Optimization |
| intake-3662 | 2 | dive-verified | SpecGen: Accelerating Agentic Kernel Optimization with Speculative Generation |
| intake-3663 | 2 | dive-verified | KernelOPT: Dispatch-Aware Agentic Search for GPU Kernel Optimization |
| intake-3664 | 2 | dive-verified | MARCH: Scaling Recurrent Memory with Content-Routed State Anchors |
| intake-3665 | 2 | dive-verified | ReContext: Recursive Evidence Replay as LLM Harness for Long-Context Reasoning |
| intake-3666 | 2 | dive-verified | STEPQuant: When and Where Errors Matter in Delta-Rule Recurrent State Quantization |
| intake-3667 | 2 | dive-verified | DAMP: Decay-Aware Mixed-Precision Recurrent-State Quantization |
| intake-3668 | 2 | dive-verified | Distillation with Errors: Sparse Unbiased Backpropagation for Knowledge Distillation |
| intake-3669 | 2 | dive-verified | Escaping the KL Agreement Trap in On-Policy Distillation |
| intake-3670 | 3 | dive-verified | DeltaLog: Deferred Materialization of Recurrent States for Linear Attention Decoding |
| intake-3671 | 3 | dive-verified | SparseGDN: Chunk Sparse in Linear Attention |
| intake-3672 | 3 | dive-verified | Quantizing Recurrent Language Models Is Easier Than You Think |
| intake-3673 | 3 | dive-verified | STEPQuant |
| intake-3674 | 3 | dive-verified | ROCmPort-AI |
| intake-3675 | 3 | dive-verified | KernelOPT |
| intake-3676 | 3 | dive-verified | ReContext: Recursive Evidence Replay as an LLM Harness for Long-Context Reasoning |
| intake-3677 | 4 | dive-verified | CUDA: fuse the short conv at prefill when the state is read in place |
| intake-3678 | 4 | dive-verified | Eval bug: SYCL oneDNN GEMM is not run-to-run deterministic; Qwen4-35B-A3B greedy outputs differ |
| intake-3679 | 4 | dive-verified | CUDA: speed up im2col when IC*KH*KW is small |
| intake-3680 | 4 | dive-verified | CUDA: sparse flash attention decode for a q8_0 K/V cache |
| intake-3681 | 4 | dive-verified | vulkan: generated epilogue fusion |

Re-encounters recorded and re-dived on existing entries: `intake-2962` (llama.cpp PR #32867 merged 2026-12-06), `intake-3436` (Strata HEAD `6328e2f`), `intake-3453` (TensorLean 66-vs-72 reconciliation with `intake-3518`).

## Dive write-ups

- [d01-llamacpp-qwen4-hip-prs.md](d01-llamacpp-qwen4-hip-prs.md)
- [d02-gsq-rco-and-strata.md](d02-gsq-rco-and-strata.md)
- [d03-sks-weaveprofiler-repo2reproduce-tensorlean.md](d03-sks-weaveprofiler-repo2reproduce-tensorlean.md)
- [d04-smalltide-phase-sampling.md](d04-smalltide-phase-sampling.md)
- [d05-apprentice-deus-chantless.md](d05-apprentice-deus-chantless.md)
- [d06-notebank-and-ahatamiz1.md](d06-notebank-and-ahatamiz1.md)
- [d07-statetier-leapquant-histate.md](d07-statetier-leapquant-histate.md)
- [d08-core-draft-speculative-routing.md](d08-core-draft-speculative-routing.md)
- [d09-dwc-and-stopd-distillation.md](d09-dwc-and-stopd-distillation.md)
- [d10-abliteration-quant-and-context-ablation.md](d10-abliteration-quant-and-context-ablation.md)
- [w2a-kernel-and-profiler-repos.md](w2a-kernel-and-profiler-repos.md)
- [w2b-kernelbrain-specgen-kernelopt.md](w2b-kernelbrain-specgen-kernelopt.md)
- [w2c-march-recontext.md](w2c-march-recontext.md)
- [w2d-stepquant-damp.md](w2d-stepquant-damp.md)
- [w2e-distill-errors-kl-trap.md](w2e-distill-errors-kl-trap.md)
- [w3a-deltalog-sparsegdn-quant-recurrent.md](w3a-deltalog-sparsegdn-quant-recurrent.md)
- [w3b-stepquant-rocmport-kernelopt-repos.md](w3b-stepquant-rocmport-kernelopt-repos.md)
- [w3c-recontext-repo.md](w3c-recontext-repo.md)
- [w4a-llamacpp-qwen4-companions.md](w4a-llamacpp-qwen4-companions.md)

## Other files

- [operator-brief.md](operator-brief.md): the operator request, verbatim
- [stage3-plan.md](stage3-plan.md): the Stage-3 plan awaiting operator approval (`format_version: 2`)
