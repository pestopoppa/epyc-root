# Signed Q38FN CPU accuracy R5

The frozen comparison passed the original per-suite five-percentage-point regression rule. Native ran2026-11-29 08:43:26–10:33:17 UTC. Both v10 and selected5b1 produced395 audited outcomes, with zero request/instrumentation errors. Independent replay regraded all790 raw responses using the frozen answer scorer, verified request/sampling/runtime custody and reproduced the common-untruncated arithmetic.

| Suite | Common uncapped n | v10 correct | C22 correct | Change |
|---|---:|---:|---:|---:|
| MMLU-Pro |193|147 (76.166%)|146 (75.648%)|−0.518 percentage points|
| GPQA |189|122 (64.550%)|119 (62.963%)|−1.587 percentage points|

The rule allows a drop of up to5 points per suite and requires at least50 common questions. These observed decreases passed that rule; this is not an accuracy-improvement or statistical non-inferiority claim. All200 MMLU-Pro and195 GPQA outcomes per arm remain preserved. Capped responses are v10=5+4 and C22=5+5; the grader's common mask excludes a question capped in either arm. Raw including-capped correct counts are150/200 versus149/200, and127/195 versus121/195. No question was regenerated to change its score. Actual reported completion counts range2–4096.

The exact architect_general recipe used physical CPUs0–95/t96, np1, interleave-all, context262144, split F16 KV, shared Q8 MTP, seed42/T0, thinking off and cap4096. The bound candidate is5b1b1b733334e7ec703672b38d0ee085cd6f21b0, binding43fc, with intended window4096/sink64/minpos40000/vocabulary32768. v10 is the pinned ffc1bac82 kernel store. Inputs and both live images/libraries/affinities were verified before grading records.

All captured native processes and the observer were independently absent, KFD empty and port28282 closed after retirement10:33:20.580431. Standard uptime remains unmet; execution followed the direct user no-reboot instruction, retained separately from matrix runtime release. No reboot/reset, production promotion, new numerical-rule ratification, matrix result or speedup follows. The signed matrix still needs its scoped human release and VL placement approval.

[Native result](../../artifacts/analysis/v11-currentboot-20261128/Q38FN-R5-RESULT.json) · [independent790-row replay](../../artifacts/analysis/v11-currentboot-20261128/Q38FN-R5-OWNER-REPLAY.json) · [retirement](../../artifacts/analysis/v11-currentboot-20261128/Q38FN-R5-RETIREMENT.json) · [source/admission](../../artifacts/analysis/v11-currentboot-20261128/Q38FN-R5-ADMISSION.json). Raw questions, requests, response text and full environment receipts remain private.

Next: kernel owner retains this selected-source quality result, advances the separately scoped matrix release, and validates experimental kernel variants independently.
