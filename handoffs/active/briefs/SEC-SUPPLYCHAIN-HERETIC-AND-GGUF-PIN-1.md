---
schema: epyc.brief.v1
id: SEC-SUPPLYCHAIN-HERETIC-AND-GGUF-PIN-1
box_text_sha: t:cd9b97d9dea71eb1
author: intake
written: '2026-12-03'
accepted: owner
where:
- epyc-orchestrator:scripts/security
- epyc-root:scripts/system
approach: 'Wire already-closed gguf_security_gate checks (EOF overlay, non-zero alignment padding, ZIP polyglot, SHA-256)
  plus mandatory repo-owned --chat-template-file verification into model admission and UNIFIED-TUNE-STAGE0 preflight. Block
  community reproduce.json / Optuna checkpoints and unpinned trust_remote_code=True (requiring revision=<sha>, use_safetensors=True,
  torch>=2.6), and document uv exclude-newer=7 days cooldown.

  '
acceptance: 'Verified: preflight validator and unit tests refuse unpinned HF trust_remote_code, community reproduce.json,
  missing --chat-template-file on community GGUFs, and planted EOF-overlay or ZIP-polyglot fixtures.'
non_goals:
- Do not restart live serving stacks outside explicit owning-session dispatch under dispatch-stack-lifecycle-program.
tier: local
grounded:
  at: '2026-12-03'
  blobs:
    epyc-orchestrator:scripts/security: tree:596fbf0945047c00a02078ca44d76a1cdff130e0
    epyc-root:scripts/system: tree:d664b304b54324c437604d18119ba279f134fa6e
---
