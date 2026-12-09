---
schema: epyc.brief.v1
id: KPF62-COMPRESSED-ANCHOR-SELECTOR-1
box_text_sha: t:f851c573934b358d
author: intake
written: '2026-12-09'
accepted: owner
where:
- epyc-root:handoffs/active/kv-cache-program.md
- epyc-root:research/deep-dives/intake-20261209-dec9/w2d-kv-recomp-and-memory-bench.md
approach: 'Evaluate query-conditioned and compressed-anchor boundary selection algorithms strictly on pure-attention chunk
  manifests under existing G0/G3 gates, refusing any non-prefix splicing across GDN recurrent states.

  '
acceptance: Offline attention-only comparison receipt reports selection overhead, recomputed-token fraction, G0 identity,
  and G3 quality delta vs incumbent KPF-62 selector with GO/DROP verdict.
non_goals:
- Do not apply non-prefix KV splicing to hybrid GDN layers without recurrent-state continuity proofs.
tier: terra
grounded:
  at: '2026-12-09'
  blobs:
    epyc-root:handoffs/active/kv-cache-program.md: 942800f32160795b4dbd73fca072bb8a01919bba
    epyc-root:research/deep-dives/intake-20261209-dec9/w2d-kv-recomp-and-memory-bench.md: 27134d6d6f4474d2c43e62c2ccf63ed2b2ae9171
---
