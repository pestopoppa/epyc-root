# Article draft: Long-Context Decode on an AMD Instinct MI210: When a Per-Head KV Layout Helps, and When It Does Not

> LOCAL DRAFT. Not submitted. Operator approval, an independent review and AMD legal clearance (`EXTERNAL-OPEN`) are required first. Every number maps to `article-claim-ledger.md` Part 0 (IDs in brackets). All results are observations: no protocol ID, ABBA n=2 per arm, experimental fork build `48b191b4c`, not production, not upstream.

**Topic choice.** Of the ledger's candidates, the KV layout study (C-2, C-3, C-4) is the strongest: it has a raw receipt, a measured ceiling (C-1), a negative result at shorter depth, and a numerical-equivalence check. Throughput-matrix and v10-to-v11 claims are excluded (C-7, ledger E).

## Abstract
Low-batch decoding of a quantized 27B model on one MI210 spends most of its time streaming the KV cache once context grows. We measured the card's sustainable HBM bandwidth (1433 GB/s), then tested an opt-in per-head contiguous KV layout. At 131,072 tokens of context, decode rose from 18.83 to 30.455 t/s (+61.7%, two runs per arm) with identical logits on a 16-chunk check. At 32,768 tokens the same layout was not faster. The attention kernel behind it reached 1215 GB/s physical at nq=1, 84.8% of the measured ceiling. These are observations from an experimental fork; we have no unmodified-upstream baseline.

## 1. Problem
Decode reads all weights plus the KV cache per token. At 128k context the KV read is large and its layout decides whether wavefronts read contiguous memory. The default layout interleaves heads, so a split-K attention kernel gathers strided data.

## 2. System and configuration
EPYC 9655 host; one Instinct MI210 (gfx90a:sramecc+:xnack-), ROCm 6.2; llama.cpp fork, GPU lineage `C27-r20-GPU` `48b191b4c` (b10902); Qwen3.8-27B Q8_0 (29,047,086,048 B), bench-style cell `p0_n32_d131072`, no speculative decoding. Not recorded in the receipt: `-ngl`, `-ub`, flash-attn flags, clocks. v13.1 (`b50185a54`) is a later lineage and is **not** the source of any number here.

## 3. Baseline
Baseline = the same build with `LLAMA_KV_HEAD_MAJOR=0` (default). Ceiling = STREAM-style copy probe, 2^26 doubles/array, 10 warmup + 50 timed: best 1433.34, median 1412.52 GB/s, 87.5% of the 1638 GB/s datasheet [C-1]. Every percentage below names its denominator.

## 4. Mechanism
`LLAMA_KV_HEAD_MAJOR=1` stores K and V as `[D, kv_size, H_kv]`, so each head's history is contiguous. With one workgroup per CU for n_kv >= 16384 and wave-independent split-K streaming, the kernel issues long sequential reads. Op-level result at d=128k, Q8_0 K/V [C-4]: nq=1 234.7 us, 1215.3 GB/s physical (74.2% of datasheet; 84.8% of measured copy); nq=4 998.9; nq=8 878.4 GB/s. The same kernel read 224.4 GB/s in an earlier verify-step census (ledger A4).

## 5. Correctness
16-chunk WikiText-2 check: mean KLD 0.000000, same-top-p 100.000% [C-3]. Source is the kernel-authoring handoff narrative, not a stored JSON; the article must say so or re-run it.

## 6. Results
| Depth | Default t/s (A1, A2) | Head-major t/s (B1, B2) | Verdict |
|---|---|---|---|
| 32,768 | 37.65, 35.48 | 35.33, 35.06 | no gain (slightly slower) |
| 65,536 | 30.69, 23.12 | not claimed | default arm unstable |
| 131,072 | 18.95, 18.71 (mean 18.83) | 30.09, 30.82 (mean 30.455) | +61.7% |
Units: tokens/s for tg32. With n=2 per arm no confidence interval is defensible; we report the raw arms. The ranges do not overlap at 128k (max 18.95 < min 30.09). Related waves moved end-to-end decode only +0.62% at d64k, so op-level bandwidth gains do not transfer one-to-one [ledger A4].

## 7. Caveats
Opt-in, default off. Shorter depths do not benefit. n=2/arm, protocol-free, one host, one model. No upstream baseline (C-8, R2). Fork-to-fork only. ROCm 6.2; upstream HIP builds need 6.3+. Ledger Part E exclusions apply (no "x-times faster than upstream", no Q8-equivalent bandwidth). Re-run on v13.1 (R1, n>=5, `P-GPU-1`) before submission.

## 8. Canonical submission routes (verified 2026-12-04, re-check before use)
1. **llama.cpp upstream PR** for any code (size-gated kernels): needs a clean upstream build; separate from the article.
2. **`epyc-web` blog** (our site) first; operator approves; name "PestoPoppa Inference Lab".
3. **ROCm Blogs** (`ROCm/rocm-blogs`): `blog-create` issue, then PR with MyST frontmatter (field set unverified vs current metadata guide). CI legal review requires AMD-side clearance for performance claims; seek a sponsor via the AMD AI Developer Program (`ai_dev_program@amd.com`, re-check address). Acceptance not guaranteed. `EXTERNAL-OPEN`.
4. **AITER issue / GitHub discussion** for kernel questions (separate artifact).

## 9. Ranked backlog of follow-on article proposals
1. **MI210 bandwidth ceiling and honest roofline accounting**: probe vs published figures, why "Q8-equivalent" and "apparent TB/s" are not bandwidth (ledger C, E3-E5). Evidence exists; needs a protocol re-run.
2. **CDNA2 `SET_ROWS` size-gate study**: byte-identical, 4.3-17.3% faster up to 64 rows, up to 50.4% slower at 512 without a gate. Needs gated receipt and ROCm 6.3 build.
3. **Speculative-verify attention (GQA-packed MFMA) on gfx90a**: spill removal 189 to 0, nq=4/8 GB/s. Needs end-to-end protocol runs.
4. **Cross-generation portability: MI210 vs MI300X/MI350P**: depends on the hardware request in `mi350p-one-page-proposal.md`; cannot start until access exists.
