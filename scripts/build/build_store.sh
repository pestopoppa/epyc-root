#!/bin/bash
# Champion fold store recipe. Run real builds under region-lock for FOLD_BUILD_CPUS.
set -euo pipefail

fail() {
    echo "FAIL: $*" >&2
    exit 1
}

usage="usage: $0 [--dry-run] --src DIR --prev-ui-dist DIR [--build-dir|--out DIR] [--cpuset LIST] [--jobs N] [--llguidance-dir DIR] gpu|cpu"
dry_run=false
target=
# Env vars are defaults; CLI flags override. BUILD_STORE_* are legacy kernel_build aliases.
src_arg=${FOLD_SRC:-}
out_arg=${FOLD_BUILD_DIR:-}
cpus=${FOLD_BUILD_CPUS:-${BUILD_STORE_CPUSET:-0-95}}
jobs=${FOLD_JOBS:-${BUILD_STORE_JOBS:-24}}
llguidance_arg=${FOLD_LLGUIDANCE_DIR:-/mnt/raid0/llm/kernels/inputs/llguidance-v1.0.1-d795912/src}
have_prev=false
prev_arg=
if [[ -v PREV_CHAMPION_UI_DIST ]]; then have_prev=true; prev_arg=$PREV_CHAMPION_UI_DIST; fi
need_val() { [[ $# -ge 2 && -n "$2" ]] || fail "$1 needs a value"; }
while [[ $# -gt 0 ]]; do
    case "$1" in
        --dry-run) dry_run=true; shift ;;
        --src) need_val "$@"; src_arg=$2; shift 2 ;;
        --build-dir|--out) need_val "$@"; out_arg=$2; shift 2 ;;
        --cpuset) need_val "$@"; cpus=$2; shift 2 ;;
        --jobs) need_val "$@"; jobs=$2; shift 2 ;;
        --llguidance-dir) need_val "$@"; llguidance_arg=$2; shift 2 ;;
        --prev-ui-dist) need_val "$@"; have_prev=true; prev_arg=$2; shift 2 ;;
        gpu|cpu)
            [[ -z "$target" ]] || fail "specify a single target"
            target=$1; shift ;;
        *) fail "$usage" ;;
    esac
done
[[ -n "$target" ]] || fail "$usage"
[[ "$jobs" =~ ^[1-9][0-9]*$ ]] || fail "--jobs must be a positive integer"
[[ -n "$src_arg" ]] || fail "missing --src DIR (or FOLD_SRC); pass a clean llama.cpp worktree explicitly"

SRC=$(realpath -e -- "$src_arg")
[[ "$(git -C "$SRC" rev-parse --show-toplevel)" == "$SRC" ]] || fail "$SRC is not a git worktree root"
status=$(git -C "$SRC" status --porcelain --untracked-files=all)
[[ -z "$status" ]] || fail "$SRC dirty"
sha=$(git -C "$SRC" rev-parse HEAD)
BUILD_OUT=${out_arg:-/mnt/raid0/llm/kernels/builds/$target-$(date -u +%Y%m%d)-${sha:0:9}}
[[ ! -e "$BUILD_OUT" && ! -L "$BUILD_OUT" ]] || fail "$BUILD_OUT exists"
if ! "$have_prev"; then
    fail "--prev-ui-dist DIR or PREV_CHAMPION_UI_DIST is required (pin a previous UI dist so store builds are byte-stable and npm never runs)"
fi

# Fail-closed vendored llguidance resolution (required by verify_llama_cpp.sh check_llguidance_support).
[[ -d "$llguidance_arg" ]] || fail "missing vendored llguidance dir: $llguidance_arg (pass --llguidance-dir DIR)"
if [[ -f "$llguidance_arg/src/Cargo.toml" ]]; then
    LLGUIDANCE_SRC=$(realpath -e -- "$llguidance_arg/src")
elif [[ -f "$llguidance_arg/Cargo.toml" ]]; then
    LLGUIDANCE_SRC=$(realpath -e -- "$llguidance_arg")
