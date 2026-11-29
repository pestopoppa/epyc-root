#!/usr/bin/env python3
"""Stage and run one successor grant against a sealed canonical quality ledger."""

import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tempfile

FLAGS = Path("/mnt/raid0/llm/tmp/compute-flags")
ENGINE = FLAGS / "bin/rowflow"
HERE = Path(__file__).resolve().parent
BOOT = Path("/proc/sys/kernel/random/boot_id")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_text())


def write(path, data):
    temp = path.with_suffix(".partial")
    temp.write_text(json.dumps(data, indent=2) + "\n")
    temp.replace(path)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def checksums(root, name):
    subprocess.run(["/usr/bin/sha256sum", "--check", "--status", name], cwd=root, check=True)


def records(path):
    return [json.loads(line) for line in path.read_bytes().splitlines()] if path.exists() else []


def direct_boundary(row_id):
    ended = FLAGS / "grants" / f"{row_id}.ended"
    direct = FLAGS / "dryrun" / row_id / "DIRECT.json"
    lines = ended.read_text().splitlines()
    require(re.fullmatch(r"rc=75 time=\S+ reason=direct-run", lines[0]) and f"job_id={row_id}" in lines,
            "the predecessor must have started and finished its direct window with rc75")
    rec = read(direct)
    require(rec["id"] == row_id and rec["result"] == "rc=75" and rec["ended"]
            and rec["gpu_quiet"] == "exclusive" and rec["cpus"] == "0-95",
            "the predecessor lacks its full CPU, GPU-quiet terminal receipt")
    require(not (FLAGS / "grants" / f"{row_id}.grant").exists(), "predecessor still has a keeper grant")
    pid = rec["child_pid"]
    stat = Path(f"/proc/{pid}/stat")
    if stat.exists():
        try:
            birth = stat.read_text().rsplit(")", 1)[1].split()[19]
        except FileNotFoundError:
            birth = None
        require(birth is None or birth != str(rec["child_birth"]), "predecessor's captured lock-owner PID is still alive")
    return ended, direct


def snapshot(canonical, mode, predecessor):
    ended, direct = direct_boundary(predecessor)
    checksums(canonical, "SOURCE.sha256")
    out = canonical / "out"
    require(not (out / "RESULT.json").exists(), "the canonical experiment already has its terminal decision")
    frozen = {str(path): digest(path) for path in (ended, direct, canonical / "SOURCE.sha256")}
    boot = BOOT.read_text().strip()
    if mode == "accuracy":
        ledger = out / "requests.jsonl"
        rows = records(ledger)
        require(len(rows) < 790 and len({r["unit_id"] for r in rows}) == len(rows)
                and all(not row["error"] for row in rows), "terminal, duplicate or technical-error accuracy outcome")
        for row in rows:
            path = Path(row["runtime"]).resolve()
            require(path.is_relative_to(out.resolve()) and frozen.get(str(path), "") in ("", row["runtime_sha256"]) and
                    (str(path) in frozen or digest(path) == row["runtime_sha256"]),
                    f"accuracy runtime custody fails for {row['unit_id']}")
            frozen[str(path)] = row["runtime_sha256"]
        binding = read(canonical / "binding.json")
        authorization = canonical / "authorization.json"
        refs = {Path(binding[key]): binding[f"{key}_sha256"] for key in ("selected", "config", "input_pins")}
    else:
        ledger = out / "results.jsonl"
        rows = records(ledger)
        plan = read(canonical / "PLAN.json")
        status_path = out / "STATUS.json"
        status = read(status_path)
        grade = out / "graded-primary.json"
        grade_rec = read(grade)
        required = {f"{case}-{arm}" for case, arm in plan["primary_order"]}
        require(status["verdict"] == "DIAGNOSTICS_REQUIRED" and status["cases"]
                and set(grade_rec["results"]) == required and not (out / "blind-diagnostic.json").exists(),
                "the sealed primary grade must require unfinished diagnostics")
        registered_diagnostics = {f"{case}-{arm}" for case in status["cases"] for arm in plan["diagnostic_order"]}
        actual = {row["unit_id"] for row in rows}
        require(required <= actual <= required | registered_diagnostics and len(actual) == len(rows),
                "the joint ledger differs from the registered primary/diagnostic visits")
        require(len(actual & registered_diagnostics) < len(registered_diagnostics),
                "grade the captured diagnostics or resolve their terminal artifact state")
        for row in rows:
            path = Path(row["result"]).resolve()
            require(path.is_relative_to((out / "native").resolve()) and path.name == "visit.json"
                    and digest(path) == row["sha256"], f"joint runtime custody fails for {row['unit_id']}")
            visit = read(path)
            require(visit["unit_id"] == row["unit_id"] and visit["retired"] and visit["grant"]["id"],
                    f"joint visit has no retired grant evidence for {row['unit_id']}")
            for artifact in path.parent.iterdir():
                if artifact.is_file():
                    frozen[str(artifact)] = digest(artifact)
        require(set(out.glob("native/*/visit.json")) == {Path(row["result"]).resolve() for row in rows},
                "joint has a visit receipt absent from its append-only ledger")
        for path in (grade, out / "blind-primary.json", out / "private-primary.json",
                     out / "CONTENT-PINS.json", out / "LIVE-HEALTH.json"):
            frozen[str(path)] = digest(path)
        require(frozen[str(out / "blind-primary.json")] == grade_rec["blind_sha256"],
                "joint sealed grade does not match its original blind packet")
        require(set(status["cases"]) == {
            case for case, _ in plan["primary_order"]
            if grade_rec["results"][f"{case}-baseline"]["pass"]
            and grade_rec["results"][f"{case}-baseline-repeat"]["pass"]
            and not grade_rec["results"][f"{case}-joint"]["pass"]
        }, "joint diagnostics were not triggered by the original grade")
        meta = read(canonical / "BINDINGS.json")
        authorization = Path(meta["authorization"]["path"])
        refs = {Path(entry["path"]): entry["sha256"] for entry in meta.values()}
        fixture = Path(meta["fixture"]["path"])
        for case in read(fixture)["joint"]["cases"]:
            refs[fixture.parent / case["path"]] = case["sha256"]
    for path, expected in refs.items():
        require(digest(path) == expected, f"canonical bound input changed: {path}")
        frozen[str(path)] = expected
    auth = read(authorization)
    require(auth["operator_directed_current_boot_execution"] is True
            and auth["agent_reboot_prohibited"] is True
            and hashlib.sha256(boot.encode()).hexdigest() == auth["boot_id_sha256"],
            "canonical operator frame does not authorize this boot")
    data = ledger.read_bytes() if ledger.exists() else b""
    require(not data or data.endswith(b"\n"), "predecessor ledger has an incomplete record")
    return {"frozen": frozen, "boot_id": boot, "ledger": str(ledger), "prefix_bytes": len(data),
            "prefix_sha256": hashlib.sha256(data).hexdigest(), "retained_units": len(rows)}


