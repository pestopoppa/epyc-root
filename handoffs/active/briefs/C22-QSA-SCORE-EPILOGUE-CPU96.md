---
schema: epyc.brief.v1
id: C22-QSA-SCORE-EPILOGUE-CPU96
box_text_sha: t:8460b8c86ac77bc6
author: owner
written: '2026-11-29'
accepted: owner
where:
- epyc-root:artifacts/analysis/v11-currentboot-20261128/C22-QSA-SCORE-EPILOGUE-RESULT.md
approach: 'Run frozen case6 stock and witness once under an exact physical CPU96 keeper grant. Require actual GGML team/tile
  and live singleton Linux affinity, qualified DSO mappings, device fence and byte/ordered-ID parity. Startup case0 has zero
  case6 credit; terminate on the first setup or result failure and retain all retirement evidence.

  '
acceptance: /usr/bin/python3 -I -B /mnt/raid0/llm/tmp/v11-native-matrix-packet-20261128/perf20-screen/qsa-score-epilogue-oracle-cpu96-case6-PROPOSED/job.py
  --verify
non_goals:
- No model, new graph implementation, GPU use, compilation or performance claim.
tier: sol
grounded:
  at: '2026-11-29'
  blobs:
    epyc-root:artifacts/analysis/v11-currentboot-20261128/C22-QSA-SCORE-EPILOGUE-RESULT.md: 4f20b645072fcca225b811b1fbf01d2ebcc4adf3
---
