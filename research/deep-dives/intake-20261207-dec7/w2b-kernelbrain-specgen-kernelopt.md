# W2B: Agentic kernel-search cluster — Stage 1 + 2b

Lane HEAD `5f735f71884b8264fe1e19ae07d430ff69336808`; 2026-12-07. Source texts: versioned retained HTML extractions; all three read in FULL (figures only through captions and prose); machine-verified anchors and raw artifact provenance are in `wave2/w2b.json`. Author-reported results are not EPYC measurements. SKS intake-3631 itself remains stage1-unverified; its comparison below is provisional. No handoffs changed.

## intake-3661 — KernelBrain

**Method.** Policy gate (compile, signature, shape, dtype) and correctness check, then latency-ranked rungs with 4 → 16 → 60 timed iterations, wider shapes and Nsight profiling higher up. Score is 10^6/latency_us + 0.02·rung + 0.01·budget. A run starts with 20–30 candidates, typically 3 rungs. Promoted candidates are both re-measured and mutated. The sample MatVec run goes 21 → 7 → 3.

**Results and ablations (author reported).**
- A100, GPT-5.4, six Triton tasks, <=30 min search: abstract 0.88-6.72x vs PyTorch, up to 1.4x vs KernelAgent; optimization time saved 17-48% on five tasks and 5% on LinearReLUDiv; author reported.
- Per-rung (Table A.1): 19.0-35.5% of candidates reach R1, 9.7-19.0% reach R2; R0 failures 0-52.4%. Tail ratio p99/p50 1.009-1.254.

**Corrections and limits.**
- the 0.88x floor does not match the per-task text (LinearReLUDiv 0.76-0.94x; SDPAttn below torch at S=128).
- intro time-saving sentence is malformed ('48% geometric mean'); Section 4.5 supports a 17-48% range, not a geomean.
- figure caption and Appendix A.1 disagree on RMSNorm swept dimension and Softmax maximum size (394k vs 384k).
- replaces earlier draft wording that rungs need not re-measure the same candidate; promotion does both.
- Claim 0 SCOPED: Rung iterations 4->16->60. Promoted candidates are re-evaluated and also mutated; no ablation isolates the ladder's effect or its false-prune rate.
- Claim 2 CONFIRMED: One A100-80GB; GPT-5.4 as generator; six Triton workloads.

**Conclude:** A usable description of a 4/16/60-iteration promotion ladder, not evidence that the ladder causes the gains: no component ablation, no repeated searches, one A100.

## intake-3662 — SpecGen

**Method.** A regex parser (built on 38,745 traces) forks non-reasoning generations from the reasoning prefix on design decisions, code blocks, closed kernel bodies, implementation phrases, or idle GPUs. K = max(1, min(val, prof)). Validation is last-arrival-first with a single correctness check; profiling is FIFO; the GPU split follows prior queue lengths; prefix KV spills to spare GPU memory. Speedup is the mean of 40 runs after 10 warmups.

**Results and ablations (author reported).**
- 20 KernelBench tasks, 100 iterations each: E2E time 1.68-1.82x lower and profiling feedback 1.58-1.98x higher than three baselines; utilization 4.2-17.6% to 88.2-96.1%; author reported.
- Termination ablation (Table 9, T1-T10), kernel speedup GLM/DeepSeek: first-valid 5.53/2.95, historical-mean 5.78/3.18, historical-best 6.06/4.79, none 6.15/5.08.
- GLM breakdown vs CudaForge: speculation 1.46x, +reallocation 1.61x, +priority queues 1.69x, +remote prefix cache 1.77x.
- T11-T20 (DeepSeek, vs CudaForge): E2E 1.57x lower, speedup geomean 0.49x to 1.42x, tokens +14%.

**Corrections and limits.**
- token cost is inconsistent: Table 7 gives 0.98x CudaForge on GLM; Table 9 gives 130.2% for the same default criterion.
- GLM E2E gain over CudaForge is 1.50x (Section 8.2), 1.77x (Table 5), about 1.69x (Table 9 times).
- DeepSeek T1-T10 geomean is 3.49x (Section 8.6) vs 3.18x (Table 9).
- 'without compromising performance' holds against baselines only; disabling termination is better on kernel speedup (DeepSeek 5.08 vs 3.18).
- dive recomputation from Table 8 without T12 and T18: geomean 0.82x (CudaForge) vs 1.04x (SpecGen), against 0.49x vs 1.42x with them.
- Claim 2 CORRECTED: Locator moved from Section 5 to Section 1, where the quote occurs. Algorithm 1 initialises H={0} and compares against mean(H).
- Claim 3 SCOPED: 8 H200 serve GLM-5.1; DeepSeek-V4-Pro is used via API.

**Conclude:** Prefix forks shorten agent iterations on a multi-GPU pool; the mean-speedup cutoff trades away final kernel speed, and token and speedup figures disagree across tables.

## intake-3663 — KernelOPT

**Method.** Traced Inductor artifact → standalone synthesis, or Triton-body replacement as fallback; planner/executor/summarizer beam search (B=N=K=4, T=5) guided by Nsight. Gates: dry run; 3-seed numeric check (1e-3); model check (1e-4, then a float64-relative bound); end-to-end swap gate γ=1.03. The paper also reports that assembly looks up 60-character names for 30-character directories and can silently use initial source, and that re-stitching drops autotune.

