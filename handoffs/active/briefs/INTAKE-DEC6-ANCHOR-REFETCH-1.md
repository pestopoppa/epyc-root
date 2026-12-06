---
schema: epyc.brief.v1
id: INTAKE-DEC6-ANCHOR-REFETCH-1
box_text_sha: t:8424e08e6a1bf7b5
author: wrap-up
written: '2026-12-06'
accepted: auto
where:
- epyc-root:scripts/vidya/raw_anchor_store.py::store_raw_bytes
- epyc-root:.claude/skills/research-intake/scripts/validate_intake.py::check_anchors
approach: 'Fetch each distinct effective_url at its pinned revision, compare the bytes with the recorded raw_sha256 and store
  matches under the host root. If bytes changed, re-find the quote and record the new artifact; never hand-write a mark. Then
  run --check-anchors --write-marks on the index.

  '
acceptance: A full --check-anchors run with EPYC_VIDYA_RAW_ANCHOR_ROOT set reports no source_unavailable anchor in intake-3574
  to intake-3627, or each remaining one is listed with the reason its source cannot be retrieved at the recorded revision.
non_goals: []
tier: local
grounded:
  at: '2026-12-06'
  blobs:
    epyc-root:scripts/vidya/raw_anchor_store.py: 8f08aea8651d542eb16475cd9871779940e07ea8
    epyc-root:.claude/skills/research-intake/scripts/validate_intake.py: 7ef4d705692a6968bcc7f281dbfe75d764bb4ce8
---
