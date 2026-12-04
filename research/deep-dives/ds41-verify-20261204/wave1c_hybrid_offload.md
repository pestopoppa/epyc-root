# Wave 1C deep dive: hybrid CPU-GPU MoE offloading and expert splitting

Lane head `199269dcb51bd329dadf61e0f599a97fc718e49b` · maps to DS41-VERIFY §6 (DS41-VERIFY-3) · JSON: `stage2/w1c_hybrid_offload.json`

Sources (full arXiv HTML text, `sources_w1/`, sha256 in `fetch_manifest_w1.json`):

| intake | arXiv | System | Relevance |
|---|---|---|---|
| intake-3397 | 2610.23006v1 | Apex (CollabMoE): adaptive CPU/GPU assignment of GPU-missed experts | **high** |
| intake-3398 | 2602.03495v1 | DALI: greedy assignment, residual prefetch, workload-aware cache | medium |
| intake-3399 | 2509.08342v1 | MoEpic: vertical expert split, per-layer VRAM budget/split-ratio search | medium |

All 15 claim anchors (5 per paper) were checked in Python against the source `.txt`. All 15 are exact substrings. In the JSON, quotes are stored with whitespace collapsed and carry a `char_offset` into the raw text.

## Bottom line for DS41

1. **All three papers agree that on-demand PCIe expert transfer is the weakest strategy.**
   - Apex, Table 2: at G0, Mixtral-Offloading decodes at 56.51 tok/s, Fiddler (static residency with a CPU cold path) at 72.44.
   - MoEpic: loading takes 165 ms against 57 ms of compute, and only 34.55–49.45% of the loading time is hidden.
   - DALI: prefetching adds only +9%, and prefetching a single expert works best.

   This agrees with C24 (the DS41 dynamic 36 GiB arm ran at 9.32 vs 12.78 tok/s). Keep **static hot residency + CPU cold path** as the primary §6.2 arm.
2. **None of the three papers transfers directly to our hardware.**
   - Their setups:
     - Apex and MoEpic: Xeon 8358P with BF16/FP16 weights, compute-bound CPU expert execution.
     - DALI: EPYC 7532 DDR4, with every framework capped at 16C/32T.
   - On the EPYC 9655 the cold path is bound by DDR5 bandwidth:
     - An average DS41 expert is about 268.95 GiB/(40×384) ≈ 17.9 MiB.
     - Reading it from DDR5 takes about 35–40 µs at 485–539 GB/s.
     - Moving the same bytes over MI210 PCIe takes about 0.78 ms at ~24 GB/s, roughly 20× longer.
   - So Apex's transfer rule (transfer a missed expert when `n_e/v_C > 1/v_T + n_e/v_G`) gives p* = 0 for decode/verify unions (n ≲ 8 rows). It can only pay off in prefill, where per-expert token-loads are large.
3. **The most useful material is the cost models and offline optimizers, not the runtime caches.**
   - Apex's `max(CPU, transfer+GPU)` critical-path model with EMA-fitted rates.
   - DALI's measured overhead of solving placement online: an exact ILP costs 55% of inference time, greedy costs 4.5%.
   - MoEpic's per-layer budget exchange with rollback.

   All three map onto the §6.2 offline placement solver.
4. **Warning on diminishing returns (Apex Fig. 3c).** Cutting the CPU's share from 74.80% to 43.73% of assignments reduced CPU time only from 3.66 to 2.98 ms (−19%). The §6.1 "1.73× expert-component" ceiling needs a measured bytes-weighted curve, including fixed per-layer dispatch, barrier and activation-copy costs, before anyone quotes it.

## Per-paper notes

### intake-3397 — Apex (2610.23006)

- **Setup:** KTransformers + SGLang; RTX A6000 48 GB; Xeon 8358P; PCIe 4.0 x16 (32 GB/s theoretical); BF16 models Qwen3.5-35B-A3B, Qwen3-Next-80B-A3B and GLM-4.5-Air; MMLU workload.
- **Mechanism:**
  - Per layer, GPU misses are sorted by token-load. The top-p misses are transferred, and p* is chosen by scanning every p for `argmin max(T_C(p), T_G(p))` (Eqs. 14–15).
  - CPU, GPU and transfer rates are tracked with an EMA (Eq. 13).
  - A speculative ranker uses the next layer's router on the current hidden state to prefetch high-load experts once exact transfers have drained.
  - The GPU pool evicts by a decayed token-load utility (Eq. 19).
- **Results:**
  - +31.2% average prefill and +31.1% average decode over the strongest baseline.
  - Ablation at bs16: no assignment 72.44, SA only 84.62, EA only 90.31, full Apex 103.35 tok/s.
  - Gains are smallest at bs1.
- **Hardware lens:**
  - EPYC: the CPU path is bound by bytes, not tokens, at DS41 verify widths.
  - MI210: the transfer term dominates, so exact assignment collapses to static residency + CPU cold path at decode. Prefill-only use is possible.
- **Actionables:** W1C-APEX-1 (P1, critical-path scorer), W1C-APEX-2 (P1, diminishing-returns measurement), W1C-APEX-3 (P2, prefill-only exact assignment), W1C-APEX-4 (P2, equal-HBM budget sweep slope).

### intake-3398 — DALI (2602.03495)

