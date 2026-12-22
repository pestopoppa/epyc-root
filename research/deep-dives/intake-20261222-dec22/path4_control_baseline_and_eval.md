# Path 4 / Option C: escalation cost anatomy, a strong text-and-cache control, and one five-arm evaluation

Date: 2026-12-22 UTC. Scope: Qwen4-35B-A3B `:8070`, Qwen3.8-Flash-Next (Q38FN) `:8083`, DeepSeek-V4.1-Flash-1214 (DS41F) `:8074`. This is an evidence-backed design, not an experiment result or deployment authorization. Only this report was written; no inference, reload, build, repository edit, commit, or push was performed. Shell commands ran under `nice -n 19 taskset -c 42-47`.

## 1. Recommendation and the finding that changes the comparison

Make **repaired prefix caching plus a terse, evidence-linked text handoff** the incumbent control that Paths 1–3 must beat. Preserve exact edit-site code in every arm. Treat an activation probe as a routing/timing factor composable with each representation, rather than as another compression encoding.

There are two independent opportunities:

1. Avoid re-evaluating an identical destination-model prefix, especially on DS41F after the Wave BP cache workaround can safely be removed.
2. Avoid the recipient repeating failed reasoning and discovery, using a 50–150-token Already-Considered / Dead-End Tracks brief, exact error/symbol pointers, and verbatim edit-site evidence. This packet is not the whole source transcript and does not have a 150-token total limit.

Neither opportunity is already established as a quality win. Current delegation is already compact in several branches; a fabricated “everything is forwarded” baseline would overstate savings. Caching cannot transfer KV between different models, cannot eliminate first-contact prefill, and does not reduce the generation cost of revisiting a dead end.

A live failure-escalation trace makes the distinction concrete. Task `chat-932fe753`, 2026-12-22 10:06:11–10:16:08 UTC, reached DS41F after four frontdoor calls and two coder calls. Its final DS41F call evaluated **5,201 new tokens in 22.728 s**, generated **2,660 tokens in 306.832 s**, and had **117.140 s pre-dispatch wait**. Even eliminating that entire prefill could save at most 6.9% of the final call's 329.645 s backend-call wall time, before cache overhead. Preventing repeated reasoning or an unnecessary consultant hop could save substantially more, but needs a paired quality test. This is one observed benchmark task, not a population estimate or proof of a latent mechanism.

## 2. Source and runtime custody

The exact requested orchestrator view is at `7196be02982d7162ad86d0ad95693a845c27df77`. The canonical `/mnt/raid0/llm/epyc-orchestrator` checkout is a different revision (`ab2f9aa3d4b846f13a7042b91bd273bdfcd53091`); its old deployed-code marker and old logs must not define today's baseline.

Read-only inspection traced the `:8000` listener to uvicorn parent PID `571335`, six workers `571337`–`571342`, cwd `/mnt/raid0/llm/tmp/autopilot-e23-runtime`. That runtime checkout has the same `7196be0...` HEAD. All four requested Python files and its compiled registry match the requested view **byte for byte**. Fresh serving-call records also identify `orch_commit=7196be0...`, these worker PIDs, and worker starts around 09:58:41 UTC. This supports the route anatomy below; flags and per-request modes still select individual branches.

Observed API environment: `ORCHESTRATOR_REPL_TURN_MEMORY=4`; `ORCHESTRATOR_FEATURE_V1_ESCALATION=1`; DCP pre-assembly, prefix-stable order, prompt-stable prefix, and append-only history explicitly `0`. These are environment observations, not a claim that every possible request-level override was inventoried. Compact-specialist behavior below is the source default unless overridden.

Runtime health confirms three physical model endpoints and aliases: frontdoor/worker/ingest roles on `:8070`, critic/coder on `:8083`, architect_general on `:8074`. Endpoint aliases are not separate resident models or separately available compute.

## 3. What actually crosses a boundary today

### 3.1 Root REPL and failure-driven graph escalation

The graph ladder is frontdoor → coder_escalation → architect_general, with the architect terminal. Failures, exhausted retries, and repeated nudges can advance the ladder. A live Dec-22 event shows escalation after three repeated nudges and then after two coder failures. Model-requested escalation has its own graph handling; `/v1` client tools do not supply equivalent server-side failure accounting.

The actual execution path rebuilds a root prompt in `src/graph/helpers.py:1910–2158`, calling `PromptBuilder.build_root_lm_prompt`, rather than proving that the standalone `build_escalation_prompt` formatter is used on every graph hop. It carries:

- Root/role-dependent system text, tool descriptions, and rules; optional agent-file injection. These can be embedded in the assembled prompt, so “system text” does not always mean a separate chat system message.
- Original task; current `repl.get_state()`; latest printed output/error. Defaults are 1,500 output characters and 500 error characters; spill-to-file pointers preserve access to longer content. An attached bundle can widen the output preview.
- Prior turn code/output/error when turn memory is enabled. The builder's code default is zero turns; this live API has four. Turn-memory previews are approximately 4,000 characters per component, not a complete unbounded transcript. Sliding a four-turn window changes the prompt and can break a long cache prefix.
- Auto-gathered code/file context when available, optional corpus reference snippets, workspace block, session summary/history block, solution-file pointer, budget warnings, and applicable nudges/feedback.
- Optional whole-prompt escalation compression, gated on escalation count and a prompt over 16,000 characters. Its source comment's 10–50 ms estimate is not a measured cost for this fleet.

Tool results that live only in REPL variables are not necessarily in model context; deferred-result mode explicitly asks the model to print what it needs. File paths and handles are access pointers, not the contents of those files. Complete REPL objects and the source model's hidden states are not automatically transferred.

The separate `builder.py:465–610` escalation formatter includes original task, state, failed role/count/reason, error category and gate, error preview, optional solution-file repair instruction, and scratchpad bullets. Its optional TOON variant caps task at 500 characters, state at 300, error at 200, and omits the richer scratchpad/repair detail. Inventory this formatter, but do not assume every live graph escalation uses it. [Root builder](/mnt/raid0/llm/views/epyc-orchestrator-main/src/prompt_builders/builder.py:280), [graph assembly](/mnt/raid0/llm/views/epyc-orchestrator-main/src/graph/helpers.py:1996), [ladder](/mnt/raid0/llm/views/epyc-orchestrator-main/src/graph/nodes.py:269).

### 3.2 Direct-stage quality escalation and `/v1`

`v1_escalation.py` implements an opt-in re-answer contract, not universal graph parity. Its feature flag is default-off in code but enabled in the observed API environment. A request still needs an eligible route and `x_escalation` selection. `auto` uses the quality trigger and coder target; `architect_general` pins the consultant target with that trigger; `force_architect_general` forces one consultant re-answer after the initial direct answer. Role overrides suppress this mechanism. Default REPL stage has no post-answer review hook after RI-18c.

