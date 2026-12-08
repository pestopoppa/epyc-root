# d01: DFlash tap source, ggml-alloc view reuse, AITER top-k ids, ExLlamaV3 1.7.1

- **Entries:** `intake-3682`, `intake-3691`, `intake-3692`, `intake-3693`
- **Sources:** https://github.com/ggml-org/llama.cpp/pull/33879 · https://github.com/ggml-org/llama.cpp/pull/34030 · https://github.com/ROCm/aiter/commit/e62e1a7e3b8b5ad0dfcc513df4038ecd5923ada0 · https://github.com/turboderp-org/exllamav3/releases/tag/v1.7.1
- **lane_head:** 204d5bb540ca46a5484b8304b159790418ef9de5
- **Date:** 2026-12-08
- **Local code read (read-only):** llama.cpp champion `184b8c93f`, production v11 `32a68f07a`; spot checks at Wave 36 `db4588bf2`. No build or benchmark was run.
- **Patches read:** PRs 33879, 34030, 33721 and 33695 (33695 only for its tap and converter rules), the AITER commit page, and selected commits of the ExLlamaV3 `v1.7.0...v1.7.1` comparison.

## Framing questions

1. **What decision could change?** Whether a Qwen4 DFlash2 draft can be tested on our tree as it stands. It cannot be tested fairly: we export only the stream mean, and the RadixArk draft was trained on the attention mix.
2. **What transfers to MI210 and Zen 5?** A draft's tap belongs to the draft, not the target. The allocator fix is backend-independent. "Already selected" must be stored separately from the score.
3. **What could overturn the headlines?** For 33879, a paired acceptance run on our Q8_0 target. For 34030, local graphs that have no large reshaped parent, or fusions that break on the new aliasing.

## Verification

| Claim | Verdict | Locator and evidence |
|---|---|---|
| 3682: the correct tap differs per draft | CONFIRMED (author-run) | PR overview: mean is right for the ggml-org Flash-Next draft (46 % vs 26 % accepted); RadixArk gets 3.26 tokens/step on the mix against <= 2.40 for other taps |
| 3682: the self-test picks `attn_mix` for RadixArk | CONFIRMED (two machines) | 0.852 vs 1.630 accepted per block on the author's CUDA card; 0.889 vs 1.852 on a commenter's M5 Ultra |
| 3682: "8 of 8 comparisons of the same sign" | OVERTURNED for throughput | The PR's own table has code at `n_max` 2 on the Unsloth fork falling from 160.1 to 156.7 tok/s. All four accepted-per-round rows do rise |
| 3682: the wrong tap is "a quarter slower" | PARTIAL | Holds for one cell (prose, Unsloth, `n_max` 4: 101.5 vs 132.2, 23 % slower). Other cells range from 2 % faster to 15 % slower |
| 3682: merged upstream | NOT-FOUND-IN-SOURCE | Open, no maintainer review. Competing PR 33695 is also open |
| 3691: the view-parent branch was dead code | CONFIRMED | PR overview and patch; the same dead condition is in our tree (below) |
| 3691: compute buffer 5003 -> 3467 MiB | CONFIRMED, narrow | -31 % on a *synthetic* deepseek41 at 768K context, `-ub 512`. This restores the pre-33721 size; it is not a new saving over explicit in-place ops |
| 3691: no pp or tg change | PARTIAL | Asserted for two models, no table given |
| 3692: NaN rows produced duplicate expert ids and could fault the GPU | CONFIRMED | Commit message: persistent EMSORT queues hold at most one entry per token per expert, and duplicates overflow them |
| 3692: the fix is `-FLT_MAX` in place of `-INFINITY` | OVERTURNED | That was the first iteration. It broke finite `-FLT_MAX` scores and was reverted. The final code keeps invalid scores at `-inf` and marks taken experts with NaN (`TAKEN`) |
| 3692: the safe marker is free | PARTIAL | The first NaN-marker version cost 20-48 % in `topk_softmax` on gfx950; the last iteration was written to remove that cost. No final timing is in the text |
| 3693: lower VRAM at large chunk sizes | CONFIRMED, unquantified | Release bullet. Commits 39-54 add "Subdivided forward for long seqs" per module |
| 3693: ROCm latent OOB fix | NOT-FOUND-IN-SOURCE (release text); CONFIRMED in commits | `6281462`: the tail prefetch of the B-tile ring in `exl3_moe_inner_i8_rdna.cuh` ran past the last tile. The INT8 WMMA path it fixes is gfx11/gfx12 only |
| 3693: CPU MoE affinity | NOT-FOUND-IN-SOURCE (release text); CONFIRMED in commits | `d38f4e5` and `71cd6c0` handle hybrid P/E cores; `3b13143` restores the host mask on shutdown |

## Local grounding

### 3682: which tap we use

**Both trees export the mean, with no way to change it.**

