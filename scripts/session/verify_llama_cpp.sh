#!/bin/bash
# verify_llama_cpp.sh — Verify the exact frozen production llama.cpp identity
#
# Run this at session start to prevent accidentally using the wrong source tip
# or stale CPU/HIP binaries. Returns non-zero on any identity mismatch.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/../lib/env.sh"

# Configuration (derived from env.sh)
LLAMA_CPP_DIR="${LLM_ROOT}/llama.cpp"
# NOTE: v13.1@b50185a54 pin flips right after the operator chattr cutover.
EXPECTED_BRANCH="production-consolidated-v13"  # 2026-12-12 v13 cutover (940a961bf), 2x MI210.
EXPECTED_COMMIT="940a961bf10a1f0663a0695acfb196e32b18ae61"
EXPECTED_VERSION_LINE="version: 11517 (940a961bf)"
EXPECTED_CPU_SERVER_SHA256="81e2c2d720d6ff3f9effbaa54a22a3f07b77d9d724b4e69f8216af7cffff9be7"
EXPECTED_HIP_SERVER_SHA256="38947ce00805524fb81b738fda636473e0f123b7c5d7c318777e4cfc6a2ee63d"
EXPERIMENTAL_DIR="${LLM_ROOT}/llama.cpp-experimental"

# WHERE THE PRODUCTION BINARIES LIVE — changed at v10.
#
# Through v9 the serving binaries were the source tree's own build/ and build-hip/,
# so this script could check them in place. v10 is the first promotion served from
# the KERNEL STORE: kernels/production/{cpu,gpu} are symlinks into a versioned
# builds/ directory, and the frozen tree's in-tree build dirs still hold the V9
# binaries. Checking those would now attest a kernel that serves nothing.
#
# So the source identity (branch/commit/clean tree) is read from the frozen tree,
# and the BINARY identity is read through the store. verify_kernel_store.sh walks
# the store's own integrity (symlink -> target -> binary -> ggml linkage, per
# backend, companion tools included); this script pins the store to the ratified
# v10 hashes.
STORE_CPU_BIN="${LLM_ROOT}/kernels/production/cpu"
STORE_GPU_BIN="${LLM_ROOT}/kernels/production/gpu"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

verify_branch() {
  local dir="$1"
  local expected="$2"
  local label="$3"

  if [[ ! -d "$dir/.git" ]]; then
    echo -e "${YELLOW}⚠ $label not found at $dir${NC}"
    return 1
  fi

  local current_branch
  current_branch=$(cd "$dir" && git branch --show-current 2>/dev/null || echo "DETACHED")

  if [[ "$current_branch" == "$expected" ]]; then
    echo -e "${GREEN}✓ $label: $current_branch${NC}"
    return 0
  else
    echo -e "${RED}✗ $label: expected '$expected', got '$current_branch'${NC}"
    echo -e "${YELLOW}  Fix with: cd $dir && git checkout $expected${NC}"
    return 1
  fi
}

verify_commit() {
  local dir="$1"
  local expected="$2"
  local label="$3"
  local current

  if ! current=$(git -C "$dir" rev-parse HEAD 2>/dev/null); then
    echo -e "${RED}✗ $label commit cannot be resolved${NC}"
    return 1
  fi
  if [[ "$current" == "$expected" ]]; then
    echo -e "${GREEN}✓ $label commit: $current${NC}"
    return 0
  fi
  echo -e "${RED}✗ $label commit: expected '$expected', got '$current'${NC}"
  return 1
}

verify_tracked_state() {
  local dir="$1"
  local label="$2"

  if git -C "$dir" diff --quiet &&
      git -C "$dir" diff --cached --quiet; then
    echo -e "${GREEN}✓ $label tracked/index state is clean${NC}"
    return 0
  fi
  echo -e "${RED}✗ $label has tracked or staged changes${NC}"
  return 1
}

check_server_identity() {
  local server="$1"
  local expected_sha256="$2"
  local expected_version_line="$3"
  local label="$4"
  local actual_sha256
  local version_output
  local version_line

  if [[ ! -x "$server" ]]; then
    echo -e "${RED}✗ $label binary missing: $server${NC}"
    return 1
  fi
  actual_sha256=$(sha256sum -- "$server" | awk '{print $1}')
  if [[ "$actual_sha256" != "$expected_sha256" ]]; then
    echo -e "${RED}✗ $label SHA256: expected '$expected_sha256', got '$actual_sha256'${NC}"
    return 1
  fi
  if ! version_output=$(
    env LD_LIBRARY_PATH="$(dirname "$server")" LANG=C LC_ALL=C \
      "$server" --version 2>&1
  ); then
    echo -e "${RED}✗ $label --version failed${NC}"
    return 1
  fi
  version_line=$(printf '%s\n' "$version_output" | awk '/^version:/ { print; exit }' | grep . || printf '%s' "${version_output%%$'\n'*}")
  if [[ "$version_line" != "$expected_version_line" ]]; then
    echo -e "${RED}✗ $label version: expected '$expected_version_line', got '$version_line'${NC}"
    return 1
  fi
  echo -e "${GREEN}✓ $label: $version_line ($actual_sha256)${NC}"
}

