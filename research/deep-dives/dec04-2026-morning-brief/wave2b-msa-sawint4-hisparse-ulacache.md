# Wave 2B — MSA kernel code · SAW-INT4 · HiSparse · UlaCache (Stage-2b, 2026-12-04)

Shard `wave2b` · lane_head `5c00afcea55ad5593770f39084647bcb210fd2de` · JSON: `/mnt/raid0/llm/tmp/dive-dec04-2026/wave2_shards/wave2b.json`
All 27 claim anchors pass `check_quote.py` (found=true, numeric_ok=true). Read depth FULL on all four sources; MSA code audited at `80434d7`.

## Verdicts

| Entry | Title | Verdict | Relevance | Bears on |
|---|---|---|---|---|
| intake-3475 | MiniMax MSA kernels (`fmha_sm100`) | adopt_patterns | medium | intake-3461 |
| intake-3476 | SAW-INT4 (2604.19157) | worth_investigating | high | intake-3451 |
| intake-3477 | HiSparse (2608.07009) | worth_investigating | medium | intake-3452 |
| intake-3478 | UlaCache (2610.29820) | adopt_patterns | low | intake-3452 |

## intake-3475 — MSA direct code audit (@80434d7)

**Top-k indexer** (`csrc/include/sparse_topk_select.cuh`): 2 kernels. First, a 32×33 shared-memory tile transpose to (Hq, qo, K). Then `IndexerTopKWithSortKernel<16>`: grid = rows (qo×heads), **512 threads**, Stage 0 is a fp16-key radix histogram, and Stages 1–3 run fp32 refinement only if needed. A `cub::BlockScan` finds the threshold bin. Candidates in that bin (≤ **2048**) are insertion-sorted, and **warp 0 alone** runs a bitonic sort by ascending index (this replaced `cub::BlockRadixSort`; the in-code nsys note says ~13 µs → <1 µs). Shared memory is a union of FinalItems (2048×8 B = 16 KB) and Histogram (1024×4 B + scan temp), plus topk int32 slots.
- **Code vs. comment:** the design comment says 11-bit/2048 bins. The code uses `kIndexerNumBins=1024` (10-bit, `bits>>6`).
- `topk` is a compile-time constant of **16** in `SparseTopKSelect`. `max_k_tiles ≥ 12288` returns `cudaErrorNotSupported`.

**Paged decode** (`cute/src/sm100/fwd_decode`):
- Tiling: tile_m = **128 = qhead_per_kv 16 × 8 q-tokens** (packed GQA), n_block = page = **128**, D = **128**. Stages: q_stage 1, kv_stage 4, s_stage 2. P is split at 3/4·n for FP8.
- Warp layout (**16 warps, warp-specialized**): softmax WG0 = w0–3, WG1 = w4–7, correction WG = w8–11, MMA issue = w12, TMA load = w14. It uses tcgen05/TMEM/TMA.
- **Split-KV combine:** fp32 O_partial + LSE, LDGSTS staging, tile_m 64, 256 threads, max_splits ≤ 256. Each LSE is reduced by a warp max, then exp2((lse−max)·log2e).
- **Schedule:** a single-CTA on-device planner with batch ≤ 1024. It rejects `seqused_k % 128 ∈ (0, seqlen_q)` to avoid a documented all-masked-row hang. Decode is FP8 e4m3 only.

**Transferability**

| Component | MI210 gfx90a (wave64, 64 KB LDS, no FP8) | EPYC Zen 5 AVX-512 |
|---|---|---|
| Histogram-threshold top-k + insertion sort | **Ports**: ~20 KB LDS, 8 wave64s, topk≤64 sorts in 1 wave at 1 key/lane | Ports: 1024-bin hist/row, 16-lane compares |
| Split-KV + LSE combine | Ports (standard FA-decode; llama.cpp-HIP has an analogue) | Ports |
| Packed-GQA M tiling (16 heads × 8 tokens) | Ports conceptually onto MFMA 32×32 tiles | n/a (GEMV) |
| Warp-specialized TMA/TMEM/UMMA pipeline | **Does not port** (no TMA/TMEM) | n/a |
| FP8/NVFP4 KV + MMA | **Does not port** (no FP8/FP4 MFMA) | software dequant only |

