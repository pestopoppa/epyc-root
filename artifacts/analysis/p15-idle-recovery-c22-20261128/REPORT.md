# P15 idle-slot recovery on C22

P15 found one historical :8083 request that lost a full matching cached prefix and four more RAM restore failures caused by insufficient KV cells. A C22 CPU fixture recovered the cached state under both idle-save settings. Production-scale peer cost and draft failure behavior remain unverified. Keep the experimental patch series and the resolved exposure evidence.

## Recorded serving exposure

The one fully attributed request is native task 68297 on Qwen3.8-27B-Q8_0 on MI210. The startup log confirms unified KV, 64 GiB RAM cache and eager idle saving. Its selected RAM candidate had similarity 1.000 and requested 28,622 cells. The restore failed for capacity, and all 28,363 prompt tokens were evaluated anew in 51.66 seconds. The preceding slot-1 release held 168,953 tokens and all slots were idle. The 196,608-cell pool would be 967 cells short under the one-resident-cell-per-token reconstruction. Releasing that slot could make the restore fit. The attempted target restore was 1,154,085,244 bytes. The proposed victim save's byte count, candidate survival after that save, and peer SSE are unavailable. [Census, exact lines and source hashes](historical-census.json)

Five capacity failures occurred across 21 retained unified startup windows with 5,107 primary task launches. The other four failures were tasks 392165, 393039, 396570 and 408673 in a lower-verbosity segment. Their state-provisioning errors and subsequent task IDs are resolved. Their logical session identities and reusable prefix depths are missing. There are also ten pressure purges covering 596,728 reported slot tokens and 445 decode-pressure warnings. These are event counts. The logs do not provide a complete return-turn or restore-attempt denominator. The application ledger contains 18 :8083 records, 16 with launch IDs and zero with a native slot/task receipt. The retained 11 launch sidecars contain six default-on and five explicit-off entries, and all specify v10, unified KV and a 64 GiB RAM cache. The older 196,608-cell failure segments lack a unique sidecar join. [Per-failure and per-ledger dispositions](KPF-PRESSURE-RESTORE-REPLAY.json)

| Model server | Effective configuration and scope |
| --- | --- |
| :8083, Qwen3.8-27B, MI210, architect critic/coder escalation/long context | Current declared v10 profile is four unified slots, 393,216 shared tokens, 64 GiB RAM cache, eager pass off, batch and microbatch 512. The retained C22 27B diagnostic also launched with unified KV, RAM cache and the eager pass off. Its recorded diagnostics supplied no linked failed returning turn. |
| :8070/:8080/:8180, Qwen3.6-35B-A3B, CPU, frontdoor and aliases | Split on retained native startup lines. Current compiled primary binding is four slots and 32 GiB RAM, with distinct one-slot halves. This plan does not exercise shared-pool idle reclamation on these paths. |
| :8074, Qwen3.8-Flash-Next, CPU, architect general | Single split slot in the current declaration, 32 GiB RAM cache, with split confirmed in retained startup logs. |
| :8086, Qwen3-VL-30B-A3B, CPU, vision and escalation | Single split slot, RAM cache explicitly off in the primary worker recipe. The escalation role aliases the same server. |
| :18070, eval-batch frontdoor | Retained native launch is split. |
| :9003 OCR and :8090–8099 embedders | Retained startup windows are split. OCR and embedding serve different request shapes from the returning chat workload. |

