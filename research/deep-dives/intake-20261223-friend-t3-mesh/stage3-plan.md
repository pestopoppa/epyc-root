# Stage 3 Action Plan — Friend's 5-Node T3 Code + Tailscale Mesh Blueprint (`intake-20261223-friend-t3-mesh`)

- **Lane HEAD:** `c5a39e7c173d5e88dd2d90ce246432b3fbbf0886` (`epyc-root@origin/main`)
- **Corpus:** `1` FULL-depth inline blueprint (`intake-4499`, `stage1-unverified` under External Content Quarantine; cross-referencing `intake-2650` `pingdotgg/t3code` FULL reread 2026-12-23)
- **Subagent Count by Model:** `1` canonical Stage-2 worker (`w0a`, `claude/opus --effort high --max-turns 70`, `stage2-quality/v1` `PASS exit=0`) + `1` cross-family adversarial second-opinion audit (`codex/gpt-6.3-astra high`)
- **Certified Gate Digests:** `stage2_quality_sha256=e29417060a26276282a357f4a972bd506e934678c2872923a8a6591e6ac7d657` (`PASS exit=0`, `0` findings); SC76: `N/A (0 anchored claims; inline stage1-unverified source under External Content Quarantine)`

## Work packets

| Packet | Action | Owner |
|---|---|---|
| P1 | Implement a default-OFF /v1/messages + /v1/messages/count_tokens ingress adapter on :8000 translating into openai_chat_completions with strict tool-calling/multimodal/evidence-boundary replay tests. | handoffs/active/harness-program.md |
| P2 | Harden t3code_opencode_probe.py, wire t3code_evidence_boundary fail-closed before action dispatch, launch spike workers in a bounded cgroup v2 scope, and add _require_local proxy-bypass + 422/400 wire-contract tests. | handoffs/active/harness-program.md |
| M1 | Monitor-only: attach a 2 s :8000 heartbeat + queue-delay/first-token probe to the next scheduled quiet-window GPU benchmark, and keep 1-vs-2 retry shadow comparisons strictly local unless explicit egress approval is given. | handoffs/active/routing-program.md |
| K1 | Record durable security vetoes, Whisper :9000 port preservation, measurement-hygiene fallacy notes, and inline External Content Quarantine custody (intake-4499 stays stage1-unverified) without creating checkboxes. | handoffs/active/reviewer-control-plane.md |

## Paste-Ready Handoff Edits & Brief Specs (`2` Immediate `[non-inference]` Boxes, `0` New Stubs)

### `UFH-ANTHROPIC-MESSAGES-INGRESS-1` -> `handoffs/active/harness-program.md` (`## Track: opencode-shell-integration`)
- [ ] **UFH-ANTHROPIC-MESSAGES-INGRESS-1** [non-inference] Add a default-OFF Anthropic Messages ingress (POST /v1/messages and POST /v1/messages/count_tokens) on epyc-orchestrator :8000 translating system, text/image content blocks, tool_use/tool_result (preserving is_error flags and strict named tool_choice), thinking histories, cache_control accounting, and SSE stream events into openai_chat_completions (_run_client_tool_completion) with x_tool_mode=client, stable x_session_id, UFHControls compatibility, and t3code_evidence_boundary capture (avoiding raw llama-server /v1/messages bypass where b50185a54 drops is_error, weakens named tool_choice to required, substitutes {} on malformed nonstream args, and ignores cache_control).
      · done when: Default-OFF /v1/messages and /v1/messages/count_tokens ingress passes offline streaming and non-streaming golden replay tests (parallel tool calls, is_error tool_result, strict named tool_choice rejection of wrong tools, malformed argument refusal, image blocks, thinking histories, cache_control, and Anthropic-SDK round trip against fake backend) plus ruff clean with zero live serving changes.
      · gate: none        · inputs: `research/deep-dives/intake-20261223-friend-t3-mesh/w0a.md research/deep-dives/intake-20261223-friend-t3-mesh/adversarial_codex_review.md`
      · brief where: `epyc-orchestrator:src/api/routes/openai_compat.py epyc-orchestrator:src/ufh_controls.py`

