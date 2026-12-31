---
schema: epyc.brief.v1
id: COLAB-STABLEREINFORCE-TAM-VS-SDPO-1
box_text_sha: t:2bf7491ebb1a2458
author: intake
written: '2026-12-31'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:research/deep-dives/intake-20261231-dec31/stage3-plan.md
approach: '1) Configure one shared 4B head-to-head RL comparison on Colab S4 GPU (budget 2-3 G4-h, 1 GPU, 24h Drive checkpoint/resume,
  20/10 smoke) pitting StableReinforce + Tail-Aware Masking (using EIR@9cee56a7f TAM and pass@64 gates) directly against our
  promoted SDPO (lam=1) recipe (EIR@7fbfde47b) on matched verifiable rollouts, identical prompt templates, and uniform LoRA
  ranks.

  2) Record matched reward stability curves, deletion ledgers, sampler-learner KL, held-out accuracy, Pass@1/Pass@8/Pass@64,
  and exact CU spend, exporting SHA-256-verified GGUF LoRAs for both arms.

  3) Run local MI210/EPYC KLD and tok/s parity checks on the exported LoRAs and file the comparative receipt in epyc-inference-research.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_colab_stablereinforce_tam_vs_sdpo.py
new_tests:
- tests/test_colab_stablereinforce_tam_vs_sdpo.py
non_goals:
- Head-to-head 4B pilot only (hard cap 2-3 G4-h); strictly matched rollouts and uniform LoRA ranks.
tier: sol
grounded:
  at: '2026-12-31'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: cbd96eff3eaa1eaa83b36d546157a347128418a8
    epyc-root:research/deep-dives/intake-20261231-dec31/stage3-plan.md: 71d7329220d34f5f63ecb42a347784403b077dee
---
