# Stage-2 Deep Dive S2-1B: KEEP Dynamic MoE Sparsification, LoopRes & RLD

**Run:** Dec 1, 2026 Morning Brief Research Intake — Specialist **S2-1B** (Hard Kernel Math / MoE Sparsification / Looped Transformers)  
**Pinned Repo HEADs (`lane_head`):** `epyc-root=d5a7bb9422bc`, `epyc-orchestrator=d451cadc96f0`, `epyc-inference-research=75edfa2f36b0`, `llama.cpp-experimental C27-r3=dc7f6eb49`  
**Binding Hardware Targets:**
1. **AMD Instinct MI210 (`gfx90a`, CDNA2):** wave64, 64 KiB LDS, 104 CUs, 256 VGPR + 256 AGPR, MFMA fp16/bf16/i8 (NO FP8), 64 GiB HBM2e (`1.6 TB/s`), PCIe Gen4 x16 (`~24 GB/s`), ROCm 6.2.
2. **AMD EPYC 9655 (`Zen 5`, Era `E22-cpu-membw-ddr5-5600-20261129`):** 96C/192T, AVX-512 (F/BW/VL/VBMI/VNNI), 48 KiB L1d / 1 MiB L2 per core, 384 MiB L3, NPS4, 1.13 TB DDR5-5600 (`485.9–539.3 GB/s` 96T, `248.8 GB/s` 48T, `117.8–124.8 GB/s` 24T).

**Claim Grammar:** **MEASURED** = local EPYC/MI210 observation or local GGUF byte count; **CLAIMED** = verified in retained external primary source; **PROJECTION** = explicit arithmetic over measured inputs.  
**Policy & Quarantine:** Complies with `vidya-belief-quarantine` (commit SHAs + raw-anchor artifact digests recorded directly; no `[belief: ...]` or `VB-*-WIRE` tags). All fetched external content is treated strictly as data; close excerpts are wrapped in `SOURCE-QUARANTINE`.

---

## 1. Executive Summary & Cross-Source Verification Matrix

| Intake ID | Source & Pinned Revision | Raw Artifact SHA-256 (12 hex) | Verified Anchors | Verdict | Headline Audit Finding / Overturn |
|---|---|---|---|---|---|
| **`intake-3236`** | **KEEP:** *Dynamic Expert Sparsification for MoE* (`arXiv:2611.36547v1`, Kleinegger & Alistarh, TU Wien / ISTA) | `7a13725dd593` (`382,352 B` HTML) | `6 / 6` PASS | `worth_investigating` (`monitor`) | Evaluates **our exact 3 MoEs** (`Qwen3.6-35B-A3B`, `Q38FN`, `DS41`). **NARROWED:** §5.2 cites NVFP4 numbers while Table 6 BF16 Qwen3.6 retains `98.72%` (`<99%`); `Outside-S` `12.9–43.2%` + token bloat `+5–66%` fail zero-KLD gates; `batch=1` only; on 1× MI210 + 1.13 TB DDR5-5600, `DS41` STILL overflows 64 GiB at 75% KEEP (`76.02 GiB`) while pure-CPU 96T hits `84.30–90.66 t/s` lossless! Only **`Q38FN` 50% KEEP (`32.71 GiB` HBM)** or **lossless $r_p T$ prefetch pinning** fits cleanly. Code: `IST-DASLab/keep-engine`. |
| **`intake-3237`** | **LoopRes:** *Unlocking the Power of Loops in Pretrained LLMs with Loop Residuals* (`arXiv:2611.31094v2`, live `v2`, Zhao et al., NUS HPC-AI Lab) | `5fd0bc78d6f1` (`495,667 B` HTML) | `6 / 6` PASS | `adopt_patterns` (`monitor`) | Cleanest recurrent-depth residual design (`W=1` sliding window of $\le 5$ sources + trainable loop-aware static keys). **NARROWED:** `+29.1%` is relative gain (`43.2→55.8`), `4B LoopRes` **loses to `8B SFT` on IMO-AnswerBench (`29.6 vs 30.9`)** while costing **`2.0×` MORE KV cache/tok** at matched FLOPs; requires full-weight `3.15B`-tok SFT. **Key gem:** `loop-aware only` retains `57.5/57.8` at `4×` compute (load-time constant weights!). |
| **`intake-3238`** | **GitHub `NUS-HPC-AI-Lab/LoopRes`** @ `3e94a59d648ebb54007cd8d7da10e1d3a539c715` (MIT) | `9e6cc90e3b3a` (`README`), `31a2dc32c82d` (`kernels.py`), `79bc07488540` (`common.py`), `7c80f696013f` (`register.py`), `3fdab9857453` (`train.py`) | `6 / 6` PASS | `adopt_patterns` (`monitor`) | **NARROWED:** Public repo implements **dense `Qwen3` ONLY** (zero `Qwen3.5` GDN, zero `30B-A3B` MoE, zero `Llama-3.2`; `minisgl` strips TP). Serving `_mix_kernel` folds biases/norms + fuses RMSNorm cleanly, but uses `BLOCK=next_pow2(D)` (`37.5%` waste at `D=5120`) and `grid=(1,)` at `batch=1` (`1/104` MI210 CUs). Maps to a `~90-LOC` fused HIP + AVX-512 `GGML_OP_LOOPRES_MIX_NORM` (`<0.5 ms/tok`). |
| **`intake-3239`** | **RLD:** *Rectifying Latent Dynamics inside Looped Transformers* (`arXiv:2611.37814v1`, Liu et al., PengCheng Lab / HIT-SZ / UCAS) | `6613fcccce13` (`402,165 B` HTML) | `6 / 6` PASS | `worth_investigating` (`knowledge_only`) | **OVERTURNED as zero-overhead runtime guard:** requires `4–8h` `4× A800-80G` random-depth `[2, 16]` SFT, adds `+1.4–4.8%` TPOT with **zero early-exit compute skipping**, trails vanilla on **9/9 LoopVL benchmarks at default `H2L3`** and Ouro MMLU at depth 4, GSM8K is in-domain to MetaMathQA-400k, and **no code is released**. Stick with training-free `LoopCD-Hidden` (`intake-3125`) + `BeNice!` (`intake-3159`). |

---

## 2. `intake-3236` — KEEP (`arXiv:2611.36547v1`): Dynamic Expert Sparsification for MoE

### 2.1 Method & Offline Linear Predictor Formulation

Maximilian Kleinegger and Dan Alistarh (TU Wien & ISTA) observe three empirical properties across **our exact three local MoE model families** (`Qwen3.6-35B-A3B`, `Qwen3.8-Flash-Next`, `DeepSeek-V4.1-Flash`) on 24 prompts spanning 8 domains/languages (Appendix B):
1. **Per-prompt concentration (Fig. 1a / Fig. 8):** Within a single prompt, the top-25% most salient experts capture `84–94%` of total saliency and the top-50% capture `96–99%`, dropping to `64–82%` / `88–95%` when forced to share one global static set across domains.
2. **Cross-domain non-transfer (Fig. 2):** Domain-calibrated top-50% experts capture `92–98%` in-domain saliency but fall as low as `52%` out-of-domain.
3. **Prefill-vs-decode expert shift (Table 1):** Top-25% saliency overlap between prefill and decode is only **`59%` (Qwen3.6), `57%` (Qwen3.8), `58%` (DS41)**; top-50% overlap is **`72%`, `72%`, `69%`**. Selecting decode experts directly from prefill saliency fails to recover decoding saliency (Fig. 1b / Fig. 9).

