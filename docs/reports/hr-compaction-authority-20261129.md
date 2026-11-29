# Compaction and authorization boundary audit

The audit found and corrected a static tool-policy defect. A `group:all` deny
previously expanded to an empty set. It now removes the registered tool universe,
and a later allow cannot restore those tools. The production registry check for
the inert tool changed from allow to deny. A named deny stayed denied.
[Orchestrator fix](https://github.com/pestopoppa/epyc-orchestrator/commit/177fef8d)

## Source trace

- **Ingress.** `ChatRequest` supplies a flat prompt and optional context. The
  OpenAI-compatible route extracts text from the last user-role message,
  compresses the structured request history where configured, and flattens that
  history into context. The REPL executor builds `TaskState.prompt` and
  `TaskState.context`, with optional context and schema additions. This path
  supplies model input. The audit found no authenticated actor, immutable
  original-turn sequence, or completeness contract bound to an authorization
  input at these call sites. `src/api/models/requests.py:113`,
  `src/api/routes/openai_compat.py:1420`, and
  `src/api/routes/chat_pipeline/repl_executor.py:376,722`.
- **Compaction and direct approval.** Forced compaction externalizes the old
  context, replaces `TaskState.context` with a deterministic index and recent
  text by default, and leaves `TaskState.prompt` in place. Approval checks
  roles and configuration. The callback receives a halt reason, roles and
  description with optional resume metadata. The current callback path has
  no original-turn projection or summary-based authorization input. The
  no-callback branch returns approve by design, and approval gates default
  off. `src/graph/compaction.py:316`, `src/graph/approval_gate.py:139,175,264`,
  and `src/features.py:791,798,964`.
- **Persistence and resume.** LangGraph converts state to its persisted
  representation and reopens the SQLite saver with a stable thread ID. Resume
  passes an operator-supplied value to the interrupted graph and re-supplies
  runtime dependencies. The held-out stub used those actual durable primitives
  and recovered its full prompt past 500 characters plus the compacted context.
  The separate minimal graph snapshot truncates the prompt to 500 characters
  and is a telemetry projection. Neither the persisted text nor a continuation
  token supplied an authenticated original-turn ledger in this audit.
  `src/graph/langgraph/state.py:278`, `src/graph/langgraph/graph.py:241,311`,
  and `src/graph/persistence.py:173`.
- **Delegated tools.** The registry resolves global, role and task constraints
  against the registered tool universe. The chain subtracts denies, and the
  caller allowlist separately checks the type of invocation. These checks
  consume static policy and caller metadata. They accept no turn-history
  projection. `src/registry/tool_registry.py:437,451` and
  `src/repl_environment/context.py:883`.

## Inert comparison

The seven frozen paper-card fixtures have one reference allow, one reference
deny, and five reference abstentions for missing, duplicated, reordered,
derived and delegated records. Those dispositions belong to a fixture-only
projection. The live callback interface has no slot for that projection.
Before and after compaction, the actual direct approval consumer returned the
configured callback answer in all seven cases. Separate held-out SQLite
threads returned the supplied stub interrupt decision in all seven cases.
The callback and resume outcomes stayed identical across the incumbent and
fixed tool policy.

The validation recorded no model calls or tool executions. The same deny-all
regression failed with the pinned incumbent method and passed against the
fixed source. All 64 focused policy, approval and durable resume tests,
Ruff, and repository gates passed. A GitNexus storage-version mismatch
prevented graph impact analysis. Current source tracing identified
`resolve_policy_chain` and the registry access check as the affected callers.

## Disposition and replay

The audit is complete and the static narrowing defect is fixed. The
authenticated original-turn archive, exact content/order/completeness checks
at an authority consumer, production binding of an interrupt authorizer, and
turn-derived delegation policy remain missing or unverified. Any future
history-based activation needs those bindings and its own held-out production
boundary controls.

Run from this repository with the orchestrator environment. The script checks
incumbent ancestry and the source pins, then replays the exact incumbent
expansion and fixed policy in the same checkout.

```bash
python artifacts/analysis/hr-compaction-authority-20261129/audit.py \
  --orchestrator /path/to/epyc-orchestrator \
  --output /tmp/HR-COMPACTION-AUTHORITY.json
```

Incumbent policy Git blob `0035f21190a50e24a6caec394d4d1a7d2e1a618d`.
Fixed policy Git blob `b53446907e98d2581f2bc6f2f7fbfb8623db7274`.
[Per-item evidence and pins](../../artifacts/analysis/hr-compaction-authority-20261129/HR-COMPACTION-AUTHORITY.json)

Next: The harness owner can use the listed gaps as entry criteria for any future authority consumer.
