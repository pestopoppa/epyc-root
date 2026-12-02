# Sweep 1A — Hard Kernels / Compilers / Drivers (2026-12-02)

**Lane head:** `6218fc00b` · **Fork:** `llama.cpp-experimental@0db32c06` · **Clones:** `hrx-system@5fbb30ba`, `nvdriver@db720ba`
**Ledger:** `/mnt/raid0/llm/tmp/dive-20261202/stage2/s1a.json` (40 anchors; every quote asserted to be a verbatim substring of its `.extracted.txt`, and every number in a key claim appears in its anchor)

## Executive Summary

| Entry | Source | Verification | Depth | Verdict | Cred | MI210 | EPYC 9655 |
|---|---|---|---|---|---|---|---|
| intake-3285 | hrx-system (Loom/LibHRX/libamdf) | dive-verified (5 anchors) | PARTIAL | worth_investigating (low) | 3 | gfx90a is listed as a target (wave64) and has 8 CDNA2 MFMA contracts plus 2 F64 ones; works without ROCr, but that path is untested on ROCm 6.2 | Has a CPU HAL; no AVX-512 claims |
| intake-3286 | CompoundingKernel (arXiv 2611.19230v2) | dive-verified (6) | PARTIAL | adopt_patterns | 4 | Search approach carries over to AKX | Same |
| intake-3287 | llama.cpp 386e414 (#33427) | dive-verified (5) | FULL | not_applicable_now / watch | 4 | Our fork has no `kv_rows` in ggml-cuda | n/a |
| intake-3288 | llama.cpp 509468d (#25479) | dive-verified (4) | FULL | reference_only | 4 | Goes the opposite way from our CDNA Q8_0 tune | n/a |
| intake-3290 | nvdriver (Rust) | dive-verified (6) | PARTIAL | reference_only | 3 | Lesson: record memory clock with every bandwidth receipt | n/a |
| intake-3291 | tinygrad open-gpu | dive-verified (3) | PARTIAL | not_applicable | 2 | NVIDIA only | Note on IOMMU pass-through |
| intake-3292 | QuixiAI open-gpu | dive-verified (4) | PARTIAL | not_applicable (+EPYC lesson) | 3 | Only after a 2nd MI210 arrives | Copies staged through host memory collapse on EPYC |
| intake-3293 | eki open-gpu patch | dive-verified (3) | PARTIAL | not_applicable | 3 | NVIDIA only | Same IOMMU pass-through caveat |
| intake-3294 | rtx-p2p | dive-verified (4) | FULL | not_applicable | 3 | NVIDIA only | — |
| intake-3308 | inline ashxhart (vulkan_tf follow-ups) | **stage1-unverified** (0) | FULL | stays_unverified | 1 | No mapping: MI210 lacks RT/BVH cores and BC4 texture units, and runs wave64 | — |

## Per-entry verification

### intake-3285 — hrx-system
- Verified from the README: Loom runs with "no LLVM or ROCm dependency"; native AMD access goes through `libamdf` with no ROCm SDK or ROCr install; the compiler outputs ELF, HSACO and SPIR-V; LibHRX adds a HIP compatibility layer. The project is a tech preview and not an official ROCm component.
- **gfx90a coverage (clone):**
  - `runtime/src/iree/hal/driver/amd/gpu/target/identity_catalog.inl:L17 @5fbb30b` maps `gfx90a` to wave64 with SRAMECC/XNACK.
  - `loom/py/loom/target/arch/amdgpu/matrix_contracts.py:L422-L903 @5fbb30b` has MFMA contracts tagged `mfma_gfx908_gfx90a` (bf16 at 4x4/16x16/32x32), `mfma_gfx90a_bf16_1k` (5 contracts) and `mfma_gfx90a_f64` (2 contracts). The f16, f32 and i8 contracts are inherited from gfx908. FP8 contracts are gfx940+ only, which does not matter because MI210 has no FP8.
- **AKX-WAVE64-REDUCE-CODEGEN:** `encoding.py:L249` contains DPP control validation and `ds_swizzle` encoders. That makes Loom usable as an independent codegen witness for wave64 reductions — a second opinion on our ABBA-measured HIP kernels, not a replacement for our A/B oracle discipline. The "witness/oracle" pattern lives in `loom/py/loom/dialect/check/`. The README states no measurement discipline comparable to ABBA.

### intake-3286 — CompoundingKernel
- Verified claims:
  - All 235 problems have a correct kernel.
  - 4.40× faster than the reference baseline across the 209 public-board problems.
  - Each problem has a lineage archive outside the model, and each child agent gets one direction.
  - The LLM controller beat a UCB-style tree on 35 of 38 problems, because it made 2.4× as many correct attempts.
  - A warm-restart fix raised the evaluation rate 3.6×.
  - 98.4% of evaluated candidates were correct.
- **Correction:** the controller did not choose better. Per attempt, both picked about equally well; the controller won on attempt throughput.
- **Lessons for AKX (INF-06 / INF-82):**
  1. Reliable evaluations per hour is the real limit.
  2. The archive should be the only shared memory, append-only, with parent links.
  3. Keep correct-but-slower kernels as stepping stones.
  4. Correctness verdicts come from outside the model and are stored with each candidate.
  5. Official scores stay out of the loop.
  These match AKX's ABBA and oracle gates. The new levers are eval-rate telemetry and lineage-explicit expansion.
- Results are NVIDIA B200 only.

### intake-3287 — PR #33427 (kv_rows f16 conversion)
- Adds a `has_rows` Q8_0→f16 conversion that only converts the listed rows plus row 0. It falls back to full conversion when `(n_rows+1)*nparts >= nparts_all` or `nparts > 65535`.
- **Fork audit:** `ggml/src/ggml-cuda/fattn-common.cuh:L1029,L1063 @0db32c0` still converts whole tensors with `ggml_get_to_fp16_cuda(K/V->type)`. `kv_rows` appears only in `ggml-hexagon/htp/flash-attn-ops.c` and `src/models/deepseek4.cpp`, never in ggml-cuda. Without the upstream FA plumbing the PR cannot be cherry-picked. On MI210 our production KV is f16, so this conversion never runs.

### intake-3288 — PR #25479 (Pascal DP4A nwarps)
- On Pascal, `ncols_dst==1` drops to 2 warps ("2 warps beat 4"), and rows_per_block follows the GENERIC table.
- **Fork audit:** `ggml/src/ggml-cuda/mmvq.cu:L390-L410 @0db32c0` — the GCN/CDNA table sets **nwarps=4 for Q8_0 at M=1**. That was raised from 2, measured at +4.6% (28.99→30.32 t/s, 27B Q8, tg128), and 8 warps lost. This is the opposite direction from Pascal.
  - Other types at M=1 still use 2 warps and have never been tuned (→ S1A-4).
  - The fork's `calc_rows_per_block` (`L490`) is the older 3-argument form without `mmvq_two_rows_ncols1`.
  - `q8mf6` / `vdr4_compact` do not appear in `ggml/` at HEAD `0db32c06`; they exist only on the `ak-*` branches.

### intake-3290 — nvdriver
- The clone is genuinely Rust: about 391k lines of `.rs` against about 90k of C shim and kernel-open code.
- V100 memory clock went from 877.5 to 1107.0 MHz, taking STREAM from 821.85 to 1,041.72 GB/s (+26.8%) and llama.cpp pp512 up 12.3%.
- A field report saw **NaN results or hangs** at 1107 and 1053 MHz (Issue #76).
- **Lesson against the S1 MI210 HBM2e receipts:** decode is capped by the memory clock. MI210's clocks are locked to its VBIOS power-play table, so there is nothing to unlock. The useful takeaway is to record mclk, sclk and power cap with every bandwidth receipt (S1A-5). Any clock change also needs a numerical oracle.

### intake-3291..3294 — GeForce P2P unlocks
- **3291:** the fetched text is the **stock 565.57.01 README with zero mentions of P2P** (wrong branch fetched — dive correction). The P2P patch is on the `550.54.15-p2p` branch, which 3293 names.
- **3292:** 23–26 GB/s peer copies vs about 2 GB/s through host staging; NCCL bus bandwidth 24.7 vs 2.7 GB/s; serving +36% at 1 stream and +58% at 8.
- **3293:** about 55.6 GB/s with P2P on; `iommu=pt` removes DMA isolation.
- **3294:** a single `NVreg_RegistryDwords` setting (`RMDisableFeatureDisablement` + `EnableResizableBar`). The same key appears in nvdriver's `dyn_bar1_p2p`, which corroborates it across sources.
- **Relevance:** all four are NVIDIA only. ROCm supports PCIe P2P natively on Instinct cards. These matter only when a 2nd MI210 is installed: measure RCCL bus bandwidth under NPS4 and record the IOMMU mode first (S1A-6).

### intake-3308 — inline ashxhart (STAYS stage1-unverified)
- Checked against `research/deep-dives/vulkan-tf-inkling-loopedqwen-reconcile.md` (L21, L31, L48):
  - TensorFold@33e7164 has 0 public PRs for `vulkan_tf`, BC4 or BVH.
  - TensorFold's HIP backend panics on `gfx90a`.
  - The only published run is on a Strix Halo 8060S; the TensorFold PR is still private.
- No hardware mapping: MI210 has no RT/BVH cores and no BC4 texture units, and runs wave64 rather than wave32 WMMA.
- No new information beyond intake-3095. 0 anchors, by rule.

## Derived actionables ledger

| ID | Source | Action | Owner | Disposition |
|---|---|---|---|---|
| S1A-1 | 3286 | Add evaluated-candidates/hour and lock-wait telemetry to AKX; scale on eval rate, not agent count | S1/AKX | box |
| S1A-2 | 3286 | Lineage-explicit archive, one-direction children, keep slower kernels as stepping stones, keep correctness checks outside the model | S1/AKX | box |
| S1A-3 | 3285 | Spike: use Loom's gfx90a DPP/MFMA codegen as an ISA witness for AKX-WAVE64-REDUCE-CODEGEN | S1 | backlog |
| S1A-4 | 3288 | ABBA test of GCN nwarps 2→4 at M=1 for non-Q8_0 types (Q4_K/Q6_K) | S1 | backlog |
| S1A-5 | 3290 | Record mclk/sclk/power cap in every MI210 bandwidth receipt | S1 | adopt |
| S1A-6 | 3292 | On 2nd MI210: measure P2P and RCCL bus bandwidth under NPS4 with the IOMMU mode recorded | operator/S1 | defer-until-hardware |
| S1A-7 | 3287 | Revisit after upstream kv_rows is rebased into the fork | S1 | watch |

## Dive-surfaced sources

| URL | Bears on | Would settle | Rec |
|---|---|---|---|
| https://huggingface.co/spaces/QianQu/CompoundingKernel-Explorer | 3286 | Archive schema and the list of correctness checks | fetch |
| https://rocm.github.io/hrx-system/loom/targets/ | 3285 | Official gfx90a support tier | fetch |
| https://github.com/ROCm/hrx-loom-library | 3285 | Whether CDNA2 wave64 kernels exist | fetch |
| https://github.com/QuixiAI/nvdriver/issues/76 | 3290 | Stability of the memory-clock overclock | skip |
| https://github.com/tinygrad/open-gpu-kernel-modules/blob/550.54.15-p2p/README.md | 3291 | The P2P patch text missing from the fetch | skip |

## Artifact audit: clean
- Read-only use of the fork, clones and lane worktree.
- `research/intake_index.yaml` and `handoffs/` not touched; no commits.
- Scripts pinned with `nice -n 19 taskset -c 84-87`.
- All 40 anchor quotes asserted verbatim; all dive-surfaced URLs asserted present in the fetched texts.
