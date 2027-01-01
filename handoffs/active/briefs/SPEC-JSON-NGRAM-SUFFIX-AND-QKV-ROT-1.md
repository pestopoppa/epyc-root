---
schema: epyc.brief.v1
id: SPEC-JSON-NGRAM-SUFFIX-AND-QKV-ROT-1
box_text_sha: t:19ca173695e1ef4a
author: intake
written: '2027-01-01'
accepted: owner
where:
- epyc-root:handoffs/active/speculative-decoding.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w0_llamacpp_spec_kv_prs.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w1_llamacpp_dfly_fattn.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w1_llamacpp_ngram_suffix.md
approach: '1) Replay archived coding-agent tool-call transcripts through an offline Python simulator pitting a lazy sixteen-mebibyte
  JSON-escaped shadow n-gram table with mixed-hash slot tagging against text-space positional suffix matching, tracking multi-slot
  memory caps and additive gains atop existing draft models.

  2) Inspect our experimental drafter and quantized KV cache graph builders to verify whether target keys undergo Hadamard
  or RoPE rotations that draft attention fails to invert on q8_0 and q4_0 caches.

  3) Cover collision rejection, escape-sequence edge cases, and rotation alignment with deterministic unit tests and file
  an explicit runtime-port gate.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_spec_json_ngram_suffix_qkv_rot.py
new_tests:
- tests/test_spec_json_ngram_suffix_qkv_rot.py
non_goals:
- Zero-CU offline trace replay and static audit only; no live serving mutations.
tier: sol
grounded:
  at: '2027-01-01'
  blobs:
    epyc-root:handoffs/active/speculative-decoding.md: baf88f37a49f0622fbb1228fb0f9e7e2780ab742
    epyc-root:research/deep-dives/intake-20270101-jan01/w0_llamacpp_spec_kv_prs.md: aec189f1562cb669a7829459752f0f38652dc836
    epyc-root:research/deep-dives/intake-20270101-jan01/w1_llamacpp_dfly_fattn.md: 3ab7541cbcaa67eb1b5238a91808cdd754661020
    epyc-root:research/deep-dives/intake-20270101-jan01/w1_llamacpp_ngram_suffix.md: d50f8e7704df90836f9f8e83cca9ea61a8a2719f
---
