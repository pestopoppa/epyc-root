---
schema: epyc.brief.v1
id: COLAB-OPENFRONTIER-GEMINI-REPILOT-AND-SYMPY-1
box_text_sha: t:e77b36c95cb54bd8
author: intake
written: '2026-12-27'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:research/deep-dives/intake-20261227-dec27/k0_openfrontier.md
approach: '1) Write a deterministic symbolic math normalizer (stripping LaTeX wrappers, standardizing fraction macros, removing
  assignment prefixes, checking relative numeric tolerance via SymPy) and test it against the known false-negative mismatch
  cases before touching any training data.

  2) Filter the dataset strictly to native unsummarized teacher derivations, seal a disjoint 500-row validation split, and
  execute a bounded <=4 G4-h LoRA fine-tune on Colab with checkpointing to Drive and immediate runtime teardown.

  3) Convert the reference 4B checkpoint to Q8_0 GGUF on host CPU and score both base, reference, and new adapter across three
  thinking-token caps for EOS completion rate, holdout perplexity, and KL divergence.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_openfrontier_sympy_and_repilot.py
new_tests:
- tests/test_openfrontier_sympy_and_repilot.py
non_goals:
- Do not include the 72.1% API thinking-summary rows in SFT, exceed the 4 G4-h / 60 CU cap, or spend CU on GMN/libdense.
tier: sol
grounded:
  at: '2026-12-27'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: 793d06b53911efdbe88bbb78f8706ff62310ca92
    epyc-root:research/deep-dives/intake-20261227-dec27/k0_openfrontier.md: fc6ece46f0348ea693334ead908b6a7018b588e6
---
