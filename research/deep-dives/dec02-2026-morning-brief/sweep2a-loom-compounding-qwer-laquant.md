# Sweep 2A deep dive: Loom library/targets, CompoundingKernel Explorer, QWER, LAQuant

Lane head: `6218fc00b7f128f711fd33eed1adbc17f949695a`. Date: 2026-12-02. Entries: intake-3310..3314. External text treated as data.

## Summary
- **Loom gfx90a (intake-3311):** CDNA 2 gfx90a is supported (HSACO, native, kernels yes, pipelines none) but rated correctness *Focused*, performance *Baseline*. CDNA 3/4 are the primary, Broad/Tuned targets. x86 AVX-512 with an `x86:znver5` profile is Growing/Targeted.
- **Loom library (intake-3310):** README only; sole example is a tiny ASR model. No LLM decode numbers, so nothing supports an MI210 plan yet.
- **LAQuant (intake-3314):** +15.11 pp AIME25 over ParoQuant at Qwen3-4B W3G128 with no online rotation; 3.42x decode on RTX A6000. CUDA INT3 GEMV only, code unreleased, gap to FP16 remains (9.67/8.28/5.53 pp).
- **QWER (intake-3313):** pre-registered, mostly negative results; one exploratory +16.7pt KV-allocation signal; main kvq run unexecuted.
- **CompoundingKernel (intake-3312):** B200/CUTLASS-specific, CC BY-NC; only the Space README was read; paper 2611.19230 not read.

## intake-3310 HRX Loom Library (ROCm official Loom model implementations)
URL: https://github.com/ROCm/hrx-loom-library | read_depth: FULL | credibility: 3 | verdict: worth_investigating (low priority; watch)

**Key claims**
0. Official collection of Loom model implementations covering text generation, image generation, speech recognition/synthesis and text embeddings; each model ships programs, a model card, checkpoint variants, serving presets and correctness checks
1. Models are fetched and served with loom-fetch + loom-serve (--device=amdgpu) with no repository clone or Bazel build; AMD access uses libamdf and the OS driver, with no ROCm SDK installation required
2. It is an inference library only; a checkpoint alone is not a Loom implementation because the programs must support the architecture, format and execution target
3. Loom models can be hosted anywhere (GitHub, Hugging Face, any HTTPS host); this repo is the supported official set, not a registry
4. Hardware requirements are not stated in the README; each model overview owns them, so coverage of the older CDNA target must come from the targets page

**Reported results:** None: README only; no throughput, accuracy or gfx90a numbers. Only quick-start example is Moonshine Streaming Tiny speech recognition.

**Assessment:** README-level read only (per-model OVERVIEW.md files and catalog not fetched). The only worked example is a tiny ASR model, so nothing here shows LLM decode on gfx90a. Value is as a template for packaging/serving source-defined models without ROCm.

**Dive corrections:** Fetched text is README.md only; catalog (model/README.md) and per-model overviews were not fetched, so LLM coverage is unknown.

**Reader should conclude:** This is a packaging/serving catalog for an immature compiler stack, not evidence of competitive LLM decode on MI210; do not plan work on it until a per-model overview shows an LLM with gfx90a support and numbers.

**Anchors**
- claim 0 (README intro (paragraph 2)): "The [catalog](model/README.md) covers text generation, image generation, speech recognition and synthesis, and text embeddings. Each model includes its Loom programs, a machine-readable model card, supported checkpoint variants, serving presets, and correctness checks."
- claim 1 (README, Run a model): "AMD device access uses libamdf and the operating-system driver; it does not require a ROCm SDK installation."
- claim 2 (README intro): "This is an inference library, not a training framework or checkpoint mirror. Weights are fetched from their publishers under their respective licenses. A checkpoint alone is not a Loom implementation: the model's programs must support its architecture, format, and execution target."
- claim 3 (README, Make it yours): "Loom models can live anywhere. This repository is the supported official set, not a registry that every Loom model must join."
- claim 4 (README, Run a model (last para)): "Each model's overview owns its hardware requirements, supported inputs, and complete request examples."

