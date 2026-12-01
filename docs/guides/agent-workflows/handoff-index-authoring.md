# Handoff Index Authoring

Extracted 2026-07-30 from CLAUDE.md (authoring-time-only content; AFC-P6 restructure).
**Rewritten 2026-08-10** — the thin-row contract replaces task extraction.

## The row contract

An index is a **dispatch surface**: it answers *where is this work and what is the next step*, in as
few lines as possible. It is not a status report and not an evidence ledger.

Exactly one table shape, in every domain index:

```
| ID | Track | Handoff | Next action | Deps |
|----|-------|---------|-------------|------|
| INF-07 | deepseek v4 flash 0731 dspark | [<handoff>.md](<handoff>.md) | Q8 baseline on production v8 before any kernel work | — |
```

- **`ID`** — `<DOMAIN>-NN`, stable and never reused. Cite the ID, not a line number: line anchors rot
  within hours of an ordinary edit wave (measured: 12 of 22 rots in ~3 hours,
  `scripts/coordination/backlog_row_check.py`). Retiring a row retires its ID with it.
- **`Track`** — short human label, the sub-area within the domain.
- **`Handoff`** — exactly one markdown link to the owning handoff.
- **`Next action`** — one imperative line, **≤ 140 characters**. Seed it from the handoff's own first
  open dispatchable task. **Not** status, **not** history, **not** evidence.
  **Re-pointing it to a different target? Put the reason in the commit message, never in the row:**
  `Repoint-Reason: INF-06: <why the previous target was abandoned>` (one line per row).
  `scripts/handoffs/build_handoff_timeline.py` records every re-point (old text, new text, reason) in
  `data/handoff_timeline.json` → `next_action_repoints`, so the next session does not re-walk a
  rejected path. Without the line, the reason falls back to the commit subject, which is weaker.
- **`Deps`** — bare IDs, comma-separated, or `—`. These are the graph edges; a renderer needs nothing else.

**Escape any literal `|` inside a cell as `\|`.** The checker splits on unescaped pipes.

## The three rules that keep it thin

1. **One owner.** Every active handoff appears in **exactly one** index, in exactly one row. Cross-domain
   relevance is a `Deps` edge or a line in `## Cross-domain` — **never a second row.** Duplication was
   measured at 78 of 172 handoffs (45%) before this contract; one fact then cost N edits and drifted N ways.
2. **Status is generated, never written.** Open/closed counts, `last_advanced`, blocked and guarded counts
   come from `scripts/handoffs/index_state.py` into `handoffs/active/.index-state.json` and the rollup
   block in the master index. Hand-written status is what rots.
3. **History leaves the index.** Closed rows, superseded narration, and retracted content move to
   `handoffs/archived/<index>-history-through-YYYY-MM-DD.md` with a "historical ledger only" banner.
   Delete the row from the index; never strike it through in place.

## Measurement tasks carry a stop rule

A handoff checkbox that launches a measurement includes a `Stop rule:` field — question, expected effect versus sample-size error, checkpoints, stop-on-answer and stop-on-futility (formal-gate cells: futility-only). It lives in the handoff task, never in the index row. Canonical: [`measurement-sufficiency.md`](measurement-sufficiency.md).

## Box grammar, placement and lifecycle (handoff standard, 2026-11-19)

Rows say *which handoff*; boxes say *which task*. A box is the task record the dispatcher selects
(`scripts/coordination/taskflow/select.py`) from the generated `handoffs/active/.box-index.json`
(gitignored, rebuilt on read by `scripts/handoffs/box_index.load()`; `index_state.py --box-index`
writes it). Canonical spec: `/mnt/raid0/llm/tmp/dispatcher-redesign-20261119/HANDOFF-STANDARD.md` of the 2026-11-19 dispatcher redesign, binding
operator decisions 1-6.

