# Fresh private-local cases

Both cases fix defects reproduced on the pinned repository tips. The worker receives only the listed source slice, the task packet and its offline smoke check. The exact candidate is applied to a fresh copy of that same baseline for independent checks and source review. These pilot packets do not claim a live backlog box or apply an accepted candidate.

| Case | Pinned upstream | Editable source | Worker source bytes | Smoke bytes | Task JSON bytes |
| --- | --- | --- | ---: | ---: | ---: |
| AP-FRESH-VISION-DIMENSIONS | epyc-orchestrator `fdc58a45da6ca60b71e0dff2df9fbfb6c41c8836` | `src/vision/pipeline.py` | 17,169 | 2,454 | 2,235 |
| AP-FRESH-BATCH-MARKDOWN-CELLS | epyc-root `0bf379d9a0e81a7846e83556ba258587a3b56522` | `scripts/coordination/batch_status_report.py` | 101,097 | 3,848 | 2,335 |

The vision baseline produces a zero minor dimension and raises in Pillow when resizing a valid one-pixel-wide image. It formats a separate warning from the resized image. Independent acceptance covers both orientations, non-RGB conversion, exact size limit, normal proportional resizing, unchanged in-limit RGB identity, a different configured limit, byte-identical Lanczos output and the normal analyzer entry point. The stock checker uses actual Pillow and the pinned pipeline class. It skips module imports for configuration, analyzer and database services and passes a recorder analyzer to the entry point.

The report baseline splits a multiline load diagnostic across Markdown rows and treats a diagnostic pipe as a column delimiter. Independent acceptance exercises the regular CLI for loaded and unloaded output, ordinary rows, literal pipes after a backslash, CRLF/LF/CR normalization, load and operator-gate messages, the status counts table, unchanged JSON diagnostics and eligibility. The in-tree report suite runs alongside those cases.

Both graders passed an independent positive patch. The vision checker rejected a correct dimension clamp with the original bad warning. The broader independent check also rejected a nearest-neighbor substitution that passed the size tests. The report checker rejected a pipe-only fix and a fix that mishandles a literal backslash before a pipe. The proof records contain the test and candidate digests. [Control results](qualification.json)

## Reproduction

Run from the pilot root worktree. Use a new owner-only directory under the private scratch lease. The normal adapter can take each packet's `task.json` and `baseline/`. For ordinary dispatcher replay, map the packet's repository to its private baseline in the dispatcher process, use the normal local family with `apply=False`, and use independent baseline rejection in place of lookup of a named live task row. The packets specify Q38FN OFF, slot 0 and a 3,600-second wall budget. The serving identity and run authorization belong to the controller.

```bash
python3 -B artifacts/analysis/ap-local-driving-pilot/cases/prepare.py "$private_cases" --case vision
python3 -B artifacts/analysis/ap-local-driving-pilot/cases/prepare.py "$private_cases" --case report
PYTHONPATH=scripts/coordination taskset -c 0-71 python3 -B \
  artifacts/analysis/ap-local-driving-pilot/cases/review.py "$case" "$candidate_patch" "$private_grade"
```

The baseline commit, task digest, scoped source filenames, bytes and source hashes are in each private `manifest.json`. The graders execute candidate code only in the stock networkless check container. Positive and mutation patches, complete task packets, native patches and raw evaluation logs stay in the private scratch lease. Test exit codes and completion markers support independent source acceptance of the exact patch.

## Accepted-artifact preservation

The control replays the frozen, owner-accepted Q38FN OFF MM-5 patch through the current normal dispatcher, with the worker replaced by an offline application of the historical exact patch. Its pinned historical Python dependencies and offline app configuration are mounted for grading. The 15 focused unit tests and current independent MM-5 checker pass. The dispatcher makes one replay call and no correction or paid request. The historical patch, captured worker patch and terminal candidate are byte-identical. This exercises accepted-artifact preservation at the dispatcher boundary. It provides no measurement of live continuation quality under a changed model prompt or cache setting. [Control results](qualification.json)

```bash
PYTHONPATH=scripts/coordination taskset -c 0-71 python3 -B \
  artifacts/analysis/ap-local-driving-pilot/cases/preservation.py \
  "$historical_mm5_case" "$historical_mm5_attempt" "$private_control"
```

## Native source review receipts

The receipts record whether Codex inspected the exact candidate and how many patch bytes the reviewer saw. They carry the independent grade digest and the source invariant decisions. The reviewer did not read raw worker prompts or sessions. Provider context transmission, cache behavior, token usage and billing for Codex oversight were unavailable. [Receipt directory](source-reviews/)

## Dispatcher owner-check replay

The replay substitutes exact sealed patch application for model calls and uses the normal dispatcher, stock check sandbox and controller-owned acceptance path. It checks that the report draft passes its ordinary check and fails the pinned counts-table check. It then checks the recorded correction against the same validators and compares every check outcome with the independent grade. Both patches are compared byte for byte. The replay records model and paid-diagnostic call counts, private owner receipt hashes and absence of raw validator diagnostics from the ledger.

```bash
PYTHONPATH=scripts/coordination taskset -c 0-71 python3 -B \
  artifacts/analysis/ap-local-driving-pilot/cases/owner_check_replay.py \
  "$report_case" "$native_draft_patch" "$native_recovered_patch" \
  "$recovered_independent_grade" "$private_replay" --correction-origin trace-derived
```

The native report recovery reached its request cap and the adapter published no patch. Three completed exact edits from the sealed correction session reproduce the starting tree, every observed snapshot boundary and the terminal tree. The resulting source passes the original suite and fails the two stronger validators because backslash parity regressed. The trace-derived artifact retains that analysis outcome. [Reconstruction evidence](trace-derived-correction.json)

The normal dispatcher replay rejects the exact initial report draft and the trace-derived correction despite both passing the ordinary smoke check. A separate replay using the frozen owner reference as the correction verifies. Both match the independent grades and make zero model and paid-diagnostic calls. [Owner-check replay results](owner-check-replay-results.json)
