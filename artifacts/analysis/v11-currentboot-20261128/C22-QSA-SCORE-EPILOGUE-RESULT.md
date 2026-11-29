# C22 CPU QSA prefill score epilogue oracle

**PASS_BOUNDED_MODEL_FREE, 2026-11-29.** Two private builds compared the uninstrumented C22 parent with an instrumented parent and the candidate CPU score sink. Six synthetic fixtures passed. Four exercised the candidate. Two exercised stock fallback.

## Observed results

Every fixture matched stock and instrumented OFF byte for byte. For cases 0–3, instrumented ON also matched every reduced F32 block score, final F32 cell score, and ordered int32 top-k index. Cases 0 and 1 additionally matched every rounded per-head F32 dot. Fixture 1 covered ties spanning the 2,051-index cutoff and a partial physical block. The tested suffix included both per-cell bias and block bias with an F16 mask cast. The actual selected CPU top-k mode was 1.

All admitted reference fixtures attempted IQK and declined the F32 operands, then returned through AVX512 tinyBLAS. ON and OFF had identical observed microtile maps with no gaps or repeats. The graph inventory counted three head-shaped materializations in OFF and zero in ON. The shared kernel kept the ordered double head reduction. The following counts are observed per arm. The tile row width was 4 throughout.

| Case | M × N × K | T | CPU workers | Actual N-tile widths and visits | Scope |
|---|---:|---:|---:|---|---|
| 0 | 32 × 20 × 128 | 5 | 1 | width 5 × 32 | Candidate; 640 probe dots |
| 1 | 528 × 76 × 128 | 19 | 4 | width 5 × 264, width 6 × 1,452 | Candidate; 40,128 probe dots; boundary ties |
| 2 | 64 × 8,188 × 128 | 2,047 | 4 | width 5 × 32, width 6 × 21,808 | Candidate; full N width, reduced/final/ID bytes |
| 3 | 64 × 8,192 × 128 | 2,048 | 2 | width 5 × 64, width 6 × 21,792 | Candidate; full N width, reduced/final/ID bytes |
| 4 | 65 × 76 × 128 | 19 | 4 | 0 | Odd M; tinyBLAS attempted, generic F32 path returned |
| 5 | 64 × 4 × 128 | 1 | 2 | 0 | Forced row-exact threshold 4; generic F32 path returned without tinyBLAS attempt |

The four negative controls rejected F32 head accumulation, rectification after reduction, a permutation of tied top-k indices, and substitution of a generic fallback receipt for tinyBLAS. Each control ran in cases 0 and 1. The saved-result verifier independently checked the exact receipt shapes and bytes, known rounded-score bits, distinct tied IDs, per-arm controls and digests. Every admitted case used K=128, four scoring heads, one stream and compression ratio 4.

This establishes operator equivalence in the tested cases on 1, 2 and 4 CPU workers. The synthetic M sizes do not represent full occupied serving depth. The 96-worker fixture, live model graph integration, served quality, prefill wall time, bandwidth and decode/GPU performance remain outside this result. No production speed or 1.20× disposition follows.

## Build and evidence identity

Parent commit `5b1b1b733334e7ec703672b38d0ee085cd6f21b0`, tree `678fed8be18f36612512516cd2194dd20626e4a2`. Stock and witness came from the same exact parent archive. The witness overlaid `ggml-cpu.c` and `llamafile/sgemm.cpp`. The C22 build identity binds GCC 15/G++ 15, Unix Makefiles, Release `-O3 -DNDEBUG`, native ISA, OpenMP, LLAMAFILE and IQK. The selected normalized translation-unit compile commands match for CPU dispatch, IQK, scorer and stock operators. The linked libraries were checked by content and loaded-operator address. CPU BLAS, HIP, CUDA, dynamic backend loading, profiling and LTO were disabled in this configuration.

