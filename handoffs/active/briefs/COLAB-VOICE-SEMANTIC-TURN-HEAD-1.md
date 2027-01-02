---
schema: epyc.brief.v1
id: COLAB-VOICE-SEMANTIC-TURN-HEAD-1
box_text_sha: t:d34a42b369777dbc
author: intake
written: '2027-01-02'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w0_qwen_audio_docs.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w0_tinyasr_commits.md
approach: '1) Assemble a labeled four-class turn-taking dataset separating hesitation, backchannel, added input, and deliberate
  interruption paired with TinyASR timing features.

  2) Train a compact linear/MLP head over frozen Qwen/Qwen4 hidden states on single-GPU Colab (2-4 G4-h cap) with 20/10 checkpoint
  resume verification.

  3) Calibrate false-interruption thresholds and archive checksummed head weights for shadow-mode deployment in Interax.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_colab_voice_semantic_turn_head.py
new_tests:
- tests/test_colab_voice_semantic_turn_head.py
non_goals:
- Off-host Colab S4 GPU only; frozen Qwen backbone (zero Gemma); zero hosted Qwen-Audio API dependency.
tier: sol
grounded:
  at: '2027-01-02'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: 5157c58ea33621528a8ddec1b27670f0936a9e75
    epyc-root:research/deep-dives/intake-20270102-jan02/w0_qwen_audio_docs.md: 51b09d291df119f3284bc75c57144a37fe3d211e
    epyc-root:research/deep-dives/intake-20270102-jan02/w0_tinyasr_commits.md: 844e4ca2352d735a2a6a05c2962df7277c031429
---
