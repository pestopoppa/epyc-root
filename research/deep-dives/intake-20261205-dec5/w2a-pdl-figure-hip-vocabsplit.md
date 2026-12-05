# W2-A deep dive: vLLM Figure 3 page (PDL), vLLM PR #66792 (exact top-k/top-p), HIP execution-control docs

- **Date:** 2026-12-05. **Wave:** wave2, shard `wave2a`. **Lane head:** `d6f22d341b7830db458b517f1aaf3f8b1913129d`.
- **JSON:** `/mnt/raid0/llm/tmp/dive-dec05-2026/wave2_shards/wave2a.json` (3 entries, 37 anchors; every anchor passed `check_quote.py` with found and numeric_ok, re-verified after assembly).
- **Scratch:** `/mnt/raid0/llm/tmp/dive-intake-3548/`:
  - `reconstruct_kernel.sh` rebuilds the final `topk_topp_triton.py` of #66792 (1730 lines) from the `.raw` patch series, because the patch `.txt` is whitespace-collapsed.
  - `anchor_check.py` checks every anchor and writes `anchors.json`.
  - `build_wave2a.py` assembles the JSON.
  - No figures were produced.
- **Context:** these sources came out of the W1-A dive (`w1a-vllm-qwen4-pdl-mtp.md`, Dashboard Figure-3 evaluation).
- **In-house code** was read with `git show` at llama.cpp v11 `32a68f07a`, read-only.

## Answer to the operator question: what replaces PDL on gfx90a?

**It is (a): fusion, or a persistent kernel that prefetches the next stage before an in-kernel barrier.** It is not (b) a HIP launch attribute, and it is not (c) "nothing".

**(b) is ruled out by the HIP docs:**
- The HIP 7.14.60850 execution-control page has exactly one ordering-related launch flag, `hipExtAnyOrderLaunch`. Its only stated meaning is that the kernel "can be launched in any order".
- That page notes the flag is not supported on AMD GFX9xx boards. The note sits under `hipExtModuleLaunchKernel` only.
- *Inference:* gfx90a belongs to the gfx9 family, so the note applies to it. Even where the flag is honored, it only drops ordering. It has no wait or signal, so a dependent kernel would have to spin on a producer flag inside the kernel, which is the persistent-kernel barrier pattern anyway.

**ggml already keeps PDL CUDA-only:** `GGML_CUDA_USE_PDL` is defined only when `!defined(GGML_USE_HIP)` (`ggml/src/ggml-cuda/common.cuh:119-134 @ 32a68f07a`). On HIP, `ggml_cuda_pdl_sync` and `ggml_cuda_pdl_lc` compile to no-ops.

## Per-entry findings

### intake-3547: vLLM Figure 3 page, "PDL on the gated-residual chain"

- **Verdict:** adopt_patterns (visual form only). Relevance medium, novelty low. **Read depth:** FULL (both extractions; same raw sha256 `4c89c8c8…abf8`).
- **What the figure contains:**
  - **Kernels:** four, named `Combine + norm`, `Down + SiLU`, `Up + gate mix` and `Router GEMM`.
  - **Layout:** a single "Without PDL" lane, and a "With PDL" view with one lane per kernel.
  - **Geometry:** hard-coded **abstract time constants**, mapped to SVG pixels by `X(t) = 122 + 0.82·t` (viewBox 736×300). There is no unit string, axis or tick anywhere. The page says "Schematic, not to scale."
  - **Without PDL:** kernel 1 spans 0–120. Kernels 2–4 start at 150, 475 and 615, each after a **30-unit** launch-gap bar. The lane ends at 740.
  - **With PDL:** Down + SiLU sets up at 16–40, computes at 120–400 and signals at 330. Up + gate mix loads at 330–350, signals at 350 and computes at 400–490. Router GEMM prefetches at 350–395 and computes at 490–580. The chain ends at 580.
  - **"saved":** a bare word on an arrow from X(580) to X(740), with **no number**.
  - **"3 kernels resident":** a box over t=350–400 covering lanes 1–3.
  - **aria-label:** describes the With-PDL case as a **4-token verify step**.
