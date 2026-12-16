#!/bin/bash
set -euo pipefail
# SearxNG standalone launcher.
#
# Imports the canonical service definition from stack_manifest.py
# (DOCKER_SERVICES list) and calls start_docker_container() from stack_docker.py
# to bring up just SearxNG — not the full LLM stack.
#
# Usage: bash scripts/search/searxng_up.sh
#
# Exit codes:
#   0 — container running and health check passed
#   1 — docker not available
#   2 — container failed to start
#   3 — config import failed (orchestrator scripts/server path issue)

ORCHESTRATOR_REPO="${ORCHESTRATOR_REPO:-/mnt/raid0/llm/epyc-orchestrator}"

if ! command -v docker >/dev/null 2>&1; then
  echo "ERROR: docker not found in PATH. Install docker or run on the production EPYC host." >&2
  exit 1
fi

if [[ ! -f "${ORCHESTRATOR_REPO}/scripts/server/stack_docker.py" ]]; then
  echo "ERROR: stack_docker.py not found at ${ORCHESTRATOR_REPO}/scripts/server. Set ORCHESTRATOR_REPO env." >&2
  exit 3
fi

PYTHON="${ORCHESTRATOR_REPO}/.venv/bin/python"
if [[ ! -x "$PYTHON" ]]; then
  PYTHON="/mnt/raid0/llm/views/epyc-orchestrator-main/.venv/bin/python"
fi
if [[ ! -x "$PYTHON" ]]; then
  PYTHON=python3
fi

cd "$ORCHESTRATOR_REPO"
"$PYTHON" - <<'PYEOF'
"""Bring up only the searxng service from DOCKER_SERVICES."""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd() / "scripts" / "server"))

from stack_manifest import DOCKER_SERVICES  # type: ignore[import-not-found]
from stack_docker import (  # type: ignore[import-not-found]
    docker_container_running,
    start_docker_container,
)

target = next((dict(s) for s in DOCKER_SERVICES if s["name"] == "searxng"), None)
if target is None:
    print("ERROR: searxng not in DOCKER_SERVICES", file=sys.stderr)
    sys.exit(2)

if docker_container_running("searxng"):
    print(f"  searxng already running on port {target['port']}")
    sys.exit(0)

# Ensure image is pulled before start_docker_container (avoids 30s docker run timeout on cold pull)
img = target["image"]
if subprocess.run(["docker", "image", "inspect", img], capture_output=True).returncode != 0:
    print(f"  Pulling {img}...")
    subprocess.run(["docker", "pull", img], check=True)

info = start_docker_container(target)
if info is None:
    print("ERROR: start_docker_container returned None", file=sys.stderr)
    sys.exit(2)

print(f"  searxng up on port {info.port} (container managed by docker)")
sys.exit(0)
PYEOF