## intake-3476 — SAW-INT4 vs Dovetail on MI210

The KV format is asymmetric INT4, one scale and zero-point per token-head, two nibbles per uint8. K is stored rotated (block-diagonal Hadamard, h=128), and q is rotated inside the Triton decode kernel, so there is no extra pass over the KV. The KV-write kernel takes ~6 µs per step. **No FP8/FP4 is needed, so the design is gfx90a-native.** Dovetail (intake-3451) needs FP8 tensor cores; on MI210 it falls back to software dequant with no compute advantage. On EPYC, 4× fewer KV bytes directly cut long-context decode traffic, which is bandwidth-bound there.

**Caveats**
- The baseline is group-128 INT4. Our llama.cpp `q4_0` (group 32) is already stronger, so the gain from rotation on our stack is unmeasured.
- Rotating only K is not always enough: on Qwen3-8B, BDR128(K) scores 68.15 vs 69.97 for K&V.
- Table 1's "Ours" row uses BDR128(K) for the 4B model and BDR64(K) for the 8B model.
- At bs1, the fused path is +8% total time (Table 7).

## intake-3477 — HiSparse topology fit (G ≪ C)

The paper's §5 says the design needs host DRAM much larger than HBM. Our host is 1152 GB DRAM vs 64 GiB HBM (18:1), which is the favourable case. The binding constraint is the link: MI210 PCIe Gen4 is ~24 GB/s, ~2.7× below the H200's Gen5 x16.

Scaling the paper's numbers to our link (an estimate, not measured):
- Without a cache, GLM-5.1 needs ~7 GB/s per request, so ~3 requests would saturate the link.
- With a 13.4% LRU miss rate, the link saturates at ~25 requests (at 30 ms TPOT).
- The slower link pushes the best GPU-cache size from B = 2k toward 4k.

**What maps to gfx90a:** the Resolve kernel's shared-memory hash (k=2048 → 8 KB) plus B slot marks fits in LDS. The scan can use wave64 ballot/prefix ops. Fetches become zero-copy global loads from pinned host memory; under NPS4 the pool must be pinned to the NUMA node local to the GPU.

**Status:** a HIP kernel variant exists in SGLang, but the paper has no AMD results. The 4.7× headline comes from GH200 (NVLink-C2C) with Quest at 200k context; PCIe H200 gives ~2.9–3.1×. All gains come from admitting a larger batch, not from faster steps. No model we serve on MI210 uses top-k sparse attention.

## intake-3478 — UlaCache

The TP capacity multiplier (9.3–11.4×) mostly comes from removing 8-way MLA replication. The DPA gain (26–62%) comes from exclusive tiering on hosts where CPU KV memory is comparable to HBM (Table 1: CPU 128–192 GB vs GPU 133–272 GB per GPU). On one MI210 with G/C ≈ 5.6%, both levers almost disappear, and exclusive tiering adds write-back traffic on PCIe.

**What carries over:** a GPU cache pool shared across requests, plus PB-LRU. PB-LRU keeps 255 recent bitmap buckets plus one cold bucket, with hierarchical summary bits; this maps to wave64 ballot/popcount and to AVX-512 k-mask ops. Its 40.6–67.5× speedup is metadata-only timing, and HiSparse is faster than PB-LRU at the largest batch size.

## Per-claim ledger

