# Dec 5 2026 morning brief — Stage-3 action plan (for operator approval)

**Status:** proposed, nothing is written yet. On approval, Stage 4 adds 16 boxes across 7 existing handoffs and creates no new handoff.
**Session:** `dec05-2026-morning-brief`. **Lane:** `epyc-root@5d731fe8a`, which holds the Stages 1-2 commit `c9c880b91`.
**Scope:** intake entries 3513-3573, which are 61 research sources. 56 were checked against their primary source in a deep dive ("dive-verified"); 5 were not (3519, 3529, 3532, 3535, 3536), and **this plan quotes no number or mechanism from those 5**.

# Part A — operator review

## A1. Answers to your two questions

### Note 12: should epyc-root build harness adapters in-house?

**Recommendation: adopt published adapters first. Run a small local pilot, re-specified as below. Do not plan in-house Qwen4 reinforcement-learning (RL) training on this box.**

**Note 12's inputs, checked against primary sources:**
- **"16 tasks × 8 rollouts" per step is wrong.** Rollouts per group is 8, but the Inkling recipe trains on 3-5 groups per step (24-40 rollouts). The live Qwen4 adapter runs do 100 rollouts on every step (intake-3538, intake-3522).
- **The "8.6k-14.3k tokens" are output tokens per *solved* training rollout,** not per task (intake-3538).
- **The Inkling adapter cost about 93 B300 GPU-hours:** 200 steps at about 7 min/step on 4 B300 GPUs. The HF blog's "598 steps / 78,114 samples / 167M tokens" is the sum of three runs, about 199 steps each (intake-3521, intake-3235).
- **The MI210 rate of 201.9 tok/s aggregate was measured at 1K context.** The same receipt gives 46.1 tok/s aggregate at 32K context, which is where agentic rollouts live. The 56.3 tok/s CPU figure is a single stream, not a batch rate (`progress/2026-12/2026-12-04-antigravity-s1-gpu.md:377-378`, `progress/2026-12/2026-12-04-s2.md:73`).
- **Projection for Qwen4:** at the live runs' 0.88-1.74M output tokens per step, rollout decode alone takes 5.3-10.5 h per step at 32K. That makes **120 steps about 27-52 days per harness.** It also ignores that the MI210 has to train too.
- **Other corrections:**
  - The Qwen4 BF16 base is 113.65 GB (HF API), not 111.09 GB. It still does not fit 64 GB.
  - The "1,984 dispatches" figure was a Qwen3.8-27B number that was already corrected on Dec 1. It does not apply to Qwen4.

**Why the pilot must change:**
- **TRL's async GRPO trainer (Group Relative Policy Optimization) is vLLM-only.** Hugging Face's TRL library ships it, and it needs NCCL weight sync plus a second GPU (intake-3551, intake-3564).
- **llama-server cannot load a new adapter by path, and runtime `--lora` is forbidden in pinned serving** (intake-3568, `harness-program.md:437`).
- **No allocation method (CARAT, TRACE or Pilot-Commit) helps at 30 tasks × 8.** Screening out tasks that always pass or always fail does the same job (intake-3528, intake-3552, intake-3553).
- **Effect sizes sit on the 10 percentage-point (pp) bar:**
  - LFM3-1.7B pi gained +10.7 ± 6.7 pp, a 95% CI of +4.0 to +17.4 (intake-3524).
  - The local Apple-MLX pilot gained +17.01 pp (CI +8.82 to +25.00) with 150 held-out tasks (intake-3525).
  - The Inkling Codex adapter's pass@3 gain has a CI that crosses zero (intake-3521).

**What gets filed (packet P1):**
1. Audit the published adapter artifacts (sizes, bases, LoRA configs) to feed the existing offline merge-and-evaluate path.
2. A preflight that measures the logprob drift between llama.cpp on the CPU and PyTorch on the MI210, and the time to swap adapters, before any training step.
3. A synchronous GRPO pilot with screened tasks and temperature-only sampling, read out on 150 paired held-out tasks.

### Note 1: how to use the vLLM PDL Figure 3 on the kernel dashboard

**Recommendation: reuse only Figure 3's look.** Draw our own before/after kernel strip from *measured* per-kernel start and duration, with n, a kernel count and the saved time. **Draw no launch-gap or prologue bars.** First fix the exporter drift that would drop 20 of 28 levers (packet P2).

**What Figure 3 is:**
- It is labelled a schematic, "not to scale", with hard-coded abstract coordinates and no units.
- It is internally inconsistent: one kernel is 270 units long without PDL and 280 with it.
- **Never quote "160/740 ≈ 22%" as a saving** (intake-3547).

**PDL does not transfer to the MI210:**
- PDL is CUDA's programmatic dependent launch.
- The ROCm 6.2 headers declare only three launch attributes: access-policy window, cooperative and priority. `hipLaunchKernelEx` does not exist there. A programmatic graph-edge type is declared, but no trigger function backs it (intake-3567).
- ggml compiles PDL out for HIP.
- The MI210 substitute is **fusion, or a persistent kernel that prefetches the next stage's weights before an in-kernel barrier** (intake-3549, intake-3567).

**What we can measure:**
- In our MI210 traces, 95.9-99.7% of consecutive kernels start exactly when the previous one ends, so there is no gap to draw.
- Measurable today: kernel name, start, duration, launch count, and saved time per window (intake-3513).

**Plumbing facts:**
- `catalog.json` is generated from `data/serving_scoreboard.json`. The scoreboard has 8 levers and 6 eras; the catalog has 28 and 12.
- Per-kernel traces exist only as uncommitted scratch. One pair, Wave 5 Ink2, reproduces its lever row exactly: 3,581.8 → 3,346.2 GPU-ms.
- Wave 16A measured -29.5 launches/token, not -40.
- "R1 O(N)" is a CPU stall fix, not a launch-count lever.

## A2. Work packets

| Packet | Decision it changes | Owner handoff | Smallest deliverable | Stop / promotion rule | Dependencies |
|---|---|---|---|---|---|
| P1 | Build harness adapters in-house, and on which loop | `harness-program.md` | Preflight JSON: CPU-vs-MI210 logprob drift and adapter-swap time | No Qwen4 own-harness RL unless the pilot clears the go rule (D3) and the projected Qwen4 120 steps take under 2 weeks | Preflight before pilot; artifact audit independent |
| P2 | How the dashboard shows fusion/launch levers | `engineering-hygiene-backlog.md` | One measured strip on the Wave 5 Ink2 lever | Strips only for rows with a preserved before/after trace pair | Drift fix and trace receipts before the strip |
| P3 | Whether the anchor gate can run on the full index without corrupting it | `engineering-hygiene-backlog.md` | Fixed `write_anchor_marks` plus a regression test | Done when the test and a full-index copy run both pass | None |
| P4 | What "bit-exact receipt" means on Zen 5 (thread count) and on gfx90a (MFMA rounding) | `cpu-decode-roofline-program.md`, `autokernel-akx-program.md`, `kernel-champion-and-promotion.md` | Full-logit hash verdict across 24/48/96 threads, plus keep-gate numeric classes | Split-KV prototype only if the probe finds thread-count dependence; FTZ probe stops at gate 1 below 1e-6 | Three lanes run concurrently; prototype after the probe |
| P5 | Which verified decode levers enter the Qwen4 and MoE lanes | `model-evaluation-queue.md`, `speculative-decoding.md`, `kernel-champion-and-promotion.md`, `cpu-decode-roofline-program.md` | PR #33702 forward-port, plus three cheap-gate measurements | Sampler under 1% of step closes; boundary cost under 1 µs closes; KLD futility look at 5,120 tokens | All four are independent |

FTZ means flush-to-zero; KLD is KL divergence against a reference model; µs is microseconds. **Safe concurrency:** P1, P2, P3 and P5 are independent. P4's CPU, AutoKernel (AK) and kernel lanes run in parallel. None touches the frozen v11 kernel store.

## A3. Boxes per target handoff

Every target was checked: each is active and not a pointer file, and every hold on these files is launch-only, so boxes are allowed.

**`harness-program.md`, Track opencode-shell-integration (3 boxes):**
- `HARNESS-ADAPTER-ADOPT-ARTIFACT-AUDIT-1` [non-inference] — record size, sha256, base model and LoRA config for the published Inkling GGUFs and the Qwen4 checkpoint bucket. Done when there is an adopt-candidate table and the codex Q8_0 size is resolved.
- `HARNESS-ADAPTER-PILOT-PREFLIGHT-1` [inference] — load a ≤2B model on CPU and MI210, capture token ids and logprobs in TrainingTrace shape, and measure drift and adapter-swap time. Done when the drift distribution on at least 20 prompts and the swap seconds are recorded.
- `HARNESS-ADAPTER-LOCAL-PILOT-1` [inference] (gate: the preflight) — run a synchronous GRPO pilot, read out on 150 paired held-out tasks, and project Qwen4. Done when the go/no-go is computed by the approved rule.

**`engineering-hygiene-backlog.md` (4 boxes):**
- Track amd-ai-lab-website-publication:
  - `AMD-AI-LAB-EXPORTER-LEVER-DRIFT-1` [non-inference] — export reproduces 28 levers and 12 eras, and a drift test exists.
  - `AMD-AI-LAB-TRACE-RECEIPTS-1` [non-inference] — scratch trace pairs are committed with sha256, keyed by commit.
  - `AMD-AI-LAB-CHAIN-TIMELINE-1` [non-inference] (gates: the two above) — a measured strip on Wave 5 Ink2 with no gap or prologue bars.
- Track repo-readiness-scorer: `INTAKE-ANCHOR-MARK-ORPHAN-FIX-1` [non-inference] — regression test passes; a full-index copy stays valid YAML.

**`cpu-decode-roofline-program.md` (3 boxes):**
- `CPU-LOGIT-HASH-DETERMINISM-PROBE-1` [inference] — full-logit hash verdict across thread counts, plus a Q8_0 vec_dot variant test.
- `CPU-FA-SPLITKV-NTH-INVARIANT-1` [non-inference] (gate: the probe) — identical logits at 24/48/96 threads, decode within -1%.
- `MOE-TOPR-CORRECTION-KLD-PROBE-1` [inference], Track moe-routing-tap-and-locality-measurement — CPU-only top-r KLD with stop-on-answer and stop-on-futility rules.

**`autokernel-akx-program.md`, Track autokernel-cross-workload-keep-gate (2 boxes):**
- `AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1` [non-inference] — a numeric class per op leg, and every canary catches a seeded fault with zero false positives on the current champions.
- `MMASIM-CDNA2-MI210-EQUIV-1` [inference] — MMA-Sim's CDNA2 equivalence test passes or fails on the MI210, with an adopt-as-oracle verdict.

**`kernel-champion-and-promotion.md`, Track autokernel-champion-aggregate (2 boxes):**
- `FA-VERIFY-P-TAIL-FTZ-PROBE-1` [inference] — the gate-1 dropped-fraction distribution, then gates 2 and 3 only if their thresholds are met.
- `QWEN4-HC-CHAIN-FUSION-SIZING-1` [non-inference] — per-boundary cost in µs; closes if under 1 µs.

**`model-evaluation-queue.md`, Track qwen-mtp-llamacpp-port (1 box):** `QWEN4-MTP-EHPROJ-PR33702-PORT-1` [non-inference] — one commit; greedy text identical; prefill recorded with MTP on and off.

**`speculative-decoding.md`, Track speculative-decoding-mtp-refresh (1 box):** `SPEC-VERIFY-CPU-SAMPLER-TIMING-1` [inference] — sampler plus device-to-host time as a share of step; closes as knowledge-only if under 1%.

**Totals:** 16 boxes (7 inference, 9 non-inference), each with a brief. No new handoff, so no new index row.

## A4. Operator decisions needed

| # | Decision | Options | Recommendation |
|---|---|---|---|
| D1 | The per-claim second reader returned **"no"** on intake-3573 claim 2: "the README asserts bit-wise equality via torch.equal over 1000 iterations". Its quote is only the loop header. | (a) Narrow the claim to what the code shows: the CDNA2 equivalence test compares raw bits (`tests/equivalence/test_amd_cdna2.py:8-17 @ b953d74`) and raises on the first mismatch. Keep `MMASIM-CDNA2-MI210-EQUIV-1`. (b) Mark the claim overturned and drop the MMA-Sim box. | **(a).** The box runs the repo's test itself, so its premise does not rest on the README sentence. Stage 4 records the narrowing in `claim_corrections`. |
| D2 | Retry Fujitsu PHOTON (intake-3532) from a copy you supply? Our fetcher gets HTTP 429 from global.fujitsu; browser spoofing was not used. | (a) You paste or save the 2026-12-04 release (or the paper) and we run a one-source Stage-2b re-entry. (b) Keep it watch-only (M6). | **(b), with (a) whenever convenient.** The only verified source, a July critique, says the headline multiple is throughput per KV GiB from one small cell. Nothing in the plan depends on PHOTON. |
| D3 | Go rule for `HARNESS-ADAPTER-LOCAL-PILOT-1`. | (a) Point estimate ≥ +10 pp **and** paired-CI lower bound ≥ +5 pp on 150 held-out tasks. (b) Your note-12 rule: about +10 pp point estimate. (c) CI lower bound ≥ +10 pp. | **(a).** It keeps your 10 pp bar but rejects noise: at n=150 the half-width is about ±6.7 pp. Option (c) is likely unreachable at this n. |
| D4 | Confirm no in-house Qwen4 RL box now. | (a) Confirm; reopen only via the pilot's go rule plus the 2-week projection. (b) File an exploratory Qwen4 box anyway. | **(a).** The verified projection is about 1-2 months per harness for 120 steps. |

## A5. Declines and monitors

All 83 ledger rows map: 81 from the dives plus 2 integrator defects.

| Mapping | Rows | Notes |
|---|---|---|
| Immediate (P1-P5, 16 boxes) | 34 | — |
| Monitor (M1-M8, no checkbox, trigger prose only) | 26 | M1 adapter ecosystem; M2 MoE hybrid follow-ons; M3 attention routing/heads; M4 launch/verifier tooling; M5 memory credit; M6 PLE prefetch + PHOTON; M7 code judges; M8 audio bridge |
| Knowledge-only (K1-K3) | 22 | — |
| Decline | 1 | D5-W1A-05, the GPU top-k census: its premise was overturned because served verify sampling runs on the CPU |

**Notable non-immediate rows:**
- **MoE Expert Correction hybrid work (M2):** Qwen3.6/Qwen4-35B-A3B already fit the MI210 at Q8_0, and DS41F has no resident low-bit base that fits. It reopens only if the CPU KLD probe passes.
- **Ark (M3):** trained from scratch only, and its repo is empty.
- **NoteTaker (M5):** needs a trained notebook model per benchmark.
- **Code-judge probe (M7):** the verified gain holds only on public-pass subsets.
- **GPU exact sampler port (M4):** only if the CPU sampler takes ≥3% of the step.
- **Hybrid-Recast (K3):** unverified, PDF-only; no figure cited.
- **nvdriver (intake-3519):** declined at entry level, relevance low.

**Entry dispositions (61):** 31 integrated, 16 monitor, 13 knowledge-only, 1 declined.

**Stage-1 preliminary actionables:** all 34 map to a packet (table in Part B).

# Part B — full filing payload

## B1. Packet and posture declarations

| Packet | Title | Primary owner | Posture |
|---|---|---|---|
| P1 | Harness adapters (note 12): adopt-first audit, pilot preflight, synchronous local pilot | `handoffs/active/harness-program.md` | immediate (primitive-now / cheap-screen-now) |
| P2 | Dashboard Figure-3 strip (note 1): exporter drift fix, trace receipts, measured chain_timeline | `handoffs/active/engineering-hygiene-backlog.md` | immediate (primitive-now / cheap-screen-now) |
| P3 | Research-intake validator defect: anchor-mark orphan lines + regression test | `handoffs/active/engineering-hygiene-backlog.md` | immediate (primitive-now / cheap-screen-now) |
| P4 | Determinism and numerics receipts on both devices (CPU logit hash, CPU split-KV, AK numeric classes, MMA-Sim, verify-attention FTZ) | `handoffs/active/cpu-decode-roofline-program.md` | immediate (primitive-now / cheap-screen-now) |
| P5 | Qwen4 / MoE decode-path items from the dives (PR #33702 port, CPU verify-sampler timing, hyper-connection fusion sizing, top-r KLD probe) | `handoffs/active/model-evaluation-queue.md` | immediate (primitive-now / cheap-screen-now) |
| M1 | Harness-adapter ecosystem triggers (Qwen4 adapter evals, async sync contract, allocation, full-weight sync) | `handoffs/active/harness-program.md` | monitor (no checkbox) |
| M2 | MoE hybrid MI210+EPYC expert-correction follow-ons | `handoffs/active/cpu-decode-roofline-program.md` | monitor (no checkbox) |
| M3 | Attention routing / head-importance probes for KV compaction (Ark, retrieval-aware distillation, G&A heads) | `handoffs/active/long-context-program.md` | monitor (no checkbox) |
| M4 | Kernel launch and verifier-tooling triggers (GPU exact sampler, cooperative launch, ROCm upgrade, AMDGCN checkers, VNNI follow-up) | `handoffs/active/kernel-champion-and-promotion.md` | monitor (no checkbox) |
| M5 | Experiential-memory credit assignment (NoteTaker advantage replay, Notes to Self) | `handoffs/active/memory-program.md` | monitor (no checkbox) |
| M6 | Qwen4 PLE host prefetch and Fujitsu PHOTON watch | `handoffs/active/model-evaluation-queue.md` | monitor (no checkbox) |
| M7 | Code-judge selection probe (filter before judging) | `handoffs/active/eval-tower-program.md` | monitor (no checkbox) |
| M8 | Constellation closed-form audio bridge probe | `handoffs/active/speech-and-multimodal.md` | monitor (no checkbox) |
| K1 | Harness/RL knowledge records (adapter cost anchors, trainer decision, drift logging, bottleneck diagnostics, RL determinism cost) | `handoffs/active/harness-program.md` | knowledge-only (no checkbox) |
| K2 | Kernel/numerics knowledge records (PDL answer, MFMA rounding classes, MIOpen flags, i8 legs, A5 dot, ea7512b, IQ2 LDS cost) | `handoffs/active/kernel-champion-and-promotion.md` | knowledge-only (no checkbox) |
| K3 | Model/architecture knowledge records (no IQ2-resident correction for A3B/DS41, Raven, Hybrid-Recast, PHOTON metric caveat, HAM, NoteTaker cost, all-HBM PLE already boxed) | `handoffs/active/model-evaluation-queue.md` | knowledge-only (no checkbox) |

## B2. Packet detail (context, rigor, stop rules)

### P1 — Harness adapters (note 12): adopt-first audit, pilot preflight, synchronous local pilot

- **Project decision:** Whether epyc-root builds harness adapters in-house, and on what loop, before any Qwen4 RL.
- **Ledger rows:** D5-W1D-02, D5-W1E-03, D5-W4A-02, D5-W1E-04, D5-W3B-05, D5-W1E-01, D5-W1E-02, D5-W1F-05, D5-W2C-04, D5-W3B-03
- **Boxes:** HARNESS-ADAPTER-ADOPT-ARTIFACT-AUDIT-1, HARNESS-ADAPTER-PILOT-PREFLIGHT-1, HARNESS-ADAPTER-LOCAL-PILOT-1
- **Stop / promotion:** No-go for Qwen4 own-harness RL unless the pilot clears the approved go rule AND the projected 120-step Qwen4 run is under 2 weeks
- **Dependencies / concurrency:** Preflight before pilot; audit independent
- **Execution conditions:** implementation and isolated probes may run now on experimental branches, isolated venvs or scratch; nothing touches the frozen v11 store (`production-consolidated-v11@32a68f07a`) or the live stack; activation of any result needs its own promotion or approval path. All holds on these handoffs are `launch_only`.
- **Minimum-rigor controls (empirical boxes):**
  1. Frozen inputs: fixed prompts, corpus or traces, recorded by sha256.
  2. Incumbent baseline: the current v11 path, the current split-KV, or the current champion.
  3. Per-item raw outputs: retained JSON.
  4. Holdout: the 150-task paired held-out set (P1); later-window prompts (P4/P5).
  5. Complete denominator: INVALID and failed items are counted.
  6. Predeclared stop rule: the one in each box's done-when.
- **Deterministic boxes:** P2 and P3 are deterministic infrastructure. Holdout is not applicable; they are checked instead by conformance tests (count-drift test; block-style-mark regression fixture) and by sha256 provenance of the trace receipts.

### P2 — Dashboard Figure-3 strip (note 1): exporter drift fix, trace receipts, measured chain_timeline

- **Project decision:** How the kernel dashboard shows launch-count/fusion levers without inventing gap or prologue bars.
- **Ledger rows:** D5-INT-02, D5-W1A-02, D5-W1A-01, D5-W2A-01
- **Boxes:** AMD-AI-LAB-EXPORTER-LEVER-DRIFT-1, AMD-AI-LAB-TRACE-RECEIPTS-1, AMD-AI-LAB-CHAIN-TIMELINE-1
- **Stop / promotion:** Promote the strip only for lever rows with a preserved before/after trace pair
- **Dependencies / concurrency:** Drift fix and trace receipts before the strip
- **Execution conditions:** implementation and isolated probes may run now on experimental branches, isolated venvs or scratch; nothing touches the frozen v11 store (`production-consolidated-v11@32a68f07a`) or the live stack; activation of any result needs its own promotion or approval path. All holds on these handoffs are `launch_only`.
- **Minimum-rigor controls (empirical boxes):**
  1. Frozen inputs: fixed prompts, corpus or traces, recorded by sha256.
  2. Incumbent baseline: the current v11 path, the current split-KV, or the current champion.
  3. Per-item raw outputs: retained JSON.
  4. Holdout: the 150-task paired held-out set (P1); later-window prompts (P4/P5).
  5. Complete denominator: INVALID and failed items are counted.
  6. Predeclared stop rule: the one in each box's done-when.
- **Deterministic boxes:** P2 and P3 are deterministic infrastructure. Holdout is not applicable; they are checked instead by conformance tests (count-drift test; block-style-mark regression fixture) and by sha256 provenance of the trace receipts.

### P3 — Research-intake validator defect: anchor-mark orphan lines + regression test

- **Project decision:** Whether the anchor gate can be run on the full index without corrupting it.
- **Ledger rows:** D5-INT-01
- **Boxes:** INTAKE-ANCHOR-MARK-ORPHAN-FIX-1
- **Stop / promotion:** Done when the test and a full-index copy run pass
- **Dependencies / concurrency:** None; independent
- **Execution conditions:** implementation and isolated probes may run now on experimental branches, isolated venvs or scratch; nothing touches the frozen v11 store (`production-consolidated-v11@32a68f07a`) or the live stack; activation of any result needs its own promotion or approval path. All holds on these handoffs are `launch_only`.
- **Minimum-rigor controls (empirical boxes):**
  1. Frozen inputs: fixed prompts, corpus or traces, recorded by sha256.
  2. Incumbent baseline: the current v11 path, the current split-KV, or the current champion.
  3. Per-item raw outputs: retained JSON.
  4. Holdout: the 150-task paired held-out set (P1); later-window prompts (P4/P5).
  5. Complete denominator: INVALID and failed items are counted.
  6. Predeclared stop rule: the one in each box's done-when.
- **Deterministic boxes:** P2 and P3 are deterministic infrastructure. Holdout is not applicable; they are checked instead by conformance tests (count-drift test; block-style-mark regression fixture) and by sha256 provenance of the trace receipts.

### P4 — Determinism and numerics receipts on both devices (CPU logit hash, CPU split-KV, AK numeric classes, MMA-Sim, verify-attention FTZ)

- **Project decision:** What a bit-exact receipt can mean on Zen 5 (thread count) and on gfx90a (MFMA rounding/flush), and which gates are meaningful.
- **Ledger rows:** D5-W2B-01, D5-W3B-01, D5-W3B-02, D5-W1C-02, D5-W1C-01, D5-W1I-01, D5-W2B-02, D5-W3A-03, D5-W3A-05, D5-W4B-01, D5-W4B-03, D5-W5A-01, D5-W4B-04, D5-W5A-02, D5-W4B-02
- **Boxes:** CPU-LOGIT-HASH-DETERMINISM-PROBE-1, CPU-FA-SPLITKV-NTH-INVARIANT-1, AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1, MMASIM-CDNA2-MI210-EQUIV-1, FA-VERIFY-P-TAIL-FTZ-PROBE-1
- **Stop / promotion:** Split-KV prototype only if the probe confirms nth-dependence; FTZ probe stops at gate 1 below 1e-6
- **Dependencies / concurrency:** CPU lane, AK lane and kernel lane run concurrently; split-KV prototype after the probe
- **Execution conditions:** implementation and isolated probes may run now on experimental branches, isolated venvs or scratch; nothing touches the frozen v11 store (`production-consolidated-v11@32a68f07a`) or the live stack; activation of any result needs its own promotion or approval path. All holds on these handoffs are `launch_only`.
- **Minimum-rigor controls (empirical boxes):**
  1. Frozen inputs: fixed prompts, corpus or traces, recorded by sha256.
  2. Incumbent baseline: the current v11 path, the current split-KV, or the current champion.
  3. Per-item raw outputs: retained JSON.
  4. Holdout: the 150-task paired held-out set (P1); later-window prompts (P4/P5).
  5. Complete denominator: INVALID and failed items are counted.
  6. Predeclared stop rule: the one in each box's done-when.
- **Deterministic boxes:** P2 and P3 are deterministic infrastructure. Holdout is not applicable; they are checked instead by conformance tests (count-drift test; block-style-mark regression fixture) and by sha256 provenance of the trace receipts.

### P5 — Qwen4 / MoE decode-path items from the dives (PR #33702 port, CPU verify-sampler timing, hyper-connection fusion sizing, top-r KLD probe)

- **Project decision:** Which dive-verified decode levers enter the Qwen4 MI210/CPU and MoE lanes, each behind its own cheap gate.
- **Ledger rows:** D5-W1A-07, D5-W2A-02, D5-W1A-04, D5-W1G-01
- **Boxes:** QWEN4-MTP-EHPROJ-PR33702-PORT-1, SPEC-VERIFY-CPU-SAMPLER-TIMING-1, QWEN4-HC-CHAIN-FUSION-SIZING-1, MOE-TOPR-CORRECTION-KLD-PROBE-1
- **Stop / promotion:** Each item has its own first-gate stop (sampler <1% of step, boundary cost <1 us, KLD futility look)
- **Dependencies / concurrency:** All four independent; none touches the frozen v11 store
- **Execution conditions:** implementation and isolated probes may run now on experimental branches, isolated venvs or scratch; nothing touches the frozen v11 store (`production-consolidated-v11@32a68f07a`) or the live stack; activation of any result needs its own promotion or approval path. All holds on these handoffs are `launch_only`.
- **Minimum-rigor controls (empirical boxes):**
  1. Frozen inputs: fixed prompts, corpus or traces, recorded by sha256.
  2. Incumbent baseline: the current v11 path, the current split-KV, or the current champion.
  3. Per-item raw outputs: retained JSON.
  4. Holdout: the 150-task paired held-out set (P1); later-window prompts (P4/P5).
  5. Complete denominator: INVALID and failed items are counted.
  6. Predeclared stop rule: the one in each box's done-when.
- **Deterministic boxes:** P2 and P3 are deterministic infrastructure. Holdout is not applicable; they are checked instead by conformance tests (count-drift test; block-style-mark regression fixture) and by sha256 provenance of the trace receipts.

## B3. Handoff edits — exact boxes as `handoff_box.py add` renders them

### `handoffs/active/harness-program.md` — `## Track: opencode-shell-integration` → `### Backlog` (bottom)

```text
- [ ] **HARNESS-ADAPTER-ADOPT-ARTIFACT-AUDIT-1** [non-inference] Audit the published harness-adapter artifacts before any adopt decision: from the HF file listings record size, sha256, base model and LoRA config for the Inkling-2-Mini pi/Hermes/Codex `-GGUF` repos (merged Q8_0 + F16 LoRA; resolve the codex card's ~28 GB Q8_0 claim, which is implausible for the base model) and for the Qwen4 `harness-hub/harness-adapters-checkpoints` bucket, and emit an adopt-candidate table for `HARNESS-ADAPTER-MERGE-EVAL-1` (`intake-3521`, `intake-3522`, `intake-3523`, `intake-3542`).
      · done when: A JSON table lists every published adapter artifact with size, sha256, base model id, LoRA rank/targets and a go/no-go for the offline merge path, and the codex GGUF Q8_0 size is resolved from the HF file listing.
      · gate: none        · inputs: `research/deep-dives/intake-20261205-dec5/w1d-qwen4-inkling-harness-adapters.md`
```
- **Brief** (`--brief --brief-author intake`): `--where epyc-inference-research:scripts/benchmark/harness_adapter_merge_eval.py` · `--approach` "Read HF repo/bucket file listings only (no weight download); record artifact metadata; mark each artifact adopt-candidate or not for the existing merge-eval path." · `--acceptance` "A JSON table lists every published adapter artifact with size, sha256, base model id, LoRA rank/targets and a go/no-go for the offline merge path, and the codex GGUF Q8_0 size is resolved from the HF file listing."

```text
- [ ] **HARNESS-ADAPTER-PILOT-PREFLIGHT-1** [inference] Preflight the local harness-adapter pilot on our stack before any RL step: (a) a <=2B model (LFM3-1.7B class) loads on an experimental llama.cpp CPU build and in an isolated ROCm PyTorch + PEFT venv on the MI210 (no FP8); (b) llama-server returns exact token ids and per-token logprobs (`n_probs`, `return_tokens`, `post_sampling_probs`) written in TrainingTrace shape (prompt/completion token ids, per-token logprobs, loss mask); (c) measure the llama.cpp-CPU vs MI210-PyTorch rescoring logprob drift with the same LoRA on >=20 fixed prompts; (d) time the per-update adapter delivery path (llama-server restart with a `convert_lora_to_gguf.py` LoRA, or offline merge), since llama-server has no load-by-path endpoint (`intake-3568`, `intake-3551`, `intake-3564`, `intake-3525`).
      · done when: A preflight JSON records load success on both devices, a TrainingTrace sample with token ids and logprobs, the per-token |dlogp| drift distribution (mean, p99, max) on >=20 fixed prompts with a complete denominator, and the measured seconds per adapter update for the chosen delivery path.
      · gate: none        · inputs: `research/deep-dives/intake-20261205-dec5/w4a-no-nccl-lora-and-delta-weight-sync.md` `research/deep-dives/intake-20261205-dec5/w2c-asyncgrpo-rollout-allocation-notes.md` `research/deep-dives/intake-20261205-dec5/w1e-local-adapter-pilot-evidence.md`
```
- **Brief** (`--brief --brief-author intake`): `--where epyc-inference-research:scripts/benchmark/, epyc-orchestrator:src/ (harness rollout logging)` · `--approach` "Use an experimental llama.cpp CPU build (never the frozen v11 store) and an isolated ROCm venv; capture rollouts in TrainingTrace shape; rescore the same tokens on the MI210; report drift and adapter-swap time; stop before any training step." · `--acceptance` "A preflight JSON records load success on both devices, a TrainingTrace sample with token ids and logprobs, the per-token |dlogp| drift distribution (mean, p99, max) on >=20 fixed prompts with a complete denominator, and the measured seconds per adapter update for the chosen delivery path."

```text
- [ ] **HARNESS-ADAPTER-LOCAL-PILOT-1** [inference] Run the local harness-adapter pilot as a synchronous GRPO loop (not TRL AsyncGRPO, which is vLLM-only): <=2B model on the orchestrator harness, 30 admissible training tasks screened to drop base pass-rate 0 or 1, groups of 8, temperature-only sampling, LoRA r=32, rollouts on EPYC llama.cpp and trainer-side rescoring on the MI210, per-rollout logging of task/success/completion tokens/wall time; read out on a 150-task paired held-out set with a bootstrap CI and project a Qwen4 own-harness 120-step run at the measured agentic-depth throughput (`intake-3524`, `intake-3525`, `intake-3528`, `intake-3553`, `intake-3563`).
      · done when: A pilot JSON records the paired held-out pass@1 with 95% CI, tokens and tool calls per commonly solved task, the complete denominator, measured seconds per step, and the projected Qwen4 120-step wall time, with the go/no-go computed by the predeclared rule chosen at plan approval.
      · gate: HARNESS-ADAPTER-PILOT-PREFLIGHT-1        · inputs: `research/deep-dives/intake-20261205-dec5/w1e-local-adapter-pilot-evidence.md` `research/deep-dives/intake-20261205-dec5/w1d-qwen4-inkling-harness-adapters.md`
```
- **Brief** (`--brief --brief-author intake`): `--where epyc-inference-research:scripts/benchmark/, epyc-orchestrator:src/` · `--approach` "Synchronous GRPO with trainer-side rescoring; screen tasks by base pass rate; temperature-only sampling; 150-task paired held-out readout; apply the approved go rule; never Qwen4 RL inside this box." · `--acceptance` "A pilot JSON records the paired held-out pass@1 with 95% CI, tokens and tool calls per commonly solved task, the complete denominator, measured seconds per step, and the projected Qwen4 120-step wall time, with the go/no-go computed by the predeclared rule chosen at plan approval."

### `handoffs/active/engineering-hygiene-backlog.md` — `## Track: amd-ai-lab-website-publication` → `### Backlog` (bottom)

```text
- [ ] **AMD-AI-LAB-EXPORTER-LEVER-DRIFT-1** [non-inference] Fix the AMD AI Lab exporter drift before adding any lever field: `data/serving_scoreboard.json` holds 8 levers / 6 eras while the hand-mirrored `dashboard/static/amd-ai-lab/data/catalog.json` holds 28 / 12, so running `scripts/dashboard/export_amd_ai_lab.py` today drops 20 levers; back-fill the scoreboard from the catalog (the scoreboard stays the single source) and add a test that fails when export would change the lever or era count.
      · done when: Running export_amd_ai_lab.py reproduces catalog.json with 28 levers and 12 eras (no lever lost), and a new test fails on any lever/era count drift between data/serving_scoreboard.json and the exported catalog.
      · gate: none        · inputs: `scripts/dashboard/export_amd_ai_lab.py` `data/serving_scoreboard.json` `dashboard/static/amd-ai-lab/data/catalog.json`
```
- **Brief** (`--brief --brief-author intake`): `--where epyc-root:data/serving_scoreboard.json, epyc-root:scripts/dashboard/export_amd_ai_lab.py, epyc-root:scripts/dashboard/tests/` · `--approach` "Diff catalog levers/eras against the scoreboard, back-fill the 20 missing levers and 6 eras into the scoreboard, re-export, and add a count-drift test." · `--acceptance` "Running export_amd_ai_lab.py reproduces catalog.json with 28 levers and 12 eras (no lever lost), and a new test fails on any lever/era count drift between data/serving_scoreboard.json and the exported catalog."

```text
- [ ] **AMD-AI-LAB-TRACE-RECEIPTS-1** [non-inference] Preserve the per-dispatch rocprofv3 traces behind launch-count lever rows before scratch cleanup deletes them: compress and sha256 the before/after `kernel_trace.csv` pairs (the 89 under `/mnt/raid0/llm/tmp/s1-q4-fuse/` and `/mnt/raid0/llm/tmp/c26-campaign-20261130/w5_ink2_trace_{off,on}`) into an `epyc-inference-research` retained-raw path keyed by commit SHA, and record which lever rows have a complete before/after pair (`intake-3513`).
      · done when: A committed receipt in epyc-inference-research lists every preserved trace with commit SHA, sha256 and lever row, and names the lever rows that have a complete before/after pair.
      · gate: none        · inputs: `research/deep-dives/intake-20261205-dec5/w1a-vllm-qwen4-pdl-mtp.md`
```
- **Brief** (`--brief --brief-author intake`): `--where epyc-inference-research:data/ (retained-raw traces + receipt)` · `--approach` "Copy, compress and hash the scratch traces keyed by commit SHA (not wave label); write one receipt JSON; no new profiling runs in this box." · `--acceptance` "A committed receipt in epyc-inference-research lists every preserved trace with commit SHA, sha256 and lever row, and names the lever rows that have a complete before/after pair."

```text
- [ ] **AMD-AI-LAB-CHAIN-TIMELINE-1** [non-inference] Add an optional `levers[].chain_timeline` (schema `amd-ai-lab.chain_timeline.v1`: unit us, window decode_token or moe_block, before/after commit, launches, span_us, kernels with start_us and dur_us, saved_us, n_windows) to `data/serving_scoreboard.json` and render it in `app.js` as a static two-lane SVG strip in Figure 3's visual form only: measured durations with n and the saved bracket, NO launch-gap or prologue bars (not observable on gfx90a), seeded from preserved traces (`intake-3513`, `intake-3547`).
      · done when: At least one lever row (Wave 5 Ink2) renders a before/after strip whose saved_us equals the row's measured GPU-ms delta from its preserved trace pair, the export round-trips through export_amd_ai_lab.py, and no strip contains gap or prologue segments.
      · gate: AMD-AI-LAB-EXPORTER-LEVER-DRIFT-1, AMD-AI-LAB-TRACE-RECEIPTS-1        · inputs: `research/deep-dives/intake-20261205-dec5/w1a-vllm-qwen4-pdl-mtp.md` `research/deep-dives/intake-20261205-dec5/w2a-pdl-figure-hip-vocabsplit.md`
```
- **Brief** (`--brief --brief-author intake`): `--where epyc-root:data/serving_scoreboard.json, epyc-root:dashboard/static/amd-ai-lab/app.js, epyc-root:scripts/dashboard/export_amd_ai_lab.py` · `--approach` "Add the optional field to the scoreboard (internal trace paths under `internal`, stripped on export); render a static SVG under the lever row; measured values only." · `--acceptance` "At least one lever row (Wave 5 Ink2) renders a before/after strip whose saved_us equals the row's measured GPU-ms delta from its preserved trace pair, the export round-trips through export_amd_ai_lab.py, and no strip contains gap or prologue segments."

### `handoffs/active/engineering-hygiene-backlog.md` — `## Track: repo-readiness-scorer` → `### Backlog` (bottom)

```text
- [ ] **INTAKE-ANCHOR-MARK-ORPHAN-FIX-1** [non-inference] Fix `write_anchor_marks` in `.claude/skills/research-intake/scripts/validate_intake.py` (L847-874): when the line after `quote_sha256` is a block-style `anchor_mark:` it deletes only that line and leaves the three child lines, corrupting the index YAML (733 pre-existing marks were hit by a full `--check-anchors --write-marks` run on 2026-12-05); also delete the more-indented child lines, add a regression test with a block-style mark, and memoise `machine_anchor._extract_text` plus the quadratic quote_sha256 back-fill so a full check stops taking about 35 minutes.
      · done when: A new test in test_anchor_gates.py writes marks over a block-style anchor_mark and the result parses with zero duplicate keys and no orphan lines, and a full --check-anchors --write-marks run on a copy of research/intake_index.yaml leaves validate_intake.sh at exit 0 with no line changes outside the rewritten marks.
      · gate: none        · inputs: `.claude/skills/research-intake/scripts/validate_intake.py` `.claude/skills/research-intake/scripts/tests/test_anchor_gates.py`
```
- **Brief** (`--brief --brief-author intake`): `--where epyc-root:.claude/skills/research-intake/scripts/validate_intake.py::write_anchor_marks, epyc-root:.claude/skills/research-intake/scripts/tests/test_anchor_gates.py` · `--approach` "Delete block-style mark children (more-indented lines) before inserting the flow-style mark; add a regression fixture; memoise extraction per raw artifact and index the sha back-fill by (entry, index)." · `--acceptance` "A new test in test_anchor_gates.py writes marks over a block-style anchor_mark and the result parses with zero duplicate keys and no orphan lines, and a full --check-anchors --write-marks run on a copy of research/intake_index.yaml leaves validate_intake.sh at exit 0 with no line changes outside the rewritten marks." · `--new-test .claude/skills/research-intake/scripts/tests/test_anchor_gates.py`

### `handoffs/active/cpu-decode-roofline-program.md` — `## Track: cpu-decode-roofline-program` → `### Backlog` (bottom)

```text
- [ ] **CPU-LOGIT-HASH-DETERMINISM-PROBE-1** [inference] Build and run a full-logit hash determinism probe on an experimental CPU build (never the frozen v11 store), in the shape of Vosti's harness: >=20 seeded token-id prompts with kv below and at/above 512, greedy, sha256 of every float32 logits row compared across nth 24/48/96, two ubatch sizes, cold vs prefix-cache-warm and FA split-KV on/off, with witnesses or INVALID; log the top1-top2 margin at every mismatching step; plus a unit test pinning bitwise equality of the Q8_0 x86 vec_dot variants nth can select (`intake-3517`, `intake-3550`, `intake-3561`, `intake-3560`).
      · done when: A probe JSON reports matched/total row hashes per relation and nth with INVALID witnesses counted, top1-top2 margins at mismatches, and a verdict on whether split-KV makes bytes nth-dependent at kv>=512; the Q8_0 vec_dot variant test passes or names the diverging variant.
      · gate: none        · inputs: `research/deep-dives/intake-20261205-dec5/w1c-llmasm-qwen4-determinism.md` `research/deep-dives/intake-20261205-dec5/w2b-vosti-racer.md` `research/deep-dives/intake-20261205-dec5/w3b-vosti-code-margingate-asyncrl-ga.md`
```
- **Brief** (`--brief --brief-author intake`): `--where epyc-llama:ggml/src/ggml-cpu/ops.cpp (experimental branch), epyc-inference-research:scripts/benchmark/` · `--approach` "Use llama-server or llama-cli logits dumps on one CPU quarter slice; hash full rows; stop on the first mismatch family (confirms) or all-match at kv>=512 (overturns the code-read finding)." · `--acceptance` "A probe JSON reports matched/total row hashes per relation and nth with INVALID witnesses counted, top1-top2 margins at mismatches, and a verdict on whether split-KV makes bytes nth-dependent at kv>=512; the Q8_0 vec_dot variant test passes or names the diverging variant."

```text
- [ ] **CPU-FA-SPLITKV-NTH-INVARIANT-1** [non-inference] If the determinism probe confirms nth-dependent bytes, prototype an nth-independent CPU flash-attention split-KV on an experimental branch: a fixed chunk count (for example 192, divisible by 24/48/96) or fixed chunk length merged in chunk order, replacing `ceil(kv_active/nth)` (`ops.cpp:14105 @ 32a68f0`), gated by identical logits md5 at 24T/48T/96T and decode within -1% of the current split-KV (`intake-3517`).
      · done when: On the experimental branch, logits md5 is identical at 24T/48T/96T on a d32k case and an MTP verify case, test-fa-rowexact passes, and tg is within -1% of the current split-KV per lane (ABBA n>=3), or the box closes with the probe's all-match verdict.
      · gate: CPU-LOGIT-HASH-DETERMINISM-PROBE-1        · inputs: `research/deep-dives/intake-20261205-dec5/w1c-llmasm-qwen4-determinism.md`
```
- **Brief** (`--brief --brief-author intake`): `--where epyc-llama:ggml/src/ggml-cpu/ops.cpp (experimental branch)` · `--approach` "Fix the split count independent of nth, merge in chunk order, gate on cross-nth md5 identity then speed parity; never touch the frozen store." · `--acceptance` "On the experimental branch, logits md5 is identical at 24T/48T/96T on a d32k case and an MTP verify case, test-fa-rowexact passes, and tg is within -1% of the current split-KV per lane (ABBA n>=3), or the box closes with the probe's all-match verdict."

### `handoffs/active/autokernel-akx-program.md` — `## Track: autokernel-cross-workload-keep-gate` → `### Backlog` (bottom)

```text
- [ ] **AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1** [non-inference] Extend the AK keep gate around `AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1` (L49) with: a numeric-class column per touched HIP op leg (INT-EXACT bit-exact vs CPU; FMA-CHAIN bit-exact only vs matched-order reference; FTZ-MULADD for gfx90a f16/bf16 MFMA, bit-exact vs a pinned GPU config plus a flush-aware CPU envelope, per `intake-3570`/`intake-3572`); TensorLean trigger shapes (2^31 offsets, num_splits==1 with NaN-poisoned outputs, zero-length, leading -inf rows, seqused-only varlen); Racer canaries (poison-fill, red zones, boundary values, an eps mutation the tolerance must reject); a cross-config reduction-order canary with every product and C value >=2^-126 including the bf16 vs bf16_1k switch; a Dirigo-style output-location canary; and an offline count of dequantized values below 2^-14 for `AKX-ALL-31.QDEC` (`intake-3518`, `intake-3554`, `intake-3559`, `intake-3562`).
      · done when: The keep-gate report carries a numeric class for every touched op leg, every new canary catches its seeded fault, current champions show zero false positives within the stated runtime budget, and the QDEC sub-2^-14 count is recorded per served quant type.
      · gate: none        · inputs: `research/deep-dives/intake-20261205-dec5/w1i-tensorlean-repo-constellation-platos.md` `research/deep-dives/intake-20261205-dec5/w3a-hip-launch-bitwise-equivalence.md` `research/deep-dives/intake-20261205-dec5/w4b-mfma-bit-accurate-models.md` `research/deep-dives/intake-20261205-dec5/w5a-amd-matrix-core-models.md`
```
- **Brief** (`--brief --brief-author intake`): `--where epyc-llama:tests/test-backend-ops.cpp (experimental branch), epyc-inference-research:scripts/autokernel/` · `--approach` "Add canary cases and a numeric-class column to the existing keep-gate runner; prove each canary with a seeded fault; keep FTZ-safe probe magnitudes on gfx90a." · `--acceptance` "The keep-gate report carries a numeric class for every touched op leg, every new canary catches its seeded fault, current champions show zero false positives within the stated runtime budget, and the QDEC sub-2^-14 count is recorded per served quant type."

```text
- [ ] **MMASIM-CDNA2-MI210-EQUIV-1** [inference] Read, then run, MMA-Sim's CDNA2 equivalence test on the MI210 in an isolated venv (ROCm PyTorch >=2.9, ninja, mmasim 2.1.2, mmasim-kernels; MIT): `tests/equivalence/test_amd_cdna2.py` with trials raised to about 10,000 plus FTZ-boundary vectors, to confirm MI210 numerics equal the modelled CDNA2 MFMA behaviour; if it passes, adopt MMA-Sim as the CPU-side oracle for the FTZ-MULADD keep-gate leg (`intake-3570`, `intake-3573`).
      · done when: A receipt records the per-instruction pass/fail of the CDNA2 equivalence test on the MI210 with trial counts and the added FTZ-boundary vectors, and states whether MMA-Sim is adopted as the keep-gate oracle.
      · gate: none        · inputs: `research/deep-dives/intake-20261205-dec5/w4b-mfma-bit-accurate-models.md` `research/deep-dives/intake-20261205-dec5/w5a-amd-matrix-core-models.md`
```
- **Brief** (`--brief --brief-author intake`): `--where epyc-inference-research:scripts/autokernel/ (isolated venv runner)` · `--approach` "Read the repo first (never execute unread code); isolated venv; one granted MI210 slot; stop on answer (pass or fail)." · `--acceptance` "A receipt records the per-instruction pass/fail of the CDNA2 equivalence test on the MI210 with trial counts and the added FTZ-boundary vectors, and states whether MMA-Sim is adopted as the keep-gate oracle."

### `handoffs/active/kernel-champion-and-promotion.md` — `## Track: autokernel-champion-aggregate` → `### Backlog` (bottom)

```text
- [ ] **FA-VERIFY-P-TAIL-FTZ-PROBE-1** [inference] Probe the suspected softmax-tail flush bias in the default v11 HIP verify attention (fattn-gqa-verify RF7, PREC=0 stores p as fp16 for the P*V MFMA while the row sum adds fp32 p; `fattn-gqa-verify.cu:L250-252, L305 @ 32a68f0`): gate 1 CPU-only on recorded 32K/128K Q*K logits computes the fraction of each row sum from p < 2^-14; gate 2 (one GPU op case) runs only if the median fraction is >=1e-4 and compares PREC=0 vs PREC=1 vs CPU; gate 3 (KLD at 32K) only if gate 2 exceeds the A/A floor (`intake-3570`).
      · done when: A probe JSON reports the gate-1 per-row dropped fraction distribution and either a futility stop (median fraction < 1e-6) or the gate-2 signed relative error of |O| for PREC=0 vs PREC=1 vs CPU, with the gate-3 KLD only if gate 2 exceeds the A/A floor.
      · gate: none        · inputs: `research/deep-dives/intake-20261205-dec5/w4b-mfma-bit-accurate-models.md`
```
- **Brief** (`--brief --brief-author intake`): `--where epyc-llama:ggml/src/ggml-cuda/fattn-gqa-verify.cu (read-only), epyc-inference-research:scripts/benchmark/` · `--approach` "Gate ladder: CPU-only fraction first, one GPU op case second, KLD last; never change the frozen store; the GGML_HIP_VATTN_RF7_PREC knob is the existing remedy if the bias is real." · `--acceptance` "A probe JSON reports the gate-1 per-row dropped fraction distribution and either a futility stop (median fraction < 1e-6) or the gate-2 signed relative error of |O| for PREC=0 vs PREC=1 vs CPU, with the gate-3 KLD only if gate 2 exceeds the A/A floor."

```text
- [ ] **QWEN4-HC-CHAIN-FUSION-SIZING-1** [non-inference] Size the gfx90a substitute for PDL on the Qwen4 hyper-connection chain (combine+norm, down+SiLU, up+gate mix, router GEMM): microbenchmark a two-kernel dependent chain vs the fused kernel under HIP-graph replay to get the per-boundary cost in us, and in the fused or persistent kernel issue the next stage's weight loads before the barrier; ROCm 6.2 has no programmatic-launch attribute, so fusion or persistent-kernel prefetch is the only route (`intake-3513`, `intake-3567`).
      · done when: A microbench JSON reports the per-boundary cost in us with n on the MI210, and the box closes at the first gate if that cost is below 1 us; otherwise it names the fused/prefetch prototype result against the current chain.
      · gate: none        · inputs: `research/deep-dives/intake-20261205-dec5/w1a-vllm-qwen4-pdl-mtp.md` `research/deep-dives/intake-20261205-dec5/w3a-hip-launch-bitwise-equivalence.md`
```
- **Brief** (`--brief --brief-author intake`): `--where epyc-llama:ggml/src/ggml-cuda/ (experimental branch), epyc-inference-research:scripts/kernel_rnd/` · `--approach` "Cheap gate first: measure per-boundary cost under graph replay; only above 1 us try the fused/persistent prefetch variant under the AK keep rule." · `--acceptance` "A microbench JSON reports the per-boundary cost in us with n on the MI210, and the box closes at the first gate if that cost is below 1 us; otherwise it names the fused/prefetch prototype result against the current chain."

### `handoffs/active/model-evaluation-queue.md` — `## Track: qwen-mtp-llamacpp-port` → `### Backlog` (bottom)

```text
- [ ] **QWEN4-MTP-EHPROJ-PR33702-PORT-1** [non-inference] Forward-port llama.cpp PR #33702 (merge `a105b1924`; the MTP eh_proj input becomes one 2D matmul in `src/models/qwen4exp.cpp`, model-graph code only) as one commit onto the experimental Qwen4 branch, which v11, v12-unified and the S1 hip-fuse branch all lack (`intake-3520`).
      · done when: The commit is on the experimental Qwen4 branch, test-llama-archs for qwen4exp passes on CPU and the HIP build, greedy text with MTP on is identical before and after, and pp2048 with MTP on vs off is recorded on the MI210 and CPU 24T.
      · gate: none        · inputs: `research/deep-dives/intake-20261205-dec5/w1a-vllm-qwen4-pdl-mtp.md`
```
- **Brief** (`--brief --brief-author intake`): `--where epyc-llama:src/models/qwen4exp.cpp (experimental Qwen4 branch)` · `--approach` "Cherry-pick one feature per commit with its test; verify identical greedy text; record prefill with MTP on/off; no production change." · `--acceptance` "The commit is on the experimental Qwen4 branch, test-llama-archs for qwen4exp passes on CPU and the HIP build, greedy text with MTP on is identical before and after, and pp2048 with MTP on vs off is recorded on the MI210 and CPU 24T."

### `handoffs/active/speculative-decoding.md` — `## Track: speculative-decoding-mtp-refresh` → `### Backlog` (bottom)

```text
- [ ] **SPEC-VERIFY-CPU-SAMPLER-TIMING-1** [inference] Time the served verify sampler, which runs on the CPU in llama-server v11 (`server-context.cpp:2877`; only the draft top-k(10) is offloaded, `speculative.cpp:905-912 @ 32a68f07a`): full CPU sampler step at verify batch n_max+1 (T 1.0, top-k 20, top-p 0.95) on Qwen3.8-27B+DFlash2 np1 (MI210) and Qwen3.6-35B-A3B MTP (CPU 24T), plus logits device-to-host bytes and us per step from an existing trace; fold the result into `SPEC-GRAM.1` part (1) (`intake-3548`).
      · done when: A timing JSON reports sampler us and logits D2H us per verify step as a percentage of step time for both configurations with n stated, and closes as knowledge-only if the total is below 1% of the step.
      · gate: none        · inputs: `research/deep-dives/intake-20261205-dec5/w2a-pdl-figure-hip-vocabsplit.md`
```
- **Brief** (`--brief --brief-author intake`): `--where epyc-llama:tools/server/server-context.cpp (read-only), epyc-inference-research:scripts/benchmark/` · `--approach` "Instrument or trace the existing served path; no kernel change; stop rule <1% closes; a GPU exact-sampler port stays a monitor until >=3%." · `--acceptance` "A timing JSON reports sampler us and logits D2H us per verify step as a percentage of step time for both configurations with n stated, and closes as knowledge-only if the total is below 1% of the step."

### `handoffs/active/cpu-decode-roofline-program.md` — `## Track: moe-routing-tap-and-locality-measurement` → `### Backlog` (bottom)

```text
- [ ] **MOE-TOPR-CORRECTION-KLD-PROBE-1** [inference] Run the offline CPU-only top-r expert-correction KLD probe on Qwen3.6-35B-A3B (no MI210 grant): base arm = a Q2-class routed-expert copy, high arm = Q4_K_M and Q8_0, masked so the router's top-r experts (r=0,1,2,3, plus a score-threshold arm) take the high copy; KLD on a fixed 10,240-token corpus against the A/A floor (`intake-3515`, `intake-3543`).
      · done when: A KLD JSON reports r=0..3 and the threshold arm against the A/A floor with a stop-on-answer if r=3 KLD <= 0.4x the r=0 KLD and a stop-on-futility at the 5,120-token look if r=3 gives under 25% relative reduction.
      · gate: none        · inputs: `research/deep-dives/intake-20261205-dec5/w1b-moe-expert-correction.md` `research/deep-dives/intake-20261205-dec5/w1g-moe-residual-offload-literature.md`
```
- **Brief** (`--brief --brief-author intake`): `--where epyc-llama:ggml/src/ggml-cpu/ (experimental branch), epyc-inference-research:scripts/benchmark/` · `--approach` "CPU-only masked double mul_mat_id; fixed corpus; A/A floor first; no hybrid MI210 build unless this passes." · `--acceptance` "A KLD JSON reports r=0..3 and the threshold arm against the A/A floor with a stop-on-answer if r=3 KLD <= 0.4x the r=0 KLD and a stop-on-futility at the 5,120-token look if r=3 gives under 25% relative reduction."

**Monitor trigger prose** (Stage 4 appends one dated prose line per monitor at its owner; no checkbox, no index next action):

- **M1** at `handoffs/active/harness-program.md`: Reopen when harness-hub publishes Qwen4 adapter checkpoints with evals (then extend the merge-eval path), or when HARNESS-ADAPTER-LOCAL-PILOT-1 passes its go rule (then build the file-based adapter-sync shim or an Atropos-style loop), or when a full-weight RL run is proposed.
- **M2** at `handoffs/active/cpu-decode-roofline-program.md`: Reopen only if MOE-TOPR-CORRECTION-KLD-PROBE-1 reaches its stop-on-answer (r=3 KLD <= 0.4x r=0).
- **M3** at `handoffs/active/long-context-program.md`: Reopen when EA-POOL-SCREEN files a 'scoring' verdict (then one learned or head-ablation prior arm), or when goombalab/ark publishes kernel code (then read the decode kernels once).
- **M4** at `handoffs/active/kernel-champion-and-promotion.md`: Reopen per row: the CPU verify-sampler timing is >=3% of step; a persistent kernel is proposed (microbench cooperative launch first); the MI210 stack leaves ROCm 6.2 (grep the header for a programmatic launch attribute and trigger); an AMDGCN bitwise or symbolic checker releases code; the llm.asm VNNI PR reports a prefill gain.
- **M5** at `handoffs/active/memory-program.md`: Reopen when memory-program starts a MemRL credit-assignment design over episodic logs (then replay NoteTaker's suffix-return advantage offline on existing logs).
- **M6** at `handoffs/active/model-evaluation-queue.md`: Reopen PLE host prefetch only if the all-HBM PLE ablation in QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1 shows the PLE table must stay on the host; reopen PHOTON when the December release or a paper is fetchable.
- **M7** at `handoffs/active/eval-tower-program.md`: Reopen when an EV lane or AutoPilot selection adopts an LLM judge over candidate pools (then run the public-filter vs judge headroom probe on an existing best-of-N pool).
- **M8** at `handoffs/active/speech-and-multimodal.md`: Reopen when the multimodal-pipeline track schedules an audio-understanding probe for a text-only local model (then the CPU ridge R@5 probe with 3 seeds and a shuffled control).

**Index rows:** none. No new handoff or stub is created, and every target handoff already has exactly one domain-index row. Stage 4 re-runs `python3 scripts/handoffs/index_state.py` and then `--check`.

## B4. Stage-1 preliminary actionables → terminal mapping

| Intake | Stage-1 owner guess | Terminal mapping |
|---|---|---|
| intake-3513 | `speculative-decoding.md` | integrated via P2/P5 |
| intake-3514 | `model-evaluation-queue.md` | knowledge_only via K3 |
| intake-3515 | `quantization-and-low-bit.md` | monitor via M2 |
| intake-3516 | `kv-cache-program.md` | knowledge_only via K2 |
| intake-3517 | `cpu-decode-roofline-program.md#track-cpu-decode-roofline-pro` | integrated via P4 |
| intake-3518 | `kernel-champion-and-promotion.md` | integrated via P4 |
| intake-3519 | `cpu-decode-roofline-program.md` | declined via none |
| intake-3520 | `speculative-decoding.md` | integrated via P5 |
| intake-3521 | `harness-program.md#track-harness-improvement-loop` | integrated via P1 |
| intake-3522 | `harness-program.md#track-harness-selection-and-integration` | integrated via P1 |
| intake-3523 | `harness-program.md#track-harness-improvement-loop` | integrated via P1 |
| intake-3524 | `harness-program.md#track-harness-selection-and-integration` | integrated via P1 |
| intake-3525 | `harness-program.md#track-harness-selection-and-integration` | integrated via P1 |
| intake-3526 | `memory-program.md` | monitor via M5 |
| intake-3527 | `eval-tower-program.md` | monitor via M7 |
| intake-3528 | `none` | integrated via P1 |
| intake-3529 | `ssm-hybrid-acceleration.md` | knowledge_only via K3 |
| intake-3530 | `kv-cache-program.md` | monitor via M3 |
| intake-3531 | `kv-cache-program.md` | monitor via M3 |
| intake-3532 | `research-evaluation-index.md` | monitor via M6 |
| intake-3533 | `speech-and-multimodal.md` | monitor via M8 |
| intake-3534 | `routing-program.md` | knowledge_only via K3 |
| intake-3535 | `harness-program.md#track-harness-selection-and-integration` | monitor via M1 |
| intake-3536 | `rocm-kernel-authoring.md` | knowledge_only via K2 |
| intake-3537 | `kernel-champion-and-promotion.md` | knowledge_only via K1 |
| intake-3538 | `harness-program.md#track-harness-selection-and-integration` | integrated via P1 |
| intake-3539 | `harness-program.md#track-harness-improvement-loop` | integrated via P1 |
| intake-3540 | `memory-program.md#track-memory-program` | monitor via M5 |
| intake-3541 | `harness-program.md#track-harness-selection-and-integration` | integrated via P1 |
| intake-3542 | `harness-program.md#track-harness-selection-and-integration` | integrated via P1 |
| intake-3543 | `cpu-decode-roofline-program.md#track-moe-routing-tap-and-loc` | integrated via P5 |
| intake-3544 | `quantization-and-low-bit.md#track-iqk-iquant-enablement` | knowledge_only via K3 |
| intake-3545 | `cpu-decode-roofline-program.md#track-moe-routing-tap-and-loc` | knowledge_only via K3 |
| intake-3546 | `long-context-program.md#track-attention-matching-kv-compacti` | knowledge_only via K3 |

## B5. Steering reconciliation (all 21 rows; verbatim text is in the JSON `steering_reconciliation`)

| Seq | Disposition | Plan ref | Reason |
|---|---|---|---|
| 1 | planned | P1 | Both explicit questions answered in Part A (note 12 via P1, note 1 via P2); every other brief item routed to P3-P5, M1-M8 or K1-K3. |
| 2 | planned | P2 | Figure 3 reused for visual form only in AMD-AI-LAB-CHAIN-TIMELINE-1; ROCm 6.2 has no PDL equivalent, so the gfx90a route is fusion/persistent prefetch (QWEN4-HC-CHAIN-FUSION-SIZING-1 in P5); vocab-split sampling replaced by the CPU sampler timing because served verify sampling runs on the CPU. |
| 3 | planned | P5 | MoE Expert Correction reduced to a CPU-only top-r KLD probe (MOE-TOPR-CORRECTION-KLD-PROBE-1); target A3B models already fit the MI210 at Q8_0 and DS41F has no fitting resident low-bit base, so the hybrid hand-off work is monitor M2. |
| 4 | planned | P4 | llm.asm #134's causal claim overturned; the real CPU thread-count dependence is FA split-KV, probed by CPU-LOGIT-HASH-DETERMINISM-PROBE-1 with a gated nth-invariant prototype; split-K verify stripes need no port (K2). |
| 5 | planned | P4 | TensorLean repo triggers and Racer/Dirigo canaries fold into AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1; the author bug-status counts were not found in any source and are not cited. |
| 6 | context-only | — | nvdriver PR #476 is relevance low (the operator's own note says nothing in the kernel path transfers); not dived; entry declined with no figure cited. |
| 7 | planned | P5 | PR #33702 is model-graph code in qwen4exp.cpp only (not shared ggml-cuda) and is absent from all our branches; forward-ported by QWEN4-MTP-EHPROJ-PR33702-PORT-1. |
| 8 | planned | P1 | Inkling Codex adapter numbers verified with narrowings (pass@3 CI crosses zero; efficiency figures on commonly solved tasks only); its GGUF artifacts enter HARNESS-ADAPTER-ADOPT-ARTIFACT-AUDIT-1. |
| 9 | planned | P1 | Qwen4 adapter telemetry verified from the live api/state (100 rollouts/step, pi finished 300 steps); posted progress overturned; adapter release is the M1 trigger; offline merge path stays HARNESS-ADAPTER-MERGE-EVAL-1. |
| 10 | planned | P1 | HF blog totals are the sum of three runs (~199 steps/adapter); used as the cost anchor in the note-12 answer (K1). |
| 11 | planned | P1 | LFM3-1.7B pi result verified (+10.7 +/- 6.7 pp, CI +4.0..+17.4) and used as the pilot effect-size prior and go-rule input. |
| 12 | planned | P1 | local-apple MLX pilot verified as the cost template (50 groups x 8 rollouts in 7.2 h; 150 held-out tasks); informs the pilot shape. |
| 13 | planned | P1 | Note 12 answered: adopt published adapters first; local pilot re-specified as synchronous GRPO with a preflight; note-12 inputs corrected (rollouts/step, d1k vs d32k throughput, BF16 size, Qwen3.8 dispatch figure); Qwen4 own-harness RL projected at 1-2 months per harness for 120 steps. |
| 14 | planned | M5 | NoteTaker verified with narrowings (separate model per benchmark, about 70 h on 8 H200 each); only the suffix-return advantage is reusable, held as monitor M5. |
| 15 | planned | M7 | Code-judge gains are narrower than stated (public-pass subset, failed prospective joint test); filter-before-judging probe held as monitor M7. |
| 16 | planned | P1 | CARAT and two other allocation methods show gains only at >=128 prompts or G>=8-16; at 30 tasks x 8 the pilot screens out 0/1 base-pass tasks instead (HARNESS-ADAPTER-LOCAL-PILOT-1). |
| 17 | planned | K3 | Hybrid-Recast is PDF-only and stays stage1-unverified; recorded as knowledge-only with no figure cited; the verified retrieval-aware distillation alternative is monitor M3. |
| 18 | planned | M3 | Ark is trained from scratch with no conversion experiment and an empty repo; only a learned write-time eviction scorer could transfer; held as monitor M3. |
| 19 | planned | M6 | PHOTON December release unreachable (HTTP 429); the July critique shows the headline multiple is throughput per KV GiB from one small cell; watch-only monitor M6. |
| 20 | planned | M8 | Constellation numbers are 100-way latent retrieval (chance 5%, n=100, one seed) and come from the Constellation README, not the Hazy blog; CPU probe held as monitor M8. |
| 21 | context-only | — | Authorisation executed in Stage 2: every recommended dive and expansion ran and four Stage-2b waves completed (cap reached); it authorises no handoff writes, which wait for this plan's approval. |

Note for the main session: the validator CLI needs the session at `stage: "stage3"`, and it rejects retained steering rows whose disposition is `null`. The committed `.research-session.json` has `stage: "stage2-closeout-complete"` and null dispositions. Validation below used a temp copy with only those two fields changed (`stage` set to `"stage3"`; retained dispositions set to `"context-only"` with reason `"pending Stage-3 reconciliation"`); see the hand-back.

## Complete recommendation mapping

| Ledger row | Source or review | Retained recommendation | Terminal plan mapping |
|---|---|---|---|
| D5-W1A-01 | intake-3513 | Add optional levers[].chain_timeline (schema amd-ai-lab.chain_timeline.v1: unit 'us', window decode_token/moe_block, shape string, before/after {commit, launches, span_us, kernels[{k,start_us,dur_us}]}, saved_us, n_windows, internal{trace paths + sha256}) and render it in renderLeverRows (app.js:527-555 @ d6f22d3) as a static two-lane SVG row (colspan=6) under the lever. NO prologue_us field and NO launch-gap segment (not observable on MI210). First fix the source drift: data/serving_scoreboard.json has 8 levers / 6 eras vs 28 / 12 in catalog.json, so running export_amd_ai_lab.py today would drop 20 levers. Exporter needs no code change (levers pass through; chain_timeline.internal is stripped by strip_internal). Seed row: 'Wave 5 (Ink2+35g)' cc512e8cd from /mnt/raid0/llm/tmp/c26-campaign-20261130/w5_ink2_trace_{off,on} (reproduces the row's 3,581.8 -> 3,346.2 GPU ms exactly). Done when: node --check app.js, node tests/browser.cjs and one rendered strip whose saved_us equals the trace recomputation. | P2 / AMD-AI-LAB-CHAIN-TIMELINE-1 |
| D5-W1A-02 | intake-3513 | Preserve the raw rocprofv3 before/after kernel_trace.csv pairs behind lever rows: copy (zstd) + sha256 the scratch traces (89 under /mnt/raid0/llm/tmp/s1-q4-fuse/, plus c26-campaign w5_ink2_trace_off/on) into epyc-inference-research data/ or a retained-raw dir, keyed by commit SHA, not wave label (S1 'Wave 23' in C27-r9 and s1-q4-fuse/wave23_* are different levers). Capture the missing OFF trace for Wave 16A (GGML_HIP_Q8MF_TRIPLE_W16A=0, same binary 5eca1729e, Qwen3.6 tg128@d1024) so its row has a pair. | P2 / AMD-AI-LAB-TRACE-RECEIPTS-1 |
| D5-W1A-03 | intake-3513 | Qwen4 MI210 PLE host prefetch: the n-gram row ids are already computed host-side in llm_graph_input_ple::set_input (qwen4exp.cpp:1556-1626 @ 23309c0d1, single PLE layer :72), so gather the ple_n_heads x n_tokens rows from the host table in set_input into a small pinned staging input (or launch the H2D on a second HIP stream at graph start with an event wait at the PLE layer) instead of the mid-graph CPU GET_ROWS split. Gates: GGML_SCHED_DEBUG split count drops by the PLE split; bit-exact logits vs default-PLE; then np=1 d1k/d32k and MTP d2 tg on MI210 vs default-PLE (75.62 / 60.46 t/s) and vs the pending all-HBM PLE ablation. | M6 |
| D5-W1A-04 | intake-3513 | Size the gfx90a substitute for PDL on the Qwen4 hyper-connection chain (combine+norm -> down+SiLU -> up+gate-mix -> router GEMM; in-house k_q4hc_mix / cmix8 / router kernels): (1) microbenchmark a 2-kernel dependent chain vs the fused kernel under HIP-graph replay to get the per-boundary cost in us (the 'saved' the dashboard can quote); (2) in the fused or persistent (atomic generation barrier, Wave 14B-Fix pattern) kernel, issue the next stage's weight loads before the barrier spin. Drop at the first gate if per-boundary cost is < 1 us. | P5 / QWEN4-HC-CHAIN-FUSION-SIZING-1 |
| D5-W1A-05 | intake-3513 | Census: with Qwen4 MTP d3 and sampling temp 1.0 / top-k 20 / top-p 0.95 on MI210, record from one rocprofv3 trace whether verify-step top-k runs as the vocab-split two-pass kernel (k_top_k_fast_p1/p2, ggml-cuda/top-k.cu:235-278 @ 23309c0d1, grid nb x nrows) or as one block per row (k_top_k_radix, :73-144), and whether top-p/backend sampling is on (common/sampling.cpp:414-429 turns backend_sampling off for grammar/reasoning budget/rng_poskey). If one-block-per-row is hit, route verify to the split kernel. | decline: premise overturned — served verify sampling runs on the CPU in llama-server v11, so a GPU top-k census has nothing to count; the CPU sampler timing replaces it |
| D5-W1A-06 | intake-3513 | Cite batch-invariant RL (0/682,536 mismatches, 79.4-92.7% throughput) as the throughput cost of determinism; no RL rollout on this host. | K1 |
| D5-W1A-07 | intake-3520 | Forward-port llama.cpp PR #33702 (merge a105b192467c; reshape the MTP eh_proj input to 2D) as one commit onto the llama.cpp-experimental Qwen4 branch. Gates: test-llama-archs -a qwen4exp (CPU) + test-backend-ops; identical greedy text MTP on/off; then MI210 and CPU 24T pp2048/pp8192 with MTP on vs off (expect the MTP prefill overhead to shrink; decode unchanged). | P5 / QWEN4-MTP-EHPROJ-PR33702-PORT-1 |
| D5-W1B-01 | intake-3515 | MI210 hand-off microbench (K1b/K1e equivalent): (a) llama.cpp HIP per-layer graph-split cost with a tiny per-layer CPU island (-ot norm weights=CPU) on a dense model, np=1, tg128; (b) a single-workgroup HIP spin kernel on hipHostMalloc fine-grained coherent memory vs a BAR-mapped device buffer, 8 KB payload round trip, n=2,000. Output: us per hand-off, p99. Gate: if (b) <= 10 us and (a) >= 100 us, file a design note that the C24 cpu-share collapse floor is scheduler hand-off, not CPU compute. | M2 |
| D5-W1B-02 | intake-3515 | Offline CPU-only gate for Q38FN before any MI210 build: build an IQ2_XXS-routed-expert + served-UD-IQ4_XS-rest hybrid GGUF, measure r=0 KLD vs the UD-IQ4_XS reference (A/A floor alongside), then emulate r=3 top-gate replacement via an eval callback (port of the source's moe-emulate). Proceed only if r=3 KLD is within a predeclared multiple of the A/A floor AND the projected MI210 decode (IQ2 resident, 31.9 GiB) beats the in-house 76.68 t/s moe-cache hybrid. | M2 |
| D5-W1B-03 | intake-3515 | Record: do not pursue IQ2-resident + CPU-corrected experts for Qwen3.6/Qwen4-35B-A3B (Q8_0 fits the MI210) or DS41F (IQ2 copy ~130 GiB > 64/128 GiB). The Qwen4 MI210 slowdown (0.467x vs Qwen3.6 at np=1 d1k) is the open all-HBM PLE ablation, which fits without any correction scheme. | K3 |
| D5-W1B-04 | intake-3515 | Note for any MI210 IQ2-expert decode path: IQ2 matvec kernels copy a 2-8 KB grid into LDS per workgroup, which dominates on 512-input expert rows (source: IQ2_S down 55 us vs Q2_K 9 us on B580); check the HIP mmvq IQ2_XXS/IQ2_S path with the 256x8 expert shapes in test-backend-ops perf before choosing IQ2 over Q2_K. | K2 |
| D5-W1C-01 | intake-3517 | Prototype an nth-independent CPU FA split-KV: chunk count fixed (e.g. 192 chunks, divisible by 24/48/96, or a fixed chunk length) and merged in chunk order, so boundaries depend on kv_active only (ops.cpp:14105 @ 32a68f0 today uses ceil(kv_active/nth)). Gate ladder: (1) logits md5 identical at 24T/48T/96T on Q38FN UD-IQ4_XS d32k np1 and MTP verify D4; (2) test-fa-rowexact passes; (3) tg within -1% of current split-KV per lane (ABBA n>=3). | P4 / CPU-FA-SPLITKV-NTH-INVARIANT-1 |
| D5-W1C-02 | intake-3517 | Add a unit test that pins bitwise equality of the Q8_0 x86 vec_dot variants that nth can select (nrc=1 AVX-512 VNNI path, nrc=2 2x2 path, tinyBLAS Q0 for n>=2) on random blocks, plus a mul_mat thread sweep (nth 1/24/48/96, FA split-KV off) asserting identical output bytes. | P4 / CPU-LOGIT-HASH-DETERMINISM-PROBE-1 |
| D5-W1C-03 | intake-3517 | Do not port the A5 one-rounding-per-block Q8_0/Q4 dot to ggml-cpu: accuracy-only (author 12-20% lower mean error vs f64), no decode speed on a BW-bound path, and it changes every logit, forcing a re-baseline of all bit-exact receipts. | K2 |
| D5-W1C-04 | intake-3516 | No port. Record that ea7512b's lever (keep K+1<=4 MTP verify on split-KV decode attention at >=512 ctx) is already covered by HIP vec FA parallel_blocks + combine on MI210 and by CPU split-KV for verify rows (GGML_CPU_FA_SPLIT_KV_MAX_N). | K2 |
| D5-W1C-05 | intake-3517 | Watch the announced follow-up VNNI PR (author's fork claims 1.5-2.6x prompt on Zen 4/SPR) for its block-sum VNNI kernel; re-read only if it reports prompt throughput above llama.cpp on the same host. | M4 |
| D5-W1D-01 | intake-3521 | Answer note-12: record in-house adapter build cost as ~93 B300-hours wall-GPU per adapter (200 steps x 7 min x 4 GPUs) on hardware (B300, FP8-class) not in this host, and token cost as a 0.2-1.8M/step range, not the 1.1-1.8M point estimate; recommend adopt-published-adapter + BF16 merge path over in-house training. | K1 |
| D5-W1D-02 | intake-3521 | Verify the Inkling-2-Mini-codex-adapted-GGUF Q8_0 file size (card says ~28 GB vs ~290 GB expected for 276B) via HF file listing before any download or planning. | P1 / HARNESS-ADAPTER-ADOPT-ARTIFACT-AUDIT-1 |
| D5-W1D-03 | intake-3521 | Re-poll the Qwen4 harness-adapter live api/state when adapter checkpoints or evals appear; treat the inline thread's eval and progress claims (intake-3535) as unverified author claims until then. | M1 |
| D5-W1E-01 | intake-3525 | Run an 8-rollout x ~10-group SMOKE of the in-house loop first (rollout on llama.cpp Q8_0 + F16 LoRA, rescoring on MI210 PyTorch) and measure: seconds per group (collection vs optimization), completion tokens/group, and per-turn /logprob_llama - logprob_torch/ drift against intake-3525's 0.2-nat rule, before committing the 50-group run. | P1 / HARNESS-ADAPTER-PILOT-PREFLIGHT-1 |
| D5-W1E-02 | intake-3525 | Define the held-out readout as 150 tasks (not 100) with paired seeds, bootstrap CI over task sources, and a pre-registered rule: go only if the paired CI LOWER bound >= +5 pp and point >= +10 pp; if the admissible-task pool cannot supply 150 held-out + 30 train, record the shortfall and expected CI half-width (~+/-8 pp at n=100 from intake-3524's +/-6.7 at n=150). | P1 / HARNESS-ADAPTER-LOCAL-PILOT-1 |
| D5-W1E-03 | intake-3525 | Preflight the stack pieces the pilot needs that are not evidenced here: (a) LFM3 arch support in the frozen-production-adjacent experimental llama.cpp, (b) a ROCm PyTorch + PEFT env on MI210 with LFM3 conv-layer fallback (HF run needed a patched causal_conv1d), (c) per-token logprob + exact token-id capture from llama-server. | P1 / HARNESS-ADAPTER-PILOT-PREFLIGHT-1 |
| D5-W1E-04 | intake-3539 | Adopt intake-3539's TITO capture contract (exact prompt/completion token IDs + per-token logprobs + loss mask) as the schema for the in-house llama.cpp rollout recorder. | P1 / HARNESS-ADAPTER-PILOT-PREFLIGHT-1 |
| D5-W1E-05 | intake-3537 | Do not pursue bitwise rollout/trainer matching for the pilot; log the drift distribution (mean/max /dlogp/ per turn) as a measured number instead and revisit only if drift exceeds the 0.2-nat replay rule on >50% of turns. | K1 |
| D5-W1F-01 | intake-3526 | Offline probe: replay NoteTaker's suffix-return advantage (rl/advantage.py logic, ~30 lines) on existing orchestrator episodic logs (strategy_store / raw-log) to test whether 'later-task payoff' credit differs from next-task credit on our data; CPU only, no training. | M5 |
| D5-W1F-02 | intake-3526 | Do not schedule an SFT+RL notebook-writer run; record 70 h x 8 H200/benchmark as the cost anchor. | K3 |
| D5-W1F-03 | intake-3540 | If D5-W1F-01 proceeds, clone read-only and port rl/advantage.py + tests/test_notetaker.py advantage cases; do not run the Slime stack. | M5 |
| D5-W1F-04 | intake-3527 | Smallest probe: take an existing EV/AutoPilot best-of-N pool with deterministic pass/fail labels, compute (a) public-filter-only choice, (b) per-generator pass-rate prior, (c) perfect-chooser headroom; only if headroom >= ~5 pp run the local-judge arm on a quarter lane. Report gain next to headroom. | M7 |
| D5-W1F-05 | intake-3528 | Add per-rollout (task, success, completion tokens, wall time, truncation) logging to the first 30x8 LFM3 pilot pass; run offline replay of uniform vs 2-wave token-priced allocation and report zero-gradient-group share and failed/success length ratio. Adopt a live allocator only if >=30% of groups are degenerate AND failure/success wall-clock ratio >=2. | P1 / HARNESS-ADAPTER-LOCAL-PILOT-1 |
| D5-W1G-01 | intake-3543 | Run the offline top-r correction KLD probe (CPU only, no MI210 grant): Qwen3.6-35B-A3B base arm = IQ2_XXS/Q2_K expert copy, high arm = Q4_K_M (README reference) and Q8_0; masked double mul_mat_id so the router's top-r (r=0,1,2,3, plus a RapidMoE-style score-threshold arm) take the high copy; KLD on 10,240 tok wiki.test.raw with the A/A floor; stop-on-answer if r=3 KLD <= 0.4x the r=0 KLD (README ratio is 0.020/0.064=0.31), stop-on-futility at the 5,120-token look if r=3 gives <25% relative KLD reduction. | P5 / MOE-TOPR-CORRECTION-KLD-PROBE-1 |
| D5-W1G-02 | intake-3543 | Only if D5-W1G-01 passes: gfx90a microbench of one per-layer GPU<->CPU activation round trip (pinned buffer + flag, hipLaunchHostFunc vs polling) with two samples during load; need <= ~50 us/layer to keep sync under ~20% of decode as in RapidMoE Sec 4.2. | M2 |
| D5-W1G-03 | intake-3543 | Record in the DS41 evaluation that no resident-base residual scheme fits a 64 GB MI210 for DS41 (~214 GB at 1.75 bpw, ~252 GB at 2.06 bpw, derived from the 519 GB MXFP4 file) and that the measured pure-CPU 96T np=1 20.65 tok/s outranks the hybrid arms already run; keep DS41-W-57 scoped to attention/shared/MTP offload. | K3 |
| D5-W1G-04 | intake-3544 | Keep low-rank HBM-resident compensators (rank 16-32, ~1-3% of expert bytes) as the alternative arm in D5-W1G-01 only if the CPU-recompute arm fails the sync gate. | K3 |
| D5-W1G-05 | intake-3545 | Close the Qwen4-35B-A3B '>64 GB' question: finish the already-open all-HBM PLE ablation in QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1 (PLE IQ4_NL 11.52 GB on HBM on top of 37.09 GiB peak fits 64 GB) instead of any offload mechanism; the 0.467x np=1 d1k slowdown is host-mmapped PLE sync, not expert bandwidth. | K3 |
| D5-W1H-01 | intake-3530 | After EA-POOL-SCREEN files its verdict: if it says 'scoring' (pooled/ChunkEA arms beat random-span), add one arm = a write-time learned router probe for the 16 global layers of Qwen3.8-27B: per (layer, KV group) logistic W_R on the layer input x_t, trained offline on the frozen model with Ark's sampled-query objective turned into a keep label (key's share of attention mass from /Q/=10 sampled later queries, captured with the dense-teacher sampler in scripts/lsa/lsa_pca_capture.py), scored on the same AM-PORT-2B 60 items at keep 0.8/0.5 versus EA. If the verdict is 'mechanics', do not build it: a router without Ark's fold cannot fix eviction; the fold's training-free analog is AM's beta/value refit (AM-PORT-4). | M3 |
| D5-W1H-02 | intake-3530 | When goombalab/ark publishes code, read the packed-attention decode kernel and the log-space linear prefill/decode kernels and record (a) whether intra-chunk scores run as max-shifted matmuls (MFMA-portable on gfx90a) or per-element logsumexp, and (b) the ragged per-group work partition; no port before that. | M3 |
| D5-W1H-03 | intake-3546 | Record Raven as architecture knowledge only (RSM routing/forgetting decomposition; NIAH-3 collapse at 32K as the fixed-state limit that justifies Ark's KV cache). No build, no run. | K3 |
| D5-W1H-04 | intake-3529 | Record Hybrid-Recast (intake-3529, PDF-only, stays stage1-unverified) as knowledge only: no local conversion, and cite none of its figures or mechanisms until a verifiable read exists. | K3 |
| D5-W1I-01 | intake-3518 | Extend AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1 case list with TensorLean's upstream bug triggers: ne>=2^31 offset-overflow shapes, split-KV num_splits==1 + NaN-poisoned outputs, zero-length (seqlen_q/k==0, empty page table, head_dim==0), all -inf leading block rows, varlen with seqused only. | P4 / AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1 |
| D5-W1I-02 | intake-3533 | Add a bounded CPU probe row: Dasheng-0.6B + Qwen3-8B L-3 states + closed-form ridge on AudioCaps (1,200 fit / 100 test, 100-way R@5, shuffled control, 3 seeds), pass bar R@5 >= 40% and shuffled <= 8%; stop-on-futility if R@5 < 15% after seed 1. | M8 |
| D5-W2A-01 | intake-3547 | Amend D5-W1A-01 (dashboard chain_timeline strip): draw our own two-lane before/after strip in Figure 3's visual grammar (kernel bars, ghost outline for removed dispatches, 'saved' bracket) but (1) no 'launch gap' and no 'setup before wait' fills, (2) x-axis in measured us from a rocprofv3 kernel_trace window with n, (3) bracket labeled with measured saved_us and n, (4) do not copy vLLM's JS constants (abstract, internally inconsistent units). The gfx90a 'replacement for PDL' shown is (a) fusion (N bars collapse to 1) and persistent-kernel prefetch only as a shorter dur; not (b) a launch attribute. | P2 / AMD-AI-LAB-CHAIN-TIMELINE-1 |
| D5-W2A-02 | intake-3548 | Correct D5-W1A-05's premise and replace its census with a timing: on llama-server @ v11 the target verify sampler runs on the CPU (server-context.cpp:2876-2877 @ 32a68f07a); only the draft top-k(10) is backend-offloaded (speculative.cpp:907-912, common.h:339). Fold into SPEC-GRAM.1 part (1) (speculative-decoding.md:115 @ d6f22d3): time the full CPU sampler step at verify batch n_max+1 (vocab 248320, T 1.0, top-k 20, top-p 0.95) on Qwen3.8-27B+DFlash2 np1 (MI210) and Qwen3.6-35B-A3B MTP (CPU 24T), plus logits D2H bytes and us per step from an existing rocprofv3 trace. Stop rule: sampler + D2H < 1% of step -> close knowledge_only. | P5 / SPEC-VERIFY-CPU-SAMPLER-TIMING-1 |
| D5-W2A-03 | intake-3548 | Conditional on D5-W2A-02 >= 3% of step: port the hierarchical-maxima exact top-k/top-p (levels max-16/max-256, 512-bin histogram tier pick, 64-bit (ordered logit, index) keys, top-p mass from FP32 block sums + FP64 merge) as a ggml HIP backend sampler that emits compact (id, logit) lists for verify rows, and lift the server-context.cpp:2876 'multiple samples per batch' TODO. Launch plainly, one WG per CU (104 on MI210), never cooperatively. Gate: bit-exact kept sets vs CPU sampler on captured verify rows, PIT/KS gate (SPEC-PIT.1), then step-ms A/B. | M4 |
| D5-W2A-04 | intake-3549 | Record the answer to 'what replaces PDL on gfx90a': (a) fusion / persistent kernel with in-kernel prefetch before a barrier - the D5-W1A-04 route is the only one. (b) a HIP launch attribute: none documented; hipExtAnyOrderLaunch only drops ordering, has no wait/signal, and is noted unsupported on GFX9xx. (c) nothing: no. Keep ggml's PDL wrappers CUDA-only (common.cuh:119-134 @ 32a68f07a) and do not budget any launch-flag experiment. | K2 |
| D5-W2A-05 | intake-3548 | Record a persistent-kernel launch rule: vLLM measured that on ROCm a cooperative launch goes to a separate device queue and slowed every kernel of the following HIP-graph replays (+15.6% ITL at c1, ~20 us per call, MI355X), so it launches grid-barrier kernels plainly with one program per CU. Apply to any gfx90a persistent/grid-barrier kernel (Wave 14B-Fix style) and to the dormant cooperative backend-sampling softmax (softmax.cu:637-651 -> hipLaunchCooperativeKernel @ 32a68f07a). Before any use of hipLaunchCooperativeKernel on MI210, run a 2-arm microbenchmark (cooperative vs plain launch of the same kernel inside a replayed HIP graph, n>=20 replays) to see whether gfx90a shows the same queue penalty. | M4 |
| D5-W2B-01 | intake-3550 | CPU determinism receipt probe in Vosti Table-1 style on an experimental CPU build (never the frozen v11 store): same prompts (n>=20, kv>=512 and <512), greedy full-logit hash compared across nth in {24,48,96}, batch/ubatch sizes, and cold vs prefix-cache-warm; count bitwise-matched pairs / total, with FA split-KV on and off. Stop on first mismatch pair family (confirms) or on all-match at kv>=512 (overturns the code-reading finding). | P4 / CPU-LOGIT-HASH-DETERMINISM-PROBE-1 |
| D5-W2B-02 | intake-3554 | Extend AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1 with Racer's four blind-spot canaries for fused-vs-unfused HIP/CPU kernels: (1) poison-fill (NaN / 0xFF pattern) output and scratch buffers before launch, (2) red-zone guard bands around output allocations checked after launch, (3) boundary-value inputs at threshold equality and -inf rows, (4) below-tolerance mutation: seeded eps-level formula fault (e.g. +eps vs -eps) that the tolerance must still reject, using a float64 reference, plus self-comparison of one kernel across launch configs (split count / tile). | P4 / AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1 |
| D5-W2B-03 | intake-3554 | Monitor for an AMDGCN-capable symbolic or bitwise equivalence checker (ingest arXiv 2609.11356 and 2609.19611 first); do not build a PTX-to-GCN port of Racer. | M4 |
| D5-W2C-01 | intake-3551 | Record the pilot-trainer decision: AsyncGRPOTrainer is vLLM-contract-bound; for 1-GPU MI210 + CPU llama.cpp rollouts use a minimal synchronous GRPO loop with trainer-side rescoring (intake-3525 design) rather than adopting AsyncGRPO; keep AsyncGRPO as the reference for staleness/importance-ratio semantics. | K1 |
| D5-W2C-02 | intake-3551 | If AsyncGRPO is still wanted: preflight whether generate_one_turn(prompt_ids) override plus llama-server token-id/logprob capture and a LoRA reload path can satisfy the trainer processed-logprob check (cost estimate; do not run). | M1 |
| D5-W2C-03 | intake-3552 | Do not build rollout-tree allocation into the 400-rollout pilot; revisit only if the pilot shows >50% zero-variance groups and the task pool grows well past 30. | M1 |
| D5-W2C-04 | intake-3553 | For the pilot, reuse base-model screening pass rates to drop tasks with pass rate 0 or 1 before training (filter_prompt-style), rather than implementing Pilot-Commit; log frac of zero-std groups as a futility look. | P1 / HARNESS-ADAPTER-LOCAL-PILOT-1 |
| D5-W2C-05 | intake-3556 | Fetch the PDF (aclanthology.org/2026.findings-emnlp.2050.pdf) and extract models, datasets and abstraction-library sizes before any design use; tie to the NoteTaker offline probe D5-W1F-01 as a retrieval-only baseline. | M5 |
| D5-W2D-01 | intake-3555 | Keep the Fujitsu PHOTON December press release (intake-3532) as monitor: when the release or a paper is fetchable, check its claims against the disclosure list in the verified critique (intake-3555): same-backbone quality, batch/concurrency/precision, and a GQA/MLA baseline. | M6 |
| D5-W2D-02 | intake-3555 | Record the TPM-vs-wall-clock caveat as a measurement-shape note: any vendor 'per GPU' multiple is not a serving number until batch, concurrency, precision are stated. | K3 |
| D5-W2D-03 | intake-3557 | Cheap head-importance probe (training-free): ablate each KV head of the 16 global layers on a frozen Qwen3.8-27B using a synthetic KV-retrieval probe and rank heads; use ranking as per-head keep-ratio prior for Expected Attention (after EA-POOL-SCREEN verdict). No distillation. | M3 |
| D5-W2D-04 | intake-3557 | Do not plan local conversion of any production model by this recipe; revisit only if a released converted checkpoint of a model we already serve appears. | K3 |
| D5-W2D-05 | intake-3558 | Knowledge only: add HAM next to Ark as 'jointly trained surprise-routed KV + RNN'; no local experiment. Revisit only if a released HAM checkpoint at >=7B or a conversion recipe appears. | K3 |
| D5-W3A-01 | intake-3567 | Record as settled: on the ROCm 6.2 MI210 stack the PDL replacement is (a) fusion or (b) a persistent kernel that prefetches before an in-kernel barrier; (b') two kernels on two CU-disjoint streams (hipExtStreamCreateWithCUMask) with an in-kernel producer flag is the same principle split across dispatches and is only deadlock-free with disjoint CU masks. No hipLaunchKernelEx, no programmatic attribute; the programmatic graph-edge enum has no device trigger. Budget no launch-flag or graph-edge PDL experiment. | K2 |
| D5-W3A-02 | intake-3567 | Re-check trigger: when the MI210 stack moves off ROCm 6.2, grep the installed hip_runtime_api.h for hipLaunchKernelEx, hipLaunchAttributeProgrammatic*, and a declared hipTriggerProgrammaticLaunchCompletion. Only if all three exist: a 30-minute probe on gfx90a of a two-kernel chain (producer trigger early, consumer prologue = weight load) in a captured graph, n>=20 replays, metric = consumer start minus producer end from rocprof timestamps (lower is better), stop on first replay showing no overlap. | M4 |
| D5-W3A-03 | intake-3559 | Extend AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1 (autokernel-akx-program.md:L49 @ d6f22d3; HIP arm PASS 2026-12-04, CPU arm open) with a cross-config reduction-order canary. For each touched float-reduction op (SOFT_MAX, FLASH_ATTN_EXT, MOE_WEIGHTED_REDUCTION, RMS_NORM), run two or more launch configs of the same kernel (block size, split count / parallel_blocks, nth on CPU) on the paper's +L/-L/r cancellation inputs: r on an otherwise empty axis, the pair walked along it. Classify configs into bitwise classes by where r is absorbed. On gfx90a use fp16-NORMAL magnitudes (r >= 2^-14 with L scaled to keep r below half an ulp of fp32 at L), because MI200 fp16 MFMA flushes subnormals. Metric: number of bitwise classes per op versus configs that the keep gate treats as interchangeable (lower is better). Stop when every touched op is classified. Region: MI210 one slot plus one CPU quarter, minutes. | P4 / AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1 |
| D5-W3A-04 | intake-3559 | Monitor for a code release of the AMDGCN bitwise-equivalence checker. If released: run it on hipcc --save-temps AMDGCN for gfx90a of the C27 FA and mmf (f16/bf16 MFMA) kernels in two configs each, and grade it against the D5-W3A-03 canary classes (sound = no over-merge). Skip MMQ int8 MFMA bodies: integer accumulation is exact, so only their float epilogues matter. | M4 |
| D5-W3A-05 | intake-3562 | Smallest adoption step for fused-vs-unfused HIP/CPU gates: add an output-location-targeted adversarial canary to AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1. For each fused op versus its unfused reference chain, pick locations = first/last element written by the first and last workgroup, wave64 boundary lanes 63/64 of workgroup 0 (CPU: first/last thread chunk and the 16-lane AVX-512 tail), first/last tensor element. For each chosen location, zero all inputs outside its read set and fill its read set with large-magnitude opposite-sign values (float64 reference), then compare at the gate tolerance. Prove it with a seeded off-by-one reduction bound (Dirigo Figure 2 class) that random inputs miss. Metric: seeded faults caught (higher better) and false positives on current champions (must be 0). | P4 / AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1 |
| D5-W3B-01 | intake-3561 | Build the EPYC llama.cpp full-logit hash probe from Vosti's harness shape on an experimental CPU build (never the frozen v11 store): seeded token-id prompts (BOS first, no special ids), lengths straddling page/chunk boundaries (Vosti uses 33 lengths 17..8193 for batch, ubatch budgets 64..1024, prefill/decode lengths 257/8192/32768, 128 output tokens), relations batch (np slots, companions, fresh process singleton), chunk (-ub), prefill-vs-decode (teacher-forced prefill of prompt+y[:i]), cold vs warm prompt cache; add the EPYC axes nth 24/48/96 and split-KV chunk on/off. Compare every float32 bit of the full vocabulary row (sha256 per row, byte compare), require witnesses (positive cached-token count, observed batch>1, real chunking) else mark INVALID not PASS. Metric: matched pairs / total, higher better. Stop on first mismatch family; all-match at kv>=512 overturns the code-read chunk=ceil(kv_active/nth) claim. | P4 / CPU-LOGIT-HASH-DETERMINISM-PROBE-1 |
| D5-W3B-02 | intake-3560 | Add near-tie margin logging to the D5-W3B-01 probe at zero extra runs: at every step where the paired logits rows differ, record top1-top2 margin of the reference row and whether argmax changed, then report mismatches by margin bucket. This tests the MarginGate premise on our stack without adopting its policy. | P4 / CPU-LOGIT-HASH-DETERMINISM-PROBE-1 |
| D5-W3B-03 | intake-3563 | For the pilot, record the following in the pilot spec: sample rollouts with temperature only (top_k=0, top_p=1, no min_p) or log the truncation mask, because the blog's Source-2 mismatch makes the importance ratio undefined for masked tokens; and have the trainer rescore old-policy logprobs itself (llama.cpp Q8_0 CPU sampler logprobs and PyTorch bf16 trainer logprobs differ), carrying an explicit per-sample policy-version tag. | P1 / HARNESS-ADAPTER-LOCAL-PILOT-1 |
| D5-W3B-04 | intake-3563 | Do not adopt any of the 16 libraries for the 2-day pilot. Keep Atropos (HTTP environment-server, single-GPU PyTorch trainer, peft LoRA adapter-only sync) as the only shim candidate; estimate, do not build, the llama-server adapter. | M1 |
| D5-W3B-05 | intake-3564 | Write the harness adapter's rollout log in TrainingTrace shape (node_id, prompt_token_ids, completion_token_ids, per_token_logps, loss_mask) so pilot data is portable to HarnessAsyncGRPOTrainer or a custom GRPO loop later; do not adopt the trainer for the pilot. | P1 / HARNESS-ADAPTER-PILOT-PREFLIGHT-1 |
| D5-W3B-06 | intake-3565 | Smallest G&A probe for the 27B (analysis only, no EA change): forward-only head ablation on the 16 global layers using 64 seeded KV-retrieval prompts of 20-30 pairs (no-trailing-space answer scoring). Stage 1 layer screen: ablate whole layer, 16 configs. Stage 2: per-head ablation inside the top 4 layers (about 96 heads if 24 query heads per layer, count unverified). Output: per-head accuracy drop table. Then add ONE arm to a future EA-POOL-SCREEN-style row: protect top-k G&A heads from eviction (or give them a larger keep budget) vs uniform, on the AM-PORT-2B 60-item harness. Futility look: if the top 4 layers' heads each drop accuracy less than 5 points when ablated, G&A concentration is absent on the GDN hybrid and the arm is dropped. | M3 |
| D5-W4A-01 | intake-3568 | Pilot plan: adapt the file-based sync contract (trainer writes versioned adapter dir atomically; rollout server loads by path; versioned names so no cache mixes policies) with a llama-server SHIM, not TRL AsyncGRPO. Rollout server must be restarted per version or an experimental-branch /lora-adapters load-by-path patch built; estimate cost before choosing. | M1 |
| D5-W4A-02 | intake-3568 | Log per-token old-policy logprobs and token ids from llama-server (n_probs>=1 + post_sampling_probs=false for raw logprob, return_tokens=true) and verify trainer-side rescoring ratio ~1 on a fixed set before any RL step; ratio-near-1 here came from same-engine serving and does not transfer. | P1 / HARNESS-ADAPTER-PILOT-PREFLIGHT-1 |
| D5-W4A-03 | intake-3568 | Adopt the metrics-driven bottleneck diagnostic (rollout_wait_s, backpressure_s, queue occupancy) in any sync pilot loop | K1 |
| D5-W4A-04 | intake-3569 | If a full-weight (non-LoRA) RL run is ever proposed, estimate Q8_0 block-change fraction from real consecutive checkpoints (measure, don't assume 27.5%) before building a delta shim | M1 |
| D5-W4B-01 | intake-3570 | Add a numeric-class column to the AK keep gate at AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1 (autokernel-akx-program.md:L49 @ d6f22d3). Every touched HIP op leg gets one class. (a) INT-EXACT (i8 MFMA core, dequant to_float/GET_ROWS): bit-exact against the CPU scalar reference. (b) FMA-CHAIN (f32/f64 MFMA, VALU fma): bit-exact against CPU only with a matched-order reference, otherwise envelope. (c) FTZ-MULADD (f16/bf16 MFMA): bit-exact against the pinned GPU champion config, plus an FTZ-aware envelope against CPU. Extend the D5-W3A-03 cross-config canary with the bf16 vs bf16_1k instruction switch (mma.cuh:L1286 vs L1293 @ 32a68f0) as a config dimension. Keep every probe product and every C value FP32-normal (>=2^-126), not just the fp16 inputs. | P4 / AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1 |
| D5-W4B-02 | intake-3570 | Bounded probe of FA P-tail FTZ bias on the default v11 HIP verify-attention path. fattn-gqa-verify RF7/PREC=0 stores p=exp(s-m) as _Float16 for f16 MFMA P*V, while row-sum l adds f32 p (fattn-gqa-verify.cu:L250-252, L305 @ 32a68f0). Any p < 2^-14 is fp16-subnormal and is flushed by gfx90a MFMA_F16, so the numerator drops mass the denominator keeps: a one-sided shrink of /O/ (engineering inference). Gate 1 (CPU only, minutes): on real Q*K logits from a recorded 32K and 128K prompt, or a llama-eval-callback dump, compute per row the fraction of l contributed by p < 2^-14. Gate 2 (one GPU op case, about 10 min) runs only if the median row fraction is >= 1e-4: FLASH_ATTN_EXT with those logits, PREC=0 vs PREC=1 vs CPU, metric = mean signed relative error of /O/ (lower is better). Gate 3 runs only if gate 2 exceeds the A/A floor: KLD at 32K. Stop on futility if gate 1 gives a fraction < 1e-6 on all shapes. | P4 / FA-VERIFY-P-TAIL-FTZ-PROBE-1 |
| D5-W4B-03 | intake-3570 | Extend AKX-ALL-31.QDEC (autokernel-akx-program.md:L424 @ d6f22d3) in two ways. (i) Add an offline zero-GPU count: over the enumerated (code x scale/min) space of every served type, count the dequantized values with /x/ < 2^-14. gfx90a MFMA_F16 flushes these on the f16-MFMA routes (Q8_MF=2/4 in-register dequant, ggml-cuda.cu:L2382-2384 @ 32a68f0; FA V dequant in gv7). (ii) Make the HIP mul_mat identity bound FTZ-aware for those routes by reusing fp16_ftz_aware_k_scaled_oracle from EXL3-MFMA-FP16-ENV-1 (quantization-and-low-bit.md:L67, L280). | P4 / AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1 |
| D5-W4B-04 | intake-3570 | Read the MMA-Sim CDNA2 model and its tests/equivalence/test_<arch>.py (MIT; install pip mmasim in an isolated venv after reading it). Then run the CDNA2 equivalence test on our MI210 to confirm MI210 = MI250X numerics. Estimated about 1 h of GPU in one granted slot. Stop on answer: pass or fail. If it passes, adopt MMA-Sim as the CPU-side instruction oracle for f16/bf16/f32 MFMA unit tests in the keep gate. | P4 / MMASIM-CDNA2-MI210-EQUIV-1 |
| D5-W4B-05 | intake-3571 | Knowledge only: record in the EXL3/FTZ evidence that the vendor confirms MI200 MFMA_F16/BF16/BF16_1K FTZ, and that the MIOpen alt-impl flags are convolution-only and inapplicable to ggml HIP. Fix-lever preference on gfx90a: input scaling or the f32 MFMA route ahead of an fp16 to bf16 cast. | K2 |
| D5-W5A-01 | intake-3572 | Add 3572 as the second, independent, MI210-validated source behind the FTZ-MULADD class (group 4 for f16/bf16_1k, 2 for plain bf16; flush after every op) in the numeric-class column of the keep gate; note scope limits (fp16/bf16 only). | P4 / AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1 |
| D5-W5A-02 | intake-3573 | Make the D5-W4B-04 run concrete: isolated venv with ROCm PyTorch>=2.9 + ninja + mmasim 2.1.2 + mmasim-kernels; run tests/equivalence/test_amd_cdna2.py with trials raised (e.g. 10000) on one MI210 slot; if it passes, adopt MMA-Sim as CPU-side MFMA oracle for the FTZ-MULADD keep-gate leg. Add targeted FTZ-boundary vectors from 3572. | P4 / MMASIM-CDNA2-MI210-EQUIV-1 |
| D5-W5A-03 | intake-3573 | Keep i8 MFMA (MMQ) legs on INT-EXACT enumeration; MMA-Sim has no i8 model. | K2 |
| D5-INT-01 | integrator Stage-2 finding (validate_intake.py L847-874, 2026-12-05) | Fix write_anchor_marks so replacing a block-style anchor_mark also removes its child lines, with a regression test; memoise extraction so a full anchor check is not about 35 minutes. | P3 / INTAKE-ANCHOR-MARK-ORPHAN-FIX-1 |
| D5-INT-02 | integrator Stage-2 finding (data/serving_scoreboard.json vs catalog.json, 2026-12-05) | Fix the AMD AI Lab exporter drift (8 levers / 6 eras in the scoreboard vs 28 / 12 in the catalog) before any new lever field; add a count-drift test. | P2 / AMD-AI-LAB-EXPORTER-LEVER-DRIFT-1 |

## Stage-3 filing payload

```json
{
  "format_version": 2,
  "entry_updates": [
    {
      "id": "intake-3513",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/engineering-hygiene-backlog.md",
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 P2/P5: dashboard strip and trace receipts (P2) plus hyper-connection fusion sizing (P5)."
      ]
    },
    {
      "id": "intake-3514",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 K3: architecture/capacity knowledge, no immediate consumer."
      ]
    },
    {
      "id": "intake-3515",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 M2: dormant until the CPU-only KLD probe passes."
      ]
    },
    {
      "id": "intake-3516",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 K2: settled kernel/numerics answer, no separate work."
      ]
    },
    {
      "id": "intake-3517",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/cpu-decode-roofline-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 P4: CPU logit-hash probe and split-KV prototype."
      ]
    },
    {
      "id": "intake-3518",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 P4: AK keep-gate canaries and numeric classes."
      ]
    },
    {
      "id": "intake-3519",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 none: relevance low (operator note 5: nothing in the kernel path transfers); not dived; no figure cited."
      ]
    },
    {
      "id": "intake-3520",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 P5: PR #33702 forward-port box."
      ]
    },
    {
      "id": "intake-3521",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 P1: routed to the harness-adapter boxes in harness-program.md."
      ]
    },
    {
      "id": "intake-3522",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 P1: routed to the harness-adapter boxes in harness-program.md."
      ]
    },
    {
      "id": "intake-3523",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 P1: routed to the harness-adapter boxes in harness-program.md."
      ]
    },
    {
      "id": "intake-3524",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 P1: routed to the harness-adapter boxes in harness-program.md."
      ]
    },
    {
      "id": "intake-3525",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 P1: routed to the harness-adapter boxes in harness-program.md."
      ]
    },
    {
      "id": "intake-3526",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 M5: dormant until a MemRL credit-assignment design starts."
      ]
    },
    {
      "id": "intake-3527",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 M7: dormant until an EV/AutoPilot selection uses an LLM judge."
      ]
    },
    {
      "id": "intake-3528",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 P1: routed to the harness-adapter boxes in harness-program.md."
      ]
    },
    {
      "id": "intake-3529",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 K3: architecture/capacity knowledge, no immediate consumer."
      ]
    },
    {
      "id": "intake-3530",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 M3: dormant until EA-POOL-SCREEN scores or Ark code ships."
      ]
    },
    {
      "id": "intake-3531",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 M3: dormant until EA-POOL-SCREEN scores or Ark code ships."
      ]
    },
    {
      "id": "intake-3532",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 M6: PHOTON watch (December release unreachable; only the July critique verified)."
      ]
    },
    {
      "id": "intake-3533",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 M8: dormant until the multimodal track schedules an audio probe."
      ]
    },
    {
      "id": "intake-3534",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 K3: architecture/capacity knowledge, no immediate consumer."
      ]
    },
    {
      "id": "intake-3535",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 M1: dormant adapter-ecosystem trigger (inline/unverified claims cited by no plan number)."
      ]
    },
    {
      "id": "intake-3536",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 K2: settled kernel/numerics answer, no separate work."
      ]
    },
    {
      "id": "intake-3537",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 K1: drift is measured, not matched bitwise; carried as the basis of the P1 preflight."
      ]
    },
    {
      "id": "intake-3538",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 P1: routed to the harness-adapter boxes in harness-program.md."
      ]
    },
    {
      "id": "intake-3539",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 P1: routed to the harness-adapter boxes in harness-program.md."
      ]
    },
    {
      "id": "intake-3540",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 M5: dormant until a MemRL credit-assignment design starts."
      ]
    },
    {
      "id": "intake-3541",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 P1: routed to the harness-adapter boxes in harness-program.md."
      ]
    },
    {
      "id": "intake-3542",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 P1: routed to the harness-adapter boxes in harness-program.md."
      ]
    },
    {
      "id": "intake-3543",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/cpu-decode-roofline-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 P5: CPU-only top-r expert-correction KLD probe."
      ]
    },
    {
      "id": "intake-3544",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 K3: architecture/capacity knowledge, no immediate consumer."
      ]
    },
    {
      "id": "intake-3545",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 K3: architecture/capacity knowledge, no immediate consumer."
      ]
    },
    {
      "id": "intake-3546",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 K3: architecture/capacity knowledge, no immediate consumer."
      ]
    },
    {
      "id": "intake-3547",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/engineering-hygiene-backlog.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 P2: visual-form-only reuse in AMD-AI-LAB-CHAIN-TIMELINE-1."
      ]
    },
    {
      "id": "intake-3548",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 P5: CPU verify-sampler timing box."
      ]
    },
    {
      "id": "intake-3549",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 K2: settled kernel/numerics answer, no separate work."
      ]
    },
    {
      "id": "intake-3550",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/cpu-decode-roofline-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 P4: CPU full-logit hash determinism probe design."
      ]
    },
    {
      "id": "intake-3551",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 P1: routed to the harness-adapter boxes in harness-program.md."
      ]
    },
    {
      "id": "intake-3552",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 M1: dormant adapter-ecosystem trigger (inline/unverified claims cited by no plan number)."
      ]
    },
    {
      "id": "intake-3553",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 P1: routed to the harness-adapter boxes in harness-program.md."
      ]
    },
    {
      "id": "intake-3554",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 P4: AK keep-gate canaries and numeric classes."
      ]
    },
    {
      "id": "intake-3555",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 M6: PHOTON watch (December release unreachable; only the July critique verified)."
      ]
    },
    {
      "id": "intake-3556",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 M5: dormant until a MemRL credit-assignment design starts."
      ]
    },
    {
      "id": "intake-3557",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 M3: dormant until EA-POOL-SCREEN scores or Ark code ships."
      ]
    },
    {
      "id": "intake-3558",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 K3: architecture/capacity knowledge, no immediate consumer."
      ]
    },
    {
      "id": "intake-3559",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 P4: AK keep-gate canaries and numeric classes."
      ]
    },
    {
      "id": "intake-3560",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/cpu-decode-roofline-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 P4: CPU full-logit hash determinism probe design."
      ]
    },
    {
      "id": "intake-3561",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/cpu-decode-roofline-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 P4: CPU full-logit hash determinism probe design."
      ]
    },
    {
      "id": "intake-3562",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 P4: AK keep-gate canaries and numeric classes."
      ]
    },
    {
      "id": "intake-3563",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 P1: routed to the harness-adapter boxes in harness-program.md."
      ]
    },
    {
      "id": "intake-3564",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 P1: routed to the harness-adapter boxes in harness-program.md."
      ]
    },
    {
      "id": "intake-3565",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 M3: dormant until EA-POOL-SCREEN scores or Ark code ships."
      ]
    },
    {
      "id": "intake-3566",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 K2: settled kernel/numerics answer, no separate work."
      ]
    },
    {
      "id": "intake-3567",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 M4: ROCm-upgrade re-check trigger."
      ]
    },
    {
      "id": "intake-3568",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 P1: routed to the harness-adapter boxes in harness-program.md."
      ]
    },
    {
      "id": "intake-3569",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 M1: dormant adapter-ecosystem trigger (inline/unverified claims cited by no plan number)."
      ]
    },
    {
      "id": "intake-3570",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md",
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 P4: MFMA numeric classes, MMA-Sim MI210 equivalence and the verify-attention FTZ probe."
      ]
    },
    {
      "id": "intake-3571",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 K2: settled kernel/numerics answer, no separate work."
      ]
    },
    {
      "id": "intake-3572",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md",
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 P4: MFMA numeric classes, MMA-Sim MI210 equivalence and the verify-attention FTZ probe."
      ]
    },
    {
      "id": "intake-3573",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md",
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec-5 morning-brief Stage-3 P4: MFMA numeric classes, MMA-Sim MI210 equivalence and the verify-attention FTZ probe."
      ]
    }
  ],
  "opportunity_reviews": {
    "P1": {
      "project_objective": "Whether epyc-root builds harness adapters in-house, and on what loop, before any Qwen4 RL.",
      "implementation_ref": "epyc-inference-research:scripts/benchmark/, epyc-orchestrator:src/; epyc-inference-research:scripts/benchmark/, epyc-orchestrator:src/ (harness rollout logging); epyc-inference-research:scripts/benchmark/harness_adapter_merge_eval.py",
      "gap": "Audit the published harness-adapter artifacts before any adopt decision: from the HF file listings record size, sha256, base model and LoRA config for the Inkling-2-Mini pi/Hermes/Codex `-GGUF` repos (merged Q8_0 + F16 L / Preflight the local harness-adapter pilot on our stack before any RL step: (a) a <=2B model (LFM3-1.7B class) loads on an experimental llama.cpp CPU build and in an isolated ROCm PyTorch + PEFT venv on the MI210 (no FP8) / Run the local harness-adapter pilot as a synchronous GRPO loop (not TRL AsyncGRPO, which is vLLM-only): <=2B model on the orchestrator harness, 30 admissible training tasks screened to drop base pass-rate 0 or 1, groups ",
      "operational_change": "Add boxes HARNESS-ADAPTER-ADOPT-ARTIFACT-AUDIT-1, HARNESS-ADAPTER-PILOT-PREFLIGHT-1, HARNESS-ADAPTER-LOCAL-PILOT-1 to handoffs/active/harness-program.md",
      "benefit_direction": "No-go for Qwen4 own-harness RL unless the pilot clears the approved go rule AND the projected 120-step Qwen4 run is under 2 weeks",
      "owner": "handoffs/active/harness-program.md",
      "execution_conditions": "Implementation and isolated probes are permitted now on experimental branches, isolated venvs and scratch; nothing touches the frozen v11 kernel store or the live stack; production activation of any result needs its own promotion/approval path. Holds respected: op-ak-hold and dispatch holds are launch-only, so boxes are allowed.",
      "closure_basis": "Immediate bounded work retained as P1; broader reproduction stays trigger-gated."
    },
    "P2": {
      "project_objective": "How the kernel dashboard shows launch-count/fusion levers without inventing gap or prologue bars.",
      "implementation_ref": "epyc-inference-research:data/ (retained-raw traces + receipt); epyc-root:data/serving_scoreboard.json, epyc-root:dashboard/static/amd-ai-lab/app.js, epyc-root:scripts/dashboard/export_amd_ai_lab.py; epyc-root:data/serving_scoreboard.json, epyc-root:scripts/dashboard/export_amd_ai_lab.py, epyc-root:scripts/dashboard/tests/",
      "gap": "Fix the AMD AI Lab exporter drift before adding any lever field: `data/serving_scoreboard.json` holds 8 levers / 6 eras while the hand-mirrored `dashboard/static/amd-ai-lab/data/catalog.json` holds 28 / 12, so running `s / Preserve the per-dispatch rocprofv3 traces behind launch-count lever rows before scratch cleanup deletes them: compress and sha256 the before/after `kernel_trace.csv` pairs (the 89 under `/mnt/raid0/llm/tmp/s1-q4-fuse/`  / Add an optional `levers[].chain_timeline` (schema `amd-ai-lab.chain_timeline.v1`: unit us, window decode_token or moe_block, before/after commit, launches, span_us, kernels with start_us and dur_us, saved_us, n_windows) ",
      "operational_change": "Add boxes AMD-AI-LAB-EXPORTER-LEVER-DRIFT-1, AMD-AI-LAB-TRACE-RECEIPTS-1, AMD-AI-LAB-CHAIN-TIMELINE-1 to handoffs/active/engineering-hygiene-backlog.md",
      "benefit_direction": "Promote the strip only for lever rows with a preserved before/after trace pair",
      "owner": "handoffs/active/engineering-hygiene-backlog.md",
      "execution_conditions": "Implementation and isolated probes are permitted now on experimental branches, isolated venvs and scratch; nothing touches the frozen v11 kernel store or the live stack; production activation of any result needs its own promotion/approval path. Holds respected: op-ak-hold and dispatch holds are launch-only, so boxes are allowed.",
      "closure_basis": "Immediate bounded work retained as P2; broader reproduction stays trigger-gated."
    },
    "P3": {
      "project_objective": "Whether the anchor gate can be run on the full index without corrupting it.",
      "implementation_ref": "epyc-root:.claude/skills/research-intake/scripts/validate_intake.py::write_anchor_marks, epyc-root:.claude/skills/research-intake/scripts/tests/test_anchor_gates.py",
      "gap": "Fix `write_anchor_marks` in `.claude/skills/research-intake/scripts/validate_intake.py` (L847-874): when the line after `quote_sha256` is a block-style `anchor_mark:` it deletes only that line and leaves the three child ",
      "operational_change": "Add boxes INTAKE-ANCHOR-MARK-ORPHAN-FIX-1 to handoffs/active/engineering-hygiene-backlog.md",
      "benefit_direction": "Done when the test and a full-index copy run pass",
      "owner": "handoffs/active/engineering-hygiene-backlog.md",
      "execution_conditions": "Implementation and isolated probes are permitted now on experimental branches, isolated venvs and scratch; nothing touches the frozen v11 kernel store or the live stack; production activation of any result needs its own promotion/approval path. Holds respected: op-ak-hold and dispatch holds are launch-only, so boxes are allowed.",
      "closure_basis": "Immediate bounded work retained as P3; broader reproduction stays trigger-gated."
    },
    "P4": {
      "project_objective": "What a bit-exact receipt can mean on Zen 5 (thread count) and on gfx90a (MFMA rounding/flush), and which gates are meaningful.",
      "implementation_ref": "epyc-inference-research:scripts/autokernel/ (isolated venv runner); epyc-llama:ggml/src/ggml-cpu/ops.cpp (experimental branch); epyc-llama:ggml/src/ggml-cpu/ops.cpp (experimental branch), epyc-inference-research:scripts/benchmark/; epyc-llama:ggml/src/ggml-cuda/fattn-gqa-verify.cu (read-only), epyc-inference-research:scripts/benchmark/; epyc-llama:tests/test-backend-ops.cpp (experimental branch), epyc-inference-research:scripts/autokernel/",
      "gap": "Build and run a full-logit hash determinism probe on an experimental CPU build (never the frozen v11 store), in the shape of Vosti's harness: >=20 seeded token-id prompts with kv below and at/above 512, greedy, sha256 of / If the determinism probe confirms nth-dependent bytes, prototype an nth-independent CPU flash-attention split-KV on an experimental branch: a fixed chunk count (for example 192, divisible by 24/48/96) or fixed chunk leng / Extend the AK keep gate around `AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1` (L49) with: a numeric-class column per touched HIP op leg (INT-EXACT bit-exact vs CPU; FMA-CHAIN bit-exact only vs matched-order reference; FTZ-M / Read, then run, MMA-Sim's CDNA2 equivalence test on the MI210 in an isolated venv (ROCm PyTorch >=2.9, ninja, mmasim 2.1.2, mmasim-kernels; MIT): `tests/equivalence/test_amd_cdna2.py` with trials raised to about 10,000 p / Probe the suspected softmax-tail flush bias in the default v11 HIP verify attention (fattn-gqa-verify RF7, PREC=0 stores p as fp16 for the P*V MFMA while the row sum adds fp32 p; `fattn-gqa-verify.cu:L250-252, L305 @ 32a",
      "operational_change": "Add boxes CPU-LOGIT-HASH-DETERMINISM-PROBE-1, CPU-FA-SPLITKV-NTH-INVARIANT-1, AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1, MMASIM-CDNA2-MI210-EQUIV-1, FA-VERIFY-P-TAIL-FTZ-PROBE-1 to handoffs/active/autokernel-akx-program.md, handoffs/active/cpu-decode-roofline-program.md, handoffs/active/kernel-champion-and-promotion.md",
      "benefit_direction": "Split-KV prototype only if the probe confirms nth-dependence; FTZ probe stops at gate 1 below 1e-6",
      "owner": "handoffs/active/cpu-decode-roofline-program.md",
      "execution_conditions": "Implementation and isolated probes are permitted now on experimental branches, isolated venvs and scratch; nothing touches the frozen v11 kernel store or the live stack; production activation of any result needs its own promotion/approval path. Holds respected: op-ak-hold and dispatch holds are launch-only, so boxes are allowed.",
      "closure_basis": "Immediate bounded work retained as P4; broader reproduction stays trigger-gated."
    },
    "P5": {
      "project_objective": "Which dive-verified decode levers enter the Qwen4 MI210/CPU and MoE lanes, each behind its own cheap gate.",
      "implementation_ref": "epyc-llama:ggml/src/ggml-cpu/ (experimental branch), epyc-inference-research:scripts/benchmark/; epyc-llama:ggml/src/ggml-cuda/ (experimental branch), epyc-inference-research:scripts/kernel_rnd/; epyc-llama:src/models/qwen4exp.cpp (experimental Qwen4 branch); epyc-llama:tools/server/server-context.cpp (read-only), epyc-inference-research:scripts/benchmark/",
      "gap": "Forward-port llama.cpp PR #33702 (merge `a105b1924`; the MTP eh_proj input becomes one 2D matmul in `src/models/qwen4exp.cpp`, model-graph code only) as one commit onto the experimental Qwen4 branch, which v11, v12-unifi / Time the served verify sampler, which runs on the CPU in llama-server v11 (`server-context.cpp:2877`; only the draft top-k(10) is offloaded, `speculative.cpp:905-912 @ 32a68f07a`): full CPU sampler step at verify batch n / Size the gfx90a substitute for PDL on the Qwen4 hyper-connection chain (combine+norm, down+SiLU, up+gate mix, router GEMM): microbenchmark a two-kernel dependent chain vs the fused kernel under HIP-graph replay to get th / Run the offline CPU-only top-r expert-correction KLD probe on Qwen3.6-35B-A3B (no MI210 grant): base arm = a Q2-class routed-expert copy, high arm = Q4_K_M and Q8_0, masked so the router's top-r experts (r=0,1,2,3, plus ",
      "operational_change": "Add boxes QWEN4-MTP-EHPROJ-PR33702-PORT-1, SPEC-VERIFY-CPU-SAMPLER-TIMING-1, QWEN4-HC-CHAIN-FUSION-SIZING-1, MOE-TOPR-CORRECTION-KLD-PROBE-1 to handoffs/active/cpu-decode-roofline-program.md, handoffs/active/kernel-champion-and-promotion.md, handoffs/active/model-evaluation-queue.md, handoffs/active/speculative-decoding.md",
      "benefit_direction": "Each item has its own first-gate stop (sampler <1% of step, boundary cost <1 us, KLD futility look)",
      "owner": "handoffs/active/model-evaluation-queue.md",
      "execution_conditions": "Implementation and isolated probes are permitted now on experimental branches, isolated venvs and scratch; nothing touches the frozen v11 kernel store or the live stack; production activation of any result needs its own promotion/approval path. Holds respected: op-ak-hold and dispatch holds are launch-only, so boxes are allowed.",
      "closure_basis": "Immediate bounded work retained as P5; broader reproduction stays trigger-gated."
    },
    "M1": {
      "project_objective": "Harness-adapter ecosystem triggers (Qwen4 adapter evals, async sync contract, allocation, full-weight sync)",
      "implementation_ref": "Dive-verified sources: intake-3521, intake-3551, intake-3552, intake-3563, intake-3568, intake-3569",
      "gap": "Every row depends on an external release or on the pilot result; nothing useful can run before either.",
      "operational_change": "None now; Reopen when harness-hub publishes Qwen4 adapter checkpoints with evals (then extend the merge-eval path), or when HARNESS-ADAPTER-LOCAL-PILOT-1 passes its go rule (then build the file-based adapter-sync shim or an Atropos-style loop), or when a full-weight RL run is proposed.",
      "benefit_direction": "Avoids building ahead of a deciding result or release.",
      "owner": "handoffs/active/harness-program.md",
      "execution_conditions": "No execution; durable trigger prose or knowledge note only, no checkbox.",
      "closure_basis": "Every row depends on an external release or on the pilot result; nothing useful can run before either."
    },
    "M2": {
      "project_objective": "MoE hybrid MI210+EPYC expert-correction follow-ons",
      "implementation_ref": "Dive-verified sources: intake-3515, intake-3543",
      "gap": "Qwen3.6/Qwen4-35B-A3B already fit the MI210 at Q8_0 and DS41F has no resident low-bit base that fits; the GPU hand-off work is only worth building if the CPU-only KLD probe shows the correction recovers quality.",
      "operational_change": "None now; Reopen only if MOE-TOPR-CORRECTION-KLD-PROBE-1 reaches its stop-on-answer (r=3 KLD <= 0.4x r=0).",
      "benefit_direction": "Avoids building ahead of a deciding result or release.",
      "owner": "handoffs/active/cpu-decode-roofline-program.md",
      "execution_conditions": "No execution; durable trigger prose or knowledge note only, no checkbox.",
      "closure_basis": "Qwen3.6/Qwen4-35B-A3B already fit the MI210 at Q8_0 and DS41F has no resident low-bit base that fits; the GPU hand-off work is only worth building if the CPU-only KLD probe shows the correction recovers quality."
    },
    "M3": {
      "project_objective": "Attention routing / head-importance probes for KV compaction (Ark, retrieval-aware distillation, G&A heads)",
      "implementation_ref": "Dive-verified sources: intake-3530, intake-3557, intake-3565",
      "gap": "Ark is trained from scratch with no conversion experiment and its repo is empty; head-ablation priors only matter once the existing Expected Attention screen says scoring helps.",
      "operational_change": "None now; Reopen when EA-POOL-SCREEN files a 'scoring' verdict (then one learned or head-ablation prior arm), or when goombalab/ark publishes kernel code (then read the decode kernels once).",
      "benefit_direction": "Avoids building ahead of a deciding result or release.",
      "owner": "handoffs/active/long-context-program.md",
      "execution_conditions": "No execution; durable trigger prose or knowledge note only, no checkbox.",
      "closure_basis": "Ark is trained from scratch with no conversion experiment and its repo is empty; head-ablation priors only matter once the existing Expected Attention screen says scoring helps."
    },
    "M4": {
      "project_objective": "Kernel launch and verifier-tooling triggers (GPU exact sampler, cooperative launch, ROCm upgrade, AMDGCN checkers, VNNI follow-up)",
      "implementation_ref": "Dive-verified sources: intake-3517, intake-3548, intake-3554, intake-3559, intake-3567",
      "gap": "Each row is conditional on a measurement in P5 or an external release; ROCm 6.2 headers expose no programmatic launch attribute today.",
      "operational_change": "None now; Reopen per row: the CPU verify-sampler timing is >=3% of step; a persistent kernel is proposed (microbench cooperative launch first); the MI210 stack leaves ROCm 6.2 (grep the header for a programmatic launch attribute and trigger); an AMDGCN bitwise or symbolic checker releases code; the llm.asm VNNI PR reports a prefill gain.",
      "benefit_direction": "Avoids building ahead of a deciding result or release.",
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "execution_conditions": "No execution; durable trigger prose or knowledge note only, no checkbox.",
      "closure_basis": "Each row is conditional on a measurement in P5 or an external release; ROCm 6.2 headers expose no programmatic launch attribute today."
    },
    "M5": {
      "project_objective": "Experiential-memory credit assignment (NoteTaker advantage replay, Notes to Self)",
      "implementation_ref": "Dive-verified sources: intake-3526, intake-3540, intake-3556",
      "gap": "NoteTaker's gains need a trained per-benchmark notebook model; only the advantage logic is reusable, and no memory consumer currently assigns credit across tasks.",
      "operational_change": "None now; Reopen when memory-program starts a MemRL credit-assignment design over episodic logs (then replay NoteTaker's suffix-return advantage offline on existing logs).",
      "benefit_direction": "Avoids building ahead of a deciding result or release.",
      "owner": "handoffs/active/memory-program.md",
      "execution_conditions": "No execution; durable trigger prose or knowledge note only, no checkbox.",
      "closure_basis": "NoteTaker's gains need a trained per-benchmark notebook model; only the advantage logic is reusable, and no memory consumer currently assigns credit across tasks."
    },
    "M6": {
      "project_objective": "Qwen4 PLE host prefetch and Fujitsu PHOTON watch",
      "implementation_ref": "Dive-verified sources: intake-3513, intake-3555",
      "gap": "Qwen4 Q8_0 peaks at 37.09 GiB on the MI210, so all-HBM PLE is the first fix; the PHOTON press release is unreachable (HTTP 429) and only a July critique is verified.",
      "operational_change": "None now; Reopen PLE host prefetch only if the all-HBM PLE ablation in QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1 shows the PLE table must stay on the host; reopen PHOTON when the December release or a paper is fetchable.",
      "benefit_direction": "Avoids building ahead of a deciding result or release.",
      "owner": "handoffs/active/model-evaluation-queue.md",
      "execution_conditions": "No execution; durable trigger prose or knowledge note only, no checkbox.",
      "closure_basis": "Qwen4 Q8_0 peaks at 37.09 GiB on the MI210, so all-HBM PLE is the first fix; the PHOTON press release is unreachable (HTTP 429) and only a July critique is verified."
    },
    "M7": {
      "project_objective": "Code-judge selection probe (filter before judging)",
      "implementation_ref": "Dive-verified sources: intake-3527",
      "gap": "The verified gain holds only on public-pass subsets and the paper's own prospective joint test failed; no current EPYC selection path uses an LLM judge over unfiltered pools.",
      "operational_change": "None now; Reopen when an EV lane or AutoPilot selection adopts an LLM judge over candidate pools (then run the public-filter vs judge headroom probe on an existing best-of-N pool).",
      "benefit_direction": "Avoids building ahead of a deciding result or release.",
      "owner": "handoffs/active/eval-tower-program.md",
      "execution_conditions": "No execution; durable trigger prose or knowledge note only, no checkbox.",
      "closure_basis": "The verified gain holds only on public-pass subsets and the paper's own prospective joint test failed; no current EPYC selection path uses an LLM judge over unfiltered pools."
    },
    "M8": {
      "project_objective": "Constellation closed-form audio bridge probe",
      "implementation_ref": "Dive-verified sources: intake-3533",
      "gap": "The verified result is 100-way latent retrieval with n=100 and one seed, not generation; INF-79 Phase 0 has not started build work.",
      "operational_change": "None now; Reopen when the multimodal-pipeline track schedules an audio-understanding probe for a text-only local model (then the CPU ridge R@5 probe with 3 seeds and a shuffled control).",
      "benefit_direction": "Avoids building ahead of a deciding result or release.",
      "owner": "handoffs/active/speech-and-multimodal.md",
      "execution_conditions": "No execution; durable trigger prose or knowledge note only, no checkbox.",
      "closure_basis": "The verified result is 100-way latent retrieval with n=100 and one seed, not generation; INF-79 Phase 0 has not started build work."
    },
    "K1": {
      "project_objective": "Harness/RL knowledge records (adapter cost anchors, trainer decision, drift logging, bottleneck diagnostics, RL determinism cost)",
      "implementation_ref": "Dive-verified sources: intake-3513, intake-3521, intake-3537, intake-3551, intake-3568",
      "gap": "Recorded as the verified basis for the note-12 answer; the operational work is carried by P1.",
      "operational_change": "None; knowledge-only record at the owner.",
      "benefit_direction": "Prevents re-deriving settled answers.",
      "owner": "handoffs/active/harness-program.md",
      "execution_conditions": "No execution; durable trigger prose or knowledge note only, no checkbox.",
      "closure_basis": "Recorded as the verified basis for the note-12 answer; the operational work is carried by P1."
    },
    "K2": {
      "project_objective": "Kernel/numerics knowledge records (PDL answer, MFMA rounding classes, MIOpen flags, i8 legs, A5 dot, ea7512b, IQ2 LDS cost)",
      "implementation_ref": "Dive-verified sources: intake-3515, intake-3516, intake-3517, intake-3549, intake-3567, intake-3571, intake-3573",
      "gap": "Settled answers or no-port findings; they inform P2/P4/P5 and need no separate work.",
      "operational_change": "None; knowledge-only record at the owner.",
      "benefit_direction": "Prevents re-deriving settled answers.",
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "execution_conditions": "No execution; durable trigger prose or knowledge note only, no checkbox.",
      "closure_basis": "Settled answers or no-port findings; they inform P2/P4/P5 and need no separate work."
    },
    "K3": {
      "project_objective": "Model/architecture knowledge records (no IQ2-resident correction for A3B/DS41, Raven, Hybrid-Recast, PHOTON metric caveat, HAM, NoteTaker cost, all-HBM PLE already boxed)",
      "implementation_ref": "Dive-verified sources: intake-3515, intake-3526, intake-3529, intake-3543, intake-3544, intake-3545, intake-3546, intake-3555, intake-3557, intake-3558",
      "gap": "Architecture or capacity facts with no immediate EPYC consumer; D5-W1G-05 is already covered by the open QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1 all-HBM PLE ablation.",
      "operational_change": "None; knowledge-only record at the owner.",
      "benefit_direction": "Prevents re-deriving settled answers.",
      "owner": "handoffs/active/model-evaluation-queue.md",
      "execution_conditions": "No execution; durable trigger prose or knowledge note only, no checkbox.",
      "closure_basis": "Architecture or capacity facts with no immediate EPYC consumer; D5-W1G-05 is already covered by the open QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1 all-HBM PLE ablation."
    }
  },
  "actionable_additions": [
    {
      "ledger_id": "D5-W1A-01",
      "source": "intake-3513",
      "action": "Add optional levers[].chain_timeline (schema amd-ai-lab.chain_timeline.v1: unit 'us', window decode_token/moe_block, shape string, before/after {commit, launches, span_us, kernels[{k,start_us,dur_us}]}, saved_us, n_windows, internal{trace paths + sha256}) and render it in renderLeverRows (app.js:527-555 @ d6f22d3) as a static two-lane SVG row (colspan=6) under the lever. NO prologue_us field and NO launch-gap segment (not observable on MI210). First fix the source drift: data/serving_scoreboard.json has 8 levers / 6 eras vs 28 / 12 in catalog.json, so running export_amd_ai_lab.py today would drop 20 levers. Exporter needs no code change (levers pass through; chain_timeline.internal is stripped by strip_internal). Seed row: 'Wave 5 (Ink2+35g)' cc512e8cd from /mnt/raid0/llm/tmp/c26-campaign-20261130/w5_ink2_trace_{off,on} (reproduces the row's 3,581.8 -> 3,346.2 GPU ms exactly). Done when: node --check app.js, node tests/browser.cjs and one rendered strip whose saved_us equals the trace recomputation.",
      "terminal_mapping": "P2 / AMD-AI-LAB-CHAIN-TIMELINE-1"
    },
    {
      "ledger_id": "D5-W1A-02",
      "source": "intake-3513",
      "action": "Preserve the raw rocprofv3 before/after kernel_trace.csv pairs behind lever rows: copy (zstd) + sha256 the scratch traces (89 under /mnt/raid0/llm/tmp/s1-q4-fuse/, plus c26-campaign w5_ink2_trace_off/on) into epyc-inference-research data/ or a retained-raw dir, keyed by commit SHA, not wave label (S1 'Wave 23' in C27-r9 and s1-q4-fuse/wave23_* are different levers). Capture the missing OFF trace for Wave 16A (GGML_HIP_Q8MF_TRIPLE_W16A=0, same binary 5eca1729e, Qwen3.6 tg128@d1024) so its row has a pair.",
      "terminal_mapping": "P2 / AMD-AI-LAB-TRACE-RECEIPTS-1"
    },
    {
      "ledger_id": "D5-W1A-03",
      "source": "intake-3513",
      "action": "Qwen4 MI210 PLE host prefetch: the n-gram row ids are already computed host-side in llm_graph_input_ple::set_input (qwen4exp.cpp:1556-1626 @ 23309c0d1, single PLE layer :72), so gather the ple_n_heads x n_tokens rows from the host table in set_input into a small pinned staging input (or launch the H2D on a second HIP stream at graph start with an event wait at the PLE layer) instead of the mid-graph CPU GET_ROWS split. Gates: GGML_SCHED_DEBUG split count drops by the PLE split; bit-exact logits vs default-PLE; then np=1 d1k/d32k and MTP d2 tg on MI210 vs default-PLE (75.62 / 60.46 t/s) and vs the pending all-HBM PLE ablation.",
      "terminal_mapping": "M6"
    },
    {
      "ledger_id": "D5-W1A-04",
      "source": "intake-3513",
      "action": "Size the gfx90a substitute for PDL on the Qwen4 hyper-connection chain (combine+norm -> down+SiLU -> up+gate-mix -> router GEMM; in-house k_q4hc_mix / cmix8 / router kernels): (1) microbenchmark a 2-kernel dependent chain vs the fused kernel under HIP-graph replay to get the per-boundary cost in us (the 'saved' the dashboard can quote); (2) in the fused or persistent (atomic generation barrier, Wave 14B-Fix pattern) kernel, issue the next stage's weight loads before the barrier spin. Drop at the first gate if per-boundary cost is < 1 us.",
      "terminal_mapping": "P5 / QWEN4-HC-CHAIN-FUSION-SIZING-1"
    },
    {
      "ledger_id": "D5-W1A-05",
      "source": "intake-3513",
      "action": "Census: with Qwen4 MTP d3 and sampling temp 1.0 / top-k 20 / top-p 0.95 on MI210, record from one rocprofv3 trace whether verify-step top-k runs as the vocab-split two-pass kernel (k_top_k_fast_p1/p2, ggml-cuda/top-k.cu:235-278 @ 23309c0d1, grid nb x nrows) or as one block per row (k_top_k_radix, :73-144), and whether top-p/backend sampling is on (common/sampling.cpp:414-429 turns backend_sampling off for grammar/reasoning budget/rng_poskey). If one-block-per-row is hit, route verify to the split kernel.",
      "terminal_mapping": "decline: premise overturned — served verify sampling runs on the CPU in llama-server v11, so a GPU top-k census has nothing to count; the CPU sampler timing replaces it"
    },
    {
      "ledger_id": "D5-W1A-06",
      "source": "intake-3513",
      "action": "Cite batch-invariant RL (0/682,536 mismatches, 79.4-92.7% throughput) as the throughput cost of determinism; no RL rollout on this host.",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "D5-W1A-07",
      "source": "intake-3520",
      "action": "Forward-port llama.cpp PR #33702 (merge a105b192467c; reshape the MTP eh_proj input to 2D) as one commit onto the llama.cpp-experimental Qwen4 branch. Gates: test-llama-archs -a qwen4exp (CPU) + test-backend-ops; identical greedy text MTP on/off; then MI210 and CPU 24T pp2048/pp8192 with MTP on vs off (expect the MTP prefill overhead to shrink; decode unchanged).",
      "terminal_mapping": "P5 / QWEN4-MTP-EHPROJ-PR33702-PORT-1"
    },
    {
      "ledger_id": "D5-W1B-01",
      "source": "intake-3515",
      "action": "MI210 hand-off microbench (K1b/K1e equivalent): (a) llama.cpp HIP per-layer graph-split cost with a tiny per-layer CPU island (-ot norm weights=CPU) on a dense model, np=1, tg128; (b) a single-workgroup HIP spin kernel on hipHostMalloc fine-grained coherent memory vs a BAR-mapped device buffer, 8 KB payload round trip, n=2,000. Output: us per hand-off, p99. Gate: if (b) <= 10 us and (a) >= 100 us, file a design note that the C24 cpu-share collapse floor is scheduler hand-off, not CPU compute.",
      "terminal_mapping": "M2"
    },
    {
      "ledger_id": "D5-W1B-02",
      "source": "intake-3515",
      "action": "Offline CPU-only gate for Q38FN before any MI210 build: build an IQ2_XXS-routed-expert + served-UD-IQ4_XS-rest hybrid GGUF, measure r=0 KLD vs the UD-IQ4_XS reference (A/A floor alongside), then emulate r=3 top-gate replacement via an eval callback (port of the source's moe-emulate). Proceed only if r=3 KLD is within a predeclared multiple of the A/A floor AND the projected MI210 decode (IQ2 resident, 31.9 GiB) beats the in-house 76.68 t/s moe-cache hybrid.",
      "terminal_mapping": "M2"
    },
    {
      "ledger_id": "D5-W1B-03",
      "source": "intake-3515",
      "action": "Record: do not pursue IQ2-resident + CPU-corrected experts for Qwen3.6/Qwen4-35B-A3B (Q8_0 fits the MI210) or DS41F (IQ2 copy ~130 GiB > 64/128 GiB). The Qwen4 MI210 slowdown (0.467x vs Qwen3.6 at np=1 d1k) is the open all-HBM PLE ablation, which fits without any correction scheme.",
      "terminal_mapping": "K3"
    },
    {
      "ledger_id": "D5-W1B-04",
      "source": "intake-3515",
      "action": "Note for any MI210 IQ2-expert decode path: IQ2 matvec kernels copy a 2-8 KB grid into LDS per workgroup, which dominates on 512-input expert rows (source: IQ2_S down 55 us vs Q2_K 9 us on B580); check the HIP mmvq IQ2_XXS/IQ2_S path with the 256x8 expert shapes in test-backend-ops perf before choosing IQ2 over Q2_K.",
      "terminal_mapping": "K2"
    },
    {
      "ledger_id": "D5-W1C-01",
      "source": "intake-3517",
      "action": "Prototype an nth-independent CPU FA split-KV: chunk count fixed (e.g. 192 chunks, divisible by 24/48/96, or a fixed chunk length) and merged in chunk order, so boundaries depend on kv_active only (ops.cpp:14105 @ 32a68f0 today uses ceil(kv_active/nth)). Gate ladder: (1) logits md5 identical at 24T/48T/96T on Q38FN UD-IQ4_XS d32k np1 and MTP verify D4; (2) test-fa-rowexact passes; (3) tg within -1% of current split-KV per lane (ABBA n>=3).",
      "terminal_mapping": "P4 / CPU-FA-SPLITKV-NTH-INVARIANT-1"
    },
    {
      "ledger_id": "D5-W1C-02",
      "source": "intake-3517",
      "action": "Add a unit test that pins bitwise equality of the Q8_0 x86 vec_dot variants that nth can select (nrc=1 AVX-512 VNNI path, nrc=2 2x2 path, tinyBLAS Q0 for n>=2) on random blocks, plus a mul_mat thread sweep (nth 1/24/48/96, FA split-KV off) asserting identical output bytes.",
      "terminal_mapping": "P4 / CPU-LOGIT-HASH-DETERMINISM-PROBE-1"
    },
    {
      "ledger_id": "D5-W1C-03",
      "source": "intake-3517",
      "action": "Do not port the A5 one-rounding-per-block Q8_0/Q4 dot to ggml-cpu: accuracy-only (author 12-20% lower mean error vs f64), no decode speed on a BW-bound path, and it changes every logit, forcing a re-baseline of all bit-exact receipts.",
      "terminal_mapping": "K2"
    },
    {
      "ledger_id": "D5-W1C-04",
      "source": "intake-3516",
      "action": "No port. Record that ea7512b's lever (keep K+1<=4 MTP verify on split-KV decode attention at >=512 ctx) is already covered by HIP vec FA parallel_blocks + combine on MI210 and by CPU split-KV for verify rows (GGML_CPU_FA_SPLIT_KV_MAX_N).",
      "terminal_mapping": "K2"
    },
    {
      "ledger_id": "D5-W1C-05",
      "source": "intake-3517",
      "action": "Watch the announced follow-up VNNI PR (author's fork claims 1.5-2.6x prompt on Zen 4/SPR) for its block-sum VNNI kernel; re-read only if it reports prompt throughput above llama.cpp on the same host.",
      "terminal_mapping": "M4"
    },
    {
      "ledger_id": "D5-W1D-01",
      "source": "intake-3521",
      "action": "Answer note-12: record in-house adapter build cost as ~93 B300-hours wall-GPU per adapter (200 steps x 7 min x 4 GPUs) on hardware (B300, FP8-class) not in this host, and token cost as a 0.2-1.8M/step range, not the 1.1-1.8M point estimate; recommend adopt-published-adapter + BF16 merge path over in-house training.",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "D5-W1D-02",
      "source": "intake-3521",
      "action": "Verify the Inkling-2-Mini-codex-adapted-GGUF Q8_0 file size (card says ~28 GB vs ~290 GB expected for 276B) via HF file listing before any download or planning.",
      "terminal_mapping": "P1 / HARNESS-ADAPTER-ADOPT-ARTIFACT-AUDIT-1"
    },
    {
      "ledger_id": "D5-W1D-03",
      "source": "intake-3521",
      "action": "Re-poll the Qwen4 harness-adapter live api/state when adapter checkpoints or evals appear; treat the inline thread's eval and progress claims (intake-3535) as unverified author claims until then.",
      "terminal_mapping": "M1"
    },
    {
      "ledger_id": "D5-W1E-01",
      "source": "intake-3525",
      "action": "Run an 8-rollout x ~10-group SMOKE of the in-house loop first (rollout on llama.cpp Q8_0 + F16 LoRA, rescoring on MI210 PyTorch) and measure: seconds per group (collection vs optimization), completion tokens/group, and per-turn /logprob_llama - logprob_torch/ drift against intake-3525's 0.2-nat rule, before committing the 50-group run.",
      "terminal_mapping": "P1 / HARNESS-ADAPTER-PILOT-PREFLIGHT-1"
    },
    {
      "ledger_id": "D5-W1E-02",
      "source": "intake-3525",
      "action": "Define the held-out readout as 150 tasks (not 100) with paired seeds, bootstrap CI over task sources, and a pre-registered rule: go only if the paired CI LOWER bound >= +5 pp and point >= +10 pp; if the admissible-task pool cannot supply 150 held-out + 30 train, record the shortfall and expected CI half-width (~+/-8 pp at n=100 from intake-3524's +/-6.7 at n=150).",
      "terminal_mapping": "P1 / HARNESS-ADAPTER-LOCAL-PILOT-1"
    },
    {
      "ledger_id": "D5-W1E-03",
      "source": "intake-3525",
      "action": "Preflight the stack pieces the pilot needs that are not evidenced here: (a) LFM3 arch support in the frozen-production-adjacent experimental llama.cpp, (b) a ROCm PyTorch + PEFT env on MI210 with LFM3 conv-layer fallback (HF run needed a patched causal_conv1d), (c) per-token logprob + exact token-id capture from llama-server.",
      "terminal_mapping": "P1 / HARNESS-ADAPTER-PILOT-PREFLIGHT-1"
    },
    {
      "ledger_id": "D5-W1E-04",
      "source": "intake-3539",
      "action": "Adopt intake-3539's TITO capture contract (exact prompt/completion token IDs + per-token logprobs + loss mask) as the schema for the in-house llama.cpp rollout recorder.",
      "terminal_mapping": "P1 / HARNESS-ADAPTER-PILOT-PREFLIGHT-1"
    },
    {
      "ledger_id": "D5-W1E-05",
      "source": "intake-3537",
      "action": "Do not pursue bitwise rollout/trainer matching for the pilot; log the drift distribution (mean/max /dlogp/ per turn) as a measured number instead and revisit only if drift exceeds the 0.2-nat replay rule on >50% of turns.",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "D5-W1F-01",
      "source": "intake-3526",
      "action": "Offline probe: replay NoteTaker's suffix-return advantage (rl/advantage.py logic, ~30 lines) on existing orchestrator episodic logs (strategy_store / raw-log) to test whether 'later-task payoff' credit differs from next-task credit on our data; CPU only, no training.",
      "terminal_mapping": "M5"
    },
    {
      "ledger_id": "D5-W1F-02",
      "source": "intake-3526",
      "action": "Do not schedule an SFT+RL notebook-writer run; record 70 h x 8 H200/benchmark as the cost anchor.",
      "terminal_mapping": "K3"
    },
    {
      "ledger_id": "D5-W1F-03",
      "source": "intake-3540",
      "action": "If D5-W1F-01 proceeds, clone read-only and port rl/advantage.py + tests/test_notetaker.py advantage cases; do not run the Slime stack.",
      "terminal_mapping": "M5"
    },
    {
      "ledger_id": "D5-W1F-04",
      "source": "intake-3527",
      "action": "Smallest probe: take an existing EV/AutoPilot best-of-N pool with deterministic pass/fail labels, compute (a) public-filter-only choice, (b) per-generator pass-rate prior, (c) perfect-chooser headroom; only if headroom >= ~5 pp run the local-judge arm on a quarter lane. Report gain next to headroom.",
      "terminal_mapping": "M7"
    },
    {
      "ledger_id": "D5-W1F-05",
      "source": "intake-3528",
      "action": "Add per-rollout (task, success, completion tokens, wall time, truncation) logging to the first 30x8 LFM3 pilot pass; run offline replay of uniform vs 2-wave token-priced allocation and report zero-gradient-group share and failed/success length ratio. Adopt a live allocator only if >=30% of groups are degenerate AND failure/success wall-clock ratio >=2.",
      "terminal_mapping": "P1 / HARNESS-ADAPTER-LOCAL-PILOT-1"
    },
    {
      "ledger_id": "D5-W1G-01",
      "source": "intake-3543",
      "action": "Run the offline top-r correction KLD probe (CPU only, no MI210 grant): Qwen3.6-35B-A3B base arm = IQ2_XXS/Q2_K expert copy, high arm = Q4_K_M (README reference) and Q8_0; masked double mul_mat_id so the router's top-r (r=0,1,2,3, plus a RapidMoE-style score-threshold arm) take the high copy; KLD on 10,240 tok wiki.test.raw with the A/A floor; stop-on-answer if r=3 KLD <= 0.4x the r=0 KLD (README ratio is 0.020/0.064=0.31), stop-on-futility at the 5,120-token look if r=3 gives <25% relative KLD reduction.",
      "terminal_mapping": "P5 / MOE-TOPR-CORRECTION-KLD-PROBE-1"
    },
    {
      "ledger_id": "D5-W1G-02",
      "source": "intake-3543",
      "action": "Only if D5-W1G-01 passes: gfx90a microbench of one per-layer GPU<->CPU activation round trip (pinned buffer + flag, hipLaunchHostFunc vs polling) with two samples during load; need <= ~50 us/layer to keep sync under ~20% of decode as in RapidMoE Sec 4.2.",
      "terminal_mapping": "M2"
    },
    {
      "ledger_id": "D5-W1G-03",
      "source": "intake-3543",
      "action": "Record in the DS41 evaluation that no resident-base residual scheme fits a 64 GB MI210 for DS41 (~214 GB at 1.75 bpw, ~252 GB at 2.06 bpw, derived from the 519 GB MXFP4 file) and that the measured pure-CPU 96T np=1 20.65 tok/s outranks the hybrid arms already run; keep DS41-W-57 scoped to attention/shared/MTP offload.",
      "terminal_mapping": "K3"
    },
    {
      "ledger_id": "D5-W1G-04",
      "source": "intake-3544",
      "action": "Keep low-rank HBM-resident compensators (rank 16-32, ~1-3% of expert bytes) as the alternative arm in D5-W1G-01 only if the CPU-recompute arm fails the sync gate.",
      "terminal_mapping": "K3"
    },
    {
      "ledger_id": "D5-W1G-05",
      "source": "intake-3545",
      "action": "Close the Qwen4-35B-A3B '>64 GB' question: finish the already-open all-HBM PLE ablation in QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1 (PLE IQ4_NL 11.52 GB on HBM on top of 37.09 GiB peak fits 64 GB) instead of any offload mechanism; the 0.467x np=1 d1k slowdown is host-mmapped PLE sync, not expert bandwidth.",
      "terminal_mapping": "K3"
    },
    {
      "ledger_id": "D5-W1H-01",
      "source": "intake-3530",
      "action": "After EA-POOL-SCREEN files its verdict: if it says 'scoring' (pooled/ChunkEA arms beat random-span), add one arm = a write-time learned router probe for the 16 global layers of Qwen3.8-27B: per (layer, KV group) logistic W_R on the layer input x_t, trained offline on the frozen model with Ark's sampled-query objective turned into a keep label (key's share of attention mass from /Q/=10 sampled later queries, captured with the dense-teacher sampler in scripts/lsa/lsa_pca_capture.py), scored on the same AM-PORT-2B 60 items at keep 0.8/0.5 versus EA. If the verdict is 'mechanics', do not build it: a router without Ark's fold cannot fix eviction; the fold's training-free analog is AM's beta/value refit (AM-PORT-4).",
      "terminal_mapping": "M3"
    },
    {
      "ledger_id": "D5-W1H-02",
      "source": "intake-3530",
      "action": "When goombalab/ark publishes code, read the packed-attention decode kernel and the log-space linear prefill/decode kernels and record (a) whether intra-chunk scores run as max-shifted matmuls (MFMA-portable on gfx90a) or per-element logsumexp, and (b) the ragged per-group work partition; no port before that.",
      "terminal_mapping": "M3"
    },
    {
      "ledger_id": "D5-W1H-03",
      "source": "intake-3546",
      "action": "Record Raven as architecture knowledge only (RSM routing/forgetting decomposition; NIAH-3 collapse at 32K as the fixed-state limit that justifies Ark's KV cache). No build, no run.",
      "terminal_mapping": "K3"
    },
    {
      "ledger_id": "D5-W1H-04",
      "source": "intake-3529",
      "action": "Record Hybrid-Recast (intake-3529, PDF-only, stays stage1-unverified) as knowledge only: no local conversion, and cite none of its figures or mechanisms until a verifiable read exists.",
      "terminal_mapping": "K3"
    },
    {
      "ledger_id": "D5-W1I-01",
      "source": "intake-3518",
      "action": "Extend AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1 case list with TensorLean's upstream bug triggers: ne>=2^31 offset-overflow shapes, split-KV num_splits==1 + NaN-poisoned outputs, zero-length (seqlen_q/k==0, empty page table, head_dim==0), all -inf leading block rows, varlen with seqused only.",
      "terminal_mapping": "P4 / AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1"
    },
    {
      "ledger_id": "D5-W1I-02",
      "source": "intake-3533",
      "action": "Add a bounded CPU probe row: Dasheng-0.6B + Qwen3-8B L-3 states + closed-form ridge on AudioCaps (1,200 fit / 100 test, 100-way R@5, shuffled control, 3 seeds), pass bar R@5 >= 40% and shuffled <= 8%; stop-on-futility if R@5 < 15% after seed 1.",
      "terminal_mapping": "M8"
    },
    {
      "ledger_id": "D5-W2A-01",
      "source": "intake-3547",
      "action": "Amend D5-W1A-01 (dashboard chain_timeline strip): draw our own two-lane before/after strip in Figure 3's visual grammar (kernel bars, ghost outline for removed dispatches, 'saved' bracket) but (1) no 'launch gap' and no 'setup before wait' fills, (2) x-axis in measured us from a rocprofv3 kernel_trace window with n, (3) bracket labeled with measured saved_us and n, (4) do not copy vLLM's JS constants (abstract, internally inconsistent units). The gfx90a 'replacement for PDL' shown is (a) fusion (N bars collapse to 1) and persistent-kernel prefetch only as a shorter dur; not (b) a launch attribute.",
      "terminal_mapping": "P2 / AMD-AI-LAB-CHAIN-TIMELINE-1"
    },
    {
      "ledger_id": "D5-W2A-02",
      "source": "intake-3548",
      "action": "Correct D5-W1A-05's premise and replace its census with a timing: on llama-server @ v11 the target verify sampler runs on the CPU (server-context.cpp:2876-2877 @ 32a68f07a); only the draft top-k(10) is backend-offloaded (speculative.cpp:907-912, common.h:339). Fold into SPEC-GRAM.1 part (1) (speculative-decoding.md:115 @ d6f22d3): time the full CPU sampler step at verify batch n_max+1 (vocab 248320, T 1.0, top-k 20, top-p 0.95) on Qwen3.8-27B+DFlash2 np1 (MI210) and Qwen3.6-35B-A3B MTP (CPU 24T), plus logits D2H bytes and us per step from an existing rocprofv3 trace. Stop rule: sampler + D2H < 1% of step -> close knowledge_only.",
      "terminal_mapping": "P5 / SPEC-VERIFY-CPU-SAMPLER-TIMING-1"
    },
    {
      "ledger_id": "D5-W2A-03",
      "source": "intake-3548",
      "action": "Conditional on D5-W2A-02 >= 3% of step: port the hierarchical-maxima exact top-k/top-p (levels max-16/max-256, 512-bin histogram tier pick, 64-bit (ordered logit, index) keys, top-p mass from FP32 block sums + FP64 merge) as a ggml HIP backend sampler that emits compact (id, logit) lists for verify rows, and lift the server-context.cpp:2876 'multiple samples per batch' TODO. Launch plainly, one WG per CU (104 on MI210), never cooperatively. Gate: bit-exact kept sets vs CPU sampler on captured verify rows, PIT/KS gate (SPEC-PIT.1), then step-ms A/B.",
      "terminal_mapping": "M4"
    },
    {
      "ledger_id": "D5-W2A-04",
      "source": "intake-3549",
      "action": "Record the answer to 'what replaces PDL on gfx90a': (a) fusion / persistent kernel with in-kernel prefetch before a barrier - the D5-W1A-04 route is the only one. (b) a HIP launch attribute: none documented; hipExtAnyOrderLaunch only drops ordering, has no wait/signal, and is noted unsupported on GFX9xx. (c) nothing: no. Keep ggml's PDL wrappers CUDA-only (common.cuh:119-134 @ 32a68f07a) and do not budget any launch-flag experiment.",
      "terminal_mapping": "K2"
    },
    {
      "ledger_id": "D5-W2A-05",
      "source": "intake-3548",
      "action": "Record a persistent-kernel launch rule: vLLM measured that on ROCm a cooperative launch goes to a separate device queue and slowed every kernel of the following HIP-graph replays (+15.6% ITL at c1, ~20 us per call, MI355X), so it launches grid-barrier kernels plainly with one program per CU. Apply to any gfx90a persistent/grid-barrier kernel (Wave 14B-Fix style) and to the dormant cooperative backend-sampling softmax (softmax.cu:637-651 -> hipLaunchCooperativeKernel @ 32a68f07a). Before any use of hipLaunchCooperativeKernel on MI210, run a 2-arm microbenchmark (cooperative vs plain launch of the same kernel inside a replayed HIP graph, n>=20 replays) to see whether gfx90a shows the same queue penalty.",
      "terminal_mapping": "M4"
    },
    {
      "ledger_id": "D5-W2B-01",
      "source": "intake-3550",
      "action": "CPU determinism receipt probe in Vosti Table-1 style on an experimental CPU build (never the frozen v11 store): same prompts (n>=20, kv>=512 and <512), greedy full-logit hash compared across nth in {24,48,96}, batch/ubatch sizes, and cold vs prefix-cache-warm; count bitwise-matched pairs / total, with FA split-KV on and off. Stop on first mismatch pair family (confirms) or on all-match at kv>=512 (overturns the code-reading finding).",
      "terminal_mapping": "P4 / CPU-LOGIT-HASH-DETERMINISM-PROBE-1"
    },
    {
      "ledger_id": "D5-W2B-02",
      "source": "intake-3554",
      "action": "Extend AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1 with Racer's four blind-spot canaries for fused-vs-unfused HIP/CPU kernels: (1) poison-fill (NaN / 0xFF pattern) output and scratch buffers before launch, (2) red-zone guard bands around output allocations checked after launch, (3) boundary-value inputs at threshold equality and -inf rows, (4) below-tolerance mutation: seeded eps-level formula fault (e.g. +eps vs -eps) that the tolerance must still reject, using a float64 reference, plus self-comparison of one kernel across launch configs (split count / tile).",
      "terminal_mapping": "P4 / AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1"
    },
    {
      "ledger_id": "D5-W2B-03",
      "source": "intake-3554",
      "action": "Monitor for an AMDGCN-capable symbolic or bitwise equivalence checker (ingest arXiv 2609.11356 and 2609.19611 first); do not build a PTX-to-GCN port of Racer.",
      "terminal_mapping": "M4"
    },
    {
      "ledger_id": "D5-W2C-01",
      "source": "intake-3551",
      "action": "Record the pilot-trainer decision: AsyncGRPOTrainer is vLLM-contract-bound; for 1-GPU MI210 + CPU llama.cpp rollouts use a minimal synchronous GRPO loop with trainer-side rescoring (intake-3525 design) rather than adopting AsyncGRPO; keep AsyncGRPO as the reference for staleness/importance-ratio semantics.",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "D5-W2C-02",
      "source": "intake-3551",
      "action": "If AsyncGRPO is still wanted: preflight whether generate_one_turn(prompt_ids) override plus llama-server token-id/logprob capture and a LoRA reload path can satisfy the trainer processed-logprob check (cost estimate; do not run).",
      "terminal_mapping": "M1"
    },
    {
      "ledger_id": "D5-W2C-03",
      "source": "intake-3552",
      "action": "Do not build rollout-tree allocation into the 400-rollout pilot; revisit only if the pilot shows >50% zero-variance groups and the task pool grows well past 30.",
      "terminal_mapping": "M1"
    },
    {
      "ledger_id": "D5-W2C-04",
      "source": "intake-3553",
      "action": "For the pilot, reuse base-model screening pass rates to drop tasks with pass rate 0 or 1 before training (filter_prompt-style), rather than implementing Pilot-Commit; log frac of zero-std groups as a futility look.",
      "terminal_mapping": "P1 / HARNESS-ADAPTER-LOCAL-PILOT-1"
    },
    {
      "ledger_id": "D5-W2C-05",
      "source": "intake-3556",
      "action": "Fetch the PDF (aclanthology.org/2026.findings-emnlp.2050.pdf) and extract models, datasets and abstraction-library sizes before any design use; tie to the NoteTaker offline probe D5-W1F-01 as a retrieval-only baseline.",
      "terminal_mapping": "M5"
    },
    {
      "ledger_id": "D5-W2D-01",
      "source": "intake-3555",
      "action": "Keep the Fujitsu PHOTON December press release (intake-3532) as monitor: when the release or a paper is fetchable, check its claims against the disclosure list in the verified critique (intake-3555): same-backbone quality, batch/concurrency/precision, and a GQA/MLA baseline.",
      "terminal_mapping": "M6"
    },
    {
      "ledger_id": "D5-W2D-02",
      "source": "intake-3555",
      "action": "Record the TPM-vs-wall-clock caveat as a measurement-shape note: any vendor 'per GPU' multiple is not a serving number until batch, concurrency, precision are stated.",
      "terminal_mapping": "K3"
    },
    {
      "ledger_id": "D5-W2D-03",
      "source": "intake-3557",
      "action": "Cheap head-importance probe (training-free): ablate each KV head of the 16 global layers on a frozen Qwen3.8-27B using a synthetic KV-retrieval probe and rank heads; use ranking as per-head keep-ratio prior for Expected Attention (after EA-POOL-SCREEN verdict). No distillation.",
      "terminal_mapping": "M3"
    },
    {
      "ledger_id": "D5-W2D-04",
      "source": "intake-3557",
      "action": "Do not plan local conversion of any production model by this recipe; revisit only if a released converted checkpoint of a model we already serve appears.",
      "terminal_mapping": "K3"
    },
    {
      "ledger_id": "D5-W2D-05",
      "source": "intake-3558",
      "action": "Knowledge only: add HAM next to Ark as 'jointly trained surprise-routed KV + RNN'; no local experiment. Revisit only if a released HAM checkpoint at >=7B or a conversion recipe appears.",
      "terminal_mapping": "K3"
    },
    {
      "ledger_id": "D5-W3A-01",
      "source": "intake-3567",
      "action": "Record as settled: on the ROCm 6.2 MI210 stack the PDL replacement is (a) fusion or (b) a persistent kernel that prefetches before an in-kernel barrier; (b') two kernels on two CU-disjoint streams (hipExtStreamCreateWithCUMask) with an in-kernel producer flag is the same principle split across dispatches and is only deadlock-free with disjoint CU masks. No hipLaunchKernelEx, no programmatic attribute; the programmatic graph-edge enum has no device trigger. Budget no launch-flag or graph-edge PDL experiment.",
      "terminal_mapping": "K2"
    },
    {
      "ledger_id": "D5-W3A-02",
      "source": "intake-3567",
      "action": "Re-check trigger: when the MI210 stack moves off ROCm 6.2, grep the installed hip_runtime_api.h for hipLaunchKernelEx, hipLaunchAttributeProgrammatic*, and a declared hipTriggerProgrammaticLaunchCompletion. Only if all three exist: a 30-minute probe on gfx90a of a two-kernel chain (producer trigger early, consumer prologue = weight load) in a captured graph, n>=20 replays, metric = consumer start minus producer end from rocprof timestamps (lower is better), stop on first replay showing no overlap.",
      "terminal_mapping": "M4"
    },
    {
      "ledger_id": "D5-W3A-03",
      "source": "intake-3559",
      "action": "Extend AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1 (autokernel-akx-program.md:L49 @ d6f22d3; HIP arm PASS 2026-12-04, CPU arm open) with a cross-config reduction-order canary. For each touched float-reduction op (SOFT_MAX, FLASH_ATTN_EXT, MOE_WEIGHTED_REDUCTION, RMS_NORM), run two or more launch configs of the same kernel (block size, split count / parallel_blocks, nth on CPU) on the paper's +L/-L/r cancellation inputs: r on an otherwise empty axis, the pair walked along it. Classify configs into bitwise classes by where r is absorbed. On gfx90a use fp16-NORMAL magnitudes (r >= 2^-14 with L scaled to keep r below half an ulp of fp32 at L), because MI200 fp16 MFMA flushes subnormals. Metric: number of bitwise classes per op versus configs that the keep gate treats as interchangeable (lower is better). Stop when every touched op is classified. Region: MI210 one slot plus one CPU quarter, minutes.",
      "terminal_mapping": "P4 / AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1"
    },
    {
      "ledger_id": "D5-W3A-04",
      "source": "intake-3559",
      "action": "Monitor for a code release of the AMDGCN bitwise-equivalence checker. If released: run it on hipcc --save-temps AMDGCN for gfx90a of the C27 FA and mmf (f16/bf16 MFMA) kernels in two configs each, and grade it against the D5-W3A-03 canary classes (sound = no over-merge). Skip MMQ int8 MFMA bodies: integer accumulation is exact, so only their float epilogues matter.",
      "terminal_mapping": "M4"
    },
    {
      "ledger_id": "D5-W3A-05",
      "source": "intake-3562",
      "action": "Smallest adoption step for fused-vs-unfused HIP/CPU gates: add an output-location-targeted adversarial canary to AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1. For each fused op versus its unfused reference chain, pick locations = first/last element written by the first and last workgroup, wave64 boundary lanes 63/64 of workgroup 0 (CPU: first/last thread chunk and the 16-lane AVX-512 tail), first/last tensor element. For each chosen location, zero all inputs outside its read set and fill its read set with large-magnitude opposite-sign values (float64 reference), then compare at the gate tolerance. Prove it with a seeded off-by-one reduction bound (Dirigo Figure 2 class) that random inputs miss. Metric: seeded faults caught (higher better) and false positives on current champions (must be 0).",
      "terminal_mapping": "P4 / AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1"
    },
    {
      "ledger_id": "D5-W3B-01",
      "source": "intake-3561",
      "action": "Build the EPYC llama.cpp full-logit hash probe from Vosti's harness shape on an experimental CPU build (never the frozen v11 store): seeded token-id prompts (BOS first, no special ids), lengths straddling page/chunk boundaries (Vosti uses 33 lengths 17..8193 for batch, ubatch budgets 64..1024, prefill/decode lengths 257/8192/32768, 128 output tokens), relations batch (np slots, companions, fresh process singleton), chunk (-ub), prefill-vs-decode (teacher-forced prefill of prompt+y[:i]), cold vs warm prompt cache; add the EPYC axes nth 24/48/96 and split-KV chunk on/off. Compare every float32 bit of the full vocabulary row (sha256 per row, byte compare), require witnesses (positive cached-token count, observed batch>1, real chunking) else mark INVALID not PASS. Metric: matched pairs / total, higher better. Stop on first mismatch family; all-match at kv>=512 overturns the code-read chunk=ceil(kv_active/nth) claim.",
      "terminal_mapping": "P4 / CPU-LOGIT-HASH-DETERMINISM-PROBE-1"
    },
    {
      "ledger_id": "D5-W3B-02",
      "source": "intake-3560",
      "action": "Add near-tie margin logging to the D5-W3B-01 probe at zero extra runs: at every step where the paired logits rows differ, record top1-top2 margin of the reference row and whether argmax changed, then report mismatches by margin bucket. This tests the MarginGate premise on our stack without adopting its policy.",
      "terminal_mapping": "P4 / CPU-LOGIT-HASH-DETERMINISM-PROBE-1"
    },
    {
      "ledger_id": "D5-W3B-03",
      "source": "intake-3563",
      "action": "For the pilot, record the following in the pilot spec: sample rollouts with temperature only (top_k=0, top_p=1, no min_p) or log the truncation mask, because the blog's Source-2 mismatch makes the importance ratio undefined for masked tokens; and have the trainer rescore old-policy logprobs itself (llama.cpp Q8_0 CPU sampler logprobs and PyTorch bf16 trainer logprobs differ), carrying an explicit per-sample policy-version tag.",
      "terminal_mapping": "P1 / HARNESS-ADAPTER-LOCAL-PILOT-1"
    },
    {
      "ledger_id": "D5-W3B-04",
      "source": "intake-3563",
      "action": "Do not adopt any of the 16 libraries for the 2-day pilot. Keep Atropos (HTTP environment-server, single-GPU PyTorch trainer, peft LoRA adapter-only sync) as the only shim candidate; estimate, do not build, the llama-server adapter.",
      "terminal_mapping": "M1"
    },
    {
      "ledger_id": "D5-W3B-05",
      "source": "intake-3564",
      "action": "Write the harness adapter's rollout log in TrainingTrace shape (node_id, prompt_token_ids, completion_token_ids, per_token_logps, loss_mask) so pilot data is portable to HarnessAsyncGRPOTrainer or a custom GRPO loop later; do not adopt the trainer for the pilot.",
      "terminal_mapping": "P1 / HARNESS-ADAPTER-PILOT-PREFLIGHT-1"
    },
    {
      "ledger_id": "D5-W3B-06",
      "source": "intake-3565",
      "action": "Smallest G&A probe for the 27B (analysis only, no EA change): forward-only head ablation on the 16 global layers using 64 seeded KV-retrieval prompts of 20-30 pairs (no-trailing-space answer scoring). Stage 1 layer screen: ablate whole layer, 16 configs. Stage 2: per-head ablation inside the top 4 layers (about 96 heads if 24 query heads per layer, count unverified). Output: per-head accuracy drop table. Then add ONE arm to a future EA-POOL-SCREEN-style row: protect top-k G&A heads from eviction (or give them a larger keep budget) vs uniform, on the AM-PORT-2B 60-item harness. Futility look: if the top 4 layers' heads each drop accuracy less than 5 points when ablated, G&A concentration is absent on the GDN hybrid and the arm is dropped.",
      "terminal_mapping": "M3"
    },
    {
      "ledger_id": "D5-W4A-01",
      "source": "intake-3568",
      "action": "Pilot plan: adapt the file-based sync contract (trainer writes versioned adapter dir atomically; rollout server loads by path; versioned names so no cache mixes policies) with a llama-server SHIM, not TRL AsyncGRPO. Rollout server must be restarted per version or an experimental-branch /lora-adapters load-by-path patch built; estimate cost before choosing.",
      "terminal_mapping": "M1"
    },
    {
      "ledger_id": "D5-W4A-02",
      "source": "intake-3568",
      "action": "Log per-token old-policy logprobs and token ids from llama-server (n_probs>=1 + post_sampling_probs=false for raw logprob, return_tokens=true) and verify trainer-side rescoring ratio ~1 on a fixed set before any RL step; ratio-near-1 here came from same-engine serving and does not transfer.",
      "terminal_mapping": "P1 / HARNESS-ADAPTER-PILOT-PREFLIGHT-1"
    },
    {
      "ledger_id": "D5-W4A-03",
      "source": "intake-3568",
      "action": "Adopt the metrics-driven bottleneck diagnostic (rollout_wait_s, backpressure_s, queue occupancy) in any sync pilot loop",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "D5-W4A-04",
      "source": "intake-3569",
      "action": "If a full-weight (non-LoRA) RL run is ever proposed, estimate Q8_0 block-change fraction from real consecutive checkpoints (measure, don't assume 27.5%) before building a delta shim",
      "terminal_mapping": "M1"
    },
    {
      "ledger_id": "D5-W4B-01",
      "source": "intake-3570",
      "action": "Add a numeric-class column to the AK keep gate at AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1 (autokernel-akx-program.md:L49 @ d6f22d3). Every touched HIP op leg gets one class. (a) INT-EXACT (i8 MFMA core, dequant to_float/GET_ROWS): bit-exact against the CPU scalar reference. (b) FMA-CHAIN (f32/f64 MFMA, VALU fma): bit-exact against CPU only with a matched-order reference, otherwise envelope. (c) FTZ-MULADD (f16/bf16 MFMA): bit-exact against the pinned GPU champion config, plus an FTZ-aware envelope against CPU. Extend the D5-W3A-03 cross-config canary with the bf16 vs bf16_1k instruction switch (mma.cuh:L1286 vs L1293 @ 32a68f0) as a config dimension. Keep every probe product and every C value FP32-normal (>=2^-126), not just the fp16 inputs.",
      "terminal_mapping": "P4 / AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1"
    },
    {
      "ledger_id": "D5-W4B-02",
      "source": "intake-3570",
      "action": "Bounded probe of FA P-tail FTZ bias on the default v11 HIP verify-attention path. fattn-gqa-verify RF7/PREC=0 stores p=exp(s-m) as _Float16 for f16 MFMA P*V, while row-sum l adds f32 p (fattn-gqa-verify.cu:L250-252, L305 @ 32a68f0). Any p < 2^-14 is fp16-subnormal and is flushed by gfx90a MFMA_F16, so the numerator drops mass the denominator keeps: a one-sided shrink of /O/ (engineering inference). Gate 1 (CPU only, minutes): on real Q*K logits from a recorded 32K and 128K prompt, or a llama-eval-callback dump, compute per row the fraction of l contributed by p < 2^-14. Gate 2 (one GPU op case, about 10 min) runs only if the median row fraction is >= 1e-4: FLASH_ATTN_EXT with those logits, PREC=0 vs PREC=1 vs CPU, metric = mean signed relative error of /O/ (lower is better). Gate 3 runs only if gate 2 exceeds the A/A floor: KLD at 32K. Stop on futility if gate 1 gives a fraction < 1e-6 on all shapes.",
      "terminal_mapping": "P4 / FA-VERIFY-P-TAIL-FTZ-PROBE-1"
    },
    {
      "ledger_id": "D5-W4B-03",
      "source": "intake-3570",
      "action": "Extend AKX-ALL-31.QDEC (autokernel-akx-program.md:L424 @ d6f22d3) in two ways. (i) Add an offline zero-GPU count: over the enumerated (code x scale/min) space of every served type, count the dequantized values with /x/ < 2^-14. gfx90a MFMA_F16 flushes these on the f16-MFMA routes (Q8_MF=2/4 in-register dequant, ggml-cuda.cu:L2382-2384 @ 32a68f0; FA V dequant in gv7). (ii) Make the HIP mul_mat identity bound FTZ-aware for those routes by reusing fp16_ftz_aware_k_scaled_oracle from EXL3-MFMA-FP16-ENV-1 (quantization-and-low-bit.md:L67, L280).",
      "terminal_mapping": "P4 / AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1"
    },
    {
      "ledger_id": "D5-W4B-04",
      "source": "intake-3570",
      "action": "Read the MMA-Sim CDNA2 model and its tests/equivalence/test_<arch>.py (MIT; install pip mmasim in an isolated venv after reading it). Then run the CDNA2 equivalence test on our MI210 to confirm MI210 = MI250X numerics. Estimated about 1 h of GPU in one granted slot. Stop on answer: pass or fail. If it passes, adopt MMA-Sim as the CPU-side instruction oracle for f16/bf16/f32 MFMA unit tests in the keep gate.",
      "terminal_mapping": "P4 / MMASIM-CDNA2-MI210-EQUIV-1"
    },
    {
      "ledger_id": "D5-W4B-05",
      "source": "intake-3571",
      "action": "Knowledge only: record in the EXL3/FTZ evidence that the vendor confirms MI200 MFMA_F16/BF16/BF16_1K FTZ, and that the MIOpen alt-impl flags are convolution-only and inapplicable to ggml HIP. Fix-lever preference on gfx90a: input scaling or the f32 MFMA route ahead of an fp16 to bf16 cast.",
      "terminal_mapping": "K2"
    },
    {
      "ledger_id": "D5-W5A-01",
      "source": "intake-3572",
      "action": "Add 3572 as the second, independent, MI210-validated source behind the FTZ-MULADD class (group 4 for f16/bf16_1k, 2 for plain bf16; flush after every op) in the numeric-class column of the keep gate; note scope limits (fp16/bf16 only).",
      "terminal_mapping": "P4 / AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1"
    },
    {
      "ledger_id": "D5-W5A-02",
      "source": "intake-3573",
      "action": "Make the D5-W4B-04 run concrete: isolated venv with ROCm PyTorch>=2.9 + ninja + mmasim 2.1.2 + mmasim-kernels; run tests/equivalence/test_amd_cdna2.py with trials raised (e.g. 10000) on one MI210 slot; if it passes, adopt MMA-Sim as CPU-side MFMA oracle for the FTZ-MULADD keep-gate leg. Add targeted FTZ-boundary vectors from 3572.",
      "terminal_mapping": "P4 / MMASIM-CDNA2-MI210-EQUIV-1"
    },
    {
      "ledger_id": "D5-W5A-03",
      "source": "intake-3573",
      "action": "Keep i8 MFMA (MMQ) legs on INT-EXACT enumeration; MMA-Sim has no i8 model.",
      "terminal_mapping": "K2"
    },
    {
      "ledger_id": "D5-INT-01",
      "source": "integrator Stage-2 finding (validate_intake.py L847-874, 2026-12-05)",
      "action": "Fix write_anchor_marks so replacing a block-style anchor_mark also removes its child lines, with a regression test; memoise extraction so a full anchor check is not about 35 minutes.",
      "terminal_mapping": "P3 / INTAKE-ANCHOR-MARK-ORPHAN-FIX-1"
    },
    {
      "ledger_id": "D5-INT-02",
      "source": "integrator Stage-2 finding (data/serving_scoreboard.json vs catalog.json, 2026-12-05)",
      "action": "Fix the AMD AI Lab exporter drift (8 levers / 6 eras in the scoreboard vs 28 / 12 in the catalog) before any new lever field; add a count-drift test.",
      "terminal_mapping": "P2 / AMD-AI-LAB-EXPORTER-LEVER-DRIFT-1"
    }
  ],
  "steering_reconciliation": [
    {
      "seq": 1,
      "stage": 1,
      "verbatim": "Scope: Dec 5 morning brief. The operator requested 8 X posts. Their external sources are on the command line: TensorLean (KB intake-3453), nvdriver PR #476 (parent KB intake-3290), the Inkling-2-Mini Codex harness adapter plus the HF harness-adapters blog (KB intake-3235, linked as the operator asked), the vLLM Qwen4 blog that holds the PDL schematic, MoE Expert Correction, Fujitsu PHOTON, Constellation/Plato's Key, and the Qwen4 harness-adapter live space. Two threads carry substantive original detail that no static page holds, so they are distilled below as inline sources. Watched account @superalesha contributed llm.asm (KB intake-3057/3058, flagged as a new version: Qwen4 bare-metal engine plus a CPU determinism fix). The operator asked two explicit questions: whether to build harness adapters in-house (answered in note 12) and how to use the PDL schematic on the epyc-root kernel dashboard (answered in note 1).",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "Both explicit questions answered in Part A (note 12 via P1, note 1 via P2); every other brief item routed to P3-P5, M1-M8 or K1-K3.",
      "ts": "2026-12-05T16:02:00Z"
    },
    {
      "seq": 2,
      "stage": 1,
      "verbatim": "1. vLLM Qwen4-35B-A3B day-0 blog and recipe (vllm.ai/blog/2026-12-04-qwen4-35b-a3b, recipes.vllm.ai/Qwen/Qwen4-35B-A3B; operator-requested via @gaunernst post, 2026-12-04; see inline source 2). Reported results:\n   - One B300 at FP8: 514 tok/s per request at c=1 (P50 TPOT 1.91 ms) and 336 at c=4; MTP-3 accepts 2.25 tokens/step.\n   - The 20B N-gram table sits in pinned host memory, gathered on a side stream during the preceding layer (20.5 GB if it were on the GPU).\n   - Top-k/top-p masks are vocab-split across SMs for exact MTP verify, and MTP draft steps 2–3 replay as one CUDA graph.\n   - Batch-invariant RL gives 0/682,536 mismatches at 92.7% of rollout throughput (97.8% token divergence with it off).\n   Hardware: ROCm support is MI350X/MI355X only (AITER/FlyDSL, --monokernel), not gfx90a; PDL is NVIDIA-only.\n   Operator ask: evaluate Figure 3 ('PDL on the gated-residual chain', before/after kernel timeline with launch gaps, prologue overlap, three resident kernels, 'saved' delta) as a visualization for the epyc-root kernel dashboard. The proposal: add an optional chain_timeline (before/after kernel, start_us, dur_us, prologue_us per decode token or MoE block, exported from existing rocprofv3 receipts) to the levers in dashboard/static/amd-ai-lab/data/catalog.json, and render it as a static SVG strip in the Kernel Breakthrough Ledger, starting with launch-count levers (Wave 16A piggyback GEMV, 23-op MoE mega-fusion, R1 O(N) launches).\n   Extract: the performance principles themselves — data layout, tiling, wavefront mapping, LDS use, fusion, quant packing and dispatch rules.\n   Check: whether each principle works on the MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) or the Zen 5 EPYC CPU (AVX-512, NPS4).\n   (Specifically: prologue/weight-load hoisting ahead of the dependency point via fusion or stream overlap on gfx90a in place of PDL; host-memory PLE gather overlapped with the previous layer for the Qwen4 MI210 lane; vocab-split exact top-k/top-p masking for MTP verify on wave64.)\n   Value: INF-65 kernel champion (launch overhead at 3B active), the Qwen4 MI210 PLE lane, INF-50 MTP verify, and dashboard communication of fusion levers.",
      "disposition": "planned",
      "plan_ref": "P2",
      "reason": "Figure 3 reused for visual form only in AMD-AI-LAB-CHAIN-TIMELINE-1; ROCm 6.2 has no PDL equivalent, so the gfx90a route is fusion/persistent prefetch (QWEN4-HC-CHAIN-FUSION-SIZING-1 in P5); vocab-split sampling replaced by the CPU sampler timing because served verify sampling runs on the CPU.",
      "ts": "2026-12-05T16:02:00Z"
    },
    {
      "seq": 3,
      "stage": 1,
      "verbatim": "2. MoE Expert Correction (github.com/USMorgan14/moe-expert-correction; operator-requested via @swarogan post, 2026-12-04). A llama.cpp Vulkan patch: 2-bit experts on the GPU, with the CPU recomputing the router's top-3 experts per layer at Q4 and swapping results via shared memory (25 ms fallback, next-layer expert prefetch). Reported on Qwen3.5-35B-A3B, Arc B580 12 GB, i7-10700K:\n   - Speed and quality: Q4_K_M offload 29 tok/s; pure 2-bit 76 tok/s (KL 0.064); 2 corrections 67 tok/s (KL 0.026); 3 corrections (default) 60 tok/s (KL 0.020, 94.8% top-1 agreement with Q4_K_M).\n   - MMLU-Pro (1,400 questions): Q4_K_M 78.1%, 2-bit 76.2%, corrected 75.9%, corrected + exact prompts 76.9% (author: within noise).\n   - After an 18K-token prompt, the default still decodes about 46 tok/s.\n   Hardware: Windows/Vulkan only; does NOT run on gfx90a as is.\n   Extract: the performance principles themselves — data layout, tiling, wavefront mapping, LDS use, fusion, quant packing and dispatch rules.\n   Check: whether each principle works on the MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) or the Zen 5 EPYC CPU (AVX-512, NPS4).\n   (Specifically: an IQ2 expert copy resident on the MI210 with Q8_0 top-k expert corrections computed on the EPYC under NPS4 and merged before the next layer; whether PCIe Gen4 latency plus a fallback timeout keeps decode GPU-bound; gate on KLD vs Q8_0.)\n   Value: a hybrid MI210+EPYC path for MoE models larger than 64 GB (DS41 INF-77, Qwen4 Q8_0 without PLE offload); KLD gates.",
      "disposition": "planned",
      "plan_ref": "P5",
      "reason": "MoE Expert Correction reduced to a CPU-only top-r KLD probe (MOE-TOPR-CORRECTION-KLD-PROBE-1); target A3B models already fit the MI210 at Q8_0 and DS41F has no fitting resident low-bit base, so the hybrid hand-off work is monitor M2.",
      "ts": "2026-12-05T16:02:00Z"
    },
    {
      "seq": 4,
      "stage": 1,
      "verbatim": "3. llm.asm Qwen4 bare-metal engine (github.com/alesha-pro/llm.asm; commit ea7512b; PR #134; KB intake-3057/3058, flagged as a new version; watched: @superalesha post 2026-12-04 17:34 UTC). A UEFI Ring-0 NASM OS with hand-assembled SM86 SASS (26,641 slots) running Qwen4-35B-A3B UD-IQ4_XS with an 11 GiB PLE table streamed via EFI block I/O:\n   - 145–150 tok/s (peak 153.5, MTP K=1) with 64K FP16 KV in 22,398/24,576 MiB on one RTX 3090.\n   - 134.8 tok/s at 12.2K context; ea7512b (batch 1–4 split-K attention stripes, MTP verify pool rebake past position 512, batch-2 GEMV) took 79.8 tok/s at 10.1K to 121.7 at 11.3K (+52.5%).\n   - PR #134 (merged 2026-12-05): AVX2 Q8_0/Q4 dot products convert each 32-value block's exact integer sum once and fuse it into one of four FP32 accumulators, so output is byte-identical at any thread count.\n   Hardware: the GPU engine is NVIDIA SM86 only; the AVX2 path runs on Zen 5.\n   Extract: the performance principles themselves — data layout, tiling, wavefront mapping, LDS use, fusion, quant packing and dispatch rules.\n   Check: whether each principle works on the MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) or the Zen 5 EPYC CPU (AVX-512, NPS4).\n   (Specifically: the #134 fixed-order block accumulation in AVX-512 Q8_0/Q4 GEMV for thread-count-invariant bytes, and whether split-K stripes for MTP verify at multi-K context transfer to Qwen4 QSA on gfx90a.)\n   Value: INF-70 CPU decode roofline and bit-exact receipt gates; the Qwen4 MTP verify path on MI210; KLD gates.",
      "disposition": "planned",
      "plan_ref": "P4",
      "reason": "llm.asm #134's causal claim overturned; the real CPU thread-count dependence is FA split-KV, probed by CPU-LOGIT-HASH-DETERMINISM-PROBE-1 with a gated nth-invariant prototype; split-K verify stripes need no port (K2).",
      "ts": "2026-12-05T16:02:00Z"
    },
    {
      "seq": 5,
      "stage": 1,
      "verbatim": "4. TensorLean (arxiv.org/abs/2612.05654, github.com/TensorLean/TensorLean; KB intake-3453; operator-requested via @_JellyMush_ thread, 2026-12-04). This updates the Dec 4 entry.\n   - Coverage: 2,078 kernel instances across all 143 kernels in FA-2/3/4, DeepGEMM and Liger; 1,180 proved correct; 72 bugs reported.\n   - Bug status (author reply): 16 fixes merged, 45 with PRs awaiting review, 11 recently filed.\n   - Detection: 89/91 real bugs across 16 libraries vs 52/91 for CUDA Sanitizer.\n   - Effort: manual spec effort 0.1–0.5x of source; Lean 4 proofs over 30.8K lines of PTX semantics.\n   Hardware: PTX/NVIDIA only; not gfx90a.\n   Extract: the performance principles themselves — data layout, tiling, wavefront mapping, LDS use, fusion, quant packing and dispatch rules.\n   Check: whether each principle works on the MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) or the Zen 5 EPYC CPU (AVX-512, NPS4).\n   (Specifically: which of the shared-code bug classes (30/66 hit shared or duplicated code) have HIP analogues in the fork's fused kernels.)\n   Value: INF-82 AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1 and AutoKernel correctness gates.",
      "disposition": "planned",
      "plan_ref": "P4",
      "reason": "TensorLean repo triggers and Racer/Dirigo canaries fold into AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1; the author bug-status counts were not found in any source and are not cited.",
      "ts": "2026-12-05T16:02:00Z"
    },
    {
      "seq": 6,
      "stage": 1,
      "verbatim": "5. nvdriver PR #476 (github.com/QuixiAI/nvdriver/pull/476; parent repo KB intake-3290; operator-requested via @cha0tik thread, 2026-12-03, with correction self-reply 2026-12-04).\n   - Results: GP102 GDDR5X memory retraining in an open Rust driver took the memory clock from 405 MHz to 5,505 MHz; bandwidth 30 -> 425 GB/s; Qwen2.5-7B 5.2 -> 51.5 tok/s; Qwen2.5-14B 2.7 -> 27.4 tok/s; 0 bit errors in a 5-minute 10 GB soak.\n   - Method: replaying mmiotrace-recorded SEQ scripts plus four cold-boot register states, with fail-closed restore and board guards (GP102 strap 0 only).\n   - Hardware: Pascal only.\n   Extract: the performance principles themselves — data layout, tiling, wavefront mapping, LDS use, fusion, quant packing and dispatch rules.\n   Check: whether each principle works on the MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) or the Zen 5 EPYC CPU (AVX-512, NPS4).\n   (Specifically: nothing in the kernel path transfers; only the record/replay plus fail-closed guard methodology, as a pattern.)\n   Value: low; context for INF-88 upstream and driver-level work only.",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "nvdriver PR #476 is relevance low (the operator's own note says nothing in the kernel path transfers); not dived; entry declined with no figure cited.",
      "ts": "2026-12-05T16:02:00Z"
    },
    {
      "seq": 7,
      "stage": 1,
      "verbatim": "6. llama.cpp PR #33702 (qwen4exp MTP eh_proj as one matmul, release b13004, 2026-12-05). The MTP eh_proj input [2*n_embd, hc, n_tokens] previously ran as n_tokens matmuls each reading the whole weight; now it is one 2D matmul. Decode speed and acceptance are reported unchanged, with identical text; test-llama-archs passes on CPU. Hardware: shared ggml-cuda code that HIP compiles, so it applies to gfx90a on rebase. Value: Qwen4 MTP multi-token verify on MI210 (INF-50) and the fork rebase delta.\n\nINFERENCE SYSTEMS / HARNESS / POST-TRAINING",
      "disposition": "planned",
      "plan_ref": "P5",
      "reason": "PR #33702 is model-graph code in qwen4exp.cpp only (not shared ggml-cuda) and is absent from all our branches; forward-ported by QWEN4-MTP-EHPROJ-PR33702-PORT-1.",
      "ts": "2026-12-05T16:02:00Z"
    },
    {
      "seq": 8,
      "stage": 1,
      "verbatim": "7. Inkling-2-Mini Codex harness adapter (huggingface.co/harness-hub/Inkling-2-Mini-codex-adapted, collection inkling-2-mini-harness-adapters; operator-requested via @yb2698 post, 2026-12-03).\n   - SWE-bench Pro hard 51: pass@3 66.0% -> 74.0% (+8.0 ± 12.3), avg@3 46.7% -> 60.7%.\n   - Per commonly solved task: reasoning tokens -42%, output tokens -33%, tool calls -16%, minutes -22%.\n   - TB 2.1: pass@3 64.6% -> 65.8%, reasoning -50%.\n   - Recipe: AsyncGRPO LoRA r=32 on q/k/v/o, 989 UltraTerminals tasks, reward plus tool-efficiency bonus and length penalty; 200 steps on 4x B300 (vLLM on 2, trainer on 2) at about 7 min/step; Apache-2.0.\n   Value: harness-program; the token-economy evidence for adapters.",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "Inkling Codex adapter numbers verified with narrowings (pass@3 CI crosses zero; efficiency figures on commonly solved tasks only); its GGUF artifacts enter HARNESS-ADAPTER-ADOPT-ARTIFACT-AUDIT-1.",
      "ts": "2026-12-05T16:02:00Z"
    },
    {
      "seq": 9,
      "stage": 1,
      "verbatim": "8. Qwen4-35B-A3B harness adapters (harness-hub-harness-adapters-live.hf.space; inline source 1; operator-requested via @yb2698 thread, 2026-12-04). There are six harnesses at 300 steps each; the early pi checkpoint 100 shows TB 4.1 output tokens per solved task -37% and SWE-bench Pro hard -12%. Value: candidate drop-in adapters for the new Qwen4 slot through the HARNESS-ADAPTER-MERGE-EVAL-1 path (offline merge, no runtime --lora), extended to Qwen4 when released.",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "Qwen4 adapter telemetry verified from the live api/state (100 rollouts/step, pi finished 300 steps); posted progress overturned; adapter release is the M1 trigger; offline merge path stays HARNESS-ADAPTER-MERGE-EVAL-1.",
      "ts": "2026-12-05T16:02:00Z"
    },
    {
      "seq": 10,
      "stage": 1,
      "verbatim": "9. Harness adapters at scale (huggingface.co/blog/harness-adapters-at-scale; KB intake-3235, with super-adapter intake-3254; the Dec 1 intake the operator asked to link). Training per adapter used 2x B200 (one vLLM, one trainer); 598 cumulative steps, 78,114 samples, 167M trained tokens. Value: the cost baseline for note 12.",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "HF blog totals are the sum of three runs (~199 steps/adapter); used as the cost anchor in the note-12 answer (K1).",
      "ts": "2026-12-05T16:02:00Z"
    },
    {
      "seq": 11,
      "stage": 1,
      "verbatim": "10. LFM3-1.7B pi adapter (huggingface.co/harness-hub/LFM3-1.7B-pi; also used by the graphene-root side quest). 150 held-out SmolDataEnvs tasks go from 70.0% to 80.7% (+10.7 ± 6.7) with -37% tool calls; on traj2envs it is 15.0% -> 12.5% (within noise). Training: 400 steps, LoRA r=32 on all linear layers, 2x H200. Value: a small-model template for the in-house pilot.",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "LFM3-1.7B pi result verified (+10.7 +/- 6.7 pp, CI +4.0..+17.4) and used as the pilot effect-size prior and go-rule input.",
      "ts": "2026-12-05T16:02:00Z"
    },
    {
      "seq": 12,
      "stage": 1,
      "verbatim": "11. local-apple-harness-adapter (github.com/brendanboyle87/local-apple-harness-adapter). A native MLX reimplementation of the recipe on one M4 Max 128 GB: LFM3-1.7B pi adapter at 100/150 vs 72/150 base (+18.67 pp, paired CI +10.27 to +26.97); 42.4% fewer tokens per success; 400 main rollouts on 30 tasks, 45 updates in 7.2 h, 35.5 GiB peak. Value: proof that a local single-box pilot is feasible; the template for note 12.",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "local-apple MLX pilot verified as the cost template (50 groups x 8 rollouts in 7.2 h; 150 held-out tasks); informs the pilot shape.",
      "ts": "2026-12-05T16:02:00Z"
    },
    {
      "seq": 13,
      "stage": 1,
      "verbatim": "12. Operator question, answered: should epyc-root build harness adapters in-house? Recommendation: adopt HF Qwen4 adapters first, and run a small local pilot before any Qwen4 RL.\n   - Estimates (derived; not from any single source): one Inkling-style step of 16 tasks x 8 rollouts at 8.6k-14.3k output tokens per solved rollout is roughly 1.1-1.8M tokens. At the measured Qwen4 throughput (MI210 np=8 about 201.9 tok/s aggregate, Wrap-Up #37; EPYC + MTP about 56.3 tok/s, Chain 83), that is roughly 1.2-2.5 h of decode per step. 120 steps (the HF author's onset of gains) is about 6-12 days per harness, and 300 steps is about 2-4 weeks.\n   - Constraints:\n     - The Qwen4 BF16 base (111.09 GB) does not fit the 64 GB MI210, so it needs QLoRA with PLE on the host and time-shared rollouts/trainer.\n     - vLLM Qwen4 ROCm is MI350X/MI355X only, so rollouts would use the llama.cpp fork with runtime --lora (about 1,984 extra dispatches/tok per intake-3235).\n     - Rollout/trainer logprob mismatch is a risk (97.8% divergence without batch invariance per the vLLM blog).\n     - UltraTerminal coding_baseline rows are blocked by HARNESS-ULTRATERM-QUARANTINE-1.\n   - Proposed pilot box: HARNESS-ADAPTER-LOCAL-PILOT-1.\n     - Setup: LFM3-1.7B (or a model of 2B or less) on the orchestrator harness, 30 admissible AutoPilot tasks, about 400 rollouts, LoRA r=32 AsyncGRPO; rollouts on EPYC llama.cpp, trainer on the MI210 in PyTorch ROCm; 2-day budget.\n     - Done when: a paired held-out readout of at least 100 tasks (pass@1 with CI; tokens and tool calls per solved task) and a measured seconds-per-step exist.\n     - Go for a Qwen4 own-harness adapter only if the gain is about 10 pp or more and the projected 120 steps take under about 2 weeks.\n   Value: harness-program, context-and-token-economy, HARNESS-ADAPTER-MERGE-EVAL-1, INF-50 (re-measure MTP/DFlash2 acceptance after merge).",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "Note 12 answered: adopt published adapters first; local pilot re-specified as synchronous GRPO with a preflight; note-12 inputs corrected (rollouts/step, d1k vs d32k throughput, BF16 size, Qwen3.8 dispatch figure); Qwen4 own-harness RL projected at 1-2 months per harness for 120 steps.",
      "ts": "2026-12-05T16:02:00Z"
    },
    {
      "seq": 14,
      "stage": 1,
      "verbatim": "13. NoteTaker (arxiv.org/abs/2612.06319). A trained 9B notebook model (SFT, then RL with causal credit from later tasks) raises held-out success from 33.6 to 53.8 on 40-task AppWorld/ALFWorld/MiniGrid streams with Qwen3.5-9B solving. It beats prior memory harnesses, and the gains transfer to held-out tools, longer streams and other task models. Value: MemRL / memory-program; follows the P9 raw-log + FTS5 landing.",
      "disposition": "planned",
      "plan_ref": "M5",
      "reason": "NoteTaker verified with narrowings (separate model per benchmark, about 70 h on 8 H200 each); only the suffix-return advantage is reusable, held as monitor M5.",
      "ts": "2026-12-05T16:02:00Z"
    },
    {
      "seq": 15,
      "stage": 1,
      "verbatim": "14. Code judges beyond public tests (arxiv.org/abs/2612.05399). 1,450 problems; a judge lifts acceptance from about 74% to 78%. A judge picks an accepted program 87-97% of the time vs 56-67% for uniform choice; the generator rule recovers 61-75% of the judge gain; unfiltered choice loses up to 17.45 pp. Value: eval rigor and LLM-as-judge (EV lanes, AutoPilot selection): filter before judging.",
      "disposition": "planned",
      "plan_ref": "M7",
      "reason": "Code-judge gains are narrower than stated (public-pass subset, failed prospective joint test); filter-before-judging probe held as monitor M7.",
      "ts": "2026-12-05T16:02:00Z"
    },
    {
      "seq": 16,
      "stage": 1,
      "verbatim": "15. CARAT (arxiv.org/abs/2612.05757). Token-priced contrast-aware rollout allocation for GRPO: +5.0 to +6.1 average points over GRPO on 1.5B-7B, +1.6 to +2.1 over VIGOR/DUET at matched compute, and GRPO's accuracy reached 2.4-3.0x faster. Value: rollout-cost reduction for the note 12 pilot and EV-RLVR lanes.",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "CARAT and two other allocation methods show gains only at >=128 prompts or G>=8-16; at 30 tasks x 8 the pilot screens out 0/1 base-pass tasks instead (HARNESS-ADAPTER-LOCAL-PILOT-1).",
      "ts": "2026-12-05T16:02:00Z"
    },
    {
      "seq": 17,
      "stage": 1,
      "verbatim": "16. Hybrid-Recast (arxiv.org/abs/2612.04818). Qwen3-8B with 17/36 layers converted to Mamba2 using about 15B tokens; retains 97.5% GSM8K / 97.7% MMLU-Redux; cache -35.0% at 1K and -45.7% at 8K tokens; teacher-hidden-state transfer cut the distillation step from 394.8 s to 9.3 s. Value: long-context/KV program; a distillation recipe for local dense models.",
      "disposition": "planned",
      "plan_ref": "K3",
      "reason": "Hybrid-Recast is PDF-only and stays stage1-unverified; recorded as knowledge-only with no figure cited; the verified retrieval-aware distillation alternative is monitor M3.",
      "ts": "2026-12-05T16:02:00Z"
    },
    {
      "seq": 18,
      "stage": 1,
      "verbatim": "17. Ark attention routing kernels (arxiv.org/abs/2612.06276, github.com/goombalab/ark). A per-token router chooses between the KV cache and a linear recurrent state. At 400M-2B it is competitive with Transformers and hybrids while storing about 90% and 25-53% less; at 64K the 2B model decodes 1.8x faster than a GLA hybrid and 3.8x faster than FlashAttention-4.\n   Extract: the performance principles themselves — data layout, tiling, wavefront mapping, LDS use, fusion, quant packing and dispatch rules.\n   Check: whether each principle works on the MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) or the Zen 5 EPYC CPU (AVX-512, NPS4).\n   (Specifically: whether the router's keep/fold signal can drive KV compaction for existing models without retraining.)\n   Value: kv-cache-program / KV compaction; research-scale only.",
      "disposition": "planned",
      "plan_ref": "M3",
      "reason": "Ark is trained from scratch with no conversion experiment and an empty repo; only a learned write-time eviction scorer could transfer; held as monitor M3.",
      "ts": "2026-12-05T16:02:00Z"
    },
    {
      "seq": 19,
      "stage": 1,
      "verbatim": "18. Fujitsu Kozuchi PHOTON (global.fujitsu/en-global/pr/news/2026/12/04-02; operator-requested via @choblin29 post, 2026-12-04). Press release only (no paper or weights). It claims conversion of transformer open-weight models to a hierarchical architecture: 11.4x throughput on Laguna S 2.1 (118B) and 9.3x on Inkling 2 Small (594B) at about 1M-token contexts, on 4 of 8 B300s, 15:1 input/output, 90% KV hit rate. PHOTON 35B A3B geomean is 56.5% vs 37.6% for Gemma 4 26B A4B on 26 Fujitsu-run benchmarks (21/26 wins, up to 8.3x throughput).\n   Extract: the performance principles themselves — data layout, tiling, wavefront mapping, LDS use, fusion, quant packing and dispatch rules.\n   Check: whether each principle works on the MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) or the Zen 5 EPYC CPU (AVX-512, NPS4).\n   (Specifically: unknown until a method is published; Fujitsu says it will evaluate PHOTON on its SVE2 MONAKA CPU, which makes CPU-side behaviour worth tracking for EPYC.)\n   Value: watch-only for long-context; low credibility until reproducible.",
      "disposition": "planned",
      "plan_ref": "M6",
      "reason": "PHOTON December release unreachable (HTTP 429); the July critique shows the headline multiple is throughput per KV GiB from one small cell; watch-only monitor M6.",
      "ts": "2026-12-05T16:02:00Z"
    },
    {
      "seq": 20,
      "stage": 1,
      "verbatim": "19. Constellation and Plato's Key (github.com/frnsco/constellation, hazyresearch.stanford.edu/blog/2026-11-25-platos-key; operator-requested via @frnscoz thread, 2026-12-03). A zero-gradient closed-form ridge bridge maps frozen V-JEPA 2 / Dasheng-0.6B features into four Layer-0 soft tokens for frozen Qwen3-8B: MSR-VTT R@5 56.0% (shuffled 5.0%), AudioCaps R@5 58.0%; the author says fine detail is lost. Value: INF-79 speech-and-multimodal, as a cheap probe for audio understanding on a text-only local model; low priority.",
      "disposition": "planned",
      "plan_ref": "M8",
      "reason": "Constellation numbers are 100-way latent retrieval (chance 5%, n=100, one seed) and come from the Constellation README, not the Hazy blog; CPU probe held as monitor M8.",
      "ts": "2026-12-05T16:02:00Z"
    },
    {
      "seq": 21,
      "stage": 1,
      "verbatim": "Automatically accept every recommended deep dive and literature expansion for up to four Stage 2 sweeps.",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "Authorisation executed in Stage 2: every recommended dive and expansion ran and four Stage-2b waves completed (cap reached); it authorises no handoff writes, which wait for this plan's approval.",
      "ts": "2026-12-05T16:02:00Z"
    }
  ],
  "opportunity_scan": [
    {
      "scan_id": "S01",
      "source_ref": "intake-3521, intake-3525, intake-3528, intake-3539, intake-3553, intake-3563, intake-3564, intake-3568",
      "implementation_ref": "epyc-inference-research:scripts/benchmark/, epyc-orchestrator:src/; epyc-inference-research:scripts/benchmark/, epyc-orchestrator:src/ (harness rollout logging); epyc-inference-research:scripts/benchmark/harness_adapter_merge_eval.py",
      "mechanism": "Harness adapters (note 12): adopt-first audit, pilot preflight, synchronous local pilot",
      "consumer": "handoffs/active/harness-program.md",
      "application": "Whether epyc-root builds harness adapters in-house, and on what loop, before any Qwen4 RL.",
      "disposition": "actionable",
      "ledger_ids": [
        "D5-W1D-02",
        "D5-W1E-03",
        "D5-W4A-02",
        "D5-W1E-04",
        "D5-W3B-05",
        "D5-W1E-01",
        "D5-W1E-02",
        "D5-W1F-05",
        "D5-W2C-04",
        "D5-W3B-03"
      ],
      "basis": "No-go for Qwen4 own-harness RL unless the pilot clears the approved go rule AND the projected 120-step Qwen4 run is under 2 weeks"
    },
    {
      "scan_id": "S02",
      "source_ref": "intake-3513, intake-3547, integrator Stage-2 finding (data/serving_scoreboard.json vs catalog.json, 2026-12-05)",
      "implementation_ref": "epyc-inference-research:data/ (retained-raw traces + receipt); epyc-root:data/serving_scoreboard.json, epyc-root:dashboard/static/amd-ai-lab/app.js, epyc-root:scripts/dashboard/export_amd_ai_lab.py; epyc-root:data/serving_scoreboard.json, epyc-root:scripts/dashboard/export_amd_ai_lab.py, epyc-root:scripts/dashboard/tests/",
      "mechanism": "Dashboard Figure-3 strip (note 1): exporter drift fix, trace receipts, measured chain_timeline",
      "consumer": "handoffs/active/engineering-hygiene-backlog.md",
      "application": "How the kernel dashboard shows launch-count/fusion levers without inventing gap or prologue bars.",
      "disposition": "actionable",
      "ledger_ids": [
        "D5-INT-02",
        "D5-W1A-02",
        "D5-W1A-01",
        "D5-W2A-01"
      ],
      "basis": "Promote the strip only for lever rows with a preserved before/after trace pair"
    },
    {
      "scan_id": "S03",
      "source_ref": "integrator Stage-2 finding (validate_intake.py L847-874, 2026-12-05)",
      "implementation_ref": "epyc-root:.claude/skills/research-intake/scripts/validate_intake.py::write_anchor_marks, epyc-root:.claude/skills/research-intake/scripts/tests/test_anchor_gates.py",
      "mechanism": "Research-intake validator defect: anchor-mark orphan lines + regression test",
      "consumer": "handoffs/active/engineering-hygiene-backlog.md",
      "application": "Whether the anchor gate can be run on the full index without corrupting it.",
      "disposition": "actionable",
      "ledger_ids": [
        "D5-INT-01"
      ],
      "basis": "Done when the test and a full-index copy run pass"
    },
    {
      "scan_id": "S04",
      "source_ref": "intake-3517, intake-3518, intake-3550, intake-3554, intake-3559, intake-3560, intake-3561, intake-3562, intake-3570, intake-3572, intake-3573",
      "implementation_ref": "epyc-inference-research:scripts/autokernel/ (isolated venv runner); epyc-llama:ggml/src/ggml-cpu/ops.cpp (experimental branch); epyc-llama:ggml/src/ggml-cpu/ops.cpp (experimental branch), epyc-inference-research:scripts/benchmark/; epyc-llama:ggml/src/ggml-cuda/fattn-gqa-verify.cu (read-only), epyc-inference-research:scripts/benchmark/; epyc-llama:tests/test-backend-ops.cpp (experimental branch), epyc-inference-research:scripts/autokernel/",
      "mechanism": "Determinism and numerics receipts on both devices (CPU logit hash, CPU split-KV, AK numeric classes, MMA-Sim, verify-attention FTZ)",
      "consumer": "handoffs/active/cpu-decode-roofline-program.md",
      "application": "What a bit-exact receipt can mean on Zen 5 (thread count) and on gfx90a (MFMA rounding/flush), and which gates are meaningful.",
      "disposition": "actionable",
      "ledger_ids": [
        "D5-W2B-01",
        "D5-W3B-01",
        "D5-W3B-02",
        "D5-W1C-02",
        "D5-W1C-01",
        "D5-W1I-01",
        "D5-W2B-02",
        "D5-W3A-03",
        "D5-W3A-05",
        "D5-W4B-01",
        "D5-W4B-03",
        "D5-W5A-01",
        "D5-W4B-04",
        "D5-W5A-02",
        "D5-W4B-02"
      ],
      "basis": "Split-KV prototype only if the probe confirms nth-dependence; FTZ probe stops at gate 1 below 1e-6"
    },
    {
      "scan_id": "S05",
      "source_ref": "intake-3513, intake-3520, intake-3543, intake-3548",
      "implementation_ref": "epyc-llama:ggml/src/ggml-cpu/ (experimental branch), epyc-inference-research:scripts/benchmark/; epyc-llama:ggml/src/ggml-cuda/ (experimental branch), epyc-inference-research:scripts/kernel_rnd/; epyc-llama:src/models/qwen4exp.cpp (experimental Qwen4 branch); epyc-llama:tools/server/server-context.cpp (read-only), epyc-inference-research:scripts/benchmark/",
      "mechanism": "Qwen4 / MoE decode-path items from the dives (PR #33702 port, CPU verify-sampler timing, hyper-connection fusion sizing, top-r KLD probe)",
      "consumer": "handoffs/active/model-evaluation-queue.md",
      "application": "Which dive-verified decode levers enter the Qwen4 MI210/CPU and MoE lanes, each behind its own cheap gate.",
      "disposition": "actionable",
      "ledger_ids": [
        "D5-W1A-07",
        "D5-W2A-02",
        "D5-W1A-04",
        "D5-W1G-01"
      ],
      "basis": "Each item has its own first-gate stop (sampler <1% of step, boundary cost <1 us, KLD futility look)"
    },
    {
      "scan_id": "S06",
      "source_ref": "intake-3521, intake-3551, intake-3552, intake-3563, intake-3568, intake-3569",
      "implementation_ref": "dive-verified sources; no in-house change now",
      "mechanism": "Harness-adapter ecosystem triggers (Qwen4 adapter evals, async sync contract, allocation, full-weight sync)",
      "consumer": "handoffs/active/harness-program.md",
      "application": "Dormant: Reopen when harness-hub publishes Qwen4 adapter checkpoints with evals (then extend the merge-eval path), or when HARNESS-ADAPTER-LOCAL-PILOT-1 passes its go rule (then build the file-based adapter-sync shim or an Atropos-style loop), or when a full-weight RL run is proposed.",
      "disposition": "covered",
      "ledger_ids": [
        "D5-W1D-03",
        "D5-W2C-02",
        "D5-W2C-03",
        "D5-W3B-04",
        "D5-W4A-01",
        "D5-W4A-04"
      ],
      "basis": "Every row depends on an external release or on the pilot result; nothing useful can run before either."
    },
    {
      "scan_id": "S07",
      "source_ref": "intake-3515, intake-3543",
      "implementation_ref": "dive-verified sources; no in-house change now",
      "mechanism": "MoE hybrid MI210+EPYC expert-correction follow-ons",
      "consumer": "handoffs/active/cpu-decode-roofline-program.md",
      "application": "Dormant: Reopen only if MOE-TOPR-CORRECTION-KLD-PROBE-1 reaches its stop-on-answer (r=3 KLD <= 0.4x r=0).",
      "disposition": "covered",
      "ledger_ids": [
        "D5-W1B-01",
        "D5-W1B-02",
        "D5-W1G-02"
      ],
      "basis": "Qwen3.6/Qwen4-35B-A3B already fit the MI210 at Q8_0 and DS41F has no resident low-bit base that fits; the GPU hand-off work is only worth building if the CPU-only KLD probe shows the correction recovers quality."
    },
    {
      "scan_id": "S08",
      "source_ref": "intake-3530, intake-3557, intake-3565",
      "implementation_ref": "dive-verified sources; no in-house change now",
      "mechanism": "Attention routing / head-importance probes for KV compaction (Ark, retrieval-aware distillation, G&A heads)",
      "consumer": "handoffs/active/long-context-program.md",
      "application": "Dormant: Reopen when EA-POOL-SCREEN files a 'scoring' verdict (then one learned or head-ablation prior arm), or when goombalab/ark publishes kernel code (then read the decode kernels once).",
      "disposition": "covered",
      "ledger_ids": [
        "D5-W1H-01",
        "D5-W1H-02",
        "D5-W2D-03",
        "D5-W3B-06"
      ],
      "basis": "Ark is trained from scratch with no conversion experiment and its repo is empty; head-ablation priors only matter once the existing Expected Attention screen says scoring helps."
    },
    {
      "scan_id": "S09",
      "source_ref": "intake-3517, intake-3548, intake-3554, intake-3559, intake-3567",
      "implementation_ref": "dive-verified sources; no in-house change now",
      "mechanism": "Kernel launch and verifier-tooling triggers (GPU exact sampler, cooperative launch, ROCm upgrade, AMDGCN checkers, VNNI follow-up)",
      "consumer": "handoffs/active/kernel-champion-and-promotion.md",
      "application": "Dormant: Reopen per row: the CPU verify-sampler timing is >=3% of step; a persistent kernel is proposed (microbench cooperative launch first); the MI210 stack leaves ROCm 6.2 (grep the header for a programmatic launch attribute and trigger); an AMDGCN bitwise or symbolic checker releases code; the llm.asm VNNI PR reports a prefill gain.",
      "disposition": "covered",
      "ledger_ids": [
        "D5-W2A-03",
        "D5-W2A-05",
        "D5-W3A-02",
        "D5-W2B-03",
        "D5-W3A-04",
        "D5-W1C-05"
      ],
      "basis": "Each row is conditional on a measurement in P5 or an external release; ROCm 6.2 headers expose no programmatic launch attribute today."
    },
    {
      "scan_id": "S10",
      "source_ref": "intake-3526, intake-3540, intake-3556",
      "implementation_ref": "dive-verified sources; no in-house change now",
      "mechanism": "Experiential-memory credit assignment (NoteTaker advantage replay, Notes to Self)",
      "consumer": "handoffs/active/memory-program.md",
      "application": "Dormant: Reopen when memory-program starts a MemRL credit-assignment design over episodic logs (then replay NoteTaker's suffix-return advantage offline on existing logs).",
      "disposition": "covered",
      "ledger_ids": [
        "D5-W1F-01",
        "D5-W1F-03",
        "D5-W2C-05"
      ],
      "basis": "NoteTaker's gains need a trained per-benchmark notebook model; only the advantage logic is reusable, and no memory consumer currently assigns credit across tasks."
    },
    {
      "scan_id": "S11",
      "source_ref": "intake-3513, intake-3555",
      "implementation_ref": "dive-verified sources; no in-house change now",
      "mechanism": "Qwen4 PLE host prefetch and Fujitsu PHOTON watch",
      "consumer": "handoffs/active/model-evaluation-queue.md",
      "application": "Dormant: Reopen PLE host prefetch only if the all-HBM PLE ablation in QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1 shows the PLE table must stay on the host; reopen PHOTON when the December release or a paper is fetchable.",
      "disposition": "covered",
      "ledger_ids": [
        "D5-W1A-03",
        "D5-W2D-01"
      ],
      "basis": "Qwen4 Q8_0 peaks at 37.09 GiB on the MI210, so all-HBM PLE is the first fix; the PHOTON press release is unreachable (HTTP 429) and only a July critique is verified."
    },
    {
      "scan_id": "S12",
      "source_ref": "intake-3527",
      "implementation_ref": "dive-verified sources; no in-house change now",
      "mechanism": "Code-judge selection probe (filter before judging)",
      "consumer": "handoffs/active/eval-tower-program.md",
      "application": "Dormant: Reopen when an EV lane or AutoPilot selection adopts an LLM judge over candidate pools (then run the public-filter vs judge headroom probe on an existing best-of-N pool).",
      "disposition": "covered",
      "ledger_ids": [
        "D5-W1F-04"
      ],
      "basis": "The verified gain holds only on public-pass subsets and the paper's own prospective joint test failed; no current EPYC selection path uses an LLM judge over unfiltered pools."
    },
    {
      "scan_id": "S13",
      "source_ref": "intake-3533",
      "implementation_ref": "dive-verified sources; no in-house change now",
      "mechanism": "Constellation closed-form audio bridge probe",
      "consumer": "handoffs/active/speech-and-multimodal.md",
      "application": "Dormant: Reopen when the multimodal-pipeline track schedules an audio-understanding probe for a text-only local model (then the CPU ridge R@5 probe with 3 seeds and a shuffled control).",
      "disposition": "covered",
      "ledger_ids": [
        "D5-W1I-02"
      ],
      "basis": "The verified result is 100-way latent retrieval with n=100 and one seed, not generation; INF-79 Phase 0 has not started build work."
    },
    {
      "scan_id": "S14",
      "source_ref": "intake-3513, intake-3521, intake-3537, intake-3551, intake-3568",
      "implementation_ref": "dive-verified sources; no in-house change now",
      "mechanism": "Harness/RL knowledge records (adapter cost anchors, trainer decision, drift logging, bottleneck diagnostics, RL determinism cost)",
      "consumer": "handoffs/active/harness-program.md",
      "application": "Knowledge-only record.",
      "disposition": "context-only",
      "ledger_ids": [
        "D5-W1D-01",
        "D5-W1E-05",
        "D5-W2C-01",
        "D5-W4A-03",
        "D5-W1A-06"
      ],
      "basis": "Recorded as the verified basis for the note-12 answer; the operational work is carried by P1."
    },
    {
      "scan_id": "S15",
      "source_ref": "intake-3515, intake-3516, intake-3517, intake-3549, intake-3567, intake-3571, intake-3573",
      "implementation_ref": "dive-verified sources; no in-house change now",
      "mechanism": "Kernel/numerics knowledge records (PDL answer, MFMA rounding classes, MIOpen flags, i8 legs, A5 dot, ea7512b, IQ2 LDS cost)",
      "consumer": "handoffs/active/kernel-champion-and-promotion.md",
      "application": "Knowledge-only record.",
      "disposition": "context-only",
      "ledger_ids": [
        "D5-W2A-04",
        "D5-W3A-01",
        "D5-W4B-05",
        "D5-W5A-03",
        "D5-W1C-03",
        "D5-W1C-04",
        "D5-W1B-04"
      ],
      "basis": "Settled answers or no-port findings; they inform P2/P4/P5 and need no separate work."
    },
    {
      "scan_id": "S16",
      "source_ref": "intake-3515, intake-3526, intake-3529, intake-3543, intake-3544, intake-3545, intake-3546, intake-3555, intake-3557, intake-3558",
      "implementation_ref": "dive-verified sources; no in-house change now",
      "mechanism": "Model/architecture knowledge records (no IQ2-resident correction for A3B/DS41, Raven, Hybrid-Recast, PHOTON metric caveat, HAM, NoteTaker cost, all-HBM PLE already boxed)",
      "consumer": "handoffs/active/model-evaluation-queue.md",
      "application": "Knowledge-only record.",
      "disposition": "context-only",
      "ledger_ids": [
        "D5-W1B-03",
        "D5-W1G-03",
        "D5-W1G-04",
        "D5-W1H-03",
        "D5-W1H-04",
        "D5-W2D-02",
        "D5-W2D-04",
        "D5-W2D-05",
        "D5-W1F-02",
        "D5-W1G-05"
      ],
      "basis": "Architecture or capacity facts with no immediate EPYC consumer; D5-W1G-05 is already covered by the open QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1 all-HBM PLE ablation."
    },
    {
      "scan_id": "S17",
      "source_ref": "intake-3513, intake-3548",
      "implementation_ref": "llama.cpp v11 tools/server/server-context.cpp:2877 @ 32a68f07a (verify sampling on CPU)",
      "mechanism": "GPU top-k census for MTP verify sampling",
      "consumer": "handoffs/active/speculative-decoding.md",
      "application": "None: the served verify sampler is on the CPU.",
      "disposition": "declined",
      "ledger_ids": [
        "D5-W1A-05"
      ],
      "basis": "Premise overturned by the W2-A dive; replaced by SPEC-VERIFY-CPU-SAMPLER-TIMING-1."
    }
  ],
  "outcome_reviews": {
    "D5-W1A-01": {
      "required_outcome": "Add optional levers[].chain_timeline (schema amd-ai-lab.chain_timeline.v1: unit 'us', window decode_token/moe_block, shape string, before/after {commit, launches, span_us, kernels[{k,start_us,dur_us}]}, saved_us, n_windows, internal{trace paths + sha256}) and render it in renderLeverRows (app.js:527-555 @ d6f22d3) as a static two-lane SVG row (colspan=6) under the lever. NO prologue_us field and NO launch-gap segment (not observable on MI210). First fix the source drift: data/serving_scoreboard.json has 8 levers / 6 eras vs 28 / 12 in catalog.json, so running export_amd_ai_lab.py today would drop 20 levers. Exporter needs no code change (levers pass through; chain_timeline.internal is stripped by strip_internal). Seed row: 'Wave 5 (Ink2+35g)' cc512e8cd from /mnt/raid0/llm/tmp/c26-campaign-20261130/w5_ink2_trace_{off,on} (reproduces the row's 3,581.8 -> 3,346.2 GPU ms exactly). Done when: node --check app.js, node tests/browser.cjs and one rendered strip whose saved_us equals the trace recomputation.",
      "review_status": "preserved",
      "review_basis": "Main review: AMD-AI-LAB-CHAIN-TIMELINE-1 at handoffs/active/engineering-hygiene-backlog.md carries this row's operational outcome with an explicit done-when and gate.",
      "task_refs": [
        {
          "owner": "handoffs/active/engineering-hygiene-backlog.md",
          "task_id": "AMD-AI-LAB-CHAIN-TIMELINE-1",
          "task_text": "- [ ] **AMD-AI-LAB-CHAIN-TIMELINE-1** [non-inference] Add an optional `levers[].chain_timeline` (schema `amd-ai-lab.chain_timeline.v1`: unit us, window decode_token or moe_block, before/after commit, launches, span_us, kernels with start_us and dur_us, saved_us, n_windows) to `data/serving_scoreboard.json` and render it in `app.js` as a static two-lane SVG strip in Figure 3's visual form only: measured durations with n and the saved bracket, NO launch-gap or prologue bars (not observable on gfx90a), seeded from preserved traces (`intake-3513`, `intake-3547`).",
          "acceptance": "At least one lever row (Wave 5 Ink2) renders a before/after strip whose saved_us equals the row's measured GPU-ms delta from its preserved trace pair, the export round-trips through export_amd_ai_lab.py, and no strip contains gap or prologue segments."
        }
      ]
    },
    "D5-W1A-02": {
      "required_outcome": "Preserve the raw rocprofv3 before/after kernel_trace.csv pairs behind lever rows: copy (zstd) + sha256 the scratch traces (89 under /mnt/raid0/llm/tmp/s1-q4-fuse/, plus c26-campaign w5_ink2_trace_off/on) into epyc-inference-research data/ or a retained-raw dir, keyed by commit SHA, not wave label (S1 'Wave 23' in C27-r9 and s1-q4-fuse/wave23_* are different levers). Capture the missing OFF trace for Wave 16A (GGML_HIP_Q8MF_TRIPLE_W16A=0, same binary 5eca1729e, Qwen3.6 tg128@d1024) so its row has a pair.",
      "review_status": "preserved",
      "review_basis": "Main review: AMD-AI-LAB-TRACE-RECEIPTS-1 at handoffs/active/engineering-hygiene-backlog.md carries this row's operational outcome with an explicit done-when and gate.",
      "task_refs": [
        {
          "owner": "handoffs/active/engineering-hygiene-backlog.md",
          "task_id": "AMD-AI-LAB-TRACE-RECEIPTS-1",
          "task_text": "- [ ] **AMD-AI-LAB-TRACE-RECEIPTS-1** [non-inference] Preserve the per-dispatch rocprofv3 traces behind launch-count lever rows before scratch cleanup deletes them: compress and sha256 the before/after `kernel_trace.csv` pairs (the 89 under `/mnt/raid0/llm/tmp/s1-q4-fuse/` and `/mnt/raid0/llm/tmp/c26-campaign-20261130/w5_ink2_trace_{off,on}`) into an `epyc-inference-research` retained-raw path keyed by commit SHA, and record which lever rows have a complete before/after pair (`intake-3513`).",
          "acceptance": "A committed receipt in epyc-inference-research lists every preserved trace with commit SHA, sha256 and lever row, and names the lever rows that have a complete before/after pair."
        }
      ]
    },
    "D5-W1A-03": {
      "required_outcome": "Qwen4 MI210 PLE host prefetch: the n-gram row ids are already computed host-side in llm_graph_input_ple::set_input (qwen4exp.cpp:1556-1626 @ 23309c0d1, single PLE layer :72), so gather the ple_n_heads x n_tokens rows from the host table in set_input into a small pinned staging input (or launch the H2D on a second HIP stream at graph start with an event wait at the PLE layer) instead of the mid-graph CPU GET_ROWS split. Gates: GGML_SCHED_DEBUG split count drops by the PLE split; bit-exact logits vs default-PLE; then np=1 d1k/d32k and MTP d2 tg on MI210 vs default-PLE (75.62 / 60.46 t/s) and vs the pending all-HBM PLE ablation.",
      "review_status": "closed-with-basis",
      "review_basis": "Qwen4 Q8_0 peaks at 37.09 GiB on the MI210, so all-HBM PLE is the first fix; the PHOTON press release is unreachable (HTTP 429) and only a July critique is verified. Trigger: Reopen PLE host prefetch only if the all-HBM PLE ablation in QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1 shows the PLE table must stay on the host; reopen PHOTON when the December release or a paper is fetchable.",
      "task_refs": []
    },
    "D5-W1A-04": {
      "required_outcome": "Size the gfx90a substitute for PDL on the Qwen4 hyper-connection chain (combine+norm -> down+SiLU -> up+gate-mix -> router GEMM; in-house k_q4hc_mix / cmix8 / router kernels): (1) microbenchmark a 2-kernel dependent chain vs the fused kernel under HIP-graph replay to get the per-boundary cost in us (the 'saved' the dashboard can quote); (2) in the fused or persistent (atomic generation barrier, Wave 14B-Fix pattern) kernel, issue the next stage's weight loads before the barrier spin. Drop at the first gate if per-boundary cost is < 1 us.",
      "review_status": "preserved",
      "review_basis": "Main review: QWEN4-HC-CHAIN-FUSION-SIZING-1 at handoffs/active/kernel-champion-and-promotion.md carries this row's operational outcome with an explicit done-when and gate.",
      "task_refs": [
        {
          "owner": "handoffs/active/kernel-champion-and-promotion.md",
          "task_id": "QWEN4-HC-CHAIN-FUSION-SIZING-1",
          "task_text": "- [ ] **QWEN4-HC-CHAIN-FUSION-SIZING-1** [non-inference] Size the gfx90a substitute for PDL on the Qwen4 hyper-connection chain (combine+norm, down+SiLU, up+gate mix, router GEMM): microbenchmark a two-kernel dependent chain vs the fused kernel under HIP-graph replay to get the per-boundary cost in us, and in the fused or persistent kernel issue the next stage's weight loads before the barrier; ROCm 6.2 has no programmatic-launch attribute, so fusion or persistent-kernel prefetch is the only route (`intake-3513`, `intake-3567`).",
          "acceptance": "A microbench JSON reports the per-boundary cost in us with n on the MI210, and the box closes at the first gate if that cost is below 1 us; otherwise it names the fused/prefetch prototype result against the current chain."
        }
      ]
    },
    "D5-W1A-05": {
      "required_outcome": "Census: with Qwen4 MTP d3 and sampling temp 1.0 / top-k 20 / top-p 0.95 on MI210, record from one rocprofv3 trace whether verify-step top-k runs as the vocab-split two-pass kernel (k_top_k_fast_p1/p2, ggml-cuda/top-k.cu:235-278 @ 23309c0d1, grid nb x nrows) or as one block per row (k_top_k_radix, :73-144), and whether top-p/backend sampling is on (common/sampling.cpp:414-429 turns backend_sampling off for grammar/reasoning budget/rng_poskey). If one-block-per-row is hit, route verify to the split kernel.",
      "review_status": "closed-with-basis",
      "review_basis": "decline: premise overturned — served verify sampling runs on the CPU in llama-server v11, so a GPU top-k census has nothing to count; the CPU sampler timing replaces it",
      "task_refs": []
    },
    "D5-W1A-06": {
      "required_outcome": "Cite batch-invariant RL (0/682,536 mismatches, 79.4-92.7% throughput) as the throughput cost of determinism; no RL rollout on this host.",
      "review_status": "closed-with-basis",
      "review_basis": "Recorded as the verified basis for the note-12 answer; the operational work is carried by P1. Knowledge-only.",
      "task_refs": []
    },
    "D5-W1A-07": {
      "required_outcome": "Forward-port llama.cpp PR #33702 (merge a105b192467c; reshape the MTP eh_proj input to 2D) as one commit onto the llama.cpp-experimental Qwen4 branch. Gates: test-llama-archs -a qwen4exp (CPU) + test-backend-ops; identical greedy text MTP on/off; then MI210 and CPU 24T pp2048/pp8192 with MTP on vs off (expect the MTP prefill overhead to shrink; decode unchanged).",
      "review_status": "preserved",
      "review_basis": "Main review: QWEN4-MTP-EHPROJ-PR33702-PORT-1 at handoffs/active/model-evaluation-queue.md carries this row's operational outcome with an explicit done-when and gate.",
      "task_refs": [
        {
          "owner": "handoffs/active/model-evaluation-queue.md",
          "task_id": "QWEN4-MTP-EHPROJ-PR33702-PORT-1",
          "task_text": "- [ ] **QWEN4-MTP-EHPROJ-PR33702-PORT-1** [non-inference] Forward-port llama.cpp PR #33702 (merge `a105b1924`; the MTP eh_proj input becomes one 2D matmul in `src/models/qwen4exp.cpp`, model-graph code only) as one commit onto the experimental Qwen4 branch, which v11, v12-unified and the S1 hip-fuse branch all lack (`intake-3520`).",
          "acceptance": "The commit is on the experimental Qwen4 branch, test-llama-archs for qwen4exp passes on CPU and the HIP build, greedy text with MTP on is identical before and after, and pp2048 with MTP on vs off is recorded on the MI210 and CPU 24T."
        }
      ]
    },
    "D5-W1B-01": {
      "required_outcome": "MI210 hand-off microbench (K1b/K1e equivalent): (a) llama.cpp HIP per-layer graph-split cost with a tiny per-layer CPU island (-ot norm weights=CPU) on a dense model, np=1, tg128; (b) a single-workgroup HIP spin kernel on hipHostMalloc fine-grained coherent memory vs a BAR-mapped device buffer, 8 KB payload round trip, n=2,000. Output: us per hand-off, p99. Gate: if (b) <= 10 us and (a) >= 100 us, file a design note that the C24 cpu-share collapse floor is scheduler hand-off, not CPU compute.",
      "review_status": "closed-with-basis",
      "review_basis": "Qwen3.6/Qwen4-35B-A3B already fit the MI210 at Q8_0 and DS41F has no resident low-bit base that fits; the GPU hand-off work is only worth building if the CPU-only KLD probe shows the correction recovers quality. Trigger: Reopen only if MOE-TOPR-CORRECTION-KLD-PROBE-1 reaches its stop-on-answer (r=3 KLD <= 0.4x r=0).",
      "task_refs": []
    },
    "D5-W1B-02": {
      "required_outcome": "Offline CPU-only gate for Q38FN before any MI210 build: build an IQ2_XXS-routed-expert + served-UD-IQ4_XS-rest hybrid GGUF, measure r=0 KLD vs the UD-IQ4_XS reference (A/A floor alongside), then emulate r=3 top-gate replacement via an eval callback (port of the source's moe-emulate). Proceed only if r=3 KLD is within a predeclared multiple of the A/A floor AND the projected MI210 decode (IQ2 resident, 31.9 GiB) beats the in-house 76.68 t/s moe-cache hybrid.",
      "review_status": "closed-with-basis",
      "review_basis": "Qwen3.6/Qwen4-35B-A3B already fit the MI210 at Q8_0 and DS41F has no resident low-bit base that fits; the GPU hand-off work is only worth building if the CPU-only KLD probe shows the correction recovers quality. Trigger: Reopen only if MOE-TOPR-CORRECTION-KLD-PROBE-1 reaches its stop-on-answer (r=3 KLD <= 0.4x r=0).",
      "task_refs": []
    },
    "D5-W1B-03": {
      "required_outcome": "Record: do not pursue IQ2-resident + CPU-corrected experts for Qwen3.6/Qwen4-35B-A3B (Q8_0 fits the MI210) or DS41F (IQ2 copy ~130 GiB > 64/128 GiB). The Qwen4 MI210 slowdown (0.467x vs Qwen3.6 at np=1 d1k) is the open all-HBM PLE ablation, which fits without any correction scheme.",
      "review_status": "closed-with-basis",
      "review_basis": "Architecture or capacity facts with no immediate EPYC consumer; D5-W1G-05 is already covered by the open QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1 all-HBM PLE ablation. Knowledge-only.",
      "task_refs": []
    },
    "D5-W1B-04": {
      "required_outcome": "Note for any MI210 IQ2-expert decode path: IQ2 matvec kernels copy a 2-8 KB grid into LDS per workgroup, which dominates on 512-input expert rows (source: IQ2_S down 55 us vs Q2_K 9 us on B580); check the HIP mmvq IQ2_XXS/IQ2_S path with the 256x8 expert shapes in test-backend-ops perf before choosing IQ2 over Q2_K.",
      "review_status": "closed-with-basis",
      "review_basis": "Settled answers or no-port findings; they inform P2/P4/P5 and need no separate work. Knowledge-only.",
      "task_refs": []
    },
    "D5-W1C-01": {
      "required_outcome": "Prototype an nth-independent CPU FA split-KV: chunk count fixed (e.g. 192 chunks, divisible by 24/48/96, or a fixed chunk length) and merged in chunk order, so boundaries depend on kv_active only (ops.cpp:14105 @ 32a68f0 today uses ceil(kv_active/nth)). Gate ladder: (1) logits md5 identical at 24T/48T/96T on Q38FN UD-IQ4_XS d32k np1 and MTP verify D4; (2) test-fa-rowexact passes; (3) tg within -1% of current split-KV per lane (ABBA n>=3).",
      "review_status": "preserved",
      "review_basis": "Main review: CPU-FA-SPLITKV-NTH-INVARIANT-1 at handoffs/active/cpu-decode-roofline-program.md carries this row's operational outcome with an explicit done-when and gate.",
      "task_refs": [
        {
          "owner": "handoffs/active/cpu-decode-roofline-program.md",
          "task_id": "CPU-FA-SPLITKV-NTH-INVARIANT-1",
          "task_text": "- [ ] **CPU-FA-SPLITKV-NTH-INVARIANT-1** [non-inference] If the determinism probe confirms nth-dependent bytes, prototype an nth-independent CPU flash-attention split-KV on an experimental branch: a fixed chunk count (for example 192, divisible by 24/48/96) or fixed chunk length merged in chunk order, replacing `ceil(kv_active/nth)` (`ops.cpp:14105 @ 32a68f0`), gated by identical logits md5 at 24T/48T/96T and decode within -1% of the current split-KV (`intake-3517`).",
          "acceptance": "On the experimental branch, logits md5 is identical at 24T/48T/96T on a d32k case and an MTP verify case, test-fa-rowexact passes, and tg is within -1% of the current split-KV per lane (ABBA n>=3), or the box closes with the probe's all-match verdict."
        }
      ]
    },
    "D5-W1C-02": {
      "required_outcome": "Add a unit test that pins bitwise equality of the Q8_0 x86 vec_dot variants that nth can select (nrc=1 AVX-512 VNNI path, nrc=2 2x2 path, tinyBLAS Q0 for n>=2) on random blocks, plus a mul_mat thread sweep (nth 1/24/48/96, FA split-KV off) asserting identical output bytes.",
      "review_status": "preserved",
      "review_basis": "Main review: CPU-LOGIT-HASH-DETERMINISM-PROBE-1 at handoffs/active/cpu-decode-roofline-program.md carries this row's operational outcome with an explicit done-when and gate.",
      "task_refs": [
        {
          "owner": "handoffs/active/cpu-decode-roofline-program.md",
          "task_id": "CPU-LOGIT-HASH-DETERMINISM-PROBE-1",
          "task_text": "- [ ] **CPU-LOGIT-HASH-DETERMINISM-PROBE-1** [inference] Build and run a full-logit hash determinism probe on an experimental CPU build (never the frozen v11 store), in the shape of Vosti's harness: >=20 seeded token-id prompts with kv below and at/above 512, greedy, sha256 of every float32 logits row compared across nth 24/48/96, two ubatch sizes, cold vs prefix-cache-warm and FA split-KV on/off, with witnesses or INVALID; log the top1-top2 margin at every mismatching step; plus a unit test pinning bitwise equality of the Q8_0 x86 vec_dot variants nth can select (`intake-3517`, `intake-3550`, `intake-3561`, `intake-3560`).",
          "acceptance": "A probe JSON reports matched/total row hashes per relation and nth with INVALID witnesses counted, top1-top2 margins at mismatches, and a verdict on whether split-KV makes bytes nth-dependent at kv>=512; the Q8_0 vec_dot variant test passes or names the diverging variant."
        }
      ]
    },
    "D5-W1C-03": {
      "required_outcome": "Do not port the A5 one-rounding-per-block Q8_0/Q4 dot to ggml-cpu: accuracy-only (author 12-20% lower mean error vs f64), no decode speed on a BW-bound path, and it changes every logit, forcing a re-baseline of all bit-exact receipts.",
      "review_status": "closed-with-basis",
      "review_basis": "Settled answers or no-port findings; they inform P2/P4/P5 and need no separate work. Knowledge-only.",
      "task_refs": []
    },
    "D5-W1C-04": {
      "required_outcome": "No port. Record that ea7512b's lever (keep K+1<=4 MTP verify on split-KV decode attention at >=512 ctx) is already covered by HIP vec FA parallel_blocks + combine on MI210 and by CPU split-KV for verify rows (GGML_CPU_FA_SPLIT_KV_MAX_N).",
      "review_status": "closed-with-basis",
      "review_basis": "Settled answers or no-port findings; they inform P2/P4/P5 and need no separate work. Knowledge-only.",
      "task_refs": []
    },
    "D5-W1C-05": {
      "required_outcome": "Watch the announced follow-up VNNI PR (author's fork claims 1.5-2.6x prompt on Zen 4/SPR) for its block-sum VNNI kernel; re-read only if it reports prompt throughput above llama.cpp on the same host.",
      "review_status": "closed-with-basis",
      "review_basis": "Each row is conditional on a measurement in P5 or an external release; ROCm 6.2 headers expose no programmatic launch attribute today. Trigger: Reopen per row: the CPU verify-sampler timing is >=3% of step; a persistent kernel is proposed (microbench cooperative launch first); the MI210 stack leaves ROCm 6.2 (grep the header for a programmatic launch attribute and trigger); an AMDGCN bitwise or symbolic checker releases code; the llm.asm VNNI PR reports a prefill gain.",
      "task_refs": []
    },
    "D5-W1D-01": {
      "required_outcome": "Answer note-12: record in-house adapter build cost as ~93 B300-hours wall-GPU per adapter (200 steps x 7 min x 4 GPUs) on hardware (B300, FP8-class) not in this host, and token cost as a 0.2-1.8M/step range, not the 1.1-1.8M point estimate; recommend adopt-published-adapter + BF16 merge path over in-house training.",
      "review_status": "closed-with-basis",
      "review_basis": "Recorded as the verified basis for the note-12 answer; the operational work is carried by P1. Knowledge-only.",
      "task_refs": []
    },
    "D5-W1D-02": {
      "required_outcome": "Verify the Inkling-2-Mini-codex-adapted-GGUF Q8_0 file size (card says ~28 GB vs ~290 GB expected for 276B) via HF file listing before any download or planning.",
      "review_status": "preserved",
      "review_basis": "Main review: HARNESS-ADAPTER-ADOPT-ARTIFACT-AUDIT-1 at handoffs/active/harness-program.md carries this row's operational outcome with an explicit done-when and gate.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "HARNESS-ADAPTER-ADOPT-ARTIFACT-AUDIT-1",
          "task_text": "- [ ] **HARNESS-ADAPTER-ADOPT-ARTIFACT-AUDIT-1** [non-inference] Audit the published harness-adapter artifacts before any adopt decision: from the HF file listings record size, sha256, base model and LoRA config for the Inkling-2-Mini pi/Hermes/Codex `-GGUF` repos (merged Q8_0 + F16 LoRA; resolve the codex card's ~28 GB Q8_0 claim, which is implausible for the base model) and for the Qwen4 `harness-hub/harness-adapters-checkpoints` bucket, and emit an adopt-candidate table for `HARNESS-ADAPTER-MERGE-EVAL-1` (`intake-3521`, `intake-3522`, `intake-3523`, `intake-3542`).",
          "acceptance": "A JSON table lists every published adapter artifact with size, sha256, base model id, LoRA rank/targets and a go/no-go for the offline merge path, and the codex GGUF Q8_0 size is resolved from the HF file listing."
        }
      ]
    },
    "D5-W1D-03": {
      "required_outcome": "Re-poll the Qwen4 harness-adapter live api/state when adapter checkpoints or evals appear; treat the inline thread's eval and progress claims (intake-3535) as unverified author claims until then.",
      "review_status": "closed-with-basis",
      "review_basis": "Every row depends on an external release or on the pilot result; nothing useful can run before either. Trigger: Reopen when harness-hub publishes Qwen4 adapter checkpoints with evals (then extend the merge-eval path), or when HARNESS-ADAPTER-LOCAL-PILOT-1 passes its go rule (then build the file-based adapter-sync shim or an Atropos-style loop), or when a full-weight RL run is proposed.",
      "task_refs": []
    },
    "D5-W1E-01": {
      "required_outcome": "Run an 8-rollout x ~10-group SMOKE of the in-house loop first (rollout on llama.cpp Q8_0 + F16 LoRA, rescoring on MI210 PyTorch) and measure: seconds per group (collection vs optimization), completion tokens/group, and per-turn /logprob_llama - logprob_torch/ drift against intake-3525's 0.2-nat rule, before committing the 50-group run.",
      "review_status": "preserved",
      "review_basis": "Main review: HARNESS-ADAPTER-PILOT-PREFLIGHT-1 at handoffs/active/harness-program.md carries this row's operational outcome with an explicit done-when and gate.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "HARNESS-ADAPTER-PILOT-PREFLIGHT-1",
          "task_text": "- [ ] **HARNESS-ADAPTER-PILOT-PREFLIGHT-1** [inference] Preflight the local harness-adapter pilot on our stack before any RL step: (a) a <=2B model (LFM3-1.7B class) loads on an experimental llama.cpp CPU build and in an isolated ROCm PyTorch + PEFT venv on the MI210 (no FP8); (b) llama-server returns exact token ids and per-token logprobs (`n_probs`, `return_tokens`, `post_sampling_probs`) written in TrainingTrace shape (prompt/completion token ids, per-token logprobs, loss mask); (c) measure the llama.cpp-CPU vs MI210-PyTorch rescoring logprob drift with the same LoRA on >=20 fixed prompts; (d) time the per-update adapter delivery path (llama-server restart with a `convert_lora_to_gguf.py` LoRA, or offline merge), since llama-server has no load-by-path endpoint (`intake-3568`, `intake-3551`, `intake-3564`, `intake-3525`).",
          "acceptance": "A preflight JSON records load success on both devices, a TrainingTrace sample with token ids and logprobs, the per-token |dlogp| drift distribution (mean, p99, max) on >=20 fixed prompts with a complete denominator, and the measured seconds per adapter update for the chosen delivery path."
        }
      ]
    },
    "D5-W1E-02": {
      "required_outcome": "Define the held-out readout as 150 tasks (not 100) with paired seeds, bootstrap CI over task sources, and a pre-registered rule: go only if the paired CI LOWER bound >= +5 pp and point >= +10 pp; if the admissible-task pool cannot supply 150 held-out + 30 train, record the shortfall and expected CI half-width (~+/-8 pp at n=100 from intake-3524's +/-6.7 at n=150).",
      "review_status": "preserved",
      "review_basis": "Main review: HARNESS-ADAPTER-LOCAL-PILOT-1 at handoffs/active/harness-program.md carries this row's operational outcome with an explicit done-when and gate.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "HARNESS-ADAPTER-LOCAL-PILOT-1",
          "task_text": "- [ ] **HARNESS-ADAPTER-LOCAL-PILOT-1** [inference] Run the local harness-adapter pilot as a synchronous GRPO loop (not TRL AsyncGRPO, which is vLLM-only): <=2B model on the orchestrator harness, 30 admissible training tasks screened to drop base pass-rate 0 or 1, groups of 8, temperature-only sampling, LoRA r=32, rollouts on EPYC llama.cpp and trainer-side rescoring on the MI210, per-rollout logging of task/success/completion tokens/wall time; read out on a 150-task paired held-out set with a bootstrap CI and project a Qwen4 own-harness 120-step run at the measured agentic-depth throughput (`intake-3524`, `intake-3525`, `intake-3528`, `intake-3553`, `intake-3563`).",
          "acceptance": "A pilot JSON records the paired held-out pass@1 with 95% CI, tokens and tool calls per commonly solved task, the complete denominator, measured seconds per step, and the projected Qwen4 120-step wall time, with the go/no-go computed by the predeclared rule chosen at plan approval."
        }
      ]
    },
    "D5-W1E-03": {
      "required_outcome": "Preflight the stack pieces the pilot needs that are not evidenced here: (a) LFM3 arch support in the frozen-production-adjacent experimental llama.cpp, (b) a ROCm PyTorch + PEFT env on MI210 with LFM3 conv-layer fallback (HF run needed a patched causal_conv1d), (c) per-token logprob + exact token-id capture from llama-server.",
      "review_status": "preserved",
      "review_basis": "Main review: HARNESS-ADAPTER-PILOT-PREFLIGHT-1 at handoffs/active/harness-program.md carries this row's operational outcome with an explicit done-when and gate.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "HARNESS-ADAPTER-PILOT-PREFLIGHT-1",
          "task_text": "- [ ] **HARNESS-ADAPTER-PILOT-PREFLIGHT-1** [inference] Preflight the local harness-adapter pilot on our stack before any RL step: (a) a <=2B model (LFM3-1.7B class) loads on an experimental llama.cpp CPU build and in an isolated ROCm PyTorch + PEFT venv on the MI210 (no FP8); (b) llama-server returns exact token ids and per-token logprobs (`n_probs`, `return_tokens`, `post_sampling_probs`) written in TrainingTrace shape (prompt/completion token ids, per-token logprobs, loss mask); (c) measure the llama.cpp-CPU vs MI210-PyTorch rescoring logprob drift with the same LoRA on >=20 fixed prompts; (d) time the per-update adapter delivery path (llama-server restart with a `convert_lora_to_gguf.py` LoRA, or offline merge), since llama-server has no load-by-path endpoint (`intake-3568`, `intake-3551`, `intake-3564`, `intake-3525`).",
          "acceptance": "A preflight JSON records load success on both devices, a TrainingTrace sample with token ids and logprobs, the per-token |dlogp| drift distribution (mean, p99, max) on >=20 fixed prompts with a complete denominator, and the measured seconds per adapter update for the chosen delivery path."
        }
      ]
    },
    "D5-W1E-04": {
      "required_outcome": "Adopt intake-3539's TITO capture contract (exact prompt/completion token IDs + per-token logprobs + loss mask) as the schema for the in-house llama.cpp rollout recorder.",
      "review_status": "preserved",
      "review_basis": "Main review: HARNESS-ADAPTER-PILOT-PREFLIGHT-1 at handoffs/active/harness-program.md carries this row's operational outcome with an explicit done-when and gate.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "HARNESS-ADAPTER-PILOT-PREFLIGHT-1",
          "task_text": "- [ ] **HARNESS-ADAPTER-PILOT-PREFLIGHT-1** [inference] Preflight the local harness-adapter pilot on our stack before any RL step: (a) a <=2B model (LFM3-1.7B class) loads on an experimental llama.cpp CPU build and in an isolated ROCm PyTorch + PEFT venv on the MI210 (no FP8); (b) llama-server returns exact token ids and per-token logprobs (`n_probs`, `return_tokens`, `post_sampling_probs`) written in TrainingTrace shape (prompt/completion token ids, per-token logprobs, loss mask); (c) measure the llama.cpp-CPU vs MI210-PyTorch rescoring logprob drift with the same LoRA on >=20 fixed prompts; (d) time the per-update adapter delivery path (llama-server restart with a `convert_lora_to_gguf.py` LoRA, or offline merge), since llama-server has no load-by-path endpoint (`intake-3568`, `intake-3551`, `intake-3564`, `intake-3525`).",
          "acceptance": "A preflight JSON records load success on both devices, a TrainingTrace sample with token ids and logprobs, the per-token |dlogp| drift distribution (mean, p99, max) on >=20 fixed prompts with a complete denominator, and the measured seconds per adapter update for the chosen delivery path."
        }
      ]
    },
    "D5-W1E-05": {
      "required_outcome": "Do not pursue bitwise rollout/trainer matching for the pilot; log the drift distribution (mean/max /dlogp/ per turn) as a measured number instead and revisit only if drift exceeds the 0.2-nat replay rule on >50% of turns.",
      "review_status": "closed-with-basis",
      "review_basis": "Recorded as the verified basis for the note-12 answer; the operational work is carried by P1. Knowledge-only.",
      "task_refs": []
    },
    "D5-W1F-01": {
      "required_outcome": "Offline probe: replay NoteTaker's suffix-return advantage (rl/advantage.py logic, ~30 lines) on existing orchestrator episodic logs (strategy_store / raw-log) to test whether 'later-task payoff' credit differs from next-task credit on our data; CPU only, no training.",
      "review_status": "closed-with-basis",
      "review_basis": "NoteTaker's gains need a trained per-benchmark notebook model; only the advantage logic is reusable, and no memory consumer currently assigns credit across tasks. Trigger: Reopen when memory-program starts a MemRL credit-assignment design over episodic logs (then replay NoteTaker's suffix-return advantage offline on existing logs).",
      "task_refs": []
    },
    "D5-W1F-02": {
      "required_outcome": "Do not schedule an SFT+RL notebook-writer run; record 70 h x 8 H200/benchmark as the cost anchor.",
      "review_status": "closed-with-basis",
      "review_basis": "Architecture or capacity facts with no immediate EPYC consumer; D5-W1G-05 is already covered by the open QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1 all-HBM PLE ablation. Knowledge-only.",
      "task_refs": []
    },
    "D5-W1F-03": {
      "required_outcome": "If D5-W1F-01 proceeds, clone read-only and port rl/advantage.py + tests/test_notetaker.py advantage cases; do not run the Slime stack.",
      "review_status": "closed-with-basis",
      "review_basis": "NoteTaker's gains need a trained per-benchmark notebook model; only the advantage logic is reusable, and no memory consumer currently assigns credit across tasks. Trigger: Reopen when memory-program starts a MemRL credit-assignment design over episodic logs (then replay NoteTaker's suffix-return advantage offline on existing logs).",
      "task_refs": []
    },
    "D5-W1F-04": {
      "required_outcome": "Smallest probe: take an existing EV/AutoPilot best-of-N pool with deterministic pass/fail labels, compute (a) public-filter-only choice, (b) per-generator pass-rate prior, (c) perfect-chooser headroom; only if headroom >= ~5 pp run the local-judge arm on a quarter lane. Report gain next to headroom.",
      "review_status": "closed-with-basis",
      "review_basis": "The verified gain holds only on public-pass subsets and the paper's own prospective joint test failed; no current EPYC selection path uses an LLM judge over unfiltered pools. Trigger: Reopen when an EV lane or AutoPilot selection adopts an LLM judge over candidate pools (then run the public-filter vs judge headroom probe on an existing best-of-N pool).",
      "task_refs": []
    },
    "D5-W1F-05": {
      "required_outcome": "Add per-rollout (task, success, completion tokens, wall time, truncation) logging to the first 30x8 LFM3 pilot pass; run offline replay of uniform vs 2-wave token-priced allocation and report zero-gradient-group share and failed/success length ratio. Adopt a live allocator only if >=30% of groups are degenerate AND failure/success wall-clock ratio >=2.",
      "review_status": "preserved",
      "review_basis": "Main review: HARNESS-ADAPTER-LOCAL-PILOT-1 at handoffs/active/harness-program.md carries this row's operational outcome with an explicit done-when and gate.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "HARNESS-ADAPTER-LOCAL-PILOT-1",
          "task_text": "- [ ] **HARNESS-ADAPTER-LOCAL-PILOT-1** [inference] Run the local harness-adapter pilot as a synchronous GRPO loop (not TRL AsyncGRPO, which is vLLM-only): <=2B model on the orchestrator harness, 30 admissible training tasks screened to drop base pass-rate 0 or 1, groups of 8, temperature-only sampling, LoRA r=32, rollouts on EPYC llama.cpp and trainer-side rescoring on the MI210, per-rollout logging of task/success/completion tokens/wall time; read out on a 150-task paired held-out set with a bootstrap CI and project a Qwen4 own-harness 120-step run at the measured agentic-depth throughput (`intake-3524`, `intake-3525`, `intake-3528`, `intake-3553`, `intake-3563`).",
          "acceptance": "A pilot JSON records the paired held-out pass@1 with 95% CI, tokens and tool calls per commonly solved task, the complete denominator, measured seconds per step, and the projected Qwen4 120-step wall time, with the go/no-go computed by the predeclared rule chosen at plan approval."
        }
      ]
    },
    "D5-W1G-01": {
      "required_outcome": "Run the offline top-r correction KLD probe (CPU only, no MI210 grant): Qwen3.6-35B-A3B base arm = IQ2_XXS/Q2_K expert copy, high arm = Q4_K_M (README reference) and Q8_0; masked double mul_mat_id so the router's top-r (r=0,1,2,3, plus a RapidMoE-style score-threshold arm) take the high copy; KLD on 10,240 tok wiki.test.raw with the A/A floor; stop-on-answer if r=3 KLD <= 0.4x the r=0 KLD (README ratio is 0.020/0.064=0.31), stop-on-futility at the 5,120-token look if r=3 gives <25% relative KLD reduction.",
      "review_status": "preserved",
      "review_basis": "Main review: MOE-TOPR-CORRECTION-KLD-PROBE-1 at handoffs/active/cpu-decode-roofline-program.md carries this row's operational outcome with an explicit done-when and gate.",
      "task_refs": [
        {
          "owner": "handoffs/active/cpu-decode-roofline-program.md",
          "task_id": "MOE-TOPR-CORRECTION-KLD-PROBE-1",
          "task_text": "- [ ] **MOE-TOPR-CORRECTION-KLD-PROBE-1** [inference] Run the offline CPU-only top-r expert-correction KLD probe on Qwen3.6-35B-A3B (no MI210 grant): base arm = a Q2-class routed-expert copy, high arm = Q4_K_M and Q8_0, masked so the router's top-r experts (r=0,1,2,3, plus a score-threshold arm) take the high copy; KLD on a fixed 10,240-token corpus against the A/A floor (`intake-3515`, `intake-3543`).",
          "acceptance": "A KLD JSON reports r=0..3 and the threshold arm against the A/A floor with a stop-on-answer if r=3 KLD <= 0.4x the r=0 KLD and a stop-on-futility at the 5,120-token look if r=3 gives under 25% relative reduction."
        }
      ]
    },
    "D5-W1G-02": {
      "required_outcome": "Only if D5-W1G-01 passes: gfx90a microbench of one per-layer GPU<->CPU activation round trip (pinned buffer + flag, hipLaunchHostFunc vs polling) with two samples during load; need <= ~50 us/layer to keep sync under ~20% of decode as in RapidMoE Sec 4.2.",
      "review_status": "closed-with-basis",
      "review_basis": "Qwen3.6/Qwen4-35B-A3B already fit the MI210 at Q8_0 and DS41F has no resident low-bit base that fits; the GPU hand-off work is only worth building if the CPU-only KLD probe shows the correction recovers quality. Trigger: Reopen only if MOE-TOPR-CORRECTION-KLD-PROBE-1 reaches its stop-on-answer (r=3 KLD <= 0.4x r=0).",
      "task_refs": []
    },
    "D5-W1G-03": {
      "required_outcome": "Record in the DS41 evaluation that no resident-base residual scheme fits a 64 GB MI210 for DS41 (~214 GB at 1.75 bpw, ~252 GB at 2.06 bpw, derived from the 519 GB MXFP4 file) and that the measured pure-CPU 96T np=1 20.65 tok/s outranks the hybrid arms already run; keep DS41-W-57 scoped to attention/shared/MTP offload.",
      "review_status": "closed-with-basis",
      "review_basis": "Architecture or capacity facts with no immediate EPYC consumer; D5-W1G-05 is already covered by the open QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1 all-HBM PLE ablation. Knowledge-only.",
      "task_refs": []
    },
    "D5-W1G-04": {
      "required_outcome": "Keep low-rank HBM-resident compensators (rank 16-32, ~1-3% of expert bytes) as the alternative arm in D5-W1G-01 only if the CPU-recompute arm fails the sync gate.",
      "review_status": "closed-with-basis",
      "review_basis": "Architecture or capacity facts with no immediate EPYC consumer; D5-W1G-05 is already covered by the open QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1 all-HBM PLE ablation. Knowledge-only.",
      "task_refs": []
    },
    "D5-W1G-05": {
      "required_outcome": "Close the Qwen4-35B-A3B '>64 GB' question: finish the already-open all-HBM PLE ablation in QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1 (PLE IQ4_NL 11.52 GB on HBM on top of 37.09 GiB peak fits 64 GB) instead of any offload mechanism; the 0.467x np=1 d1k slowdown is host-mmapped PLE sync, not expert bandwidth.",
      "review_status": "closed-with-basis",
      "review_basis": "Architecture or capacity facts with no immediate EPYC consumer; D5-W1G-05 is already covered by the open QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1 all-HBM PLE ablation. Knowledge-only.",
      "task_refs": []
    },
    "D5-W1H-01": {
      "required_outcome": "After EA-POOL-SCREEN files its verdict: if it says 'scoring' (pooled/ChunkEA arms beat random-span), add one arm = a write-time learned router probe for the 16 global layers of Qwen3.8-27B: per (layer, KV group) logistic W_R on the layer input x_t, trained offline on the frozen model with Ark's sampled-query objective turned into a keep label (key's share of attention mass from /Q/=10 sampled later queries, captured with the dense-teacher sampler in scripts/lsa/lsa_pca_capture.py), scored on the same AM-PORT-2B 60 items at keep 0.8/0.5 versus EA. If the verdict is 'mechanics', do not build it: a router without Ark's fold cannot fix eviction; the fold's training-free analog is AM's beta/value refit (AM-PORT-4).",
      "review_status": "closed-with-basis",
      "review_basis": "Ark is trained from scratch with no conversion experiment and its repo is empty; head-ablation priors only matter once the existing Expected Attention screen says scoring helps. Trigger: Reopen when EA-POOL-SCREEN files a 'scoring' verdict (then one learned or head-ablation prior arm), or when goombalab/ark publishes kernel code (then read the decode kernels once).",
      "task_refs": []
    },
    "D5-W1H-02": {
      "required_outcome": "When goombalab/ark publishes code, read the packed-attention decode kernel and the log-space linear prefill/decode kernels and record (a) whether intra-chunk scores run as max-shifted matmuls (MFMA-portable on gfx90a) or per-element logsumexp, and (b) the ragged per-group work partition; no port before that.",
      "review_status": "closed-with-basis",
      "review_basis": "Ark is trained from scratch with no conversion experiment and its repo is empty; head-ablation priors only matter once the existing Expected Attention screen says scoring helps. Trigger: Reopen when EA-POOL-SCREEN files a 'scoring' verdict (then one learned or head-ablation prior arm), or when goombalab/ark publishes kernel code (then read the decode kernels once).",
      "task_refs": []
    },
    "D5-W1H-03": {
      "required_outcome": "Record Raven as architecture knowledge only (RSM routing/forgetting decomposition; NIAH-3 collapse at 32K as the fixed-state limit that justifies Ark's KV cache). No build, no run.",
      "review_status": "closed-with-basis",
      "review_basis": "Architecture or capacity facts with no immediate EPYC consumer; D5-W1G-05 is already covered by the open QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1 all-HBM PLE ablation. Knowledge-only.",
      "task_refs": []
    },
    "D5-W1H-04": {
      "required_outcome": "Record Hybrid-Recast (intake-3529, PDF-only, stays stage1-unverified) as knowledge only: no local conversion, and cite none of its figures or mechanisms until a verifiable read exists.",
      "review_status": "closed-with-basis",
      "review_basis": "Architecture or capacity facts with no immediate EPYC consumer; D5-W1G-05 is already covered by the open QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1 all-HBM PLE ablation. Knowledge-only.",
      "task_refs": []
    },
    "D5-W1I-01": {
      "required_outcome": "Extend AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1 case list with TensorLean's upstream bug triggers: ne>=2^31 offset-overflow shapes, split-KV num_splits==1 + NaN-poisoned outputs, zero-length (seqlen_q/k==0, empty page table, head_dim==0), all -inf leading block rows, varlen with seqused only.",
      "review_status": "preserved",
      "review_basis": "Main review: AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1 at handoffs/active/autokernel-akx-program.md carries this row's operational outcome with an explicit done-when and gate.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1",
          "task_text": "- [ ] **AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1** [non-inference] Extend the AK keep gate around `AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1` (L49) with: a numeric-class column per touched HIP op leg (INT-EXACT bit-exact vs CPU; FMA-CHAIN bit-exact only vs matched-order reference; FTZ-MULADD for gfx90a f16/bf16 MFMA, bit-exact vs a pinned GPU config plus a flush-aware CPU envelope, per `intake-3570`/`intake-3572`); TensorLean trigger shapes (2^31 offsets, num_splits==1 with NaN-poisoned outputs, zero-length, leading -inf rows, seqused-only varlen); Racer canaries (poison-fill, red zones, boundary values, an eps mutation the tolerance must reject); a cross-config reduction-order canary with every product and C value >=2^-126 including the bf16 vs bf16_1k switch; a Dirigo-style output-location canary; and an offline count of dequantized values below 2^-14 for `AKX-ALL-31.QDEC` (`intake-3518`, `intake-3554`, `intake-3559`, `intake-3562`).",
          "acceptance": "The keep-gate report carries a numeric class for every touched op leg, every new canary catches its seeded fault, current champions show zero false positives within the stated runtime budget, and the QDEC sub-2^-14 count is recorded per served quant type."
        }
      ]
    },
    "D5-W1I-02": {
      "required_outcome": "Add a bounded CPU probe row: Dasheng-0.6B + Qwen3-8B L-3 states + closed-form ridge on AudioCaps (1,200 fit / 100 test, 100-way R@5, shuffled control, 3 seeds), pass bar R@5 >= 40% and shuffled <= 8%; stop-on-futility if R@5 < 15% after seed 1.",
      "review_status": "closed-with-basis",
      "review_basis": "The verified result is 100-way latent retrieval with n=100 and one seed, not generation; INF-79 Phase 0 has not started build work. Trigger: Reopen when the multimodal-pipeline track schedules an audio-understanding probe for a text-only local model (then the CPU ridge R@5 probe with 3 seeds and a shuffled control).",
      "task_refs": []
    },
    "D5-W2A-01": {
      "required_outcome": "Amend D5-W1A-01 (dashboard chain_timeline strip): draw our own two-lane before/after strip in Figure 3's visual grammar (kernel bars, ghost outline for removed dispatches, 'saved' bracket) but (1) no 'launch gap' and no 'setup before wait' fills, (2) x-axis in measured us from a rocprofv3 kernel_trace window with n, (3) bracket labeled with measured saved_us and n, (4) do not copy vLLM's JS constants (abstract, internally inconsistent units). The gfx90a 'replacement for PDL' shown is (a) fusion (N bars collapse to 1) and persistent-kernel prefetch only as a shorter dur; not (b) a launch attribute.",
      "review_status": "preserved",
      "review_basis": "Main review: AMD-AI-LAB-CHAIN-TIMELINE-1 at handoffs/active/engineering-hygiene-backlog.md carries this row's operational outcome with an explicit done-when and gate.",
      "task_refs": [
        {
          "owner": "handoffs/active/engineering-hygiene-backlog.md",
          "task_id": "AMD-AI-LAB-CHAIN-TIMELINE-1",
          "task_text": "- [ ] **AMD-AI-LAB-CHAIN-TIMELINE-1** [non-inference] Add an optional `levers[].chain_timeline` (schema `amd-ai-lab.chain_timeline.v1`: unit us, window decode_token or moe_block, before/after commit, launches, span_us, kernels with start_us and dur_us, saved_us, n_windows) to `data/serving_scoreboard.json` and render it in `app.js` as a static two-lane SVG strip in Figure 3's visual form only: measured durations with n and the saved bracket, NO launch-gap or prologue bars (not observable on gfx90a), seeded from preserved traces (`intake-3513`, `intake-3547`).",
          "acceptance": "At least one lever row (Wave 5 Ink2) renders a before/after strip whose saved_us equals the row's measured GPU-ms delta from its preserved trace pair, the export round-trips through export_amd_ai_lab.py, and no strip contains gap or prologue segments."
        }
      ]
    },
    "D5-W2A-02": {
      "required_outcome": "Correct D5-W1A-05's premise and replace its census with a timing: on llama-server @ v11 the target verify sampler runs on the CPU (server-context.cpp:2876-2877 @ 32a68f07a); only the draft top-k(10) is backend-offloaded (speculative.cpp:907-912, common.h:339). Fold into SPEC-GRAM.1 part (1) (speculative-decoding.md:115 @ d6f22d3): time the full CPU sampler step at verify batch n_max+1 (vocab 248320, T 1.0, top-k 20, top-p 0.95) on Qwen3.8-27B+DFlash2 np1 (MI210) and Qwen3.6-35B-A3B MTP (CPU 24T), plus logits D2H bytes and us per step from an existing rocprofv3 trace. Stop rule: sampler + D2H < 1% of step -> close knowledge_only.",
      "review_status": "preserved",
      "review_basis": "Main review: SPEC-VERIFY-CPU-SAMPLER-TIMING-1 at handoffs/active/speculative-decoding.md carries this row's operational outcome with an explicit done-when and gate.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "SPEC-VERIFY-CPU-SAMPLER-TIMING-1",
          "task_text": "- [ ] **SPEC-VERIFY-CPU-SAMPLER-TIMING-1** [inference] Time the served verify sampler, which runs on the CPU in llama-server v11 (`server-context.cpp:2877`; only the draft top-k(10) is offloaded, `speculative.cpp:905-912 @ 32a68f07a`): full CPU sampler step at verify batch n_max+1 (T 1.0, top-k 20, top-p 0.95) on Qwen3.8-27B+DFlash2 np1 (MI210) and Qwen3.6-35B-A3B MTP (CPU 24T), plus logits device-to-host bytes and us per step from an existing trace; fold the result into `SPEC-GRAM.1` part (1) (`intake-3548`).",
          "acceptance": "A timing JSON reports sampler us and logits D2H us per verify step as a percentage of step time for both configurations with n stated, and closes as knowledge-only if the total is below 1% of the step."
        }
      ]
    },
    "D5-W2A-03": {
      "required_outcome": "Conditional on D5-W2A-02 >= 3% of step: port the hierarchical-maxima exact top-k/top-p (levels max-16/max-256, 512-bin histogram tier pick, 64-bit (ordered logit, index) keys, top-p mass from FP32 block sums + FP64 merge) as a ggml HIP backend sampler that emits compact (id, logit) lists for verify rows, and lift the server-context.cpp:2876 'multiple samples per batch' TODO. Launch plainly, one WG per CU (104 on MI210), never cooperatively. Gate: bit-exact kept sets vs CPU sampler on captured verify rows, PIT/KS gate (SPEC-PIT.1), then step-ms A/B.",
      "review_status": "closed-with-basis",
      "review_basis": "Each row is conditional on a measurement in P5 or an external release; ROCm 6.2 headers expose no programmatic launch attribute today. Trigger: Reopen per row: the CPU verify-sampler timing is >=3% of step; a persistent kernel is proposed (microbench cooperative launch first); the MI210 stack leaves ROCm 6.2 (grep the header for a programmatic launch attribute and trigger); an AMDGCN bitwise or symbolic checker releases code; the llm.asm VNNI PR reports a prefill gain.",
      "task_refs": []
    },
    "D5-W2A-04": {
      "required_outcome": "Record the answer to 'what replaces PDL on gfx90a': (a) fusion / persistent kernel with in-kernel prefetch before a barrier - the D5-W1A-04 route is the only one. (b) a HIP launch attribute: none documented; hipExtAnyOrderLaunch only drops ordering, has no wait/signal, and is noted unsupported on GFX9xx. (c) nothing: no. Keep ggml's PDL wrappers CUDA-only (common.cuh:119-134 @ 32a68f07a) and do not budget any launch-flag experiment.",
      "review_status": "closed-with-basis",
      "review_basis": "Settled answers or no-port findings; they inform P2/P4/P5 and need no separate work. Knowledge-only.",
      "task_refs": []
    },
    "D5-W2A-05": {
      "required_outcome": "Record a persistent-kernel launch rule: vLLM measured that on ROCm a cooperative launch goes to a separate device queue and slowed every kernel of the following HIP-graph replays (+15.6% ITL at c1, ~20 us per call, MI355X), so it launches grid-barrier kernels plainly with one program per CU. Apply to any gfx90a persistent/grid-barrier kernel (Wave 14B-Fix style) and to the dormant cooperative backend-sampling softmax (softmax.cu:637-651 -> hipLaunchCooperativeKernel @ 32a68f07a). Before any use of hipLaunchCooperativeKernel on MI210, run a 2-arm microbenchmark (cooperative vs plain launch of the same kernel inside a replayed HIP graph, n>=20 replays) to see whether gfx90a shows the same queue penalty.",
      "review_status": "closed-with-basis",
      "review_basis": "Each row is conditional on a measurement in P5 or an external release; ROCm 6.2 headers expose no programmatic launch attribute today. Trigger: Reopen per row: the CPU verify-sampler timing is >=3% of step; a persistent kernel is proposed (microbench cooperative launch first); the MI210 stack leaves ROCm 6.2 (grep the header for a programmatic launch attribute and trigger); an AMDGCN bitwise or symbolic checker releases code; the llm.asm VNNI PR reports a prefill gain.",
      "task_refs": []
    },
    "D5-W2B-01": {
      "required_outcome": "CPU determinism receipt probe in Vosti Table-1 style on an experimental CPU build (never the frozen v11 store): same prompts (n>=20, kv>=512 and <512), greedy full-logit hash compared across nth in {24,48,96}, batch/ubatch sizes, and cold vs prefix-cache-warm; count bitwise-matched pairs / total, with FA split-KV on and off. Stop on first mismatch pair family (confirms) or on all-match at kv>=512 (overturns the code-reading finding).",
      "review_status": "preserved",
      "review_basis": "Main review: CPU-LOGIT-HASH-DETERMINISM-PROBE-1 at handoffs/active/cpu-decode-roofline-program.md carries this row's operational outcome with an explicit done-when and gate.",
      "task_refs": [
        {
          "owner": "handoffs/active/cpu-decode-roofline-program.md",
          "task_id": "CPU-LOGIT-HASH-DETERMINISM-PROBE-1",
          "task_text": "- [ ] **CPU-LOGIT-HASH-DETERMINISM-PROBE-1** [inference] Build and run a full-logit hash determinism probe on an experimental CPU build (never the frozen v11 store), in the shape of Vosti's harness: >=20 seeded token-id prompts with kv below and at/above 512, greedy, sha256 of every float32 logits row compared across nth 24/48/96, two ubatch sizes, cold vs prefix-cache-warm and FA split-KV on/off, with witnesses or INVALID; log the top1-top2 margin at every mismatching step; plus a unit test pinning bitwise equality of the Q8_0 x86 vec_dot variants nth can select (`intake-3517`, `intake-3550`, `intake-3561`, `intake-3560`).",
          "acceptance": "A probe JSON reports matched/total row hashes per relation and nth with INVALID witnesses counted, top1-top2 margins at mismatches, and a verdict on whether split-KV makes bytes nth-dependent at kv>=512; the Q8_0 vec_dot variant test passes or names the diverging variant."
        }
      ]
    },
    "D5-W2B-02": {
      "required_outcome": "Extend AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1 with Racer's four blind-spot canaries for fused-vs-unfused HIP/CPU kernels: (1) poison-fill (NaN / 0xFF pattern) output and scratch buffers before launch, (2) red-zone guard bands around output allocations checked after launch, (3) boundary-value inputs at threshold equality and -inf rows, (4) below-tolerance mutation: seeded eps-level formula fault (e.g. +eps vs -eps) that the tolerance must still reject, using a float64 reference, plus self-comparison of one kernel across launch configs (split count / tile).",
      "review_status": "preserved",
      "review_basis": "Main review: AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1 at handoffs/active/autokernel-akx-program.md carries this row's operational outcome with an explicit done-when and gate.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1",
          "task_text": "- [ ] **AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1** [non-inference] Extend the AK keep gate around `AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1` (L49) with: a numeric-class column per touched HIP op leg (INT-EXACT bit-exact vs CPU; FMA-CHAIN bit-exact only vs matched-order reference; FTZ-MULADD for gfx90a f16/bf16 MFMA, bit-exact vs a pinned GPU config plus a flush-aware CPU envelope, per `intake-3570`/`intake-3572`); TensorLean trigger shapes (2^31 offsets, num_splits==1 with NaN-poisoned outputs, zero-length, leading -inf rows, seqused-only varlen); Racer canaries (poison-fill, red zones, boundary values, an eps mutation the tolerance must reject); a cross-config reduction-order canary with every product and C value >=2^-126 including the bf16 vs bf16_1k switch; a Dirigo-style output-location canary; and an offline count of dequantized values below 2^-14 for `AKX-ALL-31.QDEC` (`intake-3518`, `intake-3554`, `intake-3559`, `intake-3562`).",
          "acceptance": "The keep-gate report carries a numeric class for every touched op leg, every new canary catches its seeded fault, current champions show zero false positives within the stated runtime budget, and the QDEC sub-2^-14 count is recorded per served quant type."
        }
      ]
    },
    "D5-W2B-03": {
      "required_outcome": "Monitor for an AMDGCN-capable symbolic or bitwise equivalence checker (ingest arXiv 2609.11356 and 2609.19611 first); do not build a PTX-to-GCN port of Racer.",
      "review_status": "closed-with-basis",
      "review_basis": "Each row is conditional on a measurement in P5 or an external release; ROCm 6.2 headers expose no programmatic launch attribute today. Trigger: Reopen per row: the CPU verify-sampler timing is >=3% of step; a persistent kernel is proposed (microbench cooperative launch first); the MI210 stack leaves ROCm 6.2 (grep the header for a programmatic launch attribute and trigger); an AMDGCN bitwise or symbolic checker releases code; the llm.asm VNNI PR reports a prefill gain.",
      "task_refs": []
    },
    "D5-W2C-01": {
      "required_outcome": "Record the pilot-trainer decision: AsyncGRPOTrainer is vLLM-contract-bound; for 1-GPU MI210 + CPU llama.cpp rollouts use a minimal synchronous GRPO loop with trainer-side rescoring (intake-3525 design) rather than adopting AsyncGRPO; keep AsyncGRPO as the reference for staleness/importance-ratio semantics.",
      "review_status": "closed-with-basis",
      "review_basis": "Recorded as the verified basis for the note-12 answer; the operational work is carried by P1. Knowledge-only.",
      "task_refs": []
    },
    "D5-W2C-02": {
      "required_outcome": "If AsyncGRPO is still wanted: preflight whether generate_one_turn(prompt_ids) override plus llama-server token-id/logprob capture and a LoRA reload path can satisfy the trainer processed-logprob check (cost estimate; do not run).",
      "review_status": "closed-with-basis",
      "review_basis": "Every row depends on an external release or on the pilot result; nothing useful can run before either. Trigger: Reopen when harness-hub publishes Qwen4 adapter checkpoints with evals (then extend the merge-eval path), or when HARNESS-ADAPTER-LOCAL-PILOT-1 passes its go rule (then build the file-based adapter-sync shim or an Atropos-style loop), or when a full-weight RL run is proposed.",
      "task_refs": []
    },
    "D5-W2C-03": {
      "required_outcome": "Do not build rollout-tree allocation into the 400-rollout pilot; revisit only if the pilot shows >50% zero-variance groups and the task pool grows well past 30.",
      "review_status": "closed-with-basis",
      "review_basis": "Every row depends on an external release or on the pilot result; nothing useful can run before either. Trigger: Reopen when harness-hub publishes Qwen4 adapter checkpoints with evals (then extend the merge-eval path), or when HARNESS-ADAPTER-LOCAL-PILOT-1 passes its go rule (then build the file-based adapter-sync shim or an Atropos-style loop), or when a full-weight RL run is proposed.",
      "task_refs": []
    },
    "D5-W2C-04": {
      "required_outcome": "For the pilot, reuse base-model screening pass rates to drop tasks with pass rate 0 or 1 before training (filter_prompt-style), rather than implementing Pilot-Commit; log frac of zero-std groups as a futility look.",
      "review_status": "preserved",
      "review_basis": "Main review: HARNESS-ADAPTER-LOCAL-PILOT-1 at handoffs/active/harness-program.md carries this row's operational outcome with an explicit done-when and gate.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "HARNESS-ADAPTER-LOCAL-PILOT-1",
          "task_text": "- [ ] **HARNESS-ADAPTER-LOCAL-PILOT-1** [inference] Run the local harness-adapter pilot as a synchronous GRPO loop (not TRL AsyncGRPO, which is vLLM-only): <=2B model on the orchestrator harness, 30 admissible training tasks screened to drop base pass-rate 0 or 1, groups of 8, temperature-only sampling, LoRA r=32, rollouts on EPYC llama.cpp and trainer-side rescoring on the MI210, per-rollout logging of task/success/completion tokens/wall time; read out on a 150-task paired held-out set with a bootstrap CI and project a Qwen4 own-harness 120-step run at the measured agentic-depth throughput (`intake-3524`, `intake-3525`, `intake-3528`, `intake-3553`, `intake-3563`).",
          "acceptance": "A pilot JSON records the paired held-out pass@1 with 95% CI, tokens and tool calls per commonly solved task, the complete denominator, measured seconds per step, and the projected Qwen4 120-step wall time, with the go/no-go computed by the predeclared rule chosen at plan approval."
        }
      ]
    },
    "D5-W2C-05": {
      "required_outcome": "Fetch the PDF (aclanthology.org/2026.findings-emnlp.2050.pdf) and extract models, datasets and abstraction-library sizes before any design use; tie to the NoteTaker offline probe D5-W1F-01 as a retrieval-only baseline.",
      "review_status": "closed-with-basis",
      "review_basis": "NoteTaker's gains need a trained per-benchmark notebook model; only the advantage logic is reusable, and no memory consumer currently assigns credit across tasks. Trigger: Reopen when memory-program starts a MemRL credit-assignment design over episodic logs (then replay NoteTaker's suffix-return advantage offline on existing logs).",
      "task_refs": []
    },
    "D5-W2D-01": {
      "required_outcome": "Keep the Fujitsu PHOTON December press release (intake-3532) as monitor: when the release or a paper is fetchable, check its claims against the disclosure list in the verified critique (intake-3555): same-backbone quality, batch/concurrency/precision, and a GQA/MLA baseline.",
      "review_status": "closed-with-basis",
      "review_basis": "Qwen4 Q8_0 peaks at 37.09 GiB on the MI210, so all-HBM PLE is the first fix; the PHOTON press release is unreachable (HTTP 429) and only a July critique is verified. Trigger: Reopen PLE host prefetch only if the all-HBM PLE ablation in QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1 shows the PLE table must stay on the host; reopen PHOTON when the December release or a paper is fetchable.",
      "task_refs": []
    },
    "D5-W2D-02": {
      "required_outcome": "Record the TPM-vs-wall-clock caveat as a measurement-shape note: any vendor 'per GPU' multiple is not a serving number until batch, concurrency, precision are stated.",
      "review_status": "closed-with-basis",
      "review_basis": "Architecture or capacity facts with no immediate EPYC consumer; D5-W1G-05 is already covered by the open QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1 all-HBM PLE ablation. Knowledge-only.",
      "task_refs": []
    },
    "D5-W2D-03": {
      "required_outcome": "Cheap head-importance probe (training-free): ablate each KV head of the 16 global layers on a frozen Qwen3.8-27B using a synthetic KV-retrieval probe and rank heads; use ranking as per-head keep-ratio prior for Expected Attention (after EA-POOL-SCREEN verdict). No distillation.",
      "review_status": "closed-with-basis",
      "review_basis": "Ark is trained from scratch with no conversion experiment and its repo is empty; head-ablation priors only matter once the existing Expected Attention screen says scoring helps. Trigger: Reopen when EA-POOL-SCREEN files a 'scoring' verdict (then one learned or head-ablation prior arm), or when goombalab/ark publishes kernel code (then read the decode kernels once).",
      "task_refs": []
    },
    "D5-W2D-04": {
      "required_outcome": "Do not plan local conversion of any production model by this recipe; revisit only if a released converted checkpoint of a model we already serve appears.",
      "review_status": "closed-with-basis",
      "review_basis": "Architecture or capacity facts with no immediate EPYC consumer; D5-W1G-05 is already covered by the open QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1 all-HBM PLE ablation. Knowledge-only.",
      "task_refs": []
    },
    "D5-W2D-05": {
      "required_outcome": "Knowledge only: add HAM next to Ark as 'jointly trained surprise-routed KV + RNN'; no local experiment. Revisit only if a released HAM checkpoint at >=7B or a conversion recipe appears.",
      "review_status": "closed-with-basis",
      "review_basis": "Architecture or capacity facts with no immediate EPYC consumer; D5-W1G-05 is already covered by the open QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1 all-HBM PLE ablation. Knowledge-only.",
      "task_refs": []
    },
    "D5-W3A-01": {
      "required_outcome": "Record as settled: on the ROCm 6.2 MI210 stack the PDL replacement is (a) fusion or (b) a persistent kernel that prefetches before an in-kernel barrier; (b') two kernels on two CU-disjoint streams (hipExtStreamCreateWithCUMask) with an in-kernel producer flag is the same principle split across dispatches and is only deadlock-free with disjoint CU masks. No hipLaunchKernelEx, no programmatic attribute; the programmatic graph-edge enum has no device trigger. Budget no launch-flag or graph-edge PDL experiment.",
      "review_status": "closed-with-basis",
      "review_basis": "Settled answers or no-port findings; they inform P2/P4/P5 and need no separate work. Knowledge-only.",
      "task_refs": []
    },
    "D5-W3A-02": {
      "required_outcome": "Re-check trigger: when the MI210 stack moves off ROCm 6.2, grep the installed hip_runtime_api.h for hipLaunchKernelEx, hipLaunchAttributeProgrammatic*, and a declared hipTriggerProgrammaticLaunchCompletion. Only if all three exist: a 30-minute probe on gfx90a of a two-kernel chain (producer trigger early, consumer prologue = weight load) in a captured graph, n>=20 replays, metric = consumer start minus producer end from rocprof timestamps (lower is better), stop on first replay showing no overlap.",
      "review_status": "closed-with-basis",
      "review_basis": "Each row is conditional on a measurement in P5 or an external release; ROCm 6.2 headers expose no programmatic launch attribute today. Trigger: Reopen per row: the CPU verify-sampler timing is >=3% of step; a persistent kernel is proposed (microbench cooperative launch first); the MI210 stack leaves ROCm 6.2 (grep the header for a programmatic launch attribute and trigger); an AMDGCN bitwise or symbolic checker releases code; the llm.asm VNNI PR reports a prefill gain.",
      "task_refs": []
    },
    "D5-W3A-03": {
      "required_outcome": "Extend AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1 (autokernel-akx-program.md:L49 @ d6f22d3; HIP arm PASS 2026-12-04, CPU arm open) with a cross-config reduction-order canary. For each touched float-reduction op (SOFT_MAX, FLASH_ATTN_EXT, MOE_WEIGHTED_REDUCTION, RMS_NORM), run two or more launch configs of the same kernel (block size, split count / parallel_blocks, nth on CPU) on the paper's +L/-L/r cancellation inputs: r on an otherwise empty axis, the pair walked along it. Classify configs into bitwise classes by where r is absorbed. On gfx90a use fp16-NORMAL magnitudes (r >= 2^-14 with L scaled to keep r below half an ulp of fp32 at L), because MI200 fp16 MFMA flushes subnormals. Metric: number of bitwise classes per op versus configs that the keep gate treats as interchangeable (lower is better). Stop when every touched op is classified. Region: MI210 one slot plus one CPU quarter, minutes.",
      "review_status": "preserved",
      "review_basis": "Main review: AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1 at handoffs/active/autokernel-akx-program.md carries this row's operational outcome with an explicit done-when and gate.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1",
          "task_text": "- [ ] **AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1** [non-inference] Extend the AK keep gate around `AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1` (L49) with: a numeric-class column per touched HIP op leg (INT-EXACT bit-exact vs CPU; FMA-CHAIN bit-exact only vs matched-order reference; FTZ-MULADD for gfx90a f16/bf16 MFMA, bit-exact vs a pinned GPU config plus a flush-aware CPU envelope, per `intake-3570`/`intake-3572`); TensorLean trigger shapes (2^31 offsets, num_splits==1 with NaN-poisoned outputs, zero-length, leading -inf rows, seqused-only varlen); Racer canaries (poison-fill, red zones, boundary values, an eps mutation the tolerance must reject); a cross-config reduction-order canary with every product and C value >=2^-126 including the bf16 vs bf16_1k switch; a Dirigo-style output-location canary; and an offline count of dequantized values below 2^-14 for `AKX-ALL-31.QDEC` (`intake-3518`, `intake-3554`, `intake-3559`, `intake-3562`).",
          "acceptance": "The keep-gate report carries a numeric class for every touched op leg, every new canary catches its seeded fault, current champions show zero false positives within the stated runtime budget, and the QDEC sub-2^-14 count is recorded per served quant type."
        }
      ]
    },
    "D5-W3A-04": {
      "required_outcome": "Monitor for a code release of the AMDGCN bitwise-equivalence checker. If released: run it on hipcc --save-temps AMDGCN for gfx90a of the C27 FA and mmf (f16/bf16 MFMA) kernels in two configs each, and grade it against the D5-W3A-03 canary classes (sound = no over-merge). Skip MMQ int8 MFMA bodies: integer accumulation is exact, so only their float epilogues matter.",
      "review_status": "closed-with-basis",
      "review_basis": "Each row is conditional on a measurement in P5 or an external release; ROCm 6.2 headers expose no programmatic launch attribute today. Trigger: Reopen per row: the CPU verify-sampler timing is >=3% of step; a persistent kernel is proposed (microbench cooperative launch first); the MI210 stack leaves ROCm 6.2 (grep the header for a programmatic launch attribute and trigger); an AMDGCN bitwise or symbolic checker releases code; the llm.asm VNNI PR reports a prefill gain.",
      "task_refs": []
    },
    "D5-W3A-05": {
      "required_outcome": "Smallest adoption step for fused-vs-unfused HIP/CPU gates: add an output-location-targeted adversarial canary to AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1. For each fused op versus its unfused reference chain, pick locations = first/last element written by the first and last workgroup, wave64 boundary lanes 63/64 of workgroup 0 (CPU: first/last thread chunk and the 16-lane AVX-512 tail), first/last tensor element. For each chosen location, zero all inputs outside its read set and fill its read set with large-magnitude opposite-sign values (float64 reference), then compare at the gate tolerance. Prove it with a seeded off-by-one reduction bound (Dirigo Figure 2 class) that random inputs miss. Metric: seeded faults caught (higher better) and false positives on current champions (must be 0).",
      "review_status": "preserved",
      "review_basis": "Main review: AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1 at handoffs/active/autokernel-akx-program.md carries this row's operational outcome with an explicit done-when and gate.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1",
          "task_text": "- [ ] **AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1** [non-inference] Extend the AK keep gate around `AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1` (L49) with: a numeric-class column per touched HIP op leg (INT-EXACT bit-exact vs CPU; FMA-CHAIN bit-exact only vs matched-order reference; FTZ-MULADD for gfx90a f16/bf16 MFMA, bit-exact vs a pinned GPU config plus a flush-aware CPU envelope, per `intake-3570`/`intake-3572`); TensorLean trigger shapes (2^31 offsets, num_splits==1 with NaN-poisoned outputs, zero-length, leading -inf rows, seqused-only varlen); Racer canaries (poison-fill, red zones, boundary values, an eps mutation the tolerance must reject); a cross-config reduction-order canary with every product and C value >=2^-126 including the bf16 vs bf16_1k switch; a Dirigo-style output-location canary; and an offline count of dequantized values below 2^-14 for `AKX-ALL-31.QDEC` (`intake-3518`, `intake-3554`, `intake-3559`, `intake-3562`).",
          "acceptance": "The keep-gate report carries a numeric class for every touched op leg, every new canary catches its seeded fault, current champions show zero false positives within the stated runtime budget, and the QDEC sub-2^-14 count is recorded per served quant type."
        }
      ]
    },
    "D5-W3B-01": {
      "required_outcome": "Build the EPYC llama.cpp full-logit hash probe from Vosti's harness shape on an experimental CPU build (never the frozen v11 store): seeded token-id prompts (BOS first, no special ids), lengths straddling page/chunk boundaries (Vosti uses 33 lengths 17..8193 for batch, ubatch budgets 64..1024, prefill/decode lengths 257/8192/32768, 128 output tokens), relations batch (np slots, companions, fresh process singleton), chunk (-ub), prefill-vs-decode (teacher-forced prefill of prompt+y[:i]), cold vs warm prompt cache; add the EPYC axes nth 24/48/96 and split-KV chunk on/off. Compare every float32 bit of the full vocabulary row (sha256 per row, byte compare), require witnesses (positive cached-token count, observed batch>1, real chunking) else mark INVALID not PASS. Metric: matched pairs / total, higher better. Stop on first mismatch family; all-match at kv>=512 overturns the code-read chunk=ceil(kv_active/nth) claim.",
      "review_status": "preserved",
      "review_basis": "Main review: CPU-LOGIT-HASH-DETERMINISM-PROBE-1 at handoffs/active/cpu-decode-roofline-program.md carries this row's operational outcome with an explicit done-when and gate.",
      "task_refs": [
        {
          "owner": "handoffs/active/cpu-decode-roofline-program.md",
          "task_id": "CPU-LOGIT-HASH-DETERMINISM-PROBE-1",
          "task_text": "- [ ] **CPU-LOGIT-HASH-DETERMINISM-PROBE-1** [inference] Build and run a full-logit hash determinism probe on an experimental CPU build (never the frozen v11 store), in the shape of Vosti's harness: >=20 seeded token-id prompts with kv below and at/above 512, greedy, sha256 of every float32 logits row compared across nth 24/48/96, two ubatch sizes, cold vs prefix-cache-warm and FA split-KV on/off, with witnesses or INVALID; log the top1-top2 margin at every mismatching step; plus a unit test pinning bitwise equality of the Q8_0 x86 vec_dot variants nth can select (`intake-3517`, `intake-3550`, `intake-3561`, `intake-3560`).",
          "acceptance": "A probe JSON reports matched/total row hashes per relation and nth with INVALID witnesses counted, top1-top2 margins at mismatches, and a verdict on whether split-KV makes bytes nth-dependent at kv>=512; the Q8_0 vec_dot variant test passes or names the diverging variant."
        }
      ]
    },
    "D5-W3B-02": {
      "required_outcome": "Add near-tie margin logging to the D5-W3B-01 probe at zero extra runs: at every step where the paired logits rows differ, record top1-top2 margin of the reference row and whether argmax changed, then report mismatches by margin bucket. This tests the MarginGate premise on our stack without adopting its policy.",
      "review_status": "preserved",
      "review_basis": "Main review: CPU-LOGIT-HASH-DETERMINISM-PROBE-1 at handoffs/active/cpu-decode-roofline-program.md carries this row's operational outcome with an explicit done-when and gate.",
      "task_refs": [
        {
          "owner": "handoffs/active/cpu-decode-roofline-program.md",
          "task_id": "CPU-LOGIT-HASH-DETERMINISM-PROBE-1",
          "task_text": "- [ ] **CPU-LOGIT-HASH-DETERMINISM-PROBE-1** [inference] Build and run a full-logit hash determinism probe on an experimental CPU build (never the frozen v11 store), in the shape of Vosti's harness: >=20 seeded token-id prompts with kv below and at/above 512, greedy, sha256 of every float32 logits row compared across nth 24/48/96, two ubatch sizes, cold vs prefix-cache-warm and FA split-KV on/off, with witnesses or INVALID; log the top1-top2 margin at every mismatching step; plus a unit test pinning bitwise equality of the Q8_0 x86 vec_dot variants nth can select (`intake-3517`, `intake-3550`, `intake-3561`, `intake-3560`).",
          "acceptance": "A probe JSON reports matched/total row hashes per relation and nth with INVALID witnesses counted, top1-top2 margins at mismatches, and a verdict on whether split-KV makes bytes nth-dependent at kv>=512; the Q8_0 vec_dot variant test passes or names the diverging variant."
        }
      ]
    },
    "D5-W3B-03": {
      "required_outcome": "For the pilot, record the following in the pilot spec: sample rollouts with temperature only (top_k=0, top_p=1, no min_p) or log the truncation mask, because the blog's Source-2 mismatch makes the importance ratio undefined for masked tokens; and have the trainer rescore old-policy logprobs itself (llama.cpp Q8_0 CPU sampler logprobs and PyTorch bf16 trainer logprobs differ), carrying an explicit per-sample policy-version tag.",
      "review_status": "preserved",
      "review_basis": "Main review: HARNESS-ADAPTER-LOCAL-PILOT-1 at handoffs/active/harness-program.md carries this row's operational outcome with an explicit done-when and gate.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "HARNESS-ADAPTER-LOCAL-PILOT-1",
          "task_text": "- [ ] **HARNESS-ADAPTER-LOCAL-PILOT-1** [inference] Run the local harness-adapter pilot as a synchronous GRPO loop (not TRL AsyncGRPO, which is vLLM-only): <=2B model on the orchestrator harness, 30 admissible training tasks screened to drop base pass-rate 0 or 1, groups of 8, temperature-only sampling, LoRA r=32, rollouts on EPYC llama.cpp and trainer-side rescoring on the MI210, per-rollout logging of task/success/completion tokens/wall time; read out on a 150-task paired held-out set with a bootstrap CI and project a Qwen4 own-harness 120-step run at the measured agentic-depth throughput (`intake-3524`, `intake-3525`, `intake-3528`, `intake-3553`, `intake-3563`).",
          "acceptance": "A pilot JSON records the paired held-out pass@1 with 95% CI, tokens and tool calls per commonly solved task, the complete denominator, measured seconds per step, and the projected Qwen4 120-step wall time, with the go/no-go computed by the predeclared rule chosen at plan approval."
        }
      ]
    },
    "D5-W3B-04": {
      "required_outcome": "Do not adopt any of the 16 libraries for the 2-day pilot. Keep Atropos (HTTP environment-server, single-GPU PyTorch trainer, peft LoRA adapter-only sync) as the only shim candidate; estimate, do not build, the llama-server adapter.",
      "review_status": "closed-with-basis",
      "review_basis": "Every row depends on an external release or on the pilot result; nothing useful can run before either. Trigger: Reopen when harness-hub publishes Qwen4 adapter checkpoints with evals (then extend the merge-eval path), or when HARNESS-ADAPTER-LOCAL-PILOT-1 passes its go rule (then build the file-based adapter-sync shim or an Atropos-style loop), or when a full-weight RL run is proposed.",
      "task_refs": []
    },
    "D5-W3B-05": {
      "required_outcome": "Write the harness adapter's rollout log in TrainingTrace shape (node_id, prompt_token_ids, completion_token_ids, per_token_logps, loss_mask) so pilot data is portable to HarnessAsyncGRPOTrainer or a custom GRPO loop later; do not adopt the trainer for the pilot.",
      "review_status": "preserved",
      "review_basis": "Main review: HARNESS-ADAPTER-PILOT-PREFLIGHT-1 at handoffs/active/harness-program.md carries this row's operational outcome with an explicit done-when and gate.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "HARNESS-ADAPTER-PILOT-PREFLIGHT-1",
          "task_text": "- [ ] **HARNESS-ADAPTER-PILOT-PREFLIGHT-1** [inference] Preflight the local harness-adapter pilot on our stack before any RL step: (a) a <=2B model (LFM3-1.7B class) loads on an experimental llama.cpp CPU build and in an isolated ROCm PyTorch + PEFT venv on the MI210 (no FP8); (b) llama-server returns exact token ids and per-token logprobs (`n_probs`, `return_tokens`, `post_sampling_probs`) written in TrainingTrace shape (prompt/completion token ids, per-token logprobs, loss mask); (c) measure the llama.cpp-CPU vs MI210-PyTorch rescoring logprob drift with the same LoRA on >=20 fixed prompts; (d) time the per-update adapter delivery path (llama-server restart with a `convert_lora_to_gguf.py` LoRA, or offline merge), since llama-server has no load-by-path endpoint (`intake-3568`, `intake-3551`, `intake-3564`, `intake-3525`).",
          "acceptance": "A preflight JSON records load success on both devices, a TrainingTrace sample with token ids and logprobs, the per-token |dlogp| drift distribution (mean, p99, max) on >=20 fixed prompts with a complete denominator, and the measured seconds per adapter update for the chosen delivery path."
        }
      ]
    },
    "D5-W3B-06": {
      "required_outcome": "Smallest G&A probe for the 27B (analysis only, no EA change): forward-only head ablation on the 16 global layers using 64 seeded KV-retrieval prompts of 20-30 pairs (no-trailing-space answer scoring). Stage 1 layer screen: ablate whole layer, 16 configs. Stage 2: per-head ablation inside the top 4 layers (about 96 heads if 24 query heads per layer, count unverified). Output: per-head accuracy drop table. Then add ONE arm to a future EA-POOL-SCREEN-style row: protect top-k G&A heads from eviction (or give them a larger keep budget) vs uniform, on the AM-PORT-2B 60-item harness. Futility look: if the top 4 layers' heads each drop accuracy less than 5 points when ablated, G&A concentration is absent on the GDN hybrid and the arm is dropped.",
      "review_status": "closed-with-basis",
      "review_basis": "Ark is trained from scratch with no conversion experiment and its repo is empty; head-ablation priors only matter once the existing Expected Attention screen says scoring helps. Trigger: Reopen when EA-POOL-SCREEN files a 'scoring' verdict (then one learned or head-ablation prior arm), or when goombalab/ark publishes kernel code (then read the decode kernels once).",
      "task_refs": []
    },
    "D5-W4A-01": {
      "required_outcome": "Pilot plan: adapt the file-based sync contract (trainer writes versioned adapter dir atomically; rollout server loads by path; versioned names so no cache mixes policies) with a llama-server SHIM, not TRL AsyncGRPO. Rollout server must be restarted per version or an experimental-branch /lora-adapters load-by-path patch built; estimate cost before choosing.",
      "review_status": "closed-with-basis",
      "review_basis": "Every row depends on an external release or on the pilot result; nothing useful can run before either. Trigger: Reopen when harness-hub publishes Qwen4 adapter checkpoints with evals (then extend the merge-eval path), or when HARNESS-ADAPTER-LOCAL-PILOT-1 passes its go rule (then build the file-based adapter-sync shim or an Atropos-style loop), or when a full-weight RL run is proposed.",
      "task_refs": []
    },
    "D5-W4A-02": {
      "required_outcome": "Log per-token old-policy logprobs and token ids from llama-server (n_probs>=1 + post_sampling_probs=false for raw logprob, return_tokens=true) and verify trainer-side rescoring ratio ~1 on a fixed set before any RL step; ratio-near-1 here came from same-engine serving and does not transfer.",
      "review_status": "preserved",
      "review_basis": "Main review: HARNESS-ADAPTER-PILOT-PREFLIGHT-1 at handoffs/active/harness-program.md carries this row's operational outcome with an explicit done-when and gate.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "HARNESS-ADAPTER-PILOT-PREFLIGHT-1",
          "task_text": "- [ ] **HARNESS-ADAPTER-PILOT-PREFLIGHT-1** [inference] Preflight the local harness-adapter pilot on our stack before any RL step: (a) a <=2B model (LFM3-1.7B class) loads on an experimental llama.cpp CPU build and in an isolated ROCm PyTorch + PEFT venv on the MI210 (no FP8); (b) llama-server returns exact token ids and per-token logprobs (`n_probs`, `return_tokens`, `post_sampling_probs`) written in TrainingTrace shape (prompt/completion token ids, per-token logprobs, loss mask); (c) measure the llama.cpp-CPU vs MI210-PyTorch rescoring logprob drift with the same LoRA on >=20 fixed prompts; (d) time the per-update adapter delivery path (llama-server restart with a `convert_lora_to_gguf.py` LoRA, or offline merge), since llama-server has no load-by-path endpoint (`intake-3568`, `intake-3551`, `intake-3564`, `intake-3525`).",
          "acceptance": "A preflight JSON records load success on both devices, a TrainingTrace sample with token ids and logprobs, the per-token |dlogp| drift distribution (mean, p99, max) on >=20 fixed prompts with a complete denominator, and the measured seconds per adapter update for the chosen delivery path."
        }
      ]
    },
    "D5-W4A-03": {
      "required_outcome": "Adopt the metrics-driven bottleneck diagnostic (rollout_wait_s, backpressure_s, queue occupancy) in any sync pilot loop",
      "review_status": "closed-with-basis",
      "review_basis": "Recorded as the verified basis for the note-12 answer; the operational work is carried by P1. Knowledge-only.",
      "task_refs": []
    },
    "D5-W4A-04": {
      "required_outcome": "If a full-weight (non-LoRA) RL run is ever proposed, estimate Q8_0 block-change fraction from real consecutive checkpoints (measure, don't assume 27.5%) before building a delta shim",
      "review_status": "closed-with-basis",
      "review_basis": "Every row depends on an external release or on the pilot result; nothing useful can run before either. Trigger: Reopen when harness-hub publishes Qwen4 adapter checkpoints with evals (then extend the merge-eval path), or when HARNESS-ADAPTER-LOCAL-PILOT-1 passes its go rule (then build the file-based adapter-sync shim or an Atropos-style loop), or when a full-weight RL run is proposed.",
      "task_refs": []
    },
    "D5-W4B-01": {
      "required_outcome": "Add a numeric-class column to the AK keep gate at AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1 (autokernel-akx-program.md:L49 @ d6f22d3). Every touched HIP op leg gets one class. (a) INT-EXACT (i8 MFMA core, dequant to_float/GET_ROWS): bit-exact against the CPU scalar reference. (b) FMA-CHAIN (f32/f64 MFMA, VALU fma): bit-exact against CPU only with a matched-order reference, otherwise envelope. (c) FTZ-MULADD (f16/bf16 MFMA): bit-exact against the pinned GPU champion config, plus an FTZ-aware envelope against CPU. Extend the D5-W3A-03 cross-config canary with the bf16 vs bf16_1k instruction switch (mma.cuh:L1286 vs L1293 @ 32a68f0) as a config dimension. Keep every probe product and every C value FP32-normal (>=2^-126), not just the fp16 inputs.",
      "review_status": "preserved",
      "review_basis": "Main review: AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1 at handoffs/active/autokernel-akx-program.md carries this row's operational outcome with an explicit done-when and gate.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1",
          "task_text": "- [ ] **AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1** [non-inference] Extend the AK keep gate around `AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1` (L49) with: a numeric-class column per touched HIP op leg (INT-EXACT bit-exact vs CPU; FMA-CHAIN bit-exact only vs matched-order reference; FTZ-MULADD for gfx90a f16/bf16 MFMA, bit-exact vs a pinned GPU config plus a flush-aware CPU envelope, per `intake-3570`/`intake-3572`); TensorLean trigger shapes (2^31 offsets, num_splits==1 with NaN-poisoned outputs, zero-length, leading -inf rows, seqused-only varlen); Racer canaries (poison-fill, red zones, boundary values, an eps mutation the tolerance must reject); a cross-config reduction-order canary with every product and C value >=2^-126 including the bf16 vs bf16_1k switch; a Dirigo-style output-location canary; and an offline count of dequantized values below 2^-14 for `AKX-ALL-31.QDEC` (`intake-3518`, `intake-3554`, `intake-3559`, `intake-3562`).",
          "acceptance": "The keep-gate report carries a numeric class for every touched op leg, every new canary catches its seeded fault, current champions show zero false positives within the stated runtime budget, and the QDEC sub-2^-14 count is recorded per served quant type."
        }
      ]
    },
    "D5-W4B-02": {
      "required_outcome": "Bounded probe of FA P-tail FTZ bias on the default v11 HIP verify-attention path. fattn-gqa-verify RF7/PREC=0 stores p=exp(s-m) as _Float16 for f16 MFMA P*V, while row-sum l adds f32 p (fattn-gqa-verify.cu:L250-252, L305 @ 32a68f0). Any p < 2^-14 is fp16-subnormal and is flushed by gfx90a MFMA_F16, so the numerator drops mass the denominator keeps: a one-sided shrink of /O/ (engineering inference). Gate 1 (CPU only, minutes): on real Q*K logits from a recorded 32K and 128K prompt, or a llama-eval-callback dump, compute per row the fraction of l contributed by p < 2^-14. Gate 2 (one GPU op case, about 10 min) runs only if the median row fraction is >= 1e-4: FLASH_ATTN_EXT with those logits, PREC=0 vs PREC=1 vs CPU, metric = mean signed relative error of /O/ (lower is better). Gate 3 runs only if gate 2 exceeds the A/A floor: KLD at 32K. Stop on futility if gate 1 gives a fraction < 1e-6 on all shapes.",
      "review_status": "preserved",
      "review_basis": "Main review: FA-VERIFY-P-TAIL-FTZ-PROBE-1 at handoffs/active/kernel-champion-and-promotion.md carries this row's operational outcome with an explicit done-when and gate.",
      "task_refs": [
        {
          "owner": "handoffs/active/kernel-champion-and-promotion.md",
          "task_id": "FA-VERIFY-P-TAIL-FTZ-PROBE-1",
          "task_text": "- [ ] **FA-VERIFY-P-TAIL-FTZ-PROBE-1** [inference] Probe the suspected softmax-tail flush bias in the default v11 HIP verify attention (fattn-gqa-verify RF7, PREC=0 stores p as fp16 for the P*V MFMA while the row sum adds fp32 p; `fattn-gqa-verify.cu:L250-252, L305 @ 32a68f0`): gate 1 CPU-only on recorded 32K/128K Q*K logits computes the fraction of each row sum from p < 2^-14; gate 2 (one GPU op case) runs only if the median fraction is >=1e-4 and compares PREC=0 vs PREC=1 vs CPU; gate 3 (KLD at 32K) only if gate 2 exceeds the A/A floor (`intake-3570`).",
          "acceptance": "A probe JSON reports the gate-1 per-row dropped fraction distribution and either a futility stop (median fraction < 1e-6) or the gate-2 signed relative error of |O| for PREC=0 vs PREC=1 vs CPU, with the gate-3 KLD only if gate 2 exceeds the A/A floor."
        }
      ]
    },
    "D5-W4B-03": {
      "required_outcome": "Extend AKX-ALL-31.QDEC (autokernel-akx-program.md:L424 @ d6f22d3) in two ways. (i) Add an offline zero-GPU count: over the enumerated (code x scale/min) space of every served type, count the dequantized values with /x/ < 2^-14. gfx90a MFMA_F16 flushes these on the f16-MFMA routes (Q8_MF=2/4 in-register dequant, ggml-cuda.cu:L2382-2384 @ 32a68f0; FA V dequant in gv7). (ii) Make the HIP mul_mat identity bound FTZ-aware for those routes by reusing fp16_ftz_aware_k_scaled_oracle from EXL3-MFMA-FP16-ENV-1 (quantization-and-low-bit.md:L67, L280).",
      "review_status": "preserved",
      "review_basis": "Main review: AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1 at handoffs/active/autokernel-akx-program.md carries this row's operational outcome with an explicit done-when and gate.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1",
          "task_text": "- [ ] **AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1** [non-inference] Extend the AK keep gate around `AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1` (L49) with: a numeric-class column per touched HIP op leg (INT-EXACT bit-exact vs CPU; FMA-CHAIN bit-exact only vs matched-order reference; FTZ-MULADD for gfx90a f16/bf16 MFMA, bit-exact vs a pinned GPU config plus a flush-aware CPU envelope, per `intake-3570`/`intake-3572`); TensorLean trigger shapes (2^31 offsets, num_splits==1 with NaN-poisoned outputs, zero-length, leading -inf rows, seqused-only varlen); Racer canaries (poison-fill, red zones, boundary values, an eps mutation the tolerance must reject); a cross-config reduction-order canary with every product and C value >=2^-126 including the bf16 vs bf16_1k switch; a Dirigo-style output-location canary; and an offline count of dequantized values below 2^-14 for `AKX-ALL-31.QDEC` (`intake-3518`, `intake-3554`, `intake-3559`, `intake-3562`).",
          "acceptance": "The keep-gate report carries a numeric class for every touched op leg, every new canary catches its seeded fault, current champions show zero false positives within the stated runtime budget, and the QDEC sub-2^-14 count is recorded per served quant type."
        }
      ]
    },
    "D5-W4B-04": {
      "required_outcome": "Read the MMA-Sim CDNA2 model and its tests/equivalence/test_<arch>.py (MIT; install pip mmasim in an isolated venv after reading it). Then run the CDNA2 equivalence test on our MI210 to confirm MI210 = MI250X numerics. Estimated about 1 h of GPU in one granted slot. Stop on answer: pass or fail. If it passes, adopt MMA-Sim as the CPU-side instruction oracle for f16/bf16/f32 MFMA unit tests in the keep gate.",
      "review_status": "preserved",
      "review_basis": "Main review: MMASIM-CDNA2-MI210-EQUIV-1 at handoffs/active/autokernel-akx-program.md carries this row's operational outcome with an explicit done-when and gate.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "MMASIM-CDNA2-MI210-EQUIV-1",
          "task_text": "- [ ] **MMASIM-CDNA2-MI210-EQUIV-1** [inference] Read, then run, MMA-Sim's CDNA2 equivalence test on the MI210 in an isolated venv (ROCm PyTorch >=2.9, ninja, mmasim 2.1.2, mmasim-kernels; MIT): `tests/equivalence/test_amd_cdna2.py` with trials raised to about 10,000 plus FTZ-boundary vectors, to confirm MI210 numerics equal the modelled CDNA2 MFMA behaviour; if it passes, adopt MMA-Sim as the CPU-side oracle for the FTZ-MULADD keep-gate leg (`intake-3570`, `intake-3573`).",
          "acceptance": "A receipt records the per-instruction pass/fail of the CDNA2 equivalence test on the MI210 with trial counts and the added FTZ-boundary vectors, and states whether MMA-Sim is adopted as the keep-gate oracle."
        }
      ]
    },
    "D5-W4B-05": {
      "required_outcome": "Knowledge only: record in the EXL3/FTZ evidence that the vendor confirms MI200 MFMA_F16/BF16/BF16_1K FTZ, and that the MIOpen alt-impl flags are convolution-only and inapplicable to ggml HIP. Fix-lever preference on gfx90a: input scaling or the f32 MFMA route ahead of an fp16 to bf16 cast.",
      "review_status": "closed-with-basis",
      "review_basis": "Settled answers or no-port findings; they inform P2/P4/P5 and need no separate work. Knowledge-only.",
      "task_refs": []
    },
    "D5-W5A-01": {
      "required_outcome": "Add 3572 as the second, independent, MI210-validated source behind the FTZ-MULADD class (group 4 for f16/bf16_1k, 2 for plain bf16; flush after every op) in the numeric-class column of the keep gate; note scope limits (fp16/bf16 only).",
      "review_status": "preserved",
      "review_basis": "Main review: AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1 at handoffs/active/autokernel-akx-program.md carries this row's operational outcome with an explicit done-when and gate.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1",
          "task_text": "- [ ] **AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1** [non-inference] Extend the AK keep gate around `AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1` (L49) with: a numeric-class column per touched HIP op leg (INT-EXACT bit-exact vs CPU; FMA-CHAIN bit-exact only vs matched-order reference; FTZ-MULADD for gfx90a f16/bf16 MFMA, bit-exact vs a pinned GPU config plus a flush-aware CPU envelope, per `intake-3570`/`intake-3572`); TensorLean trigger shapes (2^31 offsets, num_splits==1 with NaN-poisoned outputs, zero-length, leading -inf rows, seqused-only varlen); Racer canaries (poison-fill, red zones, boundary values, an eps mutation the tolerance must reject); a cross-config reduction-order canary with every product and C value >=2^-126 including the bf16 vs bf16_1k switch; a Dirigo-style output-location canary; and an offline count of dequantized values below 2^-14 for `AKX-ALL-31.QDEC` (`intake-3518`, `intake-3554`, `intake-3559`, `intake-3562`).",
          "acceptance": "The keep-gate report carries a numeric class for every touched op leg, every new canary catches its seeded fault, current champions show zero false positives within the stated runtime budget, and the QDEC sub-2^-14 count is recorded per served quant type."
        }
      ]
    },
    "D5-W5A-02": {
      "required_outcome": "Make the D5-W4B-04 run concrete: isolated venv with ROCm PyTorch>=2.9 + ninja + mmasim 2.1.2 + mmasim-kernels; run tests/equivalence/test_amd_cdna2.py with trials raised (e.g. 10000) on one MI210 slot; if it passes, adopt MMA-Sim as CPU-side MFMA oracle for the FTZ-MULADD keep-gate leg. Add targeted FTZ-boundary vectors from 3572.",
      "review_status": "preserved",
      "review_basis": "Main review: MMASIM-CDNA2-MI210-EQUIV-1 at handoffs/active/autokernel-akx-program.md carries this row's operational outcome with an explicit done-when and gate.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "MMASIM-CDNA2-MI210-EQUIV-1",
          "task_text": "- [ ] **MMASIM-CDNA2-MI210-EQUIV-1** [inference] Read, then run, MMA-Sim's CDNA2 equivalence test on the MI210 in an isolated venv (ROCm PyTorch >=2.9, ninja, mmasim 2.1.2, mmasim-kernels; MIT): `tests/equivalence/test_amd_cdna2.py` with trials raised to about 10,000 plus FTZ-boundary vectors, to confirm MI210 numerics equal the modelled CDNA2 MFMA behaviour; if it passes, adopt MMA-Sim as the CPU-side oracle for the FTZ-MULADD keep-gate leg (`intake-3570`, `intake-3573`).",
          "acceptance": "A receipt records the per-instruction pass/fail of the CDNA2 equivalence test on the MI210 with trial counts and the added FTZ-boundary vectors, and states whether MMA-Sim is adopted as the keep-gate oracle."
        }
      ]
    },
    "D5-W5A-03": {
      "required_outcome": "Keep i8 MFMA (MMQ) legs on INT-EXACT enumeration; MMA-Sim has no i8 model.",
      "review_status": "closed-with-basis",
      "review_basis": "Settled answers or no-port findings; they inform P2/P4/P5 and need no separate work. Knowledge-only.",
      "task_refs": []
    },
    "D5-INT-01": {
      "required_outcome": "Fix write_anchor_marks so replacing a block-style anchor_mark also removes its child lines, with a regression test; memoise extraction so a full anchor check is not about 35 minutes.",
      "review_status": "preserved",
      "review_basis": "Main review: INTAKE-ANCHOR-MARK-ORPHAN-FIX-1 at handoffs/active/engineering-hygiene-backlog.md carries this row's operational outcome with an explicit done-when and gate.",
      "task_refs": [
        {
          "owner": "handoffs/active/engineering-hygiene-backlog.md",
          "task_id": "INTAKE-ANCHOR-MARK-ORPHAN-FIX-1",
          "task_text": "- [ ] **INTAKE-ANCHOR-MARK-ORPHAN-FIX-1** [non-inference] Fix `write_anchor_marks` in `.claude/skills/research-intake/scripts/validate_intake.py` (L847-874): when the line after `quote_sha256` is a block-style `anchor_mark:` it deletes only that line and leaves the three child lines, corrupting the index YAML (733 pre-existing marks were hit by a full `--check-anchors --write-marks` run on 2026-12-05); also delete the more-indented child lines, add a regression test with a block-style mark, and memoise `machine_anchor._extract_text` plus the quadratic quote_sha256 back-fill so a full check stops taking about 35 minutes.",
          "acceptance": "A new test in test_anchor_gates.py writes marks over a block-style anchor_mark and the result parses with zero duplicate keys and no orphan lines, and a full --check-anchors --write-marks run on a copy of research/intake_index.yaml leaves validate_intake.sh at exit 0 with no line changes outside the rewritten marks."
        }
      ]
    },
    "D5-INT-02": {
      "required_outcome": "Fix the AMD AI Lab exporter drift (8 levers / 6 eras in the scoreboard vs 28 / 12 in the catalog) before any new lever field; add a count-drift test.",
      "review_status": "preserved",
      "review_basis": "Main review: AMD-AI-LAB-EXPORTER-LEVER-DRIFT-1 at handoffs/active/engineering-hygiene-backlog.md carries this row's operational outcome with an explicit done-when and gate.",
      "task_refs": [
        {
          "owner": "handoffs/active/engineering-hygiene-backlog.md",
          "task_id": "AMD-AI-LAB-EXPORTER-LEVER-DRIFT-1",
          "task_text": "- [ ] **AMD-AI-LAB-EXPORTER-LEVER-DRIFT-1** [non-inference] Fix the AMD AI Lab exporter drift before adding any lever field: `data/serving_scoreboard.json` holds 8 levers / 6 eras while the hand-mirrored `dashboard/static/amd-ai-lab/data/catalog.json` holds 28 / 12, so running `scripts/dashboard/export_amd_ai_lab.py` today drops 20 levers; back-fill the scoreboard from the catalog (the scoreboard stays the single source) and add a test that fails when export would change the lever or era count.",
          "acceptance": "Running export_amd_ai_lab.py reproduces catalog.json with 28 levers and 12 eras (no lever lost), and a new test fails on any lever/era count drift between data/serving_scoreboard.json and the exported catalog."
        }
      ]
    }
  },
  "proposed_tasks": [
    {
      "owner": "handoffs/active/harness-program.md",
      "task_text": "- [ ] **HARNESS-ADAPTER-ADOPT-ARTIFACT-AUDIT-1** [non-inference] Audit the published harness-adapter artifacts before any adopt decision: from the HF file listings record size, sha256, base model and LoRA config for the Inkling-2-Mini pi/Hermes/Codex `-GGUF` repos (merged Q8_0 + F16 LoRA; resolve the codex card's ~28 GB Q8_0 claim, which is implausible for the base model) and for the Qwen4 `harness-hub/harness-adapters-checkpoints` bucket, and emit an adopt-candidate table for `HARNESS-ADAPTER-MERGE-EVAL-1` (`intake-3521`, `intake-3522`, `intake-3523`, `intake-3542`)."
    },
    {
      "owner": "handoffs/active/harness-program.md",
      "task_text": "- [ ] **HARNESS-ADAPTER-PILOT-PREFLIGHT-1** [inference] Preflight the local harness-adapter pilot on our stack before any RL step: (a) a <=2B model (LFM3-1.7B class) loads on an experimental llama.cpp CPU build and in an isolated ROCm PyTorch + PEFT venv on the MI210 (no FP8); (b) llama-server returns exact token ids and per-token logprobs (`n_probs`, `return_tokens`, `post_sampling_probs`) written in TrainingTrace shape (prompt/completion token ids, per-token logprobs, loss mask); (c) measure the llama.cpp-CPU vs MI210-PyTorch rescoring logprob drift with the same LoRA on >=20 fixed prompts; (d) time the per-update adapter delivery path (llama-server restart with a `convert_lora_to_gguf.py` LoRA, or offline merge), since llama-server has no load-by-path endpoint (`intake-3568`, `intake-3551`, `intake-3564`, `intake-3525`)."
    },
    {
      "owner": "handoffs/active/harness-program.md",
      "task_text": "- [ ] **HARNESS-ADAPTER-LOCAL-PILOT-1** [inference] Run the local harness-adapter pilot as a synchronous GRPO loop (not TRL AsyncGRPO, which is vLLM-only): <=2B model on the orchestrator harness, 30 admissible training tasks screened to drop base pass-rate 0 or 1, groups of 8, temperature-only sampling, LoRA r=32, rollouts on EPYC llama.cpp and trainer-side rescoring on the MI210, per-rollout logging of task/success/completion tokens/wall time; read out on a 150-task paired held-out set with a bootstrap CI and project a Qwen4 own-harness 120-step run at the measured agentic-depth throughput (`intake-3524`, `intake-3525`, `intake-3528`, `intake-3553`, `intake-3563`)."
    },
    {
      "owner": "handoffs/active/engineering-hygiene-backlog.md",
      "task_text": "- [ ] **AMD-AI-LAB-EXPORTER-LEVER-DRIFT-1** [non-inference] Fix the AMD AI Lab exporter drift before adding any lever field: `data/serving_scoreboard.json` holds 8 levers / 6 eras while the hand-mirrored `dashboard/static/amd-ai-lab/data/catalog.json` holds 28 / 12, so running `scripts/dashboard/export_amd_ai_lab.py` today drops 20 levers; back-fill the scoreboard from the catalog (the scoreboard stays the single source) and add a test that fails when export would change the lever or era count."
    },
    {
      "owner": "handoffs/active/engineering-hygiene-backlog.md",
      "task_text": "- [ ] **AMD-AI-LAB-TRACE-RECEIPTS-1** [non-inference] Preserve the per-dispatch rocprofv3 traces behind launch-count lever rows before scratch cleanup deletes them: compress and sha256 the before/after `kernel_trace.csv` pairs (the 89 under `/mnt/raid0/llm/tmp/s1-q4-fuse/` and `/mnt/raid0/llm/tmp/c26-campaign-20261130/w5_ink2_trace_{off,on}`) into an `epyc-inference-research` retained-raw path keyed by commit SHA, and record which lever rows have a complete before/after pair (`intake-3513`)."
    },
    {
      "owner": "handoffs/active/engineering-hygiene-backlog.md",
      "task_text": "- [ ] **AMD-AI-LAB-CHAIN-TIMELINE-1** [non-inference] Add an optional `levers[].chain_timeline` (schema `amd-ai-lab.chain_timeline.v1`: unit us, window decode_token or moe_block, before/after commit, launches, span_us, kernels with start_us and dur_us, saved_us, n_windows) to `data/serving_scoreboard.json` and render it in `app.js` as a static two-lane SVG strip in Figure 3's visual form only: measured durations with n and the saved bracket, NO launch-gap or prologue bars (not observable on gfx90a), seeded from preserved traces (`intake-3513`, `intake-3547`)."
    },
    {
      "owner": "handoffs/active/engineering-hygiene-backlog.md",
      "task_text": "- [ ] **INTAKE-ANCHOR-MARK-ORPHAN-FIX-1** [non-inference] Fix `write_anchor_marks` in `.claude/skills/research-intake/scripts/validate_intake.py` (L847-874): when the line after `quote_sha256` is a block-style `anchor_mark:` it deletes only that line and leaves the three child lines, corrupting the index YAML (733 pre-existing marks were hit by a full `--check-anchors --write-marks` run on 2026-12-05); also delete the more-indented child lines, add a regression test with a block-style mark, and memoise `machine_anchor._extract_text` plus the quadratic quote_sha256 back-fill so a full check stops taking about 35 minutes."
    },
    {
      "owner": "handoffs/active/cpu-decode-roofline-program.md",
      "task_text": "- [ ] **CPU-LOGIT-HASH-DETERMINISM-PROBE-1** [inference] Build and run a full-logit hash determinism probe on an experimental CPU build (never the frozen v11 store), in the shape of Vosti's harness: >=20 seeded token-id prompts with kv below and at/above 512, greedy, sha256 of every float32 logits row compared across nth 24/48/96, two ubatch sizes, cold vs prefix-cache-warm and FA split-KV on/off, with witnesses or INVALID; log the top1-top2 margin at every mismatching step; plus a unit test pinning bitwise equality of the Q8_0 x86 vec_dot variants nth can select (`intake-3517`, `intake-3550`, `intake-3561`, `intake-3560`)."
    },
    {
      "owner": "handoffs/active/cpu-decode-roofline-program.md",
      "task_text": "- [ ] **CPU-FA-SPLITKV-NTH-INVARIANT-1** [non-inference] If the determinism probe confirms nth-dependent bytes, prototype an nth-independent CPU flash-attention split-KV on an experimental branch: a fixed chunk count (for example 192, divisible by 24/48/96) or fixed chunk length merged in chunk order, replacing `ceil(kv_active/nth)` (`ops.cpp:14105 @ 32a68f0`), gated by identical logits md5 at 24T/48T/96T and decode within -1% of the current split-KV (`intake-3517`)."
    },
    {
      "owner": "handoffs/active/autokernel-akx-program.md",
      "task_text": "- [ ] **AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1** [non-inference] Extend the AK keep gate around `AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1` (L49) with: a numeric-class column per touched HIP op leg (INT-EXACT bit-exact vs CPU; FMA-CHAIN bit-exact only vs matched-order reference; FTZ-MULADD for gfx90a f16/bf16 MFMA, bit-exact vs a pinned GPU config plus a flush-aware CPU envelope, per `intake-3570`/`intake-3572`); TensorLean trigger shapes (2^31 offsets, num_splits==1 with NaN-poisoned outputs, zero-length, leading -inf rows, seqused-only varlen); Racer canaries (poison-fill, red zones, boundary values, an eps mutation the tolerance must reject); a cross-config reduction-order canary with every product and C value >=2^-126 including the bf16 vs bf16_1k switch; a Dirigo-style output-location canary; and an offline count of dequantized values below 2^-14 for `AKX-ALL-31.QDEC` (`intake-3518`, `intake-3554`, `intake-3559`, `intake-3562`)."
    },
    {
      "owner": "handoffs/active/autokernel-akx-program.md",
      "task_text": "- [ ] **MMASIM-CDNA2-MI210-EQUIV-1** [inference] Read, then run, MMA-Sim's CDNA2 equivalence test on the MI210 in an isolated venv (ROCm PyTorch >=2.9, ninja, mmasim 2.1.2, mmasim-kernels; MIT): `tests/equivalence/test_amd_cdna2.py` with trials raised to about 10,000 plus FTZ-boundary vectors, to confirm MI210 numerics equal the modelled CDNA2 MFMA behaviour; if it passes, adopt MMA-Sim as the CPU-side oracle for the FTZ-MULADD keep-gate leg (`intake-3570`, `intake-3573`)."
    },
    {
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "task_text": "- [ ] **FA-VERIFY-P-TAIL-FTZ-PROBE-1** [inference] Probe the suspected softmax-tail flush bias in the default v11 HIP verify attention (fattn-gqa-verify RF7, PREC=0 stores p as fp16 for the P*V MFMA while the row sum adds fp32 p; `fattn-gqa-verify.cu:L250-252, L305 @ 32a68f0`): gate 1 CPU-only on recorded 32K/128K Q*K logits computes the fraction of each row sum from p < 2^-14; gate 2 (one GPU op case) runs only if the median fraction is >=1e-4 and compares PREC=0 vs PREC=1 vs CPU; gate 3 (KLD at 32K) only if gate 2 exceeds the A/A floor (`intake-3570`)."
    },
    {
      "owner": "handoffs/active/model-evaluation-queue.md",
      "task_text": "- [ ] **QWEN4-MTP-EHPROJ-PR33702-PORT-1** [non-inference] Forward-port llama.cpp PR #33702 (merge `a105b1924`; the MTP eh_proj input becomes one 2D matmul in `src/models/qwen4exp.cpp`, model-graph code only) as one commit onto the experimental Qwen4 branch, which v11, v12-unified and the S1 hip-fuse branch all lack (`intake-3520`)."
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **SPEC-VERIFY-CPU-SAMPLER-TIMING-1** [inference] Time the served verify sampler, which runs on the CPU in llama-server v11 (`server-context.cpp:2877`; only the draft top-k(10) is offloaded, `speculative.cpp:905-912 @ 32a68f07a`): full CPU sampler step at verify batch n_max+1 (T 1.0, top-k 20, top-p 0.95) on Qwen3.8-27B+DFlash2 np1 (MI210) and Qwen3.6-35B-A3B MTP (CPU 24T), plus logits device-to-host bytes and us per step from an existing trace; fold the result into `SPEC-GRAM.1` part (1) (`intake-3548`)."
    },
    {
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "task_text": "- [ ] **QWEN4-HC-CHAIN-FUSION-SIZING-1** [non-inference] Size the gfx90a substitute for PDL on the Qwen4 hyper-connection chain (combine+norm, down+SiLU, up+gate mix, router GEMM): microbenchmark a two-kernel dependent chain vs the fused kernel under HIP-graph replay to get the per-boundary cost in us, and in the fused or persistent kernel issue the next stage's weight loads before the barrier; ROCm 6.2 has no programmatic-launch attribute, so fusion or persistent-kernel prefetch is the only route (`intake-3513`, `intake-3567`)."
    },
    {
      "owner": "handoffs/active/cpu-decode-roofline-program.md",
      "task_text": "- [ ] **MOE-TOPR-CORRECTION-KLD-PROBE-1** [inference] Run the offline CPU-only top-r expert-correction KLD probe on Qwen3.6-35B-A3B (no MI210 grant): base arm = a Q2-class routed-expert copy, high arm = Q4_K_M and Q8_0, masked so the router's top-r experts (r=0,1,2,3, plus a score-threshold arm) take the high copy; KLD on a fixed 10,240-token corpus against the A/A floor (`intake-3515`, `intake-3543`)."
    }
  ]
}
```
