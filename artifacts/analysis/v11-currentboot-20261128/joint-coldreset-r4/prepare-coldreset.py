#!/usr/bin/env python3
"""Stage the separately selected cold-reset quality image without publishing or serving."""

import argparse
import importlib.util
from pathlib import Path
import shutil
import tempfile


HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("prior_prepare", HERE / "prepare.py")
prior = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)
digest, entry, read, write, require = prior.digest, prior.entry, prior.read, prior.write, prior.require

IMAGE = "MTP_COLDRESET_CORRECTION"
COMMIT = "5b1b1b733334e7ec703672b38d0ee085cd6f21b0"
PARENT = "21dee95ae1136f2e797dba329c52358e511991e2"
TREE = "678fed8be18f36612512516cd2194dd20626e4a2"
CARRY_FAILURE = "199e60b64624e2518ac8b0e969d261e1e42c5c1d7dd0f2ae9af2063f79d45b65"
R3_SEAL = "2a8d54b1f946adf046b93e652c298802d49d5bfb75e7cfdb4a1666fea2b056d4"
OLD_OPTIONS_SEAL = "ff892f2df137a39ff4e18af2dbc2e3a998e7bafa0463398b5eff0c2416ae74ab"
PRIOR_PREPARER_SEAL = "075b8ee8c106374308ccbd0f175b0d7b6215772745e483c9705bb0612b5cb42b"
BUILD = prior.PACKET / "mtp-coldreset-build"
KERNELS = Path("/mnt/raid0/llm/kernels/builds")
OPTIONS = HERE / "coldreset-qualification"
JOINT = prior.PACKET / "joint-quality-r4"
ACCURACY = prior.ACCURACY_OLD.with_name("ak-c22-prodcfg-quality-q38fn-cpu-20261126-r5")
STORE_SEALS = {
    "cpu": ("206eb947c176081d003022497ed3665b97c93b36a0d538509a32c220f4e0e1b4",
            "faea1aba52838520f37d10952468cf2168744d655aeb9561c58c6eb437c81e59"),
    "gpu": ("e87265b1409e8bb28eb1b90799898e36a5412ba31ee2bb5942f01726399167da",
            "d74d9b727ad41759af3a222542d64b899ee429a80aa73f92f65e3371ab67c329"),
}
VERDICTS = {
    "CARRY_ON_TESTED_CASES": "joint-on",
    "RETAIN_BASELINE_JOINT_REGRESSION": "joint-off",
    "INCONCLUSIVE_RETAIN_BASELINE": "joint-off",
}


def store_and_build_receipts():
    source = BUILD / "source.txt"
    exits = BUILD / "semantic-exits.txt"
    postfix = BUILD / "granular-postfix.log"
    require(source.read_text().splitlines() == [COMMIT, PARENT, TREE], "build source provenance differs")
    require(exits.read_text().splitlines() == ["granular-prefix=1", "travelling-prefix=1", "granular-postfix=0"],
            "old-image and repaired-image semantic statuses differ")
    prefix = (BUILD / "granular-prefix.log").read_text()
    travelling = (BUILD / "travelling-prefix.log").read_text()
    require(all(f"seq{seq}_cold_position_zero=FAIL" in prefix for seq in (0, 1)) and
            "MTP catch-up packing changed at a cold start, continuation, or filtered row" in travelling,
            "old-image cold-position failures missing")
    require(sum(line.endswith("=PASS") for line in postfix.read_text().splitlines()) == 7,
            "real packer passing assertion count changed")
    paths = [source, exits, postfix, BUILD / "granular-prefix.log", BUILD / "travelling-prefix.log",
             BUILD / "semantic-SHA256SUMS", BUILD / "SOURCE-PROVENANCE.md", BUILD / "source-push-reap.json"]
    stores = {}
    for device, (identity_hash, manifest_hash) in STORE_SEALS.items():
        folder = KERNELS / f"{device}-20261129-5b1b1b733-c22-n10-mtp-coldreset"
        identity = folder / "BUILD-IDENTITY.json"
        manifest = folder / "SHA256SUMS"
        require(digest(identity) == identity_hash and digest(manifest) == manifest_hash,
                f"{device} manifest or identity differs from the selected image")
        record = read(identity)
        require((record["source_sha"], record["source_tree"], record["kind"]) == (COMMIT, TREE, device),
                f"{device} build does not match corrected source")
        ctest = BUILD / f"{device}-ctest.log"
        require("100% tests passed, 0 tests failed out of 5" in ctest.read_text(),
                f"{device} targeted CTest completion missing")
        paths.extend((identity, manifest, ctest))
        stores[device] = {"path": str(folder), "build_source_commit": COMMIT,
                          "build_identity_sha256": identity_hash, "manifest_sha256": manifest_hash}
    return stores, [entry(path) for path in paths]