- **Setup:** KTransformers; EPYC 7532 (64C, DDR4 256 GB); RTX 3090 24 GB; PCIe4; DeepSeek-V2-Lite, Qwen3-30B-A3B and Mixtral-8x7B. Every framework was pinned to 16 cores/32 threads.
- **Mechanism:**
  - Greedy 0-1 assignment ordered by |t_gpu − t_cpu|, with `t_gpu = max(Trans, compute)`.
  - Residual-corrected next-layer gate prediction (`h + res_vec`, calibrated offline as a mean residual).
  - Windowed workload-score cache swap (w_size, u_size).
- **Results:**
  - Decode speedups of 3.97×, 2.16×, 1.48× and 1.32× over llama.cpp, KTransformers, MoE-Lightning and HybriMoE.
  - Breakdown: greedy 4.1×, prefetch +9%, cache +38%.
  - Greedy reaches up to 92% of optimal MoE time. Exact solving costs 55% of inference time.
- **Hardware lens:** the llama.cpp comparison handicaps the CPU; with 96T DDR5 the layer-wise anchor is much stronger. On MI210 PCIe, greedy would put nearly all low-load decode experts on the CPU.
- **Actionables:** W1C-DALI-1 (P1, keep optimization offline, online budget <1% of a token), W1C-DALI-2 (P2, residual-vector feature for the §7 scheduling-only predictor), W1C-DALI-3 (P2, epoch refresh signal with hysteresis), W1C-DALI-4 (P3, normalize thread counts).

### intake-3399 — MoEpic (2509.08342)

- **Setup:** custom PyTorch/HF; A6000; PCIe4; Qwen1.5-MoE (FP16) and Mixtral-8x7B (HQQ 4/2-bit).
- **Mechanism:**
  - Each expert is split vertically. The top fraction θ of hot experts is statically cached in VRAM; the bottom fraction (or the whole expert on a miss) is prefetched.
  - Per-layer budget V_i and split θ_i come from a fixed-point divide-and-conquer search (Algorithm 1, with move/rollback).
  - Eviction uses LCP priority, μ·ρ^(ν/ω).
  - The configuration is changed only when the device is idle, every τ = 5000 tokens.
- **Results:**
  - TPOT is 37.51–65.73% lower than the baselines.
  - About half the VRAM for equal TPOT.
  - Removing the configuration algorithm costs 1.46× TPOT.
- **Hardware lens:** all expert compute is on the GPU; there is no CPU expert execution. The DS41 adaptation is my own idea, not from the paper:
  - Split hot experts along the FFN intermediate dimension so the θ fraction sits in HBM on the GPU and the rest computes on the CPU.
  - The partial down-projection sums are exact, but the arithmetic is not bitwise identical, so it needs a parity/KLD gate.
  - This gives byte-continuous knapsack granularity for small 4–16 GiB budgets.
- **Actionables:** W1C-MOEPIC-1 (P1, local-exchange budget optimizer), W1C-MOEPIC-2 (P2, speculative fractional split feasibility), W1C-MOEPIC-3 (P2, Table 1: LFU 60.68% vs LCP 62.21% vs LRU 56.38%, so static frequency captures most of the value), W1C-MOEPIC-4 (P3, idle-epoch reconfiguration cadence).

## Proposed §6 edits (operator to ratify; no repo edits made)

- **§6.2 scorer:** score candidates by critical-path ms per HBM byte, using Apex Eqs. 8/14–15 with v_C fitted on DDR5 bytes rather than tokens (W1C-APEX-1). Use the MoEpic exchange+rollback as the local-exchange oracle (W1C-MOEPIC-1).
- **§6.2 / §6.3:** limit any Apex/DALI-style dynamic transfer to a prefill-only experiment. At decode/verify, the expected p* on MI210 PCIe is 0.
- **§6.1:** require a measured curve of CPU time vs bytes-weighted resident fraction before the 1.73× ceiling is cited (W1C-APEX-2).

## Dive-surfaced sources (not in `existing_dedup.json`)

8 unique arXiv IDs:

| arXiv | Title | Cited by | Note |
|---|---|---|---|
| 2401.14361 | MoE-Infinity | all three | request-level activation tracing; relevant to RT-7/RT-10 stationarity |
| 2502.05370 | fMoE | DALI | semantic + trajectory expert maps; signal for epoch refresh |
| 2403.11421 | FastDecode | DALI | heterogeneous CPU/GPU pipelines (§6.3) |
| 2411.01142 | NEO | DALI | CPU offload in online serving (§6.3) |
| 2410.17954 | ExpertFlow | DALI | token re-allocation; probably alters routing, so out of scope under the no-masking rule |
| 2410.19123 | Read-ME | DALI | router-decoupled pre-gating; needs retraining, reference only for §7 |
| 2308.14352 | EdgeMoE | DALI | statistical prefetch baseline; low priority |
| 2410.06270 | MC-MoE | MoEpic | frequency-guided mixed-precision experts; belongs to the quantization lane |

Skipped as already in dedup: Fiddler (intake-1811), HybriMoE (intake-1813), MoE-Lightning (intake-1812), HOBBIT (intake-1200), ProMoE (intake-1193), Mixtral-Offloading (intake-3218), MegaBlocks, Tutel, DeepSeek-V3.

Non-arXiv pointers noted:
- Post-Fetch (ASP-DAC 2026)
- KTransformers (SOSP'25)
- AdapMoE (ICCAD'24)
- Pre-gated MoE (ISCA'24)
- DAOP (DATE'25)
- SiDA (MLSys'24)
- Cross-layer gate (Fang et al. 2025; the arXiv ID is cut off in the source)
