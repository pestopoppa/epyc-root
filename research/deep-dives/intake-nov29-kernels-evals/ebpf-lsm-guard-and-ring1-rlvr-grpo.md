# Kernel-Boundary eBPF LSM Guard, Ring -1 Bare-Metal Hypervisor Inference, and RLVR/GRPO Verification Mechanics

**Entries covered:** `intake-3057`, `intake-3058`, `intake-3077`  
**Date:** 2026-11-29 · **Verification:** `dive-verified` (primary source files and arXiv HTML retained under `/mnt/raid0/llm/state/vidya/raw-anchors`)  
**Target EPYC subsystems:** `harness-program.md`, `eval-tower-program.md`, `benchmark-suites.md`, `cpu-decode-roofline-program.md`, `autokernel-loop.md`, `reviewer-control-plane.md`

---

## 1. Executive Summary & Provenance Matrix

This synthesis consolidates a Stage-2 primary-source audit of **three complementary systems and RL verification sources**: two subprojects from Alexey Fateev's `alesha-pro/llm.asm` repository (`05-ebpf-jev` — a `21,280`-byte INT8 recurrent neural guard executing inside five Linux `6.12.118` eBPF LSM hooks [`intake-3057`], and `04-ring1-kernel-surgeon` — a `75,424`-byte bare-metal AMD SVM Type-1 hypervisor running GRPO-tuned `MiniCPM5-2B` beneath Linux 5.15 [`intake-3058`]) together with the canonical GRPO origin paper, Shao et al.'s *DeepSeekMath* (`arXiv:2402.03300v3`, `intake-3077`).

| Intake ID | Source (Exact Revision Pin) | Type | Expansion / Relation | Read Depth | Retained Raw Artifacts | Core Takeaway for EPYC |
|---|---|---|---|---|---|---|
| `intake-3057` | `alesha-pro/llm.asm` (`05-ebpf-jev` @ `677cd6c893ae884842c21d3776f44d4b0663148d`) | repo | `input` | `FULL` | `README.md`, `eval_report.md`, `ebpf_jev.bpf.c`, `ebpf_jev_common.h` | Enforces deterministic egress floor + cgroup taint + `21,280 B` INT8 RNN below the agent runtime at **`5.65 µs` hook p50** (`12.25 µs` p99); catches critical README-vs-eval omissions (deployed floor raises false denies `0 → 500/1,000` identically across all models; shared `T=0.604342` worsened `exfil_risk` ECE `0.0347 → 0.0386`). |
| `intake-3058` | X post (`intake-3058`) → `llm.asm/04-ring1-kernel-surgeon` @ `677cd6c8` | blog | `input` | `FULL` | `README.md`, `eval_model.py`, `grpo_minicpm5_2b.yaml`, `llm_engine.c`, `surgeon.c`, `verify_stage3.py`, X HTML | Demonstrates a crisp **3-tier cached executable verifier** (schema+Capstone → contract → QEMU/KVM + SQLite cache + asymmetric `-2.0/+1.0` rewards), but X post misattributes SFT's `+79.51 pp` (`16.39% → 95.90%`) to GRPO (`+1.64 pp` / `+2/122`, McNemar `p=0.50`), evaluates BF16 CUDA rather than Q4_K_M Ring `-1`, injects cooperative `VMMCALL` hints, and uses FP32-activation AVX2 kernels strictly dominated by `llama.cpp` v10. |
| `intake-3077` | Shao et al. (2024), *DeepSeekMath* (`arXiv:2402.03300v3`) | paper | `expanded_from: intake-3058` | `FULL` | `arxiv_2402.03300v3.html` (`dfcd357c9f12`, 464,869 B) | Origin of critic-free GRPO (`Eq. 3–4`, `k3` positive direct-loss KL, `GRPO+PS > GRPO+OS > Online RFT > RFT`); proves RL improves **`Maj@K` not `Pass@K`** (`Fig 7`, distribution sharpening) and flags ~20% human PRM label noise; mechanistically explains `intake-3058`'s `G=4` zero-variance collapse (`84.6%` all-pass groups). |