def protected_r3():
    old = prior.JOINT_NEW
    require(digest(old / "SOURCE.sha256") == R3_SEAL, "old joint r3 seal differs")
    require(digest(HERE / "BINDING-OPTIONS.json") == OLD_OPTIONS_SEAL, "old four binding options changed")
    require(digest(HERE / "prepare.py") == PRIOR_PREPARER_SEAL, "old preparer changed")
    prior.verify_manifest(old)
    return read(old / "PREDECESSOR.json")


def render_binding(output, mode, stores, selection):
    output.mkdir()
    binding = read(prior.BASE / "candidate-binding.json")
    config_file = prior.BASE / "c22_matrix.json"
    config = read(config_file)
    base_config_sha = digest(config_file)
    require(binding["matrix_config_sha256"] == base_config_sha, "old matrix config differs")
    vocab = binding["q38fn_cpu_vocabulary"]["path"]
    for server in config["servers"]:
        role = binding["roles"][server["id"]]
        arm = server["arms"]["C22"]
        require(arm.get("env", {}) == role["candidate_env"] and server.get("env", {}) == role["server_env"]
                and prior.FAST not in role["candidate_env"] and prior.FAST not in role["server_env"],
                f"old C22 role recipe differs or enables rejected KV predecessor feature: {server['id']}")
        store = stores[server["device"]]
        arm.update(store=store["path"], manifest_sha256=store["manifest_sha256"])
        role["candidate_store"] = store["path"]
        if server["id"] == "q38fn_cpu" and mode == "joint-off":
            for knob in prior.DRAFT_KEYS:
                del arm["env"][knob]
            role["candidate_env"] = arm["env"]
        argv = prior.BASE / server["argv_file"]
        require(digest(argv) == role["argv_sha256"], f"prior role argv differs: {server['id']}")
        shutil.copyfile(argv, output / argv.name)
    config_file = output / "c22_matrix.json"
    write(config_file, config)
    config_sha = digest(config_file)
    pins_seals = {}
    for server in config["servers"]:
        name = f"{server['id']}-input-pins.json"
        pins = read(prior.BASE / name)
        require(pins["config_sha256"] == base_config_sha, f"prior input receipt differs: {name}")
        pins["config_sha256"] = config_sha
        if server["id"] == "q38fn_cpu" and mode == "joint-off":
            pins["arm_paths"]["C22"].remove(vocab)
            if not any(vocab in paths for paths in pins["arm_paths"].values()):
                del pins["files"][vocab]
                pins.get("content_pin_provenance", {}).pop(vocab, None)
        write(output / name, pins)
        pins_seals[server["id"]] = digest(output / name)
    binding.update(
        alternative=f"5b1b-coldreset-qualification/{mode}", status="EXPERIMENTAL_QUALIFICATION",
        candidate_commit=COMMIT, candidate_tree=TREE, stores=stores, qualification_image=selection,
        predecessor_binding_sha256=prior.BASE_SHA, matrix_config_sha256=config_sha,
        input_pins_sha256_by_role=pins_seals, q38fn_cpu_input_pins_sha256=pins_seals["q38fn_cpu"],
        host_depth_policy="Maintain the frozen FAIL_DIGEST disposition. Omit LLAMA_KV_PREV_FAST.",
        q38fn_joint_settings="Prospective until the blinded joint r4 grade",
    )
    if mode == "joint-off":
        binding["q38fn_cpu_vocabulary"] = None
    binding_path = output / "candidate-binding.json"
    write(binding_path, binding)
    return digest(binding_path)


