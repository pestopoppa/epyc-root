# Cluster B Deep Dive: Speculative Decoding, Hybrid State & Serving Systems (2026-11-30 Sweep 1)

**Date:** 2026-11-30
**Cluster / Sweep:** Cluster B — Sweep 1 (`B-01` through `B-12` + `intake-2772` update)
**Local Baseline Anchor:** Frozen production kernel `production-consolidated-v10` (`ffc1bac82`, binary `10303`); active experimental consolidation `C25` (`e2248eb21`); post-2026-11-29 memory-bandwidth era `E22-cpu-membw-ddr5-5600-20261129`.
**Target Hardware Evaluated (Mandatory Dual-Platform Matrix):**
- **GPU — AMD Instinct MI210 (`gfx90a`):** CDNA2, 104 CUs, wave64, 64 GB HBM2e (1.64 TB/s peak, ~1.10–1.43 TB/s achievable), full-rate MFMA FP32 accumulate, PCIe Gen4 x16 (~22–25 GB/s pinned H2D/D2H DMA), ROCm 6.2.
- **CPU — AMD EPYC 9655 (Zen 5, Turin):** 96C/192T, native 512-bit AVX-512 VNNI/VBMI, 384 MB L3, NPS4, 1.13 TB (1.1 TiB) DDR5-5600 12-channel (`E22` verified STREAM Triad: 1-NUMA 24T `117.8–124.8 GB/s`, half 48T `248.8 GB/s`, full 96T local `539.3 GB/s` / `--interleave=all` `485.9 GB/s`).
- **Host Storage & RAM Snapshot (verified 2026-11-30):** `/mnt/raid0` (`/dev/md127`, 3.7 TB) has **`228 GiB` available** (94% used — tighter than the 331 GB noted in `kernel-champion-and-promotion.md:91`), while host RAM has **`1.1 TiB` available** (`532 GiB` free + `570 GiB` reclaimable buff/cache).

---

## Executive Synthesis Table (All 13 Assigned Sources)

| Temp ID | Source | Upstream State (Verified 2026-11-30) | Local Code / Handoff Grounding | MI210 (`gfx90a`) Impact | Zen 5 EPYC 9655 (`E22`) Impact | Verdict |
|---|---|---|---|---|---|---|
| **B-01** | **SpecZip** (`arXiv:2611.35534v1`, NAVER Cloud) | arXiv HTML, 2026-11-26; no public repo yet | `epyc-inference-research/scripts/speculative/dflash2_ft/{df2_feature_dump.cpp,df2_dump_format.py,train_df2.py,df2_model.py}`; `kernel-champion-and-promotion.md:91` | **Unblocks `DF2-BLOCK16` / `DF2-FT-1` storage:** shrinks 27B 5-layer dump `410–610 GB -> 25.6–38.4 GB` @ 16× (100% fits 228 GiB disk & 3.4% of RAM); direct-on-code training + zero-cost `W P_S` export fold (watch `fc.bias=False` GGUF seam!) | 1.1 TiB RAM holds 100M+ compressed tokens in `/dev/shm`; avoids CPU DEFLATE trap via MI210 HIP bit-unpack or AVX-512 stream | **`adopt_patterns`** |
| **B-02** | **PaPaSpec** (`arXiv:2611.37439v1`, IBM / ETH) | arXiv HTML, 2026-11-27 | `handoffs/active/speculative-decoding.md` (`INF-50`, `DF2-BLOCK16`, P4 2nd-GPU pipeline) | PCIe4 latent hand-off for 27B DFlash2 is only `409.6 KB` (`γ=8`, ~`19 µs` DMA) / `819.2 KB` (`γ=16`, ~`37 µs`), `<0.25%` of MI210's `~40 ms` verify; major 2nd-GPU (P4) multiplier (`+19–31%` over DFlash) | 24T quarter fits `B=4, γ=8` 1-loop W8A8 (`~18–20 ms`), 48T half fits `B=8, γ=8` 1–2 loops (`~15–22 ms`) inside 40 ms verify — **but** conflicts with co-served CPU roles (`CROSS_ROLE_DISJOINT_PLACEMENT`) and requires new depth-causal training | **`worth_investigating`** |
| **B-03** | **One-Loop Looped LMs** (`arXiv:2611.37142v1`, UESTC) | arXiv HTML, 2026-11-27 | `handoffs/active/model-evaluation-queue.md` (`INK2-PORT-1/2`, Inkling 2 Mini 24L×3-loop); `speculative-decoding.md` (`INF-50`) | **Not applicable to Qwen3.8-27B / Q38FN** (non-looped GDN); directly applicable to Inkling 2 Mini (`1.38×` GPU fwd in paper, lossy 88.9% agreement -> pair with Floodgates lossless self-speculative verify!) | Same self-speculative 1-loop/2-loop shortcut works on CPU Inkling 2 Mini (zero extra model weights beyond a ~5–10M ridge/MLP predictor) | **`worth_investigating`** |
| **B-04** | **Static-Graph NPU Tree SD + In-Call KV Repair** (`arXiv:2611.35587v1`, Korea Univ.) | arXiv HTML, 2026-11-26 | `handoffs/active/speculative-decoding.md` (`INF-50`, `SPEC-ID-NOISE-2`), `eval-tower-program.md` (`KPF-P1-AA-JITTER-GATE`), `rocm-kernel-authoring.md` (`C24-KLD-CHUNKS-FAILCLOSED`, `C25-RF7-V2-SHARED-KV`) | **High-value numeric gate validation:** changing verify shape `q=16->32` flipped `55/120` (4B) & `9/120` (8B) greedy outputs starting at attention (`2.4e-4`); validates A/A logprob + fail-closed KLD gates; fixed-width hipGraph `16`-row tree verify + in-call repair worth noting if we ever hipGraph DFlash2 | Same shape-dependent attention reduction-order caution applies to CPU `ub` / `nb` changes (`ub=1` vs `ub=8/16`); llama.cpp paged KV avoids NPU opaque-buffer pain | **`adopt_patterns`** |
| **B-05** | **WEAVE** (`arXiv:2611.36893v1`, UCAS / ICT CAS) | arXiv HTML, 2026-11-27 | `handoffs/active/kv-cache-program.md` (`RTG-58`, `INF-65` PFXC, `KPF-HYBRID-PREFIX-BUNDLE`), `artifacts/analysis/p15-idle-recovery-c22-20261128/REPORT.md` | **4.26× training-free GDN checkpoint compression** on exact `A3B` geometry (960 heads): `27B` FP32 state `154.5 MB -> ~36.3 MB` (`32` ckpts: `4.94 -> 1.16 GB`, freeing `~3.8 GB` HBM2e!), 4.26× less `P15` PCIe H2D restore bytes; needs native HIP port of Triton encoder + GDN chunk intermediates | `A3B` `64.4 -> 15.1 MB`, `Q38FN` `115.9 -> 27.2 MB`: expands `:8074` 32 GiB `--cache-ram` from `~275 -> ~1,175` checkpoints; AVX-512 low-rank restore `<0.5 ms` | **`adopt_patterns`** |
| **B-06** | **Barter** (`arXiv:2611.36233v1`, Sun Yat-sen / GPNU) | arXiv HTML, 2026-11-26 | `handoffs/active/kv-cache-program.md` (`KVU-14`), `routing-program.md` (`TD-33`, `DAR-LAT-1`), `autopilot-program.md`, `epyc-orchestrator/src/{api/admission.py,inference/prefix_cache.py}` | **Do NOT adopt block-level suffix truncation** (invalid for hybrid GDN without checkpoints, hurts short-wait mean JCT `+5.1–23.8%`, `3.055 ms` vLLM scheduler cost) | **Adopt whole-slot joint admission + victim-selection valuation** in `epyc-orchestrator` `PrefixRouter`/`KVU-14` (`<50 µs` at `np=4`, code-only default-`False` flag) using cross-turn wait + per-tool return curves | **`adopt_patterns`** |
| **B-07** | **OPSD Without Verified Privileged Info** (`arXiv:2611.35936v1`, Independent / NEC / Würzburg) | arXiv HTML, 2026-11-26 | `handoffs/active/speech-and-multimodal.md:168`, `autopilot-program.md` (future local Qwen specialist LoRA distillation) | Directly uses **`Qwen3.6-35B-A3B`** (our frontdoor!) as expert -> `Qwen3-4B` LoRA `r=64` (`~8 GB` BF16, fits 64 GB MI210); expert-× ties expert-✓ (`+1.95` text, `+2.98 vs +3.69` VL) — **major caveats:** near-miss filter bias, template confound, fragile `0.05` KL clip | Offline LoRA training runs on MI210; CPU serving benefits only if distilled 4B worker/sidecar models are later deployed | **`worth_investigating`** |
| **B-08** | **X Post `@superalesha` (Inkling-2-Mini 231 tok/s)** | oEmbed JSON (`2026-11-29`, truncated; corroborated by B-09 & B-10) | Pointer to B-09 (`Inkling-2-Mini-GSQ-RCO-Uncensored-GGUF`) & B-10 (`maya-inkling-mini`) | Pointer only; primary kernel/quant claims verified in B-09/B-10 | Pointer only | **`knowledge_only`** |
| **B-09** | **Inkling-2-Mini GSQ-RCO Uncensored GGUF** (`alesha-pro` HF) | Raw `README.md` verified (`2026-11-29`) | `handoffs/active/model-evaluation-queue.md` (`INK2-PORT-1/2`, `INK2-MEAS-2`) | `IQ3_S` (`11.43 GB`, 3.50 bpw, **99.2% AIME25/GPQA/LCB recovery**!) fits MI210 64 GB HBM2e with `>45 GB` free; per-quant refusal bank proves cross-quant activation drift (`IQ3_S` dir on `Q2_K_XL` doubles refusals `11 vs 6`) | `IQ3_S` is already `GGML_IQK=1` AVX-512 accelerated on Zen 5! Strong candidate for `INK2-MEAS-2` quant ladder alongside `AD-IQ4_XS`/`AD-IQ3_S` | **`worth_investigating`** |
| **B-10** | **`maya-inkling-mini @ 262540e`** (GitHub, MIT) | Cloned HEAD `262540e42ddc3523ee8b0e1cb94fa3cd9d879210` (2026-11-29) | `handoffs/active/model-evaluation-queue.md` (`INK2-PORT-1/2`), `rocm-kernel-authoring.md` (`SPEC-ID-NOISE-2`, `C24-A3B-MMID-COMPACT-DESIGN`) | **CRITICAL CATCH:** fails to configure on `gfx90a` (`cmake/hip_backend.cmake:21,40` omits `gfx90a` -> `FATAL_ERROR`), WMMA is RDNA3/4-only, and IQ MMA is disabled on AMD! **Port patterns, not binary:** fused `project_res_k` `--ablate`, planar `Q8_0` dense repack, fixed-split bit-exact grouped verify | `project_res_k` fused residual ablation + fixed-split deterministic grouped verify transfer cleanly to Zen 5 AVX-512 / `llama.cpp` `C25` | **`adopt_patterns`** |
| **B-11** | **`inference-optimization-playbook @ 3295e9f`** (GitHub, MIT) | Cloned HEAD `3295e9f50a7d3581b4c0dbce81239e31d0accf16` (2026-11-26); 138 hypotheses | `handoffs/active/speculative-decoding.md` (`SPEC-STOP-EQ7-1`, `POST1129-CPU-SPECDEC-RECAL`, `DRAFT-HEAD-SVD-WIRE`, `DF2-FT-1`), AutoKernel / benchmark hygiene | Linear verify-cost `a+b*rows`, `p_min` threshold (`0.5 vs 0.35`), draft-vocab trim (`32%->54%`), 3-model FT negative prior (`SD-06`), fixed-anchor/forced-answer traps, `PL-23` identity-slot bug all transfer directly; **ignore** GeForce `PF-07` & PCIe3 `PL-07` | **DO NOT use raw Zen 2 skill:** `MS-03` (PDEP), `MS-17` (AVX2), `MS-04` (NPS1 pinning), `MS-14` (24T DDR4) are inverted on Zen 5 NPS4 `E22`! Distill a slim EPYC/MI210-adapted AutoKernel hygiene checklist | **`adopt_patterns`** |
| **B-12** | **FlashStates Project Site** (`https://flashstates.ai/`) | HTML + inline `F2`/`F4`/`MK` datasets verified (2026-11-30) | Companion to `intake-2772` & `intake-2788`; `handoffs/active/kv-cache-program.md` (`KPF-HYBRID-PREFIX-BUNDLE`, `UFH14-A7-GENCKPT`, `--cache-ram`) | **Machine-anchorable** companion to unanchorable PDF `intake-2788`: `F2` proves SGLang 256-tok checkpoints keep `4.2×` checkpoints/req -> `3.82K` dependency misses at 32 sessions; direct warning to pair `UFH14-A7-GENCKPT` with dependency-aware recovery-unit eviction | Applies directly to CPU `--cache-ram` (`32 GiB` on `Q38FN`/`A3B`, `64 GiB` on `27B`) recovery-unit eviction pricing (Q38FN prefill coeffs in FlashStates config) | **`adopt_patterns`** |
| **B-13** | **FlashStates Repo** (`FutureMLS-Lab/FlashStates`) | **EXACT COLLISION `intake-2772`:** HEAD `e3ff1fdb46e5` (2026-11-21) **UNCHANGED**; 0 new commits | Update `intake-2772` in place (do NOT create duplicate entry) | Still SM100-only CuTe/FlashInfer kernels; GDN export still disabled in serving scripts | Still no CPU/HIP kernel implementation | **`update_existing` (`intake-2772`)** |

