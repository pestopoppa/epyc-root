# Hand-back to the Dec 5 intake session: combined Stage-3 plan, Stage 4 runs on the host

The operator will approve Stage 4 from the Dec 5 session (the host). This note says what to fetch and what Stage 4 has to do. Nothing has been filed: no handoff, index row or progress file was written by the Dec 6 session.

## What to fetch

Branch `intake/20261206-dec6-brief` on origin. It is cut from `5d731fe8` (current origin/main) and adds the Dec 6 Stages 1 and 2 and the combined plan.

```bash
git fetch origin intake/20261206-dec6-brief
```

```bash
git show origin/intake/20261206-dec6-brief:research/deep-dives/intake-20261206-dec6/stage3-plan.md | sha256sum
```

- **The plan:** `research/deep-dives/intake-20261206-dec6/stage3-plan.md`, 6727 lines, sha256 `b118c12debde02ffd8984b6cea37eafac2d5f169f104ca67592ff2c6daacd8dc`. It is the whole plan: operator review, audit of the Dec 5 plan, cross-reference, every box with its brief, the full recommendation mapping (187 rows) and the format_version 2 filing payload.
- **Dec 6 entries:** intake-3574 to 3627 in `research/intake_index.yaml` on that branch, with 24 dive write-ups in the same directory as the plan.
- **Session file:** `.research-session.json` on that branch is the Dec 6 session at stage 3. The Dec 5 session is inside it, unchanged, under `open_prior_sessions`.

Run Stage 4 on that branch (or a branch cut from it), not on main: the Dec 6 entries exist only there.

## What the plan contains

- 36 boxes: 19 from Dec 6 and 17 from Dec 5 (the 16 of the Dec 5 plan plus the D4 box).
- 18 immediate packets, 19 monitors, 9 knowledge closures.
- Dec 5 packets are renumbered: P1 to P5 are P15 to P19, M1 to M8 are M11 to M18, K1 to K3 are K7 to K9. Dec 6 uses P1 to P13, M1 to M10, M19 and K1 to K6.
- Dec 5 ledger IDs (`D5-...`) are unchanged; `D5-OP-D4` is new. Dec 6 ledger IDs are `D6-<entry>-<nn>`.

## What changed in the Dec 5 boxes

Each changed box carries a "Changed from the Dec 5 text" line in the plan. In short:

- **D3:** the go rule is in the done-when of `HARNESS-ADAPTER-LOCAL-PILOT-1`.
- **D4:** `HARNESS-ADAPTER-QWEN4-OWN-RL-EXPLORE-1` added, to be filed with `--needs-owner`.
- **Correction 1:** lane-branch wording on `QWEN4-MTP-EHPROJ-PR33702-PORT-1` and `CPU-FA-SPLITKV-NTH-INVARIANT-1`.
- **Stop rules:** added to the done-when of the inference boxes that the row-publish lint (`task_lint.publish_findings`) refused. All 36 boxes now pass it.
- **Class tags:** `CPU-FA-SPLITKV-NTH-INVARIANT-1`, `QWEN4-HC-CHAIN-FUSION-SIZING-1` and `QWEN4-MTP-EHPROJ-PR33702-PORT-1` are now `[inference]` (operator decision, 2026-12-06).
- **Brief paths:** parenthetical suffixes removed from eleven `--where` entries.
- **One input added** to `FA-VERIFY-P-TAIL-FTZ-PROBE-1` (a Dec 6 dive).

## Operator decisions on the combined plan (2026-12-06)

1. P1 and P2 are owned by `kernel-champion-and-promotion.md`.
2. AutoKernel may be retired further or rescoped. Only two Dec 6 AutoKernel boxes are filed (`AKX-MUTATION-KILL-TABLE-1`, `AKX-FTZ-DENORMAL-RULE-1`); six others are monitor M19. The two Dec 5 boxes in that track stay.
3. The n-gram table overlay probe (the former P14) is declined.
4. Class tags fixed as above.
5. Stage 4 runs on the host from the Dec 5 session.

D1 to D4 from the Dec 5 review remain binding and are applied.

## Stage 4 steps

The plan's section "Stage 4 on approval (one filing)" is the authority. In order:

1. Fix `write_anchor_marks`, add the regression test, memoise the extractor; run the test and a full write-marks run on a copy of the index. Add and tick `INTAKE-ANCHOR-MARK-ORPHAN-FIX-1`.
2. Write the 36 boxes with `handoff_box.py add --brief --brief-author intake`. The stop rule is part of each done-when; `add` has no separate stop-rule argument. Compile every brief.
3. Entry updates on 115 entries (intake-3513 to 3627) as targeted text edits, plus the D1 `claim_corrections` row on intake-3573 claim 2.
4. Session file: the plan's `steering_reconciliation` has 46 rows. Seq 1 to 25 are the Dec 6 rows. Seq 26 to 46 are the 21 Dec 5 rows, verbatim text and timestamps unchanged, with the original seq in the reason. Persist `stage3_filing` with the plan's sha256. Keep `open_prior_sessions` until the filing validates.
5. Monitor prose lines, digests for intake-3513 to 3627, re-encounter notes.
6. Validate, commit named paths, push. Leave `handoff/dec5-stage3-plan` unmerged.

## Things only the host can check

- **Briefs into the fork repos.** The Dec 6 session had only `epyc-root`. Every `--where` that points into `epyc-llama`, `epyc-inference-research` or `epyc-orchestrator` was written from handoffs and dive notes and has not been resolved against a checkout. Expect some to need a path correction at `brief.py compile`.
- **Dec 6 anchor marks.** The raw sources behind the Dec 6 marks were stored only in the cloud container. On the host a `--check-anchors` run will report them as source-unavailable until the sources are fetched again. Do not let a write-marks run strip them before the fix in step 1.
- **Validator baseline.** In the cloud container `validate_intake.sh` reported 898 baseline errors, all cross-references to chapter files in a sibling repository. The plan was validated as "no new errors against that baseline". On the host, where the Dec 5 session saw exit 0, it should pass outright; re-run it there before filing.
- **Champion-branch rule.** It is not in the `5d731fe8` checkout. The Dec 6 conditions were worded to it on the Dec 5 session's word.
- **Four Dec 6 dives had no adversarial search** (intake-3574, 3592, 3593, 3611), and the PR text of three llama.cpp PRs and vLLM PR 59774 was not readable; only commits and files were read.

## If the plan has to be edited before approval

Edit `stage3-plan.md` directly and keep three things in step: the box text in the detail section, the same first line in `proposed_tasks` and in every `task_refs` entry of the payload, and the row in the mapping table. Then re-run:

```bash
bash scripts/validate/validate_intake.sh --plan-file research/deep-dives/intake-20261206-dec6/stage3-plan.md --session-file .research-session.json
```