# The sanctioned ggml linkage verifier. Same absolute spelling as
# verify_speech_kernels.sh and orchestrator_stack.py's
# _VERIFY_GGML_LINKAGE_SCRIPT so all three enforce the same file rather than
# three drifting copies.
LINKAGE="/mnt/raid0/llm/epyc-inference-research/scripts/utils/verify_ggml_linkage.sh"

# ggml linkage (NIB2-58a): branch + sha256 prove WHICH binary is on disk; they
# say nothing about WHICH LIBRARIES it loads. Those are different failures, and
# only the second one is silent — on 2026-07-31 a HIP-built whisper-cli loaded
# the production CPU-only ggml, printed `use gpu = 1`, and produced well-formed
# output at CPU speed. This section completes the launcher-level wiring for the
# frozen llama.cpp tree, mirroring verify_speech_kernels.sh's linkage().
#
# Two environments are checked per server:
#   1. LAUNCH RECIPE — own lib dir prepended. Asserts the frozen build is
#      self-sufficient.
#   2. AMBIENT — this shell's LD_LIBRARY_PATH untouched. Asserts the ENVIRONMENT
#      is not poisoned; the condition that produced the incident, invisible to
#      check 1. A poisoned ambient path means anything launched from this shell
#      without prepending runs another tree's ggml.
check_linkage() {
  local label="$1" server="$2" lib_dir
  if [ ! -r "$LINKAGE" ]; then
    echo -e "${RED}✗ $label: ggml linkage verifier unavailable: $LINKAGE${NC}"
    return 1
  fi
  if [ ! -x "$server" ]; then
    echo -e "${RED}✗ $label: binary missing, nothing to link-check: $server${NC}"
    return 1
  fi
  # `pwd -P`, not `pwd`. From v10 the production binaries are reached through
  # kernels/production/<backend>, a SYMLINK into a versioned builds/ directory.
  # The loader expands $ORIGIN to the binary's REAL directory, so the linkage
  # verifier's path comparison sees builds/<ver>/bin while a logical `pwd` would
  # hand it the symlink spelling — every correctly-resolved library then reports
  # BAD on a pure string mismatch. Resolving here makes the two spellings agree
  # without weakening the check: it still asserts the libs come from THIS bin dir.
  lib_dir="$(cd "$(dirname "$server")" && pwd -P)"

  local out st inspected core
  # --- 1. launch recipe: own lib dir first
  out=$(LD_LIBRARY_PATH="$lib_dir:${LD_LIBRARY_PATH:-}" bash "$LINKAGE" "$server" "$lib_dir" 2>&1)
  st=$?
  inspected=$(printf '%s\n' "$out" | grep -cE '^[[:space:]]+(OK|BAD)[[:space:]]+lib(ggml|whisper|llama|mtmd)' || true)
  core=$(printf '%s\n' "$out" | grep -cE '^[[:space:]]+(OK|BAD)[[:space:]]+libggml-base\.so' || true)
  if [ "$st" -ne 0 ] || [ "$inspected" -eq 0 ] || [ "$core" -eq 0 ]; then
    echo -e "${RED}✗ $label: launch-recipe linkage FAILED (rc=$st, inspected=$inspected, libggml-base=$core)${NC}"
    printf '%s\n' "$out" | grep -E '^[[:space:]]+BAD ' | sed 's/^/       /'
    return 1
  fi
  echo -e "${GREEN}✓ $label: $inspected ggml libs resolve inside $lib_dir (launch recipe)${NC}"

  # --- 2. ambient environment, untouched
  out=$(bash "$LINKAGE" "$server" "$lib_dir" 2>&1)
  st=$?
  if [ "$st" -ne 0 ]; then
    echo -e "${RED}✗ $label: AMBIENT LD_LIBRARY_PATH mis-resolves this kernel's ggml${NC}"
    printf '%s\n' "$out" | grep -E '^[[:space:]]+BAD ' | sed 's/^/       /'
    echo -e "${YELLOW}  Fix:  export LD_LIBRARY_PATH=\"$lib_dir:\$LD_LIBRARY_PATH\"${NC}"
    return 1
  fi
  echo -e "${GREEN}✓ $label: ambient LD_LIBRARY_PATH also resolves in-tree${NC}"
  return 0
}

