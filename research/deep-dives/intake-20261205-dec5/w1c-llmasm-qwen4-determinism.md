# W1-C — llm.asm ea7512b (Qwen4 MTP split-K on SM86) and PR #134 (one float step per Q8_0/Q4 block)

Lane head `d6f22d3`. JSON: `/mnt/raid0/llm/tmp/dive-dec05-2026/wave1_shards/wave1c.json`.
Sources read in full: `intake-3516_llmasm_commit_ea7512b_patch`, `intake-3516_llmasm_root_readme`,
`intake-3517_llmasm_pr134_api`, `intake-3517_llmasm_pr134_patch`. Clone `llm.asm @ 22f9298` (= #134 merge).
In-house code read only, never modified: production `llama.cpp @ 32a68f0` (v11, FROZEN), plus `llama.cpp-experimental @ 0db32c06e` for comparison.
Anchor script: `/mnt/raid0/llm/tmp/dive-w1c/anchors_w1c.py`. JSON builder: `build_w1c_json.py` in the same directory.

## Verdicts

| Entry | Verdict | Change from Stage 1 |
|---|---|---|
| intake-3516 (ea7512b + README) | **knowledge_only**, relevance low | Down from worth_investigating / medium. The lever is already in our HIP flash attention (FA), and the extra-split variant we tried measured negative. |
| intake-3517 (PR #134) | **adopt_patterns, narrowed**: take over the rule that the reduction order must not depend on thread count (nth), and apply it to CPU split-KV FA. Do not port the A5 kernel. | Novelty down from medium to low. The PR's causal claim about thread-count invariance is overturned. |

## Hard judgment on #134

**Why the output does not change with thread count.** The reason is neither the per-block integer sum nor the integer-to-float step.
- `shared/threads.asm:225-246 @ 22f9298` gives each thread a deterministic, ceiling-balanced row slice `[r0,r1)`. One thread computes each row's whole dot product.
- The comment at `shared/matmul.asm:657` sits outside every diff hunk, so it was already there before #134. It reads: "100% bit-for-bit identical per row for ANY partitioning (1T..64T)".
- So thread-count invariance came from partitioning work by whole rows, and it already held before #134.
- Both integer-to-float conversions are exact:
  - old: each lane sums 4 products, |lane| ≤ 4·128·127 = 65,024;
  - new: |T_b| ≤ 32·128·127 = 520,192;
  - both are below 2^24, so neither conversion rounds.

**Old vs new code (Q8_0, AVX2).**
- **Old** (`INT8_1ROW_4BLK` + `ROWDOT_F16`, `matmul.asm:358-551`, still compiled for AVX1 builds):
  1. Per block, `vpmaddwd` gives 8 int32 lanes.
  2. `vcvtdq2ps` converts them to float.
  3. `vfmadd231ps` adds them lane-wise into `ymm[b mod 4]`, using a broadcast `fl(ws·xs)`. That is 8 rounded FMAs per block.
  4. Final reduction: `(y0+y1)+(y2+y3)`, `vhaddps`×2, then extract and add.
- **New** (`A5_BLK`/`ROWDOT_A5`, `matmul.asm:571-637`; Q4_0 at `:946-990`; Q4_K at `:1070-1131`):
  1. For 4 blocks, 3× `vphaddd` plus `vpaddd` give `[T0..T3]` in int32.
  2. One `vcvtdq2ps`, then one `vfmadd231ps` into F0..F3.
  3. Tail blocks go into `t` in order.
  4. Output is `((F0+F1)+(F2+F3))+t`.
- Old and new are each one fixed sequence per row. Nothing in the old code was nondeterministic.

**What #134 actually buys.**
1. Rounded FP additions per block drop from 8 to 1. The author reports mean error 12–20% lower against f64.
2. A canonical per-row sequence that does not depend on SIMD width, so the announced VNNI kernels and other-ISA ports can produce byte-identical output. Even this "on any machine" claim only covers the AVX2 build:
   - the A5 block is inside `%if !AVX1` (`matmul.asm:553-647`);
   - AVX1, `matmul_sse2.asm` and `FAST_Q8=0` builds still produce other bytes;
   - the referenced `docs/VERIFICATION.md` does not exist upstream.

**Bit-exact against what.** It is invariant across thread counts, and across CPUs running the same AVX2 path. It is **not** bit-exact against f64. A scalar reference that implements A5 with `fmaf` should match, but no such reference exists in this repo, so that is unverified.

**Cost.** Best of 3, Qwen3-0.6B Q8_0:

| Host / threads | Prompt change | Decode change |
|---|---|---|
| Zen 2, 8T | −5.0% | −1.0% |
| Zen 2, 16T | +0.6% | +1.3% |
| Zen 4, 8T | −4.2% | +0.1% |
| Zen 4, 16T | +9.8% | +2.3% |
| Sapphire Rapids, 8T | −2.5% | −2.3% |
| Sapphire Rapids, 16T | +17.8% | +1.9% |

- These numbers are inside plausible noise; a one-rounding change gives no mechanism for the +17.8%.
- llama.cpp b12855 is faster than the fork in every cell (for example, Zen 4 16T: prompt 962 vs 472, decode 95.3 vs 81.7).

## EPYC mapping (production `32a68f0`, read-only)

**ggml's x86 Q8_0/Q4_0 vec_dot is the *old* llm.asm pattern.**
- It uses one 8-lane accumulator, 8 lane-FMAs per block, then `hsum_float_8`:
  - AVX2 path: `ggml-cpu/arch/x86/quants.c:1613-1630`;
  - in-house AVX-512 VNNI path: `:1574-1612`, two blocks per zmm `dpbusd` but still one `__m256` accumulator in block order;
  - `hsum_float_8`: `:43-49`.
- `dpbusd` and `maddubs`+`madd` produce the same lane sums (4 consecutive bytes each).

**mul_mat already gives the same output at any thread count.**
- `ggml-cpu.c:1976-1999` splits the output rows and columns into chunks, and each dot product is computed whole. This is the same structure as llm.asm.
- **Hidden coupling:**
  - Production sets Q8_0 `nrows = 2` on AVX2 (`ggml-cpu.c:319-320`).
  - The 2×2 `nrc=2` kernel (`quants.c:1508-1566`) versus `nrc=1` is chosen by chunk parity (`ggml-cpu.c:1993-1998`), and chunk parity depends on nth.
  - Reading the code, both variants run the same sequence for each (row, column) pair, so the invariance holds by coincidence, not by contract.
- tinyBLAS Q0 (n ≥ 2; `llamafile/sgemm.cpp:4231`, `:2190`) uses the same per-block FMA and an equivalent hsum order. So by code reading, Q8_0 output should also not change with batch size.
- One candidate batch-variance source, not verified: the repack path sends the first `nrows - nrows%4` rows to gemm and the rest to gemv (`repack.cpp:4267-4269`).

**Where thread-count non-invariance actually comes from: CPU FA split-KV.**
- It is default ON (`ops.cpp:14024-14036`) for decode rows and verify rows up to `GGML_CPU_FA_SPLIT_KV_MAX_N`, with F16/F32 KV and `nek1 ≥ 512`.
- Chunk size is `ceil(kv_active/nth)` (`ops.cpp:14105`), and the code's own comment says "deterministic for a fixed nth" (`ops.cpp:14020`).
- Consequence: an INF-70 bit-exact receipt made at 48T does not reproduce at 24T or 96T.
- Not read: IQK FA multi-stream.
- **Fix principle** (the same idea as llm.asm's fixed 8 stripes): fix the chunk count independently of nth. For example, 192 chunks divides evenly by 24, 48 and 96, so there is no load imbalance on any of our lane widths.

## ea7512b: does it transfer to Qwen4 attention on gfx90a?

Confirmed by reading the diff:
- The `.fa_attn_dec` gate changed from `batch==1 && position>=1024` to `batch<=4 && position>=512`, with `grid_y = batch`.
- The stripe kernels index heads as `bh = b·nhead + q_h`.
- The split is a fixed `grid_z=8` (8 KV stripes), and the stripe buffers reuse the V-projection arena (2.16 MiB).
- The verify graph is re-baked when the position crosses 512.

Also in the commit but not listed by Stage 1:
- the draft re-bake threshold dropped from 1024 to 512;
- the Q5_K/Q6_K b4 gates dropped to n ≥ 256;
- BF16 HMMA now starts at batch ≥ 2 instead of 16.

**Transfer to MI210: already covered.**
- Our HIP vec FA splits KV across `parallel_blocks`, which is derived from occupancy (`fattn-common.cuh:1517-1555`), and merges with `flash_attn_combine_results` (`:1302`). Small batches use the CDNA D=256 path (`fattn.cu:768-775`).
- Splitting beyond that was measured negative in-house: `GGML_HIP_FA_VEC_LONGCTX_PB` is default OFF because PB=4 cut FA bandwidth 95→85 GB/s and decode −7 to −10% at d ≥ 32k (`fattn-common.cuh:1586`).
- LDS is not the constraint: a D=256 fp32 partial is 1 KB per wave, against 64 KB of LDS.
- Magic-bias integer-to-float exists to avoid SM86's XU pipe; this dive found no gfx90a analogue (not measured).

## Principle × hardware

| Principle | MI210 gfx90a | EPYC Zen 5 | Port cost / value |
|---|---|---|---|
| Fold batch into head index; split KV a fixed number of ways for small verify batches | Already in HIP vec FA (`parallel_blocks` + combine); extra split measured −7 to −10% at ≥32k | CPU split-KV already takes verify rows up to MAX_N | 0 / ~0 |
| Fixed split count, independent of how many workers run it | `parallel_blocks` depends on occupancy, but is fixed per device; fine for one GPU | **The useful lesson**: chunk count independent of nth makes receipts portable across 24/48/96T | Small / medium |
| One rounding per quant block (A5) | n/a (CPU kernel) | Portable (`dpbusd` + horizontal int add); decode is bandwidth-bound, so no speed gain; changes all logits | Medium / low |
| One shared row-dot for 1-token and batched kernels (batch invariance) | n/a | Holds by coincidence today across nrc=1, nrc=2 and tinyBLAS; pin it with a test | Small / medium |
| Magic-bias int→float (avoids SM86 XU) | No analogous pipe found (unmeasured) | n/a | — / ~0 |
| Static-graph re-bake at a context threshold | Relevant only to HIP-graph capture per shape | n/a | low |

## Operator-claim checks

| Claim | Status | Evidence |
|---|---|---|
| UEFI Ring-0 NASM + 26,641 SM86 SASS slots | CONFIRMED (author self-audit) | README |
| Qwen4-35B-A3B UD-IQ4_XS + 11 GiB PLE via EFI block I/O | CONFIRMED | README |
| 145–150 tok/s, peak 153.5, MTP K=1 | CONFIRMED (author; no n) | README; commit "146.0-151.4 tok/s (peak 153.5)" |
| 64K FP16 KV in 22,398/24,576 MiB | CONFIRMED | README |
| 134.8 tok/s at 12.2K | PARTIAL | README only; higher than the 121.7 @ 11.3K in the same cell, with no explanation |
| ea7512b 79.8 @ 10.1K → 121.7 @ 11.3K (+52.5%) | PARTIAL | Arithmetic is right (1.525×). **Not like-for-like:** different contexts (biased against the after-arm), single runs, four changes bundled, no ablation |
| #134 merged 2026-12-05 | CONFIRMED | `merged_at 2026-12-05T06:29:05Z` |
| #134 converts each block's integer sum once into one of 4 FP32 accumulators | CONFIRMED | `matmul.asm:571-637` |
| "…so byte-identical at any thread count" | **OVERTURNED** (causal) | Invariance predates #134: `threads.asm:225-246`, `matmul.asm:657` |

## Per-claim verdicts

| Entry | # | Claim (short) | Status |
|---|---|---|---|
| 3516 | 0 | Stripes for batch 1–4; verify re-bake at ≥512 | CONFIRMED |
| 3516 | 1 | Batch-2 GEMV; BF16 HMMA from batch ≥ 2 | CONFIRMED |
| 3516 | 2 | Magic-bias int→float; batch-issued loads | CONFIRMED |
| 3516 | 3 | 79.8 → 121.7 (+52.5%) | PARTIAL |
| 3516 | 4 | 146.0–151.4 tok/s, peak 153.5 | CONFIRMED |
| 3516 | 5 | README 145–150 tok/s, peak 153.5 | CONFIRMED |
| 3516 | 6 | 64K KV in 22,398 MiB | CONFIRMED |
| 3516 | 7 | 134.8 @ 12.2K | PARTIAL |
| 3516 | 8 | 26,641 SASS slots | CONFIRMED |
| 3516 | 9 | 11 GiB PLE via EFI block I/O | CONFIRMED |
| 3516 | 10 | Rig 2: 120.8 @ 10K, 113.1 @ 20K | CONFIRMED |
| 3517 | 0 | One int→float + one FMA per block | CONFIRMED |
| 3517 | 1 | 8 → 1 roundings per block | CONFIRMED |
| 3517 | 2 | Same md5 at -t 1/8/16 on 3 CPUs | PARTIAL (held before #134 too) |
| 3517 | 3 | 12–20% lower mean error | CONFIRMED (author-only) |
| 3517 | 4 | Mixed speed (407 → 390) | CONFIRMED |
| 3517 | 5 | Slower than llama.cpp b12855 | CONFIRMED |
| 3517 | 6 | Goldens pass; last bits change | CONFIRMED |
| 3517 | 7 | "Same bytes … on any machine" | **OVERTURNED** (AVX2 build only) |
| 3517 | 8 | VNNI follow-up 1.5–2.6× prompt | CONFIRMED (author fork) |
| 3517 | 9 | Merged 2026-12-05 | CONFIRMED |

## Derived actionables

| ID | Action | Disposition | Owner |
|---|---|---|---|
| D5-W1C-01 | Make CPU FA split-KV independent of nth: fixed chunk count (e.g. 192) merged in chunk order. Gates: (1) md5 identical at 24/48/96T on Q38FN d32k np1 and MTP D4; (2) `test-fa-rowexact`; (3) decode within −1% (ABBA, n ≥ 3) | immediate | `cpu-decode-roofline-program.md#track-cpu-decode-roofline-program` |
| D5-W1C-02 | Unit test pinning bitwise equality of the Q8_0 nrc=1 AVX-512, nrc=2 and tinyBLAS variants, plus a mul_mat thread sweep (FA split-KV off) | immediate | same |
| D5-W1C-03 | Do not port A5 to ggml-cpu (accuracy-only gain, and it forces a re-baseline of every receipt) | knowledge_only | same |
| D5-W1C-04 | No MI210 port of ea7512b stripes; already covered, and the extra split measured negative | knowledge_only | `speculative-decoding.md#track-speculative-decoding-mtp-refresh` |
| D5-W1C-05 | Watch the follow-up VNNI PR; re-read only if it beats llama.cpp on the same host | monitor | `cpu-decode-roofline-program.md#track-cpu-prefill-compute-large-models` |

## Dive-surfaced sources

| Source | Settles | Bears on | Recommend |
|---|---|---|---|
| arXiv 2609.38981 "Vosti: Specifying, Implementing, and Verifying Deterministic LLM Inference" (seen only as a search-result title) | Whether a published determinism spec covers split-KV reduction order and thread-count invariance | intake-3517 | ingest-and-dive |
| github.com/jpr5/llm.asm (the contributor's TIE fork) | Where the A5 spec `docs/VERIFICATION.md` lives; whether the VNNI kernels give identical bytes | intake-3517 | decline (revisit under D5-W1C-05) |

Adversarial pass: 2 web searches. Neither found an independent replication of the Qwen4/RTX 3090 numbers; the only hits were aggregator restatements. Nothing specific to llama.cpp CPU thread-count invariance turned up.
No scratch figures were produced.

Artifact audit: clean
