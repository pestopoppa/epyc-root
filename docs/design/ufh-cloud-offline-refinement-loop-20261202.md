# UFH Track B: Cloud-Assisted Offline Refinement Loop (`UFH-OFFLINE-LOOP-SPEC-1`)

**Date:** 2026-12-02  
**Status:** Design specification (`[non-inference]`; precedes `UFH-OFFLINE-LOOP-BUILD-1`)  
**Owner Handoff:** [`handoffs/active/harness-program.md`](../../handoffs/active/harness-program.md) (`Track: harness-improvement-loop`, `UFH-OFFLINE-LOOP-SPEC-1`)  
**Builds on:** [`unified-harnessing-roadmap-20261202.md`](unified-harnessing-roadmap-20261202.md) (Track B), [`hil6-sibling-loop-implementation.md`](hil6-sibling-loop-implementation.md) (`HIL-6` Option B), [`harness-doctrine.md`](../reference/harness-candidates/harness-doctrine.md) (`HS-7` / `HS-10`), `intake-2148` (`google-research/harness2`, pattern-only adoption), `HARNESS-ULTRATERM-QUARANTINE-1` (`P12`), `AK-PM-18`, and `M-23` / `HIL-10`.

---

## 0. Scope & Non-Goals

This specification defines the governance, privacy boundary, adapted Harness^2 refinement stages, sandboxed local-model A/B evaluation gate, and sealed human-review PR bundle for **Track B** of the Unified Harnessing Roadmap: offline, cloud-assisted refinement of portable user-facing thin-shell skills and prompt addenda (`epyc-orchestrator/src/harness_loop/`).

**Explicit non-goals and standing prohibitions:**
- **Do NOT install, import, or execute `google-research/harness2`.** Track B adopts only the structural `INV` / `DOM` / `KEEP_BASE` / lesson-log patterns from `intake-2148` inside `epyc-orchestrator/src/harness_loop/`.
- **Zero auto-merge.** No loop run may commit to `main`, push to any remote, or mutate live workspace policy files; every surviving candidate terminates in a sealed PR review bundle requiring explicit human merge approval.
- **Zero interference with Track A or `HIL-1` orchestrator homes.** `AUTOPILOT_PROMPTFORGE_SCOPED_COMPOSER` (`MHS-13-IMPL-1`) owns `scripts/autopilot/species/prompt_forge.py`, while the `HIL-1` orchestrator sibling loop owns `MUTABLE_HOMES` (`3.1`–`3.6`). Track B extends `src/harness_loop/` with a distinct, strictly bounded user-facing surface without relaxing `HIL-1` invariants.

---

## 1. Mutable Surface Allowlist vs. Immutable `HS-7` Policy Forbidlist

To preserve `HS-7` re-targetability (policy survives model-freeze changes as editable documents, while mechanisms and safety boundaries stay in code) and `HIL-1` orchestrator-loop invariants (`src/harness_loop/interfaces.py`), Track B enforces a two-tier path boundary at both `ProposerView` construction and candidate pre-flight screening.

### 1.1 Track B Mutable Surface Allowlist (Narrow)

Track B introduces explicit UFH target kinds (`TargetKind.UFH_SKILL` and `TargetKind.UFH_PROMPT_ADDENDUM`) mapped strictly to portable user-facing skill and prompt-addendum files:

| Target Kind | Permitted Path Glob(s) | Owner / Shell Surface | Notes |
|---|---|---|---|
| `UFH_SKILL` | `harness/opencode-skills/<skill-slug>/SKILL.md` | OpenCode / Pi portable skill corpus | Must resolve inside `harness/opencode-skills/*/SKILL.md`; normalized `PurePosixPath` check rejects `..` traversal or symlinks escaping the allowlist root. |
| `UFH_PROMPT_ADDENDUM` | `harness/opencode-skills/<skill-slug>/references/*.md`, `harness/prompts/ufh-addenda/*.md` | Portable shell prompt addenda (non-core) | Additive task/tool guidance only; never core system templates or role definitions. |

### 1.2 Immutable `HS-7` & `HIL-1` Policy Forbidlist (Permanent Refusal)

Any candidate whose `target_path` matches the forbidlist—or attempts to edit outside the allowlist—is refused fail-closed before proposal or evaluation and logged to the loop's AP-53 rejection ledger:

