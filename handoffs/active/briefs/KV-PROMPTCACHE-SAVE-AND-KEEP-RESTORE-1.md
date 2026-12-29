---
schema: epyc.brief.v1
id: KV-PROMPTCACHE-SAVE-AND-KEEP-RESTORE-1
box_text_sha: t:af9cdcc93030b3f1
author: intake
written: '2026-12-29'
accepted: owner
where:
- epyc-root:handoffs/active/kv-cache-program.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k0_polyphase_promptcache.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k1_llamacpp_moe_prs.md
- epyc-orchestrator:src/backends/llama_server.py@ecc70ee5e
approach: '1) Co-backport upstream MIT llama.cpp PR #35898 (outgoing-slot prompt-cache save when lcp < last_user_end and lost
  >= 256) together with companion PR #34873 (protect selected restore entry from eviction during save plus strict RAM cap
  and disk-cache persistence hook) onto an experimental llama.cpp branch.

  2) Add test_prompt_cache_save_keeps_the_state_to_restore plus 2-conversation (>=20K context sharing >=10K system prompt)
  and 3-conversation/2-slot replay tests under tight RAM cap pressure.

  3) Verify >=80% reduction in re-evaluated prompt tokens per switch, <=64 eval tokens across all 3 restored sessions, zero
  cache-cap breaches, and greedy parity on both MI210 and Zen 5.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_kv_promptcache_save_keep_restore.py
new_tests:
- tests/test_kv_promptcache_save_keep_restore.py
non_goals:
- 'Never backport PR #35898 without PR #34873 eviction protection and never touch sealed v14.2.1 serving binaries.'
tier: sol
grounded:
  at: '2026-12-29'
  blobs:
    epyc-root:handoffs/active/kv-cache-program.md: edc62defab6f12b608906c8acd722fcd5500b010
    epyc-root:research/deep-dives/intake-20261229-dec29/k0_polyphase_promptcache.md: a0e4f7caa5c7ff32adca0c5472f8cbfe2485eae9
    epyc-root:research/deep-dives/intake-20261229-dec29/k1_llamacpp_moe_prs.md: aa0f95193837793b1d191ff751d17095c31a979e
    epyc-orchestrator:src/backends/llama_server.py@ecc70ee5e: 5ca4d5277288dd0f47b11ae3f2fcafce3d594298
---
