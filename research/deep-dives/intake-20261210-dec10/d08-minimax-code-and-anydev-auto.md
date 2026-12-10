# d08: MiniMax Code (intake-3828, 3842) and Anydev-Auto (intake-3832, 3833)

- **lane_head:** `1447dcc2fd393ecb75dafaa9ee7c2ffd28703969`
- **Code read:** `minimax-code@eccd4e06eef3` (v0.8.5; the report evaluates 0.8.0). Read only, nothing built or run.
- **Orchestrator compared:** `epyc-orchestrator@ab2f9aa3`
- **Machine-readable output:** `/mnt/raid0/llm/tmp/dive-20261210/wave1/d08.json`

## Verdicts

| Source | Verdict | Reason |
|---|---|---|
| intake-3828 / 3842 | worth_investigating | The prefix-stability code is real and portable. The headline comparison is a vendor self-evaluation. |
| intake-3832 | worth_investigating | Useful verifier rules. Single runs, and the revisions were tuned on the scored workload. |
| intake-3833 | knowledge_only | Restates 3832 with some overstatement. |

## Claim verification

"Verified" means the number matches the source text (and code where stated). None was reproduced.

| Claim | Status | Note |
|---|---|---|
| 8 harnesses, 230 tasks, one M4 checkpoint | Verified in text | The tasks are not listed. They were curated from public suites to "heavily exercise the harness". |
| Top-6 spread 56.87-58.18% | Verified | |
| Claude Code 58.18% @ 11.092B; MiniMax 57.59% @ 4.755B | Verified | -57.1% raw tokens. delta Q -0.59 pt [-3.65, +2.46]. |
| Weighted cost -55.1% (alpha_c=0.2, alpha_o=4) | Verified | At the report's own M4 price ratio (alpha_c=0.06) I estimate about -51% (derived from the rounded 97.7% cache-hit rate). |
| "Matches frontier quality" | Not established formally | No pre-registered margin, single run (Section 8.2 says so). |
| Browser 132->26 calls, 15.9M->1.43M tokens | **Corrected** | One GitLab fork task on M3.1-Flash, not a suite. |
| WebArena Verified, 210 tasks | Verified | 81.0->82.9, 1.974M->1.192M tokens, 31.8->17.5 requests. |
| Tool Search, 162 tools | Verified | Input -46.4%, cost -43.8%, pass 88.5->93.0; requests 13.3->16.8, call errors 0.13->0.26. |
| Window freeze: -95.9% uncached input | Verified in text, mechanism in code | A replay of changed-tool sessions; the gain applies only when tools change. |
| PTC | Verified | Tokens -23% / -44%. GDPval -1.7 pt, which the authors decline to call a valid optimization. |
| Anydev 3.37x / 4.86x / 10.1x (920.9 ms) | Arithmetic checks | 4.86x = 1915.5 ms, given only in the blog. |
| Evolved verifier 1.97x over early (2588.36 vs 1313.80 ms) | Arithmetic checks | n=1 per condition. |

### Vendor self-eval confounds (3842)
- Own model, gateway and harness, tuned together.
- Native defaults differ (compaction thresholds, subagent routing). Auxiliary non-M4 calls are excluded for role-routed harnesses.
- One in-flight MiniMax task (and one pi task) was excluded from score, while per-task tokens divide by all 230. Completed values are 57.75% and -0.43 pt.
- oh-my-pi (57.64%) and Claude Code score higher than MiniMax Code. "Pareto" holds because they spend more tokens.
- Tool Search sessions are graded by an M4 judge on M4 output.

## Mechanisms and comparison with our stack

### 1. Prefix / window freeze (`agent-tools/src/mcp-disclosure/window.ts`)
- A window runs from session start or a committed compaction to the next compaction. Its first turn fixes inline declarations and the deferred catalog.
- Later changes go into an append-only `<tool-availability-update>` in the next user message. Each notice states the full deviation, so a lost notice cannot leave a stale one in charge.
- A removed tool keeps its declaration and returns "not available".
- The window still resets on an inline definition change, loading change, newly needed gateway, or options/model change. Native and builtin tool changes still alter declarations. The report omits these exceptions.
- `skill-catalog-window/` does the same for skills. Memory and PTC-catalog reminders are frozen per window too (`window-frozen-reminder.ts`).

### How this relates to our -11.58pp
- The S3 receipt (`epyc-orchestrator@951d46ca`) measured **in-place bookmark mutation against append-only**: prefix hit 0.8313 vs 0.9470. It is not an effect of dropping bookmarking. The DROP also reflects that append-only cost +128.6 s estimated wall against the incumbent, on a synthetic fixture.
- MiniMax avoids the loss by not rewriting admitted history in the paths I read:
  - Oversize tool output is externalized to an artifact **before** it enters history (64 KiB; MCP details 32 KiB).
  - History is replaced only at compaction.
  - Cross-model and media trims are request-only and skipped for prefix-bound models.
- It does not make in-place mutation cheap.
- Our side: `_compressed_history_dicts` (`src/api/routes/openai_compat.py`) re-renders already-sent turns on every request when `context_compression` is on and `history_append_only` is off. With append-only on, it folds only above 120k characters. Both flags default off. `PREFIX-CACHE-LAYOUT-AB` already owns the measurement.

