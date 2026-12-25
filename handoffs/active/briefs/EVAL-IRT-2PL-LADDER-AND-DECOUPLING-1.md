---
schema: epyc.brief.v1
id: EVAL-IRT-2PL-LADDER-AND-DECOUPLING-1
box_text_sha: t:3bfe1ab64abf87b5
author: intake
written: '2026-12-25'
accepted: owner
where:
- epyc-inference-research:scripts/analysis/platonic_recall_screen.py@478a77892
- epyc-inference-research:scripts/analysis/cj_fleet_discrimination_audit.py@478a77892
- epyc-root:handoffs/active/eval-tower-program.md
- epyc-root:research/deep-dives/intake-20261225-dec25/w0t.md
- epyc-root:research/deep-dives/intake-20261225-dec25/w0w.md
approach: '1) Implement a lightweight 2PL IRT marginal maximum-likelihood fitter over binary item-response matrices with automatic
  non-monotone item flagging and leave-one-benchmark sensitivity checks. 2) Add paired fast-vs-slow discordant transition
  accounting (McNemar-style gain/loss splits scored via local deterministic judge) alongside A^2-JEPA''s conditional action
  variance q(v) continuation-bias metric. 3) Add offline CPU representation diagnostic scripts for PRH-JEPA scene-explained
  rho + EmbeddingGemma-2/DINOv2 orthogonal Procrustes alignment and frozen-feature LeT/Looped-ConvNeXt visual prefilter ranking.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_irt_2pl_decoupling_jepa_probes.py
new_tests:
- tests/test_irt_2pl_decoupling_jepa_probes.py
non_goals:
- Do not train a 16-model pretraining ladder (K2), train IDM heads on frozen encoders (K2), or call external ZhipuAI APIs
  (K3).
tier: luna
grounded:
  at: '2026-12-25'
  blobs:
    epyc-inference-research:scripts/analysis/platonic_recall_screen.py@478a77892: deb9634c1b7073e9d2fdbc172f81d3d193cc3e3b
    epyc-inference-research:scripts/analysis/cj_fleet_discrimination_audit.py@478a77892: d7765a108adaab67582b0b220637ea6472436531
    epyc-root:handoffs/active/eval-tower-program.md: ea25f82054c07af24e663cde6746959f059a4003
    epyc-root:research/deep-dives/intake-20261225-dec25/w0t.md: 51436e3dee98aac0065ea44d0457253c10bef6df
    epyc-root:research/deep-dives/intake-20261225-dec25/w0w.md: 1bdd37bb57e3f0bebd0db193a2b9856c97f480b0
---