| Receipt or artifact | SHA-256 |
|---|---|
| Qualification | `05a615a656936e67402e706f37de445f0b8677f5dd9d779aec5d5f2667695212` |
| Six-case result | `e2dbcf84767ebc4eca5d7c660631da507478ace9cdaca784d53f2b6d53b81a66` |
| Terminal custody | `85ceae250608fb85029b56669397192a8e1ff39deaf19071acec3eda0f076a24` |
| Matched normalized build configuration | `9d3b61d9ffa78129be5944e915eaa8df51a67f63b73fb9a7eef3834bc9dca331` |
| Selected C22 CPU build identity | `206eb947c176081d003022497ed3665b97c93b36a0d538509a32c220f4e0e1b4` |
| Exact private parent archive | `f88390bf6a5821576f6d5d00c0100a65caae4504c05218590622e7ca4b8c92d3` |
| Stock executable | `7dba6afc36706c9f26936ca52dcdd0151964f1bfe66ff5654af3bb9a42fcd9e1` |
| Witness executable | `08b0eb5c3e6ba883ba202040062fb5f73b1bcde80b9c5df82aa3f7a7d8950e13` |
| Stock CPU DSO | `7cafa501d43a31f318cf29e51d34549cbd1d002d15f8f705e0a25543cd5d9822` |
| Witness CPU DSO | `7e5efd7ac11a28b9d686c083e7fdb4c6e407439191020eb69d5b6b4957cc397d` |
| Shared-content base DSO | `a87e896ff569d20b538ed4521948273bdcb354cfea7c349dceb5461de462ff2d` |

## Private source custody

The following are content digests. This result summary contains no kernel source, patches, executables or raw tensor receipts.

| Artifact | SHA-256 |
|---|---|
| Proposal packet manifest | `09d7c08e928732ea977eb34e559a905f9e595651af3baddb3b9b497b6a618bde` |
| Parent source-file pins | `0a4268a596a8f1209093a360b0dcb66caca66be32763cd3d60b853d580ae1d68` |
| Design-document pins | `1f9408483883419ff98ff18656db7c8553266a0a1f6fe9cef0274b262df8b18d` |
| Extractor `prepare.py` | `f14803dc7669b93db6af5ede17182024188ba96cfa66b6ec90351015e208eac6` |
| Candidate sink fragment | `054a00a3410dcc8e87a5a62ecd19df9019ca9425d7d6ebbf48793f5dadeb2a3b` |
| Diagnostic hooks fragment | `1d13fea06cebee26be6da15fc225982f228b22b212b747481e7861bc9bb77a7b` |
| Candidate entry fragment | `296891a82e1ad44a6a65fa6f77867ad8a12b608b2b6a0512488a750da9e0a739` |
| Oracle harness | `c718add2fc5cef50994bfd3fe43cc54f92985ad87abb62b00fbc54a0393c1333` |
| Run and verify wrapper | `bba97a7e0f363774de706e803654660e07b6d8a85843a461ba33b655cccd3c78` |
| Private build and custody launcher | `848c40c2deda87a038a1ba13cab07882877da0959b7da91174404fecdd9a8eaf` |
| Extracted common graph | `0dc7bf233b03fe76874b4b9d888a62b68d7189506e507083f9578d0075249fb7` |
| Generated CPU dispatch overlay | `012a987912a98a48dd4d2f5234adee8b789dfe0d69a4a3875f57cf3e77f118d1` |
| Generated tinyBLAS overlay | `a57646e1962cce05531f86d61f8b0dad45c57908a5f5655903009fc2e71de092` |
| Extractor execution receipt | `a923de7c4acc26a93221a4911f05612a342024d6272c72038504d9ee3eb722cf` |

The build and fixture process tree used CPUs 8–11 under ordinary q0 grant `build-codex-qsa-score-oracle-20261129T110546Z-8b5d56`. Compiler parallelism was two jobs per image. Limits were 2 GiB address space per build process and 512 MiB address space per fixture visit, with a sampled aggregate RSS stop at 8 GiB. The sample peak was 846,565,376 bytes. The subreaper reported all adopted descendants retired at 11:07:15.122 UTC. Individual PID numbers are absent from the terminal receipt. The owner released the grant after replay with `GRANT-RELEASED`. Build and custody elapsed time was 80.73 s and carries no performance warrant.
