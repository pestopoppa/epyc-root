# W2a: AMD kv_rows attention, CUDA internal ops, PLE row cache

- lane_head: c887004f4e4e6382a29effad82190f434dd7ee1f
- Date: 2026-12-11
- Sources: intake-3895, intake-3896, intake-3897 (all expanded from intake-3875)
- Local code: `llama.cpp` `production-consolidated-v12` @ fdfabc802; upstream compared at local `origin/master` @ 7bc939427

| Source | Revision | State | Read |
|---|---|---|---|
| intake-3895, PR #33992 | head 4fa283ed, base aace1f59 | Open | FULL: text, diff, comments |
| intake-3896, PR #33600 | head d6eedc86, merged c1d37466 | Merged 2026-12-03 | PARTIAL: PR and diff complete; fork merge-commit tail skipped |
| intake-3897, PR #33976 | head fe7cd6ee, base dd3417bd | Open, conflicts with master | FULL: text, diff, comments |

Inline review comments were not captured for any of the three (the saved files are 404 bodies). Nothing was built or benchmarked; performance statements about MI210 below cite existing receipts or say "unmeasured".

## Answers

1. **#33992 has nothing to reuse on gfx90a.** It adds a switch, not a loader, and its guards exclude CDNA. Our fork already reads rows in place for single-row decode and for GQA verify. One case is still open: multi-row, non-QSA prefill. Measure it under KPF-42 before building anything.
2. **#33600 is a small op registry and a cheap merge.** One of its three `ggml-cuda.cu` hunks conflicts. It needs #33000 to compile and brings MI210 no speed by itself.
3. **#33976 is superseded by `LLAMA_PLE_PINNED`.** It also carries a resync hazard: it would silently take over our pinned table.

## Claim verification

### intake-3895: PR #33992

| Claim # | Claim | Verdict | Evidence & Locator |
|---|---|---|---|
| 0 | PR #33992 enables kv_rows MMA flash attention only where AMD_WMMA_AVAILABLE (RDNA3/4) and head size <= 256; other devices get no new path. | CONFIRMED | PR body, Overview. Diff: fattn.cu tests amd_wmma_available(cc) && Q->ne[0] <= 256, and use_kv_rows compiles to NO_DEVICE_CODE elsewhere. gfx90a is AMD_MFMA, so it gets nothing. |
| 1 | Making K/V indirection unconditional costs 25-29% of dense prefill on RDNA3, so the PR selects it with a compile-time template parameter. | CONFIRMED | PR body, Overview. PR table: 17.01 to 12.15 and 15.12 to 11.33 TFLOPS. Upstream already carries a FIXME for AMD/V100 at the same switch. |
| 2 | The PR claims 0% dense regression with use_kv_rows, but its own gfx1102 q8_0 row falls from 17.01 to 15.54-15.99 TFLOPS. | OVERTURNED | PR body, dense prefill table. That q8_0 row is 6.0-8.6% below master while the f16 row is 4.2-8.7% above, so '0%' is not shown: run spread is as large as the effect. RDNA4 (43.9-44.4 vs 43.9-44.0) does support no regression. |
| 3 | At 171K, decode rose from 24.9 to 62.8 t/s and prefill from 424 to 1228 t/s on a mixed CUDA + ROCm host. | PARTIAL | PR body, last line of verification. Reported, but measured with #33007 on Qwen4 QSA, where kv_rows carries the QSA top-k. It is not evidence for non-QSA unified KV, our actual question. One run, no baseline command. |
| 4 | On RDNA4 with unified KV and no QSA, flash-attention kernel time fell from 26.3 to 7.8 ms per ubatch; whole-batch prefill gained 18% (25.1k to 29.7k tok/s). | CONFIRMED | Conversation, brianwitte 2026-12-10. The only non-QSA evidence in the source. Independent tester, single run, 0.6B embedding model. 26.3/7.8 = 3.4x on one kernel, 29.7/25.1 = 1.18x overall. |

### intake-3896: PR #33600

