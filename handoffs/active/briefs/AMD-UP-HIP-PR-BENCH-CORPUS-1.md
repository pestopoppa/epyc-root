---
schema: epyc.brief.v1
id: AMD-UP-HIP-PR-BENCH-CORPUS-1
box_text_sha: t:5a3bc5297db5d194
author: intake
written: '2026-12-16'
accepted: owner
where:
- epyc-root:handoffs/active/amd-upstream-contribution.md
approach: 'Mine >=5 merged llama.cpp HIP performance PRs into frozen source/gold task packages with infrastructure fingerprints,
  paired gold-vs-solution validation, and anti-cache/input-isolation checks lifted from SWE-KERNEL-BENCH while retaining all
  extraction/execution failures.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' tests/test_hip_pr_bench_corpus.py
new_tests:
- tests/test_hip_pr_bench_corpus.py
non_goals:
- Decline NVIDIA-only swe-kernel-bench-harness as a runtime runner.
tier: local
grounded:
  at: '2026-12-16'
  blobs:
    epyc-root:handoffs/active/amd-upstream-contribution.md: aa6589ad0ad5370b520e30dfbfa11c216c3fa91b
quality_override: intake-stage4-new-box-brief
---
