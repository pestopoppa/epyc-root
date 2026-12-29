---
schema: epyc.brief.v1
id: COLAB-MOBIUS-FLASH-DMLORA-V5-1
box_text_sha: t:be896a2327bf1f58
author: intake
written: '2026-12-29'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:handoffs/active/routing-program.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k0_colabfold_mobius.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k1_mobius_contracts.md
- epyc-orchestrator:scripts/analysis/eval_dm_lora_val_ab.py@ecc70ee5e
approach: '1) Stage the checksum-verified training and validation JSONL archives onto Google Drive, confirm zero sample leakage
  against downstream holdout manifests, and execute a short two-minute deterministic forward/backward smoke checking gradient
  flow exclusively through the injected low-rank weights while base backbone parameters remain frozen.

  2) Launch a strictly budgeted single-GPU fine-tuning script optimizing cross-entropy over the discrete decision output heads,
  saving periodic checkpoints and fitting post-hoc logit temperature scalars strictly on the validation split.

  3) Run an adapter-bypass sanity check confirming bit-exact base predictions when disabled, compute validation lift over
  the unadapted checkpoint, and bundle the resulting weights alongside cryptographic checksums.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_colab_mobius_flash_dmlora_v5.py
new_tests:
- tests/test_colab_mobius_flash_dmlora_v5.py
non_goals:
- Hard stop at <=1.5 G4-h (<=18 CU); never touch held-out T4-60 or sensitivity suites during training or calibration.
tier: sol
grounded:
  at: '2026-12-29'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: 5738df71581534ef52b78040febca38da8801519
    epyc-root:handoffs/active/routing-program.md: 09712ab3c59933f0c0536da96b7d9e8d9e45b10f
    epyc-root:research/deep-dives/intake-20261229-dec29/k0_colabfold_mobius.md: 3dcf9a66baf4884c77525ba5e9797a71ace51188
    epyc-root:research/deep-dives/intake-20261229-dec29/k1_mobius_contracts.md: e0150a1c667c44f581349cf274cfc3d07469e671
    epyc-orchestrator:scripts/analysis/eval_dm_lora_val_ab.py@ecc70ee5e: b314dd492bf69c66405ac93f04f5e7461a69f37c
---
