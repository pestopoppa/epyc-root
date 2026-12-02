# UFH-CLIENT-SPIKE-1 Part 1: Zero-Inference Surface & Hermes Upstream Delta Audit (2026-12-02)

**Task:** `UFH-CLIENT-SPIKE-1` Part 1 (zero-inference half)  
**Scope:** Read-only source & config verification of **OpenCode** (selected `HS-4` shell) and **Pi** (`earendil-works/pi`, `HS-4` fallback), plus an upstream delta audit of **Hermes** (`NousResearch/hermes-agent`) against the 2026-09-16 `HS-4` findings (`hermes-evaluation-20260916.md`).  
**Constraint:** Zero inference. Nothing was sent to any model endpoint.

---

## 1. OpenCode (Selected `HS-4` Shell)

**Audit & Plugin Sources:**
- Source audit: `/workspace/docs/reference/harness-candidates/opencode-p03-audit-20260916.md` (pinned tip `350c726aa8b6b11eb9242040bc5eb7ae837fbf8a`, release tag `v1.18.31` / `014614d35b39`, `@ai-sdk/openai-compatible@2.0.41`, `@opencode-ai/plugin@1.18.31`).
- Plugin package: `/workspace/harness/opencode-plugin/package.json` (`@epyc/opencode-plugin@0.1.0`, `type: "module"`, Node `>=22.18`, zero runtime dependencies).
- Plugin `src/` modules:
  - `src/index.ts` — plugin entry (`{ id: "epyc-orchestrator", server }`), fail-closed hook wiring
  - `src/lib.ts` — option validation (`parseOptions`), `applyChatParams`, `stampToolArgs`, `requestKeys`
  - `src/config-lint.ts` — strict config & env validation (`default` and `subagents` profiles)
  - `src/turn-capture.ts` — async idle turn capture (`turnCapture.idle`)
  - `src/dispatch-capture.ts` — `chat.message` / event dispatch capture
  - `src/dispatch-join.ts` — dispatch join helper

### 1.1 `chat.params` & `x_session_id` Wiring
- **Fail-closed init (`src/index.ts`):** OpenCode logs and ignores plugins that throw during init (`plugin/index.ts:222-240`). `server()` therefore catches config errors and throws inside `"chat.params"` (for configured `providerIDs`) and `"tool.execute.before"` (for `^(orchestrator|memory)_` tools) so misconfigured turns fail visibly instead of sending unkeyed requests.
- **Request-body injection (`src/index.ts` → `src/lib.ts`):** `"chat.params"` calls `applyChatParams(ready(), { sessionID: input.sessionID, agent: input.agent, model: input.model }, output)`, which mutates `output.options` in place via `Object.assign(output.options, requestKeys(...))` with `...opts.staticKeys`, `x_session_id: sessionID`, `x_user_id: opts.userId`, `x_tool_mode: "client"` (and optional `x_agent_name` if `stampAgentName: true`).
- **Wire transport (`opencode-p03-audit-20260916.md` §2):** `session/llm/request.ts:114-131` → `ProviderTransform.providerOptions` (`provider/transform.ts:1450-1465`) → `@ai-sdk/openai-compatible@2.0.41` (`openai-compatible-chat-language-model.ts:231-240`) spreads the `providerID` namespace object into the **top level** of the JSON body without camelCase conversion (stripping only `user`, `reasoningEffort`, `textVerbosity`, `strictJsonSchema`).
- **MCP stamping (`src/lib.ts:228-244`):** `"tool.execute.before"` mutates `output.args.session_id = input.sessionID` in place for `orchestrator_*` and `memory_*` tools.
- **Lifecycle control events (`src/index.ts`):** `event` sends best-effort control packets on `session.compacted` (`{ x_session_compacted: true }`) and `session.deleted` (`{ x_session_final: true, x_session_end_event: "deleted" }`).
- **Egress coverage (`opencode-p03-audit-20260916.md` §3):** All default egress paths (`E1` main loop, `E2` retries) honour `chat.params`; `E3` (title), `E4` (auto-compaction), `E6` (prune), `E7` (`task` sub-agents), `E8` (`@agent` subtask), and `E9` (background sub-agents) are disabled by config/env. Non-default silent-no-op paths (`E11` `opencode agent create`, `E12` unused v2 `/api/session/*/prompt` runner) are guarded server-side by the `/v1` `User-Agent` session guard (`v1_client_session_guard`, 422 without `x_session_id`).

### 1.2 Compaction, Memory & Sub-Agent Disable Switches
Verified in `harness/opencode-plugin/config/opencode.jsonc.template`, `config/opencode.env`, and `src/config-lint.ts`:

