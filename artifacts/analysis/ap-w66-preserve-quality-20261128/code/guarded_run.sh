#!/bin/bash
set -euo pipefail
umask 077
D=/mnt/raid0/llm/tmp/ap-w66-preserve-quality-20261128
cd "$D"
ulimit -c 0
/usr/bin/sha256sum --check --status SOURCE.sha256
exec 19>/mnt/raid0/llm/tmp/compute-flags/codexni-mi210-qualification.lock
/usr/bin/flock --nonblock --conflict-exit-code 75 19 || exit $?
exec /usr/bin/taskset -c 88-95 /usr/bin/python3 -I -B "$D/job.py" "$@"
