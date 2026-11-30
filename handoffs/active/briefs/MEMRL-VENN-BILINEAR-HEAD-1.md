---
schema: epyc.brief.v1
id: MEMRL-VENN-BILINEAR-HEAD-1
box_text_sha: t:a59c80d61d1e01c6
author: intake
written: '2026-11-30'
accepted: owner
where:
- epyc-orchestrator:src/features.py
- epyc-orchestrator:src/typed_decisions/native.py
- epyc-orchestrator:orchestration/repl_memory
- epyc-root:research/deep-dives/intake-nov30-mega-batch/harness-vdm-ebr-shepherd-sag-ebpf.md
approach: 'Implement Venn''s rank-16 BilinearHead (49,153 params, store-offline AWR training, <0.5 ms CPU scoring)

  and grouped-CV debiased-ECE calibration gate over EmbeddingGemma-2 episodic rows behind a default-False

  flag. Enforce strict advisory-only contract that refuses security/guardrail callers.

  '
acceptance: Offline train+eval unit tests pass (<0.5 ms p95 CPU), grouped-CV debiased ECE and held-out accuracy vs KNN are
  filed, and non-guardrail test refuses security callers.
non_goals:
- Never allow Venn BilinearHead to make authoritative security or containment decisions.
tier: luna
grounded:
  at: '2026-11-30'
  blobs:
    epyc-orchestrator:src/features.py: 6d23ada2011711ec6bc2659fe01af3eaa4759613
    epyc-orchestrator:src/typed_decisions/native.py: e23ef30becc9f992905cd4ce36e77a9134bf3faf
    epyc-orchestrator:orchestration/repl_memory: tree:6ca8e9f926fdbaacf98c35b1549fd944a621b3d2
    epyc-root:research/deep-dives/intake-nov30-mega-batch/harness-vdm-ebr-shepherd-sag-ebpf.md: e4e9ff1f39d374fd99d3f84b5540f52c5d0ac57e
---
