---
schema: epyc.brief.v1
id: HARNESS-FLASHCUA-RIL-AND-XVFB-1
box_text_sha: t:02b211a8a332c5fb
author: intake
written: '2026-12-25'
accepted: owner
where:
- epyc-orchestrator:src/tools/base.py@64cabac49
- epyc-root:handoffs/active/speech-and-multimodal.md
- epyc-root:research/deep-dives/intake-20261225-dec25/w0l.md
- epyc-root:research/deep-dives/intake-20261225-dec25/w1i.md
approach: '1) Implement the compact Apache-2.0 RIL action grammar encoder and incremental streaming parser handling click,
  move, type, key, and wait actions in under 10 tokens with strict bounds checking. 2) Add elapsed-time-since-last-action
  wall-clock metadata formatting and idle-frame delta gating to the desktop-loop state wrapper. 3) Build a headless Linux
  Xvfb (or virtual framebuffer mock fallback) scripted-reply dry-run test verifying action dispatch determinism and exact
  token-count reduction vs JSON schemas.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_flashcua_ril_xvfb.py
new_tests:
- tests/unit/test_flashcua_ril_xvfb.py
non_goals:
- Do not vendor AGPL-3.0 cua-perception OmniParser (K3) or write persistent megakernel HIP decode kernels here (M1).
tier: luna
grounded:
  at: '2026-12-25'
  blobs:
    epyc-orchestrator:src/tools/base.py@64cabac49: 89ba0764d8644b032257c18c1b06b3f95d49e479
    epyc-root:handoffs/active/speech-and-multimodal.md: 4d4f2a46e9c6a5dfa76a09ebef269f6c7fbbeb7d
    epyc-root:research/deep-dives/intake-20261225-dec25/w0l.md: 78ce414e0e108492a7571851fd49288c5b514aca
    epyc-root:research/deep-dives/intake-20261225-dec25/w1i.md: 4fca546522468e7a8f1b9f025b64a16574345513
---