`_quality_escalate(answer, prompt, ...)` uses the completed answer to detect quality issues, then passes **the same direct prompt**, not a new full failure transcript or the rejected answer as an added critique, to the target. It sets a 2,048-token cap and `skip_suffix=True`. Parked-role fallback can change the eventual target. Count the already-produced answer and detector cost; the consultant answer is additional generation, not a free replacement.

Client-side tool execution means this path cannot infer unreported tool failures. A benchmark using `force_role` indiscriminately would silently disable this escalation treatment. Test the actual API contract separately from a direct-backend representation replay. [v1 contract](/mnt/raid0/llm/views/epyc-orchestrator-main/src/api/routes/v1_escalation.py:1), [re-answer call](/mnt/raid0/llm/views/epyc-orchestrator-main/src/api/routes/chat_pipeline/stages.py:121).

### 3.3 Architect → specialist delegation, then synthesis

`chat_delegation.py` has a real multi-phase cost chain: architect investigation/decision, specialist execution, possible report summarization/storage, and architect synthesis or fallback. A direct architect answer can end before specialist work; a verified/rescued specialist answer can avoid synthesis. Do not charge a synthesis call that did not occur.

Initial architect investigation receives the question and TOON/plain evidence context. `review.py` allows up to 400,000 characters each of question and evidence as a safety ceiling, with explicit omission markers. DS41F uses separate system/user messages when supported. Architect computation retries append the latest computation result to the original decision prompt; they are not a dump of all REPL history. Generation floors, thinking controls, forced-answer retries, and typed-decision fallbacks can add calls and output.

The specialist creates a **new REPL** whose `context` is brief plus a trimmed context. Source defaults trim the question to 2,200 characters, architect brief to 700, and context to 800. The normal compact prompt contains role instructions/preamble, optional scope fence, question, brief, and output instruction. On later turns it adds at most 600 output characters and 400 error characters. For coding on `coder_escalation`, a separate competitive-programming system message is used when supported. These limits are characters, not tokens.

A significant wiring detail: the compact formatter accepts question/brief/latest signals but **does not accept `ctx_for_specialist` or `corpus_ctx`**. The trimmed context is in the new REPL's variable; it is not automatically visible as text. DCP/corpus context is injected into the root-prompt branch when compact mode is off, and only on its first turn. DCP assembly can therefore run yet fail to put its rendered bundle into the default compact prompt. Any evaluation must record actual rendered token blocks, not merely `dcp_seed_status=succeeded`.

DCP pre-assembly is default-off and explicitly off in the observed API environment. When enabled it builds an advisory 2,000-token code bundle; optional prior decisions use up to 400 tokens **within** that total. Assembly/render durations and disabled/empty/failed/succeeded status are now instrumented. Reactive search/read calls are separate. No explicit top-up event is established: `top_up_count=null`, `top_up_observable=false` is correct until request-correlated missing-evidence requests are instrumented.

Long specialist reports can add a worker summarization call: default threshold 2,800 characters, cap 384 generated tokens, question preview 1,200 characters and report input up to 12,000. Report handles begin around 2,600 characters; a handle plus summary and a verbatim report tail can replace the full report in the synthesis loop. Rescued reports skip discarded summarization while retaining a handle. Synthesis sees question plus the latest report capped at 6,000 characters; forced synthesis can use question[:2000] and the last three reports. It does not automatically receive the full specialist tool transcript.

Request deadlines, DS41F thinking profiles, queue pressure, and fallback can move synthesis to critic `:8083`, or return a clean specialist report. Those are treatment confounders unless pinned in representation comparisons and logged in policy comparisons. A delegation-result cache can eliminate specialist calls entirely; it is separate from KV prefix caching and must be disabled/fenced for evaluation. [Delegation entry](/mnt/raid0/llm/views/epyc-orchestrator-main/src/api/routes/chat_delegation.py:1944), [specialist construction](/mnt/raid0/llm/views/epyc-orchestrator-main/src/api/routes/chat_delegation.py:1237), [compact formatter](/mnt/raid0/llm/views/epyc-orchestrator-main/src/api/routes/chat_delegation_reports.py:152), [DCP](/mnt/raid0/llm/views/epyc-orchestrator-main/src/api/routes/chat_delegation.py:842).

### 3.4 Proactive manager-owned delegation

`ProactiveDelegator._build_specialist_prompt` includes step action, overall objective, input and expected-output lists. In the exact requested/live-runtime source, it also includes `full_prompt[:24000]` when longer than the objective and `context_preview[:24000]` when not already contained in the full prompt. This is a material difference from the older canonical checkout, which lacks those fields.

A reminder can be **prepended**, invalidating an otherwise stable prefix. Per-step calls use a 1,024-token generation cap. Review iterations append a configured feedback window (default behavior: last three feedback entries), can change role, and add reviewer calls; they do not automatically add the entire previous specialist solution into the next specialist prompt. Aggregate review and optional decomposition are additional costs. The sticky APPROVE decision cache is not KV caching. Freeze its state in the experiment. [Manager prompt](/mnt/raid0/llm/views/epyc-orchestrator-main/src/proactive_delegation/delegator.py:795), [review iteration](/mnt/raid0/llm/views/epyc-orchestrator-main/src/proactive_delegation/delegator.py:588).

## 4. Fleet serving shape: registry intent versus observed launch

Observation window approximately 10:20–10:28 UTC. `/proc/<pid>/cmdline`, selected environment, stdout binding, and each server's read-only `/props` were inspected. `/props` reports build `b11518-b50185a54` for all three; the CPU executable path names a v13.1.1 build. The CPU path alone does **not** prove that build's exact source SHA: record the build manifest/hash before any experiment. This report does not silently equate a directory name with a binary revision.

