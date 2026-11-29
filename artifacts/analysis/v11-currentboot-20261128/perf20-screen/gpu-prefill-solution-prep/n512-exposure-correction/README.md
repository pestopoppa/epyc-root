# Corrected N512 exposure

The original plain and traced P1024 logs and the r2 dispatch log show single-slot prompt submissions of 512, 508, and 4 tokens. Their checkpoints are 512, 1020, and 1024. The normalized original and r2 server argv agree after launch-local port and slot-save path values are removed. The r2 request body exactly matches the reconstructed original compact wire body. The server image changed. The r2 unscored dispatch has 64 matching exact-N512 begin/end pairs.

The audit matched all 7,625 compact P1024 events to original profiler CSV rows. The staging chain and MT64x64x64 80×8×1 geometry identify the down projection. Its Y geometry alone admits N449–512. A 1.231926 ms server/client clock bracket places all 64 chains in each large batch fully inside its independently logged host-submission window. The raw original kernel CSV carries no direct GEMM-width argument. The four-token FFN-down route remains outside this staging join.

| Original source exposure | Joined dispatches | Exclusive GPU time |
|---|---:|---:|
| N512 | 64 | 104.353380 ms |
| N508 | 64 | 103.947331 ms |
| Both large batches | 128 | 208.300711 ms |

The prior 208.301 ms assignment combined the two large-width batches. The original combined figure has no overlap double count in its exclusive-time sweep. A 127 ns overlap affects the N508 union only.

With a 1302.547 ms unprofiled prompt phase, perfect transfer of the separate 1.80545× N512 operator ratio would save 46.554283 ms and yield 1.03706573×, leaving 170.536884 ms to reach 1.20×. Complete deletion of all N512-exclusive time would yield 1.08709225× and still leave 112.737787 ms. These are conditional arithmetic and an optimistic ceiling. Served transfer remains unmeasured.

Next: kernel owner requires source-grounded all-width dispatch checks before the same-image timing successor.