| Surface | Config (`opencode.jsonc.template`) | Env (`opencode.env`) | Notes |
|---|---|---|---|
| **Auto-compaction** | `"compaction": { "auto": false, "prune": false }` | `OPENCODE_DISABLE_AUTOCOMPACT=1`, `OPENCODE_DISABLE_PRUNE=1` | `isOverflow` returns `false` (`session/overflow.ts:28`); provider `ContextOverflowError` ends turn instead of compacting. |
| **Built-in memory** | None built in | `OPENCODE_DISABLE_CLAUDE_CODE=1`, `OPENCODE_DISABLE_EXTERNAL_SKILLS=1` | Only in-repo `skills.paths` (`harness/opencode-skills`) is enabled; `skills.urls` forbidden by lint. |
| **Sub-agents (`task` / `@agent`)** | `"permission": { "task": "deny" }`, `"subagent_depth": 0`, `"agent": { "general": { "disable": true }, "explore": { "disable": true } }` | `OPENCODE_EXPERIMENTAL_BACKGROUND_SUBAGENTS=0` | `permission.task: "deny"` alone does not block user-typed `@agent` (`bypassAgentCheck`, E8); all three layers are enforced by `config-lint.ts`. |
| **Title / telemetry / update** | `"agent": { "title": { "disable": true } }`, `"share": "disabled"`, `"autoupdate": false`, `"small_model": "epyc-orchestrator/orchestrator"` | `OPENCODE_DISABLE_MODELS_FETCH=1`, `OPENCODE_DISABLE_AUTOUPDATE=1`, `OPENCODE_DISABLE_SHARE=1`, `OPENCODE_DISABLE_DEFAULT_PLUGINS=1`, `OPENCODE_DISABLE_LSP_DOWNLOAD=1` | Never set `OPENCODE_PURE` or `OPENCODE_EXPERIMENTAL_NATIVE_LLM` (lint/env forbids both). |

### 1.3 Open Checks & Prerequisites
1. **`UFH-21` (open `[ ]` in `handoffs/active/harness-program.md`, brief `handoffs/active/briefs/UFH-21.md`):** Manual `/compact` (`E5`) is user-invoked and **not** disabled by `compaction.auto: false` / `OPENCODE_DISABLE_AUTOCOMPACT=1`. `serialize()` in `/mnt/raid0/llm/harness/opencode` (`packages/opencode/src/session/compaction.ts:54-70` and `packages/core/src/session/compaction.ts:95-112`) interpolates text and tool output raw after `[User]:`, `[Assistant]:`, and `[Tool result]:`. Proving/disproving `/compact` role-label laundering and landing `escapeRoleLabels()` + unit test remains open.
2. **`ORCH-FOLD-CACHE-1` (open `[ ]` in `handoffs/active/harness-program.md`, explicit `gate` for `UFH-CLIENT-SPIKE-1` Part 2):** Because `compaction.auto: false` causes long OpenCode sessions to surface `ContextOverflowError` rather than folding locally (`HS-4 §3.6`), server-side session-keyed, prefix-preserving context folding (`src/context_compression.py` + `src/api/routes/openai_compat.py` behind default-`False` `session_keyed_fold_cache`) is a mandatory prerequisite before Part 2 / long-session runs.

---

## 2. Pi (`earendil-works/pi`, `HS-4` Fallback)

**Sources:**
- Local `HS-4` baseline: `/workspace/docs/design/hs4-shell-and-orchestrator-features-20260916.md` §1.2–§1.4, `/workspace/docs/design/hs4-harness-decision-package-20260916.md` (Option B), `/workspace/docs/reference/harness-candidates/client-surface-audit.md` §3.2 (audited pin `ceea48f5`, 2026-09-14).
- Current upstream web check (`earendil-works/pi` / `@earendil-works/pi-coding-agent`, formerly `badlogic/pi-mono`).

### 2.1 Verified Surface & Switches
- **Orthogonality & router:** Zero competing router; no built-in memory/profile system.
- **Compaction switch:** `{"compaction": {"enabled": false}}` in `~/.pi/agent/settings.json` or `.pi/settings.json` (plus `PI_OFFLINE=1`) disables automatic background compaction; manual `/compact` remains available.
- **Request-lever hook:** `before_provider_request` (`pi.on("before_provider_request", ...)`) remains active in Pi's extension API for inspecting/rewriting outbound request payloads per turn, alongside static `Model.samplingParams` in `models.json`. Per `client-surface-audit.md` §3.2 and current extension docs, in-tree main loop (`streamSimple`) honours the lever, while auxiliary/extension `completeSimple` or `ModelRegistry.stream()/complete()` calls bypass standard interactive hooks unless wrapped (`streamFn`).