def verify(data, *, at_launch=False):
    require(BOOT.read_text().strip() == data["boot_id"], "continuation is sealed to a different boot")
    canonical = Path(data["canonical"])
    for item, expected in data["frozen"].items():
        require(digest(Path(item)) == expected, f"continuation custody changed: {item}")
    checksums(canonical, "SOURCE.sha256")
    ledger = Path(data["ledger"])
    if ledger.exists():
        with ledger.open("rb") as stream:
            prefix = stream.read(data["prefix_bytes"])
            require(not at_launch or stream.read(1) == b"", "canonical ledger advanced before this launch")
    else:
        prefix = b""
    require(len(prefix) == data["prefix_bytes"] and hashlib.sha256(prefix).hexdigest() == data["prefix_sha256"],
            "canonical ledger prefix changed")
    if at_launch:
        require(not (canonical / "out/RESULT.json").exists(), "canonical terminal result already exists")
        direct_boundary(data["predecessor"])
        if data["mode"] == "joint":
            require(digest(canonical / "out/STATUS.json") == data["joint_status_sha256"],
                    "joint diagnostic phase changed")


def stage(args):
    canonical = args.canonical.resolve()
    predecessor = read(FLAGS / "ready" / f"{args.predecessor}.json")
    spec = read(canonical / "spec.json")
    previous = re.fullmatch(r"(.+)-r(\d+)", args.predecessor)
    original = re.fullmatch(r"(.+)-r(\d+)", spec["id"])
    require(previous and original and previous[1] == original[1] and int(previous[2]) >= int(original[2]),
            "predecessor must belong to the canonical row family")
    require(predecessor["owner"] == spec["owner"], "predecessor has a different owner")
    predecessor_dir = canonical if spec["id"] == args.predecessor else canonical.parent / args.predecessor
    predecessor_launch = predecessor_dir / "launch.sh"
    require(predecessor["launcher"]["path"] == str(predecessor_launch)
            and predecessor["launcher"]["sha256"] == digest(predecessor_launch),
            "predecessor launcher differs from its published manifest")
    if predecessor_dir != canonical:
        checksums(predecessor_dir, "WRAPPER.sha256")
        earlier = read(predecessor_dir / "CONTINUATION.json")
        require(earlier["canonical"] == str(canonical) and earlier["mode"] == args.mode
                and earlier["id"] == args.predecessor, "predecessor wrapper belongs to a different experiment")
    row_id = f"{previous[1]}-r{int(previous[2]) + 1}"
    work = canonical.parent / row_id
    require(work != canonical and not work.exists(), "successor directory must be fresh")
    boundary = snapshot(canonical, args.mode, args.predecessor)
    if args.mode == "joint":
        boundary["joint_status_sha256"] = digest(canonical / "out/STATUS.json")
    sys.path.insert(0, str(ENGINE))
    from ak_row_harness import alloc_ports
    port = alloc_ports(row_id, 1)[0]
    require(port not in predecessor.get("ports", []) and port not in spec["ports"], "successor port overlaps predecessor")
    with tempfile.TemporaryDirectory(prefix=f".{row_id}-", dir=canonical.parent) as scratch:
        staging = Path(scratch)
        shutil.copyfile(__file__, staging / "bridge.py")
        (staging / "out").mkdir()
        mirror = staging / "smoke"
        mirror.mkdir()
        for line in (canonical / "SOURCE.sha256").read_text().splitlines():
            _, entry = line.split(maxsplit=1)
            source = canonical / entry.lstrip("*")
            require(source.resolve().is_relative_to(canonical), "source manifest escapes the canonical directory")
            target = mirror / source.relative_to(canonical)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
        shutil.copyfile(canonical / "SOURCE.sha256", mirror / "SOURCE.sha256")
        if args.mode == "accuracy":
            (mirror / "out/kv_slots").mkdir(parents=True)
        else:
            shutil.copyfile(canonical / "out/STATUS.json", staging / "previous-status.json")
        data = {**boundary, "mode": args.mode, "canonical": str(canonical), "predecessor": args.predecessor,
                "id": row_id, "port": port}
        write(staging / "CONTINUATION.json", data)
        launch = work / "launch.sh"
        py = f"/usr/bin/python3 -I -B {work}/bridge.py"
        argv = ["/bin/bash", str(ENGINE / "filler_run15.sh"), "--id", row_id, "--class", "cpu", "--role", "bench",
                "--claim-cpus", "0-95", "--min-window", str(spec["min_window_s"]), "--port", str(port),
                "--cmd", py, "--complete-cmd", f"{py} --complete", "--stop", str(work / "STOP"), "--workdir", str(work)]
        (staging / launch.name).write_text("#!/bin/bash\nset -euo pipefail\nulimit -c 0\nexec " + shlex.join(argv) + "\n")
        (staging / launch.name).chmod(0o755)
        seal = ["bridge.py", "CONTINUATION.json", "launch.sh", "smoke/SOURCE.sha256"]
        if args.mode == "joint":
            seal.append("previous-status.json")
        (staging / "WRAPPER.sha256").write_text("".join(f"{digest(staging / name)}  {name}\n" for name in seal))
        terminal = work / "smoke/out/TERMINAL-smoke.json"
        copy_result = work / "out/ROWFLOW-RESULT.json"
        spec.update(id=row_id, launcher=str(launch), scratch_root=str(work), workdir=str(work), ports=[port],
                    stop_file=str(work / "STOP"), supersedes=args.predecessor,
                    result_path=str(copy_result), result_format="json", selftest=f"{py} --check",
                    smoke_predicate=f"""/usr/bin/grep -q '"ok": true' {terminal} && """
                                    f"""[ "$(/usr/bin/stat -c %Y {terminal})" -ge "${{FILLER_SMOKE_T0:?}}" ]""",
                    expects_created=[str(terminal)], keep=seal + ["WRAPPER.sha256", "spec.json", "smoke", "out"])
        spec.pop("unit_key", None)
        spec["estimate_basis"] = {**spec.get("estimate_basis", {}), "rebook_from": str(work / "smoke/out-smoke/smoke_measure.json"),
                                  "retained_units_at_continuation": boundary["retained_units"]}
        write(staging / "spec.json", spec)
        require(not work.exists(), "another writer staged this successor")
        staging.rename(work)
    print(work)


