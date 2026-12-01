---
name: orchestrator-overrides
description: Index the EPYC orchestrator x_* request overrides exposed through Hermes command skills.
version: 1.0.0
metadata:
  hermes:
    tags: [routing, orchestrator, overview]
---

# Orchestrator Overrides

Use this as the entry point for Hermes commands that shape EPYC orchestrator
routing and stack lifecycle control.

## Override Inventory

| API field | Type | Effect | Consumed by |
|-----------|------|--------|-------------|
| `x_orchestrator_role` | string or null | Force a role from `GET /v1/models` and bypass frontdoor routing. | `/use` |
| `x_max_escalation` | string or null | Cap escalation at `A`, `B1`, `B2`, or `C`. | `/escalation` |
| `x_force_role` | string or null | Force one ROLE and bypass role routing. Wins over `x_orchestrator_role`. Legal values = what `/v1/models` lists; anything else is a 422. (`x_force_model` is a deprecated alias — it never took a model name.) | No dedicated command; advanced API override only |
| `x_disable_repl` | boolean | Skip REPL execution and request direct text. | `/nocode` |
| `x_show_routing` | boolean | Include routing metadata in the response for debugging. | No dedicated command; advanced API override only |
| `x_escalation` | string or null | Per-request escalation switch (`auto`, `off`, `architect_general`, `force_architect_general`; requires `v1_escalation` flag). | `/escalation` |
| `x_escalation_override` | string or null | Harness-agnostic override (`auto`, `force`, `suppress`); fails closed against HG-3 protected actions and HG-2 conclusive disagreements. | `/escalation` |
| `x_force_escalation` | boolean or null | Boolean force-escalation override (HTTP 422 on conflicting overrides). | `/escalation` |
| `x_suppress_escalation` | boolean or null | Boolean suppress-escalation override (fails closed against HG-3 / HG-2). | `/escalation` |
| `x_action_context` | object, string, or null | Optional structured HG-3 protected-action context evaluated before allowing suppression. | `/escalation` |
| `x_verifier_disagreement` | object or null | Optional structured HG-2 verifier-disagreement context; conclusive conflicts refuse suppression. | `/escalation` |
| `x_tool_mode` | string or null | Tool execution mode (`repl` default or `client` pass-through tool calling). | Harness client |
| `x_session_id` | string or null | Client conversation/session identifier (validated; recorded on traces). | Harness client |
| `x_parent_session_id` | string or null | Parent session id for a harness subagent request (`v1_subagent_link` flag). | Harness client |
| `x_agent_name` | string or null | Harness subagent name (`v1_subagent_link` flag; recorded only). | Harness client |
| `x_client_class` | string or null | Self-reported client class tag for serving-call attribution. | Harness client |
| `x_user_id` | string or null | Client user identifier (validated; recorded only). | Harness client |
| `x_memory` | string or null | Memory-injection arm (`on` / `off`; recorded only until P2). | Harness client |
| `x_session_final` | boolean | Control-only lifecycle packet releasing observed session state without inference. | Harness lifecycle hook |
| `x_session_end_event` | string or null | Lifecycle end event (`final`, `idle`, `deleted`) paired with `x_session_final`. | Harness lifecycle hook |
| `x_session_compacted` | boolean | Control-only packet marking harness-side session compaction without inference. | Harness lifecycle hook |

## Command Skills

| Command skill | Primary field | Use when |
|---------------|---------------|----------|
| `/use` | `x_orchestrator_role` | A conversation should stay on a known current role. |
| `/escalation` | `x_max_escalation` | A conversation needs a latency or quality ceiling. |
| `/nocode` | `x_disable_repl` | A conversation should avoid REPL/tool execution. |
| `/stack` | local launcher | A conversation needs direct stack status/start/stop/reload control. |

## Drift Check

Keep this inventory aligned with `OpenAIChatRequest`:

```bash
python3 scripts/hermes/skills/check_drift.py
```

The checker compares the request-side `x_*` fields declared in
`/mnt/raid0/llm/epyc-orchestrator/src/api/models/openai.py` with the documented
fields under `scripts/hermes/skills/`.