- **Internal inconsistencies (new):**
  - Down + SiLU computes for 270 units without PDL (175–445) but 280 units with PDL (120–400). The drawing does not even preserve relative lengths.
  - The aria-label says there is a launch gap "before each" kernel, but no gap is drawn before Combine + norm.
- **Conclusion:** never quote 160/740 (about 22%) as a saving. Reuse only the visual grammar, filled with measured `kernel_trace` µs.

### intake-3548: vLLM PR #66792, "[Perf][Sampler] Exact Triton top-k/top-p kernel, ~3x faster"

- **Verdict:** adopt_patterns. Relevance medium, novelty medium, credibility 2.
- **Read depth:** PARTIAL. Read: the PR body in full, the reconstructed final kernel in full, and all 33 patch subjects. Not read: the test and benchmark hunks, sampler/model-runner wiring, and review comments.
- **PR metadata:** merged 2026-12-03T09:04:11Z as `9792639fe1c5`; 17 files, +2174/−1846. The API reports 38 commits; the `.patch` carries 33.

**Algorithm** (final `topk_topp_triton.py`, reconstructed):

1. **Levels launch** (grid rows × splits; `num_splits` aims for about 4 programs per SM, at most 32 splits; `:327-329`).
   - Streams each row once in 4096-element blocks.
   - Writes the max of every 16 logits (level 1) and of every 256 (level 2).
   - Writes per-split (max, Σexp) partials, merged in FP64 (`_row_stats :1665`).
2. **Filter launch:** one persistent kernel with atomic grid barriers (`_grid_sync :1629`; the last program to exit resets the counters, so graph replay is safe).
   - **Select** (one program per row, but touching only tier-sized data): picks tiers of 32, 64, 128 or 256 logits.
     - At each level (supergroup maxima, group maxima, logits), a 512-bin histogram in 1/32-nat bins picks the best bins holding at least `need` items. A crowded last bin is re-binned over its own range (`_pick :778-813`).
     - The picked logits are then sorted as **64-bit keys** `((0x7FFFFFFF − ordered(x)) << 32) | idx` (`_key :1678`): exact order, ties to the lowest index.
     - Top-p cuts on the cumulative sum of `exp(v − best)` over the sorted tier, against the row's Σexp.
   - **Fallback** for rows that miss their tier: histograms of `max − x` built by all programs (8192 bins of 1/512 nat on CUDA; 128 bins on ROCm), then a per-row plan from counts and mass bounds (1e-5 slack), a gather of at most 4096 logits, and an exact cut. Up to 4 rounds (5 on ROCm); a one-program radix select is the last resort.
   - **Fill** (rows × at least 8 splits): writes −inf, then the kept keys.