| Claim # | Claim | Verdict | Evidence & Locator |
|---|---|---|---|
| 0 | The PR dispatches GGML_OP_CUSTOM to ggml_cuda_op_internal(), which finds the op by string id in a table in the new internal-ops.cu. | CONFIRMED | PR body, Overview. Diff: 3 files, +89 lines. A linear strcmp over a static {id, supported, forward} array. |
| 1 | A custom op that carries a host function, or an id not in the table, reports unsupported and stays on the CPU. | CONFIRMED | PR body, Overview. ggml_internal_op_id() returns NULL when fun != NULL (origin/master ggml-impl.h). So all 6 ggml_custom_4d call sites in our fork keep running on the CPU. |
| 2 | #33600 is the CUDA half of #33000 and is not self-contained. | CONFIRMED | PR body, Overview. It uses ggml_internal_op_id and GGML_INTERNAL_OP_PARAMS, both defined by #33000 and both absent at fdfabc802. Cherry-picking #33600 alone does not compile. |
| 3 | The PR was not compiled for HIP or MUSA by its author. | CONFIRMED | PR body, Additional information. Source reading finds nothing CUDA-only: one plain kernel and a table; ggml-hip globs *.cu, so it is picked up automatically. Not built here. |
| 4 | #33600 merged to master as c1d3746 on Dec 3, 2026 with 18 of 20 checks passed. | CONFIRMED | PR timeline. pr.json: merge c1d374661, 2026-12-03T10:17:46Z. The commit is an ancestor of the local origin/master 7bc939427 and not of fdfabc802. |

### intake-3897: PR #33976

| Claim # | Claim | Verdict | Evidence & Locator |
|---|---|---|---|
| 0 | #33976 dequantizes host-resident PLE rows on the CPU and uploads ple_embd as an F32 graph input, backed by a 4-way set-associative RAM cache. | CONFIRMED | PR body, Overview. Diff: emb F32 input; rows dequantized one by one in set_input(). |
| 1 | The cache holds 524,288 rows, 36 MiB for IQ4_NL, and prefetches only misses. | CONFIRMED | PR body. 131072 x 4 x 72 B = 36.0 MiB. The code comment says ~38.5 MiB, which is wrong. LRU per set, keyed by row id, shared by all contexts under one mutex. |
| 2 | The cache is allocated only for a lazy-mapped table; a resident host table is dequantized directly and a device table keeps ggml_get_rows. | CONFIRMED | PR body. Diff: gate is ggml_backend_buffer_is_host(ple->buffer); cache also needs can_prefetch. Our MappedHost buffer answers is_host = true, so it would take the direct path. |
| 3 | The author reports prefill 13.2 to 17.4 t/s and generation 20.5 to 23.5 t/s on an 8 GB laptop GPU. | PARTIAL | PR body, Results. One 64-token run per arm with all experts on the CPU and a lazy 10.73 GiB table. It compares against a lazy mmap on a RAM-starved host, not against a pinned or resident table. |
| 4 | An independent RX 580 test was neutral: prefill -0.2% and 256-token generation -0.1%. | CONFIRMED | Conversation, candrews 2026-12-09. n=3 per arm; author of the comment says the table stays in the page cache, so little is left to save. This is the closer analogue of our host. |
| 5 | A 16 GB Mac mini gained about 4% generation, but the hot-row cache was never enabled in that run. | CONFIRMED | Conversation, MichelePiperno 2026-12-11. So the RAM cache has no isolated evidence of benefit anywhere in the source: the 4% is credited to the direct upload by the tester. |

## Local EPYC grounding

### kv_rows on gfx90a

The word "WMMA" means two things here. Upstream's `AMD_WMMA_AVAILABLE` is RDNA3/4 only (`common.cuh:L272-L273 @ fdfabc8`); gfx90a sets `AMD_MFMA_AVAILABLE` (`L268-L269`). Our `BEST_FATTN_KERNEL_WMMA_F16` is the separate rocWMMA library kernel, which does run on gfx90a and is compiled into v12 (`-DGGML_HIP_ROCWMMA_FATTN=ON`, `v12-gpu.serving-config.json:L67`).

| Path at fdfabc802 | Reads rows in place? | Where |
|---|---|---|
| Decode, 1 query row per sequence, matching q8_0 or q4_0 K/V | Yes | `fattn.cu:L1759`; gates at `fattn-vec-kvrows-plan.h:L123` and `L139` |
| GQA verify (MTP/DFlash), f16 or q8_0 | Yes | `fattn.cu:L1290-L1305` |
| Multi-row prefill, gathered kernel same as dense kernel | No, copies rows first | `fattn.cu:L1261-L1277` |
| Multi-row prefill, kernels differ | No, scans the whole unified KV | r7 parity rule, `fattn.cu:L1861-L1875` |
| QSA top-k | Own fused path | excluded at `fattn.cu:L1207` |

