# w1a — Magnitude benchmarks page (Stage-2b Wave 1)

- lane_head: b804b1e970e5852ecff83e37da81f34e9f800062
- Assigned: intake-4006 (discovered_via: expansion, expanded_from: intake-1979); bears on intake-3992
- Source revision: https://magnitude.dev/benchmarks (v0.3.20, Dec 7, 2026); context: magnitude@61035d0bb25b (d05)

## Claim audit
| Claim | Status | Evidence |
|---|---|---|
| Hardware is Apple Silicon (M2/M4/M5 Pro mini), NVIDIA (RTX 3060/3090/5090, DGX Spark) only | CONFIRMED | Machines section: "RTX 3090 (24 GB): plus 64 GB system RAM, PCIe 4.0 SSD. DGX Spark: 128 GB unified memory, Internal SSD." |
| Any AMD ROCm/Instinct or Zen 5 EPYC AVX-512 rows | NOT-FOUND-IN-SOURCE | grep for AMD/ROCm/Instinct/EPYC = 0 hits |
| Baseline engine (llama.cpp/MLX) | NOT-FOUND-IN-SOURCE | Engine: "Magnitude at its default settings..." only; no comparator, no ratios |
| Workload | CONFIRMED | "4k-token coding prompt (BigCodeBench), single stream, prompt cache off, with speculative decoding on" |
| Greenwald 2x prefill / 2x long-ctx decode / 20-30% short decode (intake-3992) | NOT-FOUND-IN-SOURCE | Page has no speedups, no long-context workload (4k only). Neither corroborates nor contradicts. |

Numbers (tok/s prefill/decode): Qwen 4 35B A3B NVFP4 — 5090 14,696/710; 3090 4,294/277; Spark 3,477/162; M5 Pro 2,176/99. Inkling 2 Mini NVFP4 — 5090 12,815/452. Qwen 3.8 Flash Next Q2_0 (66 GB) — 5090 3,605/179. DeepSeek V4.1 Flash IQ2_XXS (249 GB) — Spark 451/46; 5090 578/31; 3090 293/15. GLM 5.3 Flash UD-IQ2_XXS — Spark 889/36. Quants: NVFP4, Q2_0, IQ3_S, IQ2_XXS, UD-IQ2_XXS. Medians, whole-number rounded; some rows are older versions (v0.3.7/0.3.12/0.3.15).

## Hardware applicability
- MI210 gfx90a: no native FP4/FP8, so NVFP4 rows are irrelevant; no AMD data at all. 
- EPYC 9655: no CPU-only rows; all rows use GPU/unified memory plus SSD streaming. Nothing transfers to NPS4 DDR5 decode.
- Versus v13.1@b50185a54: no comparison possible (no llama.cpp baseline). Not rechecked in code; page-only dive.

## Tier-2b adversarial
Entirely vendor/promoter self-report; single stream, speculative decoding on (drafter varies per model, confounding), no variance reported, SSD-streaming results depend on drive. Not independent evidence.

## Derived-Actionables Ledger
- W1A-A1: Do not use page as baseline; self-measure on MI210/EPYC if ever pursued. Owner: handoffs/active/autokernel-akx-program.md. knowledge-only.
- W1A-A2: Decline NVFP4 relevance (no FP4 on gfx90a). Owner: none. decline.

## Dive-Surfaced Sources
None. No URLs or arXiv IDs appear in the extracted page text.

Artifact audit: clean