check_binary_exists() {
  local cpu_server="$STORE_CPU_BIN/llama-server"
  local hip_server="$STORE_GPU_BIN/llama-server"
  local cli="$STORE_CPU_BIN/llama-cli"
  local rc=0

  # The store symlinks must resolve before anything is hashed; a dangling
  # production/<backend> is the one failure that would otherwise read as a
  # missing binary rather than a broken cutover.
  local b target
  for b in cpu gpu; do
    if ! target=$(readlink -e "${LLM_ROOT}/kernels/production/$b"); then
      echo -e "${RED}✗ kernel store: production/$b does not resolve${NC}"
      rc=1
    else
      echo -e "${GREEN}✓ kernel store: production/$b -> $target${NC}"
    fi
  done

  if ! check_server_identity \
      "$cpu_server" "$EXPECTED_CPU_SERVER_SHA256" "$EXPECTED_VERSION_LINE" \
      "Production CPU server"; then
    rc=1
  fi
  if ! check_server_identity \
      "$hip_server" "$EXPECTED_HIP_SERVER_SHA256" "$EXPECTED_VERSION_LINE" \
      "Production HIP server"; then
    rc=1
  fi
  # llama-cli is a smoke/bench helper, not a production-serving requirement.
  if [[ -x "$cli" ]]; then
    echo -e "${GREEN}✓ Smoke binary exists: $cli${NC}"
  else
    echo -e "${YELLOW}⚠ Smoke binary optional: $cli not built (only needed for llama-cli benches / smoke tests)${NC}"
  fi
  return $rc
}

