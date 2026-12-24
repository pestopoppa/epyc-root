---
schema: epyc.brief.v1
id: HARN-DS41F-1214-RENDER-AND-INKLING-GRAMMAR-1
box_text_sha: t:7a6bd01d8d0ff58e
author: intake
written: '2026-12-24'
accepted: owner
where:
- epyc-orchestrator:src/runtime/bwrap_isolation.py@c7e062aff
- epyc-orchestrator:tests/unit/test_registry_chat_template_kwargs.py@c7e062aff
- epyc-root:research/deep-dives/intake-20261224-dec24/w1a.md
- epyc-root:research/deep-dives/intake-20261224-dec24/w2b.md
approach: '1) Construct an automated differential test harness exercising 20 multi-turn chat fixtures (covering multi-tool
  responses, reasoning toggles, and edge-case stop tokens) between the vendor Python encoder and our C++ template engine,
  failing on any byte discrepancy. 2) Cherry-pick or port the upstream lazy-grammar activation hook plus substring search
  short-circuit with focused C++/Python regression tests verifying trigger latency and identical token masks. 3) Write a structured
  design note and config-schema parser beside the bubblewrap sandbox module specifying how outbound host allowlists derive
  strictly from task manifests.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_ds41f_render_and_pier_allowlist.py
new_tests:
- tests/unit/test_ds41f_render_and_pier_allowlist.py
non_goals:
- Do not modify live serving containers or alter default bwrap runtime policies without feature gating.
tier: luna
grounded:
  at: '2026-12-24'
  blobs:
    epyc-orchestrator:src/runtime/bwrap_isolation.py@c7e062aff: 3d0080c80871b51f459fc66cca92afbb2994489a
    epyc-orchestrator:tests/unit/test_registry_chat_template_kwargs.py@c7e062aff: f88419d282f45fd44569a0fe48be544455177d89
    epyc-root:research/deep-dives/intake-20261224-dec24/w1a.md: 381c1be1047dcbcdd5ae802109d908eb1827ea7c
    epyc-root:research/deep-dives/intake-20261224-dec24/w2b.md: 314af09763dde2cb43a6a8cb933b8fff27168098
---
