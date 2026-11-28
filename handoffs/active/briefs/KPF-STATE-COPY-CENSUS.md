---
schema: epyc.brief.v1
id: KPF-STATE-COPY-CENSUS
box_text_sha: t:19928690759e7d07
author: intake
written: '2026-11-26'
accepted: auto
where:
- epyc-root:handoffs/active/kv-cache-program.md
- epyc-root:research/deep-dives/intake-nov26-kernels/9644.md
- epyc-root:research/deep-dives/intake-nov28-gdn-serving/intake-3035.md
approach: 'Pin trace and source revisions plus the initial state; follow each pointer, dtype and byte count across gather,
  transition and scatter. Compare direct-write candidates to current device replay counts. Include a later trace and poisoned
  non-target slots. Report unresolved copies separately; stop at no remaining transfer. Require unique destination slots
  and read-before-write fences before any aliasing experiment. Count residual transitions separately from the host checkpoint
  copy already covered by Q8-SERVED-CKPT-COPY-1.

  For the read-side census, extend the existing census with an eligibility column for the upstream read-side cache-row
  view; annotate each retained CPU/HIP dispatch with gather bytes, time, dtype and alias/ownership exclusions.

  Freeze the 27B/A3B request traces, graph and store hashes. Split by request, retain a later window and report eligible/total,
  missing/inconclusive and bytes/time per forward. Baseline is the actual C22 gather. Keep full preallocation, reset/zeroing,
  nonidentity, extra state, custom/BF16 conversion, rollback snapshots and packed replay inputs separate. For a surviving
  candidate compare recurrent/conv and output hashes after reset, reuse, replay and rollback, plus non-fused chunk ordering
  and real wall time. Stop if eligible cost cannot clear the existing serving noise floor.'
acceptance: KPF-STATE-COPY-CENSUS.json contains slot, dtype, source, destination, bytes, barrier, phase. Every state-sized
  copy in the pinned paths has one owner or an explicit unresolved alias.
non_goals: []
tier: local
grounded:
  at: '2026-11-28'
  blobs:
    epyc-root:handoffs/active/kv-cache-program.md: 2f5b2cf049b5aaabedda5fd914297b333f229904
    epyc-root:research/deep-dives/intake-nov26-kernels/9644.md: 79ff2d372c5d521a4ba3745b49c643a4dd71e08e
    epyc-root:research/deep-dives/intake-nov28-gdn-serving/intake-3035.md: 904d24ef9a27d572a17c26e47c589b6588f5b766
---
