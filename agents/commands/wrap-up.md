# Session Wrap-Up

Update all documentation artifacts to reflect work completed in this session, commit changes, **push each affected repo to its remote**, and report the pushed commits.

> **⚠ CADENCE — PER COMPLETED TASK, AS YOU GO.** The operator's BINDING rule of 2026-08-11 governs: **one task done = one wrap-up.** Run this routine at every completed task — not manual-trigger-only, not deferred to session end — and dispatch it to a subagent mid-flight when the session is already in new work. Exactly two BROAD, DESTRUCTIVE steps stay on the **operator cadence** and run ONLY inside an operator-invoked `/wrap-up`: Step 3 index **pruning** (deleting or archiving rows) and the Step 5 **wiki compilation sweep** — the operator wants those reviewed on a controlled, manually-chosen cadence. Everything else — progress report, checkbox sync, handoff updates, `Next action` cell refresh, agent log, pathspec commit and lane promotion — runs at EVERY completed task, autonomous and nightshift sessions included. No hook may ever run the FULL routine. Nothing may auto-trigger it — there is no `Stop`/`SessionEnd`/`PreCompact` hook, cron, or nightshift task that calls it, and there must not be one. A per-task wrap-up is invoked by the session doing the work, never by a hook. Autonomous, scheduled, or nightshift sessions **may commit progress directly** (a focused `git commit` of progress/handoff edits is fine and encouraged for checkpointing) but must **NOT** run the two operator-cadence steps. Every wrap-up, and every checkpoint commit, is bound by the **checklist-sync gate** and the **belief-capture gate** in Step 2: any handoff edit that records completed or newly-discovered work must flip/add the corresponding `- [ ]`/`- [x]` checkboxes, not just append prose — the dashboard's progress metric counts checkbox state only. Cadence contract: `agents/shared/SESSION_LIFECYCLE.md` → *Wrap-up cadence*. (ruling 2026-08-16, `handoffs/active/coordination-and-churn-pipeline.md` P1-3a)
>
> **Narrow standing exception (retained from the other merge side, written against the previous
> MANUAL-TRIGGER-ONLY cadence).** `agents/auditor-main.md` authorizes the audit role to run this
> routine after a completed coordinator-routed audit pass, solely to checkpoint the verdict,
> evidence, and handoff follow-ups before the next audit. It does not authorize scheduled
> wrap-ups, unrelated audit-free wrap-ups, or any automatic invocation. **MERGE NOTE:** under the
> per-completed-task cadence above this exception is subsumed rather than contradicted — an audit
> pass IS a completed task — but it is kept verbatim because `agents/auditor-main.md` cites "the
> narrow standing exception in `agents/commands/wrap-up.md`" by name. It does **not** lift the two
> operator-cadence steps (Step 3 pruning, Step 5 wiki sweep), which remain operator-invoked only.

### Per-task wrap-up (the default cadence)

| Step | Every completed task | Operator-invoked `/wrap-up` only |
|---|---|---|
| 1. Progress report | ✅ | |
| 2. Handoff updates · checklist-sync gate · belief-capture gate · derived-actionables gate | ✅ | |
| 3. `Next action` cell refresh · a row for a handoff created this session · `index_state.py` + `--check` | ✅ | |
| 3. Index **pruning**: deleting or archiving rows, and handoff compaction | | ✅ |
| 4 / 4b. Repo docs · README staleness check and refresh | ✅ | |
| 5. Wiki **compilation sweep** | | ✅ |
| 6. Agent log | ✅ | |
| 7. Commit (pathspec) → push → lane promotion | ✅ | |
| 7b. Session scratch cleanup over the handoff's declared `**Scratch**` roots | ✅ | |