### 2.2 Exact Current Gaps vs. OpenCode
| Axis | OpenCode (`350c726a`, `HS-4` Selected) | Pi (`earendil-works/pi`, Fallback) | Gap Summary |
|---|---|---|---|
| **Native MCP** | Built-in client (stdio, streamable-HTTP, SSE; prompts/resources) + `tool.execute.before` in-place `session_id` stamping. | At audited pin `ceea48f5`: **no core MCP** (requires `pi-mcp-adapter` / `@earendil-works/pi-mcp` extension). Current upstream Pi 1.0 introduced built-in `mcp.json` + QuickJS **Codemode** sandbox, which is **un-audited** in our repo. | Either extension-dependent (`ceea48f5`) or requires a new HS-1g source audit of Pi 1.0's Codemode MCP surface before relying on it for `orchestrator_*` / `memory_*`. |
| **Permission layer** | Native `ask\|allow\|deny` per tool with pattern rules; unmatched rules fall back to `ask` (auto-rejected in `opencode run`). | **No built-in `ask\|allow\|deny` permission layer** ("YOLO by default" / container-isolation posture; relies on `--tools` allowlists or third-party TypeScript `tool_call` extensions such as `pi-permission-system`). | Missing native defence-in-depth gating; container/jail is mandatory, and any tool-level gating must be written/audited as an extension. |
| **Headless JSON runner** | `opencode run --format json` + `opencode export` (known pitfalls in `opencode-p03-audit` 2026-09-24 addendum: stdin required, file stdout capture vs Bun pipe truncation, `rc=1` salvage). | `--print` (`-p`) with `--mode json` (structured JSONL event stream: steps, tool calls, token usage, cost) and `--rpc` (headless JSON-over-stdio protocol). | **No disadvantage vs. OpenCode** — Pi's `-p --mode json` / `--rpc` avoids OpenCode's Bun stdout-pipe truncation and positional re-quoting pitfalls, though EPYC's existing `toolcall_fidelity_verifier.py` / plugin wiring targets OpenCode first. |

---

## 3. Hermes (`NousResearch/hermes-agent`) Upstream Delta Audit

**2026-09-16 Baseline:** `/workspace/docs/reference/harness-candidates/hermes-evaluation-20260916.md` §2–§4, audited at `/mnt/raid0/llm/hermes-agent` @ `532a49f1` (`v2026.3.23-44`).  
**Current Upstream Check:** Targeted web audit of `NousResearch/hermes-agent` (`run_agent.py`, `hermes_cli/plugins.py`, `agent/auxiliary_client.py`, `agent/context_compressor.py`, `tools/delegate_tool.py`, `tools/session_search_tool.py`, `config.yaml`).

