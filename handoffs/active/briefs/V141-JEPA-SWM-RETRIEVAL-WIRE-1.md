---
schema: epyc.brief.v1
id: V141-JEPA-SWM-RETRIEVAL-WIRE-1
box_text_sha: t:4cb95a65871afcc6
author: intake
written: '2026-12-26'
accepted: owner
where:
- epyc-root:handoffs/active/memory-program.md
- epyc-orchestrator:orchestration/repl_memory/swm_lite.py@3aa547665
- epyc-orchestrator:src/features.py@3aa547665
- epyc-root:research/deep-dives/intake-20261226-dec26/k0_jepa1b.md
- epyc-root:research/deep-dives/intake-20261226-dec26/k0_jepa2b.md
approach: '1) Relocate the promoted 60 MB student_ranker.pt out of scratch storage into a permanent versioned model directory
  with an immutable SHA-256 manifest, complying with zero-tmp serving hygiene.

  2) Wire optional latent-energy reranking into swm_lite.py behind a default-OFF feature toggle registered in src/features.py,
  falling back deterministically to cosine scoring when disabled or absent.

  3) Validate integration with unit tests covering ranker scoring, SHA verification, and check_runtime_wiring.py parity while
  keeping escalation routing strictly unaltered.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_jepa_swm_retrieval_wire.py
new_tests:
- tests/unit/test_jepa_swm_retrieval_wire.py
non_goals:
- Do not wire heavy-SIGReg weights into production _should_escalate gates or load any model artifact from /mnt/raid0/llm/tmp/.
tier: sol
grounded:
  at: '2026-12-26'
  blobs:
    epyc-root:handoffs/active/memory-program.md: 4f4563d3e0742985296255c1cf30e535eb3f680d
    epyc-orchestrator:orchestration/repl_memory/swm_lite.py@3aa547665: 85a4e70e7cdbc181dc9702532d0f8a595aa56dc3
    epyc-orchestrator:src/features.py@3aa547665: e206dcbaad616403a526e11ae11759cd4e40515f
    epyc-root:research/deep-dives/intake-20261226-dec26/k0_jepa1b.md: 1e129a8dcb1dbd5aed94d7735fb427cbdb9ac4af
    epyc-root:research/deep-dives/intake-20261226-dec26/k0_jepa2b.md: 67babcf8ebefd5b1241b4b5c6ab0d8a55b599903
---
