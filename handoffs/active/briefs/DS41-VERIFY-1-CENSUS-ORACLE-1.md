---
schema: epyc.brief.v1
id: DS41-VERIFY-1-CENSUS-ORACLE-1
box_text_sha: t:f0f5e93beffa12f7
author: intake
written: '2026-12-04'
accepted: owner
where:
- epyc-inference-research:data/c26-campaign-20261130/
approach: 'Consume retained RT-10/RT-6/RT-7 traces across all 40 learned DS41F MoE trunk layers (dropping overturned V4 hash-layer
  assumption), restate residency as byte-weighted hits, fit global/context/oracle cost models with concurrent DDR5 contention,
  and compute retrospective optimal-depth renewal-rate headroom against the >5% predictor gate.

  '
acceptance: Offline script produces `DS41-VERIFY-CENSUS-bytes-ledger.json` and `DS41-VERIFY-ORACLE.json` on prompt/domain
  holdout splits with <5% cost residual (or explicit residual accounting) and a clear GO/NO-GO verdict on the >5% held-out
  uplift gate for learned routing predictors.
non_goals: []
tier: local
grounded:
  at: '2026-12-04'
  blobs:
    epyc-inference-research:data/c26-campaign-20261130/: tree:525a9ec2215583c0de0d6a5f11c25640725314a2
---
