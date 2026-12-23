# Intake 4499 | Keep the load test. Reject the trust model.

**Decision — trial T3 as an optional OpenCode UI. Keep EPYC in charge of admission, approvals and routing.** The blueprint demonstrates concurrent service availability. It supplies no evidence that giving every machine write authority over every other machine improves a single coding outcome.

Static review of `text/intake-4499.txt`, epyc-orchestrator-main `ee4e74797`, epyc-root-main `d7c2f924e` (handoffs under `handoffs/active/`) and llama.cpp `b50185a54`. Fleet measurements are peer-reported. No live replay.

## What earned credit

- **Separate builds from inference and measure both under contention.** During the 117.6 s GPU burst, the separate API host returned 57/57 heartbeats at 2 ms p95 and T3 returned 285/285 at 38.8 ms p95. That is useful evidence of responsiveness for those probes. No build storm, agent recovery or failed-router test appears. Both supervisor routing and the local coding endpoint still depend on Spark 1 (§§2, 6.3).
- **Find the saturation knee.** Doubling workhorse concurrency from 16 to 32 bought 2.6% aggregate throughput while median latency rose 43%. Start interactive trials below saturation. Reserve bulk prefill for a separate queue. Expiry alarms and separate Desktop/CLI route inventories are worth copying (§§4.2, 6.3, 7.3).

## What breaks

**The network boundary is optional in the recipe.** `--no-connect --lan` leaves `0.0.0.0:3773` listening on LAN and bridge interfaces wherever host filtering permits. MagicDNS selects a destination. It cannot restrict ingress. An unauthenticated MCP 401 says nothing about the inference ports or plaintext HTTP on the direct fabric. The blueprint relegates essential controls to future work (§8).

**K5 makes one compromised worker a fleet incident.** Twenty directed `full-access` links give each host four immediate paths to orchestration, settings and source writes. A same-user process can read owner-only secrets. A stolen CLI bearer is replayable from a reachable client until revoked or expired, potentially 30 days. The 30-minute pairing code limits enrollment only. Desktop DPoP binds its own token to a key. It neither protects CLI bearers nor removes stale relay routes when CLI links change (§§4, 7).

**The memory margin is per machine.** Each Spark has ~8.5 GiB left for the OS, transients and agent descendants. The quoted CLI footprint excludes compilers and browsers. The documented ~121 GiB slice cap belongs to the dev server. A shared limit and `OOMPolicy=continue` cannot guarantee that only the offending child dies. Require per-job limits, measured host reserves and pressure-triggered refusal. At 996,007 prompt tokens against 934K KV, 16 completions prove eventual progress. Median 161.6 s and maximum 197.9 s are batch results. No first-token timing or simultaneous residency evidence supports interactive use (§§3–4, 6.3).

**Discard the headline rate.** §6.4 gives 67,484 / 86.77 = **777.7 reported output tokens/s**. The claimed 1,672.8 adds averages over different 12.37–86.73 s windows. Only synchronized token deltas could establish a concurrent peak. Even the local 630.3 repeats the error. Across at least 15.33 s, 8,192 local tokens yield at most 534.4/s. Antigravity produced 43,042 tokens on six streams versus workhorse's 6,144 on 24. Match tasks, lengths, cache state and reasoning accounting. Zero 429s in one burst cannot establish quota independence, 100-user capacity or sustained fleet projections.

## Ports in priority order

1. **Finish the existing isolated trial.** `harness-program.md:86,514–515` records direct OpenCode at 10/10 verifier passes, 138/138 valid calls and 15.63 s/task, including one nonzero client exit. Replay those tasks with managed OpenCode. Compare handoff fidelity, approval delay, cancellation and exit status. Reuse `scripts/harness/t3code_opencode_probe.py:25,42,71` (`reject_managed_codex`, `isolated_environment`, `prepare_isolated_worktree`). The probe refuses managed Codex because it strips `OPENAI_BASE_URL`. Crucially, `send_probe_request` at line 129 stamps headers itself. Capture real JSON fields `x_tool_mode=client`, `x_memory=off`, stable `x_session_id` against `src/api/models/openai.py:219,253,260`. Test `_enforce_client_session_guard` with a missing ID (422 when enabled) and client-mode image rejection (400) at `src/api/routes/openai_compat.py:729,3376–3392`. Preserve `src/ufh_controls.py:120` `UFHControls` for verbosity and LoRA. Keep Mac screen actions disabled per `speech-and-multimodal.md:444–446`.

2. **Wire evidence before granting execution.** `reviewer-control-plane.md:203` closes a recorded-trace test. Only tests import `src/reviewer/t3code_evidence_boundary.py:30,77` (`AuditRecord`, `authorize_action`). Persist raw turns, separate tool streams and artifact digests before UI pruning. Bind authenticated approval to session, intent and exact action. Block dispatch on persistence failure. The opt-in `src/repl_environment/broker_v6.py:818,831,1081` exact-endpoint and taint checks protect `run_contained` callers such as `external_access.py:388`. Client-side OpenCode tools need their own containment.

3. **Add contention probes to existing admission.** Use `src/api/routes/openai_compat.py:2208` `_evaluate_v1_backpressure` with wait budgets when enabled. Preserve `src/api/routes/passthrough.py:551,981` `gate` and `write_serving_record` for shared KV, region locks and stream gaps. Measure queue delay, first useful token, cancellation and p95 completion alongside heartbeats. Keep Whisper's `:9000` assignment (`speech-and-multimodal.md:95`).

4. **Shadow-test bounded retries.** §5 provides zero correctness telemetry. Compare one versus two attempts using frozen independent verifiers, false passes, rescue rate, cost and time per accepted patch. Keep `src/graph/decision_gates.py:123` `_should_escalate` category and cycle checks distinct from `openai_compat.py:1436` `_plan_escalation`. Exclude infrastructure failures. Require explicit egress approval for a minimized slice.

## Explicit vetoes

- **No all-peer writes, replicated cloud logins or blind URL fallback.** Use loopback behind Tailscale Serve HTTPS, tagged controller-to-worker grants, read-only or approval-required links and short-lived revocable credentials. Firewall the fabric separately and verify backend identity before sending prompts. Never proxy the entire API through localhost. That can satisfy `passthrough.py:206,1125` `_require_local` on a remote caller's behalf.
- **No automatic cloud promotion by line count or strikes.** A flaky test could otherwise authorize source export.
- **No raw inference bypass for Claude Code.** Keep `/v1/chat/completions` and `openai_compat.py:954` `_run_client_tool_completion` as baseline. It forwards tool choice and parallel-call settings. EPYC's `src/backends/anthropic.py:275` `_make_request` is outbound.

### Why Messages needs a separate compatibility test

In llama.cpp, `tools/server/server.cpp:255,261,278` in `llama_server` registers chat, `/v1/messages` and token counting. `server-context.cpp:9046` `post_anthropic_messages` translates through OpenAI parsing. `server-chat.cpp:325,420–438,544–554,576–584` `server_chat_convert_anthropic_to_oai` maps tool IDs and enabled thinking budgets but loses tool-result error flags and reduces named choice to `required`, allowing the wrong tool.

`server-task.cpp:861,900–920,1048–1059` (`to_json_anthropic`, `to_json_anthropic_stream`) emits empty thinking signatures, substitutes `{}` for malformed nonstream arguments and reports KV reads without honoring Anthropic `cache_control` breakpoints. Replay parallel calls, failed results, thinking histories and cache boundaries in streaming and nonstreaming modes. Reject unexpected tools or invalid arguments before execution. These findings concern this checkout. HyperFlare fidelity remains unverified.
