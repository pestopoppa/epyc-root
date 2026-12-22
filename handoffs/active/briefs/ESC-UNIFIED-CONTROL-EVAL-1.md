---
schema: epyc.brief.v1
id: ESC-UNIFIED-CONTROL-EVAL-1
box_text_sha: t:03c564727dfc4867
author: intake
written: '2026-12-22'
accepted: owner
where:
- epyc-orchestrator:src/api/routes/chat_delegation.py
- epyc-orchestrator:src/api/routes/chat_delegation_reports.py
- epyc-orchestrator:src/proactive_delegation/delegator.py
- epyc-orchestrator:src/graph/compaction.py
- epyc-root:research/deep-dives/intake-20261222-dec22/path4_control_baseline_and_eval.md
approach: 'Build the single versioned apples-to-apples 5-arm fleet escalation/delegation benchmark harness across R1 (:8070->:8083),
  R2 (:8083->:8074), and R3 (:8074->:8070) using frozen repository snapshots, identical pre-switch source traces, three fresh
  recipient output budgets B={128,384,2048} with <=5% upper-budget censoring check, separate COLD vs WARM cache tracking,
  and Holm alpha=0.05 single go-forward decision statistics (<=2 pp noninferiority + >=10% end-to-end LB savings vs Arm 1).
  Implement the deterministic default-OFF Arm 1 packet contract (stable leading prefix; changing tail with 50-150 tok Already-Considered
  / Dead-End Tracks brief, exact symbol/error pointers, and verbatim edit-site lines <=1024 tok with charged top-up) and fix
  the four verified live orchestrator wiring bugs (compact formatter dropping ctx_for_specialist/corpus_ctx, dead TaskState.context
  compaction, additive-only DCP seed, and cache-busting prepended reminders in ProactiveDelegator). Gate live :8074 warm-cache
  arms on LLAMA-DSV4-CACHE-CLEAR-COMPRESSED-1 passing its 2-slot byte-exact state-restore test.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_esc_unified_control_eval.py
new_tests:
- tests/unit/test_esc_unified_control_eval.py
non_goals:
- Do not flip DS41F cache_prompt=true in production before LLAMA-DSV4-CACHE-CLEAR-COMPRESSED-1 clears.
- Do not run live inference or contend with active AutoPilot runs in this offline implementation box.
tier: terra
grounded:
  at: '2026-12-22'
  blobs:
    epyc-orchestrator:src/api/routes/chat_delegation.py: b78e2773e34e84f07fba7644c2a0e82626490601
    epyc-orchestrator:src/api/routes/chat_delegation_reports.py: 6e3899dc46dfd4d620f670663cb0f75835decbf3
    epyc-orchestrator:src/proactive_delegation/delegator.py: 44e70fc0cc202e1c6c21266c71e9c395b003e982
    epyc-orchestrator:src/graph/compaction.py: 2041bbd81f3f961e14bba5d0df997a16f7c7cd7d
    epyc-root:research/deep-dives/intake-20261222-dec22/path4_control_baseline_and_eval.md: 5e3e0721be3377151a86dad8bdbd2f91372496c2
---
