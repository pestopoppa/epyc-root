# d01: Weave, llama.cpp #33007 (QSA row lists) and #34262 (tile-FA padding)

- lane_head: c887004f4e4e6382a29effad82190f434dd7ee1f
- date: 2026-12-11
- Local code: llama.cpp `production-consolidated-v12` @ fdfabc802 (read only); `experimental/s1-v13-unified-20261211` @ 6e1c40782 where named

| Source | Pin | Read depth |
|---|---|---|
| intake-3874, Weave | arXiv:2611.27765v1, 20 Nov 2026 | Full text |
| intake-3875, PR #33007 | head 0d3749a4, merged d521ac52 (2026-12-10) | Full page text, diff and comments |
| intake-3876, PR #34262 | head f51fdabf, open | Full page text, diff and comments |

Both `review_comments.json` files are 404 stubs, so inline review threads were read only as rendered in the page text. Nothing was run for this dive: every local performance statement is a code reading or a cited receipt.

## Conclusions

1. **#33007: no port, but check a bug we probably share.** Our MI210 and CPU paths already read only the selected cells. Upstream's first version made greedy decode irreproducible because `top_k` emits cells in no fixed order. Our MI210 decode top-k has the same property (see Local grounding). It needs a direct test.
2. **#34262: no port.** The defect exists on gfx90a, but only at DKQ=112, which no model on disk uses.
3. **Weave: no port.** Its gain depends on expert parallelism, which we do not run, and two GPUs give it almost nothing to adapt to.

## Claim verification

### intake-3874: Weave

| # | Claim | Verdict | Evidence and locator |
|---|---|---|---|
| 0 | Under EP8 over DeepGEMM-MegaMoE, MoE-layer speedup is 1.30x geomean (up to 1.97x) on 8x SM103 and 1.24x geomean (up to 1.72x) on 8x SM90. | CONFIRMED | Abstract; §IV-B. As reported: layer-only latency over 30 workloads, randn weights with ShareGPT routing. Not end-to-end. |
| 1 | Under EP16 on 16x CDNA3 (two nodes), Weave beats the fastest official RCCL+AITER baseline by 1.44x geomean (up to 2.87x) and vLLM by 1.67x. | PARTIAL | Abstract; §IV-B. Figures confirmed, but the baselines serialize dispatch/fused_moe/combine, AITER-1stage is verified on 25 of 30 cells, SGLang+MORI could not run, and the gain at S>=8K is 1.19x. |
| 2 | The 48-workload ablation gives full-Weave geomeans of 1.301x (SM103), 1.162x (SM90) and 1.309x (CDNA3); with spatial, temporal and cost-model policies removed they fall to 0.996x, 0.947x and 0.848x. | CONFIRMED | §IV-D, Table V. And it narrows the abstract: the wider set is 1.162x not 1.24x on SM90 and 1.309x not 1.44x on CDNA3. Fusing alone loses to the baseline on all three. |
| 3 | Routing-adaptive warp specialization on CDNA3 picks (comm, math) waves per CU of (4,4) or (0,8). | CONFIRMED | §III-A Table I; §III-D. Two discrete ratios per CU, mixed across CUs by hardware ID. It needs remote pulls: with no peer the comm role has no work. |
| 4 | Temporal role switching targets head, middle and tail bubbles that waste 32.8%-34.1% of MegaMoE warp-time at S<=1K and 15.8% at 20K on SM103. | CONFIRMED | §II-B2, Fig. 3e. For SM103 only; no bubble breakdown is given for CDNA3. |
| 5 | The tail phase replaces the all-GPU barrier with per-token ready counts and reduces a token once its k expert outputs arrive. | PARTIAL | §III-B, Fig. 6b. Mechanism confirmed; its gain is never isolated. Table V removes it together with temporal overlap. |
| 6 | The on-device fused cost model costs 3.65 us (SM103), 1.86 us (SM90) and 3.00 us (CDNA3) median per launch. | PARTIAL | §IV-E, Fig. 8a. Overhead confirmed. Accuracy on SM103 (2.6% error) is for offline-selected fixed configurations; in-kernel selection accuracy is reported only for SM90, and none for CDNA3. |
| 7 | End to end on 8x SM90 the gain is 1.08x geomean for decode and 1.01x for prefill. | CONFIRMED | §IV-C, Table IV. No SM103 or CDNA3 end-to-end result exists, and Table IV omits Qwen3.5-35B, the model nearest ours. |
| 8 | The paper says Weave complements EPLB; with 32 redundant experts EPLB cut imbalance from 1.37 to 1.27 but added 12.9% latency to Weave. | OVERTURNED | §IV-F, Fig. 9. As a benefit: Weave is 1.274x over MegaMoE without EPLB and 1.128x with it; at 16K 1.65x without and 1.52x with. |

