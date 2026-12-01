#!/bin/bash
# trash-sweep.sh — permanently remove trash entries older than N days.
#
# Usage: trash-sweep.sh --older-than DAYS|Nh|now [--dry-run]
#   --older-than 24h   hours granularity (trash_reap_tick.sh, operator 2026-11-21); a bare number is days
#   --older-than now   operator force-clear: removes EVERY trash entry, including ones trashed today
#                      (operator 2026-11-05). Always preview with --dry-run first.
# Only ever deletes inside $TRASH_ROOT. Never run on a live path.
set -euo pipefail

TRASH_ROOT="${TRASH_ROOT:-/mnt/raid0/llm/.trash}"
AUDIT_LOG="${SAFETY_AUDIT_LOG:-/workspace/logs/safety_audit.log}"

days=0; dry=0
while [ $# -gt 0 ]; do
    case "$1" in
        --older-than) [ "$#" -ge 2 ] || { echo "--older-than requires a value" >&2; exit 2; }; days="$2"; shift 2 ;;
        --dry-run) dry=1; shift ;;
        *) echo "usage: trash-sweep.sh --older-than DAYS|Nh|now [--dry-run]" >&2; exit 2 ;;
    esac
done

[ -d "$TRASH_ROOT" ] || { echo "trash root missing: $TRASH_ROOT" >&2; exit 1; }
TRASH_ROOT="$(realpath -e -- "$TRASH_ROOT")"
[ "$TRASH_ROOT" != / ] || { echo "refusing filesystem root as trash" >&2; exit 1; }
if [ "$days" = now ]; then
    cutoff=$(( $(date +%s) + 1 ))   # everything trashed up to this second
elif [[ "$days" =~ ^([0-9]+)h$ ]] && [ "${BASH_REMATCH[1]}" -gt 0 ]; then
    cutoff=$(( $(date +%s) - BASH_REMATCH[1] * 3600 ))
else
    [[ "$days" =~ ^[0-9]+$ ]] && [ "$days" -gt 0 ] || { echo "days required (positive integer, 'Nh' hours, or 'now')" >&2; exit 2; }
    cutoff=$(( $(date +%s) - days * 86400 ))
fi
# Age = the TRASH time, read from the YYYYMMDD-HHMMSS prefix guarded_rm.sh gives every entry —
# never the entry's mtime: `mv` preserves mtime, so a month-old scratch dir trashed today would
# otherwise be swept on the next run and the recoverable window would not exist. Files and dirs
# alike (guarded_rm.sh trashes both; a `-type d` filter leaked every trashed file forever).
# An entry without the prefix falls back to its ctime (set by the mv into the trash).
# Materialize the list so traversal errors are not hidden by a pipeline subshell.
entries=$(mktemp)
links=$(mktemp)
trap 'rm -f -- "$entries" "$links"' EXIT
json_escape() {
    local s="$1"
    s="${s//\\/\\\\}"
    s="${s//\"/\\\"}"
    s="${s//$'\n'/\\n}"
    s="${s//$'\r'/\\r}"
    s="${s//$'\t'/\\t}"
    printf '%s' "$s"
}

log_audit_skip() {
    local p_esc owner_esc reason_esc
    p_esc="$(json_escape "$1")"
    owner_esc="$(json_escape "$2")"
    reason_esc="$(json_escape "$3")"
    mkdir -p "$(dirname "$AUDIT_LOG")" 2>/dev/null || true
    printf '{"ts":"%s","session":"safety-guard","level":"WARN","cat":"TRASH_SWEEP_SKIP","msg":"skipped %s owner=%s reason=%s"}\n' \
        "$(date +%Y-%m-%dT%H:%M:%S%z)" "$p_esc" "$owner_esc" "$reason_esc" >> "$AUDIT_LOG" 2>/dev/null || true
}

