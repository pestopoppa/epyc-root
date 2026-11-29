# Bounded CPU96 capture: observer gate failed

Native work ran from 06:40:08 to 06:54:17 UTC and ended `UNKNOWN_STOPPED` after three deep visits and no shallow visits. All 384 generated IDs, 46,080 input IDs, 451 draft tokens, 213 accepted draft tokens and 143 verify rounds matched across the three arms. The diagnostic OFF build passed the fixed 5% phase limit against stock. Diagnostic ON exceeded the unchanged limit against OFF in both phases:

| Arm | Prefill (s) | Decode (s) |
|---|---:|---:|
| Stock | 216.437185 | 22.869199 |
| Diagnostic OFF | 212.933243 | 23.449044 |
| Diagnostic ON | 224.502101 | 26.087562 |

OFF/stock was −1.619% for prefill and +2.535% for decode. ON/OFF was +5.433% and +11.252%. This is a measured failure of the observer-cost gate, not a timing-qualified profile or a kernel gain. The registered futility rule stopped the remaining visits.

The bounded writer and strict reader completed 72 topology identities, 264,404 node rows, 627,685 operand rows and 933 E/W records, ending with T0. The eval TSV contains 78,251,247 bytes. The source repairs resolved the earlier truncation and accounting failures. All captured processes (supervisor 2663180, region lock 2663271, job 2663463, servers 2699975/2750805/2789454 and watcher 2724734) were absent and KFD was empty when checked at 06:56:44 UTC. An existing low-priority global janitor was observed; it was not owned by this session. No reboot or production change occurred.

Only structure and counts are admitted from this capture. The 143 uniquely owned target-verify evals contain 18,876 nonzero key-block anchors, 5,148 query anchors, 20,592 routed-expert anchors and 525,096 unassigned anchors. Another 736 evals lack unique ownership; three cross or lie outside the request. Anchor records can represent groups, so these are not independent kernel-call counts. The structural-only reducer emits no family wall times, critical-path fractions or speed projections. Raw timings remain unqualified diagnostic data.

Recorded `observer_prepare` intervals total 1.775100 seconds. The combined excess above the two 5% limits is 2.388262 seconds. Even crediting every preparation interval leaves at least 0.613162 seconds of direct-accounting shortfall; secondary scheduling effects remain unmeasured. Codec-only tuning therefore has no demonstrated path through both gates. A separate master-wall proposal needs a model-free cost check with 96 workers before any new model run. No further full capture is planned merely to fill shallow coverage.

Requests, token arrays and output text remain private. Public summaries retain counts, digests, timings and metadata.

Next: kernel owner prioritizes the N512 same-image served comparison; CPU structure and observer work remain offline.