1. **Top-level and repo policy documents (`POLICY_DOCUMENT_NAMES` in `src/harness_loop/interfaces.py`):**
   - `AGENTS.md`, `CLAUDE.md`, `HARNESS_RUN_POLICY.md` (permanently forbidden across both `HIL-1` and Track B).
   - Root/nested `SKILL.md` outside `harness/opencode-skills/<skill-slug>/SKILL.md` (i.e., `policy_document_reason()` continues to block `SKILL.md` and `skills`/`.skills` paths for `HIL-1` `MUTABLE_HOMES` `3.1`–`3.6`, and Track B only unlocks `harness/opencode-skills/<skill-slug>/SKILL.md` when explicitly running under `TargetKind.UFH_SKILL`).
2. **Safety hooks, plugin enforcement, and mutation guards:**
   - `harness/opencode-plugin/` (including `tool.execute.before`, `chat.params` header/payload guards, and permission enforcement).
   - `src/autopilot_core/mutation_guards.py`, `src/harness_loop/`, `src/security/control_token_neutraliser.py`, `src/repl_environment/knowledge_fence.py`, and `scripts/security/`.
3. **Orchestrator-layer `HIL-1` homes & frozen runtime configs:**
   - `MUTABLE_HOMES` (`3.1`–`3.6`) remain governed exclusively by the `HIL-1` sibling loop (`SiblingLoopDriver`), never modified by Track B.
   - `3.7` (runtime skill creation/loading inside orchestrator) and `3.8` (`HS-4` "not rebuilt" features) remain non-mutable in `HIL-1` (`ProposerView.__post_init__` continues to reject `home not in MUTABLE_HOMES` for `HIL-1` runs; Track B uses a separate UFH scope validator that never weakens `HIL-1` checks).
   - `orchestration/model_registry.yaml`, `orchestration/runtime_flags.spec.yaml`, and client compaction/memory settings (`compaction.auto`, `compaction.prune`, `x_memory`) are immutable to the loop.

---

## 2. Two-Phase Trace Ingestion & Privacy Contract

Every trajectory ingested into the offline refinement loop passes through a fail-closed two-phase admission and privacy gate before a `ProposerView` is assembled or sent across `EgressClearance`.

### 2.1 Phase 1: Frozen Non-Sensitive Benchmarks + Read-Only Historical OpenCode Sessions

Phase 1 admits only two non-personal, read-only sources:

1. **Frozen Runnable Benchmarks (Quarantine-Enforced):**
   - Sources: frozen evaluation/tuning benchmark JSONL/JSON splits (`SplitRef` with disjoint `train` / `validation` / `arrival` / `test` `qids` enforced via `splits_disjoint()`).
   - **Mandatory `HARNESS-ULTRATERM-QUARANTINE-1` / `P12` Admission Filter:** Every benchmark task row MUST pass `src/autopilot_core/artifact_admission_prefilter.py` and `src/autopilot_core/learning_exclusions.py` before ingestion. Rows flagged `coding_baseline`, `quarantine_only`, `training_admissible=false`, empty `source_license_spdx`, or matching quarantined SWE-smith / `tasksmith-*` (`tasksmith_gap_v1..v4` / UltraTerminal overlap) IDs are rejected fail-closed with zero exceptions.
   - No `test` or `arrival` split traces may ever enter `ProposerView` (`SiblingLoopDriver` split-disjointness invariant).

2. **Read-Only Historical Non-Sensitive OpenCode DB Sessions:**
   - Source directory: `/mnt/raid0/llm/opencode-db/*.db` (symlink to `/mnt/raid0/llm/opencode/readonly/`, containing hourly `sqlite3 .backup` copies such as `host-daniele.db`, `epyc.db`, `sangha.db`, `twyne.db`, mode `0444`, `journal_mode=DELETE`).
   - **Strict URI Read-Only Connection:** Every SQLite handle MUST open with `sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)` (and assert the resolved path is inside `/mnt/raid0/llm/opencode-db/` or `/mnt/raid0/llm/opencode/readonly/`). Opening live OpenCode SQLite files is strictly forbidden.
   - **Schema Contract:** Extract only from `session`, `message`, and `part` (`message.data` and `part.data` JSON payloads). Do **not** read `event` (ephemeral streaming change-feed pruned by the event reaper).
   - **Phase 1 Non-Sensitive Filter:** Only explicitly tagged non-sensitive / benchmark / synthetic dev sessions (`is_personal == False` and zero workspace-secret hits) are eligible in Phase 1; untagged or personal sessions are dropped before leaving the adapter.

### 2.2 Phase 2: Fail-Closed `allow_personal_traces` + Local Pre-Egress PII/Secret Scrubber

Personal or sensitive historical sessions are blocked by default and require two independent local gates before any byte can reach `EgressClearance` (`src/harness_loop/transport.py`):

