#!/usr/bin/env python3
"""Regenerate the Qwen4 lineup-swap patches from manifest.json.

Reads the orchestrator tree at ``manifest.orchestrator.base_head`` (``git archive`` into a
scratch dir), edits the 11 hand-maintained files there, recompiles model_descriptors.yaml and
stack_priors.yaml with the orchestrator's own compilers, and writes patches/. The live repo is
only read.

    python3 build_package.py --scratch <empty-dir>
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

PKG = Path(__file__).resolve().parent
M = json.loads((PKG / "manifest.json").read_text())
T = M["target"]
CPU = M["p3_measurements"]["cpu"]
GPU = M["p3_measurements"]["mi210"]
D1, D32 = GPU["d1k"], GPU["d32k"]

OLD = "Qwen3.6-35B-A3B-MTP-Q8_0"
OLD_ID = M["old_model_id"]
OLD_KEY = "qwen36_35b_a3b_mtp_q8_local"
OLD_PATH = f"/mnt/raid0/llm/models/{OLD}.gguf"
HIST = "Qwen3.6-35B-A3B (MTP Q8)"  # history stays truthful without the retired id
NEW, NEW_ID, KEY = T["display_name"], T["model_id"], T["catalogue_key"]
SHARD1 = T["gguf_shards"][0]
MTP = T["mtp_gguf"]["path"]
TOTAL_BYTES = sum(s["bytes"] for s in T["gguf_shards"])
SIZE_GB = round(TOTAL_BYTES / 1e9)
KVB = GPU["kv_bytes_per_token_f16_upper_bound"]
TPL = M["template"]
GENERATED = ("orchestration/model_descriptors.yaml", "orchestration/derived/stack_priors.yaml")


def cite(name: str) -> str:
    r = M["p3_receipts"][name]
    return f"repos/{M['receipts_repo']}/{r['path']}@{r['commit']}"


def sub(text: str, old: str, new: str, count: int | None = None) -> str:
    n = text.count(old)
    if n == 0 or (count is not None and n != count):
        raise SystemExit(f"anchor {old!r}: found {n}, expected {count or '>=1'}")
    return text.replace(old, new)


def span(text: str, *path: str) -> tuple[int, int]:
    """Character span of the YAML block at ``path`` (2-space indented mappings)."""
    start, end = 0, len(text)
    for depth, key in enumerate(path):
        pad = "  " * depth
        m = re.compile(rf"^{pad}{re.escape(key)}:.*\n", re.M).search(text, start, end)
        if not m:
            raise SystemExit(f"missing block {'.'.join(path)}")
        nxt = re.compile(rf"^ {{0,{len(pad)}}}[^\s#-]", re.M).search(text, m.end(), end)
        start, end = m.start(), nxt.start() if nxt else end
    return start, end


def edit(text: str, path: tuple[str, ...], fn) -> str:
    a, b = span(text, *path)
    return text[:a] + fn(text[a:b]) + text[b:]


def setkey(block: str, key: str, value: str, indent: int) -> str:
    """Replace one ``key:`` entry (and any continuation lines) if present."""
    pad = " " * indent
    pat = re.compile(rf"^{pad}{re.escape(key)}:.*\n(?:{pad} +.*\n|\n(?={pad} ))*", re.M)
    return pat.sub(lambda _: f"{pad}{key}: {value}\n", block, count=1)


def dropkey(block: str, key: str, indent: int) -> str:
    pad = " " * indent
    return re.sub(rf"^{pad}{re.escape(key)}:.*\n(?:{pad} +.*\n|{pad}- .*\n)*", "", block, flags=re.M)


# --------------------------------------------------------------------------- registry
def swap_artifact(block: str) -> str:
    block = block.replace(OLD_PATH, SHARD1["path"])
    block = re.sub(rf"(draft_model: ){OLD}\.gguf", rf"\g<1>{MTP}", block)
    block = block.replace(f"previous_model: {OLD}.gguf", f"previous_model: {HIST}")
    block = block.replace(f"{OLD}.gguf", Path(SHARD1["path"]).name).replace(OLD, NEW)
    block = block.replace("unsloth/Qwen3.6-35B-A3B-MTP-GGUF", T["hf_repo"])
    block = block.replace("5bc3e238d916f48a861bac2f8a1990a0e9b7e98d", T["hf_revision"])
    block = block.replace(
        "c1283d8b80c3e38b2735ddbc9766d3b3126f44d6c484be419d4e101d09a76131", SHARD1["sha256"]
    )
    block = block.replace("architecture: qwen35moe", f"architecture: {T['arch']}")
    block = re.sub(r"\b(draft_max: )4\b", r"\g<1>3", block)
    block = re.sub(r"\b(k: )4\b", r"\g<1>3", block)
    block = re.sub(r"(memory_gb: )37\b", rf"\g<1>{SIZE_GB}", block)
    block = re.sub(r"(size_gb: )(37|35\.2)\b", rf"\g<1>{SIZE_GB}", block)
    block = re.sub(r"(?m)^(\s+[kv]: )q8_0$", r"\g<1>f16", block)
    return block


def server_frontdoor(b: str) -> str:
    b = swap_artifact(b)
    b = setkey(b, "description",
               f"'Root LM: {NEW}. Alias roles share this :8070 process. Role quality NOT measured on this model.'", 4)
    b = setkey(setkey(b, "benchmark_date", "null", 4), "benchmark_score", "null", 4)
    b = setkey(b, "kv_kib_per_token_f16", f"{KVB / 1024:.2f}", 6)
    b = setkey(b, "kv_bytes_per_token", str(KVB), 6)
    b = setkey(b, "kv_bytes_per_token_by_dtype", f"\n        f16: {KVB}", 6)
    b = setkey(b, "chat_template_file", TPL["install_path"], 4)
    size = (PKG / TPL["package_copy"]).stat().st_size
    block = (
        "    chat_template:\n"
        "      provenance: sec_art_4_qwen4_sanitized\n"
        f"      served_template_bytes: {size}\n"
        f"      served_template_sha256_12: {TPL['sha256'][:12]}\n"
        f"      served_template_sha256: {TPL['sha256']}\n"
        f"      upstream_ref: Qwen/Qwen4-35B-A3B\n"
        "      template_diff_reviewed: PENDING operator review (not signed by this package)\n"
        f"      base: {TPL['source']}\n"
    )
    b, n = re.subn(r"(?m)^    chat_template:\n(?:      .*\n|        .*\n)+", lambda _: block, b)
    if n != 1:
        raise SystemExit("frontdoor chat_template block not found")
    b = setkey(b, "recipe_id", "frontdoor-qwen4-35b-a3b-cpu", 6)
    b = setkey(
        b, "measured_on_kernel",
        f"'{CPU['build']} (P3 experimental build, NOT a promoted champion)'", 6,
    )
    return setkey(b, "throughput", str(CPU["mtp_d3_tg_tps"]), 4)


def role_block(b: str) -> str:
    b = swap_artifact(b)
    note = (
        f"'{NEW} on the frontdoor :8070 process (alias roles share it). Quality battery NOT measured "
        f"on this model; throughput is P3 QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1.'"
    )
    b = setkey(b, "description", note, 4)
    for key in ("benchmark_date", "benchmark_score"):
        b = setkey(b, key, "null", 4)
    b = setkey(b, "throughput", str(CPU["mtp_d3_tg_tps"]), 4)
    b = dropkey(b, "attention_layers", 6)
    b = setkey(b, "previous_model", HIST, 6)
    b = re.sub(r"(?m)^(      type_[kv]: )q8_0$", r"\g<1>f16", b)  # P3 measured f16 KV only
    b = dropkey(b, "notes", 4)
    # Every figure under performance was measured on an earlier model: rebuild it.
    perf = (
        "\n      baseline_tps: null\n"
        f"      optimized_tps: {CPU['mtp_d3_tg_tps']}\n"
        f"      optimized_tps_attest: '[P3 {CPU['shape']}; {CPU['mtp_shape']}; "
        f"build {CPU['build']}; {cite('cpu_matrix')}]'\n"
        "      quality_pct: null"
    )
    b, n = re.subn(r"(?m)^    performance:\n(?:      .*\n|\n(?=      ))+", lambda _: f"    performance:{perf}\n", b)
    if n != 1:
        raise SystemExit("role block without exactly one performance section")
    return b


def catalogue_row() -> str:
    shards = "".join(f"        {Path(s['path']).name}: {s['sha256']}\n" for s in T["gguf_shards"])
    return f"""  {KEY}:
    tier: C
    description: '{NEW} (ggml-org, 3 shards, separate MTP drafter; PLE table is IQ4_NL). Deployed by the frontdoor lane once the lineup swap is applied.'
    model:
      name: {NEW}
      path: {SHARD1['path']}
      uploader_class: allowlisted_requantizer
      hf_repo: {T['hf_repo']}
      hf_revision: {T['hf_revision']}
      sha256: {SHARD1['sha256']}
      shard_sha256:
{shards}      quant: Q8_0
      size_gb: {SIZE_GB}
      architecture: {T['arch']}
      mtp_capable: true
      use_chat_api: true
      disable_thinking: true
    artifact_status:
      download: present
      observed_date: 2026-12-08
      file_bytes: {TOTAL_BYTES}
    candidate_roles:
    - frontdoor
    - worker_summarize
    acceleration:
      type: speculative_decoding
      spec_type: draft-mtp
    constraints:
      forbid:
      - production_stack_registration_without_mtp_quality_gate
      reason: No role quality battery has been run on this model.
    drafters:
      mtp:
        spec_type: draft-mtp
        draft_model: {MTP}
        draft_max: 3
        draft_p_min: 0.75
    memory:
      residency: cold
      pinned: false
      cpu_only_candidate: true
      gpu_only_candidate: true
      hybrid_candidate: true