**Exactness and its exceptions:**
- The kept set matches an FP64 reference across all 112 cases.
- **Exception 1 (PR's own words):** for top-p of 0.999 or more, the kept set can be off by a few tokens of about 1e-8 probability each.
- **Exception 2:** more than 4096 tied logits at a cut "keeps the wrong number of tokens", and costs +279% (1858 → 7034 µs, B200).

**ROCm:**
- Gated by `get_cdna_version() in (3, 4)` (`:158-169`), i.e. gfx942 and gfx950 only. **gfx90a (CDNA2) falls back to the PyTorch sort path.**
- Uses 128 bins / 5 rounds / 8 warps, because `tl.histogram` lowers to wave ballots on AMD.
- Uses a **plain** launch with one program per CU (`:176-178`, `:262-266`). The reason: on MI355X a cooperative launch goes to a separate device queue, which cost +15.6% ITL at c1 and about 20 µs per call.

**Speed (vendor self-report):**
- Kernel time −65% to −70% on NVIDIA datacenter GPUs and −43% on MI355X (18 of 112 cases are 10% or more slower).
- B300, Qwen3.6 + DSpark K=7: ITL at c1 5.05 → 4.82 ms (−4.5%).
- MI355X, GLM-5.3-Flash + MTP K=5: ITL within ±1% of main.

**In-house mapping (new): our served verify sampler runs on the CPU, not the GPU.**
- `tools/server/server-context.cpp:2872-2877 @ 32a68f07a` sets `backend_sampling &= !(slot.can_speculate())`, with the comment "speculative decoding requires multiple samples per batch - not supported yet".
- Only the **draft** top-k(10) is offloaded to the backend (`common/speculative.cpp:905-912`, `:2960-2967`; `common/common.h:339`). The target default is off (`common.h:295`).
- The CPU top-k is a 128-bucket partial sort (`src/llama-sampler.cpp:136-150`).
- The HIP two-pass `k_top_k_fast_p1/p2` (`top-k.cu:235-278`, dispatched at `:749-750`) therefore serves only the draft path.
- **So the vLLM kernel has no GPU counterpart to replace here.** The quantity that decides whether any of this matters is CPU sampler time plus full-vocab logit D2H per verify step.
  - *Estimate, not measured:* 8 rows × 248320 × 4 B = 7.9 MB per step, about 0.33 ms at about 24 GB/s. That is about 0.8% of the 40.749 ms 27B+DFlash2 np1 step (`handoffs/active/speculative-decoding.md:255 @ d6f22d3`).

### intake-3549: HIP runtime "Execution control" reference, 7.14.0

- **Verdict:** already_integrated. The transferable principle (fusion/persistent prefetch) is already the in-house route, and the in-house PDL wrappers are CUDA-only. Relevance medium, novelty low. **Read depth:** FULL.
- **Entry points documented:** `hipLaunchKernelEx`, `hipLaunchKernelExC` and `hipDrvLaunchKernelEx` (all take a launch configuration), `hipExt{Module,}LaunchKernel` and `hipExtLaunchKernelGGL` (all take start/stop events and `flags`), `hipModuleLaunchKernel`, `hipExtLaunchMultiKernelMultiDevice`, and the func-attribute setters.
- **Answers to the brief's questions:**
  - **Comparable to PDL?** Not on this page. There is no programmatic, dependent or griddep mechanism, and no attribute enumeration.
  - **What `hipExtAnyOrderLaunch` guarantees:** only "kernel can be launched in any order". No arches or ROCm versions are stated, apart from the GFX9xx not-supported note on `hipExtModuleLaunchKernel`.
  - **gfx90a with ROCm 6.2:** the page is 7.14 and silent on 6.2. *Inference:* not applicable, because gfx90a is GFX9xx.
  - **Weight-load prologue overlap:** *inference:* no. There is no wait primitive, so a correct dependent kernel would need an in-kernel producer flag.
  - **Cooperative launch and stream priorities:** not on this page; they live in separate modules that were not read.
- **The only ordering guarantee on the page** is dispatch-level: `hipExtLaunchMultiKernelMultiDevice` dispatches all of its kernels before other threads can enqueue on those streams.

## Performance principle × hardware

| Principle (source) | MI210 gfx90a (CDNA2, wave64, 64 KB LDS) | EPYC 9655 Zen 5 |
|---|---|---|
| Hoist setup and weight loads before the dependency wait; signal early (3547) | No launch-level primitive (3549). Port as fusion, or as a persistent kernel with prefetch before an atomic barrier (D5-W1A-04). Cost: one fused kernel per chain. | N/A as a launch problem; the analog is software prefetch before a barrier. |
| Before/after chain strip (3547) | Only dispatch count and `dur` are observable. Gaps are 0 ns and the prologue is invisible (W1-A). | N/A. |
| Exact top-k/top-p from hierarchical maxima, with no full sort (3548) | As a ggml HIP sampler: a 16-logit group is 16 lanes of a wave64; a 512-bin int32 histogram is 2 KB of LDS; a 4096-key int64 window is 32 KB of LDS (fits). Plumbing cost: the server's multi-sample backend-sampling TODO. | 16 FP32 values = one zmm, so the level-1 max is one register reduction. Replaces the 128-bucket partial-sort scan with one streaming pass plus a sort of at most 256 keys (gain unmeasured). |
| Compact kept-token output (#66639, cited in 3548) | Would cut the full-vocab logit D2H (about 7.9 MB per 8-row verify step, estimated) to tens of bytes per row. | Logits are already in host DDR5; no transfer to save. |
| Plain launch for grid-barrier kernels, one program per CU (3548) | Applies to any persistent kernel. The in-house cooperative softmax (`softmax.cu:640-648` → `hipLaunchCooperativeKernel`) is dormant in serving. | N/A. |
| `hipExtAnyOrderLaunch` (3549) | Noted unsupported on GFX9xx, and it has no wait/signal. Do not use as a PDL analog. | N/A. |

## Operator-claim checks

| Claim | Status | Evidence |
|---|---|---|
| Figure 3 encodes durations/gaps as numeric constants in the JS | CONFIRMED | `const X0 = 122, K = 0.82, H = 24;` and `const seq = [[150, 175, 445], …]`; abstract units |
| Figure 3's "saved" delta is a quantity | NOT-FOUND-IN-SOURCE | Bare word "saved"; "Schematic, not to scale." |
| Figure 3 shows three resident kernels | CONFIRMED | `"3 kernels resident"` box, t=350–400 |
| #66792 is a vocab-split exact mask kernel for MTP verify | PARTIAL | General `apply_top_k_top_p`. Vocabulary is split in the levels, fallback and fill phases; select is per row. Two documented inexact regimes. |
| The old vLLM kernel ran one program per row | CONFIRMED | "Main's kernel holds one row per SM" |
| HIP has a PDL/griddepcontrol equivalent | NOT-FOUND-IN-SOURCE | 3549 shows only `hipExtAnyOrderLaunch` |
| `hipExtAnyOrderLaunch` is unsupported on GFX9xx | CONFIRMED (scoped) | Note under `hipExtModuleLaunchKernel` only |
| `hipExtAnyOrderLaunch` applies on gfx90a with ROCm 6.2 | NOT-FOUND-IN-SOURCE | Page is 7.14; gfx90a ∈ GFX9xx is inference, and it points to "no" |
| The MI210 stack is ROCm 6.2 | CONFIRMED (README only) | `dashboard/static/amd-ai-lab/README.md:4-5 @ d6f22d3` |

## Per-claim verdicts

| Entry | Claim | Status | Correction |
|---|---|---|---|
| 3547 | c0 schematic, no units | CONFIRMED | — |
| 3547 | c1 four kernels, two views | CONFIRMED | — |
| 3547 | c2 abstract constants, 30-unit gaps, end at 740 | CONFIRMED | Narrowed: no gap before kernel 1, despite the aria-label |
| 3547 | c3 PDL chain ends at 580; "saved" has no number | CONFIRMED | Narrowed: inconsistent bar lengths (270 vs 280) |
| 3547 | c4 resident box t=350–400; 4-token verify | CONFIRMED | — |
| 3548 | c0 −65% to −70% / −43%; c1 ITL −4.5% | CONFIRMED (self-report) | — |
| 3548 | c1 levels 16/256, tiers 32–256, 512-bin, 64-bit keys | CONFIRMED (code) | — |
| 3548 | c2 exact over 112 cases; 8192-bin fallback | PARTIAL | p ≥ 0.999 and >4096-way ties are inexact |
| 3548 | c3 ROCm gfx942/950 only; 128/5/8; plain launch | CONFIRMED | gfx90a excluded |
| 3548 | c4 old one-row-per-SM; split streaming; shared fallback | CONFIRMED | Narrowed: select stays per row |
| 3549 | c0 `hipExtAnyOrderLaunch` = "any order" | CONFIRMED | — |
| 3549 | c1 GFX9xx unsupported | CONFIRMED | Scoped to `hipExtModuleLaunchKernel`; gfx90a mapping is inference |
| 3549 | c2 no PDL/attribute on page | CONFIRMED | This page only |
| 3549 | c3 dispatch-only ordering guarantee | CONFIRMED | — |
| 3549 | c4 SDK 7.14.0 / HIP 7.14.60850 | CONFIRMED | — |

## Derived actionables

| ID | Disposition | Owner | Action |
|---|---|---|---|
| D5-W2A-01 | immediate | `engineering-hygiene-backlog.md#track-amd-ai-lab-website-publication` | Amend D5-W1A-01: draw our own strip in Figure 3's grammar (bars, ghost outline, "saved" bracket), with measured µs, `saved_us` and n. No gap or prologue fills, and do not copy vLLM's constants. On gfx90a the strip shows (a) fusion. |
| D5-W2A-02 | immediate | `speculative-decoding.md#track-speculative-decoding-mtp-refresh` | Correct the premise of D5-W1A-05: verify sampling is on the CPU (`server-context.cpp:2877`). Time the CPU sampler step at verify batch n_max+1 (vocab 248320, T 1.0 / top-k 20 / top-p 0.95), plus logit D2H, on 27B+DFlash2 (MI210) and 35B-A3B MTP (CPU 24T). Fold this into SPEC-GRAM.1 part (1) (`speculative-decoding.md:115`). Stop if the total is under 1% of the step. |
| D5-W2A-03 | monitor | `speculative-decoding.md#track-speculative-decoding-mtp-refresh` | Only if D5-W2A-02 shows 3% or more: port the hierarchical-maxima exact sampler as a ggml HIP backend sampler with compact (id, logit) output, lift the server TODO, and launch plainly with one workgroup per CU. Gates: bit-exact kept sets, the SPEC-PIT.1 KS gate, then a step-time A/B. |
| D5-W2A-04 | knowledge_only | `kernel-champion-and-promotion.md#track-autokernel-champion-aggregate` | The gfx90a PDL replacement is (a) fusion or persistent prefetch before a barrier (the D5-W1A-04 route). It is not (b) a launch flag and not (c) nothing. Budget no launch-flag experiment. |
| D5-W2A-05 | monitor | `kernel-champion-and-promotion.md#track-autokernel-champion-aggregate` | Persistent-kernel launch rule: use a plain launch with grid ≤ co-resident capacity. Before any use of `hipLaunchCooperativeKernel` on MI210, run a microbenchmark of cooperative vs plain launch inside a replayed HIP graph (n ≥ 20 replays). |

## Dive-surfaced sources

| Source | Settles | Recommend |
|---|---|---|
| https://rocmdocs.amd.com/projects/HIP/en/latest/reference/hip_runtime_api/modules/launch_api.html | Whether `hipLaunchAttribute` includes any programmatic, dependent or cooperative attribute | ingest-and-dive |
| https://rocm.docs.amd.com/projects/HIP/en/docs-6.2.1/doxygen/html/hip__runtime__api_8h_source.html | Which launch flags and attributes exist in ROCm 6.2 headers | ingest-and-dive (low priority) |
| vLLM PR #66639 | Compact kept-token output | decline (gated on D5-W2A-02) |
| vLLM PR #66521 | CUDA C++ version of the same algorithm | decline (same algorithm, SM90+) |
| vLLM PR #64130 | ROCm small-batch split in the old kernel | decline (superseded) |
| arXiv 2602.01518 (Qrita) | Basis of the removed kernel | decline (superseded) |

**Adversarial search:** 2 WebSearch queries, on `hipExtAnyOrderLaunch` / HIP PDL and on #66792 regressions. No contradiction surfaced, and no HIP PDL mechanism was found (provisional). The PR's own regressions are recorded under `contradicting_evidence`.

Artifact audit: clean