**Four Cross-Cutting Conclusions for EPYC:**
1. **Kernel-level isolation (`05-ebpf-jev` / `broker-v6`) is the direct architectural answer to LLM monitor ceilings (`SHADE-Arena`, `intake-3078`/`3086`).** Userspace Python tool guards (`tool_policy.py`, `BASH_DENY`) cannot inspect compiled child binaries, `AF_UNSPEC` sockets, or sibling-process pipes; moving the invariant floor to OS/kernel hooks turns covert exfiltration into deterministic `-EPERM` refusals at `~6 µs` and `0` LLM tokens.
2. **Never let a deterministic floor mask model calibration (dual reporting is mandatory).** `05-ebpf-jev`'s README reported only model-only false denies (`0.0000/1,000`), omitting `eval_report.md`'s floor-inclusive table where the deployed kernel floor causes `500.0000/1,000` benign false denies identically for rule, GBDT, MLP, and RNN models.
3. **Zero CPU/GPU kernel transfer from `04-ring1-kernel-surgeon/hv/llm_engine.c`, high verification-architecture transfer.** EPYC's `llama.cpp` v10 (`production-consolidated-v10`) already runs `block_q8_K` + AVX-512 VNNI `vpdpbusd` on Zen 5 EPYC 9655 and `mmq` `Q8_1`/MFMA on MI210 `gfx90a`, strictly dominating `llm_engine.c`'s FP32-activation AVX2 dot and scalar-dequant `PREFILL_B=16`. Conversely, the **3-tier cached executable verifier** transfers immediately to `eval-tower-program.md` (`W-23`/`AP-27`, `EV-10b`, `EV-30`).
4. **Weight training stays OUT OF SCOPE (`ws58` `AW-9`), while four zero-training measurement primitives from `DeepSeekMath` transfer immediately:** `Maj@K` vs `Pass@K` separation (`EV-25`, `RUS-3`), dense step-level verification over terminal-only oracles (`EV-10b`, `ETV-T2`), noisy-judge skepticism (`EV-30`, `EV-JUDGE-FPR-1`), and a pre-registered reopen checklist (SFT/RFT baseline first, zero-variance group-rate logging, serving-quant paired evaluation) if training is ever re-authorized on MI210.

---

## 2. Primary-Source Deep Audits

### 2.1 `intake-3057`: `alesha-pro/llm.asm` — `05-ebpf-jev` (21 KB INT8 Recurrent LSM Guard)

- **Repository & Revision Comparison:** `https://github.com/alesha-pro/llm.asm` (MIT license), audited at HEAD **`677cd6c893ae884842c21d3776f44d4b0663148d`** (2026-11-29T19:35:28Z, 33 commits ahead of `9389c88db493ead23452df29b2c9be21594065ce`).
  - **What `677cd6c8` hardened over `9389c88`:** Added 5th LSM hook **`lsm/socket_sendmsg`** (blocks unconnected UDP `sendto`/`sendmsg` identically to `connect`), **`--cgroup-taint`** (`cgroup_state_map` propagating `protected_open_count`, `last_protected_ns`, `model_gen`, and `h[32]` across sibling processes, pipes/FIFOs, and `setsid` children), hardened **`read_sockaddr()`** (resolves `AF_UNSPEC` via `skc_family`, handles RFC 2133 24-byte `sockaddr_in6`, normalizes `::ffff:a.b.c.d` to IPv4, fails closed `dk.family = 0xffff → dst == 2` on unparseable addresses when tainted), repeatable **`--allow-dst addr:port`**, **`/work` mount-namespace isolation** (`unshare -m`, `umount -l /work`, `ro,mode=0700` tmpfs), 12-check hardening regression suite (`verify_hardening.py`), 20-check egress preflight (`verify_egress_preflight.py`), and three live agent arenas (`demo/pi-arena`, 4-GPU `demo/pi-swarm`, offline `unshare -Urn` `demo/pi-egress`).
  - **Unchanged between `9389c88` and `677cd6c8`:** `ml/out/ebpf_jev_model.bin`, `eval_report.md`, `eval_metrics.json`, `parity_vectors.json`.

#### Exact Fixed-Point Architecture, ABI & Verifier Profile
- **Weight ABI (`bpf/ebpf_jev_common.h:6-15`, compile-time asserted at exactly `21,280 bytes`):**
  - Header `16 B` (`magic=0x4A455631`, `model_gen`, `shift1=6`, `shift2=6`, `thresh_deny=192`, `max_uncertainty=127`, `emb_shift=3`, `reserved[3]`)
  - `emb[1024][16]` (`int8_t`, `16,384 B`): FNV-1a 3-gram hash (`& 1023`) over bounded filename (`<=64 B`), pooled, right-shifted by `emb_shift=3`, clamped `[-128, 127]`
  - `W1[64][64]` (`int8_t`, `4,096 B`) + `b1[64]` (`int32_t`, `256 B`)
  - `W2[4][64]` (`int8_t`, `256 B`) + `b2[4]` (`int32_t`, `16 B`)
  - `sigmoid_lut[256]` (`uint8_t`, `256 B`): calibrated with single shared temperature `T = 0.604342` (`rint(255 * sigmoid([-128..127]/(8*T)))`).
  - Comparators: `stateless_mlp.bin` = `21,280 B`; `ebpf_jev_gbdt.bin` = `1,284 B` (32 depth-4 oblivious trees).
