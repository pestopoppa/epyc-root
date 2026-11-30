# Stage-2 Deep Dive: Zen 5 CPU Repack (`MXFP4` E8M0 Vectorization, `Q8_0`/`Q4_0` AVX-512 VNNI) & 2 MiB Huge-Page / dTLB Policy

**Date:** 2026-11-29 · **Intake IDs Covered:** `intake-3054`, `intake-3075`, `intake-3085`, `intake-3076`  
**Champion Baseline Inspected:** `C23` = `/mnt/raid0/llm/llama.cpp-experimental @ 5b1b1b733334e7ec703672b38d0ee085cd6f21b0` (`GGML_IQK=1` production mode)  
**Hardware Era Grounding (`E22-cpu-membw-ddr5-5600-20261129`):**
- **Host CPU:** AMD EPYC 9655 (96C/192T Zen 5, true native 512-bit AVX-512 + AVX-512 VNNI, 3,072-entry L2 dTLB [`12 MiB` @ 4 KiB vs `6 GiB` @ 2 MiB], NPS4, 12×96 GB DDR5-5600 + DF channel interleave ON: verified **`539.3 GB/s`** 96T local / **`485.9 GB/s`** 96T `--interleave=all` / **`248.8 GB/s`** 48T half / **`117.8–124.8 GB/s`** 24T quarter; live host `THP=always`, `FileHugePages=0 kB`, `HugePages_Total=0`).
- **Host GPU:** AMD Instinct MI210 (`gfx90a`, CDNA2, 64 GB HBM2e `1.64 TB/s`, ROCm 6.2).

---

## Executive Synthesis & Stage-3 Action Posture

