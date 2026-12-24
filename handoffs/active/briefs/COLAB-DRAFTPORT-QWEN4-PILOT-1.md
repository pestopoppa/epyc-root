---
schema: epyc.brief.v1
id: COLAB-DRAFTPORT-QWEN4-PILOT-1
box_text_sha: t:d717638b5135954c
author: intake
written: '2026-12-24'
accepted: owner
where:
- epyc-inference-research:scripts/colab_prep/df2_colab_trainer.py@478a77892
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:research/deep-dives/intake-20261224-dec24/w0l.md
approach: '1) After COLAB-DRAFTPORT-CONTRACT-AND-BRIDGE-1 passes, launch an autonomous Blackwell G4 Colab run capped at <=2
  G4-h (~7-30 CU) fitting a Drive-checkpointed affine ridge bridge from a frozen Qwen3/DFlash2 donor drafter onto released
  Qwen4-35B-A3B (source and target weights frozen). 2) Export the adapted GGUF, terminate the Colab runtime cleanly back to
  0.00 CU/hr, and pull artifacts locally. 3) Run full-vocab KLD and paired MI210/EPYC ABBA throughput versus AR and native
  Qwen4 drafter to emit a clean GO/NO_GO decision.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_colab_draftport_qwen4_pilot.py
new_tests:
- tests/test_colab_draftport_qwen4_pilot.py
non_goals:
- Do not exceed 2.0 G4-h (30 CU) or unfreeze donor/target transformer weights during this affine-only pilot.
tier: luna
grounded:
  at: '2026-12-24'
  blobs:
    epyc-inference-research:scripts/colab_prep/df2_colab_trainer.py@478a77892: af85a6a7e90fc5acb2dd93fbb4f7698734bfb0af
    epyc-root:handoffs/active/colab-training-program.md: fb52088824a5f7a1fb2686009472a18fc561cfd5
    epyc-root:research/deep-dives/intake-20261224-dec24/w0l.md: 15e7f177dc0cd469936d592c69356ecf00122248
---
