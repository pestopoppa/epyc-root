---
schema: epyc.brief.v1
id: UFH-DUPLEX-OMNI-FRONTEND-AB-1
box_text_sha: 4d5da41d755d852d
author: owner
written: '2027-01-01'
accepted: owner
where:
- epyc-root:handoffs/active/speech-and-multimodal.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w0_minicpm.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w1_minicpm_les_duflex.md
approach: '1) Run an offline paired M3 duplex benchmark comparing MiniCPM-o-5_5 (llama-omni-server, EIR@e902b79d2 smoke: 0.116s p95 fc_duplex, 25.43 GiB VRAM) against our custom :9000 Parakeet STT -> LLM -> :9002 Qwen3-TTS cascade over matched frozen duplex voice-turn scenarios without disturbing live serving.

  2) Measure end-to-end turn latency, barge-in interruption recovery, transcript/audio fidelity, and explicit MI210 64 GiB VRAM co-residency feasibility (accounting for the 25.43 GiB footprint alongside production :8070/:8083).

  3) File the paired receipt with an explicit GO/DROP verdict in epyc-inference-research. Enforce strict operator rule: ZERO production promotion or production symlink unless and until M3 duplex A/B proves a win.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_ufh_duplex_omni_frontend_ab.py
new_tests:
- tests/test_ufh_duplex_omni_frontend_ab.py
non_goals:
- ZERO production promotion or production/ symlink change; zero disruption to live :9000/:9002/:8070/:8083 serving.
tier: sonnet
grounded:
  at: '2027-01-01'
  blobs:
    epyc-root:handoffs/active/speech-and-multimodal.md: ad8b64deaab107c5aedae371107e80388935e183
---