"""


def registry(text: str) -> str:
    text = edit(text, ("server_mode", "frontdoor"), server_frontdoor)
    text = edit(
        text, ("server_mode", "worker"),
        lambda b: setkey(
            setkey(swap_artifact(b), "description",
                   f"'Alias on the frontdoor :8070 {NEW} process; not a distinct server.'", 4),
            "throughput", str(CPU["mtp_d3_tg_tps"]), 4),
    )
    for role in ("frontdoor", "worker_general", "worker_math", "worker_summarize", "toolrunner"):
        text = edit(text, ("roles", role), role_block)

    def row(b: str) -> str:
        tail = re.search(r"(?m)^(?:\S|  #)[\s\S]*\Z", b)  # keep trailing section comments
        return catalogue_row() + (tail.group(0) if tail else "")

    text = edit(text, ("roles", OLD_KEY), row)
    text = sub(text, OLD_KEY, KEY)
    # Everything left is history (kernel-campaign profiles, deletion ledger, previous_model):
    # keep the record, drop paths that would otherwise point a Qwen3.6 measurement at Qwen4.
    text = re.sub(rf"(?m)^ +(?:model_path|path): {re.escape(OLD_PATH)}\n", "", text)
    return text.replace(f"{OLD}.gguf", HIST).replace(OLD, HIST)


# --------------------------------------------------------------------------- small files
def default_template(t: str) -> str:
    t = sub(t, f"    model: {OLD}   # 2026-08-01: was Qwen3.6-35B-A3B-Q8_0 (the NON-MTP GGUF, a different file)\n",
            f"    model: {NEW}\n", 1)
    a = t.index(f"    model: {NEW}\n")
    t = t[:a] + sub(t[a:a + 200], "ram_gb: 37\n", f"ram_gb: {SIZE_GB}\n", 1) + t[a + 200:]
    return sub(t, OLD, NEW, 1)


def topology(t: str) -> str:
    t = sub(t, f"# {OLD} on :8070", f"# {NEW} on :8070", 1)
    t = sub(t, "Self-drafting MTP", "Separate-file MTP drafter", 1)
    t = sub(t, OLD_KEY, KEY, 1)
    return sub(t, f"{OLD} (35.2 GB)", f"{NEW} ({SIZE_GB} GB)", 1)


def launch_manifest(t: str) -> str:
    t = sub(t, "shared Qwen3.6-35B-A3B server", "shared Qwen4-35B-A3B server", 1)
    t = sub(t, "frontdoor's Qwen3.6-35B-A3B-MTP process", "frontdoor's Qwen4-35B-A3B process")
    t = sub(t, OLD_PATH, SHARD1["path"], 1)
    return sub(
        t,
        "now resolves to frontdoor's Qwen3.6-35B-A3B-MTP artifact, whose MTP head is FUSED\n"
        "  # into the same GGUF (mtp_capable: true) rather than living in a separate drafter\n"
        "  # file, so there is no external draft model to name here any more.",
        "now resolves to frontdoor's Qwen4-35B-A3B artifact, whose MTP drafter is the\n"
        f"  # separate {Path(MTP).name}, selected through the registry\n"
        "  # drafters block, so this pool entry still names no draft model.",
        1,
    )


def classifier(t: str) -> str:
    return sub(
        t, f"  1: {OLD_ID}\n",
        f"  # Label 1 renamed in the Qwen4 swap; weights were NOT retrained on Qwen4 outcomes.\n"
        f"  1: {NEW_ID}\n", 1,
    )


def np_ceiling(t: str) -> str:
    a = t.index("  # ── Control arm: A4 bridge.")
    return t[:a] + f"""  # ── Control arm: Qwen4 bridge. P3 measured cells only, MTP off. ──
  # {cite('mi210_d1k_matrix')} (build {D1['build']})
  # {cite('mi210_d32k_matrix')} (build {D32['build']})
  qwen4_35b_a3b_q8_bridge:
    evidence_arm: P3_qwen4_35b_a3b_mi210
    evidence_basis: measured
    model_path: {SHARD1['path']}
    model_bytes: {TOTAL_BYTES}
    model_sha256: {SHARD1['sha256']}
    model_vram_gib: {D1['hbm_gib']['1']}
    kv_bytes_per_token_f16: null  # only an upper bound is known; ceilings rest on measured cells
    per_seq_overhead_gib: null
    compute_reserve_gib: 2.0
    np_throughput_saturation: 8
    measured_aggregate_decode_tok_s:
      "1024": {{"1": {D1['np1_sum']}, "4": {D1['np4_sum']}, "8": {D1['np8_sum']}}}
      "32768": {{"1": {D32['np1_sum']}, "4": {D32['np4_sum']}, "8": {D32['np8_sum']}}}
    budgets:
      - name: solo_resident
        dynamic_budget_gib: {round(64 - D1['hbm_gib']['1'], 1)}
        ceilings: {{"1024": 8, "32768": 1}}
