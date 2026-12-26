---
schema: epyc.brief.v1
id: KV-STRIDEKV-S2-QSA-DS41F-1
box_text_sha: t:b8afe766540f6191
author: intake
written: '2026-12-26'
accepted: owner
where:
- epyc-root:handoffs/active/kv-cache-program.md
- epyc-root:research/deep-dives/intake-20261226-dec26/k0_kv_offload.md
- epyc-root:research/deep-dives/intake-20261226-dec26/k1_subcuber_kda.md
- epyc-root:research/deep-dives/intake-20261226-dec26/k2_merc_fish.md
approach: '1) Build pure-Python schedule validators verifying even/odd step cache-index reuse while always appending fresh
  local tokens, paired with a deterministic output-checksum comparator checking baseline vs candidate token streams.

  2) Wire two-step index skipping into the sparse attention retrieval kernels for both MI210 and Cool-48T CPU backends across
  single-stream and batched concurrency.

  3) Measure end-to-end latency and long-context quality drift; promote only above the five-percent throughput threshold with
  intact perplexity.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_kv_stridekv_s2_schedule.py
new_tests:
- tests/test_kv_stridekv_s2_schedule.py
non_goals:
- Do not adopt ayaangazali/merc SSD paging (quarantined in M4) or raw-NVMe partition overwrites (declined in D5).
tier: sol
grounded:
  at: '2026-12-26'
  blobs:
    epyc-root:handoffs/active/kv-cache-program.md: 693d25c3dd94af07de6f6da4266dbb8c14c729a0
    epyc-root:research/deep-dives/intake-20261226-dec26/k0_kv_offload.md: 5c0d98ad57b4a3151f21b5fa7f8c2f56c55be7f3
    epyc-root:research/deep-dives/intake-20261226-dec26/k1_subcuber_kda.md: 637fd9ad2cde9d8a81fc4762860b1d95ce4cc781
    epyc-root:research/deep-dives/intake-20261226-dec26/k2_merc_fish.md: 48e44cd1d030a47aaa1b734280c4c055ad566131
---
