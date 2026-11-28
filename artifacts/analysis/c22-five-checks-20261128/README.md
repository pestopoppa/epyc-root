# C22 five-check discovery closeout — 2026-11-28

The operator authorized parallel exhaustion of P1, P2, P15, P3 and P5. All five bounded screens have results. Retain C22; no new qualified speedup, production change, serving default, or C23 nomination follows from this packet. Native work is non-promotable discovery under Annex K. It does not replace signed quality/serving gates.

| Check | Work and result | Disposition |
|---|---|---|
| P1 state reads | 557 target forwards across 27B/A3B and EPYC/MI210. Snapshot paths have zero literal upstream-view eligibility. GPU input gathers remain: held-out R+S medians 0.731 ms/27B DF2 and 0.395 ms/A3B MTP forward. Plain EPYC convolution gather plus next barrier is at most 0.121%/27B and 0.387%/A3B forward time. | Stop this direct-view screen. Existing forwarding removes all 6,240 tested convolution gathers with 12/12 output hashes equal. The broader reset/replay/rollback ownership census stays open. |
| P2 GDN vector loads | Exact C22 gfx90a symbols, semantic shapes and code objects joined in five request windows. Executed fused/chunk paths already vectorize relevant state loads. The targeted recurrent scalar fallback never dispatched. Literal wave64 remapping changes FP32 accumulation order; finite witness returns 1 versus 0. | No port for captured DF2/MTP workloads. A true standalone K=1 context is missing, not a measured zero. |
| P15 idle recovery | Five historical unified-RAM restore failures. One attributed request recomputed 28,363 prompt tokens in 51.662 s. Three isolated C22 patches retain cache blobs until successful restore, save before purge, and bound retries. Two matched 24-arm functional runs cover both idle policies plus pressure/cache-off/split controls. | Exposure and functional recovery confirmed. 24/24 paired returning token streams match; peer streams do not establish equivalence and candidate peer gaps reach 76.5 ms. No target-model throughput/default claim. |
| P3 IQ2/IQ3 signs | Five actual codebooks, 84,279,296 caller inputs, 1,548,384 boundary stress cases, no in-domain mismatch. Retain zero/-128 counterexamples. 225,778 current C22 GPU dispatches contain zero eligible IQ2/IQ3 operations. Q38FN has 94 IQ3_S expert tensors but executes them on CPU using a different AVX-512 signed-activation path. | Arithmetic passes; no current v11 HIP port. Static helper instruction reductions are not whole-kernel savings. Historical Bolt is a positive control only. |
| P5 short reductions | 27B has zero eligible standalone reductions. A3B width-eight SUM_ROWS totals 3.765/3.946 ms, or 0.263–0.365% full profiled request time; decode-only ideal elimination ceiling 0.857–0.864%. Standalone SOFT_MAX is width 256. | Stop full-request screen without a new kernel. Recoverable time is unknown; these ceilings do not establish an unprofiled gain or an A3B noise floor. |

## Evidence

- [P1 frame/copy census](../p1-state-copy-c22-20261128/README.md)
- [P2/P5 exact dispatch and ISA](../p2-p5-c22-dispatch-20261128/README.md)
- [P15 exposure, controls and prototype](../p15-idle-recovery-c22-20261128/REPORT.md)
- [P3 exhaustive arithmetic and typed trace census](../p3-iq23-sign-c22-20261128/README.md)
- [P15 experimental source](https://github.com/pestopoppa/llama.cpp/tree/codex/c22-p15-idle-recovery-20261128), tip `ad4f4cae1`; three separate feature commits, original C22 stores unchanged.

## Validity and custody

Initial P1 CPU timings inherited host-wide affinity despite the reservation. They are excluded and filed INCONCLUSIVE / INVALID_AFFINITY. Replacement runs explicitly pin before initialization and verify every thread. P2's first two smokes failed on rocprof preload ordering and a separately exported fused-cache entry point. Both were fixed before the successful capture. Failed receipts and raw traces remain.

P1's four native rows were filed with `--no-reclaim`: `p1-c22-state-copy-cpu-20261128` and `p1-c22-state-copy-cpu-barrier-20261128` invalid/inconclusive; `p1-c22-state-copy-cpu-pinned-20261128` and `p1-c22-state-copy-cpu-27b-20261128` census-only pass. `codex-c22-p2-p5-dispatch-gpu-20261128` is filed CENSUS_CAPTURED, rc0. A pass here means capture validity, never KEEP. [Filed native verdict copies](native-filings/) preserve the validity dispositions. All owned inference processes exited and model/build claims were released after capture; final documentation uses a separate light claim.

The upstream intake briefs landed on main while these jobs ran. Integration preserves main's canonical first-line identities and their non-inference retained-data selectors. Original execution briefs and prospective registration are retained alongside this file as historical source custody; they are not retroactive authority for different work. The scoped P1 discovery child closes, while the older broad parent remains open. Native observations and static/software controls stay separate. Prospective source declarations are filed; no ingestion/planning-context-canary or wired-loop claim is made.

P15 lacks the original target request body and peer timing custody for exact 27B replay, draft-restore-failure coverage and model-matched transfer costs. Historical counts have no returning-request denominator. P1 lacks HIP physical copy indices and multi-active-sequence timings. P2 lacks true standalone K=1. P5's full API timings include profiling overhead. No absent field is treated as zero.

The filing validator also needed a narrow software fix: the handoff linter recognizes only unique matching completed identities, while the coordination compiler and authoring stay open-only. Matching-completion, real-mismatch and deleted-box regressions cover this distinction.

## Earlier priority work remains distinct

N10-only source and isolated CPU/HIP builds are prepared. Fresh incumbent repeats show that the old absolute KL limit does not separate incumbent variability; exact FP32 capture/scoring and frozen source-cluster calibration/qualification sets are prepared. No C22+N10 candidate fidelity or prefill verdict exists. [N10 checkpoint](../mmid-n10-c22-20261128/README.md)

A3B preservation quality has validated graders, positive/negative repairs and stock-client fixtures, but no scored GPU natural-completion trial. Earlier roughly 64.5-second W66 savings do not transfer to these new cases. [Quality preparation](../ap-w66-preserve-quality-20261128/README.md)

The Q38FN long-context CPU gate has only a pre-reset OFF visit, no matched blocks or verdict. The signed serving matrix harness has 19 passing software tests and up to 362 native cells prepared; the native matrix is unrun. [Campaign checkpoint](../v11-campaign-checks-20261128/README.md)

Formal qualification requires the host-reset preflight under the measurement policy. No reboot has been authorized or performed. Bounded discovery is not a substitute for that requirement. All production kernels, stores and serving assignments remain unchanged by this session.

Next: the kernel owner retains C22 and runs N10 fidelity after the required authorized host preflight; the serving owner runs natural-completion preservation quality. The cache owner retains the P15 prototype for a source-bound target-model replay with peer-cost controls.
