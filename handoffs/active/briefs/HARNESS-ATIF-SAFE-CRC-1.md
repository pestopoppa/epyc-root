---
schema: epyc.brief.v1
id: HARNESS-ATIF-SAFE-CRC-1
box_text_sha: t:f451af8269eaf91e
author: intake
written: '2026-12-01'
accepted: auto
where:
- epyc-orchestrator:src/prompt_builders/tool_picker.py
- epyc-orchestrator:src/features.py
- epyc-orchestrator:src/builtin_tools.py
approach: 'Embed deterministic stdlib atif-scan/selfprotect checks in-process via asyncio.to_thread (no extra proxy hop) and
  add offline CRC calibration to ORCHESTRATOR_TOOL_SELECTOR behind default-False feature flags.

  '
acceptance: Pytest passes on inert tamper/escape-smuggling fixtures, offline safeagents-judge-bench holdout JSON reports balanced
  accuracy/FPR (zero leakage), and offline CRC replay on frozen orchestrator tool logs outputs calibrated k(alpha) + retained
  prefix token ratio under prompt_stable_prefix.
non_goals: []
tier: local
grounded:
  at: '2026-12-01'
  blobs:
    epyc-orchestrator:src/prompt_builders/tool_picker.py: 4e561e879c318df2689a79382b8b78b4e1965de4
    epyc-orchestrator:src/features.py: 7d139eb952f9ee374daaeb31c2e8cf3d02202bf3
    epyc-orchestrator:src/builtin_tools.py: 4ca072b28a66a14ac100107dcbbeebda56efa1dc
---
