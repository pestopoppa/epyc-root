---
schema: epyc.brief.v1
id: UFH-DET-TOOLS-8070-CUTOVER-1
box_text_sha: t:54ed443fe51cc656
author: wrap-up
written: '2026-12-29'
accepted: owner
where:
- epyc-orchestrator:src/tools/worker_fast_tools.py@6b45f4acf
- epyc-orchestrator:src/api/routes/chat_pipeline/direct_stage.py@6b45f4acf
- epyc-orchestrator:src/features.py@6b45f4acf
approach: '1) Execute scratch/probe_8070_8083_det_tools_ab.py --ports 8070 against EO_REPO=/mnt/raid0/llm/tmp/eo-df8eb5543-ro
  once S1 restores GPU0. 2) Report overall + per-pack (direct_symbolic, datetime, text_stats, json_query, math500) accuracy,
  thinking tokens saved, and P50/mean latency. 3) If json_query still drags :8070, add a per-pack allowlist for frontdoor;
  enable worker_fast_deterministic_tools=1 and direct_deterministic_tools=1 at pre-AutoPilot :8000 reload.

  '
acceptance: python3 -c 'import json; d=json.load(open("/mnt/raid0/llm/tmp/ab_8070_det_tools_recheck_20261229.json")); assert
  "8070" in d["summaries"]'
non_goals:
- Never re-enable direct JSON tools on :8083 (NO-GO 2.15x) or :8074 (NO-GO +72% CPU reasoning, 1.58x).
tier: sol
grounded:
  at: '2026-12-29'
  blobs:
    epyc-orchestrator:src/tools/worker_fast_tools.py@6b45f4acf: 576c948d0bad90a7b4a16b6291547580b6f0fe26
    epyc-orchestrator:src/api/routes/chat_pipeline/direct_stage.py@6b45f4acf: 453d908793b3b754e2901b55a9f080eb68974971
    epyc-orchestrator:src/features.py@6b45f4acf: 3bf4b3f4421ba2703de27f2a4dafda6a9844ca63
---
