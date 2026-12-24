---
schema: epyc.brief.v1
id: SPEECH-AUDIO-ANCHOR-TAGGING-SCREEN-1
box_text_sha: t:b81dc0d293285ed4
author: intake
written: '2026-12-18'
accepted: owner
where:
- epyc-root:handoffs/active/speech-and-multimodal.md
approach: 'For M18 audio-understanding, screen frozen audio anchor plus 10..300-pair label map: generic text vs Platonic map
  vs linear/prototype/VAD; <=1 CPU-h / <=30 min GPU, 0 G4-h.'
acceptance: Freeze manifest and separate calibration from 1,000 held-out environmental audio clips; retain per-item raw outputs
  and all invalid/abstention denominators. Require paired 95% LB macro-F1 >= +0.02 vs best simple baseline; otherwise DROP.
  Does NOT replace whisper.cpp/TTS.
new_tests: []
non_goals:
- No production deployment, live-store mutation or added Colab allocation.
tier: local
grounded:
  at: '2026-12-24'
  blobs:
    epyc-root:handoffs/active/speech-and-multimodal.md: 44ccbd01ea9070011b22e7c209d06067f33549cd
quality_override: intake-stage4-new-box-brief
---
