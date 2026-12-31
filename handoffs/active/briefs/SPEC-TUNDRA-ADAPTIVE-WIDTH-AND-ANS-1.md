---
schema: epyc.brief.v1
id: SPEC-TUNDRA-ADAPTIVE-WIDTH-AND-ANS-1
box_text_sha: t:9794517619688c6b
author: intake
written: '2026-12-31'
accepted: owner
where:
- epyc-root:handoffs/active/speculative-decoding.md
- epyc-root:research/deep-dives/intake-20261231-dec31/w0_tundra_commits.md
- epyc-root:research/deep-dives/intake-20261231-dec31/w2_llamacpp_dflash_issues.md
- epyc-root:research/deep-dives/intake-20261231-dec31/w2_llamacpp_dflash_prs_a.md
approach: '1) Load our 624 archived live MI210 Qwen4 traces (capturing the 40.2% DFlash2 first-token acceptance drop beyond
  2,048 tokens) into a deterministic zero-GPU Python offline replay harness.

  2) Implement MIT Tundra@d421e099 calibrated position-acceptance expected-tokens/ms width selection (widths 0..7) plus complete-step
  DFlash2-vs-MTP picker and llama.cpp #33429/#34109 ANS online verify-time pricing including explicit shape-transition / graph-rebuild
  cost penalties.

  3) Compare directly against fixed n_max=7 and CAFE-3/SPEC-CONF.1 on paired regret and expected tok/s, verify edge/fallback
  logic with targeted pytest and ruff, and file a crisp GO/DROP gate for any downstream C++ runtime port.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_spec_tundra_adaptive_width_ans.py
new_tests:
- tests/test_spec_tundra_adaptive_width_ans.py
non_goals:
- Pure-CPU zero-CU offline trace replay only; do not alter C++ speculation defaults before the offline gate passes.
tier: sol
grounded:
  at: '2026-12-31'
  blobs:
    epyc-root:handoffs/active/speculative-decoding.md: 2cb80c93daa714235f60f371031c81801f25c7a9
    epyc-root:research/deep-dives/intake-20261231-dec31/w0_tundra_commits.md: 8461d205e2315ef6e46a9a8d9b318ca347c38d5a
    epyc-root:research/deep-dives/intake-20261231-dec31/w2_llamacpp_dflash_issues.md: fd0fe4d2cbf1930040d5d18217a0c0b70c77f769
    epyc-root:research/deep-dives/intake-20261231-dec31/w2_llamacpp_dflash_prs_a.md: 1763f94811bdb1343401f03118701772ee8b0e26
---