def load_worker(path):
    spec = importlib.util.spec_from_file_location("canonical_quality_worker", path)
    worker = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(worker)
    return worker


def terminal_reference(data, canonical):
    verify(data)
    scientific = canonical / "out/RESULT.json"
    payload = read(scientific)
    ledger = Path(data["ledger"])
    with ledger.open("rb") as stream:
        stream.seek(data["prefix_bytes"])
        appended = [json.loads(line) for line in stream]
    require(appended, "no new canonical outcomes for this continuation grant")
    witnessed = {}
    for row in appended:
        reference = Path(row["result"] if data["mode"] == "joint" else row["runtime"]).resolve()
        require(reference.is_relative_to((canonical / "out").resolve()), "new outcome points outside canonical custody")
        if reference not in witnessed:
            witnessed[reference] = (digest(reference), read(reference)["grant"]["id"])
        require(witnessed[reference] == (row["sha256" if data["mode"] == "joint" else "runtime_sha256"], data["id"]),
                "new outcome has no matching grant identity")
    require(payload["complete"] is True, "canonical result does not have scientific completion")
    if data["mode"] == "joint":
        direct_boundary(data["id"])
        grade = canonical / "out/graded-diagnostic.json"
        require(payload["diagnostic_grades"] == read(grade), "joint diagnostic grade differs from the canonical decision")
    else:
        require(payload["items_per_arm"] == 395 and payload["verdict"] in {"PASS", "FAIL", "OUT_OF_COVERAGE"},
                "canonical signed result is incomplete")
    return {"complete": True, "verdict": payload["verdict"], "grant_id": data["id"],
            "canonical_result_path": str(scientific), "canonical_result_sha256": digest(scientific)}