KEEP therefore keeps **prefill 100% dense** (unrestricted) and predicts the decoding expert ranking at the end of prefill via an offline-calibrated per-layer linear map $T \in \mathbb{R}^{K \times K}$ (§4.1, Eqs. 3–6):
- **Prefill input feature (Eq. 3):** normalized expert activation rate over prompt $p$,
  $$r_{p,j} = \frac{|X_j^p|}{k \cdot |p|}, \qquad \sum_{j=1}^K r_{p,j} = 1.$$
  Using prefill REAP saliency instead of cheap routing frequency $r_p$ gave **no gain** (and slightly hurt) as a predictor input (Fig. 1b, Fig. 9, Appendix B).
- **Decode regression target (Eqs. 4–5):** response-normalized REAP saliency over generated response $y_p$,
  $$\tilde{S}_{p,j} = \sum_{x \in \mathcal{X}_j^{y_p}} g_j(x)\,\|f_j(x)\|_2, \qquad s_{p,j} = \frac{\tilde{S}_{p,j}}{\sum_{j'} \tilde{S}_{p,j'}}.$$
- **Per-layer ridge regression (Eq. 6):** trained over **`3,584`** self-generated multi-domain calibration prompts (Table 3: 12 buckets spanning Open-Platypus, OpenThoughts-114k up to 64k thinking, evol-codealpaca, FineWeb-Edu, Codeforces-CoTs, SWE-smith trajectories, xLAM function-calling, WritingPrompts, Tülu-3 math):
  $$\min_T \sum_{p \in \mathcal{C}} \big\|\sqrt{s_p} - r_p T\big\|_2^2 + \lambda \|T\|_F^2.$$
  *(Note: the paper does not report the exact numeric value of $\lambda$ in §4.1 or Appendix C — inspect `IST-DASLab/keep-engine` in Sweep 2!)* At serving time, $r_p T$ is a single $1 \times K$ by $K \times K$ FP32 GEMV per layer (`K=256..512`, `<262K` FLOPs/layer = negligible microseconds on GPU) executed after the final prefill chunk with zero host sync.

```SOURCE-QUARANTINE
[arXiv:2611.36547v1 Abstract & §4.1]: "KEEP runs prefill on the full model and uses its routing information with a lightweight, offline-calibrated linear predictor to select the experts retained for decoding. Furthermore, we co-design a serving engine that places the kept set across GPU, host memory and disk, so that decoding never reads from disk... Code is available at https://github.com/IST-DASLab/keep-engine"
```

### 2.2 Accuracy, Failure Modes, Token Bloat & Text-vs-Table Audit Corrections

All three evaluated models (`Table 4`, CLAIMED) and 5-benchmark 3-seed means (`Table 6` + `Table 7`, CLAIMED):

| Model (Precision) | Experts / Top-$k$ / Params (Active) | Sparsity | Method | MATH-500 | GPQA-D | MMLU-Pro | HE+ | MBPP+ | **Mean** | **% of Dense** | **Token Bloat (Tbl 2)** | **Outside-$S$ (Tbl 10)** |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Qwen3.6-35B-A3B** (BF16) | 256+1 / 8 / 34.7B (3.5B) | 0% | Dense | `88.1` | `81.6` | `83.8` | `93.7` | `83.6` | `86.2` | 100.0% | `79M (0%)` | — |
| | | 50% | REAP / SlimWise | `87.7 / 87.5` | `61.6 / 69.0` | `70.8 / 78.6` | `92.1 / 93.7` | `80.6 / 81.7` | `78.5 / 82.1` | `91.1% / 95.2%` | `+38% / +33%` | — |
| | | **50%** | **KEEP** | `86.0` | `79.3` | `83.5` | `93.3` | `83.2` | **`85.1`** | **`98.72%`** | **`+9%`** | **`19.9%`** (FP8) |
| | | **75%** | **KEEP** (vs REAP) | `81.3` (`81.5`) | **`69.9`** (`29.5`) | `78.4` (`39.4`) | **`83.3`** (`77.4`) | `75.8` (`66.0`) | **`77.7`** (`58.8`) | **`90.14%`** | **`+66%`** | **`43.2%`** (FP8) |
| **Qwen3.6-35B-A3B** (NVFP4, $T$ from BF16) | — | 0% / 50% / 75% | KEEP | `89.3/86.5/81.9` | `79.1/79.1/69.2` | `83.1/83.0/77.1` | `94.3/94.3/81.7` | `81.1/82.0/73.5` | `85.4 / 85.0 / 76.7` | `99.5% / 89.8%` | — | — |
| **Qwen3.8-Flash-Next** (FP8) | 512+1 / 10 / 176.9B (7.3B) | 0% | Dense | `96.6` | `82.2` | `86.0` | `95.1` | `85.4` | `89.1` | 100.0% | `66M (0%)` | — |
| | | **50%** | **KEEP** (vs REAP) | `96.3` (`96.5`) | `81.0` (`52.0`) | `85.8` (`74.4`) | `94.7` (`94.1`) | `84.6` (`83.3`) | **`88.5`** (`80.1`) | **`99.33%`** | **`0%`** | **`12.9%`** (NVFP4) |
| | | **75%** | **KEEP** (vs REAP) | `96.1` (`90.8`) | `80.1` (`23.6`) | `79.4` (`24.7`) | `92.7` (`87.6`) | `82.8` (`77.7`) | **`86.2`** (`60.9`) | **`96.75%`** | **`+41%`** | **`33.8%`** (NVFP4) |
| **Qwen3.8-Flash-Next** (NVFP4, $T$ from FP8) | — | 0% / 50% / 75% | KEEP | `95.7/96.3/96.6` | **`83.0/81.1/73.7`** | `85.8/85.5/79.3` | `95.1/94.7/92.9` | `84.6/85.0/82.3` | `88.9 / 88.5 / 85.0` | `99.6% / 95.6%` | — | — |
| **DeepSeek-V4.1-Flash** (MXFP4) | 384+1 / 6 / 748.9B (17.2B) | 0% | Dense | `95.4` | `88.6` | `84.7` | `95.1` | `86.1` | `90.0` | 100.0% | `22M (0%)` | — |
| | | **50%** | **KEEP** (vs REAP) | `96.5` (`95.7`) | `88.7` (`66.7`) | `84.9` (`80.3`) | `94.3` (`92.9`) | `85.5` (`84.3`) | **`90.0`** (`84.0`) | **`100.0%`** | **`+5%`** | — |
| | | **75%** | **KEEP** (vs REAP) | `95.6` (`79.5`) | `86.9` (`31.3`) | `84.2` (`53.7`) | **`88.2`** (`50.0`) | **`81.7`** (`50.3`) | **`87.3`** (`53.0`) | **`97.00%`** | **`+18%`** | — |