| # | 2026-09-16 Bypass Path / Core Patch | 2026-09-16 Finding (`532a49f1`) | Current Upstream Status | Delta Verdict |
|---|---|---|---|---|
| **1** | **Context compaction** (`agent/context_compressor.py`) | Aux `call_llm` with no `extra_body`; runs at 0.50 threshold by default. | `compression.enabled: false` disables auto-compaction. Upstream also added `auxiliary.compression.extra_body` static config (`agent/auxiliary_client.py`); dynamic `pre_llm_call` propagation to aux compressor calls is unverified. | **Config-disables cleanly** (`compression.enabled: false`); dynamic hook reach unverified |
| **2** | **Iteration-limit summary** (`max_turns`, `run_agent.py`) | When `max_turns` is hit, builds its own kwargs with no hook. | Exhausting `agent.max_turns` still triggers a final tool-less summary API call (`_handle_max_iterations()`); no observed upstream fix routing it through `pre_llm_call`, and no standalone disable switch for the summary alone. | **Unverified / still present** |
| **3** | **`flush_memories`** (pre-compression / reset / exit) | Aux `call_llm` (`>= 6` turns, always before compression/reset/exit). | Remains wired to pre-compression/reset/exit flows via the auxiliary LLM client. Setting `memory.memory_enabled: false` + `memory.user_profile_enabled: false` (and `compression.enabled: false`) disables the memory subsystem; no standalone `flush_memories: false` key and dynamic hook reach on aux calls is unverified. | **Config-disables via memory + compression off**; aux-path bypass unverified if enabled |
| **4** | **`delegate_task` children** (`tools/delegate_tool.py`) | Child `AIAgent` got no `session_id`, so fresh ID missed session-keyed plugin overrides. | Upstream added `parent_session_id` lineage (`_build_child_agent` sets `parent_session_id=parent_agent.session_id`), but each child still spawns with its own unique `session_id`; session-id-keyed plugins still miss child `session_id` unless rewritten/gated off (`delegate_task`). | **Unverified / partial** (child still gets fresh `session_id`; must gate `delegate_task`) |
| **5** | **Background memory / skill review** (`nudge_interval`) | Forked `AIAgent` every `nudge_interval` (10) turns with fresh session ID, re-sending full conversation. | Still driven by `memory.nudge_interval` and `skills.creation_nudge_interval`. Cleanly config-disabled via `memory.nudge_interval: 0`, `skills.creation_nudge_interval: 0`, `memory.memory_enabled: false`, `memory.user_profile_enabled: false`. | **Config-disables cleanly** (`nudge_interval: 0`, `creation_nudge_interval: 0`, `memory_*_enabled: false`); underlying bypass unverified if enabled |
| **6** | **`session_search` summary** (`tools/session_search_tool.py`) | Called `async_call_llm` with no `extra_body`. | FTS5 discovery/scroll/read modes run without an LLM, while summarization still routes through `async_call_llm` / `auxiliary.session_search` (supports static config `extra_body`; dynamic `pre_llm_call` reach unverified). Requires dropping `session_search` tool to guarantee zero side calls. | **Unverified / present if tool enabled** (must drop `session_search`) |
| **7** | **357-line core patch** (`register_command` + mutable `pre_llm_call`) | Local patch `532a49f1` (+357/-33 across 7 files) needed for plugin slash commands and mutable `api_kwargs` in `pre_llm_call`. | `ctx.register_command()` / `invoke_plugin_command()` **landed upstream** (`hermes_cli/plugins.py`, `plugin_command_dispatch`). **However, `pre_llm_call` still cannot mutate `api_kwargs`** out-of-the-box (acts as context/directive injection only; modifying `api_kwargs` dynamically still requires monkey-patching `AIAgent._run_agent_loop()` or a core patch, tracked upstream in `#23739`). | **Patch STILL REQUIRED** (`register_command` cleared; mutable `api_kwargs` **NOT cleared**) |

---

## 4. Part 1 Go / No-Go Gating Recommendation for Part 2

*Gating rule: Part 2 (post-stack-finalization live 27B/35B 8–10 task smoke, gated on `ORCH-FOLD-CACHE-1`) advances **OpenCode + Pi**; **Hermes** advances ONLY if all 6 bypass paths AND the core-patch requirement are clearly cleared.*

1. **OpenCode — `GO` (Advances to Part 2 as Primary Shell, gated on `ORCH-FOLD-CACHE-1`):**
   - Zero core patches; all default egress honours `chat.params` (`x_session_id`, `x_user_id`, `x_tool_mode="client"`); native `ask|allow|deny` permissions; native MCP with `tool.execute.before` `session_id` stamping; strict config/env lint passes (`compaction.auto: false`, `compaction.prune: false`, `permission.task: "deny"`, `OPENCODE_DISABLE_AUTOCOMPACT=1`, `OPENCODE_DISABLE_PRUNE=1`).
   - Open prerequisites tracked separately: `ORCH-FOLD-CACHE-1` (Part 2 gate) and `UFH-21` (manual `/compact` role-label escape).
2. **Pi (`earendil-works/pi`) — `GO` (Advances to Part 2 as Fallback Shell, gated on `ORCH-FOLD-CACHE-1`):**
   - Zero competing router, no built-in memory, clean `compaction.enabled: false` switch, `before_provider_request` payload hook, and cleaner headless JSON runner (`-p --mode json` / `--rpc`).
   - Part 2 / follow-up evaluation must account for missing native `ask|allow|deny` permissions (container mandatory) and audit Pi's MCP path (`pi-mcp-adapter` vs Pi 1.0 Codemode) if promoted.
3. **Hermes (`NousResearch/hermes-agent`) — `NO-GO` (Stays CLOSED; zero inference spent):**
   - Fails the Part 1 gate on both criteria:
     1. **Core-patch requirement NOT cleared:** Although `register_command()` is now upstream, `pre_llm_call` still cannot mutate `api_kwargs` natively (open upstream issue `#23739`), still requiring a core patch or monkey-patch for dynamic per-session `x_*` overrides.
     2. **6 bypass paths NOT clearly cleared:** `max_turns` iteration-limit summary remains unverified/present, `delegate_task` children still spawn with fresh `session_id`, and `flush_memories` / `session_search` / `nudge_interval` still rely on disabling/dropping features rather than guaranteed hook propagation.
   - Per `HS-4` and `UFH-CLIENT-SPIKE-1` Part 1 rules, **Hermes stays closed with zero inference spent**.