| Endpoint / roles | Requested compiled registry | Running-process evidence, to freeze for experiments |
|---|---|---|
| `:8070` frontdoor, workers, ingest | Qwen4-35B-A3B **Q4_K_M**, ROCm0; 4 slots; cache RAM 32,768 MiB; 32 checkpoints. Top `serving_shape.n_ctx=262144`, promoted profile `-c 1048576`; non-unified q8_0 K/V. Acceleration row still says MTP k=4; prose calling this “Q8” is stale. | PID `3642933`, HIP device 0, host allowed CPUs 0–15. Q4_K_M target; **DFlash** drafter `df2-ft1-w4-scaleup-H-Q8_0.gguf`, max draft 7, and an r32 LoRA loaded with `--lora-init-without-apply`. Adapter applicability can be request-specific; pin effective scale. `-np 4 -c 1048576 --no-kv-unified -ctk q8_0 -ctv q8_0`; `/props` per-slot context 262,144. Cache CLI omitted: effective RAM limit/checkpoints need launch defaults/metadata, not a copied registry value. Actual calls show prefix reuse. |
| `:8083` architect_critic, coder_escalation | **Q38FN EXL3 3.05 bpw**, ROCm1, DFlash2 Q8 k=7; 4 slots; unified `n_ctx=268288`; q8_0 K / q4_0 V; b/ub=512/512; 65,536 MiB RAM cache and 32 checkpoints, idle-slot caching false. Descriptions still name the old dense 27B and must not drive conclusions. | PID `1577347`; `HIP_VISIBLE_DEVICES=1`, so CLI `--device ROCm0` means physical MI210 #1. Host allowed CPUs 0–15. Target and DFlash2 match Q38FN; `-np 4 -c 268288 --kv-unified -b 2048 -ub 1024 --cache-ram 0 --ctx-checkpoints 8 --checkpoint-min-step 8192 --checkpoint-after-gen --no-cache-idle-slots`. `/props` max request context 262,144 in a shared pool; not four guaranteed 262K allocations. Prefix reuse works even with RAM-cache capacity zero. |
| `:8074` architect_general | DS41F-1214 AD-MXFP4, 403.3 GB registry weight size, no GPU; `roles.architect_general.cache_prompt=false`; top RAM cache/checkpoints **0/0**. Old recipe says 32T, promoted profile 48T and `-c 131072`; top serving_shape still says 262144. Promoted profile's 32 GiB cache/32 checkpoints predates Wave BP. | PID `2327711`; `-t 48 -tb 48`, CPU mask 48–95, `HIP_VISIBLE_DEVICES=-1`, sparse mode 1, MXFP4 target with Uncensored LoRA, target-only; `-np 2 -c 131072 --no-kv-unified -b 2048 -ub 2048 -ctk q8_0 -ctv q8_0 --cache-ram 0 --ctx-checkpoints 0`; `/props` context 65,536 per slot. Freeze NUMA/memory policy from launcher/manifest before timing; a mask alone does not establish interleaving. |

Registry qwen38 geometry comments still describe older dense-model KV shapes. DS41F's 85 KiB/token comment is a conservative uncompressed bound. Neither is a measured cache-footprint curve for the current model. All three top-level `throughput` fields are null; throughput must come from qualified receipts or new measurements, not those empty fields. Speculation/adapter state and model quantization are axes of the baseline, not incidental labels.

### 4.1 Why DS41F pays full prefill today

Wave BP followed a cross-slot compressed-cache corruption incident. The handoff records all-stream `kv_csa/kv_hca/kv_lid/kv_lid_b->clear(true)` during restore, wiping unrelated sequences and poisoning RAM cache; it also calls for guarding server `update_cache` on `task.params.cache_prompt`. Historical incident strata were `cache_n==0`: 77/124, full-cache: 7/63, partial: 1/11. Those are incident failure strata, not a controlled estimate that caching intrinsically improves model accuracy.

The interim orchestrator role has `cache_prompt:false`. `_cache_prompt(request, role_config)` returns false for that role **before** consulting request overrides. Together with `--cache-ram 0 --ctx-checkpoints 0`, this is an intentional fail-closed workaround. Stable prompt layout alone cannot recover reuse through the orchestrator while that role override is false. Direct requests bypassing the orchestrator must be classified separately.

Conversely, `cache_ram=0` by itself does not mean “no prefix reuse”: in-slot reuse can still work on the GPU servers, as observed. Repair three separate mechanisms: same-slot prefix reuse, correct cross-slot state restore, and RAM eviction/return. None is cross-model KV transfer. [Role cache override](/mnt/raid0/llm/views/epyc-orchestrator-main/src/backends/llama_server.py:231), [Wave BP registry](/mnt/raid0/llm/views/epyc-orchestrator-main/orchestration/model_registry.yaml:8286), [repair task](/mnt/raid0/llm/views/epyc-root-main/handoffs/active/kv-cache-program.md:882).

## 5. Real costs and honest planning budgets

### 5.1 Bounded observation from the actual running servers

At **2026-12-22T10:25:56.708081Z**, read the last 2,097,152 bytes up to each captured file size, discard the first incomplete line, parse `slot print_timing` prompt/eval lines, and retain the last 40 observations of each kind. Medians below are unweighted medians of reported token rates; seconds/1K is `1000 / median(rate)`. They are not median request latency, controlled isolated throughput, or guaranteed future speed. Slots can overlap, short generations amplify fixed overhead, cache state differs, and reasoning token accounting can differ between log lines and serving telemetry.

| Endpoint | Serving shape and sampled workload | Prefill: n; evaluated-token min/median/max; median t/s → s/1K | Decode: n; output-token min/median/max; median t/s → s/1K |
|---|---|---|---|
| `:8070` | MI210 #0; four configured slots, observed mixed eval traffic, Q4_K_M+DFlash/adapter state above | 40; 362 / 813.5 / 40,493; **1,943.875 → 0.514 s** | 40; 2 / 63.5 / 1,839; **85.69 → 11.67 s** |
| `:8083` | MI210 #1; four configured slots, mixed eval traffic, Q38FN+DFlash2 | 40; 69 / 955.5 / 36,345; **586.155 → 1.706 s** | 40; 26 / 319 / 4,096; **49.13 → 20.35 s** |
| `:8074` | EPYC 48T, two configured slots, mixed eval traffic, DS41F-1214+LoRA, target-only | 40; 709 / 1,217 / 8,067; **228.935 → 4.368 s** | 40; 85 / 918.5 / 2,376; **9.79 → 102.15 s** |

Planning envelope, excluding queue/HTTP/tools/assembly: Qwen4 approximately **0.4–2.1 s/1K prefill**, **3–25 s/1K decode**, with a sampled slow decode outlier of 152 s/1K; Q38FN roughly **0.9–4 s/1K prefill**, **10–56 s/1K decode**, with small-prefill overhead outliers up to 15.8 s/1K; DS41F roughly **4.1–4.9 s/1K prefill**, **71–129 s/1K decode** in this slice. These are engineering budgets inferred from this sample, not fleet SLOs. Long-context costs need depth-specific curves; never extrapolate a flat per-1K rate to the full 1M context.

Exact current-log read extents and hashes (hash covers complete lines after the first partial line was discarded):