```
- [ ] **<ID>** [<class>] <imperative task text, one sentence>
      · done when: <test command | file+field | tick verdict text | row PASS>
      · gate: <ID, ROW-ID, ROW#track | none>        · inputs: `<path>` `<path>`
      · tier: haiku|sonnet|opus|luna|terra|sol (optional)   · owner: <track|session> (optional)
      inference only: · model · build · harness · metric(dir) · rule · region · est <N s from <run>>
      · stop rule: <question / effect vs error / checkpoints / stop-on-answer / futility>
```

- **ID** — the first token inside the leading bold, unique in the repo, never reused. Legacy
  `**ID — title**` headlines parse the same way (`task_lint_core.head_id`, the one shared rule).
- **class** — `non-inference | inference | operator-decision | roll-up | blocked-external`; the
  `[class]` tag on the first line, or a `· class:` continuation on a legacy box.
- **done when** — REQUIRED on every new or touched box. `index_state.py --check` runs the
  diff-scoped gate: a box whose first line is new without a literal `done when` FAILS the commit;
  an edited legacy box is judged by rubric field a; untouched legacy boxes only warn. A draft with no
  done-condition carries `NEEDS-OWNER`. A parent whose children carry the work is a roll-up.
- **gate** — IDs only (box, row, or `ROW#track`). Blocked is DERIVED from open gates; prose
  prerequisites ("after X lands") are a lint failure. An unknown ref is lint `g-gate-unknown`.
- **States** — `[ ]` open; `[x] ✅ YYYY-MM-DD [belief: …|no-belief: …] <verdict>` done (the ONE
  suffix); frozen = `· ❄ frozen until: <event|ID>` on the box, a `❄ frozen until:` line under a
  `## Track:` heading, or `**Status**: FROZEN` for the whole file (frozen is its own bucket, never
  open); roll-up = `[roll-up]` or `· roll-up:`; partial = parent stays `[ ]`, `/log` adds a child.
  `[~] [>] [!]` are retired (Stage C, C7): they are not boxes, `--check` reports them as LEGACY-MARKER and
  `handoff_migrate.py` rewrites them (closed findings -> `## History`, anything else -> `[ ]` + NEEDS-OWNER).
- **Placement** — open boxes live ONLY under their track's `### Backlog`, in priority order (top =
  next). A file without `## Track:` is one implicit track with its `### Backlog` after the header.
  An open box anywhere else (History, Done, prose sections) is flagged `outside-backlog`; a box
  inside a code fence is an example and is never indexed.
- **Identity** — the first line's `text_sha` is the task's identity. Never edit a published first
  line: `publish_row.py` refuses a rowflow-bound box whose first line changed.

| Operation | Tool |
|---|---|
| add a box | `scripts/handoffs/handoff_box.py add --file F --track T --id ID --class C --text … --done-when …` |
| split / refine / gate / freeze | `handoff_box.py split|refine|gate|freeze` (never edits a first line) |
| tick | `scripts/coordination/churn/wrapup.py` (belief required; verdict required for a result tick); `/log` for checkpoints |
| see the parsed view | `python3 scripts/handoffs/task_lint.py dispatch FILE.md [--json]` |
| next dispatchable box | `python3 scripts/coordination/taskflow/select.py` |
| create a handoff | `python3 scripts/handoffs/new_handoff.py <slug> --row <ID> --domain <d>` (§2.1 anatomy) |
| move a whole track out (> 6,000 lines or > 3 tracks) | `handoff_box.py split-file --file F --track T --to <new-slug>` (writes `handoffs/active/.moves.jsonl`; rowflow rows repoint by `text_sha`) |
| compact old ticks (operator-invoked `/wrap-up` sweep only) | `handoff_compact.py F --audit <closure_audit.json>` (ticked boxes older than 30 d -> one `### Done` line; full blocks -> `handoffs/archived/`) |
| proposals (LLM rewrite children) | written by `propose_rewrites.py`; accept / edit / reject at wrap-up (`handoff_box.py reject`) |
| operator holds | `handoffs/active/holds.yaml` only (the single exclusion source; fails closed) |

