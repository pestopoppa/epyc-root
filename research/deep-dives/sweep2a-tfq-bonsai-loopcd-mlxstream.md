# Sweep 2A Deep Dive: Low-Bit Trellis (`TFQ5`), Looped Ternary (`Bonsai 2.5`), `LoopCD`, `mlx-stream` (`DeepSeek-V4.1`), Upstream `project-maya` & Deterministic Split-K / Fused MoE Routing

**Run:** 2026-11-30 X-Distilled Research-Intake Batch — Stage 2b Expansion (Sweep 2A)  
**Assigned Sources (6, all verified NEW vs. `/workspace/research/intake_index.yaml`):** `S2A-01` (`blog.tiltastech.com` Bonsai 2.5), `S2A-02` (`ashhart/TFQ`), `S2A-03` (`jasontitus/mlx-stream`), `S2A-04` (`ddalcu/mlx-serve#1348`), `S2A-05` (`mw00/project-maya#1095`), `S2A-06` (`ashhart/TensorFold#5684`).  
**Target Hardware Lens (Dual-Hardware Mandatory):**
- **GPU:** AMD Instinct MI210 (`gfx90a`, CDNA2, `104` CUs, `64 GiB` HBM2e @ `1,638 GB/s`, `wave64`, `64 KiB` LDS with `32 × 4 B` banks, `16 KiB` non-coherent per-CU vL1d, MFMA FP16/BF16 `181 TFLOPS` / FP32 `22.6 TFLOPS`, ROCm 6.2; **NO FP8**, **NO hardware RT/BVH cores**, **NO BC4 TMUs**, PCIe Gen4 x16 `~25–26 GB/s`).
- **CPU:** AMD EPYC 9655 Zen 5 (`96C/192T`, AVX-512 VBMI/VNNI, `48 KiB` L1d/core, NPS4, `1.13 TB` DDR5-5600 `E22-cpu-membw-ddr5-5600-20261129`: `117.8–124.8 GB/s` 24T, `248.8 GB/s` 48T, `485.9–539.3 GB/s` 96T).  
**Kernel Baseline:** Frozen production `v10` (`ffc1bac82`, `llama-server --version 10303`); active experimental candidate `C25` (`e2248eb21`) / `C26` (`3c984e428`).  
**Claim Grammar:** **MEASURED** = local EPYC/MI210 observation; **CLAIMED** = author-reported external metric (quarantined until reproduced locally); **CODE-VERIFIED** = directly audited in fetched primary source code/diffs; **PROJECTION** = explicit arithmetic against measured hardware ceilings.  
**Policy Compliance:** Reset Directive (`vidya-belief-quarantine` — zero belief tick tags, zero Vidya adapter-wiring tasks, skip `cite-check`); PII Hygiene (`pii_precommit.sh` — zero bare 12–19 digit numeric runs). Raw fetched artifacts reside exclusively under `/mnt/raid0/llm/tmp/intake-20261130-xdistilled-staging/raw-sources/s2a/`.

---

## 1. Executive Summary & Sweep-2A Master Disposition Matrix

