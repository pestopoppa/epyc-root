# AMD-UP-1: CPU upstream candidates from the C27-r7-cpu lineage

Discovery set: `git log 339922d77..d8e3ccea4` in `/mnt/raid0/llm/llama.cpp` = 41 commits (verified with `git rev-list --count`).
Upstream compared: `origin/master`. Its tip is now `7a7142b20` (2026-12-04 19:39 +0530); the briefed tip `017c3a785` is an ancestor. Fork point `a8dc0e326` (2026-07-16).
All commands used were read-only git (log, show, grep <rev>, merge-base, rev-list) plus reads of receipts under `/workspace`.

## Result in one view

| Rank | Candidate | Source | Score /18 | First-PR size |
|---|---|---|---|---|
| 1 | AVX-512 `quantize_row_q8_K` (x86 currently falls back to the scalar reference) | hunks of `56fe8ef0a` (outside the set) + `93f975c87` (in set); final text in `d8e3ccea4:ggml/src/ggml-cpu/arch/x86/quants.c:520-610` | 15 | about 80 lines, 1 file |
| 2 | Radix ARGSORT for MoE router rows (32..1024 columns) | slice of `9cb1c3d61` | 14 | about 70 lines + 5 in `ggml-cpu.c` |
| 3 | Parallel 2-pass radix-histogram CPU `TOP_K` | `7a9293152` (+ default flip hunk in `54977f209`) | 12 | about 190 lines, 1 file |

Reserve (tied with 3 at 12, no evidence yet): AVX-512 `ggml_vec_tanh_f32`, slice of `87abdb232`.

Scoring (0-3 each, equal weights, triage only): reviewability / measured value / direct upstream fit / provenance clarity / portability / time to proof.

## Top three

### 1. AVX-512 `quantize_row_q8_K` (recommended first PR)

| Field | Value |
|---|---|
| SHAs | Introduced by `56fe8ef0a` (2026-09-07, "ggml-cpu: three batch>1 levers", 279 lines over 3 files). That commit is NOT in the discovery set and also touches `iqk/iqk_dispatch.cpp`, so it cannot be cherry-picked. In-set refinement: `93f975c87` (2026-12-02) replaced the scalar bsums loop with `y[i].bsums[j >> 4] = (int16_t) _mm512_reduce_add_epi32(q);` (`quants.c`, +1/-8). That commit also touches `iqk_gemm_kquants.cpp`, so it is IQK-vetoed as a commit; only the `quants.c` hunk is usable. |
| Files / lines | `ggml/src/ggml-cpu/arch/x86/quants.c`: function `quantize_row_q8_K_avx512` (about 60 lines) plus a dispatch wrapper in `quantize_row_q8_K` (about 8 lines). The fork also has a `GGML_VEC_Q8K` env flag; upstream would not want it. |
| What it does | Replaces the scalar `quantize_row_q8_K_ref` call that x86 currently uses (`origin/master:ggml/src/ggml-cpu/arch/x86/quants.c:505-507`) with a 16-lane AVX-512 quantizer that produces identical bytes. |
| Generality | General: Q8_K is the activation `vec_dot_type` for all K-quants and the IQ types that use Q8_K. No model or architecture dependence. |
| IQK | The algorithm slice is not IQK (no `iqk` symbol, own code). The two commits that carry it touch IQK files, so the PR must be a fresh re-implementation on a clean upstream worktree, with a provenance statement. Attribution review is still required per the ledger rule. |
| Fork-only dependencies | None found in the function itself. It uses only intrinsics and `block_q8_K`. The fork's `ggml_vec_q8k_enabled()` env gate should be dropped. Upstream equivalent: `origin/master` has `[GGML_TYPE_Q8_K] .from_float = quantize_row_q8_K` at `ggml-cpu.c:401-402`. |
| Upstream equivalent? | None. `git log origin/master --since=2026-07-16 -S"quantize_row_q8_K"` returns 5 unrelated commits (SVE/NEON gemv, tiled k-quant mul_mat, AVX2 IQ prompt processing). None adds an x86 SIMD `quantize_row_q8_K`. |
| Measured effect | Kernel microbench only, from the commit message of `56fe8ef0a`: "quantize_row_q8_K IS the scalar reference (12.27 us/row, 1.20 ns/element, against 0.21 for the SIMD Q8_2_X4 quantizer next door)"; "AVX-512 quantize_row_q8_K, BIT-IDENTICAL, 6.3x (12.27 -> 1.96 us)". Shape: one 10240-element row, 48-thread host context, quantizer in isolation. No run receipt file found for this number; it exists only in the commit message. No isolated end-to-end receipt found. The in-set subject line of `93f975c87` ("+2.0% DS41 d8k pp512, 525.8 t/s Q38FN pp512") bundles five changes and cannot be attributed. |
| Era | Microbench dated 2026-09-07, before the 2026-11-29 memory-bandwidth reset. It is an in-cache compute kernel so it should not depend on DRAM bandwidth, but it must be re-measured to be quoted. |
| Type | Performance. Bit-identical to the scalar reference by construction (the commit message reports 0 mismatching rows in 140 x 10240 elements, and 4 mismatches if FMA contraction is allowed). |
| Test travels? | No. `56fe8ef0a` and `93f975c87` add no test for it. Upstream `tests/test-quantize-fns.cpp:93-116` exercises each type's `vec_dot_type->from_float` and `test-backend-ops` MUL_MAT exercises it, but neither checks bit-identity against `quantize_row_q8_K_ref`. A small bit-exact comparison test would have to be written. |
| Scores | reviewability 3, measured value 2, fit 3, provenance 2, portability 2, time to proof 3 = 15 |
| Biggest risk | The fork function uses `__attribute__((optimize("-ffp-contract=off")))` (`quants.c:530-534` in `d8e3ccea4`) for bit-identity. That attribute is GCC-specific and clang ignores or warns on it; upstream CI moved to LLVM 22 (`edec462cc`). The upstream version needs explicit `_mm512_mul_ps` then `_mm512_add_ps` with no reliance on that attribute, and a check that the scalar reference is not itself FMA-contracted in the upstream build. Second risk: the end-to-end benefit is unmeasured and maintainers may ask for it. Both are cheap to settle (kernel microbench plus one pp512 A/B). |

