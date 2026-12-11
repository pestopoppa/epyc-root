#!/usr/bin/env python3
"""The one tool that advances the champion candidate and records its gates.

The champion candidate is the tip of ONE stable branch (``champion_ref`` in
``dashboard/data/champion_policy.json``). The dashboard reads that branch and the
receipts below live, so there is no status file to keep in step.

  status                      what the candidate is, its gates, unfolded branches
  adopt <branch|sha>          fast-forward the champion branch to a descendant
  receipt --gate ID --status pass|fail --evidence PATH [--commit SHA] [--detail T]
  cell --model M --shape S --metric T --baseline N --candidate N --evidence PATH ...
                              [--akx-contract F --akx-contract-sha256 H --akx-receipt F]
  verify [--commit SHA]       exit 0 only if SHA is the champion tip and every
                              required gate has a pass receipt AT that commit

``adopt`` never rewrites: the target must descend from the current champion tip
and from live production. Receipts are bound to a commit; one recorded at an
older commit is shown as such and never counted, so advancing resets the gates.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))

from dashboard import champion_candidate as cc  # noqa: E402
from scripts.kernel import akx_contract_audit as akx  # noqa: E402


class Refused(Exception):
    pass


def _context(args):
    policy, error = cc.read_policy(Path(args.policy) if args.policy else None)
    if policy is None:
        raise Refused(error)
    repo = Path(args.repo or policy["repo"])
    tree = Path(args.production_tree or policy["production_tree"])
    prod = cc.production_identity(tree)
    if not prod.get("resolved"):
        raise Refused(prod.get("error"))
    return policy, repo, prod


def _worktree_holding(repo: Path, ref: str) -> str | None:
    raw = cc.git(repo, ["worktree", "list", "--porcelain"], timeout=20.0) or ""
    path = None
    for line in raw.splitlines():
        if line.startswith("worktree "):
            path = line[len("worktree "):]
        elif line == f"branch refs/heads/{ref}":
            return path
    return None


def cmd_adopt(args) -> dict:
    policy, repo, prod = _context(args)
    ref = policy["champion_ref"]
    target = cc.resolve(repo, args.target)
    if not target:
        raise Refused(f"{args.target} does not resolve in {repo}")
    if not cc.is_ancestor(repo, prod["commit"], target):
        raise Refused(f"{args.target} ({target[:9]}) does not descend from live production "
                      f"{prod['label']} ({prod['commit'][:9]})")
    current = cc.resolve(repo, f"refs/heads/{ref}")
    restart = False
    if current and not cc.is_ancestor(repo, current, target):
        # The only legal non-fast-forward: the cycle restart after a promotion,
        # when the old champion is itself contained in the new production state.
        if not cc.is_ancestor(repo, current, prod["commit"]):
            raise Refused(f"{args.target} ({target[:9]}) does not contain the current champion tip "
                          f"{current[:9]}: merge the champion into it first; the champion is never "
                          "replaced by a sibling")
        restart = True
    result = {"champion_ref": ref, "previous": current, "tip": target,
              "changed": current != target, "cycle_restart": restart,
              "commits_added": cc.count(repo, f"{current}..{target}", "--no-merges") if current else None}
    if current == target or args.dry_run:
        result["dry_run"] = bool(args.dry_run)
        return result
    holder = _worktree_holding(repo, ref)
    if holder and not restart:
        subprocess.check_call(["git", "-C", holder, "merge", "--ff-only", "-q", target])
    elif holder:
        raise Refused(f"{ref} is checked out in {holder}; a cycle restart must be done there")
    else:
        subprocess.check_call(["git", "-C", str(repo), "update-ref", "-m",
                               f"champion.py adopt {args.target}", f"refs/heads/{ref}",
                               target, current or ""])
    if cc.resolve(repo, f"refs/heads/{ref}") != target:
        raise Refused(f"{ref} did not move to {target[:9]}")
    return result


def _write_receipt(args, body: dict, name: str) -> dict:
    policy, repo, _prod = _context(args)
    commit = cc.resolve(repo, args.commit or f"refs/heads/{policy['champion_ref']}")
    if not commit:
        raise Refused(f"commit {args.commit or policy['champion_ref']} does not resolve in {repo}")
    evidence = (args.evidence or "").strip()
    if not evidence:
        raise Refused("a receipt names its evidence")
    receipt = {"schema": cc.RECEIPT_SCHEMA, "tree": policy.get("tree"), "commit": commit,
               "recorded_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               "evidence": evidence, **body}
    path = Path(evidence)
    if path.is_file():
        receipt["evidence_sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
    out_dir = Path(args.receipts_dir) if args.receipts_dir else cc.RECEIPTS_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")[:80]
    stamp = receipt["recorded_at"].replace("-", "").replace(":", "")
    digest = hashlib.sha256(json.dumps(receipt, sort_keys=True).encode()).hexdigest()[:8]
    out = out_dir / f"{commit[:12]}.{slug}.{stamp}.{digest}.json"
    out.write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return {"written": str(out), "commit": commit, **body}


def cmd_receipt(args) -> dict:
    policy, _repo, _prod = _context(args)
    gate = next((g for g in policy["gates"] if g["id"] == args.gate), None)
    if gate is None or gate.get("kind") == "operator":
        known = [g["id"] for g in policy["gates"] if g.get("kind") != "operator"]
        raise Refused(f"unknown gate {args.gate}; receipts are taken for: {', '.join(known)}")
    return _write_receipt(args, {"kind": "gate", "gate": args.gate, "status": args.status,
                                 "detail": args.detail, **_akx_binding(args)}, f"gate-{args.gate}")


def _akx_binding(args) -> dict:
    """Opt-in AKX contract: all three flags or none; a pass must verify."""
    given = (args.akx_contract, args.akx_contract_sha256, args.akx_receipt)
    if not any(given):
        return {}
    if not all(given):
        raise Refused("--akx-contract, --akx-contract-sha256 and --akx-receipt go together")
    try:
        raw = Path(args.akx_receipt).read_bytes()
        if args.status == "pass":
            akx.verify_receipt(json.loads(Path(args.akx_contract).read_text()), json.loads(raw),
                               args.akx_contract_sha256)
    except (akx.Rejected, OSError, json.JSONDecodeError) as exc:
        raise Refused(f"AKX contract: {exc}") from None
    return {"akx_contract_sha256": args.akx_contract_sha256,
            "akx_receipt_sha256": hashlib.sha256(raw).hexdigest()}


def cmd_cell(args) -> dict:
    body = {"kind": "cell", "model": args.model, "quant": args.quant, "surface": args.surface,
            "shape": args.shape, "metric": args.metric, "baseline": args.baseline,
            "baseline_label": args.baseline_label, "candidate": args.candidate}
    return _write_receipt(args, body, f"cell-{args.model}-{args.shape}")


def cmd_status(args) -> dict:
    policy, repo, _prod = _context(args)
    data = cc.read_candidate(policy_path=Path(args.policy) if args.policy else None,
                             receipts_dir=Path(args.receipts_dir) if args.receipts_dir else None,
                             repo=repo, production_tree=Path(args.production_tree or policy["production_tree"]),
                             use_cache=False)
    if not data.get("present"):
        raise Refused(data.get("error"))
    g = data["git"]
    return {"champion_ref": data["champion_ref"], "tip": g["head"],
            "production": {k: data["production"].get(k) for k in ("label", "tag", "commit")},
            "commits_past_production": g["commits_past_production"],
            "gates": [{k: x.get(k) for k in ("id", "status", "covers_head", "commits_since",
                                             "recorded_at_commit")} for x in data["gates"]],
            "unfolded_branches": g["lanes"], "measured_cells": len(data["measurements"])}


def cmd_verify(args) -> dict:
    policy, repo, _prod = _context(args)
    status = cmd_status(args)
    commit = cc.resolve(repo, args.commit) if args.commit else status["tip"]
    problems = []
    if commit != status["tip"]:
        problems.append(f"{args.commit} is not the champion tip {status['tip'][:9]}: what is not "
                        "merged into the champion does not exist at promotion")
    required = {g["id"] for g in policy["gates"] if g.get("required")}
    for gate in status["gates"]:
        if gate["id"] in required and not (gate["status"] == "pass" and gate["covers_head"]):
            problems.append(f"gate {gate['id']} has no pass receipt at {status['tip'][:9]}")
    if problems:
        raise Refused("; ".join(problems))
    return {"verified": True, "tip": status["tip"]}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--policy")
    parser.add_argument("--repo")
    parser.add_argument("--production-tree")
    parser.add_argument("--receipts-dir")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("status").set_defaults(func=cmd_status)
    p = sub.add_parser("adopt"); p.add_argument("target"); p.add_argument("--dry-run", action="store_true")
    p.set_defaults(func=cmd_adopt)
    p = sub.add_parser("receipt")
    p.add_argument("--gate", required=True); p.add_argument("--status", required=True, choices=["pass", "fail"])
    p.add_argument("--evidence", required=True); p.add_argument("--commit"); p.add_argument("--detail")
    for flag in ("--akx-contract", "--akx-contract-sha256", "--akx-receipt"):
        p.add_argument(flag)
    p.set_defaults(func=cmd_receipt)
    p = sub.add_parser("cell")
    for name in ("model", "shape", "metric", "evidence"):
        p.add_argument(f"--{name}", required=True)
    p.add_argument("--baseline", required=True, type=float); p.add_argument("--candidate", required=True, type=float)
    p.add_argument("--baseline-label", default="production"); p.add_argument("--quant")
    p.add_argument("--surface", choices=["gpu", "cpu", "hybrid"], required=True); p.add_argument("--commit")
    p.set_defaults(func=cmd_cell)
    p = sub.add_parser("verify"); p.add_argument("--commit"); p.set_defaults(func=cmd_verify)
    args = parser.parse_args(argv)
    try:
        print(json.dumps(args.func(args), indent=2))
    except Refused as exc:
        print(f"REFUSED: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
