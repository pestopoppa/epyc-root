---
schema: epyc.brief.v1
id: AKX-WAVE64-REDUCE-CODEGEN
box_text_sha: t:773e30a6e8a8bbda
author: intake
written: '2026-11-28'
accepted: auto
where:
- epyc-root:research/deep-dives/intake-nov28-gdn-serving/intake-3040.md
- epyc-root:research/deep-dives/intake-nov28-gdn-serving/intake-3047.md
approach: 'Root 1f30474ac. AKX-ALL-28 v0.1.15 compile record and TileLang #3959 reduce.cc. Compare retained MI210 TileLang
  build failures and archived reduction code with the tagged single-wave workspace predicate, recording exact compatibility
  requirements before any native trial.

  The earlier MI210 build required compatibility shims. The upstream author checked MI250X at 6.2.4 on an earlier commit;
  the current local 6.2 build and hot-path eligibility remain open.

  Freeze one-wave and cross-wave reference reductions, targets 32 and 64, compiler and flags. Preserve rejected builds, emitted
  LDS/barriers and PyTorch scalar reference across sizes. Use an unchanged multi-wave case and held-out tail. A later isolated
  build must prove the same live operator saves time; four-to-two barriers alone never constitutes a speed result.

  '
acceptance: AKX-WAVE64-REDUCE-CODEGEN.json contains the pinned incumbent, inputs, per-item outcomes, missing cases and disposition
  under the acceptance conditions above.
non_goals: []
tier: local
grounded:
  at: '2026-11-28'
  blobs:
    epyc-root:research/deep-dives/intake-nov28-gdn-serving/intake-3040.md: 0e68c8e08d4773b0dd3a08192134b9afb03d6e0a
    epyc-root:research/deep-dives/intake-nov28-gdn-serving/intake-3047.md: 33a2bbc47bee127cddd0319519cf47233a9a1660
---
