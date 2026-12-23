---
schema: epyc.brief.v1
id: COLAB-PRL-JOLT-ZERO-CU-AUDIT-1
box_text_sha: t:ddff7cece0791fdd
author: intake
written: '2026-12-23'
accepted: owner
where:
- epyc-inference-research:scripts/colab_prep/distill_dwc_cdopd_trainer.py@478a77892
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:research/deep-dives/intake-20261223-dec23/w0b.md
- epyc-root:research/deep-dives/intake-20261223-dec23/w1b.md
approach: '1) Scan existing AutoPilot journal JSONL shards locally on spare CPU cores to count coding problems where all student
  attempts failed yet deterministic privileged hints (passing sibling code, verifier trace, or gold patch) exist on disk,
  verifying whether >=200 tasks exist before spending Colab CU. 2) Compute per-token NLL and smooth-max spike quantiles over
  our existing distillation rows to test whether reachable PRL demonstrations naturally fall under the 0.5 bits/tok G1 kill
  floor, emitting an explicit operator ruling brief rather than weakening G1 silently. 3) Add a configurable sigmoid surprisal-gating
  loss arm (down-weighting unreachable tokens, inverting DWC) and per-step reverse-KL drift monitoring into distill_dwc_cdopd_trainer.py
  with synthetic unit tests.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_distill_dwc_cdopd_prl_jolt.py
new_tests:
- tests/test_distill_dwc_cdopd_prl_jolt.py
non_goals:
- Do not provision Colab GPUs or burn any Colab CU in this audit box, and do not silently relax G1 without explicit operator
  approval.
tier: luna
grounded:
  at: '2026-12-23'
  blobs:
    epyc-inference-research:scripts/colab_prep/distill_dwc_cdopd_trainer.py@478a77892: 4a1d1340fe0ab6fc7a43b9056ce7c946dbfcb772
    epyc-root:handoffs/active/colab-training-program.md: 3fc5dfec17155a622516b86b8bc2e246d38e1737
    epyc-root:research/deep-dives/intake-20261223-dec23/w0b.md: d741fbf35891c2348377f284bc6871c7bef9aca0
    epyc-root:research/deep-dives/intake-20261223-dec23/w1b.md: 8bc88c404408868c0d9a1c0013fa35d6efa8970e
---