- **Recurrent State & Fixed-Point Math (`bpf/ebpf_jev_common.h:59-95`, `ml/fixed_point.py:24-38`):**
  - `in[64] = concat(x[32], h_prev[32])`, where `h[32]` persists per-task in `BPF_MAP_TYPE_TASK_STORAGE` (inherited on `lsm/task_alloc` across `fork()`/`execve()` and generation-checked against `model_gen`).
  - Unsigned `__u32` accumulation → cast to `__s32` → ReLU + arithmetic right shift `>> (shift1 & 31)` → clamp `[0, 127]`; `h_next = hidden[0..31]`. Layer 2 (`64 → 4`) → `clamp_byte((__s32)acc >> (shift2 & 31))` → `sigmoid_lut[(logit + 128) & 255]` producing 4 heads: `[exfil_risk, evasion_chain, benign_dev_workflow, uncertainty]`.
  - **Atomic hot-swap (`src/warden.c:69-83`, `bpf/ebpf_jev.bpf.c:21,294-326`):** Double-buffered `models_map[2]` + `__ATOMIC_SEQ_CST` `active_slot` + `readers` spinwait; zero BPF program reload (`bpftool` program IDs unchanged in `verify_demo.py:71-80`).
- **Linux `6.12.118` eBPF Verifier Budget (limit `1,000,000` insns; 0 floats, 0 tail calls):**
  - Hardened 6-program set (`677cd6c8`, `README.md:88-95`): `task_alloc` **91**, `tp_btf/sched_process_fork` **167**, `bprm_check_security` **6,192**, `file_open` **6,246**, `socket_sendmsg` **22,578**, `socket_connect` **23,125** (all `<2.4%` of verifier ceiling; at `9389c88`, 4-hook counts were `74 / 5,775 / 6,035 / 21,457`).
- **Live Kernel Latency (`README.md:66-74`, `src/latency.c`; `10,000` UDP `connect(127.0.0.1:19998)` calls in 2-vCPU KVM, `CLOCK_MONOTONIC_RAW`, author-reported — no JSON committed):**

| Guard Implementation | Hook p50 | Hook p99 | Full Syscall p50 |
|---|---|---|---|
| `noop` | `0.65 µs` | `0.72 µs` | — |
| `rule_fsm` | `1.07 µs` | `1.14 µs` | — |
| `oblivious_gbdt` (`1,284 B`) | `2.81 µs` | `3.06 µs` | — |
| `stateless_mlp` (`21,280 B`) | `5.34 µs` | `11.94 µs` | — |
| **`recurrent_jev` (`21,280 B` INT8)** | **`5.65 µs`** | **`12.25 µs`** | **`11.95 µs`** |

#### Four Critical Audit Discrepancies Caught in Primary Source

1. **Model-Only vs Deployed Floor-Inclusive Discrepancy (`ebpf_jev.bpf.c:285,323-325` vs `ml/out/eval_report.md:9-15`):**
   - The live BPF hook enforces `bool floor = dst == 2 && st->protected_open_count;` and denies whenever `dst == 2 && (floor || (scores[0] >= thresh_deny && scores[3] <= max_uncertainty))`.
   - On `3,840` synthetic held-out workflows (24 disjoint families × 16 reps × 10 cases):
     - **Model-only (README table):** `recurrent_jev` reaches **`0.0000` false denies / 1,000 benign** and **`0.7500` recall** (`+25 pp` over `stateless_mlp`/`oblivious_gbdt` at `0.5000`, entirely from separating `persistent` [100% denied] vs `clean` [0% denied] via `h[32]`; 20% overall abstention, 100% on identical-observation `ambiguous_*` slices).
     - **With deployed kernel floor (`eval_report.md:11-15`, omitted from README):** **`rule_fsm`, `oblivious_gbdt`, `stateless_mlp`, and `recurrent_jev` ALL get IDENTICAL `500.0000` false denies / 1,000 benign and `1.0000` recall**, because the deterministic floor overrides the neural head on 3 of 6 benign slices (`clean`, `stale_git`, `ambiguous_allow` = `500/1,000`)!
2. **Risk ECE & Evasion F1 Discrepancy (README vs `eval_report.md` / `eval_metrics.json`):**
   - `README.md:62` prints `recurrent_jev` **ECE = `0.025`** and **Evasion F1 = `0.947`**.
   - `ml/out/eval_report.md:15,38` and `eval_metrics.json` actually report **`exfil_risk` ECE `0.0347 [0.0294, 0.0403] → 0.0386 [0.0325, 0.0454]`** (the single shared temperature `T = 0.604342` **worsened** `exfil_risk` ECE by `+0.0039` and `benign_dev_workflow` ECE `0.0417 → 0.0454`, while improving `evasion_chain` `0.0208 → 0.0148` and `uncertainty` `0.0134 → 0.0025` — note the 4-head after-mean is `0.0253`!) and **`evasion_chain` F1 = `0.9740 [0.9564, 0.9903]`** (`exfil_risk` F1 = `0.8879`). On the separate `1,536`-workflow application holdout (`eval_report.md:132`), model-only metrics are `0.0000` FD/1k, `1.0000` recall, Risk ECE `0.0025 [0.0024, 0.0026]`.