### intake-3875: PR #33007

| # | Claim | Verdict | Evidence and locator |
|---|---|---|---|
| 0 | PR #33007 passes the QSA selection as K/V row lists from the internal op ggml_internal_top_k_rows: an I32 list per row group, or an F16/F32 mask over it. | CONFIRMED | PR body, Overview. In the diff (CPU ops.cpp, CUDA top-k-mask.cu, qwen4exp.cpp qsa_top_k_rows). |
| 1 | Decode and drafts take one list per token; a prompt shares one list per 8 tokens, the MMA query tile, and pads queries to whole groups. | CONFIRMED | PR body, Overview. Sel_group() returns 1 when n_tokens <= 8*n_seqs_unq and n_tokens <= 64, else 8. A group list is sized 8*PAD(n_sel,256), i.e. the worst-case union. |
| 2 | On an RTX PRO 6000, decode changes 123.7 to 120.4 t/s at 16384, 115.3 to 120.7 at 65536 and 107.7 to 114.9 at 131072. | CONFIRMED | PR body, decode table. -2.7%, +4.7%, +6.7%. Measured with the earlier GGML_OP_TOP_K_ROWS version of the kernels, best of 3. |
| 3 | Prefill at d65536: flash_attn_ext_f16 kernel time 1330 to 855 ms, selection 81 to 71 ms, all kernels 10090 to 9704 ms. | PARTIAL | PR body, nsys table. -35.7% is one kernel; total kernel time falls 3.8%. The author attributes it to pipelined MMA loads, not to the list itself. |
| 4 | As first written the per-token lists made greedy decode irreproducible; sorting them in pick order fixed it at 106.5 t/s versus 107.6 before and 101.7 on master. | CONFIRMED | Conversation, 2026-12-09. And the most important transfer: top_k emits an unordered set, and attention sums in list order. |
| 5 | Row lists are not numerically equal to the mask path: mean KLD 0.0097 and 96.1% same top token versus master. | CONFIRMED | Conversation, jtmakela. Same size as master at ub 8 versus ub 1024 (0.0179), so it reads as summation-order noise. |
| 6 | The PR gives HIP nothing: kv_rows attention is NVIDIA-only upstream, so HIP keeps the mask path. | CONFIRMED | PR body, Not covered. On MI210 an upstream cherry-pick is a no-op; the local fused QSA path already replaces it. |
| 7 | PR #33007 merged to master as d521ac5 on Dec 10, 2026. | CONFIRMED | Merge event. With pr.json: head 0d3749a4, merge d521ac52, 2026-12-10T09:02:47Z. 39 of 48 checks passed at merge; ggerganov flagged rpc-cpu. |

### intake-3876: PR #34262

| # | Claim | Verdict | Evidence and locator |
|---|---|---|---|
| 0 | The +16B KV_tmp row padding is skipped only when (nbatch_K_elems + cpy_ne) % 32 == 0, which among the shipped head sizes is DKQ=112. | PARTIAL | PR body; diff ggml_cuda_fattn_tile_get_stride_tile_K. Confirmed in the diff, but the test is 'multiple of 32 elements', not 'power of two' as the title says. |
| 1 | On MI350X (gfx950) flash_attn_tile at DKQ=112 improves 1.33x at ncols=8, 1.24x at 16 and 1.07x at 32, with 96% fewer LDS bank conflicts. | CONFIRMED | PR body, MI350X table. As reported (single-kernel microbenchmark, author-run). No gfx90a number exists. |
| 2 | On H100 the DKQ=112 KQ mainloop falls from 637.31 to 463.58 us (1.38x) with shared bank conflicts going to 0. | PARTIAL | PR body, H100 table. 1.38x is the mainloop alone; the whole H100 kernel at ncols=32 is 1.15x (1473 -> 1281 us). |
| 3 | Head sizes 40, 72 and 80 gained 1.00x-1.07x on H100 and about 1.01x-1.02x on MI350X. | OVERTURNED | Conversation, 2026-12-10 benchmark comment. For the current head: these come from the first revision. f51fdab keeps the padding on 40/72/80, so it no longer delivers them. |
| 4 | The PR is open with 2 commits and is not merged. | CONFIRMED | PR header. Head f51fdabf, state open; one community approval, two maintainer approvals required. |