### 2. Radix ARGSORT for router-sized rows

| Field | Value |
|---|---|
| SHA | `9cb1c3d61` "cpu(wave23): fast parallel PAD, AVX-512 MT ARGMAX, radix ARGSORT, fix CPU GDN_SNAP_INPLACE" (2026-12-02). 4 mechanisms in one commit, so it has to be split. Whole commit: 4 files, +252/-11. |
| Slice | `ops.cpp` `ggml_compute_forward_argsort_f32`: about +70 lines, a branchless 8-bit LSB radix sort on (order-preserving float key, index) for rows of 32..1024 columns, with NaN fallback to `std::sort` and passes skipped when key bytes are constant. `ggml-cpu.c` `ggml_get_n_tasks`: `n_tasks = MIN(n_threads, MAX(1, nrows))` for ARGSORT (about 5 lines). |
| What it does | Sorts MoE router scores with a radix sort instead of `std::sort`, and stops waking idle threads when there is one row (decode). |
| Generality | General. Upstream MoE routing calls `ggml_argsort_top_k` for every MoE model (`origin/master:src/llama-graph.cpp:2522`, also the group selection at 2502 and 2509). |
| IQK | No. |
| Fork-only dependencies | None for the radix block (self-contained, env flag `GGML_CPU_ARGSORT_RADIX` is droppable). Upstream CPU argsort is still `std::sort` (`origin/master:ggml/src/ggml-cpu/ops.cpp:8845-8884`). |
| Upstream equivalent? | None for CPU. `git log origin/master --since=2026-07-16 -i --grep=argsort` shows only GPU work (Vulkan radix top-k `adf554d23`, CUDA/Metal tie determinism `57d04820d`, Metal scratch `3090e45a8`). |
| Measured effect | No isolated receipt found. The Wave 23 bundle receipt is `/workspace/handoffs/active/kernel-champion-and-promotion.md:84` (Q38FN 125B MTP D4 `d1k tg 45.185->52.175 t/s`, +15.47%, 48T Nodes 2+3, ABBA, 100% bit-exact `0x8e678764715e`). The same text attributes `3.59 ms/step` = 5.46% of MTP step time to the GDN_SNAP_INPLACE fix alone, and the remaining gain is split across PAD, ARGMAX and ARGSORT with no per-lever number. `test-backend-ops -o PAD,ARGMAX,ARGSORT` passed at 48T (same line). |
| Era | 2026-12-02, valid E22 era. |
| Type | Performance. Output is a stable sort by index on ties, which may differ from `std::sort` tie order; upstream `test_argsort` cases at `tests/test-backend-ops.cpp:14914-14927` appear to use random data (not verified for ties). |
| Test travels? | Only the existing upstream `test_argsort` (`{60,10,10,10}` "qwen" case and 1023/1024/1025-column cases). No new test in the commit. |
| Scores | reviewability 2, measured value 1, fit 3, provenance 2, portability 3 (plain C++), time to proof 3 (a `test-backend-ops perf -o ARGSORT` microbench settles it) = 14 |
| Biggest risk | The benefit may be small: decode sorts one row of 128-512 scores per layer, against a step of tens of ms. Nothing measured says how much. Needs a microbench before anyone claims value. Second: the n_tasks change also affects the other 2-D argsort users and the interaction with upstream's own thread scheduling. |

