---
schema: epyc.brief.v1
id: UFH14-B1
box_text_sha: efa64686bac074c8
author: backfill
written: '2026-11-20'
accepted: owner
where:
- epyc-inference-research:scripts/kernel_rnd/autokernel/loop/actors.py
- epyc-root:harness/opencode-plugin
- epyc-orchestrator:src/graph/compaction.py
approach: 'Epic; first concrete step: inventory D1-D5 client fixes in /mnt/raid0/llm/tmp/ds41-c95/run2.py and proxy2.py and
  write them as one model-independent settings module (names and defaults) that the AutoKernel actor launch in actors.py reads;
  opencode/codex provider configs (B1c) and orchestrator compaction (HS-4) follow as separate steps. Acceptance is the closest
  check: actors.py imports the shared settings.

  '
acceptance: grep -q 'harness_client_settings' /workspace/repos/epyc-inference-research/scripts/kernel_rnd/autokernel/loop/actors.py
non_goals:
- no change to C95 experiment results
tier: luna
grounded:
  at: '2026-12-24'
  blobs:
    epyc-inference-research:scripts/kernel_rnd/autokernel/loop/actors.py: 4b1af594edcb9321c3919621fd981017aba605ef
    epyc-root:harness/opencode-plugin: tree:22b5ddafb38cd8cf2c3dd223e99812f4d34c2993
    epyc-orchestrator:src/graph/compaction.py: 2041bbd81f3f961e14bba5d0df997a16f7c7cd7d
---