### 2. Compact history
- Main sessions in the repo: trigger at 90% of window for MiniMax-M3 at 512k/1M, otherwise `window - max(16384, max_output + 2048)`; `keepRecentTokens` 20000.
- Coordinator only: background rebuild past a soft line (report: 0.6 L_max) with on-demand transcript retrieval. I did not locate the 0.6 constant in code.
- BEAM subset (M3.1-Flash): main-request cost -28%, score unchanged; retrieval off drops 0.65->0.47. This excludes compactor calls (combined -23%), covers 3 conversations for cost, and uses replayed turns.
- The eight-harness run used an 828.4k threshold, so it does not exercise the 0.6 line.

### 3. Tool Search
- Defer when extension tools exceed 64 or `min(27500, 0.15 x window)` schema tokens. Catalog budget 2000 tokens. BM25 `tool_search` plus `mcp_invoke`. These constants match the code.
- Cross-lingual retrieval is weak (Chinese queries Recall@5 0.111), which is why the catalog exists.
- Argument repair cut call errors 3.15%->0.46% on M3.1-Flash and did nothing significant on newer models.
- Ours: `search_tools` / `describe_tool` in the REPL, default off (`repl_tool_search`; box CM-2 is open).

### 4. Multi-step programs (PTC, `run_script`, `computer_batch`)
- `run_code` is JavaScript in a sandbox; child calls go through the same validation and permission path. Our REPL already plays this role, so there is little to adopt.
- The transferable detail: wrapping single browser calls in programs did not cut requests because element references expired. A locator-based script API did.

### Attention and pairing (brief)
- Coordinator arms cut *converted* (not human-timed) attention, but often used up to about 2x more solver tokens and several lost 1-2 binary passes of 16.
- M4 coordinator + Flash workers: cost 0.23-0.45x at Q 0.676-0.689 vs 0.700; point estimates only.

## Anydev-Auto

### Lessons worth carrying (AutoKernel, EVL-14)
1. Separate "integration failed, speed unknown" from "measured slowdown". Only the second closes a candidate.
2. Keep negative results with their conditions and restore them after compaction.
3. One win on an operator does not close its other candidates. Reopen when the bottleneck moves.
4. Gate rule revisions with paired replay: **Reopen** (catches a known miss) and **Protect** (keeps correct decisions).
5. Keep acceptance thresholds, the checker and the revising agent outside the editable manifest; do not allow replay cases to be deleted.
6. Exit checks use measured evidence, never the worker's completion labels.

### Red flags
- The 10.1x and 1.97x come from Verifier versions **engineers wrote by hand** (19 versions), not autonomous RSI.
- The one autonomous revision has no reported speed effect. It was the third attempt and was tested on 8 inputs.
- Revisions came from runs on the workload they are scored on.
- The unguided agent gives 2762.70 ms in one experiment and 2976.67 ms in another.
- The first graph-capture stage alone is 6.77x of the 10.1x.
- LingBot quality is action cosine on 48 chunks, not task success.
- The Deformable DETR -94.5% input tokens is a second run on the same model.
- The blog's "memory-bandwidth contention" cause and "production snapshots" framing are not in the paper.

## Derived-actionables ledger

Proposals only. No handoff or index file was edited.

| ID | Target | Type | Action |
|---|---|---|---|
| D08-A1 | harness-program `PREFIX-CACHE-LAYOUT-AB` | amend existing | Add "no rewrite of admitted history or tool declarations between compactions" as acceptance text. |
| D08-A2 | harness-program `CM-2` | amend existing | Freeze declarations per window; count extra requests and call errors; measure argument repair per model. |
| D08-A3 | context-and-token-economy (bookmark note) | note only | Keep DROP; record what -11.58pp compares. |
| D08-A4 | eval-tower-program `EVL-14` | proposal | Reopen + Protect replay gate with a held-out target; check overlap with `EVL14-SKILL-REGRESSION-GATE-1` first. |
| D08-A5 | autokernel-akx-program | verify first | Typed rejection records and per-candidate closure. I did not check whether the loop already does this. |

## Dive-surfaced sources

| Source | Status |
|---|---|
| https://arxiv.org/abs/2610.24349 (FlashRT-PAI) | not fetched; no match in intake index |
| https://arxiv.org/abs/2611.11558 (InfraRSI) | not fetched; no match in intake index |
| https://arxiv.org/abs/2611.23388 (QDA) | not fetched; no match in intake index |
| https://arxiv.org/abs/2611.24395 (RSIBench-Infra) | already in intake index |
| https://github.com/MiniMax-AI/mcode-stack | not fetched; no match in intake index |

## Coverage limits
- Report body and appendices read; the reference list only in part. Code reading was targeted at the four mechanisms, not the whole repo.
- The GitHub page capture (3828) was used for README claims.

Artifact audit: clean (no instructions aimed at the reader found in the material read; no repo code executed; all `claim_anchors` quotes checked as exact substrings).
