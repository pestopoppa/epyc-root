---
schema: epyc.brief.v1
id: MEMRL-VENN-TOPUP-1
box_text_sha: t:937e68551fa62609
author: owner
written: '2026-12-15'
accepted: auto
where:
- /mnt/raid0/llm/tmp/venn_calibration_disjoint_20261215/calibration.jsonl
approach: 'Collect strictly disjoint eligible rows during a post-Wave-16 pit-stop, recalibrate, verify the manifest gate,
  and promote the artifact.

  '
acceptance: Calibration manifest reports gate_pass=True with ece_upper_bound<=0.05 and venn_bilinear_head.npz promoted.
non_goals: []
tier: local
grounded:
  at: '2026-12-15'
  blobs:
    epyc-root:/mnt/raid0/llm/tmp/venn_calibration_disjoint_20261215/calibration.jsonl: c6143501773bf8119ef34a781e61b1246b1b648d
---
