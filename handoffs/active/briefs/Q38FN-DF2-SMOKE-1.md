---
schema: epyc.brief.v1
id: Q38FN-DF2-SMOKE-1
box_text_sha: t:ec0cfe66f7cc5516
author: intake
written: '2026-11-30'
accepted: owner
where:
- epyc-orchestrator:orchestration/model_registry.yaml
- epyc-root:scripts/session/preflight_membw.sh
- epyc-root:research/deep-dives/intake-nov30-mega-batch/sweep3-q38fn-dflash2-benice-dloop-dpace.md
approach: 'OP-D4 T1 (1.0 GB incoai Q4_K_M + Q8_0 DFlash2 GGUFs) is operator-approved. Run preflight_membw.sh

  and execute paired B-A-B-A decode across d1k/d26k/d64k on :8074 Q38FN UD-IQ4_XS (48T half & 96T host)

  comparing p_min in {0.0, 0.50} against incumbent C25 MTP; keep only if d26k/d64k >= 1.05x with 0 diffs.

  '
acceptance: Paired d1k/d26k/d64k decode tok/s, acceptance, greedy parity, slot save/restore parity, and KEEP/DROP verdict
  vs C25 MTP are filed with DIMM < 80C.
non_goals:
- Do not alter live production model_registry.yaml until a separate operator promotion decision lands.
tier: luna
grounded:
  at: '2026-11-30'
  blobs:
    epyc-orchestrator:orchestration/model_registry.yaml: 67ce9849e5f1c21b84796aa186a29395acc56868
    epyc-root:scripts/session/preflight_membw.sh: 7786aa36d75624800f171080ef67ab6391321960
    epyc-root:research/deep-dives/intake-nov30-mega-batch/sweep3-q38fn-dflash2-benice-dloop-dpace.md: ccb8c38423a8a9b309561f7e092a11e4344f582d
---
