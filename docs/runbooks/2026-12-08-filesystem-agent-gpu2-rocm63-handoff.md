# Filesystem-Agent Handoff — 2nd MI210 Physical Install & ROCm ≥ 6.3 Enablement Window

**Date:** 2026-12-08  
**Author:** Antigravity Coordinator (operator-requested handoff)  
**Target Executor:** Host / Filesystem Agent (with operator physical-install step)  
**Host:** `Beelzebub` — AMD EPYC 9655 (96C/192T, NPS4, 12×96 GB DDR5-5600, BIOS `4.0`), `Linux 6.8.0-149-generic`, 1× AMD Instinct MI210 (`gfx90a`, 64 GB HBM2e) currently installed + 1× NVIDIA GT 1030 (`01:00.0`, display), 2nd MI210 on operator desk ready for install.  
**Related contracts:** [`rocm-upgrade-checklist.md`](rocm-upgrade-checklist.md) · [`handoffs/active/CURRENT-CAMPAIGN.md`](../../handoffs/active/CURRENT-CAMPAIGN.md) · [`handoffs/active/amd-upstream-contribution.md`](../../handoffs/active/amd-upstream-contribution.md)


> **RESOLVED / SUPERSEDED by Dec-9 ROCm 6.4.1:** completed receipt `EIR@651d3eb9d`. The ROCm ≥ 6.3 target below was exceeded; retained for history.

---

## 1. Objective (Two Birds, One Maintenance Window)

1. **Install and attest the 2nd AMD Instinct MI210 (`ROCm1`)** so live serving (`GPU #0`: always-resident frontdoor) and on-demand specialist/fine-tuned/benchmark workloads (`GPU #1`) run with zero device contention.
2. **Unblock clean unmodified-upstream `llama.cpp` HIP builds on `gfx90a`** — upstream `origin/master:ggml/src/ggml-hip/CMakeLists.txt:54-56` fails closed on host ROCm `6.2.0-66` (`if (${hip_VERSION} VERSION_LESS 6.3) message(FATAL_ERROR ...)`). That currently blocks both the unmodified-upstream MI210 baseline and the first selected upstream PR (`SET_ROWS` sub-warp kernel).

