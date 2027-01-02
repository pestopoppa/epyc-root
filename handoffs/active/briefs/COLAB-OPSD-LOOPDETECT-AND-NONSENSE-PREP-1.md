---
schema: epyc.brief.v1
id: COLAB-OPSD-LOOPDETECT-AND-NONSENSE-PREP-1
box_text_sha: t:d4351fef16bdf24b
author: intake
written: '2027-01-02'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w0_clipped_sd.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w1_opsd_2609.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w1_opsd_2611.md
approach: '1) Implement the period-2-to-50 terminal repetition-loop detector and disagreement/entropy telemetry counters inside
  our Colab preparation scripts.

  2) Wire the 227-token nonsense-teacher control arm and 106-word lexical shift scorer so future distillation ablations separate
  genuine teaching from gradient-reversal artifacts.

  3) Rescore existing archived SDPO rollouts offline on CPU and pass unit tests before unblocking the Colab ablation.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_colab_opsd_loopdetect_prep.py
new_tests:
- tests/test_colab_opsd_loopdetect_prep.py
non_goals:
- Zero Colab CU spend and zero GPU usage; pure offline Python instrumentation.
tier: sol
grounded:
  at: '2027-01-02'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: 5157c58ea33621528a8ddec1b27670f0936a9e75
    epyc-root:research/deep-dives/intake-20270102-jan02/w0_clipped_sd.md: bcc3b527a5327be4a6d647cdb44e516429adb33d
    epyc-root:research/deep-dives/intake-20270102-jan02/w1_opsd_2609.md: 3ff52346c46186537571658e044570d310f06a2e
    epyc-root:research/deep-dives/intake-20270102-jan02/w1_opsd_2611.md: d96c901872ea3ba8f4569ac0e2e4194f54d934c5
---
