# 2026-12-04 — Claude session: post-reset audit and ceremony cut

## Problem

The operator asked for an audit of the work done by Antigravity sessions since 2026-12-01, a
staleness check of five open items from the 2026-12-01 efficiency work, and removal of remaining
process friction without adding new ceremony.

## Findings

- The rowflow keeper has granted nothing since 2026-11-29 19:48. All compute since then ran on
  fixed hardware slices, PID-chained runs and a cheap-gates-first ladder
  (`.agents/rules/antigravity-hybrid-fanout.md`). `submit_wait.py` / `judge_row.py` therefore have
  no real row to run against.
- Production is `production-consolidated-v11` (`32a68f07a`) since 2026-12-03;
  `verify_llama_cpp.sh` and `verify_kernel_store.sh` pass.
- One shared-index revert since 2026-12-01: `728a48070` deleted 38 files, restored one minute later
  in `032003ac4`. The stale-index pre-commit guard is installed and did not stop it; cause not
  established.
- `runend.py` no longer exists (open item stale). No ratified instruction file mentions the D9 ack.

## Changes

| Commit | What |
|---|---|
| `014090579` | `agents/coordinator-agent.md`: check `holds.yaml` before relying on the dispatcher |
| `138f41775` | Rule registry: 15 dead hook references removed, 13 rules marked prose, production-kernel guard registered; `--check` passes |
| `ce6db1ab8` | Handoff box diff-gate advisory by default (`HANDOFF_BOX_GATE=default\|enforce` restores blocking); index check 41 problems → 0 after regen |
| `5c923ab2f` | Registry tests keyed to a hook that is still wired |
| `5648e1a06` | RATIFIED `RATIFY-20261204-CEREMONY-CUT` (operator): D9 commit ack becomes a notice (`EPYC_D9_ENFORCE=1` restores it); `CLAUDE.md` keeper bullet replaced by slices, chained runs and the gate ladder |
| `a093fbf76` | `docs/design/HANDOFF-STANDARD.md` brought into the repo from scratch space |
| `c39677a31` | Preserved refused first receipt of `RATIFY-20261204-CHAMPION-TRACKS-REBASE` |

No Claude Code hook was unwired. Scratch-delete, pytest worker cap and live-run interference were
proposed for removal, then read and kept: each protects other sessions' files or running benchmarks.

## Not done

- `scripts/hooks/tests/test_harness_guard_parity.py::test_generator_check_exits_zero` fails before
  and after these changes: `~/.config/opencode/opencode.jsonc` has drifted from the generated
  permissions. The file is outside the allowed write area; needs the operator.
- Why the stale-index guard missed `728a48070`: not investigated (one occurrence in ~640 commits,
  self-repaired). Investigate if it recurs.