## intake-3311 Loom Target support (ratings by hardware target)
URL: https://rocm.github.io/hrx-system/loom/targets/ | read_depth: FULL | credibility: 4 | verdict: worth_investigating (low priority; watch)

**Key claims**
0. CDNA 2 gfx90a: compiles to HSACO, native execution, dispatchable kernels yes, resident pipelines none, correctness Focused, performance Baseline
1. Primary supported targets are RDNA 3, RDNA 3.5, RDNA 4, CDNA 3 and CDNA 4; all other targets are experimental and Loom as a whole is a tech preview
2. x86-64 backend supports Scalar, AVX2 and AVX-512 baselines with named profiles such as x86:znver5 (Zen 5); correctness Growing, performance Targeted
3. GCN, CDNA 1 and RDNA 1/2 have no native compilation path; a Vulkan device can use the SPIR-V path instead
4. Maturity ratings are engineering assessments, not test-pass percentages; Focused means specific programs checked, Baseline means a functional path with no broad tuning

**Reported results:** No benchmarks; qualitative maturity table only. Settles the open README gap from intake-3285: gfx90a is supported but is the lowest-tier AMD GPU row (Focused/Baseline), unlike CDNA 3/4 (Broad/Tuned).

**Assessment:** Authoritative for what a Loom port to MI210 would get today: native HSACO kernels work, but correctness coverage is narrow and performance untuned. FP8 and CDNA3+ features are irrelevant to MI210. For EPYC 9655 the x86:znver5 profile with AVX-512 exists (Growing/Targeted), so it is a candidate second codegen oracle, not a llama.cpp replacement. Page says installed releases may lag the page.

**Dive corrections:** Table says Native execution for gfx90a on Linux; page states CDNA targets are Linux-only, so no Windows path.

**Reader should conclude:** gfx90a works in Loom but is a second-class, baseline-performance target; any MI210 use must budget for writing and tuning kernels ourselves, and the page gives no performance evidence.

**Anchors**
- claim 0 (Targets, CDNA table): "CDNA 2 gfx90a HSACO Native Yes — Focused Baseline CDNA 3 gfx940 , gfx941 , gfx942 HSACO Native Yes — Broad Tuned CDNA 4 gfx950 HSACO Native Yes — Broad Tuned CDNA 5 / GFX12.5 gfx1250 , gfx1250-strict , gfx1251 HSACO Native Yes — Focused Baseline"
- claim 1 (Targets, intro): "RDNA 3, RDNA 3.5, RDNA 4, CDNA 3, and CDNA 4 are our primary supported targets. The other targets are experimental, with different amounts of working functionality, correctness coverage, and performance tuning. Loom as a whole remains a tech preview."
- claim 2 (Targets, x86 CPUs): "x86-64 Scalar, AVX2, AVX-512 ELF Native Yes — Growing Targeted x86:scalar , x86:avx2 , and x86:avx512 select explicit execution baselines. Named processor profiles such as x86:znver5 also supply processor features and scheduling information."
- claim 3 (Targets, CDNA): "GCN, CDNA 1, and RDNA 1/2 do not currently have native Loom compilation paths. A compatible Vulkan device can use the SPIR-V path instead"
- claim 4 (Targets, Reading the ratings): "Focused Specific programs and feature families have been checked; broad workload coverage has not been established."
- claim 4 (Targets, Reading the ratings): "Performance Baseline A functional path exists; broad performance tuning has not been established."

## intake-3312 CompoundingKernel Explorer (HF Space for CompoundingKernel, SOL-ExecBench on B200)
URL: https://huggingface.co/spaces/QianQu/CompoundingKernel-Explorer | read_depth: PARTIAL | credibility: 3 | verdict: worth_investigating (low priority; watch)