find -P "$TRASH_ROOT" -mindepth 1 -maxdepth 1 \( -type d -o -type f -o -type l \) -print0 | sort -z > "$entries"
skipped=0
while IFS= read -r -d '' p; do
    if ! ctime="$(stat -c %Z -- "$p" 2>/dev/null)"; then
        printf 'skipped %q owner=%q reason=%q\n' "$p" "unknown" "stat failed"
        if [ "$dry" = 0 ]; then
            log_audit_skip "$p" "unknown" "stat failed"
        fi
        skipped=$((skipped + 1))
        continue
    fi
    name="${p##*/}"
    if [[ "$name" =~ ^([0-9]{8})-([0-9]{2})([0-9]{2})([0-9]{2})- ]]; then
        age="$(date -d "${BASH_REMATCH[1]} ${BASH_REMATCH[2]}:${BASH_REMATCH[3]}:${BASH_REMATCH[4]}" +%s 2>/dev/null || echo "$ctime")"
    else
        age="$ctime"
    fi
    [ "$age" -lt "$cutoff" ] || continue
    owner="$(stat -c '%U (%u)' -- "$p" 2>/dev/null || echo unknown)"
    reason=""
    resolved="$(realpath -m -- "$p")"
    case "$resolved" in "$TRASH_ROOT"/*) ;; *) reason="path resolves outside trash root" ;; esac
    # Recursive chmod and rm must never follow links outside the root. Refuse
    # the whole entry if it contains such a link, including a top-level link.
    # For non-traversable user-owned dirs (e.g. 0444/0000) in non-dry-run mode,
    # chmod u+rX within trash first (GNU chmod -R never follows internal symlinks,
    # and [ ! -L "$p" ] excludes top-level links) before retrying symlink inspection.
    if [ -z "$reason" ]; then
        inspect_ok=0
        if [ ! -L "$p" ] && [ -d "$p" ]; then
            bad_dirs="$(find -P "$p" -type d \( ! -readable -o ! -executable \) -print -quit 2>/dev/null)" || bad_dirs="find-error"
            if [ -n "$bad_dirs" ] && [ "$dry" = 0 ]; then
                chmod -R u+rX -- "$p" 2>/dev/null || true
                bad_dirs="$(find -P "$p" -type d \( ! -readable -o ! -executable \) -print -quit 2>/dev/null)" || bad_dirs="find-error"
            fi
            if [ -z "$bad_dirs" ] && find -P "$p" -type l -print0 > "$links" 2>/dev/null; then
                inspect_ok=1
            fi
        elif find -P "$p" -type l -print0 > "$links" 2>/dev/null; then
            inspect_ok=1
        fi
        if [ "$inspect_ok" = 1 ]; then
            while IFS= read -r -d '' link; do
                if ! readlink -- "$link" >/dev/null 2>&1; then
                    reason="cannot inspect symlink target"
                    break
                fi
                resolved="$(realpath -m -- "$link")"
                case "$resolved" in "$TRASH_ROOT"/*) ;; *) reason="symlink resolves outside trash root"; break ;; esac
            done < "$links"
        else
            reason="cannot inspect entry for symlinks"
        fi
    fi
    if [ -n "$reason" ]; then
        printf 'skipped %q owner=%q reason=%q\n' "$p" "$owner" "$reason"
        if [ "$dry" = 0 ]; then
            log_audit_skip "$p" "$owner" "$reason"
        fi
        skipped=$((skipped + 1))
        continue
    fi
    if [ "$dry" = 1 ]; then
        echo "[dry-run] would remove $p ($(( ( $(date +%s) - age ) / 86400 ))d old)"
    else
        if size_out="$(du -sb -- "$p" 2>/dev/null)"; then
            size="${size_out%%$'\t'*}"
        else
            size="unknown"
        fi
        if ! rm -rf -- "$p" 2>/dev/null; then
            # Never let chmod dereference a command-line symlink.
            if [ ! -L "$p" ]; then
                chmod -R u+rwX -- "$p" 2>/dev/null || true
            fi
            if reason="$(rm -rf -- "$p" 2>&1)"; then
                reason=""
            else
                reason="${reason:-removal failed after chmod retry}"
                reason="${reason//$'\n'/; }"
                printf 'skipped %q owner=%q reason=%q\n' "$p" "$owner" "$reason"
                log_audit_skip "$p" "$owner" "$reason"
                skipped=$((skipped + 1))
                continue
            fi
        fi
        mkdir -p "$(dirname "$AUDIT_LOG")" 2>/dev/null || true
        printf '{"ts":"%s","session":"safety-guard","level":"INFO","cat":"TRASH_SWEEP","msg":"removed %s size=%s"}\n' \
            "$(date +%Y-%m-%dT%H:%M:%S%z)" "$(json_escape "$p")" "$(json_escape "$size")" >> "$AUDIT_LOG"
        echo "removed $p"
    fi
done < "$entries"
echo "skipped entries: $skipped"
