# DHM-11: Codex / OpenCode Per-Harness Hook Coverage Matrix + Draft D9 Guard Ports (absorbs DHM-10)

**Status:** DRAFT — D9 per-hook-edit operator ack required before applying any live hook change. Nothing here is applied: no file under `scripts/hooks/`, `.claude/`, `~/.claude/`, `~/.codex/` or `~/.config/` was modified; every patch below is inert text.
**Date:** 2026-12-26
**Scope:** `DHM-11` (hook coverage for Codex and OpenCode in general; operator Round-2 approval 2026-12-25) plus the absorbed `DHM-10` (`pgrep_pattern` guard coverage).
**Tracking:** `handoffs/active/memory-program.md` (`DHM-10`, `DHM-11`). Format follows `dhm8-glob-rm-hook-proposal.md` and `dhm9-wholesale-git-add-attribution-and-fix.md`.
**Mining source:** run `full-20261022T1310Z` (`harness_uncovered` classification per guarded class).

---

## 1. Motivation (mining numbers carried from the handoff)

Both Codex and OpenCode are classed `harness_uncovered` for every guarded class: the guards live as Claude Code `PreToolUse` entries, so a would-fire in another harness is never blocked.

| Class | Harness | Would-fire | Blocked | Note |
|---|---|---:|---:|---|
| `git_worktree_prune_or_force` | Codex | 442 | 0 | no hook path at all |
| `write_tool_outside_allowlist` | OpenCode | 7,138 | 0 | allowlist is Claude-rooted (see 3.1) |
| `pgrep_pattern` | OpenCode | 17.57 / 1,000 calls | 1 of 1,659 blocked | 1,658 of 1,659 slipped |
| `pgrep_pattern` | Codex | 2.02 / 1,000 calls | 59 of 948 blocked | 889 of 948 slipped |
| `pgrep_pattern` | Claude | 3.59 / 1,000 calls | n/a | baseline, hook present |

Caveat: "would-fire" is a regex-level classification over transcripts. It over-counts relative to what the scanner would actually deny (the scanner strips quoted text and heredocs, resolves realpaths and honours the allowlist). Treat counts as an upper bound on needed coverage, not as a violation count.

---

## 2. Per-Harness Coverage Matrix

Legend: **LIVE** = enforced today; **PARTIAL** = enforced for a subset or by a different mechanism; **NONE** = uncovered; **GIT** = enforced in the git-hook layer, shared by all three harnesses because it runs inside `git` itself.

