---
schema: epyc.brief.v1
id: TD19-PROVENANCE-AND-GRAFT-1
box_text_sha: t:a4a5c2ec9b876312
author: intake
written: '2026-11-30'
accepted: owner
where:
- epyc-orchestrator:src/typed_decisions/decision_backend_pin.py
- epyc-orchestrator:src/typed_decisions/native.py
- epyc-root:research/deep-dives/intake-nov30-mega-batch/sweep3-frontier-decision-models-knowline-mammoth-elephant.md
approach: 'Extend decision_backend_pin.py to pin <arch>.attention.causal and prevent double-scaling KnowLine folded-RMSNorm
  temperature. Port MIT --header, --debias N cyclic choice rotation, and UTF-8 ordered JSON into native.py, plus vendor MIT
  GGUF header grafting pinned to enable_thinking=false.

  '
acceptance: Typed-decision unit tests pass on repos/epyc-orchestrator/src/typed_decisions/ covering causal pinning, folded-norm
  guard, --debias N, UTF-8 key order, and grafted header parity <= 0.004.
non_goals:
- Do not use --override-kv (banned by decision_backend_pin.py) or adopt ROCmFPX custom quant types.
tier: luna
grounded:
  at: '2026-11-30'
  blobs:
    epyc-orchestrator:src/typed_decisions/decision_backend_pin.py: 5f1c02e896de0659c0b7ed785bb5bb0392202044
    epyc-orchestrator:src/typed_decisions/native.py: e23ef30becc9f992905cd4ce36e77a9134bf3faf
    epyc-root:research/deep-dives/intake-nov30-mega-batch/sweep3-frontier-decision-models-knowline-mammoth-elephant.md: e0665fbef37b3e417038fc5ec44875d1657830b8
---
