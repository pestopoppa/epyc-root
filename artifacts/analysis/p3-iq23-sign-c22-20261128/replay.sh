#!/bin/bash
set -euo pipefail

# Invoke inside a held CPU reservation. Supply a contiguous subset of its cores.
scratch_p3=${1:?scratch output directory}
cpus_p3=${2:?held CPU range, e.g. 24-27}
stage_p3=${3:-}
case "$cpus_p3" in
    *-*) min_cpu_p3=${cpus_p3%-*}; max_cpu_p3=${cpus_p3#*-} ;;
    *)   min_cpu_p3=$cpus_p3; max_cpu_p3=$cpus_p3 ;;
esac
if [[ $stage_p3 != pinned ]]; then
    exec nice -n 19 taskset -c "$cpus_p3" "$BASH" "$0" "$scratch_p3" "$cpus_p3" pinned
fi
cd "$(dirname "$0")"
mkdir -p "$scratch_p3"
scratch_p3=$(realpath "$scratch_p3")
llama_repo_p3=/mnt/raid0/llm/llama.cpp-experimental
c22_p3=b1e1864cb6e9f8a012b0be422e6c72ab477ded62
upstream_p3=a3d75cb79f56a4325be4758cfc179031a6c164b6
for source_p3 in ggml-common.h ggml-cuda/vendors/hip.h ggml-cuda/vecdotq.cuh ggml-cuda/mmq-load-tiles.cuh ggml-cuda/mmvq.cu ggml-cuda/mmq.cuh; do
    git -C "$llama_repo_p3" show "$c22_p3:ggml/src/$source_p3" > "$scratch_p3/c22-${source_p3##*/}"
done
for source_p3 in vendors/hip.h vecdotq.cuh mmq-load-tiles.cuh; do
    dest_p3="$scratch_p3/upstream-${source_p3##*/}"
    if [[ ! -e $dest_p3 ]]; then
        curl -fsSL --max-time 20 "https://raw.githubusercontent.com/JVCSampaio/llama.cpp/$upstream_p3/ggml/src/ggml-cuda/$source_p3" -o "$dest_p3"
    fi
done
python3 -B prepare-oracle.py "$scratch_p3" > "$scratch_p3/pinned-helpers.inc"
sed -n -e '/^constexpr /q' -e 's/^static inline/static __attribute__((device, always_inline)) inline/' -e p \
    "$scratch_p3/pinned-helpers.inc" > "$scratch_p3/pinned-device-helpers.inc"
hipcc_p3=/opt/rocm/llvm/bin/clang++
flags_p3=(-std=c++17 -O3 -fno-strict-aliasing -Wall -Wextra -Werror -I "$scratch_p3")
"$hipcc_p3" "${flags_p3[@]}" sign-oracle.cc -o "$scratch_p3/sign-oracle"
"$scratch_p3/sign-oracle" "$min_cpu_p3" "$max_cpu_p3" > "$scratch_p3/arith.tsv"
"$hipcc_p3" "${flags_p3[@]}" -O2 -fsanitize=undefined -fno-sanitize-recover=all \
    sign-oracle.cc -o "$scratch_p3/sign-oracle-ubsan"
"$scratch_p3/sign-oracle-ubsan" "$min_cpu_p3" "$max_cpu_p3" > "$scratch_p3/arith-ubsan.tsv"
cmp "$scratch_p3/arith.tsv" "$scratch_p3/arith-ubsan.tsv"
device_flags_p3=(-fuse-cuid=none -nogpuinc -nogpulib --offload-arch=gfx90a --cuda-device-only -x hip)
"$hipcc_p3" "${flags_p3[@]}" "${device_flags_p3[@]}" -S sign-probe.hip -o "$scratch_p3/sign-probe.s"
"$hipcc_p3" "${flags_p3[@]}" "${device_flags_p3[@]}" -c sign-probe.hip -o "$scratch_p3/sign-probe.o"
python3 -B tensor-inventory.py "$scratch_p3"
python3 -B trace-census.py "$scratch_p3/trace-census.json"
python3 -B isa-census.py "$scratch_p3"
