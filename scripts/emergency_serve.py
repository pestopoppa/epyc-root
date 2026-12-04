#!/usr/bin/env python3
"""Emergency standalone interactive launcher for local production-v11 llama-server models.

Zero orchestrator or third-party dependencies (pure Python 3 stdlib).
Uses the frozen production-consolidated-v11 kernel store:
  - GPU: /mnt/raid0/llm/kernels/production/gpu/llama-server
  - CPU: /mnt/raid0/llm/kernels/production/cpu/llama-server

Usage:
  ./scripts/emergency_serve.py                  # interactive wizard
  ./scripts/emergency_serve.py --list           # list running llama-server processes
  ./scripts/emergency_serve.py --stop           # interactively stop a running server
  ./scripts/emergency_serve.py --dry-run        # wizard that prints command without launching
"""

from __future__ import annotations

import argparse
import contextlib
import datetime as _dt
import json
import math
import os
import shlex
import signal
import socket
import subprocess
import sys
import time
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

PROD_GPU_SERVER = Path("/mnt/raid0/llm/kernels/production/gpu/llama-server")
PROD_CPU_SERVER = Path("/mnt/raid0/llm/kernels/production/cpu/llama-server")
LLVM20_LIBDIR = "/usr/lib/llvm-20/lib"
LOG_DIR = Path("/tmp/emergency-llama-servers")


@dataclass(frozen=True)
class ModelSpec:
    key: str
    name: str
    summary: str
    model_path: str
    recommended_resource: str  # "gpu" | "24t" | "48t" | "96t"
    allowed_resources: tuple[str, ...]
    default_ctx: int
    default_np: int
    default_port: int
    kv_k: str = "q8_0"
    kv_v: str = "q8_0"
    draft_model: str | None = None
    hybrid_draft_model: str | None = None
    mmproj: str | None = None
    spec_flags: tuple[str, ...] = ()
    hybrid_spec_flags: tuple[str, ...] = ()
    extra_gpu_flags: tuple[str, ...] = ()
    extra_cpu_flags: tuple[str, ...] = ()
    extra_hybrid_flags: tuple[str, ...] = ()
    hybrid_kv_k: str | None = None
    hybrid_kv_v: str | None = None
    gpu_env: dict[str, str] = field(default_factory=dict)
    cpu_env: dict[str, str] = field(default_factory=dict)
    hybrid_env: dict[str, str] = field(default_factory=dict)
    est_speed: dict[str, str] = field(default_factory=dict)



# ---------------------------------------------------------------------------
# DS41-VERIFY-0-SPECFIT-AUDIT-1: launcher-side mirror of src/llama-sync-plan.h SpecFit validation.
# Fail-closed: a table must carry a finite > 0 cost for EVERY depth 0..n_max (no truncation).
# ---------------------------------------------------------------------------
DS41_SPECFIT_COSTS = "0:1.000,1:1.634,2:2.917,3:3.622,4:4.327"
DS41_SPECFIT_D0_SUNK = "0.634"


def parse_specfit_costs(text: str) -> dict[int, float]:
    """Parse positional ("1,1.4,...") or depth-keyed ("0:1,1:1.4,4:2.9") cost tables. Raises ValueError."""
    if not text or not text.strip():
        raise ValueError("empty SpecFit cost table")
    keyed = ":" in text
    out: dict[int, float] = {}
    for i, raw in enumerate(text.split(",")):
        item = raw.strip()
        if keyed:
            if ":" not in item:
                raise ValueError(f"mixed positional/keyed entry {item!r}")
            d_s, v_s = item.split(":", 1)
            depth = int(d_s.strip())
        else:
            depth, v_s = i, item
        if depth < 0 or depth > 64:
            raise ValueError(f"depth out of range: {depth}")
        if depth in out:
            raise ValueError(f"duplicate depth {depth}")
        v = float(v_s)
        if not math.isfinite(v) or v <= 0.0:
            raise ValueError(f"cost for d={depth} must be finite and > 0, got {v_s!r}")
        out[depth] = v
    return out