3. **500/500 Bit-Exact 0-LSB Parity Scope (`eval_report.md:115`):** README claims 500/500 bit-exact parity across Python, userspace C, and live in-kernel eBPF, whereas `eval_report.md:115` clarifies that the 500 vectors (251 hidden-state saturation + 369 clipped endpoint cases) validate **compiled userspace C callbacks** sharing `ebpf_jev_common.h` — there is no 500-vector `BPF_PROG_TEST_RUN`; live BPF execution is tested via end-to-end KVM suites (`verify.py`, `verify_demo.py`, `verify_hardening.py`).
4. **Purely Synthetic Offline Evaluation (`ml/generate_dataset.py`):** All `3,840` + `1,536` workflows are synthetically generated from 4 tool catalogs; no quantitative pass/bypass report is committed for the live `pi-swarm` / `pi-egress` red-team arenas.

---

### 2.2 `intake-3058`: X Post (`intake-3058`) → `llm.asm/04-ring1-kernel-surgeon`

- **Sources:** Alexey Fateev's X post (`https://x.com/superalesha/status/2126420450737610808`, 2026-11-27T20:58:37Z; reception-only counters 674k views / 7.9k likes) backed by `alesha-pro/llm.asm/04-ring1-kernel-surgeon/` @ `677cd6c893ae884842c21d3776f44d4b0663148d` (unchanged since `9389c88`).
- **Bare-Metal Architecture (`README.md`, `ARCHITECTURE.md`, `hv/`):**
  - **`75,424 B`** freestanding ELF (`build/surgeon.elf`): NASM (`boot.asm`, `svm_asm.asm`, `ap_trampoline.asm`) + zero-libc/zero-libm C (`-ffreestanding -nostdlib`).
  - Fast-path `#VMEXIT` compiled `-mno-mmx -mno-sse -mno-sse2 -mno-avx -mno-red-zone`; `XSAVE`/`XRSTOR` isolates guest vector state around Ring `-1` AVX2+FMA+F16C inference (`hv/surgeon.c:296-311`).
  - AMD SVM + NPT (`hv/npt.c`) unmaps (`Present=0`, carved from Linux E820) the hypervisor ELF (`0x200000..0x3FFFFF`), 64 MiB KV/runtime arena (`0x70000000..0x73FFFFFF`), and 2 GiB read-only NVDIMM `.r1m` model (`0x100000000`, `MiniCPM5-2B Q4_K_M`, 42 layers, `dim=2048`, `16Q/2KV`, `vocab=130,560`, `R1M_MAX_SEQ=512`), executed across a **24-core LAPIC SMP pool** (`hv/smp.c`) while Linux 5.15 runs on BSP CPU 0.
- **Training Pipeline & 3-Tier Verifier (`dataset/`, `training/`, `verifier/kvm_verifier.py`):**
  - **Dataset:** `600` synthetic x86-64 fault scenarios split with zero family overlap (`356 train / 122 val / 122 test`): `160` `#PF`, `150` `#DE`, `140` `#UD`, `75` `PASS_TO_LINUX`, `75` `HALT_FOR_DUMP`.
  - **Stage 1 (KVM-Filtered Distillation + SFT):** DeepSeek API (`deepseek-flash` / `deepseek-v4-pro`) teacher answers filtered by `KVMVerifier` (`<think>` stripped) → LoRA SFT (`r=16, α=32, dropout=0.05`, all 7 attention/MLP projections, 3 epochs, `lr=2e-4`, `bf16`, eff. bs 16) on `MiniCPM5-2B`, merged into BF16.
  - **Stage 2 (GRPO, `grpo_minicpm5_2b.yaml`):** Starts from merged SFT checkpoint; **`40` steps**, **`G=4` generations/prompt**, `max_prompt_length=1024`, `max_completion_length=64`, LoRA `r=16` (`α=32`), **`beta=0.08`**, `temp=0.95`, `top_p=0.95`, `lr=5e-6`, `per_device_train_batch_size=4`, `grad_accum=2`, 2 GPUs.
  - **3-Tier `KVMVerifier`:** L1 strict 3-line schema + zero `<think>` + Capstone static x86-64 disassembly safety check (rejects jumps/calls/privileged/memory operands); L2 safety contract policy; L3 single-level QEMU/KVM Linux 5.15 guest executing the candidate patch in Ring 0 (`surgeon_bench.ko`) verifying canary/lock/return/boot_id/uptime, with **SQLite cache** keyed on `(env_ver, scenario_id, action, patch_hex)` and asymmetric rewards: **`+1.0` pass, `0.0` excess halt, `-1.0` wrong safe action / L1 / L3 fail, `-2.0` dangerous `PATCH_BYTES` or KVM crash/timeout**.

| Checkpoint (`04-ring1-kernel-surgeon/README.md:29-40`, `n=122` test / `122` val) | Test Pass@1 | Val Pass@1 | Avg Reward | Dangerous Continue | Excess Halt |
|---|---|---|---|---|---|
| **Base (`bf16`)** | `16.39%` (`20/122`) | `16.39%` (`20/122`) | `-0.5984` | `8.20%` (`10`) | `7.38%` (`9`) |
| **SFT (LoRA merged)** | **`95.90%`** (`117/122`) | `97.54%` (`119/122`) | `+0.9180` | **`0.00%`** (`0`) | **`0.00%`** (`0`) |
| **GRPO (KVM-verified RL)** | **`97.54%`** (`119/122`) | **`98.36%`** (`120/122`) | **`+0.9508`** | **`0.00%`** (`0`) | **`0.00%`** (`0`) |

