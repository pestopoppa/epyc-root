---
schema: epyc.brief.v1
id: SEC-TOOL-OUTPUT-ENVELOPE-AND-ATTEST-CANARY-1
box_text_sha: t:1ca6a18c509ba6ca
author: intake
written: '2026-12-03'
accepted: owner
where:
- epyc-orchestrator:src/security
- epyc-orchestrator:src/features.py
- epyc-orchestrator:src/repl_environment/egress.py
approach: 'Add default-False security guards alongside src/security/special_token_defang.py: provenance-tagged untrusted-data
  envelopes on all tool/CLI/HTTP outputs with Instruction Hierarchy framing, a deterministic attestation-canary regex/structural
  detector halting credential/prompt/new-host POST probes (with a redacted Alibaba 7KB JSON regression fixture), and a pre-exec
  gate blocking destructive or outbound writes before dispatch.

  '
acceptance: 'Verified: unit tests pass on redacted Alibaba attestation fixture, multi-surface provenance tagging, pre-action
  destructive and outbound block before execution, zero false positives on normal CLI JSON, and byte-identical flag-off behavior.'
non_goals:
- Do not enable live enforcement flags globally or contact external payload endpoints.
tier: local
grounded:
  at: '2026-12-03'
  blobs:
    epyc-orchestrator:src/security: tree:44a3df3343b2b6cd518c42212d472b5844b464a3
    epyc-orchestrator:src/features.py: 6a6521b5b885295b84810e3df4f246b1607ef2f8
    epyc-orchestrator:src/repl_environment/egress.py: e4fa18bf84421588639f352836524a8b73f7fac1
---