> **CRITICAL ROLLBACK & COMPILER GUARDRAIL:**  
> Do **NOT** upgrade blindly to ROCm `7.x` (`7.2.0` carries LLVM `#147700` unroll regression; LLVM 23 / TheRock 10.1 flips device LTO & MFMA AGPR/VGPR form — see [`rocm-upgrade-checklist.md`](rocm-upgrade-checklist.md)).  
> **Preferred target:** **ROCm `6.3.x` or `6.4.x`** (clears upstream's `>= 6.3` guard with minimal compiler drift), ideally installed **side-by-side** (keeping `/opt/rocm-6.2.0` intact as rollback anchor) **or** validated first via a `rocm/dev-ubuntu-24.04:6.4` Docker container (Step A below — zero host downtime!).

---

## 2. Pre-Shutdown Capture (Run BEFORE Reboot / Upgrade)

Save all pre-change baselines to `/mnt/raid0/llm/tmp/gpu2-rocm63-window-20261208/pre/`:

```bash
mkdir -p /mnt/raid0/llm/tmp/gpu2-rocm63-window-20261208/{pre,post}
OUT=/mnt/raid0/llm/tmp/gpu2-rocm63-window-20261208/pre

uname -a > "$OUT/uname.txt"
cat /opt/rocm/.info/version > "$OUT/rocm_version.txt" 2>&1 || true
dpkg -l | grep -iE 'rocm|amdgpu|hip|hsa|kfd' > "$OUT/rocm_dpkg.txt" 2>&1 || true
rocm-smi --showallinfo > "$OUT/rocm_smi.txt" 2>&1 || true
rocm-smi --showtopo > "$OUT/rocm_topo.txt" 2>&1 || true
lspci -nn | grep -iE 'amd|ati|vga|display|processing|instinct' > "$OUT/lspci.txt"
numactl --hardware > "$OUT/numa.txt"
dmesg | grep -iE 'amdgpu|kfd|iommu|pcie|resize|bar' | tail -n 120 > "$OUT/dmesg_gpu.txt" 2>&1 || true
# Verify production frozen v11 binaries remain immutable & intact before any host change
bash /mnt/raid0/llm/epyc-root/scripts/session/verify_llama_cpp.sh > "$OUT/verify_v11.txt" 2>&1 || true
```

**Verify active compute is quiesced** before shutdown/upgrade:
- Confirm S1 (`MI210`) and S2 (`48-95` / `24-47`) have no active `llama-bench` / `llama-server` / `cmake` jobs running (or wait for their current PID chains to exit cleanly).
- Never modify `/mnt/raid0/llm/kernels/production/{cpu,gpu}` (`chattr +i` frozen `v11`).

---

## 3. Step A — Zero-Downtime Option (Test BEFORE Reboot if Desired): ROCm 6.4 Docker Container Probe

Docker is already installed on `Beelzebub` (`/usr/bin/docker`). Before mutating host `/opt/rocm`, optionally verify whether an official ROCm `6.4.x` container works cleanly against the host `6.8.0-149` `amdgpu`/`kfd` kernel driver:

```bash
docker run --rm \
  --device=/dev/kfd --device=/dev/dri \
  --group-add video --group-add render \
  --security-opt seccomp=unconfined \
  rocm/dev-ubuntu-24.04:6.4.1 \
  bash -lc 'cat /opt/rocm/.info/version && rocm-smi --showid && rocminfo | grep -E "Name:|Marketing Name:" | head -n 10'
```

- **If PASS:** Upstream `llama.cpp` HIP builds & MI210 baselines can run immediately inside a read-only-mount ROCm `6.4` container **without touching host ROCm `6.2.0-66` at all** (zero risk to frozen `v11` runtime libs!).
- **If KFD ABI mismatch / FAIL:** Proceed with Step B (host side-by-side ROCm `6.3.x`/`6.4.x` + `amdgpu-dkms` upgrade during the 2nd-MI210 reboot window).

---

## 4. Step B — Physical 2nd MI210 Install & Host ROCm `6.3.x`/`6.4.x` Maintenance Window

### 4.1 Physical Install (Operator)
- Power down host cleanly (`sudo shutdown -h now`).
- Install 2nd AMD Instinct MI210 in a full-width PCIe x16 Gen4 slot:
  - **NUMA preference:** Place `MI210 #1` on a **different EPYC NPS4 NUMA node** than `MI210 #0` if board PCIe routing allows (check `cat /sys/bus/pci/devices/<bdf>/numa_node` post-boot) to avoid shared PCIe root-complex / memory-controller contention when both cards run concurrently.
  - **Power & cooling:** Confirm dedicated 8-pin EPS/PCIe power feeds and server-chassis front-to-back airflow across both passive MI210 heatsinks (MI210 throttles aggressively above junction/edge thermal limits without sustained ducted airflow).
- **BIOS check (DO NOT RESET):** Ensure **Above 4G Decoding = Enabled**, **Re-Size BAR Support = Enabled** (for 64 GB HBM2e BAR mapping on both cards), and **DO NOT alter DDR5-5600 MT/s or DF Channel Interleaving = ON** (the `2026-11-29` `539 GB/s` bandwidth fix!).

### 4.2 Host ROCm `6.3.x`/`6.4.x` Upgrade (Filesystem Agent — skip if Step A container is chosen as sole upstream path)
1. **Target version:** Install **ROCm `6.4.1` (or latest `6.3.x`/`6.4.x` supported on Ubuntu 24.04 + kernel `6.8`)** — **NOT** `7.x` unless explicitly authorized under [`rocm-upgrade-checklist.md`](rocm-upgrade-checklist.md).
2. **Side-by-side preservation (preferred):** Install versioned `rocm-hip-sdk6.4.*` / `amdgpu-dkms` so `/opt/rocm-6.2.0` stays present if supported by the package repo; update `/opt/rocm` symlink only after verifying `v11` frozen binary linkage (`ldd /mnt/raid0/llm/kernels/production/gpu/llama-server`).
3. **Devcontainer / runtime mounts:** Check `.devcontainer/devcontainer.json` and `.devc/` to confirm:
   - Both `/dev/dri/renderD*` nodes (or entire `/dev/dri` + `/dev/kfd`) are passed into the devcontainer.
   - `ROCM_PATH=/opt/rocm`, `HIP_PATH=/opt/rocm`, and `LD_LIBRARY_PATH` resolve cleanly to the new libs inside the container.
4. **Update host lock/device inventory:** Note both device indices (`ROCm0` / `ROCm1` via `HIP_VISIBLE_DEVICES=0` vs `1`), PCIe BDFs, and per-card NUMA nodes.

---

## 5. Mandatory Post-Reboot Verification & Acceptance Gates

Save all outputs to `/mnt/raid0/llm/tmp/gpu2-rocm63-window-20261208/post/` and fail closed if ANY gate fails:

| # | Gate | Command / Check | Pass Criterion |
|---|---|---|---|
| **G1** | **DDR5-5600 / DF-Interleave survived reboot** | `bash /mnt/raid0/llm/epyc-root/scripts/session/preflight_membw.sh` | **Fail-closed:** `>= 105 GB/s` (24T per NUMA node) and `>= 420 GB/s` (96T). If regressed, stop and check BIOS! |
| **G2** | **Both MI210s visible & healthy** | `rocm-smi --showid --showtemp --showpower --showmeminfo vram --showtopo` | Exactly **2** `gfx90a` MI210s, `64 GiB` HBM2e each, PCIe Gen4 x16 link width/speed, idle temps sane, distinct PCIe BDFs & recorded NUMA nodes. |
| **G3** | **Devcontainer sees both GPUs + ROCm ≥ 6.3** | Inside devcontainer: `cat /opt/rocm/.info/version` and `rocm-smi --showid` | Both MI210s visible inside container; `hip_VERSION >= 6.3` (either host `/opt/rocm` or verified Step A container). |
| **G4** | **Frozen `v11` binary integrity & load** | `bash /mnt/raid0/llm/epyc-root/scripts/session/verify_llama_cpp.sh` + `ldd /mnt/raid0/llm/kernels/production/gpu/llama-server` | Zero missing shared libraries; `verify_llama_cpp.sh` PASS; quick smoke on `HIP_VISIBLE_DEVICES=0` and `HIP_VISIBLE_DEVICES=1` separately. |
| **G5** | **Unmodified upstream `llama.cpp` HIP CMake gate** | Clean worktree off `origin/master` (`>= 0a59041a3`): `cmake -B build-hip -DGGML_HIP=ON -DAMDGPU_TARGETS=gfx90a -DCMAKE_BUILD_TYPE=Release` | Configure succeeds past `ggml-hip/CMakeLists.txt:55` (`>= 6.3`) and builds `llama-bench` cleanly. |
| **G6** | **Static VGPR/spill check (if host ROCm changed)** | Per [`rocm-upgrade-checklist.md`](rocm-upgrade-checklist.md) lines 40–44 | Verify `-fno-offload-lto` and compare VGPR/spill counts on `IQ4_XS`/`Q4_K`/`Q8_0` MMVQ vs ROCm `6.2` before unpinning `v11`/`v12` builds. |
| **G7** | **Thermal check under dual-card idle + sustained load** | `rocm-smi --showtemp` + host `DIMMA~F` sensors (`< 85°C` alarm) | Both cards and DIMMs remain safely within thermal envelope under brief dual-card smoke. |

---

## 6. Post-Install Stack Topology Target (Operator Approved 2026-12-08)

Once G1–G7 pass and the final `v12` kernel candidate is promoted:
- **`MI210 #0` (`HIP_VISIBLE_DEVICES=0`):** Always-resident Tier-1 frontdoor/worker (`Qwen4-35B-A3B` Q8_0, ~37 GiB HBM, ~27 GiB KV headroom, reasoning budget as specialist knob). Never disturbed by experimental loads.
- **`MI210 #1` (`HIP_VISIBLE_DEVICES=1`):** Dynamic on-demand GPU slot — loads/unloads vision/OCR, speech, cross-family/dense verifiers, future Colab fine-tuned models, or S1 kernel/model eval windows without impacting `MI210 #0`.
- **`EPYC 9655` (`96T` / `539 GB/s`):** Tier-2 heavy architect (`DeepSeek-V4.1-Flash` / `Q38FN` fallback).

---

## 7. Hand-Back Deliverable

When finished, leave a single JSON/markdown receipt at `/mnt/raid0/llm/tmp/gpu2-rocm63-window-20261208/HANDOFF_COMPLETE.md` recording:
1. G1–G7 pass/fail outputs (exact `preflight_membw.sh` GB/s, both MI210 BDFs + NUMA nodes, exact ROCm version / container tag).
2. Any `.devcontainer` or `LD_LIBRARY_PATH` changes applied.
3. Confirmation that `/mnt/raid0/llm/kernels/production/{cpu,gpu}` was untouched.