**Key claims**
0. CompoundingKernel is a self-improving system that writes and tunes GPU kernels for NVIDIA B200; the Space shows paper, method code and per-problem kernels for all 235 SOL-ExecBench problems
1. Kernels were generated by Claude via Amazon Bedrock, verified on the SOL-ExecBench site, not production-ready; some adapt NVIDIA CUTLASS/CuTe code (BSD-3-Clause)
2. Method: four loops, one search per problem, and agents share memory only through each problem's archive
3. Space content is CC BY-NC 4.0 (non-commercial); the demo film music is excluded; code on GitHub is "coming soon"
4. Paper is arXiv 2611.19230 (Hugging Face Papers); problems grouped by leaderboard L1, L2, Quant, FlashInfer

**Reported results:** Space page text only: no SOL scores, speedups or loop details in the fetched README; those live in per-kernel pages and the paper, which were not fetched.

**Assessment:** Only the Space README was read; method and results are unverified here. Everything targets NVIDIA B200 (CUTLASS/CuTe), so the kernels are not transferable to gfx90a or Zen 5. Transferable idea: archive-as-only-shared-memory design for kernel-search agents, matching the AKX-type loop. Non-commercial license limits reuse of kernels and code.

**Dive corrections:** Cites 235 problems and four leaderboards, but no per-leaderboard counts or scores appear in the fetched text.

**Reader should conclude:** Treat as a design reference for kernel-search agents only; hold off until the paper (arXiv 2611.19230) is read, and do not reuse its kernels (B200-specific, CC BY-NC).

**Anchors**
- claim 0 (README intro): "CompoundingKernel is a self-improving system that writes and tunes GPU kernels for NVIDIA B200. This Space shows the paper, the method code, and the kernel it found for each of the 235"
- claim 1 (README, What is here): "The kernels were generated by Claude via Amazon Bedrock. They are verified on the SOL-ExecBench site and are not production-ready. Some kernels include or adapt code from NVIDIA CUTLASS / CuTe (BSD-3-Clause)"
- claim 2 (README, What is here (Method)): "the four loops, one search per problem, and how the agents share memory only through each problem's archive."
- claim 3 (README, License): "CC BY-NC 4.0 (Creative Commons Attribution-NonCommercial 4.0 International). See [LICENSE](LICENSE). The demo film's music is not covered by this license"
- claim 4 (README intro (Paper)): "Paper:** [CompoundingKernel: Self-Improving from Zero to First](https://huggingface.co/papers/2611.19230) on Hugging Face Papers; PDF on [arXiv 2611.19230]"

## intake-3313 QWER: quantization experiment code and manuscript (Quantized Weights and Errors in Reasoning at Three Bits)
URL: https://github.com/skytinstone/QWER | read_depth: FULL | credibility: 3 | verdict: worth_investigating (low priority; watch)

**Key claims**
0. Extended study on Qwen3-4B: GPTQ W3 loses 14.7pt on the hard set (judgment errors, not length), and QWER-CL is not significantly better than GPTQ (+1.7pt)
1. Fork pilot: LoRA restoration failed (AIME25 -2.5pt, truncation 9%->34%)
2. At 3-bit KV, choosing which layers to protect by branch sensitivity beats a boundary-layer rule by +16.7pt [+7.5, +26.7] on AIME25 (exploratory)
3. Diagnostic run: BF16 vs GPTQ W3 on AIME 2025 shows accuracy -22.5pt [-35.0, -10.8] with length +3.1% (interval includes 0)
4. Main paper experiment (kvq): QWER-KV with branch-based KV layer allocation over 4 models x 5 benchmarks, 6 comparison rules

**Reported results:** Mostly small-scale n (AIME ~30 problems, wide CIs); the main kvq experiment is listed as prepared but unrun (status 2026-11-15).

