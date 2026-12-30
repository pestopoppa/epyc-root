---
schema: epyc.brief.v1
id: KV-STATE-SEQ-NEGATIVE-PATH-INTEGRITY-1
box_text_sha: t:1fa50d62d1fddba7
author: intake
written: '2026-12-30'
accepted: owner
where:
- epyc-root:handoffs/active/kv-cache-program.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w1_precog_splice.md
approach: '1) Inspect llama.cpp state_seq load and .kvpc prompt-cache restore paths alongside our shelved KRN-KVPC-DISK-SPILL-CAP-1
  branch (llama.cpp@a73b55a85).

  2) Add Apache-2.0 TensorFold #12032-inspired negative-path unit tests covering truncated payloads, trailing garbage bytes,
  mismatched model/head shapes, symlink targets, and FIFO targets.

  3) Verify every malformed restore fails closed leaving the target sequence cleanly intact or fully cleared, and confirm
  100% pass on Node 1 CPU build (HIP_VISIBLE_DEVICES=-1).

  '
acceptance: ctest --output-on-failure -R 'prompt-cache|state-seq' || pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_kv_state_seq_negative_paths.py
new_tests:
- tests/test_kv_state_seq_negative_paths.py
non_goals:
- Pure-CPU experimental test hardening only; zero GPU use and zero live production cutover.
tier: sol
grounded:
  at: '2026-12-30'
  blobs:
    epyc-root:handoffs/active/kv-cache-program.md: 507057293398b4226d83c15abe4819ade91baa73
    epyc-root:research/deep-dives/intake-20261230-dec30/w1_precog_splice.md: 3e433603fe6b5d13d4a021022000d46db0ac0ffb
---
