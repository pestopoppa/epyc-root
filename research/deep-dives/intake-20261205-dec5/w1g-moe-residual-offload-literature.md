# W1-G deep dive: mixed-precision / residual expert offload (intake-3543, intake-3544, intake-3545)

lane_head `d6f22d341b7830db458b517f1aaf3f8b1913129d` (d6f22d3). Context entry: intake-3515 (MoE Expert Correction, Stage-1 unverified). All three sources read FULL from disk. JSON: `/mnt/raid0/llm/tmp/dive-dec05-2026/wave1_shards/wave1g.json`. Scratch arithmetic: `/mnt/raid0/llm/tmp/dive-w1g/table8_ratios.py`.

## Bottom line

1. **Best-evidenced mechanism: RapidMoE (intake-3543)**, but only as an algorithm pattern. It is the only one of the three tested at 235B-671B, with benchmark accuracy at parity with Q4_K_M (not BF16), and it keeps the CPU on the critical path only for a small top-r set, overlapped with the GPU. Its headline needs the whole low-bit base resident in VRAM, so it does not fit DS41 on a 64 GB MI210.
2. **The operator's ">64 GB" premise holds for DeepSeek-V4.1-Flash and fails for Qwen4-35B-A3B.** DS41 is 483 GiB (deepseek-v41-flash-evaluation.md:L653-654 @ d6f22d3). Qwen4-35B-A3B Q8_0 is 49.0 GB and peaks at 37.09 GiB VRAM with the 20.48B-param PLE (an IQ4_NL gather table, 11.52 GB) left on the host (model-evaluation-queue.md:L233-236 @ d6f22d3). Its 0.467x np=1 d1k slowdown comes from host-mmapped PLE sync, so the fix is PLE placement, not expert offload.
3. **The lane already has stronger on-box evidence than any of the three papers.** Pure CPU DS41F 96T np=1 is 20.65 tok/s (deepseek-v41-flash-evaluation.md:L60). Static `--n-cpu-moe` beat a dynamic PCIe cache (12.78 vs 9.32 tok/s on DS41F 48T d1k; L57). Q38FN 125B hybrid on MI210 + 16T reached 76.68 tok/s (L59). HOBBIT was already closed on bottleneck grounds, with the gate-magnitude-keyed precision lever named and not opened (research/intake_index.yaml:L95578, L95601 @ d6f22d3).
4. **Smallest probe (D5-W1G-01): offline top-r correction KLD on CPU only, no MI210 grant.** Details at the end.

## Entry findings

### intake-3543 RapidMoE (arXiv 2610.01265, EuroSys '27 per the page header)
- **Resident GPU:** quantized base W^Q, IQ1_M_R4 (1.75 bit), plus MARLIN/flashinfer non-MoE at Q8. **Resident host:** residual W^R at Q2_K_R4 (2.5 bit) for gate/up, plus a Q4 down_proj. Base + residual is 4.25 bit, claimed comparable to Q4_K. Host DRAM peak is 240 GB vs 385 GB for KTransformers; HBM peak is 149 GB for DeepSeek-V3 (Table 10).
- **CPU role:** because X W^H = X W^Q + X W^R, the GPU computes the gate/up base for critical experts and ships activations to the CPU. The CPU adds the residual, applies SiLU, and runs the high-precision down_proj. Meanwhile the GPU runs the k-r non-critical experts at W^Q. It is overlapped, but sync costs about 20% of decode latency (10-100 us barriers; Sec 4.2). GPU utilization rises from 33% to 77% at r=2.
- **Not a swap, no timeout.** The result is additive in the gate/up pre-activation. `timeout|deadline` has 0 hits in all three papers. The only fallback is the W^Q cache-miss path to CPU compute (Sec 5).
- **Quality restoration:** top-r chosen by UMIA, a threshold on router score times a layer factor (KL-calibrated against BF16) times a prefill/decode factor. Calibration is 16 WikiText-2 prompts, about 5 h on a 671B model.
- **Measured quality:** vs Q4_K_M, DeepSeek-R1 MMLU-Pro 83.8 vs 83.9, MATH-500 96.2 vs 95.6, AIME-24 73.3 vs 73.3 (Table 5). One run each. No BF16 PPL or KL of the final system. Ablation Table 11: single-modulator variants drop AIME to 60.0-66.7.
- **Throughput:** 2xA800-80G, Xeon Gold 6326 (64c), DDR4-3200 220 GB/s, PCIe4. R1 decode bs1 21.8 tok/s vs KTransformers 8.0 vs llama.cpp 5.4 (Table 8). Prefill 150.2 vs 62.8. The "3.5x" is an average that includes batch-4 aggregate throughput. Table 8 gives 2.73x (R1, V3) and 1.82x (Qwen3) at bs1; V3's stated 2.8x is not reproducible from Table 8 (3.46x). The paper says best performance needs all of W^Q resident (Sec 6.4.3).
- **Limits:** Intel + NVIDIA only; AVX2 CPU kernels on KTransformers; accuracy reference is Q4_K_M; concurrency below 10.