| Entry | # | Status | Note |
|---|---|---|---|
| 3475 | 0 | CONFIRMED | SM100-only (tcgen05/TMEM/TMA) |
| 3475 | 1 | CONFIRMED | topk=16 hard-coded; <12288 k-tiles |
| 3475 | 2 | PARTIAL | decode FP8-only, D=128, qhead_per_kv=16 |
| 3475 | 3 | CONFIRMED | code uses 10-bit/1024 bins; comment says 11-bit/2048 |
| 3475 | 4 | CONFIRMED | |
| 3476 | 0 | PARTIAL | no fine-group INT4 baseline |
| 3476 | 1 | CONFIRMED | 73.11 vs 75.64 |
| 3476 | 2 | PARTIAL | Qwen3-8B: K-only −1.8 pts |
| 3476 | 3 | CONFIRMED | bs32 parity; bs1 +8% |
| 3476 | 4 | CONFIRMED | +41.4% @64; gain comes from batch capacity |
| 3476 | 5 | **OVERTURNED** | prose says 63.23; Tables 1/2 say 65.52 |
| 3476 | 6 | CONFIRMED | KMeans attention 1.4–2.5× slower |
| 3477 | 0 | PARTIAL | 4.7× is GH200+Quest @200k; PCIe ~3× |
| 3477 | 1 | CONFIRMED | single trace |
| 3477 | 2 | CONFIRMED | |
| 3477 | 3 | CONFIRMED | oracle 24.1 vs 24.8 ms |
| 3477 | 4 | CONFIRMED | HIP variant exists, unbenchmarked |
| 3477 | 5 | CONFIRMED | |
| 3477 | 6 | CONFIRMED | |
| 3477 | 7 | CONFIRMED | |
| 3478 | 0 | CONFIRMED | |
| 3478 | 1 | PARTIAL | TP/C≈G artifacts |
| 3478 | 2 | CONFIRMED | multi-GPU only |
| 3478 | 3 | PARTIAL | metadata-only timing |
| 3478 | 4 | CONFIRMED | |
| 3478 | 5 | CONFIRMED | |
| 3478 | 6 | CONFIRMED | |

## Derived actionables

| ID | Action | Disposition | Handoff |
|---|---|---|---|
| D4-WAVE2B-01 | Record MSA indexer top-k recipe + LDS/wave64 mapping as reference port pattern | knowledge_only | kv-cache-program.md |
| D4-WAVE2B-02 | KLD A/B on MI210 + EPYC: KV q4_0 vs q4_0+128-block Hadamard-K vs q8_0 (Qwen3 family, 32k), gated on KLD vs A/A floor | monitor | kv-cache-program.md |
| D4-WAVE2B-03 | Mark Dovetail (3451) as non-transferable compute path on gfx90a; SAW-INT4 is the 4-bit KV reference | knowledge_only | quantization-and-low-bit.md |
| D4-WAVE2B-04 | Microbench MI210 zero-copy scattered host→HBM read BW (NUMA-local pinned, 0.5–8 KB records) | monitor | kv-cache-program.md |
| D4-WAVE2B-05 | Gate HiSparse port on a top-k sparse-attention model being an MI210 candidate | knowledge_only | kv-cache-program.md |
| D4-WAVE2B-06 | G≪C note: exclusive tiering gain bounded by the HBM/DRAM ratio (~5.6%); prefer inclusive + shared pool + PB-LRU | knowledge_only | kv-cache-program.md |

## Dive-surfaced sources

| Source | Bears on | Recommend | Why |
|---|---|---|---|
| github.com/togethercomputer/saw-int4 | intake-3451 | ingest-and-dive | Shows whether the Triton decode/KV-write kernels run on ROCm gfx90a unchanged |
| github.com/sgl-project/sglang (HiSparse HIP kernel) | intake-3452 | ingest-and-dive | Only AMD-path implementation detail |
| TRT-LLM `indexerTopK.cu` | intake-3461 | decline | MSA's vendored copy suffices |
| github.com/scitix/UlaCache | intake-3452 | decline | PB-LRU fully specified in §5.1; low relevance |

Artifact audit: clean
