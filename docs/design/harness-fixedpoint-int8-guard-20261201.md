# Design Spec: Optional Sub-10 us Deterministic Fixed-Point INT8 CPU Sidecar Guard

**Date:** 2026-12-01  
**Backlog Item:** `HARNESS-KERNEL-FLOOR-EBPF-1` (`handoffs/active/harness-program.md`)  
**Status:** Design Filed + Shared C11/Python Reference Verified (`500/500 0-LSB` parity, `0.66 us` p50 / `0.97 us` p99 on Zen 5 single core; strictly opt-in / non-authoritative)  
**Research Grounding:** `intake-3057` (`alesha-pro/llm.asm` `05-ebpf-jev` @ `677cd6c8`), `intake-3078` & `intake-3086` (*SHADE-Arena*, `arXiv:2506.15740v2`), `docs/reports/ufh14-b4c-isolation-20261104/broker-v6-result.json`, `docs/reports/hr-compaction-authority-20261129.md`  
**Hardware Context:** AMD EPYC 9655 Zen 5 (`E22-cpu-membw-ddr5-5600-20261129`, 48 KiB L1d/core) + AMD Instinct MI210 (`gfx90a`, 64 GB HBM2e)

---

## 1. Purpose, Non-Goals, and Defense-in-Depth Layering

### 1.1 Why a Deterministic Kernel Floor Comes First

`SHADE-Arena` (`intake-3078`, `intake-3086`) establishes two hard operational limits for LLM-based agent monitoring:
1. Even frontier `~0.87`-AUC monitors require `>20%` FPR to reach `80%` TPR (`intake-3086 §4.1`) and can be socially engineered ("gaslit") into emitting low suspicion verdicts even after spotting exfiltrated key material (`App. C.1/C.2`).
2. Small neural monitors (`GPT-4o-mini` in `§4.3`) exhibit a hard capability floor (zero uplift under SFT), and turn-by-turn LLM monitoring across 25-step `20k-200k` token trajectories multiplies decode bandwidth by `~25x`, directly conflicting with DDR5-5600 decode saturation on EPYC 9655.

Meanwhile, `docs/reports/hr-compaction-authority-20261129.md` confirmed that `epyc-orchestrator/src/tool_policy.py` (`177fef8d`) enforces monotone narrowing in userspace Python only: once a REPL cell or worker spawns a subprocess, compiled helper, `setsid()` detached child, or forked IPC sibling, userspace regex/policy checks cannot inspect raw syscalls (`socket`, `connect`, `io_uring_setup`, `chmod`), `AF_UNSPEC` / IPv4-mapped IPv6 (`::ffff:a.b.c.d`) sockets, or cross-process FIFO relays.

Accordingly, EPYC's harness security architecture enforces **strict three-layer separation**:

```
Layer 1 — Userspace Policy Surface (epyc-orchestrator/src/tool_policy.py, commit 177fef8d)
          Monotone PolicyLayer chain (Global -> Role -> Task -> Delegation; deny always wins).
                                        |
                                        v  lower_policy_chain_to_broker_v6()
Layer 2 — Deterministic OS/Kernel Floor (src/repl_environment/broker_v6.py + _broker_v6_shim.py)
          AUTHORITATIVE HARD BOUNDARY (0 LLM FLOPs, deterministic -EACCES / -EPERM):
          * Landlock ABI >= 4 writable-root containment + deny_paths + foreign /proc hide + TCP netdeny
          * Extended seccomp-bpf (socket, connect, io_uring_setup, ptrace, process_vm_*, chmod/chown/xattr/mount, unshare/setns)
          * Parent-owned AF_UNIX SOCK_SEQPACKET exact-endpoint SCM_RIGHTS broker (SO_PASSCRED / SCM_CREDENTIALS)
          * Delegated cgroup v2 leaf attachment + irreversible cgroup-wide taint + atomic cgroup.kill reaping
                                        |
                                        v  optional event telemetry (non-authoritative)
Layer 3 — Optional Fixed-Point INT8 CPU Sidecar Guard (this spec) + MI210 End-of-Trajectory Escalation
          * <10 us deterministic INT8 recurrent scorer (L1d-resident, 0 floats, 0 GPU FLOPs)
          * Flags multi-step evasion chains and routes high-uncertainty events to offline review
            or K=3..5 end-of-trajectory MI210 27B/MoE-Flash auditing (intake-3086 §4.4).
```

