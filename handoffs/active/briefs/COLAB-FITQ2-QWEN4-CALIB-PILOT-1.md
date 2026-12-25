---
schema: epyc.brief.v1
id: COLAB-FITQ2-QWEN4-CALIB-PILOT-1
box_text_sha: t:5df5e6c78d82ad60
author: intake
written: '2026-12-25'
accepted: owner
where:
- epyc-inference-research:scripts/colab_prep/colab_common.py@478a77892
- epyc-inference-research:scripts/colab_prep/validate_colab_package.py@478a77892
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:research/deep-dives/intake-20261225-dec25/w0a.md
- epyc-root:research/deep-dives/intake-20261225-dec25/w1a.md
approach: '1) Verify QUANT-FITQ2-ZEN5-DECODE-BENCH-1 emitted a GO decision on Zen 5 AVX-512 VNNI decode speed before provisioning
  any Colab GPU. 2) Run Morrowmake/fitq CUDA trellis calibration on Qwen4-35B-A3B at ~3 bpw on Colab Blackwell G4 with Drive
  checkpointing and a strict <=4 G4-h cap, tearing down immediately on completion. 3) Download the ~3 bpw checkpoint to EPYC
  and measure full-vocab KLD and T4 holdout accuracy versus Q4_K_M, EXL3, and AtomicChat AD-v2.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_colab_fitq2_qwen4_pilot.py
new_tests:
- tests/test_colab_fitq2_qwen4_pilot.py
non_goals:
- Do not spend any Colab CU if QUANT-FITQ2-ZEN5-DECODE-BENCH-1 returns NO_GO.
tier: luna
grounded:
  at: '2026-12-25'
  blobs:
    epyc-inference-research:scripts/colab_prep/colab_common.py@478a77892: 2ce869d3207ff4d06f45cfc514d0bdddda41e19c
    epyc-inference-research:scripts/colab_prep/validate_colab_package.py@478a77892: 5bfac9c59796b0e07d055b6d10289140576383d7
    epyc-root:handoffs/active/colab-training-program.md: c53012bb191d6c1a0a8091eb97ba94a98e7ce625
    epyc-root:research/deep-dives/intake-20261225-dec25/w0a.md: d7624ab137b3a73f12a5ed7901e50f9a1fb597d1
    epyc-root:research/deep-dives/intake-20261225-dec25/w1a.md: 1b57a8c110327d243bc5b8a012904079b9460dea
---