### `UFH-T3CODE-HARDENING-AND-EVIDENCE-WIRE-1` -> `handoffs/active/harness-program.md` (`## Track: opencode-shell-integration`)
- [ ] **UFH-T3CODE-HARDENING-AND-EVIDENCE-WIRE-1** [non-inference] Harden scripts/harness/t3code_opencode_probe.py and wire src/reviewer/t3code_evidence_boundary.py (AuditRecord + authorize_action, currently test-only) ahead of the live UFH-T3CODE-MANAGED-OPENCODE-SPIKE-1 arm: enforce --no-connect, refuse --lan and 0.0.0.0:3773 bind, set per-run T3CODE_HOME with 0700 userdata/secrets assertions, refuse full-access link scopes and log two-plane DPoP/bearer + 30-day link expiry, pass stdin=DEVNULL on headless CLI calls, contain spawned T3/OpenCode processes inside a bounded cgroup v2 scope (MemoryHigh/MemoryMax), capture real JSON body fields (x_tool_mode=client, x_memory=off, x_session_id) with _enforce_client_session_guard 422 and client-mode image 400 checks, and add a regression guard preventing loopback proxy bypass of passthrough.py::_require_local.
      · done when: Hardened probe, wired fail-closed evidence boundary, real JSON body + 422/400 guard checks, cgroup scope launcher, and _require_local proxy-bypass regression pass targeted pytest and ruff in epyc-orchestrator with zero live serving disruption.
      · gate: none        · inputs: `research/deep-dives/intake-20261223-friend-t3-mesh/w0a.md research/deep-dives/intake-20261223-friend-t3-mesh/adversarial_codex_review.md`
      · brief where: `epyc-orchestrator:scripts/harness/t3code_opencode_probe.py epyc-orchestrator:src/reviewer/t3code_evidence_boundary.py epyc-orchestrator:src/api/routes/passthrough.py`

## Complete recommendation mapping

| Ledger row | Source or review | Retained recommendation | Terminal plan mapping |
|---|---|---|---|
| L1 | intake-4499 | Add default-OFF Anthropic /v1/messages and /v1/messages/count_tokens ingress on :8000 translating into openai_chat_completions with full tool_use/tool_result/is_error/named-tool_choice/image/thinking/cache_control replay tests | P1 / UFH-ANTHROPIC-MESSAGES-INGRESS-1 |
| L2 | intake-4499 | Harden t3code_opencode_probe.py (--no-connect, refuse --lan/0.0.0.0:3773/full-access, T3CODE_HOME, 0700 secrets, DPoP/bearer + 30-day expiry, stdin=DEVNULL, cgroup v2 scope, real JSON body + 422/400 checks), wire t3code_evidence_boundary live, and guard passthrough.py::_require_local against loopback-proxy bypass | P2 / UFH-T3CODE-HARDENING-AND-EVIDENCE-WIRE-1 |
| L3 | intake-4499 | Attach a 2 s :8000 heartbeat + queue-delay probe to the next scheduled quiet-window GPU benchmark and keep local retry-count ablations distinct from automatic cloud egress | M1 |
| L4 | intake-4499 | Decline K5 20/20 full-access mesh, --lan 0.0.0.0:3773, whole-API localhost proxy over :8000, automatic cloud escalation on flaky strikes, :9000 router collision with Whisper, and raw llama-server /v1/messages bypass | K1 |
| L5 | intake-4499 | Record summed-disjoint-span throughput fallacy (1,672.8 vs 777.7 tok/s wall; 630.3 vs <=534.4 local), .slice OOMPolicy misconception, and stage1-unverified inline custody | K1 |

## Stage-3 filing payload

