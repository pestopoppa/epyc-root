---
schema: epyc.brief.v1
id: SPEECH-MACOS-DESKTOP-AGENT-DRYRUN-1
box_text_sha: t:813c8d0e610a0902
author: intake
written: '2026-12-18'
accepted: owner
where:
- epyc-root:handoffs/active/speech-and-multimodal.md
approach: 'Prepare and execute a dry-run-only paired macOS voice+screen probe wiring Freefall (MIT baseline, SSH local forwards
  to EPYC :8000/v1 and MI210 whisper.cpp on literal loopback :8178) alongside OpenSkydive (Apache 2.0 comparison after extracting
  OpenRouter.swift:164) on a fixed non-sensitive manifest.

  '
acceptance: Dry-run compatibility receipt documenting image, streaming, transcription, cancellation, permissions, and zero
  unintended actions.
new_tests: []
non_goals:
- Do not enable live mutating desktop actions or alter frozen speech-v1 MI210 kernels.
tier: local
grounded:
  at: '2026-12-24'
  blobs:
    epyc-root:handoffs/active/speech-and-multimodal.md: 44ccbd01ea9070011b22e7c209d06067f33549cd
quality_override: intake-stage4-new-box-brief
---
