"""Regression coverage for runtime-only acceptance on open handoff boxes."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import index_state


@pytest.mark.parametrize(
    "tail",
    [
        "box stays [ ] OPEN pending inference A/B vs worker summary",
        "box stays [ ] OPEN pending rlm-contested-claims E3b inference eval",
        "box stays [ ] OPEN pending live paired cache-reuse inference run",
        "box stays [ ] OPEN pending live delegation A/B",
        "source exists; owner must enable capture at reload and validate real-session traces",
        "requires live local inference and server-derived values",
        "enable task for a fix that landed OFF) A/B on the eval tower",
        "re-decide the pilot adoption after real traffic accumulates",
        "pick up the new default at the next API reload",
        "deferred_insufficient_n pending prospective HS-4 P0.4/HS-14 traffic",
        "rolled to each inventory role in order with per-role launch receipts",
        "Parent RI-25 stays open until live stack captures accrue",
        "Open: the receipt showing cache_n > 0 per kind is inference-gated",
        "2026-11-09 audit: SV. Related to v11 native scoring (the TD-28 trigger). Inference.",
        "When factual_risk.py is assessed for shadow→enforce, report a comparator",
        "role-priced replay awaits the first Autopilot trials after hold",
        "cannot be verified with the stack down",
    ],
)
def test_runtime_acceptance_overrides_non_inference(tail):
    assert index_state.gate_bucket(f"- [ ] Example [non-inference] {tail}") == "inference_gated"


@pytest.mark.parametrize(
    "tail",
    [
        "Operator explicitly lifts HOLD (P0.1) AFTER the next production kernel promotion",
        "Checklist item stays open: it is re-proved at hold-lift.",
        "OPERATOR EDIT NEEDED — human_only_paths.yaml is human-amendment-only",
    ],
)
def test_hold_release_is_operator_gated(tail):
    assert index_state.gate_bucket(f"- [ ] Example [non-inference] {tail}") == "operator_gated"


@pytest.mark.parametrize(
    "task",
    [
        "AMD-UP-0 [non-inference] implement the missing upstream adapter",
        "AMD-UP-3 [non-inference] add tooling and tests",
        "AMD-UP-5 [non-inference] inspect and fix the code",
        "LOOP-41 [non-inference] build the dispatch loop",
        "CORE-BARE-FLIP-ROOT-CAUSE [non-inference] investigate the root cause",
        "[non-inference] implement a live traffic parser and unit tests",
        "[non-inference] code landed, but implement the remaining adapter before inference",
    ],
)
def test_open_code_work_remains_actionable(task):
    assert index_state.gate_bucket(f"- [ ] {task}") == "actionable"


def test_explicit_dependency_still_takes_precedence():
    assert index_state.gate_bucket("- [ ] pending inference A/B", {"gate_open": True}) == "dep_blocked"


@pytest.mark.parametrize(
    ("needle", "expected"),
    [
        ("**HS-19d — stage 2", "dep_blocked"),
        ("**PREFIX-GROUP-DISPATCH (", "dep_blocked"),
        ("**WP-15.3 —", "inference_gated"),
        ("**WP-15 —", "inference_gated"),
        ("**UFH14-A5.**", "inference_gated"),
        ("**UFH14-B1.**", "inference_gated"),
        ("**UFH14-B4.**", "dep_blocked"),
    ],
)
def test_harness_residual_work(needle, expected):
    path = Path(__file__).resolve().parents[3] / "handoffs/active/harness-program.md"
    lines = path.read_text().splitlines()
    line = next(i for i, text in enumerate(lines) if needle in text and "- [ ]" in text)
    assert index_state.gate_bucket(index_state.box_text(lines, line)) == expected


@pytest.mark.parametrize(
    "text",
    [
        "Build a replay builder; capture live windows later",
        "Capture two frontdoor windows from a fixture after the parser starts",
        "Phase A verdict: review offline fixes on the 27B parser",
        "Move client fixes from experiment drivers into shared settings and add tests",
        "Kernel side: implement the missing adapter; dependency tests follow",
        "P1–P6 are FROZEN; P0 is open. roll-up: children carry the work",
    ],
)
def test_residual_patterns_do_not_hide_offline_work(text):
    assert index_state.gate_bucket(f"- [ ] [non-inference] {text}") == "actionable"


def test_hold_release_context_is_scoped_to_nested_checklist():
    lines = [
        "- [ ] Parent",
        "  - **Restart-preconditions checklist (each must be re-proved at hold-lift):**",
        "    - [ ] W-12 Verify served binary",
        "- [ ] Other task",
        "  - [ ] Build missing tooling",
    ]
    assert index_state.hold_release_context(lines, 2)
    assert not index_state.hold_release_context(lines, 4)
