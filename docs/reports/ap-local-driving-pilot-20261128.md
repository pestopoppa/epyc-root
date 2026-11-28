# Q38FN fresh-task driving pilot

On C22 CPU, Q38FN with thinking off produced two independently accepted patches for one fresh vision task. On the second task, a Markdown patch passed the worker-visible check and failed the independent counts-table check. The original experiment stopped there. A separately recorded same-session correction received the failing invariant and exhausted its 12-request cap before the dispatcher returned a patch. [Three initial arms](../../artifacts/analysis/ap-local-driving-pilot/summary.json) · [Declared protocol](../../artifacts/analysis/ap-local-driving-pilot/protocol.md) · [Stop receipt](../../artifacts/analysis/ap-local-driving-pilot/controls/stop.json)

## Compared attempts

| Fresh task | Driver | Dispatcher and independent check | Local output tokens | Trusted result |
|---|---|---:|---:|---|
| Vision dimensions | Usual detailed brief | 152.49 s | 888 | Accepted |
| Vision dimensions | Patch-first sentence | 86.61 s | 724 | Accepted |
| Markdown cells | Patch-first sentence | 186.96 s | 1,596 | Rejected |
| Markdown cells | Usual detailed brief | Unrun | — | Protocol stopped after the acceptance mismatch |

The two vision attempts started from the same case and cold serving state with the same model, seed and acceptance checks. Both preserved RGB conversion, proportional Lanczos resizing, and original-size logging, including one-pixel axes. Patch-first saved 65.88 seconds and 164 generated tokens on this case. Native prefill fell from 110.36 to 52.06 seconds; pooled native decode was 24.45 and 25.33 tokens/s respectively. The one matched pair supports keeping this instruction available for constrained work. It supplies no general model or prompt ranking. [Usual brief](../../artifacts/analysis/ap-local-driving-pilot/arms/vision-stock.json) · [Patch-first](../../artifacts/analysis/ap-local-driving-pilot/arms/vision-patch-first.json)

On Markdown, the model repaired the visible multiline load-blocker row while leaving the status cell in the counts table unescaped. The supplied smoke check and existing unit suite passed. The hidden checker exercised a status containing a literal backslash, a pipe and a line break. It rejected the exact patch. Under the registered stop rule, the usual-brief Markdown arm has no result. [Initial patch review](../../artifacts/analysis/ap-local-driving-pilot/cases/source-reviews/report-patch-first.json)

The accepted patch-first vision change landed in orchestrator main after three new regressions reproduced the original behavior and all 145 caller tests passed. The shipped file matches the reviewed candidate byte for byte. [Orchestrator PR 18](https://github.com/pestopoppa/epyc-orchestrator/pull/18)

## Recovery and acceptance

The diagnostic follow-up restored the sealed stock OpenCode database and patch to a freshly qualified C22 server. The original prompt history remained intact, and 3,216 seconds of the original worker deadline remained. The controller limited correction to 300 seconds, 12 primary requests and the remaining token allowance. Twelve accepted requests carried the correction. The session recorded scoped edits and generated 2,317 tokens over 285.74 seconds. A subsequent request hit the turn cap. The terminal status was worker error. The dispatcher supplied no ordinary corrected patch. [Correction, resource and serving receipts](../../artifacts/analysis/ap-local-driving-pilot/controls/native-recovery.json)

An offline reconstruction reproduced all 13 recorded Git tree transitions and the terminal tree from three exact scoped edits. The reconstructed 3,390-byte patch added escaping to the counts table but removed literal-backslash handling from the shared helper. It failed both independent tests. The driver lost the terminal working artifact. The reconstructed edit shows the model's proposed correction was still incorrect. The independently authored control provided the passing fallback. Its preparation and review belong to owner overhead. [Trace reconstruction](../../artifacts/analysis/ap-local-driving-pilot/cases/trace-derived-correction.json) · [Owner-check replay](../../artifacts/analysis/ap-local-driving-pilot/cases/owner-check-replay-results.json)

The normal dispatcher now accepts private owner checks bound to the approved task, source revision, candidate scope and validator hashes. It runs those checks in an isolated container before returning a verified local result. An ordinary mechanical pass that fails a trusted semantic check can receive one bounded correction. Missing, changed or unexecutable validators prevent acceptance. The prior accepted MM-5 preservation control also retained the exact 21,228-byte artifact through the current checks. [Dispatch guide](../design/taskflow-dispatcher.md#local-dispatch-through-stock-opencode) · [Qualification controls](../../artifacts/analysis/ap-local-driving-pilot/cases/qualification.json)

## Paid usage and privacy

Every native attempt ran locally with zero Taskflow paid calls, zero paid cached or uncached input tokens, zero paid output tokens and zero bytes exported to a diagnostic provider. Codex separately saw the three initial candidate diffs during independent source review, totalling 5,491 bytes including hunk context. Case preparation also exposed selected baseline source snippets. The source reviewer did not read the raw worker prompts or sessions during these initial reviews. Orchestration, validation, and engineering oversight have unknown provider billing, cache and transmission totals. These are different accounting scopes. [Review receipts](../../artifacts/analysis/ap-local-driving-pilot/cases/source-reviews/) · [Routing cost replay](rtg-local-canary-policy-20261128.md)

Both accepted vision arms met the 3,600-second local and 4,200-second operational deadlines. Measured from their respective server starts to independent source disposition, they took 359.26 and 166.06 seconds. The initial Markdown rejection took 230.02 seconds by the same measure. Reused main-only records cover different tasks. They supply cost context, while the fresh results leave net paid-token savings and a matched main-only speedup unknown.

Four native server visits used q0–q2, including the separately metered recovery. All observed native thread masks stayed within CPUs 0–71 and the servers had no open GPU device descriptor. Memory policy interleaved nodes 0–2. Shared file-backed library pages included some residency on node 3. The per-arm records preserve client and native timing, TTFT, cache counts, prefill and decode speeds, MTP and sample coverage. Loop recovery ran in shadow, with no disruptive intervention. One brief exploratory offline unit invocation lacked an explicit affinity setting; native inference remained pinned.

The independently authored Markdown fallback landed with permanent regression coverage for dynamic table cells. [Markdown fix and regression](https://github.com/pestopoppa/epyc-root/commit/53219a222)

After the pilot, Taskflow gained private retention of in-scope partial patches at a confirmed hard stop. Two stock OpenCode sandbox runs exercised the request ceiling. One retained an exact-base, replayable 180-byte patch and the other refused an out-of-scope patch. Both left the dispatch lane untouched. This makes rejected work available for later inspection without granting acceptance. [Adapter and receipt contract](../../scripts/coordination/taskflow/harness/opencode_derived/README.md)

Followthrough retained regressions for the counts, eligible, runnable, load-blocked and operator-gated tables and JSON source preservation. Owners can now declare required output surfaces on the normal dispatcher check configuration. Missing command coverage prevents acceptance. [Coverage contract](../design/taskflow-dispatcher.md#checks-for-multiple-output-surfaces)

Next: RTG-02 owns applying this coverage contract when preparing future task-specific validators.
