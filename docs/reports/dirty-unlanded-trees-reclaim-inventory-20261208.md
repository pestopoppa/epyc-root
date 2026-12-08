# Dirty and unlanded trees: reclaim inventory

Snapshot: 2026-12-08T02:24:03.769869+00:00. Zero deletions performed.

Git trees: **10**. Dispositions: ACTIVE_SESSION_HOLD: 4, BROKEN_GIT_HOLD_OWNER_REVIEW: 1, DIRTY_HOLD_OWNER_REVIEW: 1, SAFE_TO_REMOVE_CLEAN_MERGED: 1, UNMERGED_COMMITS_HOLD: 3.

C6: `/mnt/raid0/llm/worktrees/c6-wire-20261109` — **ALREADY_ABSENT**. Autokernel root exists: True.

| Tree | Size GiB | Tracked / untracked | Ahead | Disposition |
|---|---:|---:|---:|---|
| `/mnt/raid0/llm/autokernel/sources/ak-le-3-test-add-kernel-20260812-r1` | 0.00 | 0 / 0 | None | UNMERGED_COMMITS_HOLD |
| `/mnt/raid0/llm/autokernel/vendor/agent-kernel-arena` | 0.29 | 0 / 0 | 0 | SAFE_TO_REMOVE_CLEAN_MERGED |
| `/mnt/raid0/llm/autokernel/worktrees/promote-kernel-rnd-dashboard-20260812` | 0.16 | None / None | None | BROKEN_GIT_HOLD_OWNER_REVIEW |
| `/mnt/raid0/llm/tmp/cs43-1-qwentts/source` | 0.03 | 0 / 0 | None | UNMERGED_COMMITS_HOLD |
| `/mnt/raid0/llm/tmp/kvu11c-hip-build-20261207/source` | 0.04 | 0 / 0 | None | UNMERGED_COMMITS_HOLD |
| `/mnt/raid0/llm/tmp/wt-p3-brief-bkvZWi` | 1.51 | 1 / 0 | 0 | DIRTY_HOLD_OWNER_REVIEW |
| `/mnt/raid0/llm/tmp/wt-s3-w7-dirty-trees` | 1.52 | 0 / 0 | 0 | ACTIVE_SESSION_HOLD |
| `/mnt/raid0/llm/tmp/wt-s3-w7-e1-manifest` | 0.31 | 4 / 0 | 0 | ACTIVE_SESSION_HOLD |
| `/mnt/raid0/llm/tmp/wt-s3-w7-hil-disp` | 1.52 | 0 / 0 | 0 | ACTIVE_SESSION_HOLD |
| `/mnt/raid0/llm/tmp/wt-s3-w7-qwen4-swap` | 1.52 | 0 / 0 | 0 | ACTIVE_SESSION_HOLD |

## Non-Git tmp scratch directories

113 top-level directories; categories use directory mtime and allocated size. Counts can include directories containing nested Git trees.

| Size | Age | Count |
|---|---|---:|
| 1-10GiB | <7d | 5 |
| <1GiB | <7d | 104 |
| <1GiB | >=30d | 1 |
| >=10GiB | <7d | 2 |
| unknown_bounded | <7d | 1 |

## Reclaim guidance

Recheck live activity, locks, Git status and the current remote baseline immediately before any proposed reclaim. Clean/merged is a candidate only, not authorization to remove. Preserve dirty, unmerged, unknown-baseline, broken and active trees for owner review; inspect scratch contents and ownership separately. C6 needs no reclaim while absent.

du -sk -x is allocated bytes, bounded to 5 seconds per path; null indicates timeout/error. Sizes can overlap. Git status counts porcelain paths including individual untracked files; null indicates failure. origin/main is local cached ref; missing ref means unknown, held. Process evidence covers live cwd and common Git locks, plus all wt-s3-* held by instruction; absence is not proof of inactivity. Snapshot is subject to concurrent changes.

The JSON contains full records, top-level entries, scratch paths, and autokernel-prefixed directories.
