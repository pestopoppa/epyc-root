#!/usr/bin/env python3
"""Compile the candidate server units against the ratified C22 CPU tree."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import shlex
import shutil
import subprocess


def digest(path):
    return hashlib.file_digest(path.open("rb"), "sha256").hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("store", type=Path)
    parser.add_argument("build", type=Path)
    args = parser.parse_args()
    source, store, build = (p.resolve() for p in (args.source, args.store, args.build))
    build.mkdir(exist_ok=True)
    server = store / "tools/server"
    archive = build / "libserver-context.a"
    shutil.copyfile(server / archive.name, archive)
    commands = json.loads((store / "compile_commands.json").read_text())
    compile_jobs = []
    for name in ("server-context.cpp", "server-task.cpp"):
        entry, = [item for item in commands if item["file"].endswith(f"/tools/server/{name}")]
        original = str(Path(entry["file"]).parents[2])
        source_file = source / "tools/server" / name
        obj = build / f"{name}.o"
        command = [item.replace(original, str(source)) for item in shlex.split(entry["command"])]
        command[command.index("-o") + 1] = str(obj)
        compile_jobs.append((command, entry["directory"], obj, source_file))
    with ThreadPoolExecutor(max_workers=2) as executor:
        for task in [executor.submit(subprocess.run, c, cwd=d, check=True) for c, d, _, _ in compile_jobs]:
            task.result()
    subprocess.run(["/usr/bin/ar", "r", archive, *(job[2] for job in compile_jobs)], check=True)
    link = shlex.split((server / "CMakeFiles/llama-server-impl.dir/link.txt").read_text())
    impl = build / "libllama-server-impl.so"
    link[link.index("-o") + 1] = str(impl)
    link[link.index(archive.name)] = str(archive)
    subprocess.run(link, cwd=server, check=True)
    witness = b"retrying prompt cache restore after idle pressure purge"
    assert witness in impl.read_bytes()
    assert witness not in (store / "bin" / impl.name).read_bytes()
    (build / "build-receipt.json").write_text(json.dumps({
        "base": subprocess.check_output(["git", "-C", source, "rev-parse", "HEAD"], text=True).strip(),
        "source_sha256": {str(src): digest(src) for _, _, _, src in compile_jobs},
        "compiled_objects_sha256": {str(obj): digest(obj) for _, _, obj, _ in compile_jobs},
        "store_identity_sha256": digest(store / "BUILD-IDENTITY.json"),
        "store_sums_sha256": digest(store / "SHA256SUMS"),
        "binary_sha256": digest(store / "bin/llama-server"),
        "baseline_impl_sha256": digest(store / "bin" / impl.name),
        "candidate_impl_sha256": digest(impl),
        "candidate_witness": witness.decode(),
        "archive_sha256": digest(archive),
        "compile_commands": [job[0] for job in compile_jobs],
        "link_command": link,
    }, indent=2) + "\n")


if __name__ == "__main__":
    main()