### intake-3544 Low-rank compensation (arXiv 2512.17073)
- **Resident:** low-bit experts (INT2/INT3, HQQ) plus INT3 SVD compensators sit in host memory and are fetched to the GPU on demand (Sec 4.3, case 1). There is no CPU compute. The GPU rebuilds W = Q^-1(Q(W)) + UV for the top-n experts only.
- **Quality:** Mixtral-8x7B INT2 average +8.24 points over HQQ (GPTQ INT2: 70.03% to 34.41%). DeepSeek-MoE-16B (64 experts, top-6) gains only +2.30 INT2 average. With top-3 restored, MMLU is 28.75% (near chance) and WikiText PPL 10.99, so the "restore a few experts" recipe does not survive fine-grained routing here. Gains are vs HQQ at equal bits, not vs FP16.
- **Cost:** rank-16 is 0.32 MB (0.75% of an INT2 expert); rank-128 is 2.53 MB (6.03%). Kurtosis-guided allocation: PPL 7.05 vs 7.55 uniform at rank 16.
- **Throughput:** Mixtral-8x7B 2.37 to 12.27 (3-bit) / 18.11 (2-bit) tok/s, vs a PCIe-fetch baseline on an H100. The NDP numbers are simulated (Ramulator). No consumer GPU, no AMD, no CPU compute. Weakest evidence of the three for this box.

### intake-3545 MoBiLE (arXiv 2510.12357)
- **Not a precision scheme.** A little pass activates half the experts; if max output probability is below gamma (0.7), the token is regenerated with all experts, prefetched using the little pass's router output. All experts live in host DRAM and are fetched over PCIe. There is no CPU expert compute.
- **Quality:** the abstract's "negligible degradation" is overturned. GSM8K goes 0.641 to 0.608 (Qwen1.5-MoE) and 0.515 to 0.448 (OLMoE) vs default expert count (Table II).
- **Throughput:** 1.72x / 1.60x vs full-expert offload on an RTX 4080 16 GB / i5-12400 / PCIe4. Only 2 models were evaluated (the abstract says four architectures), both at most 14.3B total.
- On this box the idea is already covered by built-in MTP (accept 94.98% at d1; model-evaluation-queue.md:L233-236). Nothing to port.

## Which mechanism for a >64 GB MoE here?

| Model | Fits MI210 64 GB? | Verdict |
|---|---|---|
| DS41-Flash (483 GiB, about 1T params) | No. Base would be about 214 GB at 1.75 bpw, about 252 GB at 2.06 bpw (derived, `table8_ratios.py`) | No resident-base scheme applies. Lane evidence: pure CPU 20.65 tok/s beats hybrid arms already run. Keep DS41-W-57 at attention/shared/MTP offload. |
| Qwen4-35B-A3B Q8_0 | Yes (37.09 GiB peak with PLE on host; about 49 GiB with PLE on HBM) | Place PLE on HBM (open ablation). Routed-expert correction is irrelevant: the PLE is a lookup table. |
| Mid-size MoE whose 2-bit base fits in about 50 GB | Yes | RapidMoE-style residual refine is the candidate. Gate it on D5-W1G-01 and a gfx90a sync microbench. |

