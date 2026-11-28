---
schema: epyc.brief.v1
id: GDN-VEC4-ROUTE-AUDIT
box_text_sha: t:c48d6a16d44703c2
author: intake
written: '2026-11-28'
accepted: auto
where:
- epyc-root:research/deep-dives/intake-nov28-gdn-serving/intake-3033.md
- epyc-llama:ggml/src/ggml-cuda/gated_delta_net.cu@b1e1864cb
approach: 'Root 1f30474ac. llama.cpp b1e1864cb ggml/src/ggml-cuda/gated_delta_net.cu::gdn_fused_try; GDN-FUSED-SERVED-GATE
  and NP2 closed. Join retained DF2 verify and decode dispatches to the C22 GDN code objects and bound the time in eligible
  scalar loads before considering a remap.

  The native wave64 S_v128 fallback has two rows per lane. Several served rows/fused variants already vectorize. A literal
  upstream guard can be dead code.

  Record wave width, lanes per column, rows per lane, aligned base/stride/offset for state and Q/K, KDA, K=1 vs K>1 and replay
  snapshots. Freeze all observed symbols and a held-out request window, including zero hits. Compare existing scalar, vector
  and scalar-load/quad-mapped paths. ISA dwordx4 proves width, not transaction coalescing; require memory counters, per-state
  parity and the existing deterministic/KLD checks before any isolated candidate can advance to a served comparison.

  '
acceptance: GDN-VEC4-ROUTE-AUDIT.json contains the pinned incumbent, inputs, per-item outcomes, missing cases and disposition
  under the acceptance conditions above.
non_goals: []
tier: local
grounded:
  at: '2026-11-28'
  blobs:
    epyc-root:research/deep-dives/intake-nov28-gdn-serving/intake-3033.md: a3542888b2220dce476f931cf7ae2e1ee09c70f6
    epyc-llama:ggml/src/ggml-cuda/gated_delta_net.cu@b1e1864cb: 10a002fc16beb58f918545088a10299093a6d6f0
---
