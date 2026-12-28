---
schema: epyc.brief.v1
id: KVU20-PAGED-TAIL-COW-FRESHNESS-1
box_text_sha: t:287356bd015c3647
author: intake
written: '2026-12-28'
accepted: owner
where:
- epyc-root:handoffs/active/kv-cache-program.md
- epyc-root:research/deep-dives/intake-20261228-dec28/k0_llmasm_mitnc.md
- epyc-orchestrator:src/proactive_delegation/prefix_grouping.py@de44ed29b
approach: '1) Author clean-room per-request page-table generation counters and tail copy-on-write ownership assertions covering
  page-boundary transitions (P-1, P, P+1) and sibling isolation.

  2) Build deterministic replay fixtures around the prefix-grouped step executor and caching backend exercising request reorder,
  mid-flight cancel, slot replacement, allocation faults, and whole-recurrent checkpoint restore.

  3) Assert zero cross-slot mutation, zero stale-generation reads, and zero partial GDN restore leaks across all boundary
  fixtures with clean linting.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_kvu20_paged_tail_cow_freshness.py
new_tests:
- tests/unit/test_kvu20_paged_tail_cow_freshness.py
non_goals:
- Zero code reuse from MITNC-1.0 alesha-pro/llm.asm (D1 firewall); do not mutate sealed production serving binaries.
tier: sol
grounded:
  at: '2026-12-28'
  blobs:
    epyc-root:handoffs/active/kv-cache-program.md: b3f6e83d2a65a87e6051d75517349ed18611d9f6
    epyc-root:research/deep-dives/intake-20261228-dec28/k0_llmasm_mitnc.md: 5f3c03d6bad332e1e8a53358c0253ed8f5546e14
    epyc-orchestrator:src/proactive_delegation/prefix_grouping.py@de44ed29b: 6c24e6129e5935848287bb7980932951c9102766
---
