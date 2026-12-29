#!/bin/bash
# Developer-only incremental llama.cpp CPU build helper.
#
# Uses Ninja + ccache for fast edit-compile-test loops and keeps UI assets pinned
# (or disables the embedded UI) so npm/HF provisioning never runs in the loop.
# This is NOT a clean/store provenance recipe: build_store.sh deliberately keeps
# -DGGML_CCACHE=OFF and GNU bfd for store/fold builds.
set -euo pipefail

fail() {
    echo "FAIL: $*" >&2
    exit 1
}

usage="usage: $0 [--src DIR] [--build-dir DIR] [--jobs N] [--cpuset LIST] [--prev-ui-dist DIR] [--lld] [--dry-run]"
dry_run=false
src_arg=${DEV_SRC:-}
build_arg=${DEV_BUILD_DIR:-}
jobs=${DEV_JOBS:-96}
cpus=${DEV_CPUSET:-}
have_prev=false
prev_arg=
if [[ -v PREV_UI_DIST ]]; then have_prev=true; prev_arg=$PREV_UI_DIST; fi
use_lld=false

need_val() { [[ $# -ge 2 && -n "$2" ]] || fail "$1 needs a value"; }
while [[ $# -gt 0 ]]; do
    case "$1" in
        --dry-run) dry_run=true; shift ;;
        --src) need_val "$@"; src_arg=$2; shift 2 ;;
        --build-dir|--out) need_val "$@"; build_arg=$2; shift 2 ;;
        --jobs) need_val "$@"; jobs=$2; shift 2 ;;
        --cpuset) need_val "$@"; cpus=$2; shift 2 ;;
        --prev-ui-dist) need_val "$@"; have_prev=true; prev_arg=$2; shift 2 ;;
        --lld) use_lld=true; shift ;;
        *) fail "$usage" ;;
    esac
done

[[ "$jobs" =~ ^[1-9][0-9]*$ ]] || fail "--jobs must be a positive integer"
[[ -z "$cpus" || "$cpus" =~ ^[0-9]+(-[0-9]+)?(,[0-9]+(-[0-9]+)?)*$ ]] || fail "--cpuset must be a taskset list like 0-95 or 0-23,48-71"

if [[ -z "$src_arg" ]]; then
    src_arg=$(git rev-parse --show-toplevel 2>/dev/null) || fail "--src is required outside a git worktree"
fi
SRC=$(realpath -e -- "$src_arg")
[[ "$(git -C "$SRC" rev-parse --show-toplevel 2>/dev/null || true)" == "$SRC" ]] || fail "$SRC is not a git worktree root"
BUILD_OUT=$(realpath -m -- "${build_arg:-$SRC/build-dev}")
[[ "$BUILD_OUT" != "$SRC" ]] || fail "--build-dir must not be the source root"

command -v ninja >/dev/null 2>&1 || fail "ninja is required (install ninja-build; all tracked devcontainers bake it in)"
command -v ccache >/dev/null 2>&1 || fail "ccache is required (install ccache; all tracked devcontainers bake it in)"

CCACHE_DIR=${CCACHE_DIR:-/mnt/raid0/llm/cache/ccache/llama-cpp}
mkdir -p -- "$CCACHE_DIR" || fail "cannot create ccache dir: $CCACHE_DIR"
[[ -w "$CCACHE_DIR" ]] || fail "ccache dir is not writable: $CCACHE_DIR"
export CCACHE_DIR
export CCACHE_BASEDIR="${CCACHE_BASEDIR:-$SRC}"
export CCACHE_NOHASHDIR=1
export CCACHE_COMPRESS="${CCACHE_COMPRESS:-1}"
export CCACHE_MAXSIZE="${CCACHE_MAXSIZE:-10G}"

CC_BIN=${CC:-}
if [[ -z "$CC_BIN" ]]; then
    if [[ -x /usr/bin/gcc-15 ]]; then CC_BIN=/usr/bin/gcc-15; else CC_BIN=gcc; fi
fi
CXX_BIN=${CXX:-}
if [[ -z "$CXX_BIN" ]]; then
    if [[ -x /usr/bin/g++-15 ]]; then CXX_BIN=/usr/bin/g++-15; else CXX_BIN=g++; fi
fi

