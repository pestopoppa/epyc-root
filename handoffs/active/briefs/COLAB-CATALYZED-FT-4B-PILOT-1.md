---
schema: epyc.brief.v1
id: COLAB-CATALYZED-FT-4B-PILOT-1
box_text_sha: t:3aaa20cf89fc2194
author: intake
written: '2026-12-25'
accepted: owner
where:
- epyc-inference-research:scripts/colab_prep/colab_common.py@478a77892
- epyc-inference-research:scripts/colab_prep/validate_colab_package.py@478a77892
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:research/deep-dives/intake-20261225-dec25/w0t.md
- epyc-root:research/deep-dives/intake-20261225-dec25/w1n.md
approach: '1) Stage the ChenWu98/catalyzed-finetuning catalysis corpus and a focused local specialist target task on 1.7B
  first so wall-clock risk stays bounded under <=4 G4-h before authorizing any 4B step. 2) Run 300M-token catalysis donor
  adaptation followed by task SFT, extract the exact FP32 task delta, and sweep merge-scale lambda values transplanted strictly
  onto the matched target base (no raw-base grafting). 3) Evaluate new-task accuracy versus retained general-task capability
  locally and publish a GO/NO_GO receipt for 4B.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_colab_catalyzed_ft_pilot.py
new_tests:
- tests/test_colab_catalyzed_ft_pilot.py
non_goals:
- Do not attempt raw-base grafting (declined in K2) or exceed the 12 G4-h total cap.
tier: luna
grounded:
  at: '2026-12-25'
  blobs:
    epyc-inference-research:scripts/colab_prep/colab_common.py@478a77892: 2ce869d3207ff4d06f45cfc514d0bdddda41e19c
    epyc-inference-research:scripts/colab_prep/validate_colab_package.py@478a77892: 5bfac9c59796b0e07d055b6d10289140576383d7
    epyc-root:handoffs/active/colab-training-program.md: aa29562dd7b46608a6f4efb6dbf78051ae7a1156
    epyc-root:research/deep-dives/intake-20261225-dec25/w0t.md: 51436e3dee98aac0065ea44d0457253c10bef6df
    epyc-root:research/deep-dives/intake-20261225-dec25/w1n.md: ad26b9eb23220d2237fb09d55b9f2a428c978de4
---