# Fail-closed CPU IQK symbol guard. -DGGML_IQK_FLASH_ATTENTION defaults OFF in
# ggml/CMakeLists.txt; omitting it silently drops every iqk_flash_attn* and
# iqk_fused_delta_net symbol (~4.5x dense-FA regression at np>=2).
check_cpu_iqk_symbols() {
  local bin_dir="${1:-$STORE_CPU_BIN}" label="${2:-Production CPU server}"
  local resolved f syms sym
  local -a files=() missing=()
  if ! resolved=$(cd "$bin_dir" 2>/dev/null && pwd -P); then
    echo -e "${RED}✗ $label: bin dir unresolvable: $bin_dir${NC}"
    return 1
  fi
  for f in "$resolved"/libggml-cpu*.so "$resolved"/llama-server; do
    [[ -f "$f" ]] && files+=("$f")
  done
  if [[ ${#files[@]} -eq 0 ]]; then
    echo -e "${RED}✗ $label: no libggml-cpu*.so or llama-server in $resolved (IQK symbols unverifiable)${NC}"
    return 1
  fi
  if ! syms=$(nm -D --defined-only "${files[@]}" 2>/dev/null); then
    echo -e "${RED}✗ $label: nm -D failed on ${files[*]}${NC}"
    return 1
  fi
  for sym in iqk_flash_attn_noalibi iqk_fused_delta_net; do
    if ! printf '%s\n' "$syms" | awk -v s="$sym" '$NF == s { f = 1 } END { exit !f }'; then
      missing+=("$sym")
    fi
  done
  if [[ ${#missing[@]} -gt 0 ]]; then
    echo -e "${RED}✗ $label: missing IQK symbol(s): ${missing[*]}${NC}"
    echo -e "${YELLOW}  Rebuild CPU store with -DGGML_IQK_FLASH_ATTENTION=ON (default OFF in ggml/CMakeLists.txt)${NC}"
    return 1
  fi
  echo -e "${GREEN}✓ $label: iqk_flash_attn_noalibi + iqk_fused_delta_net defined${NC}"
}

# Fail-closed llguidance guard. ORCHESTRATOR_GRAMMAR_LLGUIDANCE=1 (V11-122) needs
# -DLLAMA_LLGUIDANCE=ON; without it the stub build prints "no llguidance support".
# llg_new_matcher is NOT an exported symbol in the v12 libllama-common.so; the
# linked llguidance Rust crate exports mangled `..._10llguidance...` T symbols.
# Only the active libllama-common.so is inspected (not stale *.so.0.0.* files).
check_llguidance_support() {
  local bin_dir="${1:-$STORE_CPU_BIN}" label="${2:-Production CPU server}"
  local resolved f syms
  local -a files=()
  local remedy="  Rebuild with -DLLAMA_LLGUIDANCE=ON (required by ORCHESTRATOR_GRAMMAR_LLGUIDANCE=1 / V11-122)"
  if ! resolved=$(cd "$bin_dir" 2>/dev/null && pwd -P); then
    echo -e "${RED}✗ $label: bin dir unresolvable: $bin_dir${NC}"
    return 1
  fi
  for f in "$resolved/libllama-common.so" "$resolved/llama-server"; do
    [[ -f "$f" ]] && files+=("$f")
  done
  if [[ ${#files[@]} -eq 0 ]]; then
    echo -e "${RED}✗ $label: no libllama-common.so or llama-server in $resolved (llguidance unverifiable)${NC}"
    echo -e "${YELLOW}${remedy}${NC}"
    return 1
  fi
  for f in "${files[@]}"; do
    if grep -aFq "no llguidance support" "$f"; then
      echo -e "${RED}✗ $label: built without llguidance support ($f)${NC}"
      echo -e "${YELLOW}${remedy}${NC}"
      return 1
    fi
  done
  if ! syms=$(nm -D --defined-only "${files[@]}" 2>/dev/null); then
    echo -e "${RED}✗ $label: nm -D failed on ${files[*]}${NC}"
    echo -e "${YELLOW}${remedy}${NC}"
    return 1
  fi
  if ! printf '%s\n' "$syms" | awk '$2 ~ /^[TtWwi]$/ && $NF ~ /llguidance/ { f = 1 } END { exit !f }'; then
    echo -e "${RED}✗ $label: no defined llguidance runtime symbol${NC}"
    echo -e "${YELLOW}${remedy}${NC}"
    return 1
  fi
  echo -e "${GREEN}✓ $label: llguidance support enabled${NC}"
}

main() {
  echo "=== llama.cpp Branch Verification ==="
  echo ""

  local errors=0

  # Check production branch
  if ! verify_branch "$LLAMA_CPP_DIR" "$EXPECTED_BRANCH" "Production"; then
    errors=$((errors + 1))
  fi
  if ! verify_commit "$LLAMA_CPP_DIR" "$EXPECTED_COMMIT" "Production"; then
    errors=$((errors + 1))
  fi
  if ! verify_tracked_state "$LLAMA_CPP_DIR" "Production"; then
    errors=$((errors + 1))
  fi

  # Check experimental is NOT production (should be on feature branch)
  if [[ -d "$EXPERIMENTAL_DIR/.git" ]]; then
    local exp_branch
    exp_branch=$(cd "$EXPERIMENTAL_DIR" && git branch --show-current 2>/dev/null || echo "DETACHED")
    if [[ "$exp_branch" == "$EXPECTED_BRANCH" ]]; then
      echo -e "${YELLOW}⚠ Experimental is also on $EXPECTED_BRANCH (expected feature branch)${NC}"
    else
      echo -e "${GREEN}✓ Experimental: $exp_branch (feature branch)${NC}"
    fi
  fi

  # Check binary exists
  if ! check_binary_exists; then
    errors=$((errors + 1))
  fi

  # ggml linkage — the frozen llama.cpp launch flow must be proven the same way
  # verify_speech_kernels.sh proves the speech trees'. A session that passes
  # branch/commit/sha256 can still silently run another tree's ggml.
  echo ""
  echo "=== ggml linkage ==="
  if ! check_linkage "Production CPU server" "$STORE_CPU_BIN/llama-server"; then
    errors=$((errors + 1))
  fi
  if ! check_linkage "Production HIP server" "$STORE_GPU_BIN/llama-server"; then
    errors=$((errors + 1))
  fi
  if ! check_cpu_iqk_symbols "$STORE_CPU_BIN" "Production CPU server"; then
    errors=$((errors + 1))
  fi
  if ! check_llguidance_support "$STORE_CPU_BIN" "Production CPU server"; then
    errors=$((errors + 1))
  fi
  if ! check_llguidance_support "$STORE_GPU_BIN" "Production HIP server"; then
    errors=$((errors + 1))
  fi

  echo ""

  if [[ $errors -gt 0 ]]; then
    echo -e "${RED}=== VERIFICATION FAILED ===${NC}"
    echo "Production llama.cpp is not correctly configured."
    echo "Fix the issues above before running inference."
    return 1
  else
    echo -e "${GREEN}=== VERIFICATION PASSED ===${NC}"
    return 0
  fi
}

# Run if executed directly (not sourced)
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
  main "$@"
fi