- `src/models/qwen4exp.cpp:465` @ `184b8c9` (`:362` @ `32a68f0`) sets `t_layer_inp[il] = qwen4exp_hc_mean(ctx0, res_hc)`. The final-layer export at `:524` (`:419`) does the same.
- Neither tree has `feature_source`, `attn_mix` or an equivalent flag or GGUF key.

| Draft | Trained on | Our tap | Status |
|---|---|---|---|
| incoai Qwen3.8-Flash-Next-DFlash2 (local Q4_K_M, Q8_0) | mean (its local README says so) | mean | Correct |
| z-lab Qwen3.8-27B-DFlash2 (local) | single-stream target | layer input | Not affected |
| RadixArk Qwen4-35B-A3B-Dflash2 | attention mix | mean | **Wrong tap if loaded** |

The assignment assumed we run a Qwen4 DFlash2 draft. My search of the model directories found none: the local Qwen4-35B-A3B set has only the MTP head. The port was deferred under `INF50-QWEN4-DFLASH2-AND-SPECFIT-CONTROLLER-1`. So nothing served today is shown to be mis-tapped, but any RadixArk trial on this tree would understate that draft.

**Port shape.** The needed tensor already exists: the return value of the first `build_hc_mix` call (`qwen4exp.cpp:475` @ `184b8c9`). Two local differences matter:

- We also support a tap at index `n_layer`, which has no following attention mix. PR 33879 changes only the in-loop tap, so this case must be rejected or defined separately.
- `qwen4-hc-fuse-plan.h:126` refuses to elide a tensor flagged as an output. Exporting the mix may therefore disable some HC fusion on tapped layers. Measure this on MI210.

On Zen 5 the mix tap skips the extra mean (three adds and a scale per tapped layer). That is small; acceptance is the reason to do it.

An explicit flag plus the GGUF key is enough for us. The start-up self-test adds about 2.1 s in the author's run and had a sampler-lifetime bug in its first version.

### 3691: allocator

- **PR 34030 is absent.** `ggml/src/ggml-alloc.c:702` and `:723` @ `184b8c9` (`:647`, `:668` @ `32a68f0`) still test ownership on the view and compare `data` pointers. Wave 36 `db4588b` has the same condition at `:723`.
- **PR 33721 is not carried as such.** Champion still calls `ggml_add_inplace` on the reshaped DS41 indexer score (`src/models/deepseek41.cpp:1038` @ `184b8c9`), so that site avoids the doubling. v11 uses a plain `ggml_add` at `:999`; whether its parent is a view there was not traced.
- **Consequence:** we do not have the specific regression upstream fixed, but every other op reading a reshaped parent still gets a new buffer. If 33721 is ever synced, 34030 must come with it.
- **Risk:** the fix changes aliasing. Upstream lost two Metal fusions on a synthetic model. Our HIP top-k fusion already needs logits kept live (`ggml-cuda.cu:7680` @ `184b8c9`), so fusion counts must be compared before and after.
- The allocator serves both backends, so the saving could apply to MI210 HBM and to Zen 5 compute buffers. Size on our models is unknown.

### 3692: top-k audit

| Local path @ `184b8c9` | Selected-expert marker | Distinct ids on a NaN row? |
|---|---|---|
| `topk-moe.cu:181` `topk_moe_cuda` | `taken` bitmask; NaN scrubbed to `-FLT_MAX` at `:139` | Yes |
| `topk-moe.cu:387` `topk_moe_wave64` (128/256 experts) | `taken` bitmask; scrub at `:373` | Yes |
| `moe-router-plan.cu:285` | `taken` bitmask; scrub at `:264` | Yes |
| `topk-moe-asm-gfx90a.cu:374` W32Q, up to 32 rows | picked value set to +0, then a cold-branch id repair | Yes |
| `topk-moe-asm-gfx90a.cu:537` asm, more than 1 row | `topk_asm_unique_ids` repair pass | Yes |
| `topk-moe-asm-gfx90a.cu:537` asm, exactly 1 row | none | **No** (documented gap) |
| `argsort.cu` bitonic | swaps indices, so output is a permutation | Yes (order undefined with NaN) |

- **The bitmask is immune to the sentinel clash.** It never encodes "taken" in the score, so our `-FLT_MAX` scrub does not recreate the id bug AITER hit. A NaN in the bias itself is not scrubbed after the add; that needs a corrupt model weight.
- **The one-row gap is live in v11.** `topk-moe-asm-gfx90a.cu:303` @ `32a68f0` skips the repair for one row, and v11 has no W32Q kernel. An all-NaN row on a covered shape such as Qwen4's 256x8 returns id 255 eight times.
- **Champion closes it by default.** W32Q covers 256x8, 256x6, 128x8, 128x6 and 128x4. The other two asm shapes (384, 640) are rejected earlier by `ggml_cuda_should_use_topk_moe`. Setting `GGML_HIP_TOPK_FUSED_W32Q=0` reopens it.
- **Impact is lower than in AITER.** The row is already NaN, so output is lost either way. `mmid_compact_pairs_kernel_v2` detects duplicate ids (`mmid.cu:533`). I did not audit every other MoE consumer for duplicate-id bounds.
- **Weights differ.** AITER gives a dead row weight 0. Our kernels do not zero it, so a NaN fault stays visible. I would keep that.
- **Build flags:** `ggml-hip/CMakeLists.txt:355` avoids `-ffast-math` because it implies finite-math-only, so the NaN tests are not compiled away by that flag.
- **Zen 5:** `cmp_argsort` and `cmp_top_k` (`ggml-cpu/ops.cpp:14582`, `:14957`) use bare `<`/`>`. NaN breaks strict weak ordering, so order is unspecified there. The paths permute indices rather than mark scores, so this sentinel bug does not apply.

