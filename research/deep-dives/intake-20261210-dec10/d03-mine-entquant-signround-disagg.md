# D03 — MINE/dtANS-LLM, EntQuant (Float8@2bits), SignRoundV2, + intake-2467 re-encounter

- **lane_head**: `1447dcc2fd393ecb75dafaa9ee7c2ffd28703969`
- **Entries**: intake-3819 (https://arxiv.org/html/2611.09424v2), intake-3845 (https://arxiv.org/html/2601.22787v2), intake-3846 (https://arxiv.org/html/2512.04746v2); intake-2467 analysed here only (not in `entries[]`).
- **JSON**: `/mnt/raid0/llm/tmp/dive-20261210/wave1/d03.json` (14 anchors, all checked as exact substrings of the extracted texts by `d03-build/build.py`)
- **Bottom line**: none of the three changes the INF-80 serving stack. Lossless entropy coding only helps when weight bytes limit decode **and** there are spare ALU cycles. MI210 has about 0.4× the ALU headroom per memory bit of the cards where MINE wins, and Zen 5 cannot decode tANS fast enough. One cheap offline probe is proposed (D03-A1). For intake-2467, the useful question has already been answered by NEW-13 / C-L3.

## 1. Technical extraction

### MINE / dtANS-LLM (3819)
- **Codec**: a tANS variant. A table has M = 2^m entries, each a 32-bit word holding 8 bits of digit, 8 bits of base and 16 bits of payload. Supported M ∈ {256, 512, 1024, 4096}, so one table is **1 / 2 / 4 / 16 KiB of shared memory**. The ANS state is a single word. Each iteration takes 8 bits from the state and the rest from an uncompressed *companion* stream (0/1/2/4 bits). Each warp gets a 1 KiB `cp.async` chunk buffer. Base ≤ 2^8 limits the rate to ≥ 4 bits per symbol at M = 2^12 (dtANS); dtANS-LLM loses ≤ 0.006 bit per symbol from the base-255 cap.
- **Symbol packing**: int2 in quads, int3/int4/FP4 in pairs, BF16/FP8 singly (pairs if t² ≤ M). Rare values are escaped into a sparse correction stream: a 32-bit record holding a 16-bit value, 11-bit column, 1-bit last flag and 4-bit pause counter.
- **BF16**: only the exponent is entropy-coded. Sign and mantissa are stored as a plain byte (the DFloat11 approach), giving roughly 11 bpw, i.e. ~30% saved versus BF16.
- **Fused mvm**: one lane per row and 32 rows per warp. 64 products are accumulated in FP16 before flushing to FP32. Group scales are applied in an epilogue. Batch > 1 uses `dequant`, then GEMM (prefill reaches 94% of vLLM).
- **Per-tensor autotune**: codings (mode, s_c, M, FP8 layout) are enumerated per *launch* (qkv / gate-up / o / down). Pruning uses a cross-entropy lower bound. t (the number of symbols kept in the table) is tuned per section. Cold-cache latency comes from graph replays. The result is a size–latency Pareto front, and a multiple-choice-knapsack DP picks a point under the RAM budget. Tuning takes **14–262 min per checkpoint × GPU**. When MINE cannot win on a layer it falls back to vLLM kernels; on the RTX 5090 it often never selects its own kernels.
- **GGUF**: the authors dropped i-quants because they show no entropy headroom (they give no numbers). K-quants and Q8_0 were not looked at.

### EntQuant (3845)
- A rate–distortion objective: relative L1 reconstruction error + λ·‖W_q‖₁ as an entropy surrogate. Only per-output-channel scales are optimized, with L-BFGS and a straight-through estimator.
- Weights stay Float8 (or Int8) and are flattened then ANS-coded with nvCOMP. The 2.1 bpw figure is the **entropy rate**; the compute format is still FP8.
- Data-free: 70B compresses in under 10 minutes. Inference is 1.5–2× slower than BF16, about the same as NF4. MINE measures EntQuant's own engine as ≥ 3.52× slower than MINE.

### SignRoundV2 (3846)
- **DeltaLoss**: |first-order Taylor estimate of the loss increase from quantize–dequantize| (gradient × weight/activation deviation), computed from 16 samples × 256 tokens. A DP then assigns per-layer bits under a budget.
- **Bit-widths**: W2A16 G128/G64, mixed W2/W4G128 at 2.5 bits average, W3/W4 G128 baselines, mixed MXFP4/MXFP8 at 4.5 bits average (~1% gap).
- **Initialization**: a pre-tuning scale grid search (inspired by imatrix; t = 0.9, δ = 0.01 for W2) with a learnable α ∈ [0, 2].
- **Tuning**: signed-gradient rounding, 200 steps per block, lr 1/steps, batch 8, 128 × 2048 calibration. Loss filtering drops the top 0.1% of per-element losses.
- **Cost**: Llama2-70B takes 2.5 A100-GPU-h (6 h for the `Ours*` recipe).

## 2. Hardware Principles matrix (MI210 gfx90a / Zen 5)

| Principle | MI210 (CDNA2, wave64, 64 KB LDS/CU, no FP8/FP4, ~1.43 TB/s sustained) | Zen 5 9655 (AVX-512, 485–539 GB/s measured) |
|---|---|---|
| ALU:BW ratio (MINE's §6 metric, 3-operand ops per bandwidth bit) | 104 CU × 64 lanes × 1.7 GHz ≈ 11.3 T op/s ÷ (1.43 TB/s × 8) ≈ **0.99 op/bit**, vs 2.64 on the 4060 Ti (MINE 2.52×) and 2.21 on the 5090 (often falls back). **Speed win not expected.** | Not byte-bound today: the CPU weight path runs at about 43% of read BW (`cpu-decode-roofline-program.md:393`, cited in `ak-intake-20261121/2502.00922v1.md`) |
| Symbol-decode ceiling, 27B dense | ~10 ops/symbol × 27e9 symbols ≈ 24 ms/token of pure ALU, i.e. a ~41 tok/s ceiling before any FMA. Byte ceilings at 1.43 TB/s: Q8_0 ≈ 28.7 GB → ~50 tok/s; Q4_K_M ≈ 16.4 GB → ~87 tok/s. Entropy-coded decode would be **compute-bound** | Assuming ~1.5 G symbols/s per core, 48T gives ~72 G symbols/s → ≤ 2.7 tok/s for 27B. **DROP** |
| Table and buffer fit in LDS | A 16 KiB table plus a 1 KiB buffer per wave fits in 64 KB, but occupancy drops: at M = 4096 with 16 waves, 32 KiB is used | n/a (an L1-resident 16 KiB table is fine; the bottleneck is the serial state chain) |
| Lane/sync model | The code assumes 32-lane warps, `__shfl` and `cp.async`. A port needs 64-row tiles, DS_BPERMUTE/DPP and a manual global→LDS copy. Random table gathers across 64 lanes and 32 banks serialize to at least 2 passes | AVX-512 gathers allow 16 interleaved states, but the companion/escape streams branch |
| Float formats | No FP8: EntQuant's Float8 Marlin path does not exist; decode would go to FP16 for MFMA. BF16-exponent coding is format-agnostic | Not relevant |
| Bytes vs our stack | Lossless BF16 ≈ 11 bpw is **larger than Q8_0 (8.5)**, Q4_K_M (~4.85) and IQ4_XS (4.25). It frees VRAM only against a BF16 baseline we do not serve on hot paths | Same |

**VRAM comparison** (the question raised in the task): the ~30% that lossless BF16 saves is dominated by moving to Q8_0 (−47% versus BF16, near-lossless and our KLD reference). Q4_K_M / IQ4_XS free more VRAM, and INF-59 KV compaction targets the KV side that weight coding does not touch. `LLAMA_PLE_PINNED` is not referenced in this lane's handoffs, so I did not compare against it. The only way MINE-style coding adds value is **lossless Q8_0 at roughly Q6_K bytes**, if Q8_0 codes turn out to have ≥ 1.5 bpw of entropy headroom. That is unmeasured; D03-A1 measures it.

## 3. Claim verification table

| Entry | # | Claim | Anchor (verbatim, abridged) | Verdict |
|---|---|---|---|---|
| 3819 | 0 | Per-tensor, per-GPU autotune onto a size–latency Pareto front | "We auto-tune these parameters for each tensor and GPU…" | Holds |
| 3819 | 1 | 2.52× / 1.48× at 2.24 / 3.43 bpw on EntQuant 2.1-bit | "speedups of 2.52 × … 1.48 ×…" | Qualified: one model, NVIDIA CC ≥ 8.9 only, baseline varies by checkpoint |
| 3819 | 2 | BF16: exponent coded only | "only encoding the exponent and storing sign and mantissa as a plain byte" | Holds |
| 3819 | 3 | M ∈ {2^8..2^12} with 0/1/2/4 companion bits | "with 0, 1, 2, and 4 companion bits…" | Holds |
| 3819 | 4 | GGUF i-quants have no entropy headroom | "did not exhibit any entropy headroom" | Qualified: no numbers given; K-quants and Q8_0 untested |
| 3845 | 0 | FP8/Int8 kept; values optimized for entropy | "maintain a higher-precision representation…" | Holds |
| 3845 | 1 | L1 norm as an entropy proxy | "-norm as a differentiable proxy for entropy" | Qualified: a surrogate, not exact entropy minimization |
| 3845 | 2 | 70B in under 10 minutes | "compressing a 70B parameter model in less than 10 minutes" | Holds |
| 3845 | 3 | 1.5–2× slower than BF16 | "only 1.5–2 × slower than the BFloat16 baseline" | Qualified: nvCOMP/NVIDIA; MINE measures it as ≥ 3.52× slower |
| 3846 | 0 | DP layer-wise bit allocation | "employs dynamic programming…" | Holds |
| 3846 | 1 | imatrix-inspired pre-tuning scale search | "inspired by the importance matrix in llama.cpp" | Holds; not novel for us |
| 3846 | 2 | Top-0.1% loss filtering | "k is set to 0.1% of the total number of elements" | Holds |
| 3846 | 3 | 2.5 h (6 h `Ours*`) for 70B | "our method requires 2.5 hours, and 6 hours…" | Qualified: A100 timings |
| 3846 | 4 | ~1% gap at 4.5 bits (MXFP); 2-bit gains | "narrowing the gap to ∼ 1% at an average of 4.5 bits" | Qualified: MXFP needs hardware gfx90a lacks |

## 4. SignRoundV2 versus our INF-80 stack
We serve ISTA-DASLab GSQ-RCO IQ3_S/IQ3_XXS (pre-built; KLD gated against Q8_0), Q4_K_M and UD-IQ4_XS. The paper's pre-tuning scale search re-derives llama.cpp's imatrix-weighted scale search. Signed-gradient rounding is AutoRound V1, already a baseline in MINE's tables. **The only net-new piece is DeltaLoss-driven per-layer bit allocation.** The paper gives no GGUF export and no KLD, so nothing is directly comparable to our gate. Running it would need block-wise backprop on 27B (fits MI210 64 GB in principle, unbenchmarked on ROCm) and multi-hour runs. Verdict: **monitor**; reopen only under the D03-A2 condition.

## 5. intake-2467 (Disaggregated Quantization) re-encounter: hardware-principle check
- The paper's speed claim depends on **NVFP4 tensor cores for prefill**. gfx90a has only FP16/BF16/INT8 MFMA, so no FP4 prefill speedup can be reproduced. On MI210, prefill throughput from Q8_0 (INT8 dot / MMQ) versus a low-bit set is set by the dequant + MFMA path, not by weight bytes.
- What *does* carry over is the **quality** mechanism: prefill (and therefore KV) with higher-precision weights, decode with low-bit weights over the same KV. **That has already been emulated**: NEW-13 (CPU, `llama_state_seq` KV copy, UD-IQ4_XS prefill → GSQ IQ3_XXS decode) PASSED, recovering 28% of the KLD gap (R 0.28 [0.25, 0.32]). However, IQ3_XXS decode was ~28% *slower* (15.8 vs 22 tok/s), which led to C-L3 / C-L3-Q38FN (now closed).
- **MI210 variant**: keeping both sets resident (27B Q8_0 28.7 GB + IQ3_S 10.6 GiB ≈ 40 GB) leaves ~24 GB for KV on 64 GB. That is feasible. The MI210 leg of ISTA-GSQ-RCO-IQ3XXS-KLD-SPEED-1, however, already dropped dense IQ3_XXS MMVQ work, so the decode leg has no speed advantage over Q4_K_M. **No new row.**

## 6. Derived-actionables ledger

| ID | Source | Disposition | Task | Stop rule |
|---|---|---|---|---|
| D03-A1 | 3819, 3845 | proposed (non-inference, CPU, offline) | Histogram the empirical entropy of quant codes per tensor in the served 27B Q8_0 and Q4_K_M (+ UD-IQ4_XS / GSQ IQ3_S) GGUFs, using `nice -n 19 taskset -c 20-23` and no model load | After one Q8_0 + one Q4_K_M: if Q8_0 headroom is < 1.5 bpw, DROP the lossless-weight lane permanently |
| D03-A2 | 3846 | monitor-only | Reopen only if a DeltaLoss-derived `--tensor-type` map beats UD / GSQ-RCO KLD at equal bytes | n/a |
| D03-A3 | 2467 | no-new-row | MI210 disaggregated emulation reduces to NEW-13 / C-L3 (done) | n/a |

## 7. Dive-surfaced sources
- D03-S1 — github.com/merantix-momentum/entquant (CUDA/nvCOMP; not read)
- D03-S2 — hipANS (Yang, Gu, Tao 2024; cited in 3845): the only AMD ANS decoder either paper names; relevant only if D03-A1 finds headroom (not read)
- D03-S3 — ZipServ, ASPLOS'26 (cited in 3819): closest BF16 lossless competitor, 0.88× / 0.72× MINE throughput (not read)
- D03-S4 — github.com/intel/auto-round (SignRoundV2 code; not read)
No new intake IDs were minted.

## 8. Corrections
- **Claim corrections**: listed per entry in the JSON (3819 #1 and #4; 3845 #1 and #3; 3846 #3 and #4).
- **Dive corrections**:
  - The task's framing that lossless BF16 saves ~30% VRAM is correct but irrelevant: ~11 bpw is larger than Q8_0.
  - MINE is CUDA-only, with no HIP port.
  - EntQuant's "2 bits" is an entropy rate over FP8, which gfx90a lacks.
  - SignRoundV2 reports no GGUF output and no KLD.

Artifact audit: clean. The texts read were the three extracted arXiv HTML files and the two manifests. The only writes were this report, `wave1/d03.json` and the builder script at `/mnt/raid0/llm/tmp/dive-20261210/d03-build/build.py`. Nothing under `/workspace` was read. No git stash, commit or push.
