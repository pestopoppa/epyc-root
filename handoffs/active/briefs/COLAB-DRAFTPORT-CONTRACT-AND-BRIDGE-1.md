---
schema: epyc.brief.v1
id: COLAB-DRAFTPORT-CONTRACT-AND-BRIDGE-1
box_text_sha: t:9833f42ce9741ca5
author: intake
written: '2026-12-24'
accepted: owner
where:
- epyc-inference-research:scripts/colab_prep/df2_colab_trainer.py@478a77892
- epyc-inference-research:scripts/speculative/dflash2_ft/df2_model.py@478a77892
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:research/deep-dives/intake-20261224-dec24/w0l.md
approach: '1) Patch the training exporter and model definition so an optional affine projection layer keeps its additive bias
  vector and maps target hidden states into donor embedding width ahead of normalization, paired with target-generated calibration
  sequences. 2) Author a lightweight standalone token-alignment bridge matching character boundary offsets plus a strict residual
  checker tested on synthetic vocabulary mismatches. 3) Append the approved policy clarification to the Colab handoff distinguishing
  small reusable affine adapters from full-model drafter runs, then verify packaging dry-runs offline with zero GPU spend.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_colab_draftport_contract_bridge.py
new_tests:
- tests/test_colab_draftport_contract_bridge.py
non_goals:
- Do not provision any Colab GPU or spend any Colab CU in this 0-CU preparation box.
tier: luna
grounded:
  at: '2026-12-24'
  blobs:
    epyc-inference-research:scripts/colab_prep/df2_colab_trainer.py@478a77892: af85a6a7e90fc5acb2dd93fbb4f7698734bfb0af
    epyc-inference-research:scripts/speculative/dflash2_ft/df2_model.py@478a77892: 875c151e4e1a83ce34136dfe578162e5be08aaab
    epyc-root:handoffs/active/colab-training-program.md: fb52088824a5f7a1fb2686009472a18fc561cfd5
    epyc-root:research/deep-dives/intake-20261224-dec24/w0l.md: 15e7f177dc0cd469936d592c69356ecf00122248
---