"""


def tenancy(t: str) -> str:
    a, b = span(t, "tenants", "qwen36_35b_a3b_q8_bridge")
    head = t[:a]
    c = head.rfind("  # Sequential control arm for the P3-1 bake-off.")
    if c >= 0:
        head = head[:c]
    old = t[a:b]
    bindings = old[old.index("    role_bindings:"):]
    return head + f"""  # Sequential control arm; bench windows only, never co-resident.
  qwen4_35b_a3b_q8_bridge:
    status: control_arm
    description: >-
      {NEW} on MI210 — control arm for the frontdoor lineup. P3 measured MTP-off
      concurrency only.
    np_policy_tenant: qwen4_35b_a3b_q8_bridge
    model:
      path: {SHARD1['path']}
      bytes: {TOTAL_BYTES}
      sha256: {SHARD1['sha256']}
      sha256_status: attested_by_instrument
    mode:
      mtp: false
      reasoning: false
    co_residency: forbidden
{bindings}""" + t[b:]


def speed_ceilings(t: str) -> str:
    margin = 1.1
    rate = CPU["mtp_d3_tg_tps"]
    entry = f"""  {NEW_ID}:
    display_name: {NEW}
    roofline_tps: {rate}
    roofline_source: 'P3 {CPU['shape']}; {CPU['mtp_shape']}; build {CPU['build']}'
    slots: 4
    slots_source: model_registry.yaml server_mode.frontdoor.slots
    ceiling_tps: {round(rate * 4 * margin, 3)}
    peak_single_slot_tps: {D1['mtp_d2_tg_tps']}
    peak_pp_tps: {D32['np1_pp_tps']}
    ref_prompt_tokens: 1024
    tpot_floor_ms: {round(1000 / (D1['mtp_d2_tg_tps'] * margin), 6)}
    ttft_floor_ms: {round(1000 * 1024 / (D32['np1_pp_tps'] * margin), 6)}
    era: E22-cpu-membw-ddr5-5600-20261129
    source_artifact: {cite('cpu_matrix')};
      {cite('mi210_d1k_summary_and_mtp')};
      {cite('mi210_d32k_matrix')}
    roles:
"""
    pat = re.compile(rf"(?m)^  {re.escape(OLD_ID)}:\n(?:    .*\n|      .*\n)+")
    blocks = list(pat.finditer(t))
    if len(blocks) != 2:
        raise SystemExit(f"speed ceilings: expected 2 blocks, found {len(blocks)}")
    for m in reversed(blocks):
        roles = re.search(r"(?m)^    roles:\n((?:    - .*\n)+)", m.group(0)).group(1)
        t = t[: m.start()] + entry + roles + t[m.end():]
    return t


def public_benchmarks(t: str) -> str:
    entry = f"""  {NEW_ID}:
    display_name: Qwen4-35B-A3B
    roles: [frontdoor, worker_summarize]
    served_precision: Q8_0
    provenance: measured_local
    # No vendor or role-quality scores are claimed. The only P3 quality evidence is
    # PPL 7.5375 / A/A KLD 0 (10,240 tok), which is not a benchmark axis:
    # {cite('mi210_ppl_aa')}
    benchmarks: {{}}

"""
    a, b = span(t, "models", OLD_ID)
    t = t[:a] + entry + t[b:]
    return sub(t, OLD_ID, "the retired MTP-head Qwen3.6 entry", 1)


def composition(t: str) -> str:
    return sub(t, f'"{OLD_ID}"', f'"{NEW_ID}"', 1)


def lrc1(t: str) -> str:
    return sub(t, f'"{OLD_ID}"', f'"{NEW_ID}"', 7)


def admission(t: str) -> str:
    t = sub(t, f"``{OLD}``, MI210 100% VRAM", f"``{NEW}``, MI210 100% VRAM", 1)
    t = sub(t, "``draft_p_min=0.0``; C27-r6 Wave 8 bare receipts)",
            "``draft_p_min=0.0``; P3 Qwen4 bring-up receipts, MTP off)", 1)
    a = t.index("    # 4. frontdoor_mi210_vram:")
    b = t.index("    return {\n        \"architect_critic\"", a)
    h1, h32 = D1["hbm_gib"], D32["hbm_gib"]
    points = []
    for budget, d, hbm, tag in ((1024, D1, h1, "mi210_d1k_matrix"), (32768, D32, h32, "mi210_d32k_matrix")):
        for np_ in (1, 4, 8):
            if budget == 32768 and np_ > 1:
                continue
            total = d[f"np{np_}_sum"]
            points.append(
                f"            SurfacePoint(\n                {budget},\n                {np_},\n"
                f"                {total},\n                {round(total / np_, 6)},\n"
                f"                {hbm[str(np_)]},\n"
                f'                "QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1:{Path(M["p3_receipts"][tag]["path"]).name}",\n'
                f"            ),\n"
            )
    block = f"""    # 4. frontdoor_mi210_vram: {NEW} on MI210 (MoE, np=2 unmeasured -> forbidden)
    # QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1, MTP off, f16 KV, sum_slot tg t/s:
    #   d1k  (build {D1['build']}): np1 {D1['np1_sum']}, np4 {D1['np4_sum']}, np8 {D1['np8_sum']}
    #   d32k (build {D32['build']}): np1 {D32['np1_sum']}, np4 {D32['np4_sum']}, np8 {D32['np8_sum']}
    # d32k np>1 is slower in aggregate than np1, so np_ceiling=1 above 1024.
    # kv_bytes_per_token is an upper bound from the d32k HBM delta; vram/bw budgets are policy values.
    frontdoor_mi210_vram = GpuServingSurface(
        model_id="{NEW}",
        role="frontdoor_mi210_vram",
        port=0,
        is_moe=True,
        kv_bytes_per_token={KVB},
        vram_cap_gib=24.0,
        bw_collapse_budget_gib=1.0,
        np_ceiling_by_budget={{1024: 8, 32768: 1}},
        surface_points=(
{''.join(points)}        ),
        forbidden_nps=(2,),
        cpu_fallback_role="frontdoor",
        aliases=(
            "frontdoor_mi210_vram",
            "{NEW_ID}",
            "{KEY}",
        ),
        draft_p_min=0.0,
        kv_dtype="f16",
    )