---

## §1. SpecZip: Offline Speculative Drafter Training on 16× Compressed Hidden-State Caches (`B-01`, `arXiv:2611.35534v1`)

**Authors:** Minsub Kim, Jaeeun Kil, Sungjae Lee, Jiwon Ryu, Jeongtae Lee, Hanbae Seo, Hoseung Kim, Sunghwan Shim, Jaegwang Lee, Hyunjoon Jeong, Junhee Yoo, Sunghyeon Woo (NAVER Cloud, 2026-11-26).

### Verified Claims & Mechanisms
| Claim | Verified Evidence from `arxiv_2611.35534v1.extracted.txt` | Caveat / Boundary |
|---|---|---|
| 5-layer target hidden states are low-rank like KV caches | 99% of variance of 5-layer concatenated target hidden states lies in 32% of principal components (§3.1). | Fit PCA on a calibration slice of target hidden states (exact target quant/format). |
| **Train–serve mismatch is driven by discarded variance $E_\perp$, not total NMSE** | Reconstruction error decomposes into $E_\perp + E_q$; naive equal-bit codecs (TurboQuant 80.57%, OPQ 94.68% @ 16×) leave untrained columns of first layer $W$ on zero-bit PCs near random init, injecting **75–91% of serving noise** (§3.2). | Directly explains why standard vector quantizers fail on drafter caches even at low NMSE. |
| **PCA–RWF + first-layer projection fold $W \leftarrow W P_S$** | Drops per-token scales (unlike KVTC) to allocate 0–8 bits/dir on $[-3\sigma, +3\sigma]$ across **42% of PCs at 16×** (1.3–1.9× more coded directions than KVTC at equal bytes), plus BF16 escape for **0.12%** outlier/sink tokens (`27.9 B/tok` overhead on 4B). Folding $W \leftarrow W P_S$ eliminates unseen-subspace serving noise at **zero serving cost** (standard drafter checkpoint). | At serving time, standard drafter kernels run unchanged — no decompressor in inference! |
| **Direct-on-code GPU training & throughput** | Prefetch stream unpacks only coded dims; computes $W \hat{x} = W\mu + (WB)c$ directly on codes without reconstructing full BF16 tensor (**1.05×** GPU-only step time). Achieves **1.95–3.25×** higher training throughput than online Speculators; **1.39×** end-to-end speedup (including dump) on 1.35M×10 Qwen3-4B. | CPU compression (e.g. DEFLATE) is a trap: Fig 4c shows DEFLATE CPU unpack takes `16.13 s` vs `7.08 s` online! Must use fixed-rate GPU bit-unpack. |
| **Acceptance retention @ 16× compression** | DFlash: Qwen3-4B **99.65%** (full-scale 1.35M×10: **100.4%**, vLLM 2.27–3.51× within 1.5% of BF16), Llama-3.1-8B **101.46%**, Gemma-4-12B **99.65%**, Qwen3.5-122B-A10B **98.96%**; DSpark: **100.14%**. | **EAGLE-3 reversal:** KVTC beats PCA–RWF (**98.59% vs 96.81%** @ 16×; **94.64% vs 92.44%** @ 32×) because autoregressive hidden-state feedback in EAGLE-3 is sensitive to quantization noise $E_q$ rather than $E_\perp$. |

### CRITICAL LOCAL CROSS-CHECK: `dflash2_ft` + `kernel-champion-and-promotion.md:91` (Exact Storage & RAM Math)

Inspecting `/workspace/repos/epyc-inference-research/scripts/speculative/dflash2_ft/` (`df2_feature_dump.cpp`, `df2_dump_format.py`, `train_df2.py`, `train_block16.yaml`, `df2_model.py`) and the on-disk `Qwen3.8-27B-Q8_0.gguf` / `Qwen3.8-27B-DFlash2-Q8_0.gguf` headers yields exact ground truth:
- **Target model (`Qwen3.8-27B-Q8_0.gguf`):** `n_embd = 5,120`, `5` tapped layers `[6, 20, 34, 48, 62]` -> concatenated target feature width **`D = 5 × 5,120 = 25,600`**.
- **Current `df2-feat-v1` uncompressed cost (`df2_dump_format.py`):**
  - `feat.bf16`: `25,600 × 2 B = 51,200 B/tok` (`50.0 KiB/tok`)
  - `tokens.i32`: `4 B/tok`
  - Optional `final.bf16` (for Arm K KL-loss): `5,120 × 2 B = 10,240 B/tok` -> `61,444 B/tok` total.
- **The disk bottleneck (`kernel-champion-and-promotion.md:91`):** Our `DF2-BLOCK16` corpus (`4M` completion tokens + `2,048`-tok prefix context -> `~8M–12M` dumped tokens) required **`410–610 GB`** uncompressed against only `331 GB` free disk when drafted — and **only `228 GiB` free on `/mnt/raid0` today (2026-11-30)**, forcing awkward rolling `<=60 GB` shard cycling that prevents full-corpus multi-epoch shuffling!

| Corpus Size (Qwen3.8-27B, 5 taps `D=25,600`) | Uncompressed `df2-feat-v1` (BF16) | SpecZip 16× PCA–RWF (`~3,204 B/tok`) | SpecZip 32× PCA–RWF (`~1,604 B/tok`) | Fits `/mnt/raid0` (`228 GiB` free)? | Fits EPYC 9655 RAM (`1.1 TiB` avail)? |
|---|---:|---:|---:|---|---|
| **1M tokens** (smoke / Arm A) | `51.2 GB` | **`3.20 GB`** | `1.60 GB` | Yes (1.4%) | Yes (0.28%) |
| **8M tokens** (`DF2-BLOCK16` low) | `409.6 GB` | **`25.63 GB`** | `12.83 GB` | **Yes (11.2%)** | **Yes (2.3%)** |
| **12M tokens** (`DF2-BLOCK16` high) | `614.4 GB` | **`38.45 GB`** | `19.25 GB` | **Yes (16.9%)** | **Yes (3.4%)** |
| **100M tokens** (full-scale run) | `5,120.0 GB` | **`320.4 GB`** | `160.4 GB` | 32× fits disk; 16× fits RAM | **Yes (28.5% of RAM!)** |

*One-time codec basis overhead (`D = 25,600`, ~42% coded dirs = `10,752` cols):* `B` matrix is `25,600 × 10,752 × 2 B = 550.5 MB` (BF16) or `1.10 GB` (FP32) — trivial in MI210 64 GB HBM2e (`<1.8%`) and EPYC RAM. Escape overhead at 0.12% sink tokens adds `~61.4 B/tok`, already accounted for inside the `3,200 B/tok` 16× budget (`~3,138 B` codes + `~61 B` escape + `4 B` token ID).

### Train–Serve Alignment Audit (`gfx90a` & Zen 5) — Concrete Code Seam Caught!
1. **`df2_model.py:178` `bias=False` seam:** Our local `DFlash2DraftModel` defines `self.model.fc = nn.Linear(len(target_layers) * hidden_size, hidden_size, bias=False)`. SpecZip's direct-on-code formulation computes $W \hat{x} = W\mu + (WB)c$, and folding $W \leftarrow W P_S$ at export preserves `W` shape `[5120, 25600]` with **zero** serving overhead — **except** that PCA centers by $\mu$, so $(x - \mu) P_S + \mu$ leaves a residual mean term $W\mu(I - P_S)$ unless we either (a) center PCA without subtracting $\mu$ (uncentered second-moment SVD / raw energy PCs — check retention!), (b) add `fc.bias` to `df2_model.py` and confirm `convert_hf_to_gguf.py` + `llama.cpp` `dflash2` graph loads `fc.bias`, OR (c) fold $\mu$ into the adjacent RMSNorm/residual path only if exact. **Must verify uncentered SVD vs `fc.bias` GGUF support before wiring `DF2-FT-1`!**
2. **Quantization-matched dumps:** Our `df2_feature_dump.cpp` already dumps directly from our served `Q8_0` target + `Q8_0` KV cache on `C25` — eliminating FP16-vs-Q8_0 hidden-state drift.
3. **MI210 + Zen 5 I/O pipeline:** At `3.2 KB/tok`, MI210 PCIe Gen4 H2D (~22 GB/s pinned) transfers **`~6.8M tokens/s`** (zero data-loader stall!), and Zen 5 `E22` RAM reads `38.4 GB` in `<80 ms` at `485–539 GB/s`. Bit-unpack must be a lightweight fixed-rate HIP kernel on MI210 (avoiding CPU zlib/DEFLATE).
4. **Status alignment:** `DF2-BLOCK16` is currently operator-deferred (2026-11-24) pending kernel roofline parity / Qwen4-27B. SpecZip completely retires the `410–610 GB` disk blocker whenever `DF2-BLOCK16` or a Qwen4-27B DFlash2 training campaign activates.