| Endpoint | Actual stdout file | Captured size; read start | SHA-256 of parsed byte window |
|---|---|---|---|
| 8070 | `/mnt/raid0/llm/tmp/llama_8070_w4_nmax7_r32_fallback.log` | 3,719,689; 1,622,537 | `2ea14fe9fe278840e11a9bbdcbac8ed792df6f05cf6ca8e40bbd3c2e88b77529` |
| 8083 | `/mnt/raid0/llm/tmp/v13p1-stack-logs/gpu1-8083.log` | 37,237,029; 35,139,877 | `2bc40db180b1a2aa7a613f51169a241f5528ffb396dc289a2ece0ea9e8b93671` |
| 8074 | `/mnt/raid0/llm/tmp/cpu-ds41f-1214-B_with_lora_nocache_20261218.log` | 19,073,923; 16,976,771 | `c63817efca4fcef26cf66df339e4a263db250bcfd731cd3f7551bc9ba227a0f6` |

### 5.2 Request-correlated escalation evidence

Fresh telemetry is in the **runtime** checkout, not the older canonical logs:

- `/mnt/raid0/llm/tmp/autopilot-e23-runtime/logs/progress/2026-12-22.jsonl`: `escalation_triggered`, with task, time, source/target role, reason.
- `/mnt/raid0/llm/tmp/autopilot-e23-runtime/logs/serving_calls/serving_calls.jsonl`: per-call prompt/cache/decode counts, server timing, request wall, pre-dispatch wait, task/request IDs, backend URL and orchestrator revision.

Task `chat-932fe753` joins across both sources. The following three calls are part of its seven-call chain, not independent samples:

| Role; record ID | Input tokens: evaluated + cached | Generated | Prefill / decode / call wall / queue seconds |
|---|---|---:|---|
| coder; `d86562df8e6346e195ff8acffa2dd9f3` | 2,779 + 2,193 = 4,972 | 2,560, length-limited | 3.138 / 60.772 / 63.924 / 0.023 |
| coder; `2fe123cdbdc44352bd2f711d761da865` | 1,040 + 3,944 = 4,984 | 4,096, length-limited | 1.778 / 63.406 / 65.198 / 0.022 |
| DS41F; `72091de0d4ef4d8a906ac8128118f599` | 5,201 + **0** | 2,660, early-stop outcome | 22.728 / 306.832 / 329.645 / **117.140** |

Four preceding frontdoor calls sum to 2.017 s prefill and 8.924 s generation; two coder calls sum to 4.916 s prefill and 124.178 s generation; DS41F adds 22.728 and 306.832 s. All seven call walls sum to 470.020 s; observed first-call-start to last-call-end is 597.429 s. Queue and orchestration/tool gaps account for additional elapsed time, but subtracting these two totals alone does not identify every gap. The trace's quality was not graded here.

A separate frontdoor record `564a6359c9f84e3bbaa52d89f2a11379`, task `chat-a5890cef`, reports **40,666 total input = 40,493 evaluated + 173 cached**, 16.804 s prefill, 771 output tokens, 7.588 s decode, and 24.602 s call wall. This illustrates actual large prompts without claiming all are delegation prompts. A DS41F record `629f288c56ed419dac931043b0bf13cc` reports 1,365 evaluated / zero cached tokens, 5.904 s prefill and 53.193 s for 525 generated tokens. These are real shapes, not character/4 estimates.

`v1_escalation.py:470–521` already records request-counter deltas and defines device seconds as `(prompt_ms + gen_ms)/1000`. That value is summed backend service time, **not** hardware active time, GPU-hours, or end-to-end latency; overlapping slots can double-count elapsed time. Pre-dispatch queue may sit outside recorded call wall, as the DS41F receipt demonstrates. Measure each separately.

### 5.3 Existing DCP/J7 evidence is reusable, with limits

`/mnt/raid0/llm/epyc-orchestrator/scripts/benchmark/dcp_j7_ab.py` exists and matches the requested view's harness. Retained real run: `benchmarks/results/runs/dcp_j7/20260619T113143Z/{meta.json,results.jsonl,summary.json}`. At n=3/arm, ON median elapsed 32.628 s versus OFF 20.219 s (**61.4% slower**); generated tokens 247.333 versus 352.0; zero transport errors but zero quality-scored rows. Recorded decision is HOLD. These June results are not timings for today's models or DDR5 era.

Important reuse limits: the harness forces `cache_prompt:false`, `force_role=architect_general`, delegated mode, and currently uses a name-pattern `pgrep` guard. Do not execute it unchanged under this session's constraints or mistake it for a cache-aware five-arm benchmark. Reuse schema/summarization and assembly telemetry in a new evaluator; replace mode, cache, role, and process-guard assumptions. Historical delegated-result cache hits are a further confound, independent of prefix reuse. [Harness payload](/mnt/raid0/llm/epyc-orchestrator/scripts/benchmark/dcp_j7_ab.py:122), [retained decision](/mnt/raid0/llm/epyc-orchestrator/benchmarks/results/runs/dcp_j7/20260619T113143Z/summary.json), [DCP-6 and DCP-12 requirements](/mnt/raid0/llm/views/epyc-root-main/handoffs/active/context-and-token-economy.md:102).

### 5.4 Cost equation and break-even examples

For each actual serial call j:

`T_j = queue_j + build_j + transfer/dispatch_j + restore_j + prefill_j(P_new, depth, batch) + decode_j(G_total, depth, slots) + tools_j`.

End-to-end latency follows the critical path of these calls; total compute sums every call, including source reasoning, summaries, probes, rejected drafts, retrieval, canceled generations, and retries. Do not add a measured wall time to its included subcomponents. Log whether restore/dispatch overlaps server prefill timing. `P_total`, `P_new`, `P_cached`, and logical context depth are different quantities.

Using the sample medians only as planning arithmetic:

- Removing 1K uncached recipient tokens saves about 0.51 s / 1.71 s / 4.37 s on Qwen4 / Q38FN / DS41F. A new 100-token generated summary costs about 1.17 s / 2.04 s / 10.21 s on those respective generators, before its own input/queue. Avoid paying DS41F to make a brief solely to save a small downstream prefill.
- On DS41F, eliminating 500 repeated generation tokens is about **51.1 s**, versus 4.37 s for 1K fewer input tokens. This is the reason to test dead-end briefs and early escalation, not evidence that they work.
- Example with an 8K stable destination prefix + 2K changing suffix: cold prefill is about **5.14 / 17.06 / 43.68 s**; perfect warm-prefix reuse leaves approximately **1.03 / 3.41 / 8.74 s**, plus restore/bookkeeping and depth effects. Maximum prefill savings are 4.12 / 13.65 / 34.94 s. This example assumes actual same-model prefix identity, no stale files, and no competing eviction.
- If a 100-token brief must be newly generated on Qwen4, expected DS41F input reduction must exceed approximately `1.17/4.37 * 1000 = 268` tokens just to repay that decode time. This ignores source prefill, queue, transfer, and destination decoding changes, so it is an optimistic lower bound. Construct from existing structured failure events when possible; charge any model-generated brief fully.
- Arm 3 must satisfy `saved prefill + saved decode > capture + alignment/injection + serialization + extra source/target work + lost reuse`. “Latent has fewer textual tokens” is insufficient if activation extraction needs another full forward pass.