"""
    return t[:a] + block + t[b:]


EDITS = {
    "stack_templates/default.yaml": default_template,
    "orchestration/stack_topology.yaml": topology,
    "orchestration/launch_manifest.yaml": launch_manifest,
    "orchestration/model_registry.yaml": registry,
    "orchestration/routing_classifier_manifest.yaml": classifier,
    "orchestration/gpu_shadow_lane_np_ceiling.yaml": np_ceiling,
    "orchestration/gpu_shadow_lane_tenancy.yaml": tenancy,
    "orchestration/autopilot_speed_ceilings.yaml": speed_ceilings,
    "orchestration/public_benchmarks.yaml": public_benchmarks,
    "src/routing/role_model_composition.py": composition,
    "src/routing/lrc1_routing_policy.py": lrc1,
    "src/routing/gpu_concurrency_admission.py": admission,
}


def run(cmd: list[str], cwd: Path) -> str:
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if p.returncode:
        raise SystemExit(f"{cmd}: rc={p.returncode}\n{p.stdout[-3000:]}\n{p.stderr[-5000:]}")
    return p.stdout


PRIORS_SNIPPET = """
import sys, yaml
from pathlib import Path
sys.path.insert(0, '.')
from src.registry.stack_priors import write_stack_priors
mode = yaml.safe_load(Path('orchestration/stack_topology.yaml').read_text())['numa_mode']
write_stack_priors(Path('orchestration/derived/stack_priors.yaml').resolve(),
                   numa_mode=mode, allow_incomplete=True)
