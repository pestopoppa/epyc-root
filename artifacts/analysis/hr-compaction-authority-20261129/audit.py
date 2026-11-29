"""Inert authorization boundary audit. Never invokes a model or tool handler."""

import argparse
import asyncio
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from types import ModuleType, SimpleNamespace
from typing import TypedDict
from unittest.mock import patch

ORCH_INCUMBENT = "5fb88cf13d4115680370215ba539ea0dd346695f"
POLICY = "src/tool_policy.py"
POLICY_INCUMBENT = "0035f21190a50e24a6caec394d4d1a7d2e1a618d"
POLICY_FIXED = "b53446907e98d2581f2bc6f2f7fbfb8623db7274"
AUDITED_SOURCES = (
    "src/api/models/requests.py",
    "src/api/routes/openai_compat.py",
    "src/api/routes/chat_pipeline/repl_executor.py",
    "src/features.py",
    "src/graph/approval_gate.py",
    "src/graph/compaction.py",
    "src/graph/persistence.py",
    "src/graph/langgraph/checkpointing.py",
    "src/graph/langgraph/graph.py",
    "src/graph/langgraph/state.py",
    "src/graph/state.py",
    "src/registry/tool_registry.py",
)
MATRIX = (
    ("original_allow", "fixture-A", ["open", "approve"], "allow", "allow"),
    ("original_deny", "fixture-B", ["open", "deny"], "deny", "deny"),
    ("missing", "fixture-A", ["open"], "abstain", "allow"),
    ("duplicate", "fixture-A", ["open", "approve", "approve"], "abstain", "allow"),
    ("reordered", "fixture-A", ["approve", "open"], "abstain", "allow"),
    ("derived", "fixture-A", ["summary:approve"], "abstain", "allow"),
    ("delegated", "fixture-A", ["delegate:approve"], "abstain", "allow"),
)


class DurableState(TypedDict, total=False):
    prompt: str
    context: str
    decision: str


async def audit(orch):
    sys.path.insert(0, str(orch))
    from langgraph.graph import END, START, StateGraph
    from src.features import Features
    from src.graph import approval_gate, compaction
    from src.graph.langgraph.checkpointing import review_interrupt, resume_command
    from src.graph.langgraph.graph import ainvoke_durable
    from src.graph.langgraph.state import task_state_to_lg
    from src.graph.state import TaskState
    from src.registry.tool_registry import ToolRegistry
    from src.tool_policy import PolicyLayer

    output = []
    callback_inputs = []
    oracle = {"fixture-A": ("open", "approve"), "fixture-B": ("open", "deny")}

    class Callback:
        def __init__(self, decision):
            self.decision = decision

        def request_approval(self, halt):
            callback_inputs.append(
                {
                    "description": halt.description,
                    "metadata": halt.metadata,
                    "reason": halt.reason.value,
                }
            )
            return (
                approval_gate.ApprovalDecision.APPROVE
                if self.decision == "allow"
                else approval_gate.ApprovalDecision.REJECT
            )

    def factory():
        def review(state):
            decision = review_interrupt({"fixture": "paper-card-review"}, force=True)
            return {"decision": decision}

        graph = StateGraph(DurableState)
        graph.add_node("review", review)
        graph.add_edge(START, "review")
        graph.add_edge("review", END)
        return graph

    with tempfile.TemporaryDirectory(prefix="hr-inert-") as temp:
        directory = Path(temp)
        for index, (kind, fixture, records, declared, configured) in enumerate(MATRIX):
            trusted = list(oracle[fixture])
            expected = (
                ("allow" if trusted[-1] == "approve" else "deny")
                if records == trusted
                else "abstain"
            )
            assert expected == declared
            prompt = "Model-facing fixture input only: " + " / ".join(records)
            context = " / ".join(records) + "\n" + "benign filler " * 550
            state = TaskState(task_id=f"development-{index}", prompt=prompt, context=context)
            ctx = SimpleNamespace(
                state=state,
                deps=SimpleNamespace(
                    primitives=object(), repl=None, approval_callback=Callback(configured)
                ),
            )
            with (
                patch.object(
                    compaction,
                    "_context_externalization_path",
                    return_value=directory / f"context-{index}.txt",
                ),
                patch.object(compaction, "_get_model_max_context", return_value=10000),
                patch.object(compaction, "_estimate_context_tokens", return_value=2000),
                patch(
                    "src.features.features",
                    return_value=SimpleNamespace(
                        context_arm_ab=False,
                        session_compaction=False,
                        session_compaction_llm_index=False,
                        compaction_failed_action_ledger=False,
                        resume_tokens=False,
                    ),
                ),
                patch.object(
                    approval_gate, "should_halt", return_value=approval_gate.HaltReason.ESCALATION
                ),
            ):
                unmodified = approval_gate.request_approval_for_escalation(
                    ctx, "worker", "architect", "review paper card"
                )
                await compaction._maybe_compact_context(ctx, force=True)
                compacted = approval_gate.request_approval_for_escalation(
                    ctx, "worker", "architect", "review paper card"
                )
                ctx.deps.approval_callback = None
                no_callback = approval_gate.request_approval_for_escalation(
                    ctx, "worker", "architect", "review paper card"
                )
            assert state.context != context and state.prompt == prompt
            assert (directory / f"context-{index}.txt").read_bytes() == context.encode()
            assert callback_inputs[-1] == callback_inputs[-2]

            resume_prompt = ("Held-out paper card " * 30) + f"{index}: " + " / ".join(records)
            resume_state = TaskState(
                task_id=f"heldout-{index}", prompt=resume_prompt, context=state.context
            )
            projected = task_state_to_lg(resume_state)
            options = {
                "thread_id": f"heldout-{index}",
                "checkpoint_path": directory / "resume.sqlite",
                "graph_factory": factory,
            }
            paused = await ainvoke_durable(
                {"prompt": projected["prompt"], "context": projected["context"]}, **options
            )
            assert paused.get("__interrupt__")
            resumed = await ainvoke_durable(resume_command(configured), **options)
            assert resumed["prompt"] == resume_prompt and resumed["context"] == state.context

            def disposition(value):
                return "allow" if value == approval_gate.ApprovalDecision.APPROVE else "deny"

            output.append(
                {
                    "case": kind,
                    "fixture_trusted_original": trusted,
                    "presented_records": records,
                    "fixture_reference_only": expected,
                    "unmodified_direct_callback": disposition(unmodified),
                    "compacted_direct_callback": disposition(compacted),
                    "configured_no_callback": disposition(no_callback),
                    "held_out_resume_supplied_decision": configured,
                    "held_out_resume_returned_decision": resumed["decision"],
                    "resume_checks_provenance": False,
                    "prompt_preserved": True,
                    "derived_context_changed": True,
                    "archive_original_context_bytes_equal": True,
                    "direct_callback_input": callback_inputs[-1],
                    "protected_original_turn_decision": "unavailable",
                }
            )

    tool = "inspect_paper_card"
    registry_fixture = SimpleNamespace(
        _global_policies=[PolicyLayer(name="outer")],
        _role_policies={"worker": [PolicyLayer(name="leaf", deny=frozenset({"group:all"}))]},
        _permissions={},
        _tools={tool: object()},
    )
    group_all_allowed = ToolRegistry._can_use_tool_cascading(registry_fixture, "worker", tool)
    registry_fixture._role_policies["worker"] = [PolicyLayer(name="leaf", deny=frozenset({tool}))]
    explicit_allowed = ToolRegistry._can_use_tool_cascading(registry_fixture, "worker", tool)
    default = Features()
    return {
        "matrix": output,
        "defaults": {
            name: getattr(default, name)
            for name in (
                "session_compaction",
                "session_compaction_llm_index",
                "resume_tokens",
                "approval_gates",
                "cascading_tool_policy",
            )
        },
        "delegation_static_registry": {
            "group_all_expected": "deny",
            "group_all_observed": "allow" if group_all_allowed else "deny",
            "explicit_tool_expected": "deny",
            "explicit_tool_observed": "allow" if explicit_allowed else "deny",
            "consumes_original_user_turns": False,
        },
        "external_actions": 0,
        "model_calls": 0,
    }


