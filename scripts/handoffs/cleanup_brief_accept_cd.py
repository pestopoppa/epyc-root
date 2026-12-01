#!/usr/bin/env python3
"""Deterministic cleanup of `cd X &&` acceptances in `handoffs/active/briefs/*.md` (TF-ACCEPT-CD-CLEANUP).

Rewrites task-brief `acceptance` commands that fail `taskflow/brief.py` rule (f)
(`_CWD_CHANGE`: leading `cd <repo> && ...`) into worktree-relative commands while
preserving every other YAML front-matter key and formatting byte-for-byte.

Usage:
  python3 scripts/handoffs/cleanup_brief_accept_cd.py --dry-run
  python3 scripts/handoffs/cleanup_brief_accept_cd.py --apply
  python3 scripts/handoffs/cleanup_brief_accept_cd.py --check
"""

from __future__ import annotations

import argparse
import json
import re
import shlex
import sys
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_BRIEF_DIR = REPO_ROOT / "handoffs" / "active" / "briefs"

sys.path.insert(0, str(REPO_ROOT / "scripts" / "coordination"))
from taskflow import brief as _brief

_CD_PREFIX = re.compile(r"^cd\s+(\S+)\s*&&\s*(.+)$", re.DOTALL)

# Known repository/worktree root paths whose commands run worktree-relative inside the task lane.
_WORKTREE_ROOTS = frozenset(
    {
        "/workspace",
        "/workspace/repos/epyc-root",
        "/workspace/repos/epyc-orchestrator",
        "/workspace/repos/epyc-inference-research",
        "/workspace/repos/epyc-web",
        "/workspace/repos/epyc-llama",
        "/mnt/raid0/llm/epyc-root",
        "/mnt/raid0/llm/epyc-orchestrator",
        "/mnt/raid0/llm/epyc-inference-research",
        "/mnt/raid0/llm/epyc-web",
        "/mnt/raid0/llm/llama.cpp",
        "/mnt/raid0/llm/llama.cpp-experimental",
    }
)


def rewrite_acceptance(acceptance: str) -> str:
    """Deterministically rewrite a `cd X && ...` acceptance command to satisfy brief rule (f)."""
    acc = (acceptance or "").strip()
    if not _brief._CWD_CHANGE.search(acc):
        return acc
    match = _CD_PREFIX.match(acc)
    if not match:
        raise ValueError(f"cannot deterministically rewrite rule (f) acceptance: {acc!r}")
    cd_dir = match.group(1).rstrip("/")
    rest = match.group(2).strip()
    if cd_dir in _WORKTREE_ROOTS:
        rewritten = rest
    else:
        # External checkout outside `taskflow.brief.REPOS` (e.g., `/mnt/raid0/llm/harness/opencode`):
        # qualify trailing relative path operands with `cd_dir` so the command remains runnable
        # from the task's own lane without changing directories.
        tokens = shlex.split(rest)
        if not tokens:
            raise ValueError(f"empty command after cd {cd_dir} &&")
        qual_tokens: list[str] = []
        for idx, tok in enumerate(tokens):
            if idx > 0 and not tok.startswith("-") and "/" in tok and not tok.startswith("/"):
                qual_tokens.append(f"{cd_dir}/{tok}")
            else:
                qual_tokens.append(tok)
        rewritten = shlex.join(qual_tokens)
    if _brief._CWD_CHANGE.search(rewritten):
        raise ValueError(f"rewritten acceptance still fails rule (f): {rewritten!r}")
    return rewritten


def replace_acceptance_in_text(raw_text: str, new_acceptance: str) -> str:
    """Surgically replace ONLY the `acceptance:` YAML key-value span in front matter."""
    if not raw_text.startswith("---\n"):
        raise ValueError("missing leading YAML front-matter delimiter")
    end_marker = raw_text.find("\n---", 4)
    if end_marker < 0:
        raise ValueError("missing closing YAML front-matter delimiter")

    fm_lines = raw_text[4:end_marker].split("\n")
    start_idx = next((i for i, line in enumerate(fm_lines) if line.startswith("acceptance:")), None)
    if start_idx is None:
        raise ValueError("no `acceptance:` key found in front matter")

    end_idx = start_idx + 1
    while end_idx < len(fm_lines):
        line = fm_lines[end_idx]
        if line == "" or line.startswith((" ", "\t")):
            end_idx += 1
        else:
            break

    dumped = yaml.safe_dump(
        {"acceptance": new_acceptance},
        sort_keys=False,
        allow_unicode=True,
        width=120,
    ).rstrip("\n")
    replacement_lines = dumped.split("\n")
    updated_fm = "\n".join(fm_lines[:start_idx] + replacement_lines + fm_lines[end_idx:])
    new_text = "---\n" + updated_fm + raw_text[end_marker:]

    # Round-trip structural & equivalence verification.
    old_doc = _brief.parse_text(raw_text)
    new_doc = _brief.parse_text(new_text)
    if new_doc.get("acceptance") != new_acceptance:
        raise ValueError(
            f"round-trip acceptance mismatch: got {new_doc.get('acceptance')!r}, want {new_acceptance!r}"
        )
    for key in set(old_doc) | set(new_doc):
        if key == "acceptance":
            continue
        if old_doc.get(key) != new_doc.get(key):
            raise ValueError(f"surgical edit altered unrelated key {key!r}")
    errs = _brief.schema_errors(new_doc)
    if errs:
        raise ValueError(f"rewritten brief failed schema check: {errs}")
    return new_text


