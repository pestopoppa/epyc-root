---
schema: epyc.brief.v1
id: HARNESS-CODE-MODE-BM25-AND-RLM-RECOVERY-1
box_text_sha: t:b55bd70112f940cb
author: intake
written: '2026-12-25'
accepted: owner
where:
- epyc-orchestrator:src/repl_environment/codemode_tools.py@64cabac49
- epyc-orchestrator:src/graph/compaction.py@64cabac49
- epyc-root:research/deep-dives/intake-20261225-dec25/w0n.md
- epyc-root:research/deep-dives/intake-20261225-dec25/w1d.md
approach: '1) Implement a deterministic field-weighted BM25 tool selector (name > description > parameter schema weights)
  and a serializable REPL suspension/resume checkpoint envelope preserving in-flight locals across restarts. 2) Extend src/graph/compaction.py
  with capacity-budgeted recoverable RLM compaction pointers plus a structured token-roundtrip and KV-slot router-replay trace
  log matching nano-rlm/renderers invariants. 3) Add offline OpenAI-compatible mock-server tests exercising single-tool PTC
  batch execution against llama-server tool-call schemas.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_code_mode_bm25_rlm_recovery.py
new_tests:
- tests/unit/test_code_mode_bm25_rlm_recovery.py
non_goals:
- Do not alter default live REPL execution paths without opt-in flags or deploy cluster prime-rl (M5).
tier: luna
grounded:
  at: '2026-12-25'
  blobs:
    epyc-orchestrator:src/repl_environment/codemode_tools.py@64cabac49: 7fd9aca49d09a1a53fd9706f6da0c3a5c91355ed
    epyc-orchestrator:src/graph/compaction.py@64cabac49: d2e3d126055d955205d04c13b58a8bb2212dafd6
    epyc-root:research/deep-dives/intake-20261225-dec25/w0n.md: 2a5bf4332c20936a22e4386089dd0cfdbeb751d7
    epyc-root:research/deep-dives/intake-20261225-dec25/w1d.md: 948519ba09262f4ec599ba61fee655f7f2ca01f5
---