**Rows are generated (Stage C, C6).** Each domain index carries a generated table built from each handoff's
`**Row**` / `**Domain**` header and its top dispatchable box. Until the 7-day criteria
(`stale_next_action.py --compare-generated`) pass, the hand rows below stay authoritative; after the hand-row
drop the header IS the row declaration and a hand-written row is a `--check` error.

**Limits** (operator decision 4; reported by `--check` / `.box-index.json` `limits`): ≤ 60 open boxes
per track, ≤ 24 continuation lines per box (else roll-up + children), ≤ 4,000 lines per handoff
(compact `## History` first), split by track past 6,000 lines. These supersede the line-count bands
below for new authoring; the bands remain the measured history of why.

## Promote or inline? (a checkbox vs its own handoff + row)

Derived 2026-09-16 (RTG-46) on the *shape* of intake-1309#record's table, with **our own constants**.
The "size" is a top-level checkbox's line count: the box line plus its indented continuation lines.
Measured over the 1,635 open top-level boxes in 173 active handoffs:

| Lines | Open boxes | Handoffs | Rule |
|---|---|---|---|
| 1–3 (≤ p50) | 919 | 149 | **Inline.** Promote only on the isolation criterion (4). |
| 4–11 (≤ p90) | 562 | 86 | **Inline** unless a signal from (2) applies. |
| 12–31 | 136 | 43 | **Ambiguous band**: apply (2), then the tie-break (3). |
| ≥ 32 (≥ p99) | 18 | 11 | **Promote.** A box this long is already an embedded handoff. |