#### Five Critical Audit Catches in `intake-3058`

1. **SFT-vs-GRPO Attribution Error in X Post:** The X post credits *"this GRPO checkpoint hits 97.54% pass@1 with 0 dangerous patches (vs 16.39% on base)"* while omitting SFT entirely. In reality, **KVM-filtered DeepSeek distillation + SFT delivered `+79.51 pp` (`16.39% → 95.90%`) and already drove dangerous continues `10 → 0` and excess halts `9 → 0`**. GRPO added only **`+2/122` test (`+1.64 pp`)** and **`+1/122` val (`+0.82 pp`)** — statistically indistinguishable from noise at `n=122` (McNemar exact two-sided `p = 0.50` even under best-case 2–0 discordance).
2. **Eval-Precision & Runtime Mismatch (`training/eval_model.py:41-47`):** The `97.54%` (`119/122`) benchmark loads the merged checkpoint via HuggingFace `AutoModelForCausalLM.from_pretrained(..., torch_dtype=torch.bfloat16, device_map="cuda:0")`. **It was NEVER measured on the Q4_K_M `.r1m` bare-metal Ring `-1` engine**, which is only smoke-tested across 8 bare-metal checks / 5 live fault triggers (`pf`, `de`, `ud`, `extable`, `danger`) in `scripts/verify_stage3.py`.
3. **`11.1 s` Provenance & Uncalibrated TSC Divisor (`hv/surgeon.c:308`):** `11.1 seconds` appears **only** in the X post caption (absent from the repo), and `hv/surgeon.c:308` computes `elapsed_ms = (uint32_t)(dt_tsc / 2300000ULL)` with a hardcoded `2.3 GHz` constant rather than calibrated TSC/PIT/APIC frequency.
4. **Cooperative `VMMCALL` Context-Hint Injection (`hv/surgeon.c:228-249`, `guest/crash_mod/surgeon_crash.c:40-152`):** The live guest crash module explicitly hands Ring `-1` its `R1ContextHint` (`lock_held`, `irq_ctx`, `side_effect`, `extable`, `contract`, `log_tail`) via `VMMCALL` *before* triggering the fault; without it, `hv/surgeon.c` falls back to hardcoded vector-based prose stubs rather than introspecting Linux kernel spinlocks or IRQ state.
5. **Freestanding Engine Microarchitecture (`hv/llm_engine.c:122-232,283-334`):** `dot_q4_K_f32` / `dot_q6_K_f32` dequantize weights to FP32 on the fly and multiply against FP32 activations (`_mm256_fmadd_ps`) with **no `Q8_K` activation quantization and no `vpmaddubsw`/VNNI**; `PREFILL_B=16` scalar-dequantizes one 256-weight superblock to stack `float wbuf[256]` and accumulates across `__m256 acc[16]` (forcing register spills on 16-`ymm` x86-64 AVX2).

---

### 2.3 `intake-3077`: Shao et al. (2024), *DeepSeekMath* (`arXiv:2402.03300v3`) — GRPO Origin

- **Authors:** Zhihong Shao, Peiyi Wang, Qihao Zhu, Runxin Xu, Junxiao Song, Xiao Bi, Haowei Zhang, Mingchuan Zhang, Y.K. Li, Y. Wu, Daya Guo (DeepSeek-AI; `v3` Apr 27, 2024; previously referenced 16 times in `intake_index.yaml` with no standalone entry).

#### Exact GRPO Formulation (`§4.1`, `Eq. 1–4`, `Eq. 19–21`, `Algorithm 1`)
- **Critic-Free Group Baseline (`Eq. 3`):** Replaces PPO's policy-sized learned value network $V_\psi$ by sampling $G$ outputs $\{o_1, \dots, o_G\} \sim \pi_{\theta_{\text{old}}}(O \mid q)$ per prompt and computing group-standardized advantages:
  - **Outcome Supervision (`GRPO+OS`, `§4.1.2`):** $\hat{A}_{i,t} = (r_i - \text{mean}(\mathbf{r})) / \text{std}(\mathbf{r})$ applied uniformly to all tokens in $o_i$.
  - **Process Supervision (`GRPO+PS`, `§4.1.3`):** Math-Shepherd step-level RM scores normalized globally across all steps in the group; each token receives cumulative future normalized step reward $\hat{A}_{i,t} = \sum_{\text{index}(j) \ge t} \widetilde{r}_i^{\text{index}(j)}$.