def validate_specfit_costs(costs: dict[int, float], n_max: int, d0_sunk: float = 0.0) -> list[float]:
    """Return dense costs[0..n_max] or raise ValueError (missing/NaN/non-positive/short table)."""
    if n_max <= 0:
        raise ValueError(f"n_max must be > 0, got {n_max}")
    if not math.isfinite(d0_sunk) or d0_sunk < 0.0:
        raise ValueError(f"d0 sunk draft cost must be finite and >= 0, got {d0_sunk}")
    missing = [d for d in range(n_max + 1) if d not in costs]
    if missing:
        raise ValueError(f"SpecFit cost table missing depth(s) {missing} for n_max={n_max}")
    dense = [float(costs[d]) for d in range(n_max + 1)]
    for d, c in enumerate(dense):
        if not math.isfinite(c) or c <= 0.0:
            raise ValueError(f"cost for d={d} must be finite and > 0, got {c}")
    return dense


def specfit_select_depth(probs, n_max: int, n_min: int, costs: list[float],
                         cumulative: bool = True, d0_sunk: float = 0.0) -> int:
    """Python mirror of llama_specfit_select_depth: full d=n_min..K renewal-rate argmax."""
    dense = validate_specfit_costs(dict(enumerate(costs)), n_max, d0_sunk)
    lo = min(max(n_min, 0), n_max)
    best_rate, best_d, exp_toks, surv = -1.0, lo, 1.0, 1.0
    for d in range(n_max + 1):
        if d > 0:
            p = probs[d - 1]
            p = min(max(p, 0.0), 1.0) if math.isfinite(p) else 0.0
            surv = surv * p if cumulative else p
            exp_toks += surv
        if d >= lo:
            rate = exp_toks / (dense[d] + (d0_sunk if d == 0 else 0.0))
            if rate > best_rate:
                best_rate, best_d = rate, d
    return best_d


def spec_draft_n_max(flags: tuple[str, ...]) -> int | None:
    for i, f in enumerate(flags):
        if f == "--spec-draft-n-max" and i + 1 < len(flags):
            return int(flags[i + 1])
    return None


def check_specfit_env(env: dict[str, str], flags: tuple[str, ...]) -> None:
    """Fail closed before launch if SpecFit is on and its table cannot reach --spec-draft-n-max."""
    if env.get("LLAMA_DSPARK_SPECFIT", "0").strip() in ("", "0"):
        return
    n_max = spec_draft_n_max(flags)
    if n_max is None:
        raise ValueError("LLAMA_DSPARK_SPECFIT=1 requires --spec-draft-n-max")
    if "LLAMA_DSPARK_SPECFIT_COSTS" not in env:
        raise ValueError("LLAMA_DSPARK_SPECFIT=1 requires an explicit LLAMA_DSPARK_SPECFIT_COSTS table")
    sunk = float(env.get("LLAMA_DSPARK_SPECFIT_D0_SUNK", "nan"))
    validate_specfit_costs(parse_specfit_costs(env["LLAMA_DSPARK_SPECFIT_COSTS"]), min(n_max, 16), sunk)


# Pinned chat-template date (A/A + parity runs). common/chat.cpp injects date_string ("%d %b %Y") and
# datetime ("%b %d %Y") from the wall clock; --chat-template-kwargs entries override them. NOTE: a
# template that calls strftime_now() directly is NOT pinned by this.
def pinned_chat_template_kwargs(date_iso: str) -> str:
    d = _dt.date.fromisoformat(date_iso)
    if d.isoformat() != date_iso:
        raise ValueError(f"pinned template date must be YYYY-MM-DD, got {date_iso!r}")
    return json.dumps({"date_string": d.strftime("%d %b %Y"), "datetime": d.strftime("%b %d %Y")},
                      sort_keys=True)