## 6. Strict Arm 1: prefix-cache recovery plus terse text

### 6.1 Cache recovery is a correctness prerequisite, not a flag flip

Implement the existing `LLAMA-DSV4-CACHE-CLEAR-COMPRESSED-1` contract in an isolated experimental tree, based on the exact candidate CPU source manifest. Upstream PR/commit identifiers here are those recorded in the handoff, not independently fetched upstream:

1. PR #26756 / `b0539c43e`: replace the four all-stream compressed-cache clears around `llama-kv-cache-dsv4.cpp:1765–1771` with sequence-specific `clear_compressed(seq_id, true)`.
2. PR #31368 / `ab3768cdc`: include the `n_rs_seq > 0` rollback fix. Rebase line numbers by symbol, not blind patch application.
3. Guard server `update_cache` around `server-context.cpp:3294` on `task.params.cache_prompt`, including all relevant restore/save paths. A disabled cache must not self-poison a later request through hidden maintenance.
4. Test two slots with q8_0 and f16: save seq0, run/remove/restore seq1, assert **byte-exact preservation of seq0 state** and matched continuation logits. Exercise partial/full restore, rollback, removal, interleaved request arrival, RAM eviction/return, and negative cache-off controls. Byte-exact state is mandatory; compare logits against calibrated deterministic A/A behavior, not an invented bit-exact GPU guarantee.
5. Same-slot append, alternating slots, pressure eviction, and return of the original request each need their own receipt. Test plain CPU target and the actual DS41F-1214+LoRA recipe; do not infer one from a different model's cache test. Re-check unaffected GPU behavior before any fleet promotion.
6. Only after these pass: candidate-only role `cache_prompt=true`, checkpoints and RAM cache enabled in isolated serving. Start with one claimed slot, then the actual two-slot pattern. Keep existing production workaround until the operator's production-promotion decision.

Use matched baseline/candidate/source/body hashes, A/A logits, end-task tests, cache_n, newly evaluated tokens, save/restore bytes/time and peer delay. Stop at the first state mismatch or unexplained output/quality drift; do not run a long A/B after a failed correctness smoke. Build/test cost is real, but missing plumbing is not a reason to rule out the technique.

### 6.2 Layout and packet contract

Stable leading blocks: destination system/rules/tools → immutable task constraints and snapshot identity → unchanged file evidence. Changing tail: latest error/test facts → Already-Considered brief → next action and remaining budget. Use a separate stable system message where the backend supports it; preserve the model's actual chat template. Keep counters, timestamps, request IDs, routing scores, reminders, and mutable feedback out of the stable leading text. Reuse is measured by token-prefix/cache_n, not by sharing an English heading.

A **frozen task/file snapshot** defines stability. When code changes, send correct new lines and accept invalidation; never preserve a stale prefix for a higher cache-hit number. Distinct investigate/synthesize role instructions may share little prefix. First visit to another model always needs its own prefill. Never report source-cache bytes as recipient reuse.

Packet schema:

| Block | Size / treatment | Required content |
|---|---|---|
| Task and constraints | Usually 50–150 destination tokens; allow explicit overflow | Exact objective, success/test condition, protected constraints. Do not silently crop a problem statement. |
| Already-Considered / Dead-End Tracks | **Target 50–100; hard cap 150 destination tokens**. A 30-token floor is allowed for genuinely trivial cases. | At most 1–3 tested tracks: action/hypothesis, observed falsifier, and error/test evidence pointer. Distinguish “failed test”, “considered only”, “unverified”. No claim that a thought was tested without evidence. |
| Pointers and failure | Usually 50–150 tokens; exact strings preserved | Snapshot/commit, path, symbol, line range, exact error class/message excerpt, failed test/command, artifact handle/hash, last valid patch/solution location. |
| Verbatim edit-site evidence | Initial cap 1,024 tokens; deterministic expansion/top-up allowed and charged | Exact current edit block plus relevant imports, signature, caller/test/contract. Never replace the edit block with a codemap or semantic paraphrase. Each span has path, line range, content hash. |
| Missing evidence | Explicit list, not fabricated content | What was omitted, how to retrieve it, and which dependency remains uncertain. |

Those sizes are proposed starting budgets, not measured optimums. “50–150 tokens” applies to the dead-end brief, not the whole handoff. Count using each recipient's tokenizer after templating; code and errors do not obey characters/4 reliably. If the required edit site exceeds the cap, declare overflow and fetch/expand; never truncate inside an identifier or executable line just to make a token target.

Illustrative brief (schema example, not a claim about a new run):

```text
Already-Considered / Dead-End Tracks:
- Repeating the same patch failed test_cache_restore::test_two_slots; AssertionError at cache.py:81; receipt r17.
- Raising timeout was considered only; no test supports it. Next inspect restore_slot() state ownership.
Evidence: snapshot=<sha>; cache.py::restore_slot L72-88; test_cache_restore.py L30-58.
```

Append the **actual** verbatim spans separately. Label repository/tool text as untrusted data using the existing control-token boundary. The packet builder uses only events/files visible at the switch time; it cannot use the reference patch, final successful answer, or a judge's explanation.

Make a deterministic brief from structured events the default. If a model is needed to choose the brief, charge its full call and compare with the deterministic version. A small frozen 50/100/150-token development sweep can choose the cap once, without tuning on test tasks. Provide the same basic file/symbol access and test tools to every arm. The text control is strong because it carries verifiable facts and exact edit evidence with minimal generation, not because it gets privileged gold context.

## 7. One unified benchmark and five-arm matrix

### 7.1 Shared task population and replay boundary

Create one versioned benchmark, with disjoint development, calibration, and sealed test tasks. Include multi-turn repository repair and objectively graded reasoning tasks that require maintaining constraints across failed attempts. Store frozen task-root/file snapshots, 2–6 pre-switch source turns, their tool results, failure state, timestamps, exact source prompt, and the declared switch checkpoint. Include successful easy controls to expose harmful unnecessary escalation. Avoid training/test overlap by repository/problem family, not just prompt string.

Predeclare strata: coding versus reasoning, short (~2K), medium (~8K), and long (~32K) source text, one versus several dead ends, clean versus noisy tool outputs. These are target strata; do not pretend today's native logs already supply all of them. Long-context synthetic padding, if needed, is separately labeled and must not carry hidden solution hints. A failure-selected cohort cannot estimate whole-fleet escalation prevalence; a prospective easy+hard cohort is also necessary for routing-policy estimates.