## Performance principle x hardware

| Principle | MI210 gfx90a | EPYC Zen 5 |
|---|---|---|
| Residual linearity X W^H = X W^Q + X W^R (gate/up only; down kept as a separate high-precision copy because SiLU is nonlinear) | Yes: GPU base GEMV at 2-bit (mainline HIP IQ2_XXS/Q2_K; IQ1_M_R4 is an ik_llama format and IQ1 is stubbed in the lane) | Yes: Q2_K residual GEMV on CPU; their kernels are AVX2, AVX-512 VNNI should be faster; not measured |
| Router top-r critical set (token-averaged for prefill/batch) | Portable (router scores) | Portable |
| Per-layer CPU<->GPU activation round trip, about 20% of decode on CUDA graphs | Risk: HIP has no PDL, same-stream kernels serialize, no measured gfx90a round trip yet (D5-W1G-02) | Needs pinned-flag polling; not measured here |
| Low-rank compensator UV x (3544) | Two skinny GEMMs, HBM-resident, no PCIe | AVX-512 BF16 GEMV |
| Confidence-gated little/big fallback (3545) | Covered by MTP | n/a |
| PCIe fetch of experts (3544, 3545) | About 24 GB/s vs 531 GB/s DDR5: lane measured static ncmoe beats it | n/a |

## Operator claim checks

