#!/bin/bash
set -euo pipefail
D=/mnt/raid0/llm/tmp/v11-native-matrix-packet-20261128/perf20-screen/c22-attribution
cd "$D"
ulimit -c 0
# The seal covers spec.approved.json. Rowflow owns the mutable live spec.json.
/usr/bin/sha256sum --check --status SOURCE.sha256
if [ "${FILLER_SMOKE:-0}" = 1 ]; then
    exec /usr/bin/python3 -I -B "$D/job.py" --selftest
fi
exec /bin/bash /mnt/raid0/llm/tmp/compute-flags/bin/rowflow/filler_run15.sh \
    --id perf20-c22-gpu-attribution-20261129 --class gpu --claim-cpus 184-191 \
    --gpu-quiet exclusive --role bench --min-window 2850 --port 27975 \
    --cmd "/usr/bin/python3 -I -B $D/job.py" \
    --complete-cmd "/usr/bin/python3 -I -B $D/check_complete.py" \
    --stop "$D/STOP" --workdir "$D"
