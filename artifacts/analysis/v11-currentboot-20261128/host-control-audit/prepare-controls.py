#!/usr/bin/env python3
"""Prepare isolated H1/H2/H3 Rowflow drafts without publishing or starting work."""

import hashlib
import importlib.util
import json
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile

ROOT = Path("/mnt/raid0/llm/tmp")
HERE = Path(__file__).resolve().parent
ENGINE = ROOT / "compute-flags/bin/rowflow"
BOOT = Path("/proc/sys/kernel/random/boot_id")
IDS = {
    "H1": ("ak-gpu-cpuload-contam-20261124-r3", "ak-gpu-cpuload-contam-20261124-r4"),
    "H2": ("ak-pernuma-contam-cpu-20261124-r3", "ak-pernuma-contam-cpu-20261124-r4"),
    "H3": ("rka-a3b-d-remeasure-q-20261123-r5", "rka-a3b-d-remeasure-q-20261123-r6"),
}
H3_LEDGER = "e369d9fc7d7946743289734ee43e3d62534bb815ceb0132c3c8da3e73c20f2d2"
H3_CORPUS = "2dde1bb48e7926ee36d15f9f1133b2fc868270003675dda5cbf5a4fec95c177d"
C21 = "98ff8a42a00ce816522fc913bbcfc414fe850d54"
H3_BOOT_EPOCH = "1794129403"
H3_BOOT = "c878c1fcd0969c114c1e8f150fb474ba8fbab27c23ae4fa343fb2fe5f4f7ca39"
H3_IDENTITY = "ccc941623189e788b064c667d86a4938258cfd23c1cf9c126ab4a61368f707b3"
H3_STORE_SUMS = "4ecd03e2785eb3bd7c8eca8c9b7a59820918c6f585f5c88b51313fc0af12fb00"
H3_INPUT_PINS = "906517305ea69556e9e544155329b38fb21f2b2a305102afbdd75ed4e5b884f2"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def replace(source, anchor, new):
    if source.count(anchor) != 1:
        raise ValueError(f"legacy source anchor differs: {anchor!r}")
    return source.replace(anchor, new, 1)


