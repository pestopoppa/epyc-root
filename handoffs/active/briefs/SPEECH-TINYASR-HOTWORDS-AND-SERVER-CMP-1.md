---
schema: epyc.brief.v1
id: SPEECH-TINYASR-HOTWORDS-AND-SERVER-CMP-1
box_text_sha: t:cfce736e8dee3fef
author: intake
written: '2026-12-31'
accepted: owner
where:
- epyc-root:handoffs/active/speech-and-multimodal.md
- epyc-root:research/deep-dives/intake-20261231-dec31/w0_aiter_tinyasr.md
approach: '1) Extend epyc-orchestrator/src/voice/tinyasr_adapter.py with Apache-2.0 alesha-pro/tinyasr-server engine-v2 explicit
  phrase-list hotword support (<=2,000 domain terms covering model, tool, and repo identifiers with configurable boost=1.3
  and beam=4).

  2) Update epyc-orchestrator/scripts/benchmark/tinyasr_vs_whisper_offline_compare.py to evaluate hotword-enabled TinyASR
  vs plain TinyASR vs :9000 Whisper on frozen CS-4 and domain WAV clips, logging CPU latency, peak RAM, and technical-term
  WER.

  3) Verify phrase-list limits, fallback handling, and comparison schema via targeted pytest and ruff and file the frozen-WAV
  comparator receipt in epyc-inference-research.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_speech_tinyasr_hotwords_cmp.py
new_tests:
- tests/unit/test_speech_tinyasr_hotwords_cmp.py
non_goals:
- Offline pure-CPU comparator only; never disturb live :9000/:9002 speech-v2 daemons.
tier: sol
grounded:
  at: '2026-12-31'
  blobs:
    epyc-root:handoffs/active/speech-and-multimodal.md: a944030966dd247e61081dbd0a5b7f9d6f70cb4f
    epyc-root:research/deep-dives/intake-20261231-dec31/w0_aiter_tinyasr.md: 08eef1d63ed3290c49df442d03371dde2a7b6d76
---