| # | Guarded class (scripts/hooks/) | Claude Code | Codex CLI | OpenCode | Decision (Codex / OpenCode) |
|---|---|---|---|---|---|
| 1 | `filesystem_containment` / `write_tool_outside_allowlist` (`check_filesystem_containment.sh`, `check_filesystem_path.sh`, `filesystem_containment_scan.py`, `filesystem_allowlist.yaml`) | LIVE (Bash + Write/Edit) | PARTIAL: shell bridge `codex_filesystem_containment.py`; `apply_patch` payloads not scanned (stated residual gap); allowlist not Codex-calibrated | PARTIAL: plugin plus generated `permission.bash` denies (`generate_opencode_permissions.py`); Write/Edit tool paths checked against a Claude-rooted allowlist, hence 7,138 would-fires | **PORT (calibrate)** / **PORT (calibrate)** |
| 2 | `git_worktree_prune_or_force` / destructive git (`check_destructive_git.sh`: worktree repair/prune, gc, maintenance) | LIVE | NONE (442 would-fire, 0 blocked) | NONE | **PORT** / **PORT** |
| 3 | `git_clean` / untracked (`check_git_clean.sh`, `git_clean_scan.py`, `check_git_clean_untracked.py`) | LIVE | NONE | NONE | **PORT** / **PORT** (bundled with row 2 wrapper) |
| 4 | `git_sequencer` (`check_git_sequencer.sh`, `git_sequencer_scan.py`) | LIVE | NONE | NONE | **PORT** / **PORT** (bundled) |
| 5 | wholesale `git add` (DHM-9; `check_commit_hygiene.py`) | NOT wired per DHM-9 finding (hook removed from settings); proposal filed separately | NONE | NONE | **DEFER to DHM-9 ack**; port only after the DHM-9 predicate is live for Claude, then reuse via the same wrapper |
| 6 | `destructive_scratch` / glob rm (DHM-8; `check_destructive_scratch.sh`, `destructive_scratch_scan.py`, `destructive_scratch_pins.json`) | LIVE (glob_rm extension pending DHM-8 ack) | NONE (4 strict would-fire) | NONE (47 strict would-fire) | **PORT** / **PORT** (low volume, same scanner; ride along with DHM-8 ack) |
| 7 | `pattern_kill` (`pkill -f`, `killall`, name-pattern kill; `check_process_pattern_kill.sh`, `process_pattern_kill_scan.py`) | LIVE | NONE | NONE | **PORT** / **PORT** (kill-only enforcement) |
| 8 | `pgrep_pattern` (read-only name-pattern lookup; same scanner) | LIVE (3.59 / 1,000 calls) | NONE (889 of 948 slipped) | NONE (1,658 of 1,659 slipped) | **DECLINE** / **DECLINE** as a standalone block; see 3.2 |
| 9 | `inference_launch_claim` (`check_inference_launch_claim.sh`, `inference_launch_claim_scan.py`) | LIVE | NONE | NONE | **PORT** / **PORT** |
| 10 | `inference_region_claim` (`check_inference_region_claim.sh`, `inference_claim_scan.py`) | LIVE | NONE | NONE | **PORT** / **PORT** (claim-state reader is harness-independent) |
| 11 | `live_holder_interference` (`check_live_holder_interference.sh`) | LIVE | NONE | NONE | **PORT** / **PORT** |
| 12 | `llama_cli_guard` (`check_llama_cli_guard.sh`, `llama_cli_guard_scan.py`) | LIVE | NONE | NONE | **PORT** / **PORT** (bundled with row 9 launch wrapper) |
| 13 | `pytest_safety` (`check_pytest_safety.sh`, `pytest_worker_scan.py`) | LIVE | NONE | NONE | **PORT** / **PORT** (cheap, shell-only) |
| 14 | `sigpipe_grep_q` (`check_sigpipe_grep_q.py`) | LIVE | NONE | NONE | **DECLINE** / **DECLINE**: correctness lint for pipelines under `pipefail`; harm is a flaky exit code, not state loss; revisit if mining shows Codex/OpenCode hits |
| 15 | `trust_boundary_edit` (`check_trust_boundary_edit.sh`) | LIVE | NONE | NONE | **PORT** / **PORT** (guards instruction/hook files themselves; see 3.3) |
| 16 | `operator_apply_copy` (`check_operator_apply_copy.sh`, `operator_apply_copy_scan.py`) | LIVE | NONE | NONE | **PORT** / **PORT** (bundled with row 15) |
| 17 | `d9_loop_plane` (`check_d9_loop_plane.py`) | LIVE | NONE | NONE | **PORT** / **PORT** (bundled with row 15; same file-path predicate) |
| 18 | `commit_hygiene` (git pre-commit: `pii_precommit.sh`, `check_commit_bloat.py`, `check_stale_index.py`, `handoff_mass_deletion_warn.py`, etc., via `install_git_hooks.sh`) | GIT | GIT | GIT | **NO PORT NEEDED**: runs inside `git commit` for every harness; verify install per clone/worktree only |
| 19 | `push_rc_chain` (`check_push_rc_chain.py`) | GIT / LIVE | GIT | GIT | **NO PORT NEEDED** |
| 20 | `pre_push_serialization_guard` (`pre_push_serialization_guard.sh`) | GIT | GIT | GIT | **NO PORT NEEDED** |

