# Exact C22 RF7 PREC2 correctness result

**FAIL_CLOSED.** The normal keeper run evaluated all 102 frozen occurrences in each arm on MI210. Same-image OFF and RF1 each passed 102/102. RF7 PREC2 passed 94/102 and had eight finite NMSE failures above the unchanged 0.0005 limit. All 15 registered C22 cases and eight historical failing headers were present in each arm. No cases were missing, unexpectedly duplicated, skipped or unparsed. The one expected duplicate was counted in each arm.

The arms used fresh processes, suite seed 42 and the same selector. The separate 32K Q8_0 width-eight PREC2 readiness case passed 1/1. Native ran on the directed current boot from 14:40:07 to 14:43:30 UTC on 2026-11-29. The keeper recorded rc 0 for complete execution and retirement. The RF7 numerical process exited rc 1. The grant was removed, captured processes were absent and KFD was empty at handback. No performance visit was run.

## Eight failures

All cases use F32 Q, Q8_0 K/V, an F16 causal mask, head size 256 and one sequence.

| Q heads | KV heads | Padded KV | Query width | Masked tail | NMSE |
|---:|---:|---:|---:|---:|---:|
| 24 | 4 | 1024 | 5 | 0 | 0.000724022 |
| 24 | 4 | 1024 | 8 | 0 | 0.001034085 |
| 16 | 2 | 1024 | 2 | 0 | 0.000580523 |
| 16 | 2 | 1024 | 5 | 0 | 0.000663085 |
| 16 | 2 | 1024 | 8 | 0 | 0.001015466 |
| 24 | 2 | 1024 | 5 | 0 | 0.000864425 |
| 24 | 4 | 768 | 3 | 17 | 0.001810639 |
| 24 | 4 | 768 | 1 | 17 | 0.001274369 |

All eight historical failure labels passed in this seeded run. Historical full-suite inputs could not be established byte-for-byte, so the label matches cannot support a reproduced baseline or a repair claim.

| Q heads | KV heads | Padded KV | Query width | Masked tail |
|---:|---:|---:|---:|---:|
| 24 | 4 | 4096 | 2 | 300 |
| 24 | 4 | 4096 | 5 | 300 |
| 16 | 2 | 4096 | 2 | 300 |
| 16 | 2 | 4096 | 5 | 300 |
| 24 | 2 | 4096 | 2 | 300 |
| 24 | 4 | 16384 | 10 | 23 |
| 24 | 4 | 8192 | 6 | 77 |
| 16 | 2 | 16384 | 4 | 41 |

## Route and custody

Experimental source `5333392c0ea712a8160ecbfd4bb2e8520ac71227`, parent `10595c119ce4a0bad8886233db1ead14fc407fff` and tree `d7dc235c82cd1c52895f6b0c2446877276b30777` are based on exact C22 `ce6fcbbde1ee58f165283fbfe74910f47bb2efba`. The CPU/HIP oracle retained its causal mask, tolerance and nonfinite rules.

The keeper allocated exclusive MI210 and NUMA3 primary CPUs 88–95 plus siblings 184–191. Each operator ran on 184–191. Native evidence records the same-inode exclusive keeper flock, executable and process birth, mapped HIP, ggml, ggml-base, ggml-CPU and ROCr inodes, KFD residency with positive VRAM and sampled TID affinity inside the grant. The process-scope RF1 and PREC2 markers establish dispatch in their respective arms. The logs also show mixed-shape fallback work. Individual cases have no exact launch witness.

| Evidence | SHA-256 |
|---|---|
| Source seal | `9b41157c89098fcbcd656d0ae9920f846abf8ac790c87716fdc909255497518e` |
| Scoped boot receipt | `c1186b5b54610fd13689433d378a17ede241efc65ae7ba78c91807cdec000707` |
| Compiled CPU case inventory | `11192f6129be205c6a7ad2b1dc437d52af5c455d72e575848febf94f98a7b052` |
| Native result | `f6e2239ba71a0315df9f5c0d093e5db669e5f503c8ffd80506339604d1d4cb95` |
| Numerical disposition | `c6b4f203653f87b458816454316b3e7daee29cf7dc268458bfb35cdf75d52535` |
| Filed verdict | `3869db2a1b7abcdcb538446bb634df7e7f1340dbfaa815e89b9dbf96d0d273b6` |
| Experimental build identity | `57ba9edfd7ecc4c6544b25b864941974ca0b190c4b77be22e66c70719879e6ee` |
| Experimental build manifest | `a956e830d0d1b4ba5743c8526bab2a5d0e94071d555c3dc4455b9332df97f9b1` |
| Native grant | `5a941fdece07fe85071a6117134917e13219c2c52f5fdb7c39ce7b625baaec31` |
| OFF unit and raw output | `826654f4f9f7e883df056ffcd60b9b26c280d57fe9ca55b1441ada9900402c5d` / `d7f90905782a78ba13e1b31e6faa994fcbe990dacefa916c1455d28b54d138c1` |
| RF1 unit and raw output | `98d68e231ec631a1fff9b1b1601180008687e0e5057e3a73770dfbab9207bb41` / `c78c0555a51e6f9fffd71865a74d1d23f5c4dd6353c0acf7cac50b81b93411c0` |
| RF7 unit and raw output | `6a7a0875d10d279b0fdc4bc74c896842908cb28223e15dc79dc50d9e213d7816` / `e3d4037f81be9abb2d45acd99fbda0c1c63cde8c38b09e7df78e7b647640e4e2` |

## Source review

Six failures use 1024 KV cells with zero explicit padded tail, and two use 768 padded KV cells with a 17-key tail. Several failures fill their 16-row tiles exactly. Every tested KV extent is divisible by the 16-key chunk width. Even with zero padded tail, causal masking can partially mask the final key chunk. The pattern rules out a failure limited to short final row tiles or a remainder in the physical KV extent, while a causal-mask, lane mapping or normalization defect remains possible.

The frozen CPU backend uses its reference vector path. It converts F32 Q to the K type’s vector-dot format, Q8_0 for Q8_0 K. PREC2 keeps Q in F32, dequantizes K and V to F32 and streams softmax before wave and split merges. Different Q representation and reduction order can contribute to the disagreement. The retained result has no per-stage arrays to quantify either. Source builds the mask with visible keys through `kv - tail - nb + i` and applies it before the softmax maximum and exponentiation. The treatment guards row stores and excludes zero-mass waves from merge weights. Source inspection did not demonstrate masked-key leakage, a dropped physical key chunk or an out-of-range row store.

A separate diagnostic can use a newly failing label and a passing sibling with identical tensors and paired masks around one key boundary. Keep the production oracle fixed and compare visible scores, normalization and final output against an independent implementation with both F32 Q and Q8_0-converted Q. This distinguishes an error that follows the mask boundary from one that follows the Q representation.

Next: campaign owner files FAIL_CLOSED and reviews the separate PREC0 recurrence packet.