**Assessment:** Honest, pre-registered, negative-result-heavy repo: the only positive result is an exploratory KV-allocation signal on one 4B model and AIME25. Colab/A100 + vLLM + fake-quant, so no MI210 or EPYC path and no real packed kernels. Idea is relevant to the low-bit/KV work (which KV layers deserve more bits) but is unconfirmed. README is Korean. The README says LAQuant comparison was corrected in v1.1.

**Dive corrections:** README is entirely in Korean; quotes are verbatim Korean.; The sibling intake-3307 paper may differ from this repo state; this repo is dated 2026-11-15.

**Reader should conclude:** Do not treat the +16.7pt KV-allocation result as established: it is exploratory, single model, and its confirming kvq run has not been executed; the repo mainly documents what fails.

**Anchors**
- claim 0 (README, 현재 상태 (study)): "GPTQ W3 는 hard set 에서 −14.7pt (길이가 아니라 판단 오류), QWER-CL 은 GPTQ 대비 유의하지 않음(+1.7pt)"
- claim 1 (README, 현재 상태 (fork-4b)): "새 방법론 파일럿(fork-4b, 완료)**: LoRA 복원은 실패(AIME25 −2.5pt, 잘림 9%→34%)"
- claim 2 (README, 현재 상태 (fork-4b)): "같은 메모리의 3비트 KV 에서 분기 민감도로 지킬 층을 고르면 경계층 규칙보다 +16.7pt [+7.5, +26.7] (AIME25, 탐색)"
- claim 3 (README, 실행 이력 table, diag row): "BF16 vs GPTQ W3, AIME 2025 | A100 40GB (첫 세션만 L4) | 정확도 −22.5pt [−35.0, −10.8], 길이 +3.1% (구간이 0 포함)"
- claim 4 (README, 현재 상태 (kvq)): "**논문 본 실험(kvq)**: QWER-KV — 분기 기준 KV 층 배분을 4개 모델 × 5개 시험 벤치마크, 비교 규칙 6종"

## intake-3314 LAQuant: A Simple Overhead-free Large Reasoning Model Quantization by Layer-wise Lookahead Loss
URL: https://arxiv.org/abs/2605.08755v1 | read_depth: FULL | credibility: 3 | verdict: worth_investigating

**Key claims**
0. Qwen3-4B W3G128: LAQuant improves AIME25 Pass@1 over ParoQuant by 15.11 pp (1.93 pp over ParoQuant++ at matched calibration)
1. Decode at 3-bit (Table 3, RTX A6000 per caption): Qwen3-4B reaches 231.3 tok/s (3.42x FP16) vs ParoQuant 203.5 (3.01x), because LAQuant needs no online rotation
2. Removing the online rotation raises throughput 6-11% at W4 and 11-14% at W3 relative to ParoQuant
3. Training Qwen3-8B drops from 19.82 to 14.91 GPU hours (24.8% reduction) at slightly lower peak VRAM
4. Limitations: a gap to FP16 remains at W3G128 (9.67, 8.28, 5.53 pp on Qwen3 1.7B/4B/8B); code is not yet released

**Reported results:** Qwen3-4B W3G128 reasoning avg 58.1x vs FP16 66.40, ParoQ++ 57.20, GPTQ 26.01 (Table 1); lookahead depth ablation on Qwen3-1.7B: k=0 26.88, k=1 29.33 AIME25 (Table 5a); INT3 4B decode 231.3 tok/s on A6000.

**Assessment:** Weight-only layer-wise QAT yielding a plain W3 checkpoint with no online transform: the output format is the standard group-wise INT3 format, so the trained weights are portable in principle to any W3G128 kernel. But the speed numbers rely on a CUDA GEMV kernel (A6000/A100); nothing is shown for gfx90a, and MI210 would need a ROCm INT3 GEMV. Training needs GPUs and a DeepSeek-R1 trace corpus. Code is "blind_review" only, so not reproducible yet. License CC BY-NC-ND 4.0. Supports the thesis in intake-3313 that long-decode failures come from KV fidelity/judgment errors.

