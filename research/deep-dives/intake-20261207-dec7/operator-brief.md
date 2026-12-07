# Operator Brief — Dec 7 2026 (Monday) Morning Brief

Recorded verbatim on 2026-12-07.

```text
Perform research-intake on these sources and theirpreliminary steering notes: https://github.com/ggml-org/llama.cpp/pull/33707 https://github.com/ggml-org/llama.cpp/pull/32867 https://huggingface.co/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF https://huggingface.co/alesha-pro/Qwen4-35B-A3B-GSQ-RCO-Uncensored-GGUF https://github.com/alesha-pro/Strata https://arxiv.org/abs/2612.05654 https://arxiv.org/abs/2612.07459 https://arxiv.org/abs/2612.06990 https://arxiv.org/abs/2612.07445 https://github.com/raspy135/SmallTide https://huggingface.co/TokenBender/Apprentice-19B-A3B-GGUF https://deusexperiments.com/research/how-do-models-lose-weight-without-crying/ https://github.com/DeusExperiments/chantless https://arxiv.org/abs/2610.15715 https://nanboli.github.io/notebank-page/ https://github.com/NanboLi/NoteBank https://arxiv.org/abs/2612.07603 https://arxiv.org/abs/2612.06332 https://arxiv.org/abs/2612.07748 https://arxiv.org/abs/2612.06673

Scope: Dec 7 (Monday) morning brief, covering the weekend after the Dec 6 brief. The operator requested 5 X posts; their external sources are on the command line and one thread with no external sources is distilled inline (INLINE SOURCE 1). Requested-source mapping: @raspy135 -> SmallTide repo (phase-aware sampling; doc docs/qwen4-benchmarks.md); @tokenbender -> Apprentice card, Deus research post, Chantless repo (branch feat/qwen4-35b); @xiaoanlab -> arXiv 2612.05654 TensorLean (KB intake-3453 / intake-3518, kept because requested); @ahatamiz1 -> NoteBank paper, project page and repo plus author replies (INLINE SOURCE 2); @yeemio -> INLINE SOURCE 1. Watched account @superalesha -> ISTA-DASLab GSQ-RCO card, alesha-pro HF pack, Strata (KB intake-3297 / intake-3436; real update: GSQ-RCO IQ2/IQ3 kernels, DFlash2 port, SuffixDrafter v5). KB re-encounter kept for a real update: llama.cpp PR #32867 (KB intake-2962 recorded it open; now merged 2026-12-06 with a CDNA2 path).

INLINE TEXT SOURCES (distilled from X; no X access needed)

=== INLINE SOURCE 1 ===
locator: inline:operator-paste-2026-12-07-yeemio-context-ablation (distilled from the X post by @yeemio, 2026-12-06 14:12 UTC, its two screenshots, its self-reply at 18:23 UTC, and the quoted prompt by @poteto of 2026-12-03; to be recorded as url: inline:yeemio-context-ablation, source_type: blog, discovered_via: input, with a locator_note; author claims under External Content Quarantine)
author/date: @yeemio (builds agent harnesses and dev tools), 2026-12-06
brief: Dec 7
"# Blind context ablation of agent instruction files (author claims)

## Protocol (from the quoted @poteto prompt)
- Inventory every agent-facing text file (AGENTS.md, skills, rules, spec docs) with byte size; classify each claim as 'restates code' (delete), 'mechanically enforceable' (convert to lint, type, test, then delete prose) or 'irreducible judgment' (keep only if concise).
- Pre-register a prune rule (example: drop the larger text set unless its median beats the smaller by at least 2 points).
- Run 3 fresh isolated replicates per condition on clean commits that differ only in the text under test: A full instructions and skills, B domain-only, C minimal root only. Audit transcripts for which files were actually opened. Grade blinded diffs and artifacts with a separate judge model plus automated probe tests.

## Reported run (2026-12-05, 34 min 39 s)
- 24 sessions, 493 files classified, 18 isolated blind trials (6 per group).
- Total 39,740,545 tokens; cache hit 96.85%; uncached input plus output 1,555,713 (uncached input 1,240,415; output 315,298, of which reasoning 82,846).
- Token split: controller and coordination 14.85M; inventory and classification 13.37M; semantic rule review 6.64M; task and hidden-test design 1.11M; 18 blind trials 3.71M (730,453 uncached); 2 independent model evaluations 61,020.
- Per-run average: A full 266,900; B domain 192,547; C minimal 159,553 tokens. C used 40.2% fewer tokens than A at the same 10/10 score. Tool calls fell from 19 to 12.5 per run.
- Coordination, classification and preparation were 90.5% of total tokens, but the blind trials plus evaluations were 50.9% of uncached tokens.

## Practical guidance (author)
1. Cheap static pass first: delete duplicate rules (60 found) and move verifiable prose rules into lints or tests (16 moved).
2. Sort survivors into three buckets before deleting: code/tests; on-demand manuals (rare browser or deploy docs had 0 opens in routine bug fixes, so do not load them on turn one but keep them reachable); permanent guardrails (for example 'confirm the exact edit target each turn' scores +0 on clean benchmarks yet prevents multi-turn drift). Zero benchmark lift does not mean safe to delete.
3. Audit the grader before trusting a low score: the only 9/10 trial was a grader artifact, because the summary given to the blind judge was capped at 22 checks and dropped two passing assertions.
- Outcome: global AGENTS file 7,174 -> 3,730 bytes (-48%) with 144/144 hidden checks still green.

## Gaps
- One repo, one task family, n=6 per group, a single 10-point rubric; cost figures depend on the vendor's caching and metering; no public repo or CSV beyond screenshots."

=== INLINE SOURCE 2 ===
locator: inline:operator-paste-2026-12-07-ahatamiz1-notebank-notes (distilled from the X thread by @ahatamiz1, 2026-12-05 21:22 UTC, and his replies through 2026-12-06 03:06 UTC; companion to arxiv.org/abs/2610.15715 on the command line; to be recorded as url: inline:ahatamiz1-notebank-notes, source_type: blog, discovered_via: input, with a locator_note; author commentary under External Content Quarantine)
author/date: @ahatamiz1 (Ali Hatamizadeh, NVIDIA; co-creator of Gated DeltaNet), 2026-12-05
brief: Dec 7
"# NoteBank, read by a Gated DeltaNet co-author (commentary and reply details)

- Mechanism as he describes it: while reading, copy a couple of the most distinctive tokens from every ~512-token chunk into a side archive; give each chunk a small address built from the model's own query vectors (16 random 'confidantes' per layer-head channel, nothing learned); at question time every channel votes, and the top notes are fed back into the frozen model as plain tokens ('replay'). No retraining, no embedding or retriever model.
- Results he highlights: RULER retrieval at 1M on 1.3B recurrent models pretrained at 2K-4K: near zero without NoteBank; with it GDN about 70.3%, GDN-2 about 68%, Mamba-2 about 38%. Even at 4K, GDN-2 goes from 48% to 65%.
- Failure modes: single-needle comes back at 93-98% on every backbone; multi-fact tasks lag (25-35 points on GDN-2, about 60 on GDN and Mamba-2), leaving many correctly archived notes unretrieved.
- Hybrid setup: Qwen3.5-9B (24 GDN blocks, 8 full-attention blocks); notes are written and addressed only from the GDN blocks' keys and queries (24 layers x 16 heads = 384 voting channels); replayed notes go through the whole network, attention keeps its normal KV cache; YaRN on in both arms. LongBench-v2 46.1 -> 49.3; MemoryAgentBench 55.7 -> 56.8. He suggests testing hybrids with sliding-window attention, where NoteBank should matter more.
- Reply details: with an oracle retriever GDN moves only 75 -> 75.07 but Mamba-2 goes 40 -> 61, so the voting matters by backbone; re-query after a first replay was not tested; remaining misses look like writer misses (paper Fig. 5a). Raw text sits in host memory (about 1 MiB at 1M tokens); only the compact addresses live on the GPU next to the state (24 MiB for GDN, 37 MiB for GDN-2); routing is one small batched matmul (26 ms at 1M on an H100); the real cost is the extra replay pass.
- Gap: code not yet released (repo says after peer review)."

Operator steering (context for Stage 1 ranking and Stage 3 grounding, not authorization to write handoffs):

KERNELS / LOW-LEVEL

1. llama.cpp PR #33707, CUDA/HIP fusion of SIGMOID -> SCALE -> DSV4_HC_POST for qwen4exp (github.com/ggml-org/llama.cpp/pull/33707, merged 2026-12-06 19:32 UTC). Restores a missed 3-op fusion in the Qwen4 hyper-connection post step; the HIP backend shares ggml-cuda, so it runs on gfx90a. Reported on MI308X (gfx942, ROCm 7.2.3), Qwen4-35B-A3B BF16: dispatches per decode token 1969.6 -> 1809.6 (-160, -8.1%), GPU kernel time 19.90 -> 18.93 ms/tok, tg128 59.24 -> 60.62 t/s (+2.3%), +3.5% (87.85 -> 90.94) on a faster quantized path, greedy byte-identical; Vulkan counterpart #33710 gave about +3% on an R9700. Built and measured on CDNA3; the code path itself is architecture-neutral.
   Extract: the performance principles themselves — data layout, tiling, wavefront mapping, LDS use, fusion, quant packing and dispatch rules.
   Check: whether each principle works on the MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) or the Zen 5 EPYC CPU (AVX-512, NPS4).
   (Specifically: whether the fused <false,true> dsv4_hc_post variant is already selected on the champion branch; dispatch count per Qwen4 decode token on MI210 before/after with rocprofv3; interaction with Wave 33E HC tail combine and HIP-graph capture.)
   Value: QWEN4-HC-CHAIN-FUSION-SIZING-1 and Wave 33E; INF-65 champion rebase hygiene; KLD gates (byte-identical claim to confirm).

2. llama.cpp PR #32867, HIP DPP path for warp_prefix_inclusive_sum (github.com/ggml-org/llama.cpp/pull/32867, merged 2026-12-06 17:30 UTC; KB intake-2962 recorded it open). DPP row_shr 1/2/4/8 plus row_bcast:15 and row_bcast:31 on GCN/CDNA (CDNA2 included, so it compiles for gfx90a); RDNA uses permlanex16 plus readlane. Reported on MI50 (gfx906) only: CUMSUM f32 6-19% faster across shapes (for example 5260 -> 4428 us at 2M rows, 11.40 -> 9.18 us at [128,128,4,4]).
   Extract: the performance principles themselves — data layout, tiling, wavefront mapping, LDS use, fusion, quant packing and dispatch rules.
   Check: whether each principle works on the MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) or the Zen 5 EPYC CPU (AVX-512, NPS4).
   (Specifically: DPP row broadcasts in place of __shfl_up for wave64 scans; which Qwen4/Qwen3.8 graph ops call warp_prefix_inclusive_sum on the MI210 path; a CUMSUM test-backend-ops perf A/B on gfx90a.)
   Value: AutoKernel / AKX wave-level primitive library; INF-88 (a gfx90a confirmation number is an easy upstream comment).

3. Qwen4-35B-A3B GSQ-RCO GGUFs (huggingface.co/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF), the alesha-pro turnkey pack (huggingface.co/alesha-pro/Qwen4-35B-A3B-GSQ-RCO-Uncensored-GGUF) and Strata (github.com/alesha-pro/Strata; KB intake-3297, intake-3436). Watched account @superalesha, post 2026-12-06 12:11 UTC. GSQ (arXiv 2604.18556, in KB) learns per-coordinate grid assignments and group scales; RCO (arXiv 2605.00649, in KB) assigns a quant type per tensor under a size budget; output is standard llama.cpp IQ2_S / Q2_K_XL / IQ3_XXS / IQ3_S; token embedding BF16 and n-gram table kept in system memory. ISTA-reported vs BF16 base (task avg 75.91): IQ3_XXS 3.25 bpw, 14.03 GB on GPU, AIME25 95.00, GPQA-D 87.54, LCB v6 71.24, TB 2.1 62.9, DeepSWE 63.7, avg 76.08 (100.2%); IQ3_S 3.50 bpw 98.4%; Q2_K_XL 3.00 bpw 96.0%; IQ2_S 2.75 bpw, 11.88 GB, 95.3%. alesha claims on 1x RTX 3090 (Strata sm_86 fork, new IQ2/IQ3 CUDA kernels, DFlash2 port, SuffixDrafter v5): IQ3_XXS PPL 8.369 vs UD-Q4_K_XL 8.538 on his 5-segment eval; single-stream 265 prose, 298 code, 1004 agentic edits tok/s; 550 tok/s at 24 slots; 1026 on 2x 3090. The pack enables a refusal-ablation control vector by default (harmful-train refusals 62/64 -> 0/64). GGUFs run on gfx90a and AVX-512 via stock llama.cpp types; Strata kernels are CUDA-only.
   Extract: the performance principles themselves — data layout, tiling, wavefront mapping, LDS use, fusion, quant packing and dispatch rules.
   Check: whether each principle works on the MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) or the Zen 5 EPYC CPU (AVX-512, NPS4).
   (Specifically: RCO per-tensor type allocation under a byte budget as a recipe for your own Qwen4/Qwen3.8 GGUFs; IQ3_XXS MMQ/MMVQ throughput on gfx90a vs Q4_K_M at np=1/4/8; Strata's interleaved MMVQ tables for 80+ SM parts only as a reference.)
   Value: INF-80 low-bit formats lane; KLD gates (ISTA IQ3_XXS vs your Q4_K_M Qwen4 at 20k); memory headroom for np=8 on the MI210. Compare only the ISTA files; treat the uncensored pack as out of scope for quality A/Bs.

4. TensorLean (arxiv.org/abs/2612.05654; KB intake-3453, repo intake-3518), operator-requested via @xiaoanlab post 2026-12-06. Verifies compiled PTX against tensor-level specs with symbolic happens-before graphs, push/pull memory model and SMT, mechanized in Lean 4. Reported: 143 kernels / 2,078 instances from FlashAttention-2/3/4, DeepGEMM and Liger; 1,180 instances proven; 66 previously unknown bugs reported (the KB repo entry lists a 72-bug table; reconcile). Needs hand-written specs; NVIDIA PTX only.
   Extract: the performance principles themselves — data layout, tiling, wavefront mapping, LDS use, fusion, quant packing and dispatch rules.
   Check: whether each principle works on the MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) or the Zen 5 EPYC CPU (AVX-512, NPS4).
   (Specifically: tensor-level spec plus happens-before race and termination checks over LDS and barriers, applied to AutoKernel HIP candidates before the numeric keep gate.)
   Value: AKX keep gate (AKX-MUTATION-KILL-TABLE-1 complements); no re-ingest needed beyond reconciling the bug count.

5. SKS, Speculative Kernel Search (arxiv.org/abs/2612.07459). From one LLM response builds a Main implementation and at most one independently testable Backup; budget-aware scoring adds the Backup's continuation value. Reported on 59 KernelBench tasks with at most 20 slots: 2.196x geomean over PyTorch eager, at least 1.05x on 37 tasks, beats six baselines; 11 of 133 backups improved the incumbent; four tasks reached target via a backup. Hardware-agnostic search policy (KernelBench on NVIDIA).
   Value: AutoKernel / INF-06 search loop (slot budgeting and backup preservation), AK-CHAIN-ABT-FUTILITY.

6. WeaveProfiler (arxiv.org/abs/2612.06990). Agent-native intra-kernel profiling: LLM stage identification decoupled from deterministic probe injection with closed-loop validation; pairs each async op with its wait across warps for in-flight depth and stall time; one register per warp, no shared-memory buffers. NVIDIA warp-specialized kernels.
   Extract: the performance principles themselves — data layout, tiling, wavefront mapping, LDS use, fusion, quant packing and dispatch rules.
   Check: whether each principle works on the MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) or the Zen 5 EPYC CPU (AVX-512, NPS4).
   (Specifically: s_memtime / s_memrealtime per-wave stage stamps held in one SGPR/VGPR, no LDS, for MMQ/FA kernels on gfx90a where rocprofv3 gives no intra-kernel timeline.)
   Value: AutoKernel diagnosis step and the kernel-performance runbook Stage 3.

7. Repo2Reproduce (arxiv.org/abs/2612.07445), AMD's agentic system for reproducing ML research on ROCm: skills for configuration recovery, execution repair and result verification plus tools for repo analysis and controlled experiments; reports that unconstrained agents skipped stages, chose repo defaults over reported settings, and produced functionally correct but slow kernel ports. GPU models not stated in the abstract; confirm whether any gfx90a runs.
   Value: AutoKernel and research-intake process design (stage gating, settings provenance); INF-88 AMD collaboration context.

INFERENCE SYSTEMS / HARNESS / POST-TRAINING

8. SmallTide phase-aware sampling (github.com/raspy135/SmallTide, doc docs/qwen4-benchmarks.md), operator-requested via @raspy135 post 2026-12-06 05:28 UTC and self-replies. temperature 0.9 inside think, 0.6 for the answer (v0.3.3 default 0.93); Qwen4-35B-A3B NVFP4 experts + FP8 dense + FP8 lm_head, DFlash 2, single runs, pass@1. Reported: GPQA Diamond 87.88% (174/198, 64K cap; Alibaba official BF16 86.90% on a different harness); AIME 2024 93.33% (28/30) vs 90.00% FP8+BF16 reference; LiveCodeBench v6 66.67% (40/60) vs 48.33% stock, -9.2% tokens vs Looped T=3; LCB Hard 33.33%; 0/321 loops. T_think sweep on GPQA 16K (N=198 per point): peak 0.90-0.93; loops below 0.6; at 1.0 stalls +42% and -3.03 pp; pooled stalls -16.7% (McNemar p=0.032). Thread advice: try 0.94-0.97 if loops persist; do not pin temperature client-side or it overrides the phase switch. Engine kernels are CUDA and RDNA4 (gfx1201/gfx1200) only, not gfx90a; the sampler idea is engine-independent. Comparison baseline is the Looped-Qwen4 claim that failed a 475-problem re-run in the Dec 6 brief.
   Value: HARNESS-QWEN4-SAMPLER-AB-1 (pre-authored runner): add a phase-aware arm (0.9 or 0.93 / 0.6) in llama-server's sampler chain keyed on reasoning state, or as a two-phase orchestrator call; log loops, stalls and tokens.

9. Apprentice 19B A3B and Chantless (huggingface.co/TokenBender/Apprentice-19B-A3B-GGUF; deusexperiments.com/research/how-do-models-lose-weight-without-crying/; github.com/DeusExperiments/chantless), operator-requested via @tokenbender post 2026-12-06 00:18 UTC. Subnetwork found from pi-harness agentic sessions (sessions over 32k tokens); experts 256 -> 128 per layer, mixed 8-bit to 0-bit allocation ('Robinhood'). 11.20 GB GPU core (2.50 bpw) + 11.52 GB IQ4_NL PLE table, 22.72 GB total; 196K f16 KV on 24 GB; 70 tok/s L4, 225 tok/s RTX 5090 with DFlash2. Card scores are pass@3 (TB 2.1 73.33, DeepSWE 62.2, NL2Repo 48.2, TB 4.1 20.4) against parent pass@1 card numbers; the author acknowledged and promised averaged reruns. Blog: imported Qwen3.8-27B allocation TB 2.1 77.8% pass@1 (277/356) vs 74.7% full, 19.60 GB (35.87% of F16); zero-byte late-layer neuron switches from up to 25 mistakes. Requires the Chantless llama.cpp Qwen4 patch (59b71652); porting needed for the EPYC fork; CUDA/Metal/CPU build paths.
   Value: model-portfolio and KLD gates for Qwen4/Qwen3.8 variants; expert pruning as a memory lever for np=8 on the MI210; capability-specific extraction for orchestrator routing roles; verify pass@1 before any adoption.

10. NoteBank (arxiv.org/abs/2610.15715; nanboli.github.io/notebank-page/; github.com/NanboLi/NoteBank, code pending), operator-requested via @ahatamiz1 thread (INLINE SOURCE 2). Training-free sparse episodic memory for linear-attention models: archive selected text per chunk, address with native query features, replay retrieved notes through the frozen backbone. Reported: GDN RULER retrieval at 1M 1.7% -> 70.3%; <=0.025% extra analytical FLOPs; storage about 1/2,600 of a matched MHA KV cache (74.5 MiB vs 192 GiB at 1M); measured +12.4% latency at 1M on H100 (125.11 -> 140.64 s), peak memory 2.93 -> 3.27 GiB; Qwen3.5-9B LongBench v2 46.1 -> 49.3, MemoryAgentBench 55.7 -> 56.8; LongBench v1 1.3B GDN 15.49 -> 16.07 (training-free) / 23.03 (LoRA reader).
   Value: long-context / KV compaction lane for GDN hybrids (Qwen4, Qwen3.8): a CPU-side note archive addressed by GDN-layer queries with token replay could pair with kv-cache-program prefix reuse; prototype only after code release.

11. Context-ablation of agent instruction files (INLINE SOURCE 1), operator-requested via @yeemio post. Minimal rules -40.2% tokens per run at equal 10/10, tool calls 19 -> 12.5, AGENTS file -48% with 144/144 hidden checks green; grader summary truncation produced the only failing score.
    Value: epyc-root AGENTS.md and .claude skills audit (the Dec 1 agent-files ratification); LLM-as-judge rigor in eval harnesses (check judge input caps); ms.search/ms.expand context budgets.

12. StateTier (arxiv.org/abs/2612.07603). Hybrid-model serving: each request owns one exact fp32 running recurrent state; resting copies (snapshots, cached prefixes) are int8 checkpoints quantized along the value axis with a proven contraction bound; one elastic pool shared with the KV cache. Reported: fp32 accuracy preserved, up to 2.2x throughput over the best exact SGLang configuration; compressing the running state instead costs up to 11 reasoning points. GPU serving; principle is hardware-neutral.
    Value: GDN state prefix caching and slot memory for Qwen4/Qwen3.8 at np=4/8 on MI210 and EPYC; complements the closed KV-OCTAVE-OFFLINE-QUALITY-1 (failed served-KLD) with a state-side lever; KLD gates on int8 resting state.

13. CoRe-Draft (arxiv.org/abs/2612.06332). Batch-level draft-length routing for speculative decoding: per verification iteration estimates batch-action latency from workload features and per-request expected progress from draft probabilities, then solves a fractional optimization over all active requests. Reported: 12.2%-44.6% throughput over a fixed 16-token draft at batch 32 across target models.
    Value: INF-50 MTP/DFlash2 at np=4/8 (SPEC-NP-ONOFF-CURVE-1 serving rules, MTP p_min/depth sweeps in Chains #110-#123).

14. Distillation Without Completion (arxiv.org/abs/2612.07748; code github.com/dwe-lab/DWC). On-policy distillation with restricted forward KL over student-sampled candidates (no dense output projections) and early fixed-length window updates with stochastic boundary stopping. Reported on one H100: supervised-token throughput +29.1% (3,634 vs 2,814 obs/GPU-s), math distillation 1.61x faster (3.32 vs 5.36 h), six-benchmark macro average 53.41% -> 55.02%.
    Value: post-training lane for local Qwen students (avoids full 248K-vocab projections); MI210 single-GPU feasibility.

15. Abliteration and quantization (arxiv.org/abs/2612.06673). Qwen3.8-27B, Gemma-4-31B and Gemma-4-26B-A4B edited with MPOA or ARA and quantized Q8_0 to Q2_K with imatrix k-quants; WildGuard on 972 harmful prompts. Reported: no quant level restored refusal (largest rise 1.0 point); MPOA edit survived all-2-bit (7.9% vs 13.0% refusals); Qwen3.8-27B Q2_K raised harmful-answer share by 5.7-15.7 points vs original; behaviour beyond refusal diverged at Q2_K in most cells.
    Value: eval rigor next to KLD gates (refusal rate understates quant drift); policy evidence for excluding uncensored packs (item 3) from quality A/Bs.

Automatically accept every recommended deep dive and literature expansion for up to four Stage 2 sweeps.

Leverage fanout policy as aggressively as you can
```