| Intake ID | Source | Upstream State | `C23` (`5b1b1b733`) Status | Zen 5 EPYC 9655 (`485–539 GB/s`) Impact | MI210 (`gfx90a`) Impact | Recommended Stage-3 Posture |
|---|---|---|---|---|---|---|
| **`intake-3054`** | [`ggml-org/llama.cpp#33255`](https://github.com/ggml-org/llama.cpp/pull/33255) | **OPEN** (`7a7a91c69`, 0 human reviews, AI-bot flagged) | Applies byte-cleanly (`git apply --check` rc=0); affects **`MXFP4` ONLY** (`Q4_K`/`IQ4_XS` bypass `CPU_REPACK` under `GGML_IQK=1`) | **MIXED / HOLD:** Zen 4 AVX-512 `tg128` regressed `-2.04%` (shared 256-bit YMM `vpblendvb` hits FP2 shift pipe); C23 `forward_mul_mat_id` only runs YMM GEMV. Core principle transfers to `IQ4_XS` stack-union stall (`iqk_gemm_kquants.cpp:1422`) and `IQK MXFP4` (`iqk_gemm_legacy_quants.cpp:151`) | **NONE** (`ggml-cuda/common.cuh:812` + `mmq-load-tiles.cuh:1547` already do branchless E8M0→FP32 hoisted in LDS staging) | **`worth_investigating`**: hold out of C24 default; if MXFP4 CPU activates, pair with `__AVX512VL__` masked `x8` / ZMM `x16`; probe `iqk_gemm_kquants.cpp:1422` for `Q38FN` |
| **`intake-3085`** | [`ggml-org/llama.cpp#19738`](https://github.com/ggml-org/llama.cpp/pull/19738) | **MERGED** (`2026-02-27`, `d903f30e2`) | **ALREADY AN ANCESTOR** of `C23 5b1b1b733` (`git merge-base --is-ancestor`) | Provenance for `block_mxfp4x8` (136 B, 0% bloat) + exposes `HIP_Host` > `CPU_REPACK` precedence collision on hybrid `DS41 MXFP4` (`intake-3083`) | Explains why `HIP_Host` silently bypasses `CPU_REPACK` under `-ncmoe` | **`already_integrated`**: provenance anchor only; zero cherry-pick |
| **`intake-3075`** | [`ggml-org/llama.cpp#30036`](https://github.com/ggml-org/llama.cpp/pull/30036) | **OPEN** (`40288286c`, 0 formal reviews; `+1,640/-0`) | **Dead code if merged unmodified** (`repack.cpp:4562` disables `Q8_0`/`Q4_0` repack under `GGML_IQK=1`, and `CPU_REPACK` breaks `--mlock` / `RES-VMAB-1`) | **HIGH VALUE (DESIGN TRANSFER TO `IQK`):** closes C23's exposed **`ne11 = 2..31` `Q8_0` verify gap** (`MIN_ROWS=32` falls back to 256-bit `vpsignb`!) AND eliminates IQK Option R's runtime repack + 8 `add_epi8(127)` + 2nd FP32 accumulator/FMA across `502` dense `Q8_0` tensors in `Q38FN` (`34.15 GB`) & `506` in `27B` | None (x86 AVX-VNNI / AVX-512 VNNI only) | **`adopt_patterns`**: port `comp = -128*sum(a)` int32 seeding + `^0x80` + `6×32` ZMM tile + `ne11=2..31` tile into `GGML_IQK=1` (`iqk_gemm_legacy_quants.cpp`) |
| **`intake-3076`** | [`x.com/superalesha/status/2125682626056839259`](https://x.com/superalesha/status/2125682626056839259) + `llm.asm/02-baremetal-os` `@ 677cd6c8` | Live (`2026-11-25` X / `2026-11-29` repo) | Non-portable NASM OS; **exposes live blind spot in `POST1129-CPU-REBASELINE`** (`GGML_NOHUGEPAGE=1` stays forced ON in `ggml.c:393`, `FileHugePages=0 kB`) | **MECHANISTIC PROMPT ONLY:** post-11-29 `3.3×` DDR5-BW jump amplifies 4 KiB page-walk tax ~3×; `CHAMPION-3` already proved disabling process THP regressed `-1.48%` (`48/60` wins for THP ON) when NPS4 stranding is absent | None (x86-64 page tables) | **`adopt_patterns`**: add paired `GGML_NOHUGEPAGE=0|1` + `perf stat dTLB` to `POST1129-CPU-REBASELINE` & prototype size-thresholded `MADV_NOHUGEPAGE (< 32 MiB)` in `ggml.c:393` |

---

## 1. MXFP4 CPU Repack Lineage & E8M0 Vectorization (`intake-3085` + `intake-3054`)

### 1.1 Provenance Baseline (`intake-3085`, `ggml-org/llama.cpp#19738`)

- **Already in `C23` (`5b1b1b733`):** Merged `2026-02-27` (`d903f30e25`, `b8175`, `+625/-2`, author `am17an`, reviewed by `ggerganov`). Verified via `git merge-base --is-ancestor d903f30e25 5b1b1b733`.
- **Exact layout (`repack.h:130-134`, `repack.cpp:3833-3877`):** `struct block_mxfp4x8 { uint8_t e[8]; uint8_t qs[QK_MXFP4 * 4]; };` (`136 B = 8 × 17 B`, 0% memory bloat), faithfully porting `iq4_nl_8x8` (8 interleaved output columns, `ne[1] % 8 == 0`). Delivered **`1.20–1.23×` prefill** (`pp512 160.35 → 197.33 t/s`) and **`1.14×` decode** (`tg32 18.79 → 21.39 t/s`) on AVX2 CPU-only `gpt-oss 20B MXFP4 MoE` with unchanged perplexity.
- **Two enduring architectural consequences surfaced by `#19738`'s review thread:**
  1. **Origin of all 5 scalar E8M0 sites + `//TODO: simd-ify` markers:** Following `ggerganov`'s inline comment `r2857062077`, commit `3917987f1f` added the exact `//TODO: simd-ify` comments (`C23 arch/x86/repack.cpp:767, 978`) and all 5 scalar `GGML_CPU_E8M0_TO_FP32_HALF` sites (`L584-596` YMM GEMV, `L766-785` AVX-512 16×16 GEMM, `L977-996` AVX-512 4×16 tail, `L1178-1188` AVX2 16×8, `L1348-1358` AVX2 4×8) that `#33255` patches.
  2. **`HIP_Host` / `CUDA_Host` > `CPU_REPACK` precedence rule (`C23:src/llama-model.cpp:941-973`):** `ggerganov` proved that under GPU `-ncmoe`, pinned host buffers take precedence over `CPU_REPACK`, silently disabling `block_mxfp4x8` unless `--no-host` is passed (which halves PCIe Gen4 H2D `22 → 10 GB/s`). This directly governs hybrid `DS41 MXFP4` under `intake-3083` (`#30966`).

### 1.2 Vectorized E8M0 Scale Conversion (`intake-3054`, `ggml-org/llama.cpp#33255`)

- **Metadata & Patch Cleanliness:** OPEN (`7a7a91c690f0`, created `2026-11-28`, author `oy159`, `+29/-65` in `arch/x86/repack.cpp`, 0 human reviews, flagged by `ggml-gh-bot` for AI disclosure — *Gemini 4 Carbon wrote/ran benchmark scripts*). Applies byte-cleanly onto `C23 5b1b1b733` (`git apply --check` rc = 0).
- **Exact mechanism:** Adds 6-op AVX2 `ggml_e8m0_to_fp32_half_x8(__m128i)` (`cvtepu8_epi32`, `cmpgt_epi32`, `sub_epi32`, `slli_epi32`, `sllv_epi32`, `blendv_epi8`) and 5-op AVX-512 `ggml_e8m0_to_fp32_half_x16` (`_mm512_cmplt_epu32_mask` + `_mm512_mask_sllv_epi32`), replacing all 5 scalar LUT sites from `#19738`. Exhaustive `memcmp` across `0..255` confirmed **256/256 bit-exact** (independently verified algebraically); `test-backend-ops CPU MUL_MAT mxfp4`: `92/92`.
- **Scope narrowing on `C23` (`5b1b1b733`, `GGML_IQK=1`):**
  - **Does NOT touch `Q4_K` or `IQ4_XS`:** Under `GGML_IQK=1`, `repack.cpp:4549-4576` explicitly excludes `Q4_K`/`IQ4_XS` from `CPU_REPACK` (routing them to `IQK`), and neither uses E8M0 scales (both use FP16 hardware `vcvtph2ps` + 6-bit sub-scales).
  - **DOES execute on CPU-only `MXFP4` (`DS41`, `gpt-oss-20b`):** `MXFP4` is excluded from `iqk_typeA_supported()` (`XFER-4b`, `8c4b282ae`), so CPU-only `MXFP4` hits `arch/x86/repack.cpp`. **However**, `C23 forward_mul_mat_id` (`repack.cpp:4519-4533`) loops `gemv` one row at a time (`ir1 = 0..nr1-1`), meaning **MoE experts in C23 NEVER enter the AVX-512 16×16 GEMM (`x16`) path** — they run exclusively inside the 256-bit YMM GEMV (`x8`)!
  - **Zero MI210 (`gfx90a`) action:** `ggml/src/ggml-cuda/common.cuh:812-827` already implements branchless bit-manipulation (`v_lshlrev_b32` + `v_cmp_eq_u32` + `v_cndmask_b32`) hoisted into LDS staging (`mmq-load-tiles.cuh:1547`).

### 1.3 Microarchitectural Root Cause of Zen 4 AVX-512 `tg128` `-2.04%` & Zen 5 Improvements

On AMD Ryzen 9 7950X3D (`gpt-oss 20B MXFP4 MoE`, Win11 MSVC 19.44, `-t 16 -r 2`, 3 rounds), AVX-512 improved `pp1024 +3.41%` (`124.75 → 129.01 t/s`) but **regressed `tg128 -2.04%` (`21.66 → 21.21 t/s`)**, while AVX2 gained across the board (`pp +2.38%..+4.79%`, `tg128 +2.24%` `20.70 → 21.16 t/s`) — both PR arms converging to an identical **`21.21` vs `21.16 t/s`**!

**Root cause:**
1. **`gemv_q4_b32_8x8_q8_0_lut_avx` does NOT use 512-bit ZMM (`x16`) at all** — both AVX-512 and AVX2 builds call the identical 256-bit YMM `ggml_e8m0_to_fp32_half_x8` (which lacks `#if defined(__AVX512VL__)` masking and emits 2-uop `vpblendvb`).
2. **Execution-port shift onto Zen 4's single shift pipe (FP2):** In the AVX-512 VNNI GEMV loop (`vpdpbusd ymm`), the 36 shuffle/shift uops per 32-weight block already saturate Zen 4's FP1/FP2 pipes (only **one** shift pipe FP2), whereas Base's 8 L1D loads from the 1 KB LUT ran mostly free on Zen 4's 3/cycle Load pipes. PR `#33255` shifted those loads onto `vpslld` + `vpsllvd` (both FP2-only!) + `vpblendvb` (2 uops) + 3 extra live YMM constants. By contrast, Intel Tiger Lake-H (2 shift ports + GCC 13.3) saw zero GEMV regression (`+0.56%` `tg128`, `+4.35%` 6T DRAM, `+11.81%` 1T `4096×4×14336`).
3. **Three Concrete Improvements Beyond `#33255` for Zen 5 EPYC 9655 (`485–539 GB/s`):**
   - **AVX-512VL masked `x8` / 2× K-unrolled ZMM `x16` GEMV:** Eliminates `vpblendvb` and halves scale-decode cost from `0.875` YMM ops/scale to `0.3125` ZMM ops/scale on Zen 5's native 512-bit datapath (and folding `*0.5f` into scalar `row_scale_f32` removes both `vpsubd` and `vpsllvd`, exact on `255/256` inputs `0..254`, matching GPU `ggml_cuda_e8m0_to_fp32*0.5f`).
   - **Hidden `C23` IQK MXFP4 defect (`iqk_gemm_legacy_quants.cpp:151, 190`):** `ScaleHelperQ_0_MXFP4` currently runs a 4-iteration scalar branching loop into a stack `float scales[4]` + `_mm_loadu_ps` (store-forwarding stall); vectorizing it is mandatory if `XFER-4b` reopens IQK MXFP4 for hybrid `DS41`.
   - **Immediate transfer to our live primary CPU quant (`Q38FN UD-IQ4_XS`):** `C23 iqk_gemm_kquants.cpp:1395-1450` (`mul_mat_iq4_xs_r8_q8_k` AVX-512) decodes 8×8 6-bit scales into a `__m512i` **and spills it through `union { __m512i vec; uint32_t val[16]; } h;` to stack** inside the `ib = 0..7` loop (`L1422`). Replacing that stack-union spill with in-register `_mm512_permutexvar_epi32` / `_mm512_alignr_epi32` applies `#33255`'s core principle directly to our active served fleet!

---

## 2. x86 AVX-512 VNNI Repack for `Q8_0` & `Q4_0` (`intake-3075`, `ggml-org/llama.cpp#30036`)

- **Metadata:** OPEN (3 commits, head `40288286c`, `+1,640/-0` across `arch/x86/repack.cpp`, `repack.cpp`, `repack.h`, author `Yiwei Shao` / `njsyw1997`, 0 formal reviews, independent corroboration from `ingodio`).
- **Core Micro-Kernel Architecture (`16×4` ZMM on Zen 5 AVX-512 VNNI):**
  1. **Zero-bloat load-time unsigned repack (`repack_q8_0_to_q8_0_vnni<16>`):** Stores `d[16]` as contiguous `ggml_half` (`1 × vcvtph2ps`) and packs `qs` into `[8 groups of 4 k][16 rows][4 bytes]` with **XOR `0x80`** (`q + 128 ∈ [0, 255]`, unsigned!), feeding `_mm512_dpbusd_epi32` directly with **zero `vpabsb` / `vpsignb`**.
  2. **Int32 accumulator compensation (`q8_0_vnni_comp`):** Sidecar `8 B/block` precomputes `comp = -128 * sum(a.qs[0..31])` once per activation block and **seeds `iacc = comp` directly before `vpdpbusd`** (or `comp / 16` for `Q4_0`), **completely eliminating the second FP32 accumulator and second FP32 FMA per block!**
  3. **`6 × 32` ZMM register-blocked GEMM (`gemm_q8_0_16x4_q8_0_tile_6x32`):** Uses 12 ZMM FP32 accumulators + 12 ZMM `iacc` = 24/32 ZMMs (0 spills), achieving **6× weight reuse per load** for `nr > 8, nc >= 32`, and cleanly steps down to `<R, 1>` (`R ∈ 1..5`) for narrow verify batches `ne11 = 2..8`.
- **Reported Zen 5 (`AMD Ryzen 9 9950X`, AVX512-VNNI) & Sapphire Rapids Benchmarks:**
  - `Qwen3-4B Q8_0`: **`pp2048` 3.24× / 3.12× / 2.64×** (`307.15 → 810.96 t/s` @16T), `pp4096` `2.32–2.71×`, `tg128` `0.99–1.00×`.
  - `Llama-3.1-8B Q8_0`: **`pp2048` 3.88× / 3.69× / 3.24×** (`176.76 → 571.95 t/s` @16T), `pp4096` `2.94–3.44×`, `tg128` `0.99–1.00×`; `Q4_0` `pp2048` `1.90–2.07×`.
  - Independent `ingodio` (Sapphire Rapids): `libggml-cpu-zen4.so` with `#30036` hit **`99.17 t/s` `pp512`** vs `libggml-cpu-sapphirerapids.so` AMX **`68.39 t/s`** (`+45%` faster PP than AMX; `tg128` `8.96` vs `10.85`).

### 2.1 Direct Comparison Against `C23` (`5b1b1b733`) `GGML_IQK=1` on Zen 5 EPYC 9655

| Regime | `C23` (`5b1b1b733`) `GGML_IQK=1` | PR `#30036` (`16×4` ZMM VNNI) | Strategic Finding for EPYC 9655 |
|---|---|---|---|
| **`Q8_0` Prefill (`ne11 >= 32`)** | Option R (`GGML_IQK_Q8_0_PREFILL=ON`) repacks `Q8_0 → Q8_0_R8` **on-the-fly every call**, pays 8× `inserti32x8` + 8× `_mm512_add_epi8(127)` + 4× `shuffle_epi32` + **2× FP32 accumulators & 2× FP32 FMA/block** (`iqk_gemm_legacy_quants.cpp:1656-1681`) | Load-time `^0x80` repack (1 `loadu_si512`/group, 0 `+127` adds, 0 runtime repack) + `comp` int32 seeding (**1 FP32 FMA/block**, `6×32` ZMM tile) | **`#30036`'s inner loop beats IQK Option R** by ~2× fewer prep/scale instructions |
| **`Q8_0` Spec-Verify (`ne11 = 2..31`)** | **EXPOSED LIVE GAP!** `GGML_IQK_Q8_0_PREFILL_MIN_ROWS=32` drops `ne11 = 2..31` (MTP `ub=5`, DFlash2 `ub=8`, `np2/np4` verify) ALL THE WAY BACK to 256-bit YMM `ggml_vec_dot_q8_0_q8_0` (`_mm256_sign_epi8`, `nrc=2`)! | Accelerates `ne11 = 2..31` seamlessly via ZMM `vpdpbusd` (`R×16` for `2..8`, `6×32` for `>8`) | **HIGH PAYOFF:** `Q38FN` has **502** dense `Q8_0` tensors (`34.15 GB`), `DS41` **321** (`9.43 GB`), `27B` **506**, `A3B` **320** |
| **3-D MoE `MUL_MAT_ID` & `--mlock`** | Covered by IQK (`iqk_dispatch.cpp:520-535`), compatible with `--mlock` (`RES-VMAB-1`) | **Hard-restricted to 2-D `MUL_MAT` (`ne[2]==1`)**, disabled by `C23 repack.cpp:4562` under `GGML_IQK=1`, bypasses `--mlock` | **Do NOT merge unmodified!** Port `#30036`'s primitives (`comp` seeding + `^0x80` + `6×32` + `ne11=2..31` tile) **into `GGML_IQK=1`** to cover BOTH 2-D and 3-D `MUL_MAT_ID` cleanly |

---

## 3. Bare-Metal Assembly OS & 2 MiB Huge-Page Mapping (`intake-3076`)

### 3.1 Forensic Audit of `x.com/superalesha/status/2125682626056839259` vs `alesha-pro/llm.asm/02-baremetal-os @ 677cd6c8`

> SOURCE-QUARANTINE: {url: "https://raw.githubusercontent.com/alesha-pro/llm.asm/677cd6c893ae884842c21d3776f44d4b0663148d/02-baremetal-os/README.md", retrieved: "2026-11-30T00:06:14Z", sha256: "6d41b31fe92f"}
```text
*(Because `boot.asm` identity-maps guest RAM with 2 MiB huge pages, the bare-metal kernel avoids 4 KiB page-table walks across the 614 MiB model and outperforms both Linux `mmap()` Phase 1 and `llama.cpp` CPU `Q8_0` at every thread count.)*
```

Full inspection of `02-baremetal-os/{README.md, boot.asm, runtime.asm, smp.asm, drivers.asm, kernel.asm}`, `shared/{matmul,syscalls}.asm`, `scripts/verify_os.py`, and syndication JSON surfaced **five hard methodological defects**:
1. **Binary size drift:** `24,252 B` (X post, `2026-11-25`) vs **`25,404 B`** (`FAST_Q8=1`, `02-baremetal-os/README.md:5` @ `677cd6c8` after `/reboot` + VGA word-wrap additions).
2. **29–31% Proxmox VE throughput contradiction:** X post claims **`78 tok/s` decode / `111.5 tok/s` prefill** on a 12-core Xeon E5-2670 v3 0 GB-disk VM, whereas `02-baremetal-os/README.md:8,223-228` and root `README.md:19,115` report **`55.43` / `53.66 tok/s` decode** and **`87.35` / `87.28 tok/s` prefill**.
3. **Mean-vs-peak table mixing:** Root `README.md` and the X post copy single-run peaks (`23.67`, `78.89`) from `02-baremetal-os/README.md` (`23.46`, `78.17`) into mean comparison rows.
4. **Zero hardware dTLB counters & `n = 1` runs:** No `perf stat dTLB-load-misses` is measured anywhere in `llm.asm`; `verify_os.py:502-510` executes `n = 1` run per vCPU with no variance, no raw logs, and a hardcoded historical EPYC 7642 `llama-bench` lookup (`103.03 tok/s` @16T, no commit/compiler/NUMA/THP provenance — identical flaw to `intake-3012`).
5. **Four causal confounds on the "+10.7% huge-page" gap (`121.86 → 134.94 tok/s` @16T):** (a) Phase 1 Linux ELF (`shared/syscalls.asm:80-89`) uses file-backed `mmap()` with **zero `MADV_HUGEPAGE`** (forcing 4 KiB walks across 614 MiB on Zen 2's 8 MiB L2 dTLB reach, while `boot.asm:78-146` uses 2,048 × 2 MiB identity pages backed by host KVM THP); (b) interrupt-free spin-barrier (`smp.asm`) vs Linux `futex()`/`sched_yield`; (c) single 20 ms emulated PIT Channel 2 TSC calibration (`drivers.asm:755-797`) under QEMU KVM; (d) `llm.asm` runs **token-by-token GEMV prefill (`6–7×` slower than `llama-bench` batched GEMM)**.

### 3.2 Grounded Huge-Page / dTLB Action for `POST1129-CPU-REBASELINE` on Zen 5 EPYC 9655

Despite `intake-3076`'s flawed benchmarks, the underlying **2 MiB huge-page dTLB reach mechanism** exposes two concrete blind spots in our own `C23` (`5b1b1b733`) + `POST1129-CPU-REBASELINE` on Zen 5 EPYC 9655 (`cpu-decode-roofline-program.md:47-59`):
1. **Why we shipped `GGML_NOHUGEPAGE=1` (and why `CHAMPION-3` ALREADY proved huge pages win when NPS4 stranding is avoided):** Under pre-11-29 `numactl --interleave=all` on NPS4, 2 MiB THP stranded `< 8 MiB` buffers on 1 of 4 memory controllers (`INF-70 D6-PLACE`: `MADV_NOHUGEPAGE` in `ggml.c:380-400` gave `+35.21%`). Yet when `CHAMPION-3` tested disabling THP on the remaining glibc heap (`GGML_NOHUGEPAGE_PROCESS=1`, `common/common.cpp:78-91`) after `wdata` shrank, **disabling THP regressed `-1.48%` (`33.954` vs `34.433 t/s`, 48/60 wins for THP ON!)**.
2. **Two live blind spots amplified ~3.3× by post-2026-11-29 DDR5-5600 (`155 → 485.9–539.3 GB/s`):**
   - **Blind spot #1:** `POST1129-CPU-REBASELINE` currently toggles only `GGML_NOHUGEPAGE_PROCESS=0|1` (glibc heap), leaving **`GGML_NOHUGEPAGE=1`** (`MADV_NOHUGEPAGE` on ALL `ggml_aligned_malloc` weight/KV/compute buffers) permanently forced ON!
   - **Blind spot #2:** Default `mmap()` (`src/llama-mmap.cpp:489-520`) maps GGUF weights file-backed with **zero `MADV_HUGEPAGE`** (`FileHugePages = 0 kB`, `HugePages_Total = 0` on host), forcing 4 KiB page walks across `37.8 GB` (`A3B`), `88 GiB` (`Q38FN`), and `468 GiB` (`DS41`) on Zen 5's 3,072-entry L2 dTLB (**`12 MiB` 4 KiB reach vs `6 GiB` 2 MiB reach** — 512× wider!). Moreover, `CURRENT-CAMPAIGN.md:19` re-opens **local first-touch / quarter / half placement** (`539.3 GB/s` local vs `485.9 GB/s` `--interleave=all`), where NPS4 interleave stranding does not occur!
3. **Actionable bounded probe (no bare-metal OS needed):**
   - Add paired `GGML_NOHUGEPAGE=0` vs `1` (`--no-mmap` / `CPU_REPACK` + `perf stat -e dTLB-load-misses,dTLB-loads`) across **both** 24T/48T local and 96T `--interleave=all`.
   - Prototype **size-thresholded `MADV_NOHUGEPAGE` in `ggml.c:393`**: apply `MADV_NOHUGEPAGE` **only for allocations `< 16–32 MiB`** (preserving 4-node interleave on small routers/norms/work buffers) and **`MADV_HUGEPAGE` for `>= 32 MiB`** (16+ 2 MiB pages interleave evenly across 4 nodes while giving 512× dTLB reach). Evaluate static 2 MiB / 1 GiB `hugetlbfs` (`MAP_HUGETLB`) if `dTLB-load-misses` stays `> 1–2%` of cycles on `Q38FN`/`DS41`.

---

## 4. Derived-Actionables & Declined Sources Ledger

| Action ID | Source(s) | Proposed Owner Handoff | Concrete Action / Probe or Decline |
|---|---|---|---|
| `ACT-B2-7` | `intake-3075` | `cpu-decode-roofline-program.md` / `speculative-decoding.md` | Port `#30036`'s `comp = -128*sum(a)` int32-accumulator seeding + `^0x80` unsigned offset + `6×32` ZMM tile + narrow `ne11 = 2..31` `Q8_0` tile into `C23` `GGML_IQK=1` (`iqk_gemm_legacy_quants.cpp`) to accelerate BOTH 2-D and 3-D `Q8_0` verify/prefill without breaking `--mlock` (`RES-VMAB-1`); optionally run a fast opt-in `GGML_REPACK_Q8_0_VNNI=1` A/B on `Q38FN` (`502` `Q8_0` tensors) & `27B Q8_0` at `ub = 4,5,8,16` and `pp512/2048`. |
| `ACT-B2-8` | `intake-3076` | `cpu-decode-roofline-program.md` / `numa-placement-and-contention.md` | Extend `POST1129-CPU-REBASELINE` with paired `GGML_NOHUGEPAGE=0|1` + `perf stat dTLB-load-misses` across 24T/48T local and 96T `--interleave=all`, and prototype size-thresholded `MADV_NOHUGEPAGE (< 32 MiB)` / `MADV_HUGEPAGE (>= 32 MiB)` in `ggml/src/ggml.c:393`. |
| `ACT-B2-9` | `intake-3054` | `cpu-decode-roofline-program.md` / `deepseek-v41-flash-evaluation.md` | Keep `#33255` out of C24 default pending review/Zen 5 smoke; apply in-register scale decode to `Q38FN` `iqk_gemm_kquants.cpp:1422` (`mul_mat_iq4_xs_r8_q8_k` stack-union stall) and, if `XFER-4b` reopens IQK MXFP4, vectorize `iqk_gemm_legacy_quants.cpp:151,190` (`ScaleHelperQ_0_MXFP4`). |
| `DEC-B2-2` | `intake-3085` | *(already integrated)* | `#19738` (`d903f30e2`) is already an ancestor of `C23 5b1b1b733`; provenance only. |
| `DEC-B2-3` | `intake-3054` | *(declined surfaced)* | Declined surfaced sources: `llama.cpp#19288` (baseline 1 KB E8M0 LUT already in C23 `2ceda3f66`), `llama.cpp#33290` (open NVFP4 UE4M3 scale validation, peripheral). |
| `DEC-B2-4` | `intake-3076` | *(declined)* | Decline porting bare-metal OS / NASM inference kernel (`6–7×` slower GEMV prefill, `0.6B` hard-coded, AVX2-only). |