def stage_options():
    old_lineage = protected_r3()
    require(digest(prior.BASE / "candidate-binding.json") == prior.BASE_SHA, "old C22+N10 binding changed")
    require(old_lineage["image_choice"] == "NO_KEEP"
            and old_lineage["hostdepth_confirmation"]["sha256"] == CARRY_FAILURE, "old carry disposition differs")
    stores, build_receipts = store_and_build_receipts()
    selection = {"image_choice": IMAGE, "source_commit": COMMIT, "source_parent": PARENT, "source_tree": TREE,
                 "operator_scope": "Current-boot experimental qualification",
                 "build_receipts": build_receipts, "rejected_hostdepth_confirmation": old_lineage["hostdepth_confirmation"]}
    if OPTIONS.exists():
        require(read(OPTIONS / "QUALIFICATION-OPTIONS.json")["selection"] == selection,
                "existing quote of selected image or build receipts differs")
        for mode in ("joint-on", "joint-off"):
            selected_binding(mode)
        return
    with tempfile.TemporaryDirectory(dir=OPTIONS.parent, prefix=".coldreset-options-") as staging:
        output = Path(staging)
        options = {}
        for mode in ("joint-on", "joint-off"):
            sha = render_binding(output / mode, mode, stores, selection)
            options[mode] = {"path": str(OPTIONS / mode / "candidate-binding.json"), "sha256": sha}
        write(output / "QUALIFICATION-OPTIONS.json", {"selection": selection, "bindings": options})
        output.rename(OPTIONS)


def selected_binding(mode):
    options = read(OPTIONS / "QUALIFICATION-OPTIONS.json")
    rec = options["bindings"][mode]
    path = Path(rec["path"])
    require(path == OPTIONS / mode / "candidate-binding.json" and digest(path) == rec["sha256"],
            "selected repaired-image binding changed")
    binding = read(path)
    require((binding["candidate_commit"], binding["candidate_tree"], binding["qualification_image"]) ==
            (COMMIT, TREE, options["selection"]), "repaired-image provenance mismatch")
    root = path.parent
    require(digest(root / "c22_matrix.json") == binding["matrix_config_sha256"], "selected config changed")
    for role, pin_sha in binding["input_pins_sha256_by_role"].items():
        require(digest(root / f"{role}-input-pins.json") == pin_sha
                and digest(root / f"argv_{role}.json") == binding["roles"][role]["argv_sha256"],
                f"selected input pins or role argv changed: {role}")
    return rec, binding, root


def stage_joint():
    old = prior.JOINT_NEW
    old_lineage = protected_r3()
    rec, binding, role_dir = selected_binding("joint-on")
    old_spec = read(old / "spec.approved.json")
    old_id = old_spec["id"]
    row_id = old_id.removesuffix("-r3") + "-r4"
    port = prior.expected_port(row_id)
    with tempfile.TemporaryDirectory(dir=JOINT.parent, prefix=".joint-r4-") as staging:
        output = Path(staging)
        files = prior.clone(old, JOINT, output)
        plan_path = output / "PLAN.json"
        plan = read(plan_path)
        require(plan["candidate"] == PARENT, "old joint plan has a different parent")
        plan.update(candidate=COMMIT, port=port)
        write(plan_path, plan)
        meta_path = output / "BINDINGS.json"
        meta = read(meta_path)
        meta.update(candidate_binding=rec, argv=entry(role_dir / "argv_q38fn_cpu.json"),
                    input_pins=entry(role_dir / "q38fn_cpu-input-pins.json"))
        write(meta_path, meta)
        spec = prior.move_fields(old_spec, old, JOINT, old_id, row_id)
        spec.update(ports=[port], supersedes=old_id)
        spec["model"] = prior.exact(spec["model"], PARENT[:9], COMMIT[:9])
        launch = output / "launch.sh"
        launch_text = prior.move_fields(launch.read_text(), old, JOINT, old_id, row_id)
        launch.write_text(prior.exact(launch_text, f"--port {old_spec['ports'][0]}", f"--port {port}"))
        notes = output / "README.md"
        notes.write_text(prior.exact(notes.read_text(), f"image `{PARENT}`", f"image `{COMMIT}`") +
                         "\nThe separately selected test image repairs draft-MTP's cold position-zero predecessor. "
                         "The earlier carry FAIL_DIGEST and r3 packet stay in their original custody. "
                         "The joint worker, cases, rendering, visit order, grader and native recipe carry forward byte for byte.\n")
        prior.finish(output, JOINT, files, spec, {
            "source": str(old), "source_sha256": R3_SEAL, "image_choice": IMAGE,
            "qualification_image": binding["qualification_image"],
            "hostdepth_confirmation": old_lineage["hostdepth_confirmation"],
            "candidate_binding": rec,
        })


