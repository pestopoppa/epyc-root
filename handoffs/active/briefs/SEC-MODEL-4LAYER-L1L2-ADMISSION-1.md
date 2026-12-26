---
schema: epyc.brief.v1
id: SEC-MODEL-4LAYER-L1L2-ADMISSION-1
box_text_sha: t:c3fe620c43737176
author: intake
written: '2026-12-26'
accepted: owner
where:
- epyc-root:handoffs/active/stack-lifecycle-program.md
- epyc-root:research/deep-dives/intake-20261226-dec26/k0_sec1.md
- epyc-root:research/deep-dives/intake-20261226-dec26/k0_sec2.md
approach: '1) Enforce Layer-1 artifact admission across epyc-root, epyc-orchestrator, and graphene-root: trusted lineage +
  SHA-256 artifact pins, static GGUF metadata/Jinja template scanner rejecting executable/injection directives, and mandatory
  --chat-template-file launch override.

  2) Add Layer-2 LoRA weight-delta fingerprinting and a Kerkoporta structured-output/tool-result behavioral canary screen
  comparing candidate vs base checkpoints.

  3) Verify CI admission tests reject a planted 4-line GGUF Jinja backdoor and unpinned SHA artifacts with 100% accuracy.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_sec_model_l1l2_admission.py
new_tests:
- tests/test_sec_model_l1l2_admission.py
non_goals:
- Do not break existing pinned v14 production model launches or add runtime latency to steady-state token generation.
tier: sol
grounded:
  at: '2026-12-26'
  blobs:
    epyc-root:handoffs/active/stack-lifecycle-program.md: bbdfd3a9002a35e89ce62f9b455215eb4b831e39
    epyc-root:research/deep-dives/intake-20261226-dec26/k0_sec1.md: a4e41861c21f1a7e5d224522010d9bf2d17b9138
    epyc-root:research/deep-dives/intake-20261226-dec26/k0_sec2.md: 7b543bbe22af7c5f6d2ed00b31585c8a69e8b6e4
---