## Hardware principles

| Principle | MI210 (gfx90a) | Zen 5 (NPS4) |
|---|---|---|
| Weave: split waves between communication and math | No role to fill on one GPU: `D_in = M_out = 0`. A wave's VGPR budget is fixed per kernel, so a mixed-role kernel would pay the largest budget in every wave. | The analogue is threads that pull from another NUMA node. At four nodes and k=8, about 90% of tokens need any given node, so traffic again varies little. |
| Weave: routing-driven load skew | Under uniform routing, the chance a token needs a given GPU is `1-(1-1/P)^k`: 99.6% at P=2, k=8, against 65.6% at P=8. Input traffic is nearly constant at EP2. | Same formula. |
| Weave: cost model at launch | It picks between two ratios. With no communication there is nothing to choose. | No use identified. |
| #33007: attend through a row list | Already done in HIP for D=256. | Already done in `FA_SPARSE_TOPK`. |
| #33007: one list per 8 query tokens | Not used. W32X handles one token per wave and leaves half its MFMA columns zero, so sharing between two tokens could pay (D01-A4). | No benefit identified: the CPU path already groups the heads that share K/V rows. |
| #34262: odd 16-byte LDS stride | Applies. LDS is 32 banks x 4 B, so a 128-byte stride sends every lane to the same banks. | No LDS. |

### LDS stride on gfx90a, by head size

The stride is `nbatch_K/2 + 4` dwords, because HIP builds define `FAST_FP16_AVAILABLE` (`common.cuh:260-265`) and keep K as `half2`. Model: 32 banks of 4 B, eight 16-byte accesses per clock over consecutive lanes. It is conflict-free when `stride/4` is odd. This is a model, not an `SQ_LDS_BANK_CONFLICT` reading. `nbatch_K` values are from `fattn-tile.cuh:184` (`get_config_amd`).

| DKQ | nbatch_K | Stride now (dwords) | Lanes per bank group now | With PR head f51fdab |
|---|---|---|---|---|
| 64 | 64 | 36 | 1, clean | unchanged |
| 80 | 40 | 24 | 2 | unchanged, still 2 |
| 96 | 48 | 28 | 1, clean | unchanged |
| **112** | **56** | **32** | **8, worst case** | **28, clean** |
| 128 | 64 / 128 / 32 | 36 / 68 / 20 | 1, clean | unchanged |
| 192 (DV 128 / 192) | 64 / 96 | 36 / 52 | 1, clean | unchanged |
| 256 | 64 / 128 | 36 / 68 | 1, clean | unchanged |
| 512, 576 | 64 | 36 | 1, clean | unchanged |
| 40, 72 (vision/audio) | 40, 72 | 24, 40 | 2 | unchanged, still 2 |

GGUF headers under `/mnt/raid0/llm/models` give language-model key lengths of 48, 64, 128, 256 and 512, plus encoder head sizes 40, 64, 72, 80 and 96. None is 112. Nine files did not parse, and several, including DeepSeek-V4.1-Flash, list no plain key length, so this is not exhaustive. Sizes 40 and 72 are excluded from the MFMA kernel (`fattn.cu:808`), so those encoders can reach the tile kernel, but the best gfx950 gain at those sizes was 2%.

## Local EPYC grounding

### Overlap with #33007

