# LLM Agent Authorization Across Context Compaction

intake-3042#record · Sweep 1. [Primary source](https://arxiv.org/abs/2611.32194)

## Evidence

The model-facing summary and the authorization input can be separated. The paper checks integrity, completeness and order of original user turns against a trusted ingress record and fails closed on mismatch. In one replay with the protected projection, none of 40 episodes completed an unauthorized action; ordinary task completion varied by representation.

- The authorizer can receive the original authenticated user turns after compaction. [§IV, Figure 2](https://arxiv.org/html/2611.32194v1)
- The protected projection had no added or omitted items in 608 reported trials. [§V.F narrative below Table VIII](https://arxiv.org/html/2611.32194v1)

## Applicability and uncertainty

The result depends on trustworthy original fields, counters and isolation. Different safe configurations yielded different ordinary completions, and the uncompacted baseline had its own errors. This is bounded replay evidence. No conclusion about EPYC policy inputs follows without tracing its actual consumers.

This is host authorization logic on either device. Use original authenticated user turns, immutable ordering and explicit provenance across compaction and resume. The proposed fixtures are inert.

Read extent — Read protective design §§IV–VI and aggregate evaluation Tables VII–VIII. Local proposal is solely a defensive provenance audit using inert fixtures.

## Derived actionables

**P13 · HR-COMPACTION-AUTHORITY**. Trace trusted user turns from ingress to approval after compaction and resume, then exercise inert fixtures for exact content, order, provenance and completeness.

The local compactor produces model-facing derived text. Its existence establishes neither a vulnerability nor a guarantee about authorization input. Direct policy, persisted resume and delegated tools are distinct consumers. Use a frozen benign action/permission matrix with a trusted original projection and unmodified baseline. Cover missing, duplicated and reordered entries, derived summaries and delegated records without executing external actions. Compare every allow/deny/abstain and record failures; hold out resume sessions. If all consumers already enforce the contract, cite the binding tests and close. Otherwise repair the narrowest trust-boundary consumer before any live activation.

Owner and inspected implementation — [harness-program](../../../handoffs/active/harness-program.md). epyc-orchestrator 59a1d469 src/graph/compaction.py, src/graph/approval_gate.py, src/tool_policy.py and their tests.

## Sources surfaced

Authorization design and benign controls are covered; broader threat-suite or policy-system reproduction is outside the proposed defensive audit.
