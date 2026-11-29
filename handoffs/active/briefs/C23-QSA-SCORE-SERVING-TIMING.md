---
schema: epyc.brief.v1
id: C23-QSA-SCORE-SERVING-TIMING
box_text_sha: t:78436e273c836fa2
author: owner
written: '2026-11-29'
accepted: owner
where:
- epyc-root:artifacts/analysis/v11-currentboot-20261128/C22-QSA-SCORE-EPILOGUE-RESULT.md
- epyc-root:docs/reference/kernel-manifests/llama-c23-candidate-base.md
approach: Run the fixed build, A/A and A/B whole-process pairs under quiet CPU96 admission.
  Keep exact per-process input, cache, native view and identity checks. Reuse the
  existing A/A and paired interval rules after the full fixed schedule.
acceptance: /usr/bin/python3 -I -B /mnt/raid0/llm/tmp/v11-native-matrix-packet-20261128/perf20-screen/qsa-score-serving-integration-20261129-PROPOSED/accept_served.py
  timing
non_goals:
- No total cold prefill, decode, promotion or adjustment after interim data.
tier: sol
grounded:
  at: '2026-11-29'
  blobs:
    epyc-root:artifacts/analysis/v11-currentboot-20261128/C22-QSA-SCORE-EPILOGUE-RESULT.md: 4f20b645072fcca225b811b1fbf01d2ebcc4adf3
    epyc-root:docs/reference/kernel-manifests/llama-c23-candidate-base.md: 934ae74e786619a12c9b5199185818504492a24d
---
