# Wave 2b: nefon and llamAmpere resume

Lane HEAD: `1447dcc2fd393ecb75dafaa9ee7c2ffd28703969`. Evidence: supplied extracted pages and PR #1/#4 diffs; candidate `6d5698f0d` and `handoffs/active/kv-cache-program.md`. Source results are reports, not local reproductions.

## Claim verification

- **intake-3856, PR #1:** Merged PHOTON ring capture uses KV-only links and full recurrent leaves. Initial warm leaves lost refined spans; follow-up stores range/tiles and replays refinement, re-arms LazyPHOTON, and orders stream work. Final author report: 27/27 cold and warm needles, greedy tokens equal; 134K ring-path 3/3 passkeys. Original 8192 exact-front default was reverted to 512. The 6/7 session-resume failure is reported in integration context; resume became opt-in. Ring repair is not proof of its resolution.
- **intake-3857, PR #4:** Diff re-enables end checkpoints for compressed PHOTON sessions, probes the new question, clears stale hits and changes lazy refresh; preserves tool order. Author reports 134K six-turn 3/3, but neither extracted result nor diff proves the test explicitly enabled `--session-resume` or repeated the 6/7 scenario. A plausible repair remains unverified. CMake retains HIP configuration; no demonstrated gfx90a HIP parity or fix from this diff.
- **intake-3858, v0.8.2.2:** Host-side speculative tuning, including bounded mode-biased verification and draft-depth changes; no checkpoint/indexer repair documented. 343 tok/s at 100K is author-reported on RTX 3090 with stated mode and workload, not an EPYC or exact-sampling result.
- **intake-3859, issue #168:** v0.8.2 partial-prefix follow-up aborted at `p0=3289, p1=-1`; maintainer linked #171. Reporter later reports v0.8.2.3 divergence path without asserts. No evidence identifies indexer state as the cause. On RTX 3080 12 GB, 63,265-token / 32-message fresh prompt, checkpoints on/off yielded 3705/4346 tok/s and 234.67/187.79 GiB streamed; reporter attributed original severe slowdown to accumulated swap debt, and observed unchanged peak RSS. These are one reporter's A/B results, not generalized.

## Candidate cross-check

`6d5698f0d` normalizes recurrent/hybrid checkpoint positions, selects a state within the shared prefix, invalidates diverged entries, and falls back to full re-prefill when target memory refuses partial rollback. It leaves `src/` and `ggml/` unchanged. The handoff reports deterministic policy tests and live Qwen3.6 hybrid parity, including edited and shortened prompts, plus a large-host mmap replay. Those are meaningful coverage, but do not establish Qwen4 indexer-state restoration or exercise the #168 refusal with an indexer model. The candidate should receive the explicit integration regression below before post-v12 cherry-pick; this is a coverage gap, not evidence that the candidate has the upstream bug. No production modification or promotion was performed.

## Derived-actionables ledger

| ID | Disposition | Action and trigger |
|---|---|---|
| W2B-A1 | Monitor | Before enabling nefon resume, repeat the original long multi-turn test explicitly with `--session-resume`, ring-only control, repeated passkeys and cold/warm output comparison; separately verify HIP on target. |
| W2B-A2 | Candidate, checkpoint owner | Before post-v12 cherry-pick, test a real hybrid/indexer model on divergence, shortening, boundary and no-eligible-checkpoint paths; assert refused rollback falls back without abort and compare with fresh prefill, including draft state when applicable. |
| W2B-A3 | Monitor | For memory-constrained mmap deployment, capture checkpoint on/off throughput, expert streaming, refaults and swap during the run; large-host replay does not settle this case. |
| W2B-A4 | Knowledge only | Keep biased speculative sampling and vendor hardware results distinct from exact decoding and local evidence. |

## Surfaced sources

- [llamAmpere #171](https://github.com/JakeATX/llamAmpere/issues/171), referenced as abort cause; not independently inspected.
- [llamAmpere v0.8.2.3](https://github.com/JakeATX/llamAmpere/releases/tag/v0.8.2.3), reported fix and follow-up; release not independently inspected.
- [nefon PR #2](https://github.com/catonooka/nefon/pull/2), HIP and session integration context, previously intake-3850.

Artifact audit: clean — JSON contains four entries, exact extract-substring anchors with matching claim indices and SHA-256; no `anchor_mark`. No inference tests run in this review.
