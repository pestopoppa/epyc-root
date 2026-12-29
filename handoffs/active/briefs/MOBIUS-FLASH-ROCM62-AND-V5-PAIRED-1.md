---
schema: epyc.brief.v1
id: MOBIUS-FLASH-ROCM62-AND-V5-PAIRED-1
box_text_sha: t:63e17fec9d0c3023
author: intake
written: '2026-12-29'
accepted: owner
where:
- epyc-root:handoffs/active/routing-program.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k0_colabfold_mobius.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k1_mobius_contracts.md
- epyc-orchestrator:orchestration/launch_manifest.yaml@ecc70ee5e
- epyc-orchestrator:scripts/analysis/eval_dm_lora_val_ab.py@ecc70ee5e
approach: '1) Spin up a standalone virtual environment targeting AMD HIP 6.2 without disturbing production services; fetch
  both BF16 and packed-4-bit model weights, run a forward-pass numerical check against a host reference tensor dump on thirty-two
  fixed inputs, and abort cleanly if any custom kernel or linear layer raises an unsupported operator fault.

  2) Construct an offline evaluation harness that queries both incumbent routing ports plus the candidate full-precision,
  quantized, and LoRA-adapted checkpoints over identical prompt manifests, capturing calibrated probabilities, latency percentiles,
  and peak device memory footprint.

  3) Compute clustered bootstrap intervals, pairwise disagreement matrices between candidates and incumbents, and a topology
  decision table comparing single-port replacement, unified single-process adapter multiplexing, and dual-model actor-critic
  ensembling.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_mobius_flash_rocm62_v5_paired.py
new_tests:
- tests/test_mobius_flash_rocm62_v5_paired.py
non_goals:
- Never alter live GPU[0] :8197/:8198 servers or sealed v14.2.1 binaries during evaluation.
tier: sol
grounded:
  at: '2026-12-29'
  blobs:
    epyc-root:handoffs/active/routing-program.md: 09712ab3c59933f0c0536da96b7d9e8d9e45b10f
    epyc-root:research/deep-dives/intake-20261229-dec29/k0_colabfold_mobius.md: 3dcf9a66baf4884c77525ba5e9797a71ace51188
    epyc-root:research/deep-dives/intake-20261229-dec29/k1_mobius_contracts.md: e0150a1c667c44f581349cf274cfc3d07469e671
    epyc-orchestrator:orchestration/launch_manifest.yaml@ecc70ee5e: 9a9ca7a1dc43986cc2600cae91c8c5b4f4d7bd6a
    epyc-orchestrator:scripts/analysis/eval_dm_lora_val_ab.py@ecc70ee5e: b314dd492bf69c66405ac93f04f5e7461a69f37c
---
