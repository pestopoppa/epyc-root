#!/usr/bin/env bash
# CH-28d path-independent champion fold store builder ($ORIGIN + prefix-map).
# Never touches frozen production-consolidated-* builds.
# Usage:
#   build_store.sh [--dry-run] [--src <dir>] [--out <dir>] [--cpuset <list>] [--jobs <N>] gpu|cpu
set -euo pipefail

DRY_RUN=0
SRC=""
OUT=""
CPUSET="${BUILD_STORE_CPUSET:-16-23}"
JOBS="${BUILD_STORE_JOBS:-8}"
MODE=""

while [[ $# -gt 0 ]]; do
    case "$1" in
        --dry-run) DRY_RUN=1; shift ;;
        --src) SRC="$2"; shift 2 ;;
        --out) OUT="$2"; shift 2 ;;
        --cpuset) CPUSET="$2"; shift 2 ;;
        --jobs) JOBS="$2"; shift 2 ;;
        gpu|cpu) MODE="$1"; shift ;;
        *) echo "usage: $0 [--dry-run] [--src <dir>] [--out <dir>] [--cpuset <list>] [--jobs <N>] gpu|cpu" >&2; exit 2 ;;
    esac
done

[[ -n "$MODE" ]] || { echo "FAIL: mode gpu|cpu required" >&2; exit 2; }
[[ -n "$SRC" ]] || { echo "FAIL: --src <clean-worktree> required" >&2; exit 2; }

if [[ "$DRY_RUN" -eq 0 ]]; then
    SHA=$(git -C "$SRC" rev-parse --short=9 HEAD)
    [[ -z "$(git -C "$SRC" status --porcelain)" ]] || { echo "FAIL: $SRC dirty" >&2; exit 1; }
else
    SHA=$(git -C "$SRC" rev-parse --short=9 HEAD 2>/dev/null || echo "000000000")
fi

DATE_STAMP=$(date -u +%Y%m%d)
B="${OUT:-/mnt/raid0/llm/kernels/builds/${MODE}-${DATE_STAMP}-${SHA}}"
if [[ "$DRY_RUN" -eq 0 && -e "$B" ]]; then
    echo "FAIL: $B exists (never overwrite frozen or existing store build)" >&2
    exit 1
fi

# CH-28d path-independent prefix maps (C/C++/HIP) + SOURCE_DATE_EPOCH
PREFIX_FLAGS="-ffile-prefix-map=${SRC}=/src -ffile-prefix-map=${B}=/build -fdebug-prefix-map=${SRC}=/src -fdebug-prefix-map=${B}=/build -fmacro-prefix-map=${SRC}=/src -fmacro-prefix-map=${B}=/build"
export SOURCE_DATE_EPOCH="${SOURCE_DATE_EPOCH:-$(git -C "$SRC" log -1 --format=%ct 2>/dev/null || echo 1700000000)}"

RUN=(nice -n 19 ionice -c3 taskset -c "$CPUSET")
COMMON_CMAKE=(
    -S "$SRC" -B "$B"
    -DCMAKE_BUILD_TYPE=Release
    -DCMAKE_BUILD_RPATH_USE_ORIGIN=ON
    -DCMAKE_BUILD_WITH_INSTALL_RPATH=ON
    "-DCMAKE_C_FLAGS=${PREFIX_FLAGS}"
    "-DCMAKE_CXX_FLAGS=${PREFIX_FLAGS}"
)

case "$MODE" in
    gpu)
        CMAKE_CMD=(
            "${RUN[@]}" cmake "${COMMON_CMAKE[@]}"
            -DGGML_HIP=ON -DAMDGPU_TARGETS=gfx90a
            -DGGML_HIP_ROCWMMA_FATTN=ON -DGGML_NATIVE=ON
            "-DCMAKE_HIP_FLAGS=${PREFIX_FLAGS}"
            '-DCMAKE_INSTALL_RPATH=$ORIGIN;/opt/rocm/lib'
        )
        ;;
    cpu)
        CMAKE_CMD=(
            "${RUN[@]}" cmake "${COMMON_CMAKE[@]}"
            -DGGML_HIP=OFF -DGGML_NATIVE=ON -DGGML_OPENMP=ON
            -DCMAKE_C_COMPILER=/usr/bin/gcc-15 -DCMAKE_CXX_COMPILER=/usr/bin/g++-15
            -DLLAMA_CURL=OFF
            '-DCMAKE_INSTALL_RPATH=$ORIGIN'
        )
        ;;
esac

if [[ "$DRY_RUN" -eq 1 ]]; then
    printf 'SOURCE_DATE_EPOCH=%s\n' "$SOURCE_DATE_EPOCH"
    printf '%q ' "${CMAKE_CMD[@]}"; printf '\n'
    printf '%q ' "${RUN[@]}" cmake --build "$B" "-j${JOBS}"; printf '\n'
    exit 0
fi

"${CMAKE_CMD[@]}" > "${B}.configure.log" 2>&1
mv "${B}.configure.log" "${B}/CONFIGURE.log"
echo "build start $(date -u +%FT%TZ) src=$(git -C "$SRC" rev-parse HEAD) source_date_epoch=${SOURCE_DATE_EPOCH}" > "${B}/BUILD.log"
"${RUN[@]}" cmake --build "$B" "-j${JOBS}" >> "${B}/BUILD.log" 2>&1
echo "build end $(date -u +%FT%TZ) rc=0" >> "${B}/BUILD.log"
(cd "${B}/bin" && sha256sum $(find . -maxdepth 1 -type f | sort) > ../SHA256SUMS)
echo "OK ${B}"