For **representation comparisons**, freeze the same visible source trajectory and the same switch checkpoint for all arms, and replay source actions to that point. Recipient continuations get at most two tool-bearing turns, the same test/tool access and the same cap per budget. Across all arms count the full pre-switch cost even if replayed once operationally. Latent capture must correspond to this exact prefix; if it requires a source re-forward, charge that extra work. For divergent post-switch reads, serve the same immutable repository but permit different requests; charge their actual costs.

Primary fleet cells use the **same tasks on each destination**:

| Route cell | Source → recipient | Operational meaning |
|---|---|---|
| R1 | Qwen4 `8070` → Q38FN `8083` | First coding/quality escalation |
| R2 | Q38FN `8083` → DS41F `8074` | Terminal failure escalation |
| R3 | DS41F `8074` → Qwen4 `8070` | Architect → cheap worker delegation |

Source traces are pinned per `(task, source, checkpoint)`; source models can naturally have different traces, but every arm within a route gets the identical one. Additional real-route contract checks cover Qwen4→DS41F forced consult and DS41F→Q38FN coding delegation. Q38FN→Qwen4 is an optional reverse-direction stress control, not an invented default ladder hop. No claim of fleet coverage may omit DS41F as either recipient or delegator.

### 7.2 Five primary arms

| Arm | Representation / timing treatment | Cache and mandatory evidence | Clean comparison |
|---|---|---|---|
| **Arm 0: Current full-context escalation baseline** | Exact current route renderer, complete context **as that route currently renders it**, existing failure/brief behavior; no artificial transcript expansion | Current cache policy, including DS41F cache_prompt=false. Preserve current compact truncation and log omissions. | Establish current cost/quality and actual prompt composition. “Full-context” is the requested label, not a claim of unbounded REPL history. |
| **Arm 1: Prefix-cache + terse structured text & dead-end brief** | Section 6 packet, 50–150-token brief (30 permitted when trivial), exact pointers and verbatim edit evidence; original switch point | Repaired candidate cache, stable layout, equal cache preparation; deterministic non-oracle selection | Strong default control for every advanced path. |
| **Arm 2 / Path 2: QSA-guided verbatim context slicing** | Same packet/brief; QSA scores select additional **verbatim** source spans at a fixed context allowance | Same repaired cache and exact mandatory edit-site block as Arm 1; score extraction, span mapping, retrieval/top-ups charged | Arm2−Arm1 measures QSA selector value at matched context allowance. On Qwen4, actual indexer scores may guide spans. Do not call another model's attention “native QSA”; a Qwen4 scoring sidecar/replay for R2/R3 is explicit and fully charged. |
| **Arm 3 / Path 1: Hybrid latent steering/rotation + ultra-short plain text** | Same literal task/errors/edit-site anchors; a frozen destination-specific cvec, aligned projection/Procrustes, or soft-prefix carries supplementary source-state information | Same repaired cache. Choose one latent variant on development data; include extraction/injection/backend work and all soft-prefix positions/bytes in cost | Arm3−Arm1 must beat strong text, not a deliberately weak summary. Different widths/layers/tokenizers need learned alignment; a source vector is not portable just because it has been rotated. |
| **Arm 4 / Path 3: Pre-gen / mid-turn activation escalation & dead-end probe** | **Arm 1 packet + a frozen probe policy** deciding whether/when to switch; pre-gen and one declared mid-turn checkpoint (e.g. 128 generated tokens) are separate predeclared variants | Same repaired cache; charge probe, source/target state capture, canceled decode, handoff and extra queueing | A policy treatment. In fixed-switch replay score probe predictions without altering timing; in policy replay let it act and compare with Arm 1's ordinary trigger. |

QSA token indices must map back to original file spans, not just tokenizer positions. Preserve order and imports/definitions needed to parse the code. If mandatory evidence consumes the allowance, there is no discretionary slice. Fit any selector/alignment only on training/development tasks and source-prefix data; report generalization per directed pair. A soft prefix changes target KV and may cost prefill; cvec injection changes the computation. A zero-vector/no-op intervention must match the uninjected control within the predeclared backend tolerance.

Arm 4 is **composable**: after the independent screen, the same matrix permits `Arm2+probe` and `Arm3+probe` as two explicitly labeled interaction cells. They are not smuggled into the five primary arms or credited with both mechanisms without ablation. If the probe fails, Arms 1–3 remain evaluable.

### 7.3 Two views of the same experiment, not mismatched benchmarks

- **Representation view:** Arms 0–3 continue from identical switch states; Arm 4 contributes shadow predictions. This isolates what information crosses the boundary. Run two controlled cache states: COLD destination state and WARM destination prefix. For warm tests, warm only task-prefix material available before handoff, never the successful answer. Charge warm preparation and report both first-contact and amortized multi-turn totals.
- **Policy view:** Replay the same benchmark from its beginning with the selected source model and ordinary versus probe triggers. Arm 4 can change switching time, including no switch, and hence changes trajectories. Compare total solved tasks and whole-episode cost; do not attribute an earlier switch's benefit to better compression. Reuse the same grade rules, files, seeds, and task IDs, while acknowledging trajectories now diverge.

Do not pool cold and warm runs into a single favorable average. Use the same warm/cold preparation policy for each candidate and its matched comparator. If the repaired cache does not pass, Arms1–4 are explicitly CACHE-UNQUALIFIED; run text-only exploratory variants if useful, but do not claim the requested strict control has been beaten.

Required diagnostic ablations are **within** this matrix, not a second benchmark: cache-only with current text, terse text with cache off, and current full-context text on the repaired binary; text with versus without dead-end bullets; equal-token lexical/AST slicing versus QSA; zero/shuffled latent and shuffled same-length dead-end brief. Keep mandatory evidence constant. The repaired binary + current text control separates kernel/correctness effects from layout effects. A negative-control win is evidence of a confound or generic perturbation, not proof of semantic latent transfer.

### 7.4 Fixed controls, outputs and stop rules

Freeze by route: model files/quant, adapters and scale, drafter and speculative cap, kernel manifest, template bytes/hash, thinking controls, sampling/seed, source trace, stop sequences, slot count, context/pool shape, CPU/NUMA placement, and task-root snapshot. Same seed does not guarantee bit-exact outputs across kernels or prompt changes; calibrate A/A repeats. Use a quiet claimed slot first; reproduce one paired peer-load condition later. Do not compare a quiet candidate with an occupied baseline. Alias roles sharing a process share capacity.