Not classed as per-harness guards (context/accounting/session hooks, not safety classes): `agents_*_guard.sh`, `benchmark_context.sh`, `claude_accounting_context.sh`, `skills_context.sh`, `session_start_*.py`, `posttool_*`, `check_question_discipline.py`, `check_agent_dispatch.py`. These shape Claude Code context and have no Codex/OpenCode equivalent surface; explicitly out of scope.

---

## 3. Port-or-Decline Rationale

### 3.1 Calibrating the allowlist per harness (the 7,138)

`filesystem_allowlist.yaml` is one flat prefix list (`schema: session_bus.filesystem_allowlist.v1`) whose only entry is the keeper cgroup path; the containment roots in `filesystem_containment_scan.py` are Claude/`/workspace`-rooted. OpenCode and Codex write to legitimately different roots:

- OpenCode: per-project `opencode.json` and `.opencode/`, global `~/.config/opencode/`, and `~/.local/share/opencode/` (sessions, snapshots, logs).
- Codex: `~/.codex/` (config, sessions, history, logs), plus its per-session temp dirs.
- Both: lane worktrees under the scratch tree, which the Claude allowlist reaches only via the Claude cwd.

Mechanism for the 7,138: the OpenCode Write/Edit tool reports absolute paths; any path outside the Claude-rooted roots is classified `write_tool_outside_allowlist`, including OpenCode's own state dirs and worktree-relative paths that resolve outside `/workspace`. These are not equivalent to a Claude out-of-root write. Before porting, **re-score the 7,138 against the calibrated allowlist** (section 4.1) to split them into (a) native-state noise to allow, (b) real out-of-root writes to keep refused. That re-score is a read-only mining pass and a precondition for the ack; the draft below deliberately allows only the native config/state prefixes, not broad home or tmp trees.

Rule: calibration adds per-harness *native state* prefixes only. It never adds source or data roots, and CLASS A (privileged host ops) stays closed regardless of harness.

### 3.2 pgrep_pattern (absorbed DHM-10): explicit decline, kill-only enforcement

`pgrep` alone is read-only; the harm in INC-20260731 and INC-20260812 was the name-pattern *kill*. `pattern_kill` is counted and enforced separately (row 7), and porting it to both harnesses removes the harmful half. Blocking read-only lookups would add friction on 17.57 / 1,000 OpenCode calls (and Codex 2.02) for no state-safety gain, and agents commonly use `pgrep -f` to *avoid* killing the wrong process. **Decision: DECLINE a standalone `pgrep_pattern` block for Codex and OpenCode; PORT `pattern_kill`.**
Residual: a `pgrep -f X | xargs kill` pipeline is a kill and must be caught by the `pattern_kill` scanner's pipeline handling (test in checklist item 6). Revisit only if mining shows a pgrep-derived mis-kill in these harnesses.

### 3.3 Instruction-surface and D9 files

`trust_boundary_edit`, `operator_apply_copy` and `d9_loop_plane` protect hook files and instruction surfaces. Without them, Codex/OpenCode could edit a live hook and silently erase every other port. These are PORT, and listed last in the ack order: the ports should land **after** the substantive guards, since the protection of the guards is what makes them durable.

### 3.4 Git-hook layer

Rows 18-20 are enforced inside git for every harness. The only action is a read-only check that `core.hooksPath`/installed hooks exist in each clone and lane worktree used by Codex/OpenCode (`install_git_hooks.sh --check` if supported; otherwise inspect). No port.

---

## 4. Draft D9 Guard Port Specs (inert; apply only after per-edit ack)

Design principle: **one scanner, thin bridges.** Do not copy rule tables into Codex/OpenCode configs (the INC-20260823 duplicated-rule drift). Each bridge adapts the harness wire format to the existing scanner and returns that harness's block signal.

### 4.1 Patch A — calibrated per-harness allowlist (`scripts/hooks/filesystem_allowlist.yaml`)