MODELS: tuple[ModelSpec, ...] = (
    ModelSpec(
        key="qwen38-27b",
        name="Qwen3.8-27B Q8_0 + DFlash2",
        summary="Best all-around coding/reasoning dense 27B (MI210 + DFlash2)",
        model_path="/mnt/raid0/llm/models/Qwen3.8-27B-Q8_0.gguf",
        draft_model="/mnt/raid0/llm/models/Qwen3.8-27B-DFlash2-Q8_0.gguf",
        recommended_resource="gpu",
        allowed_resources=("gpu", "48t", "96t", "24t"),
        default_ctx=65536,
        default_np=2,
        default_port=8080,
        kv_k="q8_0",
        kv_v="q8_0",
        spec_flags=("--spec-type", "draft-dflash", "--spec-draft-n-max", "7"),
        extra_gpu_flags=("-ngl", "99", "-ngld", "99", "--kv-unified", "-b", "512", "-ub", "512"),
        gpu_env={"LLAMA_KV_HEAD_MAJOR": "1", "GGML_HIP_I8PC": "1"},
        est_speed={"gpu": "~132–175 t/s (DFlash2)", "96t": "~25–35 t/s", "48t": "~18–25 t/s", "24t": "~10–14 t/s"},
    ),
    ModelSpec(
        key="qwen36-35b",
        name="Qwen3.6-35B-A3B Q8_0 + MTP",
        summary="Fastest MoE assistant (embedded MTP self-draft)",
        model_path="/mnt/raid0/llm/models/Qwen3.6-35B-A3B-MTP-Q8_0.gguf",
        recommended_resource="gpu",
        allowed_resources=("gpu", "96t", "48t", "24t"),
        default_ctx=65536,
        default_np=2,
        default_port=8080,
        kv_k="q8_0",
        kv_v="q8_0",
        spec_flags=("--spec-type", "draft-mtp", "--spec-draft-n-max", "4", "--spec-draft-p-min", "0.75"),
        extra_gpu_flags=("-ngl", "99", "--kv-unified", "-b", "2048", "-ub", "2048"),
        est_speed={"gpu": "~151 t/s (np=1) / 340 sum (np=4)", "96t": "~88 t/s", "48t": "~75 t/s", "24t": "~35 t/s"},
    ),
    ModelSpec(
        key="qwen38-flash-next",
        name="Qwen3.8-Flash-Next 125B (UD-IQ4_XS) + MTP",
        summary="Heavyweight 125B architect/planner (96T CPU or MI210+16T Hybrid)",
        model_path="/mnt/raid0/llm/models/unsloth/Qwen3.8-Flash-Next-GGUF/UD-IQ4_XS/Qwen3.8-Flash-Next-UD-IQ4_XS-00001-of-00003.gguf",
        draft_model="/mnt/raid0/llm/models/unsloth/Qwen3.8-Flash-Next-GGUF/MTP/mtp-Qwen3.8-Flash-Next-shared-Q8_0.gguf",
        hybrid_draft_model="/mnt/raid0/llm/models/unsloth/Qwen3.8-Flash-Next-GGUF/MTP/mtp-Qwen3.8-Flash-Next-shared-Q8_0.gguf",
        recommended_resource="96t",
        allowed_resources=("96t", "hybrid", "48t", "24t"),
        default_ctx=65536,
        default_np=1,
        default_port=8080,
        kv_k="f16",
        kv_v="f16",
        hybrid_kv_k="q8_0",
        hybrid_kv_v="q8_0",
        spec_flags=("--spec-type", "draft-mtp", "--spec-draft-n-max", "5", "--spec-draft-p-min", "0.0"),
        hybrid_spec_flags=("--spec-type", "draft-mtp", "--spec-draft-n-max", "3"),
        extra_cpu_flags=("-b", "2048", "-ub", "1024"),
        extra_hybrid_flags=("-ngl", "99", "-ncmoe", "10", "-t", "16", "-tb", "16", "-b", "2048", "-ub", "2048", "--kv-unified"),
        cpu_env={"GGML_FA_SPLIT_KV": "0"},
        hybrid_env={"GGML_IQK": "1", "GGML_NOHUGEPAGE_PROCESS": "1"},
        est_speed={"96t": "~60–71 t/s (MTP D5)", "hybrid": "~59–63 t/s, ~950 pp (MI210+16T)", "48t": "~51–55 t/s (MTP D4)", "24t": "~28–32 t/s"},
    ),
    ModelSpec(
        key="qwen3-vl-30b",
        name="Qwen3-VL-30B-A3B Q4_K_M (Vision + Text)",
        summary="Multimodal vision + fast text MoE (includes mmproj)",
        model_path="/mnt/raid0/llm/models/lmstudio-community/Qwen3-VL-30B-A3B-Instruct-GGUF/Qwen3-VL-30B-A3B-Instruct-Q4_K_M.gguf",
        mmproj="/mnt/raid0/llm/models/lmstudio-community/Qwen3-VL-30B-A3B-Instruct-GGUF/mmproj-Qwen3-VL-30B-A3B-Instruct-F16.gguf",
        recommended_resource="gpu",
        allowed_resources=("gpu", "48t", "96t", "24t"),
        default_ctx=32768,
        default_np=1,
        default_port=8080,
        kv_k="q8_0",
        kv_v="q8_0",
        extra_gpu_flags=("-ngl", "99", "--kv-unified"),
        est_speed={"gpu": "~122 t/s", "96t": "~95 t/s", "48t": "~79 t/s", "24t": "~45 t/s"},
    ),
    ModelSpec(
        key="inkling2-mini",
        name="Inkling-2-Mini NVFP4 + DSpark",
        summary="Compact fast looped MoE with DSpark drafter",
        model_path="/mnt/raid0/llm/models/ggml-org/Inkling-2-Mini-GGUF/Inkling-2-Mini-NVFP4.gguf",
        draft_model="/mnt/raid0/llm/models/alesha-pro/Inkling-2-Mini-GSQ-RCO-Uncensored-GGUF/dspark-Inkling-2-Mini-Q8_0.gguf",
        recommended_resource="gpu",
        allowed_resources=("gpu", "48t", "96t", "24t"),
        default_ctx=32768,
        default_np=1,
        default_port=8080,
        kv_k="f16",
        kv_v="f16",
        spec_flags=("--spec-type", "draft-dspark", "--spec-draft-n-max", "3"),
        extra_gpu_flags=("-ngl", "99", "-ngld", "99", "--kv-unified"),
        est_speed={"gpu": "~101 t/s (np=1)", "96t": "~50 t/s", "48t": "~44 t/s", "24t": "~25 t/s"},
    ),
    ModelSpec(
        key="deepseek-v41-flash",
        name="DeepSeek-V4.1-Flash 460B (MXFP4)",
        summary="Frontier 460B MoE (96T CPU or MI210+16T Hybrid w/ DSpark+SpecFit)",
        model_path="/mnt/raid0/llm/models/antirez/deepseek-v4.1-flash-gguf/DeepSeek-V4.1-Flash-1017-MXFP4-experts-00001-of-00009.gguf",
        hybrid_draft_model="/mnt/raid0/llm/models/deepseek-ai/DeepSeek-V4.1-Flash-1017-DSpark.gguf",
        recommended_resource="96t",
        allowed_resources=("96t", "hybrid", "48t"),
        default_ctx=32768,
        default_np=1,
        default_port=8080,
        kv_k="q8_0",
        kv_v="q8_0",
        hybrid_spec_flags=("--spec-type", "draft-dspark", "--spec-draft-n-max", "4"),
        extra_hybrid_flags=("-ngl", "99", "-ngld", "99", "-ncmoe", "37", "-t", "16", "-tb", "16", "--kv-unified"),
        cpu_env={"GGML_IQK_MXFP4": "1", "GGML_IQK_MXFP4_NY1_ROWS": "1", "LLAMA_DSV41_ZERO_CONCAT": "1"},
        hybrid_env={
            "GGML_IQK": "1",
            "GGML_IQK_MXFP4": "1",
            "LLAMA_DSPARK_SPECFIT": "1",
            # DS41-VERIFY-0-SPECFIT-AUDIT-1: depth-keyed. Measured d=0/1/2/4 = 261.8/427.8/763.4/1132.6 ms;
            # the old positional "1.000,1.634,2.917,4.327" read 4.327 as d=3 and made d=4 unreachable.
            # d=3 is NOT measured: linear interpolation of d=2/d=4 (re-measure before trusting d=3 choices).
            "LLAMA_DSPARK_SPECFIT_COSTS": DS41_SPECFIT_COSTS,
            # d=0 sunk DSpark draft latency, explicit: upper bound c1-c0 (draft already ran at selection).
            "LLAMA_DSPARK_SPECFIT_D0_SUNK": DS41_SPECFIT_D0_SUNK,
            "LLAMA_DSPARK_SPECFIT_CUM": "1",
        },
        est_speed={"96t": "~16.3 t/s (pp 120)", "hybrid": "~11.9 t/s np=1 / ~49.5 sum np=4 (DSpark+SpecFit)", "48t": "~15.6 t/s (pp 85)"},
    ),
)

