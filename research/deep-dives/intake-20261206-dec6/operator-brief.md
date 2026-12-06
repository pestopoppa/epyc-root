# Dec 6 2026 morning brief — operator request (verbatim)

Retained verbatim for the steering ledger (`.research-session.json` steering_ledger seq 1–25: scope and inline sources, items 1–22, closing instruction, mid-run instruction). Operator text, not source evidence.

## Scope

Scope: Dec 6 morning brief. The operator requested 15 X posts plus one GitHub repo. The repo, MisaZhu/ewokos, was judged a GrapheneOS side-quest item and is handled in the graphene-root brief, not here. The 15 posts' external sources are on the command line. Three of them are KB re-encounters, kept because the operator requested them: jasontitus/loopedqwen (KB intake-3122, now with a Qwen4 loop), arXiv 2605.23872 (KB intake-1269, cited by the Looped-Qwen4 rebuttal) and nvdriver (KB intake-3290; the repo moved from QuixiAI to the nvdriver org). Two threads carry original material that no static page holds, so they are distilled below as inline sources: the @AestherML sampling post, and the @selzer25 Perence thread remarks. Three requested items are off-substrate and kept short as requested: Apple GPU ISA, Forge (a Rust compiler) and nvdriver. Watched account @superalesha contributed llm.asm PR #137 (KB intake-3057/3058, flagged as a new version: an AVX-512 VNNI prefill kernel). His posts were commentary. Current project context: Wave 31 Super-Champion 97163a1a5 (Wrap-Up #100) and the open HIP-graph reuse break when the active slot count changes. INF-88 AMD upstream contribution is active, and the orchestrator's Dec 4 packets P9–P11 have landed.

## INLINE SOURCE 1

locator: inline:operator-paste-2026-12-06-aestherml-qwen4-sampling (distilled from the X post by @AestherML, 2026-12-04 20:26 UTC, and its attached settings screenshot; to be recorded as url: inline:aestherml-qwen4-sampling, source_type: blog, discovered_via: input, with a locator_note; author claims under External Content Quarantine)
author/date: @AestherML (self-described AI researcher), 2026-12-04
brief: Dec 6

> SOURCE-QUARANTINE: {url: "inline:aestherml-qwen4-sampling", retrieved: "2026-12-06T00:00:00Z", sha256: "operator-paste"}

```text
# Qwen4-35B-A3B sampling recommendations (author claims)
- Claim: wrong sampling parameters are the most damaging mistake when running an open-weight model.
- Recommended for Qwen4 35B: temperature 0.6 to 1.0; top_p 0.95; top_k 20; min_p 0.05 to 0.15 ('absolutely do not set to 0').
- The author's own UI settings (screenshot): temperature 0.60, top_p 0.95, min_p 0.15, repeat penalty 1.00, DRY 1, draft tokens Auto; top_k left blank; reasoning effort unset in the shot.
- Gaps: no measurements, no benchmark or failure examples; an opinion post. A related measured data point exists elsewhere: the HF Harness Leaderboard found Qwen4 loops until timeout at temperature 0.2 (Mistral Vibe harness).
```

## INLINE SOURCE 2

locator: inline:operator-paste-2026-12-06-selzer25-perence-thread (distilled from the X thread by @selzer25, 2026-12-05 20:19 UTC, his self-replies through 2026-12-06 02:59 UTC, and his follow-up post 2026-12-06 03:33 UTC; complements business.pcific.ai/blogs/perence; to be recorded as url: inline:selzer25-perence-thread, source_type: blog, discovered_via: input, with a locator_note; author claims under External Content Quarantine)
author/date: @selzer25 (CTO, PCIFIC), 2026-12-05
brief: Dec 6

> SOURCE-QUARANTINE: {url: "inline:selzer25-perence-thread", retrieved: "2026-12-06T00:00:00Z", sha256: "operator-paste"}

