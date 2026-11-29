#!/usr/bin/env python3
"""Review or attest to the scoped 5b1 matrix release and C22 N10 decision."""
import argparse
from contextlib import redirect_stdout
from datetime import datetime, timedelta, timezone
import hashlib
from io import StringIO
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[2]
OPERATOR = "Daniele"
HOME_ON_HOST = Path("/mnt/raid0/llm")
AUTHORITY = HOME_ON_HOST / "tmp/compute-flags/operator-ratify"
CANDIDATE = "5b1b1b733334e7ec703672b38d0ee085cd6f21b0"
CANDIDATE_TREE = "678fed8be18f36612512516cd2194dd20626e4a2"
N10_SOURCE = "21dee95ae1136f2e797dba329c52358e511991e2"
C22 = "b1e1864cb6e9f8a012b0be422e6c72ab477ded62"
MARGIN = 0.003
HISTORY = Path("artifacts/analysis/mmid-n10-c22-20261128/baseline/historical-c21-fail.json")
RECEIPTS = {
    "matrix": "rowprefix-v11-.json",
    "n10": "n10-c22-v6-c23-5b1-20261129.json",
}
MATRIX_PACKET = HOME_ON_HOST / (
    "tmp/v11-native-matrix-packet-20261128/conditional-quality/"
    "r4-graded-closeout-20261129-NyTLZg"
)
MATRIX_HELPER = "1373678948f30ae76e9e6678818bb8f12ff15fbab9dfdb1e73a5fee310831c98"
MATRIX_REHEARSAL = "ed891f34f0ffdd159d09b5685a173872d3a0d3e9399150cd660a296924d3522d"
MATRIX_ATTEST = "RATIFY-SIX-EXPERIMENTAL-5B1-JOINT-ON-MATRIX-ROWS-20261129"
MATRIX_ROWS = {
    f"v11-signed-matrix-rebind-43fcf2f47665-{role}-20261129"
    for role in (
        "a3b-gpu-resolution", "27b-gpu-grid", "a3b-gpu-grid",
        "a3b-cpu-grid", "q38fn-cpu-grid", "vl30b-cpu-grid",
    )
}
CURRENTBOOT = Path("artifacts/analysis/v11-currentboot-20261128")
N10_EVIDENCE = {
    Path("measurement/protocols/divergence.md"): "1b407e27d5aa4a8769af9df17f034988cf6320fd60945032895774a81f54bdc6",
    CURRENTBOOT / "AUTHORIZATION.json": "6f5153319607fb1926225982318d7eac203c0056b139655a015731cdb8674e0d",
    CURRENTBOOT / "FROZEN-EVALUATION.json": "c27e6272f9d9548a92ccf67a042d81df32a85bb0b8917d4ecf1c9c96a5e8b90a",
    CURRENTBOOT / "HELDOUT-SUMMARY.json": "71e058e468431e81bec5eef1b333c3efbf4202e7d7894fc4d72e5e8fbe5265ea",
    CURRENTBOOT / "OWNER-SCORE-AUDIT.json": "cca10222957bb8f8139448a747463e7d385dd67de517b2f0c6c4883922f923b4",
    CURRENTBOOT / "PREFILL-SUMMARY.json": "906492bfdcb99de4c3a2d1c8a47b4822b296405dfee7abd468a2d8fa312e1232",
    CURRENTBOOT / "T0-SUMMARY.json": "bccef668414cccad9a40c4964fdc084248dae8693bddf0b0664efed054fae394",
    CURRENTBOOT / "C22-CALIBRATION-SUMMARY.json": "4a4f9133bc3a37b935f47f4505d3ee5610436cdd70799eab7f8b03ce31ea9966",
    CURRENTBOOT / "ROUTE-WITNESS.json": "94475294ab86cf02d06061a5e28d72de55525bc670f83f5f64f517739be03e58",
    HISTORY: "75bd9b312ee3aa98c1fcd99071757f1c12f2bff6f8c5a961f497c5504f8c21d5",
}
BUILDS = {
    "cpu": (
        "206eb947c176081d003022497ed3665b97c93b36a0d538509a32c220f4e0e1b4",
        "faea1aba52838520f37d10952468cf2168744d655aeb9561c58c6eb437c81e59",
    ),
    "gpu": (
        "e87265b1409e8bb28eb1b90799898e36a5412ba31ee2bb5942f01726399167da",
        "d74d9b727ad41759af3a222542d64b899ee429a80aa73f92f65e3371ab67c329",
    ),
}
ROOT_INSTALLER = r"""
import json
import os
import secrets
import stat
import sys

directory, basename = sys.argv[1:]
fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
info = os.fstat(fd)
if os.geteuid() != 0 or info.st_uid != 0 or info.st_mode & 0o022:
    raise SystemExit("operator receipt directory is not root-controlled")
record = sys.stdin.buffer.read(131073)
if len(record) > 131072 or not isinstance(json.loads(record), dict):
    raise SystemExit("invalid operator receipt payload")
name = ".v11-candidate-attest-" + secrets.token_hex(12)
created = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600, dir_fd=fd)
try:
    with os.fdopen(created, "wb") as stream:
        stream.write(record)
        stream.flush()
        os.fchmod(stream.fileno(), 0o644)
        os.fsync(stream.fileno())
    try:
        os.link(name, basename, src_dir_fd=fd, dst_dir_fd=fd, follow_symlinks=False)
    except FileExistsError:
        raise SystemExit(17)
    os.fsync(fd)
finally:
    os.unlink(name, dir_fd=fd)
    os.close(fd)
"""