RESOURCES = {
    "gpu": {"label": "GPU    — AMD Instinct MI210 (64 GiB HBM2e)", "threads": None, "numa": []},
    "hybrid": {"label": "HYBRID — MI210 GPU + CPU MoE Offload (-ncmoe)", "threads": 16, "numa": ["numactl", "--interleave=all"]},
    "24t": {"label": "24T    — CPU Quarter (Node 1, cores 24-47)", "threads": 24, "numa": ["numactl", "--cpunodebind=1", "--membind=1"]},
    "48t": {"label": "48T    — CPU Half    (Nodes 2,3, cores 48-95)", "threads": 48, "numa": ["numactl", "--cpunodebind=2,3", "--interleave=2,3"]},
    "96t": {"label": "96T    — CPU Full    (All 4 NUMA nodes, cores 0-95)", "threads": 96, "numa": ["numactl", "--interleave=all"]},
}


def port_in_use(port: int, host: str = "127.0.0.1") -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.25)
        return s.connect_ex((host, port)) == 0


def next_free_port(start: int = 8080) -> int:
    for p in range(start, start + 100):
        if not port_in_use(p):
            return p
    return start


def running_llama_servers() -> list[tuple[int, str]]:
    out = subprocess.run(["ps", "-eo", "pid,comm,args"], capture_output=True, text=True, check=False).stdout
    found = []
    for line in out.splitlines():
        parts = line.strip().split(None, 2)
        if len(parts) == 3 and parts[0].isdigit() and parts[1] == "llama-server":
            found.append((int(parts[0]), parts[2]))
    return found


