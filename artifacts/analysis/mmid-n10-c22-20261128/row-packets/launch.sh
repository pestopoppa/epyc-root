#!/bin/bash
set -euo pipefail
D=/mnt/raid0/llm/tmp/codexni-mmid-n10-exact-20261128
cd "$D"
ulimit -c 0
/usr/bin/sha256sum --check --status SOURCE.sha256
export OMP_NUM_THREADS=8
exec /bin/bash /mnt/raid0/llm/tmp/compute-flags/bin/rowflow/filler_run15.sh \
  --id codexni-mmid-n10-exact-20261128 --class gpu --claim-cpus 184-191 --role bench --min-window 640 \
  --cmd "/bin/bash $D/mi210_job_lock.sh /workspace/repos/epyc-inference-research/.venv/bin/python -I -B $D/calibrate.py" \
  --complete-cmd "/usr/bin/python3 -I -B $D/check_complete.py" --stop "$D/STOP" --workdir "$D"
