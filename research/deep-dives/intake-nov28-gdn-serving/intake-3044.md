# server: save idle slots before purge and retry failed prompt cache restores

intake-3044#record · Sweep 1. [Primary source](https://github.com/ggml-org/llama.cpp/pull/33177)

## Evidence

Open PR 64a88838, A40 with 16 slots, unified 64K and 8 GiB RAM cache. Saving before pressure purge and retrying a usable candidate yields 87.0 s with the idle pass off against 124.6 s for master/off. Master/default-on is 95.0 s. Returning TTFT p50 is 0.38 vs 1.92 vs 0.42 s; full recomputations are 0/72 vs 54/72 vs 0/72.

- The loop can retry only while the cache has a better candidate and idle-slot clearing succeeds. [server-context.cpp, unified retry guard](https://github.com/ggml-org/llama.cpp/pull/33177.diff)
- With the eager idle pass disabled the patch measured 87.0 s against 124.6 s. [Numbers: total time and returning-turn latency](https://github.com/ggml-org/llama.cpp/pull/33177)

## Applicability and uncertainty

A pressure save can itself evict the restore candidate. Retries are conditional on a better candidate and releasable idle slot. The two useful baselines differ materially. W66 used split slots and no RAM prompt cache; its preservation savings cannot be credited to this change. CPU RAM-copy stalls, RAM cap and GPU upload/overlap are separate costs.

Unified-slot bookkeeping is host code. MI210 must also transfer restored state across PCIe; CPU-only execution still pays memory bandwidth and locality. Separate saved prefill from bytes copied and the longest blocked scheduler iteration.

Read extent — Full PR body and two-file diff including the cache-disabled negative control. No local live replay.

## Derived actionables

**P15 · KPF-PRESSURE-RESTORE-REPLAY**. Replay recorded return-turn timelines under identical unified KV and RAM limits, distinguishing save-before-purge, candidate replacement and bounded restore retry.

Returning-turn TTFT depends on the eager idle pass, RAM cache, eligible unified capacity and target survival. W66 used split slots, with a different symptom. Pin return episodes, idle policy, cache identity and source/store. Compare baseline pass-on, baseline pass-off and candidate pass-off; add candidate pass-on if testing production interaction. Keep cache-disabled and split-slot controls. Hold out a later pressure trace. Record every attempted save/restore/retry, bytes, blocked tick, misses, p50 TTFT/p99 visible gap, full recomputes and total wall. Stop for no eligible failed restores or if transfer stalls erase the gain.

Owner and inspected implementation — [kv-cache-program](../../../handoffs/active/kv-cache-program.md). epyc-llama C22 tools/server/server-context.cpp::select_slot and cache_idle_slots handling; kv-cache-program KVU-16; prior idle-save stall intake-2809.

## Sources surfaced

Implementation and tests reviewed within the primary source. No further independent source was selected.