def prompt_choice(title: str, options: list[tuple[str, str]], default_idx: int = 0) -> str:
    print(f"\n{title}")
    for i, (_, label) in enumerate(options, 1):
        mark = " *" if (i - 1) == default_idx else "  "
        print(f" {mark} [{i}] {label}")
    while True:
        raw = input(f"Select [1-{len(options)}] (Enter = {default_idx + 1}): ").strip()
        if not raw:
            return options[default_idx][0]
        if raw.isdigit() and 1 <= int(raw) <= len(options):
            return options[int(raw) - 1][0]
        print("  Invalid choice, try again.")


def prompt_int(label: str, default: int, min_val: int = 1) -> int:
    while True:
        raw = input(f"{label} (Enter = {default}): ").strip()
        if not raw:
            return default
        if raw.isdigit() and int(raw) >= min_val:
            return int(raw)
        print(f"  Enter an integer >= {min_val}.")


def build_command_and_env(
    spec: ModelSpec, resource: str, host: str, port: int, ctx: int, np_slots: int,
    pin_template_date: str | None = None,
) -> tuple[list[str], dict[str, str]]:
    is_gpu = resource == "gpu"
    is_hybrid = resource == "hybrid"
    binary = PROD_GPU_SERVER if (is_gpu or is_hybrid) else PROD_CPU_SERVER
    if not binary.is_file():
        raise FileNotFoundError(f"Production binary missing: {binary}")
    if not Path(spec.model_path).is_file():
        raise FileNotFoundError(f"Model GGUF missing on disk: {spec.model_path}")

    cmd: list[str] = []
    if not is_gpu:
        cmd.extend(RESOURCES[resource]["numa"])

    kv_k = spec.hybrid_kv_k if (is_hybrid and spec.hybrid_kv_k) else spec.kv_k
    kv_v = spec.hybrid_kv_v if (is_hybrid and spec.hybrid_kv_v) else spec.kv_v
    cmd.extend([
        str(binary),
        "-m", spec.model_path,
        "-fa", "on",
        "--no-mmap",
        "-ctk", kv_k,
        "-ctv", kv_v,
        "-c", str(ctx),
        "-np", str(np_slots),
        "--host", host,
        "--port", str(port),
    ])

    draft = spec.hybrid_draft_model if is_hybrid else spec.draft_model
    if draft and Path(draft).is_file():
        cmd.extend(["-md", draft])
    if spec.mmproj and Path(spec.mmproj).is_file():
        cmd.extend(["--mmproj", spec.mmproj])

    spec_flags = spec.hybrid_spec_flags if (is_hybrid and spec.hybrid_spec_flags) else spec.spec_flags
    if spec_flags:
        cmd.extend(spec_flags)
    if pin_template_date:
        cmd.extend(["--chat-template-kwargs", pinned_chat_template_kwargs(pin_template_date)])

    if is_gpu:
        cmd.extend(spec.extra_gpu_flags)
    elif is_hybrid:
        cmd.extend(spec.extra_hybrid_flags)
    else:
        threads = RESOURCES[resource]["threads"]
        cmd.extend(["-t", str(threads), "-tb", str(threads)])
        cmd.extend(spec.extra_cpu_flags)

    # Clean environment: never inherit poisoned ambient LD_LIBRARY_PATH or LLAMA_ARG_*
    env = {
        k: v for k, v in os.environ.items()
        if k != "LD_LIBRARY_PATH" and not k.startswith("LLAMA_ARG_")
    }
    if is_gpu:
        env.update(spec.gpu_env)
    elif is_hybrid:
        if Path(LLVM20_LIBDIR).is_dir():
            env["LD_LIBRARY_PATH"] = LLVM20_LIBDIR
        env.update({
            "OMP_PROC_BIND": "spread",
            "OMP_PLACES": "cores",
            "OMP_WAIT_POLICY": "active",
            "OMP_DYNAMIC": "false",
            "KMP_BLOCKTIME": "10",
            "GGML_IQK": "1",
        })
        env.update(spec.hybrid_env)
        check_specfit_env(env, spec_flags)
        if np_slots > 1 and "--spec-type" in cmd and "draft-dspark" in cmd:
            env["LLAMA_DSPARK_ALLOW_MULTI_SLOT"] = "1"
    else:
        if Path(LLVM20_LIBDIR).is_dir():
            env["LD_LIBRARY_PATH"] = LLVM20_LIBDIR
        env.update({
            "HIP_VISIBLE_DEVICES": "-1",
            "OMP_PROC_BIND": "spread",
            "OMP_PLACES": "cores",
            "OMP_WAIT_POLICY": "active",
            "OMP_DYNAMIC": "false",
            "KMP_BLOCKTIME": "10",
            "GGML_IQK": "1",
            "GGML_NOHUGEPAGE_PROCESS": "1",
        })
        env.update(spec.cpu_env)

    return cmd, env