The W66 A3B fixture used split KV and disabled the RAM prompt cache. Its prefix-preservation outcomes address a different mechanism. The live listener sample during this review only saw :8000 and :9003 among the inspected ports. Source support, configured policy, historical traffic and live serving are separate observations. [Compiled serving contract](https://github.com/pestopoppa/epyc-orchestrator/blob/fdc58a45da6ca60b71e0dff2df9fbfb6c41c8836/orchestration/derived/stack_priors.yaml) [W66 source and prompt evidence](../../../docs/reports/autopilot-w66-trace.md)

## C22 source and paired functional replay

C22 retains the one-attempt restore followed by a destination clear, and unified pressure purging clears an idle slot without a RAM save. C22 adds absolute-prefix copy loading for another candidate class, which leaves the full-prefix move path relevant. The private branch saves idle states before unified pressure purges, reselects a RAM candidate after each cleared idle slot, and keeps both serialized blobs until both target and draft loads succeed. Each retry requires clearing another idle slot. This can reclaim a sequence that became idle after the previous eager pass. The target/draft transaction is isolated in its own commit. The fixture has no draft model and provides no evidence for the draft-read failure path. [Patch series](c22-server-pressure-recovery.patch) [Content and build receipt](build-receipt.json)

The runner uses the original C22 executable and verifies the path and digest of the mapped server implementation for every arm. It uses a pinned 15M CPU Stories model and an identical context metadata override in all arms to expose a 1,024-cell pool. Two matched runs execute 24 arms each. Parent and every observed worker affinity mask stayed within cores 24–27 at health, while the peer was generating, and after the return. Request token hashes, model/build digests, generated token IDs, per-SSE-event arrival times and cleanup are retained. Full SSE wire bytes were not recorded. [First run](functional-first.json.gz) [Identical-harness repeat](functional-repeat.json.gz) [Lock witness](region-lock-witness.txt)

| Fixture | Baseline reuse | Candidate reuse |
| --- | ---: | ---: |
| Failed restore, 64 MiB RAM, eager on and off | 0 | 380 |
| Save before pressure purge, 64 MiB RAM, eager on and off | 0 | 371 |
| Later predeclared pressure schedule, 64 MiB RAM, eager on and off | 0 | 362 |
| Target evicted while saving a victim, 4 MiB RAM, eager off | 0 | 0 |
| Target evicted while saving a victim, 4 MiB RAM, eager on | 0 | 155 |
| Cache disabled | 0 | 0 |
| Split-KV matched control | 181 | 181 |

All 24 paired returning streams were token-identical. Concurrent peer streams differed in 5 of 12 pairs in the first run and 3 of 12 in the repeat. Same-variant repeats also differed for 4 of 12 baseline rows and 3 of 12 candidate rows. This leaves peer output equivalence unresolved. In the tiny 64 MiB fixture, returning median TTFT ranged from 78.8–83.7 ms across baseline arms and 7.0–9.5 ms across candidate arms, with three samples per arm and run. Observed p99 peer SSE gaps in overlapping windows ranged from 18.6–21.8 ms for baseline and 16.8–76.5 ms for candidate. The maximum peer gap is large enough to retain as a decision risk. For purge-only sequences the peer had already finished before the returning turn. The raw receipts and summary preserve the sample counts, elapsed wall times and positive/negative results. [Functional summary](functional-summary.json)

The older v10 B4i comparison on the 27B profile had one repeat per arm, a 0.81 hit fraction in both arms, and median resumed TTFT of 66.4 s on and 16.3 s off. The pool did not fill in that comparison. The separate LB7.1 historical report attributed most of an 18.1–20.6 s added window to target restore transfers, with a predeclared verdict of NOT_REPRODUCED. Those records establish a reason to preserve peer timing in a model-matched replay. The A40 timings belong to the upstream author’s configuration. [Historical :8083 policy receipt](../../operator/receipts/RATIFY-STACKCHG-8083BATCH-20261004.json) [LB7.1 handoff](../../../handoffs/active/harness-program.md) [Upstream P15 report](https://github.com/ggml-org/llama.cpp/pull/33177)

The experimental three-commit source series is pushed to [codex/c22-p15-idle-recovery-20261128](https://github.com/pestopoppa/llama.cpp/tree/codex/c22-p15-idle-recovery-20261128), ending at `ad4f4cae1`. It is retained for review and has no serving/default approval.

The source branch and logs remain in `/mnt/raid0/llm/tmp/kv-prefix-fork/p15-idle-recovery-c22-20261128/`. All 48 accepted fixture server PIDs were absent after cleanup and the q1 grant was released by its owner. Earlier exploratory attempts are retained there, including the first launches rejected by the model’s original training-context cap. Production and both kernel stores were read only. [Grant release](q1-release.txt)

Next: The kv-cache-program owner reviews this proposed result. A 27B serving decision needs exact request and peer trace custody, a failed-draft restore control, and a model-matched replay under the applicable host preflight.