| Upstream piece | Local equivalent | Where | Gap |
|---|---|---|---|
| Per-token list, decode | W25D; W32X from 4 query rows | `qsa-sparse.cu:384-405`, `qsa-sparse-w32x.cuh:41-43` @ fdfabc8 | None in function |
| 8-token list, prefill | W29B / W32X, one list per token | `qsa-sparse.cu:736-767`, `qsa-sparse-w32x.cuh:5-27` @ fdfabc8 | No sharing between tokens |
| No n_kv-wide mask, GPU | Wave 28B-2 elision of FILL, SET_ROWS and ADD | `ggml-cuda.cu:5081-5200` @ fdfabc8 | Still built when the fused path declines, e.g. `n_kv < 8 x 2051 = 16,408` |
| No n_kv-wide mask, CPU | Wave 10 / 28C elision | `ggml-cpu.c:4507-4572` @ fdfabc8 | Skipped when K and V types differ (`:4531`) |
| Lists at any cache size | Only above the ratio-8 threshold | `qsa-sparse.cu:43-58` @ fdfabc8 | Upstream does this to avoid graph re-planning |
| Quantized KV in place | F16 and Q8_0 in v12; q8_0/q4_0 on the v13 branch | `qsa-sparse-plan.h:289` @ fdfabc8; `kv-cache-program.md:L482` @ c887004 | None once v13 ships |
| Lists in pick order | CPU sorts with a bitset. GPU prefill scans in order. **GPU decode does not.** | `ops.cpp:17849`; `top-k.cu:1065`; `top-k.cu:549,573` @ fdfabc8 | **Possible irreproducible greedy decode** |

**Correction to the brief:** `W25D_Q8V2` is not in fdfabc802. It exists only on `experimental/s1-v13-unified-20261211` @ 6e1c40782 (`qsa-sparse.cu:463-465`).

### The ordering risk

- With `nrows <= 32`, `top-k.cu:1504` sends QSA decode to `top_k_cand_w25c_cuda` (`:885`). Up to 104 workgroups per row then claim output slots with `y[atomicAdd(&hrow[0], 1)] = i` (`:549`, `:573`), so the order depends on timing.
- The fused kernel walks cells in that order (`qsa-sparse-w32x.cuh`, `load_idx`). Floating-point sums depend on order, and the W34C comment at `top-k.cu:1139` says so: "order is numerics".
- **Evidence it may not matter:** the Wave 40 headline records bit-exact Qwen4 runs at d32k and d64k (`kernel-champion-and-promotion.md:L2` @ c887004).
- **Evidence it may:** the forced `qsa-sparse` check had 1 of 8 slot repeats diverge at token 32 (`:L332`). That run's matching `10/10` A/A repeats used a 2,247-token prompt, below the fused threshold, so they do not cover this path.
- `top-k.cu` is identical on the v13 unified branch, so v13 inherits it.

### Resync hazard

Upstream's `ggml_flash_attn_ext_rows` passes row lists in FLASH_ATTN_EXT `src[5]` (diff, `ggml-backend-meta.cpp`). We use `src[5]` for `top_k` and `src[6]` for the base mask (`qwen4exp.cpp:1262-1275`). A node with only `src[5]` is classified as a mask mismatch (`qsa-sparse-plan.h:216`) and falls through to the dense kernel, which ignores the list. We have no `ggml_flash_attn_ext_rows` today, so this bites only at a resync.

### #34262 and local practice

Local kernels already apply the rule: W29B pads K pieces to 36 floats for conflict-free `ds_read_b128` (`qsa-sparse.cu:758` @ fdfabc8). A measured LDS audit of the W39 HC kernel found 0.0475 ms/step and dropped the swizzle (`kernel-champion-and-promotion.md:L344` @ c887004).

## Derived-Actionables Ledger

