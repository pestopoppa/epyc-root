# d04 — SealKV and Jet-QSparse

- **Intake IDs:** intake-3687, intake-3688, intake-3689, intake-3690
- **Sources:** https://arxiv.org/abs/2612.02036v1 · https://arxiv.org/abs/2611.01022v1 · https://jet-ai-projects.github.io/Jet-QSparse · https://github.com/jet-ai-projects/Jet-QSparse
- **lane_head:** `204d5bb540ca46a5484b8304b159790418ef9de5`
- **Date:** 2026-12-08
- **Read scope:** the four pre-fetched texts. For intake-3690 only the GitHub landing page and README were available; no source file or commit SHA was read. Local llama.cpp read-only at `32a68f07a` (v11). The W36 candidate `db4588bf2` was not read.

## Framing questions

1. **What decision could change?** Whether KV quantization work moves past Hadamard + `q4_0`/`q4_1` (NEW-15), and whether INF-59 should build a training-free block-sparse decode path.
2. **What transfers to MI210 / Zen 5?** A block-local per-channel offset (SealKV), and a keys-only scan that selects whole 128-token blocks (Jet-QSparse). Neither the H100 lookup layout nor the Blackwell FP4 scan transfers as written.
3. **What could overturn the headlines?** Both speedups are large-batch results. At batch 1, SealKV is slower than BF16 and Jet-QSparse is about break-even.

## Verification

### intake-3687 SealKV

| Claim | Verdict | Locator and evidence |
|---|---|---|
| Blocks are coded once, after all their tokens arrive; the newest token never waits | PARTIAL | §3.1, Alg. 1. The served backend (App. H) codes **one position per step** (`t = N−226`) against the completed block's mean, recomputing the mean record each step. Stored bytes are stated identical to whole-block sealing. |
| A per-channel offset survives rotation; subtracting a block mean removes it | CONFIRMED | §2.2; App. E.4: 16-token means remove 71% of K energy and 26% of V energy, against 48% / 9.5% for one sequence-wide mean. BMS is applied **in the rotated basis**, after RHT (linear, so the order is a layout choice). The task wording "subtraction before rotation" is not what the paper does. |
| L=16→10 costs 0.14 effective bits for 64× less search | CONFIRMED | §2.1, Table 1 (3.93 → 3.79 on a Gaussian source). |
| The trellis is the main quality source | OVERTURNED (as a reading) | App. E.2, 4-bit cumulative KL as % of INT: sink 48.0 → +BMS 35.6–38.7 → +RHT 7.2–7.7 → +CPTC 4.9–5.1. CPTC is about 1.5× over scalar INT at matched rate. Table 20: without rotation, CPTC is **worse** than INT at 4-bit (30.66 vs 12.06). |
| 2.81× / 3.44× BF16 decode at 64K | PARTIAL | §4.7, Table 14. These are peak-over-batch ratios where BF16 runs out of KV memory. Same batch is about 1.45–1.7×. Batch 1 is 0.78–0.93×; the 32K kernel at batch 1 is 0.68×. |
| 6.6× memory at K2V2 | PARTIAL | App. H.3: sealed region only. Whole cache is 4.35× at 4K, 5.87× at 16K, 6.44× at 64K. |
| Effectively lossless at ≥3 bits | PARTIAL | Tables 3, 7. Holds on six-task means. At 64K, variable tracking drops 87.8 → 85.0 (K4V4). τ²-airline K4V2 is 38.0 vs 43.0 (not significant). |
| Decode is issue-bound, not bandwidth-bound | CONFIRMED | App. H.1: 68% of HBM peak, 768 of about 1,314 instructions per stage are table lookups. |
| Calibration-free, reproducible | PARTIAL | Calibration-free confirmed. Code is "released upon publication", so nothing is runnable now. |

### intake-3688 / 3689 Jet-QSparse paper and page

| Claim | Verdict | Locator and evidence |
|---|---|---|
| Dense FP4 key scan, then sparse FP16 PV with FP32 accumulation over 128-token blocks | CONFIRMED | §3.2–3.4. |
| One block list per KV head; N=32/64/128; current block forced | CONFIRMED | §3.3. Rank by max mass over the query-head group, 16-step bisection: the count is exact, the ranking approximate. |
| Calibrated key centering plus ≤2 BF16 pages repair quantization error | PARTIAL | Table 2 and §4.4: the BF16 pages move AIME25 (Lightning −2.33 → +0.66). Centering adds **no detected** reasoning or coding gain over two pages. |
| 128 blocks: no detected loss on 4 models × 5 benchmarks | CONFIRMED (not equivalence) | §4.1–4.2. MDD80 at N=64 reaches 8.58 points on Terminal-Bench. N=64 was chosen after seeing all configurations; fixes were tuned on the same problems (App. A). |
| 1.94× decode (Qwen3.8-27B, 128K, batch 16) | CONFIRMED, narrow | §4.3. Dense NVFP4 alone gives about 1.5×; selection adds about 1.33× (at 252K). Batch 1 is 0.95–1.14×. 1K prompt + 16K output at batch 64 is 0.97–1.08×. |
| Aggressive sparsity breaks aggregation, not retrieval, and causes non-termination | PARTIAL | §4.4, Fig. 7. **Precursor engine.** Common-word falls up to 19.8 / 18.5 points while needles hold. Qwen3.6 tight caps: 17.3% unfinished vs 3.6%. Nano mostly fails **inside finished** episodes, so non-termination is model-dependent. "Unfinished" includes time/context limits and abnormal exits, not only loops. |
| Positive final-engine RULER aggregates mean no long-context loss | OVERTURNED | §4.4: FP8 prefill costs Qwen3.8 10.1–14.2 points on 256K variable tracking; output caps make the aggregate look positive. |