The scanner reads one flat list today. Minimal-change draft keeps the schema and adds native-state prefixes with a `harness:` annotation (ignored by the current parser unless it rejects unknown keys; **verify**, see checklist item 1). If the parser is strict, use the alternative of one entry per path without the annotation and rely on `reason`.

```yaml
# --- DHM-11 draft: per-harness native state (append under entries:) ---
  - path: /home/node/.config/opencode
    reason: OpenCode global config dir (native; DHM-11 calibration)
    harness: opencode
    added_by: operator
    added_on: 2026-12-26
  - path: /home/node/.local/share/opencode
    reason: OpenCode sessions/snapshots/logs (native; DHM-11 calibration)
    harness: opencode
    added_by: operator
    added_on: 2026-12-26
  - path: /home/node/.codex
    reason: Codex config/sessions/history/logs (native; DHM-11 calibration)
    harness: codex
    added_by: operator
    added_on: 2026-12-26
# Deliberately NOT added: broad /tmp, /home/node, /mnt/raid0/llm/tmp trees.
# Lane worktrees stay governed by the worktree-aware resolution in the scanner.
```

Caveat: the allowlist is harness-blind at scan time, so a prefix granted for OpenCode also opens it to Claude. Acceptable because these are harness-private state dirs, but note that an allowlisted `~/.codex` lets any harness rewrite Codex config and hooks, which weakens D9 for `~/.codex/config.toml`. **Recommended refinement requiring a scanner change (separate ack):** honour `harness:` via an `EPYC_HARNESS` env set by each bridge, and exclude `config.toml`/`hooks*` from the `.codex` grant. Until then, prefer granting only `/home/node/.codex/sessions` and `/home/node/.codex/log`:

```yaml
  - path: /home/node/.codex/sessions
    reason: Codex session transcripts (native; narrower than ~/.codex to keep config.toml D9-protected)
    added_by: operator
    added_on: 2026-12-26
```

(Use this narrower form in place of the `/home/node/.codex` entry above unless the harness-aware scanner change is acked.)

### 4.2 Patch B — Codex port (`~/.codex/config.toml` hook entries + new wrapper)

Builds on `codex_filesystem_containment.py` (exit 2 plus stderr reason = block). Codex has no per-class hook files, so add a single dispatcher that fans out to the existing Claude scanners via their shell entry points, feeding them the Claude-shaped JSON they already read (`.tool_input.command`, `cwd`). New file (draft, not created):

```python
#!/usr/bin/env python3
"""scripts/hooks/codex_guard_dispatch.py -- DRAFT (DHM-11, D9 ack required).
Codex PreToolUse bridge: runs the SAME shell hooks Claude uses, unchanged.
Block = exit 2 + stderr reason (Codex wire format, per codex_filesystem_containment.py).
"""
import json, os, subprocess, sys

HOOKS = os.path.dirname(os.path.abspath(__file__))
# Order: substantive guards first, D9-protection last (see DHM-11 3.3).
SHELL_GUARDS = [
    "check_destructive_git.sh",          # worktree prune/repair, gc, maintenance
    "check_git_clean.sh",
    "check_git_sequencer.sh",
    "check_destructive_scratch.sh",
    "check_process_pattern_kill.sh",     # pkill/killall; pgrep is DECLINED
    "check_inference_launch_claim.sh",
    "check_inference_region_claim.sh",
    "check_live_holder_interference.sh",
    "check_llama_cli_guard.sh",
    "check_pytest_safety.sh",
]

def main() -> int:
    try:
        ev = json.load(sys.stdin)
    except Exception:
        return 0  # fail-open on unparseable input, same as the shell hooks
    ti = ev.get("tool_input") or {}
    cmd = ti.get("command")
    if not cmd:
        return 0
    if isinstance(cmd, list):          # Codex may send argv; join for the scanners
        cmd = " ".join(cmd)
    payload = json.dumps({"tool_name": "Bash", "tool_input": {"command": cmd},
                          "cwd": ev.get("cwd", os.getcwd())})
    for g in SHELL_GUARDS:
        p = subprocess.run(["bash", os.path.join(HOOKS, g)], input=payload,
                           text=True, capture_output=True, cwd=ev.get("cwd") or None)
        if p.returncode == 2:
            sys.stderr.write(p.stderr or f"blocked by {g}\n")
            return 2
    return 0

if __name__ == "__main__":
    sys.exit(main())
```

