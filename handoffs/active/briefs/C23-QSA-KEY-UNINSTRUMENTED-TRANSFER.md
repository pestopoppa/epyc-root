---
schema: epyc.brief.v1
id: C23-QSA-KEY-UNINSTRUMENTED-TRANSFER
box_text_sha: t:c0136052aaa74d73
author: owner
written: '2026-11-29'
accepted: owner
where:
- epyc-root:artifacts/analysis/v11-currentboot-20261128/cpu96-server-cache-native/README.md
- epyc-root:docs/reference/kernel-manifests/llama-c23-candidate-base.md
approach: Use the exact two fixed deep/shallow384-ID wires and tuned43fc CPU96 recipe
  in each fresh server. Same uninstrumented R2 image OFF/ON, four AA plus six balancedAB
  pairs, source/image/boot and native work parity. Slot idle checks outsidetiming.
  Preservefirstfailure and declaredfutility. No timing inferred from diagnosticR3.
acceptance: /mnt/raid0/llm/tmp/v11-native-matrix-packet-20261128/perf20-screen/qsa-key-served-transfer-20261129-PROPOSED/job.py
  --verify
non_goals:
- No formal keep/headline/matrix promotion, production change, diagnostic throughput
  or scorer fusion.
tier: sol
grounded:
  at: '2026-11-29'
  blobs:
    epyc-root:artifacts/analysis/v11-currentboot-20261128/cpu96-server-cache-native/README.md: 1e0b57bb5c80704caea0c5b2ef0ac5fbf35c3a37
    epyc-root:docs/reference/kernel-manifests/llama-c23-candidate-base.md: 934ae74e786619a12c9b5199185818504492a24d
---