### 3693: relevance to INF-80 EXL3-4

- **No direct MFMA content.** The README in this release says "The kernels require wave32, so CDNA (Instinct) GPUs are not supported." The ROCm work is WMMA for RDNA. A text search of the comparison patch found no gfx90a or MFMA code.
- **We already have our own path.** `ggml/src/ggml-cuda/exl3.cu:133` @ `184b8c9` defines `mfma_tiled` using `__builtin_amdgcn_mfma_f32_16x16x16f16` (`:207`). EXL3-4 still needs its real-fixture comparison and shape-regime timings; this release supplies neither.
- **Transferable test rule:** a pipelined tile ring must clamp its tail prefetch to the last tile. Our `exl3.cu` has no such ring (no prefetch or `slice_len` code), so it is not exposed. Apply the rule if EXL3-4 adds one.
- **Compiler warning worth keeping:** `091091e` reports AMD clang 23/24 miscompiling `__builtin_bit_cast(half2, prev[i])` on a vector element, which took prefill perplexity from 3.97 to 34.3 on gfx1201. Not shown for gfx90a or our ROCm 6.2.
- **Zen 5:** EPYC 9655 has no E-cores, so the hybrid placement change does not apply. The general rule, keeping the GPU host thread off worker cores, does: upstream documents 11-32 tok/s unpinned against 30-36 with a reserved core on a Ryzen 7900X and RTX 4090.

## Derived Actionables Ledger

| Actionable ID | Source | Owning Handoff | Proposed Task / Probe / Decline | Hardware Target |
|---|---|---|---|---|
| A-D01-1 | intake-3682 | INF-50 | **Integrate before any RadixArk Qwen4 trial:** per-draft `mean`/`attn_mix` via flag and `dflash.target.feature_source`, default mean. Reject `attn_mix` at index `n_layer` until defined. Gate: incoai draft output unchanged on default | MI210 + Zen 5 |
| A-D01-2 | intake-3682 | INF-50 | **Probe, only if the deferred DFlash2 port reopens:** paired mean vs mix acceptance on Qwen4 Q8_0, against the built-in MTP head; record HC fusion counts | MI210 first |
| A-D01-3 | intake-3691 | INF-65 | **Probe:** apply the 34030 allocator hunk on an experimental branch. Compare compute-buffer MiB, fusion counts and output on DS41, Qwen4 and 27B. Drop it if no buffer shrinks | MI210 + Zen 5 |
| A-D01-4 | intake-3691 | INF-65 | **Monitor:** never sync 33721 without 34030 | Both |
| A-D01-5 | intake-3692 | INF-65 | **Probe:** one-row NaN, all `-inf` and finite `-FLT_MAX` cases for `TOPK_MOE` 256x8 and 128x8, asserting distinct ids. Expected: champion passes, v11 fails the NaN row | MI210 |
| A-D01-6 | intake-3692 | INF-65 | **Decline** porting the NaN `TAKEN` marker: our bitmask already separates state from score | MI210 |
| A-D01-7 | intake-3693 | INF-80 | **Decline** as an EXL3-4 source: wave32 only. Keep the tail-prefetch clamp as a test rule | MI210 |

## Dive-Surfaced Sources

PR numbers below appear in the fetched text; their URLs are expanded from those numbers.

| URL/ID | Bearing Entry | What It Would Settle | Recommend |
|---|---|---|---|
| https://github.com/ggml-org/llama.cpp/pull/33695 | intake-3682 | Qwen4 DFlash2 conversion path and the competing target-keyed tap rule; needed to convert the RadixArk draft | ingest-and-dive |
| https://github.com/ggml-org/llama.cpp/pull/33721 | intake-3691 | Which explicit in-place ops upstream removed; patch already read here | decline |
| https://github.com/ggml-org/llama.cpp/pull/30927 | intake-3682 | Origin of the upstream mean tap; we already have an equivalent | decline |
| https://gist.github.com/mercant1982/1deb94b0e80e3f319f58b78f1c8b42a0 | intake-3682 | Sampler-lifetime fixture for a self-test we do not plan to port | decline |

Artifact audit: clean
