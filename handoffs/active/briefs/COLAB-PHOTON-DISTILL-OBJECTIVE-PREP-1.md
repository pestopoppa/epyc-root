---
schema: epyc.brief.v1
id: COLAB-PHOTON-DISTILL-OBJECTIVE-PREP-1
box_text_sha: t:4e06346285ae6fcc
author: intake
written: '2026-12-11'
accepted: auto
where:
- epyc-root:handoffs/active/colab-training-program.md
approach: 'Local MI210 C3 cache-rewrite plumbing is already verified; extend the existing off-host packaging with a selectable
  teacher-logit distillation objective to test healing gains without minting a separate GPU training budget.

  '
acceptance: Updated Colab prep script + unit smoke tests pass offline validating logit-distillation loss arm, checkpoint/resume,
  actual-byte accounting, and 20-step ceiling within the existing 1-2 G4-h smoke envelope.
non_goals:
- Do not queue a new paid Colab job, do not lift the Qwen4-27B full-run hold, and do not reimplement empty transformer-fsq
  on Colab.
tier: local
grounded:
  at: '2026-12-11'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: b190040ad4f3ce37cad0e8e778ffb254de34458b
---