- **What upstream has:** the indexed tile loader (`flash_attn_load_tile`, `fattn-common.cuh:L779-L827 @ 7bc9394`) is generic. Upstream already uses it on CDNA for sparse attention, but only for the head-576 variant (`shall_use_sparse`, `fattn.cu:L209-L220 @ 7bc9394`). So CDNA is capable; #33992 does not enable or test it there.
- **What we lack:** our `fattn-mma-f16.cuh` has no `indices` argument or `KV_indirection`. All 20 hunks of #33992 fail in a dry run.
- **What a local port would be:** an `indices` lookup replacing row `i` in our MFMA quantized loader (`fattn-mma-f16.cuh:L559 @ fdfabc8`), plus the f16 loader and the mask loader. Because that loader dequantizes q8_0 straight into LDS, it would avoid the f16 conversion upstream's MMA path needs. LDS use does not grow; the risk is VGPR pressure, so it must be a separate compile-time arm.
- **Likely size of the prize:** decode and verify gather share is already 0.13% (FAROWS-GATHER-SHARE). Prefill is unmeasured, and the default-on mask skip (`fattn-common.cuh:L1053 @ fdfabc8`) already drops some dead blocks. The 18% RDNA4 gain is against an unskipped full scan, so it is an upper hint, not an estimate.

### Internal-op registry merge surface

| File | Conflict | Action at resync |
|---|---|---|
| `internal-ops.cu`, `internal-ops.cuh` | None, new files; HIP globs `*.cu` (`ggml-hip/CMakeLists.txt:L92`) | Take upstream |
| `ggml-cuda.cu` include and `compute_forward` | Apply in a dry run with context drift | Place by hand; our switch has no `TOP_K_MASK` case (`L3227-L3230`) |
| `ggml-cuda.cu` `supports_op` | Rejects | Add `GGML_OP_CUSTOM` before `default` (`L9102-L9105`) |
| `ggml.h`, `ggml.c`, `ggml-impl.h`, CPU ops | Not in #33600; from #33000 | Take #33000 first |
| Our 6 `ggml_custom_4d` call sites | None: all pass a host function, so they stay on the CPU | Confirm with a placement check |

The wider gap matters more than this PR: the merge base is a8dc0e326 (2026-07-16), with 3,144 upstream and 1,453 local commits since, and `ggml-cuda.cu` is +4,309/-201 locally against +1,365/-1,733 upstream. The worst semantic clash is `FLASH_ATTN_EXT` `src[5]`: upstream means kv_rows, our fork means the QSA top-k (`fattn.cu:L1207`). D01-A2 already guards it. Upstream's MoE cache ops on this registry are compiled out for HIP (`internal-ops.cu:L53 @ 7bc9394`).

### PLE rows: #33976 against LLAMA_PLE_PINNED

| | #33976 | LLAMA_PLE_PINNED=1 (079088017) |
|---|---|---|
| Table location | Host, lazy mmap or resident | Host, pinned (`ROCm_MappedHost`) |
| Who gathers | CPU, one thread, in `set_input()` | GPU `GET_ROWS` reading over PCIe (`getrows.cu:L486`) |
| Sent per row (IQ4_NL, 128 values) | 512 B of F32 | 72 B |
| Extra RAM | 36 MiB cache, page cache evictable | 10.73 GiB pinned |
| Types | Any with `to_float` | IQ4_NL and BF16 only (`llama-model-loader.cpp:L1479`) |
| Measured | Neutral to +15% against lazy mmap | -0.01% np4, +0.17% np8 against HBM (commit 079088017) |

- **Nothing to recover:** pinned PLE already matches HBM speed and frees 10.73 GiB of VRAM.
- **Hazard:** our MappedHost buffer reports `is_host` true (`ggml-cuda.cu:L1624`), which is exactly the #33976 test. After a resync with `LLAMA_PLE_PINNED=1`, the CPU would gather instead of the GPU. Because pinning disables lazy reads (`llama-model-loader.cpp:L1632`), the cache would not even be created.
- **Where #33976 is better:** a host short on RAM, or a Q8_0 table that pinning does not accept. Neither is our served case.

