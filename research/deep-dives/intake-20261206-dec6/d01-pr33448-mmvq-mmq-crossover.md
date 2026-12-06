# d01-pr33448-mmvq-mmq-crossover (intake-3574, KEY pr33448)

Pinned: ggml-org/llama.cpp merge commit fda623ac3b302a1b92824e5abaf1974954935e7c. Sources registered: pr33448-mmvq (mmvq.cu), pr33448-mmvqh (mmvq.cuh), pr33448-common (common.cuh), pr33448-mmq (mmq.cu). Commit message and diff read from src/pr33448.commit.diff. PR web page and body unread (blocked).

## Claim table

| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 0 | Vega20-only per-type bounds: MMVQ while ne11 <= 4 (Q4_0, Q4_1), ne11 <= 5 (Q3_K, Q4_K, Q5_K, Q6_K, IQ4_XS, Q8_0); NVFP4 <= 6 unchanged; before: Q4_K <= 7 only | CONFIRMED | diff hunk in mmvq.cu; gate is `cc == GGML_CUDA_CC_VEGA20` (0x906, gfx906 only) |
| 1 | Reported numbers | PARTIAL | Commit message has only pp8: Q4_0 80.99 -> 112.23 t/s (+38.6%), UD-Q4_K_XL 66.75 -> 89.41 (+33.9%), Qwen3.8-27B, 185/185 MUL_MAT. pp6 +24.8% / pp7 +27.0% and "pp8 slower than pp16": NOT-FOUND-IN-SOURCE |
| 2 | gfx90a not touched | PARTIAL | Confirmed no effect, but gfx90a returns from its own CDNA2 table first (see below) |
| 3 | gfx90a MMVQ drops to nwarps=1 at ne11 5..8 | CONFIRMED (narrowed) | GCN and CDNA share MMVQ_PARAMETERS_GCN |
| 4 | Generic crossover | CONFIRMED | MMVQ_MAX_BATCH_SIZE 8 |
| 5 | Dispatch-only, KLD unaffected | PARTIAL | dispatch-only yes; "KLD unaffected" not supported |

## Answers to the operator's questions

(a) New conditions: exactly as claim 0. Gate is the equality `cc == GGML_CUDA_CC_VEGA20` = OFFSET_AMD + 0x906, so gfx906 only (MI50/Radeon VII). Comment in code: "VEGA20 devices are the only devices with dense MMQ". Dense MMQ on Vega20 is dp4a MMQ (mmq.cu falls to `(!IS_CDNA(cc)) || ne11 < MMQ_DP4A_MAX_BATCH_SIZE`), not MFMA.

(b) gfx90a: GGML_CUDA_CC_CDNA2 = OFFSET_AMD + 0x90a; IS_CDNA covers [CDNA1, RDNA1). In should_use_mmvq the `IS_CDNA` branch comes before the Vega20 test and always returns. CDNA2 switch ("tuned for CDNA2"): Q2_K <= 5; Q3_K, Q4_K, Q5_K <= 3; Q6_K <= 5; default <= MMVQ_MAX_BATCH_SIZE (8). So on MI210 Q8_0, Q4_0, Q4_1, Q5_0, Q5_1, IQ4_XS, IQ4_NL, IQ3_S stay on MMVQ through ne11 = 8 at upstream fda623a. MMVQ parameter table: get_device_table_id maps IS_GCN || IS_CDNA to MMVQ_PARAMETERS_GCN: nwarps 2 at ncols 1; 2 at ncols 2-3 (Q3_K 1); 2 at ncols 4 (Q6_K 1); 1 at ncols 5..8; rows_per_cuda_block 2 for ncols 2..8 (1 at ncols 1 unless small_k). So yes, gfx90a MMVQ is at nwarps=1 for ne11 5..8. The code comment says MMVQ "redoes that [decode] per column".

(c) Generic crossover: MMVQ_MAX_BATCH_SIZE = 8 (mmvq.cuh), fallthrough `return ne11 <= MMVQ_MAX_BATCH_SIZE` for any arch or type without an override. Overrides exist for Ada, Blackwell, GB10, Orin, Volta, RDNA3.5 (Q8_0 <= 6), CDNA1 (Q4_0/Q4_1 7, Q5_1 7, Q8_0 6, k-quants 2-5), CDNA2, Vega20. Dispatch order in ggml-cuda.cu: mmvf, mmf, then mmvq (unless mmq-few), mmq-few, mmq, cublas. mmq-few returns min_ncols 0 for gfx90a (only NVIDIA Ampere+ and RDNA3/4 qualify), so it does not apply. Beyond 8, gfx90a MMQ is MFMA (amd_mfma_available), used when ne11 <= 128 or experts > 64 etc.

