---
schema: epyc.brief.v1
id: HIP-GRAPH-SLOTMODE-KEY-DESIGN-1
box_text_sha: t:02a28529f2cdd9b2
author: intake
written: '2026-12-06'
accepted: auto
where:
- epyc-llama:src/llama-graph.h
approach: 'JS2 pre-captures one graph per mode; vLLM keys on padded size x query length and SGLang uses power-of-two buckets
  up to 128 (read from the JS2 repo at 9b91689). The design copies the keying idea only. It is a document, gated on the tail
  probe so it is not written if the tail is under 5% of wall time.

  '
acceptance: a design note in the handoff names the reuse predicate that fails today, the key (slot-count bucket x spec mode
  x verify width), at most 8 buckets x 2 modes, the measured or bounded HBM cost per captured graph, and a go or no-go line
  that cites the tail-probe receipt.
non_goals: []
tier: local
grounded:
  at: '2026-12-06'
  blobs:
    epyc-llama:src/llama-graph.h: 8975c98936c780fbe4791842f4b8bee140c5d6ae
---
