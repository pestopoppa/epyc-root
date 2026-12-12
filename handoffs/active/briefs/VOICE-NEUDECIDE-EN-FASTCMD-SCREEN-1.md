---
schema: epyc.brief.v1
id: VOICE-NEUDECIDE-EN-FASTCMD-SCREEN-1
box_text_sha: t:f5dbda0513dd1a75
author: intake
written: '2026-12-12'
accepted: auto
where:
- epyc-orchestrator:src/tools/surface_cap.py
- epyc-root:handoffs/active/speech-and-multimodal.md
approach: 'Step 1: Fetch the three FastConformer/decoder ONNX artifacts into a local cache verified by digest and construct
  a compact 8-to-10 action schema drawn from our role caps plus a pass-through sentinel. Step 2: Replay recorded voice clips,
  room background recordings, and multi-sentence queries on single-core and quad-core host threads to time inference and score
  routing precision versus our existing ASR pipeline.

  '
acceptance: CPU ONNX benchmark script + pinned-SHA receipt measuring EPYC latency, noise/conversational false-trigger rate,
  tool accuracy, and argument exact-match vs whisper.cpp cascade with GO/DROP verdict.
new_tests:
- Reproducible digest-verified evaluation harness outputting latency, false-positive rate, and structured call match metrics.
non_goals:
- Do not drop multilingual ASR support or pull unverified upstream checkpoints.
tier: local
grounded:
  at: '2026-12-12'
  blobs:
    epyc-orchestrator:src/tools/surface_cap.py: 241a0f46046b7ebaa1700362baa12ae0de91cb91
    epyc-root:handoffs/active/speech-and-multimodal.md: 6ebf1d041a5a257462c15dc86d2445f3dde4268d
---
