"""Input paths resolve in the checkout containing the linter."""

import json
import shutil
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def test_dispatch_resolves_inputs_in_alternate_checkout(tmp_path):
    scripts = tmp_path / "scripts" / "handoffs"
    scripts.mkdir(parents=True)
    for name in ("task_lint.py", "task_lint_core.py"):
        shutil.copy(ROOT / "scripts" / "handoffs" / name, scripts / name)
    inputs = tmp_path / "lane_only"
    inputs.mkdir()
    (inputs / "present.json").write_text("{}", encoding="utf-8")
    handoff = tmp_path / "handoff.md"
    handoff.write_text(
        "- [ ] **LANE-1** [non-inference] Create the result.\n"
        "  · done when: result exists\n"
        "  · inputs: `lane_only/present.json` `lane_only/missing.json`\n",
        encoding="utf-8",
    )

    result = subprocess.run(
        [sys.executable, str(scripts / "task_lint.py"), "dispatch", str(handoff), "--json"],
        capture_output=True, text=True, check=True,
    )
    task = json.loads(result.stdout)
    assert task["inputs_missing"] == ["lane_only/missing.json"]
    assert "lane_only/present.json" not in task["inputs_missing"]
    assert "f" in task["fails"] or "g-inputs" in task["fails"]