def verified(path, expected):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"sealed input differs: {path}")
    return data


def prepare_n10():
    evidence = {path: verified(ROOT / path, digest) for path, digest in N10_EVIDENCE.items()}
    frozen = json.loads(evidence[CURRENTBOOT / "FROZEN-EVALUATION.json"])
    heldout = json.loads(evidence[CURRENTBOOT / "HELDOUT-SUMMARY.json"])
    authorization = json.loads(evidence[CURRENTBOOT / "AUTHORIZATION.json"])
    history = json.loads(evidence[HISTORY])
    if (
        frozen["ratified"] is not False
        or frozen["authorization_sha256"] != N10_EVIDENCE[CURRENTBOOT / "AUTHORIZATION.json"]
        or authorization["operator_directed_current_boot_execution"] is not True
        or authorization["standard_uptime_preflight_met"] is not False
        or heldout["historical_C21_verdict"] != "FAIL_KLD"
        or history["verdict"] != "FAIL_KLD"
    ):
        raise ValueError("frozen scope, historical result or boot authorization differs")
    models = {}
    for result in heldout["models"]:
        name = result["model"]
        rule = frozen["per_model"][name]
        bound = result["paired"]["mean_kld_nats"]["ci95"][1]
        if (
            result["verdict"] != "PROPOSED_FIDELITY_CRITERION_MET"
            or result["standard_uptime_preflight_passed"] is not False
            or rule["eligible"] is not True
            or not 0 <= result["repeat_floor_nats"] == rule["repeat_floor_nats"] < MARGIN
            or not bound < result["budget_nats"] == rule["budget_nats"] == MARGIN
        ):
            raise ValueError(f"frozen N10 acceptance rule not met: {name}")
        models[name] = {"repeat_floor_nats": rule["repeat_floor_nats"], "upper_95_nats": bound}
    if set(models) != {"Q38FN", "A3B"} or len(heldout["models"]) != len(models):
        raise ValueError("held-out scope differs from the two registered models")

    repo = HOME_ON_HOST / "llama.cpp"
    git = ["/usr/bin/git", "-C", os.fspath(repo)]
    ancestry = subprocess.check_output(
        [*git, "show", "-s", "--format=%H %T %P", CANDIDATE, N10_SOURCE],
        text=True,
    ).splitlines()
    if (
        len(ancestry) != 2
        or ancestry[0].split() != [CANDIDATE, CANDIDATE_TREE, N10_SOURCE]
        or len(ancestry[1].split()) != 3
        or ancestry[1].split()[::2] != [N10_SOURCE, C22]
    ):
        raise ValueError("experimental candidate or N10 parent chain differs")
    stores = {}
    for kind, (identity_sha, manifest_sha) in BUILDS.items():
        path = HOME_ON_HOST / "kernels/builds" / f"{kind}-20261129-5b1b1b733-c22-n10-mtp-coldreset"
        identity = json.loads(verified(path / "BUILD-IDENTITY.json", identity_sha))
        manifest = verified(path / "SHA256SUMS", manifest_sha)
        subprocess.run(
            ["/usr/bin/sha256sum", "--strict", "--status", "--check", "-"],
            cwd=path, input=manifest, check=True,
        )
        if (identity["kind"], identity["source_sha"], identity["source_tree"], identity["parent"]) != (
            kind, CANDIDATE, CANDIDATE_TREE, N10_SOURCE,
        ):
            raise ValueError(f"{kind} store identity does not describe the selected candidate")
        stores[kind] = {
            "path": str(path), "build_identity_sha256": identity_sha, "manifest_sha256": manifest_sha,
        }
    return {
        "schema": "epyc.operator.n10_candidate_decision.v1",
        "gate_id": "RATIFY-N10-C22-V6-C23-5B1-20261129",
        "decision": "ACCEPT_FOR_EXACT_EXPERIMENTAL_FOLD",
        "by": OPERATOR,
        "scope": "C22 N10 held-out fidelity on Q38FN and A3B only",
        "protocol": "Annex V §V6",
        "estimand": "paired forward KL of N10 minus C22 repeat in nats",
        "margin_nats": MARGIN,
        "models": models,
        "standard_uptime_preflight_met": False,
        "accept_aged_boot_for_this_evidence_only": True,
        "historical_c21_verdict": "FAIL_KLD",
        "approved_experimental_candidate": CANDIDATE,
        "candidate_tree": CANDIDATE_TREE,
        "c22_control": C22,
        "n10_source": N10_SOURCE,
        "stores": stores,
        "evidence_sha256": {path.as_posix(): digest for path, digest in N10_EVIDENCE.items()},
        "authorizes_champion_designation": False,
        "authorizes_production_promotion": False,
        "authorizes_protocol_amendment": False,
        "authorizes_reboot": False,
        "authorizes_matrix_runtime_release": False,
    }


