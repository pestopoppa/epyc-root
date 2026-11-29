# Initial all-fail trajectory census

The retained local canary evidence supports **zero verified all-fail rollout groups, zero recoverable groups, and zero verified held-out model continuations**. This census covers 80 routing observations and 111 distinct recorded phases. It reconciles the earlier 78 observations and 109 phases exactly, plus two accepted fresh vision arms. The 80 observations include repeated views of earlier phases. [Per-group receipt](../../artifacts/analysis/fail-group-splice-audit-20261129/FAIL-GROUP-SPLICE-AUDIT.json)

## Membership and exclusions

The census hashes the observed environment descriptors, tool catalog, task and prompt digests where recorded, policy and sampling settings, budgets, guidance identity and validator binding. It preserves every observation and phase under the resulting membership receipts. The projection yields 67 observed buckets and 66 distinct recorded roots. Every bucket contains only one distinct root, so repeated views and resumed phases provide no independent same-policy replicate. A root pointer alone does not prove a fresh launch.

Qualification would require an exact task and source environment, restorable checkpoint, exact tool permissions and toolchain, a declared independent sampling group, and a frozen terminal reward contract. The projected routing records do not bind all of those fields. The trajectory writer records turn metadata, tool counts and graph termination for its own consumers. Its graph `solved` field is not an independent grade, and its metadata cannot restore the execution state. [Routing replay](rtg-local-canary-policy-20261128.md) · [Trajectory writer at the reviewed source](https://github.com/pestopoppa/epyc-orchestrator/blob/5fb88cf13d4115680370215ba539ea0dd346695f/src/graph/trajectory_artifact.py)

| Observation disposition | Count |
|---|---:|
| Censored at final phase | 40 |
| Contaminated by false checker feedback | 1 |
| Owner accepted, uncensored final phase | 17 |
| Owner rejected, uncensored final phase | 12 |
| Owner unresolved, uncensored final phase | 10 |

The phase inventory separately retains 42 censored phases, four no-candidate statuses and all recorded check outcomes. A no-candidate or unresolved row gives no terminal reward. The census carries the original and qualified checks separately and gives a censored row its recorded owner disposition without counting it as an uncensored failure. Paid diagnosis and review are separately identified. The source overlays retain PAW’s false checker pin diagnosis, a PFXC mechanical harness error with separate later qualification, and a TU phase record for a planned run that never started. [Per-phase and per-observation dispositions](../../artifacts/analysis/fail-group-splice-audit-20261129/FAIL-GROUP-SPLICE-AUDIT.json)

## Adjacent Markdown repair attempt

The fresh Markdown failure is separate from the 80 routing observations. Its patch passed the worker-visible checks and failed independent acceptance on the counts-table status cell. The planned stock arm was unrun under the stop rule. A bounded correction resumed the same session with the prior prefix preserved. The receipt, event log, session and wire log matched all four sealed digests. The correction reached the 12-request cap with a worker error and returned no normal candidate. The existing reconstruction matched 13 tree transitions and three recorded model edits. Independent acceptance rejected that exact reconstruction. The passing fallback came from the owner and supplies no verified model continuation. [Native correction audit](ap-local-driving-pilot-20261128.md#recovery-and-acceptance) · [Correction and fallback replay](../../artifacts/analysis/ap-local-driving-pilot/cases/owner-check-replay-results.json)

All seven canonical task families and the adjacent Markdown case are excluded from training use. This retrospective census assigns no prospective holdout. A future comparison requires tasks selected before rollouts, a frozen replay contract and at least one independently verified held-out model continuation before a training proposal can advance. This census changes neither rewards nor training eligibility.

## Reproduce

From the EPYC root checkout, pass the orchestrator repository with the two pinned commits and the private native capture directory. The script reads named inputs and writes a digest-only receipt. It runs no model or replayed tool commands. [Census script](../../artifacts/analysis/fail-group-splice-audit-20261129/census.py)

```sh
python3 artifacts/analysis/fail-group-splice-audit-20261129/census.py \
  --orchestrator /path/to/epyc-orchestrator \
  --native-dir /path/to/private/native-capture \
  --output /tmp/FAIL-GROUP-SPLICE-AUDIT.json
```

Next: Harness program owns selecting prospective held-out tasks and freezing a replay contract before any follow-up sampling.
