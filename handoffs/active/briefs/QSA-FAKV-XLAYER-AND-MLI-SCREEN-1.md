---
schema: epyc.brief.v1
id: QSA-FAKV-XLAYER-AND-MLI-SCREEN-1
box_text_sha: t:2037fb11b945aed1
author: intake
written: '2026-12-24'
accepted: owner
where:
- epyc-inference-research:scripts/analysis/uniprefill_qsa_retention_screen.py@478a77892
- epyc-root:handoffs/active/long-context-program.md
- epyc-root:research/deep-dives/intake-20261224-dec24/w0g.md
- epyc-root:research/deep-dives/intake-20261224-dec24/w1l.md
approach: '1) Write an offline linear-algebra evaluator over our existing dense-27B long-context tensor dumps computing rank-1
  complex reduced-rank singular-value retention across multi-layer windows (M=1,2,4) and emitting a binary pass/fail gate
  artifact before any Colab spend. 2) Write a trace-overlap analyzer reading saved sparse-attention index logs to measure
  step-by-step Jaccard similarity and top-k recall between adjacent transformer layers, gating future dual-stream overlap
  engineering. 3) Cover both offline evaluators with deterministic unit tests on spare host cores with zero GPU usage.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_qsa_fakv_xlayer_and_mli_screen.py
new_tests:
- tests/test_qsa_fakv_xlayer_and_mli_screen.py
non_goals:
- Do not launch Colab GPUs (M2) or modify HIP stream scheduling (M3) in this 0-CU offline screening box.
tier: luna
grounded:
  at: '2026-12-24'
  blobs:
    epyc-inference-research:scripts/analysis/uniprefill_qsa_retention_screen.py@478a77892: 3b21ba331f1a51d85544c56cb65ebb880ce9fa20
    epyc-root:handoffs/active/long-context-program.md: dee4821aec47289d52436df46cacd58323dac104
    epyc-root:research/deep-dives/intake-20261224-dec24/w0g.md: 87ed3f162452314fc4658334b5e9cea19fc929a8
    epyc-root:research/deep-dives/intake-20261224-dec24/w1l.md: 82dfaf3ca24d325535015d72f4e4336520adf3c7
---
