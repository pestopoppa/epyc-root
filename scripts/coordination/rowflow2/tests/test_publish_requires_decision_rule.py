"""LOOP-58: every published rowflow2 row must carry a non-empty real decision_rule."""
import json
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import rowflow2 as r  # noqa: E402


def _row(tmp_path, **overrides):
    launcher = tmp_path / "run.sh"
    launcher.write_text("#!/bin/sh\nexit 0\n")
    spec = {
        "id": "loop58-test-20261207",
        "owner": "ws58",
        "handoff_task": "LOOP-58",
        "launcher": str(launcher),
        "stop_file": str(tmp_path / "stop"),
        "cpus": "q0",
        "threads": 4,
        "gpu": "none",
        "quiet": False,
        "ram_gib": 1.0,
        "disk_gib": 1.0,
        "estimate_s": 600.0,
        "min_window_s": 0.0,
        "decision_rule": "rc == 0",
        "priority_rank": 1.0,
    }
    spec.update(overrides)
    return spec


@pytest.mark.parametrize("bad_rule", [None, "", "   ", "\t\n"])
def test_empty_or_null_decision_rule_refused(tmp_path, bad_rule):
    errs = r.publish(_row(tmp_path, decision_rule=bad_rule), str(tmp_path / "flags"))
    assert errs
    assert not (tmp_path / "flags" / "ready" / "loop58-test-20261207.json").exists()


def test_whitespace_prefixed_migrated_placeholder_refused(tmp_path):
    errs = r.publish(_row(tmp_path, decision_rule="  MIGRATED: owner to fill"), str(tmp_path / "flags"))
    assert any("MIGRATED:" in e for e in errs)
    assert not (tmp_path / "flags" / "ready" / "loop58-test-20261207.json").exists()


def test_result_path_placeholder_refused(tmp_path):
    errs = r.publish(_row(tmp_path, result_path="/tmp/RESULT-NEEDS-SPEC.jsonl"), str(tmp_path / "flags"))
    assert any("result_path" in e for e in errs)


def test_legacy_mapped_placeholder_allowed(tmp_path):
    errs = r.publish(
        _row(tmp_path, decision_rule="MIGRATED: legacy", legacy={"regions": "q0", "shape": "quarter"}),
        str(tmp_path / "flags"),
    )
    assert errs == []


def test_real_decision_rule_published(tmp_path):
    spec = _row(tmp_path)
    errs = r.publish(spec, str(tmp_path / "flags"))
    assert errs == []
    saved = json.loads((tmp_path / "flags" / "ready" / "loop58-test-20261207.json").read_text())
    assert saved["decision_rule"] == "rc == 0"
