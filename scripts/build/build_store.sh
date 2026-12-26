#!/bin/bash
# Champion fold store recipe. Run real builds under region-lock for FOLD_BUILD_CPUS.
set -euo pipefail

fail() {
    echo "FAIL: $*" >&2
    exit 1
}

dry_run=false
target=
for arg in "$@"; do
    case "$arg" in
        --dry-run) dry_run=true ;;
        gpu|cpu)
            [[ -z "$target" ]] || fail "specify a single target"
            target=$arg
            ;;
        *) fail "usage: $0 [--dry-run] gpu|cpu" ;;
    esac
done
[[ -n "$target" ]] || fail "usage: $0 [--dry-run] gpu|cpu"

SRC=$(realpath -e -- "${FOLD_SRC:-/mnt/raid0/llm/tmp/champion-fold-kvu19-20261004/src}")
[[ "$(git -C "$SRC" rev-parse --show-toplevel)" == "$SRC" ]] || fail "$SRC is not a git worktree root"
status=$(git -C "$SRC" status --porcelain --untracked-files=all)
[[ -z "$status" ]] || fail "$SRC dirty"
sha=$(git -C "$SRC" rev-parse HEAD)
BUILD_OUT=${FOLD_BUILD_DIR:-/mnt/raid0/llm/kernels/builds/$target-$(date -u +%Y%m%d)-${sha:0:9}}
[[ ! -e "$BUILD_OUT" && ! -L "$BUILD_OUT" ]] || fail "$BUILD_OUT exists"
run=(nice -n 19 ionice -c3 taskset -c "${FOLD_BUILD_CPUS:-0-95}")

prefix_flags="-ffile-prefix-map=${SRC}=. -fmacro-prefix-map=${SRC}=."
configure=("${run[@]}" cmake -S "$SRC" -B "$BUILD_OUT" -DCMAKE_BUILD_TYPE=Release
    -DGGML_NATIVE=ON "-DCMAKE_C_FLAGS=$prefix_flags" "-DCMAKE_CXX_FLAGS=$prefix_flags"
    -DCMAKE_BUILD_RPATH_USE_ORIGIN=ON -DCMAKE_BUILD_WITH_INSTALL_RPATH=ON)
case "$target" in
    gpu)
        configure+=(-DGGML_HIP=ON -DAMDGPU_TARGETS=gfx90a -DGGML_HIP_ROCWMMA_FATTN=ON
            "-DCMAKE_HIP_FLAGS=$prefix_flags" '-DCMAKE_INSTALL_RPATH=$ORIGIN;/opt/rocm/lib')
        ;;
    cpu)
        configure+=(-DGGML_HIP=OFF -DGGML_OPENMP=ON -DCMAKE_C_COMPILER=/usr/bin/gcc-15
            -DCMAKE_CXX_COMPILER=/usr/bin/g++-15 -DLLAMA_CURL=OFF '-DCMAKE_INSTALL_RPATH=$ORIGIN')
        ;;
esac
build=("${run[@]}" cmake --build "$BUILD_OUT" "-j${FOLD_JOBS:-24}")

print_command() {
    printf '%q ' "$@"
    printf '\n'
}

if [[ -v PREV_CHAMPION_UI_DIST ]]; then
    [[ -d "$PREV_CHAMPION_UI_DIST" ]] || fail "missing UI dist: $PREV_CHAMPION_UI_DIST"
    previous_dist=$(realpath -e -- "$PREV_CHAMPION_UI_DIST")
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
echo "build start $(date -u +%FT%TZ) src=$sha" > "$BUILD_OUT/BUILD.log"
"${build[@]}" >> "$BUILD_OUT/BUILD.log" 2>&1
echo "build end $(date -u +%FT%TZ) rc=0" >> "$BUILD_OUT/BUILD.log"
(
    cd "$BUILD_OUT/bin"
    find . -maxdepth 1 -type f -print0 | LC_ALL=C sort -z | xargs -0 -r sha256sum -- > ../SHA256SUMS
)
echo "OK $BUILD_OUT"