def review_matrix():
    helper = MATRIX_PACKET / "review-matrix-release-5b1.py"
    code = verified(helper, MATRIX_HELPER)
    verified(MATRIX_PACKET / "matrix-live-rehearsals-reviewed.json", MATRIX_REHEARSAL)
    namespace = {"__file__": str(helper), "__name__": "matrix_release"}
    exec(compile(code, str(helper), "exec"), namespace)
    with redirect_stdout(StringIO()) as output:
        call_matrix(namespace, [])
    review = json.loads(output.getvalue())
    rows = review["scope"]
    if review["candidate"] != CANDIDATE or len(rows) != 6 or set(rows) != MATRIX_ROWS:
        raise ValueError("matrix helper describes a different candidate or row scope")
    return namespace, review


def call_matrix(namespace, args):
    original = sys.argv
    try:
        sys.argv = [namespace["__file__"], *args]
        namespace["main"]()
    finally:
        sys.argv = original


def matrix_record(review, at):
    vl = review["vl"]
    cpus, numa = vl["cpus"], vl["numactl_policy"]
    return {
        "slug": "rowprefix-v11-",
        "by": OPERATOR,
        "at": at.isoformat(),
        "reason": (
            "Release only the six listed experimental serving-matrix families on final 5b1 joint-on. "
            "Includes exact VL placement. Excludes promotion and registry changes."
        ),
        "rows": review["scope"],
        "candidate_commit": CANDIDATE,
        "candidate_binding_sha256": review["binding_sha256"],
        "staged_rows_sha256": review["staging_sha256"],
        "r4_quality_result_sha256": review["result_sha256"],
        "live_rehearsals_sha256": MATRIX_REHEARSAL,
        "placement_approvals": {vl["row"]: {
            "cpus": cpus,
            "numactl_policy": numa,
            "shape_override": (
                f"operator: {OPERATOR} {at.date()}: enforce VL-30B CPU {cpus}, {numa}, "
                "for the signed 5b1 experimental matrix"
            ),
        }},
    }


