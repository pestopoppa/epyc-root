---
schema: epyc.brief.v1
id: C23-QSA-SCORE-SERVING-READINESS
box_text_sha: t:d923fbe546484085
author: owner
written: '2026-11-29'
accepted: owner
where:
- epyc-root:artifacts/analysis/v11-currentboot-20261128/C22-QSA-SCORE-EPILOGUE-RESULT.md
- epyc-root:docs/reference/kernel-manifests/llama-c23-candidate-base.md
approach: Run fresh stock, same-image OFF and same-image ON on the frozen CPU96 role.
  Verify the exact cache, physical graph widths, ordered IDs, selected MTP work and
  positive ON route. Capture retirement before opening timing.
acceptance: /usr/bin/python3 -I -B /mnt/raid0/llm/tmp/v11-native-matrix-packet-20261128/perf20-screen/qsa-score-serving-integration-20261129-PROPOSED/accept_served-r2.py
  readiness
non_goals:
- No scored timing, production or committed-key interaction.
tier: sol
grounded:
  at: '2026-11-29'
  blobs:
    epyc-root:artifacts/analysis/v11-currentboot-20261128/C22-QSA-SCORE-EPILOGUE-RESULT.md: 4f20b645072fcca225b811b1fbf01d2ebcc4adf3
    epyc-root:docs/reference/kernel-manifests/llama-c23-candidate-base.md: 934ae74e786619a12c9b5199185818504492a24d
---
