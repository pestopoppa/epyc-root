## Objective
- Document a scoped host prompt-cache budget for the A3B Q8_0 MTP GPU recipe companion.

## Requirements
- Write only `docs/research/qwen3.6-35b-a3b-q8-gpu-mtp-cache-sizing.md`, preserve the pinned recipe, and provide the source rows, entry sizes, sizing, and VRAM budget.
- Keep the recommendation in the 32K/np1 probe geometry and verify incremental KV and recurrent-state memory before raising np.

## Decisions
- Use the 41 evicted entries from `taskflow-stage1-canary-r2-20261120` and the nearest-rank p95 for sizing. Retained entries are unobserved, so the eviction-only sample has unknown bias.
- Recommend 12,288 MiB of host RAM for a controlled ten-worktree check, from ceil(10 × 1189.547) = 11,896 MiB before headroom. The canonical recipe uses np=4 and ctx=16384.

## Work State
### Completed
- Wrote the note and recovered the 41 entries in source order. The range is 147.505–1348.877 MiB and p95 is 1189.547 MiB.
- Replaced the failing awk extractor with Python and removed duplicate events. Corrected the recipe hyperlink to `../../artifacts/serving-recipes/qwen3.6-35b-a3b-q8-gpu-mtp.json` and verified the pinned recipe digest.
### Active
- The document is in the working copy. No commit or deployment was reported.

## Next Move
1. Retain the scoped note as the deliverable. Measure incremental KV and recurrent-state VRAM only if a separate np2 check is undertaken.

## Relevant Files
- `docs/research/qwen3.6-35b-a3b-q8-gpu-mtp-cache-sizing.md` — deliverable.
- `artifacts/serving-recipes/qwen3.6-35b-a3b-q8-gpu-mtp.json` — unchanged canonical recipe.
- `.taskflow-refs/external/pfxc/pfxc-source-excerpts.txt` — pinned source excerpts.

## Important Context
- `ak-pfxc-probe-gpu-20261120-r2` observed zero evictions at 8192 MiB over eight tasks and 37.68/37.67 GiB peak VRAM. The distinct np1 brief baseline is 37.9 GiB. The np2 budget is unvalidated.
