---
schema: epyc.brief.v1
id: Q38FN-DF2-PORT-1
box_text_sha: t:6da84019db2d58bd
author: intake
written: '2026-11-30'
accepted: owner
where:
- epyc-llama:src/models/qwen4exp.cpp
- epyc-llama:common/speculative.cpp
- epyc-llama:src/models/dflash.cpp
- epyc-root:research/deep-dives/intake-nov30-mega-batch/sweep3-q38fn-dflash2-benice-dloop-dpace.md
approach: 'Fork from champion C25 (e2248eb21) on an experimental branch; mirror deepseek4.cpp''s dsv4_hc_mean

  into qwen4exp.cpp so the DFlash2 target-hidden tap receives the 4-stream mean instead of raw res_hc.

  Wire --spec-draft-p-min truncation inside speculative.cpp''s is_dflash2 branch (bit-exact at 0.0),

  assert mask_token_id == 248077 at load, and optionally support trimmed draft-vocab LM head in dflash.cpp.

  '
acceptance: Experimental CPU+HIP build succeeds, verify_ggml_linkage.sh exits 0, HC-mean tap and is_dflash2 p_min unit tests
  pass (bit-exact at 0.0), and mask_token_id startup check passes.
non_goals:
- Do not modify frozen production v10 tree or promote binaries before Q38FN-DF2-SMOKE-1 passes.
tier: luna
grounded:
  at: '2026-11-30'
  blobs:
    epyc-llama:src/models/qwen4exp.cpp: 46d97a948eae25f3fdb451338a4d6d43c284dfd5
    epyc-llama:common/speculative.cpp: 2b365cf37a40c789c52fc38a2ec2420ce5b4a858
    epyc-llama:src/models/dflash.cpp: d7370613cda6335ee4b88b3e444143c43fd689ad
    epyc-root:research/deep-dives/intake-nov30-mega-batch/sweep3-q38fn-dflash2-benice-dloop-dpace.md: ccb8c38423a8a9b309561f7e092a11e4344f582d
---
