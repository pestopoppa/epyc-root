---
schema: epyc.brief.v1
id: UFH-CLIENT-SPIKE-1
box_text_sha: t:19987bc76cbbcfe3
author: planning
written: '2026-12-02'
accepted: owner
where:
- epyc-root:docs/reference/harness-candidates/hermes-evaluation-20260916.md
- epyc-root:docs/reference/harness-candidates/client-surface-audit.md
- epyc-orchestrator:scripts/eval/toolcall_fidelity_verifier.py
approach: 'Execute in two gated phases. Phase 1 (zero-inference): inspect live OpenCode config and opencode-plugin session-ID
  injection, review Pi settings.json compaction disablement and extension gaps, and audit upstream NousResearch/hermes-agent
  HEAD against the 6 bypass paths (context_compressor, max_turns summary, flush_memories, delegate_task, background review,
  session_search) plus slash-command patch need. Phase 2 (inference, post-stack): execute 8-10 frozen coding tasks through
  :8000 with x_tool_mode=client and x_memory=off on local 27B/35B, grading responses with toolcall_fidelity_verifier.py and
  logging SKILL.md trigger hits and KV prefix-cache share.

  '
acceptance: 'Verified readout: Part 1 zero-inference delta audit committed under docs/reference/harness-candidates/ and Part
  2 paired local-model JSON records tool-call fidelity, SKILL.md adoption, and prefix-cache hit rate per candidate with HS-4/HS-7
  shell verdict.'
non_goals:
- Do not spend inference on Hermes if Part 1 finds any remaining override bypass or core-patch requirement.
tier: local
grounded:
  at: '2026-12-02'
  blobs:
    epyc-root:docs/reference/harness-candidates/hermes-evaluation-20260916.md: 1acb874205249cf03bc729bc04257031e7440539
    epyc-root:docs/reference/harness-candidates/client-surface-audit.md: 18ca7a246df05b341f90eb47200b7f4f119d73b7
    epyc-orchestrator:scripts/eval/toolcall_fidelity_verifier.py: bc53e7c278ad300fd23972c89844320e57000aad
---