(d) Dispatch-only, one hunk. Numerics: MMVQ quantizes src1 with quantize_row_q8_1_cuda; MMQ with quantize_mmq_q8_1_cuda, and the kernels accumulate in different order (kernel bodies and quantize.cu not read, so layout details are inferred from the distinct code paths only). Implication for our KLD gates: any route flip should be treated as a numerics change and re-gated, not assumed bit-exact. In-house confirmation: quantization-and-low-bit.md:101 @ 5d731fe records the fork's CDNA2 MMVQ->MMQ route as "Not bit-exact ... DFlash2 acceptance at ~2k temp0 0.41 -> 0.40". The PR itself reports only test-backend-ops pass (tolerance-based), not KLD.

## Performance principles, hardware assessment

1. Small verify batches should leave MMVQ once nwarps collapses to 1 and per-column decode dominates; crossover is per quant type (decode cost) and per arch. MI210: works with change; the mechanism is present (nwarps=1 at 5..8), numbers must be re-measured; port cost is a few lines in the CDNA2 switch plus a sweep. Blocked by nothing technical. Zen 5: not applicable (GPU dispatch); the CPU analogue (batched Q8_0 VNNI) is a separate entry.
2. Measure crossovers with llama-bench pp sweeps per type. Works on MI210; but the fork evidence (Seed #1) shows a single-run pp sweep can mislead (pp4 -32% on an unchanged route), so use ABA repeats.

## Project grounding (lane @ 5d731fe)

- Seed #1, quantization-and-low-bit.md:100-101: fork commit 289cbafa3 already routes Q4_K/Q6_K/IQ4_XS/IQ4_NL/IQ3_S to MMQ at ne11 >= 5 on CDNA2 and notes an existing Q8_0 ne11 >= 5 route; gemma-4-31B Q4_K_M pp8 +129%, 27B UD-Q4_K_M pp8 +11.8% but pp4 -32%, pp5 -42%, n=1 B run; production shape (np4, DFlash2 n_max 7, verify ne11 = 8) 38.9 -> 53.4 tok/s at ~2k. Line 108: already in C23 5b1b1b733.
- EXL3-LB1c (line 108-111) was the per-type sweep; retired 2026-12-03 without a result; harness `scripts/fillers/v11/lb1c_direct.py` (MMVQ widths 4-8, MMQ 4-9, bound to v10 ffc1bac82) retained, never run on GPU.
- autokernel-loop.md:546,552: C21..C27 census says dense Q4_K/Q6_K leaves MMVQ at n >= 5 in the fork; 27B verify dense q8mf+mmvq is 64.4% of segment (autokernel-loop.md:435).
- INF-88 amd-upstream-contribution.md:27-30, 133-140: first PR is the Q8_0 SET_ROWS kernel; rebase onto upstream is after v12; upstream rules require a clean upstream base and a bit-exactness/quality note. A crossover PR would need a clean-upstream measurement, since the fork routes differ from upstream's CDNA2 table.
- INF-50 verify batches: speculative-decoding.md:308 notes block_size=8 caps X at 7 (verify ne11 up to 8). Wave 31 entries (speculative-decoding.md:253-256; kernel-champion-and-promotion.md:241) concern HIP-graph H2D and MMID, not MMVQ/MMQ crossover; no existing Wave 31 MMVQ crossover work found.

## Derived-actionables ledger

1. (task) gfx90a crossover sweep, owner amd-upstream-contribution.md#AMD-UP-0 using the EXL3-LB1c recipe. Smallest probe: on clean upstream (>= fda623a) build for gfx90a with a temporary forced-route knob; Q8_0, IQ4_XS, Q4_K (control) at the 27B and gemma-4-31B real (m,k) shapes; MMVQ and MMQ forced at ne11 = 2..8; >= 5 repeats, ABA, identical shape sets; then llama-bench pp2..pp9 and X0 shape-b np=4 and np=8 decode at the chosen route, plus a KLD/acceptance check. Sufficiency: the kernel sweep decides the per-type threshold; it is not sufficient alone because (i) MMQ launches and activation requant cost only show end to end, (ii) Seed #1 showed unexplained pp4/pp5/pp9 regressions, (iii) numerics change needs a KLD gate. What np=4/8 does to ne11 per ubatch depends on slot batching: needs a run/read on the host. Decision it changes: whether to open a CDNA2 line upstream and whether the fork's local routes survive the post-v12 rebase. Direction: unknown sign for Q8_0/IQ4_XS, likely positive only if their MMVQ is bandwidth-starved at nwarps=1.

## Dive-surfaced sources

None (adversarial WebSearch not run; the PR body and discussion are blocked, so the pp6/pp7 figures and any replication remain unverified, and a negative result there would be provisional).

Artifact audit: clean
