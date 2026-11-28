#!/bin/bash
set -euo pipefail
# The engine's --cmd uses this wrapper for both keeper smoke and the native direct runner.
# Use fd 19 to avoid the engine's GPU-quiet descriptor at fd 9.
lock=/mnt/raid0/llm/tmp/compute-flags/codexni-mi210-qualification.lock
kfd=/sys/class/kfd/kfd/proc
exec 19>"$lock"
if /usr/bin/flock -n -E 75 19; then
    :
else
    code=$?
    printf 'MI210 qualification lock unavailable (rc=%s)\n' "$code" >&2
    exit "$code"
fi

wait_for_vram_retirement() {
    local attempt file amount busy
    if [[ ! -d "$kfd" || ! -r "$kfd" ]]; then
        printf 'Cannot verify KFD retirement at %s\n' "$kfd" >&2
        return 75
    fi
    shopt -s nullglob
    for (( attempt=0; attempt<50; attempt++ )); do
        busy=0
        for file in "$kfd"/*/vram_*; do
            if read -r amount 2>/dev/null < "$file" && [[ "$amount" =~ ^[0-9]+$ ]] && (( amount > 0 )); then
                busy=1
                break
            fi
        done
        if (( busy == 0 )); then
            return 0
        fi
        /usr/bin/sleep 0.2
    done
    printf 'MI210 KFD VRAM did not retire within 10 s\n' >&2
    return 75
}

wait_for_vram_retirement
code=0
"$@" || code=$?
wait_for_vram_retirement || exit "$?"
exit "$code"
