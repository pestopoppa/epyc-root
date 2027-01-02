---
schema: epyc.brief.v1
id: KRN-SKYCUA-RESIDENT-TAP-AND-BIDIR-1
box_text_sha: t:a60f3cbaf0bead93
author: intake
written: '2027-01-02'
accepted: owner
where:
- epyc-root:handoffs/active/speech-and-multimodal.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w1_skycua_code.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w2_skycua_fast.md
approach: '1) Prototype sparse FP32 action-query-to-image-key logit tapping over a single resident multimodal backbone without
  duplicating model weights.

  2) Implement hybrid bidirectional prefill over latent action slots paired with causal FP32 linear-recurrence state and cross-turn
  visual embedding reuse.

  3) Verify numerical parity against the PyTorch reference oracle and archive MI210 plus Zen 5 fast-step latency measurements.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_krn_skycua_resident_tap_bidir.py
new_tests:
- tests/test_krn_skycua_resident_tap_bidir.py
non_goals:
- Reject FP8-KV-gated serving assumptions on gfx90a; do not touch sealed production binaries.
tier: sol
grounded:
  at: '2027-01-02'
  blobs:
    epyc-root:handoffs/active/speech-and-multimodal.md: ca89fda1a42856f01c981649e032e0eb98bf7d3b
    epyc-root:research/deep-dives/intake-20270102-jan02/w1_skycua_code.md: 29d328065c9e5c7ad9d1b58eaf25660e4d971982
    epyc-root:research/deep-dives/intake-20270102-jan02/w2_skycua_fast.md: 8c49aa5e708900014555caf317cbec1509eeef98
---