| Temp ID | Expanded From | Primary Source & Audited Revision | Raw Artifact (`raw-sources/s2a/`) | Depth / Status | Verdict | Highest-ROI Dual-Hardware Takeaway (`MI210 gfx90a` + `EPYC 9655 E22`) | Primary Local Targets |
|---|---|---|---|---|---|---|---|
| **`S2A-01`** | `X4-02` (`intake-3122`..`3125`) | [Looping 1.76-Bit Ternary Bonsai 2.5 on a 24 GB Mac](https://blog.tiltastech.com/projects/looped-bonsai-25-ternary-apple-silicon/) (Jason Titus, `2026-11-29`) | `s2a01_bonsai25.html` (`47.1 KB`) | `FULL` / `dive-verified` | `adopt_patterns` | **Two load-bearing laws for `INF-80` + `INF-50`:** (1) **`v0.3.5` Hadamard-MTP inverse boundary** (`0.0% -> 71.8–79.3%` acceptance, `+41%` decode) proves ANY Hadamard-rotated low-bit model (`EXL3`, `TFQ5`, `Bonsai`, `QuaRot`) MUST invert/conjugate the rotation at drafter/MTP hidden taps; (2) **Bit-width vs. $T_{\text{opt}}$ noise ceiling** (`T=4` collapses 1.76-bit `44.4% -> 27.8%` while lifting 8-bit `44.4% -> 66.7%`). Reject 1.76-bit Bonsai on `64 GiB` MI210 (`8-bit T=2+CD` is smarter `61.1%` and `-47%` faster). | `INF-80` (`quantization-and-low-bit.md`), `INF-50` (`speculative-decoding.md`), `LOOPED-QWEN38-K0-SMOKE` |
| **`S2A-02`** | `X4-01` (`intake-1924`, `3095`, `3090`) | [`ashhart/TFQ`](https://github.com/ashhart/TFQ) (`@f211ca515f`, `v4.1.1`, `2026-11-29`, Apache-2.0) | `s2a02_tfq_{readme,bench}`, `s2a02_tfq5_{doc,format_hpp,cuda_cuh,metal,ref_py}`, `s2a02_tfq3_hip_h` | `FULL` / `dive-verified` | `worth_investigating` | **`TFQ5` beats EXLR8 on 34/34 KL runs (`-17.02%` KL on Llama-3.1-8B at `2.500 bpw` via `FLAG_PER_ROWBLK_RATE` half-bit mixing)** via 3-op Weyl golden-angle decode (`lut_fp16[(st*0x61C88647u)>>21]`). **Code-verified hardware catch:** `src/kernels/hip/tfq3_hip.h` is TFQ3-only & unverified; on MI210 `gfx90a`, `lut_fp16[2048]` (`4 KiB`) faces ~3.5–4.0× random LDS bank conflicts + quarter-rate `v_mul_lo_u32` (fixable via 2× `v_mul_u32_u24` split) and NO FP8 MFMA; on Zen 5 `E22` (`539 GB/s`), 2048-entry LUT forces `vpgatherdd` (`~1.8–2.4×` gather-bound vs `vpermi2b`+`vpdpwssd` `IQ2`/`IQ3`/`Q3_K`). Zero `</think>` / RTAQ eval yet. | `INF-80` (`quantization-and-low-bit.md`), `EXL3-LB1b-C23`, `QUANT-LOOPCHK-AND-GATE-1` |
| **`S2A-03`** | `X4-02` (`INF-77`) | [`jasontitus/mlx-stream`](https://github.com/jasontitus/mlx-stream) (`@db5a288b9f`, `2026-10-11`, MIT) | `s2a03_mlxstream_readme`, `s2a03_docs_{mlx-stream,lookahead-predictor}_md`, `s2a03_src_{deepseek_v41*,exl3_quant,expert_stream,expert_lookahead}_zig` | `FULL` / `dive-verified` | `adopt_patterns` | **Exact `deepseek_v41` geometry confirmed (`40` MoE layers × `384` routed `top_k=6` + `1` shared, `H=5120`, `I=2304`, CSA2 `{swa_only,full,reindex,reuse}` w/ `W=128` + `index_topk=512`, `4`-stream HC, L1/L14 Engram, DSpark, `1M` ctx).** Reject SSD/PCIe decode streaming on our `1.13 TB` EPYC host (`485–539 GB/s` RAM is `35–39×` faster than `13.8 GB/s` SSD and `~20×` faster than `26 GB/s` PCIe Gen4!); **adopt 3 high-ROI patterns into `INF-77`:** `int32[512]` + 1-bit candidate-block packing (`2 GiB`-capped indexer), `munmap` transient arenas, and pre-attention router lookahead strictly for batched MI210 prefill. | `INF-77` (`deepseek-v41-flash-evaluation.md`), `DS41-W-12`, `C24-MOE-CACHE-CPUSHARE-SMOKE` |
| **`S2A-04`** | `X4-02` (`intake-3125`, `3104`) | [`ddalcu/mlx-serve#1348`](https://github.com/ddalcu/mlx-serve/pull/1348) (`dac98d8` merged `2026-11-28`, by `beamivalice`) | `s2a04_pr1348_{html,diff}` (`65.5 KB` diff) | `FULL` / `dive-verified` | `adopt_patterns` | **First production serving implementation of all 3 LoopCD modes (`hidden`/`logits`/`adaptive`).** Exposes 4 engineering rules for `llama.cpp-experimental` & `unified_qwen_tune.py`: (1) Default strictly to **`LoopCD-Hidden`** (`0` extra coda KV slots, `<0.01%` latency; `logits`/`adaptive` cut M5 Max decode `-14%..-34%` and add `+0.82 ms`/tok MI210 / `+2.5 ms`/tok Zen 5 LM-head tax on 27B); (2) Extrapolate multi-block residual banks (`blocks`) alongside `h` on Inkling-2; (3) Namespace prefix/SSD KV caches (`loopcd-{mode}-r{ref}-w{w}`) + fail-closed config validation; (4) Measure drafter acceptance loss under shifted LoopCD logits (`PR #1348` merged with 0 quality evals!). | `speculative-decoding.md`, `model-evaluation-queue.md`, `UNIFIED-QWEN-TUNE-SCRIPT-1` Stage 5/6 |
| **`S2A-05`** | `intake-3105` | [`mw00/project-maya#1095`](https://github.com/mw00/project-maya/pull/1095) (`4d176d2`, merged locally `2026-11-21` into `v1.1.72`, tracked to `v1.1.84`/`v1.1.86`) | `s2a05_pr1095_{html,diff}` (`999 KB` diff) + upstream `mw00_releases.html`, `mw00_hip_cmake.txt`, `mw00_ik2_kernels_cuh.txt` | `FULL` / `dive-verified` | `adopt_patterns` | **Clean upstream-vs-fork reconciliation:** Upstream `mw00/project-maya` (`v1.1.72`..`v1.1.86`) merged PR `#1095`'s resident Inkling-2-Mini engine (`757` launches, NVFP4 2-limb MMA, DSpark `fast_block`) and added Inkling-2-Small, `--parallel 4`, `MAYA_HY4_SLOT_KEEP=1`, and RDNA `ik2_rdna.inc` — **while STILL omitting `gfx90a` in `cmake/hip_backend.cmake` AND lacking `alesha-pro/maya-inkling-mini`'s GSQ-RCO IQ MMA, `IK2_REPACK_DENSE=1`, and `--ablate`!** Extracts 4 new portable wins: `cand_topk` device histogram sampling (`100.3 -> 110.2 t/s`), single-launch `route_token`, `IK2_RG_SLOTS` short-prompt expert groups (`118 -> 56 ms`), and per-step acceptance drafting controller (fixing `v1.1.74` static `--drafting auto` bug). | `rocm-kernel-authoring.md` (`INF-48`), `speculative-decoding.md` (`INF-50`), `model-evaluation-queue.md` |
| **`S2A-06`** | `X4-01` (`intake-1924`, `3089`) | [`ashhart/TensorFold#5684`](https://github.com/ashhart/TensorFold/pull/5684) (`@c73a380`, open `2026-11-30`) | `s2a06_pr5684_{html,diff}` (`62.6 KB` diff) | `FULL` / `dive-verified` | `adopt_patterns` | **Exact drop-in blueprint for `C26-GDN-SUBLAYER-AND-MFMA-SMOKE` (`GGML_HIP_Q8_SKINNY` determinism) & `C24-A3B-MMID-COMPACT-DESIGN`:** (1) `reduce_last` ticket barrier + ordered `s=0..sk-1` slice sum + self-reset (`0` memset launches) + shape-only batch-invariant `sk`; (2) Single-launch `tf_glm_router_select_plan` (4 launches -> 1) with atomic-free deterministic `rank` ordering; (3) Planted-control byte oracle (`tf_ctl_glm_launch_cut_word`) + `0xa5` scratch poison test. Includes exact ROCm 6.2 `gfx90a` acquire-release / `glc` vL1d coherency fix (avoiding CUDA `__ldcg` hazards!). | `INF-48` (`rocm-kernel-authoring.md`: `C24-A3B-MMID-COMPACT-DESIGN`, `C26-GDN-SUBLAYER-AND-MFMA-SMOKE`), `INF-50` (`SPEC-ID-NOISE-2`) |

---

## 2. `S2A-01` — Looping 1.76-Bit Ternary Bonsai 2.5 on a 24 GB Mac (`blog.tiltastech.com`)

**Primary Source:** `https://blog.tiltastech.com/projects/looped-bonsai-25-ternary-apple-silicon/` (Jason Titus, Nov 29, 2026; raw HTML `47,144 B`, extracted `9,981 chars` in `s2a01_bonsai25.extracted.txt`).  
**Cross-References:** `X4-02`, `intake-3122`..`3125`, `INF-80` (`quantization-and-low-bit.md`), `INF-50` (`speculative-decoding.md`: `LOOPED-QWEN38-K0-SMOKE`).

### 2.1 Empirical Audit & Methodological Caveats

Jason Titus plugged his BF16-trained `240 MB` `v3.1` recurrent-depth loop adapter **zero-shot (zero retraining)** onto PrismML's `1.76-bit` Ternary Bonsai 2.5 27B (`Had.1024`, `9.0 GB` on disk, `prism-ml/Ternary-Bonsai-2.5-27B-mlx-2bit`) via `mlx-serve` plugin `v0.3.5`.

#### Hard-18 Full Bit-Width × Recurrent-Depth Scaling Matrix (`M2 Max`, `temp=0.0`, `[CLAIMED]`)

| Model & Mode | Peak Unified RAM | Hard-18 Score | Mean `<think>` Tokens | 1-Stream tok/s | Time/Q (1-Stream) | 3-Worker Wall |
|---|---:|---:|---:|---:|---:|---:|
| 1-bit Bonsai 27B (`Qwen3.6`, `Q1_0_g128`, `T=1`) | `10.67 GB` | `16.7%` (`3/18`) | `4,664` (`15` cap) | `24.02` | `194.2 s` | `54.8 m` |
| **1.76-bit Bonsai 2.5 Non-Looped (`T=1`)** | `12.1 GB` | `44.4%` (`8/18`) | `3,716` | `20.36` | `182.5 s` | `50.2 m` |
| 1.76-bit Bonsai 2.5 Looped `T=2` ($\omega=0$) | `12.3 GB` | `44.4%` (`8/18`) | `3,261` (`-12%`) | `11.82` | `275.9 s` | `57.4 m` |
| **1.76-bit Bonsai 2.5 Looped `T=2 + LoopCD` ($\omega=0.25$)** | `12.3–17.1 GB` | **`50.0%` (`9/18`)** | `3,356` (`-10%`) | `10.42` | `322.1 s` (`+76%`) | `61.8 m` |
| 1.76-bit Bonsai 2.5 Looped `T=3 + LoopCD` ($\omega=0.15$) | `13.7 GB` | `44.4%` (`8/18`) | `2,974` (`-20%`) | `11.21` | `265.3 s` | `68.8 m` |
| 1.76-bit Bonsai 2.5 Looped `T=4` ($\omega=0$ / $\omega=0.15$) | `18.4` / `17.0 GB` | **`27.8%` (`5/18`)** / `38.9%` (`7/18`) | `3,690` / `3,400` | `7.41` / `6.78` | `498.0` / `501.5 s` | `101.0` / `100.8 m` |
| Ref: 4-bit Non-Looped (`T=1`) / **Looped `T=3+CD`** | `22.9` / `22.0 GB` | `38.9%` (`7/18`) / **`50.0%` (`9/18`)** | `3,314` / `2,322` (`-30%`) | `16.68` / `15.12` | `198.7` / **`153.6 s` (`-23%`)** | `47.4` / `38.4 m` |
| Ref: 8-bit Non-Looped (`T=1`) / **Looped `T=2+CD`** / **`T=4+CD`** | `32.9` / `34.4` / `37.0 GB` | `44.4%` (`8/18`) / **`61.1%` (`11/18`)** / **`66.7%` (`12/18`)** | `3,543` / `1,911` (`-46%`) / `2,175` (`-39%`) | `12.73` / `12.86` / `9.81` | `278.3` / **`148.6 s` (`-47%`)** / `221.7 s` (`-20%`) | `40.7` / **`29.5 m`** / `46.0 m` |

- **72-Prompt Quantization-Drift Probe:** Zero-shot looping (`T=3+LoopCD`) reduced next-token KL vs. 8-bit by **`-26%` (`0.217 -> 0.160`)**.
- **284-Question Public Suite Audit (`24 GB` M4 Pro Mac mini, `T=3+LoopCD`, `c=6` streams @ `16k` ctx, `--no-mtp --kv-quant 8`, `16.32 GB` peak RAM) — CRITICAL CONDITIONING CAVEATS:**
  1. The headline **`93.5%` (`72/77`)** is **conditioned on the `77/120` hard `<think>` items (`64.2%` completion rate!) that finished under the `12.3k–14.3k` batch cap**. Unconditional scores lag `54 GB` BF16 Looped substantially: **AIME 2025 `19/30` (`63.3%` vs. `90.0%` BF16 Looped, `11` capped)**, **LiveCodeBench v6 sub40 `21/40` (`52.5%` vs. `77.5%`, `18` capped)**, **GPQA Gate-50 `32/50` (`64.0%` vs. `80.0%`, `14` capped)**. Thus `43/48` misses hit the `16k` context ceiling (`c=6`), meaning sub-2-bit looping did NOT preserve BF16's `-52%` token compression under tight context caps.
  2. **`HumanEval+ Direct` `149/164` (`90.9%`)** is explicitly flagged by the author as non-comparable to BF16's `79.9%/80.5%` EvalPlus raw-completion scores because Bonsai ran a chat-instruct prompt (`"Complete the following Python function..."`).
  3. **Hard-18 small-sample caveat (`n=18`):** `50.0%` (`9/18`) vs. `44.4%` (`8/18`) is literally a **single problem** difference (well within binomial noise).

### 2.2 The Two Load-Bearing Technical Laws Extracted for `INF-80` & `INF-50`

#### Law 1: The `v0.3.5` Hadamard-MTP Boundary Conjugation Rule (`0.0% -> 71.8%–79.3%` Acceptance)
- **Root Cause (`s2a01_bonsai25.extracted.txt`):** Bonsai 2.5 weights live in a Hadamard-rotated basis (`Had.1024`), whereas the calibrated BF16 MTP drafter head expects unrotated hidden states. In plugin `v0.3.4`, feeding rotated hidden states directly to MTP yielded **`0.0%` draft acceptance**. Applying the inverse Hadamard transform at the MTP boundary in `v0.3.5` jumped acceptance to **`71.8%–79.3%` (`1.06 tok/round`)** and lifted interactive `<think>` decode **`+41%`** (`12.08 tok/s` @ `12.60 GB` RAM).
- **Direct Impact on `INF-80` + `INF-50` (`DFlash2` / `MTP` + `EXL3` / `TFQ5` / `QuaRot`):**
  - `DFlash2` taps **5 hidden layers** (and `Inkling-2-Mini` DSpark taps visits `5, 23, 41` + final hidden). Whenever we evaluate a Hadamard-rotated quantization format (`EXL3`, `TFQ5`, `QuaRot`/`SpinQuant` `QUANT-ROT-1`), **if the residual stream itself is stored/propagated in a rotated basis (as in Bonsai/SpinQuant $R_1$), EVERY drafter/MTP tap MUST apply $H^{-1}$ (or pre-conjugate the drafter input projection $W_{\text{draft}}' = W_{\text{draft}} H$) before entering the drafter**, or acceptance collapses to `0%`!
  - Note the important distinction: **`EXL3` and `TFQ5` apply per-linear `2D FWHT-128` inside each linear layer** ($W = \operatorname{diag}(s_v) H_{128} \hat{Q} H_{128}^T \operatorname{diag}(s_u)$), restoring the unrotated residual basis at every linear output — so `EXL3`/`TFQ5` keep standard `DFlash2` hidden taps basis-compatible, **whereas online residual-stream rotation (`SpinQuant` $R_1$ / `Bonsai Had.1024`) requires explicit inverse Hadamard at all 5 `DFlash2` tap points!**

#### Law 2: Quantization Bit-Width Sets the Optimal Recurrent-Depth Ceiling ($T_{\text{opt}}$)
- Compare `Hard-18` across bit-widths:
  - **8-bit (`Q8_0`):** Improves monotonically up to `T=4+LoopCD` (`44.4% -> 61.1%` at `T=2` -> **`66.7%` at `T=4`**), with `-46%` tokens and **`-47%` wall-clock** at `T=2+CD`!
  - **4-bit:** Peaks cleanly at `T=3+LoopCD` (`38.9% -> 50.0%`, `-30%` tokens, **`-23%` wall-clock**).
  - **1.76-bit ternary:** Peaks early at `T=2+LoopCD` (`50.0%`, only `-10%` tokens) and **collapses catastrophically at `T=4`** (`44.4% -> 27.8%` unguided, `38.9%` with LoopCD) because iterating a noisy ternary core $4\times$ compounds quantization error faster than recurrence refines the hidden state!
- **Per-Pass `fwht` Wall-Clock Penalty:** On 1.76-bit Bonsai, each looped pass executes an extra on-the-fly `fwht` across core blocks, cutting single-stream decode `-45%..-49%` (`20.36 -> 10.42–11.21 tok/s`), turning `T=2+CD` into a **`+76%` wall-clock slowdown** (`322.1 s` vs. `182.5 s`) on Hard-18 (only net faster on scheduling tasks where token cut reached `-45%`).

### 2.3 Dual-Hardware Analysis (`MI210 gfx90a` & `EPYC 9655 Zen 5 E22`)
- **MI210 (`gfx90a`, `64 GiB` HBM2e @ `1,638 GB/s`):** **DO NOT adopt 1.76-bit Bonsai for `Qwen3.8-27B`.** Unlike a `24 GB` Mac mini, our MI210 holds full `27B Q8_0` (`27.05 GiB`) + `T=3` loop (`56.1 GiB` total with `DFlash2 Q8_0` + `np=4` `384k` KV!) or Loop-Aware `Q4/Q6/Q8` (`~17 GiB`) effortlessly. On MI210, **8-bit Looped (`T=2+CD` / `T=3+CD`) delivers `+11..+17 pp` higher accuracy than 1.76-bit Bonsai AND cuts wall-clock `-47%`** with zero extra per-pass `fwht` overhead! Actionable takeaway for `LOOPED-QWEN38-K0-SMOKE`: test `T=2` alongside `T=3` on `Q8_0` (Hard-18 shows `8-bit T=2+CD` achieves the fastest wall-clock `-47%` and `61.1%` score!).
- **EPYC 9655 Zen 5 (`1.13 TB` DDR5-5600 `E22` `485.9–539.3 GB/s`, AVX-512):** Capacity is never constrained in `1.13 TB` RAM, and `1.76-bit` ternary + `Had.1024` `fwht` adds heavy CPU ALU overhead per pass (`10` butterfly stages over `1024` floats per projection). By contrast, our `GGML_IQK=1` AVX-512 Loop-Aware `Q8/Q6/Q4_K_M` (`~17.2 GB`, `0` runtime `fwht`!) preserves `T=3` stability (`-30%..-46%` tokens) while running `~1.6×` faster raw decode than `Q8_0` (`~22–26 tok/s` at `T=2` $\implies$ `~2.2–3.3×` net wall-clock win!). Only evaluate sub-2-bit ternary on CPU if a `>500B` future model exceeds RAM or latency floor AND passes `QUANT-LOOPCHK-AND-GATE-1`.

---

## 3. `S2A-02` — `ashhart/TFQ`: TensorFold Native Quantization (`TFQ5` Weyl Golden-Angle 16-Bit Gaussian Trellis)

**Primary Source:** `https://github.com/ashhart/TFQ` (Apache-2.0, HEAD `f211ca515f`, `v4.1.1`, `2026-11-29`; audited `README.md`, `docs/TFQ5_TRELLIS.md`, `docs/BENCHMARKS.md`, `src/converters/tfq5/tfq5_format.hpp`, `src/kernels/cuda/tfq5_cuda.cuh`, `src/kernels/metal/tfq5_metal.metal`, `src/kernels/hip/tfq3_hip.h`, `reference/tfq5_trellis.py`).  
**Cross-References:** `X4-01`, `intake-1924`, `intake-3095`, `intake-3090` (RTAQ), `INF-80` (`quantization-and-low-bit.md`: `EXL3-LB1b-C23`, `EXL3-3`, `QUANT-LOOPCHK-AND-GATE-1`).

### 3.1 Format, Math & Code-Verified Architecture (`PWV5` / `TFP5` v5)

`TFQ5` (`v4.0.0` / `v4.1.0` / `v4.1.1`) replaces legacy `TFQ3` (`PWV3` 2D-AffineCoset) and `TFQ4-E8P` (`2.001/2.251 bpw` QuIP# $E_8$) with an **open-start 16-bit Weyl Golden-Angle Gaussian Trellis**:

1. **Core 3-Op Dequantization (`docs/TFQ5_TRELLIS.md:27`, `tfq5_cuda.cuh:238-245`, `tfq5_metal.metal:137-138`):**
   ```c
   // lut_fp16[2048] (4 KiB): exact symmetric conditional-expectation N(0,1) bin-means
   // M = 0x61C88647u = round((1 - phi^-1) * 2^32) | 1  (golden angle)
   half w = lut_fp16[(state * 0x61C88647u) >> 21];
   ```
   - **Quasi-Monte Carlo sibling stratification:** Outgoing $2^K$ sibling states $s_0 + j$ map to $u_j = (u_0 + j(1 - \phi^{-1})) \bmod 1$ around $\Phi^{-1}(u)$, eliminating random clumping (`+0.26` to `+0.46 dB` over EXLR8 E4M3 MCG; `+0.15` to `+0.38 dB` over idealized i.i.d. 65,536-state Gaussian codebook!).
   - **Canonical `PWV5` table (`16 KiB` file, `XXH64 = 0xd94ffc03d8b9c9d8`):** `lut_fp16[2048]` (`4 KiB`) + `lut_e4m3[2048]` (`2 KiB`, pre-rounded OCP `float8_e4m3fn` for Hopper/Blackwell `2×`-TFLOPS FP8 prefill).
   - **Open-start shift register (`seed_init = 0x5A5Au`):** Eliminates circular ring-closure penalty (`+0.03..+0.16 dB`) and modulo wrap in GPU kernels.
2. **Half-Bit Ladder (`rate_x2 ∈ {3..10}` $\implies$ `1.5..5.0 bpw`) + `FLAG_PER_ROWBLK_RATE` (`tfq5_format.hpp:108-180`):**
   - Alternating `(k_even, k_odd)` steps (`k_even = rate_x2 >> 1`, `k_odd = (rate_x2 + 1) >> 1`) pack into `16 * rate_x2` bytes (`4 * rate_x2` `u32` words: `48 B` @ `1.5b`, `64 B` @ `2.0b`, `80 B` @ `2.5b`, `96 B` @ `3.0b`, `112 B` @ `3.5b`, `128 B` @ `4.0b`, `144 B` @ `4.5b`, `160 B` @ `5.0b`) per independent `16×16` tile (`64` tiles per `128×128` super-block).
   - **`FLAG_PER_ROWBLK_RATE` (`v4.1.0`):** Inline `uint8_t rowblk_rates[nbr]` + `uint64_t rowblk_word_offs[nbr+1]` (`0.0005 bpw` overhead) lets each `128`-row block pick its own `0.5 bpw` tier via lower-convex-hull K-FAC Fisher knapsack (`tools/tfq5_knapsack.py`) + 2-step exact FP16 coordinate-descent scale polish. Because 1 CTA/threadgroup owns 1 `128`-row block (`br`), **zero warp divergence** occurs (`TFQ5_DEV_SWITCH_RATE` dispatches at CTA level) and `Col-TP` / `Row-TP` (`--tp 2/4/8`) stay 100% stateless!
3. **Matrix Reconstruction & Tile Placement (`reference/tfq5_trellis.py:16,246-252`):**
   - $W = \operatorname{diag}(s_v)\, H_{128}\, (S_{\text{blk}} \odot Q_{\text{trellis}})\, H_{128}^T\, \operatorname{diag}(s_u)$ (`su[C]` / `sv[R]` fused into input/output `FWHT-128`).
   - Stream index `p = 8*l + j` maps to `out_r = (l >> 2) + 8*(j >> 2)`, `in_c = 2*(l & 3) + (j & 1) + 8*((j >> 1) & 1)` — landing directly in NVIDIA `mma.sync.aligned.m16n8k16` B-fragment registers with **zero SMEM weight staging** (`0 bytes spill` across `sm_80..sm_121`).
   - **Byte-exact cross-platform conversion (`20/20` SHA-256 verified):** Metal and CUDA converters emit byte-for-byte identical `.tffp5` shards across all 8 rates, mixed-rowblk, LDLQ, and a real 127.4M-weight Inkling-2-Mini `L00` 16-expert shard.

### 3.2 Quality & Speed Audit + Critical `RTAQ` (`intake-3090`) Gap

- **Controlled Quality Receipts vs. EXLR8 (`[CLAIMED — JSON receipts committed in benchmarks/]`):**
  - **`34/34` win rate on exact `fp64` full-vocab KL (`-3.6%` to `-19.0%`)** under identical Sinkhorn `su/sv`, `128×128` Hadamard, Block-16 LDLQ, 65,536-state Viterbi, and K-FAC knapsack:
  - **`Meta-Llama-3.1-8B-Instruct` (all 224 linears, `16,384` WikiText-2 test tok):** At `2.500 bpw` mixed, **TFQ5 `{2.0, 2.5, 3.0}`** cuts exact `128k`-vocab KL **`-17.02%`** (`0.122527` vs. `0.147660`), ΔPPL **`-8.54%`** (`8.5267` vs. `8.6240`), Top-1 **`+0.98 pp`** (`85.53%` vs. `84.55%`) — driven by **`58.78%` (`6,020/10,752`) of row-blocks choosing native `2.5 bpw`** instead of EXLR8's forced `50%/50%` `{2,3}` split! At uniform `2.0b`: `-4.27%` KL; at uniform `3.0b`: `-8.19%` KL (PPL `7.9883` vs. `7.9781` tie).
  - **`Qwen2.5-1.5B` (all 196 linears):** Uniform `TFQ5 2.50b` alone (`PPL 10.5424`, `KL 0.170527`) beats EXLR8 `{2,3,4}` mixed (`10.7386`, `0.182670`); mixed `TFQ5 {2.0, 2.5, 3.0}` cuts ΔPPL **`-26.98%`** & KL **`-18.42%`**.
  - **Apple M5 Max Metal (`18/18` wins vs. EXLR8):** `1.13×–1.39×` faster decode (`151–372 GB/s`) & `1.03×–1.94×` faster prefill (`16.6–19.6 TFLOPS`); live `Llama-3.1-8B` `2.5b` mixed at `50.3 tok/s`. NVIDIA GB10 (`sm_121`): `380.3 GB/s` (`4.0b` `rows=1`), `32.11 TFLOPS` FP8 prefill.
- **CRITICAL CONTRADICTIONS & BLIND SPOTS FOR OUR STACK:**
  1. **Zero Reasoning / Termination / Loop Evaluation (`intake-3090` RTAQ gap!):** Every `TFQ5` quality receipt measures **WikiText-2 PPL & KL ONLY** (zero AIME, LiveCodeBench, GPQA, `</think>` termination rate, or `(30,20)` verbatim loop-rate measurement!). `RTAQ` (`intake-3090`) proved sub-3-bit MoE quantization can preserve WikiText-2 PPL while collapsing `</think>` termination unless ~2.2% termination-critical experts stay high-precision. Although `TFQ5`'s `FLAG_PER_ROWBLK_RATE` + `moe_heat_rank.hpp` is structurally ideal for pinning termination experts at `4.5–5.0 bpw`, its data-free ranker uses router L2 norms + weight energy (NOT termination-gradient sensitivity!).
  2. **HIP Support Audit (`src/kernels/hip/tfq3_hip.h`):** `README.md:151` explicitly marks `tfq3_hip.h` **`[SOURCE-ONLY / NOT HARDWARE-VERIFIED]`** — AND direct code inspection confirms `tfq3_hip.h` implements **legacy `TFQ3` (`PWV3` 3/4/5b) ONLY**, NOT `TFQ5`! (Positively, `tfq3_hip.h:99-116` uses explicit `width=32` `__shfl_xor(..., 32)` sub-waves for `gfx90a`/`gfx942` wave64 compatibility — unlike TensorFold's `zig/src/hip/caps.zig` which panics on `gfx90a`.)
  3. **Install Hygiene:** `README.md:43` advertises `curl -fsSL https://raw.githubusercontent.com/ashhart/TFQ/main/install.sh | bash` — strictly forbidden on EPYC hosts; always pin a commit SHA and build locally.

### 3.3 Cycle-Level Dual-Hardware Dequant Cost Analysis (`TFQ5` vs. `EXL3` vs. `IQ2`/`IQ3`/`Q3_K`/`RTAQ`)

| Hardware Dimension | **`TFQ5` (Weyl Golden-Angle `4 KiB` LUT + `FWHT-128`)** | **`EXL3` (`mul1` / `mcg` Shift-Add Trellis + `FWHT-128`)** | **`IQ2_S` / `IQ3_S` / `Q3_K` / `IQ4_XS` (`GGML_IQK=1` / `MMVQ`)** |
|---|---|---|---|
| **MI210 `gfx90a` — LUT / LDS Bank Conflicts** | `lut_fp16[2048]` = `4 KiB` (`6.25%` of `64 KiB` LDS — 0 occupancy loss). **HAZARD:** `gfx90a` has `32 × 4 B` LDS banks (`bank = (idx>>1)&31`); uniform random `(st*M)>>21` across 32 lanes produces **`E[max] ≈ 3.5–4.0×` bank conflicts per `ds_read_u16`** (~28–32 LDS cycles per 8 weights/half-wave!). Mitigable via 2× LUT bank duplication (`8 KiB`) or wave occupancy $\ge 4$/SIMD hiding LDS behind HBM. | **0 LDS LUT conflicts** (procedural integer ALU `mul1`/`mcg` in VGPRs, `0 B` LDS codebook!). | Tiny 16–256 B LUTs or register bit-unpack (`v_bfe`/`v_perm_b32`); **0 random LDS scatter**. |
| **MI210 `gfx90a` — VALU / Mul & MFMA Fit** | **ISA CATCH:** `v_mul_lo_u32` on CDNA2 is **quarter-rate (`4 cyc/wave64`)**! Because `state` is `16-bit`, splitting `state * 0x61C88647u` into **`2×` full-rate `v_mul_u32_u24` (`(st*0x61C886)<<8 + st*0x47`)** halves VALU cycles (`32 -> 16 cyc/8w`)! **MFMA mismatch:** TFQ5's NVIDIA wave32 `m16n8k16` placement does NOT directly match CDNA2 wave64 `v_mfma_f32_16x16x16f16` $\implies$ needs `512 B` LDS `16×16` remap for prefill. **NO FP8 MFMA** (`lut_e4m3` dead on MI210). | Pure VALU (`v_mul_u32_u24` / shifts / XORs + FMA); `EXL3-3` already passed `gfx90a` GEMV oracle (`quantization-and-low-bit.md:61`), MFMA prefill envelope under investigation (`EXL3-MFMA-FP16-ENV-1`). | Native `v_dot4_i32_i8` / `v_mfma` in `C25`; saturates HBM2e (`1,638 GB/s` = `~6.55 TB/s FP16-eq` @ 4b). |
| **MI210 `gfx90a` — HBM2e vs. Compute Balance** | `1,638 GB/s / 104 CUs = 9.26 B/cyc/CU` (`~69 cyc/SIMD` per `160 B` @ `2.5 bpw`). With `v_mul_u32_u24` split + `>=4` waves/SIMD, **`56–64` VALU+LDS cycles stays roughly HBM-matched at `>=2.5 bpw`** (borderline LDS-bound at `1.5–2.0 bpw`). | HBM2e-matched at `>=3.0 bpw`; VALU-bound below `2.5 bpw` without 24-bit mul optimization. | Strictly HBM2e-bound at `M=1..4` (`Q4_K`/`IQ4_XS`/`Q8_0`). |
| **EPYC 9655 Zen 5 (`E22` `539.3 GB/s`) — AVX-512 Cost** | **`4 KiB` LUT fits `12×` in `48 KiB` L1d — BUT `2,048` entries is `32×` too wide for register `vpermi2b`/`vpermi2w`!** Must run `vpmulld` + `vpsrld` + **`vpgatherdd` (`16` L1d gathers $\approx 5–6$ cyc)** + FP32 `vfmadd231ps` = **`~6–8 cyc / 16 weights`**. At `E22` `539.3 GB/s / 96C = 1.48 B/cyc/core`, `16` weights @ `2.5 bpw` (`5.0 B`) arrive in **`3.38 cyc`** $\implies$ **`1.8–2.4×` gather/compute-bound on Zen 5** (capping effective BW at `~220–300 GB/s`!). | Pure arithmetic (`vpmulld` + shifts + FP32 FMA, **0 `vpgatherdd`**): `~3.5–4.5 cyc / 16w`, near memory-matched at `2.5–3.0 bpw` (though `16` FP32 MACs/cyc vs `64` VNNI MACs/cyc). | **`vpermi2b` + `vpmultishiftqb` + `vpdpwssd` (`GGML_IQK=1`, `#33331`): `<1.5 cyc / 16w`**, **100% saturates `485.9–539.3 GB/s` DDR5-5600**! |
| **Actionable Verdict (`INF-80`)** | **High-value MI210 quality candidate** (especially `FLAG_PER_ROWBLK_RATE` `2.5–3.5 bpw` for future MoE if `EXL3-LB1b-C23` justifies sub-4b); **CPU gather-bound on Zen 5 `E22`**. Gate any port on `QUANT-LOOPCHK-AND-GATE-1` (`</think>` + `(30,20)` loop + `KLD_H80`)! | Existing `INF-80` lane (`EXL3-3`, `NARIQ-EXL3-FEAS-1`); `TFQ5` beats EXL3/EXLR8 in quality at `2.5 bpw` via half-bit mixing. | **Incumbent champion on Zen 5 `E22`**; pair with `RTAQ` ~2.2% `ffn_*_exps_hi` sidecar ONLY if sub-3b fails `QUANT-LOOPCHK-AND-GATE-1`. |

---

## 4. `S2A-03` — `jasontitus/mlx-stream`: `DeepSeek-V4.1-Flash` (`deepseek_v41`) Arch Plugin, SSD Expert Streaming & EXL3 `3.0 bpw`

**Primary Source:** `https://github.com/jasontitus/mlx-stream` (MIT License, HEAD `db5a288b9f`, `2026-10-11`, pushed `2026-10-23`, imported from `mlx-serve` fork `d38ef038`; audited `README.md`, `docs/mlx-stream.md`, `docs/lookahead-predictor.md`, `src/deepseek_v41.zig`, `src/deepseek_v41_cache.zig`, `src/deepseek_v41_engram.zig`, `src/deepseek_v41_bill.zig`, `src/exl3_quant.zig`, `src/expert_stream.zig`).  
**Cross-References:** `X4-02`, `INF-77` (`handoffs/active/deepseek-v41-flash-evaluation.md`), `INF-80` (`EXL3-8`).

### 4.1 Code-Verified `deepseek_v41` Architecture Geometry (100% Aligned with Local `INF-77`)

Direct inspection of `src/deepseek_v41.zig`, `src/deepseek_v41_cache.zig`, and `docs/lookahead-predictor.md` confirms the exact `DeepSeek-V4.1-Flash` architecture (matching our local `INF-77` port down to every subsystem — note **CSA2, NOT GDN**):
- **MoE Geometry (`docs/lookahead-predictor.md:14`, `README.md:12-13`):** **`40` MoE layers** × **`384` routed experts**, **`top_k = 6`** routed experts + **`1` shared expert** (`n_shared_experts == 1`), `hidden_size = 5120`, `moe_intermediate_size = 2304`, SwiGLU with `swiglu_limit`. At **EXL3 `3.0 bpw`** (`K=3`, `mul1` codebook, `128`-wide Hadamard `suh/svh`, `9` record components = `6` gate/up + `3` down), all `40 × 384 = 15,360` routed experts pack into one **`204.5 GB`** file (`13.3 MB`/record).
- **Attention = CSA2 (Compressed Sparse Attention 2, `deepseek_v41.zig:753-825`, `deepseek_v41_cache.zig:75-151`):**
  - Four per-layer modes (`LayerMode = enum { swa_only, full, reindex, reuse }`), sliding window `W = 128` + indexer top-k `index_topk = 512` (`selected_keys = W + index_topk = 640`), `candidate_block_size = 8` packed **1 bit per block**, `q_lora_rank` + `o_lora_rank` / `o_groups`, `compress_rope_theta` with YaRN (`max_position_embeddings = 1,048,576`), softmax-gated pooled compressed-KV frontier rings (`frontierPush`), and cross-layer KV/indexer sharing (`kv_source`, `index_source`, `candidate_source`).
- **Hyper-Connections & Engram & DSpark (`deepseek_v41.zig:771-837`):**
  - **Hyper-Connections:** `hc_mult = 4` streams, `hc_sinkhorn_iters = 20`, mix width `(2 + hc_mult) * hc_mult = 24`.
  - **Engram:** `engram_layer_ids` (L1, L14), `hashCols = (max_ngram_size - 1) * n_heads = 24` rows/token/layer, resident sidecar `engram-residents.safetensors` (or `ENGRAM=prefetch` posted gathers).
  - **DSpark:** Multi-stage native drafter (`n_stages`, `block_size`, `target_layer_ids`, `markov_rank`, routed drafter experts) averaging `~5.3` tokens/verify step.

### 4.2 SSD Streaming, Pre-Attention Lookahead & Measured 1K–1M Context Ladder (`[CLAIMED]`)

On a `128 GB` Apple Silicon Mac (`112 GiB` GPU ceiling, `13.8 GB/s` uncached SSD via `O_NOFOLLOW` + `F_NOCACHE`), `mlx-stream` (`ef7677f`, `2026-10-07`) streams `13.3 MB` EXL3 expert records into fixed per-layer slot pools sized by an itemized pre-allocation `sdk.MemoryBill`:
- **Context Scaling (`README.md:71-86`):**
  - **`16,384` tok headline (`135` prompt / `166` decode rows):** **`667.5 tok/s` prefill** (`24.55 s` TTFT, `661.5` / `24.77 s` standalone cell), **`37.9 tok/s` decode** (`36.8` standalone), **`107.0 GB` peak / `108.3 GB` bound**.
  - **`131,072` tok (`130` / `164` rows):** `501.2 tok/s` prefill (`261.5 s` TTFT), `32.5 tok/s` decode (`106.8 GB` peak).
  - **`1,047,488` tok (`82` / `143` rows):** `262.6 tok/s` prefill (`3,988.9 s` TTFT), `11.1 tok/s` decode (`103.7 GB` peak / `108.0 GB` bound).
- **Zero-Training Pre-Attention Router Lookahead (`docs/lookahead-predictor.md`, by David Tai, citing Eliseev & Mazur `arXiv:2312.17238`):**
  - *Prompt pass:* Before Layer $L$'s attention, Layer $L$'s router scores the pre-attention normed input; hottest guesses stream into **empty slots only** (zero evictions!) while attention runs. At `16K`, **`5,096` of `6,319` (`81%`, `67.9 GB`)** records were issued early (`5,087/5,096` hits — though `16K` routes ~95% of experts anyway; `78%` issued early at `1M`), lifting `16K` prefill **`430.9 -> 475.2 tok/s` (`+10.3%`, co-shipped with a 3rd read window)** at only `0.6–0.75 s` predictor cost (`100 MB` temp batch scratch).
  - *Decode:* Layer $L+1$'s router scores Layer $L$'s MoE input to pre-read `2` records ahead (`54.5 MB` staging buffer).

### 4.3 Dual-Hardware Analysis: Why Our `1.13 TB` EPYC Host Inverts the SSD Premise — and What *Does* Transfer to `INF-77`

1. **EPYC 9655 Zen 5 (`1.13 TB` DDR5-5600 `E22` `485.9–539.3 GB/s`):**
   - **REJECT SSD expert streaming on CPU:** Our host holds the entire `519 GB` MXFP4 `DS41` (`POST1129-DS41-RECHECK`) or `~204.5 GB` EXL3-3b experts + trunk + `195 GiB` Engram **100% resident in DDR5-5600**, delivering **`485.9–539.3 GB/s`** — **`35×–39×` faster** than Apple's `13.8 GB/s` SSD! Reading `6` EXL3-3b experts/layer (`79.8 MB`) × `40` layers = `3.19 GB/token` $\implies$ `~152 tok/s` raw expert-read roofline (`~90–110 tok/s` at MXFP4 `~4.25 bpw` / `4.5 GB/token` before dense/Engram/attention!).
   - **ADOPT 3 HIGH-ROI PORTABLE PATTERNS DIRECTLY INTO `INF-77` (`DS41-W-12` / `DS41-B5` / `DS41-B9`):**
     1. **Compact Index Selection (`int32[512]` IDs + 1-Bit-Per-Block Candidates) + `2 GiB`-Capped Chunked Indexer Scoring (`README.md:114-119`, `deepseek_v41.zig:60-64`):** Replaces dense `[rows, positions]` boolean masks with `int32[512]` selected IDs + `1 bit / 8-tok block` candidate bitsets, capping indexer scratch above `~450K` positions at `2 GiB`. Directly applicable to `DS41-W-12` (`DS41-B5` candidate-block selection) and `Q38FN-INDEXER-TOPK-CPU`!
     2. **Explicit `munmap` of Large Prefill/Self-Check Host Transients (`README.md:120-122`):** Prevents `glibc` malloc's large-block arena cache from retaining dozens of GiB of NUMA-skewed dirty pages across EPYC's 4 NPS4 quadrants when serving `128K–1M` prompts alongside `519 GB` resident weights.
     3. **Fail-Closed Pre-Allocation `MemoryBill` (`sdk.MemoryBill`):** Itemized upfront accounting of weights + `195 GiB` Engram + bounded CSA2 rings + compressed lanes + prefill wave scratch before allocation — preventing silent swap thrash or OOM kills during `1M` `DS41` runs.
2. **MI210 (`gfx90a`, `64 GiB` HBM2e @ `1,638 GB/s`, PCIe Gen4 `~25–26 GB/s`):**
   - **Exact Decode vs. Prefill Split Physics for `C24-MOE-CACHE-CPUSHARE-SMOKE` & `EXL3-8`:**
     - *Decode (`B=1`, `6` routed experts/layer × `13.3 MB` = `79.8 MB`):* Streaming misses from RAM to MI210 over `25 GB/s` PCIe Gen4 costs **`3.19 ms/layer` (`128 ms/token` $\implies$ `<7.8 tok/s` cap)**, whereas executing those same 6 miss experts **in-place on 96T Zen 5 CPU (`500 GB/s`)** via `llama-moe-cache --moe-cache-cpu-share` costs **`0.16 ms/layer` (`6.4 ms/token`, `~20×` faster!)** without touching PCIe! Keep dense trunk + CSA2 KV + top-hot experts in MI210 HBM2e and execute decode misses on Zen 5 CPU!
     - *Batched / Long-Prompt Prefill (`512–16,384` tokens):* Here each `13.3 MB` expert transferred over PCIe (`0.53 ms` async SDMA) executes against `~10–300` tokens on MI210's `181 TFLOPS` FP16 MFMA! **Zero-training Layer-$L$ pre-attention router lookahead** (`docs/lookahead-predictor.md`) overlaps PCIe H2D expert prefetches directly behind CSA2 attention on MI210 — the ONLY regime where host->GPU expert streaming wins on discrete PCIe Gen4!

---

## 5. `S2A-04` — `ddalcu/mlx-serve/pull/1348`: Production `LoopCD` Contrastive Decoding (`inkling2`)

**Primary Source:** `https://github.com/ddalcu/mlx-serve/pull/1348` (merged commit `dac98d8` on `2026-11-28`, authored by `beamivalice`, `+798/-30` across 9 files; audited full PR conversation `s2a04_pr1348_html.extracted.txt` + full `65.5 KB` diff `s2a04_pr1348_diff.txt`).  
**Cross-References:** `X4-02`, `intake-3125` (`arXiv:2610.02185v1`), `intake-3104` (`Inkling-2-Mini`), `UNIFIED-QWEN-TUNE-SCRIPT-1` (`model-evaluation-queue.md:159`), `LOOPED-QWEN38-K0-SMOKE` (`speculative-decoding.md:160`).

### 5.1 Code-Verified LoopCD Architecture & Exact Equations (`config.zig`, `plugin.zig`, `bill_test.zig`)

PR `#1348` implements all three variants from `arXiv:2610.02185` on `inkling2_loop` at the checkpoint's native `num_passes`, controlled strictly via per-model JSON `model-settings.json` (`"loopcd": "hidden" | "logits" | "adaptive"` or `{"mode", "omega", "ref_pass"}`, `ref_pass ∈ [1, passes-1]` 1-indexed, default `1` = $h_1$, default $\omega = 0.3$ for `hidden`/`logits`, $\omega_{\max} = 0.5$ for `adaptive`):

1. **LoopCD-Hidden (Eq. 2 — `plugin.zig:645-665,720-729`):**
   - Captures `ref_h` at `at.layer == core_end - 1` on `at.pass == ref_pass - 1`. At the final pass (`at.pass == passes - 1`), extrapolates in FP32 and casts back:
     $$\tilde{h} = h_R + \omega \cdot (h_R - h_b)$$
   - **CRITICAL INKLING-2 MULTI-BLOCK RESIDUAL DETAIL (`plugin.zig:648-663`):** Because Inkling-2 carries an Attention-Residuals `blocks` bank across layers, `LoopCD-Hidden` ALSO captures `ref_bank = blocks[:, :, loop_blocks+1 : n_blocks]` at `ref_pass - 1` and extrapolates the looped bank segment through `layers.passOutput` before concatenating back onto `prefix`! Ignoring the residual bank on Attention-Residual models would leave half the recurrent state unguided.
   - **Zero extra KV/conv caches:** Runs *before* the post-loop coda (`[core_end, num_hidden_layers)`), so `cacheEntries() == visits()`.
2. **LoopCD-Logits Fixed (Eq. 3) & Adaptive Margin-Gated (Eq. 4 — `plugin.zig:676-715,734-755`):**
   - **Separate Reference-Coda Caches (`config.zig:373-395`):** Runs the full post-loop coda (`coda() = num_hidden_layers - core_end`) a **second time** starting from `(ref_h, ref_blocks)` into **isolated KV + short-conv cache slots `visits()..cacheEntries()`** (`cacheEntries() = visits() + coda()`), explicitly billed by `bill_test.zig` and sized into `opens` for speculative verify/commit!
   - Computes second LM head `z_ref = Head(ref_final)` and contrasts in FP32:
     - *Fixed:* $z' = z_R + \omega (z_R - z_b)$
     - *Adaptive (Eq. 4):* $p_R = \operatorname{softmax}(z_R)$, $\text{margin} = |t_0 - t_1| = p_{(1)} - p_{(2)}$ via `topk(2)`, $\omega_{\text{eff}} = \omega_{\max} \max(0, 1 - (p_{(1)} - p_{(2)}))$, $z' = z_R + \omega_{\text{eff}}(z_R - z_b)$ (collapses to identity when $p_{(1)} \approx 1$ and boosts guidance on uncertain top-2 ties!).
3. **Production Correctness Safeguards (`config.zig:470-475,504-513`, `proof_test.zig:925-1141`):**
   - **Prefix-Cache Namespacing:** Sets `p.cache.layout_namespace = "loopcd-{mode}-r{ref_pass}-w{omega:.4}"` so LoopCD never reads/pollutes stock SSD/RAM prefix caches.
   - **Fail-Closed Config Refusal:** Named as the sole exception in `docs/reference.md` to "ignore bad settings" — any typo in `loopcd` refuses the model load by name so a typo never silently serves unguided decoding.
   - **Exact Oracle Proofs:** Verifies `logits`/`adaptive` against independent 1-pass + 3-pass models (`max_diff < 1e-4`), `whole == chunked == stepwise`, `batched == solo`, and speculative `verify + commitPaths` over both main and reference-coda caches.

### 5.2 Measured Throughput Tax & Unverified Quality Gap (`[CLAIMED — PR #1348 Review Audit]`)

- **Measured M5 Max (`128 GB`) Decode Cost (`Inkling-2-Mini-MLX-8bit`, `llmprobe --rungs 4k,16k`, 3 interleaved runs, bundled draft head ON):**
  - Baseline (`loopcd` absent): **`140.6 tok/s` (`4k`) / `150.7 tok/s` (`16k`)**.
  - `adaptive` ($\omega=0.5$): **`121.2 tok/s` (`4k`, `-13.8%`) / `99.8 tok/s` (`16k`, `-33.8%`)**!
  - Author `beamivalice` explicitly noted: *"part of the cost is the draft's lower acceptance under the moved logits."*
- **CRITICAL AUDIT CATCH:** `MLXServe-PRBot` blocked PR `#1348` **twice** for shipping **zero quality evaluation** on Inkling-2-Mini and skipping the DFlash2 + non-NAX + sampled matrix — yet `ddalcu` merged commit `dac98d8` anyway without any Inkling-2-Mini quality proof!

### 5.3 Dual-Hardware Blueprint for `llama.cpp-experimental` & `unified_qwen_tune.py` (Stages 5–6)

- **Why `LoopCD-Hidden` Strictly Dominates `LoopCD-Logits`/`Adaptive` on Both MI210 & Zen 5:**
  - Consider our `Qwen3.8-27B` (`64` layers, `L24..39` core $\implies$ **`24` post-loop coda layers `L40..63`** + `248,320 × 5,120` LM head = **`1.35 GiB` in `Q8_0`**, `2.54 GiB` in BF16!):
    - **MI210 (`gfx90a`, `64 GiB` HBM2e @ `1,638 GB/s`):** Running `LoopCD-Logits`/`Adaptive` on `Qwen3.8-27B` would replay **24 extra coda layers (`+37.5%` trunk weights!) + 24 extra KV/GDN cache slots (`+74.8 MiB` GDN + `+51 KiB/tok` KV!) + a second `1.35 GiB` LM head (`+0.82 ms`/tok!)** — cutting raw MI210 decode by `~30–40%` BEFORE even counting DFlash2 acceptance loss! By contrast, **`LoopCD-Hidden`** (`ggml_add` + `ggml_scale` on `[5120]` FP32 at `L39` exit) touches **`40 KiB`**, runs in **`<2 µs` (`<0.01%`)**, adds **`0` extra KV/GDN slots**, and needs **`0` extra LM head reads**!
    - **EPYC 9655 Zen 5 (`E22` `485.9–539.3 GB/s`, AVX-512):** A second `1.35 GiB` LM head alone adds **`+2.5 ms/tok`** (`+24` coda layers adds **`+20 ms/tok`**!), whereas `LoopCD-Hidden` over `5,120` FP32 floats fits 100% in `48 KiB` L1d and executes in **`<0.5 µs` (`<0.002%`)**!
- **Concrete Implementation Contract for `llama.cpp-experimental` & `UNIFIED-QWEN-TUNE-SCRIPT-1` Stage 5/6:**
  1. Implement `LoopCD-Hidden` as the default (5-line `ggml_sub`/`ggml_scale`/`ggml_add` in FP32 at `core_end - 1`, saving `ref_h` from `ref_pass`, defaulting `ref_pass = T-1` for `Looped-Qwen3.8` per `intake-3123`/`3125` and `ref_pass = 1` configurable for Inkling-2 + extrapolating the Inkling-2 residual bank when present!).
  2. **Prefix-Cache Separation:** Include `loopcd={mode,ref_pass,omega}` in `llama-server`'s slot/prompt-cache key (`common_prompt_checkpoint` / radix hash) so guided vs. unguided sessions never cross-contaminate KV caches.
  3. **Fail-Closed CLI/Config Validation:** Refuse invalid `--loopcd` specs at startup instead of silently falling back to unguided decode.
  4. **Mandatory Speculative-Acceptance Gate (`LOOPED-QWEN38-K0-SMOKE` & Stage 6 `SpecZip+D-PACE DF2`):** PR `#1348`'s `-14%..-34%` drag proves we MUST measure **DFlash2 / MTP acceptance $\tau$ with LoopCD ON vs. OFF** — if LoopCD shifts logits enough to drop `DFlash2` acceptance below `0.55`, recalibrate `DFlash2` on LoopCD-guided target logits (Stage 6) rather than stock logits!

---

## 6. `S2A-05` — `mw00/project-maya/pull/1095` & Upstream `v1.1.72..v1.1.86` Reconciliation vs. `alesha-pro/maya-inkling-mini`

**Primary Source:** `https://github.com/mw00/project-maya/pull/1095` (41 commits by `alesha-pro`, stacked on `#981` `@mrsirg97-rgb` + `#1079` `@OscarSheng` + `@cobra91` Windows/CUDA13/dual-GPU EP; merged locally by `mw00` into `main` on `2026-11-21` as `v1.1.72`; audited `s2a05_pr1095_html.extracted.txt`, `s2a05_pr1095_diff.txt` (`999 KB`, 30 files), plus live upstream `mw00/project-maya` `v1.1.77..v1.1.86` releases, `cmake/hip_backend.cmake`, and `src/ik2/ik2_kernels.cuh`).  
**Cross-References:** `intake-3105` (`alesha-pro/maya-inkling-mini@262540e`), `intake-3104` (`Inkling-2-Mini-GSQ-RCO`), `INF-48` (`rocm-kernel-authoring.md`), `INF-50` (`speculative-decoding.md`).

### 6.1 Exact Lineage & Feature Reconciliation Matrix (Upstream `mw00/project-maya` vs. `alesha-pro/maya-inkling-mini`)

PR `#1095` appears as **"Closed"** on GitHub only because `mw00` merged it locally to preserve authorship (`mw00` comment Nov 21: *"Your commits are in main with your authorship. We merged locally, so GitHub shows this PR as closed rather than merged."*). It launched Inkling-2-Mini in `v1.1.72` -> `v1.1.73`/`v1.1.74` and evolved upstream through `v1.1.84` (Nov 28) and `v1.1.86` (Nov 29). Meanwhile, `alesha-pro/maya-inkling-mini` (`262540e`, `intake-3105`) continued as a downstream experimental fork.

| Capability / Optimization | PR `#1095` (Nov 21, `v1.1.72`) | Upstream `mw00/project-maya` (`v1.1.84`..`v1.1.86`, Nov 28–29) | Fork `alesha-pro/maya-inkling-mini` (`262540e`, `intake-3105`) |
|---|---|---|---|
| **Inkling-2-Mini 48-visit resident VRAM path + CUDA graph (`1,404 -> 757` launches)** | **YES** (`124.8` plain / `150–211` DSpark on RTX 3090 `UD-Q4_K_XL`) | **YES** (adds `--parallel 4` `#1385`, Turing `IK2_FLASH_TURING=1` `#1233`, 3–8 GPU EP, Inkling-2-Small `594B` `129.7 GB` `IQ1_S-mix`) | **YES** (inherited base) |
| **`attn_decode_mma_{f16,fp8}` (`846/776 GB/s`), NVFP4 2-limb FP16 MMA (`745 GB/s`), cuBLAS chunk loop-gates (`2,007 -> 2,479 t/s`)** | **YES** (`0e0a3e5`, `2da54a7`, `ea23f50`) | **YES** | **YES** |
| **`cand_topk` device histogram sampling (`100.3 -> 110.2 t/s`), single-launch `route_token`, `IK2_RG_SLOTS` short-prompt expert groups (`118 -> 56 ms`)** | **YES** (`25625e1`, `09b3b73`, `a3cabad`) | **YES** | **YES** |
| **Per-step acceptance drafting controller vs. static `--drafting auto`** | **YES** (per-step controller: prose stays `126 -> 131`, code/edits `+22%..+53%`) | **REGRESSED in `v1.1.74`:** static `--drafting auto` timed 3 short `128`-tok prompts -> picked `off`, AND `draft_room()` ignored `IK2_DRAFT_CTX` at `262K` (excluding drafter on 24 GB cards!) | **YES** (retains per-step adaptive controller + `IK2_DRAFT_CTX=65536` fit) |
| **GSQ-RCO `IQ1/IQ2/IQ3/IQ4_NL/Q2_0` Tensor-Core experts (`experts_*_iq_mma`) & bit-exact `experts_block_gu_iq`** | **NO** | **NO** (`0` hits in upstream `ik2_kernels.cuh`) | **YES — FORK-EXCLUSIVE** (`125.4–131.2` plain / `183.8–231.3` DSpark) |
| **Load-time dense non-Q8 repack to planar `Q8_0` (`IK2_REPACK_DENSE=1`)** | **NO** (only FP16/Q8 dense in PR `#1095`) | **NO** (`0` hits in upstream) | **YES — FORK-EXCLUSIVE** |
| **Fused runtime refusal ablation (`--ablate`, `ik2_ablate.hpp`, `project_res_k_kernel`)** | **NO** | **NO** (`0` files/hits in upstream `src/ik2/`) | **YES — FORK-EXCLUSIVE** (`~0.4%` plain overhead, `100%` DSpark parity) |
| **Multi-model upstream engine features (`v1.1.84`..`v1.1.86`)** | N/A | **YES — UPSTREAM-EXCLUSIVE:** `Hy4-Flash` `+9%` V100 + `MAYA_HY4_SLOT_KEEP=1` (agent parent/worker slot swap!), `Ling-3.2-air` long-ctx, `GLM-5.3` KV streaming (`#1023`) + fused DSA score/select (`#1231`), `DS4_FLOW_COPY_DMA=1` (`#910`), AMD RDNA `ik2_rdna.inc` (`#1108`/`#1135`) | **NO** |
| **AMD MI210 (`gfx90a`) Support** | **NO** (NVIDIA `sm_80+` only) | **STILL BLOCKED (`FATAL_ERROR`):** `cmake/hip_backend.cmake` lists wave64 `{gfx906, gfx908, gfx942, gfx950}` and **still omits `gfx90a`**! | **BLOCKED** (omits `gfx90a`, AMD IQ MMA disabled) |

### 6.2 Four Newly Extracted Portable Patterns & Dual-Hardware Mapping (`MI210 gfx90a` + `EPYC 9655 E22`)

Beyond the 4 fork-exclusive patterns already captured in `intake-3105` / `X4`, auditing PR `#1095`'s 41 commits surfaces **4 high-value serving patterns** directly applicable to our `llama.cpp` `C25+` stack:

1. **Pattern P1 — Device-Side Histogram Candidate Pre-Filter (`cand_topk`, commit `25625e1`):**
   - *Mechanism:* Copying `200,058` FP32 logits (`800 KB`) over PCIe to host + CPU partial-sort cost `0.8 ms/token` (`110 -> 100 tok/s`). `cand_topk` builds a single-block histogram over the softcapped logit range `[lo, hi]`, finds the threshold bin enclosing the top `1,000` logits, and gathers only `~1,000` `(id, logit)` pairs (`8 KB`, **`100×` smaller D2H transfer!**) for host sampling (`100.3 -> 110.2 tok/s`, bit-identical seeds!).
   - *MI210 (`gfx90a`):* `Qwen3.8-27B` has **`248,320` vocab** (`993 KB` FP32 logits per token, `×8` verify tokens = **`7.95 MB`** D2H per DFlash2 round $\implies$ `~0.32–0.50 ms` PCIe + host sort on every sampled request!). A 1-WG `wave64` LDS histogram (`256` bins = `1 KiB` LDS) gathering top-1024 candidates cuts D2H by `~240×` (`32 KB` vs `7.95 MB`) and directly complements `Q8-SERVED-IDLE-1` step (3) device-side sampling!
   - *EPYC 9655 Zen 5 (`E22`):* Zero PCIe hop, but replacing full `248,320`-element `std::partial_sort` with a 256-bin AVX-512 linear histogram + threshold gather trims single-threaded host sampler latency from `~0.5 ms` to `<0.05 ms`!
2. **Pattern P2 — Single-Launch 1-Thread-Per-Expert Rank-Count Routing (`route_token`, commit `09b3b73`):**
   - *Mechanism:* Replaces `K` serial warp-argmax rounds (`~10 µs`) + separate `route_gather` launch with 1 thread/expert counting higher-scoring peers (`rank`) + writing ascending-ordered picks & gather tables in one bit-exact launch (`101.3 -> 103.8 tok/s`).
   - *MI210 (`gfx90a`):* `Qwen3.6-35B-A3B` (`128` experts) maps 1:1 onto **`2` wave64s** (`128` threads, `512 B` LDS!) — directly composable with `S2A-06`'s fused `router+select+plan` in `C24-A3B-MMID-COMPACT-DESIGN`!
   - *EPYC 9655 Zen 5:* Single-core AVX-512 `vcmpps` + `popcnt` over `128` (`A3B`) or `384` (`DS41`) logits executes in `<0.3 µs` with zero thread barrier.
3. **Pattern P3 — Short-Prompt Expert Grouping (`IK2_RG_SLOTS`, `9..96` Tokens, commit `a3cabad`):**
   - *Mechanism:* Interactive agent turns (tool responses, short follow-ups of `12..71` tokens) fall into the dead zone between `T=1` GEMV and large-batch `GEMM` (`12` tokens took `118 ms` decoding full FP16 experts; grouping up to `8` tokens per active expert cut `12` tokens **`118 -> 56 ms` (`2.11×`)** and `24` tokens **`163 -> 88 ms`**!).
   - *MI210 & Zen 5:* Maps directly to our `C24-A3B-MMID-COMPACT-DESIGN` (`ub=4..16` multi-row `dp4a` MoE on MI210) and `GGML_MMID_SLAB` `MS-10` multi-token verify/short-turn path on Zen 5!
4. **Pattern P4 — Per-Step Acceptance-Adaptive Drafting Controller (`s2a05_pr1095_html`, Nov 22 comment):**
   - *Lesson for `INF-50` (`DFlash2` / `MTP` serving):* Static startup auto-tuning (`--drafting auto` over 3 short `128`-token probes) falsely disabled drafting on code (`+22%`) and edits (`+53%`), while always-on drafting lost `-11%` on creative prose (`123.5 -> 109.7 tok/s`). A lightweight **per-request / per-step EWMA acceptance controller** (enabling verify windows iff $\mathbb{E}[\tau_{\text{win}}] / t_{\text{win}} > 1 / t_{\text{plain}}$) captures `+22%..+53%` on code/tool-calls with zero prose regression — directly transferable to `llama-server` DFlash2/MTP on both MI210 and Zen 5! (Also note `v1.1.84`'s `MAYA_HY4_SLOT_KEEP=1` — persisting swapped agent parent/worker KV conversations without re-prefill — validating our orchestrator slot-affinity roadmap.)

---

## 7. `S2A-06` — `ashhart/TensorFold/pull/5684`: Bit-Exact Last-Block Split-K Reduce & Single-Launch Fused `router+select+plan`

**Primary Source:** `https://github.com/ashhart/TensorFold/pull/5684` (open PR by `ashhart`, head `c73a380`, 6 commits, `2026-11-29`..`2026-11-30`; audited `s2a06_pr5684_html.extracted.txt` + full `62.6 KB` diff `s2a06_pr5684_diff.txt`).  
**Cross-References:** `X4-01`, `intake-1924`, `intake-3089` (`llama.cpp#30190`), `INF-48` (`rocm-kernel-authoring.md`: `C24-A3B-MMID-COMPACT-DESIGN`, `C26-GDN-SUBLAYER-AND-MFMA-SMOKE`, `INF48-LIVE-1`), `INF-50` (`SPEC-ID-NOISE-2`).

### 7.1 Exact Synchronization, Determinism & Verification Mechanics (Code-Verified)

PR `#5684` delivers two independent, switch-gated (`TF_GLM_SPLITK_LAST=1`, `TF_GLM_ROUTER_FUSED=1`, default ON; `=0` restores exact separate launches) CUDA launch cuts for GLM-5.3 TP2 decode (`rows < 128`), achieving **byte-for-byte identity** against the separate-launch baseline:

1. **Bit-Exact Last-Block Split-K Reduce (`zig/kernels/cuda/glm_glue_bmm.cuh:73-96`):**
   - Each K-slice CTA (`grid.z = sk`, chosen **by shape `(n, k)` alone — batch-invariant!** `cuda_b16.zig:275`) computes its FP32 partial into `part[z * m * n + ...]`, then executes:
     ```cuda
     __threadfence();
     __syncthreads();
     if (tid == 0) ticket = atomicAdd(tickets + tile, 1u);
     __syncthreads();
     if (ticket != static_cast<unsigned>(sk - 1)) return;
     __threadfence();
     // Deterministic ascending slice sum (bypassing L1 via __ldcg!)
     for (int i = tid; i < 16 * BN; i += 128) {
         float a = __ldcg(part + at);
         for (int s = 1; s < sk; ++s) a = a + __ldcg(part + s * m * n + at);
         out[at] = f32 ? a : __float2bfloat16_rn(a);
     }
     __syncthreads();
     if (tid == 0) tickets[tile] = 0; // self-reset: 0 cuMemsetD32Async launches!
     ```
   - **Self-resetting ticket prefix (`cuda_b16.zig:272,286`):** Reserves a stable zeroed `ticket_bytes = 8 * 384 * 4 = 12,288 B` prefix ahead of `part` so repeated launches incur **zero `memset` overhead**.
   - **Benchmark poison discipline (`glm_mm_bench.zig:1236-1238`):** Explicitly fills scratch with `0xa5` before zeroing once per timing group (`// Poison first: removing the zeroing below makes split-K reduce too early`) to verify stale scratch never triggers premature reduction.
2. **Single-Launch Fused `router + slice_sum + topk + grouped_plan` (`glm_glue_bmm.cuh:117-146`, `glm_glue_moe.cuh:195-254`):**
   - Collapses **4 launches** (`tf_glm_router_tile` + `tf_glm_slice_sum` + `tf_glm_topk` + `plan_small`) into **1 launch** (`tf_glm_router_select_plan`) for classic small decode (`rows * (top_k + 1) <= 1024`):
     1. Grid `(ceil(rows/64), ceil(ne/32), ks)` computes split-K router logits into `part`.
     2. Single global ticket (`atomicAdd(ticket, 1u) == gridDim.x * gridDim.y * gridDim.z - 1`) elects the **one last CTA across the entire router grid**.
     3. Last CTA deterministically sums `s = 0..ks-1` via `__ldcg` into `mlog`, runs `glm_moe::select_row` across 4 warps (lower-ID tie-break + shared expert slot), then runs **`glm_moe::small_plan`** in `12 KiB` SMEM (`pk[1024], cnt[1024], off[1024]`):
        - Thread `0` scans `e = 0..experts-1` emitting `items[3*item] = {e, first + tile*j, min(tile, c - tile*j)}` and `counts[0..1]`.
        - **ATOMIC-FREE DETERMINISTIC MEMBER ORDERING (`glm_glue_moe.cuh:247-253`):** Instead of racing `atomicAdd(&off[e], 1)` across threads (which scrambles per-expert token order and breaks bit-exact FP32 reduction!), each thread computes:
          ```cuda
          int rank = 0;
          for (int q = 0; q < p; ++q) rank += (pk[q] == e);
          members[off[e] + rank] = p;
          ```
          guaranteeing **strict row-major member ordering** bit-for-bit identical to serial planning!
     4. Self-resets `*ticket = 0`.
3. **Planted-Control Byte Oracle & Static-Review Bug Catch (`contract_ctl_router.cuh:59-61`, `contract_glm_launch_cuts.zig`):**
   - Injects a planted tamper kernel `tf_ctl_glm_launch_cut_word` (`out[0] ^= 1u`) after the real fused launch to prove the contract harness genuinely rejects 1-bit mismatches!
   - **Real fallback bug caught & fixed (`a59105c`):** Early revision passed `flat_picks = null` on fallback, breaking `TF_GLM_MOE_DIRECT=1` EXL3 decode (silently routing expert `0` or stale scratch!) — fixed with host argument assertions + non-zero-expert byte checks.
   - **Caveat:** PR `#5684` is still **OPEN** (as of `2026-11-30T05:59Z`) with host tests + CUDA contract compilation passing, but **live 2-Spark (`TP=2`) A/B throughput has NOT been run yet** (`"Still to run: the 2-Spark A/B"`).

### 7.2 Critical MI210 (`gfx90a`, CDNA2, ROCm 6.2) Coherency Porting Guide & Handoff Mapping

> **CRITICAL CDNA2 (`gfx90a`) PORTING HAZARD — DO NOT TRANSLATE `__threadfence()` + `__ldcg` NAIVELY!**
> On NVIDIA CUDA, `__ldcg` (`ld.global.cg`) bypasses L1 to read coherent L2. On AMD CDNA2 (`gfx90a`, ROCm 6.2), **`__ldcg` does not exist**, and each CU's `16 KiB` vector L1 data cache (`vL1d`) is **NOT hardware-coherent across CUs**! If the last-arriving workgroup previously touched the same `part` scratch address in an earlier layer, a normal global load reads stale `vL1d` lines even after `__threadfence()`!
>
> **Exact ROCm 6.2 `gfx90a` Replacement (Verified CDNA2 Memory Model):**
> 1. **Producer WGs (before releasing ticket):** `__syncthreads();` followed by `if (tid == 0) ticket = __hip_atomic_fetch_add(&tickets[tile], 1u, __ATOMIC_RELEASE, __HIP_MEMORY_SCOPE_AGENT);` (`__ATOMIC_RELEASE` at agent scope flushes all prior `part` stores out of vL1d to L2 before the L2 atomic increments!).
> 2. **Last-Arriving WG (`ticket == sk - 1`):** Execute **`__hip_atomic_thread_fence(__ATOMIC_ACQUIRE, __HIP_MEMORY_SCOPE_AGENT);`** (emits `buffer_inv` / invalidates vL1d!) — or read `part` with explicit `glc` / `__hip_atomic_load(&part[...], __ATOMIC_RELAXED, __HIP_MEMORY_SCOPE_AGENT)` — then accumulate `for (int s = 1; s < sk; ++s) a += part[s * m * n + at]` in **strict ascending `s` order**!
> 3. **Self-Reset:** `__syncthreads(); if (tid == 0) __hip_atomic_store(&tickets[tile], 0u, __ATOMIC_RELEASE, __HIP_MEMORY_SCOPE_AGENT);`.
> 4. **Occupancy / Deadlock Safety:** Because `reduce_last` uses a **non-blocking arrival counter** (`if (ticket != sk-1) return;`, ZERO spin-wait!), it is **100% immune to cooperative-launch / occupancy deadlock** on `gfx90a` even when `grid > active WGs`!

#### Direct Mapping to Our Active MI210 (`INF-48`, `INF-50`) & EPYC 9655 (`E22`) Programs

- **MI210 `C26-GDN-SUBLAYER-AND-MFMA-SMOKE` (`rocm-kernel-authoring.md:129`) & `SPEC-ID-NOISE-2`:**
  - Directly implements the queued *"last-WG fixed-order split-K for `GGML_HIP_Q8_SKINNY` determinism (`0/64` skinny divergence)"* AND eliminates `AK-MMID-SPLIT16`'s second reduction launch (`C24-A3B-MMID-COMPACT-DESIGN`) with **zero `hipMemsetAsync`**!
  - Enforces **`intake-3089` (`PR #30190`) + `#5684` batch-invariant split-K discipline**: pick `sk` solely from `(N, K)` (never `M`) across verify widths `T=1..8` so `T=1` decode and `T=8` DFlash2 verify sum identical FP32 slice partials in identical order (`0` verify-vs-decode drift, `KLD = 0.000000`)!
- **MI210 `C24-A3B-MMID-COMPACT-DESIGN` (`rocm-kernel-authoring.md:169`):**
  - Combine `#32065`'s `2,052 B` LDS bitmask active-expert compaction with `#5684`'s single-launch `tf_glm_router_select_plan` (`12 KiB` LDS easily fits `64 KiB` MI210 LDS; for `A3B` `128` experts & `n_tokens <= 32`, `pairs <= 256` takes only `~3 KiB` LDS!) to collapse **`router_gemv + topk + softmax/sigmoid + compact_plan` from 4 launches to 1 launch** (**120 launches/step saved** across 40 MoE layers on `A3B`, plus **atomic-free deterministic `rank` member ordering** guaranteeing bit-exact grouped `dp4a` MoE verify!).
  - Adopt `#5684`'s **planted-control byte oracle** (`out[0] ^= 1u`) + **`0xa5` scratch poison test** inside our `test-backend-ops` / `C6` contract harness (`INF48-LIVE-1`)!
- **EPYC 9655 Zen 5 (`E22` 96C/192T):**
  - On CPU, OpenMP barriers (`~2–4 µs`) are the exact analogue of GPU kernel launches: fusing `router_gemv + topk_select + GGML_MMID_SLAB` worklist build into a single `#pragma omp parallel` region removes `2` barriers/layer (`80–96` barriers/token on `A3B`/`DS41` $\approx$ `0.2–0.4 ms/tok`), while partitioning `K` by fixed shape-only slabs preserves `T=1` == `T=2..8` CPU verify bit-exactness with zero atomic races.

---

## 8. Actionable Handoff Routing & Dedup-Verified Sweep-3 Candidates

### 8.1 Crisp Handoff-Ready Actions (Mapped to Existing Active Rows)

| Action ID | Target Handoff & Existing Box | Hardware | Concrete Smoke-Testable Spec |
|---|---|---|---|
| **S2A-ACT-1** | `handoffs/active/rocm-kernel-authoring.md` (`C26-GDN-SUBLAYER-AND-MFMA-SMOKE`, `INF-48`) | MI210 `gfx90a` | Implement `S2A-06` non-blocking last-WG ordered split-K (`__ATOMIC_RELEASE` fetch_add + `__ATOMIC_ACQUIRE` fence + ascending `s=0..sk-1` + self-reset + `0xa5` poison test + `out[0]^=1` control) in `GGML_HIP_Q8_SKINNY` and `AK-MMID-SPLIT16` to hit `0/64` `SPEC-ID-NOISE-2` divergence and drop 1 launch/call. |
| **S2A-ACT-2** | `handoffs/active/rocm-kernel-authoring.md` (`C24-A3B-MMID-COMPACT-DESIGN`, `INF-48`) | MI210 `gfx90a` + Zen 5 `E22` | Extend `#32065` `2,052 B` LDS compaction with `S2A-06` `router+select+plan` single-launch fusion + atomic-free deterministic `rank` member ordering (`~3 KiB` LDS for `A3B` `128E`, saving `120` launches/step) and `S2A-05` `IK2_RG_SLOTS` short-prompt grouping (`9..96` tokens); mirror single-OMP-region fusion on Zen 5 `GGML_MMID_SLAB`. |
| **S2A-ACT-3** | `handoffs/active/speculative-decoding.md` (`LOOPED-QWEN38-K0-SMOKE`, `INF-50`) & `model-evaluation-queue.md` (`UNIFIED-QWEN-TUNE-SCRIPT-1` Stages 5–6) | MI210 `gfx90a` + Zen 5 `E22` | Lock Stage 5 / `llama.cpp` LoopCD to **`LoopCD-Hidden`** (`0` extra coda KV slots, `<0.01%` tax; extrapolate residual bank on Inkling-2), enforce `loopcd={mode,ref,w}` prefix-cache namespacing + fail-closed CLI parse, add `T=2+CD` arm to `K0` (fastest wall-clock on 8-bit `-47%`), and gate Stage 6 `DFlash2` on measured LoopCD-ON acceptance ($\ge 0.55$) + **Hadamard-boundary inverse check (`S2A-01`)** whenever `QUANT-ROT-1` is enabled. |
| **S2A-ACT-4** | `handoffs/active/deepseek-v41-flash-evaluation.md` (`DS41-W-12`, `C24-MOE-CACHE-CPUSHARE-SMOKE`, `INF-77`) | EPYC 9655 `E22` + MI210 `gfx90a` | Adopt `S2A-03` `int32[512]` + 1-bit candidate-block packing (`2 GiB`-capped chunked indexer) and `munmap` of large prefill transients on `1.13 TB` EPYC; keep decode misses on 96T CPU (`~20×` faster than PCIe), reserving zero-training pre-attention router lookahead strictly for batched MI210 prefill. |
| **S2A-ACT-5** | `handoffs/active/rocm-kernel-authoring.md` (`Q8-SERVED-IDLE-1` step 3) & `speculative-decoding.md` (`INF-50`) | MI210 `gfx90a` + Zen 5 `E22` | Port `S2A-05` `cand_topk` 256-bin LDS histogram top-1024 gather (`248k` vocab D2H `7.95 MB -> 32 KB`) + per-step EWMA acceptance drafting controller (avoiding static `--drafting auto` failures and prose slowdowns). |
| **S2A-ACT-6** | `handoffs/active/quantization-and-low-bit.md` (`EXL3-LB1b-C23`, `EXL3-3`, `INF-80`) | MI210 `gfx90a` (monitor Zen 5) | Track `S2A-02` `TFQ5` (`FLAG_PER_ROWBLK_RATE` `2.5–3.5 bpw`) as a post-`EXL3-LB1b-C23` MI210 candidate (requiring `v_mul_u32_u24` split + LDS bank mitigation + `QUANT-LOOPCHK-AND-GATE-1` `</think>` gate); reject TFQ5 on Zen 5 `E22` CPU due to `1.8–2.4×` `vpgatherdd` bottleneck vs. `GGML_IQK=1` `vpermi2b`/`vpdpwssd`. |

### 8.2 Dedup-Verified Sweep-3 Candidates (All Confirmed `0` Hits in `/workspace/research/intake_index.yaml`)

1. **`https://github.com/mw00/project-maya/pull/1108`** (`P1`, *maya-ik2 on AMD: Inkling 2 Small*) — Inspect `ik2_rdna.inc` and upstream AMD HIP compatibility decisions to see why `gfx90a` remained excluded despite `gfx906`/`gfx908`/`gfx942`/`gfx950` wave64 support.
2. **`https://github.com/ddalcu/sushi`** (`P1`, *`sushi_exl3` multi-rate `K=2..4` `mul1`/`mcg` EXL3 runtime*) — Independent Zig/Metal EXL3 implementation cross-verified bit-for-bit against `mlx-stream` (`exl3_sushi_parity.zig`); high relevance for `INF-80` `EXL3-3`/`EXL3-MFMA-FP16-ENV-1` parity fixtures.
3. **`https://github.com/ggml-org/llama.cpp/pull/32187`** (`P1`, *upstream `llama.cpp` Inkling-2 GGUF & model port*) — Canonical upstream `inkling2` GGUF tensor layout (`1,260` tensors, folded short-convs, `.scale` semantics) directly gating our local `INK2-PORT-1` port on `C25+`.
4. **`https://arxiv.org/abs/2312.17238`** (`P2`, *Eliseev & Mazur — Fast Inference of Mixture-of-Experts Language Models with Offloading*) — Foundational zero-training speculative expert prefetch paper cited by `mlx-stream` (note `arXiv:2410.22134` ProMoE = `intake-1193` and `arXiv:2411.01433` HOBBIT = `intake-1200` are already ingested; `2312.17238` is not!).
