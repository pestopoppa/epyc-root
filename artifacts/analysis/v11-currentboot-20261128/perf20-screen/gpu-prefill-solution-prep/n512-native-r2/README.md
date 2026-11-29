# Exact C22 N512 FFN-down local candidate

Normal keeper run06:26:58–06:27:11UTC completed rc0 after QKV readiness. API606625619/raw606625618 achieved median paired1.8054496× (minimum1.7719718×) versus exact incumbent, above maximum symmetric A/A1.0095514×. Six confirmation pairs have median incumbent1.6883ms and candidate0.9372575ms (lower better). All C9 full-pair and independent FTZ/zero/parity checks pass. IEEE subnormal diagnostics remain failed as documented; no IEEE qualification is claimed. Candidate discovery covered128of243compatible IDs and retained top-three confirmations; sampled subset establishes no global futility. No further enumeration is needed to answer this local question.

QKV MT64x32x64 and down MT64x64x64 incumbent dispatches, exact C22/ROCm6.2 library identity, live mapped DSOs, CPU184–191 helpers, positive bound KFD residency and all three captured-client drain proofs were verified. Captured launcher2305962 and clients2306367/2306405/2306518, plus watcher2304196, were absent and KFDempty on06:27:49 verification. Keeper COMPLETE/endedrc0 retained. Original IEEE baseline failure and FTZr1 custody failure remain separate immutable attempts.

The earlier P1024 projection used 208.301 ms as exact N512 exposure. A source/trace audit on 2026-11-29 corrected that interpretation: this total combines 64 N512 dispatches (104.353380 ms exclusive) and 64 N508 dispatches (103.947331 ms). Checkpoint handling submits widths 512, 508 and 4. Both large widths share the same tile/grid geometry, which the original shape inference incorrectly treated as exact N512. The exclusive-time sweep itself did not double-count overlap.

With 1302.547 ms plain prefill, perfect transfer of the separate 1.8054496× local ratio to exact N512 would save 46.554283 ms and yield 1.03706573×, leaving 170.536884 ms for 1.20×. Even deleting every exact-N512 interval yields only 1.08709225×. This is a trace-conditioned projection, not served gain. The separate staging proxy remains unmeasured. The original local operator result and raw receipts are unchanged.

[Independent exposure reconciliation](../n512-exposure-correction/README.md).

Next: kernel owner preserves the candidate and tests same-image default-OFF/ON exact shape plus N2048 override regression and matched unprofiled27Bpp1024 after the CPU96 attribution booking. No additional solution search.
