# Local canary routing shadow replay

The orchestrator's system-card command replays 29 A3B alternatives and all 49 Q38FN and 27B attempts against the compiled physical model descriptors. In 15 replay rows, the owner accepted a checker-passing candidate from an uncensored final worker phase. One additional owner-accepted A3B artifact came from a censored final phase. Forty replay rows ended in a censored phase. Repeated phases and forked alternatives are present in that row count. The underlying A3B and repeat accounting supply 109 phase records and 55 distinct paid CLI calls, including eight historical main-only implementation calls. [Shadow verification](../../artifacts/analysis/rtg-local-canary-policy-20261128/SHADOW-VERIFICATION.json)

## Route and fallback behavior

The planner looks for candidate evidence with the same brief specificity and acceptance scope and a local window that leaves a declared reserve for acceptance and fallback. It filters by compatible serving contexts when specified. A distinct fresh task can cite an explicit analogy. When available, the planner compares cached input, uncached input, output and context export as separate dimensions. It retains unknown values and reports the tradeoffs where no option leads on every dimension.

The replay exercises retaining an accepted artifact, accepting a candidate only after owner disposition, deterministic local repair, a targeted paid diagnosis or review, owner fallback, and stopping at the deadline. Paid help requires a budget, time remaining, privacy approval and a diagnostic consisting of failure text, the expected invariant, symbol signatures and necessary snippets. The plan emits the permitted field names to stdout for owner review. An attempted full-context fallback stayed with the owner. [Shadow verification](../../artifacts/analysis/rtg-local-canary-policy-20261128/SHADOW-VERIFICATION.json)

Two fresh scenarios each selected Q38FN CPU thinking OFF under a 4,200 s task deadline, with 3,600 s for the local phase and a 600 s acceptance and fallback reserve. The vision-dimensions route uses MM-5 as a functional analogy. The batch Markdown cells route uses W66 only as an exploratory analogy for bounded implementation, deterministic acceptance and artifact preservation. The fresh CPU range is 0–71 and the repeat used 0–95. These are candidate routes. Fresh quality, deadline compliance, paid usage and export require fresh receipts. [Fresh plans and historical serving metadata](../../artifacts/analysis/rtg-local-canary-policy-20261128/SHADOW-VERIFICATION.json)

## Historical costs and worker time

Each alternative below reuses the published main-only implementation for the same case and brief. Local columns contain the worker's elapsed time and all recorded paid CLI input and output for that alternative. Historical main columns contain the corresponding direct implementation's paid CLI time and tokens. The worker column includes tool time. The two wall columns measure different scopes and support planning within a declared deadline. The local workflows lack a comparable end-to-end setup, management and owner-acceptance measure.

| Case and local route | Worker s | Local paid cached / uncached / output | Historical direct s | Historical direct cached / uncached / output |
| --- | ---: | ---: | ---: | ---: |
| W66 detailed, Q38FN OFF initial | 3,393.222 | 104,064 / 17,774 / 813 | 74.824 | 303,616 / 40,204 / 2,056 |
| MM-5, Q38FN OFF initial | 2,615.949 | 85,632 / 29,513 / 456 | 140.117 | 129,536 / 13,029 / 2,973 |
| MM-5, 27B OFF with generic execution guidance | 1,472.812 | 91,264 / 23,446 / 471 | 140.117 | 129,536 / 13,029 / 2,973 |
| MM-5, 27B OFF with warning enabled | 1,602.882 | 73,856 / 38,085 / 460 | 140.117 | 129,536 / 13,029 / 2,973 |
| PFXC, 27B OFF guided chain | 3,489.274 | 121,984 / 43,069 / 1,058 | 111.711 | 201,088 / 23,850 / 5,051 |
| PFXC, Q38FN OFF guided chain | 5,155.387 | 186,240 / 79,456 / 2,291 | 111.711 | 201,088 / 23,850 / 5,051 |
| W66 light, A3B OFF after deterministic correction | 1,163.771 | 209,024 / 56,214 / 1,440 | 54.218 | 189,696 / 14,896 / 1,130 |

W66 detailed used fewer metered paid tokens in all three columns. The three accepted MM-5 rows trade lower output and cached input against higher uncached input. The accepted Q38FN OFF initial W66 and MM-5 each yielded one accepted artifact, or 1.061 and 1.376 accepted artifacts per worker hour respectively. These single-case rates exclude review and are reference values. Private-context export is unmeasured. The separate campaign overhead retains its source scope. Across the seven main-only case and brief conditions, the reused comparison comprises 729.094734 summed CLI seconds, 1,256,832 cached input tokens, 174,065 uncached input tokens and 20,498 output tokens. [A3B cost ledger](../../artifacts/analysis/taskflow-harness-revalidation-20261126/final-20261127/paid-final-40/SUMMARY.md), [27B and Q38FN report](27b-q38fn-full-tools-repeat-20261127.md)

## Counterexamples retained

- The 27B MM-5 repeat with broader warnings enabled delivered zero warnings. The successful fresh variant therefore provides no estimate of the warning's effect.
- The guided 27B TU candidate passed the old checker and received an ACCEPT advisory. The amended checker failed on the same patch, and the owner rejected it.
- The initial A3B OFF light W66 patch passed the original tests and earned two ACCEPT advisories. The qualified substitution check failed. The repaired successor passed it, and the cost of both paid calls remains charged.
- The A3B OFF detailed W66 run supplied an accepted artifact at its worker deadline. The original phase remains censored. Its CPU sibling's paid cost is unknown in the observed per-arm ledger.
- The guided PFXC records preserve censored ancestors, later acceptance, and distinct paid diagnoses and reviews. The accepted continuation supplies no fresh first-route result.

Claims stay scoped to the observed tasks, guidance and serving conditions. Intrinsic hardware and model rankings and campaign-wide savings remain unmeasured. [A3B report](a3b-full-tools-canary-20261127.md), [27B and Q38FN report](27b-q38fn-full-tools-repeat-20261127.md)

## Reproduce

Run from the orchestrator repository.

```sh
python scripts/autopilot/gen_system_card.py --local-canary-shadow
python scripts/autopilot/gen_system_card.py --local-canary-shadow --local-canary-scenario scenario.json
```

The verification receipt records the input digests and the full scenario objects. Save any one scenario object as `scenario.json` to reproduce that plan. The shadow command writes JSON to stdout. [Orchestrator PR 17](https://github.com/pestopoppa/epyc-orchestrator/pull/17)

The followthrough projector consumes both independently accepted fresh vision arms. A scenario can explicitly request an advisory for oversized images with single-pixel axes, bind new owner checks and select the tested C22 CPU context. Exact archived replay retains its original task/source/validator identity. The advisory requires six geometry and preservation checks for the fresh task. Historical paid oversight remains unknown. [Shadow planner integration](https://github.com/pestopoppa/epyc-orchestrator/pull/19)

Next: RTG-09 owns applying this scoped advisory through the existing shadow system-card command to future compatible tasks.
