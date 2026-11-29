#!/bin/bash
set -euo pipefail
cd "$(/usr/bin/dirname "$0")"
/usr/bin/sha256sum --check --status SOURCE.sha256
ulimit -c 0
exec /usr/bin/python3 -I -B job.py
