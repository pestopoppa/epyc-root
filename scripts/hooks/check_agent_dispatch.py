#!/usr/bin/env python3
"""PreToolUse hook (matcher ``Agent|Task``): audit and ENFORCE main-thread subagent dispatches.

FM-8 (handoffs/active/coordination-and-churn-pipeline.md). ENFORCE MODE: a dispatch
is DENIED (exit 2, message on stderr, same convention as guard_production_kernel.py)
when it sets no ``model`` (and the subagent_type's ``.claude/agents/<type>.md`` does
not declare ``model:``) or no ``effort`` (and that file does not declare ``effort:``).
Exempt: ``fork`` and ``EXEMPT_TYPES``. Malformed input and internal errors still fail
OPEN (exit 0). Every other finding below remains a warning.

Acts only on the MAIN thread: a hook payload carrying ``agent_id`` fires inside a
subagent and is skipped without logging.

Findings (each is a warning, never a denial; denials are separate, see above):
  no_model_non_project_type  no ``model`` and ``subagent_type`` is not a project
                             type (``.claude/agents/<name>.md`` with ``model:``
                             frontmatter); the dispatch silently inherits the
                             main thread's (most expensive) model.
  fork_cheaper_model         a ``fork`` was given a cheaper ``model``; a fork runs
                             on its parent's model, so the override is ignored.
                             A fork with no ``model`` is correct and not flagged.
  build_without_claim        (AK audit C3, 2026-11-20) the prompt runs a build or
                             compute verb (cmake/make/hipcc/gcc/cargo/ninja) pinned
                             with ``taskset`` but names no compute claim
                             (``claim``/``region-lock``/``build row``/grant). 39 of
                             413 audited briefs carried the claim. WARN, never a
                             denial; the warning reaches the model as
                             ``additionalContext``.

Every handled dispatch appends one JSONL line to ``logs/agent_dispatch_audit.jsonl``
(override: ``AGENT_DISPATCH_AUDIT_LOG``) carrying this file's sha256 as ``hook_sha``.
The prompt text is never logged.
"""
from __future__ import annotations

import datetime as _dt
import hashlib
import json
import os
import re
import sys
from pathlib import Path

MODE = "enforce"
# Harness built-in types that need no model/effort (plus "fork", handled separately).
EXEMPT_TYPES = frozenset({"Explore", "Plan", "statusline-setup", "claude-code-guide", "web-fetch"})
CHEAP_TYPES = "explorer, clerk, runner"
HOOK_PATH = Path(__file__).resolve()
CHEAPER_MODEL_MARKERS = ("haiku", "sonnet")
DISPATCH_TOOLS = ("Agent", "Task")


def hook_sha() -> str:
    try:
        return hashlib.sha256(HOOK_PATH.read_bytes()).hexdigest()
    except OSError:
        return "unreadable"


def project_dir() -> Path:
    env = os.environ.get("CLAUDE_PROJECT_DIR")
    return Path(env) if env else HOOK_PATH.parents[2]


def audit_log_path() -> Path:
    env = os.environ.get("AGENT_DISPATCH_AUDIT_LOG")
    return Path(env) if env else project_dir() / "logs" / "agent_dispatch_audit.jsonl"


def frontmatter(path: Path) -> dict:
    """Minimal ``key: value`` frontmatter reader (no YAML dependency)."""
    out: dict = {}
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return out
    if not lines or lines[0].strip() != "---":
        return out
    for line in lines[1:]:
        if line.strip() == "---":
            break
        if ":" in line and not line.startswith((" ", "\t", "#")):
            key, _, value = line.partition(":")
            out[key.strip()] = value.strip().strip("'\"")
    return out


def project_types() -> dict:
    """Map project subagent name -> declared model (only types that declare one)."""
    types: dict = {}
    agents_dir = project_dir() / ".claude" / "agents"
    try:
        files = sorted(agents_dir.glob("*.md"))
    except OSError:
        return types
    for path in files:
        meta = frontmatter(path)
        if meta.get("model"):
            types[meta.get("name") or path.stem] = meta["model"]
    return types


def type_meta(subagent_type) -> dict:
    """Frontmatter of ``.claude/agents/<subagent_type>.md`` ({} if absent/invalid)."""
    if not isinstance(subagent_type, str) or not re.fullmatch(r"[\w.-]+", subagent_type):
        return {}
    return frontmatter(project_dir() / ".claude" / "agents" / f"{subagent_type}.md")


def deny_reasons(tool_input: dict) -> list:
    """Missing-field reasons (``model``/``effort``) that make this dispatch a denial."""
    st = tool_input.get("subagent_type")
    if isinstance(st, str) and (st.lower() == "fork" or st in EXEMPT_TYPES):
        return []
    meta = type_meta(st)
    missing = []
    if not tool_input.get("model") and not meta.get("model"):
        missing.append("model")
    if not tool_input.get("effort") and not meta.get("effort"):
        missing.append("effort")
    return missing