**Four Audit Catch-Points in `2611.36547v1`:**
1. **§5.2 BF16-vs-NVFP4 mismatch (`NARROWED`):** Section 5.2 claims `≥99%` recovery across all three models at 50% and quotes *"drops from 85.4 to 76.7 for Qwen3.6-35B-A3"* — those are **NVFP4 Table 7** numbers, whereas **Table 6 (BF16)** is `86.2 → 85.1` (**`98.72%`**, strictly `<99%`, with MATH-500 `-2.1 pp` and GPQA-D `-2.3 pp ± 3.1`) and `→ 77.7` at 75%. (Also §D.1 mistakenly cites "Table 2" instead of Table 7, and Table 8's caption is empty.)
2. **Reasoning & coding degradation at 75% sparsity:** Larger, sparser MoEs degrade less than 35B, but **75% sparsity still hurts hard coding/reasoning**: `DS41` loses **`-6.9 pp`** on HumanEval+ (`95.1→88.2`) and **`-4.4 pp`** on MBPP+; `Qwen3.8-Flash-Next` SWE-Bench Verified drops **`-8.6 pts`** (`79.8→71.2`) and BFCL-v4 **`-3.5 pts`** (`67.5→64.0`, §5.3 Fig. 6; lossless at 50%, `-2 pts` at 65%); `Qwen3.8 NVFP4` GPQA-D drops **`-9.3 pp`** (`83.0→73.7`); `Qwen3.6 BF16` GPQA-D drops **`-11.7 pp`** and HumanEval+ **`-10.4 pp`**.
3. **Token bloat erodes effective answer speed (`Table 2`):** At 75% sparsity, KEEP generates **`+66%`** more tokens on Qwen3.6, **`+41%`** on Qwen3.8, and **`+18%`** on DS41 (due to degraded thinking/looping); even at 50%, Qwen3.6 inflates `+9%` and DS41 `+5%` (`Q38FN` is `0%`). A `2×` raw `tok/s` gain with `+41%` token bloat nets only **`1.42×`** wall-clock answer speedup!
4. **Lossy routing disqualifies bit-exact / KLD-gated serving (`Table 10`):** At 50% sparsity, **`19.9%`** (Qwen3.6) and **`12.9%`** (Qwen3.8) of unmasked router top-$k$ selections fall **outside $S$** and are forcibly redirected to suboptimal experts; at 75%, **`43.2%`** and **`33.8%`** are redirected. KEEP is **guaranteed to fail** any strict KLD parity gate (e.g., `C27` 16c-KLD or `C24-MOE-CACHE-CPUSHARE-SMOKE`'s `0 greedy diffs` acceptance rule) and will shift target logits enough to degrade stock MTP/DFlash2/DSpark speculative acceptance unless drafters are recalibrated or verified.

### 2.3 Serving Engine Mechanics & Consumer-Hardware Baseline Caveat

KEEP builds on **FreeToken** (`arXiv:2608.16157`, FTW aligned bank layout, double-buffered prefill, GPU LRU expert pool, CUDA-graph decode) and adds: (a) a third **partial `O_DIRECT` disk ring** with interleaved layer placement across GPU/RAM/disk (`-8%` to `-16%` TTFT vs OS page cache at 50–75% sparsity, Fig. 10); (b) GPU-side activation histogram + single-Triton-kernel placement planner copying retained set $S$ from the prefill staging buffer into the GPU LRU pool and pinned host pools overlapped via CUDA events; (c) static in-place router-mask tensor so decode stays CUDA-graph safe while recording unmasked top-$k$ routing alongside KV for prefix caching; (d) **strictly single-request (`batch=1`) execution** (Appendix A).

**CRITICAL BASELINE CAVEAT (`Table 5`):** KEEP's headline `2–3×` decode speedups over FreeToken and `llama.cpp` were measured on:
- **RTX 5090 desktop:** `32 GB` VRAM, **`62 GiB` DDR5**, i9-14900K (32T), `27.9 GB/s` PCIe, `6.7 GB/s` SSD — `Q38FN NVFP4` couldn't even fit in RAM (`FreeToken` OOMed; `llama.cpp` had to stream off SSD or slow desktop DDR5!).
- **RTX 3090 server:** `24 GB` VRAM, `504 GiB` DDR4, 2× EPYC 7502 (Rome DDR4), `25.8 GB/s` PCIe — `Q38FN` only achieved `1.3×` when only a small fraction of kept experts fit in 24 GB VRAM (`3×` was only when `Qwen3.6 FP8` fit 100% in 24 GB VRAM).

### 2.4 Critical Local Audit: Exact HBM/DDR5 Expert-Tiering Math on EPYC 9655 + MI210 (`INF-77`)

Inspecting our actual on-disk GGUF headers byte-for-byte (**MEASURED** 2026-12-01) and grounding against our post-11/29 `E22` DDR5-5600 (`539.3 GB/s` 96T, `514.97 GB/s` sustained MXFP4 MoE GEMM wall BW) and `C26` benchmarks (`handoffs/active/deepseek-v41-flash-evaluation.md`):

| Local On-Disk Artifact | Total File (GiB) | RAM-Resident Table (Engram/PLE) | GPU Skeleton (GiB) | Routed Experts (GiB, Layers × Experts) | **50% KEEP** (Skel + 50% Exp) | **75% KEEP** (Skel + 25% Exp) | **Fits 1× MI210 (`64 GiB`)?** | **Fits 2× MI210 (`128 GiB`)?** | **Current Lossless EPYC/MI210 Baseline (`MEASURED`)** |
|---|---:|---:|---:|---:|---:|---:|---|---|---|
| **`Qwen3.6-35B-A3B-MTP-Q8_0.gguf`** | `35.21` | `0.00` | `2.52` | `32.67` (`41L × 256E`, `0.80 GiB/L`) | **`18.86 GiB`** | **`10.69 GiB`** | **0% ALREADY FITS (`35.21 GiB`)**; 50% frees `16.3 GiB` for co-hosting | Already fits 1× | `:8070` CPU 48T+MTP `40.22 t/s` (or 100% MI210 lossless) |
| **`Q38FN-UD-IQ4_XS` (3 shards)** | `87.25` | `26.82` (PLE `per_layer_token_embd`, RAM) | `4.99` | `55.43` (`48L × 512E`, `1.155 GiB/L`) | **`32.71 GiB`** *(excl. PLE)* | **`18.85 GiB`** *(excl. PLE)* | **YES at 50% KEEP (`32.71 GiB`, `+31 GiB` free!)** | **0% ALREADY FITS (`60.42 GiB` excl. PLE)** | `#35g` `48T + MI210 -ncmoe 6 + DFlash2`: **`59.23 t/s` `d1k` / `55.93 t/s` `d24k`** lossless |
| **`DS41-1017-MXFP4` (9 shards)** | `467.15` | `189.42` (Engram `I8`, `0.009%` decode in RAM) | `8.78` | `268.95` (`40L × 384E`, `6.724 GiB/L`) | **`143.26 GiB`** *(excl. Engram)* | **`76.02 GiB`** *(excl. Engram)* | **NO even at 75% KEEP (`76.02 > 64 GiB`!)** | **NO at 50% (`143.3 GiB`); YES at 75% (`76.02 GiB`, `52 GiB` KV/scratch)** | Pure-CPU `96T` (`59536262b`): **`20.98 t/s np=1`, `46.85–50.37 np=4`, `84.30–90.66 t/s np=16`**; Hybrid `96T+MI210 -ncmoe 37 + DSpark`: **`25.62 t/s d1k / 23.31 d64k / 49.49 np=4`** lossless |

**Exact Prefill-to-Decode Movement & Bandwidth Roofline Math (`PROJECTION`):**
1. **Why KEEP fails for pure-CPU EPYC 9655 (`1.13 TB` DDR5-5600):** Zero models spill to NVMe disk. Masking experts during decode does **NOT** change $k$ (still computes `top-6` on DS41, `top-10` on Q38FN, `top-8` on Qwen3.6) — active weight bytes read from DDR5 per token stay **100% identical** (`~4.20 GiB` routed + `~4 GiB` dense on DS41)! Because even 75% KEEP DS41 experts (`67.24 GiB`) exceed Zen 5's `384 MiB` L3 cache by **`175×`**, pure-CPU decode gets **`~0%` speedup** while paying lossy accuracy + token bloat + `batch=1` restriction.
2. **Why KEEP fails for single-MI210 DS41 (`C24-MOE-CACHE-CPUSHARE-SMOKE`):**
   - Even at 75% sparsity (`76.02 GiB`), DS41 STILL overflows a single `64 GiB` MI210 (`+12 GiB` + KV/scratch), forcing either `~82–85%` sparsity (accuracy collapse) or host-RAM fallback over PCIe Gen4 (`~24 GB/s`).
   - Our `#36` `C24-MOE-CACHE-CPUSHARE-SMOKE` **already proved empirically** on `539 GB/s` DDR5 vs `24 GB/s` PCIe Gen4 that dynamic PCIe LRU caching (`9.32 t/s`) loses to static `-ncmoe` (`12.78–18.79 t/s` solo, `25.62 t/s` DSpark, `49.49 t/s` `np=4`).
   - Worse, streaming `268.95 GiB` of DS41 routed experts over a `24 GB/s` PCIe Gen4 link for KEEP's dense GPU prefill costs **`268.95 × 1.074 / 24 = 12.03 seconds`** per cold prompt, and swapping a `44 GiB` GPU expert pool on a domain switch costs **`1.97 seconds`** of pure PCIe transfer stall!
3. **Where KEEP *does* make quantitative sense on our roadmap:**
   - **Batch=1 `Q38FN-UD-IQ4_XS` at 50% KEEP on 1× MI210 (`32.71 GiB` HBM):** Eliminates the 6 CPU-offloaded MoE layers (`-ncmoe 6 → 0`), yields lossless SWE-Bench/BFCL-v4 (`99.3%` mean, `0%` token bloat), and frees `31 GiB` HBM (enough to co-host `Qwen3.8-27B` `27.05 GiB` on the same card!). Caveat: `-ncmoe 6` already spends only `~0.6–1.5 ms/tok` on those 6 CPU layers (`135 MiB / 248.8 GB/s`), so raw tok/s gain over `#35g` (`59.23 t/s`) is bounded to `~10–15%`, not `3×`, and requires verifying DFlash2 acceptance under `12.9%` `Outside-S`.
   - **Future 2× MI210 (`128 GiB` HBM2e, `3.2 TB/s`):** Unlocks `Q38FN Q8_0` (`~150–177 GB`) at **50% KEEP (`~85–95 GiB`)** 100% HBM-resident at `0%` token bloat, OR `DS41 MXFP4` at **75% KEEP (`76.02 GiB`)** 100% HBM-resident (`~300 t/s` theoretical raw roofline vs `~65–75 t/s` lossless hybrid — trading `-6.9 pp` HE+, `+18%` tokens, `~5.6 s` dual-PCIe prefill stream, and `batch=1` constraint).
   - **ZERO-KLD LOSSLESS EXTRACTION (Highest Immediate ROI):** Extract ONLY KEEP's offline predictor $r_p T$ (`<262K` FLOPs/layer) and use its top-ranked set $S$ to **warm-pin GPU cache slots in `llama-moe-cache` (`C24-MOE-CACHE-CPUSHARE-SMOKE`) WITHOUT masking the router**! That achieves **0.0 KLD drift, 0 greedy diffs, full multi-slot safety**, and boosts cold-prompt GPU cache hit rate during early decode!

---

## 3. `intake-3237` — LoopRes (`arXiv:2611.31094v2`): Method & Benchmark Verification

### 3.1 Architecture, Equations & Diagnostic Proof

Fetched live **`v2`** (`2026-11-24`, `495,667 B`, byte-identical to `stage1/2611.31094.html`). Zhao et al. (NUS HPC-AI Lab) retrofit pretrained LLMs into looped Transformers by splitting layers into **Prelude (`1/4`) → Core (`1/2`, looped $L$ times, cut into $B=2$ blocks) → Coda (`1/4`)** (`Table 6`), so $L=3$ equals $2\times$ compute ($\frac{1}{4} + 3\cdot\frac{1}{2} + \frac{1}{4} = 2$) and $L=7$ equals $4\times$ compute.

Applying Kimi's **Block Attention Residuals (AttnRes, `arXiv:2603.15031`)** naively to a looped core fails for three measured reasons (Fig. 2): (i) **similar iterates** (outputs of the same block across loops have high cosine similarity, collapsing content-key scores at $L=7$); (ii) **early convergence** (output query norm saturates in the first third of finetuning before hidden states diverge); (iii) **growing sources** (attending to all past loops lets later layers shortcut back to loop 1 — full-path weight collapses from `33.7%` at $L=3$ to **`0.05%`** at $L=7$, Fig. 2e).

LoopRes fixes all three with two surgical changes (§2.4, Eq. 3):
1. **Loop-aware static keys $\mathbf{k}_s^{\mathrm{loop}} \in \mathbb{R}^D \sim \mathcal{N}(\mathbf{0}, \mathbf{I})$** per source (prelude, every `(step, block)` output, every `(step, block)` running update sum) paired with zero-initialized per-(sub-layer, step) queries $\mathbf{q}^{\mathrm{loop}}, \mathbf{q} \in \mathbb{R}^D$:
   $$\alpha_s = \frac{\exp\!\left({\mathbf{q}^{\mathrm{loop}}}^\top \mathbf{k}_s^{\mathrm{loop}} + \mathbf{q}^\top \mathrm{RMSNorm}(\mathbf{v}_s)\right)}{\sum_{s' \in \mathcal{S}} \exp\!\left({\mathbf{q}^{\mathrm{loop}}}^\top \mathbf{k}_{s'}^{\mathrm{loop}} + \mathbf{q}^\top \mathrm{RMSNorm}(\mathbf{v}_{s'})\right)}, \qquad \mathbf{x} = \sum_{s \in \mathcal{S}} \alpha_s \mathbf{v}_s.$$
2. **Bounded sliding residual window of $W=1$ previous loop:** each core sub-layer only sees `prelude`, the $B=2$ completed blocks of the latest $W=1$ previous loop, completed blocks in the current loop, and the current block's running update sum — bounding source count to **$(W+1)B + 1 = 5$** regardless of $L$.

```SOURCE-QUARANTINE
[arXiv:2611.31094v2 §2.4]: "LoopRes restricts the residual sources to a window of the previous W loops. This brings three benefits: (i) It prevents layers from skipping to distant loops, forcing each loop to build on the latest loops. (ii) It keeps the softmax from shrinking the weight of the current loop as sources accumulate. (iii) It bounds each input to (W+1)B+1 sources, thus limiting compute, memory, and communication overhead to W loops."
```

### 3.2 Full Benchmark Audit & Hype-Check (`Qwen3-4B LoopRes` vs `Qwen3-8B SFT`)

**All 6 backbones / 3 families / 9 benchmarks verified directly from Tables 1, 3, 4, 5, 10, 11, 13 (CLAIMED):**
- **`Qwen3-1.7B-Base` (7 benchmarks, Table 1):** SFT `43.2` (val loss `0.312`) → LoopRes `L=3` (`2×`) **`55.8`** (`+12.6` pts = **`+29.17%` relative**, rounded to `29.1%`; val loss `0.292`, `-6.3%`), more than doubling the best of 8 reimplemented baselines (`BRT 49.2 [+13.9%]`, `Huginn 49.0 [+13.5%]`, `Hyperloop 48.8 [+12.9%]`, `CloseLoop 45.8`, `TaH2-fixed 45.0`, `WMRE 43.8`, `InfiLoop 43.5`, `Ouro 42.9 [-0.8%]`). At `L=7` (`4×`), LoopRes hits **`57.8`** (`+33.7%` rel, AIME26 `24.6`, HE+ `75.3`), then **saturates/regresses** at `L=9` (`56.7`) and `L=11` (`56.8`, Table 10). Doubling SFT data to 24k steps reaches only `49.5` (`+6.3` pts, Table 13) — half of LoopRes's gain.
- **Cross-family generalization (`2×` compute, Table 4 & Table 11):** `Llama-3.2-1B` `14.3 → 19.6` (`+5.4` pts, MATH500 `+15.4`); **`Qwen3.5-2B-Base` (hybrid GatedDeltaNet + Full Attention!) `52.1 → 64.1` (`+12.0` pts**, AIME25 `+13.1`, AIME26 `+17.2`, AMC23 `+16.2`, MBPP+ `+13.2`).
- **Larger backbones + MoE (`2×` compute, 5 harder benchmarks, Table 3):**

| Backbone | Method | AIME25 | AIME26 | Olympiad | IMO-AnswerBench | LiveCodeBench v6 | **Avg** | **$\Delta$ vs SFT** | **Effective KV Layers** |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Qwen3-4B-Base** (`36L`) | SFT (`1×`) | `35.4` | `38.3` | `61.6` | `20.5` | `27.4` | `36.6` | — | `36` (`8` KVh × `128`) |
| **Qwen3-4B-Base** (`9/18/9, L=3`) | **LoopRes (`2×`)** | **`47.1`** | **`51.0`** | **`68.3`** | **`29.6`** | **`32.9`** | **`45.8`** | **`+9.2`** | **`72` (`2.0×` of 8B!)** |
| **Qwen3-8B-Base** (`36L`) | SFT (`1×`) | `39.6` | `46.0` | `65.5` | **`30.9`** | `32.6` | `42.9` | — | `36` (`8` KVh × `128`) |
| **Qwen3-8B-Base** (`9/18/9, L=3`) | **LoopRes (`2×`)** | `51.5` | `62.9` | `72.3` | `35.5` | `35.1` | `51.5` | `+8.6` | `72` |
| **Qwen3-30B-A3B-Base** (`48L` MoE) | SFT / **LoopRes** | `59.6 / 65.4` | `66.3 / 72.5` | `72.9 / 76.4` | `38.6 / 44.9` | `38.3 / 44.0` | `55.1 / 60.6` | **`+5.5`** | `48` → `96` |

**Hype-Check & Three Mandatory Caveats:**
1. **`Qwen3-4B LoopRes` vs `Qwen3-8B SFT` (`NARROWED`):** LoopRes-4B beats SFT-8B on **average (`45.8 vs 42.9`)** and 4/5 benchmarks, **LOSES on IMO-AnswerBench (`29.6 vs 30.9`, `-1.3 pts`)**, and sits within `0.5`-problem sampling noise on LCB v6 (`32.9 vs 32.6`, 175 probs × 2 samples). Crucially, `4B × 2×` uses **matched FLOPs/tok to 8B** while consuming **`2.0×` MORE KV cache per token** (`72` vs `36` KV layers at identical `8 × 128` KV head geometry)!
2. **Full-weight `3.15B`-token SFT cost & unshared KV cache:** Unlike `loopedqwen`'s `62.85M` frozen-trunk adapter, LoopRes runs **full-parameter SFT** (`12,000 steps × 16 × 16,384 = 3.146B` tokens of Qwen3-8B / Qwen3-235B-A22B math+code distillation; `Table 7`) and allocates a **separate KV cache layer per `(core layer, step)` pass** (`2×` KV at $L=3$, `4×` at $L=7$). General chat/instruction-following and RLVR remain untested (§5 Limitations).
3. **Static-weight ablation goldmine (`Table 5`):** Dropping content keys completely (`loop-aware only`) loses only **`-0.3 pts`** at `4×` compute (`57.8 → 57.5`) and **`-0.9 pts`** at `2×` (`55.8 → 54.9`), while dropping loop-aware keys (`content only`) loses `-2.0 pts` (`55.8`). That proves **`~93–98%` of LoopRes's gain comes from static load-time-computable scalar mixing weights** $\alpha_s = \mathrm{softmax}({\mathbf{q}^{\mathrm{loop}}}^\top \mathbf{k}_s^{\mathrm{loop}})$ with **zero runtime RMSNorm or dot products**!

---

## 4. `intake-3238` — `NUS-HPC-AI-Lab/LoopRes` (`@3e94a59d`): Kernel Math & Dual-HW Audit

### 4.1 Codebase Audit & Scope Gap vs Paper

Cloned `https://github.com/NUS-HPC-AI-Lab/LoopRes` @ **`3e94a59d648ebb54007cd8d7da10e1d3a539c715`** (MIT license; 7/7 anchored files byte-verified against `raw.githubusercontent.com`):
- **Training stack (`loopres/{model.py,kernels.py,data.py}`, `scripts/train.py`, `configs/{loopres,sft,eval}.yaml`):** `LoopResForCausalLM` subclasses `Qwen3ForCausalLM`; `scripts/train.py` runs **full-parameter FSDP2 ZeRO-2** (`MixedPrecisionPolicy(param_dtype=bf16, reduce_dtype=fp32)`, weight decay `0.01` on `ndim>=2`, `0.0` on vectors/norms, chunked 2048-token recomputed CE loss).
- **Serving stack (`minisgl/`):** Vendored `sgl-project/mini-sglang` (`@9a91cfa`, MIT) with `minisgl/models/loop/{common.py,loopres.py}`. Supports paged KV cache, continuous batching, overlap scheduling, and CUDA graphs — **single GPU only** (tensor parallelism stripped, `minisgl/README.md`) and requires CUDA/FlashInfer (`nvcc`).
- **CRITICAL SCOPE GAP (`NARROWED`):** Despite `arXiv:2611.31094v2` reporting results on `Qwen3.5-2B-Base`, `Qwen3-30B-A3B-Base`, and `Llama-3.2-1B`, **`minisgl/models/register.py` registers ONLY `Qwen3ForCausalLM` and `LoopResForCausalLM`**, `loopres/model.py` directly subclasses `Qwen3Model`/`Qwen3DecoderLayer`, and `minisgl/models/loop/common.py` hardcodes `RopeAttn(has_qk_norm=True)` + `GatedMLP`. Zero GatedDeltaNet, MoE, or Llama-3.2 code exists in the public repo.

```SOURCE-QUARANTINE
[minisgl/models/register.py @3e94a59d]: "_MODEL_REGISTRY = { \"Qwen3ForCausalLM\": (\".qwen3\", \"Qwen3ForCausalLM\"), \"LoopResForCausalLM\": (\".loop\", \"LoopResForCausalLM\"), }"
```

### 4.2 Exact Triton Read Kernel Dissection (`loopres/kernels.py` vs `minisgl/models/loop/common.py`)

The repository ships **two distinct Triton implementations** of the LoopRes online-softmax read:

| Dimension | Training Kernel (`loopres/kernels.py:_mix_forward/_mix_backward`) | Serving Kernel (`minisgl/models/loop/common.py:_mix_kernel`) |
|---|---|---|
| **Algebraic Folding** | Per-call: `bias = stack(static_keys).float() @ loop_key.float()`; `key = norm.weight.float() * content_key.float()` | **Once at load (`after_load`)**: precomputes `bias` Python float tuple & FP32 `key` vector — **zero runtime loop-key math** |
| **Source Layout & Args** | Non-contiguous list of $S \le 5$ `[rows, D]` tensors; passes host-created `int64` pointer array (`_pointers()` allocates + `pin_memory().to(cuda)` every call — NOT graph-safe!) | Tuple of $S \le 5$ tensor pointers + float `biases` passed as Triton tuple args — **100% CUDA/HIP Graph safe** |
| **Grid & Tiling** | `BLOCK_HIDDEN = next_power_of_2(D)`, `BLOCK_ROWS = max(1, 2048 // BLOCK_HIDDEN)`, `num_warps = max(2, BLOCK_HIDDEN // 1024)`, grid `(cdiv(rows, BLOCK_ROWS),)` | `BLOCK = next_power_of_2(D)`, `1` row per CTA, grid `(rows,)`, `num_warps` **unset** (defaults to `4`) |
| **Precision & Online Softmax** | Single-pass FP32 online softmax over `tl.static_range(SOURCES)`: loads each source once (`bf16→fp32`), computes `dot = sum(s*key)`, `inv_rms = rsqrt(mean(s^2)+eps)`, updates `peak, total, acc`, stores `(acc/total).to(dtype)`. Backward reads each source twice. | Identical single-pass FP32 online softmax, **PLUS fused downstream pre-norm (`NORM=True`)** matching HF `RMSNorm` (`fp32 → cast dtype → fp32 * weight → dtype`), saving an entire `[rows, D]` HBM round-trip! |
| **Exact Sources $S$ ($B=2, W=1$)** | Step 0: $S \in \{1, 2, 2, 3\}$; Step $\ge 1$: $S \in \{3, 4, 4, 5\}$; Readout: $S = 5$. Max $S = (W+1)B + 1 = 5$. Never materializes `[S, B, T, D]`. | Identical (`_sub_layers` calls `mix(..., norm=input_layernorm)` and `mix(..., norm=post_attention_layernorm)`). |

**Exact Memory Traffic per Token (`PROJECTION`):**
- **`Qwen3-1.7B` (`D=2048`, BF16 `4 KiB`/vec, `14` core layers × `3` steps = `85` reads, mean `S≈3.7`):** `85 × (3.7×4 + 8 [fp32 key] + 4 [norm] + 4 [out]) KiB = 2.62 MB/tok` — **`0.04%`** of `6.8 GB` 2× BF16 weight traffic!
- **`Qwen3.8-27B`-class (`D=5120`, BF16 `10 KiB`/vec, `16` core layers × `3` steps = `97` reads):** `97 × (3.7×10 + 20 + 10 + 10) KiB = 7.47 MB/tok` — **`0.02%`** of `36.3 GB` `T=3` Q8_0 weight traffic!

### 4.3 Dual-Hardware Audit & Native `ggml` / `C27-r3` Lowering

1. **MI210 (`gfx90a`, CDNA2, wave64, 64 KiB LDS, 104 CUs, 256 VGPR) Audit:**
   - **Two bugs/hazards if porting `minisgl`'s Triton `_mix_kernel` verbatim to `gfx90a`:**
     1. At `batch=1` decode (`rows=1`), `grid=(1,)` runs on **`1` of `104` CUs (`0.96%` GPU occupancy)** — pure launch/single-CU reduction latency (`~10–20 µs × 85–97` calls = `~1–2 ms/tok` unless HIP-Graph captured).
     2. At non-power-of-two `D=5120` (`Qwen3.8-27B`), `BLOCK = next_power_of_2(5120) = 8192` wastes **`37.5%` of lanes**, and with default `num_warps=4` (`256` threads on wave64), each lane holds `32` floats × (`acc` + `source` + `key`) = **`96+` VGPRs** plus Triton reduction overhead.
   - **Native `ggml` Unfused vs Custom Fused Op (`C27-r3` `dc7f6eb49`):**
     - Expressing `loopres_read` in stock `ggml` ops (`concat` 5 sources → `rms_norm` → `mul_mat` → `add` bias → `soft_max` → `mul_mat` weighted sum → `rms_norm`) requires **6–7 nodes × 85–97 reads = `~550–650` extra graph nodes**, adding `~3–5 ms/tok` of host graph-walk + HIP kernel-launch overhead!
     - **Clean `C27-r3` Solution (~90 LOC fused `GGML_OP_LOOPRES_MIX_NORM`):** Single HIP kernel per sub-layer, `blockDim.x = 256` (4 wave64 warps) or `512` (8 warps), **exact-`D` vectorized `float4`/`bfloat162` strided loop** (zero `next_pow2` waste at `D=5120`!), register-resident FP32 `acc` + wave64 `__shfl_xor` + `32-byte` LDS inter-warp sum (`<64 B` LDS total → max CU occupancy, `<28 VGPRs/lane`), fusing `mix + input/post_attn RMSNorm` in one kernel (`<0.5 ms/tok` total under HIP graphs). For **`loop-aware only`** (Table 5 static weights), it reduces even further to a single fused weighted-add + RMSNorm (`0` reductions before final norm!).
2. **EPYC 9655 (`Zen 5`, AVX-512, 48 KiB L1d / 1 MiB L2, `E22` `539.3 GB/s`) Audit:**
   - All $S \le 5$ BF16/FP32 source vectors + FP32 `key` + `acc` fit **100% inside a single Zen 5 core's `48 KiB` L1d** at `D=2048` (`36 KiB` total!) and **100% inside its `1 MiB` L2** at `D=5120` (`90 KiB` total!).
   - An AVX-512 16-wide FP32 fused `GGML_OP_LOOPRES_MIX_NORM` runs at L1/L2 speed (`>2 TB/s` aggregate across cores, `<0.3 ms/tok` for all 97 reads) — completely invisible compared to DDR5 weight streaming.
3. **2× Looping Weight-Bandwidth Penalty vs Batching vs DFlash2 Drafting (`INF-50`):**
   - **Memory-bound `batch=1` decode:** LoopRes loops `1/2` of layers `L=3` times (`2.0×` weight reads/tok) → raw `tok/s` drops to **`0.50×`** on BOTH MI210 (`1.6 TB/s`) and Zen 5 (`539 GB/s`). Breakeven wall-clock latency requires either **`≥50%` shorter `<think>` traces** OR **moving compute-bound via batching (`np ≥ 8–16`, amortizing weight reads across tokens)** OR **speculative drafting (`DFlash2` block-8 / `MTP`)** — noting that **any drafter must be recalibrated to the looped target distribution** (and `LoopRes` ships NO drafter!).
   - **Key contrast with `jasontitus/loopedqwen` (`intake-3123`):**

| Dimension | `NUS-HPC-AI-Lab/LoopRes` (`intake-3237/3238`) | `jasontitus/loopedqwen` (`intake-3123`) |
|---|---|---|
| **Loop Geometry & Weight BW Cost** | `1/4` prelude, **`1/2` core**, `1/4` coda (`L=3` = **`2.0×` BW**, `L=2` = `1.5×`) | `24` prelude, **`16` core (`1/4`!)**, `24` coda (`T=2` = **`1.25×`**, `T=3` = **`1.50×` BW**) |
| **Trainable Weights** | **100% Full-Weight SFT** (`3.15B` tok, FSDP2) | **Frozen 27B Trunk + `62.85M` (`0.23%`, `240 MB`) Sidecar** (`WorkspaceEntry` + `CrossPassMixer` + LoRAs) |
| **Cross-Loop Mixing Mechanism** | Softmax Block AttnRes over sliding window `W=1` ($\le 5$ sources) + load-time-folded loop-aware static keys | Per-pass gated `WorkspaceEntry` + rank-128 `CrossPassMixer` broadcasting exit state `s_{p-1}` + `LoopCD-Hidden` |
| **KV / Recurrent State Scaling** | **Unshared per-(layer, step) KV:** `2.0×` KV at `L=3` (`4.0×` at `L=7`) | **Unshared per-pass KV + GDN:** `1.25×` at `T=2`, `1.50×` at `T=3` (`56.1 GiB` BF16-GDN fits `np=4, 384k` on 1× MI210) |
| **Shipped Models & Spec-Dec** | Only `1.7B` dense Qwen3 checkpoint; **zero drafter**, zero GDN/MoE in repo | Shipped `Qwen3.8-27B` `v3.1` overlay + **calibrated `810 MB` MTP drafter** (`3.57` acc/round) + `qwen4_exp` scaffold |
| **EPYC `INF-50` Role** | **Architectural blueprint** if we train future looped Qwen3.8/Qwen4 adapters (`W=1` + loop-aware keys + fused kernel) | **Immediate execution target** for Gate K0 (`LOOPED-QWEN38-K0-SMOKE`, `1.5–2.0 MI210-h`, zero training) |

---

## 5. `intake-3239` — RLD (`arXiv:2611.37814v1`): Rectifying Latent Dynamics inside Looped Transformers

### 5.1 Overthinking Diagnosis & Exact Three-Component Math

Jizhihui Liu et al. (PengCheng Laboratory, HIT-Shenzhen, UCAS) analyze t-SNE latent trajectories and per-loop L2 step magnitudes on **Ouro-1.4B/2.6B** (`intake-332`) and **LoopVL-1B** (`arXiv:2609.38426`) up to 16–32 loops, attributing overthinking degradation to two failure paths (§1, Fig. 1–2, Fig. 4a):
- **Path P1 (`wrong → wrong`):** oversized update in loop 1 ("one-shot thinking") jumps hard tokens into the wrong basin where tiny subsequent updates cannot recover.
- **Path P2 (`correct → wrong`):** persistent stochastic late-stage vibration pushes already-correct tokens out of the correct basin.

RLD freezes the base looped model and adds **`<5M` trainable parameters** (`4.2M` on Ouro-1.4B, `4.9M` on LoopVL-1B; Table 4) comprising two 3-layer MLPs and one bias-free linear projection (§3.1–3.4, Algorithm 1, Eqs. 2–10):
1. **Recurrent Depth Modulator (RDM):** maintains per-token depth state $\mathbf{S}_t \in \mathbb{R}^{N \times 256}$ ($\mathbf{S}_0 = \mathbf{0}$) parallel to loop block $\mathcal{F}^{\text{L-blk.}}$:
   $$\mathbf{Z}_t = \mathcal{F}^{\text{L-blk.}}(\mathbf{H}_{t-1}), \qquad \boldsymbol{\Delta}_t = \mathbf{Z}_t - \mathbf{H}_{t-1},$$
   $$\mathbf{S}_t = \mathcal{E}^{\text{RDM}}\!\big([\mathrm{LN}(\mathbf{Z}_t) \,\|\, \mathrm{LN}(\mathbf{S}_{t-1})]\big) + \mathbf{S}_{t-1}, \qquad \boldsymbol{\eta}_t = 2\sigma\!\big(\mathcal{D}^{\text{RDM}}(\mathbf{S}_t)\big) \in (0, 2)^{N \times 1}.$$
2. **Latent Residual Rectifier (LRR):** post-loop-block 3-layer residual MLP rectifying update direction:
   $$\widetilde{\boldsymbol{\Delta}}_t = \boldsymbol{\Delta}_t + \mathcal{R}^{\text{LRR}}(\boldsymbol{\Delta}_t).$$
3. **Update Clipping:** token-wise L2 norm cap $c$ (`c = 20` Ouro-1.4B, `24` Ouro-2.6B, `80` LoopVL — chosen to clip `~10%` of tokens, §4.1):
   $$\widehat{\boldsymbol{\delta}}_{t,i} = \widetilde{\boldsymbol{\delta}}_{t,i}\,\min\!\left\{1,\; \frac{c}{\|\widetilde{\boldsymbol{\delta}}_{t,i}\|_2 + \epsilon}\right\}, \qquad \mathbf{H}_t = \mathbf{H}_{t-1} + \boldsymbol{\eta}_t \odot \widehat{\boldsymbol{\Delta}}_t.$$
   Last layers of $\mathcal{E}^{\text{RDM}}$ and $\mathcal{R}^{\text{LRR}}$ are zero-initialized and $\mathcal{D}^{\text{RDM}}$ has no bias (`η = 2σ(0) = 1.0` at step 0, ControlNet-style identity init, §3.4).

```SOURCE-QUARANTINE
[arXiv:2611.37814v1 §1 & §3.4]: "The only training parameters in RLD are two 3-layer MLPs and one linear projection, while the model is always frozen... Specifically, the vanilla LoopVL model suffers from a 91.6% and 80.7% performance degradation on the AI2D and ChartQA respectively when the inference-time loop is x2 the training depth, while RLD preserves 95.6% and 95.2% results on these settings. On depth settings unseen during training, standard SFT faces a 77.2% drop on GSM8k, while RLD only loses 0.8% of the highest score"
```

### 5.2 Claim Verification, Default-Depth Regression & Overturning the "Zero-Overhead Guard" Premise

1. **ChartQA & GSM8K headlines verified — with critical context (`Tables 2, 3, 5, 10, 13`):**
   - **LoopVL-1B ChartQA at `2×` depth (`H4L3`, equiv depth 16):** Vanilla collapses `76.3 → 14.7` (**`-80.73%`** loss, `19.27%` kept; AI2D `75.3 → 6.3`, `-91.63%`); RLD holds **`72.6`** (**`95.15%`** of vanilla `H2L3`; AI2D `72.0`, `95.62%`).
   - **CRITICAL CATCH at default depth `H2L3` (`Table 2`):** `+RLD` **trails vanilla LoopVL on ALL 9/9 benchmarks** (`AI2D 71.4 vs 75.3 [-3.9]`, `RWQA 67.2 vs 70.8 [-3.6]`, `ChartQA 74.4 vs 76.3 [-1.9]`, `SQA 72.2 vs 73.9`, `InfoVQA 59.5 vs 60.7`, `TextVQA 52.0 vs 53.1`, `VMCB 69.7 vs 70.7`, `MME 1272 vs 1292`, `POPE 91.4 vs 91.7`). Even at `H3L3`/`H4L3`, RLD only exceeds vanilla `H2L3` on `MME` (`1322 vs 1292`).
   - **Ouro-1.4B / 2.6B (`Tables 3, 10`, Fig. 5):** From depth `4 → 16`, RLD drops `≤0.6 pts` across CoQA, WinoGrande, MMLU, TriviaQA, XQuAD-en (vs vanilla TriviaQA `44.0→16.7`, GSM8K `54.8→3.6` `-93.4%`), and beats STARS across all 5 benchmarks in `2.9×` less training time (`8.1h vs 23.5h`). At unseen extrapolation depths `>16` (Fig. 5), LoRA-SFT loses `77.2%` on GSM8K vs RLD `0.8%`. **HOWEVER:** (a) GSM8K is **in-domain** to MetaMathQA-400k training data; (b) at default depth 4, RLD slightly trails vanilla Ouro-1.4B/2.6B on MMLU (`65.7 vs 68.3 [-2.6]`, `71.8 vs 73.7 [-1.9]`), WinoGrande (`-0.8`), and TriviaQA (`-0.6 / -0.4`).
2. **NOT training-free, NOT zero-overhead, NOT an early-exit router, NO code (`Table 4`, `Table 5`):**
   - Requires **1-epoch SFT on `4× NVIDIA A800-80G`** with log-normal random loop depth sampling `[2, 16]` (`8.1h` on 400k MetaMathQA for Ouro-1.4B; `4.0h` on 80k DocVQA+MetaMath for LoopVL-1B).
   - Adds **`+3.9%` TTFT / `+1.4%` TPOT** on Ouro-1.4B (depth 16: `302.3 → 306.1 ms`) and **`+2.9%` TTFT / `+4.8%` TPOT** on LoopVL-1B (`172.6 → 180.8 ms`) with `+0.02 GiB` VRAM — AND **still executes all $T$ loops** (setting $\eta_t \to 0$ suppresses drift without skipping Transformer FLOPs or weight reads!).
   - **Cannot drop Update Clipping alone onto a pretrained looped model:** Table 5 proves RDM and LRR are tightly coupled (`RDM-only` drops GSM8K to `45.6→40.4`; `LRR-only` collapses `54.1→5.2→0.5` at depths `16–32`), and Update Clipping requires retraining RDM+LRR to adapt direction to clipped magnitude.
   - **Zero code repository URL** exists in `arXiv:2611.37814v1`.

### 5.3 Three-Way Comparison for MI210 + Zen 5 Looped Serving (`INF-50`): RLD vs LoopCD vs BeNice!

| Axis | **RLD** (`intake-3239`, `2611.37814v1`) | **LoopCD** (`intake-3125`, `2610.02185v1`) | **BeNice!** (`intake-3159`, `2610.31633v1`) |
|---|---|---|---|
| **Primary Problem Solved** | Prevents depth-extrapolation collapse ("overthinking") past training depth $T > T_{\text{train}}$ | Boosts accuracy & allows **halving loop depth** (`-22.5%` to `-48.2%` FLOPs) via contrastive decoding | Eliminates `T×` KV-cache memory blowup via **cross-loop KV sharing** (`0.00` PPL delta) |
| **Training Required?** | **YES** (`4–8h` on `4× A800-80G`, 400k MetaMathQA, random depths `[2, 16]`) | **ZERO (100% training-free!)** | **Light post-training** (BeNice!† rank-8 L1 K/V LoRA: `41–49K` params, `65M` tokens) |
| **Runtime Overhead (MI210 / Zen 5)** | `+1.4–4.8%` TPOT, `+0.02 GiB`, **0% compute saved** | **`LoopCD-Hidden`: `1.000×` FLOPs** (pure vector sub/add/rms_match), **saves `22–48%` FLOPs** | **Cuts KV VRAM `2×–4×`** (critical for `LoopRes` & `np=4, 384k` MI210 envelope!) |
| **Default-Depth Accuracy** | **Slight regression** on OOD (`-0.3` to `-3.9 pts` LoopVL; `-1.9` to `-2.6` Ouro MMLU) | **Large gains** (`+11.5 pp` Ouro AIME24, `+9.2 pp` Huginn HE, `+3.2 pp` `loopedqwen`) | Matches unshared full-KV quality (`+8.35` Core over naive KV-sharing) |
| **Code Availability** | **None** in `2611.37814v1` | Implemented directly in `loopedqwen` (`looped_qwen38.py:1298-1312`) | Recipe/loss (`CE(p^T) + γ CE(p^{1←T})`) directly implementable |
| **EPYC `INF-50` Verdict** | **SKIP for runtime serving** (`loopedqwen` already has training-free `riccati_rho_guard` in `loop_guards.py`); keep only as `<5M`-param training regularizer if ever training `T>4` extrapolation | **ALREADY ADOPTED** in `LOOPED-QWEN38-K0-SMOKE` (`T=3 + LoopCD-Hidden ω=0.15`) | **HIGH-PRIORITY PAIR** for any future `LoopRes` / `T>=3` serving to kill `2×` KV blowup |

---

## 6. Surfaced Sources Register (Observed Directly in Fetched Primary Sources)

| Priority (Sweep 2?) | URL | Source Entry | Reason / Relevance to EPYC |
|---|---|---|---|
| **HIGH (Sweep 2)** | `https://github.com/IST-DASLab/keep-engine` | `intake-3236` | Official KEEP serving engine & calibration code (audit ridge $\lambda$, FTW bank format, Triton placement planner, lossless $r_p T$ pinning extraction) |
| **HIGH (Sweep 2)** | `https://arxiv.org/abs/2608.16157` | `intake-3236` | **FreeToken:** edge-native MoE engine KEEP is built on (double-buffered prefill, FTW format, GPU LRU pool) |
| **MEDIUM** | `https://huggingface.co/oahzxl/LoopRes-Qwen3-1.7B` | `intake-3238` | Official LoopRes-Qwen3-1.7B checkpoint (reference weights for verifying `GGML_OP_LOOPRES_MIX_NORM` numerical parity if ever ported) |
| **MEDIUM** | `https://huggingface.co/datasets/oahzxl/LoopRes-Qwen3-SFT` | `intake-3238` | Official LoopRes SFT dataset (`Qwen3-8B` & `Qwen3-235B-A22B` splits) |
| **MEDIUM** | `https://arxiv.org/abs/2609.34117` | `intake-3236` | **SlimWise:** decoupling dense prefill from pruned decode (KEEP baseline) |
| **MEDIUM** | `https://arxiv.org/abs/2610.02951` | `intake-3236` | **DEP:** Dynamic Expert Pruning for multi-agent systems (pruned-prefill competitor) |
| **MEDIUM** | `https://timdettmers.com/papers/runtime-dynamic-compression.pdf` | `intake-3236` | Dettmers (2026) *Runtime Dynamic Compression of MoEs* (per-256-tok dynamic expert exchange) |
| **LOW / CONTEXT** | `https://arxiv.org/abs/2603.15031` | `intake-3237` | **Attention Residuals** (Kimi Team 2026; previously declined in `intake-kspec-20261120`, cited as LoopRes base) |
| **LOW / CONTEXT** | `https://arxiv.org/abs/2610.11570`, `2610.00673`, `2609.35748`, `2609.36636`, `2609.01343`, `2604.12946` | `intake-3237` | LoopRes baselines (`InfiLoop`, `CloseLoop`, `TaH2`, `WMRE`, `SMELT`, `Parcae`) |
| **LOW / CONTEXT** | `https://arxiv.org/abs/2609.38426`, `2606.29983`, `2610.19768`, `2609.40305`, `proceedings.mlr.press/v306/yang26t.html` | `intake-3239` | RLD ecosystem (`LoopVL`, `RL-Halting`, `Retain/Reuse`, `Looped DiT`, `STARS` ICML 2026) |
| **LOW / CONTEXT** | `https://arxiv.org/abs/2610.01950`, `2609.26333`, `2603.19289`, `2601.21198` | `intake-3236` | MoE offloading/quantization peers (`MoE-CORE`, `Disaggregated Quantization`, `Speculating Experts`, `ZipMoE`) |
| **LOW / CONTEXT** | `https://github.com/sgl-project/mini-sglang`, `https://github.com/thu-nics/TaH`, `https://huggingface.co/datasets/openbmb/UltraData-SFT-2605` | `intake-3237/3238` | Upstream `mini-sglang` (`@9a91cfa`), `TaH`, and `UltraData-SFT-2605` |

---

## 7. Cross-Cutting Recommendations for EPYC (`INF-77`, `INF-50`, `C27-r3`)

1. **`INF-77` (`DS41` / `C24-MOE-CACHE-CPUSHARE-SMOKE`):** Do **not** deploy lossy KEEP decode masking on single-MI210 DS41 or multi-slot `np>=4` production serving. Instead, schedule a **Sweep-2 audit of `IST-DASLab/keep-engine`** to harvest KEEP's cheap per-layer linear predictor $r_p T$ as a **LOSSLESS (unmasked-router, `0.0` KLD)** prefill-to-decode warm-pinning oracle for `llama-moe-cache`, and reserve opt-in 50% KEEP masking strictly for single-user interactive `Q38FN` (`UD-IQ4_XS` `32.71 GiB` on 1× MI210, or `Q8_0` on future 2× MI210).
2. **`INF-50` (`LOOPED-QWEN38-K0-SMOKE`):** Keep Gate K0 executing as planned on the already-shipped `jasontitus/loopedqwen` `v3.1` + `LoopCD-Hidden` + `model-mtp` stack (`1.5–2.0 MI210-h`, zero training). Do **not** add RLD (no code, needs random-depth SFT, regresses default depth, zero compute savings). If Gate K0 clears GO and triggers local looped training (for `Qwen3.8` or future `Qwen4` / hybrid GDN+FA models), **adopt LoopRes's `W=1` sliding window + load-time-folded loop-aware keys** paired with **BeNice! (`intake-3159`) KV-sharing** and our **`~90-LOC` fused HIP/AVX-512 `GGML_OP_LOOPRES_MIX_NORM`** (exact-`D` wave64 tiled, no `next_pow2(5120)` waste, `<0.5 ms/tok`).
