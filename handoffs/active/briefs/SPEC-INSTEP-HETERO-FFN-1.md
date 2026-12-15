---
schema: epyc.brief.v1
id: SPEC-INSTEP-HETERO-FFN-1
box_text_sha: t:b14ef949b6c24a86
author: intake
written: '2026-12-15'
accepted: owner
where:
- epyc-llama:src/models/qwen35.cpp
- epyc-llama:ggml/src/ggml-cpu/ops.cpp
approach: 'Inspect AMD-PACE''s STeP channel-saliency FFN partition and license, prototype exact-reconstruction GPU-prefix
  self-drafting plus concurrent Zen 5 AVX-512 residual execution under a fixed VRAM budget, and verify parity before attributing
  speedups.

  '
acceptance: Code/license audit completed, exact FFN reconstruction and greedy + T=0.6 parity pass, and matched-VRAM ABBA receipt
  files GO/DROP vs static offload and DFlash2/MTP.
non_goals: []
tier: local
grounded:
  at: '2026-12-15'
  blobs:
    epyc-llama:src/models/qwen35.cpp: 6153747fe160ff9929cb68f774a2437e134dd649
    epyc-llama:ggml/src/ggml-cpu/ops.cpp: 631d90d0f31a5634d92eaa61e90e3f05ac53e6a0
---
