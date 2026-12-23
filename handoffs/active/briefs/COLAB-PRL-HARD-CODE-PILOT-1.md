---
schema: epyc.brief.v1
id: COLAB-PRL-HARD-CODE-PILOT-1
box_text_sha: t:1805c7e2eeb6c3f0
author: intake
written: '2026-12-23'
accepted: owner
where:
- epyc-inference-research:scripts/colab_prep/distill_dwc_cdopd_trainer.py@478a77892
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:research/deep-dives/intake-20261223-dec23/w0b.md
- epyc-root:research/deep-dives/intake-20261223-dec23/w1b.md
approach: '1) Package the audited >=200 all-fail coding problems + disjoint holdout and pass a mandatory 20-step interrupt-at-10
  Drive checkpoint resume smoke on an autonomous 96 GB Blackwell G4 runtime via colab_public_api.py. 2) Run matched-rollout
  QLoRA training across three arms (PRL spike-aware G_jump/G_leak teacher + surprisal-gated imitation; JOLT+ shared-weight
  teacher-KL + student return; naive privileged-SFT baseline) with an N/2 futility check and a regex shortcut-leak kill gate.
  3) Export GGUF LoRA adapters, immediately DELETE the Colab runtime to 0.00 CU/hr, and evaluate locally on MI210/EPYC against
  both hard holdout coding tasks, an easy-retention slice, and full-vocabulary KLD.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_distill_dwc_cdopd_prl_jolt.py
new_tests:
- tests/test_distill_dwc_cdopd_prl_jolt.py
non_goals:
- Do not unblock Qwen4 own-harness multi-turn RL (remains BLOCKED by HARNESS-ADAPTER-LOCAL-PILOT-1 -8.00 pp NO_GO) or exceed
  the 10 G4-h cap.
tier: terra
grounded:
  at: '2026-12-23'
  blobs:
    epyc-inference-research:scripts/colab_prep/distill_dwc_cdopd_trainer.py@478a77892: 4a1d1340fe0ab6fc7a43b9056ce7c946dbfcb772
    epyc-root:handoffs/active/colab-training-program.md: 3fc5dfec17155a622516b86b8bc2e246d38e1737
    epyc-root:research/deep-dives/intake-20261223-dec23/w0b.md: d741fbf35891c2348377f284bc6871c7bef9aca0
    epyc-root:research/deep-dives/intake-20261223-dec23/w1b.md: 8bc88c404408868c0d9a1c0013fa35d6efa8970e
---
