# Disk Space Triage & Cleanup — 2026-12-07

## Summary
- **Volume (`/dev/md127`, 3.7 TB):** `32 GB free (100% used)` → **`645 GB free (82% used)`** (**~613 GB reclaimed**).
- No active/recent (`<3d`) runs or tracked repo changes were disturbed.

## Actions & Reclaimed Space

| Target | Before | After | Reclaimed | Method |
|---|---:|---:|---:|---|
| `/mnt/raid0/llm/tmp` (stale `>3d`) | 603 GB | 50 GB | ~553 GB | `find -mindepth 1 -maxdepth 1 -mtime +3 -exec rm -rf` |
| `/workspace` | 53 GB | 5.8 GB | ~47 GB | `pii_staged_capture.py prune` + `pii-gates` (`>5m`), removed 2 stale `.worktrees`, cleaned `/workspace/tmp` (`>5m`), `git gc` |
| `/mnt/raid0/llm/.trash` | 25 GB | 608 KB | ~25 GB | Emptied (608 KB root-owned `__pycache__` remains) |
| `/mnt/raid0/llm/epyc-inference-research/.git/epyc-private/pii-gates` | 4.4 GB | 1.5 MB | ~4.4 GB | Removed capsules `>5m` |

## Remaining Large Consumers on `/mnt/raid0/llm` (for future reference)
- `models/` (1.5 TB), `kernels/` (184 GB), `archive/` (116 GB), `llama-worktrees/` (103 GB), `autokernel/` (91 GB), `worktrees/` (60 GB), `cache/` (57 GB), `tmp/` (50 GB recent `<3d`).
