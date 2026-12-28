---
schema: epyc.brief.v1
id: CTX-LOCKFILE-LSC-AND-ARCHIVE-COMPACTION-1
box_text_sha: t:09696b9bbe677f1f
author: intake
written: '2026-12-28'
accepted: owner
where:
- epyc-root:handoffs/active/context-and-token-economy.md
- epyc-root:research/deep-dives/intake-20261228-dec28/k0_context_durability.md
- epyc-root:research/deep-dives/intake-20261228-dec28/k0_espa.md
- epyc-root:research/deep-dives/intake-20261228-dec28/k0_pix_table_inline.md
- epyc-root:research/deep-dives/intake-20261228-dec28/k1_swarms_context_repos.md
- epyc-orchestrator:src/prompt_builders/builder.py@de44ed29b
- epyc-orchestrator:src/prompt_builders/corvus_file_registry.py@de44ed29b
- epyc-orchestrator:src/backends/llama_server.py@de44ed29b
approach: '1) Add default-OFF content-hash read cursors and an append-only correction lockfile reconciled strictly at committed
  round-boundary compaction using a 0.6 hysteretic trim ratio and byte-exact assistant replay.

  2) Pair compaction with an immutable raw-transcript search archive (tagged untrusted) and a deterministic 70/30 hard-rules
  versus open-questions budget ledger.

  3) Add served prompt-cache invalidation regression tests covering tool, image, model, and adapter changes alongside multi-turn
  replay fixtures verifying prefix stability and 100% authorized correction delivery.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_ctx_lockfile_lsc_archive_compaction.py
new_tests:
- tests/unit/test_ctx_lockfile_lsc_archive_compaction.py
non_goals:
- Never promote retrieved raw-archive text to trusted authority and keep default-OFF behavior byte-identical.
tier: sol
grounded:
  at: '2026-12-28'
  blobs:
    epyc-root:handoffs/active/context-and-token-economy.md: a5074d085af4e6996f6db04f2b8088c20d1eeb8f
    epyc-root:research/deep-dives/intake-20261228-dec28/k0_context_durability.md: b5f6a48cab940891c212d6cb14aa26fe0ce31f06
    epyc-root:research/deep-dives/intake-20261228-dec28/k0_espa.md: 5260fb1e1453b68a054f0aeb69a60ccd536690d5
    epyc-root:research/deep-dives/intake-20261228-dec28/k0_pix_table_inline.md: 328fda4647b60f472cff1671ba77c4cd4f1f38f8
    epyc-root:research/deep-dives/intake-20261228-dec28/k1_swarms_context_repos.md: 1ae73c3b8108f8fa15637b07dadd8797d6f056a3
    epyc-orchestrator:src/prompt_builders/builder.py@de44ed29b: 635216cf12c52ba218ed2484d42ef91191419e74
    epyc-orchestrator:src/prompt_builders/corvus_file_registry.py@de44ed29b: 1d0684f9bdec9f7326d9194b4473bff50c65335f
    epyc-orchestrator:src/backends/llama_server.py@de44ed29b: aa19a9a2007e8621ed07fc1a8ac238a3675d5128
---