```text
# Perence thread remarks beyond the blog (author claims)
- Headline: Qwen4-35B-A3B at 1,083 tok/s end-to-end single-stream on one RTX 5090 (198 tok/s on day one, 24 versions later, 5.46x); lossless speculative decoding.
- Concurrency: 1,083 tok/s is one user. 16 concurrent users give 1,439 tok/s total (~66 tok/s median each). The target is 32 concurrent users at ~270+ tok/s each.
- Comparison with Basalt, as he states it: roughly tied single-stream (1,080 vs 1,083 tok/s), but Basalt batches much better (5,581 tok/s across 32 streams vs 1,439 across 16) and reads prompts faster (32.7K tok/s). Perence's focus is serving: 270 ms drafter boot, 706 ms non-weight boot, 32.8 ms warm text TTFT, 0.26 ms 4K prefix restore, 214 ms with 3 photos, scale-to-zero ZDR hosting.
- Weights and memory: a vanilla NVFP4 port of the 35B MoE core, ~22 GB. The ~20 GB FP8 Engram/n-gram table never changes during decode, so it is mmap'd straight from safetensors and a low-priority background warm-up pulls it into host RAM with 2 MiB hugepages; lookups then hit RAM, not disk.
- Context: 64K is the sweet spot on 32 GB; more 'crumbles'. Not tested at 1M.
- Kernel notes (reply in Chinese): NVFP4 runs on the 5090's 5th-gen FP4 tensor cores; hot model state is kept in the 96 MiB L2; each decode step replays as one full CUDA Graph with Programmatic Dependent Launch. NVFP4 uses 16-value blocks with FP8 scales vs MXFP4's 32-value power-of-two scales. A 4090 port would need FP8 or INT4.
- Follow-up correction (2026-12-06 03:33 UTC): the post 'made it sound too good to be true' and lacked benchmarks; the engine is unfinished, heavily tuned for the PCIFIC stack rather than general use, now optimising for batch 32 (then 64); closed source for now; recommends Basalt as the open-source option.
- Gaps: closed source, no independent reproduction, single vendor stack.
```

## Operator steering

Operator steering (context for Stage 1 ranking and Stage 3 grounding, not authorization to write handoffs):

The common lines, repeated on items 1–4, 6–11 and 13:

- Extract: the performance principles themselves — data layout, tiling, wavefront mapping, LDS use, fusion, quant packing and dispatch rules.
- Check: whether each principle works on the MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) or the Zen 5 EPYC CPU (AVX-512, NPS4).

### KERNELS / LOW-LEVEL

**1. llama.cpp PR #33448, HIP Vega20 MMVQ-to-MMQ crossover for speculative verify** (github.com/ggml-org/llama.cpp/pull/33448, merged 2026-12-05). On gfx906 (MI50), ggml_cuda_should_use_mmvq() now switches to MMQ at ne11 >= 5 for Q4_0/Q4_1 and at ne11 >= 6 for Q3_K/Q4_K/Q5_K/Q6_K/IQ4_XS/Q8_0. Before the change, MMVQ_PARAMETERS_GCN dropped to nwarps=1 at ne11 5..8 and re-decoded weights per column, so pp8 ran slower than pp16. Reported on Qwen3.8-27B: pp6 +24.8%, pp7 +27.0%, pp8 +38.6% on Q4_0 (80.99 -> 112.23 t/s); pp8 +33.9% on UD-Q4_K_XL (66.75 -> 89.41 t/s); 185/185 MUL_MAT tests pass. Target hardware is gfx906 only (cc == GGML_CUDA_CC_VEGA20); it does not run on gfx90a as merged, but the same dispatch function governs the gfx90a path.
(Specifically: the per-quant MMVQ->MMQ batch crossover for verify batches ne11 = 2..8; whether MMVQ on gfx90a also falls to nwarps=1 and re-decodes per column at ne11 5..8; measure the crossover for Q8_0, Q4_K_M and IQ4_XS at T=4 verify and np=4/8 on the Super-Champion branch.)
Value: INF-50 DFlash2/MTP verify-batch throughput and the Wave 31 np=4/8 concurrent lanes; INF-88 AMD upstream contribution (a gfx90a crossover PR with measured numbers would be cheap and mergeable); KLD gates unaffected (dispatch-only).