def scored_joint_mode(expected_sha):
    prior.verify_manifest(JOINT)
    lineage = read(JOINT / "PREDECESSOR.json")
    rec, binding, _ = selected_binding("joint-on")
    require(lineage["image_choice"] == IMAGE and lineage["candidate_binding"] == rec
            and lineage["qualification_image"] == binding["qualification_image"],
            "joint lineage does not bind the corrected image")
    out = JOINT / "out"
    score = out / "RESULT.json"
    require(score.is_file() and digest(score) == expected_sha, "exact reviewed joint r4 terminal is absent or changed")
    result = read(score)
    verdict = result["verdict"]
    require(result["complete"] is True and verdict in VERDICTS, "registered joint result is not terminal")
    for phase in ("primary", "diagnostic"):
        grades = result[f"{phase}_grades"]
        if grades is None and phase == "diagnostic" and not result["diagnostic_cases"]:
            continue
        require(isinstance(grades, dict) and grades == read(out / f"graded-{phase}.json") and
                grades["blind_sha256"] == digest(out / f"blind-{phase}.json"),
                f"joint r4 {phase} grading or blind evidence differs")
    return VERDICTS[verdict], lineage, entry(score)


def stage_accuracy(expected_joint_sha):
    mode, lineage, score = scored_joint_mode(expected_joint_sha)
    rec, binding, role_dir = selected_binding(mode)
    old = prior.ACCURACY_OLD
    old_spec = read(old / "spec.json")
    old_id, row_id = old_spec["id"], ACCURACY.name
    port = prior.expected_port(row_id)
    with tempfile.TemporaryDirectory(dir=ACCURACY.parent, prefix=".accuracy-r5-") as staging:
        output = Path(staging)
        files = prior.clone(old, ACCURACY, output)
        served = old_spec["served_ref"]["argv"]
        argv = read(role_dir / "argv_q38fn_cpu.json")
        require(argv[1:] == served[1:-2] and served[-2:] == ["-lv", "4"], "frozen accuracy arguments changed")
        stored = output / "binding.json"
        recipe = read(stored)
        recipe.update(selected=rec["path"], selected_sha256=rec["sha256"], config=str(role_dir / "c22_matrix.json"),
                      config_sha256=binding["matrix_config_sha256"], input_pins=str(role_dir / "q38fn_cpu-input-pins.json"),
                      input_pins_sha256=binding["q38fn_cpu_input_pins_sha256"], port=port, row_id=row_id)
        write(stored, recipe)
        spec = prior.move_fields(old_spec, old, ACCURACY, old_id, row_id)
        spec.update(ports=[port], supersedes=old_id)
        for delta in spec["served_ref"]["argv_delta"]:
            if delta.get("arm") == "C22":
                delta["value"] = str(Path(binding["stores"]["cpu"]["path"]) / "bin/llama-server")
        launch = output / "launch.sh"
        launch_text = prior.move_fields(launch.read_text(), old, ACCURACY, old_id, row_id)
        launch.write_text(prior.exact(launch_text, f"--port {old_spec['ports'][0]}", f"--port {port}"))
        (output / "out/kv_slots").mkdir(parents=True)
        prior.finish(output, ACCURACY, files, spec, {
            "source": str(old), "source_sha256": digest(old / "SOURCE.sha256"),
            "image_choice": IMAGE, "qualification_image": lineage["qualification_image"],
            "hostdepth_confirmation": lineage["hostdepth_confirmation"],
            "joint_source_sha256": digest(JOINT / "SOURCE.sha256"),
            "joint_result": score, "candidate_binding": rec,
        })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("stage-joint")
    accuracy = sub.add_parser("stage-accuracy")
    accuracy.add_argument("--joint-result-sha256", required=True)
    args = parser.parse_args()
    if args.command == "stage-joint":
        stage_options()
        stage_joint()
    else:
        stage_accuracy(args.joint_result_sha256)


if __name__ == "__main__":
    main()
