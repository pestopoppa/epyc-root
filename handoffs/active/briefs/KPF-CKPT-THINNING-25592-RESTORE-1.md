---
schema: epyc.brief.v1
id: KPF-CKPT-THINNING-25592-RESTORE-1
box_text_sha: t:b0920fd548c6118b
author: intake
written: '2026-12-09'
accepted: auto
where:
- epyc-llama:tools/server/server-context.cpp@fdfabc802
- epyc-root:research/deep-dives/intake-20261209-dec9/w3a-checkpoint-restore-and-mmap.md
approach: 'Close two verified server-context gaps on a separate branch by adding spacing-based old-checkpoint pruning (exempting
  pinned/snapslot anchors) and exact-position hybrid restores while separating Linux page-cache eviction effects from logical
  thinning.

  '
acceptance: Deterministic restore/thinning unit tests pass (identical, extended, edited, pinned, snapslot, and spec-rollback
  cases with 0 logit drift vs fresh prefill) and controlled Linux RSS/refault replay receipt is filed.
non_goals:
- Do not adopt rejected PR 24797 state trimming or touch the frozen v12 binary.
tier: terra
grounded:
  at: '2026-12-09'
  blobs:
    epyc-llama:tools/server/server-context.cpp@fdfabc802: 4d5115d77349cb13aefff3f6d1de44b7e538d386
    epyc-root:research/deep-dives/intake-20261209-dec9/w3a-checkpoint-restore-and-mmap.md: fb0a4e8ff8dad6210426f3f1ebfe5810420a6dd4
---
