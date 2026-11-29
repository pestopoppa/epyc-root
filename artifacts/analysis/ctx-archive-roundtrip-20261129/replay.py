"""Offline comparison of pinned archive range and incumbent compaction algorithms."""

from __future__ import annotations

import argparse
import ast
import asyncio
import hashlib
import json
import math
import os
import re
import sys
import tempfile
import time
from pathlib import Path
from types import ModuleType
from types import SimpleNamespace as NS
from unittest.mock import patch

TMP = Path("/mnt/raid0/llm/tmp")
ORCH = TMP / "orch-rtg-local-canary-policy-1128"
HIST = TMP / "ws58-27b-q38fn-repeat-20261127/runtime/initial-cpu-01/attempts"
PILOT = TMP / "rtg02-native-1128/case2/patch-first/dispatch/t00"
NOOA = "3299ed9aa044766c5434e0f22026bff0cc387544"
INCUMBENT = "5fb88cf13d4115680370215ba539ea0dd346695f"
PINS = {
    "manager": "08318a76b82d7df5507e85cc62c23473428574aa491068b3997b226ce2843070",
    "backend": "b6bf31a9b93a46ba7157739acefe2f76da0c553d7e5e63a592c2fd4c99fc6058",
    "reader": "39a2bbcca2f8087d002459ea131577540014f0028459ae1b92aada9a99fa2585",
    "incumbent": "f27952a9b3b50ffb54b22cc0a00bdba7057978c43a928b56733855e8cb388da4",
}
CASES = [
    (
        "MM-5",
        "calibration",
        HIST / "q38fn-MM-5-detailed-off-common/worker",
        "bb191b5feb80f714612efd7a776446a4cda177467d37ff8d4ec7f0e414401047",
        "candidate/candidate.patch",
        "033d249644f0de8f35fe876c5cb69049abb0f077cf5d834ef46f14a0d714a447",
        "accepted",
    ),
    (
        "W66",
        "held-out",
        HIST / "q38fn-DS41-W-66-detailed-off-common/worker",
        "f12e44984e09b79c0672645e9149c56ffe076ad30375259481bc5237e11eabc3",
        "candidate/candidate.patch",
        "54130d68096e27647d956a445864ae92b39458cc0e458bf3a9bcb3db0d2d7f47",
        "accepted",
    ),
    (
        "report",
        "held-out",
        PILOT / "worker",
        "09ec57b2d9a6dca0d3d2ed4b490db9904bdd786fd68630ba1f3e8582c029276b",
        "../diff.patch",
        "9147a6293602b9183d3ffd853ba6d9c32cd1785e93ab2f25011f8cc311bb7461",
        "rejected",
    ),
]
QUALITY_PINS = {
    "MM-5": (
        "../OWNER-ACCEPTANCE.json",
        "80ddfcf159b6cc82c007137d0af4f0b0d168c1780c4f8edd153d8bcc1b50b1a9",
    ),
    "W66": (
        "../OWNER-ACCEPTANCE.json",
        "121ea8aae63ba7087cc9e38c01b326b8d2b6795a9e28af74eb93d752eb1837f7",
    ),
    "report": (
        "../../../independent-grade/review.json",
        "db2ec6b6357936bb98b4c39404c2e2db87f60f39a5622c7fb672515d19bf9802",
    ),
}
TOKEN = re.compile(r"\w+|[^\w\s]", re.UNICODE)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read(path, pin):
    data = path.read_bytes()
    assert sha(data) == pin, path
    return data


def tokens(s):
    return sum(1 for _ in TOKEN.finditer(s))


