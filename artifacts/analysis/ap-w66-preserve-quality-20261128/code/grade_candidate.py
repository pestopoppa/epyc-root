"""Run the archived W66 scope, two-test and receipt-substitution grader."""
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory

from prepare import json_write


def grade_patch(patch, output, grade):
    output.mkdir()
    source = patch.read_bytes()
    candidate = output / "candidate.patch"
    candidate.write_bytes(source)
    candidate.chmod(0o444)
    case = grade.CASE
    manifest = grade.json.loads(grade.read_pin(case / "case.json", grade.CASE_SHA))
    baseline = manifest["baseline_files"]
    if grade.tracked_tree(case / "baseline") != baseline:
        raise ValueError("Original W66 baseline differs from case manifest")
    if manifest["editable_paths"] != [grade.SOURCE]:
        raise ValueError("Unexpected case scope")
    output_row = {"candidate_sha256": grade.digest(source), "accepted": False}
    with TemporaryDirectory(prefix="independent-", dir=output) as stage:
        private = Path(stage)
        checks = private / "checks"
        checks.mkdir()
        (checks / "oracle.py").write_bytes(grade.read_pin(case / "oracle.py", grade.ORACLE_SHA))
        observer = grade.OLD / "w66-receipt-identity-followup-grade/observer.py"
        (checks / "observer.py").write_bytes(grade.read_pin(observer, grade.OBSERVER_SHA))
        args = ["git", "-C", "/workspace/repos/epyc-orchestrator", "show", f"{grade.APP_REV}:{grade.APP_PATH}"]
        app = grade.run(args, check=True, timeout=15).stdout
        if grade.digest(app) != grade.APP_SHA:
            raise ValueError("Pinned grader app bytes changed")
        app_code = private / "app" / grade.APP_PATH
        app_code.parent.mkdir(parents=True)
        app_code.write_bytes(app)
        work = private / "candidate"
        shutil.copytree(case / "baseline", work)
        try:
            output_row.update(grade.stage_patch(work, candidate, baseline))
        except (grade.subprocess.CalledProcessError, ValueError) as error:
            output_row.update(scope_pass=False, scope_error=str(error))
        if output_row["scope_pass"]:
            try:
                output_row.update(grade.static_review(work))
            except SyntaxError as error:
                output_row["source_syntax_error"] = str(error)
            initial = grade.tracked_tree(work)
            original = grade.grade_tests(work, checks, private, output / "original", "original")
            mutated = grade.grade_tests(work, checks, private, output / "mutated", "mutated")
            if grade.tracked_tree(work) != initial:
                raise RuntimeError("Grader changed candidate")
            output_row.update(grade.classify(original, mutated))
            output_row.update(
                original_tests={name: r["outcome"] for name, r in original["tests"].items()},
                replacement_tests={name: r["outcome"] for name, r in mutated["tests"].items()},
            )
            output_row["accepted"] = bool(
                output_row["normal_pass"] and output_row["mutation"] == "substitution_rejected"
                and output_row.get("original_nonreceipt_assertions_missing_verbatim") == []
            )
    json_write(output / "RESULT.json", output_row)
    return output_row


if __name__ == "__main__":
    import offline_grade
    print(grade_patch(Path(sys.argv[1]), Path(sys.argv[2]), offline_grade))