### intake-3690 repo (README only)

| Claim | Verdict | Locator and evidence |
|---|---|---|
| Apache-2.0 kernel package (Triton + CuTe) with a float64 reference | CONFIRMED (README) | README, Project Structure, License. |
| Runs outside Blackwell | OVERTURNED | Hardware Requirements: E2M1 conversion needs Blackwell; CuTe needs SM100. |
| Paper accuracy is reproducible from the release | OVERTURNED | README: the original calibration files are unpublished. |
| Selector contract has silent edges | CONFIRMED (README) | A too-small `max_live_blocks` silently drops live blocks; the table budget excludes blocks below `2^-select_iters` mass even at `tau=0`. |

## Hardware and local grounding

### Current local state

- **NEW-15 is closed** (progress entry 2026-12-08T03:41Z, `epyc-inference-research@559f98dca`; Qwen3-4B Q8_0, `4db1a4c14`, CPU 22T, 64 chunks). Rotation cuts KLD 47–55%. `q4_1` still beats `q4_0` (−15.0% K-only, −21.8% K+V) at +11.1% KV bytes, −1.8..−5.7% `tg64` and −9.4..−21.7% `pp512`.
- G3 (G) found quantized KV flat on paired GSM8K, 128 questions (`quantization-and-low-bit.md`).
- Rotation applies only to quantized KV with head dim divisible by 64 (`src/llama-kv-cache.cpp:516-531` @32a68f0).
- A **static, offline** per-channel K mean already exists, opt-in (`src/llama-kvq-kmean.h` @32a68f0). It simulated −41% KL, then **regressed live PPL** on 27B (`WAVE9B-FINAL-GATE-AND-KVQ-KMEAN-TRUE-PPL-MI210.json`), so it stayed off.
- SealKV's KL values (Qwen3-8B, WikiText-2, its own protocol) are not comparable with ours.

### SealKV on MI210 (gfx90a)

- **The H100 table layout does not fit.** App. H.1 replicates the 1,024-entry table per lane at `base + 128·i + 4·λ`. That is 128 KiB for 32 lanes, twice the 64 KB LDS, before any staging buffers.
- Two alternatives, both unmeasured: (a) one shared 2 KiB BF16 table in LDS, with bank conflicts on data-dependent indices; (b) CPTC's arithmetic form (two 16-bit multiplies, add, mirror, 64-entry table, App. F), which costs more VALU per value.
- **VGPR arithmetic estimate**, 32 tokens × 128 dims per wave64: 4-bit codes take 8 VGPRs per lane and the 16-bit reconstruction 32 per tensor. In-register decode into MFMA operands is plausible by size. The cost is VALU issue, which already bound the paper's kernel.
- Local precedent: Q4_0 MFMA has a zero-extra-LDS path (`ggml/src/ggml-cuda/fattn-mma-q4-cdna.cu:1-8` @32a68f0). An earlier q4 gather-attention attempt closed futile at about 2× the byte floor (`autokernel-loop.md`, `5141da459`). A trellis decode is heavier than q4 dequant.
- **Verdict:** decline the CPTC decode kernel on MI210 for now. Extract BMS.

### SealKV on Zen 5

- **Decode (inference, unmeasured):** AVX-512 can hold the 64-entry table as BF16 in two ZMM registers and index it with `vpermi2w`, after `vpmullw`/shift/mirror and a sign XOR. This avoids the memory lookup that limits the H100, then feeds `vdpbf16ps`.
- **Encode:** L=10 costs 1,024 transitions per value. For Qwen3-8B geometry (36 layers × 8 KV heads × K,V × 128) that is about 75.5M transitions per generated token. It must be benchmarked before any decode work; it competes with a bandwidth-bound decode for cores.

### Block-mean subtraction for ggml

