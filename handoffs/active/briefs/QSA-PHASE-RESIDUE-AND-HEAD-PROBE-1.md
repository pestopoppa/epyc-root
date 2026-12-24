---
schema: epyc.brief.v1
id: QSA-PHASE-RESIDUE-AND-HEAD-PROBE-1
box_text_sha: t:757da2a4d303e257
author: intake
written: '2026-12-24'
accepted: owner
where:
- epyc-inference-research:scripts/analysis/qsa_liger_grouping_recall_screen.py@478a77892
- epyc-root:handoffs/active/long-context-program.md
- epyc-root:research/deep-dives/intake-20261224-dec24/w0g.md
- epyc-root:research/deep-dives/intake-20261224-dec24/w1k.md
approach: '1) Build synthetic needle-placement sweeps stepping insertion positions across modular block offsets (period 4
  with padding shifts on Qwen4 at 32K/64K, period 8 on DeepSeek-V4.1) to expose periodic blind spots invisible to uniform
  spacing. 2) Score individual attention heads against an exact unpruned attention-mass reference alongside randomized and
  copy-echo baselines to identify genuine retrieval specialists. 3) Evaluate per-head retained mass across layers on saved
  sparse-candidate compaction captures to confirm follower heads do not silently collapse.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_qsa_phase_residue_head_probe.py
new_tests:
- tests/test_qsa_phase_residue_head_probe.py
non_goals:
- Do not promote any numeric claims from stage1-unverified pdf_fallback intake-4531 (use solely as qualitative probe motivation).
tier: luna
grounded:
  at: '2026-12-24'
  blobs:
    epyc-inference-research:scripts/analysis/qsa_liger_grouping_recall_screen.py@478a77892: a2cdfb676e85f3e38e28f5c090b519dcda268cae
    epyc-root:handoffs/active/long-context-program.md: dee4821aec47289d52436df46cacd58323dac104
    epyc-root:research/deep-dives/intake-20261224-dec24/w0g.md: 87ed3f162452314fc4658334b5e9cea19fc929a8
    epyc-root:research/deep-dives/intake-20261224-dec24/w1k.md: 83fc6d6cc2ebea5218c821c9b333921908d1e1e9
---