Wiring (draft addition to `~/.codex/config.toml`, beside the existing containment entry):

```toml
[[hooks.PreToolUse]]
command = "python3 /workspace/scripts/hooks/codex_guard_dispatch.py"
timeout_sec = 15
status_message = "epyc guard dispatch"
```

Known limits to state at ack: (a) `apply_patch` and file-tool edits are not shell commands, so the `trust_boundary_edit`/`d9_loop_plane` file predicates need the `file_path` branch (reuse the `--check-path` semantics of `codex_filesystem_containment.py`), not this shell fan-out; (b) the Claude hooks signal deny with exit 2 today, which is assumed here and must be verified per script (checklist item 2) because some may emit JSON `permissionDecision` instead; (c) this host runs `sandbox_mode = "danger-full-access"`, so there is no sandbox backstop.

### 4.3 Patch C — OpenCode port (`generate_opencode_permissions.py` + plugin)

Two layers, mirroring the existing design: generated literal-prefix denies as defense in depth, and the plugin as the real gate.

(1) Static deny literals for the unambiguous prefixes. These belong in the generator's tables (so `--check` parity holds), not hand-edited into `opencode.json`. Draft extra entries for the generator's rule export:

```json
{
  "git worktree prune*": "deny",
  "git worktree repair*": "deny",
  "git worktree remove --force*": "deny",
  "git gc*": "deny",
  "git maintenance run*": "deny",
  "git clean -f*": "deny",
  "pkill -f*": "deny",
  "sudo pkill -f*": "deny",
  "killall*": "deny"
}
```

These over-approximate by design (prefix globs; `git -C DIR worktree prune` and `cd x && git ...` slip past them), hence layer 2.

(2) Plugin bridge (draft, extends the existing `.opencode/plugins/filesystem-containment.ts`; shown as a minimal `tool.execute.before` handler):

```ts
// DRAFT (DHM-11, D9 ack required): fan out to the same shell guards Claude uses.
import { spawnSync } from "node:child_process";
const HOOKS = "/workspace/scripts/hooks";
const GUARDS = [
  "check_destructive_git.sh", "check_git_clean.sh", "check_git_sequencer.sh",
  "check_destructive_scratch.sh", "check_process_pattern_kill.sh",
  "check_inference_launch_claim.sh", "check_inference_region_claim.sh",
  "check_live_holder_interference.sh", "check_llama_cli_guard.sh",
];
export const EpycGuards = async () => ({
  "tool.execute.before": async (input: any, output: any) => {
    if (input.tool !== "bash") return;
    const cmd = output.args?.command ?? "";
    const payload = JSON.stringify({ tool_name: "Bash", tool_input: { command: cmd }, cwd: process.cwd() });
    for (const g of GUARDS) {
      const p = spawnSync("bash", [`${HOOKS}/${g}`], { input: payload, encoding: "utf8" });
      if (p.status === 2) throw new Error(p.stderr || `blocked by ${g}`);
    }
  },
});
```

Write/Edit tool paths continue to use the existing containment check with the calibrated allowlist from Patch A.

### 4.4 Port ordering and fail posture

Fail-open on parse errors and missing `jq` matches the shell hooks' existing posture; the launch-claim scanner keeps its own fail-closed branch. The dispatch layer must not turn a scanner crash into a silent allow for `inference_launch_claim` (the scanner already denies on crash when a coarse regex sees an inference binary; the bridge only forwards its exit code).

---

## 5. D9 Operator Ratification Checklist (one live edit per line; each needs its own ack)

