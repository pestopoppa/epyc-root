---
schema: epyc.brief.v1
id: SPEECH-TINYASR-STREAMING-EOF-AND-RUIT-1
box_text_sha: t:d524dc4aec914d1a
author: intake
written: '2027-01-01'
accepted: owner
where:
- epyc-root:handoffs/active/speech-and-multimodal.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w0_tinyasr_streaming.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w1_lofar_tinyasr.md
approach: '1) Upgrade our local TinyASR adapter and offline benchmark script with full-duplex WebSocket and chunked NDJSON
  streaming clients supporting up to ten thousand configurable hotwords plus explicit HTTP 503 backpressure tests beyond one
  active and two queued streams.

  2) Implement and test end-of-utterance encoder cache reuse at end-of-file so rejected mid-stream probes avoid redundant
  final passes, asserting transcript parity and measuring median latency reduction.

  3) Register the quantized multilingual RU-IT checkpoint as a pinned second comparator arm on frozen audio clips aligned
  with voice-turn framing, without touching live speech servers.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_speech_tinyasr_streaming_eof_ruit.py
new_tests:
- tests/unit/test_speech_tinyasr_streaming_eof_ruit.py
non_goals:
- Offline pure-CPU comparator only; zero disruption to live :9000/:9002 daemons.
tier: sol
grounded:
  at: '2027-01-01'
  blobs:
    epyc-root:handoffs/active/speech-and-multimodal.md: 18c6063b2063403796b149170d4424e9c3c45c26
    epyc-root:research/deep-dives/intake-20270101-jan01/w0_tinyasr_streaming.md: df2cb74cce645e89e3645ef87b61e9d8c7d2bcb5
    epyc-root:research/deep-dives/intake-20270101-jan01/w1_lofar_tinyasr.md: 5870555220a5f31076588769c048a759bb24e914
---
