---
schema: epyc.brief.v1
id: ORCH-TOOL-LEAK-SALVAGE-AND-EFFORT-ROUTE-1
box_text_sha: t:aaed8884a28f971f
author: intake
written: '2027-01-02'
accepted: owner
where:
- epyc-root:handoffs/active/routing-program.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w0_xspace_main.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w1_xspace_q4.md
- epyc-orchestrator:src/backends/llama_server.py
- epyc-orchestrator:src/backends/repl_thinking_budget.py
approach: '1) Extend backend tool-parse recovery with explicit classifiers and bounded salvage retries for plain-text XML
  leaks, calls trapped inside thinking blocks, and empty stop finishes on tool-required turns.

  2) Add an offline replay harness and default-off effort-routing hook comparing lower thinking budgets on routine tool calls
  against high effort.

  3) Validate recovery accuracy and thinking-token savings with unit and trace-replay tests.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_orch_tool_leak_salvage_effort.py
new_tests:
- tests/test_orch_tool_leak_salvage_effort.py
non_goals:
- Pure CPU Python tests only; keep default-off flags untouched on live serving processes.
tier: sol
grounded:
  at: '2027-01-02'
  blobs:
    epyc-root:handoffs/active/routing-program.md: b4f19b9ec5ac6de3771716826e9ad3ca26b92258
    epyc-root:research/deep-dives/intake-20270102-jan02/w0_xspace_main.md: 54ef755068a1459d971252d329cc541607c05a64
    epyc-root:research/deep-dives/intake-20270102-jan02/w1_xspace_q4.md: 17d81673354cf38edd12d1b0462261de63710e31
    epyc-orchestrator:src/backends/llama_server.py: 566d7f656a6bf79053a8d49784856858220068d5
    epyc-orchestrator:src/backends/repl_thinking_budget.py: 0cf510963c3c8e2bacaa041f66961bb3ce8404fa
---
