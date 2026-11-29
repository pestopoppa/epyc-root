---
schema: epyc.brief.v1
id: C22-QSA-KEY-LIVE
box_text_sha: t:c89c5260cf5ee203
author: owner
written: '2026-11-29'
accepted: owner
where:
- epyc-root:handoffs/active/kernel-champion-and-promotion.md
approach: 'Preserve completed block keys in cache-owned roots and publish generation-bound
  tickets only after successful CPU graph completion and the exact retained frontier.
  Prove rejection, slot reuse, reset and graph scratch lifetime with the real patched
  llama_decode path; untested HTTP scheduler hooks remain a separate gate.

  '
acceptance: ctest --test-dir /mnt/raid0/llm/tmp/v11-native-matrix-packet-20261128/perf20-screen/qsa-key-live-build-build-codex-qsa-key-live-20261129T111533Z-d9c5e2/build-candidate
  --no-tests=error --output-on-failure -R "^(test-qwen4exp-qsa-key-reuse|test-qwen4exp-fused-rope|test-mtp-input-reset|test-mtp-draft-window|test-spec-dtree-paths|test-spec-rng-poskey|test-spec-dists-trunc|test-qwen4exp-qsa-key-reuse-default)$"
non_goals:
- No model, HTTP scheduler, throughput or production qualification in the synthetic
  build stage.
tier: sol
grounded:
  at: '2026-11-29'
  blobs:
    epyc-root:handoffs/active/kernel-champion-and-promotion.md: 17a3bebd723fb4da25c103b5e7c5a32f6b31116d
---
