# Unified Harnessing Roadmap — Thin Shell, Server-Side Compaction, Track A (`MHS-13`), and Track B (Cloud-Assisted Offline Loop)

**Date:** 2026-12-02  
**Status:** Operator-approved (2026-12-02)  
**Owner Handoffs:** [`handoffs/active/harness-program.md`](../../handoffs/active/harness-program.md), [`handoffs/active/autopilot-program.md`](../../handoffs/active/autopilot-program.md)  
**Builds on:** [`hs4-shell-and-orchestrator-features-20260916.md`](hs4-shell-and-orchestrator-features-20260916.md) (`HS-4`), [`hermes-evaluation-20260916.md`](../reference/harness-candidates/hermes-evaluation-20260916.md), [`harness-doctrine.md`](../reference/harness-candidates/harness-doctrine.md) (`HS-7`/`HS-10`), [`hil6-sibling-loop-implementation.md`](hil6-sibling-loop-implementation.md) (`HIL-6` Option B), and `intake-2148` (`google-research/harness2`, pattern-only adoption).

---

## 1. Pre-Verified Compaction & Memory Control Matrix

| Candidate | Disable Compaction | Disable Memory / Profile | Competing Router? | Bypass / Patch Surface | Current EPYC Status |
|---|---|---|---|---|---|
| **OpenCode** | `compaction.auto: false`, `compaction.prune: false` (or `OPENCODE_DISABLE_AUTOCOMPACT=true`, `OPENCODE_DISABLE_PRUNE=true`) | None built in | **None** | Default egress honors `chat.params` (`sessionID` native) and `tool.execute.before`; zero core patches. Open check: `UFH-21` manual `/compact` role-label laundering. | **Selected shell (`HS-4`, 2026-09-16)**; pinned `/mnt/raid0/llm/harness/opencode`, plugin `harness/opencode-plugin/`, read-only hourly DB backups `/mnt/raid0/llm/opencode-db/`. |
| **Pi** (`earendil-works/pi`) | `{"compaction": {"enabled": false}}` in `~/.pi/agent/settings.json` or `.pi/settings.json` (or `/autocompact`) | None built in | **None** | Cleanest orthogonality; `before_provider_request` supports payload rewriting. Gap: no native core MCP client or built-in `ask\|allow\|deny` permission layer (extension required). | **HS-4 Fallback** (dormant monitor `M5` opens docs review on Pi-vs-OpenCode comparison). |
| **Hermes** (`NousResearch/hermes-agent`) | `compression.enabled: false` (`~/.hermes/config.yaml`) | `memory.memory_enabled: false`, `memory.user_profile_enabled: false`, `nudge_interval: 0`, `skills.creation_nudge_interval: 0`, drop `session_search`, gate `delegate_task` | No router, but child `AIAgent` delegation + aux LLM callers | 2026-09-16 audit (`532a49f1`) found **6 side-channel LLM call paths** bypassing `pre_llm_call` overrides, a 357-line core patch for slash commands, and session re-keying on compaction. Delta check against current upstream included in `UFH-CLIENT-SPIKE-1` Part 1. | **Closed NOT SELECTED (`HS-4`, 2026-09-16)**; features moved into `epyc-orchestrator` (`HS-4 §3.1–3.6`). |

### Core Architectural Rule
**The orchestrator is the single owner of shared context, memory, and intelligent compaction.** Any user-facing thin shell MUST run with client-side auto-compaction and built-in client memory disabled, delegating compaction to the orchestrator's session-keyed, prefix-preserving fold cache (`ORCH-FOLD-CACHE-1`, `HS-4 §3.6`) so client and orchestrator never double-compact or thrash `llama-server` KV prefix caches.

---

## 2. Two-Layer Split & Two Improvement Tracks

