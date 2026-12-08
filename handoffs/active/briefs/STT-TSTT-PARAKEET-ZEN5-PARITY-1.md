---
schema: epyc.brief.v1
id: STT-TSTT-PARAKEET-ZEN5-PARITY-1
box_text_sha: t:a71b185f0290179e
author: intake
written: '2026-12-08'
accepted: owner
where:
- epyc-root:handoffs/active/speech-and-multimodal.md
- epyc-root:research/deep-dives/intake-20261208-dec8/d05-mflashkv-tstt-qwenaudiojev.md
approach: 'Compile the C99 int8 binary on Node 1, score a fixed LibriSpeech clean/other plus long-utterance suite, verify
  zero infinite-loop regressions on duration-0 acoustic frames, and compare wall-clock latency plus RSS/VRAM against our existing
  C++ recognizer and GPU baseline.

  '
acceptance: Zen 5 STT parity JSON receipt with WER/RTF/duration-0 checks filed.
non_goals:
- Do not modify production serving configs or run unapproved full-scale reproductions before local smoke/KLD gates pass.
tier: terra
grounded:
  at: '2026-12-08'
  blobs:
    epyc-root:handoffs/active/speech-and-multimodal.md: f8ee90cb080a50a1f6d0b009c08df0dee18fcd5f
    epyc-root:research/deep-dives/intake-20261208-dec8/d05-mflashkv-tstt-qwenaudiojev.md: 5ead507c3971014d1683510bca25f8dba04d0dc3
---