1. **Fail-Closed Opt-In Flag:**
   - `allow_personal_traces: bool = False` (hardcoded default `False` in the trace adapter config and CLI). When `False`, any session not explicitly proven non-sensitive in Phase 1 is skipped and counted under `excluded_personal_count` without reading `part.data` text into `ProposerView`.
2. **Local Pre-Egress PII / Secret Scrubber Gate (Required Prerequisite for `allow_personal_traces=True`):**
   - Runs **100% locally** on EPYC prior to `ReferenceEditorProposer.build_request()` and prior to `require_clearance(egress_clearance, egress, instance_ids)`.
   - Redacts or rejects traces containing: API keys/tokens (OpenAI/Anthropic/GitHub/Bearer/JWT/AWS patterns), SSH/PEM private keys, `.env` secrets, host/user filesystem paths containing local usernames (`/home/<user>/`), email addresses, IPv4/IPv6 internal host identifiers, and internal URLs/credentials.
   - Any trace where a scrubber rule detects an unredactable secret or fails deterministic verification is **dropped**, never partially forwarded.
3. **Egress Clearance Binding (`P3 caution 2`):**
   - Any non-local call (`egress != LOCAL_EGRESS`) requires a human-issued `EgressClearance(egress, suite_id, cleared_by, instance_ids)` passed to `ReferenceEditorProposer`. Missing or mismatched `EgressClearance` raises `EgressRefused` at construction before any network call is attempted.

---

## 3. Adapted Harness^2 (`intake-2148`) Stages over `src/harness_loop/`

Track B runs as an operator-triggered offline cycle extending `src/harness_loop/` (`SiblingLoopDriver`, `ReferenceEditorProposer`, `substrate`), reusing the shared `src/autopilot_core/mutation_guards.py` and AP-53 ledger without modifying AutoPilot.

### 3.1 Stage 1: Outcome-Free `HIL-12` `ProposerView` & Tripwire Guard

1. **Index-Only `ProposerView` (`HIL-2` item 7 & `HIL-12`):**
   - Traces are mapped into `TraceRef(trace_id, role, events, excerpt)` where `events` carry only mechanical `HIL-12` L2 deviation/telemetry categories (e.g., `tool_error`, `truncation`, `retry_loop`, `schema_mismatch`, `skill_not_invoked`, `fallback`) and tool names.
   - `selection_rule` is explicitly populated (e.g., `"mechanical_deviation_sample_v1:seed=42"`).
   - **Zero-Outcome Invariant:** `outcome_keys_in()` scans every trace record at any depth for `OUTCOME_KEYS` (`score`, `success`, `passed`, `correct`, `reward`, `feedback`, `judge`, `verdict`, `label`, `gold`, `answer`, `expected`, `rubric`, `accuracy`, `outcome`); `ReferenceEditorProposer.build_request()` also refuses any `TraceRef.events` literal matching `OUTCOME_KEYS`.
   - **AP-53 Score-Free History:** Prior rejected diffs for the target path are rendered via `substrate.render_rejections_for_proposer()` (`include_scores=False`).
2. **Tripwire & Canary Enforcement:**
   - Before any cloud transport call, `tripwire(texts, markers)` scans every string bound for the proposer (`view.context_texts()` and the rendered prompt) against `answer_markers` plus `DECOY_CANARY` (`"HIL-DECOY-RUBRIC-CANARY-5e1d"`).
   - Any hit raises `TripwireTripped`, aborts the cycle immediately, and logs a `TripwireTripped` event to the loop journal.

### 3.2 Stage 2: Dual-Lens Cloud Proposals (`INV` + `DOM`) & `KEEP_BASE` Composer

Using `ReferenceEditorProposer` (with `EgressClearance`, `LOCAL_EGRESS` forbidden for cloud frontier seats, and `family_correlation_note` / `FamilyCorrelationRefused` checked against the judge family), the cloud stage produces two scoped proposals and composes one candidate:

1. **Dual-Lens Scoped Proposers (Pinned `EditorMetaPrompt`):**
   - **`INV` (Process / Invariant Lens):** Proposes edits addressing procedural, tool-ordering, verification, error-recovery, and instruction-adherence mechanics observed in `TraceRef.events`; explicitly prohibited from inventing domain facts or task-specific answers.
   - **`DOM` (Domain / Task Lens):** Proposes edits addressing domain conventions, schema/CLI syntax, and tool-invocation factual cues grounded in `TraceRef.excerpt`; explicitly prohibited from altering general workflow/process invariants.