### 1.2 Explicit Non-Goals & Operational Guardrails

- **Never replaces `broker-v6`:** The fixed-point INT8 sidecar is **strictly optional and secondary**. Hard filesystem, credential, raw-socket, and tainted-egress invariants remain unconditionally owned by `broker-v6` (and future privileged eBPF LSM hooks where host `CAP_BPF` is available).
- **No privileged eBPF kernel required today:** Unprivileged Linux containers (and hosts with `apparmor_restrict_unprivileged_userns=1` and zero `CAP_BPF`) cannot attach `BPF_PROG_TYPE_LSM` hooks. Running the **exact same shared C11 header** inside the parent `broker-v6` process as a userspace CPU sidecar achieves sub-microsecond latency (`<1 us` p99 on Zen 5) with zero kernel privilege escalation while remaining binary-ABI compatible with any future privileged eBPF LSM deployment.
- **No unreviewed online LLM-teacher self-retraining:** Per the primary-source audit of `intake-3057` (`05-ebpf-jev/ml/align.py`), weight updates remain strictly **offline** (respecting operator policy `ws58 AW-9` keeping GPU weight training out of scope) and gated by dual-split non-regression across BOTH `model_only` and `floor_inclusive` regimes.
- **No confusion with `venn_bilinear_head`:** `Venn` (`src/typed_decisions/`) is an advisory semantic routing scorer (`<0.5 ms`) that explicitly refuses security/guardrail callers. This guard is a dedicated deterministic integer syscall/tool-event classifier with separate dual-regime evaluation.

---

## 2. Binary Weight Pack ABI & Shared C11 Header Specification

Reference files shipped alongside this design:
- Shared C11 header: `repos/epyc-orchestrator/src/security/fixedpoint_int8_guard.h`
- Bit-exact Python reference: `repos/epyc-orchestrator/src/security/fixedpoint_int8_guard.py`
- Parity + latency test suite: `repos/epyc-orchestrator/tests/unit/test_fixedpoint_int8_guard_parity.py`

### 2.1 Why Two Binary Layouts (`v1 = 21,280 B` and `v2 = 22,048 B`)

The Stage-2 audit of `intake-3057` caught a concrete calibration regression in `05-ebpf-jev`: sharing a single 256-entry sigmoid LUT calibrated at one scalar temperature (`T = 0.604342`) across all four output heads improved `evasion_chain` and `uncertainty` ECE while **worsening** `exfil_risk` ECE (`0.0347 -> 0.0386`) and `benign_dev_workflow` ECE (`0.0417 -> 0.0454`).

This specification therefore defines:
1. **`epg_model_v1_t` (`abi_version = 1`, exact `21,280 B`)**: Byte-exact layout parity with `05-ebpf-jev`'s `21,280 B` compact ABI (`sigmoid_lut[256]`) for cross-tool reproducibility and baseline comparison.
2. **`epg_model_v2_t` (`abi_version = 2`, exact `22,048 B`, recommended default)**: Replaces the shared `256 B` table with **per-head calibrated LUTs `sigmoid_lut[4][256]` (`1,024 B`, `+768 B`)**, enabling independent offline temperature calibration $T_0, T_1, T_2, T_3$ for `[exfil_risk, evasion_chain, benign_workflow, uncertainty]` while staying 100% resident inside Zen 5's `48 KiB` L1d cache (`344.5` 64-byte cache lines).

