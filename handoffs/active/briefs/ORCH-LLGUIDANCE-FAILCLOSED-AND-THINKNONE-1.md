---
schema: epyc.brief.v1
id: ORCH-LLGUIDANCE-FAILCLOSED-AND-THINKNONE-1
box_text_sha: t:1b61b5333e89d4bc
author: intake
written: '2027-01-02'
accepted: owner
where:
- epyc-root:handoffs/active/harness-program.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w0_llama_grammar_batch.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w1_llama_runtime.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w2_runtime_audit.md
- epyc-orchestrator:src/backends/llama_server.py
approach: '1) Separate deterministic structured-grammar rejection errors from transient transport faults in wire result parsing
  so invalid constraints fail closed without tripping circuit breakers or silent retries.

  2) Normalize Anthropic compatibility routes so disabled thinking maps cleanly to zero reasoning effort while honoring explicit
  overrides and returning HTTP 400 on unsupported levels.

  3) Cover error classification, non-fallback guarantees, and route validation with targeted pytest cases.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_orch_llguidance_failclosed_thinknone.py
new_tests:
- tests/test_orch_llguidance_failclosed_thinknone.py
non_goals:
- Pure CPU orchestrator tests; zero live server restarts or model-serving changes.
tier: sol
grounded:
  at: '2027-01-02'
  blobs:
    epyc-root:handoffs/active/harness-program.md: d8b89444bc288001a5466138e95743fb8a99c3da
    epyc-root:research/deep-dives/intake-20270102-jan02/w0_llama_grammar_batch.md: 9a8993c5b3179ac1b3bc1b1fc4b1936725acc649
    epyc-root:research/deep-dives/intake-20270102-jan02/w1_llama_runtime.md: ad6c2ba92d6f7a3a4faefafd058d139642753ed0
    epyc-root:research/deep-dives/intake-20270102-jan02/w2_runtime_audit.md: 875d958d31c13c205f917f27993cb7b38c0a4048
    epyc-orchestrator:src/backends/llama_server.py: 566d7f656a6bf79053a8d49784856858220068d5
---