def cmd_list() -> int:
    procs = running_llama_servers()
    if not procs:
        print("No running llama-server processes.")
        return 0
    print(f"Running llama-server processes ({len(procs)}):")
    for pid, args in procs:
        print(f"  PID {pid}: {args[:140]}")
    return 0


def cmd_stop() -> int:
    procs = running_llama_servers()
    if not procs:
        print("No running llama-server processes to stop.")
        return 0
    opts = [(str(pid), f"PID {pid}: {args[:100]}") for pid, args in procs]
    opts.append(("all", "Stop ALL running llama-server processes"))
    choice = prompt_choice("Which server would you like to stop?", opts, default_idx=0)
    targets = [p for p, _ in procs] if choice == "all" else [int(choice)]
    for pid in targets:
        try:
            os.kill(pid, signal.SIGTERM)
            print(f"Sent SIGTERM to PID {pid}")
        except ProcessLookupError:
            print(f"PID {pid} already exited")
    return 0


def wait_for_health(host: str, port: int, proc: subprocess.Popen, log_path: Path, timeout_s: int = 180) -> bool:
    check_host = "127.0.0.1" if host in ("0.0.0.0", "::") else host
    url = f"http://{check_host}:{port}/health"
    t0 = time.monotonic()
    while time.monotonic() - t0 < timeout_s:
        if proc.poll() is not None:
            print(f"\nERROR: llama-server exited early (rc={proc.returncode}). Tail of {log_path}:")
            try:
                lines = log_path.read_text(errors="replace").splitlines()[-25:]
                print("\n".join("  " + l for l in lines))
            except OSError as exc:
                print(f"  (could not read log: {exc})")
            return False
        # not up yet: refused/reset/timeout/bad status
        with contextlib.suppress(OSError, ValueError), urllib.request.urlopen(url, timeout=2) as r:
            if b'"ok"' in r.read():
                return True
        time.sleep(1)
    print(f"\nTimed out waiting for {url} after {timeout_s}s (still loading? check {log_path}).")
    return False