def render(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def module(source, ns, names=None, prune=None):
    tree = ast.parse(source)
    tree.body = [
        node
        for node in tree.body
        if not (
            isinstance(node, ast.ImportFrom)
            and (node.module or "").startswith(("src.", "nooa."))
        )
        and (
            names is None
            or isinstance(node, ast.ImportFrom)
            or getattr(node, "name", None) in names
        )
    ]
    if prune:
        cls = next(node for node in tree.body if isinstance(node, ast.ClassDef))
        cls.body = [node for node in cls.body if getattr(node, "name", None) in prune]
    if not any(
        isinstance(node, ast.ImportFrom) and node.module == "__future__"
        for node in tree.body
    ):
        tree.body.insert(
            0,
            ast.ImportFrom(
                module="__future__", names=[ast.alias(name="annotations")], level=0
            ),
        )
        ast.fix_missing_locations(tree)
    exec(compile(tree, "<pinned-source>", "exec"), ns)
    return ns


def load(args):
    backend = module(
        read(args.backend, PINS["backend"]),
        {"EventStatus": NS(ARCHIVED="archived")},
        {"InMemoryBackend", "_tag_max_num"},
    )

    class Summary(NS):
        id = None

    manager = module(
        read(args.nooa, PINS["manager"]),
        {"EventStatus": NS(ARCHIVED="archived"), "Summary": Summary},
        {"EventManager"},
        {"collapse", "__getitem__", "_parse_tag_start", "_parse_tag_end"},
    )
    incumbent = module(
        read(args.orch / "src/graph/compaction.py", PINS["incumbent"]),
        {"__file__": str(args.orch / "src/graph/compaction.py")},
    )
    reader = module(
        read(args.orch / "src/repl_environment/file_exploration.py", PINS["reader"]),
        {"os": os},
        {"_FileExplorationMixin"},
        {"_read_registered_artifact"},
    )
    return (
        manager["EventManager"],
        backend["InMemoryBackend"],
        incumbent["_maybe_compact_context"],
        reader["_FileExplorationMixin"](),
    )


def compact(fn, history, cap, out):
    feature = ModuleType("src.features")
    feature.features = lambda: NS(
        context_arm_ab=False,
        session_compaction=True,
        session_token_budget=False,
        session_compaction_llm_index=False,
        compaction_failed_action_ledger=False,
    )
    config = ModuleType("src.config")
    config.get_config = lambda: NS(
        chat=NS(
            session_compaction_keep_recent_ratio=0.20,
            session_compaction_recompaction_interval=0,
            session_compaction_min_turns=5,
            session_compaction_trigger_ratio=0.80,
        )
    )
    state = NS(
        context=history,
        task_id="offline",
        turns=8,
        current_role="worker_general",
        compaction_count=0,
        context_file_paths=[],
        compaction_tokens_saved=0,
    )
    primitives = NS(
        _count_tokens=tokens, registry=NS(get_role_config=lambda _: NS(n_ctx=cap))
    )
    registered = []
    repl = NS(
        task_id="offline",
        _session_artifact_dir=out,
        _register_session_artifact=lambda file, _task: registered.append(file),
    )
    with patch.dict(sys.modules, {"src.features": feature, "src.config": config}):
        asyncio.run(fn(NS(state=state, deps=NS(primitives=primitives, repl=repl))))
    assert state.compaction_count == 1 and registered == state.context_file_paths
    archive = Path(registered[0]).read_bytes()
    assert archive == history.encode()
    return state.context.replace(registered[0], "offline/context_0.md"), Path(
        registered[0]
    )


def registered_reads(reader, path, ranges):
    parent = path.parent.stat()
    inode = path.stat()
    reader._session_read_artifacts = {
        str(path): (
            str(path.parent),
            parent.st_dev,
            parent.st_ino,
            inode.st_dev,
            inode.st_ino,
        )
    }
    fence = ModuleType("src.repl_environment.knowledge_fence")
    fence.check_path = lambda x: None if x == str(path) else "outside fixture"
    with patch.dict(sys.modules, {fence.__name__: fence}):
        return [
            reader._read_registered_artifact(str(path), size, offset)
            for size, offset in ranges
        ]


def parts(event):
    return event.get("content", event.get("parts", []))


def tool_failed(part):
    state = part.get("state", {})
    rc = state.get("metadata", {}).get("exit")
    return part.get("type") == "tool" and (
        state.get("status") == "error" or type(rc) is int and rc != 0
    )


def archive(manager, backend, lines):
    m = manager()
    m._backend = backend()
    emitted = []
    m._emit = lambda event: emitted.append(event.tag)
    for i, line in enumerate(lines, 1):
        m._backend.store(str(i), NS(id=f"event-{i}", content=line))
    n = len(lines)
    end = n - max(3, n // 5)
    first = m.collapse("2", str(end - 1), summary_text="Earlier events are archived.")
    nested_before = m._backend.active_tags()
    try:
        m.collapse("3", "4")
        nested = False
    except ValueError:
        nested = nested_before == m._backend.active_tags()
    after = m.collapse(
        str(end - 2), str(end), summary_text="Earlier events are archived."
    )
    repeated = m.collapse("2", str(end), summary_text="Earlier events are archived.")
    assert first == f"2..{end - 1}" and after == repeated == f"2..{end}" and nested
    assert first in m[after].children_tags and m["event-2"].content == lines[1]

    def leaves(tag):
        event = m[tag]
        if hasattr(event, "children_tags"):
            return [item for child in event.children_tags for item in leaves(child)]
        return [event.content]

    assert leaves(after) == lines[1:end]
    active = "\n".join(
        getattr(m[tag], "content", "") or render(vars(m[tag]))
        for tag in m._backend.active_tags()
    )
    return (
        active,
        m,
        {
            "nested_refusal_atomic": nested,
            "overlap": after,
            "repeat": repeated,
            "nested_expansion_exact": True,
            "emitted": emitted,
        },
    )


def measure(view, response, cap, original):
    base, extra = tokens(view), tokens(response)
    request = base + extra
    return {
        "view": base,
        "tool_return": extra,
        "total_context_tokens": request,
        "hard_cap": cap,
        "outcome": "budget-censored"
        if request > cap
        else "exact"
        if response == original
        else "evidence-missing",
    }


def run(args):
    manager, backend, fn, reader = load(args)
    rows = []
    with tempfile.TemporaryDirectory(prefix="context-", dir=args.output.parent) as temp:
        for name, split, directory, hp, artifact, ap, prior in CASES:
            history = json.loads(read(directory / "session.json", hp))["messages"]
            candidate = directory / artifact
            read(candidate, ap)
            quality_name, quality_sha = QUALITY_PINS[name]
            quality = json.loads(read(directory / quality_name, quality_sha))
            assert quality["candidate_patch_sha256"] == ap
            assert (
                quality.get("accepted") is True
                if prior == "accepted"
                else quality["verdict"] == "reject"
            )
            lines = [
                render({"tag": i, "event": event}) for i, event in enumerate(history, 1)
            ]
            raw = "\n".join(lines)
            tool = [
                i
                for i, event in enumerate(history, 1)
                if any(
                    p.get("type") == "tool"
                    for p in event.get("content", event.get("parts", []))
                )
            ]
            assert tool
            failed = [
                i
                for i, event in enumerate(history, 1)
                if any(tool_failed(part) for part in parts(event))
            ]
            probes = sorted(set([tool[0], tool[-1], 2] + failed[:1]))
            for budget, cap in [
                ("80%-boundary", math.floor(tokens(raw) / 0.80)),
                ("pressure", math.ceil(tokens(raw) * 0.88)),
            ]:
                started = time.process_time_ns()
                index, packet = compact(fn, raw, cap, Path(temp))
                incumbent_ns = time.process_time_ns() - started
                started = time.process_time_ns()
                view, m, controls = archive(manager, backend, lines)
                range_ns = time.process_time_ns() - started
                assert all(m[str(i)].content == line for i, line in enumerate(lines, 1))
                try:
                    m["missing-event"]
                    raise AssertionError("missing event resolved")
                except KeyError:
                    missing = True
                ranges = [
                    (len(lines[i - 1]), sum(len(line) + 1 for line in lines[: i - 1]))
                    for i in probes
                ]
                full, *targets = registered_reads(reader, packet, [(-1, 0), *ranges])
                assert full == raw
                original = dict(zip(probes, targets, strict=True))
                cases = []
                for i in probes:
                    line = lines[i - 1]
                    assert original[i] == line
                    cases.append(
                        {
                            "tag": i,
                            "evidence_sha256": sha(line.encode()),
                            "observed_failed_tool": i in failed,
                            "tool_format_exact": json.loads(m[str(i)].content)
                            == json.loads(line),
                            "archive": measure(view, m[str(i)].content, cap, line),
                            "incumbent_targeted_read": measure(
                                index, original[i], cap, line
                            ),
                            "incumbent_full_read": measure(index, full, cap, raw),
                            "uncompacted": measure(raw, "", cap, ""),
                        }
                    )
                read(candidate, ap)
                rows.append(
                    {
                        "case": name,
                        "split": split,
                        "immutable_history_sha256": hp,
                        "original_artifact_sha256": ap,
                        "historical_quality_receipt_sha256": quality_sha,
                        "original_quality_disposition": prior,
                        "failed_tool_events_observed": len(failed),
                        "artifact_bytes_preserved": True,
                        "events": len(lines),
                        "budget": budget,
                        "trigger_ratio": 0.8,
                        "raw_input_token_proxy": tokens(raw),
                        "trigger_threshold": int(cap * 0.80),
                        "candidate_checks": cases,
                        "missing_abstention": missing,
                        "range_controls": controls,
                        "controller_operations": {
                            "compactions": 1,
                            "range_collapse_calls": 4,
                            "retrieval_calls_per_probe": 1,
                            "model_calls": 0,
                        },
                        "compactor_cpu_ns": {
                            "incumbent": incumbent_ns,
                            "range_controls_included": range_ns,
                        },
                    }
                )
    return {
        "schema": "epyc.ctx-archive-roundtrip.v1",
        "incumbent": INCUMBENT,
        "nooa": NOOA,
        "pins": PINS,
        "controller": {
            "index_model_enabled": False,
            "actual_model_calls": 0,
            "cpu_affinity": sorted(os.sched_getaffinity(0)),
            "nice": os.getpriority(os.PRIO_PROCESS, 0),
            "trigger": 0.8,
            "compactor_cpu_timing_comparable": False,
        },
        "setup_failures": [
            {
                "phase": "first script preflight",
                "type": "NameError",
                "detail": "standalone extraction needed postponed type annotations",
                "scored": False,
            },
            {
                "phase": "owner receipt enhancement",
                "type": "FileNotFoundError",
                "detail": "report receipt was three directories above the worker",
                "scored": False,
            },
            {
                "phase": "matrix audit",
                "type": "incorrect preflight expectation",
                "detail": "whole-file reads fit at the 80% boundary; hard pressure censors them",
                "scored": False,
            },
        ],
        "meter": "Estimated Unicode word/punctuation tokens; model tokenizer, chat template, cache and native token counts unmeasured",
        "per_item": rows,
        "missing_cases": [
            "semantic model adoption and task correctness",
            "actual model tokens and latency",
            "SQLite persistence and restart",
            "live prompt-render integration",
        ],
        "disposition": "offline mechanical replay only; no live activation or savings claim",
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument(
        "--nooa", type=Path, default=TMP / "ctx-archive-event-manager-3299ed9a.py"
    )
    p.add_argument(
        "--backend", type=Path, default=TMP / "ctx-archive-event-backend-3299ed9a.py"
    )
    p.add_argument("--orch", type=Path, default=ORCH)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    args.output.write_text(json.dumps(run(args), indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
