---
schema: epyc.brief.v1
id: MM-VISION-RESERVE-CAPS-AND-QWEN4-PARITY-1
box_text_sha: t:4746a26139243754
author: intake
written: '2026-12-27'
accepted: owner
where:
- epyc-root:handoffs/active/speech-and-multimodal.md
- epyc-orchestrator:orchestration/model_registry.yaml@ac86af640
- epyc-root:research/deep-dives/intake-20261227-dec27/k1_misc_a.md
- epyc-root:research/deep-dives/intake-20261227-dec27/k2_serving_prs.md
- epyc-root:research/deep-dives/intake-20261227-dec27/k4_vllm_avm.md
approach: '1) Inspect every active vision and OCR launcher script to ensure worst-case encoder scratch memory is computed
  directly from the same per-modality resolution and frame-count limits enforced during request preprocessing.

  2) Diff special control-token IDs, long-video frame limits, and quantization exclusion lists from the official model configuration
  against our served local registry entry.

  3) Add targeted regression fixtures verifying missing-placeholder fallback handling, image spans crossing KV boundaries,
  and zero out-of-memory faults on maximum-resolution synthetic inputs.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_mm_vision_reserve_caps_qwen4_parity.py
new_tests:
- tests/unit/test_mm_vision_reserve_caps_qwen4_parity.py
non_goals:
- Do not deploy native FP8 GEMM on MI210 gfx90a (no FP8 hardware) or alter live vision ports without parity verification.
tier: luna
grounded:
  at: '2026-12-27'
  blobs:
    epyc-root:handoffs/active/speech-and-multimodal.md: 2fe8bf3dc1041addccd84e38e273b0bff427460f
    epyc-orchestrator:orchestration/model_registry.yaml@ac86af640: cddb1e53f62be34f8a094a5d9bb0a01fae342170
    epyc-root:research/deep-dives/intake-20261227-dec27/k1_misc_a.md: 205ec5984b6a2979be1e3b8bbd70772ac235d083
    epyc-root:research/deep-dives/intake-20261227-dec27/k2_serving_prs.md: 5401cba1406eb3fa7ea60a4daef64fc8984e7875
    epyc-root:research/deep-dives/intake-20261227-dec27/k4_vllm_avm.md: 59e4f31d275978b3e4e5ed1e7312c5e42fbff186
---
