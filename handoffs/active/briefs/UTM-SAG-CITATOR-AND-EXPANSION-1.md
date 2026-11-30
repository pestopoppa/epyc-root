---
schema: epyc.brief.v1
id: UTM-SAG-CITATOR-AND-EXPANSION-1
box_text_sha: t:81976815842e753b
author: intake
written: '2026-11-30'
accepted: owner
where:
- epyc-orchestrator:src/features.py
- epyc-orchestrator:src/trace/mcp_tools.py
- epyc-root:research/deep-dives/intake-nov30-mega-batch/harness-vdm-ebr-shepherd-sag-ebpf.md
approach: 'Port SAG-Wiki''s zero-LLM SHA-256 + byte-range + word-LCS (CHANGED_THRESHOLD=0.6) anchor relocator and

  SAG2''s 1-hop rare-term interleaved FTS5 expansion behind a default-False flag in mcp_tools.py

  (ms.search/ms.expand), preserving zero latency overhead and byte-identical output when the flag is off.

  '
acceptance: Unit tests pass for citation relocation (<0.6 vs >=0.6) and FTS5 1-hop rare-term recall on trace fixtures with
  zero latency hit when flag is off.
non_goals:
- Do not enable the flag by default or duplicate step_events.py storage.
tier: local
grounded:
  at: '2026-11-30'
  blobs:
    epyc-orchestrator:src/features.py: 6d23ada2011711ec6bc2659fe01af3eaa4759613
    epyc-orchestrator:src/trace/mcp_tools.py: a4fd42d4e21fd6cfd9da0711dbb06706fe75c40a
    epyc-root:research/deep-dives/intake-nov30-mega-batch/harness-vdm-ebr-shepherd-sag-ebpf.md: e4e9ff1f39d374fd99d3f84b5540f52c5d0ac57e
---