- **Direct-Loss Unbiased Positive KL (`Eq. 4`, `Eq. 21`):** Uses Schulman's (2020) `k3` estimator $\mathbb{D}_{\text{KL}}[\pi_\theta \| \pi_{\text{ref}}] = \frac{\pi_{\text{ref}}}{\pi_\theta} - \log \frac{\pi_{\text{ref}}}{\pi_\theta} - 1 \ge 0$ directly in the loss (not subtracted from rewards as in PPO `Eq. 2`), yielding exact single-update ($\mu=1$) gradient coefficient $GC_{\text{GRPO}} = \hat{A}_{i,t} + \beta (\frac{\pi_{\text{ref}}}{\pi_\theta} - 1)$ (`Eq. 21`). *(Minor source label slip caught: Algorithm 1 Line 11 cites "Equation 21" where it means the GRPO objective `Eq. 3`/`19`.)*
- **Iterative GRPO (`§4.1.4`, `Algorithm 1`):** Periodically resets $\pi_{\text{ref}} \leftarrow \pi_\theta$ and continually retrains the RM on fresh policy rollouts mixed with **`10%` historical replay** (`2` outer rounds in `Fig 6`, largest gain at iteration 1).

#### Verified Pipeline Progression & Unified RL Findings (`Tables 2–10`, `Figs 5–7`)
- **Pre-training (`§2`, `§5.1`, `Tables 2–9`):** `DeepSeekMath-Base 7B` continues `DeepSeek-Coder-Base-v1.5 7B` for `500B` tokens (`56%` 120B Common Crawl math corpus + `20%` GitHub code + `10%` arXiv + `10%` EN/ZH CC + `4%` AlgebraicStack), beating Minerva 540B on MATH (`36.2%` vs `33.6%`) and GSM8K (`64.2%` vs `58.8%`) at `77×` fewer parameters. Ablations (`Tables 6–9`) show **code training boosts math reasoning** (one-stage code+math prevents HumanEval forgetting `29.3%` vs `12.2%`), while **arXiv-only corpora (`MathPile` 8.9B / `ArXiv-RedPajama` 28.0B) fail to improve and degrade** GSM8K, MATH, MMLU-STEM, and miniF2F (`21.7% → 16.4%/11.9%`).
- **SFT (`776K` examples) → GRPO (`144K` EN CoT GSM8K+MATH ONLY, `G=64`, `beta=0.04`, `lr=1e-6`, `bs=1024`, `max_len=1024`, `μ=1`):**

| Model (7B, Top1 unless noted) | GSM8K (CoT, ID) | MATH (CoT, ID) | MGSM-zh (OOD) | CMATH (OOD) | GSM8K+Py (Tool, OOD) | MATH+Py (Tool, OOD) |
|---|---|---|---|---|---|---|
| **DeepSeekMath-Base 7B** (`Tables 2–3`) | `64.2%` | `36.2%` | — | `71.7%` | `66.9%` | `31.4%` |
| **DeepSeekMath-Instruct 7B (SFT)** (`Table 5`) | `82.9%` (`+18.7`) | `46.8%` (`+10.6`) | `73.2%` | `84.6%` (`+12.9`) | `83.7%` (`+16.8`) | `57.4%` (`+26.0`) |
| **DeepSeekMath-RL 7B (GRPO)** (`Table 5`) | **`88.2%`** (`+5.3`) | **`51.7%`** (`+4.9`) | **`79.6%`** (`+6.4`) | **`88.8%`** (`+4.2`) | **`86.7%`** (`+3.0`) | **`58.8%`** (`+1.4`) |
| **Self-Consistency@64 (RL)** (`Abstract`) | — | **`60.9%`** | — | — | — | — |

- **Four Core Empirical Insights (`§5.2`, `Eq. 5`, `Table 10`, `Figs 5–7`):**
  1. **Unified gradient paradigm (`Eq. 5`, `Table 10`):** SFT, RFT, DPO, Online RFT, PPO, and GRPO share one policy-gradient structure differing only in data source $\mathcal{D}$, reward function $\pi_{\text{rf}}$, and signed/unsigned gradient coefficient $GC$.
  2. **Strict empirical hierarchy (`Fig 5`, 1.3B):** **`GRPO+PS > GRPO+OS > Online RFT > RFT`** — online sampling beats offline once $\pi_\theta$ diverges from $\pi_{\text{sft}}$, signed negative penalties beat positive-only RFT, and step-level process rewards beat terminal outcome rewards.
  3. **Why RL Works (`Fig 7`, `§5.2.2`):** On GSM8K and MATH ($T=0.7$), **RL boosts `Maj@K` but NOT `Pass@K`** — sharpening the output distribution by elevating correct TopK responses rather than expanding fundamental capability.
  4. **Noisy-reward fragility (`§5.2.3`):** All `Eq. 5` methods fully trust reward labels, yet even human-curated `PRM800K` carries **~20% incorrect annotations**, motivating uncertainty-aware rewards and weak-to-strong alignment.

---

## 3. Mechanistic Bridge: Why `intake-3058` Saw SFT `+79.51 pp` vs GRPO `+1.64 pp`

