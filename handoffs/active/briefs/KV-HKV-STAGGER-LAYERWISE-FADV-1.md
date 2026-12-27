---
schema: epyc.brief.v1
id: KV-HKV-STAGGER-LAYERWISE-FADV-1
box_text_sha: t:22ed8dba7ef1ccec
author: intake
written: '2026-12-27'
accepted: owner
where:
- epyc-root:handoffs/active/kv-cache-program.md
- epyc-root:research/deep-dives/intake-20261227-dec27/k0_hkv.md
approach: '1) Decouple sparse-attention index rebuilds from synchronous decode steps by refreshing at most one layer per token
  into a double-buffered staging array, composing cleanly with periodic stride reuse and verifying tail latency on 48-thread
  paired runs.

  2) Build an automated long-context needle harness comparing layer-by-layer prefill against streaming eviction at 128K and
  256K tokens so silent recall degradation blocks offload promotion.

  3) Align persisted KV state writes to OS page boundaries and invoke fdatasync plus POSIX_FADV_DONTNEED after flushes, confirming
  repeated session saves do not evict resident model weights.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_kv_hkv_stagger_layerwise_fadv.py
new_tests:
- tests/test_kv_hkv_stagger_layerwise_fadv.py
non_goals:
- Do not deploy NVMe-primary L4 KV offload over our 1.13 TB DDR5 host RAM or certified QBox pruning on 128-D normalized keys
  (declined in D4).
tier: sol
grounded:
  at: '2026-12-27'
  blobs:
    epyc-root:handoffs/active/kv-cache-program.md: 4a48756102d7536a53e17be1bd133152c297726c
    epyc-root:research/deep-dives/intake-20261227-dec27/k0_hkv.md: 5c228ebc0b8aae1dd1f66e5c95a2e9386c65de83
---
