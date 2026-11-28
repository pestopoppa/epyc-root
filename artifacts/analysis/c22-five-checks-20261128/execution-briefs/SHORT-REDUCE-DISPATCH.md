---
schema: epyc.brief.v1
id: SHORT-REDUCE-DISPATCH
box_text_sha: t:7c56a20a8b19d32e
author: owner
written: '2026-11-28'
accepted: auto
where:
- epyc-root:research/deep-dives/intake-nov28-gdn-serving/stage3-plan.md
- epyc-root:artifacts/operator/ratify_c22_champion_20261126.json
approach: 'Reuse the GDN audit capture and exact operation-to-kernel mappings across dense and MoE workloads. Keep standalone
  reductions distinct from fused internal arithmetic and require complete shape coverage before declaring zero. Nominate one
  thread per row only where the specific eligible reduction share clears matching local noise.

  '
acceptance: SHORT-REDUCE-DISPATCH.json records exact eligible calls, shape and dispatch joins, summed observed time and full-request
  upper bounds, including complete zero coverage or explicit unresolved bins.
non_goals:
- production changes or a qualified speed/default claim from source or discovery evidence
tier: local
grounded:
  at: '2026-11-28'
  blobs:
    epyc-root:research/deep-dives/intake-nov28-gdn-serving/stage3-plan.md: 65c43da18ab0a6951650b6c45cee607efb8c1c35
    epyc-root:artifacts/operator/ratify_c22_champion_20261126.json: cd69201c9860801c52761d1418646dd4499c8dd0
---