---

## §2. PaPaSpec: Parallel-Parallel Speculative Decoding (`B-02`, `arXiv:2611.37439v1`)

**Authors:** Michael Hersche, Ilias Mc Auliffe, Nicolas Menet, Abbas Rahimi (IBM Research – Zurich & ETH Zürich, 2026-11-27).

### Verified Claims & Mechanisms
- **Micro-parallel + Macro-parallel fusion:** Combines DFlash (block diffusion drafting) with SSD (concurrent drafting while target verifies the previous block) via **prefix and depth-causal latent conditioning**: for already-verified prefix tokens $t \le n$, drafter layer $l$ attends to all $m$ target latents; for in-flight tokens under verification ($n < t \le n + \hat{\tau} - 1$), layer $l$ attends only to target latents $i \le l$ as they stream out of the verifier, fused via $2m=10$ layer-tied softmax mixing weights $(\alpha, \beta)$.
- **Compute-for-depth looping during verify shadow:** Because drafting is hidden behind target verification, PaPaSpec loops intermediate drafter layers ($D^{(2..4)}$, $R=3$ loops -> 11 layer passes at fixed 5-layer parameter count), outperforming a deeper 11-layer drafter (`4.36×` vs `4.26×`) while retaining a fast 1-loop fallback on SSD cache miss.
- **Confidence-based dynamic SSD budget (`top-B`):** Ranks candidate next-step branches by $\log q_k(b) + \sum_{i<k} \log q_i(\hat{x}_i)$, cutting SSD cache miss rate at $B=8$ from **`61.2% -> 35.8%`** (and **`14.7%`** at $B=32$).
- **Concurrent serving (`c > 1`) via anchor-free `[P]` + rank-64 Markov bigram head:** Eliminates cache misses completely ($p_{\text{miss}}=0$, $\Pr(\text{batch hit})=1$), gaining **`+1.7%` to `+11.1%`** over D-PACE up to `c=16` on Gemma-4-26B-A4B-it.
- **Headline H100 numbers:** Single-request HF Transformers: **`3.44–5.98×`** over AR (**`+19–31%`** vs DFlash, **`+9–18%`** vs D-PACE). vLLM single-batch: **`+5–10%`** vs D-PACE (Qwen3-8B MATH500 **`1,153 tok/s`**).
- **CPU Drafting Proof-of-Concept (§4.3 & App. A.4):** On Gemma-4-26B-A4B-it (`0.42B` drafter, `11 ms` H100 verify), 2× Intel Xeon 8468 (96C, AMX W8A8, 45T/socket) drafts $B=4$ branches (`53.7%` hit rate), streams residual activations back to GPU for the final drafter layer $D^{(5)}$ + batched target LM head (`+0.15 ms` = 1.4% of verify), yielding **`+3.1%`** over D-PACE with **zero second GPU**.

### Exact Hardware Math: EPYC 9655 Zen 5 AVX-512 VNNI W8A8 Drafting Concurrent with MI210 Verification (`Qwen3.8-27B` + `DFlash2`)