def ports(rid):
    spec = importlib.util.spec_from_file_location("canonical_rowflow_harness", ENGINE / "ak_row_harness.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.expected_ports(rid, 1)


def patch_triad(source, kind):
    source = replace(source, "import ak_row_harness as H", "from triad_placement import affinity_receipt\nimport ak_row_harness as H")
    if kind == "H1":
        source = replace(source,
                         '''          B24   triad, 24 OpenMP threads, taskset cpus 0-23 under `numactl --cpunodebind=0 --membind=0`.
          B72   triad, 72 OpenMP threads, taskset cpus 0-71 (one per core) under `numactl --cpunodebind=0,1,2
                --membind=0,1,2` (arrays first-touched node-local across q0-q2).''',
                         '''          B24   triad, 24 OpenMP threads, `numactl --membind=0 -- taskset -c 0-23`.
          B72   triad, 72 OpenMP threads, `numactl --membind=0,1,2 -- taskset -c 0-71` (one thread per
                core, arrays first-touched across q0-q2). CTL8 uses the same ordering with node 3 and CPUs 184-191.''')
        source = replace(source,
                         '    assert la[:3] == ["/usr/bin/taskset", "-c", "0-71"] and "--cpunodebind=0,1,2" in la and "--membind=0,1,2" in la',
                         '''    assert la == ["/usr/bin/numactl", "--membind=0,1,2", "--",
                  "/usr/bin/taskset", "-c", "0-71", TRIAD_BIN, "600", "2"]''')
        source = replace(source, '''    return ["/usr/bin/taskset", "-c", H.compress_cpus(loud_cpus(level)), "/usr/bin/numactl",
            f"--cpunodebind={level['cpunodebind']}", f"--membind={level['membind']}", TRIAD_BIN, "600", "2"]''',
                         '''    return ["/usr/bin/numactl", f"--membind={level['membind']}", "--",
            "/usr/bin/taskset", "-c", H.compress_cpus(loud_cpus(level)), TRIAD_BIN, "600", "2"]''')
        source = replace(source, "    t_a = t_b = time.time()\n    try:\n        if cond == \"B\":\n            lp, logp = start_loud(level, uid)",
                         "    loud_affinity = {}\n    t_a = t_b = time.time()\n    try:\n        if cond == \"B\":\n            lp, logp = start_loud(level, uid)")
        source = replace(source, "        t_a = time.time()\n        for text in prompts()[:K_REQ]:",
                         '        t_a = time.time()\n        if lp is not None:\n            loud_affinity["before"] = affinity_receipt(lp, loud_cpus(level), level["threads"])\n        for text in prompts()[:K_REQ]:')
        source = replace(source, '        if cond == "B":\n            loud_alive = lp.poll() is None',
                         '        if cond == "B":\n            loud_affinity["after"] = affinity_receipt(lp, loud_cpus(level), level["threads"])\n            loud_alive = lp.poll() is None')
        source = replace(source, "    ok = not why\n    tt =",
                         '    if cond == "B" and (len(loud_affinity) != 2 or not all(proof["ok"] for proof in loud_affinity.values())):\n        why.append("loud process affinity outside registered treatment")\n    ok = not why\n    tt =')
    else:
        source = replace(source,
                         '''          decode), and it is identical for every pair. Placement `taskset -c <loud cpus> numactl --cpunodebind=N
          --membind=N`. GPU host cores 88-95 and 184-191 are NEVER in a loud cpu list: node 3's loud job runs 24 threads''',
                         '''          decode), and it is identical for every pair. Placement `numactl --membind=N -- taskset -c <loud cpus>`.
          GPU host cores 88-95 and 184-191 are NEVER in a loud cpu list: node 3's loud job runs 24 threads''')
        source = replace(source, '''    argv = ["/usr/bin/taskset", "-c", H.compress_cpus(cpus), "/usr/bin/numactl", f"--cpunodebind={loud}",
            f"--membind={loud}", TRIAD_BIN, "600", "2"]''',
                         '''    argv = ["/usr/bin/numactl", f"--membind={loud}", "--",
            "/usr/bin/taskset", "-c", H.compress_cpus(cpus), TRIAD_BIN, "600", "2"]''')
        source = replace(source, "    why, reqs, lw = [], [], None\n", "    why, reqs, lw = [], [], None\n    loud_affinity = {}\n")
        source = replace(source, "            lp, logp, _cpus = start_loud(quiet, loud, uid)",
                         "            lp, logp, cpus = start_loud(quiet, loud, uid)")
        source = replace(source, "        t_a = time.time()\n        for text in prompts()[:K_REQ]:",
                         '        t_a = time.time()\n        if lp is not None:\n            loud_affinity["before"] = affinity_receipt(lp, cpus, 24)\n        for text in prompts()[:K_REQ]:')
        source = replace(source, '        if cond == "B":\n            alive = lp.poll() is None',
                         '        if cond == "B":\n            loud_affinity["after"] = affinity_receipt(lp, cpus, 24)\n            if not all(proof["ok"] for proof in loud_affinity.values()):\n                why.append("loud process affinity outside registered treatment")\n            alive = lp.poll() is None')
        source = replace(source, 'STORE = "/mnt/raid0/llm/kernels/builds/cpu-20261124-98ff8a42a-c21"',
                         f'STORE = "/mnt/raid0/llm/kernels/builds/cpu-20261124-98ff8a42a-c21"\nSOURCE_SHA = "{C21}"')
        source = replace(source, '''    return [p for p in (STORE + "/bin/llama-server", MODEL, MTP, FENCE, PROMPTS_FILE, TRIAD_SRC) if not os.path.exists(p)]''',
                         '''    missing = [path for path in (STORE + "/bin/llama-server", MODEL, MTP, FENCE, PROMPTS_FILE, TRIAD_SRC)
               if not os.path.exists(path)]
    identity = STORE + "/BUILD-IDENTITY.json"
    try:
        with open(identity) as stream:
            if json.load(stream).get("source_sha") != SOURCE_SHA:
                missing.append(f"{identity}: source identity mismatch")
    except (OSError, ValueError):
        missing.append(identity)
    return missing''')
    return replace(source, '"wall_s": round(t_b - t_a, 2), "loud_cpus":',
                   '"wall_s": round(t_b - t_a, 2), "loud_affinity": loud_affinity, "loud_cpus":')


def replace_refs(item, old_dir, old_id, final, row_id):
    if isinstance(item, str):
        return item.replace(str(old_dir), str(final)).replace(old_id, row_id)
    if isinstance(item, dict):
        return {key: replace_refs(value, old_dir, old_id, final, row_id) for key, value in item.items()}
    if isinstance(item, list):
        return [replace_refs(value, old_dir, old_id, final, row_id) for value in item]
    return item


def stage(kind):
    old_id, row_id = IDS[kind]
    old_dir = ROOT / old_id
    final = HERE / row_id
    if final.exists():
        raise FileExistsError(final)
    subprocess.run(["/usr/bin/sha256sum", "--check", "--status", "SOURCE.sha256"], cwd=old_dir, check=True)
    old = json.loads((old_dir / "spec.json").read_text())
    spec = replace_refs(old, old_dir, old_id, final, row_id)
    spec.update(supersedes=old_id, scratch_root=str(final), workdir=str(final), ports=ports(row_id),
                futility={"rule": old["stop_on_futility"]})
    if kind == "H1":
        spec["claim_cpus"] = "0-95,184-191"
    spec["notes"] += (" Versioned placement witness and publisher metadata correction. The original thresholds, "
                      "sample design, arm order and verdict logic are retained."
                      if kind != "H3" else " Same-frame C18 continuation of the sealed 15/16 legacy ledger. q0 for the final registered visit.")
    with tempfile.TemporaryDirectory(dir=HERE, prefix=f".{kind}-") as stage_dir:
        work = Path(stage_dir)
        files = []
        for line in (old_dir / "SOURCE.sha256").read_text().splitlines():
            rel = line.split(maxsplit=1)[1].lstrip("*")
            if rel != "launch.sh":
                target = work / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(old_dir / rel, target)
                files.append(rel)
        check_complete = work / "check_complete.py"
        check_complete.write_text(check_complete.read_text().replace(str(old_dir), str(final)))
        job = work / "job.py"
        source = job.read_text().replace(old_id, row_id)
        if kind in {"H1", "H2"}:
            job.write_text(patch_triad(source, kind))
            shutil.copyfile(HERE / "triad_placement.py", work / "triad_placement.py")
            files.append("triad_placement.py")
        else:
            source = replace(source, "or 28103)", f"or {spec['ports'][0]})")
            job.write_text(source)
            corpus = old_dir / "inputs/corpus.txt"
            ledger = old_dir / "out/results.jsonl"
            boot_sha = hashlib.sha256(BOOT.read_bytes().strip()).hexdigest()
            if (sha(corpus), sha(ledger), boot_sha) != (H3_CORPUS, H3_LEDGER, H3_BOOT):
                raise ValueError("H3 retained inputs, ledger or boot differ")
            (work / "inputs").mkdir()
            (work / "out").mkdir()
            shutil.copyfile(corpus, work / "inputs/corpus.txt")
            shutil.copyfile(ledger, work / "out/results.jsonl")
            pins = HERE.parent / "bindings/c22-plus-n10/a3b_cpu-input-pins.json"
            if sha(pins) != H3_INPUT_PINS:
                raise ValueError("H3 model/template custody document changed")
            shutil.copyfile(pins, work / "input-pins.json")
            shutil.copyfile(HERE / "verify-h3-runtime.py", work / "verify-h3-runtime.py")
            files.extend(("inputs/corpus.txt", "input-pins.json", "verify-h3-runtime.py"))
            spec.update(regions="0-23", estimate_s=2400, min_window_s=2400, max_window_s=3600)
            spec["estimate_basis"] = {
                "provisional": True,
                "reason": "One retained missing 32k unit. Comparable observed request sums 1598–1856 s, then cold load and cleanup.",
                "rebook_from": "out-smoke/smoke_measure.json",
            }
        launch = (old_dir / "launch.sh").read_text().replace(str(old_dir), str(final)).replace(old_id, row_id)
        launch = replace(launch, f"--port {old['ports'][0]}", f"--port {spec['ports'][0]}")
        worker_args = ["--threads", "24"] if kind == "H3" else []
        packet = "\n".join(["#!/bin/bash", "set -euo pipefail", f"cd {shlex.quote(str(final))}",
                            "/usr/bin/sha256sum --check --status SOURCE.sha256", "ulimit -c 0",
                            'if [[ "${FILLER_SMOKE:-0}" != 1 && "${FILLER_DRYRUN:-0}" != 1 ]]; then',
                            f'  test "${{FILLER_ID:-}}" = {row_id}',
                            '  test "${FILLER_DIRECT:-0}" = 1', "fi"])
        if kind == "H3":
            packet += "\n" + "\n".join([
                f'''boot_sha=$(tr -d '\\n' </proc/sys/kernel/random/boot_id | /usr/bin/sha256sum | cut -d ' ' -f1)''',
                f'test "$boot_sha" = {H3_BOOT}',
                f'grep -qx "btime {H3_BOOT_EPOCH}" /proc/stat',
                'if [[ "${FILLER_SMOKE:-0}" != 1 && "${FILLER_DRYRUN:-0}" != 1 ]]; then',
                f'  printf "%s\\n" "{H3_LEDGER}  out/results.jsonl" | /usr/bin/sha256sum --check --status',
                '  test "${FILLER_CPUS:-}" = 0-23', "fi",
                f'printf "%s\\n" "{H3_IDENTITY}  /mnt/raid0/llm/kernels/builds/cpu-20261122-74c18e2d8-c18/BUILD-IDENTITY.json" "{H3_STORE_SUMS}  /mnt/raid0/llm/kernels/builds/cpu-20261122-74c18e2d8-c18/SHA256SUMS.c18" | /usr/bin/sha256sum --check --status',
                "/usr/bin/python3 -I -B verify-h3-runtime.py",
            ])
        packet += "\nexec " + shlex.join(["/usr/bin/python3", "-I", "-B", str(final / "job.py"), *worker_args]) + "\n"
        (work / "packet.sh").write_text(packet)
        old_cmd = " ".join(["/usr/bin/python3", "-I", "-B", "$D/job.py", *worker_args])
        launch = replace(launch, f'--cmd "{old_cmd}"', f'--cmd "/bin/bash {final}/packet.sh"')
        (work / "launch.sh").write_text(launch)
        (work / "launch.sh").chmod(0o755)
        files.extend(["packet.sh", "launch.sh"])
        lineage = {
            "scope": kind,
            "predecessor_row": old_id,
            "predecessor_source_manifest_sha256": sha(old_dir / "SOURCE.sha256"),
            "predecessor_spec_sha256": sha(old_dir / "spec.json"),
            "source_root": str(old_dir),
            "selection": "registered C18 quarter scope" if kind == "H3" else "registered C21 interference control",
        }
        if kind == "H3":
            lineage.update(retained_ledger_sha256=H3_LEDGER, expected_new_unit="r4-D4-32k",
                           prior_boot_epoch=H3_BOOT_EPOCH, current_boot_id_sha256=H3_BOOT)
        (work / "PREDECESSOR.json").write_text(json.dumps(lineage, indent=2) + "\n")
        files.append("PREDECESSOR.json")
        spec["keep"] = sorted(set(spec.get("keep", [])) | set(files))
        (work / "spec.json").write_text(json.dumps(spec, indent=2) + "\n")
        (work / "SOURCE.sha256").write_text("".join(f"{sha(work / rel)}  {rel}\n" for rel in sorted(files)))
        Path(stage_dir).rename(final)
    print(final)


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in IDS:
        raise SystemExit("usage: prepare-controls.py H1|H2|H3")
    stage(sys.argv[1])


if __name__ == "__main__":
    main()