Common test: `nice -n 19 taskset -c 24-27 python3 -m pytest scripts/hooks/tests/test_harness_guard_parity.py scripts/hooks/tests/test_filesystem_containment.py -q`. Common rollback: revert the single edited file to its prior content (`git checkout -- <file>` on the tracked file, or remove the added `[[hooks.PreToolUse]]` block for untracked home configs; home-dir configs must be backed up to `<file>.bak-DHM11` before the edit).

| # | Live edit | Target file | Rollback | Test command (plus a manual negative/positive probe) |
|---|---|---|---|---|
| 1 | Patch A allowlist entries (OpenCode config, state; Codex sessions) | `scripts/hooks/filesystem_allowlist.yaml` | `git checkout -- scripts/hooks/filesystem_allowlist.yaml` | `python3 scripts/hooks/filesystem_containment_scan.py --check-path /home/node/.local/share/opencode/x` allows; `--check-path /etc/x` still refuses; confirm parser accepts the `harness:` key or drop it |
| 2 | Verify deny-signal convention of every shell guard (read-only audit, no edit) | n/a | n/a | Feed a known-bad payload to each of the 10 shell guards; record exit code and stderr; abort the port for any guard that does not use exit 2 |
| 3 | New file `codex_guard_dispatch.py` | `scripts/hooks/codex_guard_dispatch.py` (new) | `rm` the new file (single path, no glob) | `echo '{"tool_input":{"command":"git worktree prune"},"cwd":"/workspace"}' \| python3 scripts/hooks/codex_guard_dispatch.py; echo $?` expects 2; benign `ls` expects 0 |
| 4 | Wire dispatcher into Codex | `/home/node/.codex/config.toml` | restore `config.toml.bak-DHM11` | New Codex session: attempt `git worktree prune` in a throwaway clone; expect block with reason |
| 5 | Generator rule additions (literal denies) | `scripts/hooks/generate_opencode_permissions.py` | `git checkout -- scripts/hooks/generate_opencode_permissions.py` | `python3 scripts/hooks/generate_opencode_permissions.py --check` (parity), then pytest `test_harness_guard_parity.py` |
| 6 | Regenerate OpenCode permission blocks | `/workspace/opencode.json`, `/home/node/.config/opencode/opencode.jsonc` | restore from `.bak-DHM11`; or `git checkout -- opencode.json` | `generate_opencode_permissions.py --check` exits 0; probe `pkill -f foo` blocked and `pgrep -f foo` NOT blocked (DECLINE honoured); probe `pgrep -f foo \| xargs kill` blocked |
| 7 | OpenCode plugin bridge | `.opencode/plugins/filesystem-containment.ts` (or new sibling plugin file) | `git checkout -- .opencode/plugins/` | Throwaway project: bash `git gc` blocked; `git status` allowed |
| 8 | Instruction/D9-surface file predicates for Codex/OpenCode Write/Edit/apply_patch (rows 15-17) | `codex_filesystem_containment.py` and the plugin (file_path branch) | `git checkout --` both | Edit attempt on `scripts/hooks/check_destructive_git.sh` via each harness is refused; edit on a scratch file allowed |
| 9 | (Optional, separate ack) harness-aware allowlist (`EPYC_HARNESS`) in the scanner | `scripts/hooks/filesystem_containment_scan.py` | `git checkout --` | `test_filesystem_containment.py` plus a Codex-only grant not honoured for Claude |
| 10 | Verify (read-only) git-hook layer installed in each Codex/OpenCode clone and lane worktree | n/a | n/a | `git config core.hooksPath` and hook presence per clone; no edit unless missing |

Pre-ack deliverables still owed (none require a live edit): (i) re-score the 7,138 `write_tool_outside_allowlist` would-fires against Patch A to publish the noise/real split; (ii) the exit-code audit in item 2; (iii) confirm Codex `hooks.PreToolUse` supports multiple entries without ordering side effects.

Rows 5 (wholesale `git add`) and the DHM-8 glob_rm extension wait on their own D9 acks; this document adds no new ack for them.
