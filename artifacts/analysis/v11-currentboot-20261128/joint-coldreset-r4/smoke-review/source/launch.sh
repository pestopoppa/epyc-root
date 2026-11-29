#!/bin/bash
set -euo pipefail
D=/mnt/raid0/llm/tmp/v11-native-matrix-packet-20261128/joint-quality-r4
cd "$D"
exec /bin/bash /mnt/raid0/llm/tmp/compute-flags/bin/rowflow/filler_run15.sh   --id codexni-q38fn-joint-draft-quality-20261128-r4 --class cpu --claim-cpus 0-95 --role bench   --min-window 3300 --port 28568 --cmd "/bin/bash $D/packet.sh"   --complete-cmd "/usr/bin/python3 -I -B $D/check_complete.py" --stop "$D/STOP" --workdir "$D"