1. **User-Facing Thin Shell** (OpenCode primary; Pi fallback; Hermes upstream delta check):
   - Owns interactive TUI/UX, local file/shell/git tool execution, portable `SKILL.md` triggers, and client-side permission prompts.
   - Connects over `/v1/chat/completions` (`x_session_id`, `x_user_id`, `x_tool_mode=client`, `x_memory`) + MCP (`memory_*`, `orchestrator_delegate`).
2. **`epyc-orchestrator` (Single Brain & Context Owner):**
   - Owns model routing, escalation, multi-model dispatch, shared context + session-keyed fold cache, and unified memory/retrieval.
3. **Track A — Orchestrator Harnessing (`MHS-13-IMPL-1`):**
   - Prioritized first (orchestration layer underpins the user-facing harness; build & unit-test offline while `autopilot-loop-hold` stays `launch_only: true` and compute is reserved for kernel sessions).
   - Wires the completed `MHS-13` design addendum into `scripts/autopilot/species/prompt_forge.py` behind default-off `AUTOPILOT_PROMPTFORGE_SCOPED_COMPOSER=0`: dual-lens `INV`/`DOM` scoped proposals, `KEEP_BASE` composer with `kept|revised|dropped -> edit -> evidence(count)` lines, retry-once-then-inherit fallback, deduplicated pre-flight validator reusing `src/autopilot_core/mutation_guards.py` + `AP-54`/`AP-55` + `MHS-8` screen-stamp, and removes the `EV-14F` `"Analyze the failure cases"` presupposition.
4. **Track B — User-Facing Cloud-Assisted Offline Loop (`UFH-OFFLINE-LOOP-SPEC-1`, `UFH-OFFLINE-LOOP-BUILD-1`):**
   - Extends `epyc-orchestrator/src/harness_loop/` (`HIL-6` Option B sibling loop, reusing `ReferenceEditorProposer`, `EgressClearance`, `TripwireTripped`, `DECOY_CANARY`, AP-53 score-free rejection ledger, and seams `S1–S5`) — explicitly **not** running `google-research/harness2`.
   - Cloud frontier model proposes/composes edits offline over frozen benchmark traces (respecting `P12` UltraTerminal quarantine) + read-only historical non-sensitive `/mnt/raid0/llm/opencode-db/*.db?mode=ro` sessions (gated by `allow_personal_traces=False` + future local PII/secret scrubber before personal usage).
   - Sandboxed local-model headless A/B gate (`egress_arena_preflight.py`, `compaction.auto=false`, `x_memory=off`, `eval_fence=true`, per-model `M-23` cell readout) produces a sealed patch/PR review bundle for explicit human merge approval (zero auto-merge).

---

## 3. Execution Order (Non-Inference First)

1. **`MHS-13-IMPL-1`** (`autopilot-program.md`, `[non-inference]`, TOP PRIORITY): harden PromptForge mutation surface + `EV-14F` presupposition fix behind default-off flag.
2. **`ORCH-FOLD-CACHE-1`** (`harness-program.md`, `[non-inference]`): session-keyed prefix-preserving fold cache in `src/context_compression.py` + `openai_compat.py` behind default-off `session_keyed_fold_cache`.
3. **`UFH-OFFLINE-LOOP-SPEC-1`** (`harness-program.md`, `[non-inference]`): detailed governance & architecture spec for Track B.
4. **`UFH-CLIENT-SPIKE-1` Part 1** (`harness-program.md`, zero-inference half): OpenCode vs. Pi vs. Hermes upstream 6-bypass-path delta audit.
5. **`UFH-OFFLINE-LOOP-BUILD-1`** (`harness-program.md`, `[non-inference]`): MVP read-only trace adapter, scoped cloud composer, and `--dry-run` PR-bundle emitter in `src/harness_loop/`.
6. **Deferred until hardware/stack finalized:** `UFH-CLIENT-SPIKE-1` Part 2 (live 27B/35B tool-call & `SKILL.md` smoke), AutoPilot relaunch (after v11 promotion + second MI210 + hold lift), and Track B first live pilot.
