---
schema: epyc.brief.v1
id: QUANT-SCALE-REBASE-WITNESS
box_text_sha: t:01503d0c075c3692
author: intake
written: '2026-11-28'
accepted: auto
where:
- epyc-root:research/deep-dives/intake-nov28-gdn-serving/intake-3036.md
- epyc-root:research/deep-dives/intake-nov28-gdn-serving/intake-3045.md
- epyc-llama:src/llama-graph.cpp@b1e1864cb
approach: 'Root 1f30474ac. llama.cpp b1e1864cb ggml/src/ggml.c, src/llama-graph.cpp; root FOLD-CENSUS-1; b12818 ggml_mul_mat
  and ggml_mul_mat_id. Build a pinned rebase fixture manifest for scalar, channel, expert and channel-by-expert scales with
  positive and negative CPU reference outputs.

  The fork has prior narrow NVFP4 overlap. Scale sidecars, graph builder, M(O)E indexing, CPU repack and backend rejection
  all affect correctness.

  Use independent dense/routed microtensors and deliberately distinct per-axis scales, absent/wrong shape and F32-type negatives.
  Check views, split weights, LoRA and fallback declarations including the MoE cache. Preserve raw outputs and precise placement/refusal
  for all cases, hold out an expert permutation. Require agreement vs explicit F32 epilogue and no silent CPU fallback before
  a HIP compatibility run. Compare HBM/DDR bytes and conversion cost only when actual scaled models require it.

  '
acceptance: QUANT-SCALE-REBASE-WITNESS.json contains the pinned incumbent, inputs, per-item outcomes, missing cases and disposition
  under the acceptance conditions above.
non_goals: []
tier: local
grounded:
  at: '2026-11-28'
  blobs:
    epyc-root:research/deep-dives/intake-nov28-gdn-serving/intake-3036.md: 6721f70eb45f107532aed46061c26879e91b16c4
    epyc-root:research/deep-dives/intake-nov28-gdn-serving/intake-3045.md: 3f5e758cb41bdd5859900930efa587d46ef32de0
    epyc-llama:src/llama-graph.cpp@b1e1864cb: 04d7e473b0d068d3a68a53781f7a335b96c455c8
---