**Dive corrections:** Abstract says "Code will be made available at blind_review": no released code at fetch time.; Table 1 Qwen3-4B LAQuant average is truncated in extraction; the 58.1 prefix is not used as a key claim.

**Claim corrections:** [{"claim_index": 3, "effect": "qualify", "note": "The quoted sentence does not name which baseline has 19.82 GPU hours; Table 4 compares ParoQuant, ReasoningQAT and LAQuant."}]

**Reader should conclude:** LAQuant is a credible recipe for better W3 reasoning quality at zero runtime overhead, but all speed claims are CUDA-only and the code is unreleased; for MI210 or EPYC it is only a source of weights/recipe, and an INT3 kernel there must be built.

**Anchors**
- claim 0 (Abstract): "For Qwen3-4B under W3G128 quantization, LAQuant improves AIME25 Pass@1 over ParoQuant by 15.11 pp (1.93 pp over ParoQuant++ at matched calibration)"
- claim 1 (5.2 Efficiency, Table 3): "ParoQuant 3 283.7 (x2.05) 203.5 (x3.01) 177.0 (x4.63) 198.13 (x4.90) LAQuant 3 316.9 (x2.29) 231.3 (x3.42)"
- claim 2 (5.2 Efficiency, Inference): "Removing the online rotation consistently improves throughput: 6–11% over ParoQuant at W4 (avg 7.7%) and 11–14% at W3 (avg 12.5%)."
- claim 3 (5.2 Efficiency, Training): "on Qwen3-8B, training drops from 19.82 to 14.91 GPU hours (24.8% reduction) at slightly lower peak VRAM"
- claim 4 (Appendix L Limitations): "At W3G128, a measurable gap to FP16 remains on competitive reasoning: 9.67, 8.28, and 5.53 pp on the Qwen3 1.7B/4B/8B reasoning average (Table 1 )."

## Derived actionables
- S2A-1 [intake-3311] Record that Loom gfx90a is Focused-correctness / Baseline-performance; do not plan an MI210 Loom port until a per-model overview shows LLM decode numbers on gfx90a (owner S1/AKX, box): Targets page rates gfx90a below CDNA 3/4; README gives no LLM benchmarks
- S2A-2 [intake-3314] Check whether a ROCm INT3 W3G128 GEMV exists or is cheap to port from the GPTQ kernel before any MI210 LAQuant-style W3 serving test (owner S1/low-bit lane, box): Speedups (3.42x on A6000) come from a CUDA INT3 GEMV with no online rotation; unproven on gfx90a
- S2A-3 [intake-3314] Watch for code release of LAQuant (currently blind_review) and re-evaluate (owner S3/backlog, watch): Not reproducible without code; CC BY-NC-ND license
- S2A-4 [intake-3313] Treat the +16.7pt branch-sensitivity KV allocation as a hypothesis for low-bit KV work; revisit only when the kvq run reports (owner S3/backlog, watch): Exploratory, single 4B model, wide CI; main kvq experiment unrun
- S2A-5 [intake-3312] Read arXiv 2611.19230 for archive-only memory design before the next AKX loop revision (owner S1/AKX, box): Only the Space README was read; design may transfer to kernel-search agents but kernels are B200-specific

## Dive-surfaced sources (for Sweep 3)
- https://arxiv.org/abs/2611.19230: CompoundingKernel: Self-Improving from Zero to First; settles: Loop design, archive schema and SOL-ExecBench results behind the Space (fetch)
- https://rocm.github.io/hrx-system/loom/serving/workflows/fetch-and-serve/: Loom fetch-to-serve guide; settles: Whether any LLM model preset runs on gfx90a via loom-serve (fetch)
- https://rocm.github.io/hrx-system/loom/getting-started/acquiring-loom/: Acquiring Loom (install guide); settles: Driver and libamdf prerequisites for gfx90a (MI210) native execution (fetch)
