# 2026-12-05 — claude-kernel-page: champion-branch rule ratified

**Task.** Land the operator ratification of the champion-branch rule drafted on 2026-12-04.

- `/workspace` could not be fast-forwarded (other sessions' uncommitted and untracked files), so the
  ratifier gained `RATIFY_ROOT` and ran from the clean worktree
  `/mnt/raid0/llm/worktrees-cow/worktrees/root-kernel-candidate-page-20261204`.
- Operator applied `RATIFY-20261204-CHAMPION-BRANCH-RULE` (receipt RATIFIED, 2026-12-05T02:19:41Z,
  validation `champion.py status` exit 0; `agents/shared/OPERATING_CONSTRAINTS.md` +11/-0).
- Committed `da1a1dec4` (constraint text + two receipts) and pushed via `serialized_push.py`
  (PUSH VERIFIED). The script's printed commit command named its own already-committed file, which
  `commit_paths.py` refuses; committed the three changed files instead. Filed CH-RATIFY-COMMIT-HINT.
- MI210 `ok_lines 0` flag closed: parser bug, 100/100 op tests passed (S1).

| Repo | Commit | What |
|---|---|---|
| epyc-root | `da1a1dec4` | RATIFIED: champion is one named branch; gates are commit-bound receipts |

Filed in `handoffs/active/kernel-champion-and-promotion.md` (track autokernel-champion-aggregate):
CH-CPU-GATE-TIP (S2), CH-NOREG-GATE-TIP (S1), CH-RATIFY-COMMIT-HINT.

Next: S2 — CH-CPU-GATE-TIP on `champion/llama-cpp` @ `9811e364a`.
