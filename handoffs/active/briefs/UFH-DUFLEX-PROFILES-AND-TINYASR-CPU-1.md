---
schema: epyc.brief.v1
id: UFH-DUFLEX-PROFILES-AND-TINYASR-CPU-1
box_text_sha: t:df1edc7216e52edd
author: intake
written: '2026-12-30'
accepted: owner
where:
- epyc-root:handoffs/active/speech-and-multimodal.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w1_minicpm_les_duflex.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w0_tinyasr.md
approach: '1) Add declarative session-level DuFlex interrupt/step-in/wait rule profiles to epyc-orchestrator src/cua/android_cua_duplex.py
  mapping declared agent config cleanly onto barge_in, live_steering, and turn_queue modes with deterministic cancellation
  tests.

  2) Wire an offline Apache-2.0 TinyASR C-API Transcriber adapter (pinning runtime commit, model SHA-256, feature flags, language
  pack, and beam) behind the existing injected Transcriber interface.

  3) Benchmark TinyASR vs live Whisper :9000 on frozen WAV anchors recording WER, RTF, peak RAM, and first-token latency to
  gate M3 Android streaming and M1 domain QAT.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_ufh_duflex_profiles_tinyasr.py
new_tests:
- tests/unit/test_ufh_duflex_profiles_tinyasr.py
non_goals:
- Pure-CPU offline work; do not disturb live :9000/:9002 speech-v2 daemons.
tier: sol
grounded:
  at: '2026-12-30'
  blobs:
    epyc-root:handoffs/active/speech-and-multimodal.md: 0f083d31bead677ff6d28414ff6c7e5bfd88ea33
    epyc-root:research/deep-dives/intake-20261230-dec30/w1_minicpm_les_duflex.md: e98722d35c304d62532dd3e7fc6720b45e645ef6
    epyc-root:research/deep-dives/intake-20261230-dec30/w0_tinyasr.md: 5587b28fea09976a7a0c311de499cff1c7a63b4d
---
