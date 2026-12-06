# 2026-12-06 — Claude (intake Dec 5 + Dec 6): Stage 4 filing of the combined research-intake plan

## Problem

Two morning-brief intakes overlapped: Dec 5 (intake-3513..3573) stopped at Stage 3 and was handed to the newer
Dec 6 cloud session, which audited it and folded it into one combined Stage-3 plan
(`research/deep-dives/intake-20261206-dec6/stage3-plan.md`, sha256 `b118c12d…d8dc`). The operator approved that plan
and asked for Stage 4 to run on the host from the Dec 5 session.

## Changes

| Area | What |
|---|---|
| Mark writer (P17) | `write_anchor_marks` now deletes a block-style `anchor_mark`'s child lines (the orphan defect that corrupted 733 marks on 2026-12-05); the quote-sha back-fill and the mark-line lookup are indexed once instead of scanned per finding; `machine_anchor._extract_text_cached` memoises extraction without changing the hashed extractor source. Regression tests added. |
| Boxes | 36 boxes filed with `handoff_box.py add --brief --brief-author intake` across 11 handoffs (19 Dec 6, 17 Dec 5); all 36 briefs compile. |
| Brief corrections at compile | 4 `--where` paths resolved against the host checkouts (`scripts/autokernel/` → `scripts/kernel_rnd/autokernel` ×2; a nonexistent `p5_qwen4_dflash2_specfit_audit.py` → `bench_sweep_spec_params.sh`; `data/` → `data/c26-campaign-20261130`, since `data/` holds a root-owned file the brief hasher cannot read); 2 acceptances rephrased to drop a possessive apostrophe that the acceptance shell-parser rejects (box done-when text unchanged). |
| D3 note | Operator re-confirmed D3 (2026-12-06) knowing its effective bar is about +13 pp at 150 tasks; a `· rule:` line on HARNESS-ADAPTER-LOCAL-PILOT-1 records that. |
| D4 box | NEEDS-OWNER written as the plan's continuation line (the first line matches the approved `proposed_tasks` text). |
| Monitors | One dated "Dormant Monitors & Knowledge-Only Closures" section per owner: M1–M19 and K7–K9 across 14 handoffs. |
| Index | 115 entry updates (disposition, evidence, owners) as targeted text edits; D1 recorded as a `narrowed` claim_corrections row on intake-3573 claim 2. |
| Session | Steering ledger reconciled to the plan's 46 rows (Dec 5 rows 26–46 verbatim); actionable ledger = the 187 approved rows; `stage3_filing` persisted with the plan sha256; the Dec 5 session kept under `open_prior_sessions`. |

## Results

- Anchor tests 18/18. Full `--check-anchors --write-marks` on the index (result kept aside, index restored): 38 s,
  5,212 marks verified and written, 728 block-style marks rewritten, no other line changed, `validate_intake.sh` exit 0.
  The run itself exits 1 on 602 Dec 6 anchors (intake-3574..3627) whose sources are not on this host.
- `validate_intake.sh` exit 0; `index_state.py --check` 0 problems; no publish-lint refusals on the inference boxes.
- Plan + session validation: exit 0 with the box lint's repo root pointed at the lane worktree. Unmodified, it reported
  20 missing `inputs` paths, because `scripts/handoffs/task_lint_core.py:17-19` hard-codes `/workspace`, where the Dec 6
  dives were not yet checked out.

## Deferred

- Dec 6 anchor marks: their raw sources were stored only in the cloud container, so on the host they read as
  source-unavailable until re-fetched; the fixed mark writer leaves them untouched.

## Wrap-up: after the filing

- **GPU traces secured (partial work on AMD-AI-LAB-TRACE-RECEIPTS-1).** 107 kernel traces plus 8,812 small context files
  copied out of `/mnt/raid0/llm/tmp/{s1-q4-fuse,c26-campaign-20261130}` to
  `/mnt/raid0/llm/state/retained-traces/amd-ai-lab-20261206/`, each decompressed and compared with its original. The copy
  is on the same disk. Commit and lever mapping and the committed receipt remain open.
- **Backlog briefs for S1, S2 and S3** drafted from the 35 open boxes (16 / 8 / 11, split by hardware); the operator
  confirmed them handled.
- **Follow-ups filed:** TASK-LINT-LANE-ROOT-1 (box lint hard-codes `/workspace`) and INTAKE-DEC6-ANCHOR-REFETCH-1
  (602 Dec 6 anchors need their sources on the host).
- **Not filed:** rewriting the 728 block-style anchor marks to the flow form. They are valid YAML, and the next
  write-marks run converts them.
