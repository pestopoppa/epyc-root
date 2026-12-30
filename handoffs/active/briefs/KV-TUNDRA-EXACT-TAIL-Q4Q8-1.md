---
schema: epyc.brief.v1
id: KV-TUNDRA-EXACT-TAIL-Q4Q8-1
box_text_sha: t:7a0f2d77972c986c
author: intake
written: '2026-12-30'
accepted: owner
where:
- epyc-root:handoffs/active/kv-cache-program.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w0_tundra_a.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w1_bracekv_tundra_spec.md
approach: '1) Isolate a rolling exact FP16 recency tail (128, 512, and 1024 tokens) directly on top of ordinary Q4_0 and Q8_0
  KV caches without replacing the underlying block codec, extending per-slot ring metadata and committed-boundary rollback
  checks.

  2) Verify numerical parity on exact-tail boundaries and run paired full-vocab KLD (<=0.01 gate) plus prefill and decode
  latency sweeps on Qwen4-35B-A3B across experimental MI210 and Cool-48T builds.

  3) Compare directly against plain Q4_0/Q8_0 and our prior V142-SLEEK-GDN-TILE-AND-TUNDRA-KV-AB-1 baseline to issue a clean
  GO/DROP gate for any downstream full KVarN wave64 port (M2).

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_kv_tundra_exact_tail_q4q8.py
new_tests:
- tests/test_kv_tundra_exact_tail_q4q8.py
non_goals:
- Do not port the full asymmetric KVarN codec ahead of proving rolling exact-tail KLD lift at acceptable prefill overhead.
tier: sol
grounded:
  at: '2026-12-30'
  blobs:
    epyc-root:handoffs/active/kv-cache-program.md: 507057293398b4226d83c15abe4819ade91baa73
    epyc-root:research/deep-dives/intake-20261230-dec30/w0_tundra_a.md: 27112d01f8055b3161be22683e99c11ea4f658e0
    epyc-root:research/deep-dives/intake-20261230-dec30/w1_bracekv_tundra_spec.md: 79052e054b5bd87c1f863e770a334bbc396acec1
---