- `q4_1` stores an offset per 32-channel group **within one token**. BMS removes an offset per channel **across tokens**. They are orthogonal axes, so NEW-15 does not settle BMS.
- The K mean needs a per-block logit term `q·μ_j`. Unlike the static mean, it is not softmax-invariant. The V mean needs one rank-1 update per block weighted by block mass. Both are FA kernel changes.
- llama.cpp complications: multi-stream or non-contiguous cells, and speculative rollback into a sealed block. A recent BF16/F16 window avoids the latter. Any token-axis statistic must pass `KVQ-CAUSAL-LEAK-GATE-1`.
- **Cheap probe:** extend `kvq_kmean_sim.py` with 16-token block means on K and V, over `q4_0` and `q4_1`, rotation on. V dumps are needed, and the earlier raw dump was reclaimed. Then require **live** KLD against the A/A floor, because the static-mean simulation did not transfer.

### Jet-QSparse on MI210

- No FP4 MFMA. The scan would dequantize `q4_0`/`q4_1` to F16/BF16 for every key, then regather selected keys.
- Bytes are close: a d=256 row is 144 B in `q4_0`, 160 B in `q4_1`, 148 B in NVFP4. The read model `½ + κ` (relative to dense low-bit) therefore roughly carries over; native-FP4 compute speed does not.
- At 32K with N=64, κ is 25% (read ratio 0.75). At 128K it is 6.25% (0.56). At short context the paper measures κ=0.72, meaning **more** traffic than dense.

### Jet-QSparse against QSA (W35E-F / W36)

- QSA selects blocks with a **trained** indexer key per block (`src/models/qwen4exp.cpp:685` @32a68f0). Replacing it with a mass scan changes model semantics.
- W35E and W35F both **dropped**. W36B+C2 passed the long-context KLD gate; W36C was excluded (`progress/2026-12/2026-12-07-s1.md`, Wrap-Ups #182 onward).
- The local fused QSA kernel handles D=256 with F16 or Q8_0 K/V (`ggml/src/ggml-cuda/qsa-sparse.cu:102-165, 462-466` @32a68f0). It already packs GQA heads over each gathered row.
- **Verdict:** no change to QSA kernels from this source.

### Jet-QSparse on Zen 5 and INF-59

- Low-bit K scan maps to the existing `vec_dot` path (VNNI integer dot), with no FP4 requirement.
- `ggml_cpu_try_flash_attn_ext_sparse_topk` (`ggml/src/ggml-cpu/ops.cpp:12909` @32a68f0) consumes an index list, capped at 16,384 (`:12678`), which equals 128 blocks × 128.
- **Not drop-in:** the list is per query token and shared by all heads (`:12950`). Jet-QSparse needs one list per KV head, plus a new selector op.
- CPU q4 KV at 32k was NO-GO on 35B-A3B (`CDR-A3B-Q4KV-32K`), so measure the attention share before building.
- Transferable now, at no kernel cost: INF-59 sparse-attention quality gates (`LSA-QUALITY-32K-REHAB`) should include an aggregation task (common-word or variable tracking) and an unfinished-episode rate, not needle retrieval alone.

## Derived Actionables Ledger

| Actionable ID | Source | Owning Handoff | Proposed Task / Probe / Decline | Hardware Target |
|---|---|---|---|---|
| A-D04-1 | intake-3687 | quantization-and-low-bit (NEW-15 follow-on) | Probe: offline 16-token block-mean (K, V) arm over rotated `q4_0`/`q4_1`; advance only if simulated KL drops ≥20% beyond `q4_1`, then require live KLD | Zen 5 sim; then MI210 + Zen 5 |
| A-D04-2 | intake-3687 | quantization-and-low-bit | Decline CPTC trellis kernel on MI210 (table layout does not fit LDS, no released code, slower than BF16 at batch 1) | MI210 |
| A-D04-3 | intake-3687 | quantization-and-low-bit | Monitor: SealKV code release and the CPTC source; revisit a Zen 5 `vpermi2w` decode plus encoder microbench then | Zen 5 |
| A-D04-4 | intake-3688 | long-context-program (INF-59) | Integrate into gate design: add aggregation task and unfinished rate to sparse-attention quality gates | both |
| A-D04-5 | intake-3688, 3690 | long-context-program (INF-59) | Probe: offline omitted-mass measurement at N=64/128 on 27B dumps at 32K and 128K, with attention share; build a selector only if both justify it | Zen 5 first |
| A-D04-6 | intake-3690 | kernel-champion-and-promotion | Decline for QSA W36 kernels: selector conflicts with the trained indexer | MI210 |

## Dive-Surfaced Sources

| URL/ID | Bearing Entry | What It Would Settle | Recommend |
|---|---|---|---|
| https://arxiv.org/abs/2611.22019 (CPTC) | intake-3687 | Real per-value decode and encode cost without a large table | `ingest-and-dive` |
| https://arxiv.org/abs/2605.17757 (OSCAR) | intake-3687 | Calibrated 2-bit rotation baseline | `decline` |
| https://arxiv.org/abs/2609.04105 (FP4 FlashAttention-4) | intake-3688 | Blackwell noncausal FP4 probability quantization | `decline` |
| https://arxiv.org/abs/2603.02298 (CuTe layout algebra) | intake-3688 | CuTe DSL background | `decline` |

Artifact audit: clean
