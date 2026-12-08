# Runbook: UFH14-B4b / B4c / B4d prefix-cache A/B

Written 2026-12-08. Replaces the lost scratch file `B4bcd-RUNBOOK.md` (reconstructed from the sources below, not a copy).
Sources: [design §4.2-4.3](../design/ufh14-b4-prefix-cache-policy-20261003.md), `handoffs/active/harness-program.md` (UFH14-B4b/c/d).
Running the arms is inference work and needs the usual grant. Nothing here authorizes a production flip.

## Flags (`epyc-orchestrator`, all default OFF)

| box | flag / environment variable | landed | effect when ON |
|---|---|---|---|
| B4b | `stable_head_system_message` / `ORCHESTRATOR_STABLE_HEAD_SYSTEM_MESSAGE` | `3504b8a6` + `bfb53587` | marker after `## Rules`; chat lanes send `[system, user]` |
| B4c | `prefix_stable_order` / `ORCHESTRATOR_PREFIX_STABLE_ORDER` | flag pre-existing | fixed prompt sections precede per-turn ones |
| B4d | `per_query_material_at_tail` / `ORCHESTRATOR_PER_QUERY_MATERIAL_AT_TAIL` | `307695e7` | CoT prefix appended after the prompt |

B4c isolation: `ORCHESTRATOR_PATHS_STACK_PRIORS_PATH` (`3fe45bcc`) points health probes at a private stack-priors file. It is a path, not an arm flag.

## Preconditions

- The code under test contains all four commits.
- Marker leak: the builder emits the marker whenever B4b is ON, but only the chat-completions paths in `src/backends/llama_server.py`
  (when no `chat_payload` is supplied) split and remove it. Before the run, confirm that no role in the workload uses raw `/completion`
  or a caller-supplied chat payload; there the marker would reach the model.
- The B4b description in `src/features.py` still says no backend consumes the split. That predates `bfb53587`.
- B4d covers the CoT sites in `src/graph/helpers.py` and `chat_pipeline/stream_adapter.py`. Worker RAG snippets are not moved
  (`rag_enabled` is abandoned). The CoT prefix fires only on think-harder paths: count the calls that carried it.
  A window with none says nothing about B4d.
- B4c's isolated real-backend EvalTower path was not qualified as of 2026-11-04 (model-free controls only). Prove it before using a private arm.

## Arms

| arm | B4b | B4c | B4d | role |
|---|---|---|---|---|
| A0 control | off | off | off | baseline |
| A1 B4b | on | off | off | diagnostic only (see below) |
| A2 B4c | off | on | off | B4c verdict |
| A3 B4b+B4c | on | on | off | composition |
| A4 B4d | off | off | on | B4d verdict |
| A5 B4b+B4c+B4d | on | on | on | full stack |

**Pair B4b with B4d.** With B4d off, `cot_prefix` is prepended ahead of the builder head, so it lands inside the system message and
contaminates the stable head. A1 and A3 therefore cannot give a B4b GO on their own if any call carried a CoT prefix.
The listed arms have no B4b+B4d-only cell; A5 against A2 is B4b+B4d on top of B4c. State that when reporting.

## Setting an arm

Preferred: a private API instance, with the three environment variables set explicitly (`0` or `1`) at launch and no persisted
override for these flags. Confirm the effective values with `GET /config/attest`.

Live flip (only if authorized), localhost, no reload:

```bash
curl -sS -X POST http://127.0.0.1:8000/config \
  -H 'Content-Type: application/json' -H 'X-Requested-With: ufh14-b4' \
  -d '{"stable_head_system_message":false,"prefix_stable_order":true,"per_query_material_at_tail":false,"ttl_s":14400}'
```

If a config token is configured, send it as `X-Orchestrator-Token`. The override persists in `orchestration/runtime_flags.json`
across reloads until `ttl_s` expires. Unknown keys are silently ignored, so check the returned `features` and `sources`.

## Windows

- **>= 200 dispatched, successful calls per arm** and per port/role judged. Failed calls do not count.
- Pair the arms: same questions or session scripts, same order, model, server argv, thread count, slots, context, thinking and output budget.
- Start each arm from the same cache state, and interleave or reverse arm order (ABBA) where possible.
- Do not advance a session history on a failed response.
- Keep non-experiment traffic off the measured port, and record each arm's start and end in ISO-UTC.

## Cache metrics

Run from `epyc-orchestrator`, once per arm and port:

```bash
python3 scripts/analysis/prefix_cache_report.py \
  --log logs/serving_calls/serving_calls.jsonl \
  --since <arm-start-ISO-UTC> --until <arm-end-ISO-UTC> \
  --port <port> --window-min 60 --json <out>/<arm>-<port>.json
```

A private instance may write its log elsewhere; point `--log` at it.

| metric | direction | use |
|---|---|---|
| `missed_prefill_share` | lower | headline |
| `hit_tok` (REPL roles) | higher | secondary |
| `cold_large_share`, `concurrent_dupes`, `fp_coverage` | report | attribution and validity |
| decode tok/s, error rate | no regression | guard |

`missed_prefill_share` relies on exact character-prefix fingerprints, and arms that reorder the prompt change what is fingerprinted.
Always read it with `hit_tok` and `prefill_s`. Earlier calls outside `--since` are not visible to the arm's report.

## Quality parity

Run each arm on the eval tower (`scripts/autopilot/eval_tower.py`) over the same frozen question set. Report paired per-question
deltas with CIs, per suite and overall, with errors and parse failures counted separately. Fix the non-inferiority margin before
looking at results. A cache gain with a quality regression is a DROP; a run that cannot resolve the margin is INCONCLUSIVE.

## Rollback (instant, no reload)

```bash
curl -sS -X POST http://127.0.0.1:8000/config \
  -H 'Content-Type: application/json' -H 'X-Requested-With: ufh14-b4' \
  -d '{"stable_head_system_message":false,"prefix_stable_order":false,"per_query_material_at_tail":false}'
```

Verify with `GET /config/attest`. This writes explicit OFF overrides. For a private instance, stop it.
Roll back at the end of every live arm sequence, and immediately on errors, a visible marker in output, or a quality alarm.

## Filing

For each box: arms, n per arm, workload shape, metric deltas with CIs, GO/DROP (or INCONCLUSIVE) verdict, report JSONs and
flag attestations under a dated path in `docs/reports/`, linked from the box.
