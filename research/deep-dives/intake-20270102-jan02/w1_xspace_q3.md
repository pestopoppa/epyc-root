<!-- ENTRY: intake-5354 -->
## Q3_K telemetry

The v3 run-level rollup and the underlying session rows agree for all four requested metrics in both runs. I summed the named records in `milestones` independently and compared those sums to `totals`. The table uses the Q3_K run as the first value and the UD-Q4_K_XL run as the reference. The telemetry filenames sit under separate run directories, and the companion grades bind those directories to the published model variants. [Q3_K telemetry](https://github.com/xpid-dev/x-space/blob/main/runs/qwen4-q3k-v3-99efe4d/eval/telemetry.json) · [UD-Q4_K_XL telemetry](https://github.com/xpid-dev/x-space/blob/main/runs/qwen4-gguf-v3-99efe4d/eval/telemetry.json)

| Metric | Q3_K-ngram-BF16 | UD-Q4_K_XL | Q3_K minus baseline |
| --- | ---: | ---: | ---: |
| Assistant turns | 2,467 | 2,273 | +194 |
| Tool calls | 3,037 | 2,723 | +314 |
| Tool errors | 132 | 92 | +40 |
| Compactions | 13 | 13 | 0 |
| Tool errors per tool call | 4.35% | 3.38% | +0.97 percentage points |

The tool-error total rose by 43.48% relative to the baseline's 92 errors. Dividing each count by its own call total shows that greater call volume accounts for part of the gap and that Q3_K also had a higher observed error rate per call. The same compaction total masks a shift in where those events appeared. The Q3_K M2 build session logged four compactions versus one in the baseline's M2 build session. The Q3_K M7 build session logged two versus five in the baseline. The Q3_K M3 build session logged 26 errors across 238 calls, compared with 10 across 180 in the baseline M3 build session. These are individual build sessions within a workload that also has planning, review, QA, and remediation sessions.

The Q3_K remediation role logged seven sessions with 397 assistant turns and 450 tool calls. The aggregate includes these sessions and is therefore a measure of the complete workflow effort. Tool errors are events in that effort. To determine whether an individual error forced a retry or corresponded to a user-facing defect, a reviewer would need to follow the event through the trajectory to its outcome. Using the rollup alone would mix recovered tool errors with failures that persisted into the graded artifact.

AutoPilot's model gate report already sums calls across a window of evaluation journal rows. A local comparison on MI210/EPYC would need to retain the run and session scope along with counts, including errors per call and the disposition of aborted attempts. Reconcile those counts before comparing repeated paired trials, and report unchanged totals alongside meaningful shifts in where the events occur. The x-space rollups provide a concrete example for defining that output. [AutoPilot call aggregation](/mnt/raid0/llm/views/epyc-orchestrator-main/scripts/autopilot/model_gate_report.py:275)

<!-- ENTRY: intake-5355 -->
## Q3_K rubric and comparison conditions

The published grades award the Q3_K-ngram-BF16 run 90/100 and the UD-Q4_K_XL run 91/100. The one-point difference is in Game Rules & Milestone Completeness, where Q3_K scored 26/30 and UD-Q4_K_XL scored 27/30. The two scorecards agree in build and verification integrity, architecture and code quality, test quality, and visual design. Q3_K passed all six verification gates, including 300 unit tests and 160 desktop and mobile end-to-end runs. The baseline reports 148 end-to-end runs, so the shared rubric evaluates two artifacts with different test inventories. [Q3_K grade](https://github.com/xpid-dev/x-space/blob/main/runs/qwen4-q3k-v3-99efe4d/eval/grade.md) · [UD-Q4_K_XL grade](https://github.com/xpid-dev/x-space/blob/main/runs/qwen4-gguf-v3-99efe4d/eval/grade.md)

The Q3_K grader identified a consequential M7 trade defect despite the passing gates. The implementation removed an Escape Thrusters card from the sender and omitted the recipient update. The cited unit test asserted the sender-side state, allowing the error to persist into the final artifact. For a local agent evaluation, a useful equivalent is to verify the postcondition at both ends of a state transfer. That check measures whether a workflow achieved its intended result even when the underlying tool and test suite report success.

Both published grades show the same clean v3 harness revision, container digest, Splash provider, high thinking setting, 262,144-token context window, and 32,768 maximum output tokens. They document distinct GGUF packages and generated applications. The public comparison describes one run per package under those recorded settings. A local MI210/EPYC trial would still need to pin model files, decoding and speculative settings, hardware placement and backend, prompts, tools, retry budget, and the grader. Independent assessment of the final artifacts and retention of failed or timed-out trials would make the quality and process results interpretable together.

The grade records 47,239 seconds versus 36,605 seconds and seven versus three remediation rounds. The elapsed time difference is 10,634 seconds. Q3_K took 29.05% longer with UD-Q4_K_XL as the denominator, and UD-Q4_K_XL used 22.51% less elapsed time with Q3_K as the denominator. This resolves the denominator ambiguity in the baseline grade's “29% faster” wording. These are complete workflow times that include planning, execution, verification, and repair. They describe the cost of the compared runs. A paired local replay would measure that cost separately from model serving throughput and use the exact rubric and tool counts to explain the outcome.