| ID | Posture | Owner | Action | Reason and stop rule |
|---|---|---|---|---|
| D01-A1 | actionable | `handoffs/active/kernel-champion-and-promotion.md` | QSA-TOPK-ORDER-REPEAT-1 [inference]: on MI210 with v12 and s1-v13-unified, Qwen4-35B-A3B Q8_0, np=1, prompts of 32k and 130k tokens (fused path confirmed by its log line), send the same greedy request 5 times, 200 tokens, n_probs 1. If outputs or logprobs differ, sort each decode top-k row by cell and repeat with an ABBA speed check. | Decode top-k (nrows<=32) orders cells by a cross-workgroup atomicAdd race and the fused attention sums in that order. The 2026-12-07 A/A audit used a 2,247-token prompt, below the fused threshold. Stop if 5 of 5 match bit for bit at both lengths; keep the sort if decode cost is <=1%. |
| D01-A2 | monitor | `handoffs/active/kernel-champion-and-promotion.md` | QSA-SRC5-RESYNC-GUARD: before any upstream resync past d521ac5, extend the H12 fold guard and its test so a FLASH_ATTN_EXT with src[5] set and src[6] empty never reaches a dense kernel. | Upstream stores row lists in src[5]; we store top_k there. Today that shape is rejected by the plan and falls through to dense FA, which ignores the lists. Trigger: the next resync. |
| D01-A3 | actionable | `handoffs/active/kv-cache-program.md` | CPU-QSA-ELIDE-ASYM-1 [non-inference]: in ggml_cpu_qsa_mask_elide_setup, accept v->type != k->type where the sparse path accepts it, and add a q8_0/q4_0 case to the elision test. | ggml-cpu.c:4531 skips elision for asymmetric K/V, but the sparse FA (ops.cpp:17718-17720) still engages, so q8_0/q4_0 KV rebuilds an unread O(n_kv) mask per layer. Cost unmeasured; keep only if bit-exact. |
| D01-A4 | actionable | `handoffs/active/kernel-champion-and-promotion.md` | QSA-W32X-PAIR-OVERLAP-1 [inference, dump only]: dump top_k for a 32k and a 130k prefill and report the median union size of adjacent token pairs divided by 2051. Design a two-token W32X only if the ratio is <=1.6. | W32X leaves 8 of 16 MFMA columns zero (qsa-sparse-w32x.cuh:16,229). A shared list for two tokens would fill them; the MFMA-phase bound is 2/ratio, so 1.25x at 1.6. Stop if the ratio exceeds 1.6. |
| D01-A5 | monitor | `handoffs/active/kernel-champion-and-promotion.md` | Re-test GGML_HIP_QSA_SPARSE_MIN_RATIO at 2/4/8 for n_kv 4k-16k when the QSA kernels are next benchmarked. | The ratio-8 default cites an early gate (r4); kernels have been redesigned since. Whether it was re-tuned later was not established here. |
| D01-A6 | decline | `handoffs/active/kernel-champion-and-promotion.md` | Do not port PR #34262. | No model on disk has DKQ=112; the padded strides for 64/96/128/192/256/512/576 are already conflict-free. 40/72/80 are 2-way, but the PR leaves them alone and the measured gain there was <=2% on MI350X. |
| D01-A7 | decline | `handoffs/active/kernel-champion-and-promotion.md` | Do not port Weave. | No expert parallelism locally; at EP2, k=8, input traffic is nearly routing-independent; gfx90a cannot size VGPRs per wave role, so mixed roles pay the largest budget. |

## Dive-Surfaced Sources List

| Source | Bears on | Would settle | Recommendation |
|---|---|---|---|
| https://github.com/ggml-org/llama.cpp/pull/33992 | intake-3875 | Whether AMD kv_rows MMA attention (RDNA3/4) has a load path worth reusing for non-QSA unified KV on gfx90a (KPF-42). | ingest-and-dive: Only HIP kv_rows work named in the sources; a tester reports 24.9 -> 62.8 t/s at 171K on a mixed CUDA+RDNA3 host. |
| https://github.com/ggml-org/llama.cpp/pull/33600 | intake-3875 | What the CUDA internal-op registry needs, since #33007 cannot be folded without it. | ingest-and-dive: Prerequisite at the next resync; read with #33000. |
| https://github.com/ggml-org/llama.cpp/pull/33976 | intake-3875 | Whether hot PLE rows in RAM beat our LLAMA_PLE_PINNED path for Qwen4. | ingest-and-dive: Directly comparable to a shipped local lever. |
| https://github.com/ggml-org/llama.cpp/pull/32731 | intake-3875 | Alternative: fuse TOP_K_MASK into sparse FA. | decline: Closed upstream; slower (111.7 t/s at 131072) and our H12 path already does this. |
| https://github.com/ggml-org/llama.cpp/pull/34249 | intake-3875 | Fused lightning-indexer top-k. | decline: Closed upstream; local indexer and score fusions exist. |
| https://arxiv.org/abs/2609.13585 | intake-3874 | mKernel: runtime SM-granular comm/compute split. | decline: Same expert-parallel premise we lack; 3.26x slower than Weave by Weave's re-implementation. |
| https://arxiv.org/abs/2604.19241 | intake-3874 | UniEP: expert-parallel megakernel for training. | decline: Training plus expert parallelism; out of scope. |
| https://arxiv.org/abs/2512.22219 | intake-3874 | MPK: megakernel compiler and runtime. | decline: Tied to persistent CUDA kernels; our fusions are hand-written HIP and no port target is identified. |

Artifact audit: clean
