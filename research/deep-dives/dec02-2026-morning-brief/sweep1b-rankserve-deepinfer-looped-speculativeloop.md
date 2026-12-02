# S2-1B Deep Dive — MoE Residency / DeepInfer / Looped Depth / Speculative Loop (2026-12-02)

Lane head `6218fc00b`. Ledger: `/mnt/raid0/llm/tmp/dive-20261202/stage2/s1b.json`. 27 claim anchors on 5 dive-verified entries; every one asserted as a verbatim substring of its `.extracted.txt` (60–350 chars, all claim numerals present). intake-3309 stays `stage1-unverified` (0 anchors).

## intake-3289 — RankServe (arXiv 2611.31869v2)
- **What it is:** a residency score equal to the time an expert saves, weighted by token load, compared against the cheaper non-resident path (min of CPU execution or PCIe fetch + GPU execution) and divided by expert bytes. A miss path is chosen per step from the current token load. A fetched expert can run on the GPU temporarily without being admitted to the cache. The variable-rank grouped GEMM applies only to SVD-compressed experts.
- **Numbers:** geomean speedups of 1.69–2.29× TTFT and 1.71–2.48× TPOT. Ablation on Qwen3-30B-A3B with a 12 GiB budget: TPOT 396.90 ms → 234.17 ms; without online feedback it is 345.96 ms. Testbed: RTX A6000, 5975WX, DDR4-2666.
- **MI210:** the PCIe Gen4 regime matches ours. The score is worth using when the HBM budget is smaller than the expert set (large-MoE IQ2 lanes). We have no rank heterogeneity, but mixed-quant experts still differ in bytes, so the per-byte normalization still applies.
- **EPYC 9655:** our CPU path is about 3× their bandwidth, so the break-even point moves toward CPU execution. Never admit an expert on a single-token miss.
- **vs INF-77 / C24-MOE-CACHE-CPUSHARE:** adopt the principle as a policy arm (S1B-1). Reject the variable-rank runtime.

## intake-3295 — DeepInfer commit 7008148 (also updates intake-2116)
- **Commit:** 259 files, +18,610 / −10,441. The extract was searched in Python.
- **Graph-captured verify + sample:** `TargetSamplingCudaGraphRunner` captures norm/matmul, the host structured-output bitmask and spec verification in one graph. That graph shares a pool with the main and DFlash graphs and replays on the same stream. `prepare_verification_input` uploads row controls before replay.
- **Pinned-host I/O:** `copy_streams` coalesces host tensors of 64 KiB or less into one pinned DMA.
- **Hugepages:** the KV hugepage work is Ascend-specific (`kHuge1GPageSize = 1ULL << 30`). Host shared memory is mapped 2 MiB-aligned with `MADV_HUGEPAGE`/`MADV_COLLAPSE`.
- **Prefill overlap:** done through the scheduler's `_prefill_inflight` tracking.
- **MI210:** the one actionable item is capturing the DFlash2 verify/accept + sample tail in a HIP graph and batching the small H2D copies (S1B-2, under INF-50). Measure the per-step host gap first and drop it if the gap is under 3%. Hugepage KV adds nothing on the HIP allocator.
- **EPYC 9655:** check the THP mode before any work. The prefill overlap is marginal at np=1.

## intake-3296 — Looped-Qwen3.8-Flash-Next (HF card)
- **Overlay claim verified:** 268 MB FP32, 70.2M params (0.056% of base). Core layers [16..31] loop; coda LoRAs sit on [32..39].
- **64k H200 FP8 results:**
  - LiveCodeBench v6: +8.00 pp (+18/−4) with −33.5% tokens.
  - GPQA-D: flat at 91.41%.
  - HumanEval+ Direct: **−4.27 pp** (+1/−8).
  - Total: +0.96 pp (+29/−22), which is within noise, with −34.2% tokens.
- **Speed cost (3090):** decode drops from 132.6 to 90.5–92.1 tok/s at T=2 (−31%). Prefill drops from 1,743 to 1,205 tok/s. DFlash2 acceptance holds at 88.5–91.1%.
- **Implications:**
  - T must be gated by thinking mode.
  - The win only shows per answer, not per token.
  - FP8 quality cannot be checked directly on gfx90a.
  - This is a different model from the 27B adapter behind LOOPED-QWEN38-K0-SMOKE (62.85M, T in 1..4), so the 27B results don't carry over.

## intake-3297 — Strata `feat/looped-qwen4exp` @aebf1cf (code read)
**How state is isolated (code):**
- `build_loop_schedule` (`engine/src/kernels/cuda/loop_adapter.cu:1017`) walks pass 0 over [0, core_end), then passes p = 1..T−1 over [16, 32). Each extra-pass step gets a **new state ordinal**: a QSA slot if `l % qsa_interval == I-1`, otherwise a GDN slot. Those slots are appended right after the stage's base range.
- `loop_extra_gdn_slots` and `loop_extra_qsa_slots` size the extras as (core GDN layers) × (T−1) and (core QSA layers) × (T−1). The docs state this as +(T−1)·12 GDN recurrent/conv states and +(T−1)·4 QSA KV/indexer states.
- `session_bytes` / `session_init` (`engine/src/core/session.cpp:50-100`) fold the extras into the GDN/QSA allocation.
- **No state is copied or merged between passes.** Each pass keeps its own recurrent state over time; only the residual crosses passes, as `anchor` / `m_prev` buffers feeding HCWorkspaceEntry/HCCrossPassMixer.

