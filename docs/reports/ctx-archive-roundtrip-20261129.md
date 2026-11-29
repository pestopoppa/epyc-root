# Offline archive range round-trip

Tagged archive lookup and the incumbent’s targeted registered-file read each recovered all 16 fixed evidence probes byte for byte across three frozen tool-use histories and two context budgets. This included four probes for observed failed tool events. The no-collapse and whole-file read controls recovered all eight probes at the 80% boundary and were censored on all eight under the harder cap. Both historical accepted patches and the rejected report patch retained their sealed bytes and original dispositions. [Replay receipt](../../artifacts/analysis/ctx-archive-roundtrip-20261129/CTX-ARCHIVE-ROUNDTRIP.json)

| Frozen input | Split | Events | Probes per budget | Estimated prompt tokens, tagged | Estimated prompt tokens, targeted |
| --- | --- | ---: | ---: | ---: | ---: |
| MM-5 | Calibration | 24 | 3 | 22,179 | 35,574 |
| W66 | Held out | 91 | 3 | 44,299 | 90,952 |
| Batch Markdown | Held out | 12 | 2 | 6,625 | 8,611 |

Each number sums independently scored evidence requests within either matched budget. The meter counts Unicode words and punctuation across the visible context and complete tool return. It counts neither a live model’s tokens nor a simulated sequence of subsequent model turns. The whole-file and no-collapse controls total 687,251 and 566,098 proxy tokens respectively per budget. The harder budget keeps these full costs in the receipt while marking the requests censored. Compaction CPU counters are diagnostic because the timed regions cover different work.

The replay runs the unmodified bodies of `EventManager.collapse` and tag lookup plus the in-memory backend from NOOA commit `3299ed9aa044`. An inert fixture supplies event objects and records emitted summaries. Overlapping ranges flatten, strict interior collapse fails atomically, exact repetition returns the same marker, nested expansion recovers the original interval, and absent tags cause abstention. The incumbent uses `_maybe_compact_context` and its registered inode reader from orchestrator commit `5fb88cf13d41`. Its deterministic index retains the normal 20% character tail with a 3,000-character minimum. Instrumented settings admit both compaction arms at the same 80% cut. A second per-history cap is 88% of the original prompt estimate. Scripted tag and offset probes know the evidence locations. [Matched-budget method](https://arxiv.org/html/2611.34147v1) [Pinned upstream implementation](https://github.com/NVIDIA-NeMo/labs-OO-Agents/tree/3299ed9aa044766c5434e0f22026bff0cc387544/src/nooa/runtime) [Replay code](../../artifacts/analysis/ctx-archive-roundtrip-20261129/replay.py)

This is a mechanical evidence and format check. The cohort is a retrospective holdout for the replay recipe. Original artifact rulings are bound to their exact patches and do not establish new task correctness. Real adoption, model quality, native token counts, serving latency, database restart and live prompt-render integration remain unmeasured. Zero model calls were made. The offline outcome supports a guarded design review. Live activation requires separate authorization.

## Reproduction

From the root worktree, use the sealed private transcripts, patches and quality receipts referenced by the script. The run stops on any checksum mismatch. Restore missing private originals from their existing operator-only taskflow custody before replay. The receipt publishes digests and outcomes only. The absolute scratch defaults can be prefilled from the pinned public sources below. Use the pinned orchestrator checkout for the remaining source reads.

```bash
nooa_rev=3299ed9aa044766c5434e0f22026bff0cc387544
upstream="https://raw.githubusercontent.com/NVIDIA-NeMo/labs-OO-Agents/$nooa_rev/src/nooa/runtime"
nice -n 19 taskset -c 84-87 curl -fsSL "$upstream/event_manager.py" -o /mnt/raid0/llm/tmp/ctx-archive-event-manager-3299ed9a.py
nice -n 19 taskset -c 84-87 curl -fsSL "$upstream/event_backend.py" -o /mnt/raid0/llm/tmp/ctx-archive-event-backend-3299ed9a.py
nice -n 19 taskset -c 84-87 python3 -B artifacts/analysis/ctx-archive-roundtrip-20261129/replay.py --output "$private_output/CTX-ARCHIVE-ROUNDTRIP.json"
```

The successful run and matrix audit completed by 01:08:17 UTC on CPUs 84–87 at nice 19. All evidence hashes, format checks, nested recovery and budget outcomes passed. Reproduction yields the same checks and counts with variable CPU timings.

Next: RTG-08 owner reviews whether to request authorization for a live prompt-render and task-quality comparison.
