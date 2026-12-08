---
schema: epyc.brief.v1
id: KVQ-SEALKV-BLOCK-MEAN-OFFSET-PROBE-1
box_text_sha: t:472b8682a3445d12
author: intake
written: '2026-12-08'
accepted: owner
where:
- epyc-root:research/deep-dives/intake-20261208-dec8/d04-sealkv-jetqsparse.md
- epyc-root:handoffs/active/long-context-program.md
approach: 'Load saved Qwen4/27B full-attention KV tensors offline, subtract shared per-channel across-token block means prior
  to q4_0/q4_1 quantization, and compare attention-logit KLD vs plain q4_0/q4_1 without touching GPU kernels.

  '
acceptance: Offline block-mean offset KLD/error JSON receipt filed with GO/DROP verdict.
non_goals:
- Do not modify production serving configs or run unapproved full-scale reproductions before local smoke/KLD gates pass.
tier: terra
grounded:
  at: '2026-12-08'
  blobs:
    epyc-root:research/deep-dives/intake-20261208-dec8/d04-sealkv-jetqsparse.md: cb5136a241e6d7b3914f5464fd49bf813274bf45
    epyc-root:handoffs/active/long-context-program.md: 219ffba173864d63d7cf638cb19aa8a37ceee917
---
