#!/bin/bash
set -euo pipefail

script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"

exec /usr/bin/python3 -I -B -c '
import hashlib
from pathlib import Path
import sys

path = Path(sys.argv.pop(1))
source = path.read_bytes()
expected = sys.argv.pop(1)
if hashlib.sha256(source).hexdigest() != expected:
    raise SystemExit("REFUSED: reviewed script hash mismatch")
exec(compile(source, str(path), "exec"), {"__file__": str(path), "__name__": "__main__"})
' "$script_dir/ratify_v11_candidate_decisions_20261129.py" \
  49b89b58f0c31b00aa43e7289ec4f127d342346802df7acd56d4e498291f474a "$@"