### 3. Parallel 2-pass radix-histogram CPU TOP_K

| Field | Value |
|---|---|
| SHAs | `7a9293152` "cpu: parallel 2-pass 11-bit radix histogram TOP_K (GGML_CPU_TOPK_EXACT=2, AVX-512 compressstore)" (2026-12-02), 1 file `ops.cpp`, +187/-7. `54977f209` only flips the default of the env knob to 2 (one hunk) inside a DS41 commit, so it is not needed. |
| What it does | Two-pass 11-bit radix histogram over all threads of a single row, with AVX-512 compressstore for candidate gathering, then a small tie-resolution pass. Replaces upstream's one-thread-per-row `std::partial_sort` over an index array. |
| Generality | General op. Users upstream: DSA indexers (`deepseek32.cpp:273`, `deepseek4.cpp:649`, `deepseek41.cpp:624`), `dflash2.cpp:141` and the backend top-k sampler (`llama-sampler.cpp:1493`, vocab-wide). Fork evidence is on one fork-specific sparse-attention model (Q38FN, `qwen4exp`). |
| IQK | No. |
| Fork-only dependencies | Yes, moderate. The hunk sits inside a function that already has fork-only `TOPK_EXACT=1` and `select` paths and uses `ggml_topk_exact_row` as the NaN fallback; `ggml_cpu_topk_exact_enabled` is fork-only (`git grep GGML_CPU_TOPK_EXACT origin/master` returns nothing). A clean port replaces the NaN fallback with upstream's `partial_sort` path. Workspace: upstream plans `4 * ne0 * n_tasks` bytes for TOP_K (`origin/master:ggml/src/ggml-cpu/ggml-cpu.c:3139-3142`). The radix path needs `nr * (tpr*2048 + 2*(ne00+16) + 2*tpr + 32)` int32, and the fork guards with `need_b_h <= params->wsize` then falls back, so it fits for `ne00 >= 4096` and about 10+ threads without a plan change (my arithmetic, not tested). |
| Upstream equivalent? | None for CPU (`ops.cpp:8913-8950` is still `std::partial_sort`). Upstream radix top-k exists only for CUDA, Metal and Vulkan. |
| Measured effect | `/workspace/repos/epyc-inference-research/data/c26-campaign-20261130/S2-WAVE8-Q38FN-48T-NODES23.json` (git_sha `7a9293152`, 2026-12-02, era E22): `d64k_plain.summary` arm `A_w7b_ref` tg32 `15.47` t/s (vals 15.464, 15.477) vs arm `B_topk_ex2` `16.942` t/s (vals 16.918, 16.965): `+9.51%`, n=2 visits per arm. Shape per `/workspace/handoffs/active/cpu-decode-roofline-program.md:108`: Q38FN UD-IQ4_XS, 48T, plain decode at d64k, `--interleave=all`, `-mmp 0`, ABBA. The code comment states "~15-20 us vs ~300-750 us @ d64k, k=2048" but no receipt backs the microbench. `472/472` TOP_K `test-backend-ops` PASS is recorded at `cpu-decode-roofline-program.md:108`. |
| Era | 2026-12-02, valid E22 era. |
| Type | Performance. Exact index set with ascending-index tie-break; upstream `test_top_k` has tie cases (`test-backend-ops.cpp:8710-8725`, widths 202048 and 151936 at lines 14953-14957). |
| Test travels? | The upstream `test_top_k` cases already cover the shapes. The fork's own `test-topk-exact` belongs to an earlier commit and is not in this set. |
| Scores | reviewability 1, measured value 3, fit 2, provenance 2, portability 2 (scalar tail exists, but an AVX-512 block is about 100 lines), time to proof 2 = 12 |
| Biggest risk | Review size and the receipt quality. In the same JSON the `parity` entries all show sha12 `e3b0c44298fc` (the SHA-256 of empty input), so the greedy-parity checks in that file are vacuous. Arm `C_w8_full` (which should include B) shows only `+3.1%` (mean 15.95), which is inconsistent with B alone at `+9.51%`. The arm definitions are not stored in the JSON. Treat the +9.51% as unconfirmed until re-run on a clean A/B. Also the benefit exists only for long-context sparse-attention models or large-vocab top-k sampling, which may not be a good fit for a first PR. |

