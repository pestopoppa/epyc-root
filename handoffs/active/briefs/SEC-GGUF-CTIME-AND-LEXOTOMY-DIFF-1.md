---
schema: epyc.brief.v1
id: SEC-GGUF-CTIME-AND-LEXOTOMY-DIFF-1
box_text_sha: t:56b3e4915a53c8ce
author: intake
written: '2026-12-11'
accepted: auto
where:
- epyc-orchestrator:src/registry/artifact_integrity.py
- epyc-root:scripts/utils/gguf_security_gate.py
approach: 'Include inode metadata-change timestamps in launch-time hash caching so restored modification times cannot mask
  silent binary edits. Extend Rule 7 baseline comparison with clean stdlib+numpy diffs over special control/role token weight
  rows.

  '
acceptance: Targeted pytest on test_artifact_integrity.py (incl. same-size restored-mtime tamper test) and gguf_security_gate.py
  synthetic 2-byte control-row diff fixture passes with ruff clean.
non_goals:
- Do not bake weight edits into production GGUFs, do not adopt OBLITERATUS base-free heuristic auditor as a gate, and do not
  copy AGPL code.
tier: local
grounded:
  at: '2026-12-11'
  blobs:
    epyc-orchestrator:src/registry/artifact_integrity.py: d3d2e9d11959a1456f6f8a05f6a6e47041997a48
    epyc-root:scripts/utils/gguf_security_gate.py: 80b6e060a38fcf96847168fe4758adccd0a34174
---
