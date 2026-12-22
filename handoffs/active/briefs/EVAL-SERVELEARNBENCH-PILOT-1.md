---
schema: epyc.brief.v1
id: EVAL-SERVELEARNBENCH-PILOT-1
box_text_sha: t:e57398a7b5643c10
author: intake
written: '2026-12-22'
accepted: owner
where:
- epyc-orchestrator:scripts/benchmark/tu_mh1_shared_acceptance.py
- epyc-root:handoffs/active/eval-tower-program.md
- epyc-root:research/deep-dives/intake-20261222-dec22/w2_2_servelearnbench_repo.md
approach: 'Wire Apache-2.0 Infini-AI-Lab/ServeLearnBench@57aa919 via sys.path with an enforced fingerprint(''banking_l1'')
  preflight assertion. Schedule a bounded local pilot against :8070 Qwen4-35B-A3B using ModelConfig(base_url=''http://127.0.0.1:8070/v1'',
  api_key=''EMPTY'', reasoning_effort=None, max_tokens=8192) at workers<=2 across 4 windows comparing Blind, Oracle, RAG,
  and our SkillBank/SWM-lite Method adapter. Report Hidden (84) and Fully Specified (94) slices separately with deterministic
  DB-hash grading and record the matching T4-v1.1 smart-novice 4-arm ablation spec.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_servelearnbench_pilot_preflight.py
new_tests:
- tests/unit/test_servelearnbench_pilot_preflight.py
non_goals:
- Do not run training-based self-improvement on serving traces or use an LLM judge on Banking L1.
- Do not exceed workers<=2 or contend with active AutoPilot T2/T4 runs on :8070.
tier: luna
grounded:
  at: '2026-12-22'
  blobs:
    epyc-orchestrator:scripts/benchmark/tu_mh1_shared_acceptance.py: c1def26b59956ec7f8acc8486fe0f5c09c19b3b4
    epyc-root:handoffs/active/eval-tower-program.md: 5bf4db8d628225f8872ce8a98b02a60099458c2c
    epyc-root:research/deep-dives/intake-20261222-dec22/w2_2_servelearnbench_repo.md: c7e4fa51870e64aaf6851748647182aedd324044
---