def cmd_man() -> int:
    print(
        """EMERGENCY LOCAL MODEL LAUNCHER — MANUAL (production-consolidated-v11)
========================================================================

SYNOPSIS
  emergency_serve.py [OPTIONS]

DESCRIPTION
  Standalone, zero-dependency interactive launcher for local max-performance
  llama-server instances using the frozen production-consolidated-v11 kernel
  store (/mnt/raid0/llm/kernels/production/{gpu,cpu}/llama-server).

OPTIONS
  (no flags)   Interactive foreground wizard (Ctrl+C stops the server cleanly)
  --bg         Leave the server running in the background once /health is OK
  --dry-run    Run the wizard and print the exact env + command without starting
  --list       List currently running llama-server processes
  --stop       Interactively stop one or all running llama-server processes
  --man        Print this full manual and exit
  -h, --help   Print short CLI usage

COMPUTE RESOURCES
  GPU          AMD Instinct MI210 (64 GiB HBM2e, ROCm 6.2)
  HYBRID       MI210 GPU + CPU MoE offload (-ncmoe 10 on Q38FN, -ncmoe 37 on DS41)
  24T          CPU Quarter (NUMA Node 1, cores 24-47, --membind=1)
  48T          CPU Half    (NUMA Nodes 2,3, cores 48-95, --interleave=2,3)
  96T          CPU Full    (All 4 NUMA nodes, cores 0-95, --interleave=all)

MODELS & MAX-PERFORMANCE RECIPES"""
    )
    for i, m in enumerate(MODELS, 1):
        rec = m.recommended_resource.upper()
        spd = m.est_speed.get(m.recommended_resource, "")
        modes = ", ".join(r.upper() for r in m.allowed_resources)
        print(f"  [{i}] {m.name}")
        print(f"      Recommended: {rec} ({spd})  |  Supported: {modes}")
        print(f"      Default: -c {m.default_ctx} -np {m.default_np} --port {m.default_port}")
    print(
        """
ENVIRONMENT & SAFETY GUARANTEES
  - Unsets ambient LD_LIBRARY_PATH and LLAMA_ARG_* before launch.
  - CPU & HYBRID automatically prepend /usr/lib/llvm-20/lib (LLVM-20 libomp),
    set GGML_IQK=1, canonical OMP flags, and GGML_NOHUGEPAGE_PROCESS=1 (CPU).
  - GPU omits GGML_NOHUGEPAGE_PROCESS (R23-58); Qwen3.8-27B enables
    LLAMA_KV_HEAD_MAJOR=1 + GGML_HIP_I8PC=1.
  - DS41 HYBRID enables LLAMA_DSPARK_SPECFIT=1 (and LLAMA_DSPARK_ALLOW_MULTI_SLOT=1
    automatically when -np > 1).
  - Logs are written to /tmp/emergency-llama-servers/<model>-<resource>-<port>.log.

EXAMPLES
  # Quick interactive foreground launch (press Enter to accept recommended defaults):
  /mnt/raid0/llm/epyc-root/scripts/emergency_serve.py

  # Launch in background, then check or stop later:
  /mnt/raid0/llm/epyc-root/scripts/emergency_serve.py --bg
  /mnt/raid0/llm/epyc-root/scripts/emergency_serve.py --list
  /mnt/raid0/llm/epyc-root/scripts/emergency_serve.py --stop
"""
    )
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Emergency standalone v11 llama-server launcher")
    ap.add_argument("--list", action="store_true", help="List running llama-server processes")
    ap.add_argument("--stop", action="store_true", help="Interactively stop a running llama-server")
    ap.add_argument("--dry-run", action="store_true", help="Print the exact launch command without starting")
    ap.add_argument("--bg", action="store_true", help="Leave server running in background after /health is OK")
    ap.add_argument("--pin-template-date", metavar="YYYY-MM-DD", default=None,
                    help="Pin chat-template date_string/datetime (A/A and parity runs)")
    ap.add_argument("--man", action="store_true", help="Print full manual (flags, models, recipes, examples)")
    args = ap.parse_args()

    if args.man:
        return cmd_man()
    if args.list:
        return cmd_list()
    if args.stop:
        return cmd_stop()

    print("=" * 72)
    print("  EMERGENCY LOCAL MODEL LAUNCHER  (production-consolidated-v11)")
    print("=" * 72)

    existing = running_llama_servers()
    if existing:
        print(f"\nNote: {len(existing)} llama-server process(es) currently running:")
        for pid, pargs in existing:
            print(f"  PID {pid}: {pargs[:100]}")

    # 1. Choose model
    model_opts = []
    for m in MODELS:
        exists = Path(m.model_path).is_file()
        tag = f"[rec: {m.recommended_resource.upper()}, {m.est_speed.get(m.recommended_resource, '')}]"
        status = "" if exists else " [MISSING ON DISK]"
        model_opts.append((m.key, f"{m.name} {tag}{status}\n        {m.summary}"))
    chosen_key = prompt_choice("1. Choose a model to launch:", model_opts, default_idx=0)
    spec = next(m for m in MODELS if m.key == chosen_key)

    # 2. Choose compute resource (recommended first & default)
    ordered_res = [spec.recommended_resource] + [r for r in spec.allowed_resources if r != spec.recommended_resource]
    res_opts = []
    for r in ordered_res:
        rec = " (RECOMMENDED)" if r == spec.recommended_resource else ""
        spd = spec.est_speed.get(r, "")
        spd_txt = f"  [{spd}]" if spd else ""
        res_opts.append((r, f"{RESOURCES[r]['label']}{rec}{spd_txt}"))
    resource = prompt_choice(f"2. Choose compute resource for {spec.name}:", res_opts, default_idx=0)

    # 3. Port, host, ctx, concurrency
    suggested_port = next_free_port(spec.default_port)
    port = prompt_int("3. Port", suggested_port, min_val=1024)
    if port_in_use(port):
        print(f"  WARNING: Port {port} appears to be in use!")
    host_raw = input("4. Bind host (Enter = 127.0.0.1, or 0.0.0.0 for LAN): ").strip()
    host = host_raw or "127.0.0.1"
    ctx = prompt_int("5. Context size (-c)", spec.default_ctx, min_val=2048)
    np_slots = prompt_int("6. Parallel slots (-np)", spec.default_np, min_val=1)

    cmd, env = build_command_and_env(spec, resource, host, port, ctx, np_slots, args.pin_template_date)
    env_preview = {k: v for k, v in env.items() if k.startswith(("GGML_", "LLAMA_", "HIP_", "OMP_", "KMP_")) or k == "LD_LIBRARY_PATH"}

    print("\n--- Launch Plan ---")
    print("Env:")
    for k in sorted(env_preview):
        print(f"  {k}={env_preview[k]}")
    print("Command:")
    print("  " + " ".join(shlex.quote(x) for x in cmd))

    if args.dry_run:
        return 0

    confirm = input("\nLaunch now? [Y/n]: ").strip().lower()
    if confirm in ("n", "no"):
        print("Cancelled.")
        return 0

    LOG_DIR.mkdir(parents=True, exist_ok=True)
    log_path = LOG_DIR / f"{spec.key}-{resource}-{port}.log"
    print(f"\nStarting {spec.name} on {resource.upper()} (log: {log_path}) ...")

    log_f = open(log_path, "w")  # noqa: SIM115 -- handed to Popen, closed on every exit path below
    proc = subprocess.Popen(cmd, env=env, stdout=log_f, stderr=subprocess.STDOUT, start_new_session=args.bg)

    if not wait_for_health(host, port, proc, log_path):
        log_f.close()
        return 1

    base_url = f"http://{'127.0.0.1' if host == '0.0.0.0' else host}:{port}"
    print("\n" + "=" * 72)
    print(f"  READY: {spec.name} ({resource.upper()})  PID={proc.pid}")
    print(f"  OpenAI API:  {base_url}/v1")
    print(f"  Web UI:      {base_url}/")
    print(f"  Log file:    {log_path}")
    print("=" * 72)
    print("Quick test:")
    print(
        f'  curl -s {base_url}/v1/chat/completions -H "Content-Type: application/json" '
        f'-d \'{{"model":"{spec.key}","messages":[{{"role":"user","content":"Hello!"}}]}}\''
    )

    if args.bg:
        print(f"\nRunning in background (PID {proc.pid}). Stop later with: {sys.argv[0]} --stop")
        log_f.close()
        return 0

    print("\nRunning in foreground — press Ctrl+C to stop cleanly.")
    try:
        proc.wait()
    except KeyboardInterrupt:
        print(f"\nStopping PID {proc.pid}...")
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
        print("Stopped.")
    finally:
        log_f.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
