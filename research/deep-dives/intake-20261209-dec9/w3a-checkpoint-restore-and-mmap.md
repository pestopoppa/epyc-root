# W3A: hybrid checkpoint restore and mmap eviction

Lane HEAD: `88a8d96e2bfcee3796ed6a4d0a62b6eb9be6c262` · frozen champion inspected by `git show`: `fdfabc802` · 2026-12-09. Sources: [#25592](https://github.com/ggml-org/llama.cpp/pull/25592), [#24797](https://github.com/ggml-org/llama.cpp/pull/24797), [pinned repro.py](https://github.com/sbmthakur/bench/blob/3ed190bc411225659af625a0a9593a70ce88006b/experiments/llamacpp-mmap-eviction/repro.py). Extracted source text and both supplied diffs inspected; no server or benchmark run. Claims below distinguish source assertions, code observations and inference.

## Per-claim table

| Entry | Claim | Assessment and evidence |
|---|---|---|
| 3809 | Hybrid/recurrent state must be restored at its exact saved position within the new prompt prefix. | Supported design invariant, not runtime-validated here. Supplied #25592 diff changes checkpoint metadata and prefix selection; its rebase drops the previously proposed snapshot shortcut because last-ubatch snapshots do not establish arbitrary older state. |
| 3809 | The fix saves substantial prefill. | Author reports Qwen3.6-35B-A3B Q4_K_M on Vulkan: identical 22.8k-token request ~96 s full prefill to 4-token cache hit; temperature-zero restored and cold outputs byte-identical. Workload-specific author report, not EPYC evidence. |
| 3810 | Attention-only minimum and truncating checkpoints fix hybrid reuse safely. | **Overturned for correctness**: diff permits later recurrent state at an earlier position by editing checkpoint metadata; maintainer explicitly rejected that premise. Its reported fewer reprocesses do not prove output correctness. |
| 3811 | Checkpoint growth can compete with mmap experts for RAM, leading to file-page eviction and later expert refaults. | Plausible Linux memory-pressure mechanism, not established causally by this script: `prompts` compares cache-ram default and 0 using distinct prompts; `anon` adds a touched anonymous allocation at turn 1 with cache-ram 0 and compares load modes. Actual allocations, eviction and their attribution require observation. |
| 3811 | Refault rate measures the server's expert I/O. | Only a host-wide proxy: during each request the script samples `/proc/vmstat` `workingset_refault_file` once per second and multiplies by 4 KiB; unrelated file activity contributes and page-size assumption may be wrong. It prints rates, available memory, timing and throughput, not per-file causality or results. |

## fdfabc802 presence check

* **#25592 general fix is missing, with overlap.** `tools/server/server-context.cpp:4149` stores supplied `pos_min`/`pos_max` without normalizing hybrid/recurrent to exact position; `:6176`–`:6209` searches by `pos_min_thold`, rejecting `pos_max > pos_next`, and restores with range-based positioning. It already erases diverged checkpoints (`:6226`), and has independent KPF-15 pinned checkpoints, PFXC-A2 oldest-anchor retention and task-aware min-step eviction (`:4076`–`:4142`). Thus “already present” and “nothing related exists” are both wrong. The upstream diff also touches separate scheduler code absent in this champion layout; a direct cherry-pick is not established.
* **#24797 is missing.** `src/llama-memory-hybrid.cpp:263` and `llama-memory-hybrid-iswa.cpp:204` both return `max(attention, recurrent)` minima; recurrent-first `seq_rm` can refuse before attention changes. `llama-memory-hybrid-idx.cpp:307` also refuses recurrent-first. `llama-memory-recurrent.cpp:550`–`:578` refuses an unsupported or pending rollback, instead of resetting `rs_idx` and falling through. Server invalidates rather than trims checkpoint metadata. These are materially opposite to #24797's risky changes.
* **KPF-64 is related but not the #25592 general fix.** `server-context.cpp:2105`–`:2125` gates `LLAMA_SNAPSLOT_CKPT` default-off on RS rollback, at least four snapshots, no SWA, supported speculation and checkpoints. `:4201`–`:4245` copies the n−4 state from snapshot slot 4, with draft position cap and a special corrected minimum; refusal retains the classical path. It changes creation/cut cost, not general retention or mmap weight residency. Snapshot validity and recurrent exact-position safety must remain intact when adapting #25592.

## Memory pressure and configuration scope

A file-backed mmap model can lose clean expert pages to reclaim as anonymous checkpoint/cache allocations grow; later model accesses fault them back, potentially increasing I/O and latency. This is a hypothesis for a specified workload, not evidence that every checkpoint or our configuration causes eviction. `--no-mmap` loads weights into private memory, so the specific lazy file-mapped expert refault mechanism is avoided for those weights; anonymous weights and checkpoints still compete for RAM, can increase pressure, and may swap or fail under exhaustion. Neither option proves performance or residency alone.

Historical KPF-64 replay is recorded in `handoffs/archived/2026-11-pre-reset/kv-cache-program.md:1674`: v10 CPU, Qwen3.6-35B-A3B-MTP-Q8_0, 48 threads, 4 slots, context 262144, common `--no-mmap`; arm A checkpoints/cache RAM 0/0, B 32/0, C 32/2048 MiB, D 32/32768 MiB. This is a historical configuration, not proof of current running argv or of a measured refault. Snapslot is an independent opt-in; its checkpoint payloads still occupy memory and retained checkpoints may grow. No KPF-64 mmap/no-mmap experiment or current live RSS is established here.

## Derived-Actionables Ledger

| ID | Disposition | Concrete follow-through |
|---|---|---|
| W3A-A1 | Candidate | Experimental-branch adaptation of #25592 exact-state validity and prefix selection, preserving KPF-15, PFXC, snapslot and draft state. First deterministic tests for identical/extended and edited prompts, exact boundary, divergence, pinned state, no checkpoint and speculative rollback; compare logits/output to fresh prefill before any bounded replay. Do not modify frozen production. |
| W3A-A2 | Candidate | Build a controlled memory-pressure screen with frozen model, input requests, server build and flags; compare mmap/no-mmap and cache-ram 0/bounded with checkpoint settings recorded. Sample checkpoint logical bytes, server RSS/anonymous and file residency, system pressure and in-request refaults plus per-request timing/raw logs. Use isolated activity or per-file tracing to attribute refaults; include repeated baseline and held-out requests, invalid/failure counts and predeclared stop criteria. Do not infer this source reproduced EPYC behavior. |
| W3A-A3 | Knowledge-only | Record #24797's rejected state trimming and unsupported-rollback fallthrough as a correctness constraint for W3A-A1; no port of that proposal. |

## Dive-Surfaced Sources List

* [llama.cpp issue #24055](https://github.com/ggml-org/llama.cpp/issues/24055): hybrid checkpoint invalidation, linked in the PRs; not independently read.
* [PR #25472](https://github.com/ggml-org/llama.cpp/pull/25472): min-step checkpoint eviction, mentioned by #25592; not independently read.
* [PR #25649](https://github.com/ggml-org/llama.cpp/pull/25649): near-end checkpointing, mentioned by #25592; not independently read.

Artifact audit: clean — supplied text and diffs are cited as snapshots; JSON anchor substrings and schema keys validated separately; no inference run, production modification, commit or push.