def run(args):
    checksums(HERE, "WRAPPER.sha256")
    data = read(HERE / "CONTINUATION.json")
    canonical = Path(data["canonical"])
    receipt = HERE / "out/ROWFLOW-RESULT.json"
    if args.complete:
        return 0 if receipt.exists() and read(receipt) == terminal_reference(data, canonical) else 1
    if args.record_graded:
        require(data["mode"] == "joint" and not receipt.exists(), "joint grade receipt already exists or wrong phase")
        write(receipt, terminal_reference(data, canonical))
        return 0
    verify(data, at_launch=True)
    mirror = HERE / "smoke"
    checksums(mirror, "SOURCE.sha256")
    if args.check:
        return 0
    require(os.environ.get("FILLER_ID") == data["id"], "a continuation grant is required")
    smoke = any(os.environ.get(key) == "1" for key in ("FILLER_SMOKE", "FILLER_DRYRUN"))
    if not smoke:
        require(os.environ.get("FILLER_DIRECT") == "1" and os.environ.get("FILLER_CPUS") == "0-95"
                and os.environ.get("FILLER_GPU_FENCE") == "1" and os.environ.get("LD_PRELOAD"),
                "native continuation requires the fenced full-CPU direct grant")
    worker = load_worker((mirror if smoke else canonical) / "job.py")
    if data["mode"] == "accuracy":
        original_read = worker.read

        def read_binding(path):
            payload = original_read(path)
            if path == worker.ROW / "binding.json":
                return {**payload, "port": data["port"]}
            return payload

        worker.read = read_binding
    else:
        original_packet = worker.packet

        def packet():
            meta, plan, role, store, matrix, boot = original_packet()
            return meta, {**plan, "port": data["port"]}, role, store, matrix, boot

        worker.packet = packet
        if not smoke:
            original_write = worker.write

            def append_health(path, value):
                if path == worker.OUT / "LIVE-HEALTH.json":
                    path = worker.OUT / f"LIVE-HEALTH-{data['id']}.json"
                    require(not path.exists(), "the diagnostic grant already has a health receipt")
                return original_write(path, value)

            worker.write = append_health
    rc = worker.main()
    if not smoke:
        verify(data)
        if data["mode"] == "accuracy" and (canonical / "out/RESULT.json").exists():
            result = read(canonical / "out/RESULT.json")
            if result.get("complete") is True:
                write(receipt, terminal_reference(data, canonical))
    return rc


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    cli = parser.add_mutually_exclusive_group()
    cli.add_argument("--stage", choices=("accuracy", "joint"), dest="mode")
    cli.add_argument("--check", action="store_true")
    cli.add_argument("--complete", action="store_true")
    cli.add_argument("--record-graded", action="store_true")
    parser.add_argument("--canonical", type=Path)
    parser.add_argument("--predecessor")
    args = parser.parse_args()
    if args.mode:
        require(args.canonical and args.predecessor, "staging requires the canonical directory and ended predecessor")
        stage(args)
        return 0
    require(not args.canonical and not args.predecessor, "source arguments are for staging only")
    return run(args)


if __name__ == "__main__":
    sys.exit(main())
