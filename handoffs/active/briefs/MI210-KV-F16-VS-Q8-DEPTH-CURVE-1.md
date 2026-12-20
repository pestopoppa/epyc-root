---
schema: epyc.brief.v1
id: MI210-KV-F16-VS-Q8-DEPTH-CURVE-1
box_text_sha: t:9d79a2776e7b0b96
author: intake
written: '2026-12-20'
accepted: owner
where:
- epyc-root:handoffs/active/kv-cache-program.md
approach: 'Harness spawns a fresh process per cell and refuses to start unless the card reports idle VRAM, so leaked allocations
  cannot bias late cells; fault and timeout outcomes are tallied apart from throughput.

  '
acceptance: pytest -p no:cacheprovider -o addopts="" tests/test_mi210_kv_depth_curve.py
non_goals:
- Do not alter the v13.1 champion or live production stack.
tier: local
grounded:
  at: '2026-12-20'
  blobs:
    epyc-root:handoffs/active/kv-cache-program.md: f49c293ed8f2d98b8101d44533c108c613db0e85
new_tests:
- tests/test_mi210_kv_depth_curve.py
---
