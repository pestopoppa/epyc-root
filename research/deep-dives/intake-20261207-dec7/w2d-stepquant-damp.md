# W2D: delta-rule / GDN recurrent-state quantization

Entries: intake-3666 (STEPQuant, 2609.38169v2), intake-3667 (DAMP, 2608.27513v2). Both expanded from intake-3647.
Lane head: `5f735f71884b8264fe1e19ae07d430ff69336808`. Both HTML texts read in full. No inference was run.

## 1. Error propagation

- Both derive `E_t = A_t E_{t-1} + eps_t`, with `A_t = (I - beta k k^T) D_t`. The transition does not expand error; the damage is fresh rounding added every token to long-lived memory.
- The delta correction removes error only along the current key. STEPQuant: removing that self-correction raises single-injection error 26.8x (INT6) and 18.7x (INT8).
- GDN decay is one scalar per head. Qwen3.6-35B (DAMP, 960 heads): effective decay p10/p50/p90 = 0.376 / 0.967 / 0.9996, i.e. gate half-lives of about 0.7 / 21 / 1700 tokens (my arithmetic).
- Qwen3.8-27B (STEPQuant, 2304 heads): the longest-lived quarter holds 52.5% of INT6 error. Within a head, key rows differ in readout impact (median P90/P10 ratio 15.95).

## 2. Which layers, heads or regimes tolerate 8 bits

- **Neither paper gives a per-layer map, and neither requires FP32 for any head.** The protected tier is FP16 in both.
- DAMP: 16 of 128 key rows per head in FP16, the rest INT8+SR. STEPQuant: bits per head from {4,6,8} (or {2,4,6,8}), plus 32 of 2304 heads in FP16.
- Uniform per-token INT8 is not safe: Qwen3.8-27B 7-task mean 80.60 -> 71.86; Qwen3.6-35B AIME 85.46 -> 18.48 (DAMP) and 77.08 -> 5.42 (STEPQuant, different sampling).
- BF16 is worse than FP16 (DAMP, Qwen3.6-35B AIME 79.71 vs 84.58).
- Short tasks hide it: INT8+SR is within 0.1 point on GPQA-D/MMLU-Pro and about 0.1 point on RULER, while losing over 20 points on AIME and LiveCodeBench.

## 3. Reconciliation with StateTier and LeapQuant

- Agreement: all four say uniform per-token rounding accumulates. DAMP and STEPQuant protect long-lived or high-impact parts; LeapQuant rounds per window; StateTier rounds only resting copies.
- **Conflict.** StateTier ran STEPQuant (released code) and a DAMP-format reimplementation on Qwen3.5-9B MATH-500 and reports 6 to 7 points lost by its value-scaled formats. STEPQuant reports FP32 95.8, @6bit 96.6, @4bit 95.8. Caps differ (16K vs 64K); StateTier FP32 is 67.5 zero-shot. Not resolved.
- This narrows D07: "rounding every token damages long generations" holds for uniform formats; it is disputed for structured ones.
- STEPQuant vs DAMP is not a clean head-to-head: the baseline is a reimplementation with a Hadamard transform that DAMP v2 does not mention, and the 6.38-bit DAMP arm is STEPQuant's own INT4 variant.
- DAMP's GDN ablation is weak evidence for decay itself: retention-only is degenerate within a head, and DAMP beats state-energy selection by 1.6 points on AIME. STEPQuant's lifetime ablation (75.63 vs 44.73) is the stronger test.
- Caveats on STEPQuant "near-lossless": Table E12 shows 0.107 nats/token excess NLL on PG-19 (Qwen, 6 bits), far above the 0.0043 of its 64K drift table; the 68.7% memory figure is analytical with five slots per request (measured peak: 29.4%).

## 4. Our stack

Neither paper tests Qwen4, Qwen3.8-Flash-Next, gfx90a or any CPU. Qwen3.8-27B is covered by STEPQuant only. Transfer to the others is inference.

**MI210.** Keep FP32 running state. D07 puts state under 2% of HBM at np=8. The speed gains are batch effects (STEPQuant +4.3% at B=32, +20.5% at B=512), and the kernels are CUDA. Nothing measured at np 4-8.

**Zen 5 CPU, running state.** Keep FP32. Host flags show `avx512_bf16` and `f16c` but no `avx512_fp16`, so FP16 would be storage-only with FP32 arithmetic; the native BF16 path is the less accurate format.

**Host checkpoints.** A resting copy is rounded once, so the per-token accuracy tables do not decide it. The error still lives longest in slow-decay heads, so the D07-A1 re-test should split error by half-life and decode far past the restore. STEPQuant's 6-bit ablation (row-only 38.6, column-only 45.5, dual-axis 78.4) is a running-state result; it only motivates a fallback arm.

## Verdicts

| Entry | Verdict | Credibility |
|---|---|---|
| intake-3666 | Monitor | 4/6 |
| intake-3667 | Monitor | 3/6 |

## Derived-actionables ledger

| ID | Disposition | Owner | Action |
|---|---|---|---|
| W2D-A1 | proposed_note | quantization-and-low-bit.md | Keep the GDN running state FP32 on MI210 and Zen 5. If 16-bit is trialled, use FP16 rather than BF16 and gate on long-generation accuracy (extends D07-A4). |
| W2D-A2 | proposed_note | kv-cache-program.md | Amend D07-A1: report restore error by head gate half-life; teacher-force a long decode after restore (8K tokens, a proposed value); if value-axis INT8 fails the gate, add key-row and dual-axis arms before WEAVE. |
| W2D-A3 | proposed_note | kv-cache-program.md | Narrow D07 section 1: uniform per-token rounding is shown harmful; structured per-token formats are claimed near-FP32 by their authors and disputed by StateTier on Qwen3.5-9B. |
| W2D-A4 | monitor | quantization-and-low-bit.md | STEPQuant code: revisit only if GDN serving reaches batch >= 32 or state memory becomes binding. |

## Dive-surfaced sources (not fetched)

- LinQuant: https://arxiv.org/abs/2610.39418 (cited, not fetched; arXiv id already present in intake_index)
- Quantizing recurrent language models is easier than you think: https://arxiv.org/abs/2611.01864 (cited, not fetched; arXiv id not found in intake_index)
- DeltaLog: deferred materialization of recurrent states: https://arxiv.org/abs/2608.15533 (cited, not fetched; arXiv id not found in intake_index)
- ReplaySSM: https://arxiv.org/abs/2610.13778 (cited, not fetched; arXiv id already present in intake_index)
- SparseGDN: https://arxiv.org/abs/2610.41420 (cited, not fetched; arXiv id not found in intake_index)
- TreeWY: speculative verification for GDN hybrids: https://arxiv.org/abs/2608.20961 (cited, not fetched; arXiv id not found in intake_index)
- Quamba2: https://arxiv.org/abs/2503.22879 (cited, not fetched; arXiv id already present in intake_index)
- On state reduction in linear attention: https://arxiv.org/abs/2602.04852 (cited, not fetched; arXiv id not found in intake_index)
- STEPQuant code: https://github.com/Dreamer-Toby/STEPQuant (linked by paper, not fetched)

Artifact audit: clean