A per-task wrap-up still takes the wrap-up lease for the shared surfaces it does touch (Step 3's
regen, Step 7's promotion merge). The two operator-cadence rows are *deferred, not skipped*: leave
them for the next operator-invoked `/wrap-up`, and report in your output anything you saw that they
would have handled.

### Typed heavy-wrap transaction (RTG-34, track `wrap-up-division-of-labor-policy`; only from an accepted request)

This transaction is separate from the per-task routine above. It adds no timer, hook, scheduled
invocation, or self-issued wrap request. A heavy wrap starts only after Coordinator validates and
issues one typed `wrapup-request`; an Auditor proposal that a wrap is due is not itself authority.
Until the protected Phase-5 policy amendment is signed and merged, this section does not grant a
Coordinator request permission to run steps that the table above reserves for operator-invoked
`/wrap-up` (including destructive pruning or the wiki compilation sweep).

Before mutation, bind the request ID, reason, synchronization mode, integrated `origin/main` SHA,
and the exact accepted receipt IDs or cutoff timestamp. Reject a missing/malformed request, an
unreachable integration SHA, or an unaccepted receipt. A receipt after the cut is explicitly deferred
to the next request. A repeated request ID returns its prior terminal receipt and never repeats a
commit or message. Coordinator chooses exactly one designated writer after integrating every
eligible checkpoint in the cut; workers retain ownership of their completion state and files.

The designated writer acquires one operation-token lease for the shared transaction, then performs
these mutations in order:

1. Sync from the integrated `origin/main` SHA named in the request.
2. Reconcile every included accepted receipt and record every exclusion with its reason.
3. File Auditor-owned follow-ups without rewriting worker-owned completion state.
4. Compact/prune eligible handoffs and update each owning domain index; regenerate timeline/index
   state and run structural and ownership checks.
5. Perform documentation and freshness work. If the authorized transaction includes the wiki
   sweep, compile it as the last documentation-content mutation; no later step may edit its sources.
6. Commit only reviewed paths, push the designated Auditor lane, and hand the packet to Coordinator
   for promotion. Verify the promoted `main` SHA before recording success.
7. Emit one `wrapup-complete` receipt naming the request ID, included receipt IDs, explicit
   exclusions, source and promoted SHAs, generated-artifact hashes, validation results, wiki
   manifest/watermark when applicable, and lease operation ID. Release the operation lease on every
   handled exit path; a process crash leaves the lease held for the existing named-residue recovery.
   An incomplete or failed transaction must not emit an accepted completion receipt.

If an asynchronous wrap fails, keep the request queued and leave workers free to continue. If a
synchronized pre-reboot wrap fails, keep the reboot barrier closed. Do not claim success from a local
commit, a push attempt, or a receipt whose promoted-SHA and roster-coverage checks failed.

## Where this wrap-up runs — read before Step 1

**In your own lane worktree, on your own lane branch.** Every roster main owns
`/mnt/raid0/llm/worktrees/mains/<agent>` on `lane/<agent>`
(`scripts/coordination/WORKTREE_MIGRATION.md`; `tmux_adapter.py spawn` puts you there
from the roster's `worktree:` key). Confirm before you start:

```bash
python3 scripts/coordination/check_lane_worktree.py --strict   # 0 ok · 3 in the shared clone · 4 undeterminable
```

**Never `git worktree prune`, and never `git gc`** (it runs one). This repo is reachable at
two path depths that name one directory, so `prune` reads live worktrees as prunable and
deletes their admin data (2026-08-12 lane destruction — appendix). The lane-entry
check above replaces it; that is the whole hygiene story.

Three surfaces stay in the ONE shared clone and are not lane-isolated, so only they need
serialization: the coordination runtime plane (session bus, `logs/`), the sub-repos under
`repos/*` (symlinks OUT of every worktree — `epyc-orchestrator` and `epyc-inference-research`
are still one shared clone), and the shared-surface steps named in the lease below.

### ⚠ `git commit -- <path>` BYPASSES THE INDEX — this is the collision mechanism

`git commit -- <paths>` commits the **working-tree** state of those paths, ignoring what you
staged. In a shared file that means it sweeps up **a peer's uncommitted hunks in that same
file** and publishes them under your name and message (proven: commit `dada0bbc` — appendix).

Lane worktrees dissolve it for ordinary work-plane files (a peer's edits are in *their*
working tree, not yours). It is still live for anything in the shared clone and for the
sub-repos. So, whenever you commit a file another session may be editing:

```bash
git diff -- <file>          # LOOK FIRST. Any hunk here that is not yours will ride along.
```

If the file holds someone else's hunks, do **not** widen the pathspec — stage only your own
and commit the index:

```bash
git diff -- <file> > all.patch           # split out your hunks (or use `git add -p`)
git apply --cached mine.patch            # stage exactly yours
git commit -m "..."                      # NO pathspec: commits the index, not the worktree
```

`git add -A` is forbidden in every shared tree, always.

**Even a clean `git add <mine> && git commit` RACES a peer's live staging — use a private
index when another session is staging concurrently.** The pathspec warning above covers sweeping
a peer's *worktree*; this is the sibling hazard on the *index*: between your `add` and your
`commit`, a parallel session can stage files into the shared index, and your commit publishes
them under your name. Measured 2026-08-21, three incidents in one afternoon across two sessions —
two commits in a row swept a peer's staged files (the second *during the repair of the first*),
and a third session's ordinary commit would have swept eight files had it not switched patterns.
When any session may be staging, commit through a private index; it cannot race by construction:

```bash
TMPIDX=$(mktemp)
GIT_INDEX_FILE=$TMPIDX git read-tree HEAD          # private index = HEAD exactly
GIT_INDEX_FILE=$TMPIDX git add -- <your files>
TREE=$(GIT_INDEX_FILE=$TMPIDX git write-tree); rm -f $TMPIDX
git update-ref refs/heads/<branch> "$(git commit-tree $TREE -p HEAD -m "...")"
git reset -q -- <your files>   # sync the shared index for THESE paths (update-ref alone leaves it stale; LOOP-47 hook blocks the bare form)
```

The shared index is never touched, so the peer's staging survives intact — verify afterwards with
`git diff --cached --name-only`, which should still show exactly their set.

**And a pathspec-less `git commit` publishes whatever the shared index HOLDS — which may be STALE.**
This is the mirror image of the hazard above, and it bites in the opposite direction: the pathspec form
sweeps a peer's *worktree*, while the index form publishes an *old snapshot*. Measured 2026-09-08 in a lane
worktree: the shared index held a copy of three files that pre-dated the working tree by **365 lines**, so a
pathspec-less commit would have silently reverted them while reporting success. Two habits close it, and
they are complementary — use both:

1. **Commit through the private index above**, so the commit can only ever contain the paths you named.
2. **After committing, `git reset -q -- <the same paths>`**, so a stale staged copy of your own files
   cannot be resurrected by a later index-based commit — yours or anyone's.

`git diff --cached --stat` before any pathspec-less commit is the one-command version of this check: if it
shows files you did not just stage, do not commit the index.

**`git stash` is unsafe in the shared clone while daemons are writing.** It captures untracked
files too, and the runtime plane (`logs/`, `coordination/session-bus/`, `share/`) gains files
between the stash and the pop — so the pop fails on "already exists, no checkout", restores the
tracked half, and leaves the untracked half in a stash entry that looks like lost work.
(Measured 2026-08-18 verifying whether a test failure pre-dated a change; nothing was lost, but
only because every stashed file was checked against the worktree before the entry was dropped.)
Use a throwaway checkout — `git worktree add --detach` — to compare against a clean tree instead.

### The wrap-up lease — for the four surfaces lane worktrees cannot isolate

Most of this routine is now private to your lane. Four things are not, because they are
*generated from, or shared across, the whole fleet*:

| Shared surface | Step | Why it cannot be lane-private |
|---|---|---|
| the master index's generated block | 3 | regenerated from every index; last writer wins |
| `python3 scripts/handoffs/index_state.py` regen | 3 | rewrites `.index-state.json` + `.index-graph.json`, which nobody authors |
| `wiki/source_manifest.json` | 5 | one tracked manifest + shared watermark of the whole repo's sources |
| the promotion merge to `main` | 7 | two merges racing the same branch tip |

Take a lease around **those steps only** — not the whole wrap-up. Steps 1, 2, 4 and your own
commits need no lease at all, and holding one through them would recreate the fleet-wide
freeze this program exists to remove.

**A subagent running this wrap-up on a session's behalf hands Step 3's index edits back to the
owning session**, which applies them, holds the lease for the regen, and owns the commit — the
subagent never writes an index row itself (ruling at the top of Step 3).

Initialize one **operation-private** token path once per wrap-up invocation. The random `mktemp`
directory is load-bearing: roster ids are shared by a main and its subagents, so a deterministic
`<roster-id>.token` would give several processes the same capability.

<!-- wrapup-lease-bootstrap:start -->
```bash
WRAPUP_AGENT_ID="${WRAPUP_AGENT_ID:?set WRAPUP_AGENT_ID to your roster id}"
WRAPUP_REPO="${WRAPUP_REPO:-.}"
# No --lock-dir: the tool derives ONE canonical dir per repository from the git
# common dir, so every lane worktree contends for the same lease. The old
# relative default (coordination/push-locks) resolved against each lane's own
# checkout, giving every lane a private lock dir that serialized nothing —
# measured 2026-09-01: --status from a lane read FREE while the lock was HELD
# in the main clone. Set WRAPUP_LOCK_DIR only for a deliberate side-channel;
# the tool warns loudly that default users will not see it.
WRAPUP_TOKEN_DIR="$(mktemp -d "${TMPDIR:-/tmp}/epyc-wrapup-token.XXXXXXXX")"
WRAPUP_TOKEN_FILE="${WRAPUP_TOKEN_DIR}/lease.token"
LEASE=(python3 scripts/coordination/serialized_push.py
       --agent "$WRAPUP_AGENT_ID" --repo "$WRAPUP_REPO"
       --lock-name wrapup
       --token-file "$WRAPUP_TOKEN_FILE")
if [ -n "${WRAPUP_LOCK_DIR:-}" ]; then LEASE+=(--lock-dir "$WRAPUP_LOCK_DIR"); fi
WRAPUP_TOKEN_CLEANUP=(python3 scripts/safety/wrapup_token_cleanup.py
                      --token-dir "$WRAPUP_TOKEN_DIR")
WRAPUP_LEASE_HELD=0

wrapup_lease_acquire() {
  # `|| return`: without it a refusal is lost whenever errexit is off or the call
  # sits in an `if`/`||` context, and the protected step runs unleased.
  "${LEASE[@]}" --acquire || return $?
  WRAPUP_LEASE_HELD=1
}

wrapup_lease_release() {
  if [ "$WRAPUP_LEASE_HELD" -eq 0 ]; then return 0; fi
  if "${LEASE[@]}" --release; then
    WRAPUP_LEASE_HELD=0
    return 0
  fi
  echo "WRAP-UP LEASE RELEASE FAILED; lock and token retained at $WRAPUP_TOKEN_FILE" >&2
  return 1
}

wrapup_lease_cleanup() {
  rc=$?
  trap - EXIT HUP INT TERM
  if ! wrapup_lease_release && [ "$rc" -eq 0 ]; then rc=1; fi
  if [ "$WRAPUP_LEASE_HELD" -eq 0 ]; then
    "${WRAPUP_TOKEN_CLEANUP[@]}" 2>/dev/null || true
  fi
  exit "$rc"
}

wrapup_lease_finish() {
  wrapup_lease_release || return 1
  "${WRAPUP_TOKEN_CLEANUP[@]}"
  trap - EXIT HUP INT TERM
}

trap wrapup_lease_cleanup EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM
```
<!-- wrapup-lease-bootstrap:end -->

Then operate through the helpers; they pass the same token file to acquire and release, and the
EXIT/signal trap releases on every ordinary failure path:

```bash
wrapup_lease_acquire     # exit 2 = another operation is in its shared-surface steps
#   ... step 3's index regen, step 5's wiki compile, step 7's promotion merge ...
wrapup_lease_finish      # after the FINAL protected section; releases + removes token + trap
"${LEASE[@]}" --status  # who holds it, since when, and whether it looks like residue
```

`LEASE` names the `wrapup` lock, so never call `"${LEASE[@]}" --push`; the tool correctly refuses
to publish under a lock other pushers do not observe. The lane and promotion pushes in Step 7 run
inside the wrap-up critical section. A separate long-held push review, if ever needed, gets its
own independently generated token file and `--lock-name push`; it must not borrow this capability.

**Order inside the lease matters — SYNC FIRST.** A generated file (the index block,
`source_manifest.json`) is rewritten *wholesale from current state*. If you regenerate it on a
lane that has not seen the wrap-up that just finished, your regen is computed from stale
inputs and your promotion overwrites theirs with an older answer — the lease serialized the
writes and still lost one. So, once you hold it:

```bash
wrapup_lease_acquire
git fetch origin --quiet && git merge origin/main      # 1. build on whoever went before you
#   2. run the shared-surface steps (step 3 regen, step 5 compile) and commit them on your lane
#   3. promote (the step 7 detach-merge below)
wrapup_lease_release
```

Sync, regenerate, promote, release — in that order, every time.

It is the same primitive as the push lock — a **kernel `flock`** on `<name>-<key>.flock`, with
the JSON file as a holder *label* only — keyed on the git **common dir**'s device+inode, so all
five lane worktrees are one repository and contend for one lease, and neither `realpath` nor a
path string can fool it. It is a *different* lease from the push lock: holding one never blocks
the other. Because `--acquire` returns at once, a small **keeper process** (own session, named
as `holder_pid` in the label) holds the kernel lock for the lease. It exits — and the kernel
releases the lease — on `--release`, on `--force-release`, or when the **shell that ran
`--acquire` exits** (`--hold-parent PID` overrides; `0` = hold until released). So run the
bootstrap, the protected steps and the release in **one shell invocation**, as the trap already
assumes; a lease split across separate tool calls ends with the first call's shell.

`SIGKILL`, power loss or a crashed shell therefore no longer leave a wedge: the dead holder's
kernel lock is gone, and the next `--acquire` overwrites the stale label and journals it as
`STALE-LABEL-REPLACED` in `displacements.jsonl` (`HOLD-PARENT-DIED` when a keeper let go because
its shell died). A live holder is never displaced. `--force-release <named-holder>` (journaled)
still exists for a lease whose token is lost: it stops that lease's keeper. For a *push*-mode
lock held by a live process it refuses and names the pid instead — stop that process and the
kernel releases the lock. A label without `kernel_lock` (written before 2026-11-01) keeps the
old rules: never auto-expired, inspect with `"${LEASE[@]}" --status`, displace deliberately.
Remove the private token directory only **after** a release or force-release succeeds.

If `--acquire` refuses, that is the system working. Do the unleased steps meanwhile and come
back — do not skip step 3 or 5, and do not edit the shared surface without the lease.

## Steps

### 1. Progress Report

- Create or append to **your own** daily progress file:
  **`progress/YYYY-MM/YYYY-MM-DD-<agent>.md`** — the date, a dash, your roster id.
- Document: problem, root cause (if applicable), changes made (with file/repo table), results, and any deferred work
- Follow the existing format — see recent entries for style reference

**Why per-agent, and why you must not use the shared file.** One file per agent per day removes
the contention entirely — nobody merges, because nobody shares. Convention defined in
`scripts/coordination/WORKTREE_MIGRATION.md`. (Shared-file collision measured 2026-08-12 —
appendix.)

**Readers merge by glob, not by opening one file.** This is the same sharding the audit log
already uses (`logs/agent_audit-<id>.log`, written by `scripts/utils/agent_log.sh`, read back
merged by `scripts/utils/agent_log_read.sh` — copy that pattern):

```bash
cat progress/2026-08/2026-08-12-*.md          # everyone's day, per-agent shards
ls  progress/2026-08/2026-08-12*.md           # incl. the pre-convention shared file
```

The historical shared files are **not** retroactively split; a reader of any date before this
convention still opens the single unsuffixed file, which is why the glob above keeps the
unsuffixed name in range.

### 2. Handoff Updates

- Update any active handoffs in `handoffs/active/` that were advanced by this session's work
- Check off completed items, add new findings, note any blockers discovered
- If a handoff is fully complete, extract key findings to docs and move to `handoffs/completed/`
- If a handoff is only partially complete but completed history is obscuring live work, do not force an all-or-nothing move; use the partial-compaction rules in Step 3.

**Post-measurement analysis (required sub-step for every measurement row that ended this task).**
An exit code is not a result. Before ticking anything, run the checklist in
`.claude/skills/inference-backlog-scheduling/references/post-measurement-analysis.md`: read the
verdict, judge the metric against its predeclared rule and direction, classify the row
(capability / performance / reject / correctness-only / invalid), add a dated result sub-bullet to
the owning box (tick it only when fully met), file follow-up child boxes, add a progress line, note
belief projection readiness in the `VB-*` task, and list committed-conclusion and wiki candidates.
The Output Format states what each result means, never only "passed". Origin: 10-27, KVU-16b,
CH-26a and the night chain were reported "passed" with no verdict read.

**Checklist-sync gate (required — do not skip to Step 3 until it passes).** The handoff dashboard's progress metric counts *checkbox state only*; narrative prose is invisible to it. For every handoff this session advanced:

1. **Flip completed tasks — through the ONE tick writer.** A tick ends with the ONE suffix `✅ YYYY-MM-DD [belief: …|no-belief: …] <verdict>` (handoff standard decision 1, 2026-11-19). Write it with `scripts/coordination/churn/wrapup.py` (turn record `ticks` + `belief` + `verdict`; a result tick — `cc`/`clm_*` — must carry a verdict) or `/log` for a checkpoint; `flip_checkbox.py` is their internal primitive, not an agent tool. Never hand-write `✅ date (note)`. Ticks are resolved by the box's TEXT (its first line), never by line number. The timeline generator prefers these in-file dates over commit dates. **A tick is refused when the box's `done when` is machine-checkable and the evidence fails it** (handoff standard C2, `scripts/handoffs/done_when.py`; the same rule runs in `wrapup.py`, `/log completed` and `file_result.py`): put the evidence in the record — `evidence: {verdict, paths, commands: [{cmd, rc}], artifact_class}` — and when the done-when names an artifact class, name an artifact OF that class (`kernels/production/*` is never "loop-built"; a champion / `ak-*` build receipt is). A free-text done-when proceeds and is recorded as `done_when: unchecked` in the report; so does a command done-when (`pytest …`) unless the record lists that command with its rc in `evidence.commands` — nothing is executed at tick time. A `done when: verdict …` box REQUIRES the tick's `verdict`. A filed row whose result misses the done-when keeps `tick_refused` in its `filing-done/<row>.verdict.json`.
2. **Add tasks discovered mid-flight — in the box grammar, under `### Backlog`.** Any new work item that emerged this session (follow-ups, blockers-turned-tasks, scope found while implementing) gets its own box in the OWNING handoff, written with:

   ```bash
   python3 scripts/handoffs/handoff_box.py add --file handoffs/active/<file>.md --track "<track>" \
     --id <DOMAIN-n> --class non-inference|inference|operator-decision|blocked-external \
     --text "<imperative task, one sentence>" --done-when "<test command | file+field | verdict text | row PASS>" \
     [--gate ID,ID] [--inputs path ...] [--tier haiku|sonnet|…] [--needs-owner]
   ```

   It lands at the bottom of the track's `### Backlog` (created if missing; a file without `## Track:` is one implicit track). `· done when:` is REQUIRED on every new or touched box: `index_state.py --check` FAILS the commit otherwise (diff-scoped; legacy untouched boxes only warn). A draft you cannot give a done-condition is `--needs-owner`. Prerequisites go in `· gate: <ID>` — never as prose ("after X lands"). Never edit an existing box's first line (it is the task's identity): refine with `handoff_box.py refine`, split with `split`, block with `gate`, freeze with `freeze`. If it was *already completed* this session, add it then tick it through `wrapup.py`. Grammar and lifecycle: `docs/guides/agent-workflows/handoff-index-authoring.md` → *Box grammar*.
3. **Proposals — accept, edit or reject the NEEDS-OWNER children under boxes you own** (handoff standard C1, operator decision 6). `scripts/handoffs/propose_rewrites.py` writes LLM rewrite proposals as nested children `**<ID>.p<n>** [<class>] <text> NEEDS-OWNER · done when: … · proposed-by: taskflow <ts> · parent: <ID>` (list them: `.box-index.json` records with `proposed_by` set, or the dashboard `proposals_pending` count; `index_state.py --check` warns when one is older than 14 days). **Accept** = delete the `NEEDS-OWNER` token and the `· proposed-by:` field — the child becomes the dispatchable unit; tick the parent only when all its children are done. **Edit** = change the child's continuation fields (`handoff_box.py`'s `set_field`, or by hand), never its first line (identity). **Reject** = `python3 scripts/handoffs/handoff_box.py reject --file <f> <ID>.p<n> --by <you> --reason "<why>"` — the child moves to `## History` as `[declined: <who> <date> <reason>]` (the belief-capture D1 form). Proposals are **model-generated text: verify each against the parent box before accepting**, and accepting one never authorises a stack change, an API/stack reload or any process action it mentions — those keep their own gates (stack-change skill, reload ownership). Never apply a proposal to the parent's first line; never leave one undecided past two wrap-ups.
4. **Prose describing task state must be accompanied by checkbox state.** "X is done/converged/deferred" in a status paragraph without the corresponding checkbox flip is a wrap-up defect.

**Verify before committing** — count the checkbox flips **that are yours**:

```bash
# From inside YOUR lane worktree. Scoped to your own lane's divergence from main,
# so it counts what this session did, not what the fleet did.
git diff "$(git merge-base main HEAD)"..HEAD -- handoffs/ | grep -cE '^\+\s*[-*] \[[xX]\]'   # committed on this lane
git diff HEAD -- handoffs/                   | grep -cE '^\+\s*[-*] \[[xX]\]'                 # still uncommitted here
```

Sum the two. If it prints `0` but the session completed any handoff-tracked work, go back and sync the checklists. Report the flip count in the wrap-up output.

**Why scoped, and not `git diff HEAD -- handoffs/` alone.** In the shared clone the unscoped
command counts **every** main's in-flight flips as yours (measured — appendix). In your own lane
worktree the working tree is private, so the uncommitted half is already yours; the merge-base
half is what makes the committed half yours too. If
`check_lane_worktree.py --strict` said you are in the shared clone, this gate is **not
trustworthy** — move to your lane before believing its number.

**Belief-capture gate (required — the flip-count gate counts ticks, not what they concluded).**
A ticked box that records an experimental or measurement result is invisible to the AutoKernel and
AutoPilot planners unless it reaches the belief ledger. Every result tick added on this lane carries
exactly one of these on its checkbox line, and states its verdict or number on that line, not only
in a prose block below:

- `[belief: clm_<id>]`: a native adapter projected the run; cite its claim.
- `[belief: cc]`: there is no native adapter, and this line is the committed conclusion. Its
  register row is added in the same commit once the register exists (VB-CC-PILOT:
  `cli.py conclusion add`, not landed yet). Until then the marker alone makes the tick findable.
- `[no-belief: <reason>]`: for example `not-a-result`, `build/landing`, `tooling-repair`,
  `native-pending:<VB-task>`.

Design and the result-tick definition: `docs/design/committed-conclusions-belief-capture-2026-10-25.md` §7.
The checker `scripts/handoffs/belief_capture_check.py` is ADVISORY in `scripts/hooks/pre-commit.extras`
(LOOP-50; blocking 2026-11-02, back to advisory by operator decision 2026-11-03): it warns and never
refuses a commit (`--strict` refuses, manual use only). Every new tick should carry one of the three
tags on its item, and every dropped open box a re-add, `[moved: <path>]` or
`[declined: <who> <YYYY-MM-DD> <reason>]`. A fold that moves boxes verbatim passes. The warning names
each line and the tag it needs; fix them before you commit. To preview the
lane's committed half before you commit:

```bash
# From inside YOUR lane worktree; same scoping as the flip-count gate.
python3 scripts/handoffs/belief_capture_check.py --range "$(git merge-base main HEAD)..HEAD" --no-receipts --report
```

Report the count of result ticks as cited / cc / declined in the wrap-up output. A
`native-pending` tick that survives two consecutive wrap-ups has failed the Act, Don't Defer
recurrence check: run the ingest, or switch the tick to `[belief: cc]`. This gate never ingests;
ingest stays event-driven (Step 5b).

**Derived-actionables gate (required — the flip-count gate cannot see this).** The flip-count gate catches un-flipped checkboxes; it has no counterpart for conclusions that never became checkboxes at all. Measured: the 2026-07-21 audit — appendix. Before committing, sweep the session's own output (deep-dive results, sub-agent reports, analysis sections appended to handoffs) for every "we could/should/worth X" sentence and give each one exactly one of:

1. a box in the owning handoff written with `handoff_box.py add` (class + `done when` required, or `--needs-owner`), placed under that track's `### Backlog` (plus an index row if it is priority-worthy or time-sensitive — a task buried at line 1400 of a long handoff is filed, not discoverable), **with its brief in the same run** — `--brief --where <repo:path[::symbol]> ... --approach "<=5 lines>" [--acceptance "<runnable done-when>"] [--non-goal ...] --brief-author wrap-up` (task-brief layer, `docs/design/task-brief-layer.md`: every box needs a brief; you hold the context now, a self-brief later costs a worker turn budget and lands `accepted: pending`);
2. an **explicit written decline** ("not filed because …") so the drop is a decision, not an accident.

**Brief acceptance queue (task-brief layer).** For each owned handoff, accept or reject the `accepted: pending` briefs (worker self-briefs and backfill briefs, `review: backfill`) and the result ticks a pending brief held (`dispatch.py` ledger `held: accepted-pending`): `python3 scripts/handoffs/handoff_box.py brief accept|reject <ID>`; accept only after reading the brief's where/acceptance against the box. A tick deletes the box's brief (its findings go to `## Findings`). Report `BRIEF-COVERAGE` from `index_state.py --summary` and the accepted/rejected counts.

Watch for the three failure shapes that audit found: a conclusion stated in prose but never converted to a task; a fix landed while the flag/config that would make it *run* stays off with no enable task; and a live idea silently discarded because a *sibling* idea was falsified. Report the count of newly filed tasks and explicit declines in the wrap-up output.

### 3. Handoff Index Updates

**A subagent may PREPARE index edits; the OWNING SESSION applies them and owns the commit.** A
subagent running wrap-up on a session's behalf may draft the row text, run
`python3 scripts/handoffs/index_state.py --check`, and report the exact diff — but adding, deleting
or re-pointing an index row is **never** a subagent's own write. A `Next action` cell refresh
prepared by a subagent still lands through the owning session. Explicit operator approval is
required only to widen that — a subagent writing an index directly. (ruling 2026-08-16,
`handoffs/active/coordination-and-churn-pipeline.md` P1-3b)

**Indices follow the thin-row contract (rewritten 2026-08-10)** — read
`docs/guides/agent-workflows/handoff-index-authoring.md` before editing one. Rows are
`| ID | Track | Handoff | Next action | Deps |`; a row carries a pointer and a next step, never status,
evidence, or history. The master index owns **no backlog rows** — it is a router plus the operator
decision queue. Do not re-add a "master index priority queue".

- **Generated rows (handoff standard I.2, C6).** Each domain index carries a generated table (`<!-- generated:start -->`) whose `Next action` is the handoff's top dispatchable box. Until the 7-day hand-row criteria pass (`python3 scripts/handoffs/stale_next_action.py --compare-generated`) the hand rows below stay; after the drop, you edit the handoff's `**Row**` / `**Domain**` / `**Status**` header and its boxes — the row is generated, and a hand-written row is a `--check` error. Never edit a generated block.
- Update the `Next action` cell of any row this session advanced (one imperative line, ≤140 chars) — hand rows only, until the drop.
- **Do not strike through completed items** — delete the row. Terminal rows do not stay in the queue.
- Each handoff belongs to **exactly one** index. Never add a second row in another domain; use `Deps`.
- **New handoff created this session → it needs a row**, or it is invisible to dispatch (measured —
  appendix).
- **Operator decisions** go in the master index's operator queue with an `Open since` date. A form-screen
  cannot detect "needs a human choice"; a decision left in a handoff body gets missed (measured —
  appendix).

**Required gate — `--check` only, and report the result:**

```bash
python3 scripts/handoffs/index_state.py --check   # coverage/schema; non-zero on failure
```

**Do NOT regenerate** (handoff standard C5 / AK audit B10): the generated files (`.index-state.json`,
`.index-graph.json`, the master rollup and the generated rows) have ONE writer, the hub regen
(`scripts/coordination/index_regen.py`, started by the dispatcher every 10 min, and
`scripts/dashboard/refresh_hub_view.sh`). `index_state.py` without flags refuses to write outside it
(`EPYC_INDEX_WRITER=hub`). Your own domain-index **row edits** are ordinary lane work and need no lease.

`--check` must exit 0 before committing. It fails on duplicate ownership, orphans, malformed rows and
bad gates everywhere; on over-long `Next action`, unresolved `Deps` and dead links **only for rows your
commit adds or edits** (pre-existing defects warn); and on a stale generated block **only when your
commit touches the generated files** (otherwise a warning — the hub regen refreshes it).

**Capture the gate's exit code; never pipe it into the push.** In `index_state.py --check | tail -1 && git push`
the `&&` reads `tail`'s status, so a failing check still pushes. Write the rc to a file and push in a
separate step only when it is 0:

```bash
python3 scripts/handoffs/index_state.py --check > "$WRAPUP_TOKEN_DIR/check.out" 2>&1; echo $? > "$WRAPUP_TOKEN_DIR/check.rc"
test "$(cat "$WRAPUP_TOKEN_DIR/check.rc")" = 0 || { cat "$WRAPUP_TOKEN_DIR/check.out"; exit 1; }
```

(origin: INC-20260929-piped-gate-push, root `3e756b3c` pushed with a failing check, fixed in `c54d5701`)

**Index hygiene — prune at wrap-up only (never mid-campaign).** Indices track *outstanding TODOs*, not completed-work narration. **"At wrap-up" here means the OPERATOR-INVOKED `/wrap-up`** — pruning is one of the two operator-cadence steps (ruling 2026-08-16 at the top of this file); a per-task wrap-up refreshes `Next action` cells and adds a row for a handoff it created, and leaves deleting/archiving rows and handoff compaction for the operator's cadence. Do this pruning only here, at wrap-up, so completed work is reviewed on a controlled cadence rather than vanishing ad-hoc while an agent works:

**Do NOT select prune candidates by `open == 0`.** That reads the ABSENCE OF OPEN CHECKBOXES as the PRESENCE OF COMPLETION, and it is wrong often enough to destroy live work: measured 2026-08-18, of 15 handoffs reporting `open == 0`, **13 were false positives** — compatibility pointers whose whole job is to keep a path resolving, handoffs whose open work is stated in prose and never checkboxed, prompts and notes-only references that never carried tasks, and handoffs whose remaining boxes are guarded/blocked rather than done. Use the generated signal instead, which is conservative by construction (a candidate needs boxes, none open, and no disqualifying status phrase):

```bash
# read the signal from the hub-regenerated state (do not regenerate yourself):
python3 -c "import json;h=json.load(open('handoffs/active/.index-state.json'))['handoffs'];\
[print(k,'|',v['row_id']) for k,v in sorted(h.items()) if v['prune']['candidate']]"
```

Everything it rejects carries a named `blocker` (`pointer`, `frozen`, `not-a-task-list`, `prose-open`, `no-checkboxes`, `undispatchable-tasks`, `open-tasks`) and the `evidence` line that produced it, so you can overrule a rejection deliberately rather than by re-deriving it. It is a **screen, not a verdict** — a candidate still needs a human read before it is archived.

- **Genuinely complete** handoff/section → archive it (`git mv` to `handoffs/completed/` + a completion banner; repoint its sibling links to `../active/`) and delete its index row.
- **Not complete, but the row's `Next action` is stale** → keep the handoff active and rewrite that one cell. Chronology belongs in the progress log; superseded narration belongs in `handoffs/archived/<index>-history-through-YYYY-MM-DD.md`, never in a cell.
- Point handoff *status* at the machine-readable source of truth (`.index-state.json`, `execution_manifest.jsonl`, test names) instead of re-narrating it in prose, so the index can't drift.
- **Always archive, never delete.** **List everything you pruned/archived in the wrap-up output** under the `## Index pruning / handoff compaction` heading defined in Output Format below so the operator can review it before it leaves the active tree.

**Handoff compaction — split completed scope out of oversized active handoffs.** Active handoffs should optimize for the next implementer. If completed detail now hides the live task, compact the handoff during this wrap-up step:

- **When to compact**: trigger is qualitative — the first screen of the active handoff no longer clearly answers "what do I do next?" Line count is only a prompt to evaluate: a 300+ line active handoff is worth a read-through, but many large handoffs are large because the open work is large. Do not split those.
- **Active handoff stays authoritative for open work**: preserve the handoff's existing schema, but make sure current status, executor start-here guidance, outstanding tasks, dependencies, decision gates/forks, key files, reporting instructions, and a compact `Completed Scope` table remain easy to find. Keep those sections if present; otherwise use the local structure that already carries equivalent information.
- **Move completed detail to a sibling**:
  - Use `handoffs/completed/<handoff>-completed-through-YYYY-MM-DD.md` for landed/validated phases that remain useful as evidence.
  - Use `handoffs/archived/<handoff>-history-through-YYYY-MM-DD.md` for superseded, obsolete, or no-longer-actionable history.
  - Completed example: a benchmark harness phase passed, changed thresholds, and remains evidence for the next gate.
  - Archived example: a prototype path passed locally but was superseded by a different architecture and is useful only to explain why not to revive it.
- **Split mechanics**: for partial compaction, create or update the sibling file and edit the active handoff in place. Do not `git mv` the active handoff unless the whole handoff is complete. This preserves the active path and its blame/history for future implementers.
- **Repeat compactions**: if a relevant sibling already exists, extend the newest sibling and update its date stamp plus reciprocal links if needed. Create a new dated sibling only when the older sibling is intentionally immutable or canonical.
- **Add reciprocal banners**:
  - Active file: link the completed/archived sibling under `Completed Scope`.
  - Completed/archived sibling: add "Historical ledger only; current work lives in `../active/<handoff>.md`."
- **Index handling after a split**: master and domain indices should point to the active handoff only, with at most a short "completed history linked from active handoff" note. Do not create separate index rows for completed siblings unless a sibling is itself a canonical reference.
- **Safety check**: before moving content, verify no active task, blocker, gate, or key file location is being moved out of `handoffs/active/`.
- **Report it**: list every split under the wrap-up output's `## Index pruning / handoff compaction` heading with active path, sibling path, and reason.

### 4. Repository Documentation

- Update any relevant documentation in the root repo (`docs/`, `CLAUDE.md`, etc.) if governance or process changed
- Update child repo documentation (`epyc-orchestrator`, `epyc-inference-research`, `epyc-llama`) if code-level docs need to reflect changes made this session
- Update model registry, config files, or reference docs if applicable

### 4b. README staleness check (lightweight)

Quick discoverability + freshness check on the three owned repo READMEs. Runs in <1 s and never blocks the wrap-up — just surfaces a warning if anything is stale or missing knowledge-base links.

Run this exact one-liner:

```bash
python3 .claude/skills/project-wiki/scripts/check_readme_freshness.py
```

The script flags any owned-repo README that:
- has not been modified in **≥60 days** (commit-date, not file mtime), OR
- does not link to both `wiki/` AND `research/` (the two knowledge-base entry points a GitHub visitor needs).

If anything fires, include the warning verbatim in your wrap-up output under a `## README freshness warnings` heading, **and refresh the flagged READMEs as part of this wrap-up.** If everything passes, omit the section.

**This routine owns the response — do not route it to a handoff.** A handoff is a finite work item with checkboxes and a terminal state; README freshness is a recurring obligation that has none, so it can only ever be closed wrongly. It has happened once, measured — appendix.

Refreshing means a **refresh, not a rewrite** — these READMEs have a deliberate discoverability-first shape; keep their structure and voice. Two hard rules:

- **Verify every factual claim against the repo before writing it.** A README that confidently misstates current state is worse than a stale one. If you cannot verify something, leave the existing text alone rather than guessing.
- **Prefer linking to the authoritative doc over restating it.** Restated content is precisely what rots — a section whose whole purpose is to age (e.g. "Recent Results (last 60 days)") is a standing liability, so point at `progress/` and the master index rather than re-enumerating.

The `wiki/` and `research/` links are load-bearing (the checker re-tests them) — never drop or rename them.

### 5. Wiki Compilation

Compile any loose knowledge into the project wiki so findings don't stay buried in handoffs and progress logs.

**Hold the wrap-up lease for this whole step** (`wrapup_lease_acquire` …
`wrapup_lease_release`):
`wiki/source_manifest.json` is the tracked, shared watermark — one for the entire repo,
regardless of which worktree the scanner runs from (selection is a content-hash diff
against it, never filesystem mtimes); its `last_compile` field is the only compile
timestamp (the gitignored `wiki/.last_compile` file is retired, KB-WM-4). Two sessions compiling concurrently means the second `--touch` regenerates the
watermark past sources the first never wrote pages for — the loss is silent and only shows
up as knowledge that never got compiled. The scanner refuses loudly (exit 1) when the
tracked manifest is missing or unreadable rather than guessing.

1. Run the source manifest scanner:
   ```
   /workspace/repos/epyc-orchestrator/.venv/bin/python .claude/skills/project-wiki/scripts/compile_sources.py
   ```
2. If `total_new` is 0, skip to the next step — the wiki is up to date.
3. If there are new sources, follow the **Compile** operation in the `project-wiki` skill (SKILL.md Operation 3):
   - Read and cluster new sources by taxonomy category
   - Create or update `wiki/<category-key>.md` pages with synthesized findings and source citations
   - After compilation, advance the shared watermark:
     ```
     /workspace/repos/epyc-orchestrator/.venv/bin/python .claude/skills/project-wiki/scripts/compile_sources.py --touch
     ```
     (`--touch` regenerates the tracked manifest from the current source set and advances
     its `last_compile`; commit the regenerated manifest so the watermark is shared.)
   - **Compiled only part of the delta? Scope the touch** (OP-34, adopted 2026-09-16):
     `compile_sources.py --touch <SCOPE>` (a source type, file, directory prefix or glob;
     repeatable or comma-separated) or `--type <T> --touch` advances ONLY the in-scope manifest
     entries, carries the rest unchanged so uncompiled sources stay in the next delta, and keeps
     the manifest's `last_compile`. An unmatched scope exits 1. Bare `--touch` stays whole-manifest — use
     it only when you compiled the entire delta.
4. Keep compilation incremental — only process sources whose content hash differs from the
   tracked `wiki/source_manifest.json`.

### 5b. Belief-ledger freshness CHECK (report only, never ingest here)

Run `python3 scripts/vidya/cli.py sync --check` and put its one line in the report. Exit 1 = the
canonical ledger (`/mnt/raid0/llm/state/vidya/ledger.jsonl`) lags the intake index; say so and name
the lag, but do NOT ingest as a wrap-up step -- ingest is event-driven (intake persistence, the
post-commit hook on main, `index_state.py` citation phase).

### 6. Agent Log

If agent logging was active, ensure `agent_task_end` was called for all open tasks.

### 7. Commit, Push, Promote, and Report

- **Commit on your own lane branch, inside your own lane worktree.** `lane/<agent>` in
  `/mnt/raid0/llm/worktrees/mains/<agent>` — never in the shared clone, never on `main`
  directly. Your working tree is private there, which is what makes an ordinary
  `git commit -- <paths>` safe again for work-plane files (re-read the pathspec warning at the
  top for the cases where it still is not: the shared clone and the sub-repos).
- Commit documentation updates in each affected repo separately (root, orchestrator, research, etc.)
- Use descriptive commit messages summarizing what the session accomplished
- **Push each affected repo after committing** — never leave a wrap-up with unpushed commits. This is the historical failure mode: work was committed but never reached GitHub (or only reached a non-default branch), so it never registered as a contribution. Push the current branch to its upstream: `git -C <repo> push`.
  - **Never force-push.** If a push is rejected (non-fast-forward), do NOT `--force`; report it and let the operator reconcile.
- **Promote your lane to `main` at EVERY wrap-up. Not at session end, not when it feels
  worth it — every one.** Two reasons, both measured on 2026-08-12:
  - **Lanes that skip promotion rot** (measured — appendix). A lane
    branch does not stop accumulating conflict potential while nobody looks at it; it
    *concentrates* it into one much larger eventual merge, against unrelated `main` history
    that keeps piling up. The worktree isolates; only promotion syncs. Skipping it trades
    today's small merge for a guaranteed large one.
  - GitHub credits contributions only for commits on the **default branch** (`main`); a
    lane-branch push backs work up but earns nothing on the graph until it reaches `main`.
- **Take the wrap-up lease for the merge** (`wrapup_lease_acquire` …
  `wrapup_lease_finish`) — two promotions
  racing the same `main` tip is the one part of promotion that is not isolated. Release it as
  soon as the merge is pushed, including on the blocked path.
- For each affected repo:
  - If the current branch **is** `main`, the push above already credited it — skip promotion.
  - Otherwise, if `git -C <repo> rev-list --count origin/main..HEAD` is greater than 0, promote via an **isolated, conflict-guarded** merge that never disturbs the live working tree/branch and never force-pushes. **Use exactly this pattern — do not invent a second promotion mechanism**; it is the standing path for every non-`main` branch, lane branches included:

    ```bash
    git -C <repo> fetch origin --quiet
    WT=$(mktemp -d)/promote
    git -C <repo> worktree add --detach "$WT" origin/main
    if git -C "$WT" merge --no-ff \
         -m "Merge <branch> into main (wrap-up promotion YYYY-MM-DD)" "origin/<branch>"; then
      git -C "$WT" push origin HEAD:main          # clean merge -> publish to main
      git -C <repo> branch -f main origin/main    # sync local main pointer
    else
      git -C "$WT" merge --abort                  # CONFLICT -> leave main untouched
      echo "PROMOTION BLOCKED: <repo>"
    fi
    git -C <repo> worktree remove "$WT" --force   # `remove`, NEVER `prune`
    ```

  - **On conflict, STOP** — leave `main` untouched, never auto-resolve or force, and report the repo under the `## Promotion blocked` heading (see Output Format) so the operator reconciles. A divergent `main` usually means an independent PR/commit landed on it directly; use the superset-verification pattern before resolving anything by hand (worked example — appendix).
- **Return every commit hash, push status, and promotion result** (new `main` SHA, or "blocked") so the operator can confirm each repo reached the contribution graph

### 7b. Session scratch cleanup — per handoff, through the gate

Operator, 2026-10-04: *"each wrap-up (sub)agent should be aware of session scratch work written and
clean up as part of the finalization process"* — this is a step of the routine, never a cron job.
Every handoff declares its scratch roots in its `**Scratch**:` header
(`docs/guides/agent-workflows/handoff-index-authoring.md` § Scratch roots), and everything the task
and its subagents created lives under them, so the step is a listing of those roots:

```bash
python3 scripts/system/scratch_cleanup.py plan  --handoff handoffs/active/<h>.md   # read-only
python3 scripts/system/scratch_cleanup.py apply --handoff handoffs/active/<h>.md
# scratch outside any handoff (a brief that named an ad hoc root):
python3 scripts/system/scratch_cleanup.py apply --root /mnt/raid0/llm/tmp/<id> \
    --worktree-glob '/mnt/raid0/llm/worktrees/<id>-*'
# a single throwaway tree you created outside the roots:
python3 scripts/system/worktree_gate.py remove <worktree-path>
bash scripts/safety/trash-sweep.sh --older-than 1          # trash older than 1 day (same FS: unswept trash frees nothing)
```

Run it **after** Step 7's promotion, so the landed check sees your merge. What it removes and what
it keeps:

- **Worktrees** — only through `worktree_gate.py`: clean, `git cherry origin/main HEAD` empty, no
  process cwd/argv/**environment** names it, no live launch script / campaign input / launch
  manifest names its path, no ignored evidence file, not locked or keep-marked. Removal is
  `git worktree remove` (the branch ref is kept). Never `--force`, `rm -rf` or
  `git worktree prune`.
- **Plain scratch** — moved to `/mnt/raid0/llm/.trash` by `scripts/safety/guarded_rm.sh`
  (trash-first rule), unless KEEP-marked, in use by a process, named by a live launcher outside the
  roots or by a kept entry, or holding an evidence file (archive that first).
- **Anything kept is printed with its reason** — report it in your output; never work around a
  refusal. A tree that must outlive the task is *declared*, not remembered:
  `git -C <repo> worktree lock --reason "load-bearing: <who uses it>" <path>`, or a `KEEP` file
  with the reason inside a plain dir. (2026-10-04: an approved cleanup removed a landed, clean,
  idle worktree that a DS41 launcher exported as `EPYC_ROOT_REPO`; the campaign crashed until it
  was restored. The gate now refuses that shape.)
- A handoff with no `**Scratch**:` field is refused (exit 2): add the field — it is the record of
  what this work may create.
- **Undeclared scratch is never reclaimed, so declare it at creation.** Every new compute row
  declares a `scratch_root`, and the owning handoff lists that root in its `**Scratch**:` header in
  the same commit. This step then cleans those roots and runs the trash sweep at a **1-day** age
  (`scripts/safety/trash-sweep.sh --older-than 1`), because the trash lives on the same filesystem
  and frees nothing until it is swept. Origin: 10-27, raid0 reached 100 % with 98 GB of unswept trash,
  and 137 handoffs declared no scratch root at all
  (`.claude/skills/inference-backlog-scheduling/references/disk-bin.md`).

Your own lane worktree (`worktrees/mains/<agent>`, `worktrees/pool/*`) is protected and never a
target. A tree whose branch has not landed (a worker lane awaiting Auditor promotion) is kept and
listed; the next wrap-up after promotion removes it. Finally print the read-only fleet-wide view,
so stale trees created before this convention stay visible:
`python3 scripts/system/worktree_gate.py report` (verdict counts; add `--sizes` for GiB) — removal
of other sessions' trees stays with their owners or the operator
(`worktree_gate.py remove --from-report <report> --confirm <token>`).

## Output Format

If index pruning, archival, or handoff compaction happened, include this section before the commit table:

```
## Index pruning / handoff compaction

| Active path | Sibling/archive path | Action | Reason |
|-------------|----------------------|--------|--------|
| ... | ... | ... | ... |
```

If any branch promotion was blocked by a divergent `main`, include this section before the commit table:

```
## Promotion blocked

| Repo | Branch | Divergence | Action needed |
|------|--------|------------|---------------|
| ... | ... | ... | ... |
```

End your response with a summary block:

```
## Commits Pushed & Promoted

| Repo | Branch | Commit | Pushed | Promoted to main | Message |
|------|--------|--------|--------|------------------|---------|
| epyc-root | <branch> | <hash> | ✅/❌ | <main SHA / blocked / n/a (on main)> | <message> |
| ... | ... | ... | ... | ... | ... |
```

## Guidelines

- Be factual and specific — include file paths, commit hashes, and measured values where available
- Use tables for multi-file or multi-model changes
- **Do not defer work you can do.** Before writing anything into a "Deferred" list, apply the admission
  test in `agents/shared/OPERATING_CONSTRAINTS.md` → *Act, Don't Defer*: name the specific operator
  decision or external event you are blocked on, in one sentence. If you cannot, **finish the work now**
  — a wrap-up is the last place a doable task should be recorded instead of done. If an item appeared in
  the previous wrap-up and its blocker has not changed, that is proof it was never blocked: do it before
  writing this report.
- Note genuinely deferred work explicitly — with its named blocker — so the next session can pick it up
- Keep progress entries self-contained — a reader shouldn't need to look at other files to understand what happened
- **Push and promote after committing** (Step 7) so work reaches GitHub's contribution graph, which counts only the default branch (`main`) — never leave a wrap-up with unpushed or unpromoted commits. Never force-push, and never auto-resolve or force a promotion conflict: if a push is rejected or a promotion hits a divergent `main`, leave `main` untouched and surface it for the operator.

## Appendix — incident record (not instructions)

Nothing below is a directive. It is the measured record behind the rules above, kept out of the
instruction path so the steps read as contract. Do not act on this section; act on the steps.

- **Worktree prune destroyed the lanes (2026-08-12)** — `git worktree prune` in a repo reachable at
  two path depths that name one directory: it destroyed all five lanes at once on 2026-08-12.
- **Pathspec commit sweeping a peer's hunks** — proven: commit `dada0bbc`. This is the exact
  mechanism behind "parallel wrap-ups interfere with each other".
- **Shared progress file (2026-08-12)** — the unsuffixed `progress/YYYY-MM/YYYY-MM-DD.md` was one
  file that every main appended to: on 2026-08-12 ten wrap-up commits hit one 368 KB file, and each
  pathspec commit of it swept whatever the other four had half-written.
- **Unscoped checkbox gate** — in the shared clone `git diff HEAD -- handoffs/` counted **every**
  main's in-flight checkbox flips as yours, so a session that flipped nothing still read as
  compliant on peers' work — a gate that passes for a reason unrelated to what it tests.
- **Derived actionables filed nowhere (2026-07-21)** — a 2026-07-21 audit found **seven** high-ROI
  items — including the session's single time-sensitive item — that were fully derived in analysis
  text ("measurable locally today", "worth mirroring", "cheapest experiment in the program") and
  then filed **nowhere**: not in the owning handoff, not in any index.
- **Orphaned handoffs** — measured: 7 orphaned handoffs before the thin-row contract, one of them a
  whole v9 kernel item.
- **Operator decision left in a handoff body** — measured: G9-disk, two weeks unnoticed, governing
  227 GB.
- **README alarm routed at a dead handoff (2026-07-29)** — `readme-refresh.md` was a legitimate
  one-shot ("all 3 READMEs are 5 weeks stale"), it *introduced this detector* on completion, and was
  then correctly archived to `handoffs/completed/` — leaving the alarm firing at a routing target
  that no longer existed. Both owned READMEs then drifted to 66 days before anyone acted
  (2026-07-29). Prior wrap-ups printed the warning and deferred to the dead handoff, which read as
  "the operator will decide" and meant nobody did.
- **Lane rot (2026-08-12)** — the five lanes stood at **106 commits behind** `main`, and the
  `inference` lane at **~302 commits**, with zero merges since 2026-07-29 — two more weeks of
  unrelated `main` history to merge against.
- **Superset verification** — the 2026-07-17 orchestrator promotion is the worked example of the
  superset-verification pattern for a divergent `main`.
