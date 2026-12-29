---
schema: epyc.brief.v1
id: RTG-DMLORA-V6-LIVE-AB-AND-CUTOVER-1
box_text_sha: t:7c7dc6d1f89e912c
author: wrap-up
written: '2026-12-29'
accepted: owner
where:
- epyc-orchestrator:src/typed_decisions/predispatch_classifier.py@6b45f4acf
- epyc-orchestrator:scripts/server/orchestrator_stack.py@6b45f4acf
- epyc-orchestrator:orchestration/model_registry.yaml@6b45f4acf
approach: '1) Run scratch/run_dm_lora_v6_vs_v5_8198_ab.py --keep-v6-on-pass once S1 restores GPUs. 2) Verify hardneg_val acc
  >= v5 - 1pp, 0 unsafe-finalize regressions, and 5/5 head smoke with v6 calibrated temps (2.0302/2.8723/5.7692/3.4691/4.8664).
  3) Sync v6 pin into EO/EIR registries on GO, reload :8000 at NI=0 taskset -c 20-23 via reload_8000_clean.py, refresh live_lineup.json,
  and unpause AutoPilot into T3->T4.

  '
acceptance: python3 -c 'import json; d=json.load(open("/mnt/raid0/llm/tmp/dm_lora_v6_vs_v5_live_8198_ab_20261229.json"));
  assert d.get("verdict") in ("GO","NO-GO")'
non_goals:
- Do not unpause AutoPilot before S1 finishes MI210 GPU sprint and :8198/:8070/:8083/:8102 are all 200 OK.
tier: sol
grounded:
  at: '2026-12-29'
  blobs:
    epyc-orchestrator:src/typed_decisions/predispatch_classifier.py@6b45f4acf: d6b93a310df9cf53468e214659b80e0874faa23d
    epyc-orchestrator:scripts/server/orchestrator_stack.py@6b45f4acf: 7b0cc8ba3a4d7fe2af40d3f9e0f7e5d8a5634816
    epyc-orchestrator:orchestration/model_registry.yaml@6b45f4acf: 14e4c01c5285eeae47c42e3c2e370202fcae69f9
---