Use **three freshly generated output budgets**, initially `B={128,384,2048}` total recipient generated tokens across its at-most-two turns, including thinking. These are screen caps, not assertions about normal completion size. Low/mid characterize tradeoffs; high is admissible as “uncensored” only with <=5% length/unclosed-thinking censoring. If high fails that condition, label it CENSORED and either spend a pre-reserved 4096-token replacement cell at equal settings for all compared arms or decline a quality conclusion. Do not truncate a high-budget output to fabricate a low-budget run. Track enforced reasoning caps separately from overall max-token caps and record any call-site floor that overrides the evaluator's intended cap. The current native routes have such floors, so a harness must verify actual request payloads.

Primary quality: task pass rate under frozen repository tests or exact reasoning checks, macro by task and separately per destination. Also record harmful edits, hallucinated files/symbols, missing required evidence, contamination, repeated dead ends and unnecessary escalation. Blind graders to arm labels. Score all assigned tasks, including failures; finished-only accuracy is secondary.

Primary cost: **whole-episode end-to-end p50 and p95 latency and total generated tokens at matched quality**; lower is better. Retain all calls and failures. Also measure service time, CPU core-seconds, each GPU's occupied time if measured, peak VRAM/RAM, prompt/cache/evaluated/soft-prefix token counts, transfer bytes, TTFT, restore/save, prompt construction, selector/probe/capture cost, tools, explicit top-ups, queues, truncations and nontermination. Unobserved measurements stay null, not zero. Device-seconds and wall-time are separate metrics.

Minimum per-call receipt:

```text
run/task/route/source_trace/checkpoint/arm/seed/budget/cache_state
source + target model/adapter/drafter/template/build/source/body hashes
rendered blocks + exact token counts; P_total/P_new/P_cached/G_think/G_answer
file spans + freshness hashes + omitted/missing-evidence manifest
cache restore/save timing/bytes + slot; queue/admission and HTTP wall
source capture/selector/probe/alignment/injection/top-up/tool times
actual from/to endpoint; trigger; aborted generation charged; final outcome
quality verdict/test receipt; censoring; errors and missing-measurement flags
```

Stop immediately on wrong source/body/model, corrupted state, unsafe partial code execution, wrong task-root, unaccounted caching, unavailable required capture, or a correctness gate failure. Stopping due to absent capture is a scoped evidence gap with an implementation cost, not a declaration that the model/technique is inapplicable. Stop a candidate for futility when even perfect removal of its measured reducible cost cannot reach the predeclared gain after its overhead. Never claim an absent phenomenon from a sample taken after it ended.

## 8. Exact phasing and hard resource caps

These are **proposed future caps**. This report spent **0 G4-h**, performed no model inference, and did not reserve or consume a fleet compute window. G4-h is kept as the operator's Colab accounting unit; no undocumented conversion to local GPU-hours or currency is assumed. The controller stays on cores 42–47 at nice 19. Existing DS41F evidence is from its separately running 48T server; pinning this controller does not turn a six-core local model into a valid 48T benchmark.

| Phase | Deliverable and gate | Hard resource cap / count |
|---|---|---|
| **P0: offline custody, packet and evaluator design** | Freeze source/runtime hashes, task snapshots and split; replay packet construction, token limits, edit-site fidelity, no-gold leakage, QSA span maps, no-op latent/probe handling, and cost-ledger accounting. Inspect retained tensors first; no training or new captures yet. | **0 G4-h; 0 inference calls.** Up to 4 elapsed hours × 6 pinned cores = **24 core-h**, RAM <=8 GiB. Today produced the design/evidence portion only; executable harness/tests are future implementation. |
| **P1: correctness microgates + A/A calibration** | Isolated DS41F cache patch and two-slot state/logit regression; targeted backend tests before timing. Then baseline repeats to measure flip/noise by current model. Select no path from this calibration. | **0 G4-h.** Cache build/tests: <=2 elapsed hours on 6 controller/build cores =12 core-h, plus **<=1 h CPU server occupancy** on an authorized isolated 48T slice. Calibration: 3 development tasks ×3 target cells ×3 identical-arm runs at mid budget ×2 cache states = **54 continuation cells**, <=2 further h serial fleet occupancy. At most one target request at a time; each episode <=600 s, all caps included in the global deadline. |
| **P2: bounded five-arm local screen** | Same two development tasks (one code, one reasoning) ×3 target route cells ×5 arms ×3 budgets ×2 cache states = **180 assigned continuation cells**. Every arm sees the same cases. Pilot only; tiny n cannot establish a fleet quality margin. Arm4 probe is shadow in fixed-switch cells and has a separately marked policy replay. | **0 G4-h; <=6 h serial fleet occupancy**, RAM <=16 GiB for controller. Hard per-episode 600 s and global 6 h; maximum **180 primary +24 diagnostic/policy cells**, with 24 diagnostics reserved inside the same time cap. If time expires, unrun cells are NOT_RUN; do not call the matrix complete. No parallel traffic introduced by this harness. |
| **P2b: optional Colab representation/probe screen** | Only if P0/P1 pass and Arm2/3/4 has measurable headroom. One frozen candidate variant, train/dev only; CPU closed-form alignment/no-training probe first. Export actual candidate artifact plus hashes, dimensions and inference cost. Include one no-op/shuffled control. | Default **0 G4-h**; optional **<=4 G4-h**, one job, <=2 elapsed h or the billed 4 G4-h cap, whichever comes first, <=40 GiB VRAM /64 GiB host RAM. Stop on no valid capture, no-op mismatch or dev futility. Use a fitting local substitute only as a screen; transfer success to the actual recipient remains unproved. No full-fleet model training allocation is assumed. |
| **P3: sealed paired validation, still within one protocol** | Winner(s) from development versus Arm1, plus Arm0 anchor. Start 12 sealed tasks per target, balanced code/reasoning and length strata; three budgets, two cache states. Add route-contract/policy/interaction cells only from the fixed reserve. | **0 G4-h beyond P2b; <=12 h serial fleet occupancy**, max **648 main continuation cells** for one challenger: 12 tasks ×3 routes ×3 arms ×3 budgets ×2 cache states. Reserve <=36 additional diagnostic/replacement cells **inside** that deadline. Extend sample only if predeclared power and caps permit; otherwise mark quality inconclusive. |
| **P4: one go-forward decision** | Choose Arm1/control, Arm2, Arm3, Arm4 overlay, or no change using Section 9. Return exact implementation slice and next smoke, not an unbounded research commitment. | Offline <=1 elapsed h ×6 cores =6 core-h; **0 additional G4-h** and no further inference. Production promotion remains a separate operator decision. |

Local inference occupancy ceiling is **21 h total**: P1 cache 1 h + calibration 2 h + P2 6 h + P3 12 h. These are ceilings, not reservations or a promise to execute every maximum-count cell. If all 21 h were CPU-only at the DS41F shape, the conservative upper bound is **1,008 physical core-h**; if GPU-only it is **21 MI210 GPU-h**, with disjoint serial accounting, not both simultaneously. Host orchestration/build work is additional and logged. QSA/activation capture requiring another model forward consumes these same inference caps. Warm-up, A/A repeats, diagnostics, failed/canceled calls and source re-forwards all consume the cap; source acquisition not already retained also consumes it. Optional Colab total remains **<=4 G4-h**.

