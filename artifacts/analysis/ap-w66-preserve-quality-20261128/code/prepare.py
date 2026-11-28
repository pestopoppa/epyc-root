"""Bind immutable stock-OpenCode checkpoints and offline quality controls."""
from hashlib import file_digest, sha256
import gzip
import json
from pathlib import Path
import shutil
import sqlite3
import subprocess

HERE = Path(__file__).resolve().parent
LAB = HERE.parent / "ws58-a3b-revalidate-20261126"
ARCHIVE = Path("/mnt/raid0/llm/archive/compute-evidence/ap-w66-pair-20261127-r2")
IDENTITY = LAB / "coverage/persistent-w66-light-identity"
CASE_DIRS = {
    "w66-repair": LAB / ("coverage/persistent-w66-light-12/runs/light-01/units/"
                         "gpu-DS41-W-66-off-common-light-v2"),
    "pfxc-summary": LAB / ("coverage/slot3-recovery/runs/fix-01/units/"
                            "gpu-PFXC-A3-on-coding-post-review-mechanical-3"),
}
PFXC_NOTE = "docs/research/qwen3.6-35b-a3b-q8-gpu-mtp-cache-sizing.md"

def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()

def json_read(path):
    return json.loads(path.read_bytes())

def json_write(path, obj):
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, indent=2, sort_keys=True) + "\n")
    tmp.replace(path)

def tree(root, *, work=False):
    result = {}
    for path in sorted(root.rglob("*")):
        name = path.relative_to(root)
        if work and name.parts[0] == ".git":
            continue
        if path.is_symlink():
            result[name.as_posix()] = {"link": str(path.readlink())}
        elif path.is_file():
            result[name.as_posix()] = {"sha256": digest(path), "mode": path.stat().st_mode & 0o777}
        elif not path.is_dir():
            raise ValueError(f"Nonregular checkpoint input: {path}")
    return result

def restore_database(source, target):
    tmp = target.with_name("frozen.db")
    with sqlite3.connect(source) as db, sqlite3.connect(tmp) as snapshot:
        db.backup(snapshot)
    for suffix in ("-wal", "-shm"):
        target.with_name(target.name + suffix).unlink(missing_ok=True)
    tmp.replace(target)
    target.chmod(0o600)
    with sqlite3.connect(f"file:{target}?immutable=1", uri=True) as db:
        assert db.execute("PRAGMA quick_check").fetchone() == ("ok",)

def seed(name, source):
    case = HERE / "frozen" / name
    case.mkdir(parents=True)
    work = case / "work"
    shutil.copytree(source / "sandbox/work", work, symlinks=True,
                    ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"))
    shutil.copytree(source / "sandbox/session", case / "session", symlinks=True)
    shutil.copytree(source / "refs", case / "refs", symlinks=True)
    database = case / "session/data/opencode/opencode.db"
    stage = database.with_name("closed-checkpoint")
    stage.mkdir()
    for suffix in ("", "-wal", "-shm"):
        src = database.with_name(database.name + suffix)
        if src.is_file():
            shutil.copy2(src, stage / src.name)
    restore_database(stage / database.name, database)
    shutil.rmtree(stage)
    result = json_read(source / "RESULT.json")
    archived = source / "OPEN-CODE-SESSION.json"
    assert json_read(archived)["info"]["id"] == result["session"]
    with sqlite3.connect(f"file:{database}?immutable=1", uri=True) as con:
        assert con.execute("SELECT count(*) FROM session_v2 WHERE id = ?", (result["session"],)).fetchone() == (1,)
    ledger = source / "wire/requests.jsonl"
    rows = [json.loads(line) for line in ledger.read_text().splitlines()]
    rows = [row for row in rows if row.get("finish_reason") == "stop" and row.get("cache_n")]
    predecessor = ledger.parent / rows[-1]["body_ref"]
    predecessor_wire = gzip.decompress(predecessor.read_bytes())
    (case / "predecessor.json").write_bytes(predecessor_wire)
    if name == "w66-repair":
        prompt = IDENTITY / "FEEDBACK.md"
        assert digest(prompt) == "b3ec36dd8678c147113f682e02fee14454eafb478dc4fd4075f8e0ec3918ed96"
        shutil.copy2(prompt, case / "prompt.md")
        plan = json_read(IDENTITY / "PLAN.json")["jobs"][0]
        assert plan["prior_session"] == result["session"]
        assert plan["row"]["resume"]["prior_result_sha256"] == digest(source / "RESULT.json")
        assert plan["row"]["resume"]["prior_session_sha256"] == digest(archived)
        oracle = source / "independent/candidate.patch"
        historical = IDENTITY / ("runs/identity-01/units/"
                                  "gpu-DS41-W-66-off-common-light-v2-identity-1/CALLBACK-RESULT.json")
        assert json_read(historical)["native_status"] == "oracle_pass"
        independent = {"permissive_checkpoint_patch": str(oracle), "patch_sha256": digest(oracle),
                       "accepted_followup": str(historical), "followup_sha256": digest(historical)}
    else:
        off56 = CASE_DIRS["w66-repair"] / "wire/gpu-DS41-W-66-off-common-light-v2-0056.json.gz"
        prompt = json.loads(gzip.decompress(off56.read_bytes()))["messages"][-1]["content"]
        (case / "prompt.md").write_text(prompt)
        verify = json_read(source / "MECHANICAL-ASSESSMENT.json")
        assert verify["v6_rc"] == 0 and verify["link_target_only"] is True
        assert digest(source / "V6.stdout.log") == verify["v6_stdout_sha256"]
        assert verify["changed_paths"] == [PFXC_NOTE]
        assert "PASS" in (source / "V6.stdout.log").read_text()
        independently_scored = source / "independent/work" / PFXC_NOTE
        assert digest(independently_scored) == digest(work / PFXC_NOTE)
        independent = {"native_status": result["status"], "newer_v6_rc": verify["v6_rc"],
                       "v6_control": str(source / "MECHANICAL-ASSESSMENT.json"),
                       "v6_control_sha256": digest(source / "MECHANICAL-ASSESSMENT.json"),
                       "independently_scored_note_sha256": digest(independently_scored)}
    revision = subprocess.check_output(["git", "-C", str(work), "rev-parse", "HEAD"], text=True).strip()
    files = {key: tree(case / key, work=key == "work") for key in ("work", "session", "refs")}
    json_write(case / "tree.json", files)
    return {
        "source": str(source), "session": result["session"], "git_head": revision,
        "worker_tree_sha256": digest(case / "tree.json"), "predecessor_source": str(predecessor),
        "predecessor_sha256": sha256(predecessor_wire).hexdigest(),
        "predecessor_native_prompt_n": rows[-1]["prompt_n"],
        "predecessor_native_cache_n": rows[-1]["cache_n"],
        "source_terminal_sha256": digest(source / "RESULT.json"),
        "archived_session_sha256": digest(archived), "database_sha256": digest(database),
        "prompt_sha256": digest(case / "prompt.md"), "input_acceptance_history": independent,
    }

if __name__ == "__main__":
    cases = {name: seed(name, path) for name, path in CASE_DIRS.items()}
    json_write(HERE / "cases.json", cases)
    print(json.dumps(cases, indent=2))
