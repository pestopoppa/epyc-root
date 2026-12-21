---
schema: epyc.brief.v1
id: QSA-GLOBAL-LRU-WARMUP-REPLAY-1
box_text_sha: t:960c1b0fcd272a38
author: intake
written: '2026-12-21'
accepted: owner
where:
- epyc-root:handoffs/active/long-context-program.md
approach: 'Extend the existing CPU-only exact-LRU clock replay with a (layer_id,page_id)-keyed shared pool and a last-512 prefill warm-up arm, replayed over retained 32K/130K raw QSA indexer_top_k traces; deterministic, 0 GPU.'
acceptance: 'pytest -p no:cacheprovider -o addopts='''' tests/test_qsa_clock_replay.py && ruff check scripts/benchmark/qsa_clock_replay.py'
new_tests:
- 'tests/test_qsa_clock_replay.py (epyc-inference-research)'
non_goals:
- Do not use any GPU or Colab G4-h.
- Do not implement QSA-HOTPOOL-OFFLOAD-DESIGN-1 itself.
tier: local
grounded:
  at: '2026-12-21'
  blobs:
    epyc-root:handoffs/active/long-context-program.md: 4164fc818d7e8794b34909a32a23518034d1ff7f
---
