---
schema: epyc.brief.v1
id: COLAB-AUTOCLIMB-SDPO-RUBRIC-RL-1
box_text_sha: t:5940df99e0062894
author: intake
written: '2026-12-31'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:handoffs/active/autopilot-program.md
- epyc-root:research/deep-dives/intake-20261231-dec31/stage3-plan.md
approach: '1) Configure a capped 4B AutoClimb rubric-RL run on Colab S4 GPU (budget 4-6 G4-h, 1 GPU, 24h Drive checkpoint/resume,
  20/10 smoke; distinct from blocked Qwen4 own-harness RL) combining compiler and verifier rubric rewards with our promoted
  SDPO (lam=1) uniform-rank LoRA recipe (EIR@7fbfde47b) and EIR@9cee56a7f stability gates.

  2) Log per-step reward variance, KL drift, TAM discard counters, and exact CU consumption, exporting a SHA-256-verified
  GGUF LoRA.

  3) Validate locally on held-out task success, Pass@1, Pass@8, full-vocab KLD, and tok/s, filing Colab and local receipts
  in epyc-inference-research.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_colab_autoclimb_sdpo_rubric_rl.py
new_tests:
- tests/test_colab_autoclimb_sdpo_rubric_rl.py
non_goals:
- Capped 4B pilot only; never attempt blocked Qwen4 own-harness RL or perturb live E24 AutoPilot.
tier: sol
grounded:
  at: '2026-12-31'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: cbd96eff3eaa1eaa83b36d546157a347128418a8
    epyc-root:handoffs/active/autopilot-program.md: 61b4ca26dd2a2eb53a57cd2a0d41e09786a38c81
    epyc-root:research/deep-dives/intake-20261231-dec31/stage3-plan.md: 71d7329220d34f5f63ecb42a347784403b077dee
---