```json
{
  "format_version": 2,
  "entry_updates": [
    {
      "id": "intake-4499",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 UFH-ANTHROPIC-MESSAGES-INGRESS-1 + P2 UFH-T3CODE-HARDENING-AND-EVIDENCE-WIRE-1 (plus M1 routing heartbeat monitor and K1 security/measurement vetoes); inline paste kept strictly stage1-unverified under External Content Quarantine."
      ]
    }
  ],
  "opportunity_reviews": {
    "P1": {
      "project_objective": "Unlock $0/token local Claude Code (claude-local) and T3 Code's first-class Claude driver through EPYC's routed :8000 frontdoor with full escalation, UFHControls, and evidence-boundary governance.",
      "implementation_ref": "epyc-orchestrator-main@ee4e74797 src/api/routes/openai_compat.py (_run_client_tool_completion), src/backends/anthropic.py (outbound-only); llama.cpp@b50185a54 tools/server/{server.cpp:261,278,server-chat.cpp:325,420-438,544-554,server-task.cpp:861,900-920,1048-1059}.",
      "gap": "epyc-orchestrator :8000 exposes zero /v1/messages ingress route even though llama-server already serves /v1/messages (creating a routing/evidence bypass), and llama-server's own /v1/messages translation has verified tool_result is_error, named tool_choice, malformed-arg, thinking-signature, and cache_control fidelity gaps.",
      "operational_change": "Implement a default-OFF /v1/messages + /v1/messages/count_tokens ingress adapter on :8000 translating into openai_chat_completions with strict tool-calling/multimodal/evidence-boundary replay tests.",
      "benefit_direction": "Enables zero-marginal-cost local Claude Code and T3 Claude driver inside EPYC's orchestrated stack without bypassing routing, reviewer approvals, or tool-calling correctness.",
      "owner": "handoffs/active/harness-program.md",
      "execution_conditions": "Default-OFF offline implementation + golden streaming/non-streaming fake-backend tests on spare CPU cores (0 live inference); activation behind explicit flag after spike verification.",
      "closure_basis": "Immediate UFH protocol port routed in UFH-ANTHROPIC-MESSAGES-INGRESS-1."
    },
    "P2": {
      "project_objective": "Close operational, cgroup, security, and evidence-wiring gaps before running the live UFH-T3CODE-MANAGED-OPENCODE-SPIKE-1 comparison against :8000.",
      "implementation_ref": "epyc-orchestrator-main@ee4e74797 scripts/harness/t3code_opencode_probe.py, src/reviewer/t3code_evidence_boundary.py (currently test-only), src/api/routes/{openai_compat.py:729,3376-3392,passthrough.py:206,1125}, src/repl_environment/child_lane.py (_Cgroup.create).",
      "gap": "Current T3 probe lacks T3CODE_HOME, --no-connect/--lan/0.0.0.0:3773 refusal, 0700 secret checks, DPoP/bearer + 30-day expiry logging, stdin=DEVNULL, cgroup v2 memory containment, real JSON body capture (currently stamps headers), live wiring of t3code_evidence_boundary, and a regression guard against tailscale-serve localhost proxy bypassing passthrough.py::_require_local.",
      "operational_change": "Harden t3code_opencode_probe.py, wire t3code_evidence_boundary fail-closed before action dispatch, launch spike workers in a bounded cgroup v2 scope, and add _require_local proxy-bypass + 422/400 wire-contract tests.",
      "benefit_direction": "Converts field gotchas and cross-family security catches into deterministic offline refusal tests before any live T3 spike or remote Mac Desktop pairing.",
      "owner": "handoffs/active/harness-program.md",
      "execution_conditions": "100% offline unit/fake-upstream verification on spare CPU cores (0 live serving changes, 0 production config mutation).",
      "closure_basis": "Immediate UFH hardening and evidence wiring routed in UFH-T3CODE-HARDENING-AND-EVIDENCE-WIRE-1."
    },
    "M1": {
      "project_objective": "Quantify single-host API_LANE_CPUSET isolation under GPU load and shadow-evaluate bounded local retry counts without enabling automatic cloud egress.",
      "implementation_ref": "epyc-orchestrator-main@ee4e74797 scripts/server/orchestrator_stack.py (API_LANE_CPUSET), src/api/routes/openai_compat.py:2208 (_evaluate_v1_backpressure), src/orchestration/escalation.py (EscalationPolicy), src/graph/decision_gates.py:123 (_should_escalate).",
      "gap": "Peer's 2 s live heartbeat during GPU storm is a useful measurement shape not yet paired with our quiet-window benchmarks; peer's 2-strike rule has zero correctness telemetry while EPYC already covers local retry->think-harder->escalate.",
      "operational_change": "Monitor-only: attach a 2 s :8000 heartbeat + queue-delay/first-token probe to the next scheduled quiet-window GPU benchmark, and keep 1-vs-2 retry shadow comparisons strictly local unless explicit egress approval is given.",
      "benefit_direction": "Quantifies single-host control-plane isolation under load without scheduling extra GPU windows or duplicating existing escalation logic.",
      "owner": "handoffs/active/routing-program.md",
      "execution_conditions": "Trigger fires during the next scheduled quiet-window GPU benchmark or offline escalation ablation; zero new inference runs scheduled by this intake.",
      "closure_basis": "Monitor only; existing EscalationPolicy and API_LANE_CPUSET already cover core mechanisms."
    },
    "K1": {
      "project_objective": "Preserve explicit EPYC security, port-ownership, custody, and benchmark-hygiene vetoes derived from the peer blueprint.",
      "implementation_ref": "epyc-orchestrator-main@ee4e74797 src/reviewer/t3code_evidence_boundary.py, src/api/routes/passthrough.py:206,1125; handoffs/active/{reviewer-control-plane.md,speech-and-multimodal.md:95,engineering-hygiene-backlog.md}.",
      "gap": "Peer blueprint includes unsafe K5 20/20 --access full-access links, --lan 0.0.0.0:3773 listener, automatic cloud escalation on flaky test strikes, :9000 AI router (collides with EPYC Whisper :9000), systemd .slice OOMPolicy misconception, and summed-disjoint-span throughput fallacy (1,672.8 vs 777.7 wall; 630.3 vs <=534.4 local).",
      "operational_change": "Record durable security vetoes, Whisper :9000 port preservation, measurement-hygiene fallacy notes, and inline External Content Quarantine custody (intake-4499 stays stage1-unverified) without creating checkboxes.",
      "benefit_direction": "Prevents security regressions, port collisions, and unverified peer-number adoption across future UFH/orchestrator work.",
      "owner": "handoffs/active/reviewer-control-plane.md",
      "execution_conditions": "Permanent governance/measurement guardrails; no code execution required beyond P1 and P2.",
      "closure_basis": "Knowledge-only vetoes and custody closure."
    }
  },
  "opportunity_scan": [
    {
      "scan_id": "S1",
      "source_ref": "intake-4499 (claude-local native /v1/messages pattern)",
      "implementation_ref": "epyc-orchestrator-main@ee4e74797 src/api/routes/openai_compat.py; llama.cpp@b50185a54 tools/server/{server.cpp,server-chat.cpp,server-task.cpp}",
      "mechanism": "Native Anthropic /v1/messages ingress for $0/tok local Claude Code & T3 Claude driver with strict tool-calling/multimodal fidelity",
      "consumer": "epyc-orchestrator :8000 frontdoor and UFH client layer",
      "application": "Build default-OFF /v1/messages + count_tokens ingress translating into openai_chat_completions with offline replay tests closing llama-server /v1/messages gaps",
      "disposition": "actionable",
      "ledger_ids": [
        "L1"
      ],
      "basis": "Confirmed :8000 lacks /v1/messages while llama-server already exposes it with verified tool-choice/is_error/cache_control gaps (opus w0a + Codex gpt-6.3-astra)."
    },
    {
      "scan_id": "S2",
      "source_ref": "intake-4499 (T3 --no-connect/MagicDNS, T3CODE_HOME, 0700 secrets, DPoP vs bearer, 30-day expiry, stdin=DEVNULL, cgroup containment, tailscale serve caveat)",
      "implementation_ref": "epyc-orchestrator-main@ee4e74797 scripts/harness/t3code_opencode_probe.py, src/reviewer/t3code_evidence_boundary.py, src/api/routes/passthrough.py:206,1125",
      "mechanism": "Hardened isolated T3 launcher, live fail-closed evidence boundary wiring, bounded cgroup v2 scope, and _require_local proxy-bypass guard",
      "consumer": "UFH-T3CODE-MANAGED-OPENCODE-SPIKE-1 and REV-T3CODE-EVIDENCE-BOUNDARY-1",
      "application": "Harden probe + wire test-only t3code_evidence_boundary before live spike execution and guard against loopback proxy auth bypass",
      "disposition": "actionable",
      "ledger_ids": [
        "L2"
      ],
      "basis": "Verified exact code gaps in t3code_opencode_probe.py, t3code_evidence_boundary.py, and passthrough.py::_require_local."
    },
    {
      "scan_id": "S3",
      "source_ref": "intake-4499 (2 s heartbeat during GPU storm, 2-strike policy, K5 full-access mesh, summed-span throughput metrics)",
      "implementation_ref": "epyc-orchestrator-main@ee4e74797 scripts/server/orchestrator_stack.py (API_LANE_CPUSET), src/orchestration/escalation.py (EscalationPolicy); speech-and-multimodal.md:95 (Whisper :9000)",
      "mechanism": "Control-plane heartbeat probe during GPU load; security & measurement vetoes (K5 full-access, automatic cloud egress, summed-span tok/s)",
      "consumer": "routing-program.md, reviewer-control-plane.md, engineering-hygiene-backlog.md",
      "application": "Attach heartbeat probe to next quiet-window GPU bench (M1); codify security, port, and measurement vetoes (K1)",
      "disposition": "context-only",
      "ledger_ids": [
        "L3",
        "L4",
        "L5"
      ],
      "basis": "EscalationPolicy and API_LANE_CPUSET already exist in EPYC; K5 full-access and summed-span peak metrics are declined on security and methodological grounds."
    }
  ],
  "actionable_additions": [
    {
      "ledger_id": "L1",
      "source": "intake-4499",
      "action": "Add default-OFF Anthropic /v1/messages and /v1/messages/count_tokens ingress on :8000 translating into openai_chat_completions with full tool_use/tool_result/is_error/named-tool_choice/image/thinking/cache_control replay tests",
      "terminal_mapping": "P1 / UFH-ANTHROPIC-MESSAGES-INGRESS-1"
    },
    {
      "ledger_id": "L2",
      "source": "intake-4499",
      "action": "Harden t3code_opencode_probe.py (--no-connect, refuse --lan/0.0.0.0:3773/full-access, T3CODE_HOME, 0700 secrets, DPoP/bearer + 30-day expiry, stdin=DEVNULL, cgroup v2 scope, real JSON body + 422/400 checks), wire t3code_evidence_boundary live, and guard passthrough.py::_require_local against loopback-proxy bypass",
      "terminal_mapping": "P2 / UFH-T3CODE-HARDENING-AND-EVIDENCE-WIRE-1"
    },
    {
      "ledger_id": "L3",
      "source": "intake-4499",
      "action": "Attach a 2 s :8000 heartbeat + queue-delay probe to the next scheduled quiet-window GPU benchmark and keep local retry-count ablations distinct from automatic cloud egress",
      "terminal_mapping": "M1"
    },
    {
      "ledger_id": "L4",
      "source": "intake-4499",
      "action": "Decline K5 20/20 full-access mesh, --lan 0.0.0.0:3773, whole-API localhost proxy over :8000, automatic cloud escalation on flaky strikes, :9000 router collision with Whisper, and raw llama-server /v1/messages bypass",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "L5",
      "source": "intake-4499",
      "action": "Record summed-disjoint-span throughput fallacy (1,672.8 vs 777.7 tok/s wall; 630.3 vs <=534.4 local), .slice OOMPolicy misconception, and stage1-unverified inline custody",
      "terminal_mapping": "K1"
    }
  ],
  "steering_reconciliation": [
    {
      "seq": 1,
      "stage": 1,
      "verbatim": "Please run research-intake routine on this source. It pertains an orchestration setup performed by a friend of mine which was inspired by this project's own orchestration. What works, what doesn't, what's interesting and, most importantly, what should be considered porting to our project? My gut feeling is that it may be applicable for the user-facing harness work, as it involves heavily the use of T3",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "Completed full cross-family evaluation (claude/opus high w0a + codex/gpt-6.3-astra high adversarial audit) answering what works, what doesn't, what's interesting, and what to port for EPYC's User-Facing Harness: routed two immediate offline UFH ports (P1 /v1/messages ingress, P2 T3 probe hardening + live evidence-boundary wiring + _require_local guard), one quiet-window heartbeat monitor (M1), and explicit security/measurement vetoes (K1)."
    }
  ],
  "outcome_reviews": {
    "L1": {
      "required_outcome": "Add default-OFF Anthropic /v1/messages and /v1/messages/count_tokens ingress on :8000 translating into openai_chat_completions with full tool_use/tool_result/is_error/named-tool_choice/image/thinking/cache_control replay tests",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task UFH-ANTHROPIC-MESSAGES-INGRESS-1 in handoffs/active/harness-program.md with mechanically checkable offline acceptance tests.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "UFH-ANTHROPIC-MESSAGES-INGRESS-1",
          "task_text": "- [ ] **UFH-ANTHROPIC-MESSAGES-INGRESS-1** [non-inference] Add a default-OFF Anthropic Messages ingress (POST /v1/messages and POST /v1/messages/count_tokens) on epyc-orchestrator :8000 translating system, text/image content blocks, tool_use/tool_result (preserving is_error flags and strict named tool_choice), thinking histories, cache_control accounting, and SSE stream events into openai_chat_completions (_run_client_tool_completion) with x_tool_mode=client, stable x_session_id, UFHControls compatibility, and t3code_evidence_boundary capture (avoiding raw llama-server /v1/messages bypass where b50185a54 drops is_error, weakens named tool_choice to required, substitutes {} on malformed nonstream args, and ignores cache_control).",
          "acceptance": "Default-OFF /v1/messages and /v1/messages/count_tokens ingress passes offline streaming and non-streaming golden replay tests (parallel tool calls, is_error tool_result, strict named tool_choice rejection of wrong tools, malformed argument refusal, image blocks, thinking histories, cache_control, and Anthropic-SDK round trip against fake backend) plus ruff clean with zero live serving changes."
        }
      ]
    },
    "L2": {
      "required_outcome": "Harden t3code_opencode_probe.py (--no-connect, refuse --lan/0.0.0.0:3773/full-access, T3CODE_HOME, 0700 secrets, DPoP/bearer + 30-day expiry, stdin=DEVNULL, cgroup v2 scope, real JSON body + 422/400 checks), wire t3code_evidence_boundary live, and guard passthrough.py::_require_local against loopback-proxy bypass",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task UFH-T3CODE-HARDENING-AND-EVIDENCE-WIRE-1 in handoffs/active/harness-program.md with mechanically checkable offline acceptance tests.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "UFH-T3CODE-HARDENING-AND-EVIDENCE-WIRE-1",
          "task_text": "- [ ] **UFH-T3CODE-HARDENING-AND-EVIDENCE-WIRE-1** [non-inference] Harden scripts/harness/t3code_opencode_probe.py and wire src/reviewer/t3code_evidence_boundary.py (AuditRecord + authorize_action, currently test-only) ahead of the live UFH-T3CODE-MANAGED-OPENCODE-SPIKE-1 arm: enforce --no-connect, refuse --lan and 0.0.0.0:3773 bind, set per-run T3CODE_HOME with 0700 userdata/secrets assertions, refuse full-access link scopes and log two-plane DPoP/bearer + 30-day link expiry, pass stdin=DEVNULL on headless CLI calls, contain spawned T3/OpenCode processes inside a bounded cgroup v2 scope (MemoryHigh/MemoryMax), capture real JSON body fields (x_tool_mode=client, x_memory=off, x_session_id) with _enforce_client_session_guard 422 and client-mode image 400 checks, and add a regression guard preventing loopback proxy bypass of passthrough.py::_require_local.",
          "acceptance": "Hardened probe, wired fail-closed evidence boundary, real JSON body + 422/400 guard checks, cgroup scope launcher, and _require_local proxy-bypass regression pass targeted pytest and ruff in epyc-orchestrator with zero live serving disruption."
        }
      ]
    },
    "L3": {
      "required_outcome": "Attach a 2 s :8000 heartbeat + queue-delay probe to the next scheduled quiet-window GPU benchmark and keep local retry-count ablations distinct from automatic cloud egress",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M1: Monitor only; existing EscalationPolicy and API_LANE_CPUSET already cover core mechanisms. (Trigger fires during the next scheduled quiet-window GPU benchmark or offline escalation ablation; zero new inference runs scheduled by this intake.).",
      "task_refs": []
    },
    "L4": {
      "required_outcome": "Decline K5 20/20 full-access mesh, --lan 0.0.0.0:3773, whole-API localhost proxy over :8000, automatic cloud escalation on flaky strikes, :9000 router collision with Whisper, and raw llama-server /v1/messages bypass",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under K1: Knowledge-only vetoes and custody closure. (Permanent governance/measurement guardrails; no code execution required beyond P1 and P2.).",
      "task_refs": []
    },
    "L5": {
      "required_outcome": "Record summed-disjoint-span throughput fallacy (1,672.8 vs 777.7 tok/s wall; 630.3 vs <=534.4 local), .slice OOMPolicy misconception, and stage1-unverified inline custody",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under K1: Knowledge-only vetoes and custody closure. (Permanent governance/measurement guardrails; no code execution required beyond P1 and P2.).",
      "task_refs": []
    }
  },
  "proposed_tasks": [
    {
      "owner": "handoffs/active/harness-program.md",
      "task_text": "- [ ] **UFH-ANTHROPIC-MESSAGES-INGRESS-1** [non-inference] Add a default-OFF Anthropic Messages ingress (POST /v1/messages and POST /v1/messages/count_tokens) on epyc-orchestrator :8000 translating system, text/image content blocks, tool_use/tool_result (preserving is_error flags and strict named tool_choice), thinking histories, cache_control accounting, and SSE stream events into openai_chat_completions (_run_client_tool_completion) with x_tool_mode=client, stable x_session_id, UFHControls compatibility, and t3code_evidence_boundary capture (avoiding raw llama-server /v1/messages bypass where b50185a54 drops is_error, weakens named tool_choice to required, substitutes {} on malformed nonstream args, and ignores cache_control)."
    },
    {
      "owner": "handoffs/active/harness-program.md",
      "task_text": "- [ ] **UFH-T3CODE-HARDENING-AND-EVIDENCE-WIRE-1** [non-inference] Harden scripts/harness/t3code_opencode_probe.py and wire src/reviewer/t3code_evidence_boundary.py (AuditRecord + authorize_action, currently test-only) ahead of the live UFH-T3CODE-MANAGED-OPENCODE-SPIKE-1 arm: enforce --no-connect, refuse --lan and 0.0.0.0:3773 bind, set per-run T3CODE_HOME with 0700 userdata/secrets assertions, refuse full-access link scopes and log two-plane DPoP/bearer + 30-day link expiry, pass stdin=DEVNULL on headless CLI calls, contain spawned T3/OpenCode processes inside a bounded cgroup v2 scope (MemoryHigh/MemoryMax), capture real JSON body fields (x_tool_mode=client, x_memory=off, x_session_id) with _enforce_client_session_guard 422 and client-mode image 400 checks, and add a regression guard preventing loopback proxy bypass of passthrough.py::_require_local."
    }
  ]
}
```