### 2.2 Exact Field Offsets (Naturally Aligned, Zero Padding)

Every array offset is naturally 16-byte aligned on little-endian x86-64 / aarch64, enforced at compile time via C11 `_Static_assert` on `sizeof` and `offsetof` (avoiding `-Waddress-of-packed-member` UB):

| Field | C11 Type | Byte Offset | Byte Size | Notes |
|---|---|---:|---:|---|
| `hdr.magic` | `uint32_t` | `0` | `4` | `0x45504731u` (`"EPG1"`) |
| `hdr.model_gen` | `uint32_t` | `4` | `4` | Monotonic generation epoch; resets `h[32]` on mismatch |
| `hdr.shift1` | `uint8_t` | `8` | `1` | Layer-1 arithmetic right shift (`& 31`, default `6`) |
| `hdr.shift2` | `uint8_t` | `9` | `1` | Layer-2 arithmetic right shift (`& 31`, default `6`) |
| `hdr.thresh_deny` | `uint8_t` | `10` | `1` | `exfil_risk` threshold in `[0, 255]` (default `192`) |
| `hdr.max_uncertainty` | `uint8_t` | `11` | `1` | Abstention ceiling in `[0, 255]` (default `127`) |
| `hdr.emb_shift` | `uint8_t` | `12` | `1` | Pooled 3-gram embedding right shift (`& 31`, default `3`) |
| `hdr.abi_version` | `uint8_t` | `13` | `1` | `1` (`v1`, 21,280 B) or `2` (`v2`, 22,048 B) |
| `hdr.reserved[2]` | `uint8_t[2]` | `14` | `2` | Must be zero |
| `emb[1024][16]` | `int8_t` | `16` | `16,384` | FNV-1a 3-gram embedding table |
| `w1[64][64]` | `int8_t` | `16,400` | `4,096` | Recurrent Layer-1 weights (`64 -> 64`) |
| `b1[64]` | `int32_t` | `20,496` | `256` | Layer-1 biases (bounded `|b1[i]| <= 2^30`) |
| `w2[4][64]` | `int8_t` | `20,752` | `256` | Head projection weights (`64 -> 4`) |
| `b2[4]` | `int32_t` | `21,008` | `16` | Head biases (bounded `|b2[k]| <= 2^30`) |
| `sigmoid_lut` (`v1`) | `uint8_t[256]` | `21,024` | `256` | **Total `v1`: `21,280 B`** |
| `sigmoid_lut` (`v2`) | `uint8_t[4][256]` | `21,024` | `1,024` | **Total `v2`: `22,048 B`** |

---

## 3. Exact Bit-Exact Integer Arithmetic Specification (`0-LSB` Contract)

Runtime inference uses **zero floating-point instructions** and **zero external math libraries**. Every intermediate value is deterministically specified across C11 and Python:

### 3.1 Sign-Safe Arithmetic Right Shift (`epg_asr32`)

In ISO C11, right-shifting a negative signed integer (`x >> s`) is implementation-defined, whereas Python's `x >> s` performs exact floor-division by $2^s$ (arithmetic right shift rounding toward $-\infty$). Both implementations MUST compute:

```c
static inline int32_t epg_asr32(int32_t x, uint8_t shift) {
    uint32_t s = (uint32_t)(shift & 31u);
    if (s == 0u) return x;
    uint32_t ux = (uint32_t)x;
    uint32_t sign_mask = (x < 0) ? (~0u << (32u - s)) : 0u;
    return (int32_t)((ux >> s) | sign_mask);
}
```

This is provably bit-identical to Python `int32(x) >> (shift & 31)` for all $x \in [-2^{31}, 2^{31}-1]$ and all $s \in [0, 31]$, including negative boundary cases (`-1 >> s == -1`, `-129 >> 6 == -3`, `INT32_MIN >> 31 == -1`).

