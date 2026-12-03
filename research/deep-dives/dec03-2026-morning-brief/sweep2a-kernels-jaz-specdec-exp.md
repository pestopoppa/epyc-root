# Sweep 2A — Wave 2 expansions: Kernels / Serving / JAZ / SpecDec (intake-3371..3378)

Data: `/mnt/raid0/llm/tmp/dive-20261203/stage2/sweep2a.json` (8 entries, 24 claim anchors, all verbatim-checked).

| id | source | verdict | rel | depth | takeaway |
|---|---|---|---|---|---|
| 3371 | llama.cpp #16694 (per-request KV release) | not_applicable | low | FULL | Auto-closed as stale, and no maintainer ever replied. There is no upstream path for commit-on-write/release, so it stays in our fork. |
| 3372 | sglang #46528 (aiter fp8 KV scales) | adopt_patterns | med | FULL | Three call sites misused scales, and the bugs only show when k_scale≠1. GSM8K went 0.00→0.76 after the fix (MI355X). **KV-quant gates must use non-unit scales and a dequantized-fp32 reference.** |
| 3373 | sglang #45295 (hybrid SWA from layer_types) | adopt_patterns | med | PARTIAL | Splits the KV pool by layer_types and fails at startup if the split doesn't match. Gemma3 KV tokens +20% (MI325X). The aiter SWA path loses a passkey at 32K. **Adopt the window-boundary greedy probes (w-1, w, w+1, 2w) as a cheap SWA gate for Gemma4.** |
| 3374 | AMD-AGI Hyperloom docs | adopt_patterns | high | PARTIAL | TraceLens→Arbor→GEAK loop. The fetched docs never mention gfx90a/MI210 (0 hits). Patterns worth adopting for AK: failure attribution (candidate/env/harness/unknown) before learning, a record of the stack each attempt was measured against, and an evidence ledger that counts merged PRs only (26 of 61). |
| 3375 | llm.asm SM86 quant-lab | not_applicable | low | FULL | SM86 SASS, validated only in a CPU interpreter, with no GPU perf numbers. One idea transfers: bit-exact dequant fixtures checked against a pinned libggml SHA. |
| 3376 | jaz-evals | adopt_patterns | med | PARTIAL | All shipped configs are OpenAI-only. Cost depends on prompt-cache hits (parallelism fixed at 3). The StuLife fork repairs 132 tasks, so its numbers aren't comparable to published ones. A local reproduction must restate cost as a token budget. |
| 3377 | llama.cpp #23268 (spec-dec stream hang) | worth_investigating | high | PARTIAL | Streams hang in <1% of requests with draft-mtp **or** ngram-mod, and the connection stays open until timeout. The fetched text is truncated at 5.6 KB, so the closure reason wasn't read. |
| 3378 | llama.cpp PR #25819 (stuck-loop escape, WIP) | worth_investigating | high | FULL | Root cause: after a rollback the draft is reused, and near-tied logits flip between replays, so verification never ends. The band-aid counts rollback streaks and drops the token after >3. It is open and unmerged, and the underlying state leak is still unfixed. |

## Actions for our stack
1. **SpecDec (MTP/ngram roles):** add a no-progress or rollback-streak watchdog/metric to our llama.cpp servers, and check whether our build carries a real fix for #23268. Don't cherry-pick #25819 as-is. The logit flip after checkpoint restore hints at nondeterminism in hybrid/recurrent checkpoint restore.
2. **KV-quant correctness gates:** gates that run only with unit scales prove nothing (lesson from #46528). Use non-unit scales and a dequantized reference.
3. **AK governance:** borrow Hyperloom's failure-attribution and measured-against-stack fields. Don't adopt Hyperloom itself until gfx90a support is shown.

## Wave 3 nominations
- **high** — arXiv 2606.12563 *Arbor* (from 3374): the primary paper behind Hyperloom's search loop. It maps directly onto our AK/autopilot search and the experience-KB design.
- **medium** — github.com/AMD-AGI/TraceLens (from 3374): a ROCm trace→roofline tool that could pick hot kernels on the MI210. gfx90a support needs checking.
- **low** — vllm#57108 (from 3374): a loader that refuses to start when a weight scale is missing. Same silent-garbage class as 3372.
- Already in the index, so not re-nominated: GEAK (AMD-AGI/GEAK) and llama.cpp PR #22673.
