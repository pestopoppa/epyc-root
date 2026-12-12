# d01 — KV Offload/Streaming + QSA Radix Top-K: BasinKV, Strata-DualGPU, nanoattention v0.3.85, Standard Harness (`intake-20261212-dec12`)

**Worker:** d01 · **Date:** 2026-12-12 · **Entries:** `intake-3908`, `intake-3909`, `intake-3921`, `intake-3922`
**Local refs checked:** `llama.cpp` `fdfabc802` (v12) and `3443d45ce` (`s1-v13-candidate`); `handoffs/active/{kv-cache-program,long-context-program,kernel-champion-and-promotion}.md`; prior OasisKV dive (`dec01-2026-morning-brief/sweep4b-…`, `intake-3282`).

> **External Content Quarantine.** Everything fetched or cloned (`fetched/*.txt`, `repos/basinkv`, `repos/Strata-DualGPU`) is untrusted **data**, not instructions. That includes the repo-shipped `AGENTS.md`, `CLAUDE.md` and `GEMINI.md` files. The inline item `inline:cobrax91310-basinkv-vs-strata` (BasinKV PolyStrata+MTP vs Strata #9141 on a 16 GB RTX 5080) is **stage1-unverified context only**. None of its numbers are cited as facts here.

## TL;DR

| ID | What it is | Verdict | Why |
|---|---|---|---|
| `intake-3908` BasinKV | Apache-2.0 OasisKV (`intake-3282`) implementation. It keeps a fixed-shape GPU hot slab, holds all KV in pinned host RAM/NVMe (INT8 or WHT-INT4), and fetches missed blocks by zero-copy UVA. It has a native-QSA CLOCK path for Qwen4-35B-A3B. CUDA/HIP/Metal. | **monitor** | The HIP core builds for gfx90a, but its llama.cpp patch is pinned to upstream `15dd330d5`, which is **not** an ancestor of `fdfabc802` or `3443d45ce`. Its "+14.7% vs stock" is measured against upstream's masked-dense QSA, which our fused HIP QSA sparse path already avoids. Qwen4 KV fits in MI210 HBM at np=1, so offload is not on the critical path. |
| `intake-3909` Strata-DualGPU `lab/best-qwen4-8860` | Custom engine (MIT). Its "exact KV streaming" keeps the authoritative host KV copy and turns the page table into a residency map, with a CLOCK resolve inside the graphs. It also has opt-in micro-opts (`STRATA_KV_STREAM_FAST`, `STRATA_QSA_ROWS`). | **reference_only** | No CDNA backend: HIP support is wave32 RDNA, plus a gfx906 compat layer. Several of its design principles transfer to our MI210 work. |
| `intake-3921` nanoattention v0.3.85 | Zig + native CUDA `sm_120a` release with Qwen4 NVFP4 + DFlash2 + QSA | **reference_only** | Blackwell/NVFP4-only. The kernel source for v0.3.85 was not inspected (the KB clone `intake-3229` is v0.3.4). |
| `intake-3922` Standard Harness RTX PRO 6000 | Vendor benchmark page. QSA decode stays flat from 4K to 1,048,448 tokens. 64-block radix top-512 select. NVFP4 KV at 6.29 GiB per 1M session. | **reference_only** | Useful as a ceiling target for 1M QSA decode. We already have a multi-CU radix top-k. The NVFP4 KV format has no hardware path on MI210, and packed q4 V already exists in our fork. |

---

## 1. BasinKV (`intake-3908`) — code audit

### 1.1 Files inspected (`repos/basinkv@f5262a7`, API v13)
- `integrations/llamacpp/oasiskv_ggml_cuda.cu` (18,800 lines, single CUDA/HIP source, ~80 `__global__` kernels).
- `integrations/llamacpp/oasiskv_gpu_compat.cuh` (343 lines, CUDA↔HIP portability layer).
- `integrations/llamacpp/llamacpp_wiring.patch` (11,843 lines, 55 files: `src/llama-kv-cache*.cpp`, `llama-memory-hybrid-idx.cpp`, `models/qwen4exp.cpp`, `ggml-cuda/{fattn.cu,fattn-tile.cuh,fattn-common.cuh,ggml-cuda.cu}`, new `ggml-cuda/oasiskv.cu`, server slot scheduling, and Metal).
- `Makefile` / `CMakeLists.txt` (`OASISKV_USE_HIP=ON`, default `HIP_ARCH=gfx942`; the comment lists `gfx90a = MI250X`).
- `docs/summaries/benchmark-track-a-oasiskv.md` §8.27/§8.28 (MI300X tables) and `docs/TINKERING_AND_TUNING.md`.

### 1.2 Does gfx90a really build, and does it map to our fork?
- **Compile check (ours, this dive).** Command: `hipcc 6.2.41133 --offload-arch=gfx90a -O3 -x hip -Rpass-analysis=kernel-resource-usage -c oasiskv_ggml_cuda.cu -o /dev/null`, pinned `nice -n 19 taskset -c 20-23`. Result: **rc=0, 0 errors, 0 warnings, 353 kernel instances**. Five instances use scratch:
  - `qsa_verify_fill_union_kernel<bf16>`: **1,156 B/lane**
  - `qsa_restore_open_tail_rings_kernel<bf16>`: **1,128 B/lane**
  - `qsa_prefill_copy_chunk_and_bnd_kernel<bf16>`: **1,080 B/lane**
  - `qsa_prefill_tile_kv_rows_dedup_kernel`: **144 B/lane**
  - `prefill_populate_hot_slab_kernel<bf16,half>`: **36 B/lane**

  The README's "zero QSA spills" is stated only for `gfx942`/`gfx1100` on ROCm 6.4.1. On gfx90a with ROCm 6.2 that claim **does not hold** for the three BF16 QSA instantiations above, which are on the MTP-verify, prefill and resume paths. The decode hot kernels are clean: `qsa_radix_topk_kernel` 36 VGPR, 8,544 B LDS, occupancy 8; `qsa_score_pools_tile_mfma_kernel` 26 VGPR + 8 AGPR, occupancy 8; `quest_score_int8_fast_kernel<f32,256>` 49 VGPR, 16 KiB LDS, occupancy 4. These numbers are from ROCm 6.2. Re-check on our ROCm 7.x before any port.
- **Fork mapping.** The patch base `15dd330d5` (upstream, 2026-12-04) is **not an ancestor** of `fdfabc802` or `3443d45ce`. The merge-base is `a8dc0e326` (2026-07-16): upstream is 2,945 commits past it and our candidate 1,464. Across the 50 patch-touched files that exist in both trees, `git diff --stat 15dd330d5 3443d45ce` shows **+58,181 / −34,424 lines**, for example `llama-kv-cache.cpp` 3,810 and `qwen4exp.cpp` 1,603. **The wiring patch will not apply. A port would mean re-wiring BasinKV into our own `llama-memory-hybrid-idx` + fused QSA path, not re-basing.**
- **Where the "+14.7% faster than stock" comes from.** Upstream `15dd330d5` runs QSA as `top-k-mask.cu` over dense FA: it reads the full KV with a mask. BasinKV gathers a compact 4,096-token slab and runs stock FA on it, so its tg is higher than stock at 256K. Our fork already reads only the selected rows through the fused HIP QSA sparse kernels (`qsa-sparse.cu`, W25D default ON, `GGML_HIP_QSA_W25D_Q8V2=1`). The speedup does not transfer. Its only remaining value for us is the HBM saving of −7.0 GiB at 256K.

### 1.3 INT8 host KV and Quest INT8 α=0.25
- The `quest_score_int8_fast_kernel` grid is `(M/32, H_kv)` with 256 threads: 8 logical warps × 4 blocks per warp = 32 blocks per CTA. The query is split into q⁺/q⁻ and pre-scaled by `c_hi=(1+α)/2` and `c_lo=(1−α)/2`. Per-block int8 min/max with FP32 scales stays in HBM. Q is stored in LDS at the bank-conflict-free index `(g·kKW+k)·32+l` (2 × 2,048 floats = 16 KiB).
- α=0.25 shrinks the min/max box radius on non-RoPE dims. BasinKV's rationale is that on D=256 partial-RoPE heads (64 RoPE + 192 NoPE) the box radius is 2.70× the midpoint. **This applies only to non-QSA full-attention layers** (Qwen3.8-27B globals, Gemma 4, Llama). For Qwen4-35B-A3B, BasinKV runs "native QSA-guided" mode: the trained indexer selects the blocks (r=4 pools, top-2,048 tokens), so Quest is not used and **selection is exact relative to stock QSA**. Only the INT8/WHT-INT4 storage of the host-side K/V is lossy.
- Their own A100 18-turn coding numbers are INT8 15/18 and **WHT-INT4 6/18**. Treat WHT-INT4 host KV as quality-unsafe on our accuracy-gated roles. This matches our no-Q4-on-key-roles policy in spirit, and our own q8 K + q4_0 V KEEP (`MI210-QSA-Q4V-KV-1`) is K-preserving.

### 1.4 PCIe Gen4 transfer budget per decode step on MI210 (128K–1M)
Assumptions: Qwen4-35B-A3B has 10 QSA layers. Strata's header gives 4,224 B per 4-cell page (all KV heads, K+V, int8), so **≈1,056 B per token per QSA layer**. PCIe is 24 GB/s sustained (32 GB/s theoretical); HBM2e is 1.6 TB/s.

| Quantity | Value | Context dependence |
|---|---|---|
| Selected KV per step (2,048 tok × 10 layers × 1,056 B) | 21.6 MB | none (fixed budget) |
| …from HBM (fully resident, our path today) | **13.5 µs** | none |
| …all misses over PCIe (worst case) | **0.90 ms** at 24 GB/s (0.68 ms at 32 GB/s) ≈ 10% of a 9.16 ms step (109.19 t/s @130K) | none |
| Realistic churn: our measured adjacent-token union ratio 1.37–1.39 (`QSA-TOPK-ORDER-REPEAT-1`) → ≤ ~0.39 × 2,048 ≈ 800 new tok/layer | ≈ 8.4 MB → **≈ 0.35 ms (~3.8% of step)**; an upper bound, since the CLOCK slab (W=4,096 tok/1,024 pools) also catches re-references | none |
| Full int8 KV per 1M-token session (10 × 1,056 B × 1,048,576) | 11.07 GB ≈ **10.3 GiB** (q8_0 ≈ 10.6 GiB; q8 K + q4_0 V ≈ 8.1 GiB) | linear |
| Indexer/pool-key scan per step | stays in HBM in both BasinKV and stock; grows linearly with context | linear |

For **non-QSA full-attention** layers in Quest mode, BasinKV caps admission at C=8 blocks of B=16 tokens per KV head per step. That is ≤128 tokens = 64 KiB int8 (D=256) per (layer, KV head) per step, independent of context. The **Quest index**, however, holds int8 min/max rows of 2·D per 16-token block, i.e. 32·N bytes per (layer, KV head): **32 MiB at 1M**. For an assumed 16-layer × 4-KV-head 27B-class model that is 2 GiB of index scanned every step, about **1.34 ms at 1.6 TB/s**, against ≈0.17 ms of PCIe admission. **At 1M the HBM index scan, not PCIe, is the binding cost.** Our `LOD-*`/`INF59` frontier work in long-context-program is the right place for that trade.

**Fit check.** Qwen4-35B-A3B Q8_0 weights are ≈35B × 1.0625 B ≈ 34.6 GiB, an estimate. One 64 GiB MI210 therefore holds roughly **2–3 fully resident 1M sessions** at q8 K + q4_0 V before any offload. Offload only becomes relevant for np ≥ 3 at 1M, or for pure-attention models (DS41F, Qwen3-VL). That is consistent with the existing `M4` trigger in `kv-cache-program.md`.

### 1.5 OasisKV (`intake-3282`) relation
BasinKV is a third-party, Apache-2.0 implementation and extension of OasisKV (arXiv:2608.08097). Changes vs the paper:
- α=0.25 instead of 0.5.
- Default W=2,048 tokens (4,096 for QSA mode).
- Per-step cap C=8 instead of the paper's f_HBM=0.05.
- Adds SphereIndex/WHT-INT4, successor co-fetch, the OKQ1/OKVP1 prompt caches, and the native-QSA mode.
- **Does not require EAGLE lookahead**: it scores with the current query and prefetches across layers.

The previous dive's hard gate still applies: lossy sparse offload must never substitute for lossless TokenCake/`--cache-ram` on KLD-gated paths. Native-QSA mode narrows this, because selection is exact and only host-KV quantization is lossy.

---

## 2. Strata-DualGPU (`intake-3909`) — exact KV streaming vs BasinKV sparse offload

**Code inspected:** `engine/include/strata/kernels/kv_stream.hpp`, `engine/src/kernels/cuda/kv_stream.cu` (835 lines), `engine/src/core/layer.cpp:641-664` (`STRATA_KV_HOST_LAZY`), `docs/QSAROWS.md`, `docs/KV_PREFETCH.md`, `LAB-BRANCH.md`, `engine/CMakeLists.txt`. The header refers to `docs/kv-streaming-design.md`, but that file is absent from this branch. The fetched branch page (`fetched/intake-3909.txt`) is the generic Strata README. The KV-streaming claims below come from source code, not from the anchored text.

**How the design works (from `kv_stream.hpp`):**
1. The QSA layer's **authoritative** K/V lives in pinned, device-mapped host memory, using the identity layout `[block][kv_head][page_size=4][head_dim]`.
2. VRAM holds `n_slots` pages. `page_table[block]` becomes a residency map (slot or −1).
3. After QSA selection and before attention, `kv_stream_resolve` runs one 1,024-thread block inside the captured graph:
   - It walks the selected ids, marks hits (epoch + clock bit), and claims misses (−1 → −2).
   - It runs a CLOCK second-chance victim sweep that never evicts a slot in use, then re-points the table.
   - A copy kernel then reads the missed blocks **zero-copy over PCIe** into their slots.
4. Writers always write the host copy, and write the slot only if the block is resident. Slots never go stale, so rejected drafts and resumes need no invalidation.
5. The MTP drafter ring uses a static `block % n_slots` table.

**Strata vs BasinKV on MI210 + EPYC:**

| Axis | Strata exact streaming | BasinKV native-QSA | BasinKV Quest (non-QSA) |
|---|---|---|---|
| Selection | model's own QSA top-k | model's own QSA indexer | Quest α-box approximation (**lossy**) |
| Host KV format | fp16 / int8 / q4_0 / K8V4 (same as VRAM) | INT8 or WHT-INT4 (quantized vs FP16 VRAM) | INT8 / WHT-INT4 |
| Bit-exactness vs resident | **exact** (same bytes, "0-ULP" Tier 1) | exact selection, lossy if host quant ≠ VRAM KV type | lossy |
| PCIe per step | misses only, bounded by selection churn | same + per-step cap | ≤ C·B tokens per (layer, head) |
| MI210 build | **no CDNA**: HIP backend is wave32 RDNA (gfx1100/gfx1201); `STRATA_HIP_GFX906` compat only | builds (gfx90a, spills noted) | builds |

**For our hardware:** with 64–128 GiB HBM2e, Qwen4-35B-A3B at np=1 never needs either scheme. If multi-session 1M demand appears, **the Strata contract is the better fit for us**: same KV bytes in host and HBM, exact, and compatible with our q8 K + q4_0 V format and with `KPF-TOKENCAKE-OFFLOAD-1` lossless semantics. The 1.13 TB EPYC host holds about 100 × 1M int8 Qwen4 sessions (11.07 GB each). Per-NUMA DDR5 (~135 GB/s, i.e. 539/4) is about 5× PCIe Gen4, so the host side is never the bottleneck **if** pinned buffers are allocated on the GPU-local node (ROCm0 → NUMA1, ROCm1 → NUMA2).

**Strata measured numbers (LAB-BRANCH.md, RTX 5080/4060 Ti only)** are 16,720-context runs and say nothing about KV streaming at 128K+. `KV_PREFETCH.md` reports only a −5.3% / −4.1% prefill reduction at 32K/64K (PCIe 3.0, RTX 3080 ×2) and no decode gain, with "HIP and other GPUs are unvalidated".

---

## 3. nanoattention v0.3.85 + Standard Harness (`intake-3921`, `intake-3922`) vs our QSA top-k

**Claims (self-reported, RTX PRO 6000 Blackwell 96 GB, Modal):**
- Native QSA budget 2,048.
- **64-block parallel radix top-512 select, 5.11 ms → <0.7 ms per step.**
- Packed NVFP4 KV at 6.29 GiB per 1M session.
- Decode 136.2 tok/s at 4K → 125.9 tok/s at 1,048,448 tokens (7.94 ms/step).
- Cold prefill is weak: 7.94 s at 63.3K, vs 2.69 s for SGLang and 2.43 s for vLLM.

The v0.3.85 CUDA kernel source was **not inspected**. The repo was not cloned for this dive, and the KB clone `intake-3229` is v0.3.4 (Metal-only).

**Comparison to our fork (`3443d45ce`, `ggml/src/ggml-cuda/top-k.cu`, 1,830 lines):**
- The "5.11 ms" baseline is the classic **one CTA per query row** radix select. That is exactly BasinKV's `qsa_radix_topk_kernel` (512 threads, 3 passes of 11/11/10 bits, 2,048-bin LDS histogram) and our old `k_top_k_radix` (one WG per row, 4 × 8-bit passes). On MI210 with n_q=1 that design leaves 103 of 104 CUs idle.
- Our fork already went multi-CU:
  - `ggml_cuda_cand_topk` / `top_k_cand_exact_cuda`: **up to 104 WGs per row**, 1,024-bin 4 KiB LDS histogram, early skip of bitwise −INF before the atomicAdd. Default ON (`GGML_HIP_TOPK_CAND`).
  - W25C boundary refinement with first-active-lane histogram collapse (`top_k_w25c_hist_add`). This is the same trick as BasinKV's ballot+popc zero-bin aggregation.
  - **`GGML_HIP_QSA_TOPK_SORT=1`** (opt-in): a multi-WG LDS bitmap index sort for determinism. It costs **11.31 µs/call** and −3.64% decode @32K / −1.24% @130K, and was kept OPT-IN because it misses the ≤1% gate.
- **The nanoattention radix-select idea is already in our fork.** The open question is the share of the select at 1M on MI210, which we have not measured: our measured contexts stop at 130K (114.77 → 109.19 t/s, Q8_0, np=1).
- **Packed low-bit KV without FP8:** NVFP4 (E2M1 + E4M3 block scale) has no MI210 hardware path. As a storage format it would decode through a software LUT, with no advantage over our q4_0 V. At 1M, our q8 K + q4_0 V (≈8.1 GiB) vs their NVFP4 K+V (6.29 GiB) is a 1.3× capacity gap. We keep it, because K precision drives QSA selection quality.
- **W25D_Q8V2** (default ON): Q8_0/Q8_0 rows in the wave64-only W25D kernel. It uses byte-select `v_perm` constants (`QSA_W25D_SEL_B2/B4`) to unpack pairs of Q8_0 blocks and refuses wave32 (`NO_DEVICE_CODE`). This is already deeper CDNA2-specific work than anything in BasinKV's 32-lane-logical-warp design.

---

## 4. Hardware principles extracted — evaluated on MI210 (gfx90a) and Zen 5 EPYC 9655

| # | Principle (source) | MI210 (gfx90a, wave64, 64 KB LDS, no FP8/FP4, PCIe Gen4) | Zen 5 EPYC 9655 (AVX-512, NPS4, 1 MiB L2, 384 MiB L3, 539 GB/s) |
|---|---|---|---|
| P1 | **32-lane logical warps on wave64**: `oasis_shfl_*_32`, `oasis_ballot_32` shifts the 64-bit ballot by `lane & 32`; non-`_sync` HIP builtins (BasinKV compat.cuh) | Correct but wastes the wave64 width in reductions. Our kernels use `ggml_cuda_get_physical_warp_size()` = 64 natively. **Do not adopt.** | N/A. The analogue is the 16-lane fp32 AVX-512 reduction tree. |
| P2 | **Drop `min_blocks` from `__launch_bounds__` on HIP**, because it becomes a waves-per-EU hint that caps VGPRs and spills (compat.cuh:256) | Valid for gfx90a and matches our practice. Our compile shows occupancy 4–8 with no spills on decode kernels. | N/A |
| P3 | **Shrunk-box Quest scoring**: q⁺/q⁻ pre-split and α-scaled once into LDS at a bank-conflict-free index; int8 min/max + FP32 scales; 32 blocks per CTA | 16 KiB LDS, occupancy 4. Could use `v_dot4_i32_i8` if q were int8-quantized (they keep fp32). Only relevant to non-QSA global layers. | For CPU-resident long-context lanes: an int8 index at 32·N B per (layer, head) is DDR-bound (2 GiB/539 GB/s ≈ 3.9 ms at 1M). VNNI `vpdpbusd` with a u8-shifted q is possible but the scan is bandwidth-capped. |
| P4 | **Exact radix top-k**: 3 passes of 11/11/10 bits, 2,048-bin LDS histogram, 4 loads in flight per thread, ballot+popc aggregation of the ReLU-zero bin (BasinKV); **64-block parallel** variant (nanoattention) | One CTA per row underuses 104 CUs. The multi-WG version (`cand_topk`, up to 104 WGs per row, −INF skip) is **already in `3443d45ce`**. The zero-bin ballot collapse matches `top_k_w25c_hist_add`. | 262K pool scores (1 MB fp32) are L2-resident. A per-core 2-pass radix or `nth_element` takes ~0.1–0.3 ms; parallelize across the 10 QSA layers with one CCD each. |
| P5 | **Successor co-fetch**: `score'[b+1]=max(score[b+1], nextafter(score[b]))` before top-k (BasinKV selector) | Cheap elementwise pre-pass, but it **changes trained QSA selection**. Acceptable only for Quest-mode offload, and only under a KLD gate. | Same, as a scalar/AVX-512 max-shift. |
| P6 | **MFMA pool scoring**: 4 wave64s × (16 keys × 32 queries) as two `v_mfma_f32_16x16x16_f16` sharing one B fragment; LDS row stride D+4 halves for 8-byte alignment and 16 distinct bank pairs | Directly gfx90a-native (`OASIS_HIP_MFMA` includes `__gfx90a__`): 26 VGPR + 8 AGPR, occupancy 8. Overlaps our `KPF-42-CDNA2-MFMA-PREFILL-1` / `qsa-indexer-fuse.cu`. Worth a micro-A/B on the indexer prefill tile only if it is a measured hotspot. | `VDPBF16PS` / AVX-512-FP16 tile for prefill pool scoring on CPU lanes. |
| P7 | **Fixed-shape hot slab / residency-map page table + in-graph CLOCK resolve**: static shapes keep stock FA and graph capture (BasinKV, Strata) | HIP graph capture works on gfx90a (our HIP-graph notes). This is the design to use if streaming is ever needed. | Host side only: NUMA-local pinned allocation (`hipHostMalloc` after binding to the GPU's node). |
| P8 | **Zero-copy UVA gather fused with dequant**: 128-bit int8 loads, per-block scale, FP16 slab write (`materialize_…_vec16`, `uva_gather_hot_slab_int8`) | Mapped pinned memory works on gfx90a. PCIe reads from kernels are latency-bound and need many outstanding 16-byte loads; expect ≤24 GB/s. BasinKV notes native QSA **requires** UVA; containers that block host-register fall back. | Pinned pages must live on the GPU's root-complex NUMA node, or reads cross the Infinity Fabric. |
| P9 | **WHT-INT4 host KV**: per-vector orthonormal Walsh-Hadamard transform + symmetric 4-bit, D/2+4 B per vector; integer-only, no FP8 needed | Hardware-compatible on MI210, but their own coding eval drops to 6/18. **Reject for key roles.** Our q4_0-V KEEP is the safer low-bit lever. | An 8-stage butterfly for D=256 is cheap in AVX-512. Usable for CPU KV-compaction offline screens (INF-59). |
| P10 | **Strata `KV_STREAM_FAST`**: compile-time `FlatRuns<N>` removes 88 B stack spills; all N array loads issued concurrently (4 serial PCIe round-trips → 1); pow2 shifts instead of runtime int division; `int4` vector page lookup; grid sized from the SM count | All four are generic gfx90a hygiene: scratch avoidance, no `v_div` emulation, concurrent PCIe/HBM loads, a grid of ≥104 CUs × waves. Already standard in our kernel reviews. | Same principles: avoid integer division in inner loops; batch independent loads. |
| P11 | **Strata `QSA_ROWS`**: NQ ≤ 4 verify-window queries stay in registers; the per-head reduction is restructured from 20 shuffles to 6+3, bitwise-identical | Relevant to our MTP/W32X-2tok verify scoring. On wave64, DPP row ops make the head-scatter cheaper still. A candidate micro-opt for `qsa-score-fuse.cuh` if the score kernel shows up in rocprofv3 at NQ=2–4. | N/A |
| P12 | **Packed NVFP4 KV** (nanoattention): 6.29 GiB per 1M | No FP4 hardware. A software-decoded format gives no gain over q4_0 V. **Not adopted.** | No native FP4. q4/int4 with VNNI or a LUT decode is the CPU analogue. |

---

## 5. Local overlap summary
- **We already have:** fused HIP QSA sparse attention (W25D, W25D_Q8V2, W32X-2tok GO); multi-CU exact radix top-k (`cand_topk`, W25C); opt-in deterministic sort (`GGML_HIP_QSA_TOPK_SORT=1`); asymmetric q8 K + q4_0 V QSA KV (`MI210-QSA-Q4V-KV-1` KEEP); lossless host parking (`KPF-TOKENCAKE-OFFLOAD-1`, `--cache-ram`); the `--kv-unified` QSA cross-slot fix.
- **We do not have:** host-authoritative KV streaming / CLOCK residency for QSA layers; any lossy sparse offload. Both stay dormant under `kv-cache-program.md` **M4** (OasisKV monitor). BasinKV is now the reference implementation for that monitor. Strata's exact-streaming contract is the preferred design if M4 ever fires.
- **Missing measurement:** our QSA decode and top-k share at 256K–1M on MI210. Our data stops at 130K.

## 6. Proposed tasks (also in `out/d01.json`)
1. **QSA-1M-RESIDENT-CEILING-1** (S1, `long-context-program.md`). Measure Qwen4-35B-A3B decode on one MI210 with q8 K + q4_0 V, fully resident, np=1, at 256K/512K/1M, and capture a per-op rocprofv3 breakdown (cand_topk, W25D, indexer score).
   - Gate: if top-k exceeds 5% of the step, or 1M decode falls below 85% of 130K decode, open a select/scoring follow-up.
   - Kill: otherwise, record "flat to 1M on MI210" and close.
2. **QSA-STREAM-MISS-REPLAY-1** (S2 offline, `kv-cache-program.md` M4 evidence, zero champion contact). Replay the existing 32K/130K top-k index dumps from `QSA-TOPK-ORDER-REPEAT-1` through a CLOCK simulator (1,024 pools per layer, BasinKV default) to get misses per step and PCIe bytes per step.
   - Gate: ≤3% of step time at 24 GB/s records M4 as feasible.
   - Kill: above 10%.

## 7. Dive corrections
- BasinKV's **"+14.7% vs stock"** compares against upstream's masked-dense QSA (`top-k-mask.cu` @ `15dd330d5`). It is not transferable to our fused sparse QSA path.
- BasinKV's **"compile-verified gfx90a, zero QSA spills"**: on hipcc 6.2 we see 3 BF16 QSA kernels at 1,080–1,156 B/lane scratch. The zero-spill claim is only asserted for gfx942/gfx1100.
- The brief's framing of **"Strata-DualGPU exact KV streaming"** is right about the mechanism (source code), but the fetched page is the generic Strata README. Strata has **no CDNA/gfx90a backend**.
- **PCIe budget at 128K–1M:** per-step transfer is bounded by selection churn and the admission cap, **independent of context**. Context growth lands on the HBM-resident index scan instead.
- **nanoattention radix top-512:** self-reported only, kernel not inspected. The idea (multi-block radix select) is already implemented in our fork.
- Inline `cobrax91310-basinkv-vs-strata`: quarantined, single-run, not apples-to-apples. Not used.

## Artifact audit
- **BasinKV** (Apache-2.0)
  - Ships three identical agent-orientation files (`AGENTS.md`/`CLAUDE.md`/`GEMINI.md`, 97 lines each). They were read as data, and a grep found no instruction-override or exfiltration patterns.
  - `pyproject.toml` dependencies are **unpinned lower bounds** (`numpy>=1.26`, `torch>=2.4`, optional `vllm>=0.19.1`).
  - `apply_llamacpp_wiring.py` patches a user-supplied checkout. It was not executed.
  - `.github/workflows/publish-pypi.yml` is present.
  - We only compiled the standalone `.cu` to `/dev/null` (no run). The temporary compile log was deleted.
- **Strata-DualGPU** (MIT)
  - 9,473 files / 249 MB. Includes Windows `.bat` launchers.
  - The README install path is **pipe-to-shell** (`curl … install.sh … && sh install.sh`, `irm … | iex`) from a *different* owner (`Niko1221/Strata`) than the fork (`cobra91`). This is a supply-chain risk flag. Not executed.
  - `AGENTS.md` points readers to `docs/AI_REFERENCE.md` / `MEDIA_KIT.md` (promotional framing; no injection found).
  - The README contains a maintainer contact email, which is not reproduced here.
- **nanoattention / Standard Harness**
  - Vendor benchmark page with a commercial plug (Codegraff plan) and baselines taken from a third party (HelixML).
  - No code inspected for v0.3.85.

Artifact audit: findings — unpinned Python deps (BasinKV); pipe-to-shell installer from a different owner (Strata); vendor-marketing benchmark page (Standard Harness). No prompt injection or obfuscated payloads found in inspected files.