else
    fail "invalid vendored llguidance dir (Cargo.toml not found): $llguidance_arg (pass --llguidance-dir DIR)"
fi
llg_bundle_root=$(dirname "$LLGUIDANCE_SRC")
llg_rust_bin=""
for cand in "$llg_bundle_root"/rust-*/bin; do
    if [[ -d "$cand" ]]; then
        llg_rust_bin=$cand
        break
    fi
done
if [[ -n "$llg_rust_bin" ]]; then
    export PATH="$llg_rust_bin:$PATH"
fi
export CARGO_HOME=""
export CARGO_NET_OFFLINE=true

run=(nice -n 19 ionice -c3 taskset -c "$cpus")

export SOURCE_DATE_EPOCH=${SOURCE_DATE_EPOCH:-$(git -C "$SRC" log -1 --format=%ct)}
prefix_flags="-ffile-prefix-map=${SRC}=. -fmacro-prefix-map=${SRC}=. -fdebug-prefix-map=${SRC}=."
# Clean/store provenance recipes stay cache-off even when ccache is installed.
configure=("${run[@]}" cmake -S "$SRC" -B "$BUILD_OUT" -DCMAKE_BUILD_TYPE=Release -DGGML_CCACHE=OFF
    -DGGML_NATIVE=ON -DLLAMA_BUILD_TESTS=OFF -DLLAMA_BUILD_EXAMPLES=ON
    -DLLAMA_LLGUIDANCE=ON "-DLLAMA_LLGUIDANCE_SOURCE_DIR=$LLGUIDANCE_SRC"
    "-DCMAKE_C_FLAGS=$prefix_flags" "-DCMAKE_CXX_FLAGS=$prefix_flags"
    -DCMAKE_BUILD_RPATH_USE_ORIGIN=ON -DCMAKE_BUILD_WITH_INSTALL_RPATH=ON)
case "$target" in
    gpu)
        configure+=(-DGGML_HIP=ON -DAMDGPU_TARGETS=gfx90a -DGGML_HIP_ROCWMMA_FATTN=ON
            "-DCMAKE_HIP_FLAGS=$prefix_flags" '-DCMAKE_INSTALL_RPATH=$ORIGIN;/opt/rocm/lib')
        ;;
    cpu)
        command -v ninja >/dev/null 2>&1 || fail "ninja is required for the cpu target (install ninja-build)"
        configure+=(-G Ninja -DGGML_HIP=OFF -DGGML_OPENMP=ON -DGGML_IQK_FLASH_ATTENTION=ON -DCMAKE_C_COMPILER=/usr/bin/gcc-15
            -DCMAKE_CXX_COMPILER=/usr/bin/g++-15 -DLLAMA_CURL=OFF '-DCMAKE_INSTALL_RPATH=$ORIGIN')
        ;;
esac
build=("${run[@]}" cmake --build "$BUILD_OUT" "-j$jobs")

print_command() {
    printf '%q ' "$@"
    printf '\n'
}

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

if "$dry_run"; then
    print_command "${configure[@]}"
    print_command "${build[@]}"
    printf 'Write configure and build logs and SHA256SUMS in %q\n' "$BUILD_OUT"
    exit 0
fi

"${configure[@]}" > "$BUILD_OUT.configure.log" 2>&1
mv -- "$BUILD_OUT.configure.log" "$BUILD_OUT/CONFIGURE.log"
echo "build start $(date -u +%FT%TZ) src=$sha source_date_epoch=$SOURCE_DATE_EPOCH" > "$BUILD_OUT/BUILD.log"
"${build[@]}" >> "$BUILD_OUT/BUILD.log" 2>&1
echo "build end $(date -u +%FT%TZ) rc=0" >> "$BUILD_OUT/BUILD.log"
(
    cd "$BUILD_OUT/bin"
    find . -maxdepth 1 -type f -print0 | LC_ALL=C sort -z | xargs -0 -r sha256sum -- > ../SHA256SUMS
)
echo "OK $BUILD_OUT"
