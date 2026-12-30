---
schema: epyc.brief.v1
id: KRN-LES-DS41F-LOOKAHEAD-AND-PREFILL-SPLIT-1
box_text_sha: t:04dcea2aa63e10c0
author: intake
written: '2026-12-30'
accepted: owner
where:
- epyc-root:handoffs/active/cpu-decode-roofline-program.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w1_minicpm_les_duflex.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w0_llmasm_mitnc.md
approach: '1) Run an offline CPU-only DS41F-1214 router trace (200 prompts) capturing per-layer hidden states and true top-k
  expert IDs, then score MIT OpenBMB LES cross-layer prediction (layer L hidden projected through layer L+1 router) and decode-expert
  cache hit rates against a >=75% trigger for M2 resident-first hybrid MoE.

  2) Extend epyc-inference-research layer_us replay cleanly to prefill token/expert fan-out, explicit activation-gather and
  launch/join costs, and requantization-boundary relative-error tails.

  3) Author an independent clean-room crossover analysis comparing direct-unpack vs decode-once CPU row reuse on AVX-512/VNNI
  grouped-expert shapes (strictly Codex-only, zero code/ASM/test reuse from MITNC-1.0 llm.asm).

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_krn_les_ds41f_lookahead_prefill_split.py
new_tests:
- tests/test_krn_les_ds41f_lookahead_prefill_split.py
non_goals:
- Strictly Codex-only clean-room analysis (zero Claude exposure to MITNC-1.0 llm.asm; zero verbatim code copy).
tier: sol
grounded:
  at: '2026-12-30'
  blobs:
    epyc-root:handoffs/active/cpu-decode-roofline-program.md: f15ef00f15ba61eda462ca5b54e1ccccbcaae5ee
    epyc-root:research/deep-dives/intake-20261230-dec30/w1_minicpm_les_duflex.md: e98722d35c304d62532dd3e7fc6720b45e645ef6
    epyc-root:research/deep-dives/intake-20261230-dec30/w0_llmasm_mitnc.md: 26bf21936f41f8c13a741259f04ae854a9bc3a4a
---