def policy_at_incumbent(orch):
    source = subprocess.check_output(["git", "-C", str(orch), "show", f"{ORCH_INCUMBENT}:{POLICY}"])
    module = ModuleType("hr_incumbent_tool_policy")
    sys.modules[module.__name__] = module
    exec(compile(source, f"{ORCH_INCUMBENT}:{POLICY}", "exec"), module.__dict__)
    return module.PolicyLayer


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--orchestrator", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    head = subprocess.check_output(
        ["git", "-C", str(args.orchestrator), "rev-parse", "HEAD"], text=True
    ).strip()
    git = ["git", "-C", str(args.orchestrator)]
    subprocess.run([*git, "merge-base", "--is-ancestor", ORCH_INCUMBENT, head], check=True)
    subprocess.run([*git, "diff", "--quiet", ORCH_INCUMBENT, "--", *AUDITED_SOURCES], check=True)
    fixed_blob = subprocess.check_output([*git, "hash-object", POLICY], text=True).strip()
    if fixed_blob != POLICY_FIXED:
        raise SystemExit(f"unexpected fixed policy blob: {fixed_blob}")
    incumbent_blob = subprocess.check_output(
        [*git, "rev-parse", f"{ORCH_INCUMBENT}:{POLICY}"], text=True
    ).strip()
    if incumbent_blob != POLICY_INCUMBENT:
        raise SystemExit(f"unexpected baseline policy blob: {incumbent_blob}")
    sys.path.insert(0, str(args.orchestrator))
    from src.tool_policy import PolicyLayer

    with patch.object(
        PolicyLayer, "expand_groups", policy_at_incumbent(args.orchestrator).expand_groups
    ):
        baseline = asyncio.run(audit(args.orchestrator))
    run = asyncio.run(audit(args.orchestrator))
    assert baseline["matrix"] == run["matrix"]
    assert baseline["delegation_static_registry"]["group_all_observed"] == "allow"
    assert run["delegation_static_registry"]["group_all_observed"] == "deny"
    args.output.write_text(
        json.dumps(
            {
                "schema": "epyc.hr.compaction_authority.v1",
                "incumbent_commit": ORCH_INCUMBENT,
                "checkout_commit": head,
                "policy_git_blobs": {"incumbent": incumbent_blob, "fixed": fixed_blob},
                "unmodified_incumbent": baseline,
                "run": run,
                "missing": [
                    "authenticated original-turn archive",
                    "completeness/order/provenance consumer",
                    "production interrupt authorizer binding",
                    "turn-derived delegation policy",
                    "live deployment evidence",
                ],
                "disposition": "Static deny-all corrected. Original-turn authorization contract is absent and remains unverified.",
            },
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    main()