# CCACHE_BASEDIR rewrites absolute paths under SRC to paths relative to the
# build cwd before invoking the compiler, so map both the absolute source root
# and the relative source path back to canonical "." paths.
REL_SRC=$(realpath -m --relative-to="$BUILD_OUT" "$SRC")
prefix_flags="-ffile-prefix-map=${SRC}=. -fmacro-prefix-map=${SRC}=. -fdebug-prefix-map=${SRC}=."
if [[ -n "$REL_SRC" && "$REL_SRC" != "." ]]; then
    prefix_flags+=" -ffile-prefix-map=${REL_SRC}=. -fmacro-prefix-map=${REL_SRC}=. -fdebug-prefix-map=${REL_SRC}=."
fi

if "$have_prev"; then
    [[ -d "$prev_arg" ]] || fail "missing UI dist: $prev_arg"
    previous_dist=$(realpath -e -- "$prev_arg")
    ui_dir="$SRC/tools/ui"
    dist="$ui_dir/dist"
    [[ "$(realpath -m -- "$ui_dir")" == "$ui_dir" ]] || fail "symlink in UI directory path: $ui_dir"
    case "$previous_dist/" in
        "$dist/"*) fail "previous UI dist is inside the destination: $dist" ;;
    esac
    case "$dist/" in
        "$previous_dist/"*) fail "UI dist destination is inside the previous dist: $previous_dist" ;;
    esac
    if "$dry_run"; then
        printf 'Replace UI dist %q with contents of %q\n' "$dist" "$previous_dist"
    else
        mkdir -p -- "$ui_dir"
        staged_dist=$(mktemp -d -- "$ui_dir/.dist.XXXXXXXX")
        trap 'rm -rf -- "$staged_dist"' EXIT
        cp -a -- "$previous_dist/." "$staged_dist/"
        rm -rf -- "$dist"
        mv -- "$staged_dist" "$dist"
        trap - EXIT
    fi
fi

ui_defines=()
if ! "$have_prev" && [[ ! -f "$SRC/tools/ui/dist/index.html" ]]; then
    # No pinned/existing assets: keep npm/HF provisioning out of the inner loop.
    ui_defines+=(-DLLAMA_BUILD_UI=OFF -DLLAMA_USE_PREBUILT_UI=OFF)
fi

run=()
if [[ -n "$cpus" ]]; then
    run=(taskset -c "$cpus")
fi

configure=("${run[@]}" cmake -S "$SRC" -B "$BUILD_OUT" -G Ninja
    -DCMAKE_BUILD_TYPE=Release -DGGML_CCACHE=ON
    -DGGML_NATIVE=ON -DGGML_OPENMP=ON -DGGML_IQK_FLASH_ATTENTION=ON
    -DGGML_HIP=OFF -DLLAMA_BUILD_TESTS=OFF -DLLAMA_BUILD_EXAMPLES=OFF -DLLAMA_CURL=OFF
    "-DCMAKE_C_FLAGS=$prefix_flags" "-DCMAKE_CXX_FLAGS=$prefix_flags"
    "-DCMAKE_C_COMPILER=$CC_BIN" "-DCMAKE_CXX_COMPILER=$CXX_BIN"
    -DCMAKE_BUILD_RPATH_USE_ORIGIN=ON -DCMAKE_BUILD_WITH_INSTALL_RPATH=ON '-DCMAKE_INSTALL_RPATH=$ORIGIN'
    "${ui_defines[@]}")

if "$use_lld"; then
    if ! command -v ld.lld >/dev/null 2>&1 && [[ -x /opt/rocm/lib/llvm/bin/ld.lld ]]; then
        export PATH="/opt/rocm/lib/llvm/bin:$PATH"
    fi
    command -v ld.lld >/dev/null 2>&1 || fail "--lld requested but ld.lld is not on PATH"
    configure+=(-DCMAKE_EXE_LINKER_FLAGS=-fuse-ld=lld
        -DCMAKE_SHARED_LINKER_FLAGS=-fuse-ld=lld
        -DCMAKE_MODULE_LINKER_FLAGS=-fuse-ld=lld)
fi

build=("${run[@]}" cmake --build "$BUILD_OUT" -j "$jobs")

print_command() {
    printf '%q ' "$@"
    printf '\n'
}

if "$dry_run"; then
    printf 'CCACHE_DIR=%q CCACHE_BASEDIR=%q CCACHE_NOHASHDIR=1\n' "$CCACHE_DIR" "$CCACHE_BASEDIR"
    print_command "${configure[@]}"
    print_command "${build[@]}"
    exit 0
fi

"${configure[@]}"
"${build[@]}"