BUILD_VERB = re.compile(r"(?<![\w.-])(cmake|make|hipcc|gcc|g\+\+|clang\+\+|cargo|ninja)(?![\w.-])")
TASKSET = re.compile(r"\btaskset\b")
CLAIM = re.compile(r"\bclaim|region[- ]lock|build[- ]row|\bgrant\b|run_direct|EPYC_REGION", re.I)


def build_without_claim(prompt) -> bool:
    if not isinstance(prompt, str):
        return False
    return bool(BUILD_VERB.search(prompt) and TASKSET.search(prompt) and not CLAIM.search(prompt))


def classify(tool_input: dict, types: dict) -> list:
    """Return the list of warning codes for one main-thread dispatch."""
    subagent_type = tool_input.get("subagent_type")
    model = tool_input.get("model")
    is_fork = isinstance(subagent_type, str) and subagent_type.lower() == "fork"
    findings = []
    if is_fork:
        if isinstance(model, str) and any(m in model.lower() for m in CHEAPER_MODEL_MARKERS):
            findings.append("fork_cheaper_model")
    elif not model and not (isinstance(subagent_type, str) and subagent_type in types):
        findings.append("no_model_non_project_type")
    if build_without_claim(tool_input.get("prompt")):
        findings.append("build_without_claim")
    return findings


NOTES = {
    "no_model_non_project_type": (
        "dispatch has no `model` and is not a project type "
        "(explorer/runner/clerk): it will inherit the main thread's model. "
        "Pass `model` or use a project type."
    ),
    "fork_cheaper_model": (
        "a `fork` runs on its parent's model; the cheaper `model` you passed is "
        "ignored. Use a typed subagent to get a cheaper tier."
    ),
    "build_without_claim": (
        "the brief runs a build/compute verb under `taskset` but names no compute "
        "claim. Add the claim to the brief (region-lock / build row / grant id) so "
        "the subagent does not build on cores another session holds."
    ),
}


def append_audit(record: dict) -> None:
    path = audit_log_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, sort_keys=True) + "\n")


def base_record(verdict: str, findings: list) -> dict:
    return {
        "ts": _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "hook": "check_agent_dispatch",
        "hook_sha": hook_sha(),
        "mode": MODE,
        "verdict": verdict,
        "findings": findings,
    }


def handle(raw: str):
    try:
        payload = json.loads(raw)
        if not isinstance(payload, dict):
            raise ValueError("payload is not an object")
        tool_input = payload.get("tool_input")
        if not isinstance(tool_input, dict):
            raise ValueError("tool_input missing or not an object")
    except (ValueError, TypeError) as exc:
        record = base_record("malformed", ["malformed_input"])
        record["error"] = str(exc)[:200]
        record["input_bytes"] = len(raw.encode("utf-8", "replace"))
        append_audit(record)
        sys.stderr.write(f"[check_agent_dispatch] WARN malformed hook input allowed: {exc}\n")
        return

    if payload.get("agent_id"):
        return  # inside a subagent: main thread only

    tool_name = payload.get("tool_name")
    if tool_name is not None and tool_name not in DISPATCH_TOOLS:
        return  # mis-registered matcher: not a dispatch

    findings = classify(tool_input, project_types())
    missing = deny_reasons(tool_input)
    record = base_record("deny" if missing else ("warn" if findings else "ok"), findings)
    if missing:
        record["denied_missing"] = missing
    record.update(
        tool_name=tool_name,
        subagent_type=tool_input.get("subagent_type"),
        model=tool_input.get("model"),
        session_id=payload.get("session_id"),
    )
    try:
        append_audit(record)
    except Exception:
        if not missing:  # a denial must not depend on the audit log being writable
            raise
    for code in findings:
        sys.stderr.write(f"[check_agent_dispatch] WARN {code}: {NOTES[code]}\n")
    if missing:
        return (f"[check_agent_dispatch] DENY: dispatch missing {' and '.join(missing)}. Add "
                f'model: "haiku"|"sonnet"|"opus" and effort: "low"|"medium"|"high" to the tool input, '
                f"or use a cheap typed agent ({CHEAP_TYPES}).")
    if "build_without_claim" in findings:   # stderr on exit 0 never reaches the model; this does
        json.dump({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "additionalContext": f"[check_agent_dispatch] WARN build_without_claim: {NOTES['build_without_claim']}",
        }}, sys.stdout)


def main() -> int:
    try:
        deny = handle(sys.stdin.read())
        if deny:
            print(deny, file=sys.stderr)
            return 2
    except Exception as exc:  # internal errors fail open
        try:
            sys.stderr.write(f"[check_agent_dispatch] internal error allowed: {exc!r}\n")
        except Exception:
            pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