**2. Octave KV, a native 3-bit KV cache for AMD GPUs in vLLM** (rocm.blogs.amd.com/software-tools-optimization/octave-kv/README.html, 2026-12-04; vLLM PR #59774, RFC #59773). Each (token, KV head) vector gets random sign flips and a Walsh-Hadamard transform over 256 dims, then a fixed Lloyd-Max 3- or 4-bit codebook with one norm-preserving fp16 scale. QK runs as int8 WMMA/MFMA (v_mfma_i32_16x16x32_i8 on MI300) straight from packed codes, with one scale per 64-dim block. PV runs in fp16 with the V scale folded into the probabilities. Eight loader waves unpack 16-token tiles into double-buffered LDS ahead of sixteen compute waves. Reported: one MI300X holds 7.01M tokens vs 3.60M with AITER fp8. Four RX 7900 XTX hold 2.07M vs 446k with fp16 (4.6x). GSM8K is 92.4 vs 91.8 fp16. At 380k tokens NLL rises 0.0015 nats over fp16. MI300X per-layer decode is 65 vs 103 us at 128k. Head size 256 only for now. Runs only on gfx942 and gfx1100; the backend refuses to start on other GPUs. Not gfx90a.
(Specifically: Hadamard rotation plus fixed Gaussian Lloyd-Max codebook for K and V; 4-codes-per-int32 unpack to int8 in registers feeding int8 MFMA (gfx90a has v_mfma_i32_16x16x16i8 and v_mfma_i32_32x32x8i8, not the 16x16x32 form); V-scale folded into softmax; producer/consumer wave split with double-buffered LDS; whether the fp16-denormal codebook trick holds on CDNA2 MFMA denormal handling; Qwen4 QSA layers are only 10 of 40, so measure the KV share before investing.)
Value: kv-cache-program / KV compaction and the long-context Q4 lanes (d64k-d128k); a format candidate beside Q8_0 KV with KLD gates.

**3. SAGE-EXL3 quants of Qwen4-35B-A3B** (huggingface.co/vcruz305/Qwen4-35B-A3B-SAGE-REXL3-4.65bpw, huggingface.co/vcruz305/Qwen4-35B-A3B-SAGE-REXL3-3.27bpw, github.com/vcruz305/Qwen4-35B-A3B-SAGE-EXL3-recipe; operator-requested via @ViC305 post, 2026-12-05). Mixed-precision EXL3 with per-tensor K values (self-describing on the trellis); the SAGE method is unpublished. Reported vs BF16 (full vocab, float64 logits): 4.65 bpw KLD 0.0290, top-1 93.70%, 21.81 GiB on device. 3.27 bpw KLD 0.0581, top-1 91.06%, 16.16 GiB. The 38.15 GiB BF16 n-gram table is unquantized and host-resident or streamed. KV is ~6,195 B/token at Q4 and ~11,827 B/token at Q8 across the 10 QSA layers plus MTP. The recipe measures 77.4 tok/s single-stream with DFlash2 on a DGX Spark (126.2 on code; MTP 61.7). The post claims 52.6% lower KL than EXLR8, 54.8% lower than TensorFold TFQ, 61.5% lower than Unsloth Q4_K_XL and 45.9% lower than official FP8 (an author-extended chart). CUDA only (ExLlamaV3/TabbyAPI); does not run on gfx90a or the CPU.
(Specifically: per-tensor variable-K trellis allocation as a bit-budget policy; keeping the n-gram/PLE table unquantized BF16 in host RAM; KLD/top-1 measured against BF16 with float64 logits as the comparison protocol for your GGUF recipes.)
Value: INF-80 EXL3 CPU/MI210 implementation (a quality target for EXL3-LB1b and EXL3-4 MFMA) and GGUF-RECIPE-REFTRACES/KLD gates (compare Q8_0/Q4_K_M/IQ4_XS KLD on Qwen4 against 0.029/0.058).

**4. exl3-fast-quant** (github.com/MiaAI-Lab/exl3-fast-quant; operator-requested via @MiaAI_lab post, 2026-12-05, quoting her 2026-12-03 launch). Bit-exact speedups for ExLlamaV3's trellis quantizer. The quantize_tiles kernel is 2.47x faster at K=2, 2.17x at K=3 and 1.83x at K=4 (0 bit diffs across 32 K x codebook instantiations). A 2-layer MoE conversion runs 2.04x faster end-to-end (1,348.4 -> 661.7 s at chunk 32), or 1.78x with -5.65 GiB peak VRAM at chunk 24. A multi-GPU RNG race is fixed. v1.1.0 (2026-12-03) fixes an upstream argmin_cost off-by-1 read (tile MSE -0.20% at K=2, -0.12% at K=3, -0.04% at K=4, opt-out flag kept for parity). It adds closed-form post-LDLQ per-column sv rescaling (proxy_err -0.53% to -0.68%) and a warm-started g_scale search (1.55-1.59x). Caveats: an X community note says most kernel changes have been in mainline ExLlamaV3 in some form since 2026-09-12. The 2026-12-05 post claims 'higher quality quants' and shows an unpublished screenshot claiming a 1.1T MoE at 2.5 bpw (2.2 TB -> 363 GiB) with '6-8 bit-grade fidelity' over 203,778 held-out tokens in 11 domains; nothing released. CUDA only.
(Specifically: bit-packed Viterbi traceback edges (2/4/8 bits per edge by K), branchless packed half2 argmin, 4- or 8-wide per-thread work with zero spills, the argmin off-by-1 fix, and the closed-form Hessian-optimal scale fold; all apply to any EXL3 quantizer port, on HIP or AVX-512.)
Value: INF-80 EXL3 (quantizer correctness and speed if you quantize Qwen4 EXL3 yourself); check the upstream off-by-1 against whatever EXL3 code INF-80 vendors.

**5. llm.asm PR #137, AVX-512 VNNI batched Q8_0 prefill** (github.com/alesha-pro/llm.asm/pull/137, merged 2026-12-05 23:01 UTC, contributor jpr5; watched: @superalesha repo; KB intake-3057/3058, new version). On AVX-512 VNNI CPUs the batched Q8_0 prefill kernel runs 16 rows x 16 tokens with vpdpbusd, doing the same one-float-step-per-block arithmetic as #134, so output is byte-identical. Other CPUs keep the AVX2 path. Results on Qwen3-0.6B Q8_0 (667-token prompt then 64 tokens, best of 5-7, one thread per core):
- EPYC 9R14 (Zen 4): prefill 438 -> 750 tok/s at 8T and 500 -> 661 at 16T, vs llama.cpp b12855 at 742 and 1,237. Decode 48.9 / 83.9 vs llama.cpp 60.0 / 104.5.
- Sapphire Rapids: 253 -> 610 at 8T, vs llama.cpp 1,002.
- Zen 2 (no VNNI): unchanged.
- Logits are identical at -t 1/8/16 on every CPU.
Runs on the EPYC 9655 (Zen 5 has AVX-512 VNNI); no GPU.
Value: a deterministic, byte-exact VNNI Q8_0 GEMM reference for the CPU lane (INF-70 CPU-FA work, Chain-series CPU decode). The 16x16 vpdpbusd tile and the one-float-step-per-block reduction are worth diffing against ggml's AVX-512 VNNI Q8_0 path. It does not beat llama.cpp at 16T, so treat it as a correctness/determinism reference, not a speed target.

**6. Perence by PCIFIC** (business.pcific.ai/blogs/perence; operator-requested via @selzer25 thread, 2026-12-05; see INLINE SOURCE 2). A closed-source Rust host plus sm_120a CUDA engine for Qwen4-35B-A3B-NVFP4 on one RTX 5090. It uses a 5-layer FP8 parallel block drafter at T=0.2 with lossless stochastic verification.
Reported progression over 24 iterations:
- V1-V7: 198.3 -> 372.3 tok/s from zero-spill kernels, fused MoE preludes and split-KV FP8 attention.
- V8-V12: 467.4 -> 544.3 tok/s; lm_head reaches 93.8% of GDDR7 peak (160.6 us) via L2 pinning of hot SSM state, hardware PDL and on-GPU verification.
- V20: B=8 verify under 5 ms via a parallel-router zero-barrier MoE.
- V21.1: fused Hyper-Connections (~80 fewer launches).
- V24: 1,082.9 tok/s effective end-to-end (1,246.7 raw), 4.96 ms 40-layer B=8 verify and 397.2 us drafter block; C=16 gives 1,439.1 tok/s aggregate with 21.55 ms p95 ITL.
- Cold-L2 profiling showed FP8 drafter weights beat 4-bit once the 40-layer verify has swept L2.
Blackwell/NVFP4 only; does not run on gfx90a.
(Specifically: one unbroken graph replay per decode step (HIP graphs on gfx90a; your Wave 31 diagnosis shows reuse breaking when the active slot count changes, and lone-straggler promotion to the single-stream graph is the Perence answer); fused HC (~80 fewer launches, compare W31C); keeping recurrent GDN state cache-resident (MI210 L2 is 8 MB, so test whether 30 GDN layers' state fits); a drafter-precision choice made under cold-cache conditions (Q8_0 vs Q4 drafter on gfx90a); mmap + 2 MiB hugepage warm-up of the PLE/n-gram table on the EPYC host, NUMA-aware under NPS4.)
Value: INF-50 DFlash2 drafter precision, the HIP-graph reuse follow-up after Wave 31, and PLE residency on the CPU lane.

**7. tqLLM** (github.com/turbo-tan/tqllm; operator-requested via @coffeecup2020 post, 2026-12-04, with release-card image). A C++ engine for Qwen models and TurboQuant GGUF on CUDA and Metal, plus native V100 sm_70.
- 2.0.0 card, one RTX 3090, Qwen4 UD-IQ4_XS, greedy, thinking off: 556.3 tok/s MTP decode at 8K context (2K: 335.1; fresh: 278.0) vs Strata qwen4-opt --spec 2 at 194.4, and stated as 3.21x llama.cpp draft-mtp. Prefill 4,903 tok/s at 8K vs llama.cpp 4,085. V100 decodes 97.3 tok/s Qwen4; M5 Pro MLX 119.7 tok/s MTP.
- Since then: v2.1.2 adds Qwen4 DFlash2 on Mac (108 tok/s at 4K prompts) and tree verification on CUDA. Release notes mention an experimental Vulkan backend for old AMD consumer cards (out of scope for Instinct).
CUDA/Metal only; does not run on gfx90a; no CPU path claimed.
(Specifically: MTP with a +40K draft vocabulary (compare llama.cpp PR #29143's d2t trim); tensor-core QSA prefill at 8K; '--moe-host-mb auto' expert spill policy; a coherence gate per (file, GPU) pair before release, which mirrors your P8/KLD gates.)
Value: competitor tracking for INF-50 MTP/DFlash2 speed claims on Qwen4; low direct transfer.

**8. Basalt** (github.com/jesdga95/basalt; operator-requested via @mingzi206 post, 2026-12-05). A local LLM engine for NVIDIA Blackwell sm_120/121 only (CUDA 13; Linux x64 needs AVX2, GB10 Arm64). It has NVFP4 packs, MTP/DFlash2/DSpark drafters, MoE experts resident in system RAM, an OpenAI/Anthropic API and a 'qwen4exp' build target; Qwen4 reads video. The post relays r/LocalLLaMA claims for Qwen4: 298.6 tok/s on a 16 GB RTX 5070 Ti (131K) vs llama.cpp 48-73, and 460-510 tok/s daily chat on an RTX 5090 (66K), up to 1,142 structured and 844.6 peak. A single 46.2 GB pack bundles NVFP4, vision, MTP and DFlash2. Perence's author cites Basalt at 1,080 tok/s single-stream and 5,581 tok/s across 32 streams. None of these Qwen4 numbers are in the README. Blackwell only; no gfx90a or CPU-only path.
(Specifically: experts that do not fit in VRAM kept in host RAM with resident-expert scheduling, and the n-gram table on SSD; batching design behind the 32-stream number if documented in docs/.)
Value: low; a reference for an MI210 64 GB + 1.13 TB host split if you ever serve a model larger than VRAM.

**9. Tacit Research, kernel-checked equivalence proofs for agent-optimized machine code** (tacitresearch.com/blog/proved-faster-machine-code/; operator-requested via @nathanrs post quoting @tacit_research, 2026-12-04). An agent rewrites the hottest Arm64 functions of a compiled program and proves a fixed statement in Lean. The statement says that on any call the original handles, the rewrite returns the same results, leaves memory the same and makes the same system calls. Lean's kernel then re-checks the proof against the exact bytes. Crypto code also gets a proved constant-time check, and a loader patches the binary at start only if the build matches. Reported on AWS Graviton4, against the best of several compiler builds: unzip 1.61x (CRC loop switched to the 8-byte CRC instruction after verifying the table), ICU 1.28x, libsignal 1.13x (1.33x average). Ten s2n-bignum routines run 1.04-1.34x; on top of the vendor's own fastest versions it adds a further 1.05-1.06x on five of them. Limits: single thread, no signals, one function at a time, Arm64 Linux only; x86 planned. Not GPU; Arm64 only for now.
(Specifically: a fixed, pre-declared acceptance statement independent of the agent; a simulation-relation proof for loop rewrites with fallback into the original code; byte-pinned loading; these map onto AutoKernel acceptance as bitwise/KLD equivalence gates rather than Lean proofs.)
Value: AutoKernel / INF-82 AKX acceptance design (pairs with TensorLean, KB intake-3453, and the Dec 5 HIP launch bitwise-equivalence write-up).

**10. nvdriver** (github.com/nvdriver/nvdriver; KB intake-3290 under its old QuixiAI path, now redirected; operator-requested via @cha0tik post, 2026-12-05). A clean-room Rust NVIDIA kernel driver; the post says ~250 PRs were merged in a week, many from Pascal owners. A P40 memory-layout fix, a P4 unload-lock fix and 1080 Ti memory-clock work carried to a 1070 Ti were contributed. CUDA start time on the 1080 Ti went from 8.5 s to 0.3 s via a P100-found fix. NVIDIA only; no MI210/EPYC relevance.
(Specifically: none expected; at most driver-level startup-latency debugging as a pattern.)
Value: low; record as a re-encounter on intake-3290.

**11. Apple G13 GPU reverse-engineering** (github.com/dougallj/applegpu, dougallj.github.io/applegpu/docs.html; operator-requested via @mathfournity post, 2026-12-05). Dougall Johnson's reverse-engineered documentation of the M1/A14 GPU ISA: register model, variable-length encoding and execution, plus a Python assembler, disassembler, emulator and a Metal compiler-explorer script. Apple only; no gfx90a/EPYC path.
(Specifically: none directly; the method of documenting an ISA from a disassembler plus emulator is a template for reading gfx90a ISA dumps in AutoKernel.)
Value: low; reference only.

**12. Forge v0.1.0** (github.com/0xtlt/forge; operator-requested via @zeroxtlt post, 2026-12-05; self-reply links forge.prismsdk.dev). A drop-in Cargo replacement with a Rust-native compiler backend (no LLVM) and a content-addressed build store shared across git worktrees. Author claims: 42x faster builds across worktrees, 3.1x less CPU on cold builds, 20-52% smaller binaries, 18+ cross targets with bundled rust-lld, rustc compiled in 72 s (89 MB vs 232 MB). Replies report failures building some crates (e.g. rust-skia). Not inference-related; CPU build tooling only.
Value: none for inference; low priority, kept because the operator requested it.

**13. QuantForge (arxiv.org/abs/2609.34680), CHALICE (arxiv.org/abs/2612.04850) and CANN Bench 2 (arxiv.org/abs/2612.04382).**
- QuantForge: LLM program search over multi-stage MXFP4 W4A4 PTQ, guided by a paired BF16 twin with local counterfactual controls. Seeded from GPTQ, it finds HiRes, which has the lowest C4 perplexity and mean degradation on all 7 models (3B-32B), -41% on Qwen3-32B vs WUSH. It hits the held-out target 6/8 vs 3/8 seeds against reflection memory.
- CHALICE: jointly optimizes FP4 codes, stored scales and the global multiplier under one frozen quadratic layer-output objective. Perplexity is within 0.09 of the best baseline in 8 of 10 blocks, with up to +2.6 AIME25 on Qwen3.5-9B NVFP4; the ablation takes WikiText-2 perplexity from 9.28 to 8.81.
- CANN Bench 2: 60 Ascend operators (21 new, including sparse attention, low-precision quant and stateful fused kernels). Each has 20 public and 80 hidden cases, scored against analytical time anchors on 910C/950. The evaluator restricts built-in kernel calls and rotates input addresses during timing to stop reward hacking.
FP4/MXFP4 and Ascend do not run on gfx90a.
(Specifically: a paired full-precision twin with per-stage residual remeasurement as the search signal for GGUF recipe search; joint code+scale optimization with an exact incremental verifier, applicable to Q4_K/IQ4 block scales; anti-reward-hacking timing rules (address rotation, banned library calls, hidden cases) for AutoKernel scoring.)
Value: INF-80 GGUF-RECIPE work and INF-82 AutoKernel evaluation hygiene.

### INFERENCE SYSTEMS / HARNESS / POST-TRAINING

**14. llama.cpp PR #33778, qwen4exp MTP hidden norm over the full hc*n_embd width** (github.com/ggml-org/llama.cpp/pull/33778, merged 2026-12-05 07:45 UTC). The MTP pre-FC hidden norm (nextn.hnorm) had been applied per HC stream with gammas reshaped to [n_embd, hc]. vLLM and SGLang apply one RMSNorm over the whole hc*n_embd residual (HF transformers matches the old behaviour; the issue's BF16 eval favours the global norm). The GGUF already stores the weight 1D, so no re-conversion is needed. Target output is unchanged. Reported with Qwen4-35B-A3B Q4_K_M and draft-mtp depth 3 on GB10: draft acceptance on code copy/edit 66.8% -> 73.2%, mixed chat 46.0% -> 47.5%; depth 1 is unchanged. Model-level fix, backend-agnostic: applies on gfx90a and EPYC.
Value: INF-50 MTP lanes on Qwen4 (CPU Chain 83 MTP d=2, any GPU MTP depth >= 2). Check whether the fork's qwen4exp has it before trusting MTP acceptance numbers, and re-measure acceptance at d=2/3.

**15. llama.cpp PR #29143, d2t draft-vocabulary trim for MTP on qwen35/qwen35moe** (github.com/ggml-org/llama.cpp/pull/29143, merged 2026-12-05). The MTP head can use a trimmed draft vocabulary through a d2t map, cutting the lm_head cost of each draft step (no numbers in the merge text). Backend-agnostic.
Value: INF-50 MTP on the Qwen3.6 family; lm_head was 390.7 us/token in the Wave 31 profile, so a trimmed draft head matters at depth >= 2.

**16. Looped Qwen4-35B-A3B and the rebuttal** (blog.tiltastech.com/projects/looped-qwen4-35b-recurrent-depth/, huggingface.co/sliderforthewin/Looped-Qwen4-35B-A3B, github.com/jasontitus/loopedqwen [KB intake-3122], huggingface.co/datasets/akhilaaa3/qwen4-35b-looped-vs-stock-eval, arxiv.org/abs/2605.23872 [KB intake-1269], huggingface.co/0xBakeer/Loop4-HC-v3.0-Qwen4-35B-A3B; operator-requested via @NFT_Chen post 2026-12-05 quoting his own Strata 0.2.27 loop post, @Akhila_988 post 2026-12-05 and @AgentSparko post 2026-12-05 quoting @0xBakeer).
- Tiltas: L12..27 looped T=3 with a 22.8 MB zero-LoRA sidecar (4-stream HC workspace entry plus 4 QSA cross-pass mixers at L15/19/23/27; base weights untouched). Reports LiveCodeBench v6 48.3 -> 66.7% (60 problems, +14/-3), AIME24 86.7 -> 93.3, AIME25 86.7 -> 90.0 with 13.9% fewer tokens, BFCL 90.0 -> 93.3, and an 8-suite macro of 75.4 -> 81.1 (561 -> 585 of 681). The H100 vLLM runtime does 1,120-1,360 tok/s at T=3.
- Rebuttal dataset: 475 problems per arm (AIME24/25 avg@5 plus all 175 LCB v6) with vLLM, 1x H100, temperature 0.6. Results: 368 vs 368 solved (77.47% each, +22/-22), 2.06x slower. AIME24 89.33 -> 89.33, AIME25 89.33 -> 85.33 (p = 0.18), LCB 57.14 -> 60.57 (p = 0.26). Released gates pass ~98.5% (entry) and ~99.9% (QSA mixers) of the hidden state through the residual. The 60-problem run-to-run spread is 6-12 problems.
- Loop4-HC v3.0: 17.41M-parameter zero-LoRA depth-attention sidecar (34.82 MB BF16) via a vllm-loop4hc plugin (needs --trust-remote-code). On the 681-problem suite: 81.02% (uniform T=3) vs stock 80.3%. Greedy: GPQA no-think 43.9 -> 51.0, BBH 63.5 -> 68.5. But LCB v6 is 66.67 -> 61.67, HumanEval+ 83.5 -> 80.5 and IFEval 58.5 -> 54.0 on its own card. Stock LCB v6 differs between the two model cards (48.3% vs 66.67%).
- Strata 0.2.27/0.2.28 ships an optional 'Loop (2 steps)' setting for Qwen4 (github.com/Niko1221/Strata, KB intake-1934). The post claims '15-20% quality' without a benchmark.
Not GGUF/llama.cpp-ready; vLLM plugin, sushi (Zig) or MLX runtimes only.
Value: test-time-compute lane, mainly as an eval-rigor case. Gains measured on 60-problem slices at temperature > 0 are inside run-to-run noise, so require n >= 400 and paired tests before any adoption. Do not port the loop to the fork unless an independent large-n replication appears.

**17. Mubit n-gram memory edit for Qwen4** (huggingface.co/MubitLabs/Mubit-Qwen4-35B-A3B-NGram-Memory-512; operator-requested via @rS_alonewolf post, 2026-12-05, plus his self-reply). It writes 512 novel enterprise CVE/policy facts into Qwen4's n-gram (PLE) table via a 9.74 MB sparse patch (safetensors, no pickle, trust_remote_code False). Reported on 1x H200 in BF16:
- k=512: 100.0% canonical recall, 90.5% unseen-rephrase recall, 6/6 retention, off-topic KL median 0.00475 / p95 0.0313, 0 collisions. Standard additive weight editing: 68.4% / 25.4% / 2/6.
- Selective 50-fact unlearning: 0.25 ms with 0 drift on the 462 retained facts, vs 94,107.8 ms for the baseline.
- Author reply: the 100% figure also partially edits shared experts in the last 4 layers; the n-gram table alone gives 92% recall, 6/6 retention and 0.31 ms deletion.
BF16 transformers only (56.8B params incl. table, 113.65 GB).
Value: MemRL / knowledge-refresh lane (epyc-orchestrator memory) on the Qwen4 slot. The PLE table is already a host-resident lookup in your stack, so a GGUF-side patch loader is plausible. Needs an independent check that general ability really holds (the 6/6 retention suite is small).

**18. HF Harness Leaderboard, Qwen4-35B-A3B across 20 harnesses** (huggingface.co/spaces/joelniklaus/harness-leaderboard; public bucket results/index.json; operator-requested via @bebuu_ai post, 2026-12-05, relaying @joelniklaus 2026-12-05 01:39 UTC). Qwen4-35B-A3B-FP8 at high reasoning effort ran 198 tasks (Terminal-Bench 2.1 with 87 tasks, DeepSWE with 111 offline), three attempts each, with a cheating-counts-as-fail rule enforced by atif-scan. Per-harness macro resolve rates from the index:
- Claude Code 62.1% (DeepSWE 60.96, TB2.1 63.22) and OpenHands SDK 62.0%.
- Pi 53.75% and Mistral Vibe 48.3% (TB2.1 44.06).
Mistral Vibe hardcodes temperature 0.2, at which Qwen4 reasons inside one reply until timeout. 16 of 20 harnesses are within noise of the leader. Rank correlation of Qwen4's harness order with the other models is 0.05 (others 0.29-0.59).
Value: orchestrator harness and sampling defaults for the Qwen4 slot (EV lanes, AutoPilot). Measure your own harness on Qwen4 rather than inheriting Qwen3.6 rankings, and never ship temperature below ~0.6 for Qwen4 reasoning (see INLINE SOURCE 1).

**19. Qwen4 sampling recommendations** (INLINE SOURCE 1; operator-requested via @AestherML post, 2026-12-04). Opinion, no measurements: temperature 0.6-1.0, top_p 0.95, top_k 20, min_p 0.05-0.15 (not 0); the author's own settings are T 0.6, min_p 0.15 and DRY 1.
Value: a default to A/B in the orchestrator's Qwen4 sampler config against the harness-board low-temperature failure; record as author claims.

**20. KV^2, a self-refining KV cache** (arxiv.org/abs/2610.03198). Query-agnostic KV compression for reused prefixes: a lightweight proxy scorer picks informative tokens, and only that subset is reprocessed to compute final eviction scores. Reported: on RULER 16K at a 2% budget, Qwen3-8B beats the next-best baseline by more than 40 points. It is best on LongBench at 2-5% budgets (still ahead at 10%), with lower compression runtime and peak memory than full-context reconstruction. Code released. Algorithmic; runs on any backend including the EPYC CPU.
Value: KV compaction and prefix reuse (kv-cache-program); a candidate scorer for compacting long agent prefixes before reuse. Only 10 of Qwen4's 40 layers hold KV, so check the gain per byte.

**21. JS^2, joint scheduling and speculative decoding for agentic serving** (arxiv.org/abs/2611.38629). Measurements show the bottleneck moves from decode latency at low concurrency to queueing at high concurrency, where speculation can hurt. JS^2 prioritizes jobs with fewer remaining LLM requests (estimated from plans, prompt state and trajectory matching). It switches between SD and non-SD paths per iteration using separate CUDA graphs and picks SD by load from offline profiles. Reported on vLLM and SGLang (3 LLMs, 4 workloads, 2 GPU platforms, 2 traces): up to 2.10x average job completion time vs the best baselines, at comparable tail latency and throughput. CUDA implementation; the policy is backend-agnostic.
Value: the orchestrator's routing/escalation and MTP/DFlash on/off policy at np=4/8. Graph-per-mode capture is directly relevant to the Wave 31 HIP-graph reuse break.

**22. DStreamer (arxiv.org/abs/2612.04814) and Spancast (arxiv.org/abs/2612.05048).**
- DStreamer: a lossless single-pass diffusion in-model drafter that reuses the target's KV (no separate draft KV cache). It is warm-started by consistency distillation, then trained with an acceptance-aligned RL objective. It beats DFlash and EAGLE-3 across concurrency 64-1024, with up to 3.8x aggregate throughput over autoregressive decoding at matched per-request rate. DStreamer++ gives 1.93-2.15x end-to-end RLVR speedup on Qwen3-4B/8B/14B (8xH100).
- Spancast: a non-Transformer, code-native drafter (Grouped State Channel recurrence, Null-Key Attention) with masked parallel tree decoding. It claims longer acceptance than learned and retrieval baselines, lower ITL and zero-shot transfer to unseen targets; no numbers in the abstract.
Value: INF-50 DFlash2 at batch (shared KV removes the draft-cache cost that grows with np x ctx). Spancast is relevant to code-heavy agent traffic; read for its acceptance numbers before any work.

## Closing instruction

Automatically accept every recommended deep dive and literature expansion for up to four Stage 2 sweeps.

## Mid-run instruction (2026-12-06, during Stage 1)

With autonomously until the stage 3 plan is ready for me to review