### Reserve: AVX-512 `ggml_vec_tanh_f32` (not ranked, no evidence)

Slice of `87abdb232` (about 45 lines across `vec.h`, `vec.cpp`, `unary-ops.cpp`): `ggml_v_tanh` built on the existing AVX-512 `ggml_v_expf`, claimed max_abs `1.38e-7`. Upstream is still scalar `tanhf` (`origin/master:ggml/src/ggml-cpu/vec.h:944`) and its tiled FA softcap path calls it (`ops.cpp:9411`). The fork's `unary-ops.cpp` hunk uses a fork helper `apply_unary_op_rowfn` that does not exist upstream, so the dispatch must be rewritten. No isolated receipt: the Wave 17-18 numbers (`kernel-champion-and-promotion.md:67`) bundle it with Inkling-2-Mini fusions. Score: reviewability 3, value 0, fit 2, provenance 2, portability 2, time to proof 3 = 12.

## Rejected (one line per commit; 41 in the set)

Counts: IQK veto 19 | fork-only op/feature dependency 16 | noise-level or not isolated 3 | selected into top three 2 (+1 hunk salvaged from an IQK-vetoed commit) | reserve 1. Total 41.

### IQK-touching (veto), 19
- `5bfb33a04` gated GDN row-tile, Q6_K R1 MTP, LID_VNNI: touches `iqk_gemm_kquants.cpp`; GDN part also fork-specific.
- `93f975c87` w22 bundle: touches `iqk_gemm_kquants.cpp` and `repack.cpp`; only its `quants.c` Q8_K bsums hunk is salvaged into candidate 1.
- `ca0fc3a48` w19-20 GDN_STATE_FWD etc.: touches `iqk_mul_mat.cpp`.
- `f30cf5e00` wave 18: touches `iqk_mul_mat.cpp`.
- `0365b93ba` wave 16 VNNI + NVFP4 suite: IQK dispatch and gemm.
- `3a01a3fdd` MXFP4 ny=1 buffer drop: `iqk_gemm_legacy_quants.cpp`.
- `1c05b4921` wave 15B IQ3_S/IQ4_XS up+gate: IQK dispatch and iquants.
- `64eb4ebca` wave 15A/C: `iqk_gemm_legacy_quants.cpp`.
- `1818711cf` wave 14C IQ4_NL MUL_MAT_ID: `iqk_gemm_legacy_quants.cpp`.
- `973aa0a9c` wave 13C Q8_0 pre-unpacked up+gate: IQK dispatch.
- `c0412cb86` wave 12B Q8_0 k-paired up+gate: IQK dispatch.
- `2bc16a3b9` wave 11A Q8_0 1-row ZMM: touches `iqk_gemm_legacy_quants.cpp` (also has a non-IQK `quants.c` part, but depends on fork gating).
- `e1bdf9938` Q8_K_R16 bsum bug fix + IQ4_XS ZMM: `iqk_ext_blocks.h` / `iqk_gemm_kquants.cpp`. The bug is IQK-internal (`iqk_block_q8_K_sum` missing `* b.d`), so it has no upstream counterpart.
- `84f9312ca` IQ3_S VBMI: `iqk_gemm_iquants.cpp`.
- `de93b4c89` MXFP4 MoE stream fix: `iqk_gemm_legacy_quants.cpp`.
- `9bf648f92` IQ4_NL VNNI ZMM: `iqk_gemm_legacy_quants.cpp`.
- `62cdd4b57` Q6_K ZMM stream tune + FA_SPARSE_TOPK sort: `iqk_gemm_kquants.cpp`.
- `a025fe472` AVX-512 `quantize_row_q8_2_x4_h` + MXFP4 repack: IQK files (Q8_2_X4 is IQK-lineage).
- `f64bd577d` Q6_K VNNI multi-row: `iqk_gemm_kquants.cpp`.

