---
schema: epyc.brief.v1
id: OCTA-LICENSE-PROVENANCE-GATE-1
box_text_sha: t:357d8768cc847a74
author: intake
written: '2026-12-27'
accepted: owner
where:
- epyc-root:handoffs/active/quantization-and-low-bit.md
- epyc-root:research/deep-dives/intake-20261227-dec27/k0_octaquanta.md
- epyc-root:research/deep-dives/intake-20261227-dec27/k1_octa_a.md
- epyc-root:research/deep-dives/intake-20261227-dec27/k2_octa_commits.md
approach: '1) Inventory every source file, static lookup table header, and published GGUF shard across the runtime forks and
  Hugging Face repositories, recording exact commit digests and upstream copyright headers.

  2) Trace whether any generated table or exported binary shard inherits restrictive terms from the non-Claude toolkit or
  on-demand layer construction proof of concept.

  3) Emit a structured JSON/YAML admission ledger separating cleared clean-room inputs from held items so downstream benchmarking
  can execute only on cleared artifacts.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_octa_license_provenance_gate.py
new_tests:
- tests/test_octa_license_provenance_gate.py
non_goals:
- Do not download or execute unverified MITNC-1.0 toolkit/AtomODM code or weights, and never route MITNC-1.0 sources to Claude
  models (D1 firewall).
tier: sol
grounded:
  at: '2026-12-27'
  blobs:
    epyc-root:handoffs/active/quantization-and-low-bit.md: c0e76fa706b8545c92f3229c5b975d93c89ebe40
    epyc-root:research/deep-dives/intake-20261227-dec27/k0_octaquanta.md: 541d8738392e2f8a87945170f4084cb3e86d46a9
    epyc-root:research/deep-dives/intake-20261227-dec27/k1_octa_a.md: 402eef7b868c8fdc58ab6d5f958b3e66b9c79f8e
    epyc-root:research/deep-dives/intake-20261227-dec27/k2_octa_commits.md: ed3a972ffe3fa2b81f246f2c78b6930b3591d89b
---
