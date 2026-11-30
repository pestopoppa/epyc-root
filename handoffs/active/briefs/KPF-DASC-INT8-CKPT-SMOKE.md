---
schema: epyc.brief.v1
id: KPF-DASC-INT8-CKPT-SMOKE
box_text_sha: t:68a25f0d6e614440
author: intake
written: '2026-11-30'
accepted: owner
where:
- epyc-llama:src/llama-memory-recurrent.cpp
- epyc-root:handoffs/active/kv-cache-program.md
- epyc-root:scripts/session/preflight_membw.sh
- epyc-root:research/deep-dives/intake-nov30-mega-batch/sweep2-specdec-dpace-floodgates-dasc-q38fn.md
approach: 'Atop KPF-HYBRID-PREFIX-BUNDLE, add ~150-LOC DASC (W_max=64) + BF16 and per-(l,h,k) INT8 GDN checkpoint

  compression plus FlashStates recovery-unit GDS eviction in llama-memory-recurrent.cpp. Test the simpler

  DASC+INT8 path first; escalate to WEAVE Triton-to-HIP sketch only if INT8 exceeds KLD 0.005.

  '
acceptance: Checkpoint footprint drops >= 2.5x (BF16) or >= 5.0x (INT8), 16-chunk KLD is filed, and paired AP-W66/UFH14-A7
  returning-turn TTFT verdict decides DASC+INT8 vs WEAVE escalation.
non_goals:
- Do not implement tf-rewind tape logging (declined) or start WEAVE sketch rewrite before INT8 KLD results.
tier: terra
grounded:
  at: '2026-11-30'
  blobs:
    epyc-llama:src/llama-memory-recurrent.cpp: ebc66a9feffe08bbbb7d71e66a92699e51134c61
    epyc-root:handoffs/active/kv-cache-program.md: 27c86e656bb3f6bdb3c934499599df33bc6f9030
    epyc-root:scripts/session/preflight_membw.sh: 7786aa36d75624800f171080ef67ab6391321960
    epyc-root:research/deep-dives/intake-nov30-mega-batch/sweep2-specdec-dpace-floodgates-dasc-q38fn.md: e8a1234da8ffabee35ddcbb69efecd69dcde52f3
---