| Claim | Status | Evidence |
|---|---|---|
| Expert Correction as described (2-bit GPU, CPU top-experts swap, timeout) maps to these papers | PARTIAL | RapidMoE: 1.75-bit base, additive residual, no timeout (0 grep hits); swap + 25 ms deadline is intake-3515's own design |
| DS41 > 64 GB | CONFIRMED | deepseek-v41-flash-evaluation.md:L653-654 @ d6f22d3 |
| Qwen4-35B-A3B Q8_0 > 64 GB with 20.5B PLE | OVERTURNED (PLE size confirmed) | model-evaluation-queue.md:L233-236 @ d6f22d3: 49.004 GB file, 37.09 GiB peak VRAM |
| PCIe Gen4 about 24 GB/s | CONFIRMED | deepseek-v41-flash-evaluation.md:L57 @ d6f22d3 (3545's 64 GB/s is a both-directions theoretical) |
| DDR5 about 120 GB/s per quarter | CONFIRMED | CLAUDE.md:L103 @ d6f22d3 |

## Per-claim verdicts

| Entry | Claim | Verdict |
|---|---|---|
| 3543 | 1.75-bit W^Q + 2.5-bit W^R = 4.25 bit about Q4_K | CONFIRMED (reference Q4_K) |
| 3543 | CPU overlapped, 33% to 77% GPU util | CONFIRMED |
| 3543 | Accuracy parity | PARTIAL (Q4_K_M reference, single runs) |
| 3543 | 21.8 vs 8.0 tok/s decode | CONFIRMED |
| 3543 | DRAM 240 vs 385 GB | CONFIRMED |
| 3543 | "3.5x" | PARTIAL (average incl. bs4; 2.73x bs1) |
| 3543 | Intel/NVIDIA only | CONFIRMED |
| 3543 | Cache-miss fallback is capacity, not timeout | CONFIRMED |
| 3543 | Needs full W^Q resident | CONFIRMED |
| 3544 | Fetch-based restoration, no CPU compute | CONFIRMED |
| 3544 | GPTQ INT2 collapse; +8.24 Mixtral | CONFIRMED |
| 3544 | DeepSeek-MoE-16B gain marginal | CONFIRMED |
| 3544 | 12.27 / 18.11 tok/s | CONFIRMED (baseline PCIe fetch) |
| 3544 | Evaluation hardware | PARTIAL (NDP simulated; GPU-only measured vs simulated not stated) |
| 3544 | Compensator cost and kurtosis win | CONFIRMED |
| 3545 | Little/big fallback | CONFIRMED |
| 3545 | 1.60x-1.72x on RTX 4080 | CONFIRMED (vs PCIe-fetch baseline) |
| 3545 | "Negligible degradation" | OVERTURNED (-3.3, -6.7 GSM8K points) |
| 3545 | "Four architectures" | CONFIRMED as stated; only 2 evaluated |
| 3545 | PCIe4 about 64 GB/s | PARTIAL |

## Prior in-house work (grep @ d6f22d3)
- HOBBIT intake-1200 not_applicable: bottleneck mismatch, loses to Fiddler 0.99x on RTX4090+CPU, IQ1 stubbed, +139 GiB second copy declined (research/intake_index.yaml:L95578, L95601).
- ktransformers intake-1809 (research/intake_index.yaml:L229962+): kt-kernel CPU backends compile without AMX, but the GPU half is CUDA-only; no gfx90a evidence (L229998-230003). RapidMoE builds on it, so its code route to MI210 is closed.
- `llama-moe-cache` ported; static `--n-cpu-moe` matches or beats dynamic PCIe caching on E22 DDR5 (deepseek-v41-flash-evaluation.md:L51, L57, L59).
- Dormant M3 monitor for nested cross-precision storage (quantization-and-low-bit.md:L394) and EXL3-8 hybrid streaming (L160) are the nearest open slots.

## Smallest probe (D5-W1G-01)
CPU only. Qwen3.6-35B-A3B (same family as the README's Qwen3.5-35B-A3B; expert count not verified here). Two expert copies in RAM (Q2-class base, Q4_K_M and Q8_0 high). A masked double `mul_mat_id` makes the router's top-r (r=0,1,2,3, plus a RapidMoE-style score-threshold arm) use the high copy. Metric: KLD on 10,240 tok wiki.test.raw vs the high reference, lower is better, with the deterministic A/A floor. Stop-on-answer: r=3 KLD <= 0.4x the r=0 KLD (README 0.020/0.064=0.31). Stop-on-futility at the 5,120-token look: <25% relative reduction. If it passes, D5-W1G-02 (gfx90a sync microbench, two samples under load) gates any HIP work.

## Derived actionables
| Ledger | Action | Disposition | Owner |
|---|---|---|---|
| D5-W1G-01 | Offline top-r KLD probe above | immediate | cpu-decode-roofline-program.md#track-moe-routing-tap-and-locality-measurement |
| D5-W1G-02 | gfx90a per-layer sync microbench, only after 01 passes | monitor | quantization-and-low-bit.md |
| D5-W1G-03 | Record DS41 does not fit any resident-base scheme; keep W-57 scope | knowledge_only | deepseek-v41-flash-evaluation.md |
| D5-W1G-04 | HBM-resident low-rank compensators as fallback arm | knowledge_only | quantization-and-low-bit.md |
| D5-W1G-05 | Finish all-HBM PLE ablation for Qwen4-35B-A3B | immediate | model-evaluation-queue.md#track-model-evaluation-queue |

## Dive-surfaced sources
| Source | Seen in | Recommend |
|---|---|---|
| arXiv:2504.02658 MiLo | 3544 refs + search result | ingest-and-dive |
| arXiv:2602.03495 DALI | search result (snippet only) | ingest-and-dive |
| arXiv:2610.01950 MoE-CORE | search result (title only) | ingest-and-dive |

Adversarial pass: 3 WebSearch queries, no independent replication or criticism of RapidMoE, MoBiLE or MiLo found; all figures are author-reported. RapidMoE code/artifact link not found in results.

Artifact audit: clean