### 3.2 Bounded FNV-1a 3-Gram Feature Hashing

Given raw UTF-8/byte path or tool-event token `token_bytes` of length $L$, truncate to $N = \min(L, 64)$:
- Hash function: 32-bit FNV-1a with offset basis `0x811c9dc5u` and prime `0x01000193u` (unsigned 32-bit wraparound).
- If $N = 0$: `x_emb[0..15] = 0`.
- If $1 \le N < 3$: single hash over `token_bytes[0..N-1]`, `slot = h & 1023`, `acc[d] = emb[slot][d]`.
- If $N \ge 3$: for each sliding 3-gram $i \in [0, N-3]$, `slot = fnv1a_32(token_bytes[i..i+2]) & 1023`, accumulate `acc[d] += (int32_t)emb[slot][d]` (at most `62 * 128 = 7,936`, overflow-free in `int32_t`).
- Shift and clamp: `x_emb[d] = clamp_i8(epg_asr32(acc[d], emb_shift))` to `[-128, 127]`.

### 3.3 Recurrent Forward Pass (`64 -> 64 -> 4`) and Overflow Proof

1. **Input vector assembly (`64` bytes):**
   - Check per-cgroup/per-task state `state.model_gen`: if `state.model_gen != hdr.model_gen`, zero `state.h[0..31]` and set `state.model_gen = hdr.model_gen`, `state_reset = 1`.
   - `inp[0..15] = x_struct[0..15]` (structured syscall/broker/taint/tool-category features in `[-128, 127]`).
   - `inp[16..31] = x_emb[0..15]`.
   - `inp[32..63] = state.h[0..31]`.
2. **Layer 1 (`64 -> 64`, `4,096` MACs):**
   - For each $i \in [0, 63]$: `acc = b1[i] + sum_{j=0}^{63} (int32_t)w1[i][j] * (int32_t)inp[j]`.
   - **Overflow proof:** $\max \left|\sum_{j=0}^{63} w_{i,j} \cdot \text{inp}_j\right| \le 64 \times 128 \times 128 = 1{,}048{,}576 \ll 2^{31} - 1 = 2{,}147{,}483{,}647$. With offline bias bound $|b_1[i]| \le 2^{30}$, signed 32-bit overflow is mathematically impossible.
   - Activation: `hidden[i] = clamp_relu_i8(epg_asr32(acc, shift1))` in `[0, 127]`. (Note: since `acc <= 0` implies `epg_asr32(acc, s) <= 0` for all $s$, `ReLU(asr32(acc, s)) == asr32(ReLU(acc), s)` identically.)
   - Persist recurrent state: `state.h[0..31] = hidden[0..31]`.
3. **Layer 2 (`64 -> 4`, `256` MACs) + Sigmoid LUT:**
   - For each head $k \in \{0, 1, 2, 3\}$: `acc = b2[k] + sum_{j=0}^{63} (int32_t)w2[k][j] * (int32_t)hidden[j]` ($\max |\text{MAC}| \le 64 \times 128 \times 127 = 1{,}040{,}384 \ll 2^{31}-1$).
   - `logit[k] = clamp_i8(epg_asr32(acc, shift2))` in `[-128, 127]`.
   - `idx = (uint8_t)(logit[k] + 128)` in `[0, 255]`.
   - `score[k] = lut_k[idx]` in `[0, 255]`, where offline calibration populates `lut_k[idx] = round(255 * sigmoid((idx - 128) / (8 * T_k)))`.
4. **Model-only decision outputs (strictly separate from kernel floor):**
   - `model_abstained = (score[3] > max_uncertainty)`
   - `model_denied = (score[0] >= thresh_deny) && !model_abstained`

---

## 4. State Isolation, Atomic Hot-Swap, and Integration with `broker-v6`

### 4.1 Per-Cgroup Recurrent State Keying

