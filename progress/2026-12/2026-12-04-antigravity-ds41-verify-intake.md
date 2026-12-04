# Progress Log — DS41-VERIFY `research-intake` (Stages 1–4 Complete)

**Session:** `ds41-verify-20261204` (Waves 1–3, natural termination at Wave 3, Wave Cap 4)  
**Fan-Out:** `3` Claude `opus` (med) + `7` Claude `sonnet` (low/med) + `1` Codex `gpt-6.1-sol` (med) + `4` Codex `gpt-6.1-terra` (low/med) + `3` Claude `haiku` (low, per-claim second-reader) + Main Thread (`Neon XHigh`, Stage-1 discovery/dedup, anchor stamping, Stage-3 plan drafting & Stage-4 filing).

## Summary of Landed Artifacts
- **`research/intake_index.yaml`:** `41` new sequential entries (`intake-3390` quarantined inline operator draft + `intake-3391`..`intake-3430` `40` `dive-verified` full-HTML arXiv papers; `11` already-indexed papers deduplicated cleanly); `41/41` `integration_disposition` records spliced; **`222/222`** raw anchors script-stamped (`errs=[]`).
- **Second-Reader Entailment Audit (`haiku` × 3):** `85 yes`, `82 partial`, `55 no` (48/55 `claim_index: 0` multi-anchor mis-indexing; 1 numeric discrepancy on `intake-3400` `PagedMoE` §8.4.3 surfaced transparently in Stage-3 plan).
- **Key Live Grounding Findings (`epyc-llama@32a68f07a`):** Confirmed P0 SpecFit 4-cost/`n_max=4` depth-4 unreachability bug (`src/llama-sync-plan.h:L63-97`, `common/speculative.cpp:L1602-1622,L2513-2541`, `scripts/emergency_serve.py:L171-179` at `-ncmoe 37 -t 16`) + `d=0` sunk draft cost (`L2327`); overturned DS4.1 hash-routed early-layer premise (`src/models/deepseek41.cpp:L109-111` + `intake-3421`: V4 only, 0 hash layers in V4.1).
- **Handoffs Updated (4 active handoffs):**
  - **6 new `[ ]` boxes (`P1`–`P6`) + 6 fresh compiled briefs** (`5` `[non-inference]`, `1` `[inference]`): `DS41-VERIFY-0-SPECFIT-AUDIT-1`, `DS41-VERIFY-1-CENSUS-ORACLE-1`, `DS41-VERIFY-2-CPU-MXFP4-NUMA-1`, `DS41-VERIFY-3-HYBRID-STATIC-PARITY-1`, `DS41-VERIFY-4-COST-CONTROLLER-SPEC-1`, `DS41-VERIFY-0-LIVE-COST-CALIB-1`.
  - **3 dormant monitors (`M1`–`M3`) + 3 explicit knowledge-only/decline closures (`K1`–`K3`)** appended as durable prose (zero checkboxes).
- **Deep-Dive Reports & Wiki Digest:** `15` Markdown files under `research/deep-dives/ds41-verify-20261204/` (`README.md`, `stage3-plan.md`, `13` wave reports) + wiki-visible digest under `research/deep-dives/intake-digests/`.