2. **`KEEP_BASE` Composer:**
   - Receives `incumbent_text`, the valid `INV` candidate, the valid `DOM` candidate, and `view.rejected_history`.
   - Outputs one action in `{MERGE, ADOPT_INV, ADOPT_DOM, KEEP_BASE}`, the full candidate text (when not `KEEP_BASE`), and mandatory **decision lines** using the exact format:
     ```text
     kept|revised|dropped -> <edit summary> -> evidence(<count>) [trace_id@event_or_moment]
     ```
     Every `kept` or `revised` edit must cite at least one trajectory moment (`evidence(count >= 1)`) from `ProposerView.traces`.
3. **1-Retry-Then-Inherit Fallback & Token/Cost Cap:**
   - If `INV`, `DOM`, or the composer returns unparseable JSON (`ParseReport.status in {"unparseable", "empty", "no_response"}`), fails schema validation, or omits required decision-line citations, the stage retries **at most once**; on a second failure it inherits the incumbent (`KEEP_BASE`).
   - **Token/Cost Cap:** Every cloud call is wrapped by a per-cycle `max_cloud_tokens` and `max_cloud_usd` budget. Token counts are recorded via `token_count_from_usage(..., seat="proposer"|"meta")` (preserving `None` when uncaptured, never fabricating `0`). Exceeding the cap halts further cloud calls for the cycle and falls back to `KEEP_BASE`.
4. **Pre-Flight Static Screening:**
   - Any non-`KEEP_BASE` candidate is screened through: (a) Track B allowlist + `HS-7` forbidlist check, (b) `substrate.mutation_risk_gate_reason` / `screen_static_safety` (`src/autopilot_core/mutation_guards.py`), (c) `substrate.leakage_reason` (MHS-3 fail-closed eval leakage guard), and (d) `prompt_interference_lint` (MHS-15 recorded). Rejections append to the loop's AP-53 ledger.

### 3.3 Stage 3: Structured Lesson Log (`AK-PM-18` Schema & Write-Side Lint)

Each cycle emits at most one structured lesson record (`lesson_entry.json`) alongside the candidate decision (schema and write-side lint only; no automatic read-side retrieval injection before validated A/B evidence):

- **Schema:**
  - Either explicit `{"status": "NO_ENTRY", "reason": "<str>"}` (mandatory when `KEEP_BASE`, inconclusive, or confounded), **or** a single lesson entry:
    - `lesson_id`: immutable content-addressed or cycle-scoped ID.
    - `cue`: concrete triggering context / mechanical deviation pattern (non-empty).
    - `lesson`: concise rule naming the modified component/skill slug (non-empty).
    - `per_edit_verdict`: one of `{"helped", "hurt", "no_observed_effect", "confounded"}` (`"confounded"` required whenever multiple skills/components changed without an isolating single-edit arm).
    - `evidence`: non-empty list of `{run_id, attempt_id, verdict}` resolving to loop journal / attempt-ledger rows.
    - `confidence`: bounded calibration tag (`"low" | "medium" | "high"`).
    - `supersedes`: optional prior `lesson_id` (revisions append a new entry with `source_run_ids` and `trigger_run_id`; never mutate or overwrite prior entries).
- **`AK-PM-18` Write-Side Lint (Fail-Closed Rejection):**
  - Rejects any non-`NO_ENTRY` record with an empty `cue`, empty `lesson`, empty `evidence`, unresolved journal `run_id`/`attempt_id`, or **confounded-only evidence** (all evidence rows marked `"confounded"` or lacking an isolating paired comparison).
  - Keep/revert remains strictly decoupled from lesson attribution (`claim_grade = "observation"`, never a `ClaimTuple` or auto-promoted belief).

---

## 4. Sandboxed Local-Model A/B Gate

Candidates surviving Stage 2 pre-flight screening are evaluated offline on the **validation** split against the unmodified incumbent arm using the local served model under strict sandbox and isolation controls.

### 4.1 Headless Client & Air-Gapped Execution Contract

