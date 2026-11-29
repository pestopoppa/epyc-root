---
schema: epyc.brief.v1
id: C23-QSA-SCORE-REGISTERED-QUAL
box_text_sha: t:57cf99914eb90e16
author: owner
written: '2026-11-29'
accepted: owner
where:
- epyc-root:artifacts/analysis/v11-currentboot-20261128/C22-QSA-SCORE-EPILOGUE-RESULT.md
- epyc-root:docs/reference/kernel-manifests/llama-c23-candidate-base.md
approach: Replay the frozen independent arithmetic and CPU96 proof. Under the ordinary
  keeper CPU fence, compare the registered scorer with the selected stock CPU DSOs
  at actual physical 96 workers. Reconcile exact reduced scores, final scores and
  ordered IDs, prove both native checkpoint widths, and retire all captured descendants.
acceptance: /usr/bin/python3 -I -B /mnt/raid0/llm/tmp/v11-native-matrix-packet-20261128/perf20-screen/qsa-score-serving-integration-20261129-PROPOSED/registered-qualification/job.py
  --verify
non_goals:
- No models, serving timing, GPU, promotion or policy change.
tier: sol
grounded:
  at: '2026-11-29'
  blobs:
    epyc-root:artifacts/analysis/v11-currentboot-20261128/C22-QSA-SCORE-EPILOGUE-RESULT.md: 4f20b645072fcca225b811b1fbf01d2ebcc4adf3
    epyc-root:docs/reference/kernel-manifests/llama-c23-candidate-base.md: 934ae74e786619a12c9b5199185818504492a24d
---
