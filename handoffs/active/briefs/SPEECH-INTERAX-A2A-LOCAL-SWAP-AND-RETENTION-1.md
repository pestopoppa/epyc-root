---
schema: epyc.brief.v1
id: SPEECH-INTERAX-A2A-LOCAL-SWAP-AND-RETENTION-1
box_text_sha: t:0c8994206d260444
author: intake
written: '2027-01-01'
accepted: owner
where:
- epyc-root:handoffs/active/speech-and-multimodal.md
- epyc-root:handoffs/active/harness-program.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w0_interax_arch_runtime.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w0_interax_voice_a2a.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w1_interax_a2a.md
approach: '1) Build a typed A2A 1.0 work-session HTTP/SSE facade mapping contexts to sessions and tasks with full-snapshot
  reconnection, validating agent cards, bindings, and streamed artifacts against official inspector test fixtures.

  2) Wire local provider bindings targeting our OpenAI-compatible inference endpoints alongside local whisper/TinyASR and
  Kokoro/qwentts adapters, adding an audio-service preflight probe and a schema-only shadow endpoint for acoustic end-of-turn
  detectors.

  3) Enforce explicit per-store data retention policies with audio recording persistence disabled unless explicitly opted
  in, verified via unit tests and ruff.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_speech_interax_a2a_local_swap_retention.py
new_tests:
- tests/unit/test_speech_interax_a2a_local_swap_retention.py
non_goals:
- Zero NVIDIA SGLang-Omni or commercial VoxTurn weight dependencies; zero live speech daemon changes.
tier: sol
grounded:
  at: '2027-01-01'
  blobs:
    epyc-root:handoffs/active/speech-and-multimodal.md: 18c6063b2063403796b149170d4424e9c3c45c26
    epyc-root:handoffs/active/harness-program.md: 93bc12aa010940d2b3571e8090b100e69a9d8f48
    epyc-root:research/deep-dives/intake-20270101-jan01/w0_interax_arch_runtime.md: b97eef59348bcde9fc6c8f0fe5f530093dcac8a1
    epyc-root:research/deep-dives/intake-20270101-jan01/w0_interax_voice_a2a.md: 3b2b0f816e4acc8229fd0a8708e8575be8e664b8
    epyc-root:research/deep-dives/intake-20270101-jan01/w1_interax_a2a.md: e1f003fd23cb400bc5d0ba9471123410539d3171
---
