---
schema: epyc.brief.v1
id: MODEL-VOLTRON-LFM3-GRAPHENE-CARRYOVER-1
box_text_sha: t:895e0a02c2211930
author: intake
written: '2026-12-18'
accepted: owner
where:
- epyc-root:handoffs/active/model-evaluation-queue.md
approach: 'Prepare the PRIMARY graphene-root LFM3-1.7B upgrade carryover packet (phone incumbent vs official LFM3-1.7B vs
  Voltron-1.4-mini standalone BF16/Q4_K_M/Q8_0, frozen templates/budgets, later private tasks, footprint/ABI/thermal plan)
  and a separate optional M8.5 ablation/provenance/decontamination/license/memory packet with a CPU reference for hash/gate/KL
  logic.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' tests/test_voltron_lfm3_packet.py
new_tests:
- tests/test_voltron_lfm3_packet.py
non_goals:
- Do not inherit BF16+M8.5 headline scores onto standalone GGUF or claim phone fit from 1.25 GB weight size.
tier: local
grounded:
  at: '2026-12-18'
  blobs:
    epyc-root:handoffs/active/model-evaluation-queue.md: 802c69400a07acba50fb5641eadc8d9ff1e83c57
quality_override: intake-stage4-new-box-brief
---