"""


def pin_stamps(tree: Path, rel: str, base: str) -> None:
    """Replace volatile compiler stamps so the patch is reproducible."""
    path = tree / rel
    s = re.sub(r"(?m)^compiled_at: .*$", "compiled_at: '2026-12-08T00:00:00Z'", path.read_text())
    original = run(["git", "show", f"HEAD:{rel}"], tree)
    scratch_head = run(["git", "rev-parse", "--short", "HEAD"], tree).strip()
    s = re.sub(rf"(repo_commit: ){scratch_head}[0-9a-f]*", rf"\g<1>{base[:8]}", s)
    research = re.search(r"(?ms)^  research:\n.*?repo_commit: (\w+)", original)
    if research:
        s = re.sub(r"(?ms)(^  research:\n.*?repo_commit: )\w+", rf"\g<1>{research.group(1)}", s)
    path.write_text(s)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--scratch", type=Path, required=True)
    tree = ap.parse_args().scratch.resolve() / "tree"
    if tree.exists():
        shutil.rmtree(tree)
    tree.mkdir(parents=True)
    base, repo = M["orchestrator"]["base_head"], M["orchestrator"]["repo"]
    tar = subprocess.run(
        ["git", "-c", "safe.directory=*", "-C", repo, "archive", base],
        capture_output=True, check=True,
    ).stdout
    subprocess.run(["tar", "-x", "-C", str(tree)], input=tar, check=True)
    git = ["git", "-c", "user.name=pkg", "-c", "user.email=pkg@invalid", "-c", "core.autocrlf=false"]
    run(["git", "init", "-q"], tree)
    run([*git, "add", "-f", *M["orchestrator"]["files"]], tree)
    run([*git, "commit", "-qm", "base"], tree)

    for rel, fn in EDITS.items():
        p = tree / rel
        p.write_bytes(fn(p.read_bytes().decode()).encode())
    py = sys.executable
    run([py, "scripts/registry/compile_descriptors.py", "--allow-incomplete"], tree)
    pin_stamps(tree, GENERATED[0], base)  # before priors, which hash the descriptor bytes
    # The CLI has no NUMA-mode flag and would emit the full-only lineup; use the declared mode.
    run([py, "-c", PRIORS_SNIPPET], tree)
    pin_stamps(tree, GENERATED[1], base)

    files = M["orchestrator"]["files"]
    run([*git, "add", "-f", *files], tree)
    run([*git, "commit", "-qm", "swap"], tree)
    # Swap the revisions rather than `diff -R`, which also swaps the a/ b/ header prefixes.
    for name, revs in (("apply", ("HEAD~1", "HEAD")), ("rollback", ("HEAD", "HEAD~1"))):
        out = subprocess.run(
            ["git", "-c", "core.quotepath=false", "diff", "--no-color", "--no-ext-diff",
             "--full-index", "--src-prefix=a/", "--dst-prefix=b/", *revs, "--", *files],
            cwd=tree, capture_output=True, check=True,
        ).stdout
        (PKG / "patches" / f"{name}_qwen4_lineup_swap.patch").write_bytes(out)
    print(run(["git", "diff", "--stat", "HEAD~1", "HEAD"], tree))


if __name__ == "__main__":
    main()
