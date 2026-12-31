---
schema: epyc.brief.v1
id: QUANT-COMPANION-TAIL-METRICS-AND-PANSOPHIA-1
box_text_sha: t:18ae9584dc198217
author: intake
written: '2026-12-31'
accepted: owner
where:
- epyc-root:handoffs/active/quantization-and-low-bit.md
- epyc-root:research/deep-dives/intake-20261231-dec31/w0_optiq_mitnc_quant.md
- epyc-root:research/deep-dives/intake-20261231-dec31/w1_mambamolt_optiq_codex.md
- epyc-root:research/deep-dives/intake-20261231-dec31/w2_aiter_pansophia_codex.md
approach: '1) Author a pure-Python standard-library scoring utility derived strictly from the MIT-licensed commit (with hard
  process isolation from any non-commercial external repos) computing total variation, worst-decile and worst-percentile conditional
  value at risk, high-margin argmax disagreements, and truncated log-probability distance with explicit lower-bound tagging
  and non-finite exit guards.

  2) Inspect dataset licensing metadata for the multilingual calibration corpus, record a source-by-source provenance table
  for local personal research evaluation without redistribution, and write a clean prompt-loader adapter supporting balanced
  versus multilingual calibration splits.

  3) Validate exact metric formulas against a controlled synthetic benchmark containing one thousand token positions and ten
  planted top-token flips, confirming exit codes and schema integrity.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_quant_companion_tail_metrics_pansophia.py
new_tests:
- tests/test_quant_companion_tail_metrics_pansophia.py
non_goals:
- ZERO code/formula reuse from MITNC-1.0/OptiQ-RG-1.0 optiq; zero redistribution of Pansophia data; pure-CPU offline work.
tier: sol
grounded:
  at: '2026-12-31'
  blobs:
    epyc-root:handoffs/active/quantization-and-low-bit.md: c0eef18b72f79198ce096488970e17ef9bf61c93
    epyc-root:research/deep-dives/intake-20261231-dec31/w0_optiq_mitnc_quant.md: 7204da365968d7834c6aadd9abc5160fd31b8f92
    epyc-root:research/deep-dives/intake-20261231-dec31/w1_mambamolt_optiq_codex.md: 28705cae0caee6d915c734009f2fcb5ca793644d
    epyc-root:research/deep-dives/intake-20261231-dec31/w2_aiter_pansophia_codex.md: 6a50a8691dc795aa9e3ca8125a6d4e753d12f4a9
---