## Hardware principles

| Principle | MI210 gfx90a | EPYC 9655 |
|---|---|---|
| A runtime branch in a tile loader costs VGPRs on every run; make it a template arm | Applies; our CDNA configs for head 128-256 declare occupancy 1-2 | Not applicable: no occupancy limit |
| Gather quantized, dequantize at the consumer | Already done; 7.1x fewer PCIe bytes per PLE row than F32 upload | Dequantize in the threaded op, not in single-threaded `set_input()` |
| A small LRU row cache pays only when the backing store is slow | No: pinned DDR5 matches HBM here | No: the table fits in RAM |
| Fused ops by string id avoid new op enums | Works on HIP by source reading; untested | The CPU must implement every internal op |

## Derived-actionables ledger

| ID | Source | Owner | Posture | Action | Reason |
|---|---|---|---|---|---|
| W2A-A1 | intake-3895 | handoffs/active/kv-cache-program.md | actionable | KPF-42 addition [inference]: on MI210 with v12, Qwen3.8-27B Q8_0, q8_0 KV, unified, np 4, 4x16k and 4x80k with 1-3 parked neighbours, capture one GGML_CUDA_FA_ROWS_TRACE=1 pass and one rocprofv3 pass. Report the prefill kernel-time share of FLASH_ATTN_EXT nodes traced 'dense' by the r7 parity rule. Below 3%: close. At 3% or more: file a compile-time MFMA rows arm. | Decode is already covered (gather share 0.13%); multi-row prefill is the only case the code sends back to a full scan, and its cost is unmeasured. |
| W2A-A2 | intake-3896 | handoffs/active/amd-upstream-contribution.md | actionable | INTERNAL-OPS-RESYNC-1 [non-inference], part of the post-v12 rebase: take #33000 and #33600 together; hand-place GGML_OP_CUSTOM in compute_forward and supports_op; keep our MappedHost GET_ROWS check ahead of the switch; then run test-backend-ops -b ROCm0 -o ggml_internal_saxpy and confirm our 6 ggml_custom_4d sites still land on the CPU. | Prerequisite for #33007 and the upstream MoE cache; never compiled for HIP by its author. |
| W2A-A3 | intake-3897 | handoffs/active/kernel-champion-and-promotion.md | monitor | PLE-PINNED-RESYNC-GUARD: if #33976 merges upstream, at the next resync exclude buffers whose buft is the MappedHost type from its use_direct_ple test, and set LLAMA_QWEN4_PLE_CACHE=0 on CPU-only builds until prefill is compared. | Otherwise LLAMA_PLE_PINNED=1 silently stops using the GPU gather, and prefill dequantizes on one thread. |
| W2A-A4 | intake-3895 | handoffs/active/kernel-champion-and-promotion.md | decline | Do not cherry-pick #33992. | 20 of 20 hunks fail, gfx90a is excluded by its guards, and it has no loader code. |
| W2A-A5 | intake-3897 | handoffs/active/kernel-champion-and-promotion.md | decline | Do not port the #33976 RAM cache. | Pinned PLE is within 0.2% of HBM; the cache targets RAM-starved hosts. |

## Dive-surfaced sources

| URL | Bearing | What it would settle | Recommendation |
|---|---|---|---|
| https://github.com/ggml-org/llama.cpp/pull/33000 | intake-3896 | The base internal-op API (ggml_internal_op_id, GGML_INTERNAL_OP_PARAMS). | decline: Needed at the resync, but its code is already readable in local origin/master 7bc939427. |
| https://github.com/ggml-org/llama.cpp/pull/33803 | intake-3895 | The Volta use_kv_rows template this PR copies. | decline: Same pattern, NVIDIA-only; nothing further for gfx90a. |
| https://github.com/ggml-org/llama.cpp/pull/32901 | intake-3895 | The original AMD/V100 indirection regression. | decline: The cause (VGPR pressure) is already stated in #33992. |
| https://github.com/ggml-org/llama.cpp/pull/34165 | intake-3897 | Metal blit-copy removal used as the Mac baseline. | decline: Metal unified memory only. |

Artifact audit: clean
