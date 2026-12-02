---
schema: epyc.brief.v1
id: GPU-BW-ROCM-CLOCKS-RECEIPT-1
box_text_sha: t:56ab4db2157547ca
author: intake
written: '2026-12-02'
accepted: auto
where:
- epyc-inference-research:scripts/preflight_canonical.py
- epyc-inference-research:scripts/utils/
approach: 'Capture read-only rocm-smi clock/power/thermal snapshots bracketing every MI210 bandwidth/champion benchmark receipt
  and flag any mclk/power-cap drop below MI210 spec (zero overclocking or driver patching; strictly measurement hygiene inspired
  by nvdriver''s +26.8% clock-driven BW finding).

  '
acceptance: Unit tests in epyc-inference-research validate rocm-smi JSON parsing, missing-field fail-closed handling, and
  throttling-flag emission, and a dry-run receipt check passes on the MI210 host in <5 s with zero GPU inference load.
non_goals: []
tier: local
grounded:
  at: '2026-12-02'
  blobs:
    epyc-inference-research:scripts/preflight_canonical.py: 11391cadfe194534868e9fcc02850717130ecb39
    epyc-inference-research:scripts/utils/: tree:b2c13ab2b81142ec41eac7115f4ba2cd9342354e
---