### Depends on fork-only ops/features with no upstream anchor, 16
- `d8e3ccea4` query-tiled sparse prefill FA + QSA mask elision: fork `GGML_CPU_FA_SPARSE_TOPK` / QSA plumbing (`FA_SPARSE_TOPK` absent from `origin/master`; upstream QSA is a different fused op, `d454a204e`).
- `490ffc87c` MEAN_D1 + SOLO_EXT: `GGML_OP_MEAN_D1` and `ggml_cpu_node_is_solo` do not exist upstream.
- `ea2c4b40e` DS41 12-op SQRT_SOFTPLUS routing fusion + ROPE+CONCAT fusion: fork-only fusion machinery.
- `8aaa7cec8` GDN_SNAP_INPLACE default, MOE_TOPK_NORM: both fork-only (`GGML_OP_MOE_TOPK_NORM` absent upstream).
- `110c3c82c` ROUTER_BF16, CONV_STATE_FWD defaults: fork `ggml-c27r6-defaults.h`.
- `287980f87` `gdn-conv-l2-fuse.cpp`: new fork file and fork fusion.
- `83faf56d9` HC_FUSE/KV_PREV_FAST defaults + BF16 router widen: `ggml_vec_dot_bf16_f32_exact` is fork-only.
- `080508230` GDN NT-store, flat HC_FUSE V2.2, DS41 comp_k: `hc-fuse-cpu.cpp` fork-only.
- `ab8155573` Q38FN d64k QSA speedups: QSA fork ops and `qwen4exp.cpp` edits.
- `915344a3d` HC_FUSE V2.1 cache: fork-only file.
- `54977f209` DS41 two-segment mqa512 + TOPK default flip: mqa512 fork-only (the TOPK flip hunk is carried by candidate 3).
- `230d7fceb` HC_FUSE V2 plan cache: fork-only file.
- `d32344715` LSA-CPU decode_select capture: `llama-lsa-cpu.cpp` fork-only.
- `7fcbaf70f` DS41 mqa512_f16 + AVX-512 exp_ps: mqa512 fork-only.
- `a28c1d417` GDN 2-pass AVX-512, 8-ZMM LIGHTNING_INDEXER, mqa512 Q8_0 KV: GDN edits are interleaved with fork snapshot/spec-decode paths (`src_pk`, `par_d`, snap slots), though `GATED_DELTA_NET` and `LIGHTNING_INDEXER` exist upstream. Possibly the largest value in the set, but not a small PR; revisit after rebase.
- `1afd3892d` native LSA-CPU, GQA-12 sparse_topk, TOPK_SELECT: fork-only LSA and sparse paths. The recorded TOPK_SELECT A/B is a 0.52% non-result (`CLOSE6-TOPK-SELECT-Q38FN-48T.json`, `CLOSED_NO_GAIN_BELOW_1PCT`).

