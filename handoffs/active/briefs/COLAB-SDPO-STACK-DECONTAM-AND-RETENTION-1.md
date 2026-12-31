---
schema: epyc.brief.v1
id: COLAB-SDPO-STACK-DECONTAM-AND-RETENTION-1
box_text_sha: t:2e88abfb347d11ab
author: intake
written: '2026-12-31'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:research/deep-dives/intake-20261231-dec31/w0_evimap_lorarank.md
- epyc-root:research/deep-dives/intake-20261231-dec31/w1_evimap_lora_code.md
approach: '1) Update our off-host training preparation tooling for the existing stacked-adapter pilot so every transformer
  layer uses an identical rank-sixteen low-rank configuration by default and training token counters track strictly supervised
  assistant response tokens.

  2) Implement a four-pass corpus hygiene filter removing source-level overlaps, exact normalized hashes, approximate n-gram
  matches, and within-split duplicates against held-out benchmarks while emitting per-stage drop counts.

  3) Add a retention evaluator reporting forward acquisition, backward drift, net gain, and exact pass counts on prior instruction
  and tool-calling guard suites across two fixed seeds, ensuring the base stage stays deployable if guard checks slip, and
  validate the bundle offline.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_colab_sdpo_stack_decontam_retention.py
new_tests:
- tests/test_colab_sdpo_stack_decontam_retention.py
non_goals:
- 0.00 CU pure-CPU Colab prep package only; do not duplicate open COLAB-SDPO-LORA-STACK-PILOT-1.
tier: sol
grounded:
  at: '2026-12-31'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: cbd96eff3eaa1eaa83b36d546157a347128418a8
    epyc-root:research/deep-dives/intake-20261231-dec31/w0_evimap_lorarank.md: be2a1c3e8bac09efaac9d36c026700a3de243ffb
    epyc-root:research/deep-dives/intake-20261231-dec31/w1_evimap_lora_code.md: ca54305e35eb9c2c8d9b2d50246eeff5e12ab5bf
---