**How spec-decode rollback covers the extra passes:** `verify.cpp:1054-1055` sizes the GDN/QSA snapshot counts with the extra slots included. The DFlash2 tap reads only the final pass inside the core (`loop_tap_pass`).

**What is turned off:** with the loop adapter loaded, `--batch` stops at start (single sequence only), `--pipeline-windows` is off and the side-mixer is disabled.

**vLLM plugin:** isolation is done by building separate `Attention` + `QSAIndexer` modules per extra-pass layer. They share only the stateless projections/norms/rotary and share `mlp.experts`.

**Cost of porting to llama.cpp:** the cache plumbing is bounded — treat extra passes as virtual layers 48..63 with their own recurrent and KV cells. The real work is:
- per-(pass, layer) LoRA dispatch; llama.cpp LoRA is global;
- 4-stream HC mixer/entry ops;
- recurrent checkpoint/rollback covering the virtual layers.

Check what the 27B K0 path already built before estimating (S1B-4).

**Hardware:** the engine is CUDA-only; there is no HIP loop path.

## intake-3298 — Speculative Loop (arXiv 2612.00989v1); re-encounter of intake-3144
- **Results:** mean vLLM speedups of 1.85× (Huginn, T=32), 1.93× (Parcae, T=8) and 1.83× (Ouro, T=4).
- **Deeper drafts cost more than they return:** depth 4→8 raises τ from 4.89 to 6.03 but speedup falls from 2.302× to 2.057×.
- **Batch scaling:** speedup goes from 2.050× to 1.942× (HumanEval) as B goes from 1 to 16.
- **Trained drafter wins:** EAGLE-1 beats native drafting at depth 8.
- **Fit for Looped-Qwen3.8 at T=2:** a T=1 draft is 48/64 of the target's cost and shares the expert traffic, so it cannot beat DFlash2 (88–91% acceptance) on MI210 or EPYC. Close as no-action (S1B-5).
- **intake-3144:** Floodgates is unchanged at v1 and its verdict is unchanged.

## intake-3309 — inline RTX 4090 review (stage1-unverified)
- **Claims (n=5):**

| Mode | Passed | Thinking tokens | Decode |
|---|---|---|---|
| T=1 | 3/5 | 15,445 | ~123 tok/s |
| T=2 | 4/5 | 12,493 (−19%) | ~80–83 tok/s |
| T=3 | 3/5 | 14,434 | ~67 tok/s |

- **What n=5 can show:** the pass-rate difference is a single problem.
- **Consistent with 3296/3297:**
  - The −33% decode at T=2 matches the 3090 figure (−31%).
  - The token savings are smaller than the H200 64k figure.
  - The 262K drop to 59 tok/s fits the per-pass QSA KV slots competing with the VRAM expert cache.
- **Not settled:** the reviewer's explanation that T=3 compounds quantization noise is a guess.

## Derived actionables
| ID | Source | Action | Owner | Disposition |
|---|---|---|---|---|
| S1B-1 | 3289 | savings-per-byte + admission-free miss-path arm in INF-77 / C24 smoke | S1 | box (design until C24 verdict) |
| S1B-2 | 3295 | HIP-graph capture of the DFlash2 verify/sample tail + coalesced pinned H2D; measure host gap first | S1 / INF-50 | measure-first box |
| S1B-3 | 3296/3297 | paired T=1/T=2 thinking-only eval, tokens/answer + wall/answer | S3 | park (blocked on Flash-Next lane + port) |
| S1B-4 | 3297 | llama.cpp loop-adapter port-cost note (virtual layers, per-pass LoRA, HC ops, rollback) | S1 | design note |
| S1B-5 | 3298 | no native self-spec lane for Looped-Qwen3.8 | S3 | close no-action |

## Dive-surfaced sources (observed in fetched texts only)
- `https://huggingface.co/alesha-pro/Looped-Qwen3.8-Flash-Next/tree/main/eval_flash_full`: the raw 731-item paired outputs. Re-score these before S1B-3, and check how much of the gain comes from avoiding truncation (LCB caps fell from 30 to 11).
- `https://github.com/jasontitus/loopedqwen`: reference for the original recurrent core, for S1B-4.
- `https://github.com/Niko1221/Strata`: an expert-cache policy to compare against RankServe.
- arXiv 2510.14961 (Geiping et al., parallel samplers for recurrent-depth models): watch.
- arXiv 2502.05171 (Huginn): background only.
