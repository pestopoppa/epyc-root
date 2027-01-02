---
schema: epyc.brief.v1
id: SPEECH-QWENAUDIO-SPEC-AND-TINYASR-LID-1
box_text_sha: t:4895fd0757df7f16
author: intake
written: '2027-01-02'
accepted: owner
where:
- epyc-root:handoffs/active/speech-and-multimodal.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w0_qwen_audio_docs.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w0_qwen_audio_tts_press.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w0_tinyasr_commits.md
- epyc-orchestrator:src/api/routes/voice.py
approach: '1) Add independent foreground/background tool registries, mid-flight task mutation/cancel IDs, idle standby slot
  release, and TTFA plus identity-vs-style metrics to the local Interax voice contract.

  2) Extend the local TinyASR client and offline comparator to consume onset lead-in buffers, word/segment timestamps, language-ID
  with fallback flags, paragraphing, and an 8-entry LRU hotword-graph cache.

  3) Verify all duplex voice states and client parsers via deterministic CPU unit tests.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_speech_qwenaudio_spec_tinyasr_lid.py
new_tests:
- tests/test_speech_qwenaudio_spec_tinyasr_lid.py
non_goals:
- Zero hosted Qwen-Audio API calls and zero disturbance to live :9000 whisper.cpp.
tier: sol
grounded:
  at: '2027-01-02'
  blobs:
    epyc-root:handoffs/active/speech-and-multimodal.md: ca89fda1a42856f01c981649e032e0eb98bf7d3b
    epyc-root:research/deep-dives/intake-20270102-jan02/w0_qwen_audio_docs.md: 51b09d291df119f3284bc75c57144a37fe3d211e
    epyc-root:research/deep-dives/intake-20270102-jan02/w0_qwen_audio_tts_press.md: 186a4db869b783d93ad76651c3a9b67b113a3d9d
    epyc-root:research/deep-dives/intake-20270102-jan02/w0_tinyasr_commits.md: 844e4ca2352d735a2a6a05c2962df7277c031429
    epyc-orchestrator:src/api/routes/voice.py: 95ff762b1b5c72adf64349a0fec9820b4a41967f
---
