# Dec 8, 2026 Morning Brief — Operator Decision & Highlight Summary

## Highest-Impact Verified Findings
1. **MI210 `Q2_0` HIP gap (`w2b`, `opus`):** Local HIP backend (`184b8c9` / `4db1a4c`) has no `Q2_0` kernel; `GSQ-IQ3_XXS`'s 38 `Q2_0` tensors (6.59 GiB `ffn_down_exps`) fall back to CPU, likely confounding Dec 7's `35.13 vs 67.24 t/s` MI210 run (`P2 / HIP-Q2-0-PLACEMENT-AUDIT-1`).
2. **Qwen4 MTP `1207` & DFlash2 `attn_mix` tap (`D01`, `D06`, `w3a`):** Local Qwen4 MTP Q8_0 (`665a2bdf…`) is pre-1207 (`ggml-org` published `26cf4dec…`; `c93e56b` is README-only). Local `qwen4exp.cpp` hard-codes `mean` (right for incoai Flash-Next, wrong for RadixArk `attn_mix`, which jumps code acceptance `3.35→4.96` and `109.6→144.3 t/s` in gist `intake-3750`).
3. **`OBLITERATED` swap disqualified (`D07`, `opus`):** Published weights are **858,624,768 parameters short of stock** (missing the MTP block), drop GPQA `143→135/198` at equal budget, and lack `enable_thinking` → **declined under K1**. Optional isolated tool-free GLP hook in `qwen4exp.cpp` awaits operator K1 exception (`P8`).
4. **Hardware-verified declines saving compute (`D03`, `D04`, `w2b`, `w2c`):** RegLUT (batched ternary only, `1.00–1.10×` x86, no AVX-512), CodeGEMM (overflows 64 KB LDS), SealKV/CPTC decode kernels (128 KiB LUT / ALU-bound `0.62×` INT4), ExLlamaV3 v1.7.1 (wave32-only, excludes CDNA), and Intel offload's dual-socket-only uncore drop.
5. **Correctness & eval guards (`D01`, `D02`, `D04`, `D05`, `D10`, `D12`):** v11 `topk-moe-asm-gfx90a.cu:303` repeats IDs on all-NaN rows (fixed in champion); Basalt v0.7.1 >2K HC overlap guard regression; 2,048-tok KLD drift check; Jet-QSparse aggregation + non-termination gate; Qwen-Audio-Jev pairwise judge order-swap; RouteMatrix best-in-pool/shuffle & SkillsBench simple-rewrite controls.

## Stage-3 Plan Pending Approval
See [`stage3-plan.md`](stage3-plan.md) for all 8 packets (18 boxes: 7 `[inference]`, 9 `[non-inference]`, 2 `[operator-decision]`), 3 monitors, 6 closures, and full `format_version: 2` payload.