### Noise-level benefit or not isolated, 3
- `7500951f3` repack flat-slab D1/D5: its own message reports "Q38FN 48T d0 tg64 29.02->29.15 (+0.13 t/s...)" (+0.45%); `repack.cpp` structure also differs from upstream (`git grep -i slab origin/master` count 0).
- `a50990880` 4-row Q8_0 VNNI GEMV: receipt `/workspace/repos/epyc-inference-research/data/c26-campaign-20261130/S2-Q8-4ROW-ZMM-35B-24T-NODE1.json` (Qwen3.6-35B-A3B Q8_0, 24T node 1, 2 runs per arm): tg64 off `20.48, 22.55` vs on `21.48, 21.81`, mean `21.51` vs `21.65` (+0.6%, inside the 10% run-to-run spread). Needs fork `ggml_cpu_rowexact_batch` and rewires `mul_mat_one_chunk` and `mul_mat_id`.
- `8115645c1` 2-row Q8_0 GEMV (mode=3) + FA split-KV scratch: same dependencies as above, bundles an unrelated FA scratch sizing change, no receipt.

### Selected
- `9cb1c3d61` (slice: ARGSORT radix), `7a9293152` (TOP_K radix), plus the `quants.c` hunk of `93f975c87` (Q8_K). Other parts of `9cb1c3d61` are rejected: PAD fast path is largely duplicated by upstream `23f83e056` "optimize pad_f32 (#30526)" (row-parallel memset/memcpy, already in `origin/master:ops.cpp:8545-8614`; fork adds only column-chunk splitting for fewer rows than threads); parallel ARGMAX has no measured value and upstream's test explicitly avoids ties (`test-backend-ops.cpp:3215`); GDN_SNAP_INPLACE fix is fork-only.

### Reserve
- `87abdb232` AVX-512 tanh slice (see above). The rest of that commit (clamp via `get_rowcol_split`, `ggml_ssm_conv_rows_f32`, Inkling fusions) uses fork helpers.

## Not verified / limits

- No build, test or benchmark was run (read-only task). Every performance number above is a recorded receipt or commit-message claim; none was reproduced.
- Candidate 1: the 12.27 -> 1.96 us figure is quoted from a commit message with no stored receipt file. Whether the scalar reference in an upstream build is FMA-contracted (which decides whether bit-identity holds without the GCC attribute) was not checked.
- Candidate 2: I did not check whether upstream `test_argsort` data contains ties, and no argsort microbench or per-lever attribution exists.
- Candidate 3: arm definitions behind `A_w7b_ref` / `B_topk_ex2` are not in the JSON; the claim that B differs only by `GGML_CPU_TOPK_EXACT=2` comes from the handoff prose. Parity entries in that file are empty-input hashes. Whether Q38FN's sparse indexer path exists upstream (model support, not just `qwen4exp` arch code) was not checked.
- `git log origin/master --since=2026-07-16 -S<symbol>` finds only symbol-level duplicates; an upstream change in a different form (for example a restructured quantizer elsewhere) could be missed, particularly in files other than the ones searched (`arch/x86/quants.c`, `ops.cpp`, `vec.*`, `ggml-cpu.c`).
- The Q8_K function was not compared line by line against `ik_llama.cpp`; its provenance claim rests on the commit message and the absence of `iqk` symbols. Attribution review per the ledger rule is still open.
- AI provenance: the source commits carry `Co-Authored-By: Claude` trailers (`56fe8ef0a` names Claude Opus 5). Upstream needs `Assisted-by:` and the operator must be able to defend each line; this applies to all three.
- Out-of-set, noted for completeness: `9c891b455` (2026-11-23, CPU argmax first-maximum on ties) is a correctness fix of 4+/2- lines, but upstream treats ties as undefined (test uses unique values), so it was not ranked. Its test (`test-dtree-device-accept`) is fork-only.
- Era: candidate 1 microbench is 2026-09-07 (pre-reset). Candidates 2 and 3 receipts are 2026-12-02 (valid E22, `E22-cpu-membw-ddr5-5600-20261129`).
