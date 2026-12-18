---
schema: epyc.brief.v1
id: SPEECH-MACOS-SCREEN-SIDECAR-GATE-1
box_text_sha: t:66780edfb0b945bd
author: intake
written: '2026-12-18'
accepted: owner
where:
- epyc-root:handoffs/active/speech-and-multimodal.md
approach: Benchmark frozen anchor plus cheap text/JEPA/CLIP/pixel-diff/pHash sidecar on timestamped Mac screen transitions;
  0 G4-h.
acceptance: Freeze manifest, 200 calibration / 1,000 held-out transitions with >=200 critical events; retain per-event outputs,
  failures and abstentions. Require 0 added critical misses, >=30% VLM call reduction, 4-core p95 <=100 ms and RSS <=512 MiB;
  otherwise DROP.
new_tests: []
non_goals:
- No production deployment, live-store mutation or added Colab allocation.
tier: local
grounded:
  at: '2026-12-18'
  blobs:
    epyc-root:handoffs/active/speech-and-multimodal.md: 80aebefecbcfea3edd7c860a6e74d092c504ee37
quality_override: intake-stage4-new-box-brief
---
