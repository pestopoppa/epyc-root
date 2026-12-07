---
schema: epyc.brief.v1
id: PM-SINGLE-DEPLOY-LOOP
box_text_sha: t:02debdd879fe27b1
author: coordinator
written: '2026-12-07'
accepted: owner
where:
- epyc-root:scripts/coordination/rowflow/deploy_rowflow.sh
- epyc-root:scripts/coordination/tests/test_deploy_rowflow_lock_claim.py
approach: 'Inspect the archived D9 patch (epyc-inference-research a37633d4a) against current deploy_rowflow.sh (:49,:124-128
  lock, :253-268 logs, :307-326 DEPLOYED.json writer), add verified post-write DEPLOYED.json target-SHA readback failure checks
  and unique per-loop log IDs if missing, and cover lock refusal plus SHA mismatch with targeted pytest without triggering
  a live held deploy.

  '
acceptance: nice -n 19 taskset -c 20-23 pytest -p no:cacheprovider -o addopts='' --tb=short scripts/coordination/tests/test_deploy_rowflow_lock_claim.py
  scripts/coordination/tests/test_deploy_rowflow_rollback_guard.py scripts/coordination/tests/test_deploy_rowflow_stage_cleanup.py
non_goals:
- Do not execute a live keeper deployment while autonomous loops remain held.
tier: terra
grounded:
  at: '2026-12-07'
  blobs:
    epyc-root:scripts/coordination/rowflow/deploy_rowflow.sh: 9353b53e31299866a55d7931b2affc0864504e6f
    epyc-root:scripts/coordination/tests/test_deploy_rowflow_lock_claim.py: ad8a91f2226675fba05e6b51786939b03ba95285
---
