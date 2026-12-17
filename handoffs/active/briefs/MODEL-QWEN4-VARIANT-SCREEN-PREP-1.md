---
schema: epyc.brief.v1
id: MODEL-QWEN4-VARIANT-SCREEN-PREP-1
box_text_sha: t:5052cf0592c537d8
author: intake
written: '2026-12-17'
accepted: owner
where:
- epyc-root:handoffs/active/model-evaluation-queue.md
approach: 'Prepare an offline conversion/load/metadata parity checklist for Lean v3 attention-delta (isolated from NVFP4),
  HyperAlignment scale-1.0 LoRA, and TableFree Q3/Q4 GGUF (-22.9 pp TriviaQA, closed-book + grounded checks) while explicitly
  retaining the separate graphene side-quest carryover.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' tests/test_qwen4_variant_screen_prep.py
new_tests:
- tests/test_qwen4_variant_screen_prep.py
non_goals:
- Do not trigger training, swap production weights, or claim TableFree phone fit.
tier: local
grounded:
  at: '2026-12-17'
  blobs:
    epyc-root:handoffs/active/model-evaluation-queue.md: 0bdaa20396c127944437e85ffa73f4e519800f5c
quality_override: intake-stage4-new-box-brief
---
