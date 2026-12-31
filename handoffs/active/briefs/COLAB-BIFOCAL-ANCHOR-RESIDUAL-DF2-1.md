---
schema: epyc.brief.v1
id: COLAB-BIFOCAL-ANCHOR-RESIDUAL-DF2-1
box_text_sha: t:f0dc118ddc56d157
author: intake
written: '2026-12-31'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:handoffs/active/speculative-decoding.md
- epyc-root:research/deep-dives/intake-20261231-dec31/stage3-plan.md
approach: '1) Prepare a Colab S4 GPU training package (budget 3-4 G4-h, 1 GPU, 24h Drive checkpoint/resume, mandatory 20/10
  smoke) training BIFOCAL grouped-query anchor residuals so Qwen4-35B-A3B DFlash2 reads distant target QSA KV slots to recover
  the >2,048-token acceptance cliff (pairing with SPEC-BIFOCAL-FARSLOT-AND-KV-BUDGET-1).

  2) Enforce assistant-token accounting, deterministic seeds, and exact CU burn logging while holding target weights frozen,
  exporting a SHA-256-verified GGUF drafter.

  3) Validate the exported GGUF drafter locally on MI210/EPYC measuring paired <2048 vs >2048 acceptance, tok/s, and full-vocab
  KLD, filing training and local receipts in epyc-inference-research.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_colab_bifocal_anchor_residual_df2.py
new_tests:
- tests/test_colab_bifocal_anchor_residual_df2.py
non_goals:
- Off-host Colab S4 training only (hard cap 3-4 G4-h); never alter sealed production servers prior to local KLD/ABBA GO.
tier: sol
grounded:
  at: '2026-12-31'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: cbd96eff3eaa1eaa83b36d546157a347128418a8
    epyc-root:handoffs/active/speculative-decoding.md: 2cb80c93daa714235f60f371031c81801f25c7a9
    epyc-root:research/deep-dives/intake-20261231-dec31/stage3-plan.md: 71d7329220d34f5f63ecb42a347784403b077dee
---
