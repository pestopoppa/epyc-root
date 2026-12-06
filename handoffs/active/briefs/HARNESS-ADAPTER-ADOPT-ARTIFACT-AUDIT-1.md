---
schema: epyc.brief.v1
id: HARNESS-ADAPTER-ADOPT-ARTIFACT-AUDIT-1
box_text_sha: t:99d348fea4b128ff
author: intake
written: '2026-12-06'
accepted: auto
where:
- epyc-inference-research:scripts/benchmark/harness_adapter_merge_eval.py
approach: 'Read HF repo/bucket file listings only (no weight download); record artifact metadata; mark each artifact adopt-candidate
  or not for the existing merge-eval path.

  '
acceptance: A JSON table lists every published adapter artifact with size, sha256, base model id, LoRA rank/targets and a
  go/no-go for the offline merge path, and the codex GGUF Q8_0 size is resolved from the HF file listing.
non_goals: []
tier: local
grounded:
  at: '2026-12-06'
  blobs:
    epyc-inference-research:scripts/benchmark/harness_adapter_merge_eval.py: bf1537d072b33f3cbe33da343cfd150e984aff27
---