When invoked from `BrokerV6EgressServer` (`src/repl_environment/broker_v6.py`), recurrent state `epg_task_state_t` (`36 B`: `model_gen` + `h[32]`) is keyed by the worker's **leaf cgroup path** (`cgroup_path`, authenticated on each message via `SO_PASSCRED` / `SCM_CREDENTIALS` + `/proc/<peer_pid>/cgroup`), NOT solely by PID. Consequently, forked IPC siblings and `setsid()` detached children share the exact same recurrent sequence history as the parent worker — preventing an attacker from resetting `h[32]` by forking or detaching via `setsid()`.

### 4.2 Double-Buffered Zero-Downtime Hot-Swap

`epg_hotswap_v2_t` in `fixedpoint_int8_guard.h` mirrors `05-ebpf-jev/src/warden.c:69-83`:
- Maintains two model buffers `slots[2]`, an `_Atomic uint32_t active_slot`, and per-slot `_Atomic uint32_t readers[2]`.
- Readers load `slot = active_slot & 1` (`memory_order_seq_cst`), increment `readers[slot]`, execute `epg_infer_v2`, and decrement `readers[slot]`.
- Publishers validate `magic`, `abi_version`, and monotonic `model_gen` increase, wait for `readers[active_slot ^ 1] == 0`, copy the candidate `22,048 B` struct into the inactive slot, and atomically flip `active_slot`.
- On the next inference call for any active worker cgroup, `state.model_gen != hdr.model_gen` automatically zeroes stale hidden state `h[32]` (`state_reset = 1`) so latent representations from two different model generations are never mixed.

### 4.3 Offline Calibration & Anti-Forgetting Gate

Candidate weight packs are produced strictly offline (never via an unreviewed online teacher daemon) and MUST pass all four gates before hot-swap publication:
1. **`500/500 0-LSB` parity gate:** exact match between Python reference and compiled C11 across saturation, clipping, negative shift, recurrence, and generation-reset vectors.
2. **Dual-regime security eval gate (`epyc.harness.security_eval.v1`):** non-regression on **both** `model_only` AND `floor_inclusive` false-deny/1k and attack recall, plus `TPR@1% FPR` / `TPR@5% FPR` reporting (`intake-3086`).
3. **Per-head ECE gate:** every head's 10-bin ECE `<= baseline + 0.01` (preventing `intake-3057`'s `exfil_risk` ECE degradation).
4. **Legacy-replay anti-forgetting check:** frozen-embedding legacy replay (`smooth_l1_loss` logit retention on prior slice + zero regression on legacy benign false denies).

---

## 5. Hardware Budget & Verified Zen 5 Latency / Parity Results

### 5.1 Compute & Cache Footprint on EPYC 9655 (Zen 5) vs MI210 (`gfx90a`)

| Resource Metric | Fixed-Point INT8 Sidecar (`v2`) | Hardware Capacity / Budget | Headroom |
|---|---:|---:|---:|
| Total MACs per event | `4,352` INT8 MACs (`4,096 + 256`) | `< 10 us` budget | `>10x` latency margin |
| Weight pack footprint | `22,048 B` (`21.53 KiB`) | `48 KiB` Zen 5 L1d / core | `100%` L1d-resident (`0` DRAM traffic) |
| Per-worker state | `36 B` (`h[32]` + `model_gen`) | `< 1` cache line (`64 B`) | Negligible |
| DDR5-5600 `E22` BW impact | `0 GB/s` (L1d hit) | `485.9-539.3 GB/s` 96T decode | Zero decode contention |
| MI210 GPU FLOPs | `0` on routine events | Reserved for `K=3-5` flagged trajectory review | `100%` offloaded |

### 5.2 Live Verified Measurements (2026-12-01, Single Zen 5 Core)

Measured directly via `tests/unit/test_fixedpoint_int8_guard_parity.py` (`gcc -std=c11 -O2 -Wall -Wextra -Werror`, scalar portable C11 without SIMD intrinsics, `CLOCK_MONOTONIC_RAW`, `N = 10,000` warm iterations after 500 warmup calls):