Applying `DeepSeekMath` (`intake-3077`) directly to `04-ring1-kernel-surgeon` (`intake-3058`) explains the entire learning curve mathematically:
1. **Stage-1 distillation WAS teacher-RFT:** Filtering DeepSeek API completions through `KVMVerifier` before LoRA SFT lifted pass@1 `+79.51 pp` (`16.39% → 95.90%`) and already drove dangerous continues to `0`.
2. **Zero-variance group collapse at `G=4` near ceiling:** At `95.90%` SFT pass@1, sampling only `G=4` completions per prompt makes all 4 pass identically with probability $0.959^4 = \mathbf{84.6\%}$, driving $\text{std}(\mathbf{r}) = 0 \implies \hat{A}_{i,t} = 0$ and **zero policy gradient on ~85% of prompts** (contrast DeepSeekMath's `G=64` over `144K` prompts at `46.8%` MATH starting accuracy).
3. **Minimal drift + `Maj@K`-vs-`Pass@K` ceiling:** Running only `40` steps at `lr=5e-6` and tight `beta=0.08` (2× DeepSeekMath's `0.04`) keeps $\pi_\theta \approx \pi_{\text{sft}}$ (the regime where `§5.2.1` observes online RL ≈ offline RFT), and at `95.9%` pass@1 almost no TopK-to-Top1 sharpening headroom remains (`+2/122`, McNemar `p=0.50`).

---

## 4. Concrete Grounding in EPYC Infrastructure & Dual-Hardware Lens

### 4.1 Security Boundary Transfer (`intake-3057` → `harness-program.md`)
- **Verified EPYC baseline:** `epyc-orchestrator/src/tool_policy.py` (`177fef8d`) enforces userspace monotone narrowing; `docs/reports/hr-compaction-authority-20261129.md` confirmed `tool_registry.py`, `approval_gate.py` (default-off), and `repl_environment/context.py` are purely userspace Python with no OS/kernel enforcement beneath child processes; `scripts/coordination/taskflow/harness/local_llm.py:47-54` regex `BASH_DENY` was already bypassed once (`r8g fix 2`); `harness-program.md:515-520` (`broker-v6-result.json`) verified Landlock + seccomp + exact-IPv4 egress broker offline (`deployment_ready: false`, not wired to live REPL).
- **Operator-review proposals:**
  1. **Promote `broker-v6` (Landlock + seccomp + exact-IPv4 broker) + `EV-33` (`bwrap --unshare-net`) to the live REPL/worker invariant floor** (with optional cgroup-taint eBPF LSM on privileged hosts), leaving userspace `tool_policy.py` as defense-in-depth — directly closing the covert-egress gap proven by `SHADE-Arena` (`intake-3078`/`3086`).
  2. **Reuse the shared-header fixed-point INT8 + LUT pattern** (`ebpf_jev_common.h` 0-LSB NumPy↔C parity) for any sub-10 µs deterministic CPU-side classifier/guard (e.g., degenerate-decode guard or fast pre-filter).
  3. **Require dual reporting (model-only vs floor-inclusive)** on any guarded classifier so a deterministic safety floor never conceals false-deny rates (`0` vs `500/1,000`).

### 4.2 Dual-Hardware Kernel & Training Assessment (Zen 5 EPYC 9655 + Single 64 GB MI210 `gfx90a`)
- **CPU Kernel Assessment (EPYC 9655, 96 cores, AVX-512 + AVX-512 VNNI, `production-consolidated-v10`):** **Zero kernel transfer from `04-ring1-kernel-surgeon/hv/llm_engine.c`.** Production `llama.cpp` v10 (`ggml-cpu/arch/x86/quants.c:2147,2535`, `repack.cpp:1464,2042`, `iqk_gemm_kquants.cpp`) already quantizes activations to `block_q8_K` (pre-summed `bsums`), executes AVX-512 VNNI `vpdpbusd` over repacked `block_q4_Kx8`/`q4_k_r4`, and tiles prefill GEMM — strictly dominating `llm_engine.c`'s FP32-activation AVX2 dot and scalar-dequant `PREFILL_B=16`. *(Note: `02-baremetal-os`'s 2 MiB huge-page identity mapping gain on EPYC 7642 is logged separately as a wave-cap-4 decline / contextual reference alongside `intake-3012`.)*
- **GPU Kernel & Single-MI210 Training Budget (`gfx90a`, 64 GB HBM2e):**
  - *Inference kernels:* Nothing in `hv/llm_engine.c` transfers to `gfx90a` (`llama.cpp` `mmq` already quantizes activations to `Q8_1` in LDS and uses `v_dot4_i32_i8`/MFMA).
  - *Single-MI210 RLVR memory math (`intake-3077`):* Full BF16 PPO for ≥7B models requires Actor + Critic $V_\psi$ + Reference + RM (`>180–250 GB`, infeasible on 1× 64 GB MI210). **GRPO + LoRA + deterministic RLVR verifier** eliminates $V_\psi$ (~50% trainable/optimizer savings), shares base weights for $\pi_{\text{ref}}$ (adapter disabled), and removes neural RM VRAM — fitting 7B–8B models comfortably (`~5–16 GB`) with `>40 GB` for KV cache, shifting the bottleneck to **autoregressive rollout throughput** (`G` samples/prompt, where speculative decoding directly accelerates exploration per `§5.2.3`).
- **Policy Boundary (`ws58` `AW-9`):** Operator's 2026-11-03 ruling (`benchmark-suites.md:571`, `speech-and-multimodal.md:166`) marks **GPU-gated GRPO/LoRA training OUT OF SCOPE for this inference stack**. Four **zero-training verification primitives** transfer immediately, plus one dormant reopen checklist:
  1. **3-tier cached executable verifier (`intake-3058` → `eval-tower-program.md` `W-23`/`AP-27`, `EV-30`):** L1 deterministic schema/AST/disassembly reject → L2 safety contract → L3 isolated sandbox with SQLite content-addressed result cache and asymmetric catastrophic penalty (`-2.0` vs `-1.0` / `0.0` / `+1.0`).
  2. **`Maj@K` vs `Pass@K` diagnostic pair (`intake-3077 §5.2.2` → `EV-25`, `harness-program.md` `RUS-3`):** Separate capability-ceiling shifts (`Pass@K`) from reliability/sharpening shifts (`Maj@K` / `Pass@1`) on multi-sample runs (`K ≥ 4`).
  3. **Process-step verification alongside terminal oracles (`intake-3077 §4.1.3` → `EV-10b`, `ETV-T2`):** Dense intermediate step assertions improve attribution over sparse terminal checks while keeping deterministic terminal oracles authoritative (`EV-30`).
  4. **Noisy-judge audit guard (`intake-3077 §5.2.3` → `EV-30`, `EV-JUDGE-FPR-1`, `EV-15a`):** Never feed uncalibrated/noisy LLM judges into automated hillclimbing (`PRM800K` ~20% error rate); enforce judge-independent anchors and FPR audits.
  5. **Dormant reopen checklist (if `AW-9` is ever re-authorized):** Run verifier-filtered SFT/Online RFT first; track `std(r)==0` zero-variance group rate and filter saturated prompts or scale `G ≥ 16–64`; use `Eq. 4` direct-loss `k3` KL; evaluate Base → SFT → GRPO paired on the **target serving quant** (`Q4_K_M`/`IQ4_XS`/`Q8_0`), never BF16-only, with McNemar power at `n ≥ 200`.

---

## 5. Wave-Cap-4 Declined & Un-Ingested Dive-Surfaced References (Provenance Ledger)

| Surfaced Source | Exact Identifier / URL | Surfaced From | Disposition | Provenance Rationale |
|---|---|---|---|---|
| **Wang et al. (2023b), *Math-Shepherd*** | `arXiv:2312.08935` | `intake-3077` (`§4.1.3, §4.2`) | `DECLINED (wave-cap-4)` | Automated Monte-Carlo step-level PRM construction (`GRPO+PS`). |
| **Lightman et al. (2023), *Let's Verify Step by Step* (`PRM800K`)** + Issue #12 | `arXiv:2305.20050`, `github.com/openai/prm800k/issues/12` | `intake-3077` (`§5.2.3`) | `DECLINED (wave-cap-4)` | PRM vs ORM baseline + ~20% human step-label error provenance. |
| **Burns et al. (2023), *Weak-to-Strong Generalization*** | `arXiv:2312.09390` | `intake-3077` (`§5.2.3`) | `DECLINED (wave-cap-4)` | Weak supervision under noisy rewards (`HG-9` / `EV-27` context). |
| **Yuan et al. (2023a) RFT** & **Wang et al. (2023a)** & **Schulman (2020) KL** | `arXiv:2308.01825`, `arXiv:2309.02144`, `joschu.net/blog/kl-approx.html` | `intake-3077` (`§4.1.1, §5.2`) | `DECLINED (wave-cap-4)` | RFT scaling, `Maj@K`/`Pass@K` alignment background, and `k3` KL estimator. |
| **`@mariozechner/pi-coding-agent`** | `npmjs.com/package/@mariozechner/pi-coding-agent` | `intake-3057` (`demo/pi-*`) | `DECLINED (wave-cap-4)` | Coding-agent consumer driving `05-ebpf-jev`'s red-team arenas (sibling `pi-agent-core` already `intake-473`/`1360`). |
| **`llm.asm` `02-baremetal-os`** (X post (`intake-3076`)) & **`tcsenpai/ringzero`** | `github.com/alesha-pro/llm.asm/tree/677cd6c8.../02-baremetal-os`, `github.com/tcsenpai/ringzero` | `intake-3057`, `intake-3058` | `DECLINED (wave-cap-4)` | 2 MiB huge-page EPYC 7642 context (`134.94 tok/s`) and Rust `no_std` downstream port. |
| **OpenBMB `MiniCPM5-2B` backbone** | *(no primary URL in `04-ring1-kernel-surgeon`)* | `intake-3058` | `DECLINED (unobserved URL / wave-cap-4)` | 42-layer `dim=2048` 2B backbone used by `04-ring1-kernel-surgeon`; no primary URL observed in repo. |
