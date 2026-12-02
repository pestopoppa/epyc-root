---
schema: epyc.brief.v1
id: AKX-EVALRATE-LINEAGE-1
box_text_sha: t:1f30e5cdc2fdda26
author: intake
written: '2026-12-02'
accepted: owner
where:
- epyc-inference-research:scripts/kernel_rnd/autokernel/qd_niche_archive.py
- epyc-inference-research:tests/test_akx_qd_niche_archive.py
approach: 'Add throughput counters (evaluated-candidates/hour, build/lock wait share) and explicit parent_id / one-direction-prompt
  / stepping-stone fields to the clean-room MAP-Elites qualification archive landed in AKX-QD-NICHE-ARCHIVE-1, enforcing external-only
  correctness admission (zero autonomous loop launch; respects op-ak-hold).

  '
acceptance: 'Verified unit tests: pytest tests/test_akx_qd_niche_archive.py passes with new eval-rate, lock-wait, parent_id
  lineage, stepping-stone retention, and external-oracle fixtures, and offline replay over retained data/c26-campaign-20261130
  logs emits evaluated-candidates/hour and lineage-depth JSON with zero GPU usage.'
non_goals: []
tier: local
grounded:
  at: '2026-12-02'
  blobs:
    epyc-inference-research:scripts/kernel_rnd/autokernel/qd_niche_archive.py: f5bbbc2ab5f8c9f0cb41de04aef67ff99cdbd016
    epyc-inference-research:tests/test_akx_qd_niche_archive.py: da9fc53268ab05e9846d795bfd6b96a700153ab9
---