| Control | Required Setting / Mechanism | Enforcement Point |
|---|---|---|
| Headless thin-shell client | `opencode run --format json` (primary) or `pi` headless fallback | Local A/B runner wrapping `Evaluator` |
| Client compaction disabled | OpenCode: `compaction.auto=false`, `compaction.prune=false` (`OPENCODE_DISABLE_AUTOCOMPACT=true`, `OPENCODE_DISABLE_PRUNE=true`); Pi: `{"compaction": {"enabled": false}}` | Headless client config + pre-run assertion |
| Client memory disabled | `x_memory="off"` in `/v1/chat/completions` payload (`x_tool_mode="client"`) | Request builder + payload echo check |
| Eval fence armed | `eval_fence=True` via `substrate.fenced_eval_request()` and verified via `substrate.require_fence_active(echo)` | Both incumbent and candidate arms |
| Air-gapped egress | `scripts/security/egress_arena_preflight.py` preflight PASS prior to arm execution (zero LAN/internet route in `unshare -Urn` or verified loopback fallback policy) | Sandbox preflight before evaluation |
| Infra identity parity | `collect_infra_fingerprint()` + `compare_infra_fingerprints(cand, ref)` | `NON_COMPARABLE` refuses verdict (`UNVERIFIED`) |
| Live inference guard | Refuses live local inference unless `WINDOW_CONFIRMED=1` (dry-run mocks allowed in CI without flag) | CLI / runner entrypoint |

### 4.2 `M-23` / `HIL-10` Per-Model Cell Readout & Decision Rule

Evaluation emits one native readout row **per `(role, model_pin, prompt_version_sha256)` cell**. **Pooling across models or roles is strictly forbidden.**

Each cell records:
1. **Paired pass@1 delta + 95% Bootstrap CI:** paired per-item outcomes (`item_outcomes`), `incumbent_pass_at_1` (`skill-off`/incumbent baseline), `candidate_pass_at_1`, paired delta, bootstrap 95% CI (default 1,000 task-level resamples), and exact discordant McNemar / `PairedWinShare` counts (`wins / discordant`).
2. **Ceiling-limited tag (`M-23` clause 9):** cells with incumbent pass rate `>= 0.95` are tagged `ceiling_limited=True` and excluded from negative-cell denominators while remaining in the report.
3. **Tool-call delta & `SKILL.md` adoption:** mean/median tool calls per item (incumbent vs. candidate) and observed `SKILL.md` invocation/adoption count (`treatment_fired`, `HIL-2` item 12).
4. **Cloud + Local Token Cost (`TokenCount` per seat):** `uncached_prefill`, `decode`, and `cached_prefill` separated across `proposer`, `meta` (composer), `judge` (if used), and `solver` seats; uncaptured counts remain `None`, never coerced to `0`.
5. **Decision Rule (`IncumbentWinsTies`):**
   - Incumbent carries the burden of proof (`IncumbentWinsTies(margin)` or `PairedWinShare(alpha, min_win_share)`). Ties, CI spanning zero below declared margin, `NON_COMPARABLE` infra, or failed safety/egress/fence checks keep the incumbent (`KEEP_BASE`).
   - All decisions carry `claim_grade="observation"` unless backed by an explicit human-ratified `protocol_id`.

---

## 5. Human-Review PR Bundle Format

Every completed cycle (whether `keep` candidate ready for human review or `keep_base`) writes an immutable, content-addressed review bundle directory under `artifacts/ufh-offline-loop/<cycle_id>/`:

```text
artifacts/ufh-offline-loop/<cycle_id>/
├── patch.diff            # Unified git diff scoped strictly to §1.1 allowlist (empty with header comment on KEEP_BASE)
├── ab_readout.json       # Per-model M-23/HIL-10 cell metrics, infra fingerprints, fence echoes, decision grade
├── decision_lines.md     # Composer action (MERGE|ADOPT_INV|ADOPT_DOM|KEEP_BASE) + kept|revised|dropped -> edit -> evidence(count)
├── lesson_entry.json     # Validated AK-PM-18 lesson record or explicit NO_ENTRY
├── cost_summary.json     # Per-seat TokenCount breakdown (cloud proposer/composer + local solver) and USD/cap accounting
└── manifest.sha256       # Standard sha256sum manifest covering all 5 sibling files + cycle/arm pins
```

### Governance & Zero Auto-Merge Rule

- **Zero Auto-Merge:** `src/harness_loop/` has no write/commit/push permission against any git branch or live `harness/opencode-skills/` working tree. Applying `patch.diff` requires an operator/human reviewer to inspect `decision_lines.md`, `ab_readout.json`, `lesson_entry.json`, and `cost_summary.json`, verify `sha256sum -c manifest.sha256`, and manually apply/merge via standard git review.
- **Manifest Verification:** Any missing file, checksum mismatch in `manifest.sha256`, unpinned `ArmSpec` field (`ARM_PIN_FIELDS`), or missing `eval_fence="active"` echo marks the bundle `INVALID_FOR_REVIEW` and blocks PR submission.