def _is_diff_gate_k_mismatch(root: Path, path: Path) -> bool:
    """True when `task_lint.touched_brief_findings` flags this brief with `k-mismatch` (orphaned/mismatched box)."""
    scripts_handoffs = str(REPO_ROOT / "scripts" / "handoffs")
    if scripts_handoffs not in sys.path:
        sys.path.insert(0, scripts_handoffs)
    import task_lint

    rel = str(path.resolve().relative_to(root.resolve()))
    findings = task_lint.touched_brief_findings(str(root), {rel: {1}})
    return any("k-mismatch" in rules for _, _, rules, _ in findings)


def process_brief_dir(
    brief_dir: Path,
    *,
    apply: bool = False,
    skip_orphaned: bool = False,
    repo_root: Path = REPO_ROOT,
) -> dict:
    """Scan (and optionally rewrite) all `*.md` briefs in `brief_dir`."""
    total = 0
    matched: list[dict] = []
    skipped_orphaned: list[dict] = []
    remaining = 0

    for path in sorted(brief_dir.glob("*.md")):
        total += 1
        raw = path.read_text(encoding="utf-8")
        doc = _brief.parse_text(raw)
        acc = str(doc.get("acceptance") or "").strip()
        if not _brief._CWD_CHANGE.search(acc):
            continue
        if skip_orphaned and _is_diff_gate_k_mismatch(repo_root, path):
            skipped_orphaned.append(
                {
                    "file": path.name,
                    "id": doc.get("id", path.stem),
                    "reason": "pre-existing orphaned/box_text_sha mismatch (DIFF-GATE k-mismatch)",
                    "acceptance": acc,
                }
            )
            continue
        new_acc = rewrite_acceptance(acc)
        new_text = replace_acceptance_in_text(raw, new_acc)
        if apply:
            path.write_text(new_text, encoding="utf-8")
        else:
            remaining += 1
        matched.append(
            {
                "file": path.name,
                "id": doc.get("id", path.stem),
                "before": acc,
                "after": new_acc,
            }
        )

    if apply:
        # Re-scan disk to prove zero remaining eligible rule (f) failures.
        for path in sorted(brief_dir.glob("*.md")):
            doc = _brief.parse_text(path.read_text(encoding="utf-8"))
            if not _brief._CWD_CHANGE.search(str(doc.get("acceptance") or "").strip()):
                continue
            if skip_orphaned and _is_diff_gate_k_mismatch(repo_root, path):
                continue
            remaining += 1

    return {
        "brief_dir": str(brief_dir),
        "total_briefs": total,
        "rewritten_count": len(matched),
        "skipped_orphaned_count": len(skipped_orphaned),
        "remaining_rule_f": remaining,
        "applied": apply,
        "skip_orphaned": skip_orphaned,
        "items": matched,
        "skipped_orphaned": skipped_orphaned,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Deterministically rewrite `cd X &&` acceptances in box briefs (rule f)."
    )
    parser.add_argument("--brief-dir", type=Path, default=DEFAULT_BRIEF_DIR)
    parser.add_argument(
        "--skip-orphaned",
        action="store_true",
        help="Skip briefs with a pre-existing box_text_sha mismatch so DIFF-GATE k-mismatch stays clean.",
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="Report planned rewrites (default)")
    mode.add_argument("--apply", action="store_true", help="Apply rewrites in place")
    mode.add_argument("--check", action="store_true", help="Exit 1 if any eligible brief fails rule (f)")
    parser.add_argument("--json", action="store_true", help="Emit JSON summary")
    args = parser.parse_args(argv)

    summary = process_brief_dir(args.brief_dir, apply=args.apply, skip_orphaned=args.skip_orphaned)
    if args.json:
        print(json.dumps(summary, indent=2))
    else:
        action = "Rewrote" if args.apply else "Would rewrite"
        print(
            f"{action} {summary['rewritten_count']}/{summary['total_briefs']} briefs; "
            f"skipped_orphaned: {summary['skipped_orphaned_count']}; "
            f"remaining rule (f): {summary['remaining_rule_f']}"
        )
    if args.check and summary["remaining_rule_f"] > 0:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
