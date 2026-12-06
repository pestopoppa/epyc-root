---
schema: epyc.brief.v1
id: KVC-GDN-SCORER-REPLAY-1
box_text_sha: t:1f3381863887aef7
author: intake
written: '2026-12-06'
accepted: auto
where:
- epyc-llama:src/llama-kv-compress.cpp
approach: 'Expected Attention scored 1 of 32 at keep 0.8 on the hybrid 27B. GateSight scores KV from three scalars per recurrent-layer
  head with small shipped networks (27B and Flash-Next only, trained on BF16 signals), needs no recurrent-state recompute
  and has a CPU path. KV2 is dense-only and would break at the first recurrent layer, so it stays a dense control at most.
  The replay separates a scorer failure from an eviction-mechanics failure and adds a recurrent-aware arm to the existing
  screen. This is the learned-prior arm that the Dec 5 attention-routing monitor waits for; report it under the same EA-POOL-SCREEN
  verdict.

  '
acceptance: 'a JSON receipt holds, for 3 prefixes of 8k-32k, the top-10% and top-20% overlap and Spearman of GateSight against
  Expected-Attention per attention layer with random and key-norm controls, the teacher-forced KL of each keep set against
  the full cache, and for keep 0.8 and 0.5 the 60-item score of each arm against the full cache, with a verdict per arm: within
  3 items of full, or not. Stop rule: model Qwen3.8-27B Q8_0 (signals captured in BF16 first) · build Super-Champion 97163a1a5
  · metric 60-item score vs full cache (higher) · question: is the compaction failure on hybrids a scorer problem · effect
  vs error: the existing KEEP rule is within 3 of 60 items of full · checkpoints: overlap stage on CPU, KL screen, then keep
  0.8, then 0.5 · stop on answer: any arm within 3 items at keep 0.8 proceeds to 0.5 · futility: if GateSight and Expected-Attention
  keep sets overlap above 0.8 at the top 20% the scorer is not the difference and the eviction stage is skipped'
non_goals: []
tier: local
grounded:
  at: '2026-12-06'
  blobs:
    epyc-llama:src/llama-kv-compress.cpp: 5b239a4888c0a8aa059e9d76994f627ee88665e7
---