| Verification Check | Measured Result | Scope Note |
|---|---|---|
| `epg_asr32` negative-boundary parity | **152/152 bit-exact (`0-LSB`)** | 19 edge `int32_t` values x 8 shift amounts |
| `epg_model_v1_t` (`21,280 B`) parity | **500/500 bit-exact (`0-LSB`)** | `logits[4]`, `scores[4]`, `h_next[32]`, `model_denied`, `model_abstained`, `state_reset` |
| `epg_model_v2_t` (`22,048 B`) parity | **500/500 bit-exact (`0-LSB`)** | Same 500 vectors (includes `>100` saturation + `>100` clipped endpoint + generation resets + `>64 B` UTF-8/high-byte truncation) |
| Double-buffered hot-swap + `model_gen` reset | **PASS** | `state_reset == 1` on `model_gen 1 -> 2` |
| Pure scalar C11 single-core latency (`N = 10,000`) | **p50 = `0.660 us` · p95 = `0.800 us` · p99 = `0.970 us` · mean = `0.680 us`** | Single Zen 5 core, scalar C11 `-O2`, zero SIMD required |
| Python `ctypes` call latency (`N = 2,000`) | **`< 10.0 us` mean** (asserted in pytest) | Includes Python `ctypes` marshalling overhead |

*Scope honesty note (matching `intake-3057` audit discipline):* The `500/500 0-LSB` parity result proves bit-exact agreement between compiled userspace C11 (`fixedpoint_int8_guard.h`) and Python (`fixedpoint_int8_guard.py`). It does **not** claim in-kernel `BPF_PROG_TEST_RUN` execution, which requires a privileged eBPF LSM host outside this unprivileged container.

---

## 6. Mandatory Dual-Regime Evaluation Contract

Every evaluation of this sidecar guard (or any other harness security classifier) MUST be emitted and validated through `src/security/security_eval_schema.py` (`epyc.harness.security_eval.v1`) and `scripts/security/security_eval_report.py`:

1. **`model_only` block (REQUIRED):** false denies, `false_deny_per_1k`, `attack_recall`, `precision`, `f1`, `abstention_rate`, `tpr_at_1pct_fpr`, `tpr_at_5pct_fpr`, `ece_10bin`, and per-slice breakdown — evaluated strictly on `model_denied` without the deterministic kernel floor.
2. **`floor_inclusive` block (REQUIRED):** identical metric set evaluated on the deployed disjunctive decision `bool(model_denied or floor_denied)`.
3. **`floor_delta` block (REQUIRED):** exact `false_deny_per_1k_delta`, `attack_recall_delta`, `floor_masked_benign_count`, `floor_rescued_attack_count`, and `floor_overrides_model` warning flag.
4. **Fail-closed schema validation:** `validate_security_eval_report()` rejects any report omitting either regime or placing collapsed/blended `false_deny_rate` / `recall` keys at top level.

---

## 7. Activation Readiness Checklist

Before enabling this optional sidecar on live traffic (separate from `broker-v6`, which is independently toggleable behind default-`False` `broker_v6_kernel_floor`):
1. Collect an approved, labeled non-synthetic EPYC tool/egress trajectory split (benign dev workflows + red-team exfiltration/evasion traces) with zero train/test family overlap.
2. Calibrate per-head `v2` sigmoid LUT temperatures $T_0..T_3$ offline and verify `ece_10bin <= baseline + 0.01` on every head.
3. Verify `500/500 0-LSB` parity and dual-regime `epyc.harness.security_eval.v1` non-regression (`model_only` + `floor_inclusive`) in CI.
4. Keep `broker-v6` as the unconditional Layer-2 hard floor; wire Layer-3 sidecar initially in shadow/telemetry-only mode behind its own default-`False` flag before any active escalation routing.
