---
schema: epyc.brief.v1
id: INK2-GSQ-BASE-SCREEN
box_text_sha: t:8b4c24567c111cca
author: intake
written: '2026-11-28'
accepted: auto
where:
- epyc-root:research/deep-dives/intake-nov28-gdn-serving/intake-3038.md
- epyc-root:research/deep-dives/intake-nov28-gdn-serving/intake-3046.md
- epyc-root:research/deep-dives/intake-nov28-gdn-serving/intake-3051.md
approach: 'Root 1f30474ac. INK2-MEAS-2, INK2-INKBLOT-ART/PAIR/SLOTS, INK2-MI210-PLACE-1 in model-evaluation-queue.md. Freeze
  the four allocation manifests, model and converter revisions, map tensor bytes and operator paths on CPU and HIP, and specify
  a separately matched Base reference before any weights or compute are booked.

  The existing paired Inkblot attribution requires the same quant on both sides. A GSQ-RCO Base arm answers a different quality/placement
  question. A Base model can contain unsupported IQ1_S/Q2_0 tensors despite its headline type.

  Control against same Base checkpoint, same passes, tokenizer/template, sampling, native runtime, quantization and expert
  placement identified per tensor. Compare candidate allocation at matched bytes using held-out prompts, pre-sampler KLD/same-top
  and independent graded outputs; separate parse failures, caps, timeouts and fallback. Do not replace the matched Base/Inkblot
  pair. Retain raw outputs, draft vs non-draft and host embedding/KV/scratch costs. No source-reported task average counts
  as a local result.

  '
acceptance: INK2-GSQ-BASE-SCREEN.json contains the pinned incumbent, inputs, per-item outcomes, missing cases and disposition
  under the acceptance conditions above.
non_goals: []
tier: local
grounded:
  at: '2026-11-28'
  blobs:
    epyc-root:research/deep-dives/intake-nov28-gdn-serving/intake-3038.md: b1cfc2d12b40d1a51b10b30a29df1e517e38756b
    epyc-root:research/deep-dives/intake-nov28-gdn-serving/intake-3046.md: 8fd1d4c5733c432eff8d952985005d7b44886552
    epyc-root:research/deep-dives/intake-nov28-gdn-serving/intake-3051.md: 38b7202ff7c3aeba1e45e1ff76c0ab76e4784b8a
---