**Results and ablations (author reported).**
- H200, Claude Sonnet 4.6, 250 KernelBench problems: fallback-inclusive geomean vs torch.compile 1.40/1.15/1.07x (L1/L2/L3), medians 1.01/1.00/1.00; 70 optimized, 95 matched, 85 fallback; author reported.
- With the 17 precision cases set to 1x: 1.14/1.07/1.04x.
- 37 of 126 full-artifact problems had an isolated speedup >1.03x but matched or regressed end to end (L2-034: 30.75x isolated, 0.994x E2E).
- Ablation (50 problems, optimized count): full 19, beam=1 5, skip-NCU 5, no-memory 4, T=1 4, per-swap gate off 3. Cost ~1,100 H200-hours, ~115M tokens.

**Corrections and limits.**
- ablation is not interpretable as component effects: one run each; the no-memory flag keeps every item; the skip-NCU branch leaves baseline latency unset (Appendix D).
- Appendix F table as extracted disagrees with its legend (e.g. 1.01x rows marked OPT, unexplained reason codes); use Table 1 aggregates.
- Gate 3 can fall back to shape/dtype/finite sanity checks; the 3% per-swap allowance is relative to the current assembled model.
- two code URLs are given (GitHub TorchedHat/KernelOPT and an anonymous mirror); neither was inspected.
- Claim 2 CONFIRMED: Also one reported outcome per problem; training-data overlap not assessed.
- Claim 3 CORRECTED: Anchor replaced by the complete Section 6.1 sentence. 16 explicit FP16/BF16/TF32 plus 1 unspecified. Not a matched-precision re-timing.

**Conclude:** Measure the assembled model and witness precision and source: median gain is about 1.00x and precision-affected cases carry 57.4% of the summed log-speedup.

## Comparison and dual-hardware transfer

SKS proposes valuing executable backup sub-edits under a future validation budget; KernelBrain controls *evaluation fidelity*, SpecGen overlaps *generation* with evaluation, and KernelOPT ties search to traced dispatch and assembled model results. These are complementary hypotheses, not equivalent policies. SKS claims are provisional from intake-3631. The lane handoffs document existing futility-only paired gates, calibrated sample plans, QD niches, correct-but-slower stepping stones, donor receipts and cross-workload gates; avoid duplicating them or letting an early rung replace final correctness and promotion. Continuous AutoKernel search is retired/parked; standalone gate work remains.

On **MI210 gfx90a**, port profiling to ROCm counters and verify actual HIP/ggml dispatch, wave64 geometry, precision, resource use and served shape distribution; CUDA Nsight numbers and H200 utilization do not transfer. SpecGen's multiple validation GPUs are unavailable as assumed capacity; GPU contention and loss of validation exclusivity may erase overlap. On **Zen 5 EPYC**, use AVX-512, cache/NUMA, thread placement and E22 bandwidth-era controls; pre-E22 timings cannot be compared. Assess actual CPU dispatch and bandwidth, and run memory preflight before any CPU benchmark. Neither device has a demonstrated gain from these papers.

A future bounded replay should freeze candidate/shape manifests and current incumbent, preserve per-candidate results including compile, invalid, failure and abstention denominators, split by held-out time/workload, predeclare effect/noise and stop/promotion rules, and report evaluation, token and wall costs. Missing historical data must remain missing; counterfactual unseen candidates cannot be inferred. Subsequent compute requires the applicable holds and an authorized bounded slot.

| Mechanism | MI210 gfx90a (one device) | Zen 5 EPYC CPU |
|---|---|---|
| Promotion ladder | Candidate for offline replay; iteration counts need recalibration against our own noise floors | Same; timing tails and NUMA placement may need more samples than A100 rungs |
| Prefix forks + elastic pool | Exclusive validation and profiling serialise on one GPU; the multi-GPU gain is not available as reported | CPU timing needs a quiet host, so parallel validation can contaminate results |
| Dispatch/assembly witness | Applies as a check on HIP/ggml dispatch and precision; Inductor/Triton path itself is not ours | Applies as a check on selected AVX-512 path; no CPU kernel was optimised in any paper |

## Derived-actionables ledger

- **W2B-1 proposed** (intake-3661, intake-3631) — Offline replay a 4/16/60 promotion ladder against existing futility gates (and provisional SKS scoring) on retained candidates with per-sample timings; report false prunes and cost.
- **W2B-2 monitor** (intake-3662) — Before any speculative-fork trial, check prefix streaming, cancellation and spare validation capacity; evaluate no-termination and historical-best, not only the mean cutoff. No autonomous search restart.
- **W2B-3 proposed** (intake-3663) — Audit retained actual dispatch and assembled-workload receipts for candidate attribution and matched-precision end-to-end effects on both devices.
- **W2B-4 monitor** (intake-3661, intake-3662, intake-3663) — Full reproductions only after a bounded replay shows material decision value and an authorized compute window exists.

These are Stage-3 review candidates, not filed tasks.

No independent adversarial literature search was performed; limits above come from the papers and this dive's cross-table checks. All 12 anchors re-verified with `anchor_helper.py`.

## Dive-surfaced sources

- [KernelOPT implementation](https://github.com/TorchedHat/KernelOPT) — inspect assembly and ablation flags; not read.
- [K-Search](https://arxiv.org/abs/2602.19128) — already in the intake index; no new entry needed.
- [KernelAgent](https://github.com/meta-pytorch/KernelAgent) — already referenced in the intake index (repo quarantine note there applies).

Artifact audit: clean
