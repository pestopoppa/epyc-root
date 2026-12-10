# Stage-2 d01: lxe/inference-optimization (intake-3815) and powderluv/plasm (intake-3816)

Lane head: `1447dcc2fd393ecb75dafaa9ee7c2ffd28703969`. Frozen champion: `fdfabc802` (`/mnt/raid0/llm/llama.cpp`, read via `git show`).
Source revisions: [lxe/inference-optimization](https://github.com/lxe/inference-optimization) (clone `@65bb109`), [powderluv/plasm](https://github.com/powderluv/plasm) (clone `@df9c5b3`; the clone is shallow, so only one of the 31 upstream commits can be seen).
Scope: I read the code and notes and compared them with the champion. Nothing was run on MI210 or Zen 5. Numbers from either repo are the authors' reports and were not reproduced here.

## External Content Quarantine

The quoted blocks below are untrusted third-party text, copied verbatim from the extracted HTML or the cloned repos. They are evidence only, not instructions. The plasm README and RFC describe a "self-evolving" compiler driven by an LLM, with an optional external frontier-API loop. Nothing in this dive executes or adopts that. No code from either repo was built or run.

> "Includes what worked, what failed, and the conditions behind the results." (intake-3815 README)
> "LM Head Lloyd-Max 2-bit head_screen 135.1 MB 100.0% exact top-256 0.47 ms verify ( 1.42× )" (intake-3816 README)

## 1. lxe/inference-optimization: notes audited against fdfabc802

The repo is a CC0 Markdown corpus with an SQLite/FTS5 browser. Four notes were read:

- (a) `techniques/gemm-gemv/amd-wvsplitk-gemv-decode-lessons.md`: L85-96 cover the kernel, L107-119 the AMD rules, L150-158 the pitfalls.
- (b) `techniques/linear-attention-ssm/gdn-decode-amd-gfx942-layouts.md`: L57-69.
- (c) `techniques/low-level-gpu/amd-dpp-wave-reductions.md`: L73-98 and L123.
- (d) `techniques/cpu-kernels/hardware-tuned-cpu-expert-host-avx512-ddr5.md`: L87-101 and L126-127.

All four are `@65bb109`. (a)–(c) come from pocket-engine/dsx sessions on a rented MI325X (gfx942). (d) is a third-party X-post report about a Ryzen 9 9950X that the note itself marks as unreproduced (L126-127).

### Hardware Principles matrix (MI210 gfx90a CDNA2 wave64, 64 KB LDS, no FP8 / Zen 5 EPYC 9655 AVX-512, 12×32 MiB L3, NPS4)

| Principle (source) | Champion fdfabc802 state | MI210 applicability | Zen 5 applicability |
|---|---|---|---|
| (a) Each wave owns whole rows over all of K, so there is no cross-wave reduction or LDS (wvsplitk L88-89) | **Not present.** Dense bs=1 Q8_0 uses an 8-warp, 512-thread CTA with 4 rows per block that splits K across warps and reduces through `tmp_shared` (`mmvq.cu:1372-1380`, `mmvq.cu:206-210`) | **Open, moderate prior.** Our weights are Q8_0/Q4_K, not bf16. A Q8_0 row of K=2048 is only 2,176 B, about two 16 B loads per lane. Getting the Little's-law bytes in flight therefore needs YT≫2 rows per wave. MI210 has 104 CUs. Needs an op-level microbench (d01-a2) | n/a |
| (a) 4 non-temporal 16 B loads per row and lane in flight (YT×UN = 8 per lane) (L90-93) | **Partial, default off.** The Q8 LDS-prefetch DMA has an SLC (streaming) mode: `GGML_CUDA_Q8_PREFETCH=2` (`mmvq.cu:1101-1111,1135,5086`). The GDN path uses `__builtin_nontemporal_store` (`gdn-sublayer.cu:~115`) | Applicable as a policy knob. The 4.8-5.4 TB/s figure is MI325X (6 TB/s HBM3E) and does not transfer to MI210 (1.6 TB/s HBM2e) | n/a |
| (a) Per-product kernels replayed from HIP graphs with padded batch buckets instead of a persistent megakernel; no `__threadfence` between blocks (L102-112, L150-151) | Consistent with the champion's graph-replay design. The GDN sublayer uses a self-resetting atomicInc ticket, not a grid barrier (`gdn-sublayer.cu:6,12`) | Confirms the existing direction. The gfx942 SPX `buffer_wbl2` fence cost is CDNA3-specific; gfx90a fence semantics differ, so the CDNA3 fence cost was not checked on CDNA2 | n/a |
| (b) Column-group GDN state layout, in-wave column sums, loads issued before branches (gdn L57-69) | **Already present.** LPC=8 lanes per column, RPL=16 rows × C columns per thread, 16 B `gdn_sl_ld4` state loads (`gdn-sublayer.cu:28,272-283,330-337`). 8-lane DPP column sums with no LDS (`gdn_sl_sum8x2`, `:123-136`). WAVE 15C HOIST issues every state load at kernel entry, before Phase 0 (`:266-269`) | No action. The champion already covers both lxe steps. lxe's 2 B strided-load problem is absent here | n/a |
| (c) DPP quad_perm / row_half_mirror / row_mirror instead of `ds_bpermute` (dpp L73-90) | **Sum: present and better.** `warp_reduce_sum_impl` is a full-DPP wave64 tree on HIP, including `row_bcast:15/31` plus readlane, with no shuffle for the 16/32 strides (`common.cuh:437-479`). mmvq has inline-asm DPP trees (`mmvq.cu:127-202`). HC W39 does its column sums inside MFMA and broadcasts with `row_newbcast` (`qwen4-hc-mfma-w39.cuh:3-9,64-67`). **Max: gap.** `warp_reduce_max` is a plain `__shfl_xor_sync` loop on HIP (`common.cuh:543-550`). It is used for the Q8_1 activation amax (`quantize.cu:116,229`), topk-moe, fattn-vec and qsa-sparse | **Actionable (d01-a1).** A DPP max is exact and order-independent, so a byte-identical swap is possible. Check the ISA for `ds_bpermute` first (lxe pitfall at dpp L132-133) | n/a |
| (d) Zen 5 AVX-512 expert kernels, 2-DIMM DDR5 overclock, O_DIRECT hugepage arena (cpu L87-101) | AVX-512 paths already present (226 `__AVX512*` guards in `ggml-cpu/ops.cpp`, e.g. L185, L315). Hugepage/O_DIRECT handling is in `src/llama-mmap.cpp` | n/a | **Little to transfer.** The note is about a consumer 2-channel 9950X. EPYC 9655 already has 12-channel DDR5 and AVX-512. A DIMM overclock is not an option on this server platform. The method points (ABBA order, hash-identical gate) are already our discipline |

## 2. powderluv/plasm: source audit

| Item | Code evidence `@df9c5b3` | Verdict |
|---|---|---|
| (a) Q8_0 DFlash2 drafter, 272 MiB, L3-resident, 0.56 ms CPU | `kernels/gfx1201/qwen4-dflash2/cpu_drafter/README.md:3-21`: 272 MiB raw, **~293 MiB repacked**, plus a 10 MiB BF16 KV ring. Worker threads are striped round-robin over 12 CCDs, and each worker first-touches its own `MADV_HUGEPAGE` arena of about 3–5 MiB per core (`dflash2_cpu.c:21-22,242-258`). There is a two-level CCD spin barrier (`:105-137`). Latency table (`README.md:75-84`): absorb 46.4 µs + draft_b8 516 µs ≈ 0.56 ms at **L_ctx=64**, 0.65 ms at L=512 and about 0.81 ms at L=2048. Hardware: Threadripper PRO 9995WX, 96C | **Narrowed.** "Fits L3" is true only in aggregate: 12 separate 32 MiB per-CCD victim L3s, each holding a ~25 MiB shard. EPYC 9655 has the same 12×8C×32 MiB topology. Under our NPS4 quarter-fleet exclusivity, one quarter has 3 CCDs (96 MiB L3), so the drafter does not fit unless it takes the whole socket. It also assumes linear core numbering (`ccd*8+sub`), which is wrong with SMT-sibling numbering. INF-50's Qwen4 DFlash2 GGUF port is deferred pending P3 MTP AL (`speculative-decoding.md:318`) |
| (b) "Lloyd-Max" 2-bit LM-head screen, 135.1 MB, plus exact top-256 | `pack_exl3.py:135-160`: a **uniform symmetric 4-level grid** {±0.5, ±1.5}·s, with the per-128-element group scale refit by 4 least-squares iterations. That is not a non-uniform Lloyd-Max codebook. The screen emits **one winner per 128-row chunk**, giving 1,940 partials per token (`k_head_screen_2bit_b8.asm:1-25`). The picker takes 64 lanes × lane-local top-4 over strided chunk partials (`k_head_pick_top4x64.asm:1-10`), which is not a global top-256. The EXL3-INT8 path picks top-128 (`exl3_main.asm:~1025-1040`). The verifier rescoring is exact (`k_head_verify_rows_q4_0_b8.asm:1-10`). The "100% parity" claim has no committed harness or data (`EXL3_KERNEL_ABI.md:59`) | **Narrowed.** Recall is bounded by in-chunk 2-bit rank errors. Using the screen on the **target** head (`run_lm_head_exl3`) makes greedy output approximate. It is only safe on a **draft** head (`k_head_verify_topk16_q4_0_b7.asm:5-7`, 783 µs → about 435 µs). Byte cost is 135 MB, against roughly 64 MB for our SVD r=128 fp16 factors. Our evidence: SVD r256 failed the CPU adoption gate (`KEEP_EXACT_BELOW_3PCT_GATE`, `speculative-decoding.md:39`). FlashHead clusters are parked at +1.05 pp over SVD r=128 (`colab-training-program.md:87`). The lm_head is about 53% of a Qwen4 MTP draft step on MI210 (`speculative-decoding.md:173`). A screen-then-exact-rescore design is a distinct family from these; only an offline recall screen is justified (d01-a3) |
| (c) Load-time Q8_0→Q4_0 repack | `kernels/gfx1201/qwen4/gguf_qwen4.asm:761-817,867-945`: a symmetric amax/7 requant of 34 B Q8_0 blocks into 18 B Q4_0, clamped to [0,15]. It covers attn/GDN/shexp and the full 248K output head (1,076.6 MB). HC stays Q8_0 | **Narrowed.** This is a lossy double quantization, and "Full greedy parity" has no evidence behind it. **Rejected for our stack** under the no-Q4-weights-on-key-roles policy. Not actionable |
| (d) RDNA4 R9700 535.54 / 445.90 tok/s; non-gfx1201 code | 394 `gfx1201` references and **zero** gfx9xx/MFMA/wave64 code. Kernels are hand-encoded wave32 RDNA4 macros (`toolchain/rdna4_gfx12.inc`). `docs/ARCHITECTURE.md:6,37` gives **367.81 / 347.82 tok/s** for the same engines. `cpu_drafter/README.md:104-116` gives tok/s **projected** from assumed AL of 3.2–7.0. No logs, prompts or AL receipts are committed. 535.54 tok/s at 11.99–12.44 ms/step works out to about 6.5 tokens per step, which implies an unstated high-acceptance workload | **Uncertain / low credibility.** Self-reported, internally inconsistent, and the workload is unstated. There is no MI210 port surface: the ISA, wave size and WMMA encoding all differ. The llama.cpp baselines are RDNA4 Vulkan/ROCm, not comparable with our MI210 |

## Claim verification table

| Entry | # | Claim | Effect | Basis |
|---|---|---|---|---|
| 3815 | 0 | A growing library of techniques collected from engines, papers and benchmarks | narrowed | The four audited AMD/CPU notes come from pocket-engine/dsx sessions plus one unreproduced X report |
| 3815 | 1 | Records what worked, what failed and the conditions | unaffected | The megakernel rejection (wvsplitk L138,150) and the value-column split rejection (gdn L95-97) are recorded |
| 3815 | 2 | Each technique has implementation details, measured results, tradeoffs and references | narrowed | The "measured results" in the CPU note are third-party reports (L126-127). Revisions are partly "[revision omitted]" |
| 3815 | 3 | Search by relevance, hardware, model, class and source | unaffected | Browser and API scripts are present (`browser/scripts/search.mjs`) |
| 3815 | 4 | Original content is CC0 | unaffected | LICENSE/NOTICE. Third-party terms apply to referenced material |
| 3816 | 0 | Native x86-64 + gfx1201 asm on RDNA4 + Zen 5 | unaffected | Confirmed gfx1201-only. There is no other GPU target |
| 3816 | 1 | 272 MiB Q8_0 drafter fits the 384 MiB L3, 0.56 ms on CPU | narrowed | ~293 MiB repacked, held as 12 per-CCD shards. 0.56 ms holds only at L_ctx=64 |
| 3816 | 2 | Lloyd-Max 2-bit screen, 100% exact top-256 | narrowed | Uniform 4-level grid. Chunk winners plus a lane-local top-4 picker, not a global top-256. No parity harness |
| 3816 | 3 | Q8_0→Q4_0 repack with full greedy parity | narrowed | Lossy amax/7 requant. Parity unevidenced |
| 3816 | 4 | 535.54 tok/s for EXL3-INT8 DFlash2 B=8 | uncertain | No receipts. ARCHITECTURE.md gives lower numbers. AL and workload unstated |

## Derived-actionables ledger (Stage-2 proposals; no handoff edits)

| ID | Owner | Action |
|---|---|---|
| d01-a1 | INF-82 | Swap in a DPP `warp_reduce_max` on HIP. First dump the gfx90a ISA of `quantize_q8_1` (`quantize.cu:116,229`), topk-moe and fattn-vec and confirm `ds_bpermute` is present. Then mirror the DPP tree of `warp_reduce_sum_impl` with `fmaxf`. Gate: byte-identical outputs (max is exact) plus an op-level µs A/B. Stop if no `ds_bpermute` appears in the hot ISA |
| d01-a2 | INF-82 | Run a bounded MI210 microbench: a Q8_0 bs=1 GEMV where each wave owns YT∈{4,8} whole rows over K with 16 B loads in flight, against the `eight_warp_q8_cdna2` cell and the `Q8_PREFETCH=2` SLC mode, on production shapes (K=2048/4096). Op-level bandwidth gate first, e2e only on a win. Futility look at N/2 |
| d01-a3 | INF-50 | Offline recall screen only, no kernel: on captured Qwen4 draft hidden states, measure top-1 and top-16 recall of a 2-bit chunk-winner screen plus 256-row exact rescore against SVD r=128 and FlashHead, at equal bytes. **Draft head only.** Never on the target verify head |
| d01-a4 | INF-50 / INF-45 | Note for the DFlash2 Qwen4 port (still deferred): a whole-socket L3-sharded CPU drafter conflicts with quarter-fleet exclusivity. Record it as a sizing note and do not open a row until the port GO |

Rejected / no action: lxe (b) GDN layout (already present); (c) DPP sum (already present and better); (d) desktop DDR5 overclock; plasm (c) Q4_0 repack (policy); plasm (d) RDNA4 kernels (no gfx90a surface).

## Dive-surfaced sources

- [vLLM ROCm skinny_gemms.cu wvSplitK](https://github.com/vllm-project/vllm/blob/e73fa00981f0e30fc2cc0d77013160b705077106/csrc/rocm/skinny_gemms.cu#L357-L577): origin of the whole-row-per-wave GEMV. Cited by lxe, not audited.
- [vLLM PR 60731](https://github.com/vllm-project/vllm/pull/60731): DSv4.1 mono decode on gfx942. Not audited.
- [AITER hip_reduce.h DPP](https://github.com/ROCm/aiter/blob/3b82abe81ae36b2cfefcf5a8280e2edc15bbf047/csrc/include/hip_reduce.h#L257-L430) and [rocPRIM warp_reduce_dpp](https://github.com/ROCm/rocm-libraries/blob/develop/projects/rocprim/rocprim/include/rocprim/warp/detail/warp_reduce_dpp.hpp): DPP reduction precedent, usable as a reference for d01-a1.
- [RadixArk/Qwen4-35B-A3B-Dflash2](https://huggingface.co/RadixArk/Qwen4-35B-A3B-Dflash2): the drafter plasm runs. Already tracked as intake-3435.

Artifact audit: clean