def stamp(scope, reviewed, timestamp):
    at = datetime.fromisoformat(timestamp)
    if at.utcoffset() != timedelta(0) or timestamp != at.isoformat():
        raise ValueError("operator receipt does not contain a canonical UTC timestamp")
    if scope == "matrix":
        return matrix_record(reviewed, at)
    return {**reviewed, "at": timestamp}


def existing(scope, review):
    path = AUTHORITY / RECEIPTS[scope]
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except FileNotFoundError:
        return False
    with os.fdopen(fd, "rb") as source:
        info = os.fstat(source.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_uid != 0 or info.st_mode & 0o022:
            raise ValueError(f"existing operator receipt has unsafe custody: {path}")
        record = json.loads(source.read(131073))
    if record != stamp(scope, review, record["at"]):
        raise ValueError(f"conflicting existing operator receipt: {path}")
    return True


def prepare_matrix_receipt(namespace, review):
    with tempfile.TemporaryDirectory(prefix="v11-matrix-attest-") as folder:
        path = Path(folder) / RECEIPTS["matrix"]
        namespace["DESTINATION"] = path
        with redirect_stdout(StringIO()):
            call_matrix(namespace, ["--apply", "--operator", OPERATOR, "--attest", MATRIX_ATTEST])
        record = json.loads(path.read_bytes())
        if record != stamp("matrix", review, record["at"]):
            raise ValueError("canonical matrix helper generated an unexpected receipt")
        return record


def install(scope, review, record):
    path = AUTHORITY / RECEIPTS[scope]
    prefix = [] if os.geteuid() == 0 else ["/usr/bin/sudo", "--"]
    result = subprocess.run(
        [*prefix, "/usr/bin/python3", "-I", "-B", "-c", ROOT_INSTALLER, str(AUTHORITY), path.name],
        input=json.dumps(record, indent=2).encode() + b"\n",
        check=False,
    )
    if result.returncode == 17 and existing(scope, review):
        print(f"{scope}: identical scoped receipt already installed at {path}")
    elif result.returncode:
        raise ValueError(f"{scope}: operator receipt installation failed at {path} (exit {result.returncode})")
    elif existing(scope, review):
        print(f"{scope}: operator receipt installed at {path}")
    else:
        raise ValueError(f"{scope}: installed receipt is missing at {path}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="attest and install receipts")
    parser.add_argument("--only", choices=RECEIPTS, help="review or apply just one decision")
    args = parser.parse_args()
    if os.geteuid() == 0:
        raise ValueError("run the reviewed command as the operator, without sudo")
    scopes = [args.only] if args.only else list(RECEIPTS)
    if args.apply and not sys.stdin.isatty():
        raise ValueError("--apply requires the operator's terminal")
    reviews = {}
    if "matrix" in scopes:
        matrix, reviews["matrix"] = review_matrix()
    if "n10" in scopes:
        reviews["n10"] = prepare_n10()
    pending = []
    for scope, review in reviews.items():
        path = AUTHORITY / RECEIPTS[scope]
        if existing(scope, review):
            print(f"{scope}: matching operator receipt already installed at {path}")
        else:
            pending.append(scope)
            print(f"{scope}: pending operator attestation at {path}")
        print(json.dumps(review, indent=2))
    if not args.apply or not pending:
        return
    print("Attest only to the pending decision(s) shown above.")
    if input("Type Daniele to attest: ") != OPERATOR:
        raise ValueError("operator name did not match")
    records = {}
    for scope in pending:
        review = reviews[scope]
        if scope == "matrix":
            records[scope] = prepare_matrix_receipt(matrix, review)
        else:
            records[scope] = stamp(scope, review, datetime.now(timezone.utc).isoformat())
    for scope, record in records.items():
        install(scope, reviews[scope], record)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError) as exc:
        raise SystemExit(f"REFUSED: {exc}") from None
