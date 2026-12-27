---
schema: epyc.brief.v1
id: V141-DM-LORA-V4-T4-HOLDOUT-PROMOTE-1
box_text_sha: t:1adf1518a133c817
author: planning
written: '2026-12-27'
accepted: owner
where:
- epyc-root:handoffs/active/routing-program.md
- epyc-orchestrator:src/typed_decisions/decision_backend_pin.py@ac86af640
- epyc-orchestrator:scripts/server/orchestrator_stack.py@ac86af640
- epyc-orchestrator:orchestration/model_registry.yaml@ac86af640
- epyc-inference-research:data/s4-colab-dm-lora-v4/validation_calibration.json@b50db2b5b
approach: '1) Wait for end of the live Pixel 9 Pro test window, then serve the archived v4 LoRA GGUF on port 8198 and execute
  a paired A/B benchmark against incumbent v3 over the 60 disjoint T4 holdout queries with per-edge temperature scaling loaded
  from the calibration receipt.

  2) Compare per-edge AUROC, accuracy, ECE, and p50/p95 decision latency across all five routing edges, verifying zero leakage
  against v3 and v4 training sets.

  3) On PASS, update the adapter path and per-edge temperature map across decision_backend_pin.py, orchestrator_stack.py,
  and model_registry.yaml, restart port 8198, run stack_drift_check --v14 expecting zero drift, and run targeted orchestrator
  wiring unit tests before handing back to AutoPilot.

  '
acceptance: pytest -p no:cacheprovider -o addopts="" --tb=short tests/unit/test_decision_backend_pin.py tests/unit/test_stack_drift_check.py
new_tests:
- tests/unit/test_decision_backend_pin.py
- tests/unit/test_stack_drift_check.py
non_goals:
- Do not interrupt Daniele's live Pixel 9 Pro test window or touch production v14 model weights outside port 8198.
tier: sol
grounded:
  at: '2026-12-27'
  blobs:
    epyc-root:handoffs/active/routing-program.md: 7a861f2c9751df099c0462e2140ae26e36882182
    epyc-orchestrator:src/typed_decisions/decision_backend_pin.py@ac86af640: 8e5b7ff61423d01376046e767b87dc9ae6a5c464
    epyc-orchestrator:scripts/server/orchestrator_stack.py@ac86af640: 9a65bb053663008d751305267910d060a3d45c3b
    epyc-orchestrator:orchestration/model_registry.yaml@ac86af640: cddb1e53f62be34f8a094a5d9bb0a01fae342170
    epyc-inference-research:data/s4-colab-dm-lora-v4/validation_calibration.json@b50db2b5b: 984b881a785f5d1aee3bc4526253ecc574fb7b5d
---