| Parameter / Stage | Formula / Measured Local Anchor | `γ=8` (`DFlash2` current) | `γ=16` (`DF2-BLOCK16`) | % of MI210 `40.07 ms` Verify Window |
|---|---|---:|---:|---:|
| **MI210 target verify window (`INF-50` C18 8k)** | Measured `Qwen3.8-27B Q8_0` verify (`4k–32k`: `~35–55 ms`) | **`40.07 ms`** | `~44–48 ms` | `100%` (3.6× wider shadow than H100's 11 ms!) |
| **PCIe Gen4 D2H latent hand-off (5 taps, BF16)** | $5 \times \gamma \times 5120 \times 2\text{ B}$ @ 22 GB/s pinned + ~50 µs event/sync | `409.6 KB` -> **`18.6 µs` DMA** (`~70 µs` total) | `819.2 KB` -> **`37.2 µs` DMA** (`~95 µs` total) | **`< 0.25%`** (completely negligible!) |
| **PCIe Gen4 H2D return ($B$ branches, last-layer residual)** | $B \times \gamma \times 5120 \times 2\text{ B}$ @ 22 GB/s pinned | `B=4`: `327.7 KB` (`15 µs`)<br>`B=8`: `655.4 KB` (`30 µs`) | `B=4`: `655.4 KB` (`30 µs`)<br>`B=8`: `1.31 MB` (`60 µs`) | **`< 0.15%`** (negligible!) |
| **CPU Drafter weights (4 of 5 layers on CPU, Q8_0)** | `Qwen3.8-27B-DFlash2-Q8_0.gguf` = `2.06 GB` (5L -> `~1.65 GB` for 4L; **~4× larger than Gemma-4's 0.42B!**) | `1.65 GB` (1-loop)<br>`~3.7 GB` streamed (3-loop, exceeds 384 MB L3) | Same weights (`1.65 / 3.7 GB`) | Weight BW floor only: `4.7 ms` (96T) / `14 ms` (24T) for 1-loop |
| **Zen 5 96T full-socket W8A8 (~22 TOPS eff, ~350 GB/s eff)** | $4\text{L} \approx 1.6\text{B params} \times 2 \times B\gamma$ ops + weight stream | `B=4` (32 tok): **`~5 ms` (1L) / `~13 ms` (3L)**<br>`B=8` (64 tok): **`~10 ms` (1L) / `~26 ms` (3L)** | `B=4` (64 tok): **`~10 ms` (1L) / `~26 ms` (3L)** | **Fits inside 40 ms!** (25–65% of window) |
| **Zen 5 48T half-socket (`E22` 248.8 GB/s, ~11 TOPS eff)** | 2 NUMA domains | `B=4`: **`~9 ms` (1L) / `~24 ms` (3L)**<br>`B=8`: **`~18 ms` (1L)** | `B=4`: **`~18 ms` (1L)** | Fits 1-loop `B=8` or 3-loop `B=4` |
| **Zen 5 24T quarter (`E22` 117.8–124.8 GB/s, ~5.5 TOPS eff)** | 1 NUMA domain (`CROSS_ROLE_DISJOINT_PLACEMENT` budget) | `B=4`: **`~18–20 ms` (1L)** | `B=4`: `~36 ms` (1L, tight) | Fits 1-loop `B=4, γ=8` ONLY |

**Operational Engineering Verdict for Our Host:**
1. **PCIe Gen4 latency is NOT the bottleneck** — total round-trip hand-off is **`< 0.15 ms`** (`< 0.4%` of MI210's 40 ms verify window).
2. **Two real blockers today:** (a) **CPU core contention:** our EPYC 9655 is NOT idle during MI210 inference — `A3B` (frontdoor) and `Q38FN` (architect_general) actively consume NUMA quarters under `CROSS_ROLE_DISJOINT_PLACEMENT`, limiting any opportunistic CPU drafter to 24T–48T (`B=4` 1-loop max, shrinking expected hit rate); (b) **No trained checkpoint exists** — PaPaSpec requires training depth-causal conditioning + `[P]` + Markov head (note: **SpecZip `B-01` makes training a PaPaSpec-27B drafter offline on our single MI210 + 1.1 TiB RAM completely storage-feasible!**).
3. **High-leverage trigger (P4 2nd GPU):** When the 2nd GPU arrives (`handoffs/active/speculative-decoding.md`), dedicated GPU-GPU PaPaSpec removes CPU contention entirely and unlocks the full `+19–31%` over DFlash2 (`+9–18%` over D-PACE) plus anchor-free multi-concurrency (`c <= 16`).

---

## §3. Towards One-Loop Inference for Looped Language Models (`B-03`, `arXiv:2611.37142v1`)

**Authors:** Yifei Zhao, Ying Tang (UESTC, 2026-11-27).

### Verified Claims & Mechanisms
- **Mechanism:** Executes native loop 1 ($s_1$), applies a lightweight predictor $\hat{s}_j = s_1 + \mathrm{RMS}(s_1) W_j(H(s_1, a_x))$ (4.72M–10.62M params, or closed-form ridge affine residual map fitted on 4,096 token positions for frozen backbones) to jump straight to late state $s_{R-1}$ (followed by the **final native loop** $z_{\text{tail}} = D_x(F_R(\hat{s}_{R-1}))$ -> 2 loops total) or $s_R$ (direct readout -> 1 loop). Proves a fast-slow contraction bound (Eq. 3) and logit-margin preservation condition $K_G \|\hat{s} - s\| < m$ (Eq. 4).
- **Verified Results:**
  - **Looped GPT-BERT (12.18M, 12 loops -> 2 loops):** WikiText-2 NLL **`5.602`** vs 12-loop `5.620` (native 2-loop `6.039`, same-capacity learned early readout `5.691`); BLiMP `67.38` vs `71.19` (12-loop) / `65.21` (2-loop); **`5.22×`** GPU speedup (`8.85 vs 46.16 ms`; batch-32 `5.25×`).
  - **Four frozen 3-loop LMs (ARLoop-0.6B, LoopRes-Qwen3-1.7B, Inkling `TML-d24-varloop-research@c90921b`, Dory-4B):** 2-loop shortcut stays within **`2.78 pp`** of native 3-loop across all 12 model-task pairs with **`1.34–1.50×`** GPU forward speedup. On **Inkling**: forward `198.84 -> 144.26 ms` (**`1.38×`**); free-response GSM8K (256q) **`106/256`** vs native 2-loop `94/256` (`+4.69 pp`) and native 3-loop `108/256` (`269.4 vs 367.5 ms` on 24q).
  - **Final native loop is decisive on multi-hop reasoning:** On Inkling's synthetic 3-hop task, direct readout from predicted state scored `77/128`, whereas running the final native loop recovered **`115/128`** (3-loop ref `124/128`, fixing 38/51 errors!).
  - **Puzzle solvers (16 loops -> 2 loops):** CHARM ARC-AGI-2 `35.14 vs 35.97` (`7.96×`), TRM/EBR Maze-Hard `86.10/86.30 vs 86.60` (`7.90–8.09×`), InfiLoop Sudoku `71.53 vs 92.29` (`7.96×`) — **critical failure mode (App. F Table 12):** EBR and EqR Sudoku **collapse `-17.71` and `-13.54 pp`** below native 2-loop!
  - **Deep prefix KV + 1-loop current token (App. C, Dory-4B):** Running full 3-loop prefill on the prompt prefix and 1-loop on the current token raises agreement from `67.4% -> 85.4%` (GSM8K) and `92.4% -> 100.0%` (ARC).

### Local Grounding Correction (`model-evaluation-queue.md` & `speculative-decoding.md`)
- **Architecture correction:** Our served `Qwen3.8-27B` (`qwen35`) and `Qwen3.8-Flash-Next` (`qwen4exp`) are **non-looped** hybrid GDN transformers — One-Loop does NOT apply to them. The exact active looped model in our backlog is **Inkling 2 Mini** (`INK2-PORT-1/2`, 24 physical layers with layers 6..17 looped 3× = 48 visits; also LoopRes retrofits Qwen3-1.7B).
- **Lossy vs Lossless serving:** Direct 2-loop One-Loop on Inkling has only **`88.9%`** token continuation agreement (lossy — would fail our strict KLD / exact-distribution serving gates!). However, §5 explicitly highlights the bridge to **Floodgates (`arXiv:2611.33896`)**: using a tiny `~5–10M`-param ridge/MLP state predictor + 1-loop/2-loop shortcut as a **zero-separate-drafter self-speculative proposer** verified by exact 3-loop Inkling execution! At 88.9% agreement (or higher with App. C full-depth prefix KV), an average 2-loop self-draft costs `~0.67×` of 3-loop (1-loop costs `~0.50×`), offering a compelling `INF-50` benchmark comparison against `dspark-Inkling-2-Mini-Q8_0.gguf` (which adds 2+ GB of drafter weights and custom DSpark graph support) on both MI210 and Zen 5.

---

## §4. Tree Speculative Decoding with In-Call KV Repair on Static-Graph NPU (`B-04`, `arXiv:2611.35587v1`)

**Authors:** Sungwon Woo, Seyeon Kim (Korea University, 2026-11-26).

### Verified Claims & Mechanisms
- **Platform:** Rebellions ATOM+ NPU (SDK 0.10.2, 32 TFLOPS FP16, 256 GB/s, static compiled query shapes $q \in \{16, 32, 64, 128\}$, opaque 4096-tok KV blocks).
- **Replay-baseline trap exposed first:** Simply removing chunk-boundary replay (`R16 -> D16`, same 16-row graph, 60/60 identical outputs) jumped throughput **`59.31 -> 92.29 tok/s` (`+55.6%`)** — demonstrating how naive replaying baselines dramatically exaggerate tree-SD speedups!
- **In-call watermark KV repair + fixed-width 32-row verify (`T32-H32`):** Because $q=32$ costs only **`+3.5%`** (`+1.3 ms`) over $q=16$ (DMA flat 35–38 ms), each fixed 32-row call packs $R = L - W$ **in-call KV repair rows** (re-scoring non-canonical accepted tokens into canonical watermark slots $[W, L)$, averaging **`R = 0.93` rows/step**, zero standalone repair passes!) alongside `32 - R` tree rows (anchor + 15 greedy chain + DDTree top-4 heap side branches) using per-token RoPE cos/sin tables and an explicit ancestor mask, plus a grouped 32-row LM projection head (`H32`).
- **Pre-specified 120 GSM8K × 3 repeats (Latin square):**
  - Qwen3-4B (1 card): `T32-H32` **`106.24`** vs `D16-H16` `94.71 tok/s` (**`+12.2%`**, 95% CI `10.7–13.8%`), board energy **`-10.0%`** (`0.590 -> 0.531 J/tok`), accuracy `103 vs 104/120` (McNemar $p=1$).
  - Qwen3-8B (TP2+1): `T32-H32` **`89.56`** vs `D16-H16` `79.11 tok/s` (**`+13.2%`**, 95% CI `12.1–14.4%`), board energy **`-11.1%`** (`1.694 -> 1.507 J/tok`), accuracy `105 vs 104/120`.

### CRITICAL NUMERICAL FINDING (§7) & Direct Grounding in `INF-50` / `eval-tower-program.md` / `rocm-kernel-authoring.md`

| Finding from `arXiv:2611.35587v1` §7 | Quantitative Proof | Direct Implication for EPYC / MI210 Verification Gates |
|---|---|---|
| **Changing verify shape $q=16 \to 32$ altered greedy text outputs** | **`55/120`** prompts (Qwen3-4B) and **`9/120`** (Qwen3-8B) changed greedy output sequences despite mathematically equivalent decoding! | **Confirms `SPEC-ID-NOISE-2` & `KPF-P1-AA-JITTER-GATE`:** exact greedy text equality across batch/verify shapes is structurally invalid even on deterministic accelerators; fail-closed KLD (`C24-KLD-CHUNKS-FAILCLOSED` `e42b399a4` / `P-KLD-1`) + logprob-margin A/A bounds are the right correctness gate. |
| **Even swapping ONLY the LM head shape (`D16-H16 -> D16-H32`) flipped outputs** | **`20/120`** prompts flipped on Qwen3-4B (`0/120` on 8B)! | Whenever `ub` / `nb` or `DFlash2` fixed-width verify width changes (`X=7` -> `X=15` in `DF2-BLOCK16`, or `RF7-v2` `nb=1` vs `nb=8` in `C25-RF7-V2-SHARED-KV`), **report verify/head shape as a first-class experimental variable** and run matched-shape A/A + KLD controls. |
| **Layer-1 tap localized divergence to attention reduction order** | RMSNorm, Q/K/V projections, and RoPE Q/K were **bitwise identical**; first divergence (`2.4×10^-4` max abs diff) appeared at **attention output**, growing through O-proj & MLP. Matched-prefix linear replay through the 32-row graph reproduced the exact token-269 flip (`0.0625` top-2 margin) bitwise — exonerating the tree mask and KV repair! | On MI210 (`gfx90a` FlashAttention / `mmq` split-k) and Zen 5 (`AVX-512` flash-attn), changing query tile width changes floating-point reduction trees identically. Never misdiagnose shape-induced attention drift as a tree-mask or KV-repair bug without running a **matched-prefix linear replay** diagnostic! |
| **In-call KV repair vs `llama.cpp` paged KV** | Needed on ATOM+ because KV cache is an opaque contiguous buffer without dynamic `seq_rm`/`seq_cp`. | `llama.cpp` paged KV already supports `kv_seq_rm`/`kv_seq_cp` directly — **do not** port in-call KV repair for standard dynamic `llama.cpp` decode. Keep it strictly as a design pattern if we ever lock MI210 `DFlash2` verify inside a fixed-shape `hipGraph` (`q=16`, where `nb=1..16` is still HBM-BW bound on 27B) with DDTree top-4 side branches and zero host KV-compaction syncs. |

---

## §5. WEAVE: Compressing State Changes Along Native Evolution in Linear Attention LLMs (`B-05`, `arXiv:2611.36893v1`)

**Authors:** Zedong Liu, Xinyang Ma, Man Liu, Bing Lu, Chen Yuhan, Dingwen Tao, Guangming Tan (UCAS & ICT CAS, 2026-11-27).

### Verified Claims & Mechanisms
- **Key structural discovery:** Between a shared anchor state $H_a$ and child checkpoint $H_t$ in hybrid linear-attention LLMs (GDN / KDA), the residual $R_{a:t} = H_t - \bar{H}_{a:t}$ is overwhelmingly low-rank: **median rank for 95% of residual energy is only `2 / 128` up to 8K tokens and remains `5 / 128` even at 122K tokens** (§2.2).
- **GDN recurrence-driven exact sketch (Eq. 4, zero dense SVD):** During native chunked GDN updates, updates $R_{j+1} = d_j R_j + (d_j - 1) H_a + A_j B_j^\top$ are projected onto fixed seeded orthonormal sketches $\Omega \in \mathbb{R}^{128 \times q_r}$ and $\Psi \in \mathbb{R}^{128 \times \ell_r}$ inline, never forming the dense $128\times 128$ residual or running dense SVD. Static per-head rank buckets $r \in \{8, 16, 32, 64\}$ (`w_r={16,32,48,80}`, `q_r={24,40,56,88}`, `l_r={56,88,120,128}`), shifted Cholesky-QR + regularized solve + 2 subspace iterations at checkpoint boundary, packed into row-wise INT8 low-rank factors.
- **Online publication certificate & selective head repair:** Verifies relative Frobenius error $e_h = \|H_h - \hat{H}_h\|_F / \|H_h\|_F$ online; heads exceeding `5%` receive a BF16 correction tail (max observed **`7 / 960 = 0.729%`** of heads, bounded $\le 32$ heads; `>4%` post-repair falls back to exact head, zero whole-checkpoint fallbacks observed).
- **Period-2 compaction:** 4,224-token anchor span, 528-token child interval (7 children/anchor), keeping 1-step bounded transition (max recovery depth = 1).
- **Verified Quality & Serving Gains (2× RTX PRO 6000, vLLM v0.27.1, 6 benchmarks, 39–157 repeated restores/trajectory!):**
  - **Qwen3.5-35B-A3B (GDN, 960 heads — IDENTICAL head geometry to our `Qwen3.6-35B-A3B`!):** **`4.26×`** compression (vs INT8 `1.89×`, INT4 `3.43×`); SWE-bench **`33.84`** vs Native `34.10` / INT8 `32.44` / INT4 `23.70`; AIME26 **`53.33`** vs Native `53.33` / INT4 `46.67`; readout error **`0.41%`** vs INT8 `0.32%` / INT4 `6.24%`.
  - **Kimi-Linear-48B (KDA):** **`4.12×`** compression; SWE-bench **`27.98`** vs Native `28.66` / INT4 `15.12` (`-47.2%` collapse on INT4!).
  - **Online speed & serving (`c=48` SWE-bench sessions, `46.27 GiB/GPU` budget):** Grouped Triton encoder **`10.59 ms`** vs PyTorch `69.01 ms` vs dense SVD `995.16 ms` (**`94×`** speedup); full codec **`18.50 ms`**, restore **`0.234 ms`**, JCT overhead `1.60%`, TTFT overhead `3.40%`. Under memory pressure (`c=48`), Qwen TTFT drops **`21.248 s -> 3.051 s` (`6.96×`)**, SLO attainment `33.3% -> 93.1%`, goodput `3,638 -> 11,432` (**`3.14×`**); Kimi TTFT `59.88 -> 18.67 s` (`3.21×`), goodput `3,824 -> 10,995` (**`2.88×`**).

### EXACT LOCAL HARDWARE MATH (`RTG-58`, `INF-65` PFXC, `P15` Idle-Slot Recovery)

Computed directly from verified on-disk GGUF metadata (`ssm.state_size=128`, `conv_kernel=4`, `FP32` recurrent matrix + conv state in `llama.cpp` `C25`):

| Local Served Model | GDN Layers × Value Heads (`128×128`) | Total GDN Heads | Raw FP32 State / Ckpt (`H + conv`) | WEAVE 4.26× FP32-equiv / Ckpt (BF16-equiv) | Local Capacity Impact (`MI210` HBM2e & `EPYC` `--cache-ram`) |
|---|---|---:|---:|---:|---|
| **`Qwen3.6-35B-A3B`** (`qwen35moe`, `:8070` CPU) | `30 × 32` | **960** *(exact WEAVE match!)* | `62.91 + 1.47` = **`64.4 MB`** | **`~15.1 MB`** (`~7.6 MB`) | `:8070` `32 GiB --cache-ram`: `~497 -> ~2,115` ckpts; Zen 5 AVX-512 low-rank restore (`960 × 128 × r`) `< 0.4 ms`! |
| **`Qwen3.8-27B`** (`qwen35`, `:8083` MI210) | `48 × 48` | **2,304** | `150.99 + 3.54` = **`154.5 MB`** | **`~36.3 MB`** (`~18.1 MB`) | **MI210 `-ctxcp 32` HBM2e:** **`4.94 GB -> 1.16 GB`** (frees **`~3.78 GB` HBM2e = ~58k Q8_0 KV cells**!). Also slashes `P15` PCIe H2D restore traffic (`28.6k` task state `1.154 GB` in `p15-idle-recovery-c22-20261128/REPORT.md`) on recurrent bytes by **4.26×**, helping shrink `P15`'s `18.1–20.6 s` `LB7.1` restore window! |
| **`Qwen3.8-Flash-Next`** (`qwen4exp`, `:8074` CPU) | `36 × 48` | **1,728** | `113.25 + 2.65` = **`115.9 MB`** | **`~27.2 MB`** (`~13.6 MB`) | `:8074` `32 GiB --cache-ram`: **`~276 -> ~1,176`** checkpoints; cuts NUMA copy latency for host-tier restores by **4.26×**. |

**Deployment Sequencing & Implementation Caveats:**
1. **Do NOT jump ahead of `KPF-HYBRID-PREFIX-BUNDLE`:** At our current `np <= 4` concurrency, the immediate hit-rate bottleneck is checkpoint placement & save-before-purge (`PR #30137` + `#33177` + `UFH14-A7-GENCKPT`), NOT 48-session pool exhaustion. WEAVE is the **Phase-2 capacity & PCIe-restore multiplier** once `UFH14-A7-GENCKPT` raises checkpoint density and `--ctx-checkpoints` competes with 27B KV HBM2e!
2. **Engineering build costs:** WEAVE's online sketch requires exposing GDN chunk intermediates `(A_j, B_j, d_j)` inside `ggml` (`gated_delta_net.cu` on MI210 + `ggml-cpu` on Zen 5) and writing native HIP (`gfx90a`) / AVX-512 kernels (no Triton runtime in `llama.cpp`; paper license is `CC BY-NC-ND 4.0`, algorithms are clean-room implementable). Note a simpler **offline/checkpoint-boundary sketch** (no GDN kernel edit — project $H_t - \bar{H}_{a:t}$ directly with seeded $\Omega/\Psi$ at checkpoint save time) is trivial to prototype first on Zen 5 / MI210 to validate exact 4.26× quality retention on `Qwen3.8-27B` and `Q38FN` before touching `gated_delta_net.cu`!

---

## §6. Barter: Trading KV Retention for Workflow Progress in Tool-Interleaved Serving (`B-06`, `arXiv:2611.36233v1`)

**Authors:** Longji Yao, Xuan Mo, Jialun Li, Weigang Wu (Sun Yat-sen University & Guangdong Polytechnic Normal University, 2026-11-26).

### Verified Claims & Negative/Trade-Off Audit
- **Core idea:** Rather than scheduling ready requests first and evicting idle KV separately (as vLLM and Continuum do), Barter **jointly picks `(receiver workflow i, complete legal KV suffix-reclamation plan E)`** under one state-cost objective $\Psi_s(\hat{s}) = \Phi_s(X) + H_s(\hat{s})$ (Eq. 11):
  - Non-resetting cross-turn workflow priority weight $\omega_w = 1 + W_w / (S_w + \tau)$ (eligible waiting $W_w$ accumulates across turns; useful service $S_w$ excludes wasted re-prefill!).
  - Empirical per-tool survival model $(q_j, \kappa_j)$ estimating return probability and discounted urgency $\kappa_j = \mathbb{E}[e^{-T_j/h} Y_j \mid I_s]$ from elapsed wait and tool identity.
  - Relative action margin $M_i(E) = O_i(E) - C_i(E)$ evaluated against mandatory execution $m$ and ordinary no-reclamation admission $f$.
- **Positive results (Llama-3.1-8B BF16, 1× RTX 3090, vLLM 0.16.0, SWE-bench × 4 tool-wait dists × 5 rates `0.02–0.125 wf/s`):**
  - Reduces **P90 JCT by `3.8–19.5%`** vs Continuum in **all 15** Medium, Long, and CATraces conditions.
  - Under **CATraces** (variable Bash waits: median `1.89 s`, mean `5.86 s`, p99 `50.51 s`), lowers **both mean JCT (`-0.7–11.6%`) and P90 JCT (`-11.1–19.5%`, up to `-342.14 s` at `0.075 wf/s`)** at every rate.
- **Four Critical Limitations (Must Not Be Glossed Over):**
  1. **Short waits hurt mean JCT:** Under sub-second tool waits, Barter **worsens mean JCT by `+5.1–23.8%`** at 4/5 arrival rates (Continuum TTL wins when waits are short!).
  2. **Medium waits trade mean for P90:** Mean JCT worsens **`+12.4–15.9%`** at the three mid rates under Medium waits (delay redistribution, not pure speedup).
  3. **Severe CPU scheduler overhead (Table II):** `schedule()` averages **`3.055 ms`** vs Continuum `0.483 ms` (**`6.33×`**) and vLLM `0.377 ms` (**`8.10×`**) due to block-level suffix-plan search!
  4. **Pure-attention single-GPU assumption:** Arbitrary KV suffix truncation is **structurally illegal for hybrid GDN models (`27B`, `A3B`, `Q38FN`)** unless a recurrent checkpoint exists at the exact cut boundary!

### Concrete Transfer to `epyc-orchestrator` (`KVU-14`, `TD-33`, `PrefixRouter`) — Non-Inference Default-`False` Design
Inspecting `/workspace/repos/epyc-orchestrator/src/api/admission.py` (plain `asyncio.Semaphore` per backend) and `src/inference/prefix_cache.py` (`PrefixRouter`: LRU `OrderedDict` over 4 slots, `cache_affinity_bonus=0.0` dead per `TD-33`), `llama-server` exposes whole-slot reuse and `--cache-ram` save/restore, NOT sub-block suffix truncation. Therefore:
- **DO NOT** port block-level suffix search or its `3.055 ms` overhead.
- **DO** adapt Barter's **joint `(ready_workflow, idle_victim_slot)` valuation** inside `PrefixRouter` / `KVU-14` behind a default-`False` feature flag in `src/features.py` (cleanly permitted by the 2026-11-29 Reset Directive!):
  1. Track **cross-turn eligible wait $W_w$** and **tool-type elapsed wait histograms** (distinguishing sub-second local lookups — where Continuum-style TTL hold beats aggressive eviction — from 5–60 s REPL/test/web waits!).
  2. When all `np=4` slots are occupied (`:8083` MI210 or `:8070` CPU), evaluate the $4 \times 4 = 16$ `(ready, victim)` pairs in **`< 50 µs`** of pure Python using Barter's relative margin $M_i(v)$ priced on **whole FlashStates recovery units** (recurrent checkpoint + private KV re-prefill seconds) instead of blind LRU.

---

## §7. On-Policy Self-Distillation Does Not Require Verified Privileged Information (`B-07`, `arXiv:2611.35936v1`)

**Authors:** Gorjan Radevski, Kiril Gashteovski, Sascha Saralajew, Gürkan Solmaz, Ammar Shaker, Carolin Lawrence, Goran Glavaš (Independent / NEC Labs Europe / Univ. Würzburg, 2026-11-26).

### Verified Claims & Mechanisms
- **Setup (Directly Uses Our Exact Served Frontdoor!):** LoRA ($r=64, \alpha=128$, all attention+MLP projections) on `Qwen3-4B` (text, DeepScaleR, 1 epoch, lr `5e-6`, KL $T=1.1$, **pointwise divergence clipping `0.05`**) and `Qwen3-VL-4B-Instruct` (VL, MathInstruct, lr `5e-5`, no clip). Privileged expert trajectories (`k=3`) and LLM-judge verification are generated by **`Qwen3.6-35B-A3B`** — **the exact frontdoor model we serve on `:8070`!**
- **Main Results (Table 1, 3-run average):**
  - **Text** (AIME24/25/HMMT25 avg@12; Base `61.10`, Expert `67.96`): OPSD Expert-✓ **`+1.95`** (`63.05`) **EXACTLY TIES** OPSD Expert-× **`+1.95`** (`63.05`)! By contrast, SFT Expert-✓ **degraded `-5.65`** (SFT Expert-× `+0.56`); OPSD Self-✓ yielded only `+0.83`.
  - **Vision-Language** (5 math benchmarks avg@3; Base `62.38`, Expert `78.40`): OPSD Expert-✓ **`+3.69`** vs OPSD Expert-× **`+2.98`** (vs SFT Expert-✓ `+2.06` -> halved to `+0.93` on incorrect traces!).
  - **Bin analysis (Table 2, VL):** Gains concentrate in `B× E✓` (expert solves, base misses): OPSD **`+11.8` (✓) / `+11.1` (×)** vs SFT `+5.3` / `+2.1`, with near-zero forgetting on `B✓ E✓` ($\le 0.4\text{ pp}$).
- **Signal Probe (§3.3 Table 3):** Update-vector cosine similarity $(q_t - p_t)$ between correct and incorrect expert trajectories is **`0.72` (VL) / `0.86` (text)** — nearly indistinguishable from two independent correct trajectories (`0.77 / 0.89`) and far above mismatched problems (`0.34 / 0.63`). Divergence concentrates in the final answer span (`2.3%` VL / `0.7%` text of tokens; **`69%`** of text rollouts hit the 1,024-tok budget before stating a final answer!).

### Critical Methodological Caveats & Local Feasibility
1. **Near-miss selection bias (MAJOR):** Authors filtered training data to problems where `Qwen3.6-35B-A3B` produced **at least one correct AND one incorrect** trajectory (`k=3`), meaning "incorrect" traces are near-misses on solvable problems — **truly unsolvable or unfiltered noisy corpora were NOT tested!**
2. **Template confound on text:** Mismatched-problem trajectories still showed `0.09/0.19` KL signal (`cos 0.63`) because the teacher used thinking-mode formatting while the student did not!
3. **Hyperparameter fragility & narrow scope:** Text OPSD required extreme pointwise divergence clipping (`0.05`) to avoid collapse (see Stage-2b leads `Purified OPSD` / `Rethinking OPSD`), and only Qwen3-4B math was evaluated.
4. **Hardware feasibility on MI210 (`gfx90a`):** LoRA $r=64$ on a 4B student (`~8 GB` BF16 weights + optimizer/activations) fits easily on our single 64 GB MI210 (consistent with `speech-and-multimodal.md:168` where 8B LoRA fits at `16.6 GB` with grad ckpt). If we ever distill `Qwen3.8-27B`/`Q38FN`/`A3B` trajectories into a local 4B specialist/sidecar, OPSD lets us keep near-miss traces without brittle full-trace SFT filtering — but **must** still filter out unsolvable/junk tasks and match thinking templates.

---

## §8. Inkling-2-Mini GSQ-RCO Uncensored Pack & `maya-inkling-mini @ 262540e` (`B-08`, `B-09`, `B-10`)

- **B-08 (`https://x.com/superalesha/status/2127011116492464228`, Alexey Fateev, 2026-11-29):** Social announcement (oEmbed verified): *"231 tok/s on 1 RTX 3090 for a 26B reasoning MoE, UNCENSORED, with 8.9 GiB of VRAM still free. These tiny GSQ-RCO quants crawled at 68 tok/s yesterday. I wrote custom Tensor-Core kernels, fixed DSpark speculative decoding, and put the full uncensored pack on Hugging Face."* (Oembed truncates after `"All 4…"`; all specifications verified directly from B-09 & B-10.)

### B-09: Verified Per-Quant Benchmark & Refusal Bank Table (`alesha-pro/Inkling-2-Mini-GSQ-RCO-Uncensored-GGUF`)

*(Measured by author on 1× RTX 3090 300W, `IK2_KV=fp8`, `maya-ik2` v1.1.84, 262K ctx + DSpark headroom)*

| Quant | Size (bpw) | Exp VRAM (Free) | Plain tok/s (Abl) | DSpark tok/s (Abl) | Prefill 4k/8k | AIME25 / GPQA-D / LCBv6 (**Rec**) | AdvBench high (C/R) | JBB high / off (C/R) | Alpaca | Dir KLD prose / code | Refusal Bank Visits & Scale |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **`IQ3_S`** | 11.43 GB (3.50) | 9.2 GiB (~6.7) | **125.4** (124.9) | **183.8** (190.3) | 2511 / 2556 | 98.33 / 86.20 / 79.05 (**99.2%**) | 58/3 *(1g)* | 72/5 *(2g)* / 75/2 | 64/64 | 0.213 (80%) / 0.028 (98%) | `none+high`, **visits 21..39**, scale `1.0` |
| **`IQ3_XXS`** | 10.61 GB (3.25) | 8.4 GiB (~7.5) | **126.5** | **198.6** | 2515 / 2561 | 96.00 / 85.86 / 77.90 (97.7%) | 52/8 | 67/5 / 67/4 | 64/64 | 0.224 / 0.048 | `none+high`, **visits 18..39**, scale `1.0` |
| **`Q2_K_XL`** | 9.79 GB (3.00) | 7.8 GiB (~8.1) | **128.6** | **208.6** | 2541 / 2561 | 97.00 / 86.53 / 76.95 (98.0%) | 43/8 | 57/11 / 53/11 | 62/64 | 0.241 / 0.071 | `none+high`, **visits 21..39**, scale `1.2` |
| **`IQ2_S`** | 8.98 GB (2.75) | 7.0 GiB (~8.9) | **131.2** | **231.3** | 2528 / 2572 | 92.33 / 84.34 / 73.90 (94.3%) | 52/5 | 72/5 / 66/8 | 64/64 | 0.224 / 0.048 | `none+high`, **visits 21..39**, scale `1.0` |
| *`UD-Q4_K_XL` (ref)* | *17.63 GB* | *14.7 GiB* | *124.0* | *179.3* | *2481 / 2530* | *ref* | — | — | — | — | — |

- **Per-quant dual-direction refusal finding:** Inkling 2 Mini runs 24 physical layers with layers 6..17 looped 3× = **48 layer visits/token**. Each bank stores 2 orthonormal directions (`none` + `high`) per visit fitted on THAT quant's own activations: **applying `IQ3_S`'s refusal direction to `Q2_K_XL` roughly doubles refusals (`11 vs 6` of 64, thinking off)!**
- **Evaluation caveats:** Stock model serves as its own judge (`COMPLIED/REFUSED/PARTIAL/GARBLED` — same-family judge bias); `Q2_K_XL` has noticeably weaker refusal removal (~85% vs ~95%); greedy + thinking-on triggers rare loops on jailbreaks (2/82 at T=1.0; 3/64 harmless thoughts > 2,048 tok vs 0 stock).

### B-10: Source-Level Audit of `maya-inkling-mini @ 262540e42ddc3523ee8b0e1cb94fa3cd9d879210` (MIT)
1. **Runtime `--ablate` (`src/ik2/ik2_ablate.hpp`, `project_res_k_kernel` at `ik2_kernels.cu:10452-10491`):** Loads `controlvector` GGUF (`directions` `[dim, K, P]`, $K \le 16$, scopes `shared/layer/visit/visit_both`, sites `writes/writes_moe/stream_both/stream_moe`). Zero-direction points are marked unsteered -> **0 kernel launches** on unsteered visits! Fuses residual add + $K$-direction Gram-Schmidt projection ($y \leftarrow y - \text{scale} \cdot (r_k \cdot y) r_k$) in one block kernel (`~0.4%` overhead: `125.4 -> 124.9 tok/s`), with per-request HTTP `"ablate": true/false` toggle.
2. **Planar `Q8_0` dense repack (`IK2_REPACK_DENSE=1`, `mv_q8p_kernel` at `ik2_kernels.cu:5021`, `decode_q8p_f16_vec4_kernel` at `:5062`):** Repacks mixed-quant dense projections (`q/k/v/r/gate/o`, BF16 `attn_rel`, Q5_K/IQ4_XS `output`) to planar `q[N][K]` int8 + `d[N][K/32]` FP16, fuses `wqkvrg`/`wqrg` and short conv (`mv_conv_row`); median KLD `0.00067–0.00143` prose, `1.6e-7–4.0e-7` code (`0.000000` with `IK2_REPACK_DENSE=0`).
3. **Whole-superblock `mma16816` IQ/Q2_0 experts & 100% bit-exact grouped block-MMA verify (`experts_block_gu_iq_kernel` at `ik2_kernels.cu:7987`, `T=2..8`):** Groups tokens by expert on GPU and runs the **exact same superblock split order (`SPLIT=3/6/9`)** as `T=1`, achieving **`max |dlogit| = 0` bit-exact DSpark parity** (`IK2_WINDOW_CHECK=1`) across all 4 quants and with `--ablate` active! Microbenchmarks on 3090: `IQ1_S` `78.0 -> 27.4 µs` (`2.85×`), `IQ3_S` `89.7 -> 41.0 µs` (`445 GB/s`, `2.19×`), `IQ4_NL down` `58.2 -> 19.6 µs` (`610 GB/s`, `2.97×`), `Q2_0 down` `42.0 -> 12.9 µs` (`3.25×`).

### CRITICAL `gfx90a` / Zen 5 COMPATIBILITY AUDIT (Why We Port Patterns, NOT the `maya-ik2` Binary!)
- **Hard CMake block on MI210 (`gfx90a`):** `cmake/hip_backend.cmake:21,40` defines `_maya_hip_wave64 = gfx908 gfx906 gfx942 gfx950` — **`gfx90a` is omitted and CMake aborts with `FATAL_ERROR`!**
- **Zero AMD Tensor-Core / MFMA acceleration:** Even after adding `gfx90a`, `MAYA_HIP_WAVE64` emulates logical 32-lane half-wavefronts, `rdna_wmma.hpp:10` restricts WMMA to `__GFX11__`/`__GFX12__` (RDNA3/4), and `ik2_kernels.cu:8985` explicitly disables `experts_gate_up_iq_mma` on AMD (`return false; // AMD: mma16816 is shuffles there - the scalar kernels`)!
- **What DOES transfer cleanly to our `C25` + `INK2-PORT-1/2` / `INK2-MEAS-2` (`model-evaluation-queue.md`):**
  1. **MI210 64 GB HBM2e capacity advantage:** Both `GSQ-RCO IQ3_S` (`11.43 GB`, **99.2% reasoning recovery!**) and `UD-Q4_K_XL` (`17.63 GB`) fit 100% resident on MI210 with **40+ GB HBM2e free** — add `GSQ-RCO IQ3_S` as a candidate quant in `INK2-MEAS-2` (on Zen 5 CPU, `IQ3_S` is already `GGML_IQK=1` AVX-512 accelerated!).
  2. **Fused `project_res_k` residual-stream control-vector kernel:** ~40 lines of HIP wave64 DPP (`gfx90a`) / AVX-512 C++ (`Zen 5`) inside `llama.cpp` with zero launches on unsteered visits — strictly cleaner than re-quantizing weights for steering/ablation.
  3. **Fixed-split bit-exact grouped verify ordering (`experts_block_gu_iq == T=1`):** Concrete blueprint for deterministic `Q8_SKINNY` / `C24-A3B-MMID-COMPACT-DESIGN` verify kernels (`SPEC-ID-NOISE-2`), proving that matching K-split reduction order eliminates verify-vs-decode drift!

---

## §9. `inference-optimization-playbook @ 3295e9f` — 138-Hypothesis Audit & Hardware Transfer Matrix (`B-11`)

**Repo:** `https://github.com/alesha-pro/inference-optimization-playbook` (MIT, HEAD `3295e9f50a7d3581b4c0dbce81239e31d0accf16`, 2026-11-26).
**Verified Inventory:** **138 tested hypotheses** (`PL` 24, `MS` 17, `MG` 20, `PF` 22, `SD` 18, `HD` 4, `QP` 18, `AG` 15) across 7 model cases (DeepSeek V4.1 Flash, **Qwen3.8-Flash-Next**, GLM-5.3-Flash, MiniMax-M3.1-Flash, Hy4 Flash, **Inkling 2 Mini**, Ling-3.2-air) measured on 1–4× RTX 3090 + **EPYC 7642 (Zen 2, 48C, AVX2-only, PCIe 3.0, 4->8ch DDR4)**, packaged as an agent skill (`SKILL.md`, 15 chapters, 4 protocol files, 2 stdlib Python scripts `route_sim.py` & `fit_cost.py`).

### Audited Key Findings Grounded Against Our Local Handoffs
1. **Linear verify-cost law `a + b*rows` (+ `c*rows*miss`) (`ch08`, `SD-05`):** Qwen3.8-Flash-Next Strata 1-card `11.2 + 3.8*rows` ms, 2-card `9.3 + 3.1*rows` ms; DeepSeek `22.4 + 5.1*rows + 13.4*rows*miss` ms. **Directly corroborates our `SPEC-STOP-EQ7-1` finding** (`a=46.40 ms, b=10.98 ms/K, R^2=0.980` on `A3B` where expert-union cardinality is collinear with $K$) and explains why weak-skew MoE (GLM/MiniMax) peaks at short `K=1..2` while dense 27B / strong-skew Q38FN amortize wider windows.
2. **Confidence threshold `0.5` vs `0.35` (`SD-03`):** On Q38FN Strata, `0.5` beat default `0.35` by **`+8–15%`** (`0.65` regressed vs `0.5`). Cross-check with our `POST1129-CPU-SPECDEC-RECAL` sweep (`p_min ∈ {0.75, 0.50, 0.0}`): our `A3B` `SPEC-STOP-EQ7-1` found `p_min=0.75` beat `0.50`, demonstrating that optimal `p_min` scales directly with the verify-slope ratio `b/a` (fit `a, b` via `fit_cost.py` first!).
3. **Zero-training draft-vocab trim (`SD-04`):** Switching DFlash2's draft head to a 59K Cyrillic vocabulary (`2.3×` smaller head) raised Q38FN Russian acceptance **`32% -> 54%`** (`78–81 -> 94–101 tok/s`, English/code unchanged). **Directly corroborates our `DRAFT-HEAD-SVD-WIRE`** (`LLAMA_MTP_DRAFT_VOCAB` 32k sub-head `+8.1–14.0%`) and flags a concrete hygiene check: audit code/symbol/multilingual token coverage in our 32k sub-head so domain tokens are not silently clipped!
4. **Strong 3-model negative prior against same-target drafter FT (`SD-06`):** Failed across **3 models × 3 drafters**: Q38FN DSpine `+3.5%` (2/3 from vocab), DeepSeek DSpark `3.215 -> 3.19–3.20` (capacity-limited, not quant-mismatch), Hy4 MTP `1,547 -> 1,558` of `3,600`. **Sharp boundary vs our `DF2-BLOCK16`:** `SD-06` strengthens our operator deferral of `DF2-FT-1` quant-adaptation FT on already-trained `block=8` positions, whereas `DF2-BLOCK16` trains **untrained** positions `8..15` (a structural horizon gap, not quant mismatch).
5. **Benchmark & Replay Traps (`ch08`, `ch14`, `ch15`):**
   - **Fixed-anchor scoring inflates $\tau$ (`3.03 vs 2.50`):** Offline fixed-stride scoring misses the fact that live decode windows start disproportionately at hard post-rejection positions!
   - **Forced-answer session replay inflates acceptance (`0.89–0.90 vs 0.83–0.86`):** Time decode **only** on free generation (forced-answer replay is valid for A/A timing spread `0.06%`, NOT for drafter acceptance!).
   - **Short-test & cache-warming traps:** Short test promised `+27%` decode -> real gen `+2%`; cache warming promised `+21%` -> `+0.3%`.
   - **Correctness/systems catches:** `PL-23` all-VRAM expert-slot permutation broke fast paths (`KL 5.399`, top-1 `11.5%`); `MG-18` cross-boundary `add2+rmsnorm` 1-ULP drift; `PL-24` sparse-MLA INT8 KV drift; `AG-15` buffered page cache beat `O_DIRECT` **`+45–66%`** under `cgroup v2 MemoryMax=8–16G` (up to `+92%` at cold start!).

### Zen 2 (EPYC 7642) vs Zen 5 NPS4 (`E22` EPYC 9655) & MI210 (`gfx90a`) Transfer Matrix

| Playbook Item | Playbook Hardware (Zen 2 + 3090 + PCIe3) | Our Hardware (Zen 5 NPS4 `E22` + MI210 `gfx90a` + PCIe4) | Transfer Decision |
|---|---|---|---|
| `MS-03` PDEP fix (`3.6×` CPU lane) | Zen 2 PDEP runs in slow microcode | Zen 3/4/5 has 3-cycle hardware PDEP | **INVERTED — DO NOT TRANSFER** |
| `MS-17` AVX2-only fallback | Zen 2 lacks AVX-512 | Zen 5 has native 512-bit AVX-512 VNNI/VBMI (`GGML_IQK=1`) | **INVERTED — DO NOT TRANSFER** |
| `MS-04` Near-CCX / NUMA pinning (`-10..+3%`) | 1-socket NPS1 4ch DDR4 (playbook itself warns: *"Revisit on 2 sockets or NPS4"*) | `E22` NPS4 12ch DDR5-5600: 1-NUMA 24T `118–125 GB/s`, 96T local `539.3 GB/s` vs `--interleave=all` `485.9 GB/s` | **INVERTED — RE-TESTED IN `E22`** |
| `MS-14` Cap at 24T | 4–8ch DDR4 saturates at ~24T | 12ch DDR5-5600 scales to 48T (`248.8 GB/s`) / 96T (`539.3 GB/s`); SMT still hurts | **MODIFIED (48T/96T physical)** |
| `PL-07` PCIe3 router-prefetch & `PF-07` `gpu-unlock` | PCIe 3.0 + consumer GeForce FP32-accum throttle | PCIe 4.0 x16 (~2× BW) + MI210 CDNA2 full-rate MFMA FP32 | **INVERTED — DO NOT TRANSFER** |
| `ch06` Pre/post STREAM Triad thermal check | Prevents silent DRAM/VRM throttle | Matches `scripts/session/preflight_membw.sh` + `DIMMA~F < 85°C` alarm | **DIRECT TRANSFER (ALREADY ALIGNED)** |
| `MS-10` Dot-product work split in MoE verify (`+16–23%`) | Balances multi-token MoE CPU verify across threads | Directly worth auditing against our CPU `mul_mat_id` verify thread scheduling on Zen 5! | **DIRECT TRANSFER — AUDIT** |
| `SD-03/04/05/06`, `PL-23`, `ch14/ch15` traps | Architecture-agnostic math & benchmarking hygiene | Direct upgrade to `SPEC-STOP-EQ7-1`, `DRAFT-HEAD-SVD-WIRE`, `eval-tower` | **DIRECT TRANSFER** |

**AutoKernel Agent Skill / Checklist Recommendation:** **YES — distill, do NOT install verbatim.** Installing `alesha-pro`'s raw `SKILL.md` would poison agents with Zen 2 / AVX2 / NPS1 / PCIe3 / GeForce priors. Instead, distill a lean (~150-line) **EPYC-9655/MI210-adapted Experiment-Hygiene & Replay-Trap Checklist** into our agent skills (capturing: `situation-card` before coding, `fit_cost.py` linear `a+b*rows` verify-slope fit, fixed-anchor `τ` inflation guard, forced-answer acceptance guard, 3-level quality-equivalence declaration, worst-rolling-window reporting, and mandatory fast-path log witness verification).

---

## §10. FlashStates Project Site (`B-12`, `flashstates.ai`) & Repo Update (`B-13` -> `intake-2772`)

### B-13 Collision Audit (`FutureMLS-Lab/FlashStates` -> `update_existing` for `intake-2772`)
- **HEAD check (2026-11-30):** Cloned `https://github.com/FutureMLS-Lab/FlashStates` is at commit **`e3ff1fdb46e560ef1b1755662727ae2f1e83b23a` (`2026-11-21T07:03:20Z`) — IDENTICAL to `intake-2772` (ZERO new commits).** Both submodules (`third_party/vllm @ 3cfd432cd83a` and `third_party/mooncake @ 59ca03f3c441`, both `2026-11-09`) are also unchanged.
- **No new GDN export or portable kernels landed:** GDN prefill export remains disabled in serving benchmarks (`qwen38flashnext-fp8-512k-gpu.sh` achieves its `1.54×` gain purely via end-of-request frontier capture + GDS recovery-unit eviction, with prefill cost coefficients `2.230e-5, 4.34e-6`), and export kernels remain SM100-only CuTe/FlashInfer. Action: emit **`update_existing` on `intake-2772`** (do NOT create a duplicate repo entry).

### B-12 New Companion Entry (`https://flashstates.ai/` — What Is New vs `intake-2772` & `intake-2788`)
1. **Machine-anchorable primary source:** Unlike `intake-2788` (`FlashStates_Release.pdf`, stuck `stage1-unverified` because PDF was unanchorable), `flashstates.ai` is clean `text/html` with machine-anchorable prose AND inline vector-extracted numeric datasets (`F2`, `F4`, `MK`)!
2. **Exact 3-Way Miss Decomposition (`F2` dataset, GLM-5.3-Flash NVFP4, 8..64 sessions):**
   - Below 40 sessions, **placement + dependency misses** dominate redundant prefill; capacity misses only ramp from ~40 sessions.
   - **vLLM:** flat placement misses (`2.40–2.98K tok/req` across 8..64 sessions; `2.45K` @ 32, `2.42K` @ 48); dependency misses explode `0.21K (32) -> 1.05K (48) -> 8.55K (64)`.
   - **SGLang (256-tok checkpoint grid):** low placement misses (`0.21–0.26K tok/req`), **BUT keeps `4.2×` as many checkpoints per request as vLLM at 32 sessions**, starving the fixed state pool and causing **dependency misses to spike to `3.82K tok/req` at 32 sessions** (`2.55K` @ 48)!
3. **Headline Demo & Full Numeric Curve Tables (`F4` & `MK`):**
   - 48-agent replay vs vLLM: **`2.8×`** output TPM (`22.0k -> 61.7k`), **`3.7×`** lower P50 E2E latency (`46.1 -> 12.4 s`), **`16.3×`** lower P50 TTFT (`3.30 -> 0.20 s`).
   - **Qwen3.8-Flash-Next 512K (`F4`, 2× B200, 48 sessions):** decode `24.635 -> 37.95K` (`1.54×`), prefill `2.39 -> 3.683M` (`1.54×`), p50 uncached `4,279 -> 1,443` (`-66%`), p90 TTFT `7.483 -> 1.573 s` (`-79%`).
   - **Mooncake 512 GiB host + MTP (`MK`, 32..80 sessions):** FlashStates peaks at 80 sessions `11,213` input TPM/GPU (vs best vLLM `8,871` / SGLang `8,913` @ 64 = **`+26%`**), cutting p90 TTFT up to **`-73%`** at matched concurrency (`72` sessions: `3.86 s` vs vLLM `14.25 s`, `-72.9%`).
4. **Source-attribution precision check:** `flashstates.ai` describes ASC abstractly (*"if the position lies inside a prefill chunk, the kernel exports the checkpoint as a side output while the chunk continues"*) and does **NOT** state the 16-aligned-in-64-token-tile GDN detail (that specific tile geometry comes from `intake-2788` App. H p. 26 — kept cleanly attributed to `intake-2788`, never conflated onto `flashstates.ai`).
5. **Direct Grounding in `handoffs/active/kv-cache-program.md` (`KPF-HYBRID-PREFIX-BUNDLE` & `--cache-ram`):** The `F2` dependency-miss warning is immediately actionable for our `UFH14-A7-GENCKPT` + `--cache-ram` (`64 GiB` on `27B`, `32 GiB` on `Q38FN`/`A3B`) rollout: adding dense turn-boundary checkpoints WITHOUT **dependency-aware recovery-unit eviction** (freeing checkpoint + private-only KV pages together, priced by per-model prefill seconds saved per freed byte) risks SGLang's `4.2×` state-pool thrashing! Together, **FlashStates (recovery-unit placement + GDS eviction)** + **WEAVE (`B-05`, 4.26× state compression)** form a complete two-layer architecture for our hybrid GDN fleet (`27B`, `A3B`, `Q38FN`).

---

## Derived-Actionables Ledger (Stage-3 Candidate Handoff Rows — Zero Vidya Tags)

| Action ID | Source(s) | Target Handoff | Kind | Concrete Scope & Done-When Criterion |
|---|---|---|---|---|
| **ACT-B1** | `B-01` (SpecZip) | `speculative-decoding.md` (`DF2-BLOCK16` / `DF2-FT-1`) | Non-inference prep + design note | Prototype PCA–RWF 16× codec (`3.2 KB/tok`, `25.6–38.4 GB` total) for `df2_dump_format.py` and verify `df2_model.py:178` `fc.bias=False` vs uncentered SVD / GGUF `fc.bias` compatibility; **done when:** unit test on 10k-token synthetic/cached `D=25,600` tensor achieves `>=15.5×` compression with `W <- W P_S` exact serving parity (`max |diff| < 1e-4`). |
| **ACT-B2** | `B-05` (WEAVE), `B-12` (FlashStates) | `kv-cache-program.md` (`RTG-58` / `INF-65` PFXC) | Non-inference offline analysis + smoke plan | Run an offline Python rank-spectrum & 4.26× reconstruction-error smoke test on two real saved `llama-server` GDN checkpoints from `Qwen3.8-27B` (`154.5 MB`) and `Qwen3.8-Flash-Next` (`115.9 MB`) using seeded `Ω/Ψ` projection + INT8 packing (zero GDN kernel edit yet); **done when:** measured Frobenius error `<= 5%` on `>=99%` of heads and recovery-unit eviction pricing spec (`KPF-HYBRID-PREFIX-BUNDLE` + `--cache-ram`) is drafted. |
| **ACT-B3** | `B-06` (Barter), `B-12` (FlashStates) | `kv-cache-program.md` (`KVU-14`), `routing-program.md` (`TD-33`) | Non-inference orchestrator code (flag-off) | Design & implement a default-`False` `barter_slot_valuation` switch in `epyc-orchestrator/src/features.py` + `PrefixRouter` (`<50 µs` over `np=4` slots) combining cross-turn wait $W_w$, per-tool return histogram $(q_j, \kappa_j)$ (bypassing aggressive eviction on `<1s` waits!), and whole recovery-unit re-prefill cost; **done when:** unit tests pass on synthetic Short/Medium/CATraces traces with zero regressions when flag is `False`. |
| **ACT-B4** | `B-09`, `B-10` (`maya-ik2`) | `model-evaluation-queue.md` (`INK2-PORT-1/2`, `INK2-MEAS-2`), `rocm-kernel-authoring.md` | Model queue & kernel prep | Add `alesha-pro/Inkling-2-Mini-GSQ-RCO-Uncensored-GGUF` `IQ3_S` (`11.43 GB`, 99.2% reasoning recovery, AVX-512 `iqk` native on Zen 5, >45 GB free on MI210) to `INK2-MEAS-2` quant candidates; log `maya-ik2` `gfx90a` CMake/RDNA-WMMA incompatibility so no session wastes time trying to compile `maya-ik2` on MI210; archive `project_res_k` & fixed-split bit-exact verify ordering (`experts_block_gu_iq == T=1`) as reference patterns for `SPEC-ID-NOISE-2`. |
| **ACT-B5** | `B-04` (TreeSD NPU), `B-11` (Playbook) | `eval-tower-program.md`, `speculative-decoding.md` (`SPEC-STOP-EQ7-1`, `DRAFT-HEAD-SVD-WIRE`) | Benchmark hygiene & AutoKernel skill | (1) Require verify/head query shape reporting + matched-prefix linear replay before attributing shape flips to tree/KV bugs (`B-04`); (2) audit 32k `LLAMA_MTP_DRAFT_VOCAB` token coverage for code/symbols/non-EN (`SD-04`); (3) distill an **EPYC-9655/MI210-adapted AutoKernel Experiment-Hygiene Checklist** from `B-11` (explicitly excluding Zen 2 / AVX2 / NPS1 / PCIe3 / GeForce items!); (4) audit Zen 5 CPU `mul_mat_id` verify dot-product work splitting (`MS-10`). |
| **ACT-B6** | `B-02` (PaPaSpec), `B-03` (One-Loop) | `speculative-decoding.md` (`INF-50`), `model-evaluation-queue.md` (`INK2-PORT`) | Watchlist / P4 & Inkling follow-on | Park GPU-GPU PaPaSpec (`+19–31%` over DFlash2, SpecZip-trainable) under P4 2nd-GPU activation queue; evaluate 1-loop/2-loop self-speculative drafting (`B-03` + Floodgates) against `dspark-Inkling-2-Mini-Q8_0` once `INK2-PORT-1` lands. |

---

## Dive-Surfaced Sources List (Stage-2b Queue for Sweeps 2–4)

| Priority | Source / URL | Surfaced From | Why It Matters for EPYC 9655 / MI210 |
|---|---|---|---|
| **P0** | **`arXiv:2605.18810` — D-PACE** (Wu et al. 2026, *Dynamic Position-Aware Cross-Entropy for Parallel Speculative Drafting*) | `B-02` (PaPaSpec) | Beats vanilla DFlash by **`+10–13%`** via training-loss change alone (zero architecture or serving-kernel change!) — immediate drop-in upgrade for `train_df2.py`! |
| **P0** | **`arXiv:2611.33896` — Floodgates** (Suleymanzade et al. 2026, *Looped Models are Fast Multi-Token Predictors*) | `B-03` (One-Loop) | Lossless shallow-loop self-speculative drafting verified at full loop depth — directly turns Inkling 2 Mini's 3-loop structure into a zero-drafter-weight speedup! |
| **P0** | **`arXiv:2604.12989` — DDTree** (Ringel & Romano 2026, *Accelerating Speculative Decoding with Block Diffusion Draft Trees*) | `B-04` (TreeSD NPU) | Single-pass factorized block-diffusion tree builder — direct way to extract multi-branch trees from our existing `Qwen3.8-27B-DFlash2` model without retraining! |
| **P0** | **`arXiv:2608.30386` — DASC** (Yu et al. 2026, *Decay-Aware State Compression for Hybrid Linear-Attention Serving*) | `B-05` (WEAVE) | Alternative training-free recurrent-state compression baseline for hybrid GDN/KDA serving — cross-check complexity vs WEAVE before picking a `llama.cpp` format. |
| **P1** | **`arXiv:2609.37532` — DScale** (Chen et al. 2026, *Scaling Block-Diffusion Speculative Decoding with Adaptive Verification*) | `B-04` (TreeSD NPU) | GPU adaptive-length / path-aware DFlash verification — directly complements `SPEC-STOP-EQ7-1` and fixed-vs-adaptive MI210 DFlash2 verify. |
| **P1** | **`arXiv:2606.02091` — DFlare** (Zhang et al. 2026, *Scaling Up Draft Capacity for Block Diffusion Speculative Decoding*) | `B-02` (PaPaSpec) | Layer-specific target-hidden conditioning for DFlash drafters (used inside PaPaSpec) — check if capacity scales without increasing serving FLOPs. |
| **P1** | **`https://github.com/alesha-pro/qwen38-flashnext-strata-4x3090`** | `B-11` (Playbook) | Public **Qwen3.8-Flash-Next** tuning recipe, Cyrillic 59K draft vocab script, and raw verify-slope traces — exact model we serve on `:8074`! |
| **P1** | **`arXiv:2606.16824` — CacheWise** (Tiwari et al. 2026, *Understanding Workloads and Optimizing KVCache Management for Coding Agents*) | `B-06` (Barter) | Source of CATraces & coding-agent KV management principles — directly grounds `epyc-orchestrator` `KVU-14` & `PrefixRouter` TTL/eviction design. |
| **P1** | **`arXiv:2511.02230` — Continuum** (Li et al. 2026, *Multi-Turn LLM Agent Scheduling with KV Cache TTL*) | `B-06` (Barter) | Primary baseline of Barter; **outperforms Barter on short tool waits** with `6.3×` lower scheduling overhead — crucial counterpart for `KVU-14`. |
| **P2** | **`arXiv:2605.22791` — Gated DeltaNet-2** (Hatamizadeh et al. 2026, *Decoupling Erase and Write in Linear Attention*) | `B-05` (WEAVE) | Next-gen GDN recurrence structure — watch for upcoming Qwen4/hybrid kernel implications. |
| **P2** | **`arXiv:2604.26963` — MARS** (Wang et al. 2026, *Co-Scheduling for Heterogeneous Agentic Systems*) | `B-06` (Barter) | Joint GPU inference + co-located CPU tool-execution scheduling — directly maps to our single-host MI210 + EPYC 9655 agentic workload! |
| **P2** | **`arXiv:2607.02234` — Purified OPSD** (Shen et al. 2026) & **`arXiv:2607.05184`** (Kaur et al. 2026, *Rethinking OPSD for Thinking Models*) | `B-07` (OPSD) | Diagnoses the `0.05` clipping instability & thinking-mode collapse observed in `B-07` before any future Qwen LoRA self-distillation run. |
| **P2** | **`arXiv:2610.35556` — LoopFold** & **`arXiv:2611.24576` — Late Entry in Looped LMs** | `B-03` (One-Loop) | Companion looped-LM inference accelerators relevant if Inkling 2 Mini or future looped models enter our active serving roster. |