(Continuation-line percentiles for open boxes: p50 3, p75 6, p90 11, p95 16, p99 32, max 160. Only
70 of 1,635 open boxes carry nested sub-boxes. Re-measure with the same definition before changing
these bands. Do not use intake-1309#record's 10/40 constants: they are unmeasured and count Lean proof lines.)

1. **Size metric.** Use the table above.
2. **Promotion signals for the ambiguous band.** Any one is enough:
   - it has, or needs, its own nested sub-boxes;
   - another row would list it in `Deps`, or it waits on a different row than its parent does;
   - a different session or lane would own it;
   - it keeps accumulating narrative or evidence inside the box, which is history living in a row
     in all but name;
   - other handoffs link to it specifically.
3. **Tie-break: promote when unsure.** intake-1309#record inlines when unsure because an uploaded theorem is
   immutable and an inlined lemma can still be promoted later. That asymmetry does not hold here:
   our rows and handoffs are freely editable and deletable, so both directions can be undone. What
   stays asymmetric is **visibility**. An inlined item has no graph node, so it gets no `readiness`,
   no liveness and no `Deps` edge, and a wrong inline fails silently. A wrong promotion shows up as a
   tiny node on the hub. Fold it back when that happens: a handoff with ≤ 2 checkboxes is a
   candidate to inline (10 of 173 active handoffs on 2026-09-16).
4. **Failure isolation, independent of reuse.** Promote at any size when the item can be *blocked
   on something its parent is not*, or its failure must not stall the parent. `readiness` is
   derived per node, so a gate on an inline box either blocks the whole parent or is invisible —
   unless the parent is a folded handoff with **per-track gates** (below).

5. **Splitting an existing handoff needs a stated justification (operator, 2026-11-07).** A split
   is allowed only when it is justified and indispensable — a different owner, a different gate, or
   a first screen that no longer answers "what next?" — and the reason goes in the split commit.
   Size alone is not one (see the compaction rule in the wrap-up routine: move completed detail to a
   sibling instead). Worked example: `95bb8998b`/`af8a96c7f` split kernel-champion-and-promotion into
   the AKX program (workspace-a6), the v11 checklist (main-inf22) and ws58 calibration, by owner.
6. **"No owner" is never a decline reason (operator, 2026-11-07).** An orphaned box, or a stale lane's
   box, is *adopted* by the session whose handoff it sits in (or routed to a named owner) — never
   declined or dropped because nobody claims it. 38 orphans were adopted on that rule in the 11-07 split.

### Per-track gates in a folded handoff (route 1b)

A folded handoff has one `## Track: <name>` section per source. A track declares its own gates with
exactly one marker inside its section, conventionally the line under the heading:

```markdown
## Track: kv-prefix-fork-and-paged-attention
<!-- gate: INF-65, BRF-T2-1 -->
```

Each ref is an index **row id** (gates while that row's handoff has dispatchable work, the same test
as a `Deps` cell), a **track ref** `<ROW>#<track>` (gates while that one `## Track:` of a track-gated
handoff has dispatchable work — route 1b uses it when a handoff and the handoff it gated land in the same
file, where the row id would gate the file on itself) or a **task id** (gates until every box headed
`**<id>**` is ticked); `<!-- gate: none -->` declares the track ungated. `index_state.py` then derives `readiness` per track: a marked track is
blocked only by its own gates, an unmarked track and boxes outside every track inherit the row's
`Deps`, and the node is `ready` if any track is ready. A handoff with no marker at all is computed
exactly as before. `--check` reports `BAD GATE` for an unknown ref, a track ref whose row has no such track,
or a second marker in one track.

## What this replaces, and why

The previous contract required indices to *"extract all outstanding tasks from linked handoffs, ordered
by priority and dependency"*. With ~1,300 open checkboxes across ~172 active handoffs that is
unmaintainable by hand, so rows degraded into narration: a single cell reached ~2,000 characters, one
index preserved a **retracted** row verbatim, and the master index opened with ~60 lines of campaign
banner before its own routing table.

The extraction mandate was the root cause, not anyone's discipline. Tasks now stay in the handoff, which
is their single source of truth; the index carries one pointer and one next step per handoff.

## Scratch roots — every handoff declares where its scratch lives

Operator, 2026-10-04: *"handoff plans should have strict scratch usage requirements so that wrap-up
cleanup is as simple and straightforward as possible to verify and execute."* Every handoff carries
one header line, next to `**Status**` / `**Created**`:

```markdown
**Scratch**: `/mnt/raid0/llm/tmp/<scratch-id>/` · worktrees: `/mnt/raid0/llm/worktrees/<scratch-id>-*`
```

or `**Scratch**: none` for work that creates no scratch (doc-only, analysis-only). `<scratch-id>` is
short and specific to the handoff (its row id or file stem, e.g. `inf73`, `leak-robustness`).

The rules that make cleanup a listing instead of an act of memory:

1. **Everything the work creates lives under the declared roots** — scratch dirs, build dirs,
   comparison checkouts, downloaded intermediates, and every subagent worktree
   (`/mnt/raid0/llm/worktrees/<scratch-id>-<purpose>`). A subagent brief names the root it may
   write to; a subagent never invents a new top-level dir in `/mnt/raid0/llm/tmp`.
2. **Load-bearing exceptions are declared, with a reason.** A tree or dir that must outlive the
   task — a campaign's `EPYC_ROOT_REPO`, a watchdog's launch scripts — carries a marker: for a git
   worktree, `git -C <repo> worktree lock --reason "load-bearing: <who uses it>" <path>` (dirties
   nothing); for a plain dir, a `KEEP` / `.epyc-keep` file inside it whose text says why; for a
   plain file, a sibling `<name>.epyc-keep`.
3. **The wrap-up / `/log` step cleans the roots** —
   `python3 scripts/system/scratch_cleanup.py plan|apply --handoff handoffs/active/<h>.md`.
   It removes landed+clean worktrees (only through `worktree_gate.py`, only by
   `git worktree remove`) and moves plain scratch to the trash (`scripts/safety/guarded_rm.sh`),
   except KEEP-marked paths, anything a running process uses (cwd, argv or environment), anything a
   live launcher outside the roots names, anything a kept entry names (transitively), and anything
   holding an evidence file. Verifying it is `ls` of the root.
4. **Scratch is scratch: nothing durable lives only in `/mnt/raid0/llm/tmp`.** Tmp is reclaimable
   by design, and batch purges are approved by size and age, not by content. Land every finding,
   plan or report in a committed record before the task boundary: handoff notes, the
   intake-index entry fields, the wiki, AK inbox notes in the campaign store, or a tracked file
   such as the calendar plan (`coordination/compute-calendar/`). Evidence follows MEASUREMENT.md §5 (*Evidence must be DURABLE*, checked by `scripts/validate/check_evidence_durability.py`).
   A live review or intake dir carries a `KEEP` file, with the reason, until its plan is applied.
   When asked "did we delete X", check `logs/safety_audit.log` and the actual stores before
   answering. Origin: the 10-04 TensorFold study dir was trashed and purged in the 10-20 batch
   purge, and only its distilled conclusions survived. The 10-25 reconcile counted 244 real
   `/mnt/raid0/llm/tmp` losses cited from active handoffs
   (`docs/reference/tmp-loss-reconcile-2026-10-25.md`).

Declared paths must sit under `/mnt/raid0/llm/tmp/` or `/mnt/raid0/llm/worktrees/` with a name of at
least three characters — a bare parent is refused as too broad. A declaration can never reach harness state: Claude/Codex
transcripts and backups, and every third-party harness's state, are refused by `scratch_cleanup.py`'s
`NEVER_TOUCH` list whatever a handoff declares (operator hard rule 2026-10-04,
[cleanup-reference-check.md](cleanup-reference-check.md) → *Never a candidate*). `index_state.py --check` warns
(never fails) on handoffs without the field and on invalid declarations; add the field when you next
touch a handoff, and always when creating one.

## Verification

```bash
python3 scripts/handoffs/index_state.py           # regenerate sidecar + master rollup
python3 scripts/handoffs/index_state.py --check    # coverage, schema, freshness (non-zero on failure)
```

`--check` fails on: a handoff in two indices, a handoff in none, a dead handoff link, a malformed row, a
`Next action` over 140 chars, a `Deps` entry that resolves to no row, and a stale generated block.

Run it after **any** index edit and before committing. The wrap-up routine (Step 3) and the
research-intake pipeline (Stage 4) both run it.

## The check `--check` cannot do: a well-formed row pointing at finished work

`--check` gates every *structural* property of a row. It cannot tell whether the row is still
NEEDED — and a row that names a task someone ticked weeks ago is well-formed, passes every gate,
and mis-dispatches the next session that reads it. This is the row-level face of the standing rule
that a screener proves WELL-FORMED, never STILL-NEEDED
([`agents/shared/OPERATING_CONSTRAINTS.md` → *Dispatching Backlog Work*](../../../agents/shared/OPERATING_CONSTRAINTS.md#dispatching-backlog-work--the-task-text-is-the-identity)).

```bash
python3 scripts/handoffs/stale_next_action.py      # reporter; exit 1 if any row names only ticked tasks
```

It flags a row only when **every** task id its `Next action` names resolves to a box in the owning
handoff and **all** of them are ticked. A row naming one done and one open task is not flagged — the
open one is still a live instruction. A row naming no resolvable id is not flagged either, because
prose next actions are legitimate and guessing at them manufactures false positives (the way the
`open == 0` prune heuristic did: 13 of 15 candidates were wrong, 2026-08-18).

It is a **reporter, not a gate**: a flagged row is occasionally correct, e.g. when the next action
deliberately records that a phase closed and an operator decision is owed. Read the handoff before
rewriting the cell. Measured on introduction (2026-09-17): 7 of the then-current rows were stale,
one of them naming a task ticked five weeks earlier.

## Related

- Checkbox discipline and the dashboard axiom: `agents/shared/SESSION_LIFECYCLE.md`
- Whether a ticked box is TRUE (its cited code exists on main), which `--check` cannot see:
  `docs/guides/agent-workflows/handoff-closure-audit.md`
- On handoff completion: extract findings to docs, `git mv` to `handoffs/completed/`, and **delete** its
  index row — terminal rows do not stay in the queue (`agents/shared/WORKFLOWS.md`)
- Operator decisions go in the master index's operator queue, because a form-screen cannot detect
  "this needs a human choice" and a decision buried in a handoff body gets missed.
