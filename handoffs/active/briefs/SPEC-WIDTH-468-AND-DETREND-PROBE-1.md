---
schema: epyc.brief.v1
id: SPEC-WIDTH-468-AND-DETREND-PROBE-1
box_text_sha: t:f5af35c5147887ad
author: intake
written: '2026-12-08'
accepted: owner
where:
- epyc-llama:ggml/src/ggml-cuda/mmvq.cu
- epyc-root:research/deep-dives/intake-20261208-dec8/d08-looped-lm-speculation.md
approach: 'Run 3 interleaved MI210 pairs at verify widths {4, 6, 8} around mmvq.cu:727 (4->5 dense MMVQ/MMQ switch) at fixed
  context, and specify SPIRIT-style prefix-length de-trending plus confidence-bound switch hysteresis for CAFE-3.

  '
acceptance: MI210 width {4,6,8} receipt JSON + CAFE-3 de-trending spec update filed.
non_goals:
- Do not modify production serving configs or run unapproved full-scale reproductions before local smoke/KLD gates pass.
tier: terra
grounded:
  at: '2026-12-08'
  blobs:
    epyc-llama:ggml/src/ggml-cuda/mmvq.cu: 9160b9fd3c7fe13fab930a85ffe987de9db5bc7a
    epyc-root:research/deep-dives/intake-20261208-dec8/d08-looped-lm-speculation.md: da3e51ca96dc946777dbe486f6c099153cc591fd
---
