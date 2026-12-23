---
schema: epyc.brief.v1
id: GOV-MITNC-FIRSTPARTY-RELICENSE-1
box_text_sha: t:5af6d7620fc3bdda
author: intake
written: '2026-12-23'
accepted: owner
where:
- epyc-root:LICENSE
- epyc-root:README.md
- epyc-root:mkdocs.yml
- epyc-orchestrator:pyproject.toml@9e51af06e
- epyc-orchestrator:CONTRIBUTING.md@9e51af06e
- epyc-inference-research:LICENSE@478a77892
- epyc-inference-research:pyproject.toml@478a77892
- epyc-web:LICENSE
- epyc-root:research/deep-dives/intake-20261223-dec23/w0d.md
approach: '1) Copy exact MITNC-1.0 legal clauses from the-shop/mitnc (verified in w0d.md) into the root LICENSE file of each
  owned repository with the operator copyright line and effective migration commit boundary noted in README. 2) Convert legacy
  setuptools license tables in pyproject.toml (line 7 of orchestrator and research repos plus staged m12f copy) to PEP 639
  string expression ''LicenseRef-MITNC-1.0'' paired with license-files=[''LICENSE'', ''THIRD_PARTY_NOTICES.md'']. 3) Rewrite
  CONTRIBUTING.md inbound pull-request grant (lines 57-59), mkdocs.yml site copyright string (line 168), and harness/opencode-plugin/package.json
  (''SEE LICENSE IN LICENSE'' with local LICENSE copy). 4) Build wheels locally and inspect dist-info METADATA for License-Expression,
  then run npx mitnc-audit SARIF and ScanCode to confirm zero permissive MIT misclassification on owned paths while preserving
  upstream MIT on the ggml fork.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_mitnc_metadata_readback.py
new_tests:
- tests/unit/test_mitnc_metadata_readback.py
non_goals:
- Do not relicense upstream fork pestopoppa/llama.cpp (must stay upstream MIT per K1) or alter upstream third-party LICENSE
  files.
tier: luna
grounded:
  at: '2026-12-23'
  blobs:
    epyc-root:LICENSE: e317cf4e47156c0bd57ad3961a29ccc2c7b7ccf6
    epyc-root:README.md: 4e076b17fc1fe509878c415341b3b6ea6ef1d74a
    epyc-root:mkdocs.yml: 048f44a83793b53422a8458e8efa31407e3aef5e
    epyc-orchestrator:pyproject.toml@9e51af06e: 3a56aabba86ce41dce944a1cd8dfb542fbeec877
    epyc-orchestrator:CONTRIBUTING.md@9e51af06e: 32b10df48174a0fd2cc5ac0950ddfa5033c1fa42
    epyc-inference-research:LICENSE@478a77892: e317cf4e47156c0bd57ad3961a29ccc2c7b7ccf6
    epyc-inference-research:pyproject.toml@478a77892: 5b26a20549d897c74484b4d7ae4022c88f5dd7c0
    epyc-web:LICENSE: e317cf4e47156c0bd57ad3961a29ccc2c7b7ccf6
    epyc-root:research/deep-dives/intake-20261223-dec23/w0d.md: 6f6235eb156d464935793f4f101bcbed1b2722d0
---