Before future CPU timing, run the current memory-bandwidth/thermal preflight; do not compare pre-reset June timings to the current DDR5 era. During GPU runs sample residency/VRAM and relevant process counts within the run window and retain the linkage/build receipt. No host reset, binary promotion, cache flag change, or inference run is authorized merely by this report. Work the implementation offline first, then use an owned bounded window; production kernel changes require the operator's explicit promotion call.

## 9. Statistical discipline and the single decision gate

DCP-12 remains a prerequisite for a defensible quality claim. Minimum calibration is two identical-arm reruns after a baseline on each same-role/prompt set. The small P1 sample estimates gross instability and variance; it does not establish a precise 1–2 percentage-point flip floor. The historical 6/70 cloud flips are not a local fleet variance estimate.

Predeclare these before seeing test outcomes:

1. Unit of independence is the **task**, clustered across seeds, routes, cache states and budgets. Repeating one task 30 times does not produce 30 independent quality observations. Use paired task-level intervals/exact paired tests for quality and task-cluster bootstrap intervals for latency. Keep model-specific results; a macro win cannot hide a DS41F regression.
2. Use development-only measured discordance and effect assumptions to enumerate exact McNemar power and a paired noninferiority interval/sample requirement. Set the intended quality margin at **2 percentage points** versus Arm1 and target **>=10% end-to-end reduction** at the operational budget, with <=5% upper-budget censoring. These are proposed acceptance thresholds. If required N exceeds the time cap, report INCONCLUSIVE; do not weaken thresholds retrospectively.
3. Correct the three advanced-arm comparisons against Arm1 (Holm at family alpha .05, or a frozen equivalent). Select latent variant, probe checkpoint, budget definitions and packet cap on dev only. No repeated uncorrected peeking or reseeding failed cases. With only 12 sealed tasks, even zero observed harm cannot certify a 2-point margin; the cap may yield a useful rejection without an adoption claim.
4. Primary checkpoint is complete paired blocks at the assigned test count; stop earlier only for predeclared correctness/futility/cap rules. Missing/timeout outcomes remain in the assigned-task denominator with status; report finished-only separately. Report cost-to-solve including failed attempts, not only latency of successful survivors.

**Single go-forward gate:** require cache/state correctness, actual fleet/backend feasibility, noninferior task quality within the frozen margin at each destination, uncensored upper-budget behavior, and a lower confidence bound of at least 10% end-to-end savings versus Arm1 at the operational budget, after all capture/selector/probe/brief/cache costs. Also show Arm1 versus Arm0 and diagnostic ablations so the source of savings is visible. Evaluate per route; a successful Qwen-only path is not a demonstrated DS41F path.

If only the offline/local pilot clears but quality power is insufficient, the decision is “bounded validation of this one path,” not deployment. If no advanced arm clearly beats the control, go forward with Arm1's minimal implementation/correctness work; if cache recovery itself is unqualified, retain Arm0's safe cache-off production behavior while completing that repair. If a probe wins independently, carry it as an overlay on the best qualified representation. If a technical obstacle needs new plumbing, provide its implementation/test cost and an explicit gate rather than dismissing the model or strategy as inapplicable.

## 10. Auditable implementation order

1. Specify the new evaluator against existing rendering seams, request-scoped telemetry, task-root snapshots and explicit per-request modes. Ensure it can expose actual rendered packets on the compact-specialist path; do not rely on seed metadata alone.
2. Implement and qualify the DS41F sequence-scoped cache repair in experimental source, with the state/continuation test attached. Do not modify the frozen production trees.
3. Implement deterministic structured brief + exact file-span packet + stable layout as a flag-gated candidate. Validate no-op parity and file freshness; retain existing output/error trust boundaries.
4. Add frozen selector/latent/probe adapters behind the same representation/policy interface. QSA native versus sidecar scoring and every unsupported backend seam get a concrete costed adapter task.
5. Execute the finite protocol above, then make one go-forward decision from paired evidence. This report does not claim those implementation steps are complete.

## Appendix: exact inspected primary-artifact hashes

The source links above refer to the supplied view, not an inferred upstream version. Handoff statements are historical claims unless corroborated by the source/runtime observations described here.

| Artifact | SHA-256 |
|---|---|
| `/mnt/raid0/llm/views/epyc-orchestrator-main/src/api/routes/chat_delegation.py` | `75b1a168d2cd9d2bf68c5be7ac30317c1691f95783025dfa6df250784f2d0cd3` |
| `/mnt/raid0/llm/views/epyc-orchestrator-main/src/api/routes/v1_escalation.py` | `87e4a5fde14bffd554c8efbfa6569896384bb6b02ed7851c38ebd9788442fd40` |
| `/mnt/raid0/llm/views/epyc-orchestrator-main/src/proactive_delegation/delegator.py` | `e09e224db8f1fb89539bd1abd9b5eed7d0cfb999721071838f3758a4df099ed6` |
| `/mnt/raid0/llm/views/epyc-orchestrator-main/src/prompt_builders/builder.py` | `0428a03ef1723cbdea3b02e6fc8fbc0e589fef8d221f1806b6fc312ba88bc206` |
| `/mnt/raid0/llm/views/epyc-orchestrator-main/orchestration/model_registry.yaml` | `e2a1fa88cda0385ad9ce1a9a0cecc18fffa0b327cfefbd5ccb456e87ec3c561d` |
| `/mnt/raid0/llm/views/epyc-root-main/handoffs/active/kv-cache-program.md` | `6a3c78be1d83b2e264fd3f67ebbb11cd6eee273d50047b1dce1dd70773fe6b34` |
| `/mnt/raid0/llm/views/epyc-root-main/handoffs/active/context-and-token-economy.md` | `6162fb29b8213ec12806e607c4e3cb4460d86fb8a19d6743500556ed257a15d2` |
| `/mnt/raid0/llm/epyc-orchestrator/scripts/benchmark/dcp_j7_ab.py` | `e4713c7cf8355f140cf03da68972fa2075476ee115f359134e95539be4f8b4ac` |
| `/mnt/raid0/llm/epyc-orchestrator/benchmarks/results/runs/dcp_j7/20260619T113143Z/summary.json` | `9313fbd80c5984d32f31753b93a9fe0a49829edcf7e3f240dc0c451aec0f7feb` |

Next: implementation owner — implement the offline packet/evaluator gates and isolated DS41F cache regression; fleet run owner — run the bounded qualification after they pass.
