---
schema: epyc.brief.v1
id: UFH-FREEHAND-METER-AND-TIMEOUT-1
box_text_sha: t:27a6be01fa444017
author: intake
written: '2026-12-03'
accepted: owner
where:
- epyc-orchestrator:src/features.py
- epyc-orchestrator:src/graph/helpers.py
approach: 'Register default-False feature flags in src/features.py and add a compact per-turn resource meter (context %, cached-prefix
  share, elapsed wall time, remaining tokens) plus bounded model-requested shell timeout clamping ([5s, policy_max_s]) in
  src/graph/helpers.py. Keep all local-role prescriptive scaffolding untouched to avoid the lower-tier reversal.

  '
acceptance: 'Verified: default-False flags and unit tests confirm compact meter formatting, timeout clamping above and below
  bounds, byte-identical flag-off behavior, and zero removal of local-role prescriptive prompt scaffolding.'
non_goals:
- Do not strip prescriptive scaffolding from local Qwen roles or adopt unsandboxed FreeHand runtime.
tier: local
grounded:
  at: '2026-12-03'
  blobs:
    epyc-orchestrator:src/features.py: 6a6521b5b885295b84810e3df4f246b1607ef2f8
    epyc-orchestrator:src/graph/helpers.py: 4fa341c5076a6c8cd43a736c0f2d21519b499e14
---
