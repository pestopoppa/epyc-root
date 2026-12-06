---
schema: epyc.brief.v1
id: AMD-AI-LAB-TRACE-RECEIPTS-1
box_text_sha: t:a2d87671fd8107ca
author: intake
written: '2026-12-06'
accepted: auto
where:
- epyc-inference-research:data/c26-campaign-20261130
approach: 'Copy, compress and hash the scratch traces keyed by commit SHA (not wave label); write one receipt JSON; no new
  profiling runs in this box.

  '
acceptance: A committed receipt in epyc-inference-research lists every preserved trace with commit SHA, sha256 and lever row,
  and names the lever rows that have a complete before/after pair.
non_goals: []
tier: local
grounded:
  at: '2026-12-06'
  blobs:
    epyc-inference-research:data/c26-campaign-20261130: tree:96ad635a900c826aea4623a97597f007702acec2
---
