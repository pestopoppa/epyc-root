# C22 MI210 same-capture reanalysis v1

The original native terminal remains `INVALID_CAPTURE` (RESULT SHA-256 `52d0db3be14e2581649e383cd237fefbeceab4c4dd4f69982205fe541f222559`). This offline analysis uses the same two visits and has no native rerun. Input hashes and per-request results are in `REANALYSIS.json`. Neither the original 20 ms clock cap nor the +20% throughput goal changes.

## Decode recovery and scope

The log regex missed `accepted  0/ 7 draft tokens` because it disallowed padding after the slash. Exact tuned C22 `server-context.cpp` lines 1028–1031, 4769 and 6585–6637 separately track generated proposals, accepted drafts excluding the bonus token, and committed verification rounds. The restore branch returns before the commit update. All traced slots reconcile with the API after parsing the padded fields, with zero restore records. At active concurrency four, 171 is the sum of request rounds and the physical engine forward count remains unknown.

The traced visit uses one clock offset for the same process. Intersecting the exact request constraints across panels narrows the offset bracket to 1.231926 ms, including the D128K1 request whose local bracket was 26.210062 ms. The original alignment method and 20 ms rejection threshold are retained. Five of six paired decode requests have different token hashes and speculative counters. Only D32K4 slot 3 matches. All three decode panels remain trace-only for family attribution.

| Panel | Emitted | Request rounds | Traced phase wall, ms | GPU union, ms | All attention, ms (% traced wall) | RF7 possible, ms (% traced wall) | Other or excluded, ms |
|---|---:|---:|---:|---:|---:|---:|---:|
| D32K1 | 128 | 63 | 3223.69–3234.16 | 3007.38 | 369.55 (11.43–11.46%) | 347.75 (10.75–10.79%) | 21.80 |
| D128K1 | 128 | 39 | 2518.71–2529.17 | 2311.16 | 677.53 (26.79–26.90%) | 662.31 (26.19–26.30%) | 15.22 |
| D32K4 | 512 | 171 | 11278.28–11288.74 | 8067.64 | 891.93 (7.90–7.91%) | 0 observed | 891.93 |

D32K1/D128K1 have single-effective-sequence GQA dispatch pairs, mostly width 8. D32K4 has 512 four-sequence, 64 three-sequence and 528 singleton pairs, with 824.42 ms attributable to row-list attention outside the RF7 screen. RF7-possible classification covers a prospective route with unresolved alignment and quantized-KV port correctness. These measurements do not establish an unprofiled speedup, and the generous D128K1 share cannot be transferred to active concurrency four. I8PC family unions of 1688.90, 1046.31 and 835.32 ms include whole dispatches.

## Prefill conversion and the fused-staging budget

Both prefill pairs match. The frozen symbol classifier missed actual `h20_q8_0_to_f16_vec`. The corrected same-queue join requires the unpack, the H20 weight conversion with the audited 4× grid geometry, and the Tensile BLAS sequence, allowing its observed activation conversion. This accounts for every unpack in both windows. Trace records lack device pointer payloads, so this is dispatch/geometry evidence rather than a raw tensor-pointer join. No ordinary MMQ-like symbols appear in the scanned windows.

| Panel | Plain API prompt, ms | Traced GPU union, ms | Unpack, ms | Joined H20, ms (count) | All H20, ms (count) | Joined stage union, ms | Tensile, ms (count) | Other GPU union, ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| P0256 | 496.161 | 392.328 | 45.035 | 55.837 (368) | 56.859 (506) | 100.873 | 197.017 (507) | 94.438 |
| P1024 | 1302.547 | 1158.673 | 90.123 | 111.801 (736) | 113.857 (1012) | 201.924 | 736.434 (1014) | 220.316 |

The joined stage spans 20.33%/15.50% of the corresponding plain phase. Including unmatched H20 events yields broader proxies of 20.54%/15.66%. The unprofiled denominator and profiled numerator make these sensitivity inputs. Host time outside traced GPU busy is approximately 106.61–117.07 ms and 139.52–149.98 ms, with no established removable host component.

The proposed fusion retains the packed input read, compulsory F16 output write, and downstream GEMM. It removes only the intermediate natural-Q8 write/read, a nominal 2.125 B per logical weight (5.125 → 3 B, excluding scale/cache effects). The dispatch-supported logical bytes imply about 1227/1226 GB/s apparent stage bandwidth. With proportional byte savings at unchanged throughput and no overlap or host change, estimated savings are 41.83/83.72 ms (8.43%/6.43% of plain wall), versus 82.69/217.09 ms needed for 1.20×. Stage erasure is unattainable for this fusion, and even complete joined-stage erasure misses the medium proxy. Retain the fusion sketch as a possible portfolio contribution without funding it as a standalone +20% candidate. Independent observer bounds are absent, so formal negative closure remains UNKNOWN.

## Controls and custody

The three reconstruction controls pass. They exercise old-regex failure versus the corrected padded parser, local-clock failure versus the shared-clock pass at the unchanged threshold, and exact H20 identity/geometry with an MMQ false-positive control. The first synthetic attempt had duplicate fake anchor keys and failed before raw I/O. Its original fixture, log and receipt remain archived. The earlier four paired-wall/observer controls passed separately at the parent directory. The successful reconstruction receipt confirms reaping through ECHILD. No kernel, frozen native file, or native verdict was modified.
