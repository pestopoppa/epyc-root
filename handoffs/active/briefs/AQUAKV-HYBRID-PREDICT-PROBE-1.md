---
schema: epyc.brief.v1
id: AQUAKV-HYBRID-PREDICT-PROBE-1
box_text_sha: t:e18694de9ce17870
author: intake
written: '2026-12-14'
accepted: owner
where:
- epyc-inference-research:scripts/analysis/cf_akv0_resident_context_screen.py
approach: 'Check whether AQUA-KV''s inter-layer linearity survives three intervening GDN recurrent blocks on Qwen4 by solving
  least-squares ridge maps between adjacent KV-bearing layers on archived CPU dumps.

  '
acceptance: Offline CPU script reports per-layer K and V R^2 on Qwen4-35B-A3B tensors and decides GO (K R^2 >= 0.80) or DROP
  with zero GPU or Colab hours spent.
non_goals: []
tier: local
grounded:
  at: '2026-12-14'
  blobs:
    epyc-inference-research:scripts/analysis/cf_akv0_resident_context_screen.py: a330deead56652ab6e5e87f8430ac90a476554f3
---
