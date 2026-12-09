---
schema: epyc.brief.v1
id: CPU-GDN-OPT229-KLD-AND-PREFILL-PROBE-1
box_text_sha: t:a11438703c4575f9
author: intake
written: '2026-12-09'
accepted: auto
where:
- epyc-llama:ggml/src/ggml-cpu/ops.cpp@fdfabc802
- epyc-root:research/deep-dives/intake-20261209-dec9/d02-kda-amx-and-flashkda.md
approach: 'Wait until v12 ships, evaluate the existing chunked recurrence flag already sitting in ops.cpp under strict KLD
  and per-operator profiling on 48T, and only design a value-split L2-window kernel if recurrence dominates prefill latency.

  '
acceptance: Post-v12 Zen 5 48T ABBA prefill tok/s, GDN time-share breakdown, and KLD parity receipt for OPT-229 filed with
  KEEP/DROP verdict and explicit GO/NO-GO on KDA value-split extension.
non_goals:
- Do not modify frozen fdfabc802 pre-v12 or port FlashKDA chunk-16 BF16 onto Qwen GDN.
tier: sol
grounded:
  at: '2026-12-09'
  blobs:
    epyc-llama:ggml/src/ggml-cpu/ops.cpp@fdfabc802: de05595c80e36844744540b760ad1c128ea0dc28
    epyc-root:research/deep-dives/intake-20261209-dec9/d02-kda-amx-and-flashkda.md: 0ff081ec492f9dc5c4a87dd5279a47448068fa59
---
